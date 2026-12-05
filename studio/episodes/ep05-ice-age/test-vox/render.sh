#!/bin/bash
# One-line render of the EP05 "test-vox" scene (Dave walking through a paper-collage world), both formats + light versions + walk loop.
#   bash studio/episodes/ep05-ice-age/test-vox/render.sh          (from the repo root; add --prep to rebuild cut-outs, map, textures, footstep plan)
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
P="$HERE/project"
if [ "${1:-}" = "--prep" ] || [ ! -f "$P/public/dave/manifest.json" ] || [ ! -f "$P/src/map.json" ]; then
  python3 "$HERE/prep/prep.py" && python3 "$HERE/prep/geo.py" && python3 "$HERE/prep/tex.py"   # geo.py needs: pip install shapely
fi
python3 "$HERE/prep/plan.py"          # footstep plan shared by picture and sound
cd "$P"
[ -d node_modules ] || npm install --no-audit --no-fund
python3 mix.py
for F in 16x9 9x16; do
  START=$(date +%s)
  npx remotion render src/index.ts vox-$F out/video_$F.mp4 --crf=16 --concurrency=4 --timeout=120000 --log=error
  echo "render $F: $(( $(date +%s) - START )) s"
  ffmpeg -v error -y -i out/video_$F.mp4 -i out/mix.wav -map 0:v -map 1:a -c:v libx264 -crf 21 -preset slow -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart "$HERE/dave_vox_$F.mp4"
done
ffmpeg -v error -y -i "$HERE/dave_vox_16x9.mp4" -vf scale=640:-2 -c:v libx264 -crf 26 -preset veryfast -c:a aac -b:a 96k "$HERE/dave_vox_light_640x360.mp4"
ffmpeg -v error -y -i "$HERE/dave_vox_9x16.mp4" -vf scale=360:-2 -c:v libx264 -crf 26 -preset veryfast -c:a aac -b:a 96k "$HERE/dave_vox_light_360x640.mp4"
# isolated walk cycle: 3 steady cycles (3.12 s) on a neutral ground, seamless loop
npx remotion render src/index.ts walkcycle out/walk.mp4 --crf=16 --concurrency=4 --log=error
cp out/walk.mp4 "$HERE/dave_walk_cycle_loop.mp4"
ffmpeg -v error -y -i out/walk.mp4 -vf "fps=15,scale=480:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=96[p];[b][p]paletteuse" -loop 0 "$HERE/dave_walk_cycle_loop.gif"
ls -la "$HERE"/*.mp4 "$HERE"/*.gif
