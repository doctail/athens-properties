#!/usr/bin/env bash
# Nico reel "DO NOT PRESS" (10 s, 1080x1920, 24 fps = 240 frames) on a RunPod GPU pod. ONE command:
#   bash studio/character/pod/pod_run.sh [OUT_DIR]          (default OUT_DIR=/workspace/nico_reel)
#   QUICK=1 bash studio/character/pod/pod_run.sh            (12 frames, one every 20, + contact sheet; no video)
# Installs bpy (pip, Python 3.13 via uv) in a venv, uses Cycles on OptiX (fallback CUDA) and stops with ERRORE if the
# GPU is not used. Log lines: [build] phases, [frame] n/240 secondi=x, === FINITO at the end; RESULT.txt with times.
# Local check overrides (not for the pod): PY=<python with bpy,cairosvg> DEVICE=CPU W=270 H=480 SAMPLES=8 VOLUME=0
set -uo pipefail

# ------------------------------------------------------------------ quality (high: 1080x1920 final, no upscaling)
W=${W:-1080}; H=${H:-1920}
SAMPLES=${SAMPLES:-768}          # Cycles max samples per pixel (adaptive sampling stops earlier where clean)
NOISE=${NOISE:-0.008}            # adaptive sampling noise threshold (lower = cleaner)
DENOISE=OPTIX                    # OptiX AI denoiser on the GPU (OpenImageDenoise GPU if CUDA fallback)
VOLUME=${VOLUME:-1}              # volumetric god rays on
SPRITE_PX=${SPRITE_PX:-1600}; SPRITE_PX_CLOSE=${SPRITE_PX_CLOSE:-4200}   # Nico sprite width (px), close shots
DEVICE=${DEVICE:-GPU}
QUICK=${QUICK:-0}

HERE=$(cd "$(dirname "$0")" && pwd); CH=$(cd "$HERE/.." && pwd)
OUT=${1:-/workspace/nico_reel}
mkdir -p "$OUT"; OUT=$(cd "$OUT" && pwd)
T0=$(date +%s)
log() { echo "[build] $*"; }
die() { echo "ERRORE: $*"; echo "ERRORE: $*" > "$OUT/RESULT.txt"; exit 1; }
now() { date +%s; }
log "avvio $(date '+%F %T') commit=$(git -C "$CH" rev-parse --short HEAD 2>/dev/null || echo ?) QUICK=$QUICK ${W}x${H} samples=$SAMPLES noise=$NOISE volume=$VOLUME"

# ------------------------------------------------------------------ 0. regia: controllo automatico della camera (prima di tutto)
python3 "$HERE/camera_check.py" "$OUT/camera_check.txt" > /dev/null || die "controllo camera fallito: $(tail -1 "$OUT/camera_check.txt")"
log "controllo camera: $(tail -1 "$OUT/camera_check.txt")"

# ------------------------------------------------------------------ 1. installazione
TI=$(now)
if [ -z "${PY:-}" ]; then
  log "installazione: inizio"
  command -v nvidia-smi >/dev/null || die "nvidia-smi non trovato: pod senza GPU NVIDIA?"
  nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv,noheader | sed 's/^/[build] gpu: /'
  if command -v apt-get >/dev/null && [ "$(id -u)" = 0 ]; then
    export DEBIAN_FRONTEND=noninteractive
    apt-get update -qq >/dev/null 2>&1
    apt-get install -y -qq ffmpeg libcairo2 libx11-6 libxrender1 libxfixes3 libxi6 libxkbcommon0 libxext6 libsm6 libice6 libgl1 >/dev/null 2>&1 \
      || log "apt-get: qualche pacchetto non installato (continuo)"
  fi
  command -v ffmpeg >/dev/null || die "ffmpeg mancante"
  mkdir -p "$OUT/bin"
  if [ ! -x "$OUT/bin/uv" ]; then
    curl -fsSL https://github.com/astral-sh/uv/releases/latest/download/uv-x86_64-unknown-linux-gnu.tar.gz \
      | tar -xz -C "$OUT/bin" --strip-components=1 2>/dev/null || python3 -m pip install -q uv --target "$OUT/bin/uvpkg"
    [ -x "$OUT/bin/uv" ] || ln -sf "$OUT/bin/uvpkg/bin/uv" "$OUT/bin/uv"
  fi
  UV="$OUT/bin/uv"; [ -x "$UV" ] || die "uv non installato"
  export UV_PYTHON_INSTALL_DIR="$OUT/pythons" UV_CACHE_DIR="$OUT/uvcache"
  [ -x "$OUT/venv/bin/python" ] || "$UV" venv -q --python 3.13 "$OUT/venv" || die "venv Python 3.13 non creato"
  "$UV" pip install -q --python "$OUT/venv/bin/python" "bpy==5.3.0" cairosvg pillow numpy || die "pip install bpy fallito"
  PY="$OUT/venv/bin/python"
  "$PY" -c "import bpy, cairosvg; print('[build] bpy', bpy.app.version_string)" || die "import bpy/cairosvg fallito (librerie di sistema?)"
else
  log "installazione: saltata (PY=$PY)"
fi
T_INSTALL=$(( $(now) - TI ))
log "installazione: fine in ${T_INSTALL} s"

if [ "$QUICK" = 1 ]; then FRAMES=$(seq -s, 1 20 240); NF=12; else FRAMES="1-240"; NF=240; fi

# ------------------------------------------------------------------ 2. sprite di Nico
TS=$(now)
log "sprite: inizio"
"$PY" -u "$CH/src/reel_frames.py" --out "$OUT/sprites" --frames "$FRAMES" --px "$SPRITE_PX" --px-close "$SPRITE_PX_CLOSE" || die "sprite falliti"
T_SPRITE=$(( $(now) - TS ))

# ------------------------------------------------------------------ 3. costruzione scena + render (GPU)
TR=$(now)
"$PY" -u "$CH/src/reel_scene.py" --sprites "$OUT/sprites" --out "$OUT/world" --w "$W" --h "$H" --samples "$SAMPLES" --noise "$NOISE" \
  --device "$DEVICE" --volume "$VOLUME" --frames "$FRAMES" --timing "$OUT/timing.json" 2>&1 \
  | grep --line-buffered -E '^\[|ERRORE|Error|error|Traceback|File "|CUDA|OptiX|OPTIX'
RC=${PIPESTATUS[0]}
[ "$RC" = 0 ] || die "render fallito (codice $RC): vedi le righe sopra"
T_RENDER_PHASE=$(( $(now) - TR ))
N_OK=$(ls "$OUT/world"/w_*.png 2>/dev/null | wc -l)
[ "$N_OK" -ge "$NF" ] || die "solo $N_OK/$NF fotogrammi resi"

# ------------------------------------------------------------------ 4. post (luce, sottotitoli) e suono
TP=$(now)
log "post: inizio"
"$PY" -u "$CH/src/reel_post.py" --world "$OUT/world" --out "$OUT/post" --w "$W" --h "$H" --frames "$FRAMES" || die "post fallito"
if [ "$QUICK" = 1 ]; then
  "$PY" "$HERE/sheet.py" "$OUT/quick_sheet.jpg" 6 270 $(ls "$OUT"/post/p_*.png) | sed 's/^/[build] /'
  FILE="$OUT/quick_sheet.jpg"
else
  log "suono: inizio"
  "$PY" "$CH/src/reel_sound.py" "$OUT/mix.wav" || die "suono fallito"
  ffmpeg -y -v error -i "$OUT/mix.wav" -af "acompressor=threshold=-20dB:ratio=3:attack=5:release=80:makeup=2,alimiter=limit=0.7:attack=2:release=30:level=false" "$OUT/pre.wav"
  J=$(ffmpeg -nostats -i "$OUT/pre.wav" -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
  g() { echo "$J" | grep "\"$1\"" | sed 's/[^-0-9.]//g'; }
  ffmpeg -y -v error -i "$OUT/pre.wav" -af "loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true" -ar 48000 "$OUT/master.wav" || die "loudnorm fallito"
  LUFS=$(ffmpeg -nostats -i "$OUT/master.wav" -af ebur128=peak=true -f null - 2>&1 | grep -A3 'Integrated loudness' | grep ' I:' | awk '{print $2}')
  log "audio: ${LUFS} LUFS (ebur128)"
  log "mux: inizio"
  FILE="$OUT/nico_reel_1080x1920.mp4"
  ffmpeg -y -v error -framerate 24 -i "$OUT/post/p_%04d.png" -i "$OUT/master.wav" -map 0:v -map 1:a -c:v libx264 -preset slow -crf 16 \
    -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart -shortest "$FILE" || die "mux fallito"
  ffmpeg -y -v error -i "$FILE" -vf scale=540:960 -c:v libx264 -crf 24 -c:a aac -b:a 128k "$OUT/nico_reel_preview_540x960.mp4"
  "$PY" "$HERE/sheet.py" "$OUT/sheet_0.5s.jpg" 10 216 $(for f in $(seq 1 12 240); do printf "$OUT/post/p_%04d.png " $f; done) | sed 's/^/[build] /'
  DURV=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$FILE")
  log "video: $FILE durata=${DURV}s"
fi
T_POST=$(( $(now) - TP ))

# ------------------------------------------------------------------ 5. RESULT.txt
T_TOT=$(( $(now) - T0 ))
GPU=$(nvidia-smi --query-gpu=name --format=csv,noheader 2>/dev/null | head -1); GPU=${GPU:-nessuna (CPU)}
"$PY" - "$OUT/timing.json" "$OUT/RESULT.txt" "$GPU" "$T_INSTALL" "$T_SPRITE" "$T_RENDER_PHASE" "$T_POST" "$T_TOT" "$FILE" "${LUFS:-n/d}" "$QUICK" <<'EOF'
import json, os, statistics, sys
tj, out, gpu, ti, ts, trp, tp, tt, fi, lufs, quick = sys.argv[1:12]
T = json.load(open(tj)); fs = T['frame_s']
r = [f'GPU: {gpu}', f'dispositivo Cycles: {T["device"]}', f'QUICK: {quick} ({len(fs)} fotogrammi)',
     f'qualita: {T["w"]}x{T["h"]} samples={T["samples"]} volume={T["volume"]}',
     f'tempo installazione: {ti} s', f'tempo sprite: {ts} s', f'tempo costruzione scena: {T["build_s"]:.1f} s',
     f'secondi per fotogramma: mediana {statistics.median(fs):.2f}, min {min(fs):.2f}, max {max(fs):.2f}',
     f'tempo totale di render: {sum(fs):.1f} s (fase render completa {trp} s)', f'tempo post+suono+mux: {tp} s',
     f'tempo totale: {tt} s', f'file: {fi} ({os.path.getsize(fi) / 1e6:.2f} MB)' if os.path.exists(fi) else f'file: {fi} MANCANTE',
     f'audio: {lufs} LUFS']
open(out, 'w').write('\n'.join(r) + '\n'); print('\n'.join(r))
EOF
echo "=== FINITO"
