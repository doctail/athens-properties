#!/usr/bin/env bash
# Benchmark on the pod (~2-4 min): measures the WORLD quality levels q1..q4 (src/reel_world.py) with EEVEE on 3
# representative frames each (f40 wide walk-in, f120 aerial = most objects in view, f165 confetti orbit), in ONE Blender
# process (scene built once at q4, shaders compiled once, timed apart), samples GPU use every second, measures post
# seconds per frame, saves a small comparison sheet (3 frames per level), then CHOOSES PRESET/WORLD/PAR (bench_pick.py)
# -> $OUT/bench/CHOICE.env and $OUT/bench/BENCH.txt. Cycles (cy32) is measured only if EEVEE has no NVIDIA GPU;
# cy64v / cy64 are not measured any more: 5.1 and 17.8 s/frame on the A40 (RESULT_pod_A40_2026-12-10.txt), never in budget.
#   bash studio/character/pod/pod_bench.sh [OUT_DIR]      (alone, or called by pod_run.sh with PRESET=auto)
# Env: W H DEVICE BUDGET (580 s, production) T0_RUN QUICK PY BENCH_WORLDS (q1,q2,q3,q4)
set -uo pipefail
W=${W:-1080}; H=${H:-1920}; DEVICE=${DEVICE:-GPU}; BUDGET=${BUDGET:-580}; QUICK=${QUICK:-0}; BW=${BENCH_WORLDS:-q1,q2,q3,q4}
HERE=$(cd "$(dirname "$0")" && pwd); CH=$(cd "$HERE/.." && pwd)
OUT=${1:-/workspace/nico_reel}; mkdir -p "$OUT"; OUT=$(cd "$OUT" && pwd)
B="$OUT/bench"; rm -rf "$B"; mkdir -p "$B"
T0_RUN=${T0_RUN:-$(date +%s)}
log() { echo "[build] bench: $*"; }
die() { echo "ERRORE: bench: $*"; exit 1; }
. "$HERE/pod_install.sh"
SCENE=${SCENE:-reel_scene.py}
BF=$(cd "$CH/src" && python3 -c "import reel_timeline as T; print(','.join(map(str, T.BENCH_FRAMES)) if getattr(T, 'BENCH_FRAMES', None) else '40,120,165')")
BL=${BF##*,}
JOBS=$(( $(nproc) - 2 )); [ "$JOBS" -ge 1 ] || JOBS=1
COMMIT=$(git -C "$CH" rev-parse --short HEAD 2>/dev/null || echo ?)

# GPU sampler (1 s), stopped on every exit path: no process left behind
SAMPLER=""
if command -v nvidia-smi >/dev/null; then
  ( while :; do echo "$(date +%s.%N),$(nvidia-smi --query-gpu=utilization.gpu,memory.used --format=csv,noheader,nounits | head -1)"; sleep 1; done ) > "$B/gpu.csv" 2>/dev/null &
  SAMPLER=$!
fi
trap '[ -n "$SAMPLER" ] && kill $SAMPLER 2>/dev/null' EXIT

log "inizio $(date '+%T') ${W}x${H} fotogrammi $BF, livelli $BW, budget di produzione ${BUDGET} s"
TB=$(date +%s)
timeout 330 "$PY" -u "$CH/src/$SCENE" --out "$B" --configs ee --worlds "$BW" --frames "$BF" --w "$W" --h "$H" --device "$DEVICE" 2>&1 \
  | grep --line-buffered -E '^\[|ERRORE|Traceback' | sed -u -e 's/^\[frame\]/[bench-frame]/' -e 's/^ERRORE/[build] bench: EEVEE escluso/'
RC=${PIPESTATUS[0]}
if [ "$RC" = 0 ]; then log "EEVEE misurato in $(( $(date +%s) - TB )) s"
else
  log "EEVEE non disponibile (codice $RC: 4 = renderer software, 124 = tempo scaduto): misuro Cycles cy32"
  rm -rf "$B"/ee_q*
  TC=$(date +%s)
  timeout 300 "$PY" -u "$CH/src/$SCENE" --out "$B" --configs cy32 --worlds q1,q2 --frames "$BF" --w "$W" --h "$H" --device "$DEVICE" 2>&1 \
    | grep --line-buffered -E '^\[|ERRORE|Traceback' | sed -u 's/^\[frame\]/[bench-frame]/'
  [ "${PIPESTATUS[0]}" = 0 ] || die "anche Cycles fallito"
  log "Cycles misurato in $(( $(date +%s) - TC )) s"
fi

# post cost on one core (confetti orbit with Nico + motion blur, full size) + comparison sheet (3 frames per level, small)
FIRST=$(ls -d "$B"/*_q* | sort | tail -1)
P1=$("$PY" -u "$CH/src/reel_post.py" --world "$FIRST" --out "$B/post_one" --base "$B/post_one_base" --w "$W" --h "$H" --frames "$BL" --jobs 1 | grep 'fotogrammi in' | sed 's/.* in \([0-9.]*\) s.*/\1/')
echo "${P1:-3.0}" > "$B/post_s.txt"; log "post: ${P1:-?} s per fotogramma su un core, $JOBS processi in parallelo"
SH=()
for d in $(ls -d "$B"/*_q* | sort); do
  c=$(basename "$d")
  "$PY" "$CH/src/reel_post.py" --world "$d" --out "$B/cmp_$c" --base "$B/cmp_base_$c" --w 270 --h 480 --frames "$BF" --jobs 3 >/dev/null 2>&1 || continue
  for f in $(echo "$BF" | tr ',' ' ' | xargs printf '%04d '); do cp "$B/cmp_$c/p_$f.png" "$B/cmp_${c}_$f.png"; SH+=("$B/cmp_${c}_$f.png"); done
done
[ ${#SH[@]} -gt 0 ] && "$PY" "$HERE/sheet.py" "$B/bench_sheet.jpg" 3 270 "${SH[@]}" | sed 's/^/[build] bench: /'

[ -n "$SAMPLER" ] && kill $SAMPLER 2>/dev/null; SAMPLER=""
"$PY" "$HERE/bench_pick.py" "$B" "$(( $(date +%s) - T0_RUN ))" "$BUDGET" "$QUICK" "$JOBS" "$COMMIT" || die "scelta fallita"
log "fine in $(( $(date +%s) - TB )) s: $(tr '\n' ' ' < "$B/CHOICE.env")"
