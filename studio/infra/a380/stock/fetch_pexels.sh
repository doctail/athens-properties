#!/bin/bash
cd /home/user/athens-properties/studio/infra/a380/stock
for id in 15478624 11521800 38132855 10801914 35114063 5927637 5139201 1587355 6472912 36236655 3678380 37177672 32649236 30534602; do
  out=raw_tmp/$id.mp4
  r=$(curl -sL -m 240 -A "Mozilla/5.0" -o $out -w "%{http_code} %{size_download} %{content_type} %{url_effective}" "https://www.pexels.com/it-it/download/video/$id/")
  echo "$id $r"
  if file $out | grep -q "ISO Media"; then
    ffmpeg -v error -y -i $out -t 40 -vf "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,fps=30" -an -c:v libx264 -crf 23 -preset veryfast clips/$id.mp4 && ffprobe -v error -show_entries format=duration -of csv=p=0 clips/$id.mp4 | sed "s/^/  dur /"
    ffprobe -v error -select_streams v:0 -show_entries stream=width,height,duration -of csv=p=0 $out | sed "s/^/  src /"
  fi
done
echo DONE
