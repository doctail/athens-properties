#!/usr/bin/env bash
# Full pipeline, all local and free. Usage: bash src/pipeline.sh [BUILD_DIR] [BPY_PYTHON] [SOUND_KIT_PY]
# Steps: pilot frames (SVG->PNG) -> Blender world 720x1280 -> crisp pilot layer 1080x1920 -> compositing+captions -> sound -> master
set -euo pipefail
cd "$(dirname "$0")/.."
B=${1:-build}; PY=${2:-python3}; KIT=${3:-../../../.claude/skills/animation-director/scripts/sound_kit.py}
mkdir -p "$B" renders
t0=$(date +%s)
python3 src/char_frames.py "$B/cf" 0.8
"$PY" -u src/scene3d.py --chars "$B/cf" --out "$B/world" --w 720 --h 1280 --samples 12 | grep --line-buffered FRAME
"$PY" -u src/scene3d.py --chars "$B/cf" --out "$B/charpass" --w 1080 --h 1920 --samples 4 --charpass | grep --line-buffered FRAME
python3 src/post.py --world "$B/world" --chars "$B/charpass" --out "$B/post"
python3 src/sound.py "$KIT" sound
# loudness: measure, then gain to -14 LUFS with a -1.5 dBTP limiter
I=$(ffmpeg -hide_banner -nostats -i sound/mix.wav -af ebur128 -f null - 2>&1 | grep -E "^\s+I:" | tail -1 | awk '{print $2}')
G=$(python3 -c "print(round(-14.0-($I),2))")
ffmpeg -y -v error -i sound/mix.wav -af "volume=${G}dB,alimiter=limit=0.84:level=false" -ar 48000 sound/master.wav
ffmpeg -y -v error -framerate 24 -i "$B/post/p_%04d.png" -i sound/master.wav -map 0:v -map 1:a -c:v libx264 -preset slow -crf 19 -pix_fmt yuv420p \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart -shortest renders/coming_in_1080x1920.mp4
ffmpeg -y -v error -i renders/coming_in_1080x1920.mp4 -vf scale=540:960 -c:v libx264 -crf 22 -c:a copy renders/coming_in_preview_540x960.mp4
echo "pipeline done in $(( $(date +%s) - t0 )) s"
