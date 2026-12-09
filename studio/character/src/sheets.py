"""Deliverable sheets: model_sheet.png (front, 3/4, profile, scarf detail, walk 4 poses, palette, rules),
expressions.png (6, with 100 px test), actions.png (4)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont
import nico as D
OUT = sys.argv[1] if len(sys.argv) > 1 else 'sheets'
os.makedirs(OUT, exist_ok=True)
FB = ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-Black.otf', 44)
FM = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Bold.otf', 26)
FS = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Medium.otf', 22)
BG = (250, 240, 226); CARD = (238, 216, 190); INK = (42, 29, 23)


def fig(pw, **kw):
    kw.setdefault('scale', 1.3)
    im = D.png(None, 700, 900, px_w=pw, **kw)
    o = Image.new('RGB', im.size, CARD); o.paste(im, (0, 0), im); return o


def label(d, xy, t, f=FM): d.text(xy, t, font=f, fill=INK)


# model sheet
W, H = 2400, 1760
B = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(B)
label(d, (40, 26), 'NICO  -  model sheet  (original, niche-neutral)', FB)
label(d, (40, 84), 'Round white head, thick ink line, 2-tone flat shading. Sprout curl + coral scarf + teal zip jacket = the silhouette (reads at 100 px).', FS)
for i, (v, n) in enumerate((('front', 'FRONT'), ('q34', '3/4'), ('side', 'PROFILE'))):
    B.paste(fig(520, view=v, expr='neutral'), (40 + i * 545, 130)); label(d, (50 + i * 545, 812), n)
B.paste(fig(520, view='side', expr='happy', scarf=0.9, **{k: v for k, v in D.walk_pose(0.25).items() if k not in ('view', 'expr', 'scarf')}), (1675, 130))
label(d, (1685, 812), 'SCARF IN MOTION (signature)')
label(d, (40, 860), 'WALK CYCLE  16 frames @24 fps  -  contact / down / passing / up  (stance foot locked, body bob, arms opposite with lag)', FM)
for i, p in enumerate((0.0, 0.125, 0.25, 0.375)):
    B.paste(fig(400, **D.walk_pose(p)), (40 + i * 420, 900)); label(d, (50 + i * 420, 1420), ('CONTACT', 'DOWN', 'PASSING', 'UP')[i])
label(d, (1740, 900), 'PALETTE (5)', FM)
for i, (c, n) in enumerate(((D.INK, 'INK #2A1D17 line, eyes'), (D.WHITE, 'WHITE #FBF7EE head, hands, shoes'),
                             (D.TEAL, 'TEAL #2A9D8F zip jacket'), (D.CORAL, 'CORAL #F2645A scarf, laces'),
                             (D.SLATE, 'SLATE #3F4660 hair, trousers'))):
    d.rounded_rectangle((1740, 945 + i * 62, 1800, 995 + i * 62), 8, fill=c, outline=INK, width=3); label(d, (1815, 955 + i * 62), n, FS)
label(d, (1740, 1270), 'Shadow = same hue darker, lower right', FS)
label(d, (1740, 1300), '(light from upper left). Ink width 9/256', FS)
label(d, (1740, 1330), 'of the head. Head ~ 45% of height.', FS)
B.paste(fig(100, view='front', expr='neutral', scale=1.0), (1740, 1370)); label(d, (1850, 1420), '@100 px', FS)
y = 1480
for t in ('RULES: one ink colour and one width; one flat shadow per shape; no gradients or textures on the character.',
          'Always: sprout curl on top, coral scarf (its tail trails the motion), teal jacket with zip. No logos, no era props: niche items are added per show.',
          'Eyes: dark ovals with a glint, no nose. Expressions live in brows + mouth. Turns use 2 drawings (side > 3/4 > front).',
          'Never reuse the other channel\'s pilot: no helmet, goggles, blue suit or hammock.'):
    label(d, (40, y), t, FS); y += 36
B.save(os.path.join(OUT, 'model_sheet.png'))

# expressions (6)
E = D.EXPR6
B = Image.new('RGB', (2400, 980), BG); d = ImageDraw.Draw(B)
label(d, (40, 26), 'NICO  -  6 expressions', FB)
for i, e in enumerate(E):
    x = 40 + i * 392
    big = fig(900, view='front', expr=e).crop((110, 60, 790, 600))
    B.paste(big.resize((370, 294)), (x, 110)); label(d, (x + 8, 412), e.upper())
    B.paste(big.resize((100, 79)), (x, 460)); label(d, (x + 110, 485), '@100 px', FS)
label(d, (40, 590), 'Reading test: each face at 100 px still says one emotion (brows + mouth carry it). Below: same, 3/4 body.', FS)
for i, e in enumerate(E):
    B.paste(fig(260, view='q34', expr=e).crop((0, 0, 260, 300)), (40 + i * 392, 640))
B.save(os.path.join(OUT, 'expressions.png'))

# actions (4)
A_ = [('wave', 'WAVE / HELLO'), ('point', 'POINT / SHOW'), ('cheer', 'CHEER / WIN'), ('think', 'THINK / HMM')]
B = Image.new('RGB', (2400, 900), BG); d = ImageDraw.Draw(B)
label(d, (40, 26), 'NICO  -  4 action poses (generic, any niche)', FB)
for i, (k_, n) in enumerate(A_):
    kw = dict(D.ACTIONS[k_]); kw['jump'] = min(kw.get('jump', 0), 10)   # keep the cheer inside the card
    B.paste(fig(560, **kw), (40 + i * 590, 100)); label(d, (50 + i * 590, 830), n)
B.save(os.path.join(OUT, 'actions.png'))
print('sheets ok')
