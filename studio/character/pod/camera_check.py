"""Automatic direction check on reel_timeline (no Blender): python3 camera_check.py [report.txt]
FAIL if: shots outside 8-10, a shot longer than 2 s, a frame where the camera does not move (position, aim, roll
and lens all unchanged), two consecutive shots at the same scale, a missing required shot type
(macro, POV, light transition, reaction close-up), a gap > 1.5 s without a caption."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src'))
import reel_timeline as TL


def sub(a, b): return tuple(x - y for x, y in zip(a, b))
def norm(a): return math.sqrt(sum(x * x for x in a))
def unit(a): n = norm(a) or 1; return tuple(x / n for x in a)


def motion(c0, c1):
    """frame-to-frame camera motion in degrees of view (translation seen from the target + aim + roll + zoom)"""
    d0, d1 = unit(sub(c0['tgt'], c0['pos'])), unit(sub(c1['tgt'], c1['pos']))
    aim = math.degrees(math.acos(max(-1, min(1, sum(x * y for x, y in zip(d0, d1))))))
    dist = norm(sub(c0['tgt'], c0['pos'])) or 1
    trans = math.degrees(norm(sub(c1['pos'], c0['pos'])) / dist)
    zoom = abs(c1['lens'] - c0['lens']) / c0['lens'] * 30
    return aim + trans + abs(c1['roll'] - c0['roll']) + zoom


lines, fails = [], []
n = len(TL.SHOTS)
if not 8 <= n <= 10: fails.append(f'{n} inquadrature (servono 8-10)')
for i, (name, scale, t0) in enumerate(TL.SHOTS):
    f0, f1 = math.ceil(TL.SHOT_T[i] * TL.FPS - 1e-9), min(TL.FRAMES, math.ceil(TL.SHOT_T[i + 1] * TL.FPS - 1e-9))
    ms = [motion(TL.cam(f), TL.cam(f + 1)) for f in range(f0, f1 - 1)]
    cams = [TL.cam(f) for f in range(f0, f1)]
    travel = sum(norm(sub(cams[j + 1]['pos'], cams[j]['pos'])) for j in range(len(cams) - 1))
    dur = TL.SHOT_T[i + 1] - TL.SHOT_T[i]
    still = sum(1 for m in ms if m < 0.05)   # < 0.05 gradi di vista per fotogramma = ferma
    lines.append(f'{name:38s} {scale:6s} {TL.SHOT_T[i]:5.2f}-{TL.SHOT_T[i + 1]:5.2f}s ({dur:.2f}s) '
                 f'percorso {travel:5.2f} m, moto tot {sum(ms):6.1f} gradi, min/fot {min(ms):.3f}, fermi {still}')
    if still: fails.append(f'{name}: {still} fotogrammi con camera ferma')
    if dur > 2.0: fails.append(f'{name}: dura {dur:.2f} s (> 2 s)')
    if i and TL.SHOTS[i - 1][1] == scale: fails.append(f'{name}: stessa scala della precedente ({scale})')
scales = [s[1] for s in TL.SHOTS]
for need, ok in (('macro', 'macro' in scales), ('soggettiva', 'pov' in scales), ('primissimo piano reazione', 'ecu' in scales or 'cu' in scales),
                 ('transizione di luce', any('flash' in s[0] for s in TL.SHOTS))):
    if not ok: fails.append(f'manca: {need}')
# Nico fully in frame where the shot shows his whole body; in-world text never under the captions
FULL = {1: 'S2', 2: 'S3', 5: 'S6', 7: 'S8', 8: 'S9'}
LAYOUT = TL.caption_layout()


def capbox(t):
    """screen band of the caption shown at time t (its height comes from reel_timeline.caption_layout), or None"""
    for (_, t0, t1, _, y) in LAYOUT:
        if t0 <= t < t1: return (TL.CAP_X[0], y - TL.CAP_HALF_H - 0.01, TL.CAP_X[1], y + TL.CAP_HALF_H + 0.01)
    return None
PX, PY = TL.PED
PLAQUE = [(PX + dx, PY - 0.155, z) for dx in (-0.135, 0.135) for z in (0.275, 0.445)]
BX, BY, BZ = TL.BOARD
BOARDTXT = [(BX + dx * 1.35, BY, BZ + dz * 0.55) for dx in (-1, -0.5, 0, 0.5, 1) for dz in (-1, 0, 1)]


def rect(pts):
    ps = [q for q in pts if q is not None]
    if not ps: return None
    return (min(q[0] for q in ps), min(q[1] for q in ps), max(q[0] for q in ps), max(q[1] for q in ps))


def inter(a, b): return a and b and a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


cut, over, face = {}, {}, {}
caps_ = TL.captions()
for f in range(TL.FRAMES):
    t = f / TL.FPS; i = TL.shot_of(t)
    if i in FULL and TL.nico_visible(t):
        b = TL.nico_box(f)
        if b is None or b[0] < 0.0 or b[2] > 1.0 or b[1] < 0.0 or b[3] > 1.0: cut.setdefault(TL.SHOTS[i][0], []).append(f)
    CAPBOX = capbox(t)
    fb = TL.face_box(f)
    if CAPBOX and fb and inter(fb, CAPBOX): face.setdefault(TL.SHOTS[i][0], []).append(f)
    if CAPBOX and TL.flash(t) < 0.5:   # under the white flash nothing reads
        for nm, pts in (('cartello DO NOT PRESS', PLAQUE), ('tabellone', BOARDTXT)):
            if nm.startswith('cartello') and TL.cam(f)['pos'][1] > PY - 0.155: continue   # plaque faces -y: seen from behind = hidden
            r = rect([TL.project(f, q) for q in pts])
            nb = TL.nico_box(f) if TL.nico_visible(t) else None
            if r and nb and nm.startswith('cartello') and nb[0] <= r[0] and r[2] <= nb[2]: continue   # hidden behind Nico
            if r and nb and nb[0] <= max(r[0], 0) and min(r[2], 1) <= nb[2] and nb[1] <= max(r[1], 0) and min(r[3], 1) <= nb[3]: continue   # Nico covers it
            if r and inter(r, (0, 0, 1, 1)) and inter(r, CAPBOX): over.setdefault(f'{TL.SHOTS[i][0]} / {nm}', []).append(f)
for k, v in cut.items():
    fails.append(f'{k}: Nico tagliato in {len(v)} fotogrammi ({v[0]}-{v[-1]})')
for k, v in over.items():
    fails.append(f'{k}: testo nel mondo sotto i sottotitoli in {len(v)} fotogrammi ({v[0]}-{v[-1]})')
for k, v in face.items():
    fails.append(f'{k}: sottotitolo sul volto di Nico in {len(v)} fotogrammi ({v[0]}-{v[-1]})')
lines.append(f'Nico intero nei piani S2/S3/S6/S8/S9: {"si" if not cut else "NO"}; testo nel mondo libero dai sottotitoli: {"si" if not over else "NO"}; '
             f'volto libero dai sottotitoli: {"si" if not face else "NO"}')
small = []
for i_ in (1, 2, 5, 7, 8):
    f0, f1 = math.ceil(TL.SHOT_T[i_] * TL.FPS - 1e-9), min(TL.FRAMES, math.ceil(TL.SHOT_T[i_ + 1] * TL.FPS - 1e-9))
    hmin = min(b[3] - b[1] for b in (TL.nico_box(f) for f in range(f0, f1)) if b)
    if hmin < 0.22: fails.append(f'{TL.SHOTS[i_][0]}: Nico alto solo {hmin * 100:.0f}% del fotogramma (minimo 22%)')
    small.append(f'{TL.SHOTS[i_][0][:3].strip()} {hmin * 100:.0f}%')
lines.append('altezza minima di Nico nei piani medi/larghi: ' + ', '.join(small))
caps = TL.captions(); prev = 0.0
for (txt, t0, t1, _) in caps:
    if t0 - prev > 1.5: fails.append(f'buco di {t0 - prev:.1f} s senza sottotitolo prima di "{txt}"')
    if len(txt.split()) > 2: fails.append(f'sottotitolo di piu\' di 2 parole: {txt}')
    prev = t1
lines.append(f'sottotitoli: {len(caps)} gruppi, max 2 parole; hook entro 2 s: "{caps[0][0]}" a {caps[0][1]:.2f} s')
lines.append('ESITO: ' + ('OK' if not fails else 'FALLITO: ' + '; '.join(fails)))
rep = '\n'.join(lines); print(rep)
if len(sys.argv) > 1: open(sys.argv[1], 'w').write(rep + '\n')
sys.exit(1 if fails else 0)
