#!/usr/bin/env python3
"""Cut the pieces out of an AI 'puppet kit' sheet drawn on a flat light background (no ML model needed).
The background is flood-filled from the borders (colour distance < --tol from the corner colour); everything the fill
cannot reach is a piece (the thick ink outline closes every shape). Connected pieces larger than --min px are
written as RGBA PNGs, sorted left->right, top->bottom, with a pieces.json (bbox in sheet pixels).
  python3 cutout.py sheet.jpg outdir [--tol 38] [--min 4000]
"""
import argparse, json, os
import numpy as np, cv2

def bg_mask(img, tol):
    h, w = img.shape[:2]
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32)
    ref = np.median(np.concatenate([lab[:8, :].reshape(-1, 3), lab[-8:, :].reshape(-1, 3), lab[:, :8].reshape(-1, 3), lab[:, -8:].reshape(-1, 3)]), 0)
    near = (np.linalg.norm(lab - ref, axis=2) < tol).astype(np.uint8)
    # background = near-colour region connected to the border
    n, lbl = cv2.connectedComponents(near, connectivity=4)
    border = set(np.unique(np.concatenate([lbl[0], lbl[-1], lbl[:, 0], lbl[:, -1]]))) - {0}
    bg = np.isin(lbl, list(border))
    return bg

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('sheet'); ap.add_argument('out')
    ap.add_argument('--tol', type=float, default=38); ap.add_argument('--min', type=int, default=4000)
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    img = cv2.imread(a.sheet)
    fg = (~bg_mask(img, a.tol)).astype(np.uint8)
    fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n, lbl, st, _ = cv2.connectedComponentsWithStats(fg, connectivity=8)
    pcs = []
    for i in range(1, n):
        x, y, w, h, area = st[i]
        if area < a.min: continue
        m = (lbl == i)
        # fill interior holes (pieces have no real holes)
        mm = m.astype(np.uint8) * 255
        cnts, _ = cv2.findContours(mm, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        mm = np.zeros_like(mm); cv2.drawContours(mm, cnts, -1, 255, -1)
        # 1 px feather on the outer edge only (the edge is ink, so no halo)
        alpha = cv2.GaussianBlur(mm, (3, 3), 0)
        rgba = np.dstack([img, alpha])[y:y + h, x:x + w]
        pcs.append({'bbox': [int(x), int(y), int(w), int(h)], 'area': int(area), 'rgba': rgba})
    pcs.sort(key=lambda p: (round(p['bbox'][1] / 300), p['bbox'][0]))
    meta = []
    for k, p in enumerate(pcs):
        fn = f'piece_{k:02d}.png'; cv2.imwrite(os.path.join(a.out, fn), cv2.cvtColor(p['rgba'], cv2.COLOR_BGRA2RGBA)[:, :, [2, 1, 0, 3]])
        meta.append({'file': fn, 'bbox': p['bbox'], 'area': p['area']})
    json.dump(meta, open(os.path.join(a.out, 'pieces.json'), 'w'), indent=1)
    for m in meta: print(m)

if __name__ == '__main__': main()
