#!/bin/bash
set -eu
cd "$(dirname "$0")"
frames="renders/$(cat cache/version)-cycles-640-8"
for i in {1..144};do test -s "$frames/$(printf %04d $i).png" || exit 1;done
python3 audio/score.py
ffmpeg -v error -y -framerate 24 -start_number 1 -i "$frames/%04d.png" -i renders/Drive.wav -c:v libx264 -crf 14 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart renders/Manair.mp4
