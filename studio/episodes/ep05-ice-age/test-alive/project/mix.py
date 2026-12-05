#!/usr/bin/env python3
"""Sound for the 'Dave alive' scene: narration + music (ducked under the voice) + SFX synthesized in code
(timed from src/cues.json, the same file the picture reads) + wind bed, mastered to -14 LUFS / -1.5 dBTP.

Usage: python3 mix.py  ->  out/mix.wav
"""
import json, os, subprocess
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
EP = os.path.abspath(os.path.join(HERE, "..", ".."))
SR = 48000
C = json.load(open(os.path.join(HERE, "src", "cues.json")))
EV = C["ev"]
T = C["duration"]
N = int(T * SR)
rng = np.random.default_rng(42)
OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)


def load(path, start=0.0, dur=None):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(start), "-i", path]
    if dur: cmd += ["-t", str(dur)]
    cmd += ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    a = np.frombuffer(subprocess.check_output(cmd), dtype=np.float32).reshape(-1, 2)
    return a.astype(np.float64)


def env(n, a=0.002, r=0.1, curve=4.0):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / r * 1.0) if curve else np.ones(n)
    return e


def lp(x, cut):  # one-pole low-pass
    a = np.exp(-2 * np.pi * cut / SR); y = np.zeros_like(x); s = 0.0
    for i in range(len(x)): s = (1 - a) * x[i] + a * s; y[i] = s
    return y


def bp_noise(n, lo, hi):
    X = np.fft.rfft(rng.normal(0, 1, n)); f = np.fft.rfftfreq(n, 1 / SR)
    X[(f < lo) | (f > hi)] = 0
    y = np.fft.irfft(X, n); return y / (np.abs(y).max() + 1e-9)


# ---------------------------------------------------------------- SFX palette (mono, then panned centre)
def s_tick():
    n = int(0.03 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 260) + 0.4 * rng.normal(0, 1, n) * np.exp(-t * 600)


def s_ticks(length):
    # one tick each time the counter passes another 400 ft (same curve as the picture: x^1.6)
    out = np.zeros(int(length * SR) + SR // 10)
    t0, t1, pw = EV["counterStart"], EV["counterEnd"], 1.6
    if length < 1.0:  # years counter: ease-out roll -> ticks slow down
        times = [length * (1 - (1 - k / 14) ** (1 / 3)) for k in range(14)]
    else:
        times = [(t1 - t0) * (v / 10000) ** (1 / pw) for v in range(400, 10001, 400)]
    tk = s_tick()
    for i, x in enumerate(times):
        p = int(x * SR); out[p:p + len(tk)] += tk * (0.6 + 0.4 * (i % 2))
    return out


def s_boom():
    n = int(1.8 * SR); t = np.arange(n) / SR
    f = 70 * np.exp(-t * 2.2) + 38
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.6) + 0.5 * lp(rng.normal(0, 1, n), 400) * np.exp(-t * 6)


def s_whoosh():
    n = int(0.55 * SR); t = np.arange(n) / SR
    e = np.sin(np.pi * np.clip(t / 0.55, 0, 1)) ** 2
    return bp_noise(n, 300, 5000) * e


def s_slap():
    n = int(0.25 * SR); t = np.arange(n) / SR
    return lp(rng.normal(0, 1, n), 2500) * np.exp(-t * 35) + 0.6 * np.sin(2 * np.pi * 140 * t) * np.exp(-t * 30)


def s_thud():
    n = int(0.6 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * (95 * np.exp(-t * 8) + 45) * t) * np.exp(-t * 9) + 0.5 * lp(rng.normal(0, 1, n), 1200) * np.exp(-t * 40)


def s_pop():
    n = int(0.12 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * (520 + 900 * np.exp(-t * 40)) * t) * np.exp(-t * 38)


def s_scribble(length):
    n = int(length * SR); t = np.arange(n) / SR
    am = 0.5 + 0.5 * np.sin(2 * np.pi * (14 + 6 * np.sin(2 * np.pi * 1.3 * t)) * t)
    return bp_noise(n, 1800, 7000) * am * np.minimum(1, t / 0.03) * np.minimum(1, (length - t) / 0.05)


def s_chatter(length):
    # tooth clicks on every closure: picture closes the jaw at 0.0625 s into every 0.125 s cycle
    out = np.zeros(int(length * SR) + SR // 10)
    n = int(0.012 * SR); tt = np.arange(n) / SR
    k = 0
    while k * 0.125 + 0.0625 < length:
        f = 3000 + 900 * rng.random()
        click = (np.sin(2 * np.pi * f * tt) + 0.6 * rng.normal(0, 1, n)) * np.exp(-tt * 500)
        p = int((k * 0.125 + 0.0625) * SR); out[p:p + n] += click
        k += 1
    return out


def s_gust(length):
    n = int(length * SR); t = np.arange(n) / SR
    e = np.sin(np.pi * t / length) ** 1.5
    return bp_noise(n, 250, 2200) * e * (0.8 + 0.2 * np.sin(2 * np.pi * 3 * t))


def s_flap(length):
    n = int(length * SR); t = np.arange(n) / SR
    am = 0.55 + 0.45 * np.sign(np.sin(2 * np.pi * 13 * t))
    return lp(bp_noise(n, 120, 2500), 1800) * am * np.exp(-t * 1.4) * np.minimum(1, t / 0.02)


def s_drain(length):
    n = int(length * SR); t = np.arange(n) / SR
    f = 900 * np.exp(-t * 2.5) + 180
    return np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.4 * np.minimum(1, (length - t) / 0.05)


def s_beep():
    n = int(0.16 * SR); t = np.arange(n) / SR
    return np.sign(np.sin(2 * np.pi * 1320 * t)) * 0.5 * np.minimum(1, (0.16 - t) / 0.01) * np.minimum(1, t / 0.005)


def s_snap():
    n = int(0.2 * SR); t = np.arange(n) / SR
    return bp_noise(n, 800, 9000) * np.exp(-t * 40) + 0.7 * np.sin(2 * np.pi * 180 * t) * np.exp(-t * 25)


def s_puff():
    n = int(0.6 * SR); t = np.arange(n) / SR
    return bp_noise(n, 300, 3500) * np.sin(np.pi * t / 0.6) ** 2 * 0.7


def s_riser():
    n = int(1.2 * SR); t = np.arange(n) / SR
    f = 200 * 2 ** (t * 2.6)
    return (0.5 * np.sin(2 * np.pi * np.cumsum(f) / SR) + bp_noise(n, 2000, 9000) * 0.5) * (t / 1.2) ** 2


SYN = dict(ticks=s_ticks, boom=s_boom, whoosh=s_whoosh, slap=s_slap, thud=s_thud, pop=s_pop, scribble=s_scribble,
           chatter=s_chatter, gust=s_gust, flap=s_flap, drain=s_drain, beep=s_beep, snap=s_snap, puff=s_puff, riser=s_riser)


def place(buf, x, at, gain, pan=0.0):
    p = int(at * SR)
    if p >= len(buf): return
    x = x[: len(buf) - p]
    x = x / (np.abs(x).max() + 1e-9) * gain
    buf[p:p + len(x), 0] += x * (1 - max(0, pan)); buf[p:p + len(x), 1] += x * (1 + min(0, pan))


def main():
    sfx = np.zeros((N, 2))
    for c in C["sfx"]:
        at = EV[c["at"]] if "at" in c else c["t"]
        f = SYN[c["name"]]
        x = f(c["len"]) if "len" in c else f()
        if c["name"] == "riser": at = EV["title"] - 1.2
        place(sfx, x, at, c.get("gain", 0.5))
    # wind bed follows the same wind curve as the snow and streaks
    tt = np.arange(N) / SR
    wcurve = np.interp(tt, [k[0] for k in C["wind"]], [k[1] for k in C["wind"]])
    bed = np.stack([bp_noise(N, 150, 1600), bp_noise(N, 150, 1600)], 1)
    bed *= (0.035 + 0.08 * wcurve * (0.8 + 0.2 * np.sin(2 * np.pi * 0.37 * tt)))[:, None]
    # voice
    vo = load(os.path.join(EP, "audio", C["vo"]["file"]))
    voice = np.zeros((N, 2)); voice[: min(N, len(vo))] = vo[:N]
    # music, ducked by the voice envelope
    m = C["music"]
    mus = load(os.path.join(EP, "audio", "music", m["file"]), start=15.5, dur=T)
    music = np.zeros((N, 2)); music[: len(mus)] = mus[:N]
    music /= np.sqrt(np.mean(music ** 2)) + 1e-9
    music *= 10 ** (-22 / 20)
    ve = np.abs(voice).mean(1)
    k = int(0.03 * SR); ve = np.convolve(ve, np.ones(k) / k, "same")
    active = (ve > 0.01).astype(float)
    # attack 60 ms / release 350 ms smoothing of the duck
    sm = np.zeros(N); s = 0.0
    a_att, a_rel = np.exp(-1 / (0.06 * SR)), np.exp(-1 / (0.35 * SR))
    for i in range(0, N, 48):
        tgt = active[i]; a = a_att if tgt > s else a_rel
        s = tgt + (s - tgt) * a ** 48; sm[i:i + 48] = s
    duck_db = m["duck_db"] * sm
    swell = np.where(tt > EV["title"] + 0.8, 3.0, 0.0)  # music lifts under the title once the voice is done
    fade = np.clip((T - tt) / 1.2, 0, 1)
    music *= (10 ** ((duck_db + swell) / 20) * fade)[:, None]
    mix = voice * 1.0 + music + sfx * 0.22 + bed
    db = lambda x: 20 * np.log10(np.sqrt(np.mean(x[active > 0] ** 2)) + 1e-9)
    print('stems under voice (dBFS rms): voice %.1f music %.1f sfx %.1f wind %.1f' % (db(voice), db(music), db(sfx * 0.22), db(bed)))
    mix /= max(1.0, np.abs(mix).max() / 0.9)
    raw = os.path.join(OUT, "mix_raw.wav")
    write_wav(raw, mix)
    # two-pass loudnorm to -14 LUFS, -1.5 dBTP
    meas = subprocess.run(["ffmpeg", "-hide_banner", "-i", raw, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                          capture_output=True, text=True).stderr
    js = json.loads(meas[meas.rindex("{"):meas.rindex("}") + 1])
    af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}"
          f":measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true,aresample={SR}")
    subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", af, "-ar", str(SR), os.path.join(OUT, "mix.wav")])
    print("mix.wav written; input", js["input_i"], "LUFS")


def write_wav(path, x):
    import wave
    x = np.clip(x, -1, 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())


if __name__ == "__main__":
    main()
