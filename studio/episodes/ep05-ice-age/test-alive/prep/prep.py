#!/usr/bin/env python3
"""Cut Dave (and the coat) out of the existing EP05 Flow stills and build the layer kit for the Remotion scene.

Usage (from repo root):  python3 studio/episodes/ep05-ice-age/test-alive/prep/prep.py
Needs: pip install rembg opencv-python-headless pillow numpy  (rembg models download from GitHub on first run)
Output: test-alive/project/public/kit/<shot>/*.webp + kit/manifest.json (all coordinates in 2x px of the
        extended canvas: source px * 2, plus PAD_T on top).
"""
import json, os
import numpy as np, cv2
from PIL import Image, ImageFilter
from rembg import new_session, remove

HERE = os.path.dirname(os.path.abspath(__file__))
EP = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.abspath(os.path.join(HERE, "..", "project", "public", "kit"))
DBG = os.path.join(HERE, "debug")
K = 2            # upscale factor
PAD_T, PAD_B = 520, 520
W2_GLOBAL = [2752]   # sky / ground extension (2x px) so the 9:16 frame never runs out of picture
INK = (52, 34, 26)

SESS = {}


def sess(name):
    if name not in SESS: SESS[name] = new_session(name)
    return SESS[name]


def load(n):
    return np.array(Image.open(os.path.join(EP, "images", f"{n:03d}.jpg")).convert("RGB"))


def cut_mask(img, box, model, seed=None, pts=None):
    """rembg on a crop (or SAM with point prompts) -> clean binary alpha at 1x for the full image."""
    x0, y0, x1, y1 = box
    crop = Image.fromarray(img[y0:y1, x0:x1])
    if model == "sam":
        prompt = [{"type": "point", "data": [x - x0, y - y0], "label": l} for x, y, l in pts]
        m = remove(crop, session=sess("sam"), only_mask=True, sam_prompt=prompt)
    else:
        m = remove(crop, session=sess(model), only_mask=True)
    m = np.array(m).astype(np.float32) / 255
    b = (m > 0.45).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(b, 8)
    if n > 1:
        keep = lab[seed[1] - y0, seed[0] - x0] if seed is not None else 0
        if keep == 0:
            # nearest sizeable component to the seed
            big = [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] > 500]
            ys, xs = seed[1] - y0, seed[0] - x0
            keep = min(big, key=lambda i: np.min((np.argwhere(lab == i) - [ys, xs]) ** 2 @ [1, 1]))
        b = (lab == keep).astype(np.uint8)
    h, w = b.shape
    inv = (1 - b).astype(np.uint8)
    cv2.floodFill(inv, np.zeros((h + 2, w + 2), np.uint8), (0, 0), 2)
    b = np.where(inv == 1, 1, b).astype(np.uint8)
    # grow 1px so the black ink outline is inside the cut (the outer edge is then ink: no halo)
    b = cv2.dilate(b, np.ones((3, 3), np.uint8), 1)
    full = np.zeros(img.shape[:2], np.float32)
    full[y0:y1, x0:x1] = b
    return full


def fill_rows(img, mask, grow=6):
    """Hole fill for landscapes: each row interpolates the colours at the two sides of the hole (sky and
    horizon bands are horizontal), plus grain; edges softened with a small Telea pass. Used where a
    cut-out flies away and the background is revealed."""
    m = cv2.dilate((mask > 0.1).astype(np.uint8), np.ones((grow * 2 + 1, grow * 2 + 1), np.uint8), 1)
    out = img.astype(np.float32).copy()
    rng = np.random.default_rng(5)
    for y in np.where(m.any(1))[0]:
        row = m[y]; xs = np.where(row)[0]
        # split into runs
        runs = np.split(xs, np.where(np.diff(xs) > 1)[0] + 1)
        for r in runs:
            a, b = r[0], r[-1]
            L = np.median(img[y, max(0, a - 8):a], axis=0) if a > 0 else None
            R = np.median(img[y, b + 1:b + 9], axis=0) if b + 1 < img.shape[1] else None
            if L is None: L = R
            if R is None: R = L
            t = np.linspace(0, 1, len(r))[:, None]
            out[y, a:b + 1] = L * (1 - t) + R * t
    out = cv2.GaussianBlur(out, (0, 0), 1.5) * m[..., None] + out * (1 - m[..., None])
    out += rng.normal(0, 2.0, out.shape) * m[..., None]
    out = np.clip(out, 0, 255).astype(np.uint8)
    ring = cv2.dilate(m, np.ones((5, 5), np.uint8)) - cv2.erode(m, np.ones((5, 5), np.uint8))
    return cv2.inpaint(out, ring * 255, 3, cv2.INPAINT_TELEA)


def up(arr):
    """1x -> 2x Lanczos + light unsharp (the browser then only ever downsamples)."""
    im = Image.fromarray(arr)
    im = im.resize((im.width * K, im.height * K), Image.LANCZOS)
    return np.array(im.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2)))


def up_alpha(a):
    im = Image.fromarray((a * 255).astype(np.uint8)).resize((a.shape[1] * K, a.shape[0] * K), Image.BICUBIC)
    x = np.array(im).astype(np.float32) / 255
    x = cv2.GaussianBlur(x, (0, 0), 0.8)
    return np.clip((x - 0.5) * 2.2 + 0.5, 0, 1)


def inpaint(img, mask, r=9):
    m = cv2.dilate((mask > 0.1).astype(np.uint8), np.ones((r, r), np.uint8), 1) * 255
    return cv2.inpaint(img, m, 7, cv2.INPAINT_TELEA)


def extend(img2):
    """Sky extension on top (column colours, heavy horizontal blur, gentle deepening) and ground on the bottom."""
    h, w, _ = img2.shape
    top = img2[:12].astype(np.float32).mean(0)
    top = cv2.GaussianBlur(top[None], (0, 0), 120)[0]
    deep = np.array([150, 196, 222], np.float32)
    rows = []
    for i in range(PAD_T):
        k = (PAD_T - i) / PAD_T
        rows.append(top * (1 - 0.55 * k) + deep * 0.55 * k)
    sky = np.stack(rows).astype(np.float32)
    sky += np.random.default_rng(3).normal(0, 1.2, sky.shape)
    bot = img2[-PAD_B:][::-1].astype(np.float32)
    bot = cv2.GaussianBlur(bot, (0, 0), 10)
    out = np.concatenate([np.clip(sky, 0, 255).astype(np.uint8), img2, bot.astype(np.uint8)], 0)
    return out


def save_rgba(path, rgb, a, crop=True):
    a8 = (np.clip(a, 0, 1) * 255).astype(np.uint8)
    if crop:
        ys, xs = np.where(a8 > 0)
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    else:
        y0, x0, y1, x1 = 0, 0, a8.shape[0], a8.shape[1]
    rgba = np.dstack([rgb[y0:y1, x0:x1], a8[y0:y1, x0:x1]])
    Image.fromarray(rgba, "RGBA").save(path, "WEBP", quality=92, method=4)
    return dict(x=int(x0), y=int(y0), w=int(x1 - x0), h=int(y1 - y0))


def band(h2, y_from, y_to):
    """vertical alpha ramp 0 above y_from -> 1 below y_to (2x px of the extended canvas)."""
    y = np.arange(h2, dtype=np.float32)
    return np.clip((y - y_from) / max(1, (y_to - y_from)), 0, 1)[:, None] * np.ones((1, W2_GLOBAL[0]), np.float32)


def eye_mask(img, seed, box):
    x0, y0, x1, y1 = box
    roi = img[y0:y1, x0:x1].astype(np.int32)
    light = ((roi.min(2) > 175) & (roi.max(2) - roi.min(2) < 60)).astype(np.uint8)
    n, lab = cv2.connectedComponents(light, 4)
    k = lab[seed[1] - y0, seed[0] - x0]
    m = (lab == k).astype(np.uint8)
    cnts, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    hull = cv2.convexHull(max(cnts, key=cv2.contourArea))
    out = np.zeros_like(m); cv2.fillConvexPoly(out, hull, 1)
    full = np.zeros(img.shape[:2], np.uint8); full[y0:y1, x0:x1] = out
    return full


def blink_frames(img, eyes, skin_pt, name, kitdir, man):
    """Eyelid overlays (1x geometry, saved at 2x): lid comes down over the eye white with an ink edge."""
    frames = []
    allm = sum(eye_mask(img, s, b) for s, b in eyes).clip(0, 1)
    # lid colour: median of skin-looking pixels in a ring around the eyes
    ring = (cv2.dilate(allm.astype(np.uint8), np.ones((25, 25), np.uint8)) - cv2.dilate(allm.astype(np.uint8), np.ones((9, 9), np.uint8))) > 0
    px = img[ring].astype(np.int32)
    ok = (px[:, 0] > 190) & (px[:, 1] > 140) & (px[:, 1] < 215) & (px[:, 2] > 100) & (px[:, 2] < 185) & (px[:, 0] - px[:, 2] > 40)
    skin = np.median(px[ok], axis=0).astype(np.uint8)
    ys, xs = np.where(allm)
    pad = 4
    y0, y1, x0, x1 = ys.min() - pad, ys.max() + pad + 1, xs.min() - pad, xs.max() + pad + 1
    for k in (0.45, 0.8, 1.0):
        rgb = img.copy(); a = np.zeros(img.shape[:2], np.float32)
        for s, b in eyes:
            m = cv2.dilate(eye_mask(img, s, b), np.ones((5, 5), np.uint8), 1)
            yy, xx = np.where(m)
            top, bot = yy.min(), yy.max()
            cut = top + k * (bot - top + 2)
            lid = (m > 0) & (np.arange(img.shape[0])[:, None] < cut)
            lid = cv2.dilate(lid.astype(np.uint8), np.ones((3, 3), np.uint8), 1) & cv2.dilate(m, np.ones((3, 3), np.uint8), 1)
            rgb[lid > 0] = skin; a[lid > 0] = 1
            edge = lid.astype(np.uint8) - cv2.erode(lid.astype(np.uint8), np.ones((3, 3), np.uint8), 1)
            # ink only on the lower edge of the lid
            lowedge = edge.astype(bool) & (np.arange(img.shape[0])[:, None] >= cut - 3)
            th = max(1, int(round((bot - top) / 14)))
            le = cv2.dilate(lowedge.astype(np.uint8), np.ones((th, th), np.uint8), 1) & cv2.dilate(m, np.ones((5, 5), np.uint8), 1)
            rgb[le > 0] = INK; a[le > 0] = 1
        sub = rgb[y0:y1, x0:x1]; sa = a[y0:y1, x0:x1]
        U = up(sub); A = up_alpha(sa)
        fn = f"{name}_blink{len(frames)}.webp"
        Image.fromarray(np.dstack([U, (A * 255).astype(np.uint8)]), "RGBA").save(os.path.join(kitdir, fn), "WEBP", quality=95)
        frames.append(fn)
    man[name + "_blink"] = dict(frames=frames, x=int(x0 * K), y=int(y0 * K + PAD_T), w=int((x1 - x0) * K), h=int((y1 - y0) * K))


def chatter_frames(img, box, split, kitdir, man, name):
    """Teeth chatter: the lower half of the mouth (teeth + lip line) drops d px, dark gap appears."""
    x0, y0, x1, y1 = box
    roi = img[y0:y1, x0:x1].astype(np.int32)
    light = ((roi.min(2) > 150)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(light, 8)
    big = 1 + np.argsort(-st[1:, cv2.CC_STAT_AREA])[:12]
    inner = np.isin(lab, big[st[big, cv2.CC_STAT_AREA] > 30]).astype(np.uint8)
    inner = cv2.morphologyEx(inner, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    cnts, _ = cv2.findContours(inner, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    hull = cv2.convexHull(np.vstack(cnts)); inner = np.zeros_like(inner); cv2.fillConvexPoly(inner, hull, 1)
    outer = cv2.dilate(inner, np.ones((13, 13), np.uint8), 1)
    s = split - y0
    frames = []
    D = (0, 4, 7, 10)
    ph = y1 - y0 + max(D) + 2
    for d in D:
        base = np.zeros((ph, x1 - x0, 3), np.uint8); base[: y1 - y0] = img[y0:y1, x0:x1]
        if y1 + max(D) + 2 <= img.shape[0]: base = img[y0:y0 + ph, x0:x1].copy()
        rgb = base.copy(); a = np.zeros((ph, x1 - x0), np.float32)
        if d > 0:
            cols = np.where(inner[s] > 0)[0]
            rgb[s:s + d, cols.min():cols.max() + 1] = (58, 22, 24)
            a[s:s + d, cols.min():cols.max() + 1] = 1
            yy, xx = np.where(outer[s:] > 0)
            rgb[yy + s + d, xx] = base[yy + s, xx]; a[yy + s + d, xx] = 1
            # keep everything above the split untouched; band only inside the mouth columns
            band_ok = np.zeros_like(a); band_ok[s:s + d] = 0
            gap = (np.arange(ph)[:, None] >= s) & (np.arange(ph)[:, None] < s + d)
            colmask = cv2.erode(inner, np.ones((1, 17), np.uint8), 1)[s] > 0
            bad = gap & ~colmask[None, :]
            a[bad] = 0
        U = up(rgb); A = up_alpha(a)
        fn = f"{name}_chat{d}.webp"
        Image.fromarray(np.dstack([U, (A * 255).astype(np.uint8)]), "RGBA").save(os.path.join(kitdir, fn), "WEBP", quality=95)
        frames.append(fn)
    man[name + "_chatter"] = dict(frames=frames, x=int(x0 * K), y=int(y0 * K + PAD_T), w=int((x1 - x0) * K), h=int(ph * K))


P1 = [(330, 215, 1), (360, 265, 1), (300, 300, 1), (330, 330, 1), (255, 420, 1), (390, 390, 1), (300, 470, 1), (410, 560, 1),
      (450, 620, 1), (270, 610, 1), (470, 330, 0), (480, 450, 0), (210, 250, 0), (215, 560, 0)]
P2 = [(700, 420, 1), (700, 560, 1), (690, 330, 1), (620, 600, 0), (770, 640, 0)]
SHOTS = {
    # n: cutouts [(name, crop box 1x, model, seed point[, SAM points])], horizon y (1x), near-band y (1x)
    2: dict(cuts=[("dave", (600, 260, 800, 720), "sam", (700, 450), P2)], horizon=300, near=728),
    1: dict(cuts=[("dave", (190, 160, 560, 680), "sam", (330, 400), P1)], horizon=420, near=702),
    3: dict(cuts=[("dave", (440, 120, 1010, 740), "isnet-anime", (640, 420)), ("coat", (850, 90, 1376, 440), "isnet-general-use", (1100, 250))],
            horizon=420, near=718, reveal=["coat"]),
    4: dict(cuts=[("dave", (0, 0, 1376, 768), "isnet-anime", (680, 500))], horizon=430, near=760),
    5: dict(cuts=[("coat", (0, 0, 1376, 768), "isnet-anime", (420, 330)), ("dave", (0, 0, 1376, 768), "isnet-anime", (984, 400))],
            horizon=430, near=650, reveal=["coat"]),
}


def main():
    import shutil
    shutil.rmtree(OUT, ignore_errors=True)
    os.makedirs(OUT, exist_ok=True); os.makedirs(DBG, exist_ok=True)
    manifest = dict(K=K, PAD_T=PAD_T, PAD_B=PAD_B, shots={})
    for n, cfg in SHOTS.items():
        img = load(n); kd = os.path.join(OUT, f"s{n:03d}"); os.makedirs(kd, exist_ok=True)
        man = dict(src=n)
        allm = np.zeros(img.shape[:2], np.float32); cut_alphas = {}
        for c in cfg["cuts"]:
            name, box, model, seed = c[:4]
            m = cut_mask(img, box, model, seed, c[4] if len(c) > 4 else None)
            if name == "coat":  # fur has no ink outline: pull the edge in so no sky fringe survives
                m = cv2.erode(m, np.ones((5, 5), np.uint8), 1)
            cut_alphas[name] = m; allm = np.maximum(allm, m)
        bg1 = inpaint(img, allm)
        for name in cfg.get("reveal", []):  # objects that leave their spot: better fill underneath
            bg1 = fill_rows(bg1, cut_alphas[name])
        bg2 = extend(up(bg1))
        H2, W2 = bg2.shape[:2]
        Image.fromarray(bg2).save(os.path.join(kd, "far.jpg"), quality=90)
        man["far"] = dict(src="far.jpg", x=0, y=0, w=W2, h=H2)
        hz = cfg["horizon"] * K + PAD_T
        man["mid"] = dict(src="mid.webp", **save_rgba(os.path.join(kd, "mid.webp"), bg2, band(H2, hz - 30, hz + 50)))
        nz = cfg["near"] * K + PAD_T
        man["near"] = dict(src="near.webp", **save_rgba(os.path.join(kd, "near.webp"), bg2, band(H2, nz - 40, nz + 40)))
        img2 = extend(up(img))
        for name, m in cut_alphas.items():
            a2 = np.zeros(img2.shape[:2], np.float32)
            a2[PAD_T:PAD_T + img.shape[0] * K] = up_alpha(m)
            man[name] = dict(src=f"{name}.webp", **save_rgba(os.path.join(kd, f"{name}.webp"), img2, a2))
            # debug: cutout over magenta and over black to spot halos
            r = man[name]
            dbg = Image.open(os.path.join(kd, f"{name}.webp")).convert("RGBA")
            for col, tag in (((255, 0, 255), "mag"), ((20, 20, 20), "blk")):
                bgc = Image.new("RGBA", dbg.size, col + (255,)); bgc.alpha_composite(dbg)
                bgc.convert("RGB").save(os.path.join(DBG, f"s{n:03d}_{name}_{tag}.jpg"), quality=85)
        Image.fromarray(bg1).save(os.path.join(DBG, f"s{n:03d}_inpaint.jpg"), quality=85)
        if n == 4:
            blink_frames(img, [((590, 310), (560, 285, 665, 365)), ((790, 300), (710, 285, 820, 365))], (700, 300), "face", kd, man)
            chatter_frames(img, (585, 455, 800, 535), 497, kd, man, "mouth")
        if n == 1:
            blink_frames(img, [((367, 257), (355, 243, 390, 276)), ((401, 255), (392, 243, 422, 276))], (385, 238), "face", kd, man)
        manifest["shots"][f"s{n:03d}"] = man
        print("shot", n, "ok", {k: (v.get("w"), v.get("h")) for k, v in man.items() if isinstance(v, dict) and "w" in v})
    json.dump(manifest, open(os.path.join(OUT, "manifest.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
