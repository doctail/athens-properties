#!/usr/bin/env python3
"""Render simple technical diagrams (no title, big numbers, American English labels) from a small JSON spec.

Uso: diagram_render.py spec.json [-o out.png] [--size 1920x1080] [--svg]
     diagram_render.py <dir>            # renders every *.json in the dir to PNG next to it
Spec = {"type": <name>, ...}. Types: clock, big_numbers, decks, bars, rotation, rotation_clock, checklist, bunk_cap,
rule_card, route, questions, steps, countdown. See DIAGRAMS below for the fields (all have defaults).
Needs matplotlib (pip install matplotlib). Layout is in a 1920x1080 space and scaled to the requested size.
"""
import argparse, glob, json, math, os, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Wedge, Circle, Polygon, Rectangle

W, H = 1920, 1080
BG, PANEL, LINE = "#0e1726", "#18243a", "#2c3e5c"
TEXT, MUTED = "#f2f5fa", "#8da0bd"
ACC, BLUE, RED, GREEN = "#f5a623", "#4fc3f7", "#e5534b", "#5fcf8a"
FONT = ["Inter", "DejaVu Sans"]


class Canvas:
    def __init__(self, size):
        sw, sh = size
        self.fig = plt.figure(figsize=(sw / 100, sh / 100), dpi=100, facecolor=BG)
        self.ax = self.fig.add_axes([0, 0, 1, 1])
        self.ax.set_xlim(0, W); self.ax.set_ylim(H, 0); self.ax.axis("off")
        self.k = sw / W * 100 / 100  # px of layout -> px of output

    def text(self, x, y, s, px=40, color=TEXT, weight="bold", ha="center", va="center", wrap=None, **kw):
        if wrap:
            import textwrap
            s = "\n".join(textwrap.wrap(s, max(8, int(wrap / (px * 0.55)))))
        self.ax.text(x, y, s, fontsize=px * self.k * 0.72, color=color, fontweight=weight, ha=ha, va=va, family=FONT, linespacing=1.25, **kw)

    def box(self, x, y, w, h, fc=PANEL, ec=LINE, r=28, lw=2, alpha=1.0):
        self.ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", fc=fc, ec=ec, lw=lw * self.k, alpha=alpha))

    def rect(self, x, y, w, h, fc, ec="none", alpha=1.0):
        self.ax.add_patch(Rectangle((x, y), w, h, fc=fc, ec=ec, alpha=alpha))

    def line(self, xs, ys, color=LINE, lw=3, z=2):
        self.ax.plot(xs, ys, color=color, lw=lw * self.k, solid_capstyle="round", zorder=z)

    def save(self, path, svg=False):
        self.fig.savefig(path, facecolor=BG, format="svg" if svg else None)
        plt.close(self.fig)


def note(c, s):
    if s:
        c.text(W / 2, 1010, s, 34, MUTED, "normal")


def d_clock(c, sp):
    tot, val = sp.get("total", 17), sp.get("value", 0)
    cx, cy, R = W / 2, 490, 380
    c.ax.add_patch(Circle((cx, cy), R + 30, fc=PANEL, ec=LINE, lw=4 * c.k))
    if val > 0:  # filled arc, 0 at the top, clockwise
        c.ax.add_patch(Wedge((cx, cy), R, -90, -90 + 360 * val / tot, fc=ACC, alpha=0.9, ec="none"))
    c.ax.add_patch(Circle((cx, cy), R * 0.62, fc=BG, ec="none"))
    for h in range(tot):
        a = math.radians(90 - 360 * h / tot)
        c.line([cx + (R - 6) * math.cos(a), cx + (R + 22) * math.cos(a)], [cy - (R - 6) * math.sin(a), cy - (R + 22) * math.sin(a)], MUTED, 4)
        if h % sp.get("label_every", 1) == 0:
            c.text(cx + (R + 62) * math.cos(a), cy - (R + 62) * math.sin(a), str(h), 34, MUTED)
    a = math.radians(90 - 360 * val / tot)
    c.line([cx, cx + R * 0.95 * math.cos(a)], [cy, cy - R * 0.95 * math.sin(a)], TEXT, 10)
    c.text(cx, cy - 10, sp.get("center", f"{val} h"), 190, TEXT)
    c.text(cx, 1000, sp.get("sub", ""), 46, MUTED, "normal")
    note(c, sp.get("note"))


def d_big_numbers(c, sp):
    items, show = sp["items"], sp.get("show", len(sp["items"]))
    n = len(items); gap = 40; cw = (W - 160 - gap * (n - 1)) / n; y0, h = 230, 600
    for i, it in enumerate(items):
        x = 80 + i * (cw + gap)
        on = i < show
        c.box(x, y0, cw, h, PANEL if on else BG, LINE if on else PANEL)
        if not on:
            continue
        big = it["value"]
        px = min(220, int(cw / max(len(big), 3) * 1.5))
        c.text(x + cw / 2, y0 + 200, big, px, it.get("color", ACC))
        c.text(x + cw / 2, y0 + 360, it.get("unit", ""), 58, TEXT)
        c.text(x + cw / 2, y0 + 460, it.get("label", ""), 42, MUTED, "normal")
        c.text(x + cw / 2, y0 + 525, it.get("sub", ""), 40, MUTED, "normal")
    note(c, sp.get("note"))


def d_decks(c, sp):
    labels = sp.get("labels", ["Upper deck", "Main deck", "Lower deck"])
    x0, w, hh, gap = 330, 1260, 170, 22
    y0 = 200
    hi = sp.get("highlight", -1)
    for i, lb in enumerate(labels):
        y = y0 + i * (hh + gap)
        col = ACC if i == hi else BLUE
        c.box(x0, y, w, hh, PANEL, col, r=60, lw=5)
        c.text(x0 + w / 2, y + hh / 2, lb, 58, TEXT)
    c.text(190, 540, sp.get("big", "3"), 340, ACC)
    c.text(190, 760, sp.get("big_label", "decks"), 56, MUTED, "normal")
    c.text(1745, 540, sp.get("right", ""), 60, MUTED, "normal")
    note(c, sp.get("note"))


def d_bars(c, sp):
    bars, mx = sp["bars"], sp.get("max", max(b["value"] for b in sp["bars"]))
    x0, wmax, bh, gap = 150, 1000, 150, 90
    y0 = 540 - (len(bars) * bh + (len(bars) - 1) * gap) / 2
    for i, b in enumerate(bars):
        y = y0 + i * (bh + gap)
        c.text(x0, y - 36, b["label"], 44, MUTED, "normal", ha="left")
        c.box(x0, y, wmax, bh, PANEL, LINE, r=30)
        c.box(x0, y, max(wmax * b["value"] / mx, 60), bh, b.get("color", ACC), "none", r=30)
        c.text(x0 + wmax + 40, y + bh / 2, b["display"], 110, TEXT, ha="left")
    note(c, sp.get("note"))


def d_rotation(c, sp):
    groups, tot = sp.get("groups", ["Group A", "Group B", "Group C"]), sp.get("total", 17)
    x0, wd, rh, gap, y0 = 360, 1380, 130, 50, 250
    for h in range(tot + 1):
        x = x0 + wd * h / tot
        c.line([x, x], [y0 - 30, y0 + len(groups) * (rh + gap) + (rh + gap if sp.get("coverage") else 0) - gap + 10], LINE, 2, 0)
        if h % 2 == 0 or h == tot:
            c.text(x, y0 - 62, str(h), 34, MUTED)
    segs = sp.get("segments") or [[[0, 3, "duty"], [3, 7, "rest"], [7, 17, "duty"]],
                                  [[0, 7, "duty"], [7, 11, "rest"], [11, 17, "duty"]],
                                  [[0, 11, "duty"], [11, 15, "rest"], [15, 17, "duty"]]]
    for i, g in enumerate(groups):
        y = y0 + i * (rh + gap)
        c.text(x0 - 40, y + rh / 2, g, 50, TEXT, ha="right")
        for a, b, st in segs[i]:
            c.box(x0 + wd * a / tot + 3, y, wd * (b - a) / tot - 6, rh, ACC if st == "duty" else BLUE, "none", r=18)
            c.text(x0 + wd * (a + b) / 2 / tot, y + rh / 2, "on duty" if st == "duty" else "rest", 40, BG)
    if sp.get("coverage"):
        y = y0 + len(groups) * (rh + gap)
        c.box(x0, y, wd, rh, "none", GREEN, r=18, lw=5)
        c.text(x0 + wd / 2, y + rh / 2, "Someone is always on duty", 56, GREEN)
    c.text(W / 2, 960, "hours into the flight", 34, MUTED, "normal")
    note(c, sp.get("note", "Illustration. Schedule set by each airline."))


def d_rotation_clock(c, sp):
    gr = sp.get("groups", ["A", "B", "C"]); n = len(gr); act = sp.get("active", 0)
    cx, cy, R = W / 2, 500, 340
    for i, g in enumerate(gr):
        a1 = 90 - 360 * i / n; a0 = 90 - 360 * (i + 1) / n
        c.ax.add_patch(Wedge((cx, cy), R, -a1 + 1.5, -a0 - 1.5, fc=BLUE if i == act else LINE, ec=BG, lw=3 * c.k, width=R * 0.42))
        am = math.radians((a0 + a1) / 2)
        c.text(cx + R * 0.79 * math.cos(am), cy - R * 0.79 * math.sin(am), g, 90, BG if i == act else TEXT)
    c.text(cx, cy - 20, sp.get("center", "1 of %d" % n), 110, TEXT)
    c.text(cx, cy + 90, sp.get("sub", "groups resting"), 44, MUTED, "normal")
    note(c, sp.get("note", "Illustration. Schedule set by each airline."))


def d_checklist(c, sp):
    items, show = sp["items"], sp.get("show", len(sp["items"]))
    n = len(items); rh, gap = 175, 30
    y0 = 540 - (n * rh + (n - 1) * gap) / 2
    for i, it in enumerate(items):
        y = y0 + i * (rh + gap); on = i < show
        c.box(150, y, 1620, rh, PANEL if on else BG, ACC if (on and i == show - 1) else (LINE if on else PANEL), lw=4 if i == show - 1 else 2)
        if on:
            c.text(300, y + rh / 2, it["big"], 110, ACC)
            c.text(480, y + rh / 2 - 28, it["label"], 54, TEXT, ha="left")
            c.text(480, y + rh / 2 + 38, it.get("sub", ""), 38, MUTED, "normal", ha="left")
    note(c, sp.get("note"))


def bunk(c, x, y, w=190, h=90, filled=False, crossed=False):
    c.box(x, y, w, h, BLUE if filled else PANEL, BLUE, r=18, lw=4)
    c.box(x + 12, y + 12, 52, h - 24, TEXT if filled else LINE, "none", r=12)  # pillow
    if crossed:
        c.line([x - 14, x + w + 14], [y - 14, y + h + 14], RED, 10)
        c.line([x - 14, x + w + 14], [y + h + 14, y - 14], RED, 10)


def d_bunk_cap(c, sp):
    nb, occ = sp.get("bunks", 6), sp.get("occupied", 4)
    cols = 3; x0 = W / 2 - (cols * 190 + (cols - 1) * 60) / 2
    for i in range(nb):
        r, k = divmod(i, cols)
        bunk(c, x0 + k * 250, 230 + r * 170, filled=i < occ)
    c.text(W / 2, 640, f"{occ}  ≤  {nb}", 230, ACC)
    c.text(W / 2, 800, sp.get("caption", "people in the rest area  ≤  bunks installed"), 54, TEXT)
    note(c, sp.get("note", "Illustration"))


def d_rule_card(c, sp):
    ph = sp["phases"]; n = len(ph); gap = 50; cw = (W - 300 - gap * (n - 1)) / n
    for i, p in enumerate(ph):
        x = 150 + i * (cw + gap)
        ok = not p.get("blocked", False)
        c.box(x, 230, cw, 640, PANEL, GREEN if ok else RED, lw=5)
        bunk(c, x + cw / 2 - 95, 330, filled=ok, crossed=not ok)
        c.text(x + cw / 2, 560, p["label"], 78, TEXT)
        c.text(x + cw / 2, 690, p.get("status", "closed" if not ok else "allowed"), 90, RED if not ok else GREEN)
        c.text(x + cw / 2, 790, p.get("sub", ""), 38, MUTED, "normal")
    note(c, sp.get("note"))


def plane(c, x, y, s=46, color=ACC):
    c.ax.add_patch(Polygon([(x + s, y), (x - s * .8, y - s * .65), (x - s * .4, y), (x - s * .8, y + s * .65)], fc=color, ec="none"))


def d_route(c, sp):
    tot, hr = sp.get("total", 17), sp.get("hour", 6)
    x0, x1, y = 200, 1720, 560
    c.line([x0, x1], [y, y], LINE, 10)
    xp = x0 + (x1 - x0) * hr / tot
    c.line([x0, xp], [y, y], ACC, 10)
    for h in range(tot + 1):
        x = x0 + (x1 - x0) * h / tot
        c.line([x, x], [y + 12, y + 32 if h % 5 else y + 48], MUTED, 3)
        if h % 5 == 0 or h == tot:
            c.text(x, y + 88, str(h), 36, MUTED)
    plane(c, xp, y)
    c.text(W / 2, 280, f"HOUR {hr}", 230, TEXT)
    c.text(W / 2, 410, sp.get("sub", f"of {tot}"), 56, MUTED, "normal")
    note(c, sp.get("note", "Illustrative 17-hour flight"))


def d_questions(c, sp):
    qs, show = sp["questions"], sp.get("show", len(sp["questions"]))
    n = len(qs); gap = 40; cw = (W - 160 - gap * (n - 1)) / n
    for i, q in enumerate(qs):
        x = 80 + i * (cw + gap); on = i < show
        c.box(x, 220, cw, 620, PANEL if on else BG, ACC if on else PANEL, lw=4)
        if on:
            c.text(x + cw / 2, 400, "?", 300, ACC)
            c.text(x + cw / 2, 640, q, 46, TEXT, wrap=cw - 60)
    note(c, sp.get("note"))


def wrap(s, n):  # not used by text() (labels are short); kept for specs with manual "\n"
    return s


def d_steps(c, sp):
    st, show = sp["steps"], sp.get("show", len(sp["steps"]))
    n = len(st); x0, x1, y = 210, 1710, 520
    c.line([x0, x1], [y, y], LINE, 10)
    for i, s in enumerate(st):
        x = x0 + (x1 - x0) * i / (n - 1); on = i < show
        c.ax.add_patch(Circle((x, y), 62, fc=ACC if on else PANEL, ec=ACC if on else LINE, lw=4 * c.k, zorder=3))
        c.text(x, y, str(i + 1), 70, BG if on else MUTED, zorder=4)
        c.text(x, y + 150, s, 44, TEXT if on else MUTED)
    note(c, sp.get("note"))


def d_countdown(c, sp):
    p = sp.get("progress", 0.0)
    x0, w, y, h = 200, 1520, 600, 120
    c.box(x0, y, w, h, PANEL, LINE, r=40)
    c.box(x0, y, max(w * p, 80), h, ACC, "none", r=40)
    c.text(x0, y + 190, str(sp.get("from", 16)), 60, MUTED, ha="center")
    c.text(x0 + w, y + 190, str(sp.get("to", 17)), 60, MUTED, ha="center")
    c.text(W / 2, 280, sp.get("big", "Hour 16"), 240, TEXT)
    c.text(W / 2, 460, sp.get("stage", ""), 70, ACC)
    note(c, sp.get("note"))


DIAGRAMS = {"clock": d_clock, "big_numbers": d_big_numbers, "decks": d_decks, "bars": d_bars, "rotation": d_rotation,
            "rotation_clock": d_rotation_clock, "checklist": d_checklist, "bunk_cap": d_bunk_cap, "rule_card": d_rule_card,
            "route": d_route, "questions": d_questions, "steps": d_steps, "countdown": d_countdown}


def render(spec, out, size=(W, H), svg=False):
    c = Canvas(size)
    DIAGRAMS[spec["type"]](c, spec)
    c.save(out, svg)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec", help="spec.json or a directory of specs")
    ap.add_argument("-o", "--out")
    ap.add_argument("--size", default="1920x1080")
    ap.add_argument("--svg", action="store_true")
    a = ap.parse_args()
    size = tuple(int(v) for v in a.size.split("x"))
    ext = ".svg" if a.svg else ".png"
    files = sorted(glob.glob(os.path.join(a.spec, "*.json"))) if os.path.isdir(a.spec) else [a.spec]
    for f in files:
        sp = json.load(open(f, encoding="utf-8"))
        out = a.out if (a.out and len(files) == 1) else os.path.splitext(f)[0] + ext
        render(sp, out, size, a.svg)
        print("ok", out, flush=True)


if __name__ == "__main__":
    main()
