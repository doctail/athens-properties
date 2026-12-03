# Taglia il foglio Flow (sfondo magenta) in pezzi PNG con alpha. uso: python3 -I split_parts.py foglio.jpg outdir
import sys, numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as ndi
src, out = sys.argv[1], sys.argv[2]
im = Image.open(src).convert('RGB'); a = np.asarray(im).astype(float)
R,G,B = a[...,0],a[...,1],a[...,2]
# distanza dal magenta (255,0,255): alpha morbido ai bordi, despill del rosa
d = np.sqrt((R-255)**2 + (G-0)**2 + (B-255)**2)
alpha = np.clip((d-70)/60, 0, 1)
fg = alpha > 0.5
fg = ndi.binary_opening(fg, iterations=2)
lab, n = ndi.label(fg)
objs = ndi.find_objects(lab)
rgba = np.dstack([a, alpha*255]).astype(np.uint8)
# despill: dove il magenta contamina, abbassa R e B verso G
spill = np.clip(1-(d/140),0,1)*(alpha>0)
for c in (0,2):
    rgba[...,c] = np.clip(rgba[...,c] - spill*(rgba[...,c]-np.minimum(rgba[...,0],rgba[...,2])*0.55), 0, 255).astype(np.uint8)
meta=[]
for i,sl in enumerate(objs):
    h = sl[0].stop-sl[0].start; w = sl[1].stop-sl[1].start
    if h*w < 4000: continue
    m = (lab[sl]==i+1)
    m = ndi.binary_fill_holes(ndi.binary_dilation(m,iterations=3))
    piece = rgba[sl].copy(); piece[...,3] = (piece[...,3]*m).astype(np.uint8)
    name = f"p{i:02d}"
    Image.fromarray(piece,'RGBA').save(f"{out}/{name}.png")
    meta.append((name, sl[1].start, sl[0].start, w, h))
for m in sorted(meta, key=lambda t:(t[2]//250,t[1])): print(*m)
