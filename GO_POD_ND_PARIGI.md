# GO pod: rifare SOLO Notre-Dame (Short Parigi) — texture vere + primo fotogramma corretto

**Onesto:** tempo sul pod per Parigi non misurato. Visti da me solo 2 fotogrammi nuovi (620 e 780); costruzione gotica (150, 400) e periodo del fuoco NON visti col colore nuovo.
Render: 1 Short 1080x1920, 5 campioni, rado passo 2 = **578 fotogrammi veri**. Commit `19376ba` su main.
Stima [NON misurata]: 578 x 2-3 s = 20-30 min + scena ND ~10-25 min + setup 15 min = **circa 1 h di pod, ~0,4-0,6 USD**.

## 1. Incolla nel terminale del pod
~~~
cat > /workspace/go_nd.sh <<'EOF'
cd /workspace
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
CU=$(python3 -c "import ctypes;print(ctypes.CDLL('libcuda.so.1').cuInit(0))"); echo "cuInit = $CU"
[ "$CU" = "0" ] || { echo "STOP: GPU non utilizzabile (cuInit=$CU). Termina il pod e cambia host."; exit 2; }
[ -d city3d ] || git clone -q https://github.com/doctail/city3d
cd city3d && git fetch -q origin && git checkout -q main && git pull -q --ff-only || { echo "STOP: git pull fallito"; exit 3; }
git log -1 --oneline
git merge-base --is-ancestor 19376ba HEAD || { echo "STOP: manca il commit 19376ba (codice vecchio)."; exit 3; }
git diff --quiet 19376ba HEAD -- build_render.py gputest.py kit tools hist_parigi.py city_parigi.json data_parigi_src cities/parigi/story.json cities/parigi/models cities/parigi/orbit/shorts || { echo "STOP: i file di render sono cambiati dopo il GO. Chiedere in chat."; exit 4; }
nohup env SHORTS=nd BPYV=5.3.1 SAMPLES=5 bash cities/parigi/orbit/shorts/go_shorts_parigi.sh > /workspace/city3d/shorts.log 2>&1 &
sleep 10
pgrep -f go_shorts_parigi >/dev/null && echo "lanciato" || { echo "ERRORE: non partito"; tail -5 /workspace/city3d/shorts.log; exit 6; }
EOF
bash /workspace/go_nd.sh
~~~

## 2. Banner (dopo 3-8 min)
~~~
cd /workspace/city3d && grep -E "bpy|device=|SHORT|STOP|ERRORE|INCOMPLETO|render 1|rror" shorts.log | cut -c1-200
~~~
Deve mostrare `bpy 5.3.1`, `device=OPTIX`, `SHORT nd: render rado`, `[build] render 1 -> 960 1080x1920 5 campioni`.

## 3. Avanzamento (una riga al minuto, si ferma da sola)
~~~
cd /workspace/city3d; while :; do pgrep -f go_shorts_parigi >/dev/null || { echo "FERMO o FINITO"; tail -3 shorts.log | cut -c1-160; break; }; echo "$(date +%H:%M) nd $(ls out/short_nd_r 2>/dev/null|grep -c jpg)/578 | $(tail -1 shorts.log|cut -c1-70)"; sleep 60; done
~~~

## 4. Fine e spegnimento
Spegni il pod SOLO quando in `shorts.log` ci sono `SHORT_FATTO nd 960/960` e `FINITO`, E hai scaricato `city3d/out/parigi_shorts_nd.tar`. Con `INCOMPLETO`/`ERRORE`/`STOP`: manda la riga in chat e NON spegnere (rilanciare lo stesso blocco riprende).

## 5. Dopo il pod (sul PC, cmd)
~~~
mkdir C:\Users\farig\Downloads\parigi_nd & tar -xf C:\Users\farig\Downloads\parigi_shorts_nd.tar -C C:\Users\farig\Downloads\parigi_nd
~~~
Overlay + musica (repo `city3d` aggiornato come nel file OVERLAY_SHORTS_PARIGI.md):
~~~
cd /d C:\Users\farig\Downloads\city3d && python -X utf8 cities\parigi\orbit\shorts\overlay_short.py nd C:\Users\farig\Downloads\parigi_nd\parigi_short_nd.mp4 C:\Users\farig\Downloads\parigi_nd\parigi_nd_FINAL.mp4 "C:\Users\farig\Downloads\Monument - TrackTribe.mp3"
~~~
