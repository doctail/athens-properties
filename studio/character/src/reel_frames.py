"""Nico sprites for the reel: one RGBA PNG per frame (pose from reel_timeline), big in the close shots.
python -u reel_frames.py --out DIR [--frames 1,21,41 | --frames 1-240] [--px 1600 --px-close 4200]
Writes DIR/c_####.png (frame numbers 1-based) and DIR/walk.json (feet x per frame, metres)."""
import argparse, json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nico as D, reel_timeline as TL

ap = argparse.ArgumentParser()
ap.add_argument('--out', required=True); ap.add_argument('--frames', default=f'1-{TL.FRAMES}')
ap.add_argument('--px', type=int, default=1600); ap.add_argument('--px-close', type=int, default=4200)
A = ap.parse_args()


def parse_frames(s):
    if '-' in s and ',' not in s:
        a, b = [int(v) for v in s.split('-')]; return list(range(a, b + 1))
    return [int(v) for v in s.split(',') if v]


os.makedirs(A.out, exist_ok=True)
json.dump(dict(x_m=[TL.nico_x(f) for f in range(TL.FRAMES)]), open(os.path.join(A.out, 'walk.json'), 'w'))
t0 = time.time(); fs = parse_frames(A.frames)
for f in fs:
    fr = f - 1
    if not TL.nico_visible(fr / TL.FPS): continue
    px = A.px_close if TL.shot_of(fr / TL.FPS) in TL.CLOSE_SHOTS else A.px
    D.png(os.path.join(A.out, f'c_{f:04d}.png'), 700, 900, px_w=px, **TL.pose(fr))
print(f'[build] sprite: {len(fs)} fotogrammi in {time.time() - t0:.1f} s', flush=True)
