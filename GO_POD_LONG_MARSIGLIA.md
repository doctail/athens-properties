# GO pod: Marsiglia Long camera alta (Timelapse Cities)
Commit di render: `c46fd6a` (merge di `yb/marseille-orbit` in `main`). Il pod fa `git pull` su main e controlla che c46fd6a ci sia e che i file di render non siano cambiati dopo.
Render rado, passo 6, 6 campioni, 1080p: 4.910 fotogrammi veri di giorno (su 14.761) + 240 di notte (14.641-14.880) = 5.150 render; gli altri si ricostruiscono sul pod (minterpolate). Schedule 620 s, lens 35, 24 fps, 14.880 fotogrammi, notte dal fotogramma 14.521, 15 zoom su monumento (3 s dentro, 3 s fuori) sempre completi, primi 20 s sempre completi.
Navi (`traffic.json`), look, `ground_tint` e nome canale Timelapse Cities: verificati ATTIVI nei file di questo commit (dettagli in `REPORT_GO.md`).
Tempo [stima, NON misurata sul pod]: 2,4-3,8 h (base NYC 2,8 s/fotogramma pod e rapporti misurati in locale, vedi `REPORT_GO.md`). Se dopo 15 min i primi fotogrammi superano ~2,8 s l'uno, scrivo in chat.

## 1. Incolla nel terminale del pod (si ferma da solo se qualcosa non va)
```
cat > /workspace/go_mrs_long.sh <<'EOF'
cd /workspace
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
CU=$(python3 -c "import ctypes;print(ctypes.CDLL('libcuda.so.1').cuInit(0))"); echo "cuInit = $CU"
[ "$CU" = "0" ] || { echo "STOP: GPU non utilizzabile (cuInit=$CU). Termina il pod e cambia host."; exit 2; }
[ -d city3d ] || git clone -q https://github.com/doctail/city3d
cd city3d && git fetch -q origin && git checkout -q main && git pull -q --ff-only || { echo "STOP: git pull fallito"; exit 3; }
git log -1 --oneline
git merge-base --is-ancestor c46fd6a HEAD || { echo "STOP: manca il commit c46fd6a (codice vecchio)."; exit 3; }
git diff --quiet c46fd6a HEAD -- run.sh build_render.py gputest.py dusk.py pack.sh kit tools hist_marseille.py city_marseille.json data_marseille_src cities/marseille/story.json cities/marseille/traffic.json cities/marseille/ground_tint.png cities/marseille/ground_tint.json cities/marseille/palette.json cities/marseille/orbit/long || { echo "STOP: i file di render sono cambiati dopo il GO. Chiedere in chat."; exit 4; }
for f in cities/marseille/orbit/long/schedule_long.json cities/marseille/orbit/long/schedule_long_night.json cities/marseille/orbit/long/piano_step6.json; do [ -s $f ] || { echo "STOP: manca $f"; exit 5; }; done
rm -rf out/full out/full_r out/night out/night_r out/mix 2>/dev/null
nohup env CITY=marseille NOCOVER=1 BPYV=5.3.1 SAMPLES=6 SPARSE=cities/marseille/orbit/long/piano_step6.json SCHED_OVR=cities/marseille/orbit/long/schedule_long.json bash run.sh full > /workspace/city3d/full.log 2>&1 &
sleep 10
pgrep -f "run.sh full" >/dev/null && echo "lanciato" || { echo "ERRORE: non partito"; tail -5 /workspace/city3d/full.log; exit 6; }
EOF
bash /workspace/go_mrs_long.sh
```
Subito dopo manda in chat l'output di: `pgrep -fa run.sh; tail -5 /workspace/city3d/full.log`

## 2. Banner (dopo 3-8 min)
```
cd /workspace/city3d && grep -E "VERSIONE|fotogrammi|uso:|MANCANO|STOP|costo|render 1|rror" full.log | cut -c1-200
```
Deve mostrare: `VERSIONE: c46fd6a o successivo ... | schedule cities/marseille/orbit/long/schedule_long.json: 620 s, lens 35`; `fotogrammi 14880, notte dal fotogramma 14521, nomi %05d`; `uso: OPTIX`; `[costo] ... max in un fotogramma ...`; `[build] render 1 -> 14761 1920x1080 6 campioni`. Una riga diversa o mancante (lens 32, 678 s, 16272, 8 campioni, CPU): fermare e mandarla in chat.

## 3. Avanzamento (una riga ogni 60 s, si ferma da sola)
```
cd /workspace/city3d; S=$(date +%s); while :; do pgrep -f "run.sh full" >/dev/null || { echo "FERMO: run.sh non esiste piu'"; tail -3 full.log; break; }; [ $(( $(date +%s)-S )) -gt 1800 ] && ! grep -q '\[build\] render' full.log && { echo "FERMO: dopo 30 min nessuna riga [build] render"; tail -5 full.log; break; }; D=$(ls out/full_r 2>/dev/null|grep -c jpg); N=$(ls out/night_r 2>/dev/null|grep -c jpg); R=$(find out/full_r out/night_r -name '*.jpg' -mmin -5 2>/dev/null|wc -l); echo "$(date +%H:%M) giorno $D/4910 notte $N/240 ultimi5min $R"; tail -1 full.log|cut -c1-110; sleep 60; done
```
(I primi 10-40 min senza fotogrammi sono la costruzione della scena: normale; la notte ricostruisce la scena da capo.)

## 4. Fine e spegnimento
Spegni il pod SOLO quando in `full.log` compare `FINITO` E hai scaricato `out/marseille_full.mp4` e `out/years.json`. Se compare `GIORNO INCOMPLETO` o `ERRORE` o `FERMO`: manda la riga in chat e NON spegnere (rilanciare lo stesso blocco riprende da dove era).

## 5. Dopo il render (in locale, non sul pod)
1. Confronta `years.json` del pod con `montaggio/years_marseille.json` (stessi 14.880 fotogrammi, stessi anni) e ricalcola i capitoli di `CONSEGNA_YOUTUBE.md` se differiscono.
2. `python3 montaggio/kit_city.py marseille --schedule cities/marseille/orbit/long/schedule_long.json` (i file years/eventi/labels/labs sono gia' nel commit), poi `bash montaggio/ov_kit.sh marseille long` (overlay, ~1 h CPU, riprende dai pezzi fatti).
3. Audio: `python3 montaggio/sfx_kit.py marseille --A <musica A> --B <musica B> --schedule cities/marseille/orbit/long/schedule_long.json`.
4. Montaggio finale: due righe ffmpeg come in `cities/nyc/delivery/MONTAGGIO.md` (nomi `marseille_full.mp4`, `marseille_overlay_1/2.webm`, `marseille_audio.m4a`).
5. Copertine: estratte dal video (600 BC > NOW); versione LIGHT in parti e fogli di controllo prima dell'ok (CLAUDE.md, regia).
