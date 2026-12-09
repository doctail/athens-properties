"""Sound on the picture's clock, all synthesized (no downloads, no paid tools).
python sound.py SOUND_KIT_PY OUTDIR -> OUTDIR/hits.json, sfx_kit.wav, mix.wav (48 kHz stereo; loudness set in pipeline.sh)
- music: a light plucked "stroll" at 90 BPM, eighth notes = Nico's steps (0.333 s); it ducks on the whoosh, stops
  dead on the bonk, then a bright major stinger and a happy outro on the wave
- SFX: soft steps on the path, paper-plane whoosh (filtered noise sweep), cartoon bonk (wood block + pitch drop +
  tiny bird tweets), word pops and the turn whoosh from sound_kit.py, birdsong/park bed."""
import json, os, subprocess, sys, wave
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import timeline as TL
KIT, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
SR = 48000; N = int(TL.FRAMES / TL.FPS * SR)
h = TL.hits()
json.dump(h, open(os.path.join(OUT, 'hits.json'), 'w'), indent=1)
kit_hits = dict(fps=h['fps'], frames=h['frames'], hits=[x for x in h['hits'] if x['name'] in ('pop word', 'whoosh turn')])
for x in kit_hits['hits']:
    if 'whoosh' in x['name']: x['sound'] = 'whoosh'
json.dump(kit_hits, open(os.path.join(OUT, 'kit_hits.json'), 'w'))
subprocess.run([sys.executable, KIT, '--hits', os.path.join(OUT, 'kit_hits.json'), '--out', os.path.join(OUT, 'sfx_kit.wav'),
                '--tone', 'none', '--force', '--seed', '9'], check=True, stdout=subprocess.DEVNULL)
with wave.open(os.path.join(OUT, 'sfx_kit.wav')) as w:
    kit = np.frombuffer(w.readframes(w.getnframes()), '<i2').reshape(-1, 2).astype(np.float32) / 32767
mix = np.zeros((N, 2), np.float32); mix[:min(N, len(kit))] += kit[:N] * 0.9
rng = np.random.default_rng(3)


def add(sig, start_s, gain=1.0, pan=0.0):
    s = int(start_s * SR)
    if s >= N: return
    e = min(N, s + len(sig)); sig = np.asarray(sig[:e - s], np.float32) * gain
    l, r = np.cos((pan + 1) * np.pi / 4) * 1.414, np.sin((pan + 1) * np.pi / 4) * 1.414
    mix[s:e, 0] += sig * l; mix[s:e, 1] += sig * r


def env(n, a, d):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)


def bandnoise(n, lo, hi):
    x = rng.standard_normal(n); X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1 / SR)
    X *= ((f > lo) & (f < hi)); y = np.fft.irfft(X, n); return y / (np.abs(y).max() + 1e-9)


# ---------------------------------------------------------------- music: plucked stroll, 90 BPM eighths (= the steps)
BEAT = 60 / 90
scale = [261.63, 293.66, 329.63, 392.00, 440.00, 523.25]        # C major pentatonic
riff = [0, 2, 4, 2, 3, 2, 1, 2, 0, 2, 4, 5, 4, 3, 2, 1]
bass = [130.81, 130.81, 110.0, 98.0]


def pluck(f, dur=0.32, bright=1.0):
    n = int(dur * SR); t = np.arange(n) / SR
    y = (np.sin(2 * np.pi * f * t) + 0.35 * bright * np.sin(4 * np.pi * f * t) + 0.12 * bright * np.sin(6 * np.pi * f * t))
    return y * env(n, 0.003, 0.11)


t_cut = TL.T_HIT - 0.02
k = 0; tt = 0.0
while tt < t_cut:
    duck = 0.45 if tt > TL.T_LOOK else 1.0
    add(pluck(scale[riff[k % 16]] * 2, 0.3), tt, 0.10 * duck, 0.25)
    if k % 2 == 0:
        add(pluck(bass[(k // 8) % 4], 0.5, 0.4), tt, 0.13 * duck, -0.2)
    if k % 4 == 2:   # soft shaker on the off-beat
        n = int(0.06 * SR); add(bandnoise(n, 5000, 11000) * env(n, 0.002, 0.02), tt, 0.04 * duck, 0.4)
    k += 1; tt += BEAT / 2
# happy outro from the grin: bouncy major arpeggio, then a held chord
for f in (261.63, 329.63, 392.0, 523.25):
    add(pluck(f, 1.2, 0.9), TL.T_GRIN, 0.07, 0.0)
tt = TL.T_GRIN + BEAT / 2; k = 0
arp = [523.25, 659.25, 783.99, 659.25, 587.33, 698.46, 880.0, 698.46]
while tt < TL.FRAMES / TL.FPS - 0.3:
    add(pluck(arp[k % 8], 0.3), tt, 0.09, 0.25)
    if k % 2 == 0: add(pluck([130.81, 174.61][(k // 4) % 2], 0.5, 0.4), tt, 0.12, -0.2)
    k += 1; tt += BEAT / 2

# ---------------------------------------------------------------- SFX
# park bed: very soft air + occasional bird chirps
n = N; add(bandnoise(n, 150, 1200) * 0.5, 0.0, 0.04, 0.0)


def chirp(f0, f1, dur):
    n = int(dur * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * np.cumsum(f0 + (f1 - f0) * t / dur) / SR) * np.sin(np.pi * t / dur) ** 2


for (t0, pan) in ((0.9, 0.6), (1.05, 0.6), (3.2, -0.5), (3.32, -0.5), (4.6, 0.4)):
    add(chirp(3200, 4400, 0.07), t0, 0.035, pan)
# steps: soft scuff on the sand path at every contact
for x in h['hits']:
    if x['name'] == 'step':
        n = int(0.10 * SR)
        y = bandnoise(n, 300, 3500) * env(n, 0.003, 0.03)
        add(y, x['frame'] / TL.FPS, 0.15 * rng.uniform(0.8, 1.1), rng.uniform(-0.2, 0.2))
# paper plane: a long airy whoosh that grows and pans right -> centre (band sweeps up)
d = 1.05; n = int(d * SR); t = np.arange(n) / SR
w_ = np.zeros(n)
for i, (lo, hi) in enumerate(((400, 1200), (800, 2400), (1500, 4500), (2500, 7000))):
    seg = bandnoise(n, lo, hi); w_ += seg * np.exp(-((t / d - (0.2 + 0.25 * i)) / 0.22) ** 2)
w_ *= np.minimum(1, t / 0.4) * (t / d) ** 1.2 * np.clip((d - t) / 0.18, 0, 1)   # dips just before the hit so the bonk lands clean
add(w_, TL.T_HIT - d, 0.22, 0.35)
# bonk: wood block + falling pitch "boink" + a few dizzy tweets
n = int(0.25 * SR); t = np.arange(n) / SR
wb = (np.sin(2 * np.pi * 820 * t) + 0.5 * np.sin(2 * np.pi * 1650 * t)) * env(n, 0.0008, 0.035)
add(wb, TL.T_HIT, 0.75)
n = int(0.03 * SR); add(bandnoise(n, 1500, 9000) * env(n, 0.0005, 0.006), TL.T_HIT, 0.5)   # click transient
n = int(0.45 * SR); t = np.arange(n) / SR
add(np.sin(2 * np.pi * np.cumsum(620 * np.exp(-t * 3.2) + 120) / SR) * env(n, 0.002, 0.18), TL.T_HIT + 0.01, 0.22)
for i in range(4):
    add(chirp(2600 + 300 * (i % 2), 3600, 0.09), TL.T_HIT + 0.35 + 0.14 * i, 0.05, -0.3 + 0.2 * i)
# head scratch: tiny rhythmic scritches
tc = TL.T_THINK + 0.15
while tc < TL.T_GRIN - 0.1:
    m = int(0.04 * SR); add(bandnoise(m, 3000, 8000) * env(m, 0.002, 0.012), tc, 0.05, 0.1); tc += 0.11
# grin: rising "ding" sparkle
for i, f in enumerate((1046.5, 1318.5, 1568.0)):
    n = int(0.5 * SR); t = np.arange(n) / SR
    add(np.sin(2 * np.pi * f * t) * env(n, 0.002, 0.15), TL.T_GRIN + 0.06 * i, 0.06, 0.2)
mix[:int(0.01 * SR)] *= np.linspace(0, 1, int(0.01 * SR))[:, None]; mix[-int(0.08 * SR):] *= np.linspace(1, 0, int(0.08 * SR))[:, None]
mix *= 0.89 / max(1e-6, np.abs(mix).max())
with wave.open(os.path.join(OUT, 'mix.wav'), 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype('<i2').tobytes())
print('sound ok', N / SR, 's')
