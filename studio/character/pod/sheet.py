"""Contact sheet: python sheet.py OUT.jpg COLS THUMB_W img1 img2 ... (labels = file names' frame numbers -> seconds)"""
import os, re, sys
from PIL import Image, ImageDraw, ImageFont
out, cols, tw = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); fs = sys.argv[4:]
ims = [Image.open(f).convert('RGB') for f in fs]
th = int(tw * ims[0].height / ims[0].width)
rows = (len(ims) + cols - 1) // cols
sh = Image.new('RGB', (cols * tw, rows * (th + 18)), (20, 20, 20)); d = ImageDraw.Draw(sh)
try: font = ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets', 'InterDisplay-Black.otf'), 13)
except Exception: font = ImageFont.load_default()
for i, (f, im) in enumerate(zip(fs, ims)):
    x, y = (i % cols) * tw, (i // cols) * (th + 18)
    sh.paste(im.resize((tw, th), Image.LANCZOS), (x, y + 18))
    m = re.search(r'(\d{4})\.png$', f)
    lab = f'f{int(m.group(1))}  {(int(m.group(1)) - 1) / 24:.2f}s' if m else os.path.basename(f)
    pm = re.match(r'cmp_(\w+?)_\d{4}\.png$', os.path.basename(f))
    if pm: lab = pm.group(1) + '  ' + lab
    d.text((x + 4, y + 2), lab, fill=(255, 220, 120), font=font)
sh.save(out, quality=85)
print('sheet', out, sh.size)
