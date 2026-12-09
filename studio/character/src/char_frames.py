"""Render Dave for every frame (pose from timeline.py) as RGBA PNGs (billboard texture) + walk.json (foot-locked x).
python char_frames.py OUTDIR [px_w]"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nico as D, timeline as TL
out = sys.argv[1]; pw = int(sys.argv[2]) if len(sys.argv) > 2 else 960
os.makedirs(out, exist_ok=True)
xs = TL.walk_x()
json.dump(dict(x_units=xs, unit_m=TL.UNIT_M), open(os.path.join(out, 'walk.json'), 'w'))
for fr in range(TL.FRAMES):
    D.png(os.path.join(out, f'c_{fr + 1:04d}.png'), 700, 900, px_w=pw, **TL.pose(fr))
print('frames', TL.FRAMES, 'walk m', round(xs[-1] * TL.UNIT_M, 2))
