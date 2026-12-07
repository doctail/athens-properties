#!/usr/bin/env python3
"""Footstep planner for Dave's walk (shared by picture and sound).
Reads project/src/cues.json ("walk" segments), writes project/src/steps.json:
  per segment: hip track u(t) sampled at 240 Hz and the list of steps {foot, tl (lift), td (land), x0, x1}.
A foot only moves between tl and td; while planted it stays at a fixed track x, and the hip moves by the
integral of the speed: so the stride matches the ground travel by construction (no foot skating).
Usage: python3 plan.py
"""
import json, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "project", "src")
C = json.load(open(os.path.join(SRC, "cues.json")))
HZ = 240
out = {"hz": HZ, "segments": []}
for seg in C["walk"]:
    t0, t1 = seg["t0"], seg["t1"]
    ts = np.arange(t0, t1 + 1e-9, 1 / HZ)
    kt = [k[0] for k in seg["speed"]]; kv = [k[1] for k in seg["speed"]]
    # smooth (cosine) interpolation of the speed keys
    v = np.zeros_like(ts)
    for i, t in enumerate(ts):
        if t <= kt[0]: v[i] = kv[0]; continue
        if t >= kt[-1]: v[i] = kv[-1]; continue
        j = np.searchsorted(kt, t) - 1
        x = (t - kt[j]) / (kt[j + 1] - kt[j]); x = 0.5 - 0.5 * np.cos(np.pi * x)
        v[i] = kv[j] + (kv[j + 1] - kv[j]) * x
    u = np.concatenate([[0], np.cumsum((v[1:] + v[:-1]) / 2 / HZ)])
    U = lambda t: float(np.interp(t, ts, u))
    V = lambda t: float(np.interp(t, ts, v))
    P, SW = seg["period"], seg["swing"]
    stance = 2 * P - SW
    plant = {0: float(seg.get("init", [0, 0])[0]), 1: float(seg.get("init", [0, 0])[1])}
    started = V(t0) > 1
    if started:  # steady state at t0: foot 0 just landed in front, foot 1 behind (mid stance of the other)
        plant[0] = U(t0) + V(t0) * stance / 2
        plant[1] = U(t0) + V(t0) * stance / 2 - V(t0) * P
    steps = []
    foot = 1
    td = t0 + P if started else (t0 + 0.08 + SW)
    while td < t1:
        tl = td - SW
        x1 = U(td) + V(td) * stance / 2
        if abs(x1 - plant[foot]) > 14:
            steps.append({"foot": foot, "tl": round(tl, 4), "td": round(td, 4), "x0": round(plant[foot], 2), "x1": round(x1, 2)})
            plant[foot] = x1
        elif V(td) < 1 and abs(plant[0] - plant[1]) < 30 and abs(plant[1 - foot] - U(td)) < 30:
            break
        foot = 1 - foot
        td += P
    init = {"0": (steps and None) or None}
    out["segments"].append({
        "id": seg["id"], "dir": seg["dir"], "t0": t0, "t1": t1, "lift": seg["lift"], "swing": SW,
        "init": [round(U(t0) + V(t0) * stance / 2, 2) if started else float(seg.get("init", [0, 0])[0]),
                 round(U(t0) + V(t0) * stance / 2 - V(t0) * P, 2) if started else float(seg.get("init", [0, 0])[1])],
        "u": [round(x, 2) for x in u.tolist()], "steps": steps})
    print(seg["id"], "steps:", len(steps), "last land %.2f" % steps[-1]["td"], "travel %.0f" % u[-1],
          "final feet", round(plant[0]), round(plant[1]), "hip", round(u[-1]))
json.dump(out, open(os.path.join(SRC, "steps.json"), "w"))
