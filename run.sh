#!/bin/bash
set -eu
cd "$(dirname "$0")"
mkdir -p cache renders
id=$(cat production/*.py | shasum | cut -c1-10)
if [[ ! -f cache/Manair.blend || "$(cat cache/version 2>/dev/null || true)" != "$id" ]]; then
 blender -b -t 10 --factory-startup --python-exit-code 1 -P production/build.py
 echo "$id" > cache/version
fi
blender -b cache/Manair.blend -t 10 --python-exit-code 1 -P production/render.py -- "$@" "renders/$id-$1-$2-$3"
