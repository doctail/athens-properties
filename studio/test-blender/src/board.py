"""Round board: reference crop (left) vs our pilot at large / 300 px / 100 px, on a sunset-orange backdrop.
python board.py NN "note line 1|note line 2|..."   -> qa/rounds/rNN.png"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(__file__))
import importlib, character
importlib.reload(character)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
n = int(sys.argv[1]); notes = sys.argv[2].split('|') if len(sys.argv) > 2 else []
BG = (236, 150, 92)
ref = Image.open(os.path.join(ROOT, 'reference/ref_char.png')).convert('RGB')  # 650x450
W, H = 1900, 1060
bd = Image.new('RGB', (W, H), (30, 28, 34)); dr = ImageDraw.Draw(bd)
try:
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 22); fb = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 26)
except OSError:
    f = fb = ImageFont.load_default()
bd.paste(ref.resize((780, 540)), (20, 60)); dr.text((20, 20), 'REFERENCE', fill='white', font=fb)
big = character.png(scale=0.6)  # 780x540
panel = Image.new('RGB', big.size, BG); panel.paste(big, (0, 0), big); bd.paste(panel, (830, 60)); dr.text((830, 20), f'ROUND {n:02d}  large', fill='white', font=fb)
for i, (w, x) in enumerate(((300, 1630 - 300 + 260), (100, 1660 + 120))):
    pass
m = character.png(scale=300 / 1300); p = Image.new('RGB', m.size, BG); p.paste(m, (0, 0), m); bd.paste(p, (20, 640)); dr.text((20, 610), '300 px', fill='white', font=fb)
s = character.png(scale=100 / 1300); p = Image.new('RGB', s.size, BG); p.paste(s, (0, 0), s); bd.paste(p, (340, 640)); dr.text((340, 610), '100 px', fill='white', font=fb)
r1 = ref.resize((300, 208)); bd.paste(r1, (20, 860)); r2 = ref.resize((100, 69)); bd.paste(r2, (340, 860)); dr.text((460, 880), '<- reference at same sizes', fill='#aaa', font=f)
# expressions strip
ex = [dict(eyes='closed', mouth='o'), dict(eyes='half', mouth='line'), dict(eyes='open', mouth='O', look=(0, -4)), dict(eyes='wide', mouth='line', look=(6, -6))]
for i, kw in enumerate(ex[:3] if len(sys.argv) > 3 else ex):
    e = character.png(scale=0.26, **kw).crop((0, 0, 220, 170)); p = Image.new('RGB', e.size, BG); p.paste(e, (0, 0), e); bd.paste(p, (830 + i * 230, 640))
dr.text((830, 610), 'expressions', fill='white', font=fb)
if len(sys.argv) > 3:
    ctx = Image.open(sys.argv[3]).convert('RGB'); ctx.thumbnail((420, 420)); bd.paste(ctx, (1460, 620)); dr.text((1460, 590), 'in the 3D scene', fill='white', font=fb)
y = 840
for t in notes:
    dr.text((830, y), '- ' + t, fill='white', font=f); y += 34
os.makedirs(os.path.join(ROOT, 'qa/rounds'), exist_ok=True)
out = os.path.join(ROOT, f'qa/rounds/r{n:02d}.png'); bd.save(out); print(out)
