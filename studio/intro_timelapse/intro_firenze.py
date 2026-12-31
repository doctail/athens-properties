"""Intro canale da uno spezzone vero (Firenze): due tratti, titolo d'apertura e chiusura, colori corretti.
Uso: python intro_firenze.py firenze_pezzo.mp4 uscita.mp4"""
import subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont
src, out = sys.argv[1], sys.argv[2]
FONT = subprocess.check_output(['fc-match', '-f', '%{file}', 'DejaVu Sans:bold']).decode()
tmp = tempfile.mkdtemp()

def card(name, lines):              # lines: (y, testo, corpo, colore)
    im = Image.new('RGBA', (1920, 1080)); sh = Image.new('L', im.size, 0); d = ImageDraw.Draw(sh)
    top, bot = lines[0][0] - 120, lines[-1][0] + 90
    for y in range(max(0, top - 90), min(1080, bot + 90)):     # fascia scura sfumata per leggere il testo
        d.line((0, y, 1920, y), fill=int(150 * max(0, min(1, (y - top + 90) / 130, (bot + 90 - y) / 130))))
    im.paste((8, 12, 16, 255), mask=sh); d = ImageDraw.Draw(im)
    for y, txt, size, col in lines:
        d.text((960, y), txt, font=ImageFont.truetype(FONT, size), fill=col, anchor='mm', stroke_width=3, stroke_fill=(10, 14, 18))
    im.save(f'{tmp}/{name}.png'); return f'{tmp}/{name}.png'

W, G = (246, 243, 236), (222, 184, 110)
a = card('a', [(500, 'TIMELAPSE CITIES', 130, W), (610, 'Watch history build a city', 48, G)])
b = card('b', [(860, 'A NEW CITY, CENTURY BY CENTURY', 62, W), (945, 'TIMELAPSE CITIES', 44, G)])
# due tratti (2,0-4,5 e 9-12) con dissolvenza: si saltano Palazzo Pitti e il primo piano fermo sull'isolato
fc = ('[0:v]split[p][q];[p]trim=2:4.5,setpts=PTS-STARTPTS[p1];[q]trim=9:12,setpts=PTS-STARTPTS[q1];'
      '[p1][q1]xfade=transition=fade:duration=0.4:offset=2.1,eq=saturation=0.80:contrast=1.03,'
      'colorbalance=rm=-0.05:bm=0.05:rh=-0.07:gh=-0.01:bh=0.07,tpad=stop_mode=clone:stop_duration=1.2[v];'
      '[1:v]format=rgba,fade=t=out:st=2.0:d=0.4:alpha=1[a];[2:v]format=rgba,fade=t=in:st=3.4:d=0.5:alpha=1[b];'
      "[v][a]overlay=enable='lt(t,2.4)'[x];[x][b]overlay=enable='gte(t,3.4)',format=yuv420p[o]")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-loop', '1', '-r', '24', '-i', a, '-loop', '1', '-r', '24', '-i', b,
                '-filter_complex', fc, '-map', '[o]', '-t', '6.3', '-an', '-c:v', 'libx264', '-b:v', '12M', '-movflags', '+faststart', out], check=True)
