# Overlay + musica, Shorts Parigi (cmd, una riga per blocco)

Overlay: titolo in alto, anno + barra in basso, scheda finale "TIMELAPSE CITIES". Musica: Monument - TrackTribe (cartella Downloads), normalizzata, dissolvenza finale.
Provato su Linux con le LIGHT; su Windows reale non provato.

## 1. Codice aggiornato (scarica di nuovo il repo)
~~~
cd /d C:\Users\farig\Downloads && rmdir /s /q city3d & curl.exe -L -o city3d.zip https://github.com/doctail/city3d/archive/refs/heads/main.zip && tar -xf city3d.zip && ren city3d-main city3d
~~~

## 2. Estrai i video del pod
~~~
mkdir C:\Users\farig\Downloads\parigi_shorts & tar -xf C:\Users\farig\Downloads\parigi_shorts.tar -C C:\Users\farig\Downloads\parigi_shorts
~~~

Notre-Dame NUOVA (dal pod, `parigi_shorts_nd.tar`), in una cartella separata:
~~~
mkdir C:\Users\farig\Downloads\parigi_nd & tar -xf C:\Users\farig\Downloads\parigi_shorts_nd.tar -C C:\Users\farig\Downloads\parigi_nd
~~~
Il vecchio `parigi_shorts.tar` ha il Notre-Dame sbagliato: usalo solo per Eiffel e Montparnasse.

## 3. Overlay + musica (un blocco per Short)
Eiffel:
~~~
cd /d C:\Users\farig\Downloads\city3d && python -X utf8 cities\parigi\orbit\shorts\overlay_short.py eiffel C:\Users\farig\Downloads\parigi_shorts\parigi_short_eiffel.mp4 C:\Users\farig\Downloads\parigi_shorts\parigi_eiffel_FINAL.mp4 "C:\Users\farig\Downloads\Monument - TrackTribe.mp3"
~~~
Notre-Dame:
~~~
cd /d C:\Users\farig\Downloads\city3d && python -X utf8 cities\parigi\orbit\shorts\overlay_short.py nd C:\Users\farig\Downloads\parigi_nd\parigi_short_nd.mp4 C:\Users\farig\Downloads\parigi_nd\parigi_nd_FINAL.mp4 "C:\Users\farig\Downloads\Monument - TrackTribe.mp3"
~~~
Montparnasse:
~~~
cd /d C:\Users\farig\Downloads\city3d && python -X utf8 cities\parigi\orbit\shorts\overlay_short.py montparnasse C:\Users\farig\Downloads\parigi_shorts\parigi_short_montparnasse.mp4 C:\Users\farig\Downloads\parigi_shorts\parigi_montparnasse_FINAL.mp4 "C:\Users\farig\Downloads\Monument - TrackTribe.mp3"
~~~
Deve stampare `musica: ...` e `ok ...FINAL.mp4`. Se il nome del file mp3 e' diverso, cambia solo il testo tra virgolette. Serve Pillow (`python -m pip install pillow`) e ffmpeg.

Attribuzioni per la descrizione: "Eiffel Tower" by Johnson Martin (CC BY 4.0, https://skfb.ly/AIU9); "Notre Dame de Paris" by copybrian (CC BY, Sketchfab).
