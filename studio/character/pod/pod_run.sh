#!/usr/bin/env bash
# Nico reel "DO NOT PRESS" (10 s, 1080x1920, 24 fps = 240 frames) or ANY EPISODE (studio/episodes/<slug>: script.md,
# shots.json, voice/) on a RunPod GPU pod. ONE command, no code change per episode:
#   bash studio/character/pod/pod_run.sh [OUT_DIR]          (default OUT_DIR=/workspace/nico_reel)
#   EPISODE=whatif-crush bash studio/character/pod/pod_run.sh   (default OUT_DIR=/workspace/ep_<slug>; ep_scene/ep_sound/ep_check)
#   QUICK=1 bash studio/character/pod/pod_run.sh            (12 frames, one every 20, + contact sheet; no video)
#   PRESET=ee WORLD=q3 bash studio/character/pod/pod_run.sh (benchmark skipped: production launch)
# PRESET=auto reuses $OUT/bench/CHOICE.env when it was written by the same commit (REBENCH=1 forces a new benchmark).
# WORLD = world quality q1..q4 (src/reel_world.py): objects, particles, shadow resolution, samples.
# Budget architecture (see DIAGNOSI_74S.md): PRESET=auto runs pod_bench.sh first (~3-4 min), which measures the presets on
# this GPU and chooses PRESET / SPARSE (1 frame in N in the slow shots, the rest rebuilt by reprojection) / PAR (2 render
# processes on the GPU if it is under-used). Then: Blender renders the world (EXR colour+depth) while reel_post.py, in
# parallel on the CPU cores, rebuilds the in-between frames and composites Nico, god rays, captions. Sound, mux, RESULT.txt.
# Log lines: [build] phases, [frame] n/240 secondi=x, [build] piano: N fotogrammi da rendere, === FINITO at the end.
# Local check overrides (not for the pod): PY=<python with bpy,cairosvg,OpenEXR> DEVICE=CPU W=270 H=480 PRESET=cy32 SPARSE=2
set -uo pipefail

W=${W:-1080}; H=${H:-1920}
PRESET=${PRESET:-auto}           # auto = benchmark + choice; or one of src/reel_presets.py (cy64v cy64 ee cy32 cy16 legacy)
SPARSE=${SPARSE:-}               # empty = from the benchmark (or 1 with a fixed PRESET)
PAR=${PAR:-}                     # render processes on the GPU (empty = from the benchmark, or 1)
WORLD=${WORLD:-}                 # q1..q4 (empty = from the benchmark, or q2 with a fixed PRESET)
REBENCH=${REBENCH:-0}
DEVICE=${DEVICE:-GPU}
QUICK=${QUICK:-0}
EPISODE=${EPISODE:-}; export EPISODE

HERE=$(cd "$(dirname "$0")" && pwd); CH=$(cd "$HERE/.." && pwd)
if [ -n "$EPISODE" ]; then
  [ -f "$CH/../episodes/$EPISODE/shots.json" ] || { echo "ERRORE: episodio $EPISODE senza shots.json"; exit 1; }
  [ -f "$CH/../episodes/$EPISODE/voice/voice.wav" ] || { echo "ERRORE: episodio $EPISODE senza voice/voice.wav"; exit 1; }
  SCENE=ep_scene.py; SOUND=ep_sound.py; CHECK=ep_check.py; NAME="ep_$EPISODE"
else
  SCENE=reel_scene.py; SOUND=reel_sound.py; CHECK=camera_check.py; NAME=nico_reel
fi
NFULL=$(cd "$CH/src" && python3 -c "import reel_timeline as T; print(T.FRAMES)" 2>/dev/null) || { echo "ERRORE: timeline illeggibile"; exit 1; }
BUDGET=${BUDGET:-$(( NFULL * 242 / 100 ))}   # production budget (benchmark excluded): 2.42 s per final frame (580 s for 240)
export SCENE NFULL
OUT=${1:-/workspace/$NAME}
mkdir -p "$OUT"; OUT=$(cd "$OUT" && pwd)
T0=$(date +%s); export T0_RUN=$T0
log() { echo "[build] $*"; }
die() { echo "ERRORE: $*"; echo "ERRORE: $*" > "$OUT/RESULT.txt"; exit 1; }
now() { date +%s; }
KIDS=""
trap '[ -n "$KIDS" ] && kill $KIDS 2>/dev/null' EXIT
COMMIT=$(git -C "$CH" rev-parse --short HEAD 2>/dev/null || echo ?)
log "avvio $(date '+%F %T') commit=$COMMIT episodio=${EPISODE:-donotpress} fotogrammi=$NFULL QUICK=$QUICK ${W}x${H} PRESET=$PRESET WORLD=${WORLD:-auto}"

# ------------------------------------------------------------------ 0. regia: controllo automatico della camera (prima di tutto)
python3 "$HERE/$CHECK" "$OUT/camera_check.txt" > /dev/null || die "controllo camera fallito: $(tail -1 "$OUT/camera_check.txt")"
log "controllo camera: $(tail -1 "$OUT/camera_check.txt")"

# ------------------------------------------------------------------ 1. installazione
TI=$(now)
. "$HERE/pod_install.sh"
T_INSTALL=$(( $(now) - TI ))
log "installazione: fine in ${T_INSTALL} s"

# ------------------------------------------------------------------ 2. benchmark e scelta (PRESET=auto)
TB=$(now)
if [ "$PRESET" = auto ]; then
  if [ "$REBENCH" != 1 ] && [ -f "$OUT/bench/CHOICE.env" ] && grep -q "^COMMIT=$COMMIT\$" "$OUT/bench/CHOICE.env"; then
    log "benchmark saltato: riuso $OUT/bench/CHOICE.env dello stesso commit ($(tr '\n' ' ' < "$OUT/bench/CHOICE.env"))"
  else
    W=$W H=$H DEVICE=$DEVICE BUDGET=$BUDGET QUICK=$QUICK PY=$PY bash "$HERE/pod_bench.sh" "$OUT" || die "benchmark fallito"
  fi
  [ -f "$OUT/bench/CHOICE.env" ] || die "benchmark senza scelta"
  WSET=$WORLD; . "$OUT/bench/CHOICE.env"; WORLD=${WSET:-$WORLD}
  SPARSE=${SPARSE_OVERRIDE:-$SPARSE}
else
  log "benchmark saltato: PRESET=$PRESET WORLD=${WORLD:-q2} fissati"
fi
SPARSE=${SPARSE:-1}; PAR=${PAR:-1}; WORLD=${WORLD:-q2}; [ "$QUICK" = 1 ] && SPARSE=1
T_BENCH=$(( $(now) - TB ))

# ------------------------------------------------------------------ 3. piano: quali fotogrammi rende Blender
if [ "$QUICK" = 1 ]; then FRAMES=$(seq -s, 1 $(( NFULL / 12 )) "$NFULL" | cut -d, -f1-12); POSTF="$FRAMES"
else FRAMES=$(cd "$CH/src" && python3 -c "import reel_timeline as T; print(','.join(map(str, T.render_plan($SPARSE))))"); POSTF="1-$NFULL"; fi
NR=$(echo "$FRAMES" | tr ',' '\n' | grep -c .)
NF=$([ "$QUICK" = 1 ] && echo 12 || echo "$NFULL")
log "piano: $NR fotogrammi da rendere su $NF (PRESET=$PRESET WORLD=$WORLD SPARSE=$SPARSE PAR=$PAR), il resto ricostruito"
echo "$NR" > "$OUT/n_render.txt"

# ------------------------------------------------------------------ 4. render (GPU) + post in parallelo (CPU)
TR=$(now)
rm -rf "$OUT/world" "$OUT/post" "$OUT/base"; mkdir -p "$OUT/world" "$OUT/post" "$OUT/base"
JOBS=$(( $(nproc) - 1 - PAR )); [ "$JOBS" -ge 1 ] || JOBS=1
"$PY" -u "$CH/src/reel_post.py" --world "$OUT/world" --out "$OUT/post" --w "$W" --h "$H" --frames "$POSTF" --sparse "$SPARSE" \
  --base "$OUT/base" --follow 1 --jobs "$JOBS" > "$OUT/post.log" 2>&1 &
POSTPID=$!; KIDS="$POSTPID"
RPIDS=""
for i in $(seq 0 $(( PAR - 1 ))); do
  FL=$(echo "$FRAMES" | tr ',' '\n' | awk -v n="$PAR" -v i="$i" 'NR % n == i' | paste -sd,)
  ( "$PY" -u "$CH/src/$SCENE" --out "$OUT/world" --preset "$PRESET" --world "$WORLD" --w "$W" --h "$H" --device "$DEVICE" --frames "$FL" \
      --timing "$OUT/timing_$i.json" 2>&1 | grep --line-buffered -E '^\[|ERRORE|Error|error|Traceback|File "|CUDA|OptiX|OPTIX'
    exit ${PIPESTATUS[0]} ) &
  RPIDS="$RPIDS $!"
done
KIDS="$POSTPID $RPIDS"
RC=0; for p in $RPIDS; do wait "$p" || RC=$?; done
[ "$RC" = 0 ] || die "render fallito (codice $RC): vedi le righe sopra"
T_RENDER_PHASE=$(( $(now) - TR ))
N_OK=$(ls "$OUT/world"/w_*.exr 2>/dev/null | wc -l)
[ "$N_OK" -ge "$NR" ] || die "solo $N_OK/$NR fotogrammi resi"
log "render: fine in ${T_RENDER_PHASE} s, attendo il post"
wait "$POSTPID" || { tail -5 "$OUT/post.log"; die "post fallito"; }
KIDS=""
grep '^\[build\]' "$OUT/post.log" | tail -2
T_POSTWAIT=$(( $(now) - TR - T_RENDER_PHASE ))

# ------------------------------------------------------------------ 5. suono, mux, fogli
TP=$(now)
if [ "$QUICK" = 1 ]; then
  "$PY" "$HERE/sheet.py" "$OUT/quick_sheet.jpg" 6 270 $(ls "$OUT"/post/p_*.png) | sed 's/^/[build] /'
  FILE="$OUT/quick_sheet.jpg"
else
  log "suono: inizio"
  "$PY" "$CH/src/$SOUND" "$OUT/mix.wav" || die "suono fallito"
  ffmpeg -y -v error -i "$OUT/mix.wav" -af "acompressor=threshold=-20dB:ratio=3:attack=5:release=80:makeup=2,alimiter=limit=0.7:attack=2:release=30:level=false" "$OUT/pre.wav"
  J=$(ffmpeg -nostats -i "$OUT/pre.wav" -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
  g() { echo "$J" | grep "\"$1\"" | sed 's/[^-0-9.]//g'; }
  ffmpeg -y -v error -i "$OUT/pre.wav" -af "loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true" -ar 48000 "$OUT/master.wav" || die "loudnorm fallito"
  LUFS=$(ffmpeg -nostats -i "$OUT/master.wav" -af ebur128=peak=true -f null - 2>&1 | grep -A3 'Integrated loudness' | grep ' I:' | awk '{print $2}')
  log "audio: ${LUFS} LUFS (ebur128)"
  log "mux: inizio"
  FILE="$OUT/${NAME}_1080x1920.mp4"
  ffmpeg -y -v error -framerate 24 -i "$OUT/post/p_%04d.png" -i "$OUT/master.wav" -map 0:v -map 1:a -c:v libx264 -preset slow -crf 16 \
    -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart -shortest "$FILE" || die "mux fallito"
  ffmpeg -y -v error -i "$FILE" -vf scale=540:960 -c:v libx264 -crf 24 -c:a aac -b:a 128k "$OUT/${NAME}_preview_540x960.mp4"
  if [ -n "$EPISODE" ]; then SHN=sheet_1s.jpg; SHS=24; else SHN=sheet_0.5s.jpg; SHS=12; fi
  "$PY" "$HERE/sheet.py" "$OUT/$SHN" 10 216 $(for f in $(seq 1 $SHS "$NFULL"); do printf "$OUT/post/p_%04d.png " $f; done) | sed 's/^/[build] /'
  DURV=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$FILE")
  log "video: $FILE durata=${DURV}s"
fi
T_POST=$(( $(now) - TP ))

# ------------------------------------------------------------------ 6. RESULT.txt
T_TOT=$(( $(now) - T0 ))
GPU=$(nvidia-smi --query-gpu=name --format=csv,noheader 2>/dev/null | head -1); GPU=${GPU:-nessuna (CPU)}
"$PY" - "$OUT" "$GPU" "$T_INSTALL" "$T_BENCH" "$T_RENDER_PHASE" "$T_POSTWAIT" "$T_POST" "$T_TOT" "$FILE" "${LUFS:-n/d}" "$QUICK" "$PRESET" "$SPARSE" "$PAR" "$NR" "$NF" "$BUDGET" "$WORLD" <<'EOF'
import glob, json, os, statistics, sys
o, gpu, ti, tb, trp, tpw, tp, tt, fi, lufs, quick, preset, sparse, par, nr, nf, budget, world = sys.argv[1:19]
Ts = [json.load(open(p)) for p in sorted(glob.glob(os.path.join(o, 'timing_*.json')))]
fs = [x for T in Ts for x in T['frame_s']]; T = Ts[0]
pred = ''
if os.path.exists(os.path.join(o, 'bench', 'CHOICE.env')):
    d = dict(l.strip().split('=', 1) for l in open(os.path.join(o, 'bench', 'CHOICE.env')) if '=' in l)
    pred = f' (previsto dal benchmark {d.get("PRED_TOTAL")} s, {d.get("PRED_SPF")} s/fotogramma reso)'
r = [f'GPU: {gpu}', f'motore/dispositivo: {T["engine"]} {T["device"]}', f'QUICK: {quick} ({nf} fotogrammi finali)',
     f'configurazione: PRESET={preset} WORLD={world} SPARSE={sparse} PAR={par}, {T["w"]}x{T["h"]} samples={T["samples"]} volume={T["volume"]}',
     f'fotogrammi resi da Blender: {nr} su {nf} (il resto ricostruito per riproiezione)',
     f'tempo installazione: {ti} s', f'tempo benchmark: {tb} s', f'tempo costruzione scena: {T["build_s"]:.1f} s, primo render {T["warm_s"]:.1f} s',
     f'secondi per fotogramma reso: mediana {statistics.median(fs):.2f}, min {min(fs):.2f}, max {max(fs):.2f}',
     f'fase render: {trp} s (+{tpw} s di coda del post in parallelo)', f'tempo suono+mux+fogli: {tp} s',
     f'tempo totale: {tt} s = {int(tt) / int(nf):.2f} s per fotogramma finale{pred}',
     f'tempo senza benchmark (produzione): {int(tt) - int(tb)} s = {(int(tt) - int(tb)) / int(nf):.2f} s per fotogramma finale; budget {budget} s: {"OK" if int(tt) - int(tb) <= int(budget) else "SFORATO"}',
     f'file: {fi} ({os.path.getsize(fi) / 1e6:.2f} MB)' if os.path.exists(fi) else f'file: {fi} MANCANTE', f'audio: {lufs} LUFS']
bt = os.path.join(o, 'bench', 'BENCH.txt')
if os.path.exists(bt): r += ['', '--- benchmark ---'] + open(bt).read().strip().split('\n')
open(os.path.join(o, 'RESULT.txt'), 'w').write('\n'.join(r) + '\n'); print('\n'.join(r))
EOF
echo "=== FINITO"
