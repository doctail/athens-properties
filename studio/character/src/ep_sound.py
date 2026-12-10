"""Sound for an episode, all synthesized here (no downloads) + the Piper voice of the episode (episodes/<slug>/voice/voice.wav).
EPISODE=<slug> python ep_sound.py OUT_WAV   (48 kHz stereo, peak-safe; -14 LUFS is done by ffmpeg loudnorm in pod_run.sh)
Everything comes from shots.json: 'music' = [[time, mood], ...] (moods below), 'sfx' = [[time, name, (length)], ...],
a soft whoosh on every cut; the music ducks under the voice."""
import os, subprocess, sys, tempfile, wave
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reel_timeline as TL

OUT = sys.argv[1]
SR = 48000; DUR = TL.FRAMES / TL.FPS; N = int(DUR * SR)
rng = np.random.default_rng(7)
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
    n = max(n, 2); x = rng.standard_normal(n); X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1 / SR)
    X *= ((f > lo) & (f < hi)); y = np.fft.irfft(X, n); return y / (np.abs(y).max() + 1e-9)


def tone(f, dur, harm=(1, .35, .12), a=0.003, d=0.12):
    n = int(dur * SR); t = np.arange(n) / SR
    y = sum(h * np.sin(2 * np.pi * f * (i + 1) * t) for i, h in enumerate(harm))
    return y * env(n, a, d)


def saw(f, dur, a=0.01, d=0.3, nh=10):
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


def kick(): n = int(0.25 * SR); tk = np.arange(n) / SR; return np.sin(2 * np.pi * np.cumsum(150 * np.exp(-tk * 30) + 45) / SR) * env(n, 0.001, 0.09)
def hat(g=1.0): m = int(0.04 * SR); return bandnoise(m, 7000, 14000) * env(m, 0.001, 0.01) * g
def clap(): m = int(0.12 * SR); return bandnoise(m, 900, 7000) * env(m, 0.001, 0.035)


# ------------------------------------------------------------------ music: one generator per mood, each fills [t0, t1)
def quirky(t0, t1):          # bouncy pizzicato + tick-tock, D major, 118 BPM
    b = 60 / 118; sc = [293.66, 329.63, 369.99, 440.0, 493.88, 587.33]
    mel = [0, 2, 4, None, 3, None, 2, 0, 1, None, 3, 5, 4, None, 2, None]; bass = [146.83, 123.47, 98.0, 110.0]
    k = 0; t = t0
    while t < t1 - 0.05:
        if mel[k % 16] is not None: put(music, tone(sc[mel[k % 16]] * 2, 0.22, d=0.06), t, 0.13, 0.3)
        if k % 2 == 0: put(music, tone(bass[(k // 8) % 4], 0.3, (1, .5, .2), d=0.09), t, 0.24, -0.2)
        put(music, hat(0.8), t + b / 4, 0.05, 0.4)
        if k % 4 == 2: put(music, tone(1600, 0.04, (1,), 0.001, 0.01), t, 0.05, -0.5)
        k += 1; t += b / 2


def tense(t0, t1):           # low pulse, minor stabs, heartbeat-ish kick, 132 BPM
    b = 60 / 132; k = 0; t = t0
    while t < t1 - 0.05:
        put(music, tone(55.0, 0.2, (1, .6, .3), 0.002, 0.08), t, 0.30)
        if k % 2 == 0: put(music, kick(), t, 0.35)
        if k % 8 == 4: put(music, sum(saw(f, 0.3, 0.003, 0.09, 8) for f in (220.0, 261.63, 311.13)), t, 0.05, 0.2)
        put(music, hat(0.7), t + b / 2, 0.04, -0.3)
        k += 1; t += b / 2
    n = int((t1 - t0) * SR)                                      # a rising string-ish drone
    if n > 0:
        tr = np.arange(n) / SR; fr = 220 * (1 + 0.06 * tr / max(tr[-1], 1e-3))
        y = np.sin(2 * np.pi * np.cumsum(fr) / SR) + 0.5 * np.sin(2 * np.pi * np.cumsum(fr * 1.5) / SR)
        put(music, y * np.minimum(1, tr / 0.6) * np.clip((tr[-1] - tr) / 0.3, 0, 1), t0, 0.035)


def sad(t0, t1):             # slow piano, A minor, 70 BPM
    b = 60 / 70; ch = [(220.0, 261.63, 329.63), (174.61, 220.0, 261.63), (196.0, 246.94, 293.66)]; k = 0; t = t0
    while t < t1 - 0.1:
        c = ch[(k // 2) % 3]
        for j, f in enumerate(c): put(music, tone(f, 1.6, (1, .3, .1), 0.004, 0.7), t + 0.06 * j, 0.10)
        put(music, tone(c[0] / 2, 1.8, (1, .4), 0.004, 0.9), t, 0.16)
        k += 1; t += b


def sweet(t0, t1):           # warm major arpeggio, F major, 96 BPM
    b = 60 / 96; prog = [(174.61, 220.0, 261.63, 349.23), (130.81, 196.0, 261.63, 329.63), (146.83, 220.0, 293.66, 349.23), (116.54, 174.61, 233.08, 293.66)]
    k = 0; t = t0
    while t < t1 - 0.05:
        c = prog[(k // 8) % 4]
        put(music, tone(c[k % 4] * 2, 0.5, (1, .25, .08), 0.004, 0.25), t, 0.10, 0.25 * ((k % 2) * 2 - 1))
        if k % 8 == 0:
            put(music, sum(tone(f, 2.4, (1, .3), 0.3, 1.2) for f in c), t, 0.05)
            put(music, tone(c[0] / 2, 2.0, (1, .5), 0.01, 0.9), t, 0.20)
        k += 1; t += b / 2


def party(t0, t1):           # bright groove, C major, 128 BPM, brass stab at the start
    b = 60 / 128; chords = [(261.63, 329.63, 392.0), (196.0, 246.94, 392.0), (220.0, 261.63, 329.63), (174.61, 220.0, 349.23)]
    bass = [65.41, 49.0, 55.0, 43.65]
    put(music, sum(saw(f, 1.2, 0.005, 0.5) for f in (261.63, 329.63, 392.0, 523.25)), t0, 0.09)
    i = 0; t = t0
    while t < t1 - 0.05:
        bar = (i // 4) % 4
        put(music, kick(), t, 0.5)
        if i % 2 == 1: put(music, clap(), t, 0.18, 0.1)
        put(music, hat(), t + b / 2, 0.06, -0.3)
        put(music, tone(bass[bar], 0.4, (1, .6, .25), d=0.16), t + b / 2, 0.32, -0.1)
        if i % 2 == 0: put(music, sum(saw(f * 2, 0.22, 0.004, 0.08, 8) for f in chords[bar]), t + b / 2, 0.04, 0.25)
        i += 1; t += b


MOODS = dict(quirky=quirky, tense=tense, sad=sad, sweet=sweet, party=party)
mus = sorted(C['music']) + [(DUR, None)]
for (a, m), (b_, _) in zip(mus, mus[1:]):
    MOODS[m](a, b_)
    put(music, whoosh(0.4, 300, 4000), a - 0.25, 0.10) if a > 0.5 else None
put(music, sum(tone(f, 1.4, (1, .4, .2), 0.01, 0.6) for f in (523.25, 659.25, 783.99)), DUR - 1.4, 0.06)   # final chord


# ------------------------------------------------------------------ SFX library (name -> function(t, length))
def s_sparkle(t, L):
    for j in range(7): put(sfx, tone(1800 + 260 * j, 0.25, (1, .2), 0.001, 0.07), t + 0.045 * j, 0.07, (j % 3 - 1) * 0.5)
def s_click(t, L):
    m = int(0.05 * SR); put(sfx, bandnoise(m, 2000, 12000) * env(m, 0.0003, 0.004), t, 0.8)
    put(sfx, tone(1800, 0.06, (1, .3), 0.0005, 0.012), t, 0.3); put(sfx, sweep(160, 70, 0.18, 0.05), t + 0.005, 0.35)
def s_chime(t, L):
    for j, f in enumerate((1046.5, 1318.5, 1568.0)): put(sfx, tone(f, 0.9, (1, .25, .1), 0.001, 0.3), t + 0.09 * j, 0.10, 0.1)
def s_tick_spin(t, L):
    n = int(L * 22)
    for j in range(n): put(sfx, tone(2400, 0.02, (1,), 0.0005, 0.005), t + L * (j / n) ** 0.8, 0.10, 0.2)
def s_beep(t, L):
    for j in range(2): put(sfx, tone(2093, 0.09, (1, .2), 0.002, 0.04), t + 0.13 * j, 0.10, 0.3)
def s_yawn(t, L):
    put(sfx, sweep(320, 160, L) * np.sin(np.pi * np.arange(int(L * SR)) / (L * SR)) * 0.6 + bandnoise(int(L * SR), 300, 1500) * 0.15
        * np.sin(np.pi * np.arange(int(L * SR)) / (L * SR)), t, 0.22)
def s_snore(t, L):
    for j in range(2):
        n = int(0.6 * SR); tr = np.arange(n) / SR
        put(sfx, bandnoise(n, 80, 600) * (0.5 + 0.5 * np.sin(2 * np.pi * 28 * tr)) * np.sin(np.pi * tr / 0.6), t + 0.75 * j, 0.20)
def s_roar(t, L):
    n = int(L * SR); tr = np.arange(n) / SR
    g = (0.6 + 0.4 * np.sin(2 * np.pi * 9 * tr)) * np.minimum(1, tr / 0.06) * np.clip((L - tr) / 0.4, 0, 1)
    put(sfx, (bandnoise(n, 40, 400) + 0.6 * np.sin(2 * np.pi * np.cumsum(55 + 12 * np.sin(2 * np.pi * 3 * tr)) / SR)) * g, t, 0.45)
def s_rattle(t, L):
    for j in range(int(L * 16)):
        m = int(0.03 * SR); put(sfx, bandnoise(m, 600, 5000) * env(m, 0.0005, 0.008), t + j / 16 + rng.uniform(0, 0.02), 0.16 * (1 - j / (L * 16)), rng.uniform(-0.8, 0.8))
def s_bark(t, L):
    n = int(0.16 * SR); put(sfx, (sweep(700, 420, 0.16) * 0.7 + bandnoise(n, 500, 3000) * 0.5) * env(n, 0.004, 0.06), t, 0.30, 0.3)
def s_squeak(t, L):
    put(sfx, sweep(900, 1700, 0.18, 0.12), t, 0.16, -0.2)
def s_heartbeat(t, L):
    k = 0; tt = t
    while tt < t + L:
        for dt, g in ((0, 0.6), (0.18, 0.4)):
            n = int(0.15 * SR); tk = np.arange(n) / SR
            put(sfx, np.sin(2 * np.pi * np.cumsum(70 * np.exp(-tk * 20) + 40) / SR) * env(n, 0.002, 0.06), tt + dt, g)
        k += 1; tt += max(0.38, 0.62 - 0.05 * k)
def s_alarm(t, L):
    j = 0
    while j * 0.2 < L: put(sfx, tone(2600 if j % 2 == 0 else 2100, 0.17, (1, .5, .3), 0.002, 0.15), t + j * 0.2, 0.09, 0.2); j += 1
def s_sad_horn(t, L):
    for j, f in enumerate((392.0, 369.99, 349.23, 293.66)):
        put(sfx, saw(f / 2, 0.45 if j < 3 else 0.9, 0.02, 0.3 if j < 3 else 0.6, 6), t + 0.32 * j, 0.06)
def s_swell(t, L):
    n = int(L * SR); tr = np.arange(n) / SR
    put(sfx, bandnoise(n, 400, 6000) * (tr / max(tr[-1], 1e-3)) ** 2 * np.clip((L - tr) / 0.1, 0, 1), t, 0.10)
def s_roll(t, L):
    n = int(L * SR); put(sfx, bandnoise(n, 1500, 7000) * np.sin(np.pi * np.arange(n) / n), t, 0.10, -0.3)
def s_ding(t, L):
    put(sfx, tone(1318.5, 1.0, (1, .25, .1), 0.001, 0.35), t, 0.16); put(sfx, tone(1760.0, 1.0, (1, .25, .1), 0.001, 0.35), t + 0.12, 0.12)
def s_pop(t, L):
    m = int(0.05 * SR); put(sfx, bandnoise(m, 300, 6000) * env(m, 0.0004, 0.01), t, 0.5); put(sfx, sweep(400, 120, 0.1, 0.04), t, 0.3)
    for j in range(120):
        tj = t + 0.05 + rng.exponential(0.5)
        m = int(0.006 * SR); put(sfx, bandnoise(m, 3000, 14000) * env(m, 0.0002, 0.0015), tj, 0.08 * np.exp(-(tj - t) / 1.5), rng.uniform(-0.8, 0.8))
def s_cheer(t, L):
    n = int(L * SR); tc = np.arange(n) / SR
    put(sfx, bandnoise(n, 300, 3200) * (1 + 0.35 * np.sin(2 * np.pi * 3.1 * tc)) * np.minimum(1, tc / 0.25) * np.clip((L - tc) / 0.5, 0, 1), t, 0.10)
    for j in range(int(L * 12)):
        m = int(0.025 * SR); put(sfx, bandnoise(m, 1000, 6000) * env(m, 0.0005, 0.006), t + rng.uniform(0, L), 0.06, rng.uniform(-0.9, 0.9))


def s_coins(t, L):                 # a stream of small metallic clinks (coins landing / flying)
    n = int(L * 26)
    for j in range(n):
        tj = t + L * (j / max(1, n)) ** 0.9 + rng.uniform(0, 0.03); f0 = rng.uniform(2600, 4200)
        y = tone(f0, 0.12, (1, .6, .35, .2), 0.0005, 0.035); z = tone(f0 * 1.51, 0.1, (1,), 0.0005, 0.02) * 0.4; y[:len(z)] += z
        put(sfx, y, tj, 0.05, rng.uniform(-0.6, 0.6))
def s_register(t, L):              # drawer thunk + bell (cha-ching)
    put(sfx, sweep(180, 60, 0.15, 0.05), t, 0.35); m = int(0.06 * SR); put(sfx, bandnoise(m, 800, 5000) * env(m, 0.001, 0.02), t, 0.3)
    for j, f in enumerate((2093.0, 2637.0)): put(sfx, tone(f, 0.9, (1, .3, .15), 0.001, 0.35), t + 0.12 + 0.08 * j, 0.12)
def s_engine(t, L):                # diesel idle -> pull away
    n = int(L * SR); tr = np.arange(n) / SR
    f0 = 38 + 22 * np.clip(tr / L, 0, 1)
    sig = np.sin(2 * np.pi * np.cumsum(f0) / SR) * (0.6 + 0.4 * np.sin(2 * np.pi * f0 * 0.5 * tr)) + bandnoise(n, 60, 500) * 0.4
    put(sfx, sig * np.minimum(1, tr / 0.3) * np.clip((L - tr) / 0.6, 0, 1), t, 0.22)
def s_horn(t, L):                  # two-tone friendly honk
    for j in range(2): put(sfx, saw(311.1, 0.22, 0.01, 0.2, 8) + saw(392.0, 0.22, 0.01, 0.2, 8), t + 0.3 * j, 0.06)
def s_type(t, L):                  # keyboard taps
    n = int(L * 9)
    for j in range(n):
        m = int(0.02 * SR); put(sfx, bandnoise(m, 2500, 9000) * env(m, 0.0003, 0.006), t + j / 9 + rng.uniform(0, 0.03), 0.25, 0.2)


SFX = {k[2:]: v for k, v in globals().items() if k.startswith('s_')}
missing = sorted({nm for _, nm, _ in C['sfx'] if nm not in SFX})
if missing: print(f'[build] suono: effetti sconosciuti ignorati: {missing}', flush=True)
for t, nm, L in C['sfx']:
    if nm in SFX: SFX[nm](t, L or 1.0)
for c in C['cuts']:                                                        # soft whoosh on every cut
    put(sfx, whoosh(0.30), c - 0.18, 0.10, rng.uniform(-0.4, 0.4))
put(sfx, bandnoise(N, 150, 1100) * 0.5, 0.0, 0.02)                        # room tone

# ------------------------------------------------------------------ voice, ducking, sum
tmp = tempfile.mktemp(suffix='.wav')
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', TL.VOICE_WAV, '-ar', str(SR), '-ac', '1', tmp], check=True)
with wave.open(tmp) as w_:
    vo = np.frombuffer(w_.readframes(w_.getnframes()), '<i2').astype(np.float32) / 32768
os.remove(tmp)
vo = vo[:N] / (np.abs(vo).max() + 1e-9) * 0.62
voice = np.zeros(N, np.float32); voice[:len(vo)] = vo
e_ = np.convolve(np.abs(voice), np.ones(int(0.12 * SR)) / int(0.12 * SR), 'same')
duck = 1 - 0.5 * np.clip(e_ / 0.05, 0, 1)
mix = music * duck[:, None] + sfx * (1 - 0.25 * np.clip(e_ / 0.05, 0, 1))[:, None] + voice[:, None]
mix[:int(0.01 * SR)] *= np.linspace(0, 1, int(0.01 * SR))[:, None]; mix[-int(0.3 * SR):] *= np.linspace(1, 0, int(0.3 * SR))[:, None]
mix *= 0.89 / max(1e-6, np.abs(mix).max())
with wave.open(OUT, 'wb') as w_:
    w_.setnchannels(2); w_.setsampwidth(2); w_.setframerate(SR); w_.writeframes((mix * 32767).astype('<i2').tobytes())
print(f'[build] suono: {OUT} {N / SR:.2f} s', flush=True)
