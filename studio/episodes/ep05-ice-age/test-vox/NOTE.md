# EP05 test-vox: Dave CAMMINA in un mondo di carta stile Vox (23,6 s)

Comando (dalla root del repo): `bash studio/episodes/ep05-ice-age/test-vox/render.sh` (aggiungi `--prep` per rifare ritagli, mappa, texture).
Output: `dave_vox_16x9.mp4`, `dave_vox_9x16.mp4` (stesso montaggio, 30 fps, -13,9 LUFS integrati, picco -1,4 dBFS), light `dave_vox_light_640x360.mp4` / `_360x640.mp4`, loop camminata isolato `dave_walk_cycle_loop.mp4` / `.gif` (3 cicli, 1080x1080, sfondo neutro). Fogli QA in `qa/`.
Costo: 0 (voce EP05 esistente `audio/s01.mp3` 35,95-55,05 s, nessuna generazione, nessun pod).

## Scena
0-2 s gancio: zoom stretto su Dave che cammina su carta, linea rossa tratteggiata davanti, cartellino "20,000 YEARS AGO".
2-11 s mappa che si disegna (Natural Earth 50m), ghiaccio dell'ultimo massimo glaciale che entra strappato, bordo del ghiaccio tracciato a mano, "NO ICE", timbri su Africa/Asia, tratteggio della steppa, cerchio "DAVE'S PATCH"; la camera fa pull-out, push-in e tuffo sul punto di Dave (Ucraina).
11 s strappo di carta -> steppa a strati (ghiacciaio, colline, mandria lontana, terreno con neve, erba in primo piano sfocata), parallasse, vento e fiocchi; checklist COLD/DRY/WINDY, note GRASSLAND e GRAZING HERDS con frecce.
17,5 s gag: entra il mammut grande, Dave si ferma di colpo, "!", salto, tremore, inset strappato (faccia terrorizzata -> fiera), timbro "MAMMOTHS INCLUDED", telefono, flash, polaroid "NO SIGNAL. GREAT SHOT.", barrito, Dave si gira (flip di carta) ed esce correndo a sinistra.

## Cosa funziona
- Camminata vera: rig 2D (busto dal model sheet, vista laterale; gambe e scarpe vettoriali) con piano dei passi condiviso tra immagine e audio. Il piede in appoggio e' fisso nel mondo per costruzione, IK a due ossa, tallone/punta che ruotano, bob del bacino dalla lunghezza delle gambe. Controllato ogni 0,1 s su fermata e uscita: nessuno slittamento.
- Passi audio sui contatti (tap sulla mappa, crunch sulla neve), tonfi del mammut dalla stessa formula dell'andatura; vento, musica con ducking (-12 dB misurati sotto la voce), loudnorm 2 passate.
- Integrazione: grana e texture carta sopra tutto (anche su Dave), ombra portata coerente, orme e sbuffi di neve a ogni appoggio, traccia nella neve.
- Nessun intervallo senza evento visivo oltre ~2 s (verificato sui cue). 9:16 con layout proprio (Dave piu' grande, terreno a 0,76 H, inset e note spostati): niente testo tagliato o sovrapposto nei fotogrammi QA.

## Cosa non va / limiti reali
- Dave non parla: niente lip sync (la bocca del model sheet in vista laterale e' una sola); parla il narratore. Le espressioni sono solo nell'inset, non sul personaggio che cammina.
- Il busto e' un ritaglio rigido: braccia e cappuccio non oscillano (solo rotazione e squash del busto); a fermo si nota. Servirebbe un busto spezzato in braccio/avambraccio/testa.
- Il mammut e i paesaggi sono SVG disegnati in codice: coerenti ma piu' semplici del model sheet di Dave. Il contorno del ghiaccio LGM e' approssimato (illustrativo).
- Il gancio 9:16 nei primi 2 s e' un Dave piccolo su carta beige: leggibile, non fortissimo.

## Scartato (e perche')
- Pose di camminata generate con IA (vidIQ/Canva/vsub sprites): servono un'immagine di riferimento ospitata; l'upload Canva e' bloccato dal proxy (403). Sostituito dal rig, che non ha slittamento e costa 0.
- Corpo frontale + testa espressiva incollata: cucitura visibile al collo -> reazione spostata in un inset strappato.
- Bordo bianco "sticker" attorno a Dave: sembrava un adesivo, non parte del mondo -> rimosso, ombra morbida al suo posto.
- Confini dei paesi sulla mappa: lasciavano schegge -> unione delle terre con shapely.
- Polaroid con didascalia che toccava il bordo, GRASSLAND e GRAZING HERDS sopra il mammut, inset sopra il timbro in 9:16: corretti e ri-renderizzati.

## Scelte tecniche
Remotion 4.0.293 (ogni fotogramma e' funzione del tempo; SVG + React). Python per preparazione: `prep/prep.py` (ritagli dal model sheet, pulizia orlo), `prep/plan.py` (piano dei passi -> `steps.json`), `prep/geo.py` (mappa, ghiaccio, percorso), `prep/tex.py` (carta e grana). Audio: `project/mix.py` (effetti sintetizzati in numpy, niente campioni). Font Luckiest Guy, Permanent Marker, Special Elite.

## Tempi MISURATI (questa macchina, CPU, concurrency 4)
- Sessione dell'agente: inizio 13:32:43 UTC, fine 14:35 UTC circa (dal `date`), compresa scrittura codice e QA.
- Render finale 16:9 1920x1080: 234 s (prima versione 241 s). Render finale 9:16: 212 s (prima 203 s). Bozze a meta' risoluzione: ~80 s ciascuna.
- Mix audio: 3 s. Mux + versioni light: 13 s. Ricodifica finale crf 21 dei due formati: 106 s. Loop camminata: 7 s.
- Rapporto render: ~10 s di CPU per secondo di video per formato a piena risoluzione.

## Per un episodio intero (cosa servirebbe, NON misurato)
- Il rig e il planner sono riusabili: una nuova scena di camminata e' un blocco `walk` in `cues.json`. Ogni nuovo ambiente/animale/oggetto va invece disegnato in SVG o preparato come ritaglio.
- Servirebbero: busto articolato (braccia), 2-3 viste di Dave (fronte, 3/4, retro) riggate allo stesso modo, una libreria di elementi carta (timbri, note, polaroid gia' presenti in `Ui.tsx`), e un modo per il lip sync se Dave deve parlare.
- Il tempo di render scala con la durata (misura sopra: ~10 s CPU per secondo per formato); il tempo di scrittura scene non e' stimabile da un solo test.
