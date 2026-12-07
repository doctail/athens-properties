#!/usr/bin/env python3
"""Turn the AI-generated sheets in ../gen into the scene's layers (no ML model, colour-key cut-outs):
Dave rig (autonomia/tools/rig_prep.py), face patches split into eyes/mouth, mammoth puppet pieces, background plates.
Usage: python3 prep/assets.py
"""
import json, os, subprocess, sys
import numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); TA = os.path.dirname(HERE)
TOOLS = os.path.abspath(os.path.join(TA, '..', '..', '..', 'autonomia', 'tools'))
PUB = os.path.join(TA, 'project', 'public'); GEN = os.path.join(TA, 'gen')
R = os.path.join(PUB, 'rig'); M = os.path.join(PUB, 'mam'); B = os.path.join(PUB, 'bg')
for d in (R, M, B): os.makedirs(d, exist_ok=True)
subprocess.check_call([sys.executable, os.path.join(TOOLS, 'rig_prep.py'), GEN, R])
# hoodie: 5 pre-warped torsos, hood displaced by -2..2 units (secondary motion, picked per frame by the scene)
t = cv2.imread(os.path.join(R, 'torso.png'), cv2.IMREAD_UNCHANGED)
h, w = t.shape[:2]; yy, xx = np.mgrid[:h, :w].astype(np.float32)
c = (40.0, 60.0)  # hood centre (top-left of the torso piece)
fall = np.exp(-(((xx - c[0]) / 150) ** 2 + ((yy - c[1]) / 150) ** 2)).astype(np.float32)
for k, d in enumerate([-14, -7, 0, 7, 14]):
    mx = xx - fall * d * 0.6; my = yy - fall * d
    o = cv2.remap(t, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    cv2.imwrite(os.path.join(R, f'torso_{k}.png'), o)
# face patches -> eyes (upper) and mouth (lower) parts
SPLIT = 418
for v in ['ah', 'oo', 'ee', 'blink', 'terrified']:
    p = cv2.imread(os.path.join(R, f'face_{v}.png'), cv2.IMREAD_UNCHANGED)
    up = p.copy(); lo = p.copy()
    ramp = np.clip((np.arange(p.shape[0]) - (SPLIT - 6)) / 12.0, 0, 1)[:, None]
    up[:, :, 3] = (up[:, :, 3] * (1 - ramp)).astype(np.uint8); lo[:, :, 3] = (lo[:, :, 3] * ramp).astype(np.uint8)
    cv2.imwrite(os.path.join(R, f'eyes_{v}.png'), up); cv2.imwrite(os.path.join(R, f'mouth_{v}.png'), lo)
# mammoth kit: body, trunk, front leg, back leg
subprocess.check_call([sys.executable, os.path.join(TOOLS, 'cutout.py'), os.path.join(GEN, 'vq_mammoth_kit.jpg'), M], stdout=subprocess.DEVNULL)
for i, n in enumerate(['body', 'trunk', 'fleg', 'bleg']): os.replace(os.path.join(M, f'piece_{i:02d}.png'), os.path.join(M, n + '.png'))
# plates: mirrored copy appended so the camera can travel (seam is a mirror, continuous)
for n in ['16x9', '9x16']:
    im = cv2.imread(os.path.join(GEN, f'vq_bg_steppe_{n}.jpg'))
    cv2.imwrite(os.path.join(B, f'steppe_{n}.jpg'), np.hstack([im, im[:, ::-1]]), [cv2.IMWRITE_JPEG_QUALITY, 92])
print('assets ok')
# plate extended above (sky) and below (snow) for tall frames: edge rows averaged + blurred, so no mirror artefacts
im = cv2.imread(os.path.join(GEN, 'vq_bg_steppe_16x9.jpg')).astype(np.float32)
EXT = 700
top = cv2.GaussianBlur(np.repeat(im[:30].mean(0, keepdims=True), EXT, 0), (0, 0), 25)
bot_row = cv2.GaussianBlur(im[-60:].mean(0, keepdims=True), (0, 0), 40)
bot = np.repeat(bot_row, EXT, 0)
# keep a faint texture: reuse plate rows mirrored, mostly faded into the flat snow
mir = im[::-1][:EXT]
k = np.linspace(0.0, 0.0, EXT)[:, None, None]
bot = bot * (1 - k) + mir * k
ext = np.vstack([top, im, bot])
cv2.imwrite(os.path.join(B, 'plate_ext.jpg'), np.clip(ext, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92])
print('plate_ext', ext.shape)
