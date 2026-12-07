# Test OpenMontage (2026-12-07) — costo reale 0

Esito: le 3 prove sono state fatte e producono mp4 veri, a costo 0. OpenMontage però NON lavora da solo: è un insieme di istruzioni (YAML/MD) e di tool Python che un agente deve guidare. Qui l'agente sono stato io, e ho dovuto aggirare a mano 5 blocchi di rete o di compatibilità.
Repo di terzi: `/home/user/openmontageinc/openmontage` (commit ba0f204, AGPLv3: nessun codice copiato qui; gli script in `scripts/` sono nostri e importano i suoi tool solo quando girano).

## File
- `documentary/sf1906_60seconds_16x9.mp4` (42,5 s, 1920x1080, -14,4 LUFS) + `sf1906_en.srt`: partenza da una sola frase, footage 1906 vero della Library of Congress, voce Piper offline, musica ed effetti sintetizzati in numpy, sottotitoli parola per parola.
- `clips/clip1_smithson.mp4`, `clip2_bush.mp4`, `clip3_science_business.mp4` (9:16 1080x1920, 59/50/61 s, circa -15 LUFS): Clip Factory su una conferenza LOC di 14 min.
- `artifacts/`: brief e punteggi delle clip (`clip_factory_script.json`), script del documentario con fatti etichettati (`doc_script.json`), `doc_edit_decisions.json`, log dei tool, esito della ricerca footage di OpenMontage.
- `qa/`: fogli di fotogrammi ogni 1 s (clip) e ogni 0,5 s (gancio delle clip e documentario intero), tutti guardati.
- `scripts/`: `stt_sherpa.py` (trascrizione locale), `clip_factory.py`, `doc_search.py`, `doc_tts.py`, `doc_audio.py`, `doc_compose.py`, `doc_captions.py`.

## Comandi esatti (ambiente nello scratchpad, mai nei repo del proprietario)
```
S=/tmp/claude-0/s/384565725617/scratchpad/om
python3 -m venv $S/venv && . $S/venv/bin/activate
pip install -r /home/user/openmontageinc/openmontage/requirements.txt piper-tts faster-whisper sherpa-onnx opencv-python-headless scipy
# modelli (GitHub releases, gli unici raggiungibili): ASR Parakeet TDT 0.6b int8 + voce Piper en_US-ryan-high
curl -L -o p.tar.bz2 https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8.tar.bz2
curl -L -o v.tar.bz2 https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/vits-piper-en_US-ryan-high.tar.bz2
cd /home/user/openmontageinc/openmontage/remotion-composer && npm install   # + remotion.config.ts con il chrome-headless-shell di /opt/pw-browsers
# Clip Factory
ffmpeg -ss 0 -t 840 -i "https://tile.loc.gov/storage-services/service/gdc/gdcwebcasts/17/09/21/kl/u1/60/0/170921klu1600/170921klu1600_1280x720_2000.mp4" -c copy $S/src/lecture14.mp4
python -I scripts/stt_sherpa.py $S/src/lecture14.mp4 $S/src/lecture14_transcript.json
env -u GEMINI_API_KEY python scripts/clip_factory.py
# Documentario (footage LOC 00694408/25/26/29/33 scaricato con curl da tile.loc.gov)
env -u GEMINI_API_KEY python scripts/doc_search.py      # ricerca footage di OpenMontage: 0 clip
env -u GEMINI_API_KEY python scripts/doc_tts.py && python scripts/doc_audio.py
env -u GEMINI_API_KEY python scripts/doc_compose.py && env -u GEMINI_API_KEY python scripts/doc_captions.py
```
`env -u GEMINI_API_KEY` è obbligatorio: con quella chiave nell'ambiente OpenMontage segna come "disponibili" gemini_tts, google_imagen, google_music e gemini_omni_video, che sono a pagamento.

## Tempi misurati (`date`, CPU a 4 core, nessuna GPU)
- Setup: venv + dipendenze 15 s; modelli (656 MB) 6 s; `npm install` Remotion 8 s.
- Clip Factory: sorgente 14 min 34 s; trascrizione di 840 s di audio in 57 s; 3 clip in 8 min 38 s (~3 min a clip: ritaglio, volti, reframe, sottotitoli Remotion); loudnorm 20 s. Prima passata 9 min 40 s.
- Documentario: ricerca OpenMontage 2 min 47 s (0 risultati); footage LOC 1 min 13 s; voce 22 s; audio 16 s; montaggio `video_compose` 59 s; sottotitoli e schede Remotion 113-136 s a passata (3 passate). Da 08:09:40 a 08:27:13 = 17,5 min, comprese le mie scelte e la QA.
- Sessione intera: 07:39:31 → circa 08:35 UTC.

## Host bloccati (non aggirati)
huggingface.co (pesi Whisper/WhisperX e voci Piper ufficiali), alphacephei.com (Vosk), openaipublic.azureedge.net (Whisper), remotion.media (browser di Remotion, DNS), dn790000.ca.archive.org (nodi dati di archive.org: i metadati si leggono, i file no), images-assets.nasa.gov, cdn.jsdelivr.net, pixabay.com (403). upload.wikimedia.org e l'API di Commons rispondono 429 (limite di richieste). www.loc.gov funziona ma è lento: l'adattatore LOC di OpenMontage va in timeout a 30 s.

## Problemi trovati in OpenMontage (prove nei log)
- `direct_clip_search` su loc/archive_org/wikimedia/nasa/openverse restituisce success=true con 0 clip: è un fallimento silenzioso (`artifacts/om_source_search_summary.json`). Il footage l'ho preso io da LOC.
- `transcriber` richiede faster-whisper con pesi da HuggingFace (bloccato): l'ho sostituito con sherpa-onnx Parakeet, scrivendo lo stesso formato JSON (parole con tempi). Qualità alta: unico errore "Van Ever" → "Vannevar", corretto con `corrections`.
- `face_tracker` usa `mediapipe.solutions`, che manca in mediapipe 1.3.0 → crash. Disinstallando mediapipe passa al fallback OpenCV Haar, che funziona.
- Le checkpoint di default chiedono l'approvazione umana a ogni stadio (`human_approval_default: true`): per l'autonomia vanno saltate o messe a `auto_noncreative`.

## QA (fotogrammi guardati)
Clip: gancio con scheda nei primi 2,8 s, sottotitoli parola per parola leggibili e sopra la zona dell'interfaccia, fine pulita sulla frase ("good for business."). Difetti: la scheda del gancio copre la fronte del relatore; in clip1 tra 24 e 25 s il relatore è tagliato al bordo (il reframe insegue il volto in ritardo); i titoli delle slide sono tagliati in 9:16; schede in stile "corporate" blu.
Documentario: nessun nero, nessun silenzio oltre 1 s, -14,4 LUFS. Difetti: le schede di Remotion sono generiche (blocchi scuri), nessuno scuotimento sul terremoto (il montaggio FFmpeg non lo fa), la scena "incendi" mostra un muro senza fumo, la chiusura "1915" usa un'immagine del 1906.

## Risposte
1. Video autonomo da una frase, senza spese: SÌ come catena agente + OpenMontage (prova: `documentary/`), NO come OpenMontage da solo. Ogni scelta creativa (fatti, shot list, tempi) e i 5 aggiramenti li ha fatti l'agente. Per l'autonomia completa servono: pesi STT/TTS da GitHub (già trovati), il footage da LOC, le checkpoint automatiche e il blocco delle chiavi a pagamento.
2. Clipper: SÌ, con dei limiti (prova: `clips/`). Trascrizione, punteggio (hook/coherence/value/energy/platform_fit + test "si capisce da sola"), reframe 9:16 con tracking dei volti, sottotitoli parola per parola, normalizzazione: tutto locale. La scelta delle clip la fa l'agente leggendo la trascrizione, non un modello.
3. Il nostro video: lo migliora IN PARTE. Ci porta il metodo, non la resa visiva (vedi sotto).

## Confronto con ep05 test-auto / test-vox
OpenMontage porta in più:
- manifest di pipeline con stadi e artefatti validati da JSON schema (brief → script → scene_plan → edit_decisions);
- un menu di provider con stima dei costi e budget (estimate → reserve → reconcile, modalità `cap`);
- sottotitoli parola per parola già pronti (test-auto/test-vox non ne hanno);
- la rubrica di Clip Factory per tagliare Shorts dai nostri video lunghi;
- adattatori per archivi pubblici (LOC, NARA, NASA, Commons);
- QA del file (probe, livelli audio, rischio slideshow).

Non porta:
- animazione del personaggio: il nostro rig con planner dei passi è molto superiore;
- lip sync gratuito;
- un controllo per fotogramma forte come il nostro `check_animation` (neri, fermi, silenzi, colpi);
- uno stile coerente: le schede sono generiche e "corporate";
- tre pezzi che qui non funzionano senza correzioni: trascrizione, ricerca footage e tracking dei volti.

Da prendere, come idee: (a) la rubrica di Clip Factory per gli Shorts; (b) il budget `cap` a 0 USD, con rifiuto automatico dei provider a pagamento anche quando la chiave c'è; (c) sottotitoli parola per parola guidati dai tempi di una trascrizione locale; (d) un `edit_decisions.json` come unica fonte del montaggio; (e) LOC come fonte di footage che passa dal proxy; (f) i modelli sherpa-onnx da GitHub releases come STT/TTS offline: questa è una scoperta di questo test, non di OpenMontage.
