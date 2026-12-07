#!/bin/bash
# One-line render of the EP05 "test-auto" scene (Dave puppet from AI pieces + mammoth + AI steppe), both formats,
# light versions, walk loop, and the final QA (check_animation.py, if the animation-director skill is present).
#   bash studio/episodes/ep05-ice-age/test-auto/render.sh        (from the repo root)
# Inputs already in the repo: gen/*.jpg (vidIQ images), audio/*.mp3 (vsub TTS). No network needed.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
P="$HERE/project"
CHECK="${CHECK_ANIMATION:-/tmp/claude-0/s/384565725617/scratchpad/ad/animation-director/scripts/check_animation.py}"
python3 "$HERE/prep/assets.py"        # cut-out + rig + face patches + mammoth + plates  -> project/public
python3 "$HERE/prep/plan.py"          # footstep plan shared by picture and sound        -> src/steps.json
python3 "$HERE/prep/lipsync.py"       # visemes from Dave's voice clips                  -> src/visemes.json
cd "$P"
[ -e node_modules ] || npm install --no-audit --no-fund
python3 mix.py                        # voices + music ducked + SFX + wind, -14 LUFS     -> out/mix.wav, out/hits.json
for F in 16x9 9x16; do
  START=$(date +%s)
  npx remotion render src/index.ts auto-$F out/video_$F.mp4 --crf=16 --concurrency=4 --timeout=120000 --log=error
  echo "render $F: $(( $(date +%s) - START )) s"
  ffmpeg -v error -y -i out/video_$F.mp4 -i out/mix.wav -map 0:v -map 1:a -c:v libx264 -crf 21 -preset slow -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart "$HERE/dave_auto_$F.mp4"
done
ffmpeg -v error -y -i "$HERE/dave_auto_16x9.mp4" -vf scale=640:-2 -c:v libx264 -crf 26 -preset veryfast -c:a aac -b:a 96k "$HERE/dave_auto_light_640x360.mp4"
ffmpeg -v error -y -i "$HERE/dave_auto_9x16.mp4" -vf scale=360:-2 -c:v libx264 -crf 26 -preset veryfast -c:a aac -b:a 96k "$HERE/dave_auto_light_360x640.mp4"
npx remotion render src/index.ts walkloop out/walk.mp4 --crf=16 --concurrency=4 --log=error
cp out/walk.mp4 "$HERE/dave_walk_cycle_loop.mp4"
ffmpeg -v error -y -i out/walk.mp4 -vf "fps=15,scale=480:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=96[p];[b][p]paletteuse" -loop 0 "$HERE/dave_walk_cycle_loop.gif"
if [ -f "$CHECK" ]; then
  python3 "$CHECK" "$HERE/dave_auto_16x9.mp4" --out "$HERE/qa/check_16x9" --hits out/hits.json --expect 1920x1080 || true
  python3 "$CHECK" "$HERE/dave_auto_9x16.mp4" --out "$HERE/qa/check_9x16" --hits out/hits.json --expect 1080x1920 || true
fi
ls -la "$HERE"/*.mp4 "$HERE"/*.gif
