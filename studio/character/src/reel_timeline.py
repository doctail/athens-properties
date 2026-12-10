"""One clock for the 10 s reel "DO NOT PRESS" (Nico): shots, camera, Nico's pose, props, captions, sound cues.
Pure functions of the frame number (no bpy), so the camera check and the sound run without Blender.

Story (original, not historical): a red button in a sunny park says DO NOT PRESS. Nico presses it. Silence...
then the whole park explodes in confetti: he is the park's visitor number one million.
Voice (Piper, en_US-ryan-high, pod/assets/voice.wav, word times in pod/assets/words.json):
  "This button has one rule: do not press it. Nico pressed it. Silence. Then the whole park exploded in confetti.
   He's visitor number one million!"
Grammar from DINAMICHE_SEGMENT_ZERO.md: 10 shots in 10 s, camera always moving, scale changes at every cut
(macro -> wide -> medium -> POV -> eye ECU -> wide -> close -> medium -> wide -> CU), a white-flash light transition,
text inside the world (plaque, park sign, flipping board), 1-2 word captions on the voice.
"""
import json, math, os

FPS = 24
FRAMES = 240          # 10 s
UNIT_M = 1.5 / 900    # SVG unit -> metres (900-unit canvas = 1.5 m billboard)
HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, '..', 'pod', 'assets')


def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def inout(t): t = clamp(t); return 4 * t ** 3 if t < .5 else 1 - (-2 * t + 2) ** 3 / 2
def out(t): t = clamp(t); return 1 - (1 - t) ** 3
def outback(t, c=1.9): t = clamp(t); return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2
def settle(t, f=2.5, d=5.0): return math.exp(-d * t) * math.cos(2 * math.pi * f * t) if t >= 0 else 0.0
def lerp(a, b, k): return tuple(x + (y - x) * k for x, y in zip(a, b))
def add(a, b): return tuple(x + y for x, y in zip(a, b))


# ------------------------------------------------------------------ voice words (start s, text), from words.json
def words():
    return json.load(open(os.path.join(ASSETS, 'words.json')))['words']


VOICE_START = 0.12           # voice.wav already contains this lead-in; times in words.json are absolute
W = {w['key']: w['t'] for w in words()} if os.path.exists(os.path.join(ASSETS, 'words.json')) else {}
T_PRESS = W.get('pressed', 3.0) + 0.24     # the click lands on "it"
T_BOOM = W.get('exploded', 5.70) + 0.02
T_FLIP = W.get("he's", 6.98) + 0.25
T_STOP = 2.50                # Nico stops walking

# ------------------------------------------------------------------ world anchors (metres; path along x at y = 0, camera side is -y)
PED = (0.45, 0.25)           # pedestal base centre
PED_H = 0.50                 # pedestal height; the button dome sits on top
BTN = (PED[0], PED[1], PED_H + 0.07)
NX = 0.12                    # where Nico stops (feet x); he faces right (+x), toward the button
HEAD_Z = 0.70                # Nico's head centre above the ground
EYE_Z = 0.69
BOARD = (-0.95, 3.4, 2.0)     # flipping park board centre; 2.6 x 1.15 m
CANNONS = [(-2.6, 1.5, 0.35), (2.4, 1.7, 0.4), (-5.0, 2.0, 0.5), (4.6, 1.2, 0.3)]   # hidden in the bushes

# ------------------------------------------------------------------ shots: (name, scale, t0)
SHOTS = [
    ('S1 macro button + plaque', 'macro', 0.00),
    ('S2 wide park, Nico walks in', 'wide', 1.35),
    ('S3 medium Nico eyes the button', 'medium', 2.35),
    ('S4 POV the press', 'pov', 2.98),
    ('S5 eye ECU, silence', 'ecu', 3.55),
    ('S6 wide aerial rise', 'wide', W.get('then', 4.74) - 0.06),
    ('S7 close low, boom + white flash', 'close', T_BOOM - 0.20),
    ('S8 medium low, confetti jump', 'medium', 6.25),
    ('S9 board flips: VISITOR #1,000,000', 'wide', T_FLIP - 0.20),
    ('S10 CU cheer', 'cu', W.get('million', 8.18) + 0.22),
]
SHOT_T = [s[2] for s in SHOTS] + [FRAMES / FPS]


def shot_of(t):
    for i in range(len(SHOTS)):
        if SHOT_T[i] <= t < SHOT_T[i + 1]: return i
    return len(SHOTS) - 1


def shot_u(t):
    i = shot_of(t); return i, (t - SHOT_T[i]) / (SHOT_T[i + 1] - SHOT_T[i])


CLOSE_SHOTS = (4, 9)        # Nico sprite rendered at high resolution in these shots


# ------------------------------------------------------------------ Nico
def walk_x_table():
    """foot-locked body position (m) per frame; the stance (lower) foot never slides. Ends at NX."""
    import nico as D
    xs = [0.0]; prev = None
    for fr in range(FRAMES):
        D.figure(**pose(fr))
        L, R = D.LAST['L'], D.LAST['R']
        if prev is not None and fr / FPS < T_STOP + 0.30:
            st = 'L' if L[1] > R[1] else 'R'
            xs.append(xs[-1] + max(0.0, -(D.LAST[st][0] - prev[st][0])))
        elif prev is not None:
            xs.append(xs[-1])
        prev = {'L': L, 'R': R}
    xs = [x * UNIT_M for x in xs[:FRAMES]]
    return [NX - xs[-1] + x for x in xs]


_WX = None


def nico_x(f):
    global _WX
    if _WX is None: _WX = walk_x_table()
    return _WX[max(0, min(FRAMES - 1, f))]


def mix(a, b, k):
    import nico as D
    o = {}
    for key in set(a) | set(b):
        va, vb = a.get(key, D.DEFAULT[key]), b.get(key, D.DEFAULT[key])
        if isinstance(va, (int, float)) and isinstance(vb, (int, float)):
            o[key] = va + (vb - va) * k
        elif isinstance(va, tuple) and isinstance(vb, tuple) and all(isinstance(x, (int, float)) for x in va + vb):
            o[key] = tuple(x + (y - x) * k for x, y in zip(va, vb))
        else:
            o[key] = vb if k >= 0.5 else va
    return o


STAND_SIDE = dict(view='side', legL=(2, 2), legR=(-2, 2), footL=0, footR=0, armL=(6, 14), armR=(-4, 14), lean=1.0)
CHEER = dict(view='front', expr='happy', armR=(145, 10), armL=(145, 10), reachR=1.4, reachL=1.4, legL=(10, 8), legR=(10, 8))
BLINKS = (1.9, 4.15, 9.3)


def pose(frame):
    import nico as D
    t = frame / FPS
    if t < T_STOP:
        p = D.walk_pose((frame % 16) / 16)
        p['expr'] = 'happy'
    elif t < SHOT_T[4]:          # stops, eyes the button (side), sly grin
        k = out((t - T_STOP) / 0.25)
        p = mix(D.walk_pose(0.0), STAND_SIDE, k)
        p['lean'] = 1.0 + 4 * settle(t - T_STOP, 1.6, 4.0)
        p['scarf'] = 0.8 * settle(t - T_STOP, 1.4, 2.5)
        q = inout((t - T_STOP - 0.1) / 0.25)
        p['head_tilt'] = 10 * q; p['look'] = (10 * q, 10 * q)
        p['expr'] = 'confident' if q > 0.5 else 'happy'
        p['armR'] = (-4 + 70 * inout((t - 2.75) / 0.2), 14 + 30 * inout((t - 2.75) / 0.2))   # hand goes up to press
    elif t < T_BOOM:             # after the click: front, worried, eyes dart left/right in the silence
        dart = math.sin(2 * math.pi * (t - SHOT_T[4]) / 0.9)
        p = dict(view='front', expr='worried', look=(14 * (1 if dart > 0 else -1) * min(1, abs(dart) * 3), -2),
                 armL=(10, 20), armR=(10, 20), legL=(4, 0), legR=(4, 0), head_tilt=2 * dart,
                 shiver=1.5 * math.sin(t * 60))
    else:                         # boom: squash + surprised, then cheering jumps
        tt = t - T_BOOM
        p = dict(view='front', expr='surprised', armL=(60, 40), armR=(60, 40), legL=(8, 0), legR=(8, 0))
        if tt < 0.12:
            p['squash'] = 0.82; p['head_dy'] = 16
        else:
            p['squash'] = 1.0 + 0.10 * settle(tt - 0.12, 2.4, 4.5)
        if t >= 6.45:
            k = inout((t - 6.45) / 0.25)
            p = mix(p, CHEER, k)
            ph = (t - 6.45) / 0.55
            p['jump'] = 46 * abs(math.sin(math.pi * ph)) * k
            p['squash'] = 1.0 + 0.06 * math.sin(2 * math.pi * ph + 1.2) * k
            w = math.sin(2 * math.pi * ph * 2)
            p['armR'] = (p['armR'][0] + 8 * w, p['armR'][1]); p['armL'] = (p['armL'][0] - 8 * w, p['armL'][1])
            p['look'] = (0, -10) if shot_of(t) == 8 else (0, 0)
        p['scarf'] = 0.6 * math.sin(t * 9)
    for b in BLINKS:
        if b <= t < b + 3 / FPS: p['blink'] = 1.0
    return p


def nico_visible(t):
    return shot_of(t) not in (0, 3)      # off in the opening macro and in his own POV


def sprite_px(frame):
    return 4200 if shot_of(frame / FPS) in CLOSE_SHOTS else 1600


# ------------------------------------------------------------------ props
def button_press(t):
    """cap travel (m, <= 0) and red glow after the click"""
    u = t - T_PRESS
    if u < 0: return 0.0, 0.0
    travel = -0.022 * (1 if u < 0.12 else max(0.0, 1 - (u - 0.12) / 0.10))
    glow = 6.0 * math.exp(-u * 1.2) + 1.5 * (0.5 + 0.5 * math.sin(u * 18))
    return travel, glow


def pov_hand(t):
    """3D sleeve+mitten in the POV shot: hand point (world m)"""
    k = inout((t - SHOT_T[3]) / (T_PRESS - SHOT_T[3]))
    a = (BTN[0] - 0.05, BTN[1] - 0.32, BTN[2] + 0.12)
    b = (BTN[0], BTN[1], BTN[2] + 0.035)
    p = lerp(a, b, k)
    if t > T_PRESS: p = add(p, (0, 0, -0.012 * math.exp(-(t - T_PRESS) * 8)))
    return p


def flash(t):
    """white light transition on the boom (0..1): up in 3 frames, soft decay"""
    u = t - T_BOOM
    if u < -0.09: return 0.0
    if u < 0.03: return clamp((u + 0.09) / 0.12)
    return math.exp(-(u - 0.03) / 0.16)


def board_flip(t):
    """board rotation about its horizontal axis (deg): 0 shows SUNNY PARK, 180 shows VISITOR #1,000,000"""
    u = (t - T_FLIP) / 0.55
    if u <= 0: return 0.0
    return 180 * outback(u, 1.4)


# ------------------------------------------------------------------ camera: one function per shot, always moving
def cam(frame):
    """returns dict(pos, tgt, lens, roll_deg, focus (world point), fstop)"""
    t = frame / FPS
    i, u = shot_u(t)
    nx = nico_x(frame)
    N = (nx, 0.0, HEAD_Z)
    e = 0.3 * u + 0.7 * inout(u)          # never a zero-speed frame, even at the ends
    eo = 0.3 * u + 0.7 * out(u)
    if i == 0:   # macro on button + plaque: push in with a slow orbit
        p = lerp(add(BTN, (-0.24, -0.66, 0.05)), add(BTN, (-0.07, -0.53, 0.0)), e)
        g = lerp(add(BTN, (0, -0.10, -0.25)), add(BTN, (0.01, -0.12, -0.24)), e)
        return dict(pos=p, tgt=g, lens=lerp((34,), (38,), e)[0], roll=lerp((-5,), (2,), e)[0], focus=add(BTN, (0, -0.15, -0.16)), fstop=4.0)
    if i == 1:   # wide: crane down while tracking Nico walking in
        p = lerp((nx - 1.9, -3.3, 1.55), (nx - 0.9, -2.8, 0.85), e)
        g = lerp((nx + 0.1, 0.9, 0.45), (nx + 0.35, 0.8, 0.50), e)
        return dict(pos=p, tgt=g, lens=lerp((34,), (37,), e)[0], roll=lerp((3,), (0,), e)[0], focus=(nx, 0, 0.5), fstop=5.6)
    if i == 2:   # medium: orbit around Nico and the pedestal
        M = ((nx + PED[0]) / 2, 0.1, 0.48)
        p = lerp(add(M, (-1.05, -1.55, 0.30)), add(M, (-0.25, -1.75, 0.18)), e)
        return dict(pos=p, tgt=M, lens=38, roll=0, focus=(nx, 0, 0.6), fstop=2.8)
    if i == 3:   # POV from Nico's eyes down onto the button, pushing in, handheld
        p = lerp((NX - 0.02, 0.10, EYE_Z + 0.04), (NX + 0.12, 0.14, EYE_Z - 0.02), eo)
        p = add(p, (0.004 * math.sin(t * 13), 0, 0.003 * math.sin(t * 17 + 1)))
        if t > T_PRESS: p = add(p, (0, 0, -0.008 * math.exp(-(t - T_PRESS) * 9)))
        return dict(pos=p, tgt=add(BTN, (0, -0.02, 0)), lens=24, roll=lerp((-4,), (3,), u)[0], focus=BTN, fstop=2.8)
    if i == 4:   # eye ECU: very slow push-in and roll (the silence)
        g = (N[0] + 0.0, 0, EYE_Z + 0.01)
        p = lerp((N[0] - 0.03, -0.62, EYE_Z + 0.02), (N[0] + 0.02, -0.46, EYE_Z + 0.01), u)
        return dict(pos=p, tgt=g, lens=50, roll=lerp((0,), (-5,), u)[0], focus=g, fstop=2.8)
    if i == 5:   # wide aerial: crane up and back, the whole park
        p = lerp((-1.3, -2.5, 0.9), (-2.3, -4.3, 2.9), e)
        g = lerp((0.3, 0.5, 0.45), (0.35, 0.8, 0.35), e)
        return dict(pos=p, tgt=g, lens=lerp((30,), (46,), e)[0], roll=lerp((-4,), (2,), e)[0], focus=(nx, 0, 0.5), fstop=8)
    if i == 6:   # close low angle on the button: it fires, whip up toward the sun (white flash in post)
        p = lerp(add(BTN, (0.62, 0.30, -0.36)), add(BTN, (0.50, 0.38, -0.42)), e)
        w = inout((t - T_BOOM) / 0.24)
        g = lerp(add(BTN, (0, 0, 0.05)), add(BTN, (-0.3, 1.0, 3.6)), w)
        return dict(pos=p, tgt=g, lens=24, roll=lerp((0,), (12,), w)[0], focus=BTN, fstop=2.8)
    if i == 7:   # medium low: fast orbit around jumping Nico in the confetti
        C = (nx, 0, 0.45)
        a = math.radians(-100 + 85 * e)
        p = (C[0] + 1.55 * math.sin(a), C[1] - 1.55 * math.cos(a), 0.28 + 0.1 * e)
        return dict(pos=p, tgt=add(C, (0, 0, 0.02)), lens=30, roll=lerp((6,), (-3,), e)[0], focus=C, fstop=2.8)
    if i == 8:   # low, left of Nico, tilt up + push: the board fills the upper left, Nico cheers on the right
        p = lerp((nx - 0.70, -2.20, 0.18), (nx - 0.65, -1.70, 0.30), e)
        g = lerp((BOARD[0] + 0.8, BOARD[1], BOARD[2] - 0.8), (BOARD[0] + 0.8, BOARD[1], BOARD[2] - 0.5), e)
        return dict(pos=p, tgt=g, lens=20, roll=lerp((-2,), (1,), e)[0], focus=BOARD, fstop=8)
    # S10 CU cheer: push in, slight roll; Nico is jumping so the target follows the head
    g = (N[0], 0, HEAD_Z + 0.02)
    p = lerp((N[0] - 1.15, -0.46, 0.64), (N[0] - 0.95, -0.36, 0.70), eo)
    return dict(pos=p, tgt=g, lens=40, roll=lerp((-2,), (4,), e)[0], focus=g, fstop=2.8)


# ------------------------------------------------------------------ captions: 1-2 words, on the voice
def captions():
    """[(text, t0, t1, accent)]; accent = key word drawn in yellow"""
    ws = words(); out_ = []
    groups = [[0, 1], [2, 3], [4], [5, 6], [7, 8], [9], [10, 11], [12], [13, 14], [15, 16], [17], [18, 19], [20], [21], [22], [23, 24]]
    accent = {4, 7, 9, 12, 17, 19, 23, 24}
    for gi, g in enumerate(groups):
        t0 = ws[g[0]]['t']
        nxt = ws[groups[gi + 1][0]]['t'] if gi + 1 < len(groups) else ws[-1]['end'] + 1.2
        t1 = min(nxt, ws[g[-1]]['end'] + 0.35)
        txt = ' '.join(ws[k]['w'] for k in g).upper()
        out_.append((txt, t0, t1, any(k in accent for k in g)))
    return out_


# ------------------------------------------------------------------ caption placement: never on Nico's face
CAP_HALF_H = 0.035                     # half height of a caption line (frame fraction, uniform size in reel_caps.py)
CAP_X = (0.08, 0.92)                   # conservative horizontal extent of the widest caption
CAP_YS = (0.79, 0.72, 0.86, 0.64, 0.30, 0.22)   # preferred centre heights, in order (0.79 = above the reels UI band)


def face_box(frame):
    """screen box of Nico's eyes + mouth (x +-0.14 m, z 0.57..0.745 m above the feet: brows to mouth, measured on the S5 frame, following the jump), or None"""
    t = frame / FPS
    if not nico_visible(t): return None
    nx = nico_x(frame); j = pose(frame).get('jump', 0) * UNIT_M
    pts = [project(frame, (nx + dx, 0.0, z + j)) for dx in (-0.14, 0.14) for z in (0.57, 0.745)]
    if any(q is None for q in pts): return None
    xs = [q[0] for q in pts]; ys = [q[1] for q in pts]
    b = (min(xs), min(ys), max(xs), max(ys))
    return b if b[2] > 0 and b[0] < 1 and b[3] > 0 and b[1] < 1 else None


def caption_layout():
    """[(text, t0, t1, accent, y_centre)]: for each caption the first height of CAP_YS whose band never touches the face
    during the caption (the band of a caption stays fixed: no jumping); if none is free, the least covered one"""
    out_ = []
    for (txt, t0, t1, acc) in captions():
        fs = range(int(math.ceil(t0 * FPS)), min(FRAMES, int(math.ceil(t1 * FPS))))
        boxes = [b for b in (face_box(f) for f in fs) if b]
        best = None
        for y in CAP_YS:
            hit = sum(1 for b in boxes if b[1] < y + CAP_HALF_H and y - CAP_HALF_H < b[3] and b[0] < CAP_X[1] and CAP_X[0] < b[2])
            if best is None or hit < best[0]: best = (hit, y)
            if hit == 0: break
        if best[1] != CAP_YS[0]:          # moved off its usual band: it ends at the next cut (the new shot may have text there)
            t1 = min([t1] + [c for c in SHOT_T if t0 < c < t1])
        out_.append((txt, t0, t1, acc, best[1]))
    return out_


# ------------------------------------------------------------------ sound cues (seconds)
def cues():
    c = dict(press=T_PRESS, boom=T_BOOM, flip=T_FLIP, stop=T_STOP, cuts=SHOT_T[1:-1])
    c['steps'] = [fr / FPS for fr in range(0, int(T_STOP * FPS) + 1, 8)]
    return c


# ------------------------------------------------------------------ projection (same camera model as Blender: vertical sensor 36 mm, 9:16)
def project(frame, pt):
    """world point -> (sx, sy) in frame fractions (0..1, y down) or None if behind the camera"""
    c = cam(frame)
    f = [b - a for a, b in zip(c['pos'], c['tgt'])]; n = math.sqrt(sum(v * v for v in f)); f = [v / n for v in f]
    r = [f[1], -f[0], 0.0]; n = math.sqrt(sum(v * v for v in r)) or 1; r = [v / n for v in r]
    u = [r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0]]
    d = [b - a for a, b in zip(c['pos'], pt)]
    z = sum(a * b for a, b in zip(d, f))
    if z <= 0.01: return None
    x = sum(a * b for a, b in zip(d, r)) / z * c['lens'] / 10.125
    y = sum(a * b for a, b in zip(d, u)) / z * c['lens'] / 18.0
    a = math.radians(c['roll']); x, y = x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)
    return (0.5 + x / 2, 0.5 - y / 2)


def nico_box(frame):
    """screen bbox of Nico's body (x +-0.2 m around the feet, from the ground to the top of the hair/raised arms)"""
    nx = nico_x(frame); p = pose(frame)
    top = 0.95 + p.get('jump', 0) * UNIT_M + (0.12 if p.get('armR', (0, 0))[0] > 120 else 0)
    pts = [project(frame, (nx + dx, dy, z)) for dx in (-0.2, 0.2) for dy in (-0.05, 0.05) for z in (p.get('jump', 0) * UNIT_M, top)]
    if any(q is None for q in pts): return None
    xs = [q[0] for q in pts]; ys = [q[1] for q in pts]
    return (min(xs), min(ys), max(xs), max(ys))


# ------------------------------------------------------------------ sparse rendering: slow shots render 1 frame in N, the rest is rebuilt
SLOW_SHOTS = (0, 1, 4)   # macro, wide walk-in, eye ECU: camera <= 1.4 deg/frame (camera_check motion), no confetti/flip.
# S3 (3.5 deg/frame) and S6 aerial (4.3 deg/frame) were tried sparse: visible halos at the tree/sky edges -> every frame.


def render_plan(n=1):
    """frames (1-based) to render with Blender. Fast shots (POV press, boom, confetti, flip, cheer) render every frame;
    slow shots render every n-th frame plus their first and last frame (keys never straddle a cut)."""
    keep = set()
    for i in range(len(SHOTS)):
        f0 = int(math.ceil(SHOT_T[i] * FPS - 1e-9)); f1 = min(FRAMES, int(math.ceil(SHOT_T[i + 1] * FPS - 1e-9))) - 1
        if f1 < f0: continue
        if n <= 1 or i not in SLOW_SHOTS:
            keep.update(range(f0, f1 + 1))
        else:
            keep.update(range(f0, f1 + 1, n)); keep.add(f1)
    return [fr + 1 for fr in sorted(keep)]


def keys_for(f, plan):
    """frame f (1-based) not in plan -> (a, b) rendered frames around it in the same shot"""
    s = shot_of((f - 1) / FPS)
    a = max(k for k in plan if k < f and shot_of((k - 1) / FPS) == s)
    b = min(k for k in plan if k > f and shot_of((k - 1) / FPS) == s)
    return a, b
