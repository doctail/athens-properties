"""One clock for picture, character, captions and sound. Every value is a pure function of the frame number."""
import math

FPS = 24
FRAMES = 264  # 11 s


def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def inout(t): t = clamp(t); return 4 * t ** 3 if t < .5 else 1 - (-2 * t + 2) ** 3 / 2
def out(t): t = clamp(t); return 1 - (1 - t) ** 3
def outback(t, c=1.9): t = clamp(t); return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2
def settle(t, f=2.5, d=5.0): return math.exp(-d * t) * math.cos(2 * math.pi * f * t) if t >= 0 else 0.0


# key moments (seconds)
T_BUZZ = (5.25, 5.55, 5.75, 6.05)   # two buzz bursts: on [0]-[1], on [2]-[3]
T_HALF = 5.70                        # eyes start to open
T_WIDE = 6.10                        # surprise
T_WORD = (6.55, 6.95)                # "COMING", "IN"
T_OPEN = 7.40                        # wide -> normal open, looks at phone
T_BLINK = (8.55, 10.05)
T_HAND = 7.9                         # brings phone up a little
SWING_PERIOD = 3.4


def buzzing(t):
    return (T_BUZZ[0] <= t < T_BUZZ[1]) or (T_BUZZ[2] <= t < T_BUZZ[3])


def pose(frame):
    t = frame / FPS
    p = dict(eyes='closed', mouth='o', breath=0.0, buzz=0.0, glow=1.0, wag=0.0, head_rot=-22, look=(0, 0))
    # breathing: slow while asleep, quicker once awake; head rides on it
    rate = 3.2 if t < T_WIDE else 2.4
    p['breath'] = math.sin(2 * math.pi * t / rate)
    # snoring mouth size follows the breath while asleep
    if buzzing(t):
        p['buzz'] = 5.0 if (frame % 2) else -5.0
        p['glow'] = 1.5
    if t >= T_HALF:
        p['eyes'] = 'half'; p['mouth'] = 'line'
    if t >= T_WIDE:
        p['eyes'] = 'wide'; p['mouth'] = 'O'
    if t >= T_OPEN:
        p['eyes'] = 'open'; p['mouth'] = 'line'
    for b in T_BLINK:
        if b <= t < b + 2.5 / FPS: p['eyes'] = 'closed'
    # head: anticipation dip just before the surprise, then lift with overshoot, then settle
    hr = -22.0
    if T_WIDE - 0.2 <= t < T_WIDE:
        hr += -3 * out((t - (T_WIDE - 0.2)) / 0.2)
    elif t >= T_WIDE:
        hr = -25 + 13 * outback((t - T_WIDE) / 0.35) + 2.0 * settle(t - T_WIDE - 0.35)
        if t >= T_OPEN:
            hr += -3 * inout((t - T_OPEN) / 0.5)   # tilts toward the phone
    p['head_rot'] = hr
    if t >= T_OPEN:
        k = inout((t - T_OPEN) / 0.4)
        p['look'] = (10 * k, 6 * k)
    elif t >= T_WIDE:
        p['look'] = (2, -6)
    # foot wag once awake (offset, overlapping)
    if t >= T_OPEN + 0.5:
        p['wag'] = 10 * math.sin(2 * math.pi * (t - T_OPEN - 0.5) / 0.9) * inout((t - T_OPEN - 0.5) / 0.6)
    return p


def hits():
    h = [dict(frame=int(0.25 * FPS), name='whoosh camera move', gain=-6),
         dict(frame=int(T_BUZZ[0] * FPS), name='buzz'), dict(frame=int(T_BUZZ[2] * FPS), name='buzz'),
         dict(frame=int(T_WIDE * FPS), name='pop surprise', gain=-4),
         dict(frame=int(T_WORD[0] * FPS), name='pop word', gain=-2), dict(frame=int(T_WORD[1] * FPS), name='pop word', gain=-2)]
    for b in T_BLINK: h.append(dict(frame=int(b * FPS), name='tick blink', gain=-14))
    return dict(fps=FPS, frames=FRAMES, hits=h)
