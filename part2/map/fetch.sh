#!/bin/bash
# Downloads the satellite pictures, terrain and OpenStreetMap lines for the opening map, then prepares them in cache/map.
# Needs uv (https://docs.astral.sh/uv/). Files that are already there are kept.
set -eu
here=$(cd "$(dirname "$0")"; pwd); mkdir -p "$here/../cache/map"; cd "$here/../cache/map"
get(){ [ -s "$1" ] || { curl -fsS -m 300 -A map-study/1.0 -o "$1.part" "$2"; mv "$1.part" "$1"; }; }
while IFS=$'\t' read -r n u; do get $n.jpg "$u"; done < "$here/pictures.tsv"
for t in N18_E079 N18_E078 N17_E079; do n=Copernicus_DSM_COG_10_${t%_*}_00_${t#*_}_00_DEM; get ${t/_/}.tif https://copernicus-dem-30m.s3.amazonaws.com/$n/$n.tif; done
for k in border roads cityroads water; do [ -s $k.json ] || python3 "$here/osm.py" $k; done
[ -s district.jpg ] || ffmpeg -v error -y -i d01.jpg -i d11.jpg -i d00.jpg -i d10.jpg -filter_complex "[0][1]hstack[a];[2][3]hstack[b];[a][b]vstack" -frames:v 1 -q:v 2 district.jpg
uv run -q --python 3.11 --with rasterio==1.4.3 --with pillow --with numpy python "$here/prep.py"
