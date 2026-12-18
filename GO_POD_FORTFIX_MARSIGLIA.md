# GO pod: Marsiglia Long, correzione base rocciosa Fort Saint-Jean (Timelapse Cities)
Commit di render: `cba32ff` (merge di `yb/marseille-fort-fix` in `main`). Il pod fa `git pull` su main e controlla che `cba32ff` ci sia e che i file di render non siano cambiati dopo.
Solo i fotogrammi in cui la roccia e' in quadro: piano `long/piano_fortfix.json`, 12 intervalli (6.499 fotogrammi del video su 14.880), **2.431 fotogrammi veri** (giorno 2.312 fino al 14.761, notte 240 dal 14.641; 121 fotogrammi della coda sono in entrambe le passate). Gli altri si ricostruiscono sul PC. Stesse opzioni del Long: BPYV=5.3.1, SAMPLES=6, 1080p, schedule 620 s, lens 35, 24 fps.
Tempo [stima, NON misurata sul pod]: 1,2-2,1 h (base NYC 2,78 s/fotogramma pod x 0,74-0,82 = 1,7-2,3 s, x 2.552 render, + fino a 30 min di scene giorno e notte). Se dopo 15 min i primi fotogrammi superano ~2,8 s l'uno, scrivo in chat.
Nessuna modifica a navi, edifici, anni, camera: `traffic`, `hist.json` e `buildings.json` sono identici ai dati del Long (verificato, vedi `REPORT_FORT.md`).

## 1. Incolla nel terminale del pod (si ferma da solo se qualcosa non va)
```
cat > /workspace/go_mrs_fortfix.sh <<'EOF'
cd /workspace
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
CU=$(python3 -c "import ctypes;print(ctypes.CDLL('libcuda.so.1').cuInit(0))"); echo "cuInit = $CU"
[ "$CU" = "0" ] || { echo "STOP: GPU non utilizzabile (cuInit=$CU). Termina il pod e cambia host."; exit 2; }
[ -d city3d ] || git clone -q https://github.com/doctail/city3d
cd city3d && git fetch -q origin && git checkout -q main && git pull -q --ff-only || { echo "STOP: git pull fallito"; exit 3; }
git log -1 --oneline
git merge-base --is-ancestor cba32ff HEAD || { echo "STOP: manca il commit cba32ff (codice vecchio)."; exit 3; }
git diff --quiet cba32ff HEAD -- run.sh build_render.py gputest.py dusk.py pack.sh kit tools hist_marseille.py city_marseille.json data_marseille_src cities/marseille/story.json cities/marseille/traffic.json cities/marseille/ground_tint.png cities/marseille/ground_tint.json cities/marseille/palette.json cities/marseille/orbit/long || { echo "STOP: i file di render sono cambiati dopo il GO. Chiedere in chat."; exit 4; }
for f in cities/marseille/orbit/long/schedule_long.json cities/marseille/orbit/long/schedule_long_night.json cities/marseille/orbit/long/piano_fortfix.json; do [ -s $f ] || { echo "STOP: manca $f"; exit 5; }; done
grep -q "rock base" cities/marseille/story.json || { echo "STOP: nella story manca la base rocciosa"; exit 5; }
rm -rf out/ff_day_r out/ff_night_r out/fortfix_pod.tar 2>/dev/null
nohup env CITY=marseille NOCOVER=1 BPYV=5.3.1 SAMPLES=6 SPARSE=cities/marseille/orbit/long/piano_fortfix.json SCHED_OVR=cities/marseille/orbit/long/schedule_long.json bash run.sh fortfix > /workspace/city3d/fortfix.log 2>&1 &
sleep 10
pgrep -f "run.sh fortfix" >/dev/null && echo "lanciato" || { echo "ERRORE: non partito"; tail -5 /workspace/city3d/fortfix.log; exit 6; }
EOF
bash /workspace/go_mrs_fortfix.sh
```
Subito dopo manda in chat l'output di: `pgrep -fa run.sh; tail -5 /workspace/city3d/fortfix.log`

## 2. Banner (dopo 3-8 min)
```
cd /workspace/city3d && grep -E "VERSIONE|fotogrammi|uso:|MANCANO|STOP|costo|render 1|rror" fortfix.log | cut -c1-200
```
Deve mostrare: `VERSIONE: cba32ff o successivo ... | schedule cities/marseille/orbit/long/schedule_long.json: 620 s, lens 35`; `fotogrammi 14880, notte dal fotogramma 14521, nomi %05d`; `uso: OPTIX`; `[costo] ...`; `[build] render 1 -> 14761 1920x1080 6 campioni`. Una riga diversa o mancante (lens 32, 678 s, 8 campioni, CPU): fermare e mandarla in chat.

## 3. Avanzamento (una riga ogni 60 s, si ferma da sola)
```
cd /workspace/city3d; S=$(date +%s); while :; do pgrep -f "run.sh fortfix" >/dev/null || { echo "FERMO: run.sh non esiste piu'"; tail -3 fortfix.log; break; }; [ $(( $(date +%s)-S )) -gt 1800 ] && ! grep -q '\[build\] render' fortfix.log && { echo "FERMO: dopo 30 min nessuna riga [build] render"; tail -5 fortfix.log; break; }; D=$(ls out/ff_day_r 2>/dev/null|grep -c jpg); N=$(ls out/ff_night_r 2>/dev/null|grep -c jpg); R=$(find out/ff_day_r out/ff_night_r -name '*.jpg' -mmin -5 2>/dev/null|wc -l); echo "$(date +%H:%M) giorno $D/2312 notte $N/240 ultimi5min $R"; tail -1 fortfix.log|cut -c1-110; sleep 60; done
```
(I primi 10-40 min senza fotogrammi sono la costruzione della scena; la notte ricostruisce la scena da capo.)

## 4. Fine e spegnimento
Spegni il pod SOLO quando in `fortfix.log` compare `FINITO` E hai scaricato **`out/fortfix_pod.tar`** (contiene i fotogrammi veri `ff_day_r/`, `ff_night_r/` e i piani). Se compare `GIORNO INCOMPLETO`, `NOTTE INCOMPLETA`, `ERRORE` o `FERMO`: manda la riga in chat e NON spegnere (rilanciare lo stesso blocco riprende da dove era).

## 5. Reinserire i fotogrammi nel video intero (sul PC, non sul pod)
Serve il video del Long gia' reso (`marseille_full.mp4`, 14.880 fotogrammi), il repo `city3d` aggiornato a `main`, `ffmpeg` con minterpolate, Python con `opencv-python-headless` e `numpy`.
```
mkdir fortfix_pod && tar -xf fortfix_pod.tar -C fortfix_pod
python tools/fortfix_merge.py --pod fortfix_pod --video marseille_full.mp4 --out marseille_full_fortfix.mp4 --jobs 4
```
Lo script: (1) ricostruisce con minterpolate i fotogrammi mancanti dentro ogni intervallo (giorno e notte, stesso metodo del Long); (2) rifa' il tramonto con `dusk.py` per la coda (fotogrammi 14.521-14.880); (3) tiene i fotogrammi vecchi fuori dagli intervalli e mette i nuovi dentro; (4) ricodifica x264 crf 18, 24 fps, yuv420p e controlla che i fotogrammi siano 14.880 (stampa `OK`; se stampa `DIVERSI` non usare il file).
Il resto (overlay, audio, `years.json`, capitoli) non cambia: stessa durata e stessi anni. Il video intero passa da una seconda codifica (crf 18); nei tratti fuori dagli intervalli e' lo stesso contenuto.
Controllo: confronta 3-4 fotogrammi con il forte in quadro prima e dopo (zoom 4:12 e 4:28, un'orbita nel 1700, un'orbita moderna); la base deve stare sulla terra, senza torri sull'acqua.
