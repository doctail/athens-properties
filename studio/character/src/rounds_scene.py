"""In-scene QA round: reference (style quality) | our frames | Dave crop at 300 px and 100 px | notes.
python rounds_scene.py OUT.png "notes|..." frame1.png frame2.png ..."""
import sys
from PIL import Image, ImageDraw, ImageFont
REF = '/root/.claude/uploads/eb640bce-1f26-5fe1-82df-d66ff0deecc6/3ba6f25c-image.png'
FB = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Bold.otf', 26)
FS = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Medium.otf', 21)
out, notes, frames = sys.argv[1], sys.argv[2], sys.argv[3:]
B = Image.new('RGB', (2000, 1180), (28, 26, 32)); d = ImageDraw.Draw(B)
ref = Image.open(REF).convert('RGB').crop((0, 0, 1170, 2080)).resize((450, 800))
d.text((20, 12), 'REFERENCE (style quality)', font=FB, fill='white'); B.paste(ref, (20, 46))
d.text((500, 12), 'OURS in the 3D scene', font=FB, fill='white')
x = 500
for p in frames[:3]:
    im = Image.open(p).convert('RGB').resize((450, 800)); B.paste(im, (x, 46)); x += 465
last = Image.open(frames[-1]).convert('RGB')
W, H = last.size
crop = last.crop((int(W * 0.2), int(H * 0.40), int(W * 0.8), int(H * 0.80)))
d.text((20, 862), 'Dave @300 px / @100 px (from the frame)', font=FB, fill='white')
B.paste(crop.resize((300, 200)), (20, 896)); B.paste(crop.resize((100, 67)), (340, 896))
rc = Image.open(REF).convert('RGB').crop((250, 1100, 900, 1560))
B.paste(rc.resize((300, 212)), (460, 896)); B.paste(rc.resize((100, 71)), (780, 896)); d.text((460, 1112), 'ref crop @300 / @100', font=FS, fill='#aaa')
y = 870
for line in notes.split('|'):
    d.text((920, y), '- ' + line, font=FS, fill='white'); y += 30
B.save(out)
