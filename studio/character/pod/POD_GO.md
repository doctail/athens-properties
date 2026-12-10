# POD GO: reel Nico "DO NOT PRESS" (10 s, 1080x1920, 24 fps, 240 fotogrammi), architettura a budget

Pod: RunPod con GPU NVIDIA (A40 48 GB o simile), immagine Ubuntu con driver NVIDIA (es. "RunPod Pytorch"), disco >= 30 GB su `/workspace`.
Repo pubblico, nessun token. Causa dei 74 s/fotogramma del primo tentativo: `DIAGNOSI_74S.md`.
Sequenza automatica di `pod_run.sh`: controllo camera -> installazione (bpy 5.3 + OpenEXR, gia' pronta se il venv esiste) ->
**benchmark** `pod_bench.sh` (~3-4 min: 6 fotogrammi x Cycles 64+volume / Cycles 64 / Cycles 32 / EEVEE, uso GPU letto ogni secondo,
qualita' della ricostruzione sparsa misurata in PSNR/SSIM) -> **scelta** automatica di PRESET, SPARSE e PAR entro 600 s totali
(tolleranza 900 s) -> render del mondo (EXR) con il post in parallelo sui core della CPU (Nico, god-ray, intermedi ricostruiti, scritte) -> suono -14 LUFS -> mux -> `RESULT.txt`.
Tempo e costo [Guessing, finche' il benchmark non misura]: 10-15 min in tutto, circa 0,10-0,15 EUR su A40. Il valore vero e' in `RESULT.txt` (riga "tempo totale ... budget 600 s: OK/SFORATO").

## (a) Lancio (incolla tutto nel terminale del pod)
```bash
bash <<'EOF'
COMMIT=3617330798364cd8c121a4665bc747a71c4ef9bd
nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv,noheader || { echo "ERRORE: nvidia-smi non risponde"; exit 1; }
python3 -c "import ctypes,sys; r=ctypes.CDLL('libcuda.so.1').cuInit(0); print('cuInit =', r); sys.exit(r)" || { echo "ERRORE: cuInit fallito (driver CUDA)"; exit 1; }
cd /workspace || exit 1
[ -d athens-properties ] || git clone -q --filter=blob:none --no-checkout https://github.com/doctail/athens-properties || { echo "ERRORE: clone"; exit 1; }
cd athens-properties && git fetch -q origin claude/rebus-video-check-7dnvz1 && git checkout -q "$COMMIT" || { echo "ERRORE: commit $COMMIT non trovato"; exit 1; }
git log -1 --oneline
nohup bash studio/character/pod/pod_run.sh /workspace/nico_reel > /workspace/full.log 2>&1 &
sleep 8
if pgrep -f pod_run.sh >/dev/null; then echo lanciato; pgrep -af pod_run.sh | head -2; tail -5 /workspace/full.log; else echo "ERRORE: non partito"; tail -20 /workspace/full.log; exit 1; fi
EOF
```
Varianti nella riga `nohup` (facoltative): `QUICK=1 bash ...` = 12 fotogrammi + `quick_sheet.jpg`, nessun video (fa comunque il benchmark);
`PRESET=cy32 SPARSE=2 bash ...` = salta il benchmark e usa quella configurazione. Il venv resta in `/workspace/nico_reel/venv`.

## (b) Banner: subito dopo il lancio, poi a benchmark finito (circa 4-5 min)
```bash
pgrep -af 'pod_run|pod_bench|reel_scene|reel_post' | head -6; grep -E '^\[build\]|ERRORE|Traceback' /workspace/full.log | tail -30
```
Deve esserci: `[build] controllo camera: ESITO: OK`, `[build] bpy 5.3.0`, `[build] dispositivo: OPTIX NVIDIA A40 ...`, `[build] prova dispositivo OPTIX: ok`,
`[build] EEVEE renderer: NVIDIA ...` (oppure `EEVEE non disponibile`: va bene, resta Cycles), la tabella `[build] bench: preset | s/fotogramma ...`
con la colonna "GPU media %" alta per Cycles, e la riga `[build] bench: SCELTA: PRESET=... SPARSE=... PAR=...: ... totale previsto N s`.
Poi `[build] piano: N fotogrammi da rendere su 240`. Se compare `ERRORE`, `dispositivo: CPU` o `AVVISO: nessun preset sta`: fermare e incollare in chat.
Foglio di confronto dei preset (3 fotogrammi ciascuno): `/workspace/nico_reel/bench/bench_sheet.jpg`.

## (c) Avanzamento con ETA reale (una riga ogni 30 s, si ferma da solo)
```bash
bash <<'EOF'
L=/workspace/full.log; O=/workspace/nico_reel; T0=$(date +%s)
while true; do
  if grep -q '=== FINITO' $L; then echo "FINITO"; cat $O/RESULT.txt; break; fi
  if grep -q '^ERRORE' $L; then echo "FERMO: $(grep '^ERRORE' $L | tail -1)"; tail -15 $L; break; fi
  if ! pgrep -f pod_run.sh >/dev/null; then echo "FERMO: il processo pod_run.sh non esiste piu'"; tail -15 $L; break; fi
  if [ $(( $(date +%s) - T0 )) -gt 900 ] && ! grep -q '^\[build\]' $L; then echo "FERMO: 15 min senza righe [build]"; tail -15 $L; break; fi
  G=$(nvidia-smi --query-gpu=utilization.gpu,memory.used --format=csv,noheader 2>/dev/null | head -1)
  if [ -f $O/n_render.txt ]; then
    NR=$(cat $O/n_render.txt); ND=$(grep -c '^\[frame\]' $L); PAR=$(sed -n 's/.*PAR=\([0-9]*\)).*/\1/p' $L | tail -1); PAR=${PAR:-1}
    MED=$(grep '^\[frame\]' $L | tail -10 | sed 's/.*secondi=\([0-9.]*\).*/\1/' | sort -n | awk '{a[NR]=$1} END{if(NR) print a[int((NR+1)/2)]; else print 0}')
    NP=$(ls $O/post/p_*.png 2>/dev/null | wc -l)
    ETA=$(awk -v r=$(( NR - ND )) -v m=$MED -v p=$PAR 'BEGIN{printf "%d", r*m/p + 40}')
    echo "$(date +%H:%M:%S) resi $ND/$NR (mediana ${MED} s/fotogramma, PAR=$PAR) | post $NP/240 | ETA ~${ETA} s | GPU $G | $(grep '^\[build\]' $L | tail -1)"
  else
    echo "$(date +%H:%M:%S) installazione/benchmark | GPU $G | $(grep -E '^\[build\]|^\[bench-frame\]' $L | tail -1)"
  fi
  sleep 30
done
EOF
```

## (d) Condizioni per spegnere il pod (tutte vere), poi Terminate
1. Nel log c'e' `=== FINITO` (non `ERRORE`).
2. Durata del video ~10 s: `ffprobe -v error -show_entries format=duration -of csv=p=0 /workspace/nico_reel/nico_reel_1080x1920.mp4` (atteso 10.0).
3. Nessun processo rimasto: `pgrep -af 'pod_run|reel_scene|reel_post|nvidia-smi --query' || echo nessuno`.
4. File scaricati sul PC con la stessa dimensione: `ls -l /workspace/nico_reel/nico_reel_1080x1920.mp4 /workspace/nico_reel/nico_reel_preview_540x960.mp4 /workspace/nico_reel/sheet_0.5s.jpg /workspace/nico_reel/bench/bench_sheet.jpg /workspace/nico_reel/RESULT.txt`
   Scarico: Jupyter Lab del pod (tasto destro > Download) oppure `runpodctl send <file>` e sul PC `runpodctl receive <codice>`; sul PC in `cmd`: `dir nico_reel_1080x1920.mp4` e confronta i byte.
5. Poi **Terminate** (non solo Stop): il volume non serve piu'.

## (e) Comando finale da incollare in chat
```bash
cat /workspace/nico_reel/RESULT.txt; grep -E '^\[build\] (bench|piano|render|post)' /workspace/full.log | tail -15
```
Piu' `sheet_0.5s.jpg` (20 fotogrammi, uno ogni 0,5 s), `bench/bench_sheet.jpg` e il video.
