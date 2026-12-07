"""Render the pilot for every frame (pose from timeline.py) as cropped RGBA PNGs: the billboard texture for Blender.
python char_frames.py OUTDIR [scale]"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import character, timeline
CROP = (10, 90, 1240, 820)  # canvas units: union of all poses + margin
out = sys.argv[1]; sc = float(sys.argv[2]) if len(sys.argv) > 2 else 0.8
os.makedirs(out, exist_ok=True)
for f in range(timeline.FRAMES):
    im = character.png(scale=sc, uid=f'f{f}', **timeline.pose(f))
    im.crop(tuple(int(v * sc) for v in CROP)).save(os.path.join(out, f'c_{f + 1:04d}.png'))
print('done', timeline.FRAMES)
