#!/bin/bash
# The print after the film: highlight glow, gentle contrast, a warm and cool split, soft corners and fine grain.
# print.sh IN OUT [output options]   IN is one picture or a numbered sequence such as dir/%04d.png
in=$1; out=$2; shift 2; seq=(); one=(-frames:v 1); case "$in" in *%*) seq=(-framerate 24 -start_number "${START:-1}"); one=();; esac
w=$(ffprobe -v error "${seq[@]}" -show_entries stream=width -of csv=p=0 "$in" | head -1)
ffmpeg -v error -y "${seq[@]}" -i "$in" -filter_complex "[0]format=gbrp,split[a][b];[b]curves=all='0/0 .62/0 1/1',gblur=sigma=$((w/40)):steps=3[g];[a][g]blend=all_mode=screen:all_opacity=.3,curves=all='0/0 .22/.175 .5/.51 .8/.83 1/.985',colorbalance=rs=-.02:bs=.035:rh=.03:bh=-.035,eq=saturation=1.05,vignette=angle=PI/6.2,noise=alls=3:allf=t" "${one[@]}" "$@" "$out"
