"""Juno model sheet (Nico's crush, episode whatif-crush): front / 3/4 / profile, 6 expressions, palette, the FEEL-LINK band,
and the 100 px test next to Nico. python juno_sheet.py OUT.png"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont
import nico as D

OUT = sys.argv[1] if len(sys.argv) > 1 else 'juno_model_sheet.png'
FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'pod', 'assets', 'InterDisplay-Black.otf')
FB = ImageFont.truetype(FD, 44); FM = ImageFont.truetype(FD, 26); FS = ImageFont.truetype(FD, 20)
BG = (250, 240, 226); CARD = (238, 216, 190); INK = (42, 29, 23)


def fig(pw, **kw):
    kw.setdefault('scale', 1.3); kw.setdefault('char', 'juno')
    im = D.png(None, 700, 900, px_w=pw, **kw)
    o = Image.new('RGB', im.size, CARD); o.paste(im, (0, 0), im); return o


W, H = 2400, 1700
B = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(B)
d.text((40, 26), 'JUNO  -  model sheet  (Nico\'s crush, original)', font=FB, fill=INK)
d.text((40, 84), 'Same construction as Nico. Hook at 100 px: big plum bun + bob framing the face, mustard hoodie, sky star clip. No scarf.', font=FS, fill=INK)
for i, (v, n) in enumerate((('front', 'FRONT'), ('q34', '3/4'), ('side', 'PROFILE'))):
    B.paste(fig(500, view=v, expr='neutral'), (40 + i * 520, 130)); d.text((50 + i * 520, 785), n, font=FM, fill=INK)
B.paste(fig(500, view='q34', expr='happy', band='#F29CC2', band_glow=0.8, armR=(60, 70)), (1600, 130))
d.text((1610, 785), 'FEEL-LINK ON THE WRIST', font=FM, fill=INK)
d.text((40, 840), 'EXPRESSIONS', font=FM, fill=INK)
for i, e in enumerate(D.EXPR6):
    B.paste(fig(300, view='front', expr=e), (40 + i * 320, 880)); d.text((50 + i * 320, 1270), e.upper(), font=FS, fill=INK)
d.text((40, 1320), 'PALETTE (5)', font=FM, fill=INK)
for i, (c, n) in enumerate(((D.INK, 'INK #2A1D17'), (D.WHITE, 'WHITE #FBF7EE head, hands, shoes'), (D.MUSTARD, 'MUSTARD #F2B630 hoodie'),
                             (D.PLUM, 'PLUM #6B3E75 bob + bun, trousers'), (D.SKY, 'SKY #7FB2F0 star clip, strings, laces'))):
    d.rounded_rectangle((40 + (i % 3) * 560, 1365 + (i // 3) * 70, 100 + (i % 3) * 560, 1415 + (i // 3) * 70), 8, fill=c, outline=INK, width=3)
    d.text((115 + (i % 3) * 560, 1375 + (i // 3) * 70), n, font=FS, fill=INK)
d.text((1700, 1320), '100 PX TEST', font=FM, fill=INK)
x = 1700
for ch in ('nico', 'juno'):
    for v in ('front', 'side'):
        B.paste(fig(100, char=ch, view=v, expr='happy'), (x, 1370)); x += 115
D.use_char('nico')
B.save(OUT)
print('sheet', OUT)
