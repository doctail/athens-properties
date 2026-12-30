#!/bin/bash
# Uso: W=cartella PYDEPS=cartella CITY3D=repo bash go_blender.sh   (riprende; riavvia la finestra se llvmpipe si blocca)
HERE=$(cd "$(dirname "$0")" && pwd); cd "$CITY3D" || exit 1
(MODE=fin blender -b --factory-startup -noaudio --python "$HERE/blender_firenze.py" > "$W/fin.log" 2>&1) &
for try in $(seq 1 12); do
  [ "$(ls "$W"/ui/[0-9][0-9][0-9][0-9].png 2>/dev/null | wc -l)" -ge 240 ] && break
  MODE=ui LP_NUM_THREADS=0 LIBGL_ALWAYS_SOFTWARE=1 setsid xvfb-run -a -s "-screen 0 960x1080x24" blender --factory-startup -noaudio --window-geometry 0 0 960 1080 --python "$HERE/blender_firenze.py" > "$W/ui.log" 2>&1 &
  U=$!
  while kill -0 $U 2>/dev/null; do
    sleep 60
    L=$(stat -c %Y "$(ls -t "$W"/ui/*.png "$W"/ui.log 2>/dev/null | head -1)")
    N=$(ls -t "$W"/ui/*.png 2>/dev/null | head -1); A=$(( $(date +%s) - $(stat -c %Y "${N:-$W/ui.log}") ))
    grep -qa "\[build\] render " "$W/ui.log" && [ $A -gt 600 ] && { echo "finestra ferma, riavvio $try"; kill -- -$U; break; }
  done
  wait $U 2>/dev/null
done
wait; echo TUTTO
