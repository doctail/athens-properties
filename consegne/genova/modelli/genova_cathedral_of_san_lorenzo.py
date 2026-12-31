# Cattedrale di San Lorenzo, Genova: navate romaniche a fasce (dal 1100), facciata gotica a tre portali e rosone (XIII sec.),
# torre sinistra con loggia (XV sec.), campanile destro (1522), cupola (1567 circa). Forme semplificate. Facciata verso -x.
import math

W, B, TRIM, ROOF, LEAD, DARK, GLASS, STEP = '#d6cfbf', '#54525a', '#e2dccd', '#807b76', '#8f9693', '#24201b', '#474b58', '#b1a794'
VIEW = dict(fill=.45, z0=.24, z1=.44, scaffold=False, night_sun=.9, night_sky=1.5, lamps=((-52, 0, 6, 3200, (1, .72, .45)), (-48, -30, 12, 1800, (1, .72, .45))))


def parts(y0, y1):
    out = []

    def prism(r, z0, z1, c, y, **k): out.append(dict(t='prism', r=r, z0=z0, z1=z1, c=c, y=y, **k))
    def box(x, y_, hx, hy, z0, z1, c, y, **k): prism([(x - hx, y_ - hy), (x + hx, y_ - hy), (x + hx, y_ + hy), (x - hx, y_ + hy)], z0, z1, c, y, **k)

    def striped(x, y_, hx, hy, z0, z1, y, dy=0.0, a=1.5, b=1.0):
        z = z0; i = 0
        while z < z1 - .05:
            h = min(z1 - z, a if i % 2 == 0 else b)
            box(x, y_, hx, hy, z, z + h, W if i % 2 == 0 else B, y + dy * (z - z0) / (z1 - z0))
            z += h; i += 1

    def disc(x, y_, r, z0, z1, c, y, n=8):
        prism([(x + r * math.cos((i + .5) / n * 6.2832), y_ + r * math.sin((i + .5) / n * 6.2832)) for i in range(n)], z0, z1, c, y)

    def gable_roof(x0, x1, yin, yout, zlow, zhigh, y):       # due falde, colmo lungo x
        for a, b in ((yin, yout),):
            ring = [(x0, a), (x1, a), (x1, b), (x0, b)]
            out.append(dict(t='wedge', r=ring, ax=(0, 1 if a > b else -1), z0=zlow, za=zlow + .2, zb=zhigh, c=ROOF, y=y))

    def window(x, y_, z0, h, half, y, axis='x', c=DARK):     # tre conci scuri impilati = apertura ad arco
        for i in range(3):
            if axis == 'x': box(x, y_, .14, half, z0 + h * i / 3, z0 + h * (i + 1) / 3, c, y)
            else: box(x, y_, half, .14, z0 + h * i / 3, z0 + h * (i + 1) / 3, c, y)

    box(-42, 0, 8, 25, 0, .5, STEP, 1100); box(-41, 0, 6, 23.5, .5, 1.0, STEP, 1100.2)
    # corpo: navata centrale e navate laterali
    striped(4, 0, 38, 8.5, 0, 27, 1100.5, dy=16)
    for s in (-1, 1):
        striped(4, s * 12.5, 38, 4, 0, 17, 1100.8, dy=14)
        for k in range(9): window(-24 + k * 8, s * 16.55, 8, 6, .8, 1114, axis='y')
        for k in range(10): window(-28 + k * 7.4, s * 8.55, 20, 4.5, .7, 1116, axis='y')
        gable_roof(-34, 42, s * 8.5, s * 16.9, 17, 21.5, 1117)
    for s in (-1, 1): gable_roof(-34, 42, 0, s * 9.2, 27, 33, 1118)
    for r, z in ((8.5, 22), (7.6, 23.5), (5.5, 25)):
        disc(42, 0, r, 0 if r == 8.5 else z - 1.5, z, W if r == 8.5 else ROOF, 1118, 16)

    # facciata (XIII secolo)
    striped(-36, 0, 2.2, 8.5, 1.0, 29, 1218, dy=10, a=1.3, b=1.0)
    for s in (-1, 1): striped(-36, s * 12.5, 2.2, 4, 1.0, 19, 1217, dy=8, a=1.3, b=1.0)
    for s in (-1, 1):
        out.append(dict(t='wedge', r=[(-38.2, 0), (-33.8, 0), (-33.8, s * 8.5), (-38.2, s * 8.5)], ax=(0, -s), z0=29, za=29.2, zb=35, c=W, y=1229))
        out.append(dict(t='wedge', r=[(-38.3, s * 8.5), (-33.8, s * 8.5), (-33.8, s * 16.5), (-38.3, s * 16.5)], ax=(0, -s), z0=19, za=19.2, zb=22.5, c=W, y=1229))
    for yy, half, h in ((0, 3.3, 12.5), (-11.2, 2.2, 9), (11.2, 2.2, 9)):     # portali strombati
        for j, (dx, extra, c) in enumerate(((-38.3, 1.8, TRIM), (-38.45, 1.2, B), (-38.6, .6, TRIM))):
            window(dx, yy, 1.0, h + extra, half + extra, 1222 + j * .5, c=c)
        window(-38.85, yy, 1.0, h, half, 1224)
        for s in (-1, 1):
            for k in range(3): box(-39.0 + k * .25, yy + s * (half + .5 + k * .6), .22, .22, 1.0, 1 + h * .62, TRIM, 1225)
        for s in (-1, 1):                                                     # ghimberga
            out.append(dict(t='wedge', r=[(-38.8, yy), (-38.2, yy), (-38.2, yy + s * (half + 2)), (-38.8, yy + s * (half + 2))],
                            ax=(0, -s), z0=h + 2.8, za=h + 3.0, zb=h + 6.5, c=TRIM, y=1226))
    cz, rr = 23.6, 3.8                                                        # rosone
    for i in range(9):
        z = -rr + 2 * rr * (i + .5) / 9; hw = math.sqrt(max(0, rr * rr - z * z))
        box(-38.3, 0, .15, hw, cz + z - rr / 9, cz + z + rr / 9, GLASS, 1228, flat=True)
    ring = [(-38.55, rr * math.cos(i / 24 * 6.2832), cz + rr * math.sin(i / 24 * 6.2832)) for i in range(25)]
    for p0, p1 in zip(ring, ring[1:]): out.append(dict(t='beam', p0=list(p0), p1=list(p1), w=.7, h=.7, c=TRIM, y=1229))
    for i in range(8):
        a = i / 8 * 6.2832
        out.append(dict(t='beam', p0=[-38.6, 0, cz], p1=[-38.6, rr * math.cos(a), cz + rr * math.sin(a)], w=.28, h=.28, c=TRIM, y=1230))

    # torre sinistra (nord, +y): fusto e loggia; non fu mai finita
    striped(-33, 21, 5, 4.5, 1.0, 29, 1230, dy=30)
    window(-38.1, 21, 14, 6, 1.0, 1262)
    box(-33, 21, 5.4, 4.9, 29, 30, TRIM, 1454)
    for x in (-37.4, -34.5, -31.5, -28.6):
        for y_ in (17, 25): box(x, y_, .35, .35, 30, 35.5, TRIM, 1455)
    for y_ in (19.7, 22.3): box(-37.4, y_, .35, .35, 30, 35.5, TRIM, 1455)
    box(-33, 21, 5.4, 4.9, 35.5, 36.6, TRIM, 1456)
    out.append(dict(t='hip', r=[(-38.6, 15.9), (-27.4, 15.9), (-27.4, 26.1), (-38.6, 26.1)], z0=36.6, rh=3.2, c=ROOF, y=1457))

    # campanile destro (sud, -y), completato nel 1522
    striped(-33, -21, 5, 4.5, 1.0, 29, 1231, dy=25)
    window(-38.1, -21, 14, 6, 1.0, 1262)
    box(-33, -21, 5.4, 4.9, 29, 30, TRIM, 1517)
    striped(-33, -21, 4.6, 4.1, 30, 41, 1518, dy=1)
    for x, y_, ax in ((-37.65, -21, 'x'), (-28.35, -21, 'x'), (-33, -25.15, 'y'), (-33, -16.85, 'y')):
        window(x, y_, 32, 7, 1.7, 1519.5, axis=ax)
    box(-33, -21, 5.2, 4.7, 41, 42.2, TRIM, 1520)
    disc(-33, -21, 3.9, 42.2, 49, W, 1521)
    for i in range(8):
        a = i / 8 * 6.2832
        window(-33 + 3.65 * math.cos(a), -21 + 3.65 * math.sin(a), 43.5, 4, .7, 1521.3, axis='x' if i in (0, 4) else 'y') if i % 2 == 0 else None
    disc(-33, -21, 4.3, 49, 50, TRIM, 1521.6)
    out.append(dict(t='dome', cx=-33, cy=-21, rad=3.8, z0=50, hz=4.6, c=LEAD, y=1522))
    box(-33, -21, .2, .2, 54.4, 57.5, DARK, 1522)

    # cupola sull'incrocio
    disc(12, 0, 9.6, 27, 34, W, 1556); disc(12, 0, 10.2, 34, 35, TRIM, 1558)
    disc(12, 0, 8.8, 35, 40, W, 1560); disc(12, 0, 9.4, 40, 41, TRIM, 1561)
    for i in range(8):
        a = i / 8 * 6.2832; x, y_ = 12 + 8.25 * math.cos(a), 8.25 * math.sin(a)
        out.append(dict(t='beam', p0=[x, y_, 35.8], p1=[x, y_, 39.2], w=1.6, h=1.6, c=GLASS, y=1562))
    out.append(dict(t='dome', cx=12, cy=0, rad=8.8, z0=41, hz=10, c=LEAD, y=1565))
    disc(12, 0, 2.2, 50.6, 55, W, 1566)
    out.append(dict(t='dome', cx=12, cy=0, rad=2.2, z0=55, hz=2.2, c=LEAD, y=1567))
    box(12, 0, .18, .18, 57, 60.5, DARK, 1567)
    return out
