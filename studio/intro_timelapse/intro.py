"""Intro canale Timelapse Cities (16:9, 12,5 s): titolo, poi a sinistra la vista grigia di lavoro, a destra il render finale.
Riusa la scena di city3d/tools/monument_short/short.py (Colosseo su plastico).
Uso: CITY3D=/percorso/city3d python intro.py [--test] [--out DIR]"""
import argparse, math, os, shutil, subprocess, sys
ap = argparse.ArgumentParser(); ap.add_argument('--test', action='store_true'); ap.add_argument('--out')
I = ap.parse_args()
ROOT = os.environ['CITY3D']
src = open(f'{ROOT}/tools/monument_short/short.py').read()
src = src.split('if A.test:\n    test = []')[0].replace("'#3f3b36'", "'#35545c'")   # sfondo petrolio, niente arancio
sys.argv = ['short.py', 'roma', 'Colosseum', '--context', 'basamento']
g = {'__file__': f'{ROOT}/tools/monument_short/short.py', '__name__': 'short'}
exec(compile(src, g['__file__'], 'exec'), g)
import bpy
from PIL import Image, ImageDraw, ImageFont
sc, co, tg, R, H, face = (g[k] for k in ('sc', 'co', 'tg', 'R', 'H', 'face'))

FPS, TOTAL, TITLE, BUILT, PW, PH = 24, 300, 36, 230, 960, 1080
work = f'{ROOT}/out/intro'; os.makedirs(work + '/fin', exist_ok=True); os.makedirs(work + '/clay', exist_ok=True); os.makedirs(work + '/out', exist_ok=True)

def story(i):                       # i = fotogramma dopo il titolo: 0..TOTAL-TITLE-1
    return 1 + min(1, i / BUILT) * 284
def place(i):                       # camera quasi ferma, come il riferimento
    t = i / (TOTAL - TITLE - 1); a = face - .35 + .55 * t; d = 3.5 * (R + 8) * (1 - .06 * t)
    co.location = (d * math.cos(a), d * math.sin(a), d * .62); tg.location = (0, 0, .15 * H)

sc.render.resolution_x, sc.render.resolution_y = 640, 720
co.data.lens = 50
clay = bpy.data.materials.new('clay'); clay.use_nodes = True
bs = clay.node_tree.nodes['Principled BSDF']; bs.inputs['Base Color'].default_value = (.36, .36, .37, 1); bs.inputs['Roughness'].default_value = 1
wc = bpy.data.worlds.new('clay'); wc.use_nodes = True
wc.node_tree.nodes['Background'].inputs[0].default_value = (.055, .055, .06, 1)
final_world, vl = sc.world, sc.view_layers[0]

def render(i, kind):
    path = f'{work}/{kind}/f_{i:04d}.png'
    if os.path.exists(path): return path
    f = story(i); sc.frame_set(int(f), subframe=f - int(f)); place(i)
    if kind == 'clay':              # stessa scena, senza materiali e senza luci calde: la "vista di lavoro"
        vl.material_override = clay; sc.world = wc; sc.render.film_transparent = True; sc.cycles.samples = 4
        lights = [o for o in sc.objects if o.type == 'LIGHT' and o.data.type == 'POINT']
        for o in lights: o.hide_render = True
    else:
        vl.material_override = None; sc.world = final_world; sc.render.film_transparent = False; sc.cycles.samples = 12
        for o in sc.objects:
            if o.type == 'LIGHT': o.hide_render = False
    sc.render.filepath = path + '.tmp.png'; bpy.ops.render.render(write_still=True); os.replace(path + '.tmp.png', path)
    return path

FONT = subprocess.check_output(['fc-match', '-f', '%{file}', 'DejaVu Sans:bold']).decode()
F = lambda s: ImageFont.truetype(FONT, s)
GOLD, WHITE, BG = (222, 184, 110), (245, 242, 235), (22, 23, 26)

def pill(d, x, y, txt):
    w = F(34).getlength(txt)
    d.rounded_rectangle((x, y, x + w + 44, y + 62), 14, fill=(20, 20, 22, 205)); d.text((x + 22, y + 31), txt, font=F(34), fill=WHITE, anchor='lm')

def compose(o):
    i = max(0, o - TITLE)
    if o < TITLE:                   # apertura: il Colosseo finito a tutto schermo con il nome del canale
        fin = Image.open(f'{work}/fin/f_{TOTAL - TITLE - 1:04d}.png').convert('RGBA').resize((1920, 2160), Image.LANCZOS)
        im = fin.crop((0, 540, 1920, 1620)); d = ImageDraw.Draw(im)
        d.text((960, 120), 'TIMELAPSE CITIES', font=F(110), fill=WHITE, anchor='mm', stroke_width=6, stroke_fill=(10, 20, 24))
        d.text((960, 215), 'behind the scenes  ·  made in Blender', font=F(40), fill=GOLD, anchor='mm', stroke_width=4, stroke_fill=(10, 20, 24))
    else:
        im = Image.new('RGBA', (1920, 1080), (58, 59, 63, 255))
        im.alpha_composite(Image.open(f'{work}/clay/f_{i:04d}.png').convert('LA').convert('RGBA').resize((PW, PH), Image.LANCZOS), (0, 0))
        im.alpha_composite(Image.open(f'{work}/fin/f_{i:04d}.png').convert('RGBA').resize((PW, PH), Image.LANCZOS), (PW, 0))
        ov = Image.new('RGBA', im.size); d = ImageDraw.Draw(ov)
        d.rectangle((PW - 2, 0, PW + 1, PH), fill=GOLD + (255,))
        pill(d, 36, 36, 'BLENDER'); pill(d, PW + 36, 36, 'FINAL RENDER')
        d.text((1884, 67), 'ROME · COLOSSEUM', font=F(32), fill=WHITE, anchor='rm', stroke_width=3, stroke_fill=(10, 20, 24))
        d.rectangle((0, PH - 46, PW - 2, PH), fill=(30, 30, 33, 255))           # barra del tempo
        x = 30 + 900 * min(1, i / BUILT)
        for k in range(30, 931, 45): d.line((k, PH - 30, k, PH - 16), fill=(110, 110, 115, 255), width=2)
        d.line((30, PH - 23, x, PH - 23), fill=GOLD + (255,), width=5); d.ellipse((x - 11, PH - 34, x + 11, PH - 12), fill=GOLD + (255,))
        if i >= BUILT - 20:
            d.text((960, 950), 'CITIES THAT BUILD THEMSELVES', font=F(54), fill=WHITE, anchor='mm', stroke_width=5, stroke_fill=(10, 20, 24))
            d.text((960, 1010), 'TIMELAPSE CITIES', font=F(38), fill=GOLD, anchor='mm', stroke_width=4, stroke_fill=(10, 20, 24))
        im.alpha_composite(ov)
    p = f'{work}/out/f_{o:04d}.png'; im.convert('RGB').save(p); return p

LAST = TOTAL - TITLE - 1
if I.test:
    ps = []
    for o in (TITLE, TITLE + 90, TITLE + 170, TOTAL - 1):
        render(o - TITLE, 'clay'); render(o - TITLE, 'fin')
    render(LAST, 'fin'); render(0, 'clay'); render(0, 'fin')
    ps = [compose(o) for o in (0, TITLE + 90, TITLE + 170, TOTAL - 1)]
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + sum([['-i', p] for p in ps], []) + ['-filter_complex', 'hstack=4,scale=1800:-1', f'{work}/foglio.png'], check=True)
    sys.exit()
for i in range(LAST, -1, -1):
    render(i, 'fin'); render(i, 'clay'); print('fotogramma', LAST - i + 1, '/', LAST + 1, flush=True)
for o in range(TOTAL): compose(o)
mp4 = f'{work}/timelapse_cities_intro_16x9.mp4'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{work}/out/f_%04d.png', '-vf', 'format=yuv420p', '-c:v', 'libx264', '-crf', '18', '-movflags', '+faststart', mp4], check=True)
if I.out: os.makedirs(I.out, exist_ok=True); shutil.copy(mp4, I.out)
print('VIDEO', mp4)
