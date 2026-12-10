"""Automatic direction check of an EPISODE (EPISODE=<slug>, no Blender): python3 ep_check.py [report.txt]
Rules from shots.json 'rules' (defaults: 22-28 shots, max 3.3 s per shot, characters >= 22% of the frame height where 'full').
FAIL if: shot count outside the range, a shot longer than max, a frame where the camera does not move, two consecutive shots
at the same scale, a missing required shot type (macro / pov / ecu|cu / light flash), a character listed in 'full' cut by the
frame edge or smaller than min_char_h, a caption over a face or over text inside the world (signs, clock, band screen),
a gap > 1.5 s without a caption while the voice speaks, a caption longer than 2 words.
Also prints: number of shots, mean shot length, scale changes."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src'))
if not os.environ.get('EPISODE'): print('ERRORE: manca EPISODE=<slug>'); sys.exit(2)
import reel_timeline as TL


def sub(a, b): return tuple(x - y for x, y in zip(a, b))
def norm(a): return math.sqrt(sum(x * x for x in a))
def unit(a): n = norm(a) or 1; return tuple(x / n for x in a)


def motion(c0, c1):
    d0, d1 = unit(sub(c0['tgt'], c0['pos'])), unit(sub(c1['tgt'], c1['pos']))
    aim = math.degrees(math.acos(max(-1, min(1, sum(x * y for x, y in zip(d0, d1))))))
    dist = norm(sub(c0['tgt'], c0['pos'])) or 1
    trans = math.degrees(norm(sub(c1['pos'], c0['pos'])) / dist)
    zoom = abs(c1['lens'] - c0['lens']) / c0['lens'] * 30
    return aim + trans + abs(c1['roll'] - c0['roll']) + zoom


R = TL.SPEC.get('rules', {})
NMIN, NMAX = R.get('shots', [22, 28]); MAXS = R.get('max_shot_s', 3.3); MINH = R.get('min_char_h', 0.22)
lines, fails = [], []
n = len(TL.SHOTS)
if not NMIN <= n <= NMAX: fails.append(f'{n} inquadrature (servono {NMIN}-{NMAX})')
LAYOUT = TL.caption_layout()


def capbox(t):
    for (_, t0, t1, _, y) in LAYOUT:
        if t0 <= t < t1: return (TL.CAP_X[0], y - TL.CAP_HALF_H - 0.01, TL.CAP_X[1], y + TL.CAP_HALF_H + 0.01)
    return None


def inter(a, b): return a and b and a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


durs = []
for i, (name, scale, t0) in enumerate(TL.SHOTS):
    f0, f1 = TL.shot_frames(i)
    cams = [TL.cam(f) for f in range(f0, f1)]
    ms = [motion(cams[j], cams[j + 1]) for j in range(len(cams) - 1)]
    dur = TL.SHOT_T[i + 1] - TL.SHOT_T[i]; durs.append(dur)
    still = sum(1 for m in ms if m < 0.05)
    hs = {}
    cut, face, over = [], [], []
    for f in range(f0, f1):
        cb = capbox(f / TL.FPS)
        for c in TL.characters(f):
            b = TL.char_box(f, c)
            if c['name'] in TL.SHOT_SPECS[i].get('full', []):
                if b is None or b[0] < 0 or b[2] > 1 or b[1] < 0 or b[3] > 1: cut.append((f, c['name']))
                elif b: hs[c['name']] = min(hs.get(c['name'], 9), b[3] - b[1])
            fb = TL.char_face_box(f, c)
            if cb and fb and inter(fb, cb) and TL.flash(f / TL.FPS) < 0.5: face.append((f, c['name']))
        if cb and TL.flash(f / TL.FPS) < 0.5:
            for nm, b in TL.text_boxes(f):
                if inter(b, cb) and inter(b, (0, 0, 1, 1)): over.append((f, nm))
    hs_txt = ', '.join(f'{k} {v * 100:.0f}%' for k, v in hs.items())
    lines.append(f'{name[:52]:52s} {scale:6s} {TL.SHOT_T[i]:5.2f}-{TL.SHOT_T[i + 1]:5.2f}s ({dur:.2f}s) moto {sum(ms):6.1f} gradi, '
                 f'min/fot {min(ms) if ms else 0:.3f}, fermi {still}{"; altezza " + hs_txt if hs_txt else ""}')
    if still: fails.append(f'{name[:3]}: {still} fotogrammi con camera ferma')
    if dur > MAXS: fails.append(f'{name[:3]}: dura {dur:.2f} s (> {MAXS} s)')
    if i and TL.SHOTS[i - 1][1] == scale: fails.append(f'{name[:3]}: stessa scala della precedente ({scale})')
    for k, v in hs.items():
        if v < MINH: fails.append(f'{name[:3]}: {k} alto solo {v * 100:.0f}% (minimo {MINH * 100:.0f}%)')
    if cut: fails.append(f'{name[:3]}: personaggio tagliato in {len(cut)} fotogrammi ({cut[0][1]} f{cut[0][0]})')
    if face: fails.append(f'{name[:3]}: sottotitolo sul volto in {len(face)} fotogrammi ({face[0][1]} f{face[0][0]})')
    if over: fails.append(f'{name[:3]}: sottotitolo sul testo nel mondo in {len(over)} fotogrammi ({over[0][1]} f{over[0][0]})')
scales = [s[1] for s in TL.SHOTS]
for need in R.get('need', ['macro', 'pov', 'ecu|cu', 'flash']):
    ok = bool(TL.SPEC.get('flashes')) if need == 'flash' else any(s in need.split('|') for s in scales)
    if not ok: fails.append(f'manca: {need}')
caps = TL.captions(); prev = 0.0
for (txt, t0, t1, _) in caps:
    if t0 - prev > 1.5 and t0 < TL.SPEECH_END: fails.append(f'buco di {t0 - prev:.1f} s senza sottotitolo prima di "{txt}"')
    if len(txt.split()) > 2: fails.append(f'sottotitolo di piu\' di 2 parole: {txt}')
    prev = t1
chg = sum(1 for a, b in zip(scales, scales[1:]) if a != b)
lines.append(f'inquadrature {n}, durata media {sum(durs) / n:.2f} s (min {min(durs):.2f}, max {max(durs):.2f}), cambi di scala {chg}/{n - 1}; '
             f'video {TL.FRAMES / TL.FPS:.2f} s = {TL.FRAMES} fotogrammi')
lines.append(f'sottotitoli: {len(caps)} gruppi, max 2 parole; hook entro 2 s: "{caps[0][0]}" a {caps[0][1]:.2f} s')
lines.append('ESITO: ' + ('OK' if not fails else 'FALLITO: ' + '; '.join(fails)))
rep = '\n'.join(lines); print(rep)
if len(sys.argv) > 1: open(sys.argv[1], 'w').write(rep + '\n')
sys.exit(1 if fails else 0)
