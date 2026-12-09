"""One clock for Nico, camera, captions and sound (test short "BONK"). Pure functions of the frame number.

Story (generic, no theme): golden hour in a small park. Nico strolls in, happy, scarf fluttering. He stops: a whoosh.
He looks up: a paper plane glides in and bonks him on the head. Squash, spin to camera, dazed; he scratches his head,
then grins and waves at us. Captions: "WAIT..." / "BONK!" / "HI!".
"""
import math
import nico as D

FPS = 24
FRAMES = 264  # 11 s
UNIT_M = 1.5 / 900   # SVG unit -> metres (900-unit canvas = 1.5 m billboard)


def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def inout(t): t = clamp(t); return 4 * t ** 3 if t < .5 else 1 - (-2 * t + 2) ** 3 / 2
def out(t): t = clamp(t); return 1 - (1 - t) ** 3
def outback(t, c=1.9): t = clamp(t); return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2
def settle(t, f=2.5, d=5.0): return math.exp(-d * t) * math.cos(2 * math.pi * f * t) if t >= 0 else 0.0


CYCLE = 16                 # frames per walk cycle (2 steps): 0.67 s
T_STOP = 5.33              # 8 full cycles -> settles into a stand
T_LOOK = 5.70              # hears the plane, looks up
T_WORD1 = 5.85             # "WAIT..."
T_HIT = 6.90               # the plane hits his head ("BONK!")
T_THINK = 7.75             # dazed, scratches his head
T_GRIN = 8.80              # grin + wave
T_WORD3 = 9.00             # "HI!"
T_BLINK = (2.1, 4.4, 10.2)


def mix(a, b, k):
    """blend two pose dicts (numbers and tuples); discrete keys switch at k >= 0.5"""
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


STAND_SIDE = dict(view='side', legL=(2, 2), legR=(-2, 2), footL=0, footR=0, armL=(6, 14), armR=(-4, 14), lean=1.0,
                  expr='neutral')
THINK = dict(view='front', expr='worried', armR=(150, 40), reachR=1.25, armL=(12, 16), head_tilt=8, look=(-6, -12),
             legL=(4, 0), legR=(4, 0))


def blinks(t, p):
    for b in T_BLINK:
        if b <= t < b + 3 / FPS: p['blink'] = 1.0
    return p


def pose(frame):
    t = frame / FPS
    if t < T_STOP:
        p = D.walk_pose((frame % CYCLE) / CYCLE)
        p['expr'] = 'happy' if t < 3.4 else 'neutral'
        return blinks(t, p)
    if t < T_HIT:
        k = out((t - T_STOP) / 0.30)
        p = mix(D.walk_pose(0.0), STAND_SIDE, k)
        p['lean'] = 1.0 + 5 * settle(t - T_STOP, 1.6, 4.0)
        p['scarf'] = 0.8 * settle(t - T_STOP, 1.4, 2.5)
        if t >= T_LOOK:   # looks up toward the sound
            q = inout((t - T_LOOK) / 0.30)
            p['head_tilt'] = -14 * q; p['look'] = (8 * q, -22 * q)
            p['expr'] = 'surprised' if q > 0.5 else 'neutral'
            p['lean'] -= 4 * q
        return blinks(t, p)
    # hit: squash, spin to camera (side -> q34 -> front), dazed; then think; then grin + wave
    tt = t - T_HIT
    view = 'side' if tt < 0.06 else ('q34' if tt < 0.16 else 'front')
    p = dict(view=view, expr='surprised', legL=(8, 0), legR=(8, 0), armL=(40, 30), armR=(40, 30))
    if tt < 0.10:
        p['squash'] = 0.84; p['head_dy'] = 18
    else:
        p['squash'] = 1.0 + 0.10 * settle(tt - 0.10, 2.4, 4.5)
    p['head_tilt'] = 8 * settle(tt - 0.1, 1.8, 3.0)
    if t >= T_THINK:
        k = inout((t - T_THINK) / 0.35)
        p = mix(p, THINK, k)
        p['armR'] = (p['armR'][0], p['armR'][1] + 12 * math.sin(2 * math.pi * (t - T_THINK) / 0.22) * k)
    if t >= T_GRIN:
        k = inout((t - T_GRIN) / 0.30)
        p = mix(p, dict(D.ACTIONS['wave']), k)
        p['expr'] = 'happy' if k > 0.3 else 'worried'
        w = math.sin(2 * math.pi * (t - T_GRIN) / 0.42) * k
        p['armR'] = (p['armR'][0] + 10 * w, p['armR'][1] + 22 * w)
        p['head_tilt'] = 6 * k + 2 * w
        p['jump'] = 18 * max(0.0, math.sin(math.pi * clamp((t - T_GRIN) / 0.35)))
    p['scarf'] = 0.6 * settle(tt, 1.5, 2.0)
    return blinks(t, p)


def walk_x():
    """foot-locked body position (SVG units) per frame: the stance (lower) foot never slides"""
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
    return xs[:FRAMES]


def plane_at(t, head):
    """paper plane (x, y, z, yaw_deg, roll_deg) in world m; head = (x, z) impact point. None before it appears."""
    t0 = T_HIT - 1.15
    if t < t0: return None
    if t <= T_HIT:
        u = (t - t0) / (T_HIT - t0)
        x = head[0] + 2.4 * (1 - u) ** 1.1
        z = head[1] + 1.3 * (1 - u) ** 1.5 + 0.12 * math.sin(math.pi * u)
        y = -0.10 - 0.45 * (1 - u)
        return (x, y, z, 180 + 6 * math.sin(4 * u), -15 * (1 - u))
    u = t - T_HIT   # bounces off and tumbles to the ground in front of him
    x = head[0] + 0.35 * min(u, 0.6) / 0.6
    z = max(0.02, head[1] + 0.9 * u - 4.9 * u * u)
    landed = z <= 0.021
    return (x, -0.25 - 0.15 * min(u, 1), z, 180 + 300 * min(u, 0.55), 0 if landed else 40 * math.sin(9 * u))


def hits():
    h = [dict(frame=int((T_HIT - 1.0) * FPS), name='whoosh plane', gain=-6),
         dict(frame=int(T_WORD1 * FPS), name='pop word', gain=-6),
         dict(frame=int(T_HIT * FPS), name='bonk'),
         dict(frame=int((T_HIT + 0.1) * FPS), name='whoosh turn', gain=-10),
         dict(frame=int(T_GRIN * FPS), name='stinger', gain=-4),
         dict(frame=int(T_WORD3 * FPS), name='pop word', gain=-4)]
    for fr in range(0, int(T_STOP * FPS) + 1, CYCLE // 2):
        h.append(dict(frame=fr, name='step', gain=-12))
    return dict(fps=FPS, frames=FRAMES, hits=h)
