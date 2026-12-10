"""Temporal coherence for the reel: camera model (numpy, same as Blender and reel_timeline.project), reprojection of a
rendered key frame (colour + planar depth) into another frame's camera, interpolation of the in-between frames of a slow
shot from the two key frames around it, and quality metrics (PSNR, SSIM) to compare a rebuilt frame with a true render.
Only the camera moves between keys; small moving props (leaves) follow the temporally nearer key (no ghosts).
Pure numpy (no bpy), used by reel_post.py and by the benchmark."""
import math
import numpy as np
import reel_timeline as TL

SKY_Z = 1e5          # depth used for the sky (Cycles/EEVEE write a huge value or the clip end)


def cam_np(frame0):
    """camera of frame index frame0 (0-based) -> pos, forward, right, up, lens, roll (radians)"""
    c = TL.cam(frame0)
    p = np.array(c['pos'], float); f = np.array(c['tgt'], float) - p; f /= np.linalg.norm(f)
    r = np.array([f[1], -f[0], 0.0]); r /= (np.linalg.norm(r) or 1.0)
    u = np.cross(r, f)
    return p, f, r, u, float(c['lens']), math.radians(c['roll'])


def unproject(frame0, z, W, H):
    """planar depth map (H, W) -> world points (H, W, 3)"""
    p, f, r, u, lens, a = cam_np(frame0)
    sx = (np.arange(W) + 0.5) / W; sy = (np.arange(H) + 0.5) / H
    xp = (2 * sx - 1)[None, :]; yp = (1 - 2 * sy)[:, None]
    x = xp * math.cos(a) - yp * math.sin(a); y = xp * math.sin(a) + yp * math.cos(a)
    kx = x * 10.125 / lens; ky = y * 18.0 / lens
    zz = np.minimum(z, SKY_Z)[..., None]
    return p + zz * (f + kx[..., None] * r + ky[..., None] * u)


def project(frame0, P, W, H):
    """world points (..., 3) -> pixel x, pixel y, planar depth"""
    p, f, r, u, lens, a = cam_np(frame0)
    d = P - p; z = d @ f
    zs = np.where(z > 1e-3, z, 1e-3)
    x = (d @ r) / zs * lens / 10.125; y = (d @ u) / zs * lens / 18.0
    xr = x * math.cos(a) + y * math.sin(a); yr = -x * math.sin(a) + y * math.cos(a)
    return (xr + 1) / 2 * W - 0.5, (1 - yr) / 2 * H - 0.5, z


def warp(src_rgb, src_z, f_src, f_dst):
    """forward-splat a key frame into the camera of f_dst (0-based frames). Returns rgb, depth, valid mask."""
    H, W = src_z.shape
    P = unproject(f_src, src_z, W, H)
    px, py, z = project(f_dst, P, W, H)
    xi = np.rint(px).astype(np.int64).ravel(); yi = np.rint(py).astype(np.int64).ravel(); z = z.ravel()
    ok = (xi >= 0) & (xi < W) & (yi >= 0) & (yi < H) & (z > 1e-3)
    idx = np.flatnonzero(ok)
    order = idx[np.argsort(-z[idx], kind='stable')]          # far first: the nearest surface is written last
    tgt = yi[order] * W + xi[order]
    out = np.zeros((H * W, src_rgb.shape[-1]), src_rgb.dtype); oz = np.full(H * W, np.inf, np.float32)
    out[tgt] = src_rgb.reshape(-1, src_rgb.shape[-1])[order]; oz[tgt] = z[order]
    valid = np.isfinite(oz)
    return out.reshape(H, W, -1), oz.reshape(H, W), valid.reshape(H, W)


def fill_holes(rgb, z, valid, iters=4):
    """fill splatting cracks from valid neighbours (a few pixels at most between consecutive keys); depth takes the
    nearest neighbour surface (never an average of foreground and sky, which would match neither key)"""
    rgb = rgb.copy(); z = z.copy(); valid = valid.copy()
    for _ in range(iters):
        if valid.all(): break
        acc = np.zeros_like(rgb, dtype=np.float32); cnt = np.zeros(valid.shape, np.float32); zmin = np.full(valid.shape, np.inf, np.float32)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            v = np.roll(valid, (dy, dx), (0, 1)); c = np.roll(np.where(valid[..., None], rgb, 0), (dy, dx), (0, 1))
            zz = np.roll(np.where(valid, z, np.inf), (dy, dx), (0, 1))
            acc += c * v[..., None]; cnt += v; zmin = np.minimum(zmin, zz)
        new = (~valid) & (cnt > 0)
        rgb[new] = acc[new] / cnt[new][:, None]; z[new] = zmin[new]; valid |= new
    return rgb, z, valid


def sample(img, x, y):
    """bilinear sample of img (H, W, C) at float pixel coords x, y (H, W)"""
    H, W = img.shape[:2]
    x = np.clip(x, 0, W - 1.001); y = np.clip(y, 0, H - 1.001)
    x0 = np.floor(x).astype(np.int64); y0 = np.floor(y).astype(np.int64); fx = (x - x0)[..., None]; fy = (y - y0)[..., None]
    a = img[y0, x0]; b = img[y0, x0 + 1]; c = img[y0 + 1, x0]; d = img[y0 + 1, x0 + 1]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def backward(rgb_k, z_k, fk, f, z_t):
    """colour of frame f seen from key fk: target depth -> world -> key pixel (bilinear) + occlusion test"""
    H, W = z_t.shape
    px, py, zk = project(fk, unproject(f, z_t, W, H), W, H)
    inside = (px >= -0.5) & (px <= W - 0.5) & (py >= -0.5) & (py <= H - 0.5)
    zs = z_k[np.clip(np.rint(py), 0, H - 1).astype(np.int64), np.clip(np.rint(px), 0, W - 1).astype(np.int64)]
    sky = (z_t >= 1000.0)
    ok = inside & np.where(sky, zs >= 1000.0, np.abs(np.minimum(zs, SKY_Z) - zk) < 0.05 * zk + 0.02)
    return sample(rgb_k, px, py), ok


def interpolate(rgb_a, z_a, fa, rgb_b, z_b, fb, f):
    """frame f (0-based) between keys fa < f < fb of the same shot -> rgb (float), depth.
    Target depth by forward splat (z-buffer) of both keys, then colour by backward bilinear lookup in each key."""
    wb = (f - fa) / (fb - fa)
    z_a = np.minimum(z_a, SKY_Z).astype(np.float32); z_b = np.minimum(z_b, SKY_Z).astype(np.float32)
    _, za, va = warp(z_a[..., None], z_a, fa, f); _, zb, vb = warp(z_b[..., None], z_b, fb, f)
    za1, za, va = fill_holes(za[..., None], za, va); zb1, zb, vb = fill_holes(zb[..., None], zb, vb)
    near_first = va if wb <= 0.5 else vb
    zt = np.where(va & vb, np.where(np.abs(za - zb) < 0.04 * np.minimum(za, zb) + 0.01, (1 - wb) * za + wb * zb,
                                    za if wb <= 0.5 else zb), np.where(va, za, np.where(vb, zb, np.minimum(z_a, z_b))))
    ca, oka = backward(rgb_a, z_a, fa, f, zt); cb, okb = backward(rgb_b, z_b, fb, f, zt)
    both = oka & okb
    out = np.where(both[..., None], (1 - wb) * ca + wb * cb, np.where(oka[..., None], ca, cb))
    none = ~(oka | okb)
    if none.any():                                     # last resort: the temporally nearer key's lookup
        out[none] = (ca if wb <= 0.5 else cb)[none]
    return out.astype(np.float32), zt.astype(np.float32)


def psnr(a, b):
    """a, b in 0..1"""
    m = float(np.mean((np.asarray(a, np.float64) - np.asarray(b, np.float64)) ** 2))
    return 99.0 if m <= 1e-12 else 10 * math.log10(1.0 / m)


def _box(x, r=3):
    c = np.cumsum(np.cumsum(np.pad(x, ((r + 1, r), (r + 1, r)), mode='edge'), 0), 1)
    k = 2 * r + 1
    return (c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]) / (k * k)


def ssim(a, b):
    """mean SSIM on luminance, 7x7 box window; a, b (H, W, 3) in 0..1"""
    la = np.asarray(a, np.float64) @ [0.299, 0.587, 0.114]; lb = np.asarray(b, np.float64) @ [0.299, 0.587, 0.114]
    c1, c2 = 0.01 ** 2, 0.03 ** 2
    ma, mb = _box(la), _box(lb)
    va = _box(la * la) - ma * ma; vb = _box(lb * lb) - mb * mb; cv = _box(la * lb) - ma * mb
    s = ((2 * ma * mb + c1) * (2 * cv + c2)) / ((ma * ma + mb * mb + c1) * (va + vb + c2))
    return float(s.mean())
