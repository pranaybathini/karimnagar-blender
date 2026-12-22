#!/bin/bash
# Resumable full render, then titles, music and encode. Delete renders/map after editing the scene.
set -eu
cd "$(dirname "$0")/../.."
blender -b --factory-startup --python-exit-code 1 -P production/shots/mapfilm.py -- 1080 10 1 1728 1 renders/map >cache/map-full.log 2>&1
for lang in en te; do bash production/shots/assemble_reel.sh $lang; done
