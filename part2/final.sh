#!/bin/bash
# final.sh [PLACE...]: finished 1080x1920 frames into renders/PLACE. Done frames are kept, so it can be stopped and run again.
# Places are drawn at 810 px and enlarged, which looks the same and takes about 60% of the time; the map is drawn at full size for its thin lines.
# WIDTH=1080 SAMPLES=64 gives the slow, full-size version of the places.
cd "$(dirname "$0")"; W=${WIDTH:-810}; N=${SAMPLES:-24}
[ -x cache/sign ] || swiftc -O sign.swift -o cache/sign   # writes the map names
[ $# = 0 ] && set -- karimnagar_map raikal ellandakunta deerpark ittower stadium court mahashakti university bavupet map_names_te map_names_en
count(){ ls "$1" 2>/dev/null | grep -cE '^[0-9]{4}\.png$'; }
bad=0
for p in "$@"; do
 last=144; lang=; scene=$p; w=$W; case $p in karimnagar_map) last=432; w=1080;; map_names_*) last=432; lang="${p#map_names_} names"; scene=karimnagar_map; w=1080;; deerpark) last=216;; esac
 o=renders/$p; raw=$o; [ $w = 1080 ] || raw=renders/raw/$p; mkdir -p $o $raw
 n=$N; [ -z "$lang" ] || n=8
 for try in 1 2; do
  [ "$(count $raw)" = $last ] && break
  blender -b --factory-startup -P scenes/$scene.py -- $w $n 1-$last $raw $lang >> $o.log 2>&1
 done
 if [ $raw != $o ] && [ "$(count $raw)" = $last ]; then ffmpeg -v error -y -start_number 1 -i $raw/%04d.png -vf "scale=1080:1920:flags=lanczos,unsharp=5:5:0.5" -start_number 1 $o/%04d.png; fi
 echo "$(date '+%d %b %H:%M') $p $(count $o) of $last"; [ "$(count $o)" = $last ] || bad=1
done
exit $bad
