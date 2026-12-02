#!/usr/bin/env python3
"""Montaggio di un episodio collage: pagine = immagine Flow (zoom lento) + primo piano ritagliato (zoom un po' piu' forte, ombra)
+ elementi miei (board_render: etichette, cerchi, frecce, fili, mappe) + voce per pagina.

Uso: episode_render.py spec.json
spec = {"out","size","fps","step_fps","gap":0.25,"lufs":-14,"seed",
        "pages":[{"id","audio","image":path|null,"cut":path|null,"push":0.05,"fgpush":0.035,"focus":[0.5,0.5],
                  "board":{"els":[...]}}]}
Durata pagina = durata audio + gap. L'audio e' la voce concatenata e normalizzata a -14 LUFS. Solo ffmpeg/OpenCV/Pillow/numpy.

MODO SLOT (video a slot [V nnn], es. studio/infra/a380): spec con "mode":"slots".
  episode_render.py spec.json [--dry]       # --dry = stampa solo il piano degli slot, non renderizza
  episode_render.py --refine <episode_dir>  # riscrive at_s di edit.json da audio/align.json (frasi) al posto degli split uniformi
spec = {"mode":"slots","episode_dir":".","edit":"edit.json","out":"out/test.mp4","size":[640,360],"fps":30,"lufs":-14,
        "placeholder":true,"zoom":0.06}   # percorsi relativi alla cartella dello spec
Ogni slot di edit.json ha "file" (relativo a episode_dir): immagine jpg/png (Ken Burns lento), clip mp4/webm/mov (ritaglio 16:9,
tagliata/ripetuta alla durata dello slot, MUTA, "ss" = secondi di partenza), diagramma png/svg (statico; se "file" e' un .json di
spec viene generato con diagram_render.py). Senza file: card segnaposto colorata con id slot (solo se placeholder=true).
Audio = mp3 delle sezioni, ciascuna riempita fino a end_s-start_s, normalizzato a lufs.
"""
import json, os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
import collage_render as C
import board_render as B


def probe(path):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]))


def cover(im, W, H, margin):
    h, w = im.shape[:2]
    s = max(W * margin / w, H * margin / h)
    im = cv2.resize(im, (int(w * s), int(h * s)), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
    y0, x0 = (im.shape[0] - H) // 2, (im.shape[1] - W) // 2
    return im, (x0, y0)


def clean_alpha(a):
    """Toglie le parti sbiadite/fantasma e i frammenti piccoli."""
    a = np.clip((a.astype(np.float32) / 255 - 0.30) / 0.45, 0, 1)
    m = (a > 0.5).astype(np.uint8)
    n, lbl, st, _ = cv2.connectedComponentsWithStats(m)
    keep = np.zeros_like(m)
    for i in range(1, n):
        if st[i, 4] >= 0.004 * m.size:
            keep[lbl == i] = 1
    keep = cv2.dilate(keep, np.ones((3, 3), np.uint8))
    a = a * keep
    return cv2.GaussianBlur((a * 255).astype(np.uint8), (0, 0), 0.9)


def camera_rect(cx, cy, z, W0, H0):
    """Ritaglio 16:9 della sorgente: centro normalizzato (cx,cy), zoom z (1 = tutta l'altezza). Ritorna X0,Y0,cw,ch in pixel sorgente."""
    ch = H0 / z
    cw = ch * 16 / 9
    X0 = min(max(cx * W0 - cw / 2, 0), W0 - cw)
    Y0 = min(max(cy * H0 - ch / 2, 0), H0 - ch)
    return X0, Y0, cw, ch


def to_screen(shot, sx, sy, W0, H0):
    """Punto sorgente normalizzato -> coordinate schermo normalizzate nell'inquadratura 'shot' (cx,cy,z)."""
    X0, Y0, cw, ch = camera_rect(shot[0], shot[1], shot[2], W0, H0)
    return (sx * W0 - X0) / cw, (sy * H0 - Y0) / ch


def ease_back(x):
    x = min(1.0, max(0.0, x)); c1 = 1.1; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2


def blit(scene, spr, x, y):
    """Compone uno sprite premoltiplicato RGBA su scene (RGB) con clipping; x,y = angolo in alto a sinistra."""
    H, W = scene.shape[:2]; h, w = spr.shape[:2]
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
    if x1 <= x0 or y1 <= y0:
        return
    s = spr[y0 - y:y1 - y, x0 - x:x1 - x]
    a = s[..., 3:4].astype(np.uint16)
    d = scene[y0:y1, x0:x1].astype(np.uint16)
    scene[y0:y1, x0:x1] = (d * (255 - a) // 255 + s[..., :3]).clip(0, 255).astype(np.uint8)


def shade(scene, shd, x, y, k=0.30):
    H, W = scene.shape[:2]; h, w = shd.shape[:2]
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
    if x1 <= x0 or y1 <= y0:
        return
    a = shd[y0 - y:y1 - y, x0 - x:x1 - x].astype(np.float32)[..., None] / 255.0
    scene[y0:y1, x0:x1] = (scene[y0:y1, x0:x1].astype(np.float32) * (1 - k * a)).astype(np.uint8)


def extract_actors(orig, bg, cut_a, act):
    """Attori = cio' che e' sparito dallo sfondo (differenza orig-bg), eventualmente ristretto al ritaglio automatico."""
    d = np.abs(orig.astype(np.int16) - bg.astype(np.int16)).max(axis=2).astype(np.uint8)
    d = cv2.GaussianBlur(d, (0, 0), 2.0)
    m = (d > act.get("thr", 28)).astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    if act.get("within_cut") and cut_a is not None:
        m = cv2.bitwise_and(m, cv2.dilate((cut_a > 40).astype(np.uint8) * 255, np.ones((3, 3), np.uint8), iterations=6))
    n, lbl, st, cen = cv2.connectedComponentsWithStats((m > 0).astype(np.uint8))
    area = m.shape[0] * m.shape[1]
    comps = [i for i in range(1, n) if st[i, 4] >= act.get("min_area", 0.0015) * area]
    if not act.get("split"):
        comps = [None] if comps else []
    out = []
    for i in comps:
        mk = (np.isin(lbl, [j for j in range(1, n) if st[j, 4] >= act.get("min_area", 0.0015) * area]) if i is None else (lbl == i)).astype(np.uint8) * 255
        mk = cv2.dilate(mk, np.ones((3, 3), np.uint8), iterations=2)
        mk = cv2.GaussianBlur(mk, (0, 0), 1.2)
        ys, xs = np.where(mk > 8)
        x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
        a = mk[y0:y1, x0:x1]
        spr = np.dstack([C.premult(orig[y0:y1, x0:x1], a), a])
        shd = cv2.GaussianBlur(np.roll(np.roll(np.pad(a, 30), 14, 0), 9, 1), (0, 0), 14)
        out.append({"x": int(x0), "y": int(y0), "spr": spr, "shd": shd, "cx": (x0 + x1) / 2 / orig.shape[1]})
    out.sort(key=lambda o: o["cx"])
    return out


class Page:
    TR = 0.40  # durata dello scorrimento tra due inquadrature

    def __init__(self, spec, W, H, seed):
        self.id, self.W, self.H = spec["id"], W, H
        self.audio = spec["audio"]
        self.dur = probe(self.audio) + spec.get("gap", 0.25)
        self.fgpush = spec.get("fgpush", 0.035)
        self.base = self.fg = self.shadow = None
        self.shots = [(0.0, 0.5, 0.5, 1.0)]
        if spec.get("image"):
            self.base = cv2.cvtColor(cv2.imread(spec["image"]), cv2.COLOR_BGR2RGB)
            self.H0, self.W0 = self.base.shape[:2]
            if spec.get("shots"):
                self.shots = [tuple(x) for x in spec["shots"]]
            self.actors, self.act = [], spec.get("act", {})
            if spec.get("bg"):
                bgim = cv2.cvtColor(cv2.imread(spec["bg"]), cv2.COLOR_BGR2RGB)
                bgim = cv2.resize(bgim, (self.W0, self.H0), interpolation=cv2.INTER_CUBIC)
                cut_a = None
                if spec.get("cut") and self.act.get("within_cut"):
                    cut_a = clean_alpha(cv2.imread(spec["cut"], cv2.IMREAD_UNCHANGED)[..., 3])
                self.actors = extract_actors(self.base, bgim, cut_a, self.act)
                self.orig_base, self.base = self.base, bgim
                spec = dict(spec); spec.pop("cut", None)
            if spec.get("cut"):
                c = cv2.imread(spec["cut"], cv2.IMREAD_UNCHANGED)
                a = clean_alpha(c[..., 3])
                rgb = cv2.cvtColor(c[..., :3], cv2.COLOR_BGR2RGB)
                self.fg = np.dstack([C.premult(rgb, a), a])
                self.shadow = cv2.GaussianBlur(np.roll(np.roll(a, 20, 0), 13, 1), (0, 0), 20)
        self.boards = []
        for bs in (spec.get("boards") or ([spec["board"]] if spec.get("board") else [])):
            bd = B.Board(bs, W, H, seed + len(self.boards) * 3)
            bd.dur = self.dur
            self.boards.append((float(bs.get("t0", 0.0)), bd))

    def cam(self, tt):
        i = max(k for k, s in enumerate(self.shots) if s[0] <= tt + 1e-6)
        t0 = self.shots[i][0]
        t1 = self.shots[i + 1][0] if i + 1 < len(self.shots) else self.dur
        def state(k, t):
            s = self.shots[k]; e = self.shots[k + 1][0] if k + 1 < len(self.shots) else self.dur
            f = min(1.0, max(0.0, (t - s[0]) / max(e - s[0], 0.1)))
            return s[1], s[2], s[3] * (1 + 0.03 * f)
        cur = state(i, tt)
        if i > 0 and tt - t0 < self.TR:
            prev = state(i - 1, t0)
            e = C.ease_out((tt - t0) / self.TR)
            return tuple(prev[k] + (cur[k] - prev[k]) * e for k in range(3))
        return cur

    def frame(self, tt, gk, paper):
        W, H = self.W, self.H
        if self.base is not None:
            cx, cy, z = self.cam(tt)
            def M(zz):
                X0, Y0, cw, ch = camera_rect(cx, cy, zz, self.W0, self.H0)
                return np.array([[W / cw, 0, -X0 * W / cw], [0, H / ch, -Y0 * H / ch]], np.float64)
            src = self.base
            if self.actors:
                src = self.base.copy(); act = self.act
                d_ = {"left": (-1, 0), "right": (1, 0), "top": (0, -1), "bottom": (0, 1)}
                for k, ac in enumerate(self.actors):
                    te = act.get("t", 0.3) + k * act.get("stagger", 0.0)
                    if tt < te:
                        continue
                    side = act.get("from", "left")
                    if side == "auto":
                        side = "left" if ac["cx"] < 0.5 else "right"
                    vx, vy = d_.get(side, (0, 0))
                    e = ease_back((tt - te) / act.get("dur", 1.2))
                    dist = act.get("dist", 0.0)
                    ox = int(vx * dist * self.W0 * (1 - e) + act.get("drift", 0.0) * self.W0 * (tt - te) * (1 if side != "right" else -1) * (1 if act.get("drift_dir", 1) > 0 else -1))
                    oy = int(vy * dist * self.H0 * (1 - e) + act.get("bob", 0) * np.sin(2 * np.pi * tt / 2.6 + k * 1.3))
                    if act.get("shadow", True):
                        shade(src, ac["shd"], ac["x"] - 30 + ox, ac["y"] - 30 + oy)
                    blit(src, ac["spr"], ac["x"] + ox, ac["y"] + oy)
            fr = cv2.warpAffine(src, M(z), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
            if self.fg is not None:
                e = C.ease_out(min(1.0, tt / max(self.dur * 0.6, 0.1)))
                i = max(k for k, sh_ in enumerate(self.shots) if sh_[0] <= tt + 1e-6)
                dt = tt - self.shots[i][0]
                punch = 0.06 * (1 - C.ease_out(dt / 0.5)) if dt < 0.5 else 0.0   # il pezzo di carta "scatta" a ogni inquadratura
                Mf = M(z * (1.0 + self.fgpush * e + punch))
                sh = cv2.warpAffine(self.shadow, Mf, (W, H), flags=cv2.INTER_LINEAR)
                fr = (fr.astype(np.float32) * (1 - 0.34 * sh[..., None] / 255.0)).astype(np.uint8)
                f = cv2.warpAffine(self.fg, Mf, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
                fr = (fr.astype(np.uint16) * (255 - f[..., 3:4]) // 255 + f[..., :3]).clip(0, 255).astype(np.uint8)
        else:
            fr = paper.copy()
        cur = None
        for t0, bd in self.boards:
            if t0 <= tt + 1e-6:
                cur = (t0, bd)
        if cur:
            cur[1].render(fr, tt - cur[0], gk)
        return fr


def main():
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print(__doc__); return
    if sys.argv[1] == "--refine":
        return refine_edit(sys.argv[2])
    spec = json.load(open(sys.argv[1], encoding="utf-8"))
    if spec.get("mode") == "slots":
        return slots_main(spec, os.path.dirname(os.path.abspath(sys.argv[1])), "--dry" in sys.argv)
    W, H = spec.get("size", [1920, 1080])
    fps, step, seed = spec.get("fps", 30), spec.get("step_fps", 12), spec.get("seed", 7)
    paper = C.paper_bg(W, H, seed)
    pages = []
    for i, ps in enumerate(spec["pages"]):
        ps = dict(ps); ps.setdefault("gap", spec.get("gap", 0.25))
        pages.append(Page(ps, W, H, seed + i * 5)); print("pagina", ps["id"], "ok", flush=True)
    # audio: ogni pagina + silenzio, concatenate, normalizzate
    tmp = tempfile.mkdtemp(prefix="ep_")
    lst = []
    for i, p in enumerate(pages):
        wav = os.path.join(tmp, f"{i:02d}.wav")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", p.audio, "-af", f"apad=pad_dur={spec.get('gap', 0.25)}", "-t", f"{p.dur:.3f}", "-ar", "44100", "-ac", "1", wav], check=True)
        lst.append(f"file '{wav}'")
    open(os.path.join(tmp, "list.txt"), "w").write("\n".join(lst))
    cat = os.path.join(tmp, "voice.wav")
    raw = os.path.join(tmp, "raw.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(tmp, "list.txt"), "-ar", "44100", raw], check=True)
    tgt = spec.get("lufs", -14)
    m = subprocess.run(["ffmpeg", "-i", raw, "-af", f"loudnorm=I={tgt}:TP=-1.5:LRA=7:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    j = json.loads(m[m.rindex("{"):m.rindex("}") + 1])
    af = (f"loudnorm=I={tgt}:TP=-1.5:LRA=7:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:"
          f"measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af", af, "-ar", "44100", cat], check=True)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-i", cat,
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "medium", "-c:a", "aac", "-b:a", "192k", "-shortest", spec["out"]]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    gt, cache = 0.0, {}
    for bi, p in enumerate(pages):
        n = int(round(p.dur * fps))
        for f in range(n):
            t = f / fps
            gk = int((gt + t) * step)
            key = (bi, gk)
            if key not in cache:
                tt = max(0.0, gk / step - gt)
                cache = {key: p.frame(tt, gk, paper)}
            ff.stdin.write(cache[key].tobytes())
        print("renderizzata", p.id, round(gt, 1), flush=True)
        gt += p.dur
    ff.stdin.close(); ff.wait()
    print("ok", spec["out"], round(gt, 1), "s")

# ---------------------------------------------------------------------------------------------------------------------
# MODO SLOT
# ---------------------------------------------------------------------------------------------------------------------
VIDEO_EXT, IMAGE_EXT, DIAGRAM_EXT = (".mp4", ".webm", ".mov", ".mkv"), (".jpg", ".jpeg", ".png", ".webp"), (".svg", ".json")
PH_COLORS = {"stock": (34, 62, 92), "ai": (84, 48, 104), "diagram": (24, 92, 84)}


def refine_edit(ep):
    """Sposta at_s degli slot sui confini di frase reali (audio/align.json: [[char, sec], ...]); interpolazione per caratteri."""
    p = os.path.join(ep, "edit.json"); ed = json.load(open(p, encoding="utf-8"))
    al = json.load(open(os.path.join(ep, "audio", "align.json")))
    for sec in ed["sections"]:
        pts = al[sec["audio"]]; txt = open(os.path.join(ep, "audio", "narration", sec["id"] + ".txt"), encoding="utf-8").read()
        n, L, a_end = len(sec["slots"]), len(txt), pts[-1][1]
        cs, ts = [q[0] for q in pts], [q[1] for q in pts]
        if cs[-1] < L:
            cs.append(L); ts.append(sec["audio_s"])
        sents = [t for c_, t in pts[1:-1]]
        lo, prev = sec["start_s"], sec["start_s"]
        minlen = min(1.5, 0.6 * sec["audio_s"] / n)
        for k, sl in enumerate(sec["slots"]):
            if k == 0:
                sl["at_s"] = round(lo, 2); continue
            ideal = sec["start_s"] + float(np.interp(k / n * L, cs, ts))
            cand = [sec["start_s"] + t for t in sents]
            best = min(cand, key=lambda t: abs(t - ideal)) if cand else ideal
            t = best if abs(best - ideal) <= 0.45 * sec["audio_s"] / n else ideal
            t = max(t, prev + minlen)
            sl["at_s"] = round(t, 2); prev = t
        assert sec["slots"][-1]["at_s"] < sec["end_s"] - 0.5, sec["id"]
    ed["render"] = "slot at_s aligned to sentence starts from audio/align.json (episode_render.py --refine). Media: see slot file fields; missing = placeholder in test render"
    json.dump(ed, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("refined", p)


def slot_plan(ed, fps):
    """Lista piatta di slot con frame di inizio/fine consistenti (nessuna deriva)."""
    plan = []
    for sec in ed["sections"]:
        for i, sl in enumerate(sec["slots"]):
            t1 = sec["slots"][i + 1]["at_s"] if i + 1 < len(sec["slots"]) else sec["end_s"]
            plan.append({**sl, "t0": sl["at_s"], "t1": t1, "sec": sec["id"], "f0": round(sl["at_s"] * fps), "f1": round(t1 * fps)})
    return plan


def placeholder_card(sl, W, H):
    from PIL import Image, ImageDraw, ImageFont
    col = PH_COLORS.get(sl["type"], (60, 60, 60))
    im = Image.new("RGB", (W, H), col); d = ImageDraw.Draw(im)
    for x in range(-H, W, max(W // 16, 12)):  # strisce diagonali: chiaramente un segnaposto
        d.line([(x, H), (x + H, 0)], fill=tuple(min(255, c_ + 14) for c_ in col), width=max(W // 80, 2))
    try:
        fb = ImageFont.truetype("/usr/share/fonts/opentype/inter/InterDisplay-Black.otf", H // 4)
        fs = ImageFont.truetype("/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf", H // 12)
    except OSError:
        fb = fs = ImageFont.load_default()
    d.text((W / 2, H * 0.40), "V %03d" % sl["n"], font=fb, fill=(255, 255, 255), anchor="mm")
    d.text((W / 2, H * 0.66), "PLACEHOLDER  %s" % sl["type"].upper(), font=fs, fill=(255, 214, 90), anchor="mm")
    d.text((W / 2, H * 0.80), "%.1f s - %.1f s  (%.1f s)" % (sl["t0"], sl["t1"], sl["t1"] - sl["t0"]), font=fs, fill=(220, 220, 220), anchor="mm")
    return np.array(im)


def load_still(path, W, H, base, sl):
    """Immagine -> ndarray RGB; svg/json (diagramma) -> png via diagram_render."""
    ext = os.path.splitext(path)[1].lower()
    if ext == ".json":
        import diagram_render as D
        png = os.path.join(tempfile.mkdtemp(prefix="dg_"), "d.png")
        D.render(json.load(open(path, encoding="utf-8")), png, (1920, 1080)); path = png
    elif ext == ".svg":
        png = os.path.join(tempfile.mkdtemp(prefix="dg_"), "d.png")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", path, "-vf", "scale=1920:1080", png], check=True); path = png
    im = cv2.imread(path)
    if im is None:
        raise RuntimeError("cannot read image %s (slot %d)" % (path, sl["n"]))
    return cv2.cvtColor(im, cv2.COLOR_BGR2RGB)


def write_still_segment(img, W, H, fps, nfr, out, zoom, seed, static):
    """Segmento mp4 da un'immagine: cover 16:9 + Ken Burns lento (zoom 1 -> 1+zoom, pan alternato)."""
    margin = 1.0 if static else 1.0 + zoom + 0.02
    big, _ = cover(img, W, H, margin) if not static else (cv2.resize(img, (W, H), interpolation=cv2.INTER_AREA if img.shape[1] > W else cv2.INTER_CUBIC), None)
    bh, bw = big.shape[:2]
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(fps), out], stdin=subprocess.PIPE)
    for f in range(nfr):
        if static:
            fr = big
        else:
            u = f / max(nfr - 1, 1); z = 1.0 + zoom * (u if seed % 2 == 0 else 1 - u)
            cw, ch = min(W * margin / z, bw), min(H * margin / z, bh)
            px = (0.5 + (0.5 - u) * 0.6 * (1 if seed % 3 else -1)) * (bw - cw); py = 0.5 * (bh - ch)
            M = np.array([[W / cw, 0, -px * W / cw], [0, H / ch, -py * H / ch]], np.float64)
            fr = cv2.warpAffine(big, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        ff.stdin.write(np.ascontiguousarray(fr).tobytes())
    ff.stdin.close()
    if ff.wait():
        raise RuntimeError("ffmpeg failed on " + out)


def write_video_segment(src, W, H, fps, nfr, out, ss=0.0):
    """Clip -> segmento: ritaglio centrale 16:9 (cover), ripetuto se piu' corto, muto, esattamente nfr fotogrammi."""
    vf = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,fps={fps}"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-stream_loop", "-1", "-ss", str(ss), "-i", src, "-an", "-vf", vf, "-frames:v", str(nfr),
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", out], check=True)


def normalize_voice(raw, out, tgt):
    m = subprocess.run(["ffmpeg", "-i", raw, "-af", f"loudnorm=I={tgt}:TP=-1.5:LRA=7:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    j = json.loads(m[m.rindex("{"):m.rindex("}") + 1])
    af = (f"loudnorm=I={tgt}:TP=-1.5:LRA=7:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:"
          f"measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af", af, "-ar", "44100", out], check=True)


def slots_main(spec, base, dry=False):
    R = lambda p: p if os.path.isabs(p) else os.path.normpath(os.path.join(base, p))
    ep = R(spec.get("episode_dir", ".")); ed = json.load(open(os.path.join(ep, spec.get("edit", "edit.json")), encoding="utf-8"))
    W, H = spec.get("size", ed.get("size", [1920, 1080])); fps = spec.get("fps", ed.get("fps", 30))
    out = R(spec["out"]); os.makedirs(os.path.dirname(out), exist_ok=True)
    plan = slot_plan(ed, fps); zoom = spec.get("zoom", 0.06); ph = spec.get("placeholder", False)
    tmp = tempfile.mkdtemp(prefix="slots_"); segs, kinds = [], {}
    for sl in plan:
        f = sl.get("file"); path = os.path.join(ep, f) if f else None
        if path and not os.path.exists(path):
            print("MISSING file", f, "slot", sl["n"]); path = None
        ext = os.path.splitext(path)[1].lower() if path else ""
        kind = "video" if ext in VIDEO_EXT else "diagram" if ext in DIAGRAM_EXT else "image" if ext in IMAGE_EXT else "placeholder"
        if kind == "placeholder" and not ph:
            raise SystemExit("slot %d (%s) has no media and placeholder=false" % (sl["n"], sl["type"]))
        kinds[kind] = kinds.get(kind, 0) + 1; sl["kind"] = kind; sl["path"] = path
    print("slots", len(plan), "frames", plan[-1]["f1"], "kinds", kinds, flush=True)
    if dry:
        for sl in plan:
            print("V%03d %-8s %-11s %7.2f-%7.2f f%d-%d %s" % (sl["n"], sl["type"], sl["kind"], sl["t0"], sl["t1"], sl["f0"], sl["f1"], sl["path"] or ""))
        return
    for sl in plan:
        nfr = sl["f1"] - sl["f0"]; seg = os.path.join(tmp, "s%03d.mp4" % sl["n"])
        if sl["kind"] == "video":
            write_video_segment(sl["path"], W, H, fps, nfr, seg, sl.get("ss", 0.0))
        elif sl["kind"] == "placeholder":
            write_still_segment(placeholder_card(sl, W, H), W, H, fps, nfr, seg, 0, sl["n"], True)
        else:
            img = load_still(sl["path"], W, H, base, sl)
            write_still_segment(img, W, H, fps, nfr, seg, zoom, sl["n"], sl["kind"] == "diagram")
        segs.append(seg)
    open(os.path.join(tmp, "v.txt"), "w").write("\n".join("file '%s'" % s for s in segs))
    vid = os.path.join(tmp, "video.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(tmp, "v.txt"), "-c", "copy", vid], check=True)
    lst = []
    for i, sec in enumerate(ed["sections"]):
        wav = os.path.join(tmp, "a%02d.wav" % i); d = sec["end_s"] - sec["start_s"]
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(ep, "audio", sec["audio"]), "-af", f"apad=whole_dur={d:.3f}", "-t", f"{d:.3f}",
                        "-ar", "44100", "-ac", "1", wav], check=True)
        lst.append("file '%s'" % wav)
    open(os.path.join(tmp, "a.txt"), "w").write("\n".join(lst))
    raw, voice = os.path.join(tmp, "raw.wav"), os.path.join(tmp, "voice.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(tmp, "a.txt"), "-ar", "44100", raw], check=True)
    normalize_voice(raw, voice, spec.get("lufs", -14))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", vid, "-i", voice, "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", out], check=True)
    print("ok", out, "video", round(probe(vid), 2), "s audio", round(probe(voice), 2), "s final", round(probe(out), 2), "s")


if __name__ == "__main__":
    main()
