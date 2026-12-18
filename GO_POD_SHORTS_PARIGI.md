# GO pod SHORTS Parigi (Eiffel, Notre-Dame, Montparnasse) — NON DATO, nessun pod acceso

**Prima riga onesta:** tempo sul pod NON misurato per Parigi (base: NYC Short 2,1 s/fotogramma, Long Parigi 2,82 s). Acqua "edifici = 0" non misurata (ogni Short mostra un solo anno, vicino al monumento). ND: fotogrammi finali 400/520/740/900 non visti.

Render: 3 Short 1080x1920, 24 fps, 5 campioni, rado passo 2 (ND pieno a 0-2 s e 21-25 s) = 529 + 578 + 457 = **1.564 fotogrammi veri**. Commit `efd59e0` su main.
Stima [NON misurata]: 1.564 x 2-3 s = 0,9-1,3 h + scene (~10 min Eiffel/Montparnasse, ~25 min ND) + setup 15 min = **~1,6-2 h di pod, circa 0,7-1,0 USD**. Se dopo 15 min i fotogrammi superano 3,5 s l'uno, scrivo in chat.

## 1. Incolla nel terminale del pod (solo dopo il tuo via)
~~~
cat > /workspace/go_parigi_shorts.sh <<'EOF'
cd /workspace
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
CU=$(python3 -c "import ctypes;print(ctypes.CDLL('libcuda.so.1').cuInit(0))"); echo "cuInit = $CU"
[ "$CU" = "0" ] || { echo "STOP: GPU non utilizzabile (cuInit=$CU). Termina il pod e cambia host."; exit 2; }
[ -d city3d ] || git clone -q https://github.com/doctail/city3d
cd city3d && git fetch -q origin && git checkout -q main && git pull -q --ff-only || { echo "STOP: git pull fallito"; exit 3; }
git log -1 --oneline
git merge-base --is-ancestor efd59e0 HEAD || { echo "STOP: manca il commit efd59e0 (codice vecchio)."; exit 3; }
git diff --quiet efd59e0 HEAD -- build_render.py gputest.py kit tools hist_parigi.py city_parigi.json data_parigi_src cities/parigi/story.json cities/parigi/models cities/parigi/orbit/shorts || { echo "STOP: i file di render sono cambiati dopo il GO. Chiedere in chat."; exit 4; }
nohup env BPYV=5.3.1 SAMPLES=5 bash cities/parigi/orbit/shorts/go_shorts_parigi.sh > /workspace/city3d/shorts.log 2>&1 &
sleep 10
pgrep -f go_shorts_parigi >/dev/null && echo "lanciato" || { echo "ERRORE: non partito"; tail -5 /workspace/city3d/shorts.log; exit 6; }
EOF
bash /workspace/go_parigi_shorts.sh
~~~

## 2. Banner (dopo 3-8 min)
~~~
cd /workspace/city3d && grep -E "bpy|device=|SHORT|STOP|ERRORE|INCOMPLETO|render 1|rror" shorts.log | cut -c1-200
~~~
Deve mostrare `bpy 5.3.1`, `device=OPTIX`, `SHORT eiffel: render rado`, `[build] render 1 -> 960 1080x1920 5 campioni`. Altro: manda la riga in chat.

## 3. Avanzamento (una riga al minuto, si ferma da sola)
~~~
cd /workspace/city3d; while :; do pgrep -f go_shorts_parigi >/dev/null || { echo "FERMO o FINITO"; tail -3 shorts.log | cut -c1-160; break; }; echo "$(date +%H:%M) eiffel $(ls out/short_eiffel_r 2>/dev/null|grep -c jpg)/529 nd $(ls out/short_nd_r 2>/dev/null|grep -c jpg)/578 mp $(ls out/short_montparnasse_r 2>/dev/null|grep -c jpg)/457 | $(tail -1 shorts.log|cut -c1-70)"; sleep 60; done
~~~

## 4. Spegnimento
Spegni il pod SOLO quando in `shorts.log` ci sono 3 righe `SHORT_FATTO` e `FINITO` E hai scaricato `out/parigi_shorts.tar`. Con `INCOMPLETO`/`ERRORE`/`STOP`: manda la riga in chat, NON spegnere (rilanciare lo stesso blocco riprende).

## Dopo il pod
Light con overlay + GATE LIGHT (`kit/qa_light.py`) su ogni Short prima di dire ok. Attribuzioni in descrizione: "Eiffel Tower" by Johnson Martin (CC BY 4.0, https://skfb.ly/AIU9); "Notre Dame de Paris" by copybrian (CC BY, Sketchfab).
