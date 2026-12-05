#!/usr/bin/env python3
"""Paper textures for the collage world (all procedural, seamless: FFT noise is periodic by construction).
  paper.png   1024 px tile, grey-scale multiply map (white = untouched): mottling + fibres + speckles
  grain0-2.png 960x960 fine film/paper grain for the final screen overlay (3 variants, swapped every 2 frames)
Usage: python3 tex.py
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "project", "public", "tex")
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(5)


def fnoise(n, beta):
    """periodic 1/f^beta noise, normalised to [-1,1]"""
    fx = np.fft.fftfreq(n)[:, None]; fy = np.fft.fftfreq(n)[None, :]
    f = np.sqrt(fx ** 2 + fy ** 2); f[0, 0] = 1
    X = (rng.normal(size=(n, n)) + 1j * rng.normal(size=(n, n))) / f ** beta
    X[0, 0] = 0
    y = np.real(np.fft.ifft2(X))
    return y / np.abs(y).max()


N = 1024
m = 1.0 - 0.055 * (fnoise(N, 1.6) * 0.5 + 0.5) - 0.03 * (fnoise(N, 0.9) * 0.5 + 0.5)
img = Image.fromarray((np.clip(m, 0, 1) * 255).astype(np.uint8), "L")
d = ImageDraw.Draw(img)
# fibres: short curved strokes, wrapped so the tile stays seamless
for i in range(700):
    x, y = rng.uniform(0, N, 2)
    L = rng.uniform(6, 26); a = rng.uniform(0, np.pi)
    c = int(rng.uniform(226, 245))
    pts = [(x + np.cos(a) * L * k / 4 + rng.normal(0, 0.6), y + np.sin(a) * L * k / 4 + rng.normal(0, 0.6)) for k in range(5)]
    for ox in (-N, 0, N):
        for oy in (-N, 0, N):
            d.line([(px + ox, py + oy) for px, py in pts], fill=c, width=1)
for i in range(260):
    x, y = rng.uniform(0, N, 2); r = rng.uniform(0.4, 1.0)
    d.ellipse([x - r, y - r, x + r, y + r], fill=int(rng.uniform(205, 232)))
img = img.filter(ImageFilter.GaussianBlur(0.5))
img.save(os.path.join(OUT, "paper.png"))
for k in range(3):
    g = rng.normal(0, 1, (960, 960))
    g = np.array(Image.fromarray(((g * 0.5 + 0.5) * 255).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))).astype(float) / 255
    g = 1.0 - 0.10 * np.abs(g - 0.5) * 2
    Image.fromarray((g * 255).astype(np.uint8), "L").save(os.path.join(OUT, f"grain{k}.png"))
print("textures ok")
