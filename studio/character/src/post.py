"""Compositing: world (upscaled) + crisp Nico layer + dust motes + bonk star + sun bloom, warm vignette, grain + captions.
python post.py --world DIR --chars DIR --out DIR [--w 1080 --h 1920] [--frames 1-264]"""
import argparse, os, sys, math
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
INK = (42, 29, 23); MUST = (233, 167, 44)


def word_img(t, size, fill=(255, 255, 255)):
    font = ImageFont.truetype(FONT, int(size * k)); st = int(size * k * 0.085)
    l, tp, r, b = font.getbbox(t, stroke_width=st)
    im = Image.new('RGBA', (r - l + 16, b - tp + 16 + int(10 * k)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((8 - l + int(5 * k), 8 - tp + int(8 * k)), t, font=font, fill=INK + (160,), stroke_width=st, stroke_fill=INK + (160,))
    d.text((8 - l, 8 - tp), t, font=font, fill=fill + (255,), stroke_width=st, stroke_fill=INK + (255,))
    return im


# captions: (text, start, centre y as share of H, size, colour, end)
CORAL = (242, 100, 90); TEAL = (42, 157, 143)
CAPS = [('MEET', 0.35, 0.200, 84, (255, 255, 255), 2.9), ('NICO', 0.55, 0.265, 170, CORAL, 2.9),
        ('WAIT...', TL.T_WORD1, 0.230, 140, (255, 255, 255), TL.T_HIT - 0.05),
        ('BONK!', TL.T_HIT, 0.215, 180, CORAL, TL.T_THINK + 0.35),
        ('HI!', TL.T_WORD3, 0.220, 200, (255, 255, 255), 99)]
IMGS = [word_img(c[0], c[3], c[4]) for c in CAPS]
XS = {i: (W - IMGS[i].width) // 2 for i in range(len(CAPS))}

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H * 0.45) / (H / 2)) ** 2)
vig = np.clip((r - 0.6) / 0.75, 0, 1) ** 1.6
burn = np.stack([1 - 0.20 * vig, 1 - 0.30 * vig, 1 - 0.30 * vig], -1)
# depth grade: the foreground grass falls off to warm violet at the bottom, like the reference's dark foreground
fg = np.clip((yy / H - 0.66) / 0.34, 0, 1) ** 1.3
burn = burn * np.stack([1 - 0.42 * fg, 1 - 0.52 * fg, 1 - 0.38 * fg], -1)

# warm floating dust motes in the low sun (2 depths), deterministic; positions are pure functions of time
rs = np.random.default_rng(12)
LAYERS = [(1.8, 14, 40, 0.35), (3.2, 22, 14, 0.45)]   # radius px, drift px/s, count, alpha
FL = [(rs.uniform(0, W, n), rs.uniform(0, H * 0.75, n), rs.uniform(0, 6.28, n)) for _, _, n, _ in LAYERS]


def motes(im, t):
    d = ImageDraw.Draw(im, 'RGBA')
    for (rad, sp, n, al), (x0, y0, ph) in zip(LAYERS, FL):
        x = (x0 + 20 * np.sin(t * 0.7 + ph) + sp * k * t) % (W + 40) - 20
        y = (y0 + 14 * np.sin(t * 0.9 + 2 * ph) - 6 * k * t) % (H + 40) - 20
        a_ = al * (0.6 + 0.4 * np.sin(t * 2.1 + 3 * ph))
        for xi, yi, ai in zip(x, y, a_):
            r_ = rad * k
            d.ellipse((xi - r_, yi - r_, xi + r_, yi + r_), fill=(255, 236, 190, int(255 * ai)))


def burst(im, t, c):
    """impact star on the bonk: radial strokes around the top of his head (found from the char layer's alpha)"""
    u = (t - TL.T_HIT) / 0.42
    if not (0 <= u < 1) or c is None: return
    al = np.asarray(c)[:, :, 3]
    ys, xs = np.nonzero(al > 128)
    if len(ys) == 0: return
    top = ys.min(); cx = xs[ys < top + 40 * k].mean()
    d = ImageDraw.Draw(im, 'RGBA')
    r0 = (40 + 70 * TL.out(u)) * k; r1 = r0 + (70 * (1 - u) + 10) * k
    for i in range(9):
        ang = math.pi * (1.05 + i / 8 * 0.9) + 0.15 * math.sin(i * 3)
        x0, y0 = cx + r0 * math.cos(ang), top + 20 * k + r0 * math.sin(ang)
        x1, y1 = cx + r1 * math.cos(ang), top + 20 * k + r1 * math.sin(ang)
        col = (255, 214, 92) if i % 2 else (242, 100, 90)
        d.line((x0, y0, x1, y1), fill=(42, 29, 23, 255), width=int(16 * k))
        d.line((x0, y0, x1, y1), fill=col + (255,), width=int(9 * k))


def frame(f):
    t = (f - 1) / TL.FPS
    im = Image.open(os.path.join(A.world, f'w_{f:04d}.png')).convert('RGB')
    if im.size != (W, H): im = im.resize((W, H), Image.LANCZOS)
    cp = os.path.join(A.chars, f'c_{f:04d}.png') if A.chars else ''
    c = None
    if cp and os.path.exists(cp):
        c = Image.open(cp).convert('RGBA')
        if c.size != (W, H): c = c.resize((W, H), Image.LANCZOS)
        im.paste(c, (0, 0), c)
    motes(im, t)
    burst(im, t, c)
    a = np.asarray(im).astype(np.float32) / 255
    lum = a.mean(-1, keepdims=True)
    br = np.clip((a - 0.86) / 0.14, 0, 1) * (lum > 0.8)
    bl = Image.fromarray((br * 255).astype(np.uint8)).resize((W // 8, H // 8), Image.BILINEAR).filter(ImageFilter.GaussianBlur(6 * k + 2)).resize((W, H), Image.BILINEAR)
    a = a + 0.14 * np.asarray(bl).astype(np.float32) / 255 * np.array([1.0, 0.85, 0.65])
    a = a * burn
    a = np.clip(a, 0, 1); a = a + 0.22 * (a - a * a) * (2 * a - 1) * 2      # gentle S-curve: more range, same mid
    a = a + np.random.default_rng(f).normal(0, 0.011, (H, W, 1)).astype(np.float32)
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    for i, (txt, T0, cy, size, col, T1) in enumerate(CAPS):
        if t < T0 or t >= T1: continue
        u = (t - T0) / 0.28
        s = 0.35 + 0.65 * TL.outback(u, 2.6) if u < 1 else 1.0
        if t > T1 - 0.2: s *= max(0.01, (T1 - t) / 0.2)
        wi = IMGS[i]
        wimg = wi.resize((max(1, int(wi.width * s)), max(1, int(wi.height * s))), Image.LANCZOS)
        cx = XS[i] + wi.width / 2
        shake = 0
        if txt == 'BONK!' and t < T0 + 0.5:
            shake = int(10 * k * math.sin(t * 70) * (1 - (t - T0) / 0.5))
        im.paste(wimg, (int(cx - wimg.width / 2 + shake), int(cy * H - wimg.height / 2)), wimg)
    im.save(os.path.join(A.out, f'p_{f:04d}.png'))


fr = [int(v) for v in A.frames.split('-')]
for f in range(fr[0], fr[-1] + 1):
    frame(f)
print('post done')
