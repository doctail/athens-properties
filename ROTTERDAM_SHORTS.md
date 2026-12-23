# Rotterdam — 3 Shorts (Timelapse Cities)

**Verificato / NON verificato.** Verificato in locale (Linux, ffmpeg + Remotion): i 3 overlay sono renderizzati (480 / 600 / 672 fotogrammi) e i tre comandi sono stati eseguiti (versione Linux, stessi filtri) su un video sintetico grigio di 640 s: escono h264 1080x1920 di 20,0 s, 25,0 s e 28,0 s con audio AAC. **Non verificato:** i comandi su Windows reale (cmd); i fotogrammi veri di Rotterdam (non ho `rotterdam_full.mp4`: ho scelto i secondi da schedule e anni, non guardando il video: guarda i primi secondi di ogni Short prima di caricare); il ponte che «cresce» durante la sosta 454,5-465,5 s (lo deduco da `lm_year` 1990→1998, non l'ho visto); `kit/view_gate.py` non eseguito (richiede i fotogrammi).
**Nota era (correzione):** nel kit lungo l'era «French era» dura 1795-1872 (sbagliata nel 1855). Negli Short l'ho corretta («Batavian and French era» 1795-1813, poi «Kingdom of the Netherlands»); il video lungo non mostra l'era in overlay stile «mattia», quindi non cambia.
**Placeholder:** `{{URL_VIDEO_LONGO}}` = link del video lungo (come negli altri Short).

Ordine: 1 Erasmusbrug, 3 Maas 1800-1900, 4 Rotterdam in 28 s. Tutti da `rotterdam_full.mp4` (video lungo senza overlay).

---

# Rotterdam — SHORT 1: L'Erasmusbrug che cresce (20 s)

**Sorgente:** `rotterdam_full.mp4` (senza overlay, nella cartella `C:\Users\farig\Downloads\rotterdam_work`), secondi **449,5 → 469,5** del video lungo.
**Perché questi secondi (da `schedule_long.json` e `years_rotterdam.json`, non visti a schermo):** 449,5 s = anno 1988 (camera alta sul fiume, nessun ponte), 454,5-465,5 s = sosta ravvicinata sull'Erasmusbrug (schedule: `zoom_t` "Erasmus Bridge", anni 1990 → 1996), 465,5-469,5 s = camera che si alza e mostra il ponte finito (anno 1996,6 → 2000). Quota camera 1190-1400 m nella parte larga, 342 m nella sosta: mai vuota, mai ferma più di ~5 s di sorgente.

### Overlay (kit esistente, intervallo personalizzato)
KitShort di `montaggio/kit_overlay.jsx` con un kit copiato per l'intervallo (`montaggio/short_custom_kit.py`, poi `bash montaggio/ov_kit.sh rotterdam_s1 short`). Testo: «ERASMUS BRIDGE» / ROTTERDAM, anno grande che segue lo schedule, era, abitanti, e nell'ultimo 1,5 s «FULL VIDEO ON THE CHANNEL». **Già renderizzato** (`rotterdam_s1_short_overlay.webm`, 1080x1920 trasparente) e scaricabile con questa riga:
```
cd /d C:\Users\farig\Downloads\rotterdam_work && curl.exe -L -o rotterdam_s1_short_overlay.webm https://raw.githubusercontent.com/doctail/city3d/main/cities/rotterdam/delivery/shorts/rotterdam_s1_short_overlay.webm && dir rotterdam_s1_short_overlay.webm
```
Deve apparire: la barra di scaricamento e poi l'elenco con `rotterdam_s1_short_overlay.webm` di 624.844 byte (se sono pochi KB è una pagina di errore: scrivi in chat).

### Audio
Monument (TrackTribe) dal secondo 60 del brano.

### Montaggio (cmd, UNA riga) → `rotterdam_short_1.mp4` (1080x1920, 20 s)
```
cd /d C:\Users\farig\Downloads\rotterdam_work && ffmpeg -y -ss 449.5 -t 20 -i rotterdam_full.mp4 -c:v libvpx-vp9 -i rotterdam_s1_short_overlay.webm -ss 60 -t 20 -i "C:\Users\farig\Downloads\Monument - TrackTribe.mp3" -filter_complex "[0:v]setpts=PTS*0.925,fps=24,tpad=stop_mode=clone:stop_duration=1.5,eq=contrast=1.03:saturation=1.08,split[s1][s2];[s1]scale=-2:1920,crop=1080:1920,boxblur=40:5,eq=brightness=-0.12[bg];[s2]scale=1080:608[fg];[bg][fg]overlay=0:656[m];[m][1:v]overlay=format=auto,format=yuv420p[v];[2:a]afade=t=in:d=0.1,afade=t=out:st=18.5:d=1.5,loudnorm=I=-14:TP=-1.5:LRA=11[a]" -map "[v]" -map [a] -c:v libx264 -preset slow -crf 18 -c:a aac -b:a 192k -t 20 -movflags +faststart rotterdam_short_1.mp4
```
Controllo (cmd):
```
ffprobe -v error -show_entries stream=codec_name,width,height,duration -of csv=p=0 C:\Users\farig\Downloads\rotterdam_work\rotterdam_short_1.mp4
```
Deve apparire: una riga `h264,1080,1920,20.000000` (±0,05) e una `aac,...20.0...`. Se la durata è diversa, scrivi in chat prima di caricare.

### Titolo e descrizione (EN, poi 6 lingue)
#### English (US) — titolo principale
**Titolo (78 car.):** Rotterdam: The Erasmus Bridge Rises From an Empty River | 3D Timelapse #Shorts

```
The Maas at Rotterdam is empty water in 1990. By 1996 the Erasmus Bridge, the “Swan”, crosses it. Watch it rise in 20 seconds.

NO AI imagery: every frame is rendered from open data. Buildings that stand today appear in the construction year recorded in the Dutch building register (BAG); the early town and every building that no longer exists are approximate reconstructions.

Full 10-minute video, from the dam on the Rotte in 1340 to today: {{URL_VIDEO_LONGO}}

Find your street: in what year does your building appear? Tell me in the comments.

Data: 3DBAG by the 3D geoinformation group, TU Delft (CC BY 4.0), built on the BAG (Kadaster); © OpenStreetMap contributors (ODbL). Music: "Monument" by TrackTribe (YouTube Audio Library).

#Shorts #Rotterdam #3Dtimelapse #CityTimelapse #History
```
#### Español
**Titolo (72 car.):** Rotterdam: el puente Erasmo surge de un río vacío | Timelapse 3D #Shorts

```
En 1990 el Maas en Rotterdam es solo agua. En 1996 lo cruza el puente Erasmo, el «Cisne». Míralo crecer en 20 segundos.

SIN IA: cada fotograma se genera con datos abiertos. Los edificios que siguen en pie aparecen en el año de construcción registrado en el registro neerlandés de edificios (BAG); la ciudad primitiva y todo edificio desaparecido son reconstrucciones aproximadas.

El vídeo completo de 10 minutos, desde el dique del Rotte en 1340 hasta hoy: {{URL_VIDEO_LONGO}}

Busca tu calle: ¿en qué año aparece tu edificio? Cuéntamelo en los comentarios.

Datos: 3DBAG del grupo 3D geoinformation, TU Delft (CC BY 4.0), basado en el BAG (Kadaster); © colaboradores de OpenStreetMap (ODbL). Música: "Monument" — TrackTribe (YouTube Audio Library).

#Shorts #Rotterdam #3Dtimelapse #Historia #Ciudades
```
#### Português (BR)
**Titolo (69 car.):** Roterdã: a Ponte Erasmus surge de um rio vazio | Timelapse 3D #Shorts

```
Em 1990 o Maas, em Roterdã, é só água. Em 1996 a Ponte Erasmus, o «Cisne», o atravessa. Veja-a crescer em 20 segundos.

SEM IA: cada quadro é gerado a partir de dados abertos. Os prédios que existem hoje aparecem no ano de construção registrado no cadastro holandês de edificações (BAG); a cidade antiga e todo prédio que já não existe são reconstruções aproximadas.

O vídeo completo de 10 minutos, da barragem do Rotte em 1340 até hoje: {{URL_VIDEO_LONGO}}

Procure a sua rua: em que ano aparece o seu prédio? Conte nos comentários.

Dados: 3DBAG do grupo 3D geoinformation, TU Delft (CC BY 4.0), baseado no BAG (Kadaster); © colaboradores do OpenStreetMap (ODbL). Música: "Monument" — TrackTribe (YouTube Audio Library).

#Shorts #Rotterdam #3Dtimelapse #História #Cidades
```
#### Deutsch
**Titolo (82 car.):** Rotterdam: Die Erasmusbrücke wächst aus einem leeren Fluss | 3D-Zeitraffer #Shorts

```
1990 ist die Maas in Rotterdam nur Wasser. 1996 überspannt sie die Erasmusbrücke, der „Schwan“. Sieh zu, wie sie in 20 Sekunden wächst.

OHNE KI: Jedes Bild wird aus offenen Daten berechnet. Heutige Gebäude erscheinen in dem Baujahr, das im niederländischen Gebäuderegister (BAG) eingetragen ist; die frühe Stadt und jedes nicht mehr vorhandene Gebäude sind ungefähre Rekonstruktionen.

Das ganze 10-Minuten-Video, vom Damm an der Rotte 1340 bis heute: {{URL_VIDEO_LONGO}}

Finde deine Straße: In welchem Jahr erscheint dein Gebäude? Schreib es in die Kommentare.

Daten: 3DBAG der 3D geoinformation group, TU Delft (CC BY 4.0), auf Basis des BAG (Kadaster); © OpenStreetMap-Mitwirkende (ODbL). Musik: "Monument" — TrackTribe (YouTube Audio Library).

#Shorts #Rotterdam #3DZeitraffer #Geschichte #Städte
```
#### Français
**Titolo (71 car.):** Rotterdam : le pont Érasme sort d’un fleuve vide | Timelapse 3D #Shorts

```
En 1990, la Meuse à Rotterdam n’est qu’une étendue d’eau. En 1996, le pont Érasme, le « Cygne », la franchit. Regardez-le surgir en 20 secondes.

SANS IA : chaque image est calculée à partir de données ouvertes. Les bâtiments actuels apparaissent à l’année de construction inscrite au registre néerlandais des bâtiments (BAG) ; la ville ancienne et tout bâtiment disparu sont des reconstitutions approximatives.

La vidéo complète de 10 minutes, du barrage sur la Rotte en 1340 à aujourd’hui : {{URL_VIDEO_LONGO}}

Cherchez votre rue : en quelle année apparaît votre immeuble ? Dites-le en commentaire.

Données : 3DBAG du groupe 3D geoinformation, TU Delft (CC BY 4.0), fondé sur le BAG (Kadaster) ; © contributeurs OpenStreetMap (ODbL). Musique : "Monument" — TrackTribe (YouTube Audio Library).

#Shorts #Rotterdam #3Dtimelapse #Histoire #Villes
```
#### Italiano
**Titolo (73 car.):** Rotterdam: il ponte Erasmo nasce da un fiume vuoto | Timelapse 3D #Shorts

```
Nel 1990 la Mosa a Rotterdam è solo acqua. Nel 1996 la attraversa il ponte Erasmo, il «Cigno». Guardalo crescere in 20 secondi.

SENZA IA: ogni fotogramma è calcolato da dati aperti. Gli edifici di oggi compaiono nell’anno di costruzione registrato nel catasto edilizio olandese (BAG); la città antica e ogni edificio scomparso sono ricostruzioni approssimative.

Il video completo di 10 minuti, dalla diga sul Rotte nel 1340 a oggi: {{URL_VIDEO_LONGO}}

Cerca la tua strada: in che anno compare il tuo edificio? Dimmelo nei commenti.

Dati: 3DBAG del gruppo 3D geoinformation, TU Delft (CC BY 4.0), basato sul BAG (Kadaster); © contributori di OpenStreetMap (ODbL). Musica: "Monument" — TrackTribe (YouTube Audio Library).

#Shorts #Rotterdam #3Dtimelapse #Storia #Città
```
#### Nederlands
**Titolo (75 car.):** Rotterdam: de Erasmusbrug groeit uit een lege rivier | 3D-timelapse #Shorts

```
In 1990 is de Maas bij Rotterdam nog open water. In 1996 ligt de Erasmusbrug, de “Zwaan”, erover. Zie hem groeien in 20 seconden.

GEEN AI-beelden: elk beeld is berekend uit open data. Gebouwen die nu nog staan verschijnen in het bouwjaar uit de Basisregistratie Adressen en Gebouwen (BAG); de vroege stad en elk gebouw dat niet meer bestaat is een benaderde reconstructie.

De hele video van 10 minuten, van de dam in de Rotte in 1340 tot nu: {{URL_VIDEO_LONGO}}

Zoek je straat: in welk jaar verschijnt jouw gebouw? Laat het weten in de reacties.

Data: 3DBAG van de 3D geoinformation group, TU Delft (CC BY 4.0), gebouwd op de BAG (Kadaster); © OpenStreetMap-bijdragers (ODbL). Muziek: "Monument" — TrackTribe (YouTube Audio Library).

#Shorts #Rotterdam #3Dtimelapse #Geschiedenis #Steden
```

---

# Rotterdam — SHORT 3: Il fiume che si riempie (25 s)

**Sorgente:** `rotterdam_full.mp4` (senza overlay, nella cartella `C:\Users\farig\Downloads\rotterdam_work`), secondi **190 → 227** (scelti guardando il LIGHT: prima è prato vuoto, dopo il 3:50 di nuovo prato) del video lungo.
**Perché questi secondi (da `schedule_long.json` e `years_rotterdam.json`, non visti a schermo):** 160,5 s = anno 1801, 238,0 s = anno 1898,6 (schedule `years`); camera in quota alta per tutto il tratto (≥ 1092 m, mai sotto: prima del 238,25 s non c'è nessuno zoom su monumento), spostamento lungo la Maas (target da x=167 a x=-1272 m). Si ferma prima dello zoom sul Witte Huis (240 s) che scende a 131 m e rompe la visione d'insieme. Velocità ×1,5 (37 s → 25 s). Dentro il tratto c'è la sosta della Nieuwe Waterweg (190,8-197,8 s, anno 1866 fermo), che diventa ~2 s.

### Overlay (kit esistente, intervallo personalizzato)
KitShort di `montaggio/kit_overlay.jsx` con un kit copiato per l'intervallo (`montaggio/short_custom_kit.py`, poi `bash montaggio/ov_kit.sh rotterdam_s3 short`). Testo: «THE MAAS FILLS UP» / ROTTERDAM, anno grande che segue lo schedule, era, abitanti, e nell'ultimo 1,5 s «FULL VIDEO ON THE CHANNEL». **Già renderizzato** (`rotterdam_s3_short_overlay.webm`, 1080x1920 trasparente) e scaricabile con questa riga:
```
cd /d C:\Users\farig\Downloads\rotterdam_work && curl.exe -L -o rotterdam_s3_short_overlay.webm https://raw.githubusercontent.com/doctail/city3d/main/cities/rotterdam/delivery/shorts/rotterdam_s3_short_overlay.webm && dir rotterdam_s3_short_overlay.webm
```
Deve apparire: la barra di scaricamento e poi l'elenco con `rotterdam_s3_short_overlay.webm` di 1.063.904 byte (se sono pochi KB è una pagina di errore: scrivi in chat).

### Audio
Waking to Reality (Unicorn Heads) dal secondo 60 del brano.

### Montaggio (cmd, UNA riga) → `rotterdam_short_3.mp4` (1080x1920, 25 s)
```
cd /d C:\Users\farig\Downloads\rotterdam_work && ffmpeg -y -ss 190 -t 37 -i rotterdam_full.mp4 -c:v libvpx-vp9 -i rotterdam_s3_short_overlay.webm -ss 60 -t 25 -i "C:\Users\farig\Downloads\Waking to Reality - Unicorn Heads.mp3" -filter_complex "[0:v]setpts=PTS*0.63514,fps=24,tpad=stop_mode=clone:stop_duration=1.5,eq=contrast=1.03:saturation=1.08,split[s1][s2];[s1]scale=-2:1920,crop=1080:1920,boxblur=40:5,eq=brightness=-0.12[bg];[s2]scale=1080:608[fg];[bg][fg]overlay=0:656[m];[m][1:v]overlay=format=auto,format=yuv420p[v];[2:a]afade=t=in:d=0.1,afade=t=out:st=23.5:d=1.5,loudnorm=I=-14:TP=-1.5:LRA=11[a]" -map "[v]" -map [a] -c:v libx264 -preset slow -crf 18 -c:a aac -b:a 192k -t 25 -movflags +faststart rotterdam_short_3.mp4
```
Controllo (cmd):
```
ffprobe -v error -show_entries stream=codec_name,width,height,duration -of csv=p=0 C:\Users\farig\Downloads\rotterdam_work\rotterdam_short_3.mp4
```
Deve apparire: una riga `h264,1080,1920,25.000000` (±0,05) e una `aac,...25.0...`. Se la durata è diversa, scrivi in chat prima di caricare.

### Titolo e descrizione (EN, poi 6 lingue)
#### English (US) — titolo principale
**Titolo (75 car.):** Rotterdam: The Maas Fills With Harbors, 1800 to 1900 | 3D Timelapse #Shorts

```
A century of the Maas riverfront at Rotterdam, 1800 to 1900, seen from high above: harbors, quays and new districts fill the river’s edge as the city grows from about 53,000 to over 200,000 people.

NO AI imagery: every frame is rendered from open data. Buildings that stand today appear in the construction year recorded in the Dutch building register (BAG); the early town and every building that no longer exists are approximate reconstructions.

Full 10-minute video, from the dam on the Rotte in 1340 to today: {{URL_VIDEO_LONGO}}

Find your street: in what year does your building appear? Tell me in the comments.

Data: 3DBAG by the 3D geoinformation group, TU Delft (CC BY 4.0), built on the BAG (Kadaster); © OpenStreetMap contributors (ODbL). Music: "Waking to Reality" by Unicorn Heads (YouTube Audio Library).

#Shorts #Rotterdam #3Dtimelapse #CityTimelapse #History
```
#### Español
**Titolo (77 car.):** Rotterdam: el Maas se llena de puertos, de 1800 a 1900 | Timelapse 3D #Shorts

```
Un siglo de la ribera del Maas en Rotterdam, de 1800 a 1900, visto desde lo alto: puertos, muelles y barrios nuevos llenan la orilla mientras la ciudad pasa de unos 53 000 a más de 200 000 habitantes.

SIN IA: cada fotograma se genera con datos abiertos. Los edificios que siguen en pie aparecen en el año de construcción registrado en el registro neerlandés de edificios (BAG); la ciudad primitiva y todo edificio desaparecido son reconstrucciones aproximadas.

El vídeo completo de 10 minutos, desde el dique del Rotte en 1340 hasta hoy: {{URL_VIDEO_LONGO}}

Busca tu calle: ¿en qué año aparece tu edificio? Cuéntamelo en los comentarios.

Datos: 3DBAG del grupo 3D geoinformation, TU Delft (CC BY 4.0), basado en el BAG (Kadaster); © colaboradores de OpenStreetMap (ODbL). Música: "Waking to Reality" — Unicorn Heads (YouTube Audio Library).

#Shorts #Rotterdam #3Dtimelapse #Historia #Ciudades
```
#### Português (BR)
**Titolo (73 car.):** Roterdã: o Maas se enche de portos, de 1800 a 1900 | Timelapse 3D #Shorts

```
Um século da margem do Maas em Roterdã, de 1800 a 1900, visto do alto: portos, cais e bairros novos ocupam a beira do rio enquanto a cidade passa de cerca de 53 mil para mais de 200 mil habitantes.

SEM IA: cada quadro é gerado a partir de dados abertos. Os prédios que existem hoje aparecem no ano de construção registrado no cadastro holandês de edificações (BAG); a cidade antiga e todo prédio que já não existe são reconstruções aproximadas.

O vídeo completo de 10 minutos, da barragem do Rotte em 1340 até hoje: {{URL_VIDEO_LONGO}}

Procure a sua rua: em que ano aparece o seu prédio? Conte nos comentários.

Dados: 3DBAG do grupo 3D geoinformation, TU Delft (CC BY 4.0), baseado no BAG (Kadaster); © colaboradores do OpenStreetMap (ODbL). Música: "Waking to Reality" — Unicorn Heads (YouTube Audio Library).

#Shorts #Rotterdam #3Dtimelapse #História #Cidades
```
#### Deutsch
**Titolo (79 car.):** Rotterdam: Die Maas füllt sich mit Häfen, 1800 bis 1900 | 3D-Zeitraffer #Shorts

```
Ein Jahrhundert Maasufer in Rotterdam, 1800 bis 1900, von hoch oben: Häfen, Kais und neue Viertel füllen den Uferrand, während die Stadt von rund 53.000 auf über 200.000 Einwohner wächst.

OHNE KI: Jedes Bild wird aus offenen Daten berechnet. Heutige Gebäude erscheinen in dem Baujahr, das im niederländischen Gebäuderegister (BAG) eingetragen ist; die frühe Stadt und jedes nicht mehr vorhandene Gebäude sind ungefähre Rekonstruktionen.

Das ganze 10-Minuten-Video, vom Damm an der Rotte 1340 bis heute: {{URL_VIDEO_LONGO}}

Finde deine Straße: In welchem Jahr erscheint dein Gebäude? Schreib es in die Kommentare.

Daten: 3DBAG der 3D geoinformation group, TU Delft (CC BY 4.0), auf Basis des BAG (Kadaster); © OpenStreetMap-Mitwirkende (ODbL). Musik: "Waking to Reality" — Unicorn Heads (YouTube Audio Library).

#Shorts #Rotterdam #3DZeitraffer #Geschichte #Städte
```
#### Français
**Titolo (79 car.):** Rotterdam : la Meuse se remplit de ports, de 1800 à 1900 | Timelapse 3D #Shorts

```
Un siècle de rives de la Meuse à Rotterdam, de 1800 à 1900, vu d’en haut : ports, quais et nouveaux quartiers remplissent la berge pendant que la ville passe d’environ 53 000 à plus de 200 000 habitants.

SANS IA : chaque image est calculée à partir de données ouvertes. Les bâtiments actuels apparaissent à l’année de construction inscrite au registre néerlandais des bâtiments (BAG) ; la ville ancienne et tout bâtiment disparu sont des reconstitutions approximatives.

La vidéo complète de 10 minutes, du barrage sur la Rotte en 1340 à aujourd’hui : {{URL_VIDEO_LONGO}}

Cherchez votre rue : en quelle année apparaît votre immeuble ? Dites-le en commentaire.

Données : 3DBAG du groupe 3D geoinformation, TU Delft (CC BY 4.0), fondé sur le BAG (Kadaster) ; © contributeurs OpenStreetMap (ODbL). Musique : "Waking to Reality" — Unicorn Heads (YouTube Audio Library).

#Shorts #Rotterdam #3Dtimelapse #Histoire #Villes
```
#### Italiano
**Titolo (79 car.):** Rotterdam: la Mosa si riempie di porti, dal 1800 al 1900 | Timelapse 3D #Shorts

```
Un secolo di sponde della Mosa a Rotterdam, dal 1800 al 1900, visto dall’alto: porti, banchine e nuovi quartieri riempiono la riva mentre la città passa da circa 53.000 a oltre 200.000 abitanti.

SENZA IA: ogni fotogramma è calcolato da dati aperti. Gli edifici di oggi compaiono nell’anno di costruzione registrato nel catasto edilizio olandese (BAG); la città antica e ogni edificio scomparso sono ricostruzioni approssimative.

Il video completo di 10 minuti, dalla diga sul Rotte nel 1340 a oggi: {{URL_VIDEO_LONGO}}

Cerca la tua strada: in che anno compare il tuo edificio? Dimmelo nei commenti.

Dati: 3DBAG del gruppo 3D geoinformation, TU Delft (CC BY 4.0), basato sul BAG (Kadaster); © contributori di OpenStreetMap (ODbL). Musica: "Waking to Reality" — Unicorn Heads (YouTube Audio Library).

#Shorts #Rotterdam #3Dtimelapse #Storia #Città
```
#### Nederlands
**Titolo (77 car.):** Rotterdam: de Maas vult zich met havens, 1800 tot 1900 | 3D-timelapse #Shorts

```
Een eeuw Maasoever in Rotterdam, 1800 tot 1900, van hoog boven: havens, kades en nieuwe wijken vullen de oever terwijl de stad groeit van zo’n 53.000 naar ruim 200.000 inwoners.

GEEN AI-beelden: elk beeld is berekend uit open data. Gebouwen die nu nog staan verschijnen in het bouwjaar uit de Basisregistratie Adressen en Gebouwen (BAG); de vroege stad en elk gebouw dat niet meer bestaat is een benaderde reconstructie.

De hele video van 10 minuten, van de dam in de Rotte in 1340 tot nu: {{URL_VIDEO_LONGO}}

Zoek je straat: in welk jaar verschijnt jouw gebouw? Laat het weten in de reacties.

Data: 3DBAG van de 3D geoinformation group, TU Delft (CC BY 4.0), gebouwd op de BAG (Kadaster); © OpenStreetMap-bijdragers (ODbL). Muziek: "Waking to Reality" — Unicorn Heads (YouTube Audio Library).

#Shorts #Rotterdam #3Dtimelapse #Geschiedenis #Steden
```

---

# Rotterdam — SHORT 4: Rotterdam in 28 secondi, 1340-oggi (28 s)

**Sorgente:** `rotterdam_full.mp4` (senza overlay, nella cartella `C:\Users\farig\Downloads\rotterdam_work`), secondi **10,5 → 594,0** del video lungo.
**Perché questi secondi (da `schedule_long.json` e `years_rotterdam.json`, non visti a schermo):** Formato standard (come Marsiglia/Lione): a = title_t + 1,0 = 10,5 s (1340), b = durata − 6,0 = 594,0 s (prima di CTA e fonti), da `kit_rotterdam.json` chiave `short`. Il bombardamento resta compresso (nessuna sosta dedicata, come nel lungo accelerato).

### Overlay (kit esistente, intervallo personalizzato)
KitShort di `montaggio/kit_overlay.jsx` con un kit copiato per l'intervallo (`montaggio/short_custom_kit.py`, poi `bash montaggio/ov_kit.sh rotterdam_s4 short`). Testo: «686 YEARS IN 28 SECONDS» / ROTTERDAM, anno grande che segue lo schedule, era, abitanti, e nell'ultimo 1,5 s «FULL VIDEO ON THE CHANNEL». **Già renderizzato** (`rotterdam_s4_short_overlay.webm`, 1080x1920 trasparente) e scaricabile con questa riga:
```
cd /d C:\Users\farig\Downloads\rotterdam_work && curl.exe -L -o rotterdam_s4_short_overlay.webm https://raw.githubusercontent.com/doctail/city3d/main/cities/rotterdam/delivery/shorts/rotterdam_s4_short_overlay.webm && dir rotterdam_s4_short_overlay.webm
```
Deve apparire: la barra di scaricamento e poi l'elenco con `rotterdam_s4_short_overlay.webm` di 1.684.859 byte (se sono pochi KB è una pagina di errore: scrivi in chat).

### Audio
`rotterdam_short_audio.m4a` (la produce `sfx_kit.py` nel passo audio del lungo: 28,0 s, musica + effetti, dissolvenza finale).

### Montaggio (cmd, UNA riga) → `rotterdam_short_4.mp4` (1080x1920, 28 s)
```
cd /d C:\Users\farig\Downloads\rotterdam_work && ffmpeg -y -ss 10.5 -t 583.5 -i rotterdam_full.mp4 -c:v libvpx-vp9 -i rotterdam_s4_short_overlay.webm -i rotterdam_short_audio.m4a -filter_complex "[0:v]setpts=PTS*0.045415,fps=24,tpad=stop_mode=clone:stop_duration=1.5,eq=contrast=1.03:saturation=1.08,split[s1][s2];[s1]scale=-2:1920,crop=1080:1920,boxblur=40:5,eq=brightness=-0.12[bg];[s2]scale=1080:608[fg];[bg][fg]overlay=0:656[m];[m][1:v]overlay=format=auto,format=yuv420p[v]" -map "[v]" -map 2:a -c:v libx264 -preset slow -crf 18 -c:a copy -t 28 -movflags +faststart rotterdam_short_4.mp4
```
Controllo (cmd):
```
ffprobe -v error -show_entries stream=codec_name,width,height,duration -of csv=p=0 C:\Users\farig\Downloads\rotterdam_work\rotterdam_short_4.mp4
```
Deve apparire: una riga `h264,1080,1920,28.000000` (±0,05) e una `aac,...28.0...`. Se la durata è diversa, scrivi in chat prima di caricare.

### Titolo e descrizione (EN, poi 6 lingue)
#### English (US) — titolo principale
**Titolo (80 car.):** Rotterdam: From a Dam on the Rotte to Today in 28 Seconds | 3D Timelapse #Shorts

```
Rotterdam from a dam on the Rotte in 1340 to the skyline of today, 686 years in 28 seconds. The center destroyed on May 14, 1940 is rebuilt from scratch.

NO AI imagery: every frame is rendered from open data. Buildings that stand today appear in the construction year recorded in the Dutch building register (BAG); the early town and every building that no longer exists are approximate reconstructions.

Full 10-minute video, from the dam on the Rotte in 1340 to today: {{URL_VIDEO_LONGO}}

Find your street: in what year does your building appear? Tell me in the comments.

Data: 3DBAG by the 3D geoinformation group, TU Delft (CC BY 4.0), built on the BAG (Kadaster); © OpenStreetMap contributors (ODbL). Music: "Monument" by TrackTribe · "Waking to Reality" by Unicorn Heads (YouTube Audio Library).

#Shorts #Rotterdam #3Dtimelapse #CityTimelapse #History
```
#### Español
**Titolo (78 car.):** Rotterdam: de un dique en el Rotte a hoy en 28 segundos | Timelapse 3D #Shorts

```
Rotterdam desde un dique en el Rotte en 1340 hasta el skyline de hoy: 686 años en 28 segundos. El centro destruido el 14 de mayo de 1940 se reconstruye desde cero.

SIN IA: cada fotograma se genera con datos abiertos. Los edificios que siguen en pie aparecen en el año de construcción registrado en el registro neerlandés de edificios (BAG); la ciudad primitiva y todo edificio desaparecido son reconstrucciones aproximadas.

El vídeo completo de 10 minutos, desde el dique del Rotte en 1340 hasta hoy: {{URL_VIDEO_LONGO}}

Busca tu calle: ¿en qué año aparece tu edificio? Cuéntamelo en los comentarios.

Datos: 3DBAG del grupo 3D geoinformation, TU Delft (CC BY 4.0), basado en el BAG (Kadaster); © colaboradores de OpenStreetMap (ODbL). Música: "Monument" — TrackTribe · "Waking to Reality" — Unicorn Heads (YouTube Audio Library).

#Shorts #Rotterdam #3Dtimelapse #Historia #Ciudades
```
#### Português (BR)
**Titolo (80 car.):** Roterdã: de uma barragem no Rotte até hoje em 28 segundos | Timelapse 3D #Shorts

```
Roterdã desde uma barragem no Rotte em 1340 até o skyline de hoje: 686 anos em 28 segundos. O centro destruído em 14 de maio de 1940 é reconstruído do zero.

SEM IA: cada quadro é gerado a partir de dados abertos. Os prédios que existem hoje aparecem no ano de construção registrado no cadastro holandês de edificações (BAG); a cidade antiga e todo prédio que já não existe são reconstruções aproximadas.

O vídeo completo de 10 minutos, da barragem do Rotte em 1340 até hoje: {{URL_VIDEO_LONGO}}

Procure a sua rua: em que ano aparece o seu prédio? Conte nos comentários.

Dados: 3DBAG do grupo 3D geoinformation, TU Delft (CC BY 4.0), baseado no BAG (Kadaster); © colaboradores do OpenStreetMap (ODbL). Música: "Monument" — TrackTribe · "Waking to Reality" — Unicorn Heads (YouTube Audio Library).

#Shorts #Rotterdam #3Dtimelapse #História #Cidades
```
#### Deutsch
**Titolo (81 car.):** Rotterdam: Vom Damm an der Rotte bis heute in 28 Sekunden | 3D-Zeitraffer #Shorts

```
Rotterdam vom Damm an der Rotte 1340 bis zur heutigen Skyline: 686 Jahre in 28 Sekunden. Das am 14. Mai 1940 zerstörte Zentrum wird von Grund auf neu gebaut.

OHNE KI: Jedes Bild wird aus offenen Daten berechnet. Heutige Gebäude erscheinen in dem Baujahr, das im niederländischen Gebäuderegister (BAG) eingetragen ist; die frühe Stadt und jedes nicht mehr vorhandene Gebäude sind ungefähre Rekonstruktionen.

Das ganze 10-Minuten-Video, vom Damm an der Rotte 1340 bis heute: {{URL_VIDEO_LONGO}}

Finde deine Straße: In welchem Jahr erscheint dein Gebäude? Schreib es in die Kommentare.

Daten: 3DBAG der 3D geoinformation group, TU Delft (CC BY 4.0), auf Basis des BAG (Kadaster); © OpenStreetMap-Mitwirkende (ODbL). Musik: "Monument" — TrackTribe · "Waking to Reality" — Unicorn Heads (YouTube Audio Library).

#Shorts #Rotterdam #3DZeitraffer #Geschichte #Städte
```
#### Français
**Titolo (89 car.):** Rotterdam : d’un barrage sur la Rotte à aujourd’hui en 28 secondes | Timelapse 3D #Shorts

```
Rotterdam, du barrage sur la Rotte en 1340 à la skyline d’aujourd’hui : 686 ans en 28 secondes. Le centre détruit le 14 mai 1940 est reconstruit de zéro.

SANS IA : chaque image est calculée à partir de données ouvertes. Les bâtiments actuels apparaissent à l’année de construction inscrite au registre néerlandais des bâtiments (BAG) ; la ville ancienne et tout bâtiment disparu sont des reconstitutions approximatives.

La vidéo complète de 10 minutes, du barrage sur la Rotte en 1340 à aujourd’hui : {{URL_VIDEO_LONGO}}

Cherchez votre rue : en quelle année apparaît votre immeuble ? Dites-le en commentaire.

Données : 3DBAG du groupe 3D geoinformation, TU Delft (CC BY 4.0), fondé sur le BAG (Kadaster) ; © contributeurs OpenStreetMap (ODbL). Musique : "Monument" — TrackTribe · "Waking to Reality" — Unicorn Heads (YouTube Audio Library).

#Shorts #Rotterdam #3Dtimelapse #Histoire #Villes
```
#### Italiano
**Titolo (76 car.):** Rotterdam: da una diga sul Rotte a oggi in 28 secondi | Timelapse 3D #Shorts

```
Rotterdam dalla diga sul Rotte nel 1340 allo skyline di oggi: 686 anni in 28 secondi. Il centro distrutto il 14 maggio 1940 viene ricostruito da zero.

SENZA IA: ogni fotogramma è calcolato da dati aperti. Gli edifici di oggi compaiono nell’anno di costruzione registrato nel catasto edilizio olandese (BAG); la città antica e ogni edificio scomparso sono ricostruzioni approssimative.

Il video completo di 10 minuti, dalla diga sul Rotte nel 1340 a oggi: {{URL_VIDEO_LONGO}}

Cerca la tua strada: in che anno compare il tuo edificio? Dimmelo nei commenti.

Dati: 3DBAG del gruppo 3D geoinformation, TU Delft (CC BY 4.0), basato sul BAG (Kadaster); © contributori di OpenStreetMap (ODbL). Musica: "Monument" — TrackTribe · "Waking to Reality" — Unicorn Heads (YouTube Audio Library).

#Shorts #Rotterdam #3Dtimelapse #Storia #Città
```
#### Nederlands
**Titolo (79 car.):** Rotterdam: van een dam in de Rotte tot nu in 28 seconden | 3D-timelapse #Shorts

```
Rotterdam van een dam in de Rotte in 1340 tot de skyline van nu: 686 jaar in 28 seconden. Het op 14 mei 1940 verwoeste centrum wordt helemaal opnieuw opgebouwd.

GEEN AI-beelden: elk beeld is berekend uit open data. Gebouwen die nu nog staan verschijnen in het bouwjaar uit de Basisregistratie Adressen en Gebouwen (BAG); de vroege stad en elk gebouw dat niet meer bestaat is een benaderde reconstructie.

De hele video van 10 minuten, van de dam in de Rotte in 1340 tot nu: {{URL_VIDEO_LONGO}}

Zoek je straat: in welk jaar verschijnt jouw gebouw? Laat het weten in de reacties.

Data: 3DBAG van de 3D geoinformation group, TU Delft (CC BY 4.0), gebouwd op de BAG (Kadaster); © OpenStreetMap-bijdragers (ODbL). Muziek: "Monument" — TrackTribe · "Waking to Reality" — Unicorn Heads (YouTube Audio Library).

#Shorts #Rotterdam #3Dtimelapse #Geschiedenis #Steden
```
