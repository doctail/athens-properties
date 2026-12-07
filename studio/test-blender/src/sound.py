"""Sound on the picture's clock: sound_kit.py (whoosh, pops, wind bed) + own synth (phone buzz, birds, hammock creak).
python sound.py SOUND_KIT_PY OUTDIR  -> OUTDIR/hits.json, sfx_kit.wav, mix.wav (48 kHz stereo, peaks < -1 dB; loudness set in render.sh)"""
import json, os, subprocess, sys, wave
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import timeline as TL
KIT, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
SR = 48000; N = int(TL.FRAMES / TL.FPS * SR)
h = TL.hits()
kit_hits = dict(fps=h['fps'], frames=h['frames'], hits=[x for x in h['hits'] if 'buzz' not in x['name']])
json.dump(h, open(os.path.join(OUT, 'hits.json'), 'w'), indent=1)
json.dump(kit_hits, open(os.path.join(OUT, 'kit_hits.json'), 'w'))
subprocess.run([sys.executable, KIT, '--hits', os.path.join(OUT, 'kit_hits.json'), '--out', os.path.join(OUT, 'sfx_kit.wav'), '--tone', 'wind', '--force', '--seed', '11'], check=True, stdout=subprocess.DEVNULL)
with wave.open(os.path.join(OUT, 'sfx_kit.wav')) as w:
    kit = np.frombuffer(w.readframes(w.getnframes()), '<i2').reshape(-1, 2).astype(np.float32) / 32767
mix = np.zeros((N, 2), np.float32); mix[:min(N, len(kit))] += kit[:N]
rng = np.random.default_rng(5)
t = np.arange(N) / SR


def add(sig, start_s, gain=1.0, pan=0.0):
    s = int(start_s * SR); e = min(N, s + len(sig)); sig = sig[:e - s] * gain
    l, r = np.cos((pan + 1) * np.pi / 4) * 1.414, np.sin((pan + 1) * np.pi / 4) * 1.414
    mix[s:e, 0] += sig * l; mix[s:e, 1] += sig * r


# phone buzz: 160 Hz motor with harmonics, rattling on the chest (AM at 28 Hz), on the exact buzz windows
for a, b in ((TL.T_BUZZ[0], TL.T_BUZZ[1]), (TL.T_BUZZ[2], TL.T_BUZZ[3])):
    n = int((b - a) * SR); tt = np.arange(n) / SR
    s = np.sign(np.sin(2 * np.pi * 160 * tt)) * 0.35 + np.sin(2 * np.pi * 320 * tt) * 0.3 + np.sin(2 * np.pi * 160 * tt) * 0.5
    s *= (0.75 + 0.25 * np.sin(2 * np.pi * 28 * tt)); env = np.minimum(1, np.minimum(tt / 0.01, (b - a - tt) / 0.02))
    add((s * env).astype(np.float32), a, 0.30, 0.1)
# birds: short chirps (FM sweeps), sparse, far, panned; a pair answers after the buzz
for c0 in (0.6, 1.9, 2.3, 3.8, 4.5, 8.2, 8.5, 9.6):
    for j in range(rng.integers(2, 4)):
        n = int(0.07 * SR); tt = np.arange(n) / SR
        f = 3200 + 1800 * np.sin(np.pi * tt / 0.07) + rng.uniform(-300, 300)
        s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / 0.07) ** 2
        add(s.astype(np.float32), c0 + j * 0.11, 0.05, rng.uniform(-0.7, 0.7))
# hammock creak at each swing extreme (rope on ring): filtered noise burst with a pitch
for k in range(8):
    ts = TL.SWING_PERIOD / 4 + k * TL.SWING_PERIOD / 2
    if ts > 10.8: break
    n = int(0.22 * SR); tt = np.arange(n) / SR
    s = np.sin(2 * np.pi * (240 + 60 * tt / 0.22) * tt) * (np.sin(2 * np.pi * 37 * tt) > 0.2) * np.exp(-tt / 0.08)
    add(s.astype(np.float32), ts, 0.045, -0.3)
# the startle: hammock jolt creak, louder
n = int(0.35 * SR); tt = np.arange(n) / SR
add((np.sin(2 * np.pi * (200 + 120 * tt) * tt) * (np.sin(2 * np.pi * 45 * tt) > 0) * np.exp(-tt / 0.12)).astype(np.float32), TL.T_WIDE + 0.05, 0.08, -0.2)
mix[:int(0.01 * SR)] *= np.linspace(0, 1, int(0.01 * SR))[:, None]; mix[-int(0.05 * SR):] *= np.linspace(1, 0, int(0.05 * SR))[:, None]
mix *= 0.89 / max(1e-6, np.abs(mix).max())
with wave.open(os.path.join(OUT, 'mix.wav'), 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype('<i2').tobytes())
print('sound ok', N / SR, 's')
