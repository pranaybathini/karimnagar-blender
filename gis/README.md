# Karimnagar location pass

## Checkpoint

Four published WGS84 control points have been transcribed in anchors.csv. These are approximate location pins. Neither the bridge midpoint nor any pylon location has been surveyed. The [Commons camera position](https://commons.wikimedia.org/wiki/File:Cablebridge.jpg) lies roughly 183 m north and 27 m west of the bridge pin. The line between them runs roughly 172° clockwise from north heading south. Treat that as a scouting hypothesis only. The camera may be off axis and the pin has no cited measurement.

The bridge crop covers about 1.69 × 1.55 km. The city crop covers about 18 × 12.7 km from west of the fort to beyond the eastern bank, including the dam and part of the reservoir. This is a compositional crop, not a municipal boundary. Verify clipped water polygons and boundaries separately before making a map. Elgandal Fort is linked to [OSM way 1152503883](https://www.openstreetmap.org/way/1152503883) in Wikidata.

## Reproduce from the gis directory

```sh
python3 extract.py scout
uv run --python 3.11 --with-requirements requirements.txt extract.py osm
uv run --python 3.11 --with-requirements requirements.txt extract.py dem
uv run --python 3.11 --with-requirements requirements.txt extract.py osm --area city
uv run --python 3.11 --with-requirements requirements.txt extract.py dem --area city
```

Only scout has been run successfully. The host could not resolve PyPI, Overpass or the Copernicus S3 bucket. No OSM geometry or elevations are claimed. The first command uses the standard library for approximate east and north offsets in metres.

OSMnx requests the union of the tags in extract.py via Overpass and caches HTTP responses under cache/overpass. Rasterio uses the single N18 E079 Copernicus GLO-30 tile. Preserve the cache for consistent reruns and archive it separately from Git. Output under cache/bridge or cache/city uses the same azimuthal equidistant projection centred on the bridge pin. +X is east and +Y north. Apply a single miniature scale to both vectors and terrain. Geographic degrees must never be fed directly into the Blender scene.

- frame.json stores the CRS and crop in west, south, east, north order.
- features.jsonl contains tagged geometries in local metres. Each row is a custom JSON object, not RFC 7946 GeoJSON. Preserve polygon holes and multipart geometry.
- bridge_candidates.json ranks nearby mapped bridge road segments by distance from the pin. Axes use clockwise bearings from north modulo 180°. Inspect both carriageways and join split ways before calculating abutments. Empty results require investigation.
- terrain.tif contains 30 m surface elevations, with -9999 indicating missing data. The DSM includes some buildings and trees. Mask the river and reservoir, inspect local water levels, and avoid duplicating city heights.

## Sources and credits

- Point sources are linked per row. Wikidata structured data is CC0. Wikipedia coordinates are factual location references only.
- For derived map imagery include © OpenStreetMap contributors and https://www.openstreetmap.org/copyright. Review ODbL obligations before distributing databases.
- [Copernicus DEM GLO-30](https://registry.opendata.aws/copernicus-dem/) is a surface model. Follow the linked licence and include its prescribed modified-product attribution before release.
- [OSMnx 2.0.6](https://pypi.org/project/osmnx/2.0.6/) is the Overpass client. Archive resolved dependency versions on the first successful networked run.
