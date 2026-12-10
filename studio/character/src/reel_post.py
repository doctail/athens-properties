"""Post for the reel, one worker per CPU core, can follow a running render (--follow):
world frame (EXR colour + depth from reel_scene.py, or rebuilt by reprojection from the two key frames around it in a slow
shot, reel_warp.py) -> Nico composited per frame (screen-sized crop of his SVG, perspective of the camera-facing
billboard, depth test against the world, depth of field blur, soft contact shadow) -> screen-space god rays from the sun
-> depth fog (aerial perspective from the EXR depth), camera motion blur from depth (fast shots only), god rays
-> warm dust motes, white flash on the boom, whip blur, bloom, chromatic aberration, vignette, S-curve, grain
-> caption-free frame BASE/b_####.png -> captions (reel_caps.py, re-runnable alone from BASE) -> DIR/p_####.png.
python -u reel_post.py --world DIR --out DIR [--base DIR (default: OUT/../base)] [--w 1080 --h 1920] [--frames 1-240 | 1,21,...]
       [--sparse N] [--follow 1] [--jobs N] [--fog 1.0] [--mblur 1.0]"""
import argparse, io, math, os, re, sys, time
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reel_timeline as TL
import reel_warp as RW

ap = argparse.ArgumentParser()
ap.add_argument('--world', required=True); ap.add_argument('--out', required=True)
ap.add_argument('--w', type=int, default=1080); ap.add_argument('--h', type=int, default=1920)
ap.add_argument('--frames', default=f'1-{TL.FRAMES}'); ap.add_argument('--sparse', type=int, default=1)
ap.add_argument('--follow', type=int, default=0); ap.add_argument('--jobs', type=int, default=0)
ap.add_argument('--godrays', type=float, default=1.0); ap.add_argument('--fog', type=float, default=1.0)
ap.add_argument('--mblur', type=float, default=1.0); ap.add_argument('--base', default='')
A = ap.parse_args()
BASE = A.base or os.path.join(os.path.dirname(os.path.abspath(A.out)), 'base')
import reel_caps as RC
W, H = A.w, A.h; k = W / 1080
PLAN = TL.render_plan(A.sparse)
SUN_DIR = np.array([-0.22, 1.0, 0.13]); SUN_DIR /= np.linalg.norm(SUN_DIR)     # same as reel_scene.py
BW, BH, FEET = 1.5 * 700 / 900, 1.5, 0.683                                       # Nico billboard (m), as before in 3D
TINT = np.array([1.0, 0.93, 0.86], np.float32)                                   # warm multiply the billboard had
SHADOW_COL = np.array([0.105, 0.068, 0.196], np.float32)                         # #5B4A7A linear, contact shadow


yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H * 0.45) / (H / 2)) ** 2)
vig = np.clip((r - 0.62) / 0.75, 0, 1) ** 1.6
burn = np.stack([1 - 0.22 * vig, 1 - 0.30 * vig, 1 - 0.30 * vig], -1).astype(np.float32)
del r, vig
rs = np.random.default_rng(12)
LAYERS = [(2.0, 14, 36, 0.30), (3.6, 22, 12, 0.40)]   # radius px, drift px/s, count, alpha
FLs = [(rs.uniform(0, W, n), rs.uniform(0, H * 0.8, n), rs.uniform(0, 6.28, n)) for _, _, n, _ in LAYERS]


# ------------------------------------------------------------------ world: EXR or reprojection
def wait_for(path, follow):
    t0 = time.time()
    while not os.path.exists(path):
        if not follow or time.time() - t0 > 1800: raise FileNotFoundError(path)
        time.sleep(0.5)


def read_exr(path):
    import OpenEXR
    rgb = z = None
    for pt in OpenEXR.File(path).parts:
        for kk, v in pt.channels.items():
            if kk.endswith('Combined'): rgb = np.asarray(v.pixels)[..., :3].astype(np.float32)
            elif kk.endswith('Z'): z = np.asarray(v.pixels).astype(np.float32)
    return rgb, np.minimum(z, RW.SKY_Z)


def world(f):
    """linear rgb (H, W, 3) and planar depth of frame f (1-based); rebuilt if f was not rendered"""
    if f in PLAN:
        p = os.path.join(A.world, f'w_{f:04d}.exr'); wait_for(p, A.follow); rgb, z = read_exr(p); src = 'r'
    else:
        a, b = TL.keys_for(f, PLAN)
        pa, pb = os.path.join(A.world, f'w_{a:04d}.exr'), os.path.join(A.world, f'w_{b:04d}.exr')
        wait_for(pa, A.follow); wait_for(pb, A.follow)
        ra, za = read_exr(pa); rb, zb = read_exr(pb)
        rgb, z = RW.interpolate(ra, za, a - 1, rb, zb, b - 1, f - 1); src = 'i'
    if rgb.shape[:2] != (H, W):        # local low-res world: resize colour and depth
        rgb = np.stack([np.asarray(Image.fromarray(rgb[..., c]).resize((W, H), Image.BILINEAR)) for c in range(3)], -1)
        z = np.asarray(Image.fromarray(z).resize((W, H), Image.NEAREST))
    return np.maximum(rgb, 0), z, src


# ------------------------------------------------------------------ Nico: camera-facing billboard composited in post
def homography(src, dst):
    """3x3 H with dst ~ H @ src for 4 point pairs"""
    M = []; v = []
    for (x, y), (u, w) in zip(src, dst):
        M.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); v.append(u)
        M.append([0, 0, 0, x, y, 1, -w * x, -w * y]); v.append(w)
    h = np.linalg.solve(np.array(M, float), np.array(v, float))
    return np.append(h, 1).reshape(3, 3)


def apply_h(Hm, pts):
    p = np.c_[np.asarray(pts, float), np.ones(len(pts))] @ Hm.T
    return p[:, :2] / p[:, 2:3]


def sprite_layer(fr, ch, p, fw):
    """one character's billboard warped to the screen: (premultiplied RGBa PIL image, its feet point C, its depth zc) or None"""
    import nico as D, cairosvg
    C = np.array([ch['x'], ch['y'], FEET])
    dh = np.array([p[0] - C[0], p[1] - C[1], 0.0]); dh /= (np.linalg.norm(dh) or 1)
    Y = -dh; X = np.array([Y[1], -Y[0], 0.0]); Z = np.array([0, 0, 1.0])
    corners = np.array([C - X * BW / 2 + Z * BH / 2, C + X * BW / 2 + Z * BH / 2, C + X * BW / 2 - Z * BH / 2, C - X * BW / 2 - Z * BH / 2])
    sx, sy, sz = RW.project(fr, corners, W, H)
    if (sz <= 0.02).any(): return None
    scr = np.c_[sx + 0.5, sy + 0.5]                                   # continuous pixel coords
    spr = np.array([[0, 0], [700, 0], [700, 900], [0, 900]], float)  # sprite units (SVG canvas)
    Hs = homography(spr, scr); Hi = np.linalg.inv(Hs)
    vis = apply_h(Hi, [[0, 0], [W, 0], [W, H], [0, H]])
    x0, y0 = np.clip(vis.min(0) - 8, 0, [700, 900]); x1, y1 = np.clip(vis.max(0) + 8, 0, [700, 900])
    if x1 - x0 < 2 or y1 - y0 < 2: return None
    ppu = max(np.linalg.norm(scr[1] - scr[0]) / 700, np.linalg.norm(scr[3] - scr[2]) / 700,
              np.linalg.norm(scr[3] - scr[0]) / 900, np.linalg.norm(scr[2] - scr[1]) / 900)
    ppu = min(ppu * 1.15, 3000 / max(x1 - x0, y1 - y0))
    cw, ch_ = x1 - x0, y1 - y0
    svg = D.svg(700, 900, flip=ch.get('flip', False), **ch['pose']).replace('width="700" height="900" viewBox="0 0 700 900"',
                                                   f'width="{cw:.3f}" height="{ch_:.3f}" viewBox="{x0:.3f} {y0:.3f} {cw:.3f} {ch_:.3f}"', 1)
    ow, oh = max(2, int(round(cw * ppu))), max(2, int(round(ch_ * ppu)))
    sp = Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode(), output_width=ow, output_height=oh))).convert('RGBA')
    Sc = np.array([[ow / cw, 0, -x0 * ow / cw], [0, oh / ch_, -y0 * oh / ch_], [0, 0, 1]]) @ Hi
    Sc = Sc / Sc[2, 2]
    warped = sp.convert('RGBa').transform((W, H), Image.PERSPECTIVE, tuple(Sc.ravel()[:8]), Image.BICUBIC)
    return warped, C, float((C - p) @ fw)


def nico(f, rgb, z):
    """every visible character (TL.characters), far to near: sprite with depth of field, occlusion by nearer world
    surfaces, soft contact shadow, and the feeling aura (TL.aura) behind it"""
    fr = f - 1; t = fr / TL.FPS
    chars = TL.characters(fr)
    if not chars: return rgb
    p, fw, rt, up, lens, roll = RW.cam_np(fr)
    chars = sorted(chars, key=lambda ch: -float((np.array([ch['x'], ch['y'], FEET]) - p) @ fw))
    c = TL.cam(fr); s_ = max(0.05, float(np.linalg.norm(np.array(c['focus']) - p)))
    fl = c['lens'] / 1000
    for ch in chars:
        L = sprite_layer(fr, ch, p, fw)
        if L is None: continue
        warped, C, zc = L
        if zc <= 0.05: continue
        a = np.asarray(warped).astype(np.float32) / 255
        coc = fl * fl / (c['fstop'] * max(1e-3, s_ - fl)) * abs(zc - s_) / max(zc, 1e-3)
        coc_px = coc * 1000 / 36 * H
        if coc_px > 1.2:
            warped = warped.filter(ImageFilter.GaussianBlur(min(40, coc_px / 2.2))); a = np.asarray(warped).astype(np.float32) / 255
        al = a[..., 3:4]
        zcl = np.maximum(z, 1e-3); coc_w = fl * fl / (c['fstop'] * max(1e-3, s_ - fl)) * np.abs(zcl - s_) / zcl * 1000 / 36 * H
        occ = ((z < zc - 0.12) & (coc_w < 6 * k + 2)).astype(np.float32)
        if occ.any():
            occ = np.asarray(Image.fromarray((occ * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3))
                             .filter(ImageFilter.GaussianBlur(1.0 * k + 0.5))).astype(np.float32) / 255
        vis = (1 - np.clip(occ, 0, 1))[..., None]
        al = al * vis
        col = np.where(al > 1e-4, a[..., :3] / np.maximum(a[..., 3:4], 1e-4), 0)
        lin_ = np.where(col <= 0.04045, col / 12.92, ((col + 0.055) / 1.055) ** 2.4) * TINT
        nx, ny = ch['x'], ch['y']
        gb = np.array([[nx + 0.03 + dx, ny + 0.02 + dy, 0.0] for dx in (-0.3, 0.3) for dy in (-0.15, 0.15)])
        gx, gy, gz = RW.project(fr, gb, W, H)
        if (gz > 0.02).all() and not ch['pose'].get('jump', 0) > 30:
            bx0, bx1 = int(max(0, gx.min() - 2)), int(min(W, gx.max() + 3)); by0, by1 = int(max(0, gy.min() - 2)), int(min(H, gy.max() + 3))
            if bx1 > bx0 and by1 > by0:
                P = RW.unproject(fr, z, W, H)[by0:by1, bx0:bx1]
                ex = (P[..., 0] - (nx + 0.03)) / 0.25; ey = (P[..., 1] - (ny + 0.02)) / 0.12
                sh = (0.42 * np.clip((1 - np.sqrt(ex * ex + ey * ey)) / 0.6, 0, 1) * (np.abs(P[..., 2]) < 0.06))[..., None]
                reg = rgb[by0:by1, bx0:bx1]
                rgb = rgb.copy(); rgb[by0:by1, bx0:bx1] = reg * (1 - sh) + sh * reg * SHADOW_COL * 2.2
        acol, aamt = TL.aura(t, ch['name'])
        if aamt > 0.01:                       # feeling aura: blurred silhouette in the feeling colour, added behind
            q = 4; sil = Image.fromarray((np.clip(al[..., 0], 0, 1) * 255).astype(np.uint8)).resize((W // q, H // q), Image.BILINEAR)
            r_ = max(2.0, 0.02 * H / q)
            g = np.asarray(sil.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(r_)).resize((W, H), Image.BILINEAR)).astype(np.float32) / 255
            g = np.clip(g * 1.6, 0, 1)[..., None] * (1 - al)
            rgb = rgb + g * aamt * 1.4 * np.array(acol, np.float32) ** 2.2
        rgb = rgb * (1 - al) + lin_ * al
    return rgb


# ------------------------------------------------------------------ depth fog and camera motion blur (world only, before Nico)
HAZE = np.array([0.93, 0.58, 0.32], np.float32)        # #F7C99A linear
SUNHAZE = np.array([1.0, 0.80, 0.50], np.float32)


def fog(f, rgb, z, start=5.0, dist=45.0, amount=0.33):
    """aerial perspective: haze grows with planar depth (sky excluded, it is already hazy), brighter toward the sun"""
    if A.fog <= 0: return rgb
    fr = f - 1; p = RW.cam_np(fr)[0]
    amount = amount * TL.fx(fr)["fog"]
    if amount <= 0: return rgb
    sx, sy, sz = RW.project(fr, (p + SUN_DIR * 1e4)[None, :], W, H)
    k_ = (1 - np.exp(-np.maximum(z - start, 0) / dist)) * amount * A.fog
    k_ = np.where(z >= 300, 0.0, k_)[..., None].astype(np.float32)
    if sz[0] > 0:
        d = np.sqrt(((xx - sx[0]) / W) ** 2 + ((yy - sy[0]) / H) ** 2)
        g = np.clip(1 - d / 0.8, 0, 1)[..., None] ** 2
        col = HAZE * (1 - g) + SUNHAZE * 1.6 * g
    else:
        col = HAZE
    return rgb * (1 - k_) + col * k_


def motion_blur(f, rgb, z, taps=7):
    """camera motion blur from depth: every pixel is smeared along its screen motion between this frame and half a frame
    earlier (180-degree shutter); skipped at cuts and when the motion is under ~1.5 px"""
    if A.mblur <= 0: return rgb
    fr = f - 1
    if fr < 1 or TL.shot_of(fr / TL.FPS) != TL.shot_of((fr - 1) / TL.FPS): return rgb
    q = 2; h, w = H // q, W // q
    zs = np.asarray(Image.fromarray(z).resize((w, h), Image.NEAREST))
    P = RW.unproject(fr, zs, w, h)
    px, py, pz = RW.project(fr - 1, P, w, h)
    gy, gx = np.mgrid[0:h, 0:w].astype(np.float32)
    vx = (gx - px) * 0.5 * q * A.mblur; vy = (gy - py) * 0.5 * q * A.mblur
    bad = (pz <= 1e-3) | ~np.isfinite(vx) | ~np.isfinite(vy)
    vx[bad] = 0; vy[bad] = 0
    lim = 40 * k; vx = np.clip(vx, -lim, lim); vy = np.clip(vy, -lim, lim)
    if np.percentile(np.hypot(vx, vy), 90) < 1.5 * k: return rgb
    vx = np.asarray(Image.fromarray(vx.astype(np.float32)).resize((W, H), Image.BILINEAR)); vy = np.asarray(Image.fromarray(vy.astype(np.float32)).resize((W, H), Image.BILINEAR))
    acc = np.zeros_like(rgb)
    for i in range(taps):
        s_ = i / (taps - 1) - 0.5
        acc += RW.sample(rgb, xx + vx * s_, yy + vy * s_)
    return acc / taps


def aberration(a, amt=0.0022):
    """lateral chromatic aberration: red scaled out, blue scaled in, from the centre (display space)"""
    cx, cy = W / 2, H / 2
    out_ = a.copy()
    out_[..., 0] = RW.sample(a[..., 0:1], cx + (xx - cx) / (1 + amt), cy + (yy - cy) / (1 + amt))[..., 0]
    out_[..., 2] = RW.sample(a[..., 2:3], cx + (xx - cx) / (1 - amt), cy + (yy - cy) / (1 - amt))[..., 0]
    return out_


# ------------------------------------------------------------------ god rays: radial blur of the bright sky toward the sun
def godrays(f, rgb, z, strength=0.30):
    fr = f - 1
    if not TL.fx(fr)["godrays"]: return rgb
    p = RW.cam_np(fr)[0]
    sx, sy, sz = RW.project(fr, (p + SUN_DIR * 1e4)[None, :], W, H)
    if sz[0] <= 0: return rgb
    q = 4; h, w = H // q, W // q
    lum = rgb.mean(-1); sky = (z >= 300).astype(np.float32)
    src = np.clip((lum - 0.55) / 0.6, 0, 1) * sky
    src = np.asarray(Image.fromarray(src).resize((w, h), Image.BILINEAR))
    cx, cy = (sx[0] + 0.5) / q, (sy[0] + 0.5) / q
    gy, gx = np.mgrid[0:h, 0:w].astype(np.float32)
    acc = np.zeros((h, w), np.float32); n = 28; wsum = 0
    for i in range(n):
        s = 1 - 0.55 * i / n; wt = 0.965 ** i
        acc += wt * RW.sample(src[..., None], cx + (gx - cx) * s, cy + (gy - cy) * s)[..., 0]; wsum += wt
    acc /= wsum
    off = max(0.0, min(1.0, 1.6 - 0.8 * max(abs(sx[0] / W - 0.5), abs(sy[0] / H - 0.5)) * 2))   # weaker when the sun is far off screen
    ray = np.asarray(Image.fromarray(acc).resize((W, H), Image.BILINEAR))[..., None]
    return rgb + strength * off * A.godrays * ray * np.array([1.0, 0.80, 0.55], np.float32)


# ------------------------------------------------------------------ display-space finishing (as before)
def motes(im, t):
    d = ImageDraw.Draw(im, 'RGBA')
    for (rad, sp, n, al), (x0, y0, ph) in zip(LAYERS, FLs):
        x = (x0 + 20 * np.sin(t * 0.7 + ph) + sp * k * t) % (W + 40) - 20
        y = (y0 + 14 * np.sin(t * 0.9 + 2 * ph) - 6 * k * t) % (H + 40) - 20
        a_ = al * (0.6 + 0.4 * np.sin(t * 2.1 + 3 * ph))
        for xi, yi, ai in zip(x, y, a_):
            r_ = rad * k
            d.ellipse((xi - r_, yi - r_, xi + r_, yi + r_), fill=(255, 236, 190, int(255 * ai)))


def whip(a, t):
    """vertical motion blur during the whip toward the sun (S7)"""
    amt = int(TL.whip(t) * k)
    if amt < 2: return a
    acc = np.zeros_like(a); n = 7
    for i in range(n):
        acc += np.roll(a, int(amt * (i / (n - 1) - 0.5)), axis=0)
    return acc / n


def frame(f):
    t0_ = time.time(); t = (f - 1) / TL.FPS
    rgb, z, src = world(f)
    rgb = motion_blur(f, rgb, z)
    rgb = fog(f, rgb, z)
    rgb = godrays(f, rgb, z)
    rgb = nico(f, rgb, z)
    a = np.clip(rgb, 0, 1); a = np.where(a <= 0.0031308, a * 12.92, 1.055 * np.power(a, 1 / 2.4) - 0.055)
    im = Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8))
    motes(im, t)
    a = np.asarray(im).astype(np.float32) / 255
    a = whip(a, t)
    lum = a.mean(-1, keepdims=True)
    br = np.clip((a - 0.84) / 0.16, 0, 1) * (lum > 0.78)
    bl = Image.fromarray((br * 255).astype(np.uint8)).resize((W // 8, H // 8), Image.BILINEAR).filter(ImageFilter.GaussianBlur(6 * k + 2)).resize((W, H), Image.BILINEAR)
    a = a + 0.16 * np.asarray(bl).astype(np.float32) / 255 * np.array([1.0, 0.85, 0.65], np.float32)
    tn, tc = TL.tint(t)
    if tn > 0:                        # alarm light: the frame takes the colour, stronger at the edges
        e_ = (0.6 + 0.4 * np.clip((np.abs(xx / W - 0.5) + np.abs(yy / H - 0.5)) * 1.4, 0, 1))[..., None]
        a = a * (1 - tn * e_) + tn * e_ * a * np.array(tc, np.float32) * 1.6
    fl, fcol, fcen = TL.flash_info(t)
    if fl > 0:
        cx, cy = W * fcen[0], H * fcen[1]   # where the flare sits
        rad = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / (H * 0.6)
        glow = np.clip(1.25 - rad, 0, 1)[..., None] ** 1.5
        k_ = np.clip(fl * (0.55 + 0.6 * glow), 0, 1)
        a = a * (1 - k_) + k_ * np.array(fcol, np.float32)
    a = aberration(a)
    a = a * burn
    a = np.clip(a, 0, 1); a = a + 0.20 * (a - a * a) * (2 * a - 1) * 2
    a = a + np.random.default_rng(f).normal(0, 0.010, (H, W, 1)).astype(np.float32)
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    im.save(os.path.join(BASE, f'b_{f:04d}.png'), compress_level=1)       # caption-free: reel_caps.py can redo captions alone
    RC.draw(im, t)
    im.save(os.path.join(A.out, f'p_{f:04d}.png'), compress_level=1)
    return f, src, time.time() - t0_


def parse_frames(s):
    if '-' in s and ',' not in s:
        a, b = [int(v) for v in s.split('-')]; return list(range(a, b + 1))
    return [int(v) for v in s.split(',') if v]


if __name__ == '__main__':
    os.makedirs(A.out, exist_ok=True); os.makedirs(BASE, exist_ok=True)
    t0 = time.time(); fs = parse_frames(A.frames)
    jobs = A.jobs or max(1, (os.cpu_count() or 2) - 1)
    print(f'[build] post: inizio {len(fs)} fotogrammi, {jobs} processi, sparso N={A.sparse} '
          f'({sum(1 for f in fs if f in PLAN)} resi, {sum(1 for f in fs if f not in PLAN)} ricostruiti)', flush=True)
    n_i = 0
    if jobs == 1:
        res = map(frame, fs)
    else:
        import multiprocessing as mp
        pool = mp.get_context('fork').Pool(jobs); res = pool.imap(frame, fs)
    for n_, (f, src, dt) in enumerate(res, 1):
        n_i += src == 'i'
        if n_ % 24 == 0 or n_ == len(fs):
            print(f'[build] post: {n_}/{len(fs)} (ultimo f{f} {dt:.1f} s, {n_i} ricostruiti)', flush=True)
    print(f'[build] post: {len(fs)} fotogrammi in {time.time() - t0:.1f} s', flush=True)
