#!/bin/bash
# Rough cut: every sixth frame, small, played at 4 fps against the finished score.
set -eu
cd "$(dirname "$0")/../.."
rm -rf renders/rough; mkdir -p renders/rough
: > renders/rough/list.txt
for s in elgandal nagunur rekurthi college busstand circle dam ujwala bridge; do
 last=144; [ $s = bridge ] && last=288
 blender -b --factory-startup --python-exit-code 1 -P production/shots/reel.py -- $s 360 6 6 $last 6 renders/rough/$s >cache/rough-$s.log 2>&1
 for n in $(seq 6 6 $last); do echo "file '$s/$(printf %04d $n).png'" >> renders/rough/list.txt; done
 echo "done $s"
done
ffmpeg -v error -y -r 4 -f concat -safe 0 -i renders/rough/list.txt -i renders/Reel.wav -vf fps=24 -c:v libx264 -crf 20 -pix_fmt yuv420p -c:a aac -shortest renders/Karimnagar-Rough.mp4
echo ROUGH READY
