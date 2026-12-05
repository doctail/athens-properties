#!/usr/bin/env python3
"""Map data for the test-vox scene: land (Natural Earth 1:50m via studio/collage/geo/world_50m.json),
an approximate Last Glacial Maximum ice-sheet outline (hand-placed points after the usual LGM reconstructions,
e.g. Ehlers & Gibbard; illustrative, not survey-grade), and the walking route in Ukraine.
Projection: x = (lon + 30) * K, y = (82 - lat) * K * 1.25  (plain cylindrical, stretched a bit vertically).
Writes ../project/src/map.json  (SVG path strings in map pixels).
"""
import json, os, math

HERE = os.path.dirname(os.path.abspath(__file__))
GEO = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", "collage", "geo", "world_50m.json"))
OUT = os.path.join(HERE, "..", "project", "src", "map.json")
K = 40.0
LON0, LAT0, YS = -30.0, 82.0, 1.25
BOX = (-30, -40, 125, 82)


def P(lon, lat):
    return ((lon - LON0) * K, (LAT0 - lat) * K * YS)


def ring_path(ring, step=0.12):
    out, last = [], None
    for lon, lat in ring:
        if last and abs(lon - last[0]) < step and abs(lat - last[1]) < step: continue
        out.append((lon, lat)); last = (lon, lat)
    if len(out) < 4: return ""
    pts = [P(*q) for q in out]
    return "M" + " L".join(f"{x:.0f} {y:.0f}" for x, y in pts) + "Z"


def area(ring):
    return abs(sum(ring[i][0] * ring[i + 1][1] - ring[i + 1][0] * ring[i][1] for i in range(len(ring) - 1))) / 2


d = json.load(open(GEO))
# union of all countries (shapely) so the coastline is the only ink line: no slivers between neighbours
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
polys = []
for k, f in d.items():
    if k in ("land", "antarctica"): continue
    for poly in (f["coordinates"] if f["type"] == "MultiPolygon" else [f["coordinates"]]):
        ring = poly[0]
        if max(p[0] for p in ring) - min(p[0] for p in ring) > 180:  # antimeridian ring (Chukotka)
            ring = [[p[0] + 360 if p[0] < 0 else p[0], p[1]] for p in ring]
        try:
            g = Polygon(ring).buffer(0.02)
        except Exception:
            continue
        if g.is_valid and g.area > 0.08: polys.append(g)
land = unary_union(polys).intersection(box(BOX[0] - 5, BOX[1] - 5, BOX[2] + 5, BOX[3] + 5)).simplify(0.05)
paths = []
for g in getattr(land, "geoms", [land]):
    if g.area < 0.08: continue
    for r in [g.exterior] + list(g.interiors):
        s_ = ring_path(list(r.coords))
        if s_: paths.append(s_)

# LGM ice (approx. 21-20 ka): British-Irish + Fennoscandian + Barents-Kara as one sheet, plus the Alpine cap and Iceland
ICE = [(-11, 53.2), (-10.5, 55.5), (-9, 58), (-6, 60.5), (-2, 62), (3, 64), (8, 68), (14, 71.5), (22, 73.5), (32, 75.5), (45, 77.5),
       (58, 78.5), (70, 78), (78, 76), (74, 73), (66, 69.5), (60, 66.5), (54, 64.5), (47, 62.3), (41, 60.2), (36, 57.6), (32, 55.6),
       (28, 54.6), (24, 53.7), (20, 53.0), (16, 52.6), (12, 52.8), (9, 53.6), (7, 54.3), (4, 54.0), (1.5, 53.0), (-1.5, 52.4),
       (-4.5, 51.7), (-7.5, 51.5), (-10, 51.8)]
ALPS = [(5.6, 45.4), (7.0, 46.6), (9.5, 47.3), (12.5, 47.6), (15.5, 47.4), (14.5, 46.3), (11.5, 46.0), (8.5, 45.6), (6.6, 44.6)]
ICELAND = [(-24.5, 64.2), (-23, 66.8), (-19, 67.2), (-14, 66.8), (-12.5, 65.2), (-15, 63.4), (-20, 63.0), (-23.5, 63.5)]


def smooth_closed(pts):
    q = [P(*p) for p in pts]
    n = len(q); s = ""
    for i in range(n):
        p0, p1, p2 = q[i - 1], q[i], q[(i + 1) % n]
        m1 = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2); m2 = ((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2)
        s += (f"M{m1[0]:.0f} {m1[1]:.0f}" if i == 0 else "") + f" Q{p1[0]:.0f} {p1[1]:.0f} {m2[0]:.0f} {m2[1]:.0f}"
    return s + "Z"


ice = [smooth_closed(ICE), smooth_closed(ALPS), smooth_closed(ICELAND)]
# ice edge as an open polyline for the tracing animation (south edge of the main sheet)
edge = [P(*p) for p in ICE[17:] + ICE[:1]]
# walking route across Ukraine (west -> Mezhyrich, 49.9 N 31.4 E)
route = [P(21.5, 49.95), P(32.5, 49.95)]
RIVERS = [
    [(33.0, 55.8), (31.8, 54.9), (30.4, 54.5), (30.3, 53.9), (30.1, 52.9), (30.4, 51.6), (30.5, 50.45), (31.3, 49.95), (32.06, 49.44),
     (33.4, 49.07), (34.4, 48.6), (35.0, 48.45), (35.1, 47.85), (34.4, 47.57), (33.4, 47.0), (32.6, 46.63), (31.9, 46.55)],
    [(23.2, 49.3), (25.0, 48.9), (26.5, 48.5), (27.8, 48.2), (28.9, 47.5), (29.6, 47.0), (30.1, 46.5), (30.3, 46.2)],
    [(36.6, 54.0), (38.5, 53.0), (39.2, 51.5), (40.2, 50.0), (41.5, 49.3), (42.8, 48.6), (41.5, 47.9), (39.6, 47.3)],
]
rivers = [[[round(c, 1) for c in P(*q)] for q in r] for r in RIVERS]
import random
random.seed(3)
tufts = []
while len(tufts) < 160:
    lon, lat = random.uniform(16, 48), random.uniform(44.3, 53.5)
    if lat < 46.8 and 27.5 < lon < 42: continue  # Black Sea / Azov
    if lon > 46.5 and lat < 47.5: continue  # Caspian
    if lat > 52.6 and lon < 30: continue  # under the ice edge
    tufts.append([round(v) for v in P(lon, lat)])
labels = {"africa": P(18, 12), "asia": P(88, 48), "europe": P(2, 46.5), "ice": P(22, 64), "mez": P(31.4, 49.9), "sahara": P(10, 22)}
W, H = P(BOX[2], BOX[1])
json.dump({"K": K, "YS": YS, "w": round(W), "h": round(H), "land": paths, "ice": ice,
           "edge": [[round(x), round(y)] for x, y in edge], "route": [[round(x), round(y)] for x, y in route],
           "rivers": rivers, "tufts": tufts, "labels": {k: [round(v[0]), round(v[1])] for k, v in labels.items()}}, open(OUT, "w"))
print("land paths", len(paths), "chars", sum(len(p) for p in paths), "map", round(W), round(H))
