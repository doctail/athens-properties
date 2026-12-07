"""Draws the flat 2D pilot as separate transparent layers (same canvas, same position).
python3 char.py <outdir>   -> body, head, face_sleep, face_awake, face_blink, arm, screen, foot .png
Canvas 1600x1000 px (drawn at 2x, downsampled). Free: Pillow only."""
import sys, os, math
from PIL import Image, ImageDraw, ImageChops, ImageFilter

S = 2                       # supersample
W, H = 1600, 1000
INK = (28, 22, 26, 255)
LW = 9 * S                  # outline width
BLUE, BLUE_SH = (62, 127, 193, 255), (44, 96, 156, 255)
WHITE, WHITE_SH = (250, 247, 240, 255), (222, 214, 206, 255)
BROWN, BROWN_SH = (112, 74, 48, 255), (84, 54, 36, 255)
CREAM = (238, 222, 190, 255)
YEL = (236, 186, 52, 255)
GLASS = (120, 200, 196, 255)
P = lambda *xy: [v * S for v in xy]


def layer():
    return Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0))


def shape(img, kind, box, fill, rot=0, center=None, outline=True, radius=0):
    """draw one outlined shape on its own layer, optionally rotated, then paste"""
    L = layer(); d = ImageDraw.Draw(L)
    b = [v * S for v in box]
    if kind == 'ellipse':
        d.ellipse(b, fill=fill, outline=INK if outline else None, width=LW if outline else 0)
    elif kind == 'rrect':
        d.rounded_rectangle(b, radius=radius * S, fill=fill, outline=INK if outline else None, width=LW if outline else 0)
    elif kind == 'poly':
        d.polygon([v * S for v in box], fill=fill, outline=INK if outline else None, width=LW if outline else 0)
    if rot:
        c = [v * S for v in center]
        L = L.rotate(rot, resample=Image.BICUBIC, center=c)
    img.alpha_composite(L)
    return L


def shade(img, mask_layer, kind, box, col, rot=0, center=None):
    """two-tone shading clipped inside a shape (keeps outline on top)"""
    L = layer(); d = ImageDraw.Draw(L)
    b = [v * S for v in box]
    getattr(d, kind)(b, fill=col)
    if rot:
        L = L.rotate(rot, resample=Image.BICUBIC, center=[v * S for v in center])
    a = ImageChops.multiply(L.getchannel('A'), mask_layer.getchannel('A').point(lambda v: 255 if v > 250 else 0))
    a = a.filter(ImageFilter.MinFilter(LW // 2 * 2 + 1))   # stay inside the ink
    L.putalpha(a)
    img.alpha_composite(L)


def save(img, path):
    img.resize((W, H), Image.LANCZOS).save(path)


def body():
    im = layer()
    # backpack / life vest behind the shoulders
    shape(im, 'rrect', (520, 470, 700, 640), YEL, rot=18, center=(610, 555), radius=40)
    # legs (one bent up to the right, foot drawn separately)
    shape(im, 'rrect', (1040, 560, 1390, 680), BLUE, rot=14, center=(1215, 620), radius=60)
    legl = shape(im, 'rrect', (1000, 600, 1330, 730), BLUE, rot=4, center=(1165, 665), radius=62)
    # stripe on trousers
    shade(im, legl, 'rectangle', (1000, 690, 1330, 740), BLUE_SH, rot=4, center=(1165, 665))
    # torso blob
    tor = shape(im, 'ellipse', (560, 500, 1130, 840), BLUE, rot=8, center=(845, 670))
    shade(im, tor, 'ellipse', (560, 690, 1130, 900), BLUE_SH, rot=8, center=(845, 670))
    # fluffy collar
    for i, a in enumerate(range(-70, 80, 22)):
        x = 610 + 95 * math.cos(math.radians(a)); y = 560 + 95 * math.sin(math.radians(a))
        shape(im, 'ellipse', (x - 38, y - 30, x + 38, y + 30), CREAM)
    return im


def head():
    im = layer()
    # ear flaps
    shape(im, 'rrect', (285, 380, 345, 540), BROWN, rot=-10, center=(315, 460), radius=26)
    shape(im, 'rrect', (540, 410, 600, 560), BROWN, rot=14, center=(570, 485), radius=26)
    h = shape(im, 'ellipse', (300, 290, 590, 590), WHITE)
    shade(im, h, 'ellipse', (330, 515, 620, 680), WHITE_SH)
    # leather helmet (upper cap) as a chord of a bigger ellipse
    cap = layer(); d = ImageDraw.Draw(cap)
    d.pieslice(P(282, 235, 610, 600), 180, 360, fill=BROWN)
    d.rectangle(P(282, 395, 610, 430), fill=BROWN)
    d.ellipse(P(282, 235, 610, 600), outline=INK, width=LW)
    cap = cap.rotate(-12, resample=Image.BICUBIC, center=P(446, 420))
    m = layer(); ImageDraw.Draw(m).ellipse(P(276, 229, 616, 606), fill=(255, 255, 255, 255))
    m = m.rotate(-12, resample=Image.BICUBIC, center=P(446, 420))
    cap.putalpha(ImageChops.multiply(cap.getchannel('A'), m.getchannel('A')))
    im.alpha_composite(cap)
    ImageDraw.Draw(im).arc(P(282, 235, 610, 600), 180 - 12, 360 - 12, fill=INK, width=LW)
    # helmet rim band
    shape(im, 'rrect', (288, 400, 612, 440), BROWN_SH, rot=-12, center=(446, 420), radius=18)
    # seam
    ImageDraw.Draw(im).arc(P(360, 250, 540, 600), 200, 300, fill=INK, width=LW // 2)
    # goggles on the forehead
    for cx, cy in ((400, 318), (488, 300)):
        shape(im, 'ellipse', (cx - 46, cy - 40, cx + 46, cy + 40), (150, 120, 80, 255))
        shape(im, 'ellipse', (cx - 30, cy - 26, cx + 30, cy + 26), GLASS)
        ImageDraw.Draw(im).ellipse(P(cx - 16, cy - 16, cx - 4, cy - 4), fill=(255, 255, 255, 230))
    ImageDraw.Draw(im).line(P(446, 312, 442, 308), fill=INK, width=LW)
    return im


def face(kind):
    im = layer(); d = ImageDraw.Draw(im)
    ex = [(395, 488), (500, 474)]                       # eye centres (head tilted)
    if kind in ('sleep', 'blink'):
        for x, y in ex:
            d.line(P(x - 26, y + 3, x + 26, y - 3), fill=INK, width=LW)
    else:
        for x, y in ex:
            d.ellipse(P(x - 15, y - 19, x + 15, y + 19), fill=INK)
            d.ellipse(P(x - 7, y - 13, x, y - 6), fill=(255, 255, 255, 255))
        d.line(P(370, 440, 418, 434), fill=INK, width=LW * 2 // 3)   # raised brows
        d.line(P(478, 424, 526, 420), fill=INK, width=LW * 2 // 3)
    if kind == 'sleep':
        d.ellipse(P(440, 530, 470, 562), fill=(60, 30, 36, 255), outline=INK, width=LW // 2)
    else:
        d.arc(P(420, 510, 490, 556), 15, 165, fill=INK, width=LW * 2 // 3)
    return im


def arm():
    im = layer()
    # forearm up from the chest to the phone near the face
    shape(im, 'rrect', (640, 520, 820, 600), BLUE, rot=-40, center=(730, 560), radius=38)
    shape(im, 'rrect', (690, 420, 790, 520), BLUE, rot=-8, center=(740, 470), radius=40)
    # phone
    shape(im, 'rrect', (690, 340, 812, 434), (40, 40, 48, 255), rot=-14, center=(751, 387), radius=14)
    # hand
    shape(im, 'ellipse', (712, 410, 772, 462), WHITE)
    return im


def screen():
    im = layer()
    shape(im, 'rrect', (704, 352, 798, 422), (92, 255, 154, 255), rot=-14, center=(751, 387), radius=8, outline=False)
    d = ImageDraw.Draw(im)
    d.line(P(716, 400, 738, 384, 754, 394, 786, 368), fill=(20, 120, 70, 255), width=4 * S)
    return im


def foot():
    im = layer()
    shape(im, 'rrect', (1345, 520, 1500, 600), BROWN, rot=28, center=(1420, 560), radius=34)
    shape(im, 'rrect', (1340, 575, 1470, 615), BROWN_SH, rot=28, center=(1405, 595), radius=18)
    return im


if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for name, fn in [('body', body), ('head', head), ('arm', arm), ('screen', screen), ('foot', foot)]:
        save(fn(), f'{out}/{name}.png')
    for k in ('sleep', 'awake', 'blink'):
        save(face(k), f'{out}/face_{k}.png')
    # preview composite on grey
    bg = Image.new('RGBA', (W, H), (150, 120, 110, 255))
    for n in ('body', 'foot', 'head', 'face_sleep', 'arm', 'screen'):
        bg.alpha_composite(Image.open(f'{out}/{n}.png'))
    bg.convert('RGB').save(f'{out}/_preview.jpg', quality=88)
    print('WROTE', out)
