"""QA round board: reference (style quality only) | ours large, at 300 px and 100 px | expressions | walk | actions.
python rounds.py OUT.png "note line 1|note line 2" """
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont
import nico as D

REF = '/root/.claude/uploads/eb640bce-1f26-5fe1-82df-d66ff0deecc6/3ba6f25c-image.png'
FB = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Bold.otf', 26)
FS = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Medium.otf', 21)
BG = (242, 162, 104)   # warm backdrop like the scene


def fig(pw, ph=None, bg=BG, **kw):
    kw.setdefault('scale', 1.3)
    im = D.png(None, 700, 900, px_w=pw, **kw)
    out = Image.new('RGB', im.size, bg); out.paste(im, (0, 0), im)
    return out


def board(out, notes):
    W, H = 2000, 1180
    B = Image.new('RGB', (W, H), (28, 26, 32)); d = ImageDraw.Draw(B)
    ref = Image.open(REF).convert('RGB').crop((250, 1100, 900, 1560)).resize((520, 368))
    d.text((20, 12), 'REFERENCE (style only)', font=FB, fill='white'); B.paste(ref, (20, 46))
    d.text((560, 12), 'OURS: front / 3-4 / side', font=FB, fill='white')
    for i, v in enumerate(('front', 'q34', 'side')):
        B.paste(fig(300, view=v, expr='neutral'), (560 + i * 310, 46))
    d.text((1500, 12), '300 px / 100 px', font=FB, fill='white')
    small = fig(233, **D.ACTIONS['wave'])  # ~300 px tall
    B.paste(small, (1500, 46))
    B.paste(fig(78, **D.ACTIONS['wave']), (1750, 46))
    B.paste(ref.resize((141, 100)), (1750, 170)); d.text((1750, 274), 'ref @100', font=FS, fill='#aaa')
    d.text((20, 430), 'expressions', font=FB, fill='white')
    for i, e in enumerate(D.EXPRS):
        im = fig(700, view='front', expr=e).crop((110, 60, 590, 470)).resize((260, 200))
        B.paste(im, (20 + i * 270, 466)); d.text((24 + i * 270, 668), e, font=FS, fill='#ddd')
    d.text((20, 706), 'walk (contact / down / passing / up)', font=FB, fill='white')
    for i, p in enumerate((0.0, 0.125, 0.25, 0.375)):
        B.paste(fig(200, **D.walk_pose(p)), (20 + i * 205, 740))
    d.text((860, 706), 'actions', font=FB, fill='white')
    for i, k in enumerate(D.ACTIONS):
        B.paste(fig(200, **D.ACTIONS[k]), (860 + i * 205, 740)); d.text((864 + i * 205, 1000), k, font=FS, fill='#ddd')
    y = 1040
    for line in notes.split('|'):
        d.text((20, y), '- ' + line, font=FS, fill='white'); y += 28
    B.save(out)


if __name__ == '__main__':
    board(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else '')
