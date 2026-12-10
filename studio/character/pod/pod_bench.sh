#!/usr/bin/env bash
# Benchmark on the pod (~3-4 min): renders 6 representative frames (macro f20, wide f38-41, medium with Nico f62) with
# Cycles 64 spp + light volume, Cycles 64, Cycles 32 and EEVEE (if EEVEE gets the NVIDIA GPU through EGL), samples GPU use
# every second, measures post seconds per frame and the reprojection quality of the sparse rendering, saves a small
# comparison sheet, then CHOOSES the configuration (bench_pick.py) -> $OUT/bench/CHOICE.env and $OUT/bench/BENCH.txt.
#   bash studio/character/pod/pod_bench.sh [OUT_DIR]      (alone, or called by pod_run.sh with PRESET=auto)
# Env: W H DEVICE BUDGET (600 s) TOL (900 s) T0_RUN (start of pod_run, to count install time) QUICK PY
set -uo pipefail
W=${W:-1080}; H=${H:-1920}; DEVICE=${DEVICE:-GPU}; BUDGET=${BUDGET:-600}; TOL=${TOL:-900}; QUICK=${QUICK:-0}
HERE=$(cd "$(dirname "$0")" && pwd); CH=$(cd "$HERE/.." && pwd)
OUT=${1:-/workspace/nico_reel}; mkdir -p "$OUT"; OUT=$(cd "$OUT" && pwd)
B="$OUT/bench"; rm -rf "$B"; mkdir -p "$B"
T0_RUN=${T0_RUN:-$(date +%s)}
log() { echo "[build] bench: $*"; }
die() { echo "ERRORE: bench: $*"; exit 1; }
. "$HERE/pod_install.sh"
BF=20,38,39,40,41,62
JOBS=$(( $(nproc) - 2 )); [ "$JOBS" -ge 1 ] || JOBS=1

# GPU sampler (1 s), stopped on every exit path: no process left behind
SAMPLER=""
if command -v nvidia-smi >/dev/null; then
  ( while :; do echo "$(date +%s.%N),$(nvidia-smi --query-gpu=utilization.gpu,memory.used --format=csv,noheader,nounits | head -1)"; sleep 1; done ) > "$B/gpu.csv" 2>/dev/null &
  SAMPLER=$!
fi
trap '[ -n "$SAMPLER" ] && kill $SAMPLER 2>/dev/null' EXIT

log "inizio $(date '+%T') ${W}x${H} fotogrammi $BF, budget ${BUDGET} s"
TB=$(date +%s)
timeout 480 "$PY" -u "$CH/src/reel_scene.py" --out "$B" --configs cy64v,cy64,cy32 --frames "$BF" --w "$W" --h "$H" --device "$DEVICE" 2>&1 \
  | grep --line-buffered -E '^\[|ERRORE|Traceback' | sed -u 's/^\[frame\]/[bench-frame]/'
RC=${PIPESTATUS[0]}
[ "$RC" = 0 ] || die "Cycles fallito (codice $RC)"
log "Cycles misurato in $(( $(date +%s) - TB )) s"
TE=$(date +%s)
timeout 240 "$PY" -u "$CH/src/reel_scene.py" --out "$B" --configs ee --frames "$BF" --w "$W" --h "$H" --device "$DEVICE" 2>&1 \
  | grep --line-buffered -E '^\[|ERRORE|Traceback' | sed -u -e 's/^\[frame\]/[bench-frame]/' -e 's/^ERRORE/[build] bench: EEVEE escluso/'
RC=${PIPESTATUS[0]}
if [ "$RC" = 0 ]; then log "EEVEE misurato in $(( $(date +%s) - TE )) s"
else log "EEVEE non disponibile (codice $RC: 4 = renderer software, 124 = tempo scaduto): resta Cycles"; rm -rf "$B/ee"; fi

# post cost on one core (frame with Nico, full size) + comparison sheet (3 frames per preset, small)
P1=$("$PY" -u "$CH/src/reel_post.py" --world "$B/cy64" --out "$B/post_cy64" --w "$W" --h "$H" --frames 62 --jobs 1 | grep 'fotogrammi in' | sed 's/.* in \([0-9.]*\) s.*/\1/')
echo "${P1:-2.0}" > "$B/post_s.txt"; log "post: ${P1:-?} s per fotogramma su un core, $JOBS processi in parallelo"
SH=()
for c in cy64v cy64 cy32 ee; do
  [ -d "$B/$c" ] || continue
  "$PY" "$CH/src/reel_post.py" --world "$B/$c" --out "$B/cmp_$c" --w 270 --h 480 --frames 20,38,62 --jobs 3 >/dev/null 2>&1 || continue
  for f in 0020 0038 0062; do cp "$B/cmp_$c/p_$f.png" "$B/cmp_${c}_$f.png"; SH+=("$B/cmp_${c}_$f.png"); done
done
[ ${#SH[@]} -gt 0 ] && "$PY" "$HERE/sheet.py" "$B/bench_sheet.jpg" 3 270 "${SH[@]}" | sed 's/^/[build] bench: /'

[ -n "$SAMPLER" ] && kill $SAMPLER 2>/dev/null; SAMPLER=""
"$PY" "$HERE/bench_pick.py" "$B" "$(( $(date +%s) - T0_RUN ))" "$BUDGET" "$TOL" "$QUICK" "$JOBS" || die "scelta fallita"
log "fine in $(( $(date +%s) - TB )) s: $(tr '\n' ' ' < "$B/CHOICE.env")"
