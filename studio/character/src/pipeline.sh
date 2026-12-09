#!/usr/bin/env bash
# Full pipeline, local and free. Usage: bash src/pipeline.sh BUILD_DIR BPY_PYTHON SOUND_KIT_PY
# Nico frames (SVG->PNG + foot-locked walk) -> Blender world 576x1024 -> crisp Dave layer 1080x1920 -> post -> sound -> master
set -euo pipefail
cd "$(dirname "$0")/.."
B=$1; PY=$2; KIT=$3
mkdir -p "$B" renders
python3 src/char_frames.py "$B/dcf" 960
"$PY" -u src/scene3d.py --chars "$B/dcf" --out "$B/world" --w 576 --h 1024 --samples 12 | grep --line-buffered FRAME
"$PY" -u src/scene3d.py --chars "$B/dcf" --out "$B/char" --w 1080 --h 1920 --samples 4 --charpass | grep --line-buffered FRAME
python3 src/post.py --world "$B/world" --chars "$B/char" --out "$B/post"
python3 src/sound.py "$KIT" sound
ffmpeg -y -v error -i sound/mix.wav -af "acompressor=threshold=-22dB:ratio=4:attack=4:release=90:makeup=1,volume=13dB,alimiter=limit=0.66:attack=2:release=40:level=false" -ar 48000 sound/master.wav
ffmpeg -y -v error -framerate 24 -i "$B/post/p_%04d.png" -i sound/master.wav -map 0:v -map 1:a -c:v libx264 -preset slow -crf 19 -pix_fmt yuv420p \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart -shortest renders/nico_test_1080x1920.mp4
ffmpeg -y -v error -i renders/nico_test_1080x1920.mp4 -vf scale=540:960 -c:v libx264 -crf 24 -c:a aac -b:a 128k renders/nico_test_preview_540x960.mp4
echo ALL_DONE
