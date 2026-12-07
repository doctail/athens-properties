#!/usr/bin/env python3
"""Mouth shapes from the voice, no ML: per video frame, loudness opens the mouth, the spectrum picks the shape.
  closed (X) when quiet; AH when loud and low/mid centroid; EE when bright (centroid high, s/t/ee); OO when dark & round.
Holds every shape >= 2 frames (no flicker), closes on silences. Reads cues.json 'vo' clips with role 'dave'.
Writes project/src/visemes.json: {fps, frames: {"<frame>": "X|A|E|O"}} for the frames inside Dave's lines.
"""
import json, os, subprocess
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); TA = os.path.dirname(HERE)
C = json.load(open(os.path.join(TA, 'project', 'src', 'cues.json'))); FPS = C['fps']; SR = 16000
out = {}
for clip in C['vo']:
    if clip['role'] != 'dave': continue
    x = np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', os.path.join(TA, 'audio', clip['file']), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']), np.float32)
    hop = SR // FPS; n = len(x) // hop
    rms = np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2)) for i in range(n)])
    cen = []
    for i in range(n):
        seg = x[max(0, i * hop - hop // 2): i * hop + hop + hop // 2]
        S = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))); f = np.fft.rfftfreq(len(seg), 1 / SR)
        cen.append(float((S * f).sum() / (S.sum() + 1e-9)))
    cen = np.array(cen); db = 20 * np.log10(rms + 1e-6); top = np.percentile(db, 95)
    voiced = db > top - 24
    med = np.median(cen[voiced]) if voiced.any() else 2000
    sm = np.convolve(db, [0.25, 0.5, 0.25], 'same')
    shapes = []
    for i in range(n):
        if not voiced[i]: s = 'X'
        elif 0 < i < n - 1 and sm[i] < sm[i - 1] - 1.5 and sm[i] <= sm[i + 1] and sm[i] < top - 6: s = 'E'   # syllable valley: half-closed
        elif cen[i] > med * 1.3: s = 'E'
        elif cen[i] < med * 0.78: s = 'O'
        elif db[i] > top - 9: s = 'A'
        else: s = 'E'
        shapes.append(s)
    # min hold 2 frames
    for i in range(1, n - 1):
        if shapes[i] != shapes[i - 1] and shapes[i] != shapes[i + 1]: shapes[i] = shapes[i - 1]
    f0 = round(clip['at'] * FPS)
    for i, s in enumerate(shapes): out[str(f0 + i)] = s
    print(clip['file'], ''.join(shapes))
json.dump({'fps': FPS, 'frames': out}, open(os.path.join(TA, 'project', 'src', 'visemes.json'), 'w'))
