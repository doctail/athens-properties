# Istruzioni permanenti per ogni sessione

## Ultima citta' chiusa: San Francisco (pubblicata 01/01/2027; prima Chicago)
- Lezioni: `doctail/city3d` `cities/sanfrancisco/delivery/CHIUSA.md` (poi `cities/chicago/delivery/CHIUSA.md` e `cities/toulouse/delivery/CHIUSA.md`).
- **Metadata da consegnare in un file `.md` con un blocco di codice per ogni campo da incollare** (titolo, descrizione con capitoli, tag, commento). Mai `.txt`, mai solo in chat.

## Colori e copertine (ordine del proprietario, 24/12/2026)
- **Prima di render, copertine o montaggio di una citta'** leggere `00 HQ/RULES` e le LESSONS dell'ultima citta' chiusa (Nodum `CH Ledger of Cities`) e `cities/<ultima>/delivery/CHIUSA.md`. Ultima chiusa: Boston (01/01/2027, `cities/boston/delivery/CHIUSA.md` in city3d); leggere anche San Francisco. Bordeaux e' CHIUSA (31/12/2026). "Citta' chiusa" = online su YouTube.
- **Niente colori "da cartone"** (arancio/giallo saturi): colore naturale nello stile PRIMA del render; se il render e' gia' fatto, nel montaggio di Long e Short: `eq=saturation=0.80:contrast=1.03,colorbalance=rm=-0.05:bm=0.05:rh=-0.07:gh=-0.01:bh=0.07`. Mai `saturation` sopra 1.
- **Copertine: UN solo fotogramma a tutto schermo**, mai divise in due meta'. Modello `athens-properties/thumb_sevilla/copertina.jpg`: monumento grande, "anno -> 2026" in alto, bandiera e nome citta' in basso.

## Consegne e Short (ordine del proprietario, 24/12/2026, ripetuto piu' volte)
- **I file per il proprietario devono aprirsi in chat:** prima di `SendUserFile` copiarli in `/home/user/athens-properties/consegne/<citta>/` (cartella principale della sessione) e inviarli da li'. Mai inviare file da `/home/user/city3d` o da altre cartelle: l'app non li apre.
- **Negli Short NIENTE link al Long** (non e' linkabile): niente URL, `{{LONG_URL}}` o "Related video" in titoli, descrizioni, commenti. Si scrive solo che il video completo e' sul canale.

## RENDER: TUTTI i fotogrammi sul pod (ordine del proprietario, 24/12/2026, dopo Valencia)
- **Vietato il render rado** (piano SPARSE/passo 4, ricostruzione con `tools/render_sparse.py fill` o minterpolate): il video glitcha. Il pod renderizza TUTTI i fotogrammi (Long e Short); sul PC del proprietario si fa solo il montaggio con righe `cmd`.
- Vale per ogni GO nuovo, anche se uno script vecchio usa ancora `SPARSE`: toglierlo prima del GO. Stimare il costo su tutti i fotogrammi.

## Canale attivo: Timelapse Cities (ordine del proprietario, 11/12/2026)
- **Timelapse Cities ha sostituito Year Built e Ledger of Cities.** Si lavora nel repo `doctail/city3d`: parti da `HANDOFF_TIMELAPSE_CITIES_2026-12-15.md` (formula camera alta, costi misurati, lezioni, file). Le sezioni qui sotto su Ledger/Dave/Year Built sono storiche.

## Durata e Short (ordine del proprietario, 30/12/2026, dopo Firenze) — prevale su ogni testo precedente
- **Durata del Long: nessuna durata fissa.** La decide il contenuto: circa 10-11 s per cartello (Firenze: 60 cartelli, 660 s) + recap 20 s; il video e' piu' corto o piu' lungo secondo quello che c'e' da dire. Niente cartelli riempitivi per allungare, niente tagli per stare in una cifra. `regia.duration` = `"auto"` (o assente) => `round(n_cartelli*10.7+20)`; un numero solo se il proprietario lo chiede. Fotogrammi (durata x 24), costo pod, soglie dello script GO, musica e capitoli si calcolano sulla durata reale.
- **Short: SEMPRE dentro la scena vera della citta' del Long** (metodo `city3d/tools/monument_short/firenze_scene.py` + `firenze_pod.sh`), MAI su sfondo nero o su plastico (`--context basamento` vietato), MAI con case inventate al posto della citta'. Notte -> costruzione di giorno con impalcature -> tramonto -> notte, in loop, 8 s, 1080x1920, tutti i fotogrammi, **sul pod insieme al Long**; nessun link al Long; poi montaggio audio (`city3d/montaggio/short_audio.py`) e copertine. L'eccezione "Short in locale" e' abolita.

## Crediti vidIQ — dato del proprietario, NON contestarlo
- **150 crediti al mese**, si ricaricano il **27** di ogni mese.
- **+20 crediti ogni giorno** quando il proprietario fa login sulla pagina vidIQ.
- `vidiq_balance` può mostrare il rinnovabile a 0 e solo crediti "add-on": è il bonus giornaliero, è normale.
- I crediti sono **sufficienti**. Non scrivere mai osservazioni sulla scarsità dei crediti, non proporre di comprarne, non ridurre il lavoro per risparmiarli. Basta dichiarare il costo prima di una chiamata a pagamento e registrarla in Nodum `00 HQ/LEDGER`.

## Date, scadenze, ritmo di lavoro — NON rompere le scatole (ordine del proprietario, 17/11/2026, già detto più volte)
- **Mai** scrivere promemoria, avvisi, "tempi stretti", "margine", "entro mercoledì", date di render/uscita/consegna, né chiedere conferme sulle date. Le date le gestisce il proprietario, tutte.
- Mai chiedere "OK sullo script" o altri permessi a catena se il proprietario ha già detto di procedere: quando dice "fai la voce / montalo" è l'OK. Si lavora fino alla fine del compito, senza fermarsi a ogni passo.
- Il proprietario non guarda le immagini: **le controlla l'agente, una per una** (stile, personaggi, emblemi protetti come croci rosse, corrispondenza con la frase `[V nnn]`), poi voce, render e montaggio. Il costo si dichiara in una riga prima di una chiamata a pagamento, e si va avanti.
- Risposte brevi: cosa è stato fatto, cosa non va, cosa serve dal proprietario (solo se serve davvero).

## REGOLA SUPREMA di comunicazione (ordine del 20/11/2026, vale per ogni chat e ogni agente, per sempre)
- Scrivi il MINIMO: solo l'informazione necessaria. Niente liste di cosa stanno facendo gli agenti o la gente, niente elenchi di passi, niente riepiloghi dell'HANDOFF al proprietario. Se non c'è niente da decidere o riportare, una riga.
- **Le durate dei video NON si chiedono e NON si segnalano**: le decide il contenuto (Long Timelapse Cities: vedi "Durata e Short"; altri canali: regole e schede). Mai "il video dura X, ok?".
- Agenti: massimo 15 righe di rapporto, dettagli in file nel repo o in Nodum.
- Il proprietario non risponde a domande che hanno già una regola: decidi tu e vai avanti.

## LISTA OBBLIGATORIA PRIMA DI OGNI GO PER IL POD (errore NYC, 20/11/2026: 2 ore di pod buttate)
Nessun GO senza TUTTO questo, verificato dalla chat sui file (non dagli agenti sulla parola):
1. Ogni decisione del proprietario in Nodum (navi, popolazioni, ecc.) e' ATTIVA nella configurazione che il pod scarica: controlla il valore reale nel file, non il default.
2. Foglio di fotogrammi veri per OGNI epoca, con attenzione a costa, porto, acqua, moli e isole: nessun edificio sull'acqua, navi presenti dove previsto. Misura il numero di edifici sull'acqua per anno (deve essere 0, salvo moli storici).
3. Il proprietario vede i fotogrammi prima del GO (almeno 5-6, epoca antica e moderna) e dice ok.
4. Costo con base misurata, e tempo per fotogramma misurato su un render locale rappresentativo.
5. Il commit nel GO e' su main e il diff-check dei file di render e' aggiornato.

## REGIA e VERSIONE LIGHT (feedback del proprietario su NYC, 26/11/2026: il video e' stato lasciato cosi, ma dal prossimo vale sempre)
Errori di regia visti solo guardando il video: dal secondo 20 al 40 non succedeva niente (nessuna scheda nuova); dal 1980 al 2020 la camera restava fissa su Central Park mentre le schede e gli anni andavano avanti; inquadrature sbagliate in molti punti. Le soste sul pod non erano il problema: nessun controllo misurava il "tempo morto".
1. **Versione LIGHT obbligatoria per ogni citta'**: dopo il render, la chat (o un agente) ricrea una versione leggera (es. 640x360, stesso montaggio con overlay) e la SPEZZA in parti da pochi minuti, cosi' il proprietario la guarda e puo' inviare le parti alla chat, che altrimenti non vede il video e non capisce gli errori. La chat guarda i fotogrammi di ogni parte (uno ogni 2-3 s) prima di dire "ok".
2. **QA di regia PRIMA del GO** (misurato sulla schedule, in locale): (a) nessun intervallo senza nuova scheda, hover o evento maggiore di ~10 s; (b) la camera non resta sullo stesso bersaglio per piu' di ~8 s mentre l'anno avanza di piu' di ~10 anni (se un hover e' lungo, l'anno deve restare fermo, come da regola); (c) ogni scheda che appare deve riferirsi a quello che la camera sta inquadrando; (d) controllare le zone con molte schede e anni veloci (es. 1980-2020 a NYC) e quelle senza eventi (es. 20-40 s a NYC).
3. Il rewind iniziale e i primi 20 s hanno un controllo a parte: la camera deve inquadrare la citta', non il mare.

## Overlay: rifare SOLO i pezzi che cambiano (27/11/2026)
Il marchio/nome canale compare solo nelle schede finali (End e Sources, dopo ~540 s): per un cambio di nome si rifa' solo l'ultimo pezzo dell'overlay (da fotogramma 12800), non tutto. Prima di lanciare un render lungo, dire quali pezzi cambiano e rifare solo quelli (`ov_kit.sh` riprende i pezzi gia' fatti).

## Comunicazione col proprietario (ordine del 19/11/2026: la chat era arrivata a 456K token di messaggi, in gran parte miei)
- **Messaggi brevi e concisi**: massimo 10-15 righe. Prima riga = il problema o l'esito. Niente tabelle, niente elenchi lunghi, niente ripetizione di quello che ha già letto, a meno che il proprietario li chieda. Se non capisce, chiede lui una spiegazione.
- **Il proprietario non vuole numeri tecnici di camera/drone** (tabelle di distanza, inclinazione, velocità, soglie R2): li controlla la chat e gli agenti. Gli si dice solo "ok" o "non va, perché in una riga". I numeri restano nei file e in Nodum.
- **Gli agenti riportano al massimo 15 righe**; i dettagli li scrivono in un file nel repo o in Nodum e la chat li legge solo se serve. Niente output grandi di tool o di agenti nella conversazione (usa estratti, `head`, conteggi).
- Non rispiegare le decisioni già prese; le decisioni piccole le prende la chat e le registra in Nodum, il proprietario le cambia se vuole.
- A ogni consegna di file: invia i file con `SendUserFile`, senza ricopiarne il contenuto nel messaggio.

## Nome canale (conferma del proprietario, 3/12/2026)
- Il canale dei timelapse ora si chiama **Timelapse Cities** (marchio in overlay e consegne). "Ledger of Cities" e "Year Built" sono nomi vecchi.

## Canali attivi (ordine del proprietario, 30/11/2026)
- Si lavora e si analizza SOLO **Ledger of Cities** e **Dave vs History**. Year Built è inattivo (strike): non usarlo, non analizzarlo.
- Diagnosi distribuzione e piano: `report/DIAGNOSI_DISTRIBUZIONE_LEDGER_DAVE_2026-11-30.md` e Nodum `00 HQ/DIAGNOSI distribuzione Ledger e Dave 2026-11-30`. Niente crediti vidIQ per analisi.

## Stato corrente (19/11/2026)
- Nuovo canale: **Ledger of Cities** (`@ledgerofcities`, del proprietario). Pacchetto grafico e metadata in `canale/ledger-of-cities/`; confronto concorrenti in `report/CONFRONTO_CANALI.md`.
- **Pittsburgh: GO dato il 26/11, pod con `cities/pittsburgh/delivery/GO_POD.md` (city3d main); poi montaggio con years.json e musiche del proprietario. Marsiglia e le altre citta': da rifare con colori nuovi, una per volta, un agente alla volta.** Ripresa: Nodum `CH Year Built/HANDOFF 2026-11-26 Pittsburgh GO`.
- Il resto del lavoro, le decisioni e le istruzioni di ripresa sono in Nodum `CH Year Built/HANDOFF 2026-11-19` e `CH Year Built/REBUILD Year Built 2026-11-18`. Parti da lì.

## Memoria
- La conoscenza dei 4 canali sta in **Nodum** (vault "My Vault"): parti da `00 HQ/00 START`, poi `00 HQ/RULES` e la CARD del canale su cui lavori. Non ricopiare quelle note nel repo.
- Year Built vive nel repo `doctail/city3d` (memoria tecnica in `PRODUZIONE_TIMELAPSE.md`).

## Il proprietario
- Rispondi in italiano. Titoli, testo a schermo e descrizioni in inglese americano.
- Ritmo: Dave 2 long a settimana, Year Built 2 a settimana, Focus 1 a settimana, Treasure 1 a settimana.

## Year Built — regole operative (obbligatorie, dopo Lione, 16/11/2026)
Leggi PRIMA di qualsiasi lavoro: Nodum `CH Year Built/LESSONS Lione 2026-11-15` e `doctail/city3d` `kit/AVVIO_NUOVA_CITTA.md` (sezione "POST-MORTEM LYON"). Lione è costata quasi 10 ore di pod (oltre 5 euro, di cui 4 h 37 min di render vero), una chat di un giorno e molti token, perché la chat ha improvvisato invece di seguire il kit. Il proprietario non vuole che si ripeta.
- **La chat orchestra, gli agenti lavorano** (yb-scout haiku; yb-historian, yb-modeler, yb-qa sonnet; più yb-camera e yb-packaging), massimo 2-3 in parallelo, modello esplicito. La chat non scrive codice (salvo correzioni di una riga) e non prova un'idea alla volta.
- **Misura in locale PRIMA del pod** e confronta con le città di riferimento (distanza camera mediana >= 1.200 m equivalenti a 35 mm, inclinazione sotto 45 gradi, nessun volo di 12 s o più sotto 0,4 anni/s, nessun edificio all'anno 0, monumenti visibili durante il loro hover). `kit qa` verde prima di chiedere il pod.
- **Il pod si accende SOLO dopo un GO scritto della chat**, in UNA sessione, con nello stesso messaggio: controllo GPU, `git pull` + banner da verificare, lancio, comando di avanzamento in tempo reale, copertine, condizione per spegnere. Mai verifiche una alla volta sul pod. Città oltre 100K edifici: niente anteprima separata, direttamente `full`.
- **Dire il costo prima** con una base misurata (Lione: ~29 s di pod per secondo di video + 30 min di costruzione scena per processo). Se non è misurato, dirlo.
- **Consegna completa la prima volta:** miniatura, titolo, descrizione, capitoli in tutte le lingue con orari finali (con e senza cold open), tag, commento fissato (EN + lingua locale), Reddit, distribuzione, nota stampa, comando di montaggio su una riga per `cmd` (il proprietario non può scaricare `.bat`), file inviati. Se manca qualcosa, lo dici nella prima riga.
- **Nessuna affermazione non verificata:** usa prima lo strumento (Nodum funziona anche via curl con `kit/atlante/strumenti/nodum_mcp_curl.py`), etichetta [Certain]/[Likely]/[Guessing]. Leggi le analisi del proprietario (`analisi/`, CARD, RULES) prima di produrre.
- **Lavori lunghi tracciati** (background tracciato, processo verificato vivo, log non bufferizzato) e una sola modifica alla volta, mai non verificata sul branch che scarica il pod.
- **Economia di token:** niente file o log grandi stampati, niente immagini riviste, agenti con il lavoro intero e un solo report, risposte brevi: problema e correzione nella prima riga.

## Allineamento obbligatorio (ordine del proprietario, 16/11/2026)
Tutto va unito a tutto, sempre. A ogni consegna e prima di chiudere (e a ogni stop) ogni repo toccato (`doctail/city3d`, `doctail/athens-properties`) ha il branch di lavoro unito a `main` (fast-forward o merge, push su `main`) e Nodum aggiornato con lo stesso stato della chat: `STATUS Year Built`, `BACKLOG Year Built`, la nota della città, `LEDGER` se si spendono crediti, `LESSONS` se si impara qualcosa. Niente resta solo nella chat o solo su un branch. Se il server MCP di Nodum è disconnesso, usa `kit/atlante/strumenti/nodum_mcp_curl.py` (il token è iniettato dal proxy). Prima di dire "fatto", verifica che `main` e Nodum contengano quello che hai detto.

## Regola universale di brevità (ordine del proprietario, 24/11/2026)
- Rispondi con il MINIMO di parole, in chat e in ogni agente (anche quelli dei plugin ECC): massimo 15 righe di rapporto, dettagli in file. Prima riga = esito o problema.
- Plugin ECC e raea sono abilitati da `.claude/settings.json` (hook ECC in profilo minimal, GateGuard spento). Usa solo agenti/skill ECC utili (review, build-fix, sicurezza), mai in automatico dopo ogni modifica.

## GATE LIGHT (17/12/2026, Parigi): nessun "ok" senza gate verde
Per ogni video: `kit/qa_light.py` (repo city3d) sulla LIGHT CON overlay, un foglio ogni 2,5 s, un verdetto per foglio. Prima riga del rapporto = esito del gate e secondi non guardati. Vietato "controllato" su campioni piu' radi o su LIGHT senza overlay.

## Short "monumento che si costruisce" (ordine del proprietario, 25/12/2026)
- Quando il proprietario chiede lo Short "monumento che si costruisce" di un monumento, **segui senza chiedere altro** `tools/monument_short/README.md` del repo `doctail/city3d`, ramo `main` (se il repo non e' nella sessione, aggiungilo).
- Stile approvato: 8 s, verticale, in loop. Dentro la scena del Long: prima `--test` e guarda il foglio; poi il video completo sul pod.
- Nessuna eccezione: anche gli Short si rendono sul pod, tutti i fotogrammi, insieme al Long, dentro la scena vera della citta'.
