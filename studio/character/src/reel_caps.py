"""Captions of the reel as a separate, re-runnable pass: 1-2 words on the voice, ONE size for every caption (the widest
fits 84% of the width; no shrinking of long words, no scale pop: they appear with a 3-frame fade and a small rise),
height per caption from reel_timeline.caption_layout() (never over Nico's eyes/mouth).
reel_post.py calls draw() on every frame; to change ONLY the captions, from the caption-free frames already composited
(DIR/base/b_####.png, written by reel_post.py), without touching the world render:
  python -u reel_caps.py --base OUT/base --out OUT/post [--w 1080 --h 1920] [--frames 1-240] [--jobs N]"""
import argparse, os, sys, time
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reel_timeline as TL

FONT = os.path.join(TL.ASSETS, 'InterDisplay-Black.otf')
INK = (20, 14, 12); YEL = (255, 214, 72); WHITE = (255, 255, 255)
PUNCT = {'RULE': 'RULE:', 'PRESS IT': 'PRESS IT.', 'PRESSED IT': 'PRESSED IT.', 'SILENCE': 'SILENCE...', 'IN CONFETTI': 'IN CONFETTI!',
         'ONE MILLION': 'ONE MILLION!'}
SIZE_1080 = 100            # target cap size at 1080 px wide (Instagram/TikTok read at ~6-7% of the width)
MAX_W = 0.84
_CACHE = {}


def _render(t, px, fill, W):
    font = ImageFont.truetype(FONT, px); st = max(2, int(px * 0.11)); sh = max(2, int(px * 0.07))
    l, tp, r, b = font.getbbox(t, stroke_width=st)
    im = Image.new('RGBA', (r - l + 2 * st + sh + 8, b - tp + 2 * st + sh + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    ox, oy = st + 4 - l, st + 4 - tp
    d.text((ox + sh * 0.6, oy + sh), t, font=font, fill=INK + (150,), stroke_width=st, stroke_fill=INK + (150,))
    d.text((ox, oy), t, font=font, fill=fill + (255,), stroke_width=st, stroke_fill=INK + (255,))
    return im


def layout(W, H):
    """caption images at ONE font size + their centre heights"""
    key = (W, H)
    if key in _CACHE: return _CACHE[key]
    caps = [(PUNCT.get(t, t), t0, t1, acc, y) for (t, t0, t1, acc, y) in TL.caption_layout()]
    px = int(SIZE_1080 * W / 1080)
    widest = max(_render(c[0], px, WHITE, W).width for c in caps)
    if widest > MAX_W * W: px = int(px * MAX_W * W / widest)
    imgs = [_render(c[0], px, YEL if c[3] else WHITE, W) for c in caps]
    _CACHE[key] = (caps, imgs, px)
    return _CACHE[key]


def draw(im, t):
    """paste the caption of time t (seconds) on the PIL RGB image im (in place)"""
    W, H = im.size
    caps, imgs, px = layout(W, H)
    for (txt, T0, T1, acc, y), wi in zip(caps, imgs):
        if t < T0 or t >= T1: continue
        u = min(1.0, (t - T0) * TL.FPS / 3.0 + 1 / 3)          # first frame 1/3, full from the third
        rise = int((1 - TL.out(u)) * 0.012 * H)
        a = wi
        if u < 1:
            arr = np.asarray(wi).copy(); arr[..., 3] = (arr[..., 3] * u).astype(np.uint8); a = Image.fromarray(arr)
        im.paste(a, (int(W / 2 - a.width / 2), int(y * H - a.height / 2 + rise)), a)
    return im


def parse_frames(s):
    if '-' in s and ',' not in s:
        a, b = [int(v) for v in s.split('-')]; return list(range(a, b + 1))
    return [int(v) for v in s.split(',') if v]


def _one(args):
    f, base, out = args
    im = Image.open(os.path.join(base, f'b_{f:04d}.png')).convert('RGB')
    draw(im, (f - 1) / TL.FPS).save(os.path.join(out, f'p_{f:04d}.png'), compress_level=1)
    return f


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--base', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--frames', default=f'1-{TL.FRAMES}'); ap.add_argument('--jobs', type=int, default=0)
    A = ap.parse_args()
    os.makedirs(A.out, exist_ok=True); t0 = time.time(); fs = parse_frames(A.frames)
    jobs = A.jobs or max(1, (os.cpu_count() or 2) - 1)
    import multiprocessing as mp
    with mp.get_context('fork').Pool(jobs) as pool:
        n = sum(1 for _ in pool.imap_unordered(_one, [(f, A.base, A.out) for f in fs]))
    print(f'[build] sottotitoli: {n} fotogrammi in {time.time() - t0:.1f} s', flush=True)
