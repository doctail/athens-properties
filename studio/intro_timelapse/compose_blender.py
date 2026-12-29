"""Monta: a sinistra la finestra di Blender, a destra il render finale. Uso: python compose_blender.py W uscita.mp4 | W foglio.jpg 1 80 240"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageEnhance, ImageFont
W, out = sys.argv[1], sys.argv[2]
FONT = subprocess.check_output(['fc-match', '-f', '%{file}', 'DejaVu Sans:bold']).decode()
F = lambda s: ImageFont.truetype(FONT, s)
years = json.load(open(f'{W}/fin/years.json'))
WHITE, GOLD, DARK = (246, 243, 236), (222, 184, 110), (10, 14, 18)
os.makedirs(f'{W}/out', exist_ok=True)

def frame(f):
    im = Image.new('RGB', (1920, 1080))
    im.paste(Image.open(f'{W}/ui/{f:04d}.png').convert('RGB'), (0, 0))
    r = Image.open(f'{W}/fin/{f:04d}.jpg').convert('RGB').resize((960, 1080), Image.LANCZOS)
    r = ImageEnhance.Contrast(ImageEnhance.Color(r).enhance(.80)).enhance(1.03)          # colori: regola 24/12
    im.paste(r, (960, 0)); d = ImageDraw.Draw(im)
    d.rectangle((958, 0, 961, 1080), fill=GOLD)
    def put(x, y, t, s, c=WHITE, a='mm'): d.text((x, y), t, font=F(s), fill=c, anchor=a, stroke_width=4, stroke_fill=DARK)
    y = int(round(years[str(f)]))
    put(1890, 70, f'{-y} BC' if y < 0 else str(y), 72, a='rm')
    put(990, 70, 'FINAL RENDER', 34, a='lm')
    if f <= 48:
        put(1440, 880, 'TIMELAPSE CITIES', 76); put(1440, 955, 'behind the scenes  ·  made in Blender', 34, GOLD)
    if f >= 204:
        put(1440, 955, 'TIMELAPSE CITIES', 56)
    p = f'{W}/out/{f:04d}.jpg'; im.save(p, quality=95); return p

if out.endswith('.jpg'):
    ps = [frame(int(v)) for v in sys.argv[3:]]
    sheet = Image.new('RGB', (1920, 1080 * len(ps)))
    for i, p in enumerate(ps): sheet.paste(Image.open(p), (0, 1080 * i))
    sheet.save(out, quality=90)
else:
    for f in range(1, len(years) + 1): frame(f)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '24', '-i', f'{W}/out/%04d.jpg', '-vf', 'tpad=stop_mode=clone:stop_duration=1.5,format=yuv420p',
                    '-c:v', 'libx264', '-crf', '18', '-movflags', '+faststart', out], check=True)
