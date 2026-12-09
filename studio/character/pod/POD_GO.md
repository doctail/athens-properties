# POD GO: reel Nico "DO NOT PRESS" (10 s, 1080x1920, 24 fps, 240 fotogrammi)

Pod: RunPod con GPU NVIDIA (A40 48 GB o simile), immagine Ubuntu con driver NVIDIA (es. "RunPod Pytorch"), disco >= 30 GB su `/workspace`.
Repo pubblico, nessun token. Lo script: installa bpy 5.3 (Python 3.13 via uv) in un venv, usa Cycles OPTIX (ripiego CUDA), esce con `ERRORE` se la GPU non e' usata, rende 240 PNG, post, suono a -14 LUFS, mux. Uscite in `/workspace/nico_reel/`.
Qualita' (in testa a `pod_run.sh`): 1080x1920 nativo, samples 768 adattivi (soglia 0.008), denoise OptiX, god-ray volumetrici, sprite di Nico 1600 px (4200 px nei primi piani).
Tempo e costo: NON misurati su GPU. Stima [Guessing]: 10-15 min installazione + 5-20 s per fotogramma = 30-90 min totali, circa 0,3-0,7 EUR su A40. Il valore vero esce in `RESULT.txt`.

## (a) Lancio (incolla tutto nel terminale del pod)
```bash
bash <<'EOF'
COMMIT=c8e18782856a3d734c6895f5131f8a77c0f8380b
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
Prova veloce facoltativa (12 fotogrammi, uno ogni 20, piu' `quick_sheet.jpg`, nessun video): nella riga `nohup` metti `QUICK=1 bash ...`. Il venv resta in `/workspace/nico_reel/venv`, il lancio completo dopo non reinstalla.

## (b) Banner da controllare dopo 3-5 minuti
```bash
grep -E '^\[build\]|ERRORE|Traceback' /workspace/full.log | tail -25; echo "fotogrammi: $(grep -c '^\[frame\]' /workspace/full.log)/240"
```
Deve esserci: `[build] controllo camera: ESITO: OK`, `[build] bpy 5.3.0`, `[build] dispositivo: OPTIX NVIDIA A40 ...`, `[build] prova dispositivo OPTIX: ok`, `[build] gpu in uso: NVIDIA A40, <utilizzo alto> %`. Il primo fotogramma puo' durare qualche minuto (caricamento kernel OptiX), poi deve scendere. Se compare `ERRORE` o `dispositivo: CPU`: fermare e incollare in chat.

## (c) Avanzamento: una riga ogni 60 s, si ferma da solo
```bash
bash <<'EOF'
L=/workspace/full.log; T0=$(date +%s)
while true; do
  if grep -q '=== FINITO' $L; then echo "FINITO"; cat /workspace/nico_reel/RESULT.txt; break; fi
  if grep -q '^ERRORE' $L; then echo "FERMO: $(grep '^ERRORE' $L | tail -1)"; tail -15 $L; break; fi
  if ! pgrep -f pod_run.sh >/dev/null; then echo "FERMO: il processo pod_run.sh non esiste piu'"; tail -15 $L; break; fi
  if [ $(( $(date +%s) - T0 )) -gt 900 ] && ! grep -q '^\[build\]' $L; then echo "FERMO: 15 min senza righe [build]"; tail -15 $L; break; fi
  echo "$(date +%H:%M) fotogrammi $(grep -c '^\[frame\]' $L)/240 | $(grep '^\[frame\]' $L | tail -1) | $(grep '^\[build\]' $L | tail -1)"
  sleep 60
done
EOF
```

## (d) Condizioni per spegnere il pod (tutte vere), poi Terminate
1. Nel log c'e' `=== FINITO` (non `ERRORE`).
2. Durata del video ~10 s: `ffprobe -v error -show_entries format=duration -of csv=p=0 /workspace/nico_reel/nico_reel_1080x1920.mp4` (atteso 10.0).
3. File scaricati sul PC con la stessa dimensione: `ls -l /workspace/nico_reel/nico_reel_1080x1920.mp4 /workspace/nico_reel/nico_reel_preview_540x960.mp4 /workspace/nico_reel/sheet_0.5s.jpg /workspace/nico_reel/RESULT.txt`
   Scarico: Jupyter Lab del pod (tasto destro > Download) oppure `runpodctl send /workspace/nico_reel/nico_reel_1080x1920.mp4` e sul PC `runpodctl receive <codice>`; sul PC in `cmd`: `dir nico_reel_1080x1920.mp4` e confronta i byte.
4. Poi **Terminate** (non solo Stop): il volume non serve piu'.

## (e) Da incollare in chat dopo
```bash
cat /workspace/nico_reel/RESULT.txt; tail -20 /workspace/full.log
```
Piu' `sheet_0.5s.jpg` (foglio di 20 fotogrammi, uno ogni 0,5 s) e il video.
