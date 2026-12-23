# Overlay + musica Shorts Parigi, direttamente dai file in Downloads

Niente estrazioni. Usa `city3d-main` (cartella di oggi 9:26). Un comando per Short, da incollare in cmd.

Verifica una volta sola (deve stampare un percorso):
~~~
dir /s /b C:\Users\farig\Downloads\city3d-main\cities\parigi\orbit\shorts\overlay_short.py
~~~

Eiffel:
~~~
cd /d C:\Users\farig\Downloads\city3d-main && python -X utf8 cities\parigi\orbit\shorts\overlay_short.py eiffel C:\Users\farig\Downloads\parigi_short_eiffel.mp4 C:\Users\farig\Downloads\parigi_eiffel_FINAL.mp4 "C:\Users\farig\Downloads\Monument - TrackTribe.mp3"
~~~

Notre-Dame (il file nuovo delle 10:10):
~~~
cd /d C:\Users\farig\Downloads\city3d-main && python -X utf8 cities\parigi\orbit\shorts\overlay_short.py nd C:\Users\farig\Downloads\parigi_short_nd.mp4 C:\Users\farig\Downloads\parigi_nd_FINAL.mp4 "C:\Users\farig\Downloads\Monument - TrackTribe.mp3"
~~~

Montparnasse:
~~~
cd /d C:\Users\farig\Downloads\city3d-main && python -X utf8 cities\parigi\orbit\shorts\overlay_short.py montparnasse C:\Users\farig\Downloads\parigi_short_montparnasse.mp4 C:\Users\farig\Downloads\parigi_montparnasse_FINAL.mp4 "C:\Users\farig\Downloads\Monument - TrackTribe.mp3"
~~~

Se il primo comando non stampa niente, scarica il codice nuovo e usa `city3d` al posto di `city3d-main`:
~~~
cd /d C:\Users\farig\Downloads && rmdir /s /q city3d & curl.exe -L -o city3d.zip https://github.com/doctail/city3d/archive/refs/heads/main.zip && tar -xf city3d.zip && ren city3d-main city3d
~~~
