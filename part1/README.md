# Part 1: Karimnagar from the fort to the bridge

A 72-second animated tour of Karimnagar, Telangana, from Elgandal Fort to the Manair Cable Bridge. Python scripts build a miniature city in Blender using OpenStreetMap roads and waterways. The two editions share the same animation and score, with location titles in English or Telugu.

**[Watch in English](renders/Karimnagar-Reel-English.mp4) · [తెలుగులో చూడండి](renders/Karimnagar-Reel-Telugu.mp4)**

Each MP4 is about 69 MiB, with vertical 1080 × 1920 video at 24 fps and AAC audio. If GitHub skips the preview, select **Download raw file**.

## Quick start

Render a single frame of the bridge to check your setup. This standalone scene runs offline and needs no map data or SoundFont.

The commands below were tested on Apple silicon with Blender 5.3.0. Make sure `blender` is on your shell's `PATH`.

```sh
git clone https://github.com/pranaybathini/karimnagar-blender.git
cd karimnagar-blender/part1
./run.sh cycles 640 8 1 1 1
```

Open `cache/Manair.blend` in Blender to inspect the scene. The first frame is saved as `renders/<revision>-cycles-640-8/0001.png`, where the revision is a hash of the scene scripts. Save manual edits under a different filename because the next build can replace the cached scene.

### Render the six-second bridge clip

Install Python 3 and FFmpeg with libx264 and AAC support, then run these commands from the `part1` folder.

```sh
./run.sh cycles 640 8 1 144 1
./assemble.sh
```

The renderer skips completed frames. The assembly script expects all 144 frames at the settings above, generates the soundtrack, and writes `renders/Manair.mp4`.

For custom previews, the arguments are `./run.sh ENGINE WIDTH SAMPLES FIRST LAST STEP`. Choose `cycles` or `eevee`, use a width divisible by 32, and include the last frame in the range. Eevee requires a compatible GPU.

## Rebuild the full tour

The full pipeline targets macOS. It uses Metal for rendering and Swift with AppKit for titles. Install the Xcode command line tools, Python 3.11, FFmpeg and FFprobe. The title cards use Didot, Avenir Next and Telugu Sangam MN.

1. Run the quick start above to build the bridge scene.
2. Download the [GeneralUser GS SoundFont](https://schristiancollins.com/generaluser.php) and save the extracted file as `cache/sf/GeneralUser-GS.sf2`. Create the `cache/sf` directory if needed.
3. Set up the score generator and fetch the city map from OpenStreetMap via Overpass.

   ```sh
   python3.11 -m venv cache/audioenv
   cache/audioenv/bin/python -m pip install numpy==2.4.6 tinysoundfont==0.3.7
   mkdir -p gis/cache
   python3 gis/fetch_map.py
   ```

4. Check that `gis/cache/roads.json` and `gis/cache/water.json` exist. If a request timed out, rerun the fetch command. It skips completed downloads.
5. Run the full render. Allow several gigabytes for intermediate frames. **This replaces both MP4s linked above.**

   ```sh
   bash production/shots/render_map.sh
   ```

The script renders 1,728 frames to `renders/map/` and writes progress to `cache/map-full.log`. Rerun it to resume an interrupted render. After changing the scene or map data, move the old frame directory aside so the renderer picks up your changes.

To update titles or music with the existing frames, run just the assembly step for the edition you need.

```sh
bash production/shots/assemble_reel.sh en
bash production/shots/assemble_reel.sh te
```

## Where to make changes

| Area | Files |
| --- | --- |
| City layout, landmarks and camera path | [Map animation](production/shots/mapfilm.py) and [landmark models](production/shots/reel.py) |
| Bridge geometry and materials | [Scene builder](production/build.py), [geometry helpers](production/model.py) and [surfaces](production/surface.py) |
| English and Telugu captions | [Title cards](production/shots/titles.swift) and [timing](production/shots/assemble_reel.sh) |
| Music | [Tour score](audio/reel_score.py) and [bridge score](audio/score.py) |
| Geographic data | [Map queries](gis/fetch_map.py) and [GIS notes](gis/README.md) |

## Contributing

For visual changes, include a before-and-after frame with the frame number and render settings in your pull request. For place names or geographic corrections, link the source you used. Keep generated frames, caches and unrelated video exports out of commits.

## Credits and licensing

Created by Pranay Bathini. The landmarks are artistic interpretations. Map features may change as OpenStreetMap is updated.

- Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), available under the Open Database License.
- Instrument sounds from GeneralUser GS by S. Christian Collins.

The source code and documentation are available under the [MIT License](../LICENSE). The rendered films are excluded from this license. Third-party materials retain their respective licenses.
