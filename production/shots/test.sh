#!/bin/bash
# Three sample frames per shot, tiled, for composition review.
set -u
cd "$(dirname "$0")/../.."
for s in "$@"; do
 rm -rf renders/reeltest/$s
 last=144; [ $s = bridge ] && last=288
 for f in 36 90 $last; do blender -b --factory-startup --python-exit-code 1 -P production/shots/reel.py -- $s 360 8 $f $f 1 renders/reeltest/$s >cache/$s.log 2>&1 || { echo FAIL $s; grep -B8 Error cache/$s.log | tail -20; break; }; done
 echo "$s $(grep FRAME cache/$s.log)"
 ffmpeg -v error -y -pattern_type glob -i "renders/reeltest/$s/*.png" -vf tile=3x1 -frames:v 1 renders/reeltest/$s.png
done
