# POD GO: "What If You Could Feel Your Crush's Feelings For 24 Hours?" (Nico + Juno, 52.5 s, 1080x1920, 24 fps, 1260 fotogrammi)

Pod: RunPod con GPU NVIDIA (A40 48 GB o simile), immagine Ubuntu con driver NVIDIA (es. "RunPod Pytorch"), disco >= 40 GB su `/workspace`.
Repo pubblico, nessun token. Stesso motore del reel "DO NOT PRESS" (A40 misurato: 425 s di produzione per 10 s a q4), ma l'episodio e'
solo DATI: `studio/episodes/whatif-crush/` (script.md, shots.json, voice/). `pod_run.sh` con `EPISODE=whatif-crush` usa
`ep_check.py` (regia), `ep_scene.py` (corridoio + parco), `reel_post.py` (Nico e Juno 2D, sottotitoli), `ep_sound.py` (musica e effetti sintetici,
voce Piper gia' nel repo), -14 LUFS, mux, foglio 1 fotogramma/s.
Sequenza: controllo regia -> installazione -> benchmark (EEVEE q1..q4 su 3 fotogrammi dell'episodio: corridoio largo, primo piano, parco) ->
scelta del livello PIU' ALTO la cui produzione prevista sta nel budget (2,42 s per fotogramma finale = **3049 s**) -> render + post in
parallelo -> suono -> mux -> `RESULT.txt`.
Tempo e costo **[Guessing]**: base 42 s di pod per secondo di video a q4 (A40) -> 52,5 s x 42 = ~2200 s di produzione (~37 min) + benchmark
~4 min + installazione del venv ~4 min = **~45 min, circa 0,30-0,40 EUR su A40**. Il valore vero e' in `RESULT.txt`.

## (a) Lancio (incolla tutto nel terminale del pod)
```bash
bash <<'EOF'
COMMIT=43cafee6118444ea26525915a49c11286c33f7c8
nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv,noheader || { echo "ERRORE: nvidia-smi non risponde"; exit 1; }
python3 -c "import ctypes,sys; r=ctypes.CDLL('libcuda.so.1').cuInit(0); print('cuInit =', r); sys.exit(r)" || { echo "ERRORE: cuInit fallito (driver CUDA)"; exit 1; }
cd /workspace || exit 1
[ -d athens-properties ] || git clone -q --filter=blob:none --no-checkout https://github.com/doctail/athens-properties || { echo "ERRORE: clone"; exit 1; }
cd athens-properties && git fetch -q origin claude/rebus-video-check-7dnvz1 && git checkout -q "$COMMIT" || { echo "ERRORE: commit $COMMIT non trovato"; exit 1; }
git log -1 --oneline
EPISODE=whatif-crush nohup bash studio/character/pod/pod_run.sh /workspace/ep_whatif-crush > /workspace/full.log 2>&1 &
sleep 10
if pgrep -f pod_run.sh >/dev/null; then echo lanciato; pgrep -af pod_run.sh | head -2; tail -5 /workspace/full.log; else echo "ERRORE: non partito"; tail -20 /workspace/full.log; exit 1; fi
EOF
```
Variante prima della produzione (facoltativa, ~6 min): `EPISODE=whatif-crush QUICK=1 nohup bash ...` = 12 fotogrammi + `quick_sheet.jpg`, nessun video.
Rilancio senza benchmark (stesso commit): basta rilanciare uguale, `bench/CHOICE.env` viene riusato.

## (b) Subito dopo il lancio: incolla l'output in chat
```bash
pgrep -af 'pod_run|pod_bench|ep_scene|reel_post' | head -6; grep -E '^\[build\]|ERRORE|Traceback' /workspace/full.log | tail -30
```
Deve esserci: `[build] avvio ... episodio=whatif-crush fotogrammi=1260`, `[build] controllo camera: ESITO: OK`, `[build] bpy 5.3.0`,
`[build] dispositivo: OPTIX ...`, `[build] episodio whatif-crush: 28 inquadrature, 1260 fotogrammi, set hall, park`, la tabella del benchmark
e `[build] bench: SCELTA: PRESET=ee WORLD=qN ...`, poi `[build] piano: 1260 fotogrammi da rendere su 1260`.
Se compare `ERRORE`, `dispositivo: CPU` o `AVVISO: nessuna configurazione sta`: fermare e incollare in chat.

## (c) Avanzamento con ETA misurata (una riga ogni 30 s, si ferma da solo)
```bash
bash <<'EOF'
L=/workspace/full.log; O=/workspace/ep_whatif-crush; T0=$(date +%s)
while true; do
  if grep -q '=== FINITO' $L; then echo "FINITO"; cat $O/RESULT.txt; break; fi
  if grep -q '^ERRORE' $L; then echo "FERMO: $(grep '^ERRORE' $L | tail -1)"; tail -15 $L; break; fi
  if ! pgrep -f pod_run.sh >/dev/null; then echo "FERMO: il processo pod_run.sh non esiste piu'"; tail -15 $L; break; fi
  if [ $(( $(date +%s) - T0 )) -gt 900 ] && ! grep -q '^\[build\]' $L; then echo "FERMO: 15 min senza righe [build]"; tail -15 $L; break; fi
  G=$(nvidia-smi --query-gpu=utilization.gpu,memory.used --format=csv,noheader 2>/dev/null | head -1)
  if [ -f $O/n_render.txt ]; then
    NR=$(cat $O/n_render.txt); ND=$(grep -c '^\[frame\]' $L); PAR=$(sed -n 's/.*PAR=\([0-9]*\)).*/\1/p' $L | tail -1); PAR=${PAR:-1}
    MED=$(grep '^\[frame\]' $L | tail -20 | sed 's/.*secondi=\([0-9.]*\).*/\1/' | sort -n | awk '{a[NR]=$1} END{if(NR) print a[int((NR+1)/2)]; else print 0}')
    NP=$(ls $O/post/p_*.png 2>/dev/null | wc -l)
    ETA=$(awk -v r=$(( NR - ND )) -v m=$MED -v p=$PAR 'BEGIN{printf "%d", r*m/p + 90}')
    echo "$(date +%H:%M:%S) resi $ND/$NR (mediana ${MED} s/fotogramma, PAR=$PAR) | post $NP/1260 | ETA ~${ETA} s | GPU $G | $(grep '^\[build\]' $L | tail -1)"
  else
    echo "$(date +%H:%M:%S) installazione/benchmark | GPU $G | $(grep -E '^\[build\]|^\[bench-frame\]' $L | tail -1)"
  fi
  sleep 30
done
EOF
```

## (d) Condizioni per spegnere il pod (tutte vere), poi Terminate
1. Nel log c'e' `=== FINITO` (non `ERRORE`).
2. Durata 52,5 s: `ffprobe -v error -show_entries format=duration -of csv=p=0 /workspace/ep_whatif-crush/ep_whatif-crush_1080x1920.mp4`.
3. Nessun processo rimasto: `pgrep -af 'pod_run|ep_scene|reel_post|nvidia-smi --query' || echo nessuno`.
4. File scaricati con la stessa dimensione: `ls -l /workspace/ep_whatif-crush/ep_whatif-crush_1080x1920.mp4 /workspace/ep_whatif-crush/ep_whatif-crush_preview_540x960.mp4 /workspace/ep_whatif-crush/sheet_1s.jpg /workspace/ep_whatif-crush/bench/bench_sheet.jpg /workspace/ep_whatif-crush/RESULT.txt`
   Scarico: Jupyter Lab del pod (tasto destro > Download) oppure `runpodctl send <file>` e sul PC `runpodctl receive <codice>`; in `cmd`: `dir ep_whatif-crush_1080x1920.mp4`.
5. Poi **Terminate** (non solo Stop).

## (e) Da incollare in chat alla fine
```bash
cat /workspace/ep_whatif-crush/RESULT.txt; cat /workspace/ep_whatif-crush/camera_check.txt | tail -4; grep -E '^\[build\] (bench|piano|render|post|audio)' /workspace/full.log | tail -15
```
Piu' `sheet_1s.jpg` (53 fotogrammi, uno al secondo), `bench/bench_sheet.jpg` e il video.
