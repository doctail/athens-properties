# EP05 test-alive: la cold open (0:00-0:23) con Dave vivo

Comando (dalla root del repo): `bash studio/episodes/ep05-ice-age/test-alive/render.sh` (aggiungi `--prep` per rifare i ritagli).
Output: `dave_alive_16x9.mp4`, `dave_alive_9x16.mp4` (23,4 s, 30 fps, -14,0 LUFS, picco -1,4 dBFS), versioni light `dave_alive_light_640x360.mp4` e `_360x640.mp4`. Fogli QA in `qa/`.

## Confronto onesto con la pipeline attuale (`qa/before_current_pipeline.jpg`, render di `render_episode.py` sulla stessa sezione)
1. Ogni immagine e' una foto ferma: dentro l'inquadratura non si muove niente, solo uno zoom lento di tutto il quadro.
2. Tempi morti: l'immagine 002 (Dave di spalle) resta ~5 s senza nessun evento; il cappotto "vola via" in un'immagine statica.
3. Le dissolvenze lente creano doppie immagini fantasma (due Dave sovrapposti) invece di tagli netti sul parlato.
4. L'HUD e' un riquadro generico (box nero con numero) appoggiato sopra, non racconta niente e non dialoga con la scena.
5. Nessun suono di scena: voce + musica, niente vento, niente colpi sugli eventi, quindi niente ritmo.

## Metodo (cosa c'e' nella scena)
- Ritaglio: rembg (isnet-anime / isnet-general-use) e SAM con punti (rembg `sam`) dove il soggetto tocca la grotta o il terreno; maschera binaria allargata di 1 px cosi' il bordo esterno e' la linea d'inchiostro del disegno (niente aloni). Fondo ricostruito: Telea dove Dave si muove poco, riempimento per righe dove un oggetto vola via (cappotto). Cielo/terreno estesi per il 9:16.
- Puppet: respiro (scala), tremito (rumore), salto/sussulto a molla, inclinazione nel vento, corsa sul posto; palpebre disegnate sopra gli occhi (3 fotogrammi) e denti che battono (bocca divisa, mascella che scende 4/7/10 px) a tempo con i click del suono.
- Camera a 3 piani + oggetti in primo piano (parallasse vero: fondo 0,55, terreno 1, erba 1,45, cappotto 1,12), deriva a mano, scuotimenti sui colpi, whip pan con entrambe le inquadrature in campo.
- Particelle: neve a 3 profondita' spinta dalla stessa curva del vento del suono, raffiche disegnate (stroke che corre), fiato condensato.
- Spiegone stile doodle: sezione del ghiacciaio disegnata a mano (linee che si tracciano, "boil" ogni 0,1 s), freccia di quota legata al contatore FEET OF ICE; biglietto "WATCH HIM SHIVER" + timbro DEAL!; freccia "100% COTTON (USELESS)".
- HUD cinetico: contatore che accelera e sbatte a 10,000, barra WARMTH che si svuota 100->8% con allarme e cristalli di brina, contatore 20,000 YEARS AGO, domanda parola per parola, titolo a lettere che cadono.
- Suono: 15 SFX sintetizzati in `mix.py` dagli stessi tempi di `src/cues.json` che legge l'immagine (sync per costruzione), letto di vento, musica (Science Montage) abbassata di 15 dB sotto la voce, loudnorm a 2 passate -14 LUFS.
- Ritmo: nessun buco >2,4 s senza evento nuovo (richiesto <3 s); aggancio a 0 s (contatore che corre + Dave che trema + disegno che parte).

## Motore: Remotion (perche')
Era gia' nel progetto, rende fotogramma per fotogramma una funzione pura del tempo (React + SVG = linee che si disegnano e testo nitido) e le due versioni escono dallo stesso codice con `pick(fmt, ...)`; HyperFrames/vsub non aggiungevano niente e vsub manda il video nell'editor invece di renderlo qui.

## Cosa funziona / cosa e' stato scartato
- Funziona: ritagli puliti su tutte e 7 le figure, parallasse, neve/vento, palpebre, timbro e contatori, sync suono-immagine, 9:16 composto per conto suo (non un ritaglio del 16:9).
- Scartato: birefnet (memoria esaurita su 15 GB), Telea sotto oggetti che si spostano (macchie visibili: sostituito), allineamento parola per parola con Whisper (modelli su Hugging Face bloccati dalla rete: tempi presi dalle pause della voce, precisione ~0,1-0,2 s), sostituzione della faccia con le espressioni del model sheet (angolo e scala diversi, si vedeva il trucco).
- Labiale: Dave nel formato non parla (solo fumetti, voce = narratore), quindi niente lip sync sulla voce; la bocca e' sincronizzata ai denti che battono. Se un giorno Dave parla, la stessa tecnica (bocca divisa) regge solo aperture piccole.
- Limiti visibili: palpebra chiusa piatta (linea dritta), braccia non articolate (si muove il corpo intero), le immagini Flow restano il limite di posa: Dave puo' "recitare" solo la posa disegnata.

## Tempi e costi (misurati, 4 CPU, niente GPU)
- Render Remotion: 57 s per il 16:9 e 55 s per il 9:16 su 23,4 s = ~2,4 s di calcolo per secondo di video per formato. Ritagli `prep.py` 25 s, mix 3 s. Totale comando ~2 min 20 s.
- Costo: 0. La voce c'era gia' (`audio/s00.mp3`), nessuna chiamata a pagamento, niente pod.

## Episodio intero da 6-7 min: stima onesta
- Render: ~17 min per formato sulla stessa macchina (gratis, niente pod).
- Il collo di bottiglia e' la regia, non il render: questa scena (23 s) ha richiesto ~4 h di agente, buona parte per costruire i componenti (ora riusabili: Plane, Puppet, Snow, Wind, Draw, Odometer, Warmth). Con i componenti pronti stimo ~1,5-2 h per minuto finito: 10-14 h di agente per episodio, cioe' 2-3 sessioni, piu' una revisione del proprietario sulla versione light.
- Serve per scalare: (1) un file di scena per sezione (camera, eventi, SFX) generato dallo script.md invece che scritto a mano; (2) immagini Flow pensate per il puppet: Dave su sfondo semplice + lo stesso sfondo senza Dave + 2-3 varianti di bocca/occhi della stessa posa (evita ricostruzioni del fondo e rende possibili espressioni vere); (3) controllo automatico dei buchi di ritmo sulla schedule.
