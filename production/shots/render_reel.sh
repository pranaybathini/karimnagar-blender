#!/bin/bash
# Resumable: existing frames are skipped. Delete a shot's folder after editing that shot.
set -u
cd "$(dirname "$0")/../.."
for s in elgandal nagunur rekurthi college busstand circle dam ujwala bridge; do
 last=144; [ $s = bridge ] && last=288
 blender -b --factory-startup --python-exit-code 1 -P production/shots/reel.py -- $s 1080 12 1 $last 1 renders/reel/$s >cache/reel-$s.log 2>&1 || { echo FAIL $s; exit 1; }
 echo "done $s"
done
