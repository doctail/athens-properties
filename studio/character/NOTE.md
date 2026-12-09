# NICO: personaggio originale neutro + test "BONK" (09/12/2026)

Personaggio e nicchia sono lavori separati: Nico non e' legato a nessun canale, epoca o tema. Gli oggetti di nicchia si aggiungono per ogni show.

- Personaggio: `src/nico.py` (SVG parametrico da un dict di posa: vista front/q34/side, 7 espressioni, ciclo di camminata con piede d'appoggio bloccato, 4 azioni, braccio "rubber hose", sciarpa con follow-through `scarf`/`scarf_lift`).
- Tavole: `sheets/model_sheet.png` (frontale, 3/4, profilo, sciarpa in movimento, camminata 4 pose, palette, regole, prova 100 px), `sheets/expressions.png` (6, prova a 100 px), `sheets/actions.png` (4: wave, point, cheer, think).
- Round QA "guarda-nomina-correggi": `qa/rounds/r01..r09` (confronto col riferimento a 300 e 100 px; r04, r05, r08 e r09 nella scena 3D).
- Test: `renders/nico_test_1080x1920.mp4` (11 s, 24 fps, AAC) + `renders/nico_test_preview_540x960.mp4`. Rifare: `bash render.sh`. Controllo: `qa/check/`.

## Nico in 3 righe
- Ottimista e curioso: entra in ogni scena contento, nota tutto, e' lo spettatore dentro la storia.
- Le cose gli capitano addosso (letteralmente): reagisce in grande, poi ci ride sopra e saluta.
- Gentile e un po' goffo; mai cinico. Parla poco: espressioni e gesti fanno il lavoro.

## Silhouette e regole
- Testa tonda bianca grande (~45% dell'altezza), calotta di capelli slate con frangia a zig-zag e un ricciolo-germoglio in cima (si legge a 100 px), giacca teal con zip, pantaloni slate, sneakers bianche con lacci corallo.
- Oggetto-firma: la sciarpa corallo; la coda segue il movimento (orizzontale in camminata, si abbassa allo stop, brezza leggera a riposo).
- Palette 5: INK #2A1D17, WHITE #FBF7EE, TEAL #2A9D8F, CORAL #F2645A, SLATE #3F4660. Ombra = stessa tinta piu' scura, in basso a destra (luce in alto a sinistra), una sola per forma.
- Una sola linea INK, spessore 9 su testa 256. Occhi ovali scuri con riflesso, niente naso; emozioni in sopracciglia e bocca. Svolte con 2 disegni (profilo, 3/4, fronte).
- Mai il design del pilota dell'altro canale (casco, occhialoni, tuta blu, amaca).

## Tecnica
- Nico = billboard nella scena Blender (Cycles CPU), texture a sequenza da `src/char_frames.py`, posizione x dai piedi bloccati (`walk.json`).
- Mondo (parco all'ora d'oro, aereo di carta 3D) a 576x1024 12 spp + denoise, ingrandito; Nico nitido a 1080x1920 (passata solo-billboard, l'aereo fa da holdout) sopra; post: pulviscolo caldo, stella d'impatto, bloom, vignetta, grade del primo piano, grana, testi.
- Suono sintetizzato (`src/sound.py`): musica pizzicata a 90 BPM sui passi, whoosh dell'aereo, bonk, cinguettii, stinger e coda allegra sul saluto.

## Tempi misurati (CPU locale)
- Sprite SVG 264 fotogrammi: 31 s. Mondo 576x1024 12 spp: ~10.5 s/fotogramma. Pipeline completa (sprite, mondo, passata Nico 1080x1920, post, suono, master): 3590 s.

## Reel 10 s "DO NOT PRESS" con le dinamiche SEGMENT ZERO (09/12/2026)
- Codice `src/reel_*.py` (timeline, sprite, scena Blender, post, suono), pod in `pod/` (`pod_run.sh`, `POD_GO.md`), voce Piper in `pod/assets/` (rifare con `pod/make_voice.py`).
- 10 inquadrature con camera sempre in moto, controllo automatico `pod/camera_check.py` (camera ferma, Nico tagliato, testo nel mondo sotto i sottotitoli). Fogli locali in `pod/check/`.
