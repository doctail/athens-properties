# Siviglia Short 1 (18 s)
Sorgente: sevilla_full.mp4, secondi 294-310 (scelti sul LIGHT).
## Grafica
Scarica `sevilla_s1_short_overlay.webm` dalla chat in C:\Users\farig\Downloads (il repo è privato: curl dà 404).
## Montaggio (cmd, da C:\Users\farig\Downloads)
```
ffmpeg -y -ss 294 -t 16 -i sevilla_full.mp4 -c:v libvpx-vp9 -i sevilla_s1_short_overlay.webm -ss 60 -t 18 -i "C:\Users\farig\Downloads\Monument - TrackTribe.mp3" -filter_complex "[0:v]setpts=PTS*1.03125,fps=24,tpad=stop_mode=clone:stop_duration=1.5,eq=saturation=0.80:contrast=1.03,colorbalance=rm=-0.05:bm=0.05:rh=-0.07:gh=-0.01:bh=0.07,split[s1][s2];[s1]scale=-2:1920,crop=1080:1920,boxblur=40:5,eq=brightness=-0.12[bg];[s2]scale=1080:608[fg];[bg][fg]overlay=0:656[m];[m][1:v]overlay=format=auto,format=yuv420p[v];[2:a]afade=t=in:d=0.1,afade=t=out:st=16.5:d=1.5,loudnorm=I=-14:TP=-1.5:LRA=11[a]" -map "[v]" -map [a] -c:v libx264 -preset slow -crf 18 -c:a aac -b:a 192k -t 18 -movflags +faststart seville_short_1.mp4
```
## English (US)
```
Seville: Two Potters Who Held Up the Giralda | 3D Timelapse #Shorts
```
```
In 1755 the great earthquake shakes Seville. By tradition, two potter sisters, Saints Justa and Rufina, kept the Giralda standing.

NO AI imagery: every frame is rendered from open data. The old city is an approximate reconstruction.

Data: Dirección General del Catastro; © OpenStreetMap contributors (ODbL). Music: "Monument" by TrackTribe (YouTube Audio Library).

#Shorts #Seville #Sevilla #3Dtimelapse #History
```
## Español
```
Sevilla: las dos alfareras que sostuvieron la Giralda | Timelapse 3D #Shorts
```
```
En 1755 el gran terremoto sacude Sevilla. Según la tradición, las santas alfareras Justa y Rufina sostuvieron la Giralda.

SIN IA: cada fotograma se genera con datos abiertos. La ciudad antigua es una reconstrucción aproximada.

Data: Dirección General del Catastro; © OpenStreetMap contributors (ODbL). Music: "Monument" by TrackTribe (YouTube Audio Library).

#Shorts #Seville #Sevilla #3Dtimelapse #History
```
## Português (BR)
```
Sevilha: as duas oleiras que seguraram a Giralda | Timelapse 3D #Shorts
```
```
Em 1755 o grande terremoto sacode Sevilha. Segundo a tradição, as santas oleiras Justa e Rufina mantiveram a Giralda de pé.

SEM IA: cada quadro é gerado a partir de dados abertos. A cidade antiga é uma reconstrução aproximada.

Data: Dirección General del Catastro; © OpenStreetMap contributors (ODbL). Music: "Monument" by TrackTribe (YouTube Audio Library).

#Shorts #Seville #Sevilla #3Dtimelapse #History
```
## Deutsch
```
Sevilla: Zwei Töpferinnen, die die Giralda hielten | 3D-Zeitraffer #Shorts
```
```
1755 erschüttert das große Beben Sevilla. Der Überlieferung nach hielten die heiligen Töpferinnen Justa und Rufina die Giralda aufrecht.

OHNE KI: Jedes Bild wird aus offenen Daten berechnet. Die alte Stadt ist eine ungefähre Rekonstruktion.

Data: Dirección General del Catastro; © OpenStreetMap contributors (ODbL). Music: "Monument" by TrackTribe (YouTube Audio Library).

#Shorts #Seville #Sevilla #3Dtimelapse #History
```
## Français
```
Séville : les deux potières qui ont tenu la Giralda | Timelapse 3D #Shorts
```
```
En 1755, le grand séisme secoue Séville. Selon la tradition, les saintes potières Juste et Rufine ont maintenu la Giralda debout.

SANS IA : chaque image est calculée à partir de données ouvertes. La ville ancienne est une reconstitution approximative.

Data: Dirección General del Catastro; © OpenStreetMap contributors (ODbL). Music: "Monument" by TrackTribe (YouTube Audio Library).

#Shorts #Seville #Sevilla #3Dtimelapse #History
```
## Italiano
```
Siviglia: le due vasaie che ressero la Giralda | Timelapse 3D #Shorts
```
```
Nel 1755 il grande terremoto scuote Siviglia. Secondo la tradizione, le sante vasaie Giusta e Rufina tennero in piedi la Giralda.

SENZA IA: ogni fotogramma è calcolato da dati aperti. La città antica è una ricostruzione approssimativa.

Data: Dirección General del Catastro; © OpenStreetMap contributors (ODbL). Music: "Monument" by TrackTribe (YouTube Audio Library).

#Shorts #Seville #Sevilla #3Dtimelapse #History
```
# Siviglia Short 2 (30 s)
Sorgente: sevilla_full.mp4, secondi 508-550 (scelti sul LIGHT).
## Grafica
Scarica `sevilla_s2_short_overlay.webm` dalla chat in C:\Users\farig\Downloads (il repo è privato: curl dà 404).
## Montaggio (cmd, da C:\Users\farig\Downloads)
```
ffmpeg -y -ss 508 -t 42 -i sevilla_full.mp4 -c:v libvpx-vp9 -i sevilla_s2_short_overlay.webm -ss 60 -t 30 -i "C:\Users\farig\Downloads\Waking to Reality - Unicorn Heads.mp3" -filter_complex "[0:v]setpts=PTS*0.67857,fps=24,tpad=stop_mode=clone:stop_duration=1.5,eq=saturation=0.80:contrast=1.03,colorbalance=rm=-0.05:bm=0.05:rh=-0.07:gh=-0.01:bh=0.07,split[s1][s2];[s1]scale=-2:1920,crop=1080:1920,boxblur=40:5,eq=brightness=-0.12[bg];[s2]scale=1080:608[fg];[bg][fg]overlay=0:656[m];[m][1:v]overlay=format=auto,format=yuv420p[v];[2:a]afade=t=in:d=0.1,afade=t=out:st=28.5:d=1.5,loudnorm=I=-14:TP=-1.5:LRA=11[a]" -map "[v]" -map [a] -c:v libx264 -preset slow -crf 18 -c:a aac -b:a 192k -t 30 -movflags +faststart seville_short_2.mp4
```
## English (US)
```
Seville Moved Its Own River | 3D Timelapse #Shorts
```
```
Flood after flood in the 1960s. Then Seville cuts a new channel and pushes the Guadalquivir west, away from the old city.

NO AI imagery: every frame is rendered from open data. The old city is an approximate reconstruction.

Data: Dirección General del Catastro; © OpenStreetMap contributors (ODbL). Music: "Waking to Reality" by Unicorn Heads (YouTube Audio Library).

#Shorts #Seville #Sevilla #3Dtimelapse #CityTimelapse #History
```
## Español
```
Sevilla movió su propio río | Timelapse 3D #Shorts
```
```
Riada tras riada en los años sesenta. Después Sevilla abre un nuevo cauce y lleva el Guadalquivir al oeste, lejos del casco antiguo.

SIN IA: cada fotograma se genera con datos abiertos. La ciudad antigua es una reconstrucción aproximada.

Data: Dirección General del Catastro; © OpenStreetMap contributors (ODbL). Music: "Waking to Reality" by Unicorn Heads (YouTube Audio Library).

#Shorts #Seville #Sevilla #3Dtimelapse #CityTimelapse #History
```
## Português (BR)
```
Sevilha mudou o próprio rio | Timelapse 3D #Shorts
```
```
Enchente após enchente nos anos 1960. Depois Sevilha abre um novo canal e leva o Guadalquivir para oeste, longe da cidade antiga.

SEM IA: cada quadro é gerado a partir de dados abertos. A cidade antiga é uma reconstrução aproximada.

Data: Dirección General del Catastro; © OpenStreetMap contributors (ODbL). Music: "Waking to Reality" by Unicorn Heads (YouTube Audio Library).

#Shorts #Seville #Sevilla #3Dtimelapse #CityTimelapse #History
```
## Deutsch
```
Sevilla hat seinen eigenen Fluss verlegt | 3D-Zeitraffer #Shorts
```
```
Hochwasser auf Hochwasser in den 1960ern. Dann gräbt Sevilla ein neues Bett und drängt den Guadalquivir nach Westen, weg von der Altstadt.

OHNE KI: Jedes Bild wird aus offenen Daten berechnet. Die alte Stadt ist eine ungefähre Rekonstruktion.

Data: Dirección General del Catastro; © OpenStreetMap contributors (ODbL). Music: "Waking to Reality" by Unicorn Heads (YouTube Audio Library).

#Shorts #Seville #Sevilla #3Dtimelapse #CityTimelapse #History
```
## Français
```
Séville a déplacé son propre fleuve | Timelapse 3D #Shorts
```
```
Crue après crue dans les années 1960. Puis Séville creuse un nouveau lit et repousse le Guadalquivir à l’ouest, loin de la vieille ville.

SANS IA : chaque image est calculée à partir de données ouvertes. La ville ancienne est une reconstitution approximative.

Data: Dirección General del Catastro; © OpenStreetMap contributors (ODbL). Music: "Waking to Reality" by Unicorn Heads (YouTube Audio Library).

#Shorts #Seville #Sevilla #3Dtimelapse #CityTimelapse #History
```
## Italiano
```
Siviglia ha spostato il suo fiume | Timelapse 3D #Shorts
```
```
Un’alluvione dopo l’altra negli anni Sessanta. Poi Siviglia scava un nuovo alveo e porta il Guadalquivir a ovest, lontano dal centro antico.

SENZA IA: ogni fotogramma è calcolato da dati aperti. La città antica è una ricostruzione approssimativa.

Data: Dirección General del Catastro; © OpenStreetMap contributors (ODbL). Music: "Waking to Reality" by Unicorn Heads (YouTube Audio Library).

#Shorts #Seville #Sevilla #3Dtimelapse #CityTimelapse #History
```
