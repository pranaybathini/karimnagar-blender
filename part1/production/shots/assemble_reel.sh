#!/bin/bash
set -eu
cd "$(dirname "$0")/../.."
lang=${1:?usage: assemble_reel.sh en|te}
out=renders/Karimnagar-Reel-$([ $lang = te ] && echo Telugu || echo English).mp4
work=renders/reelwork; mkdir -p $work
swift production/shots/titles.swift $work $lang
cache/audioenv/bin/python audio/reel_score.py
: > $work/list.txt
for n in $(seq 1 1728); do
 f=renders/map/$(printf %04d $n).png; test -s $f || { echo missing $f; exit 1; }
 echo "file '../map/$(printf %04d $n).png'" >> $work/list.txt
done
inputs=(-r 24 -f concat -safe 0 -i $work/list.txt -i renders/Reel.wav)
filter="[0:v]setpts=N/24/TB[v0]"; last=v0; k=2
overlay() { # card start end
 inputs+=(-loop 1 -framerate 24 -t 72 -i $work/$1.png)
 filter+=";[$k:v]format=rgba,fade=t=in:st=$2:d=0.4:alpha=1,fade=t=out:st=$(echo "$3-0.4"|bc):d=0.4:alpha=1[c$k];[$last][c$k]overlay=enable='between(t,$2,$3)'[v$k]"
 last=v$k; k=$((k+1))
}
overlay title 0.3 5.6
# Location tags: one per stop, shown while the camera is there (6 s apart).
for i in $(seq 0 9); do overlay place$i $((8+6*i)).3 $((11+6*i)).8; done
overlay end 67.3 72
ffmpeg -v error -y "${inputs[@]}" -filter_complex "$filter" -map "[$last]" -map 1:a -t 72 -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart $out
ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames:format=duration,size -of compact $out
