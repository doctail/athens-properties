"""Compositing: world render (upscaled) + crisp pilot layer + bloom, burnt warm vignette, grain + captions.
python post.py --world DIR --chars DIR --out DIR [--w 1080 --h 1920] [--frames 1-264]
Captions: huge white words with a black outline, one word at a time, overshoot on entry (timeline.T_WORD)."""
import argparse, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import timeline as TL

ap = argparse.ArgumentParser()
ap.add_argument('--world', required=True); ap.add_argument('--chars', default=''); ap.add_argument('--out', required=True)
ap.add_argument('--w', type=int, default=1080); ap.add_argument('--h', type=int, default=1920); ap.add_argument('--frames', default='1-264')
A = ap.parse_args()
W, H = A.w, A.h; k = W / 1080
os.makedirs(A.out, exist_ok=True)
FONT = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'
font = ImageFont.truetype(FONT, int(150 * k))
WORDS = ['COMING', 'IN']
STROKE = int(13 * k)


def word_img(t):
    l, tp, r, b = font.getbbox(t, stroke_width=STROKE)
    im = Image.new('RGBA', (r - l + 8, b - tp + 8 + int(10 * k)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    # hard drop shadow (offset, same shape) under the outline, then white fill with black outline
    d.text((4 - l + int(5 * k), 4 - tp + int(8 * k)), t, font=font, fill=(20, 12, 16, 150), stroke_width=STROKE, stroke_fill=(20, 12, 16, 150))
    d.text((4 - l, 4 - tp), t, font=font, fill=(255, 255, 255, 255), stroke_width=STROKE, stroke_fill=(12, 10, 14, 255))
    return im


WIMG = [word_img(t) for t in WORDS]
space = int(26 * k); total = sum(i.width for i in WIMG) + space
CY = int(H * 0.655)
xs = []; x = (W - total) // 2
for im in WIMG: xs.append(x); x += im.width + space

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H * 0.45) / (H / 2)) ** 2)
vig = np.clip((r - 0.55) / 0.75, 0, 1) ** 1.6
burn = np.stack([1 - 0.22 * vig, 1 - 0.32 * vig, 1 - 0.36 * vig], -1)   # edges go warm-dark, not grey


def frame(f):
    t = (f - 1) / TL.FPS
    wpath = os.path.join(A.world, f'w_{f:04d}.png')
    im = Image.open(wpath).convert('RGB')
    if im.size != (W, H): im = im.resize((W, H), Image.LANCZOS)
    if A.chars:
        cp = os.path.join(A.chars, f'c_{f:04d}.png')
        if os.path.exists(cp):
            c = Image.open(cp).convert('RGBA')
            if c.size != (W, H): c = c.resize((W, H), Image.LANCZOS)
            im.paste(c, (0, 0), c)
    a = np.asarray(im).astype(np.float32) / 255
    # bloom from the bright sky/sun
    lum = a.mean(-1, keepdims=True)
    br = np.clip((a - 0.86) / 0.14, 0, 1) * (lum > 0.8)
    bl = Image.fromarray((br * 255).astype(np.uint8)).resize((W // 8, H // 8), Image.BILINEAR).filter(ImageFilter.GaussianBlur(6 * k + 2)).resize((W, H), Image.BILINEAR)
    a = a + 0.16 * np.asarray(bl).astype(np.float32) / 255 * np.array([1.0, 0.85, 0.65])
    a = a * burn
    rng = np.random.default_rng(f)
    a = a + rng.normal(0, 0.012, (H, W, 1)).astype(np.float32)
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    # captions
    for i, (wi, T) in enumerate(zip(WIMG, TL.T_WORD)):
        if t < T: continue
        u = (t - T) / 0.30
        s = 0.35 + 0.65 * TL.outback(u, 2.6) if u < 1 else 1.0
        wimg = wi.resize((max(1, int(wi.width * s)), max(1, int(wi.height * s))), Image.LANCZOS)
        cx = xs[i] + wi.width / 2; cy = CY + int(-14 * k * TL.out(min(1, u * 1.5)) * (1 - min(1, u)))
        im.paste(wimg, (int(cx - wimg.width / 2), int(cy - wimg.height / 2)), wimg)
    im.save(os.path.join(A.out, f'p_{f:04d}.png'))


fr = [int(v) for v in A.frames.split('-')]
for f in range(fr[0], fr[-1] + 1):
    frame(f)
print('post done')
