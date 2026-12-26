# Part 2: Karimnagar district, place by place

A 75-second vertical reel. It opens on a map of Karimnagar district and travels by real coordinates to nine places, each built up piece by piece: Raikal waterfalls, Ellandakunta Rama temple, Deer Park, IT Tower, Ambedkar Stadium, District Court, Mahashakti temple, Satavahana University and Bavupet granite. The Telugu and English editions share the same pictures and score.

The scripts were made for macOS on Apple silicon with Blender 5.3.0. Run every command from this folder.

## Set up

You need `blender` on your `PATH`, FFmpeg, Python 3.11, [uv](https://docs.astral.sh/uv/) and the Xcode command line tools.

1. Download the skies, surfaces and plants, then the map data.

   ```sh
   python3 materials.py
   map/fetch.sh
   ```

2. Download these four models from Sketchfab as GLB files (a free account is needed) and save them in `cache/assets/models/deer/` as `elk.glb`, `peacock.glb`, `emu.glb` and `tortoise.glb`. The links are under [Credits](#credits). Only the Deer Park needs them.
3. Download the [GeneralUser GS SoundFont](https://schristiancollins.com/generaluser.php), save it as `cache/sf/GeneralUser-GS.sf2` and set up the score generator.

   ```sh
   python3.11 -m venv cache/audioenv
   cache/audioenv/bin/python -m pip install numpy==2.4.6 tinysoundfont==0.3.7
   ```

## Render

Try one frame first. The arguments are width, samples, frames and output folder.

```sh
blender -b --factory-startup -P scenes/raikal.py -- 540 24 140 renders/test
```

Then render everything and put the videos together. The full render takes about three and a half hours on an M5 Pro. It keeps finished frames, so you can stop it and run it again. Run only one Blender render at a time.

```sh
./final.sh
./assemble.sh renders te renders/Karimnagar-Part2-Telugu.mp4
./assemble.sh renders en renders/Karimnagar-Part2-English.mp4
```

`./final.sh raikal court` renders just those places. After changing a scene, move its folders in `renders/` and `renders/raw/` aside so that it is drawn again.

## Where to make changes

| Area | Files |
| --- | --- |
| Opening map, route and names on the map | [karimnagar_map.py](scenes/karimnagar_map.py) |
| Each place | one file per place in [scenes](scenes) |
| Shared materials, light, mist and movement | [common.py](scenes/common.py) |
| Shared parts | [temple.py](scenes/temple.py), [campus.py](scenes/campus.py), [rocks.py](scenes/rocks.py), [chital.py](scenes/chital.py) (spotted deer), [zoo.py](scenes/zoo.py) |
| Captions and end card | [titles.swift](titles.swift) |
| Order, cuts and caption timing | [assemble.sh](assemble.sh) |
| Colour | [print.sh](print.sh) |
| Music | [score.py](score.py) |

The map is drawn without text. Its place names are separate see-through frames for each language, so a caption change needs only `assemble.sh`. To change a name on the map, move `renders/map_names_te` and that name's `cache/map/label-te-*.png` files aside, then run `./final.sh map_names_te`.

## Credits

- Map: © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) (ODbL). Satellite pictures: [Sentinel-2 cloudless 2016](https://s2maps.eu) by EOX IT Services GmbH, CC BY 4.0, contains modified Copernicus Sentinel data 2016. Terrain: Copernicus DEM GLO-30.
- [Realistic Animated Elk](https://sketchfab.com/3d-models/787834f9caa2474d9f1814b807c072d7) by WildMesh 3D, CC BY 4.0. Reshaped, recoloured and given fur to become a spotted deer.
- [Peacock](https://sketchfab.com/3d-models/77ebfe2aa4084e239bebb760bc848363) by cesarvonc, CC BY 4.0.
- [Emu animation](https://sketchfab.com/3d-models/2870bcd0f5414976a7c31b01d95ff8d0) by dinomaster, CC BY 4.0.
- [Tortoise](https://sketchfab.com/3d-models/031b140380654dedb3b18e7cdd8c190c) by dalez92, CC BY 4.0.
- Skies, surfaces and plants from [Poly Haven](https://polyhaven.com), CC0.
- Instrument sounds from GeneralUser GS by S. Christian Collins.

The places are artistic interpretations.
