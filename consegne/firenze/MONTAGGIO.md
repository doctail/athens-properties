# Montaggio Long Firenze (cmd Windows, una riga)
Prima il passo 1, poi il montaggio.

## 1. Inserire i 4 intervalli rifatti (commit 3a2baa4)
In C:\Users\farig\Downloads: firenze_full.mp4 e firenze_fix.tar (dal pod, vedi GO_FIX.md). Uscita: firenze_full_fix.mp4 (15840 fotogrammi, senza audio).

```
cd /d C:\Users\farig\Downloads && tar -xf firenze_fix.tar && ffmpeg -y -i firenze_full.mp4 -framerate 24 -start_number 7950 -i fix/%05d.jpg -framerate 24 -start_number 9950 -i fix/%05d.jpg -framerate 24 -start_number 13910 -i fix/%05d.jpg -framerate 24 -start_number 15061 -i fix/%05d.jpg -filter_complex "[1:v]scale=in_range=full:out_range=limited,format=yuv420p,setpts=PTS+7949/(24*TB)[s1];[2:v]scale=in_range=full:out_range=limited,format=yuv420p,setpts=PTS+9949/(24*TB)[s2];[3:v]scale=in_range=full:out_range=limited,format=yuv420p,setpts=PTS+13909/(24*TB)[s3];[4:v]scale=in_range=full:out_range=limited,format=yuv420p,setpts=PTS+15060/(24*TB)[s4];[0:v][s1]overlay=eof_action=pass[v1];[v1][s2]overlay=eof_action=pass[v2];[v2][s3]overlay=eof_action=pass[v3];[v3][s4]overlay=eof_action=pass[v4]" -map "[v4]" -frames:v 15840 -c:v libx264 -preset medium -crf 16 -pix_fmt yuv420p -movflags +faststart firenze_full_fix.mp4
```

## 2. Montaggio
In C:\Users\farig\Downloads: firenze_full_fix.mp4, firenze_overlay.webm, firenze_fx.m4a, "Waking to Reality - Unicorn Heads.mp3", "Monument - TrackTribe.mp3". Uscita: firenze_finale.mp4.
Filtro colore del canale (desatura, saturazione 0,80).

```
cd /d C:\Users\farig\Downloads && ffmpeg -y -i firenze_full_fix.mp4 -c:v libvpx-vp9 -i firenze_overlay.webm -i "Waking to Reality - Unicorn Heads.mp3" -i "Monument - TrackTribe.mp3" -i firenze_fx.m4a -filter_complex "[0:v]eq=saturation=0.80:contrast=1.03,colorbalance=rm=-0.05:bm=0.05:rh=-0.07:gh=-0.01:bh=0.07[b];[b][1:v]overlay=format=auto,format=yuv420p[v];[2:a]asplit=2[a1][a2];[a1]atrim=0:254,asetpts=PTS-STARTPTS,afade=t=out:st=251:d=3[s1];[3:a]atrim=3:239.5,asetpts=PTS-STARTPTS,afade=t=in:d=3,afade=t=out:st=233:d=3,volume=0.62,adelay=251000:all=1[s2];[a2]atrim=30:206,asetpts=PTS-STARTPTS,afade=t=in:d=3,afade=t=out:st=168:d=8,adelay=484000:all=1[s3];[s1][s2][s3]amix=inputs=3:duration=longest:normalize=0,volume=0.82[m];[m][4:a]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100[a]" -map "[v]" -map "[a]" -c:v libx264 -preset slow -crf 18 -c:a aac -b:a 192k -t 660 -movflags +faststart firenze_finale.mp4
```
