"""Sound for the reel, all synthesized here (no downloads) + the Piper voice from pod/assets/voice.wav.
python reel_sound.py OUT_WAV   (48 kHz stereo, peak-safe; loudness to -14 LUFS is done by ffmpeg loudnorm in pod_run.sh)
- music A: sneaky minor pizzicato (112 BPM) until the click, then dead silence (a cricket), a riser on "Then the whole park"
- boom: sub thump + white-noise blast + 5 cannon pops + confetti crackle + crowd cheer and claps
- music B: bright major party groove (128 BPM) with a brass-like stab on the boom; ding-ding + whoosh on the board flip
- whooshes on the cuts, scuffs on Nico's steps; the music ducks under the voice"""
import os, subprocess, sys, tempfile, wave
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reel_timeline as TL

OUT = sys.argv[1]
SR = 48000; DUR = TL.FRAMES / TL.FPS; N = int(DUR * SR)
rng = np.random.default_rng(5)
C = TL.cues()
music = np.zeros((N, 2), np.float32); sfx = np.zeros((N, 2), np.float32)


def put(buf, sig, t0, gain=1.0, pan=0.0):
    s = int(t0 * SR)
    if s >= N or s + len(sig) <= 0: return
    sig = np.asarray(sig, np.float32) * gain
    if s < 0: sig = sig[-s:]; s = 0
    e = min(N, s + len(sig)); sig = sig[:e - s]
    l, r = np.cos((pan + 1) * np.pi / 4) * 1.414, np.sin((pan + 1) * np.pi / 4) * 1.414
    buf[s:e, 0] += sig * l; buf[s:e, 1] += sig * r


def env(n, a, d):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)


def bandnoise(n, lo, hi):
    x = rng.standard_normal(n); X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1 / SR)
    X *= ((f > lo) & (f < hi)); y = np.fft.irfft(X, n); return y / (np.abs(y).max() + 1e-9)


def tone(f, dur, harm=(1, .35, .12), a=0.003, d=0.12):
    n = int(dur * SR); t = np.arange(n) / SR
    y = sum(h * np.sin(2 * np.pi * f * (i + 1) * t) for i, h in enumerate(harm))
    return y * env(n, a, d)


def saw(f, dur, a=0.01, d=0.3, nh=12):
    n = int(dur * SR); t = np.arange(n) / SR
    y = sum(np.sin(2 * np.pi * f * h * t) / h for h in range(1, nh + 1))
    return y * env(n, a, d)


def sweep(f0, f1, dur, d=None):
    n = int(dur * SR); t = np.arange(n) / SR
    fr = f0 * (f1 / f0) ** (t / dur)
    y = np.sin(2 * np.pi * np.cumsum(fr) / SR)
    return y * (env(n, 0.002, d) if d else np.ones(n))


def whoosh(dur=0.35, lo=500, hi=6000):
    n = int(dur * SR); t = np.arange(n) / SR
    y = np.zeros(n)
    for i, (a, b) in enumerate(((lo, lo * 3), (lo * 2, hi / 2), (hi / 3, hi))):
        y += bandnoise(n, a, b) * np.exp(-((t / dur - (0.3 + 0.2 * i)) / 0.22) ** 2)
    return y * np.sin(np.pi * t / dur)


# ------------------------------------------------------------------ music A: sneaky pizzicato (A minor), until the click
BEAT = 60 / 112
AM = [220.0, 261.63, 293.66, 329.63, 392.0]
mel = [0, None, 2, None, 3, 2, None, 0, 4, None, 3, None, 2, 3, 2, None]
bassA = [110.0, 110.0, 87.31, 98.0]
tt, k = 0.0, 0
while tt < C['press'] - 0.03:
    if mel[k % 16] is not None:
        put(music, tone(AM[mel[k % 16]] * 2, 0.25, d=0.07), tt, 0.16, 0.3)
    if k % 2 == 0:
        put(music, tone(bassA[(k // 8) % 4], 0.3, (1, .5, .2), d=0.09), tt, 0.26, -0.2)
    put(music, bandnoise(int(0.03 * SR), 6000, 12000) * env(int(0.03 * SR), 0.001, 0.008), tt + BEAT / 4, 0.05, 0.4)
    k += 1; tt += BEAT / 2

# ------------------------------------------------------------------ music B: party groove (C major, 128 BPM) from the boom
B2 = 60 / 128
chords = [(261.63, 329.63, 392.0), (196.0, 246.94, 392.0), (220.0, 261.63, 329.63), (174.61, 220.0, 349.23)]
bassB = [65.41, 49.0, 55.0, 43.65]
t0 = C['boom']
put(music, sum(saw(f, 1.4, 0.005, 0.5) for f in (261.63, 329.63, 392.0, 523.25)), t0, 0.10)   # brass-ish stab
i = 0; tt = t0
while tt < DUR - 0.05:
    bar = int(i // 4) % 4
    n = int(0.25 * SR); tk = np.arange(n) / SR      # kick
    put(music, np.sin(2 * np.pi * np.cumsum(150 * np.exp(-tk * 30) + 45) / SR) * env(n, 0.001, 0.09), tt, 0.55)
    if i % 2 == 1:                                    # clap on 2 and 4
        m = int(0.12 * SR); put(music, bandnoise(m, 900, 7000) * env(m, 0.001, 0.035), tt, 0.20, 0.1)
    put(music, bandnoise(int(0.04 * SR), 7000, 14000) * env(int(0.04 * SR), 0.001, 0.01), tt + B2 / 2, 0.06, -0.3)
    put(music, tone(bassB[bar], 0.4, (1, .6, .25), d=0.16), tt + B2 / 2, 0.34, -0.1)
    if i % 2 == 0:
        put(music, sum(saw(f * 2, 0.22, 0.004, 0.08, 8) for f in chords[bar]), tt + B2 / 2, 0.045, 0.25)
    i += 1; tt += B2
# ending: a held major chord on the last second
put(music, sum(tone(f, 1.4, (1, .4, .2), 0.01, 0.6) for f in (523.25, 659.25, 783.99)), DUR - 1.3, 0.06)

# ------------------------------------------------------------------ SFX
put(sfx, bandnoise(N, 150, 1100) * 0.5, 0.0, 0.035)                       # park air
for s_ in C['steps']:
    if s_ > C['stop']: break
    m = int(0.09 * SR); put(sfx, bandnoise(m, 300, 3500) * env(m, 0.003, 0.025), s_ + 0.02, 0.22, rng.uniform(-0.2, 0.2))
for c in C['cuts']:                                                        # soft whoosh on every cut
    if abs(c - C['boom']) < 0.3: continue
    w = whoosh(0.32); put(sfx, w, c - 0.20, 0.13, rng.uniform(-0.4, 0.4))
p = C['press']                                                             # the click
m = int(0.05 * SR); put(sfx, bandnoise(m, 2000, 12000) * env(m, 0.0003, 0.004), p, 0.9)
put(sfx, tone(1800, 0.06, (1, .3), 0.0005, 0.012), p, 0.35)
put(sfx, sweep(160, 70, 0.18, 0.05), p + 0.005, 0.45)
for c_t in (p + 0.65, p + 0.85, p + 1.35):                                 # a lonely cricket in the silence
    for j in range(3):
        put(sfx, tone(4300, 0.03, (1,), 0.002, 0.01), c_t + 0.05 * j, 0.07, 0.5)
th = TL.W.get('then', 4.74)                                                # riser
n = int((C['boom'] - th) * SR); tr = np.arange(n) / SR
put(sfx, bandnoise(n, 800, 9000) * (tr / tr[-1]) ** 2.5, th, 0.22)
put(sfx, sweep(180, 900, n / SR) * (tr / tr[-1]) ** 2, th, 0.08)
b = C['boom']                                                              # the boom
n = int(1.2 * SR); tb = np.arange(n) / SR
put(sfx, np.sin(2 * np.pi * np.cumsum(70 * np.exp(-tb * 2.5) + 32) / SR) * env(n, 0.002, 0.35), b, 0.9)
put(sfx, bandnoise(int(0.8 * SR), 200, 9000) * env(int(0.8 * SR), 0.001, 0.12), b, 0.55)
for j, (dt, pan) in enumerate(((0.0, 0.0), (0.04, -0.7), (0.07, 0.7), (0.11, -0.4), (0.15, 0.5))):
    m = int(0.18 * SR); put(sfx, bandnoise(m, 300, 5000) * env(m, 0.0005, 0.03), b + dt, 0.45, pan)
for j in range(220):                                                       # confetti crackle
    tj = b + 0.1 + rng.exponential(0.5)
    if tj > DUR: continue
    m = int(0.006 * SR); put(sfx, bandnoise(m, 3000, 14000) * env(m, 0.0002, 0.0015), tj, 0.10 * np.exp(-(tj - b) / 1.5), rng.uniform(-0.8, 0.8))
n = N - int((b + 0.05) * SR)                                               # crowd cheer + claps
tc = np.arange(n) / SR
cheer = bandnoise(n, 300, 3200) * (1 + 0.35 * np.sin(2 * np.pi * 3.1 * tc)) * np.minimum(1, tc / 0.25) * np.clip((DUR - b - 0.05 - tc) / 0.4, 0, 1)
put(sfx, cheer, b + 0.05, 0.13)
for j in range(int((DUR - b) * 14)):
    tj = b + 0.2 + rng.uniform(0, DUR - b - 0.3)
    m = int(0.025 * SR); put(sfx, bandnoise(m, 1000, 6000) * env(m, 0.0005, 0.006), tj, 0.07, rng.uniform(-0.9, 0.9))
f_ = C['flip']                                                             # board flip: whoosh + ding-ding
put(sfx, whoosh(0.5, 400, 5000), f_ - 0.05, 0.25, 0.2)
for j, fq in enumerate((1318.5, 1760.0)):
    put(sfx, tone(fq, 0.9, (1, .25, .1), 0.001, 0.25), f_ + 0.40 + 0.13 * j, 0.10, 0.1)
put(sfx, whoosh(0.3), b + 0.1, 0.25, -0.3)                                # the whip toward the sun

# ------------------------------------------------------------------ voice (resampled by ffmpeg), ducking, sum
tmp = tempfile.mktemp(suffix='.wav')
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', os.path.join(TL.ASSETS, 'voice.wav'), '-ar', str(SR), '-ac', '1', tmp], check=True)
with wave.open(tmp) as w_:
    vo = np.frombuffer(w_.readframes(w_.getnframes()), '<i2').astype(np.float32) / 32768
os.remove(tmp)
vo = vo[:N] / (np.abs(vo).max() + 1e-9) * 0.62
voice = np.zeros(N, np.float32); voice[:len(vo)] = vo
e_ = np.convolve(np.abs(voice), np.ones(int(0.12 * SR)) / int(0.12 * SR), 'same')
duck = 1 - 0.45 * np.clip(e_ / 0.05, 0, 1)
mix = music * duck[:, None] + sfx + voice[:, None]
mix[:int(0.01 * SR)] *= np.linspace(0, 1, int(0.01 * SR))[:, None]; mix[-int(0.15 * SR):] *= np.linspace(1, 0, int(0.15 * SR))[:, None]
mix *= 0.89 / max(1e-6, np.abs(mix).max())
with wave.open(OUT, 'wb') as w_:
    w_.setnchannels(2); w_.setsampwidth(2); w_.setframerate(SR); w_.writeframes((mix * 32767).astype('<i2').tobytes())
print(f'[build] suono: {OUT} {N / SR:.2f} s', flush=True)
