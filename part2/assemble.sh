#!/bin/bash
# assemble.sh FRAMES_DIR en|te OUT.mp4 [STEP]: put the reel together from FRAMES_DIR/PLACE/%04d.png
# STEP 2 means only every second frame was drawn. Frame counts match score.py.
set -eu
cd "$(dirname "$0")"; src=$(cd "$1"; pwd); lang=$2; out=$3; step=${4:-1}
work=$(mktemp -d "${TMPDIR:-/tmp}/reel2.XXXX"); mkdir $work/seq; n=0
add(){ local i k f d; for i in $(seq $2 $3); do k=$(( (i-1)/step*step+1 )); d=$src/$1; [ $1 = $map ] && [ -d $work/map ] && d=$work/map; f=$d/$(printf %04d $k).png; test -s "$f" || { echo "missing $f"; exit 1; }; n=$((n+1)); ln -s "$f" $work/seq/$(printf %05d $n).png; done; }
map=karimnagar_map
if [ -d "$src/map_names_$lang" ]; then   # lay the place names of this language over the clean map
 mkdir $work/map; ffmpeg -v error -y -start_number 1 -i "$src/$map/%04d.png" -start_number 1 -i "$src/map_names_$lang/%04d.png" -filter_complex "[0]format=gbrp[a];[1]format=gbrap[b];[a][b]overlay=format=gbrp" -start_number 1 $work/map/%04d.png; fi
places=(raikal ellandakunta deerpark ittower stadium court mahashakti university bavupet); lens=(144 144 216 144 144 144 144 144 144); hops=(36 36 24 24 24 24 24 24 96)
add $map 1 120; m=120; starts=(); cuts=()
for i in $(seq 0 8); do starts+=($n); cuts+=($n); add ${places[$i]} 1 ${lens[$i]}; cuts+=($n); add $map $((m+1)) $((m+hops[i])); m=$((m+hops[i])); done
echo frames $n; test $n -eq 1800
swift ./titles.swift $work $lang; cache/audioenv/bin/python score.py $work/score.wav >/dev/null
./print.sh $work/seq/%05d.png $work/graded.mp4 -c:v libx264 -preset fast -crf 10 -pix_fmt yuv420p
W=$(ffprobe -v error -show_entries stream=width -of csv=p=0 $work/graded.mp4)
in=(-i $work/graded.mp4 -i $work/score.wav); sec(){ awk "BEGIN{printf \"%.4f\",$1/24}"; }
# a warm flash hides each jump between the map and a place
e=0; for c in "${cuts[@]}"; do e="$e+between(n,$((c-2)),$((c+4)))*(1-abs(n-$c)/5)*.30"; done
flt="[0:v]eq=brightness='$e':eval=frame[v0]"; last=v0; k=2
over(){ in+=(-loop 1 -framerate 24 -t 75 -i $work/$1.png); flt+=";[$k:v]scale=$W:-1,format=rgba,fade=t=in:st=$2:d=0.35:alpha=1,fade=t=out:st=$(echo "$3-0.35"|bc):d=0.35:alpha=1[c$k];[$last][c$k]overlay=enable='between(t,$2,$3)'[v$k]"; last=v$k; k=$((k+1)); }
over hook 0.15 3.4
for i in $(seq 0 8); do over ${places[$i]} $(sec $((starts[i]+12))) $(sec $((starts[i]+lens[i]-4))); done
over end 72.0 75
ffmpeg -v error -y "${in[@]}" -filter_complex "$flt;[1:a]loudnorm=I=-14:TP=-1.2:LRA=11[a]" -map "[$last]" -map "[a]" -t 75 -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -c:a aac -ar 48000 -b:a 192k -movflags +faststart "$out"
ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames:format=duration,size -of compact "$out"; echo "work files: $work"
