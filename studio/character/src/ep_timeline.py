"""Timeline of an EPISODE read from data (no bpy): studio/episodes/<EPISODE>/shots.json + voice/words.json.
Same API as the DO NOT PRESS timeline (tl_donotpress.py) plus the multi-character / multi-set hooks, so reel_post.py,
reel_caps.py, reel_warp.py, camera checks, sound and the benchmark run any episode without code changes.

shots.json (all times: seconds, or a word key of words.json, optionally '+0.2' / '-0.1'; all lengths in metres):
  duration_s, sets {name: {origin: [x,y,z], fx: {godrays, fog}}}, anchors {name: [x,y,z]}, feelings {WORD: '#hex'},
  feeling [[t, WORD|null], ...] (Nico's band colour), accent [word keys drawn yellow], flashes, tints, whips, shakes,
  floaters, bursts, clock [[t, 'H:MM'], ...], puppy {...}, music [[t, mood]], sfx [[t, kind, (dur)]],
  shots [{name, scale, t0, set, cam {...}, chars {...}, band {...}, full [...], text [...]}]
Camera of a shot: rel (anchor: character name, anchor name or [x,y,z]), follow (anchor re-read every frame), from/to
{pos, tgt (offsets from the anchor), lens, roll}, or orbit {c, r, a0, a1, z0, z1, tz}; fstop, focus (anchor or offset),
ease ('io' default, 'out'), shake (m). Always moving: e = 0.3 u + 0.7 ease(u).
Characters of a shot: {name: {x, y, act, view, flip, expr, dir, band, set: {pose overrides}}}; x/y are relative to the
shot's set origin. Acts: walk stand strap yawn sleep belly joy hug panic worried think peek sad raise surprised happy
cheer shy (see act_pose)."""
import json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
EPISODE = os.environ.get('EPISODE', '')
EP_DIR = os.path.abspath(os.path.join(HERE, '..', '..', 'episodes', EPISODE))
ASSETS = os.path.join(HERE, '..', 'pod', 'assets')          # shared font
VOICE_WAV = os.path.join(EP_DIR, 'voice', 'voice.wav')
SPEC = json.load(open(os.path.join(EP_DIR, 'shots.json')))
WORDS = json.load(open(os.path.join(EP_DIR, 'voice', 'words.json')))['words']
FPS = 24
FRAMES = int(round(SPEC['duration_s'] * FPS))
UNIT_M = 1.5 / 900
W = {w['key']: w['t'] for w in WORDS}
WEND = {w['key']: w['end'] for w in WORDS}
SPEECH_END = WORDS[-1]['end']
CHAR_NAMES = tuple(SPEC.get('cast', ['nico', 'juno']))      # drawable characters of the episode (nico.py CHARS)


def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def inout(t): t = clamp(t); return 4 * t ** 3 if t < .5 else 1 - (-2 * t + 2) ** 3 / 2
def out(t): t = clamp(t); return 1 - (1 - t) ** 3
def outback(t, c=1.9): t = clamp(t); return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2
def settle(t, f=2.5, d=5.0): return math.exp(-d * t) * math.cos(2 * math.pi * f * t) if t >= 0 else 0.0
def lerp(a, b, k): return tuple(x + (y - x) * k for x, y in zip(a, b))
def add(a, b): return tuple(x + y for x, y in zip(a, b))
def sub(a, b): return tuple(x - y for x, y in zip(a, b))
def norm(a): return math.sqrt(sum(x * x for x in a))
def unit(a): n = norm(a) or 1.0; return tuple(x / n for x in a)
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def dot(a, b): return sum(x * y for x, y in zip(a, b))
def words(): return WORDS


def T(v):
    """time value: number, 'key', 'key+0.2', 'key-0.1', 'end:key' (end of the word)"""
    if isinstance(v, (int, float)): return float(v)
    s = str(v); off = 0.0
    for sg in ('+', '-'):
        if sg in s[1:]:
            i = s.rindex(sg); off = float(s[i:]); s = s[:i]; break
    if s.startswith('end:'): return WEND[s[4:]] + off
    return W[s] + off


SHOT_SPECS = SPEC['shots']
SHOTS = [(s['name'], s['scale'], T(s['t0'])) for s in SHOT_SPECS]
SHOT_T = [s[2] for s in SHOTS] + [FRAMES / FPS]
SETS = SPEC['sets']
ANCH = {k: tuple(v) for k, v in SPEC.get('anchors', {}).items()}


def shot_of(t):
    for i in range(len(SHOTS)):
        if SHOT_T[i] <= t < SHOT_T[i + 1]: return i
    return len(SHOTS) - 1


def shot_u(t):
    i = shot_of(t); return i, (t - SHOT_T[i]) / (SHOT_T[i + 1] - SHOT_T[i])


def shot_frames(i):
    return int(math.ceil(SHOT_T[i] * FPS - 1e-9)), min(FRAMES, int(math.ceil(SHOT_T[i + 1] * FPS - 1e-9)))


def origin(i): return tuple(SETS[SHOT_SPECS[i]['set']].get('origin', (0, 0, 0)))
def set_of(t): return SHOT_SPECS[shot_of(t)]['set']


# ------------------------------------------------------------------ keyed tracks
def track(keys, t, default=None):
    """step track [[t, value], ...] -> value at t"""
    v = default
    for k in keys:
        if T(k[0]) <= t: v = k[1]
    return v


FEEL_COL = SPEC.get('feelings', {})


def feeling(t):
    """(WORD or None, colour hex, seconds since it changed)"""
    v, t0 = None, 0.0
    for k in SPEC.get('feeling', []):
        if T(k[0]) <= t: v, t0 = k[1], T(k[0])
    return v, FEEL_COL.get(v, '#FFFFFF') if v else None, t - t0


# ------------------------------------------------------------------ characters
def _walk_speed():
    """metres per frame of the foot-locked walk cycle (16 frames per cycle), measured on the sprite once"""
    import nico as D
    xs = 0.0; prev = None
    for fr in range(33):
        D.figure(**D.walk_pose((fr % 16) / 16))
        L, R = D.LAST['L'], D.LAST['R']
        if prev is not None and fr > 16:
            st = 'L' if L[1] > R[1] else 'R'
            xs += max(0.0, -(D.LAST[st][0] - prev[st][0]))
        prev = {'L': L, 'R': R}
    return xs / 16 * UNIT_M


_WS = None


def walk_speed():
    global _WS
    if _WS is None: _WS = _walk_speed()
    return _WS


BASE = {
    'stand': dict(view='q34', expr='neutral'),
    'bored': dict(view='front', expr='neutral', blink=0.55, head_tilt=12, armL=(4, 4), armR=(4, 4), look=(0, 6), lean=-3),
    'happy': dict(view='front', expr='happy', armL=(14, 18), armR=(14, 18)),
    'surprised': dict(view='front', expr='surprised', armL=(40, 40), armR=(40, 40)),
    'strap': dict(view='q34', expr='happy', armR=(58, 78), reachR=1.1, armL=(30, 60), look=(8, 8), head_tilt=6),
    'yawn': dict(view='front', expr='surprised', blink=1.0, armL=(150, 20), armR=(150, 20), reachL=1.3, reachR=1.3, head_tilt=-6),
    'sleep': dict(view='q34', expr='neutral', blink=1.0, armL=(6, 6), armR=(6, 6), head_tilt=14, lean=4),
    'belly': dict(view='front', expr='surprised', armL=(30, 100), armR=(30, 100), reachL=0.9, reachR=0.9, legL=(6, 0), legR=(6, 0)),
    'joy': dict(view='front', expr='happy', armL=(140, 12), armR=(140, 12), reachL=1.35, reachR=1.35, legL=(8, 6), legR=(8, 6)),
    'hug': dict(view='side', expr='happy', blink=1.0, armR=(92, -18), reachR=1.35, armL=(80, -8), reachL=1.3, lean=7, head_tilt=8),
    'panic': dict(view='front', expr='scared', armL=(120, 70), armR=(120, 70), reachL=1.1, reachR=1.1, legL=(10, 6), legR=(10, 6)),
    'worried': dict(view='q34', expr='worried', armL=(18, 60), armR=(22, 70), head_tilt=-8, look=(-10, 6)),
    'think': dict(view='q34', expr='worried', armR=(65, 125), reachR=1.35, armL=(10, 95), head_tilt=10, look=(12, -14)),
    'peek': dict(view='q34', expr='worried', armR=(70, 40), reachR=1.1, armL=(20, 30), lean=-9, head_tilt=-10, look=(12, 0)),
    'sad': dict(view='front', expr='sad', armL=(4, 6), armR=(4, 6), head_tilt=-6, head_dy=6),
    'raise': dict(view='q34', expr='happy', armR=(112, 40), reachR=1.25, armL=(16, 30), head_tilt=-6, look=(10, -4)),
    'shy': dict(view='q34', expr='happy', armR=(40, 110), reachR=0.95, armL=(30, 100), reachL=0.95, head_tilt=-10, look=(8, 6)),
    'cheer': dict(view='front', expr='happy', armR=(145, 10), armL=(145, 10), reachR=1.4, reachL=1.4, legL=(10, 8), legR=(10, 8)),
    'point': dict(view='front', expr='happy', armR=(95, 10), reachR=1.4, armL=(14, 20), head_tilt=-4),
    'wave': dict(view='front', expr='happy', armR=(150, 40), reachR=1.3, armL=(12, 16)),
    'pay': dict(view='q34', expr='happy', armR=(80, 20), reachR=1.35, armL=(14, 20), look=(10, 4)),
    'shrug': dict(view='front', expr='happy', armL=(60, 120), armR=(60, 120), reachL=1.0, reachR=1.0, head_tilt=8),
}
BLINK_EVERY = 2.7


def char_spec(i, name):
    return SHOT_SPECS[i].get('chars', {}).get(name)


def char_pos(name, f):
    """(x, y) world feet position of a character at frame f (0-based), or None if not in the shot"""
    t = f / FPS; i = shot_of(t); c = char_spec(i, name)
    if c is None: return None
    o = origin(i)
    x, y = o[0] + c.get('x', 0.0), o[1] + c.get('y', 0.0)
    if c.get('act') == 'walk':
        f0 = shot_frames(i)[0]
        x += c.get('dir', 1) * walk_speed() * (f - f0) * c.get('speed', 1.0)
    if 'to' in c:                       # slide (no walk cycle): e.g. a slow drift while standing
        k = inout((t - SHOT_T[i]) / (SHOT_T[i + 1] - SHOT_T[i]))
        x += (c['to'][0] - c.get('x', 0.0)) * k; y += (c['to'][1] - c.get('y', 0.0)) * k
    return x, y


def act_pose(name, c, t, u, f):
    """pose dict of one character from its shot spec (act + overrides), with idle life (breath, blinks)"""
    import nico as D
    act = c.get('act', 'stand')
    ts = t                                   # seconds (global) for idle oscillators
    if act == 'walk':
        p = D.walk_pose((f % 16) / 16)
        p['expr'] = 'happy'
    else:
        p = dict(BASE.get(act, BASE['stand']))
        p['head_dy'] = p.get('head_dy', 0) + 2.5 * math.sin(ts * 2.4 + (1.3 if name == 'juno' else 0))   # breath
    if act == 'yawn':                        # stretch up, then droop into sleep at u > 0.5
        k = inout((u - 0.45) / 0.3)
        p = D_mix(p, BASE['sleep'], k)
        p['lean'] = p.get('lean', 0) + 5 * k * math.sin(ts * 2.2)
    if act == 'sleep':
        p['lean'] = 4 + 5 * math.sin(ts * 2.0); p['head_tilt'] = 12 + 6 * math.sin(ts * 2.0 + 0.6)
    if act == 'belly':
        p['shiver'] = 4 * math.sin(ts * 70) * clamp(1 - u * 0.6)
    if act == 'joy' or act == 'cheer':
        ph = (ts * 1.8) % 1.0
        p['jump'] = 36 * abs(math.sin(math.pi * ph)); p['squash'] = 1.0 + 0.05 * math.sin(2 * math.pi * ph + 1.2)
    if act == 'hug':
        p['lean'] = 7 + 2 * math.sin(ts * 5); p['squash'] = 1.0 + 0.03 * math.sin(ts * 5)
    if act == 'panic':
        p['shiver'] = 5 * math.sin(ts * 66); p['head_tilt'] = 3 * math.sin(ts * 13)
    if act == 'peek':
        p['lean'] = -9 + 4 * math.sin(ts * 1.5)
    if act == 'think':
        p['head_tilt'] = 10 + 3 * math.sin(ts * 2)
    if act == 'wave':
        p['armR'] = (150 + 18 * math.sin(ts * 9), 40 + 25 * math.sin(ts * 9))
    if act == 'point':
        p['armR'] = (95 + 4 * math.sin(ts * 6), 10)
    if act == 'shrug':
        k = abs(math.sin(ts * 3)); p['head_dy'] = p.get('head_dy', 0) - 8 * k
    if act == 'raise':
        k = out(u / 0.4); p['armR'] = (16 + (112 - 16) * k, 30 + 10 * k)
    if act == 'surprised':
        k = out(u / 0.15); p['squash'] = 1.0 + 0.08 * settle(u * 1.2, 2.2, 4)
    if act == 'strap':
        p['band_glow'] = clamp(1 - abs(u - 0.6) / 0.3)
    p['expr'] = c.get('expr', p.get('expr', 'neutral'))
    p.update({k: tuple(v) if isinstance(v, list) else v for k, v in c.get('set', {}).items()})
    if 'blink' not in c.get('set', {}) and p.get('blink', 0) < 0.5:
        ph = (ts + (0.9 if name == 'juno' else 0)) % BLINK_EVERY
        if ph < 3 / FPS: p['blink'] = 1.0
    p['char'] = name
    return p


def D_mix(a, b, k):
    import nico as D
    o = {}
    for key in set(a) | set(b):
        va, vb = a.get(key, D.DEFAULT[key]), b.get(key, D.DEFAULT[key])
        if isinstance(va, (int, float)) and isinstance(vb, (int, float)) and not isinstance(va, bool):
            o[key] = va + (vb - va) * k
        elif isinstance(va, tuple) and isinstance(vb, tuple):
            o[key] = tuple(x + (y - x) * k for x, y in zip(va, vb))
        else:
            o[key] = vb if k >= 0.5 else va
    return o


def characters(f):
    """visible characters at frame f (0-based): [dict(name, x, y, pose, flip)]"""
    t = f / FPS; i, u = shot_u(t); outl = []
    for name in CHAR_NAMES:
        c = char_spec(i, name)
        if c is None or c.get('hidden'): continue
        x, y = char_pos(name, f)
        p = act_pose(name, c, t, u, f)
        band = c.get('band', 'feeling' if name == 'nico' else None)
        if band == 'feeling':
            w, col, since = feeling(t)
            if col:
                p['band'] = col; p['band_glow'] = max(p.get('band_glow', 0.0), clamp(1 - since / 0.8), 0.6 if w == 'PANIC' else 0.0)
        elif band:
            p['band'] = band; p['band_glow'] = max(p.get('band_glow', 0.0), 0.5)
        flip = c.get('flip', c.get('dir', 1) < 0)
        outl.append(dict(name=name, x=x, y=y, pose=p, flip=flip))
    return outl


# legacy-compatible single-character helpers (Nico)
def nico_visible(t):
    return any(c['name'] == 'nico' for c in characters(int(round(t * FPS))))


def nico_x(f):
    p = char_pos('nico', f); return p[0] if p else 0.0


def pose(f):
    for c in characters(f):
        if c['name'] == 'nico': return c['pose']
    import nico as D
    return dict(D.DEFAULT)


# ------------------------------------------------------------------ anchors and camera
def anchor(spec, f, i=None):
    """world point of an anchor: character name (feet), anchor name, or [x,y,z] relative to the shot's set origin"""
    if i is None: i = shot_of(f / FPS)
    if spec is None: return origin(i)
    if isinstance(spec, str):
        if spec in CHAR_NAMES:
            p = char_pos(spec, f)
            if p is None: raise KeyError(f'{SHOTS[i][0]}: {spec} non e\' nella scena')
            return (p[0], p[1], 0.0)
        return ANCH[spec]
    return add(origin(i), tuple(spec))


def _ease(name, u):
    if name == 'out': return 0.3 * u + 0.7 * out(u)
    if name == 'lin': return u
    return 0.3 * u + 0.7 * inout(u)


def cam(frame):
    """dict(pos, tgt, lens, roll, focus (world point), fstop) of frame (0-based)"""
    t = frame / FPS
    i, u = shot_u(t)
    S = SHOT_SPECS[i]; C = S['cam']
    f0 = shot_frames(i)[0]
    A = anchor(C.get('rel'), frame if C.get('follow') else f0, i)
    e = _ease(C.get('ease', 'io'), u)
    if 'orbit' in C:
        O = C['orbit']; cc = add(A, tuple(O.get('c', (0, 0, 0))))
        a = math.radians(O['a0'] + (O['a1'] - O['a0']) * e); r = O['r'] + (O.get('r1', O['r']) - O['r']) * e
        pos = (cc[0] + r * math.sin(a), cc[1] - r * math.cos(a), cc[2] + O['z0'] + (O['z1'] - O['z0']) * e)
        tgt = add(cc, (0, 0, O.get('tz', 0.0)))
        lens = O.get('lens', 35); lens = lens if not isinstance(lens, list) else lens[0] + (lens[1] - lens[0]) * e
        roll = O.get('roll', 0); roll = roll if not isinstance(roll, list) else roll[0] + (roll[1] - roll[0]) * e
    else:
        a_, b_ = C['from'], C['to']
        pos = add(A, lerp(a_['pos'], b_['pos'], e)); tgt = add(A, lerp(a_['tgt'], b_['tgt'], e))
        lens = a_.get('lens', 35) + (b_.get('lens', a_.get('lens', 35)) - a_.get('lens', 35)) * e
        roll = a_.get('roll', 0) + (b_.get('roll', a_.get('roll', 0)) - a_.get('roll', 0)) * e
    sh = C.get('shake', 0.0) + shake(t)
    if sh:
        pos = add(pos, (sh * math.sin(t * 13.1), sh * 0.5 * math.sin(t * 9.7 + 1), sh * math.sin(t * 17.3 + 2)))
        tgt = add(tgt, (sh * 0.6 * math.sin(t * 11.3 + 0.5), 0, sh * 0.6 * math.sin(t * 15.1)))
    fo = C.get('focus', 'tgt')
    if fo == 'tgt': focus = tgt
    elif isinstance(fo, str): focus = add(anchor(fo, frame, i), (0, 0, 0.55) if fo in CHAR_NAMES else (0, 0, 0))
    else: focus = add(A, tuple(fo))
    return dict(pos=pos, tgt=tgt, lens=lens, roll=roll, focus=focus, fstop=C.get('fstop', 4.0))


def shake(t):
    s = 0.0
    for k in SPEC.get('shakes', []):
        u = t - T(k['t'])
        if 0 <= u < k.get('dur', 0.5): s += k.get('amp', 0.02) * (1 - u / k.get('dur', 0.5))
    return s


# ------------------------------------------------------------------ the FEEL-LINK wrist rig (3D, in POV and macro shots)
def band_rig(frame):
    """None or dict(wrist, arm (unit, shoulder->wrist), shoulder, sleeve ('nico'|'juno'|None), screen, color, glow, roll)"""
    t = frame / FPS; i, u = shot_u(t); B = SHOT_SPECS[i].get('band')
    if not B: return None
    c = cam(frame); p, g = c['pos'], c['tgt']
    fw = unit(sub(g, p)); rt = unit((fw[1], -fw[0], 0.0)); up = cross(rt, fw)
    rig = B.get('rig', 'pov')
    lift = out(u / B.get('lift_u', 0.35)) if B.get('lift', 0) else 1.0
    if rig == 'pov':                     # Nico's own forearm, from the lower right of the frame to the camera target
        wrist = add(g, tuple(x * (1 - lift) * B.get('lift', 0) for x in (0, 0, -1)))
        shoulder = add(add(p, tuple(v * 0.12 for v in rt)), tuple(v * -0.20 for v in up))
        sleeve = 'nico'
    else:
        wrist = add(anchor(B.get('rel', 'box'), frame, i), tuple(B.get('wrist', (0, 0, 0))))
        wrist = add(wrist, tuple(x * (1 - lift) * B.get('lift', 0) for x in (0, 0, -1)))
        shoulder = sub(wrist, tuple(v * 0.45 for v in unit(tuple(B.get('arm', (1, 0, 0))))))
        sleeve = None if rig == 'hero' else rig
    arm = unit(sub(wrist, shoulder))
    w, col, since = feeling(t)
    scr = B.get('screen', w or '')
    col = FEEL_COL.get(scr, B.get('color', col or '#FFFFFF'))
    blink = B.get('blink', 0)
    glow = 1.0 if not blink else (1.0 if int(t * blink * 2) % 2 == 0 else 0.25)
    roll = clamp(B.get('roll', [1, 1])[0] + (B.get('roll', [1, 1])[1] - B.get('roll', [1, 1])[0]) * inout(u / 0.6)) if 'roll' in B else 1.0
    return dict(wrist=wrist, arm=arm, shoulder=shoulder, sleeve=sleeve, screen=scr, color=col, glow=glow, roll=roll,
                hide_hand=rig == 'hero')


def screen_frame(frame, rig):
    """centre and axes (X right, Y up, Z normal toward the camera) of the band screen, readable from the camera"""
    c = cam(frame); p = c['pos']
    wr, ar = rig['wrist'], rig['arm']
    tocam = unit(sub(p, wr))
    Z = unit(sub(tocam, tuple(v * dot(tocam, ar) * 0.6 for v in ar)))     # mostly toward the camera, a bit along the strap
    fw = unit(sub(c['tgt'], p)); rt = unit((fw[1], -fw[0], 0.0))
    a = math.radians(c['roll']); up0 = cross(rt, fw)
    rt = tuple(x * math.cos(a) + y * math.sin(a) for x, y in zip(rt, up0))
    X = unit(sub(rt, tuple(v * dot(rt, Z) for v in Z))); Y = cross(Z, X)
    C = add(wr, tuple(v * 0.046 for v in Z))
    return C, X, Y, Z


# ------------------------------------------------------------------ post effects from data
def fx(frame):
    st = SETS[set_of(frame / FPS)].get('fx', {})
    return dict(godrays=st.get('godrays', 1), fog=st.get('fog', 1.0), sun=st.get('sun', 1))


def flash_info(t):
    """(amount 0..1, rgb 0..1, centre (fx, fy) in frame fractions)"""
    best = (0.0, (1, 0.98, 0.93), (0.5, 0.35))
    for k in SPEC.get('flashes', []):
        u = t - T(k['t']); up_, dec = k.get('up', 0.09), k.get('decay', 0.16)
        if u < -up_: continue
        a = clamp((u + up_) / (up_ + 0.03)) if u < 0.03 else math.exp(-(u - 0.03) / dec)
        a *= k.get('amount', 1.0)
        if a > best[0]:
            col = k.get('color', '#FFFAEE'); rgb = tuple(int(col[j:j + 2], 16) / 255 for j in (1, 3, 5))
            best = (a, rgb, tuple(k.get('center', (0.5, 0.35))))
    return best


def flash(t): return flash_info(t)[0]


def tint(t):
    """colour wash (alarm light): (amount, rgb)"""
    for k in SPEC.get('tints', []):
        t0, t1 = T(k['t0']), T(k['t1'])
        if t0 <= t < t1:
            env = clamp((t - t0) / 0.15) * clamp((t1 - t) / 0.25)
            pul = 0.5 + 0.5 * math.sin(2 * math.pi * k.get('hz', 2.0) * (t - t0))
            col = k.get('color', '#E8352B'); rgb = tuple(int(col[j:j + 2], 16) / 255 for j in (1, 3, 5))
            return k.get('amount', 0.3) * env * (0.35 + 0.65 * pul), rgb
    return 0.0, (1, 1, 1)


def whip(t):
    """vertical whip blur in pixels at 1080 wide (0 = none)"""
    for k in SPEC.get('whips', []):
        u = (t - T(k['t'])) / k.get('dur', 0.24)
        if 0 < u < 1: return k.get('px', 60) * math.sin(math.pi * u)
    return 0.0


def aura(t, name):
    """(rgb 0..1, amount) of the feeling glow around a character"""
    if name != 'nico': return None, 0.0
    w, col, since = feeling(t)
    if not col: return None, 0.0
    a = 0.55 * clamp(1 - since / 1.2)
    if w == 'PANIC': a = max(a, 0.35 + 0.25 * math.sin(t * 20))
    rgb = tuple(int(col[j:j + 2], 16) / 255 for j in (1, 3, 5))
    return rgb, a


# ------------------------------------------------------------------ captions: 1-2 words on the voice
SHORT = {'a', 'an', 'the', 'of', 'to', 'in', 'on', 'so', 'he', 'she', 'his', 'her', 'is', 'and', 'it', 'if', 'for', 'one', 'that', 'but', 'up', 'all', 'just', 'you', 'your', 'like'}


def _clean(w): return w.strip()


def _norm(w): return ''.join(ch for ch in w.lower() if ch.isalnum())


def _merged_words():
    """WORDS with the spoken phrases listed in shots.json 'cap_merge' [[["eighteen","dollars",...], "$18.90"], ...] joined into ONE
    caption word (text = the written form, time = first word, end = last word); the voice says the words, the caption shows the number"""
    M = [([_norm(x) for x in seq], txt) for seq, txt in SPEC.get('cap_merge', [])]
    out_, k = [], 0
    while k < len(WORDS):
        hit = None
        for seq, txt in M:
            n = len(seq)
            if [_norm(w['w']) for w in WORDS[k:k + n]] == seq and len({w['chunk'] for w in WORDS[k:k + n]}) == 1:
                hit = (n, txt); break
        if hit:
            n, txt = hit; g = WORDS[k:k + n]
            tail = ''.join(ch for ch in g[-1]['w'] if ch in '.,!?:;')
            out_.append(dict(w=txt + tail, t=g[0]['t'], end=g[-1]['end'], chunk=g[0]['chunk'], key=g[0]['key'], keys=[w['key'] for w in g], merged=True))
            k += n
        else:
            out_.append(dict(WORDS[k], keys=[WORDS[k]['key']])); k += 1
    return out_


def captions():
    """[(text, t0, t1, accent)]: groups of 1-2 words, never across a chunk or after a word ending with punctuation"""
    acc = set(SPEC.get('accent', []))
    WORDS = _merged_words()
    groups, cur = [], []
    for k, w in enumerate(WORDS):
        cur.append(k)
        nxt = WORDS[k + 1] if k + 1 < len(WORDS) else None
        end_p = w['w'][-1] in '.,!?:;' or w['w'].endswith('...')
        joinable = (len(cur) == 1 and nxt is not None and nxt['chunk'] == w['chunk'] and not end_p and not w.get('merged') and not nxt.get('merged')
                    and (w['w'].lower().strip(",.!?:") in SHORT or nxt['w'].lower().strip(",.!?:") in SHORT)
                    and len(w['w']) + len(nxt['w']) <= 14)
        if not joinable:
            groups.append(cur); cur = []
    if cur: groups.append(cur)
    out_ = []
    for gi, g in enumerate(groups):
        t0 = WORDS[g[0]]['t']
        nxt = WORDS[groups[gi + 1][0]]['t'] if gi + 1 < len(groups) else WORDS[-1]['end'] + 1.2
        t1 = min(nxt, WORDS[g[-1]]['end'] + 0.35)
        txt = ' '.join(WORDS[k]['w'] for k in g).upper().replace(',', '')
        out_.append((txt, t0, t1, any(kk in acc for k in g for kk in WORDS[k]['keys'])))
    return out_


CAP_HALF_H = 0.035
CAP_X = (0.08, 0.92)
CAP_YS = (0.79, 0.72, 0.86, 0.64, 0.30, 0.22)


def project(frame, pt):
    """world point -> (sx, sy) in frame fractions (0..1, y down) or None if behind the camera"""
    c = cam(frame)
    f = unit(sub(c['tgt'], c['pos'])); r = unit((f[1], -f[0], 0.0)); u = cross(r, f)
    d = sub(pt, c['pos']); z = dot(d, f)
    if z <= 0.01: return None
    x = dot(d, r) / z * c['lens'] / 10.125; y = dot(d, u) / z * c['lens'] / 18.0
    a = math.radians(c['roll']); x, y = x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)
    return (0.5 + x / 2, 0.5 - y / 2)


def _box(frame, pts):
    q = [project(frame, p) for p in pts]
    if any(v is None for v in q): return None
    xs = [v[0] for v in q]; ys = [v[1] for v in q]
    return (min(xs), min(ys), max(xs), max(ys))


def char_face_box(frame, c):
    j = c['pose'].get('jump', 0) * UNIT_M
    return _box(frame, [(c['x'] + dx, c['y'], z + j) for dx in (-0.14, 0.14) for z in (0.57, 0.745)])


def char_box(frame, c):
    p = c['pose']; j = p.get('jump', 0) * UNIT_M
    top = 0.95 + j + (0.12 if max(p.get('armR', (0, 0))[0], p.get('armL', (0, 0))[0]) > 120 else 0) + (0.12 if c['name'] in ('juno', 'walt', 'dee') else 0)
    return _box(frame, [(c['x'] + dx, c['y'] + dy, z) for dx in (-0.2, 0.2) for dy in (-0.05, 0.05) for z in (j, top)])


def face_boxes(frame):
    out_ = []
    for c in characters(frame):
        b = char_face_box(frame, c)
        if b and b[2] > 0 and b[0] < 1 and b[3] > 0 and b[1] < 1: out_.append(b)
    return out_


def face_box(frame):
    b = face_boxes(frame)
    return b[0] if b else None


def nico_box(frame):
    for c in characters(frame):
        if c['name'] == 'nico': return char_box(frame, c)
    return None


def text_boxes(frame):
    """screen boxes of the text inside the world visible in this frame: anchors listed in the shot's 'text' + the band screen"""
    i = shot_of(frame / FPS); out_ = []
    for name in SHOT_SPECS[i].get('text', []):
        a = SPEC['texts'][name]; cc = tuple(a['c']); hx, hz = a['half']; n = a.get('axis', 'y')
        pts = [add(cc, (dx, 0, dz)) if n == 'y' else add(cc, (0, dx, dz)) for dx in (-hx, hx) for dz in (-hz, hz)]
        b = _box(frame, pts)
        if b and b[2] > 0 and b[0] < 1 and b[3] > 0 and b[1] < 1: out_.append((name, b))
    rig = band_rig(frame)
    if rig and rig['screen']:
        C, X, Y, Z = screen_frame(frame, rig)
        b = _box(frame, [add(C, add(tuple(v * sx * 0.032 for v in X), tuple(v * sy * 0.018 for v in Y))) for sx in (-1, 1) for sy in (-1, 1)])
        if b: out_.append(('band', b))
    return out_


def caption_layout():
    """[(text, t0, t1, accent, y_centre)]: first height of CAP_YS whose band never touches a face or the text in the world"""
    out_ = []
    for (txt, t0, t1, acc) in captions():
        fs = range(int(math.ceil(t0 * FPS)), min(FRAMES, int(math.ceil(t1 * FPS))))
        boxes = [b for f in fs for b in face_boxes(f) + [tb[1] for tb in text_boxes(f)]]
        best = None
        for y in CAP_YS:
            hit = sum(1 for b in boxes if b[1] < y + CAP_HALF_H + 0.01 and y - CAP_HALF_H - 0.01 < b[3] and b[0] < CAP_X[1] and CAP_X[0] < b[2])
            if best is None or hit < best[0]: best = (hit, y)
            if hit == 0: break
        out_.append((txt, t0, t1, acc, best[1]))
    return out_


# ------------------------------------------------------------------ sound cues
def cues():
    return dict(cuts=SHOT_T[1:-1], sfx=[(T(s[0]), s[1], s[2] if len(s) > 2 else None) for s in SPEC.get('sfx', [])],
                music=[(T(m[0]), m[1]) for m in SPEC.get('music', [])], flashes=[T(k['t']) for k in SPEC.get('flashes', [])])


# ------------------------------------------------------------------ sparse rendering (kept for the benchmark API; episodes render every frame)
SLOW_SHOTS = ()
BENCH_FRAMES = SPEC.get('bench_frames', [])


def render_plan(n=1):
    return list(range(1, FRAMES + 1))


def keys_for(f, plan):
    raise KeyError('episodes render every frame')


CLOSE_SHOTS = tuple(i for i, s in enumerate(SHOTS) if s[1] in ('cu', 'ecu'))


def sprite_px(frame):
    return 4200 if shot_of(frame / FPS) in CLOSE_SHOTS else 1600
