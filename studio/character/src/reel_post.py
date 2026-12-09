"""Post for the reel: world frame (upscaled if needed) + warm dust motes + white flash on the boom + whip blur +
bloom, vignette, S-curve, grain + captions (1-2 words, white with dark outline, bottom centre, on the voice).
python -u reel_post.py --world DIR --out DIR [--w 1080 --h 1920] [--frames 1-240 | 1,21,...]"""
import argparse, os, sys, math, time
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reel_timeline as TL

ap = argparse.ArgumentParser()
ap.add_argument('--world', required=True); ap.add_argument('--out', required=True)
ap.add_argument('--w', type=int, default=1080); ap.add_argument('--h', type=int, default=1920)
ap.add_argument('--frames', default=f'1-{TL.FRAMES}')
A = ap.parse_args()
W, H = A.w, A.h; k = W / 1080
os.makedirs(A.out, exist_ok=True)
FONT = os.path.join(TL.ASSETS, 'InterDisplay-Black.otf')
INK = (20, 14, 12); YEL = (255, 214, 72)
PUNCT = {'RULE': 'RULE:', 'PRESS IT': 'PRESS IT.', 'PRESSED IT': 'PRESSED IT.', 'SILENCE': 'SILENCE...', 'IN CONFETTI': 'IN CONFETTI!',
         'ONE MILLION': 'ONE MILLION!', 'EXPLODED': 'EXPLODED'}


def word_img(t, size, fill):
    font = ImageFont.truetype(FONT, int(size * k)); st = max(2, int(size * k * 0.11))
    l, tp, r, b = font.getbbox(t, stroke_width=st)
    im = Image.new('RGBA', (r - l + 24, b - tp + 24 + int(8 * k)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((12 - l + int(4 * k), 12 - tp + int(7 * k)), t, font=font, fill=INK + (150,), stroke_width=st, stroke_fill=INK + (150,))
    d.text((12 - l, 12 - tp), t, font=font, fill=fill + (255,), stroke_width=st, stroke_fill=INK + (255,))
    if im.width > 0.9 * W:
        s = 0.9 * W / im.width; im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    return im


CAPS = [(PUNCT.get(t, t), t0, t1, acc) for (t, t0, t1, acc) in TL.captions()]
IMGS = [word_img(c[0], 104, YEL if c[3] else (255, 255, 255)) for c in CAPS]
CAP_Y = 0.79

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H * 0.45) / (H / 2)) ** 2)
vig = np.clip((r - 0.62) / 0.75, 0, 1) ** 1.6
burn = np.stack([1 - 0.22 * vig, 1 - 0.30 * vig, 1 - 0.30 * vig], -1).astype(np.float32)
rs = np.random.default_rng(12)
LAYERS = [(2.0, 14, 36, 0.30), (3.6, 22, 12, 0.40)]   # radius px, drift px/s, count, alpha
FLs = [(rs.uniform(0, W, n), rs.uniform(0, H * 0.8, n), rs.uniform(0, 6.28, n)) for _, _, n, _ in LAYERS]


def motes(im, t):
    d = ImageDraw.Draw(im, 'RGBA')
    for (rad, sp, n, al), (x0, y0, ph) in zip(LAYERS, FLs):
        x = (x0 + 20 * np.sin(t * 0.7 + ph) + sp * k * t) % (W + 40) - 20
        y = (y0 + 14 * np.sin(t * 0.9 + 2 * ph) - 6 * k * t) % (H + 40) - 20
        a_ = al * (0.6 + 0.4 * np.sin(t * 2.1 + 3 * ph))
        for xi, yi, ai in zip(x, y, a_):
            r_ = rad * k
            d.ellipse((xi - r_, yi - r_, xi + r_, yi + r_), fill=(255, 236, 190, int(255 * ai)))


def clamp01(x): return max(0.0, min(1.0, x))


def whip(a, t):
    """vertical motion blur during the whip toward the sun (S7)"""
    u = (t - TL.T_BOOM) / 0.24
    if not (0 < u < 1) or TL.shot_of(t) != 6: return a
    amt = int(60 * k * math.sin(math.pi * u))
    if amt < 2: return a
    acc = np.zeros_like(a); n = 7
    for i in range(n):
        acc += np.roll(a, int(amt * (i / (n - 1) - 0.5)), axis=0)
    return acc / n


def frame(f):
    t = (f - 1) / TL.FPS
    im = Image.open(os.path.join(A.world, f'w_{f:04d}.png')).convert('RGB')
    if im.size != (W, H): im = im.resize((W, H), Image.LANCZOS)
    motes(im, t)
    a = np.asarray(im).astype(np.float32) / 255
    a = whip(a, t)
    lum = a.mean(-1, keepdims=True)
    br = np.clip((a - 0.84) / 0.16, 0, 1) * (lum > 0.78)
    bl = Image.fromarray((br * 255).astype(np.uint8)).resize((W // 8, H // 8), Image.BILINEAR).filter(ImageFilter.GaussianBlur(6 * k + 2)).resize((W, H), Image.BILINEAR)
    a = a + 0.16 * np.asarray(bl).astype(np.float32) / 255 * np.array([1.0, 0.85, 0.65], np.float32)
    fl = TL.flash(t)
    if fl > 0:
        cx, cy = W * 0.35, H * 0.25   # the flare sits where the sun is in S7
        rad = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / (H * 0.6)
        glow = np.clip(1.25 - rad, 0, 1)[..., None] ** 1.5
        k_ = np.clip(fl * (0.55 + 0.6 * glow), 0, 1)
        a = a * (1 - k_) + k_ * np.array([1.0, 0.98, 0.93], np.float32)
    a = a * burn
    a = np.clip(a, 0, 1); a = a + 0.20 * (a - a * a) * (2 * a - 1) * 2
    a = a + np.random.default_rng(f).normal(0, 0.010, (H, W, 1)).astype(np.float32)
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    for i, (txt, T0, T1, acc) in enumerate(CAPS):
        if t < T0 or t >= T1: continue
        u = (t - T0) / 0.12
        s = 0.75 + 0.25 * TL.outback(u, 2.2) if u < 1 else 1.0
        wi = IMGS[i]
        wimg = wi.resize((max(1, int(wi.width * s)), max(1, int(wi.height * s))), Image.LANCZOS)
        im.paste(wimg, (int(W / 2 - wimg.width / 2), int(CAP_Y * H - wimg.height / 2)), wimg)
    im.save(os.path.join(A.out, f'p_{f:04d}.png'), compress_level=3)


def parse_frames(s):
    if '-' in s and ',' not in s:
        a, b = [int(v) for v in s.split('-')]; return list(range(a, b + 1))
    return [int(v) for v in s.split(',') if v]


t0 = time.time(); fs = parse_frames(A.frames)
for f in fs:
    frame(f)
print(f'[build] post: {len(fs)} fotogrammi in {time.time() - t0:.1f} s', flush=True)
