"""Small cast of the economy reels (Rosa the cashier, Walt the farmer, Dee the trucker), same construction as Nico:
front / 3/4 / profile per character, 3 expressions, palette, 100 px test next to Nico. python cast_sheet.py OUT.png"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont
import nico as D

OUT = sys.argv[1] if len(sys.argv) > 1 else 'grocery_cast_sheet.png'
FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'pod', 'assets', 'InterDisplay-Black.otf')
FB = ImageFont.truetype(FD, 44); FM = ImageFont.truetype(FD, 26); FS = ImageFont.truetype(FD, 20)
BG = (250, 240, 226); CARD = (238, 216, 190); INK = (42, 29, 23)
CAST = [('rosa', 'ROSA - cashier', 'green visor + ponytail, green uniform, name tag'),
        ('walt', 'WALT - farmer', 'straw hat with coral band, red shirt, denim overalls'),
        ('dee', 'DEE - trucker', 'red cap, hi-vis orange vest with reflective stripe')]


def fig(pw, **kw):
    kw.setdefault('scale', 1.3)
    im = D.png(None, 700, 900, px_w=pw, **kw)
    o = Image.new('RGB', im.size, CARD); o.paste(im, (0, 0), im); return o


W, H = 2400, 1900
B = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(B)
d.text((40, 20), 'SMALL CAST - economy reels (original, Nico construction)', font=FB, fill=INK)
for r, (c, title, hook) in enumerate(CAST):
    y = 90 + r * 560
    d.text((40, y), title, font=FM, fill=INK); d.text((420, y + 4), 'hook: ' + hook, font=FS, fill=INK)
    for i, v in enumerate(('front', 'q34', 'side')):
        B.paste(fig(360, char=c, view=v, expr='neutral'), (40 + i * 380, y + 40))
    for i, e in enumerate(('happy', 'surprised', 'worried')):
        B.paste(fig(300, char=c, view='front', expr=e), (1200 + i * 320, y + 60)); d.text((1210 + i * 320, y + 450), e.upper(), font=FS, fill=INK)
    pal = D.CHARS[c]
    for i, k in enumerate(('MUST', 'DEN', 'AUB', 'HAIR')):
        d.rounded_rectangle((2170, y + 60 + i * 80, 2230, y + 110 + i * 80), 8, fill=pal[k], outline=INK, width=3)
        d.text((2240, y + 72 + i * 80), pal[k], font=FS, fill=INK)
d.text((40, 1780), '100 PX TEST', font=FM, fill=INK)
x = 300
for ch in ('nico', 'rosa', 'walt', 'dee'):
    B.paste(fig(100, char=ch, view='q34', expr='happy'), (x, 1760)); x += 120
D.use_char('nico')
B.save(OUT)
print('sheet', OUT)
