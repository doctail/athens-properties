# Lanterna di Genova: scoglio, bastione, torre medievale (1128, forma approssimata; danneggiata 1514), torre del 1543
# (due fusti quadrati con terrazze merlate, lanterna a vetri). Metri; facciata con lo stemma verso -y.
import math, random

WALL, TRIM, OLD, ROCK, ROCK2, BAST, DARK = '#c6b89c', '#ded5c0', '#a89c88', '#857b6e', '#948a7b', '#a2957f', '#24201b'
GLASS, COPPER, WHITE, RED = '#7f9ba0', '#6f8c80', '#cabc9f', '#c3b497'
VIEW = dict(fill=.62, z0=.53, z1=.64, scaffold=False, night_sun=1.3, night_sky=1.8, lamps=((0, 0, 84, 5200, (1, .86, .55)), (-9, -24, 22, 2600, (1, .72, .45)), (10, -16, 52, 1600, (1, .72, .45))))


def parts(y0, y1):
    out = []
    rnd = random.Random(7)

    def prism(r, z0, z1, c, y, **k): out.append(dict(t='prism', r=r, z0=z0, z1=z1, c=c, y=y, **k))
    def box(x, y_, hx, hy, z0, z1, c, y, **k): prism([(x - hx, y_ - hy), (x + hx, y_ - hy), (x + hx, y_ + hy), (x - hx, y_ + hy)], z0, z1, c, y, **k)

    # scoglio: strati irregolari che si restringono
    for i, r in enumerate((27, 24.5, 22, 19.5, 17.5, 16)):
        ring = [((r + rnd.uniform(-2.5, 2.5)) * math.cos(a / 14 * 6.2832), (r + rnd.uniform(-2.5, 2.5)) * math.sin(a / 14 * 6.2832)) for a in range(14)]
        prism(ring, i * 2.6, (i + 1) * 2.6, ROCK if i % 2 else ROCK2, 1128.0 + i * .001)
    Z = 15.6
    box(0, 0, 12, 12, Z, Z + 4, BAST, 1128.01); box(0, 0, 12.6, 12.6, Z + 4, Z + 4.7, TRIM, 1128.02)
    Z += 4.7
    # torre medievale (sparisce con la ricostruzione)
    for i in range(10):
        box(0, 0, 4.6, 4.6, Z + i * 2.6, Z + (i + 1) * 2.6, OLD, 1128.03 + i * .001, d=1514)
    for s in (-1, 0, 1):
        for t in (-1, 0, 1):
            if s or t: box(s * 4.2, t * 4.2, .9, .9, Z + 26, Z + 27.8, OLD, 1128.0, d=1514)

    def gallery(z, half, y):
        for k in range(9):                                   # beccatelli
            u = -half + 2 * half * k / 8
            for s in (-1, 1):
                box(u, s * (half + .55), .28, .55, z - 1.6, z, TRIM, y); box(s * (half + .55), u, .55, .28, z - 1.6, z, TRIM, y)
        box(0, 0, half + 1.4, half + 1.4, z, z + 1.0, TRIM, y + .2)
        for s in (-1, 1):
            box(0, s * (half + 1.15), half + 1.4, .25, z + 1.0, z + 2.0, WALL, y + .4)
            box(s * (half + 1.15), 0, .25, half + 1.4, z + 1.0, z + 2.0, WALL, y + .4)
        for k in range(7):                                   # merli
            u = -(half + .9) + 2 * (half + .9) * k / 6
            for s in (-1, 1):
                box(u, s * (half + 1.15), .45, .3, z + 2.0, z + 3.0, TRIM, y + .6); box(s * (half + 1.15), u, .3, .45, z + 2.0, z + 3.0, TRIM, y + .6)

    def windows(z, half, y):
        for s in (-1, 1):
            for i in range(3): box(s * (half + .02), 0, .12, .55, z + i * .9, z + (i + 1) * .9, DARK, y)
            for i in range(3): box(0, s * (half + .02), .55, .12, z + i * .9 + 9, z + (i + 1) * .9 + 9, DARK, y)

    # fusto basso 1543
    for i in range(13):
        box(0, 0, 5.6, 5.6, Z + i * 2.7, Z + (i + 1) * 2.7, WALL, 1540 + i * .1)
    windows(Z + 6, 5.6, 1541); windows(Z + 20, 5.6, 1542)
    for z in (Z + 11.6, Z + 23.4): box(0, 0, 5.9, 5.9, z, z + .5, TRIM, 1541.8)
    G1 = Z + 35.1; gallery(G1, 5.6, 1542)
    # riquadro in pietra sul lato -y (niente croce: il proprietario non la vuole)
    front = -5.72
    box(0, front, 2.7, .12, Z + 25, Z + 31.4, WHITE, 1542.6, flat=True)
    prism([(-.55, front - .2), (.55, front - .2), (.55, front), (-.55, front)], Z + 25, Z + 31.4, RED, 1542.7, flat=True)
    box(0, front - .1, 2.7, .1, Z + 27.7, Z + 28.8, RED, 1542.8, flat=True)
    # fusto alto
    Z2 = G1 + 1.0
    for i in range(8):
        box(0, 0, 4.1, 4.1, Z2 + i * 2.6, Z2 + (i + 1) * 2.6, WALL, 1542.2 + i * .05)
    windows(Z2 + 4, 4.1, 1542.6)
    G2 = Z2 + 20.8; gallery(G2, 4.1, 1542.7)

    def disc(r, z0, z1, c, y, n=8):
        prism([(r * math.cos((i + .5) / n * 6.2832), r * math.sin((i + .5) / n * 6.2832)) for i in range(n)], z0, z1, c, y)

    T = G2 + 1.0
    disc(3.3, T, T + 2.2, TRIM, 1543.0); disc(2.7, T + 2.2, T + 6.2, GLASS, 1543.0)
    for i in range(8):
        a = (i + .5) / 8 * 6.2832
        box(2.75 * math.cos(a), 2.75 * math.sin(a), .16, .16, T + 2.2, T + 6.2, COPPER, 1543.0)
    disc(3.2, T + 6.2, T + 6.8, TRIM, 1543.0)
    out.append(dict(t='dome', cx=0, cy=0, rad=3.0, z0=T + 6.8, hz=2.8, c=COPPER, y=1543.0))
    box(0, 0, .14, .14, T + 9.4, T + 13, DARK, 1543.0)
    return out
