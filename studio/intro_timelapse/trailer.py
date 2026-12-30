"""Trailer del canale (16:9, 24 fps). Uso: python trailer.py W cartella_spezzoni uscita.mp4
W = cartella di compose_blender (contiene blender.mp4); spezzoni: firenze_pezzo, venezia/copenhagen/palermo/valencia_arena."""
import glob, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont
W, SRC, out = sys.argv[1:4]
FONT = subprocess.check_output(['fc-match', '-f', '%{file}', 'DejaVu Sans:bold']).decode()
tmp = tempfile.mkdtemp(); WHITE, GOLD, DARK = (246, 243, 236), (222, 184, 110), (10, 14, 18)
GRADE = 'eq=saturation=0.80:contrast=1.03,colorbalance=rm=-0.05:bm=0.05:rh=-0.07:gh=-0.01:bh=0.07'   # colori: regola 24/12
clip = lambda n: glob.glob(f'{SRC}/*{n}.mp4')[0]

def card(name, lines):              # (y, testo, corpo, colore)
    im = Image.new('RGBA', (1920, 1080)); m = Image.new('L', im.size, 0); d = ImageDraw.Draw(m)
    top, bot = lines[0][0] - 90, lines[-1][0] + 60
    for y in range(max(0, top - 90), min(1080, bot + 90)):
        d.line((0, y, 1920, y), fill=int(150 * max(0, min(1, (y - top + 90) / 130, (bot + 90 - y) / 130))))
    im.paste((8, 12, 16, 255), mask=m); d = ImageDraw.Draw(im)
    for y, t, s, c in lines:
        d.text((960, y), t, font=ImageFont.truetype(FONT, s), fill=c, anchor='mm', stroke_width=4, stroke_fill=DARK)
    p = f'{tmp}/{name}.png'; im.save(p); return p

def part(i, src, start, dur, png=None, grade=True, hold=0):
    vf = 'fps=24,scale=1920:1080,setsar=1' + (',' + GRADE if grade else '') + (f',tpad=stop_mode=clone:stop_duration={hold}' if hold else '')
    fc, ins = f'[0:v]{vf}[v]', ['-ss', str(start), '-t', str(dur), '-i', src]
    if png: ins += ['-i', png]; fc += ';[v][1:v]overlay[o]'
    p = f'{tmp}/{i}.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + ins + ['-filter_complex', fc, '-map', '[o]' if png else '[v]', '-an',
                    '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', p], check=True)
    return p

city = lambda n: card(n, [(985, n, 64, WHITE)])
parts = [
    part(0, clip('firenze_pezzo'), 7.6, 4.4, card('a', [(520, 'TIMELAPSE CITIES', 130, WHITE), (630, 'Watch history build a city', 48, GOLD)])),
    part(1, f'{W}/blender.mp4', 0, 10.8, grade=False),
    part(2, clip('venezia_pezzo2'), 4.0, 4.0, city('VENICE')),
    part(3, clip('copenhagen_pezzo2'), 0.0, 4.0, city('COPENHAGEN')),
    part(4, clip('palermo_pezzo2'), 1.0, 2.0, city('PALERMO')),
    part(5, clip('valencia_arena'), 4.8, 3.0, city('VALENCIA')),
    part(6, clip('venezia_pezzo2'), 0.0, 4.8, card('z', [(470, 'NEW CITIES ON THIS CHANNEL', 76, WHITE), (590, 'SUBSCRIBE  ·  TIMELAPSE CITIES', 52, GOLD)])),
]
# dissolvenze tra tutti i tratti; scorrimento morbido in entrata e in uscita da Blender
trans = [('smoothleft', .8), ('smoothleft', .8), ('fade', .5), ('fade', .5), ('fade', .5), ('fade', .6)]
dur = [float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p])) for p in parts]
fc = ''.join(f'[{i}:v]settb=AVTB,fps=24[s{i}];' for i in range(len(parts)))
last, total = 's0', dur[0]
for i, (kind, d) in enumerate(trans, 1):
    fc += f'[{last}][s{i}]xfade=transition={kind}:duration={d}:offset={total - d:.3f}[x{i}];'
    last, total = f'x{i}', total + dur[i] - d
fc += f'[{last}]fade=t=in:d=0.4,fade=t=out:st={total - .6:.3f}:d=0.6,format=yuv420p[o]'
subprocess.run(['ffmpeg', '-v', 'error', '-y'] + sum([['-i', p] for p in parts], []) + ['-filter_complex', fc, '-map', '[o]',
                '-c:v', 'libx264', '-b:v', '12M', '-movflags', '+faststart', out], check=True)

# Musica approvata come base (30/12): Monument - TrackTribe dal secondo 20,2 (battiti sulle transizioni), -14 LUFS:
# ffmpeg -i trailer.mp4 -ss 20.2 -t <durata> -i Monument.mp3 -map 0:v -map 1:a -c:v copy -af "loudnorm=I=-14:TP=-1.5,afade=t=out:st=<durata-1.5>:d=1.5" -c:a aac -shortest uscita.mp4
