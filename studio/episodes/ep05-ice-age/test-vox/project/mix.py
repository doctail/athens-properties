#!/usr/bin/env python3
"""Sound for the test-vox scene: narration (EP05 s01.mp3 excerpt) + music ducked under the voice + SFX synthesized in code.
Footsteps come from src/steps.json (the same footstep plan the picture uses) and the mammoth footfalls from the same gait
formula as src/Mammoth.tsx, so every step sound lands on the frame the foot touches the ground. Master: -14 LUFS, -1.5 dBTP.
Usage: python3 mix.py  ->  out/mix.wav
"""
import json, os, subprocess, wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
EP = os.path.abspath(os.path.join(HERE, "..", ".."))
SR = 48000
C = json.load(open(os.path.join(HERE, "src", "cues.json")))
STEPS = json.load(open(os.path.join(HERE, "src", "steps.json")))
EV, WD = C["ev"], C["words"]
T = C["duration"]
N = int(T * SR)
rng = np.random.default_rng(7)
OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)


def load(path, start=0.0, dur=None):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(start), "-i", path]
    if dur: cmd += ["-t", str(dur)]
    cmd += ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.check_output(cmd), dtype=np.float32).reshape(-1, 2).astype(np.float64)


def tt(n): return np.arange(n) / SR


def bp_noise(n, lo, hi):
    X = np.fft.rfft(rng.normal(0, 1, n)); f = np.fft.rfftfreq(n, 1 / SR)
    X[(f < lo) | (f > hi)] = 0
    y = np.fft.irfft(X, n); return y / (np.abs(y).max() + 1e-9)


def lp(x, cut):
    a = np.exp(-2 * np.pi * cut / SR); y = np.zeros_like(x); s = 0.0
    for i in range(len(x)): s = (1 - a) * x[i] + a * s; y[i] = s
    return y


# ---------------------------------------------------------------- palette
def s_type():  # typewriter key
    n = int(0.05 * SR); t = tt(n)
    return (np.sin(2 * np.pi * (1700 + 500 * rng.random()) * t) * np.exp(-t * 180) + 0.7 * rng.normal(0, 1, n) * np.exp(-t * 400))


def s_scribble(length):
    n = int(length * SR); t = tt(n)
    am = 0.5 + 0.5 * np.sin(2 * np.pi * (12 + 6 * np.sin(2 * np.pi * 1.1 * t)) * t)
    return bp_noise(n, 1500, 7000) * am * np.minimum(1, t / 0.03) * np.minimum(1, (length - t) / 0.05)


def s_marker(length):  # felt marker squeak
    n = int(length * SR); t = tt(n)
    f = 900 + 300 * np.sin(2 * np.pi * 3 * t)
    return (0.4 * np.sin(2 * np.pi * np.cumsum(f) / SR) + bp_noise(n, 2000, 6000)) * np.minimum(1, t / 0.02) * np.minimum(1, (length - t) / 0.04)


def s_whoosh(length=0.6, up=True):
    n = int(length * SR); t = tt(n)
    e = (t / length) ** 2 if up else np.sin(np.pi * t / length) ** 2
    return bp_noise(n, 250, 5000) * e * np.minimum(1, (length - t) / 0.03)


def s_stamp():
    n = int(0.5 * SR); t = tt(n)
    return np.sin(2 * np.pi * (110 * np.exp(-t * 10) + 55) * t) * np.exp(-t * 11) + 0.6 * lp(rng.normal(0, 1, n), 1500) * np.exp(-t * 45)


def s_tap():  # giant paper footstep on the map
    n = int(0.12 * SR); t = tt(n)
    return lp(rng.normal(0, 1, n), 700) * np.exp(-t * 45) + 0.5 * np.sin(2 * np.pi * 85 * t) * np.exp(-t * 35)


def s_crunch():  # snow/grass footstep: granular clicks
    n = int(0.16 * SR); out = np.zeros(n); t = tt(n)
    for k in range(26):
        p = int(rng.uniform(0, 0.1) * SR); m = int(0.004 * SR)
        out[p:p + m] += rng.normal(0, 1, m) * rng.uniform(0.3, 1)
    return lp(out, 6000) * np.exp(-t * 18) + 0.4 * np.sin(2 * np.pi * 120 * t) * np.exp(-t * 40)


def s_thump():  # mammoth footfall
    n = int(0.5 * SR); t = tt(n)
    return np.sin(2 * np.pi * (60 * np.exp(-t * 6) + 34) * t) * np.exp(-t * 8) + 0.4 * lp(rng.normal(0, 1, n), 300) * np.exp(-t * 20)


def s_pop():
    n = int(0.12 * SR); t = tt(n)
    return np.sin(2 * np.pi * (520 + 900 * np.exp(-t * 40)) * t) * np.exp(-t * 38)


def s_boop():
    n = int(0.25 * SR); t = tt(n)
    return np.sin(2 * np.pi * (300 + 250 * np.exp(-t * 25)) * t) * np.exp(-t * 14)


def s_boing():
    n = int(0.6 * SR); t = tt(n)
    f = 180 + 420 * (1 - np.exp(-t * 9)) + 40 * np.sin(2 * np.pi * 16 * t) * np.exp(-t * 4)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4.5)


def s_tremble(length):
    n = int(length * SR); t = tt(n)
    return np.sin(2 * np.pi * 340 * t + 3 * np.sin(2 * np.pi * 11 * t)) * (0.5 + 0.5 * np.sin(2 * np.pi * 11 * t)) * np.minimum(1, t / 0.05) * np.minimum(1, (length - t) / 0.1)


def s_click():
    n = int(0.04 * SR); t = tt(n)
    return rng.normal(0, 1, n) * np.exp(-t * 300) + np.sin(2 * np.pi * 2600 * t) * np.exp(-t * 200)


def s_shutter():
    out = np.zeros(int(0.35 * SR))
    for at, g in ((0.0, 1.0), (0.07, 0.8)):
        c = s_click(); p = int(at * SR); out[p:p + len(c)] += c * g
    n = int(0.25 * SR); t = tt(n)
    out[int(0.02 * SR):int(0.02 * SR) + n] += bp_noise(n, 3000, 12000) * np.exp(-t * 25) * 0.4
    return out


def s_trumpet(length=1.1):
    n = int(length * SR); t = tt(n)
    f0 = np.interp(t, [0, 0.12, 0.45, length], [260, 520, 470, 330]) * (1 + 0.025 * np.sin(2 * np.pi * 7 * t))
    ph = 2 * np.pi * np.cumsum(f0) / SR
    saw = sum(np.sin(k * ph) / k for k in range(1, 14))
    X = np.fft.rfft(saw); fr = np.fft.rfftfreq(n, 1 / SR)
    X *= np.exp(-((fr - 1300) / 900) ** 2) + 0.35 * np.exp(-((fr - 2600) / 700) ** 2) + 0.15
    y = np.fft.irfft(X, n)
    env = np.minimum(1, t / 0.05) * np.minimum(1, (length - t) / 0.25)
    return (y / (np.abs(y).max() + 1e-9) + 0.15 * bp_noise(n, 800, 4000)) * env


def s_flap(length=0.25):
    n = int(length * SR); t = tt(n)
    return bp_noise(n, 300, 4000) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 18 * t))) * np.exp(-t * 8)


def s_rip(length=0.38):
    n = int(length * SR); t = tt(n)
    out = np.zeros(n)
    k = 0.0
    while k < length - 0.01:
        p = int(k * SR); m = int(0.006 * SR)
        out[p:p + m] += rng.normal(0, 1, m); k += rng.uniform(0.004, 0.012)
    return lp(out, 5000) * np.minimum(1, t / 0.02) * np.minimum(1, (length - t) / 0.06)


def s_slap():
    n = int(0.2 * SR); t = tt(n)
    return lp(rng.normal(0, 1, n), 3000) * np.exp(-t * 40) + 0.5 * np.sin(2 * np.pi * 160 * t) * np.exp(-t * 30)


def place(buf, x, at, gain, pan=0.0):
    p = int(at * SR)
    if p >= len(buf) or p < 0: return
    x = x[: len(buf) - p]
    x = x / (np.abs(x).max() + 1e-9) * gain
    buf[p:p + len(x), 0] += x * (1 - max(0, pan)); buf[p:p + len(x), 1] += x * (1 + min(0, pan))


def typed(buf, t0, nchar, gain=0.16, rate=0.04, lead=0.12):
    for k in range(nchar): place(buf, s_type(), t0 + lead + k * rate, gain * (0.8 + 0.4 * rng.random()))


def main():
    sfx = np.zeros((N, 2))
    # --- footsteps from the shared plan
    for seg in STEPS["segments"]:
        for s in seg["steps"]:
            td = s["td"]
            if td < 0 or td > T: continue
            if td < EV["cut"]:
                place(sfx, s_tap(), td, 0.30, pan=-0.1)
            else:
                g = 0.55 if seg["id"] == "w1" else 0.6
                place(sfx, s_crunch(), td, g * (0.9 + 0.2 * rng.random()), pan=-0.15 if seg["id"] == "w1" else -0.3)
    # --- big mammoth footfalls (same gait formula as Mammoth.tsx)
    stride = 2 * 0.15 * 760 / 0.72
    tm = np.arange(14.6, 17.7, 1 / 600)
    x = np.clip((tm - 14.6) / (EV["bigStop"] - 14.6), 0, 1)
    d = 1500 * (1 - (1 - x) ** 3)
    for off in (0.0, 0.25, 0.5, 0.75):
        ph = np.floor(d / stride + off)
        for i in np.where(np.diff(ph) > 0)[0]:
            at = tm[i + 1]
            if at > 15.2: place(sfx, s_thump(), at, 0.75 if off >= 0.5 else 0.55, pan=0.35)
    # --- map
    place(sfx, s_whoosh(0.8, up=False), 0.0, 0.35)
    typed(sfx, EV["title"], 16)
    typed(sfx, 1.3, 9)
    place(sfx, s_scribble(1.3), EV["iceTrace"], 0.20)
    place(sfx, s_scribble(1.4), EV["noIceHatch"], 0.14)
    place(sfx, s_marker(0.32), EV["noIceLabel"], 0.22); place(sfx, s_scribble(0.35), EV["noIceLabel"] + 0.25, 0.18)
    place(sfx, s_whoosh(0.9), EV["pullOut"] - 0.1, 0.40)
    place(sfx, s_stamp(), EV["stampAfrica"] + 0.1, 0.80); place(sfx, s_stamp(), EV["stampAsia"] + 0.1, 0.80)
    typed(sfx, EV["labelsWide"] - 1.6, 6); typed(sfx, EV["labelsWide"] - 0.8, 4); typed(sfx, EV["labelsWide"], 6)
    place(sfx, s_marker(0.22), 5.15, 0.18)
    place(sfx, s_whoosh(1.2), EV["pushIn"], 0.40)
    place(sfx, s_scribble(0.55), EV["patchCircle"], 0.24)
    place(sfx, s_marker(0.5), EV["patchLabel"], 0.20)
    place(sfx, s_whoosh(0.55), EV["dive"], 0.55)
    place(sfx, s_rip(), EV["cut"], 0.55)
    # --- steppe
    place(sfx, s_slap(), EV["listIn"] + 0.05, 0.35)
    for k, w in (("cold", 4), ("dry", 3), ("windy", 5)):
        typed(sfx, EV[k] - 0.2, w, 0.14, 0.05, 0.0)
        place(sfx, s_scribble(0.25), EV[k] + 0.15, 0.22)
    place(sfx, s_marker(0.45), EV["grassland"], 0.2)
    place(sfx, s_marker(0.6), WD["herds"] + 0.1, 0.18)
    place(sfx, s_boop(), EV["trunkTap"], 0.5)
    place(sfx, s_boing(), EV["jump"], 0.45)
    place(sfx, s_crunch(), EV["land"], 0.7)
    place(sfx, s_stamp(), EV["stamp"] + 0.1, 0.9)
    place(sfx, s_pop(), EV["insetIn"], 0.4)
    place(sfx, s_tremble(1.0), EV["insetIn"] + 0.05, 0.10)
    place(sfx, s_pop(), EV["phoneUp"], 0.35)
    place(sfx, s_shutter(), EV["flash"], 0.7)
    place(sfx, s_whoosh(0.35, up=False), EV["photoIn"], 0.35); place(sfx, s_slap(), EV["photoIn"] + 0.35, 0.35)
    place(sfx, s_trumpet(1.15), EV["trumpet"] - 0.1, 0.75, pan=0.3)
    place(sfx, s_flap(), EV["turn"], 0.4)
    # --- wind bed: soft on the map (room tone), full on the steppe, gust at 13.6
    t = tt(N)
    wcurve = np.interp(t, [0, EV["cut"] - 0.3, EV["cut"] + 0.2, 13.5, 13.85, 15.0, 16.5, T], [0.12, 0.12, 0.4, 0.45, 1.0, 0.8, 0.45, 0.4])
    bed = np.stack([bp_noise(N, 150, 1600), bp_noise(N, 150, 1600)], 1)
    bed *= (0.06 * wcurve * (0.8 + 0.2 * np.sin(2 * np.pi * 0.37 * t)))[:, None]
    # --- voice
    vo = load(os.path.join(EP, "audio", C["vo"]["file"]), start=C["vo"]["src_start"], dur=C["vo"]["src_end"] - C["vo"]["src_start"])
    voice = np.zeros((N, 2)); p = int(C["vo"]["at"] * SR)
    voice[p:p + len(vo)] = vo[: N - p]
    # --- music, ducked under the voice
    mus = load(os.path.join(EP, "audio", "music", "Science_Montage_-_Jeremy_Blake.mp3"), start=30.0, dur=T)
    music = np.zeros((N, 2)); music[: len(mus)] = mus[:N]
    music /= np.sqrt(np.mean(music ** 2)) + 1e-9
    music *= 10 ** (-24 / 20)
    ve = np.abs(voice).mean(1)
    k = int(0.03 * SR); ve = np.convolve(ve, np.ones(k) / k, "same")
    active = (ve > 0.01).astype(float)
    sm = np.zeros(N); s = 0.0
    a_att, a_rel = np.exp(-1 / (0.06 * SR)), np.exp(-1 / (0.4 * SR))
    for i in range(0, N, 48):
        tgt = active[i]; a = a_att if tgt > s else a_rel
        s = tgt + (s - tgt) * a ** 48; sm[i:i + 48] = s
    duck = -15 * sm + np.where(t > WD["voEnd"] + 0.3, 3.0, 0.0)
    fade = np.clip(t / 0.4, 0, 1) * np.clip((T - t) / 1.0, 0, 1)
    music *= (10 ** (duck / 20) * fade)[:, None]
    mix = voice + music + sfx * 0.25 + bed
    db = lambda x: 20 * np.log10(np.sqrt(np.mean(x[active > 0] ** 2)) + 1e-9)
    print('stems under voice (dBFS rms): voice %.1f music %.1f sfx %.1f wind %.1f' % (db(voice), db(music), db(sfx * 0.25), db(bed)))
    mix /= max(1.0, np.abs(mix).max() / 0.9)
    raw = os.path.join(OUT, "mix_raw.wav")
    with wave.open(raw, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
    meas = subprocess.run(["ffmpeg", "-hide_banner", "-i", raw, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                          capture_output=True, text=True).stderr
    js = json.loads(meas[meas.rindex("{"):meas.rindex("}") + 1])
    af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}"
          f":measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true,aresample={SR}")
    subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", af, "-ar", str(SR), os.path.join(OUT, "mix.wav")])
    print("mix.wav written; input", js["input_i"], "LUFS")


if __name__ == "__main__":
    main()
