#!/usr/bin/env python3
"""Cut-out pieces of Dave from the model sheet for the 2D walk rig (test-vox).
Upper body (head + hoodie + both arms) from the SIDE VIEW; legs and sneakers are drawn as vectors in the rig.
FRONT VIEW body + expression heads (terrified, proud, confused) for the reaction beat.
Background of the sheet is flat paper: mask = flood fill from the border on near-background pixels
(ink lines close every shape), then 1 px dilation so the edge is the ink line itself (no halo).
Output: ../project/public/dave/*.png (2x upscale, Lanczos) + manifest.json (pivot points, in piece pixels).
Usage: python3 prep.py
"""
import json, os
import numpy as np
import cv2
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SHEET = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", "assets", "dave-model-sheet.jpg"))
OUT = os.path.abspath(os.path.join(HERE, "..", "project", "public", "dave"))
os.makedirs(OUT, exist_ok=True)
S = 2  # upscale factor
im = Image.open(SHEET).convert("RGB")
BG = np.array([247, 239, 226])


def cut(box, extra=None, name=None, keep=None, tol=26):
    """box in sheet px -> RGBA at 2x with background removed. keep(xx,yy)->bool mask of region to keep (2x coords)."""
    c = im.crop(box).resize(((box[2] - box[0]) * S, (box[3] - box[1]) * S), Image.LANCZOS)
    a = np.array(c).astype(np.int32)
    d = np.sqrt(((a - BG) ** 2).sum(-1))
    near = (d < tol).astype(np.uint8)
    h, w = near.shape
    ff = np.zeros((h + 2, w + 2), np.uint8)
    flood = near.copy()
    # flood from every border pixel that is background
    seeds = [(x, 0) for x in range(w)] + [(x, h - 1) for x in range(w)] + [(0, y) for y in range(h)] + [(w - 1, y) for y in range(h)]
    reg = np.zeros((h, w), np.uint8)
    lab_n, lab = cv2.connectedComponents(near, connectivity=4)
    border_labels = set(lab[y, x] for x, y in seeds if near[y, x])
    for L in border_labels:
        reg[lab == L] = 1
    if extra:  # extra enclosed background holes to clear (2x coords of a point inside)
        for (px, py) in extra:
            L = lab[py, px]
            if near[py, px]: reg[lab == L] = 1
    fg = (1 - reg).astype(np.uint8)
    # remove specks
    n, l2, st, _ = cv2.connectedComponentsWithStats(fg, connectivity=8)
    big = np.argmax(st[1:, cv2.CC_STAT_AREA]) + 1 if n > 1 else 1
    fg = (l2 == big).astype(np.uint8)
    if keep is not None:
        yy, xx = np.mgrid[0:h, 0:w]
        fg = fg & keep(xx, yy, a).astype(np.uint8)
    # soft edge: 1 px feather on the ink line (ink stays opaque)
    alpha = cv2.GaussianBlur(fg.astype(np.float32), (3, 3), 0.6)
    alpha = np.clip(alpha * 1.15, 0, 1)
    rgba = np.dstack([a.astype(np.uint8), (alpha * 255).astype(np.uint8)])
    return rgba


def save(name, rgba):
    ys, xs = np.where(rgba[..., 3] > 8)
    x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    Image.fromarray(rgba[y0:y1, x0:x1]).save(os.path.join(OUT, name + ".png"))
    return int(x0), int(y0), int(x1 - x0), int(y1 - y0)


M = {"scale": S}
# ---------------- side view upper body. Sheet box (890,20)-(1100,540); hem of hoodie at 2x y~640.
SIDE = (890, 20, 1100, 540)


def keep_upper(xx, yy, a):
    blue = (a[..., 2] > a[..., 0] + 25) & (a[..., 2] > 80)
    return (yy < 652) & ~(blue & (yy > 600))


up = cut(SIDE, keep=keep_upper)
# clean hem: cut each column a fixed ink width below the lowest hoodie-coloured pixel (drops jeans outline stubs)
rgb = up[..., :3].astype(int)
hood = (rgb[..., 0] > 170) & (rgb[..., 1] > 110) & (rgb[..., 2] < 110) & (up[..., 3] > 200)
low = np.full(up.shape[1], -1)
for x in range(up.shape[1]):
    ys = np.where(hood[500:, x])[0]
    if len(ys): low[x] = 500 + ys.max()
from scipy.ndimage import median_filter
lowf = median_filter(low, size=9)
for x in range(up.shape[1]):
    cutat = lowf[x] + 9 if lowf[x] > 0 else 600
    up[int(cutat):, x, 3] = 0
bx = save("side_upper", up)
# pivots in 2x side-crop coords: hip (near leg top, under hem), ankle ground from the sheet
hx = [x for x in range(0, up.shape[1], 6) if lowf[x] > 0]
hem = [[int(x - bx[0]), int(lowf[x] + 5 - bx[1])] for x in hx]
hem = [p for p in hem if p[1] > max(q[1] for q in hem) - 22]
M["side_upper"] = {"hem": hem, "x": bx[0], "y": bx[1], "w": bx[2], "h": bx[3],
                   "hip": [150, 620], "eye": [268, 178], "eyeR": 13, "nose": [305, 205]}
M["side_ref"] = {"ground": 1022, "ankle": 940, "hipY": 620}

# ---------------- front view (for the reaction), full body
FRONT = (140, 20, 385, 540)
fr = cut(FRONT)
M["front"] = dict(zip(["x", "y", "w", "h"], save("front", fr)))

# expression heads (head + hood collar), sheet boxes
HEADS = {"terrified": (330, 600, 530, 860), "proud": (610, 600, 810, 860), "confused": (35, 615, 250, 860), "laughing": (1440, 610, 1640, 860)}
for k, b in HEADS.items():
    def keep_head(xx, yy, a, b=b):
        return np.ones_like(xx, bool)
    r = cut(b, tol=24)
    M["head_" + k] = dict(zip(["x", "y", "w", "h"], save("head_" + k, r)))

json.dump(M, open(os.path.join(OUT, "manifest.json"), "w"), indent=1)
print(json.dumps(M))
