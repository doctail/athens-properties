#!/bin/bash
# One-line render of the "Dave alive" test scene (EP05 cold open), both formats + light versions.
#   bash studio/episodes/ep05-ice-age/test-alive/render.sh          (from the repo root; add --prep to rebuild the cut-outs)
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
P="$HERE/project"
if [ "${1:-}" = "--prep" ] || [ ! -f "$P/public/kit/manifest.json" ]; then
  python3 "$HERE/prep/prep.py"
fi
cd "$P"
[ -d node_modules ] || npm install --no-audit --no-fund
python3 mix.py
for F in 16x9 9x16; do
  START=$(date +%s)
  npx remotion render src/index.ts alive-$F out/video_$F.mp4 --crf=16 --concurrency=4 --timeout=120000 --log=error
  echo "render $F: $(( $(date +%s) - START )) s"
  ffmpeg -v error -y -i out/video_$F.mp4 -i out/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart "$HERE/dave_alive_$F.mp4"
done
ffmpeg -v error -y -i "$HERE/dave_alive_16x9.mp4" -vf scale=640:-2 -c:v libx264 -crf 26 -preset veryfast -c:a aac -b:a 96k "$HERE/dave_alive_light_640x360.mp4"
ffmpeg -v error -y -i "$HERE/dave_alive_9x16.mp4" -vf scale=360:-2 -c:v libx264 -crf 26 -preset veryfast -c:a aac -b:a 96k "$HERE/dave_alive_light_360x640.mp4"
ls -la "$HERE"/*.mp4
