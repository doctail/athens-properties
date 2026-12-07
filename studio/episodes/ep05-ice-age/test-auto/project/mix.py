#!/usr/bin/env python3
"""Sound for the test-auto scene: narrator + Dave (vsub TTS) + music ducked under the voice + SFX synthesized in code.
Footsteps come from src/steps.json (the same footstep plan the picture uses) and the mammoth footfalls from the same gait
formula as src/Mammoth.tsx, so every step sound lands on the frame the foot touches the ground. Master: -14 LUFS, -1.5 dBTP.
Usage: python3 mix.py  ->  out/mix.wav
"""
import json, os, subprocess, wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
EP = os.path.abspath(os.path.join(HERE, "..", ".."))
TA = os.path.dirname(HERE)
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


def mam_footfalls():
    # same formula as Mammoth.tsx: a foot lands when its cycle phase wraps
    M = C["mam"]; P = M["period"]; out = []
    for ph in (0.0, 0.25, 0.5, 0.75):
        for k in range(-2, 12):
            tl = M["t0"] + (k - ph + 1) * P
            if M["t0"] < tl < M["t1"] + 0.3: out.append((tl, ph >= 0.5))
    return out


def main():
    sfx = np.zeros((N, 2)); hits = []
    hit = lambda at, name: hits.append({"frame": int(round(at * C["fps"])), "name": name})
    for seg in STEPS["segments"]:
        for s in seg["steps"]:
            td = s["td"]
            if 0 <= td <= T:
                place(sfx, s_crunch(), td, (0.5 if seg["id"] != "w2" else 0.65) * (0.9 + 0.2 * rng.random()), pan=-0.2)
                hit(td, "step")
    for at, near in mam_footfalls():
        place(sfx, s_thump(), at, 0.8 if near else 0.5, pan=0.35); hit(at, "thump")
    place(sfx, s_whoosh(0.8, up=False), 0.0, 0.3)
    typed(sfx, EV["title"], 16); hit(EV["title"], "slip")
    place(sfx, s_marker(0.6), EV["patchNote"], 0.2); place(sfx, s_marker(0.5), EV["steppeNote"], 0.16)
    place(sfx, s_slap(), EV["listIn"] + 0.05, 0.35)
    for k in ("cold", "dry", "windy"):
        place(sfx, s_scribble(0.25), WD[k] + 0.05, 0.24); hit(WD[k], "check")
    place(sfx, s_marker(0.55), EV["herdNote"], 0.18)
    place(sfx, s_pop(), EV["bubble1"], 0.35); hit(EV["bubble1"], "bubble")
    place(sfx, s_stamp(), EV["stamp"] + 0.1, 0.9); hit(EV["stamp"] + 0.1, "stamp")
    place(sfx, s_trumpet(1.15), EV["trumpet"] - 0.1, 0.8, pan=0.3); hit(EV["trumpet"], "trumpet")
    place(sfx, s_boing(), EV["jump"], 0.45); hit(EV["jump"], "jump")
    place(sfx, s_crunch(), EV["land"], 0.8); hit(EV["land"], "land")
    place(sfx, s_pop(), EV["bubble2"] + 0.02, 0.3)
    place(sfx, s_flap(), EV["turn"], 0.45); hit(EV["turn"], "turn")
    place(sfx, s_whoosh(0.5), EV["turn"] + 0.3, 0.4)
    typed(sfx, EV["endSlip"], 25); hit(EV["endSlip"], "slip")
    t = np.arange(N) / SR
    g = EV["gust"]
    wcurve = np.interp(t, [0, g - 0.2, g + 0.3, g + 1.5, T], [0.4, 0.45, 1.0, 0.45, 0.4])
    bed = rng.standard_normal((N, 2))
    k = int(SR / 900); bed = np.stack([np.convolve(bed[:, c], np.ones(k) / k, "same") for c in (0, 1)], 1)
    bed -= np.stack([np.convolve(bed[:, c], np.ones(k * 8) / (k * 8), "same") for c in (0, 1)], 1)
    bed /= np.sqrt(np.mean(bed ** 2)) + 1e-9
    bed *= (0.035 * wcurve * (0.8 + 0.2 * np.sin(2 * np.pi * 0.37 * t)))[:, None]
    voice = np.zeros((N, 2))
    for clip in C["vo"]:
        vo = load(os.path.join(TA, "audio", clip["file"]))
        p = int(clip["at"] * SR); n = min(len(vo), N - p); voice[p:p + n] += vo[:n]
    mus = load(os.path.join(EP, "audio", "music", "Science_Montage_-_Jeremy_Blake.mp3"), start=30.0, dur=T)
    music = np.zeros((N, 2)); music[: len(mus)] = mus[:N]
    music /= np.sqrt(np.mean(music ** 2)) + 1e-9
    music *= 10 ** (-24 / 20)
    ve = np.abs(voice).mean(1)
    kk = int(0.03 * SR); ve = np.convolve(ve, np.ones(kk) / kk, "same")
    active = (ve > 0.01).astype(float)
    sm = np.zeros(N); s = 0.0
    a_att, a_rel = np.exp(-1 / (0.06 * SR)), np.exp(-1 / (0.4 * SR))
    for i in range(0, N, 48):
        tgt = active[i]; a = a_att if tgt > s else a_rel
        s = tgt + (s - tgt) * a ** 48; sm[i:i + 48] = s
    fade = np.clip(t / 0.4, 0, 1) * np.clip((T - t) / 1.0, 0, 1)
    music *= (10 ** (-15 * sm / 20) * fade)[:, None]
    mix = voice + music + sfx * 0.25 + bed
    db = lambda x: 20 * np.log10(np.sqrt(np.mean(x[active > 0] ** 2)) + 1e-9)
    print('under voice (dBFS rms): voice %.1f music %.1f sfx %.1f wind %.1f' % (db(voice), db(music), db(sfx * 0.25), db(bed)))
    json.dump({"fps": C["fps"], "frames": int(T * C["fps"]), "hits": sorted(hits, key=lambda h: h["frame"])}, open(os.path.join(OUT, "hits.json"), "w"))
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
