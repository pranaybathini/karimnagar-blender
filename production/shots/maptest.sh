#!/bin/bash
cd "$(dirname "$0")/../.."
rm -rf renders/maptest
blender -b --factory-startup --python-exit-code 1 -P production/shots/mapfilm.py -- 360 8 ${1:-1,120,288,432,576,720,864,1008,1152,1296,1440,1584,1632,1728} 0 1 renders/maptest > cache/map.log 2>&1 || grep -B12 -m3 Error cache/map.log | tail -25
grep -E 'OBJECTS|FRAME' cache/map.log
ffmpeg -v error -y -pattern_type glob -i 'renders/maptest/[0-9]*.png' -vf tile=7x2 -frames:v 1 renders/maptest/sheet.png
