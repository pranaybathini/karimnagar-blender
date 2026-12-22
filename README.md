# KARIMNAGAR • The Land of Manair

A miniature tour of Karimnagar built in Blender. Watch the 72-second vertical reel in [English](renders/Karimnagar-Reel-English.mp4) or [Telugu](renders/Karimnagar-Reel-Telugu.mp4). Download the MP4 if GitHub does not show a preview.

See the [GIS notes](gis/README.md). The commands below reproduce the six-second bridge study. The full reel scripts are in `production/shots/`.

## Reproduce the bridge proof

Tested with Blender 5.3.0 (bundled Python), FFmpeg 9.1 with libx264, Python 3.9.6 (standard library), macOS arm64. Run from this directory with blender and ffmpeg on PATH. GIS dependencies are isolated in gis/requirements.txt. The optical study runs offline.

```sh
./run.sh cycles 640 8 1 144 1
./run.sh cycles 1920 48 144 144 1
./assemble.sh
```

Arguments are engine, pixel width, samples, first frame, last inclusive frame and stride. Use widths divisible by 32. The build script saves cache/Manair.blend with frame 136 active. Scrub frames 1–144 in camera view. The wrapper reuses that file while the production Python hash matches. Save manual changes under a separate name before changing code. Frames live in renders/<hash>-<engine>-<width>-<samples>. Existing PNGs are skipped and interrupted temporary writes are replaced. Run one writer per output directory. To invalidate a frame move it out of its folder. Timing CSV columns are frame, engine, width, samples, wall seconds and macOS process peak RSS in bytes. The assembly script checks all preview frames, synthesizes Drive.wav and encodes Manair.mp4. No generative footage, commercial samples or downloaded textures.

## Render gate

For an interactive Mac session with GPU access compare these on the same frames, recording image quality and time. CPU and Metal share the cycles output name so use a fresh sample count or move previous benchmarks aside. Check the printed device selection. Eevee requires an available GPU and separate reflection tuning.

```sh
./run.sh eevee 960 32 36 144 54
./run.sh cycles 960 32 36 144 54
```

Before a final sequence, review actual photographs, load the GIS crop, check wire aliasing and specular stability in motion, and test a short native-resolution run. A 72 s cut uses 1,728 frames. Estimate time using representative shots at target resolution and sample count. Keep sufficient disk space for all PNGs. Do not infer 4K throughput from a single preview.

## Scene conventions

Metres. Local X follows the road, Y spans the deck and Z is up. Origin at midspan roadway. The shot uses local coordinates without a GIS transform. The two pylon rigs share structure dimensions, with a 14-frame delay. Clockwork and silver inlay belong to the miniature. The water level, bank relief, lamps, pier details and cable attachment scheme are design studies. Model dimensions and procedural materials live in production/build.py and surface.py. Shared topology, keyed transforms and ring creation are in model.py. Camera and light rig live in camera.py. Render policy lives in render.py. The cue in audio/score.py uses synthesized plucked tones, beating sustained partials, pitch-swept drums and ratchet clicks. No claim of an authentic recorded regional ensemble.

## Credits

- Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), available under the ODbL.
- Instrument sounds: GeneralUser GS by S. Christian Collins.
