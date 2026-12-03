# Toon base – Shorts di Dave (e altri personaggi)

Base riutilizzabile allineata a `s2-burn-bones-v6.html`. Lo Short S2 riscritto come dati
(`stories/s2-burn-bones.json`) produce un video **identico bit per bit** alla v6 (PSNR infinito su 720 frame).

File: `engine.js` (core, IK, molle, camera, wipe, didascalie, badge, barra, loop, interprete JSON) ·
`dave.js` (personaggio + libreria azioni) · `props.js` (oggetti) · `scenes.js` (sfondi) ·
`short.template.html` (carica tutto e legge il JSON) · `render.js` (render mp4).

## Nuovo Short in 5 passi
1. Copia `stories/s2-burn-bones.json` in `stories/<nome>.json`; imposta `badge` e, per ogni scena, `dur` e `caption` (testo EN).
2. Per ogni scena scegli `bg` (`day`, `dusk`, `dayEmpty`, `flat`) e `camera` (`x`,`y`,`z`,`r` come tracce `[[t,v,ease],...]` o espressioni `"=..."`).
3. Posiziona Dave (`dave: {x,y,s,preset:'stand'|'crouch'}`) e scrivi `do`: lista ordinata di operazioni
   `{"keys":{campo:traccia}}`, `{"add":{...}}`, `{"set":{...}}`, `{"mul":{...}}`, `{"win":[a,b,"()"|"[)"|...], ...}`, `{"act":"nome",...}`.
4. Metti gli oggetti in `layers`: `{"pf":parallasse,"items":[...]}` (mondo, segue la camera) o `{"screen":true,...}` (schermo). `{"type":"dave"}` indica dove disegnare Dave.
5. Render: `cd base && NODE_PATH=$(npm root -g) node render.js stories/<nome>.json out.mp4 24`. Anteprima: `npx http-server base` poi `short.template.html?story=stories/<nome>.json` (in console: `setT(3.2)`).

Tempi sempre in secondi di scena. Ease: `inout` (default), `snap`, `over`, `big`, `soft`, `out`, `in`, `ant`, `eio`, `sio`, `eo`, `ei`, `back`, `lin`, o `[x1,y1,x2,y2]`.
`vars` di scena (tracce o espressioni) sono usabili nelle espressioni (es. `"int":"=flare"`). Loop esatto: l'ultima scena chiude sulla posa iniziale (`toShiverLoop`), tutti i cicli usano `Wn(n)` (n cicli interi sulla durata totale).

## Disponibile
- **Azioni** (`act`): `shiver`, `stomps`, `look`, `pickUpRaise`, `proudHold`, `walk`, `stepTo`, `warmHands`, `joy`, `handsTo`, `reachGrabLift`, `handToKnee`, `handBlend`, `pulses`, `pullReach`, `jumpBackTake`, `sway`, `inspectLens`, `nod`, `shrug`, `relaxShrug`, `talk`, `toShiverLoop` (parametri: commento sopra ciascuna in `dave.js`).
- **Campi di posa** (keys/set/add): corpo `px py lean sq shrug shiv`; testa `turn tilt nod hbob hairUp`; occhi `look[x,y] eyeS pr lid lidL lidR happy cross`; sopracciglia `brow browL browR angry`; bocca `m` (`smile grin o worry chatter flat`) `mo`; viso `blushX nw sniff`; mani `hL hR` (target IK in coordinate corpo), `bendL bendR` (lato gomito forzato, -1..1; default automatico), `htL htR` (`open point fist up`), `hrL hrR`, `upWL upWR` (`poleL poleR` non usati più dalle braccia); piedi `fL fR frL frR kL kR`; ordine `armsFront armOrder farArm walkDir`.
- **Props** (`type`): `dave bone charcoal tree mound hut smoke fire fireGlow ellipse tint snow snowPuff footPuffs breath burst sparkRing held lensView question` (+ funzioni `mammoth cloud mountains hills macro` usate dagli sfondi). `held` = oggetto in mano con angolo fisso nel mondo (`item: bone | lensHandle`).
- **Sfondi**: `day` (neve, sole, nuvole, mammut che camminano), `dusk` (stelle, tramonto), `dayEmpty`, `flat`.

## Regole di qualità (obbligatorie)
- **Testa solida**: nessuno squash/skew sul cranio (il motore annulla lo squash del corpo sulla testa); accenti sulla testa solo con rotazioni/traslazioni nette con easing (`tilt`, `turn`, `hbob`, `nod`).
- **Capelli = massa unica** su molla quasi critica (k=400, c=32: ~1,5% overshoot, assestamento ~0,25 s), max ±3° e ±2,5 px; barba al 30% dei capelli. `hairUp` solleva rigidamente la massa (max ~8 px).
- **Controllo anatomico obbligatorio**: in console (o via playwright) `anatReport(24,1)` deve dare `0 flagged` prima del render.

## Anatomia e limiti delle articolazioni (v6)
- Segmenti: braccio 168 + avambraccio 156 (spalla a ±124,-612), coscia 156 + tibia 152 (anca a ±56 dal perno). Le ossa **non si allungano mai**.
- Gomito e ginocchio piegano da una sola parte, **flessione 0-148°**: il target viene limitato tra piega minima e 99,5% della portata. Target fuori portata = la mano/il piede si ferma prima (mai braccio teso che "tira"): sposta il corpo (`lean`, `py`, `px`) o il target, non allungare.
- Lato del gomito **automatico e anatomico**: punta sempre verso l'esterno/il basso rispetto alla linea spalla-mano; il cambio di lato passa per il braccio dritto (niente scatti). `bendL/R` solo per eccezioni.
- Clavicola: la spalla sale (fino a 16 px) e si sposta in fuori quando la mano va sopra la spalla.
- Target delle mani **in coordinate corpo** quando la mano non tocca un oggetto (`space:"body"` in `handsTo`/`warmHands`); IK verso punti del mondo solo per contatti mano-oggetto e piedi a terra.
- Camminata: braccia a pendolo dalla spalla (raggio costante 300 < portata), piedi d'appoggio fermi nel mondo.
- Forma: `limb()` disegna braccio/gamba come un solo tubo inchiostrato (cerchio pieno al gomito/ginocchio): spessore quasi costante, nessuna cucitura o rigonfiamento alla piega; la mano è agganciata al polso.
- `anatReport` segnala per ogni frame: `reach` (target oltre portata), `fold` (piega oltre 148°), `stretch` (osso >3%), `elbowBack` (gomito dalla parte sbagliata), `elbowJump` (salto del gomito tra frame), `footOff`/`footSlide` (piede d'appoggio non raggiunto o che scivola).
- Mani che tengono oggetti non devono coprirsi: controllare le distanze polso-polso.
- Verifica sempre con fotogrammi ravvicinati (1 ogni 1-2 frame a 24 fps) nei momenti di movimento, poi 5 frame dall'mp4 e `ffprobe` per la durata.

## Limiti noti
- Azioni come `pickUpRaise`, `jumpBackTake`, `inspectLens` hanno ancora costanti interne nate da S2 (offset mani, pose di partenza): per scene molto diverse servono nuovi parametri o nuove azioni.
- Un solo personaggio (Dave) e scala ~0,6-0,8; nessun lip-sync con audio; sfondi solo neve/era glaciale (serve aggiungere set nuovi in `scenes.js`).
- `fetch` del JSON non funziona da `file://`: usare `render.js` (inietta la storia) o un server http.
- Il busto è ancora un pezzo unico che ruota sull'anca (`lean`): niente curva della schiena per segmenti; nelle pose accovacciate tenere `lean` sotto ~18°.
- Le pose recitate sono ancora target IK con limiti (non chiavi FK per articolazione).
