#!/usr/bin/env python3
"""Build Dave's cut-out rig from an AI puppet kit + its face edits (all from vidiq_image_generate, same sheet geometry).
  python3 rig_prep.py <gen_dir> <out_dir>
gen_dir must hold vq_kit_neutral.jpg and vq_kit_{ah,oo,ee,blink,terrified}.jpg (edits of the neutral kit).
Writes out_dir/{head,torso,uarm,farm,thigh,shin,shoe}.png, face_<v>.png patches (same size as head.png) and rig.json
(pivots in each piece's own pixels). Pieces are cut with cutout.py's flood fill (no ML model).
"""
import json, os, sys
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cutout import bg_mask

G, O = sys.argv[1], sys.argv[2]; os.makedirs(O, exist_ok=True)
neu = cv2.imread(os.path.join(G, 'vq_kit_neutral.jpg'))
fg = (~bg_mask(neu, 38)).astype(np.uint8)
fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))

def piece(x, y, w, h, img=neu, m=None):
    mm = (fg if m is None else m)[y:y + h, x:x + w].copy() * 255
    n, lbl, st, _ = cv2.connectedComponentsWithStats(mm, 8)
    k = 1 + int(np.argmax(st[1:, 4]))
    mm = (lbl == k).astype(np.uint8) * 255
    cnts, _ = cv2.findContours(mm, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    mm = np.zeros_like(mm); cv2.drawContours(mm, cnts, -1, 255, -1)
    return img[y:y + h, x:x + w].copy(), mm

def save(name, rgb, a):
    a = cv2.GaussianBlur(a, (3, 3), 0)
    cv2.imwrite(os.path.join(O, name + '.png'), np.dstack([rgb, a]))

# boxes in kit pixels (from cutout.py pieces.json of the neutral kit), padded
HEAD = (100, 28, 520, 590); TORSO = (135, 645, 465, 728); ARM = (682, 846, 376, 510); THIGH = (1118, 278, 268, 508); LEG = (1140, 848, 330, 560)

h_rgb, h_a = piece(*HEAD); save('head', h_rgb, h_a)
t_rgb, t_a = piece(*TORSO)
# paint out the arm-hole ellipse (the arm covers the shoulder): dark pixels inside its box -> hoodie yellow
yel = np.median(t_rgb[(t_a > 0) & (t_rgb[:, :, 2] > 180)], 0)
x0, y0, x1, y1 = 45, 160, 180, 400
sub = t_rgb[y0:y1, x0:x1]; dark = sub.sum(2) < np.array(yel).sum() - 60
sub[dark] = yel; save('torso', t_rgb, t_a)

a_rgb, a_a = piece(*ARM)
# split the arm at the elbow: upper = above the elbow circle, with an ink arc drawn on the cut; forearm = the rest + overlap
E = (101, 236); R = 70   # elbow centre (piece px), cap radius
yy, xx = np.mgrid[:a_a.shape[0], :a_a.shape[1]]
disk = (xx - E[0]) ** 2 + (yy - E[1]) ** 2 <= R * R
up = (a_a > 0) & ((yy < E[1]) | disk)
ink = np.median(a_rgb[(a_a > 0) & (a_rgb.sum(2) < 150)], 0)
u_rgb = a_rgb.copy(); u_a = up.astype(np.uint8) * 255
ring = up & (((xx - E[0]) ** 2 + (yy - E[1]) ** 2) >= (R - 7) ** 2) & (yy > E[1])
u_rgb[ring] = ink
save('uarm', u_rgb, u_a)
fo = (a_a > 0) & (yy > E[1] - 40)
save('farm', a_rgb, fo.astype(np.uint8) * 255)

th_rgb, th_a = piece(*THIGH)
# knee: drop the flat ink line at the bottom of the thigh and round it; the thigh is drawn OVER the shin top
yy, xx = np.mgrid[:th_a.shape[0], :th_a.shape[1]]
KN = (128, 452)
th_a = (th_a > 0) & ((yy < KN[1]) | (((xx - KN[0]) ** 2 + (yy - KN[1]) ** 2) < 112 ** 2)) & (yy < 478)
save('thigh', th_rgb, th_a.astype(np.uint8) * 255)
l_rgb, l_a = piece(*LEG)
hsv = cv2.cvtColor(l_rgb, cv2.COLOR_BGR2HSV)
blue = (hsv[:, :, 0] > 95) & (hsv[:, :, 0] < 130) & (hsv[:, :, 1] > 60)
yy, xx = np.mgrid[:l_a.shape[0], :l_a.shape[1]]
ANK_Y = 418
shoe = (l_a > 0) & (yy > ANK_Y - 40) & ~(blue & (yy < ANK_Y + 30))
shoe = cv2.morphologyEx(shoe.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)) > 0
n, lbl, st, _ = cv2.connectedComponentsWithStats(shoe.astype(np.uint8), 8)
shoe = lbl == (1 + int(np.argmax(st[1:, 4])))
bd = cv2.dilate(blue.astype(np.uint8), np.ones((11, 11), np.uint8)) > 0
shin = (l_a > 0) & ((yy < ANK_Y - 40) | bd)
save('shoe', l_rgb, (shoe | ((l_a > 0) & (yy > ANK_Y + 25))).astype(np.uint8) * 255)
save('shin', l_rgb, shin.astype(np.uint8) * 255)

# face patches: pixels of each edit that differ from the neutral head, inside the face area, dilated
hx, hy, hw, hh = HEAD
for v in ['ah', 'oo', 'ee', 'blink', 'terrified']:
    img = cv2.imread(os.path.join(G, f'vq_kit_{v}.jpg'))
    vfg = (~bg_mask(img, 38)).astype(np.uint8)
    hv = img[hy:hy + hh, hx:hx + hw]; mv = vfg[hy:hy + hh, hx:hx + hw]
    d = cv2.GaussianBlur(np.abs(hv.astype(np.int16) - h_rgb.astype(np.int16)).sum(2).astype(np.float32), (9, 9), 0)
    m = (d > 60).astype(np.uint8)
    m[:, :300] = 0; m[:120] = 0          # face only (right part of the head), never hair at the back
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))
    n, lbl, st, _ = cv2.connectedComponentsWithStats(m, 8)
    keep = np.zeros_like(m)
    for i in range(1, n):
        if st[i, 4] > 600: keep[lbl == i] = 1
    keep = cv2.dilate(keep, np.ones((15, 15), np.uint8))
    a = ((keep > 0) & ((mv > 0) | (h_a > 0))).astype(np.uint8) * 255
    a = cv2.GaussianBlur(a, (7, 7), 0)
    # where the edit is background but the neutral head is not (jaw moved up), paint background-less: keep head
    out = hv.copy(); bgv = mv == 0
    out[bgv & (h_a > 0)] = h_rgb[bgv & (h_a > 0)]
    cv2.imwrite(os.path.join(O, f'face_{v}.png'), np.dstack([out, a]))
    print(v, 'patch px', int((a > 128).sum()))

rig = {
  'units': 'kit px', 'kitScale': 1.0,
  'head': {'size': [hw, hh], 'neck': [370, 560]},
  'torso': {'size': [TORSO[2], TORSO[3]], 'neck': [345, 120], 'shoulder': [150, 250], 'hip': [250, 650]},
  'uarm': {'size': [ARM[2], ARM[3]], 'shoulder': [91, 66], 'elbow': list(E)},
  'farm': {'size': [ARM[2], ARM[3]], 'elbow': list(E)},
  'thigh': {'size': [THIGH[2], THIGH[3]], 'hip': [130, 70], 'knee': [128, 470]},
  'shin': {'size': [LEG[2], LEG[3]], 'knee': [112, 30], 'ankle': [100, ANK_Y]},
  'shoe': {'size': [LEG[2], LEG[3]], 'ankle': [100, ANK_Y], 'heel': [18, 540], 'toe': [320, 535]},
}
json.dump(rig, open(os.path.join(O, 'rig.json'), 'w'), indent=1)
print('ok')
