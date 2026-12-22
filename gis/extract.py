"""Recoverable OSM and DEM import. Primary output uses local metres."""
import argparse
import csv
import json
import math
import shutil
import urllib.request
from pathlib import Path

BASE = Path(__file__).resolve().parent
CACHE = BASE / 'cache'
EXTENTS = {'bridge': (79.145, 18.414, 79.161, 18.428),
           'city': (79.018, 18.372, 79.188, 18.487)}
with (BASE / 'anchors.csv').open() as file:
    ANCHORS = list(csv.DictReader(file))
LON, LAT = map(float, (ANCHORS[0]['longitude'], ANCHORS[0]['latitude']))
CRS = f'+proj=aeqd +lat_0={LAT} +lon_0={LON} +datum=WGS84 +units=m +type=crs'
TAGS = dict(building=True, highway=True, waterway=True, natural=['water','wood','wetland'],
            water=True, landuse=['reservoir','residential','commercial','forest','industrial'],
            bridge=True, man_made=['bridge','tower'], leisure=['garden','park','stadium'],
            historic=True, tourism=True, amenity=['place_of_worship','marketplace'],
            boundary='administrative', place=True)


def local_preview(lon, lat):
    """First-order WGS84 tangent approximation, only for offline scouting."""
    phi = math.radians(LAT)
    e2 = 0.00669437999014
    d = 1 - e2 * math.sin(phi)**2
    return (6378137 * math.cos(phi) * math.radians(lon-LON) / math.sqrt(d),
            6378137 * (1-e2) * math.radians(lat-LAT) / d**1.5)


def axis(a, b):
    return math.degrees(math.atan2(b[0] - a[0], b[1] - a[1])) % 180


def osm(bounds, folder):
    import osmnx as ox
    from shapely.geometry import Point, box, mapping
    ox.settings.cache_folder = CACHE / 'overpass'
    ox.settings.use_cache = True
    ox.settings.requests_timeout = 240
    data = ox.features_from_bbox(bounds, TAGS).reset_index()
    data = data.clip(box(*bounds)).to_crs(CRS)
    fields = set(TAGS) | {'id','element','name','name:te','height','building:levels',
                          'lanes','width','layer','ref','admin_level','religion','surface'}
    keys = sorted(fields.intersection(data.columns))
    candidates = []
    out = folder / 'features.jsonl'
    tmp = out.with_suffix('.part')
    with tmp.open('w') as stream:
        for row in data[keys + ['geometry']].itertuples(index=False, name=None):
            geom = row[-1]
            attrs = {k:str(v) for k,v in zip(keys,row) if str(v) not in {'nan','<NA>','None',''}}
            print(json.dumps(dict(tags=attrs,geometry=mapping(geom)), ensure_ascii=False, allow_nan=False), file=stream)
            if geom.geom_type != 'LineString' or attrs.get('bridge','no') == 'no' or 'highway' not in attrs:
                continue
            distance = geom.distance(Point(0,0))
            if distance < 400:
                candidates.append(dict(tags=attrs,distance_m=distance,length_m=geom.length,
                                      axis_deg=axis(geom.coords[0],geom.coords[-1])))
    tmp.replace(out)
    candidates.sort(key=lambda item:item['distance_m'])
    (folder / 'bridge_candidates.json').write_text(json.dumps(candidates, indent=2, ensure_ascii=False))
    print(len(data), 'features, bridge candidates', candidates[:4])


def dem(bounds, folder):
    import rasterio
    from rasterio.warp import transform_bounds, reproject, Resampling
    tile = 'Copernicus_DSM_COG_10_N18_00_E079_00_DEM'
    path = CACHE / (tile + '.tif')
    if not path.exists():
        url = f'https://copernicus-dem-30m.s3.amazonaws.com/{tile}/{tile}.tif'
        tmp = path.with_suffix('.part')
        with urllib.request.urlopen(url, timeout=180) as response, tmp.open('wb') as target:
            shutil.copyfileobj(response, target)
        with rasterio.open(tmp) as src:
            src.read(1)
        tmp.replace(path)
    x0,y0,x1,y1 = transform_bounds('EPSG:4326',CRS,*bounds)
    out = folder / 'terrain.tif'
    tmp = out.with_suffix('.part')
    with rasterio.open(path) as src, rasterio.open(
        tmp, 'w', driver='GTiff', count=1, width=math.ceil((x1-x0)/30), height=math.ceil((y1-y0)/30),
        transform=rasterio.transform.from_origin(x0,y1,30,30), crs=CRS, dtype='float32', nodata=-9999
    ) as dst:
        reproject(rasterio.band(src,1), rasterio.band(dst,1), resampling=Resampling.bilinear)
    tmp.replace(out)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=['scout','osm','dem'])
    parser.add_argument('--area',choices=EXTENTS,default='bridge')
    args = parser.parse_args()
    if args.mode == 'scout':
        for a in ANCHORS:
            print(a['name'], tuple(round(v,1) for v in local_preview(float(a['longitude']),float(a['latitude']))))
    else:
        target = CACHE / args.area
        target.mkdir(parents=True, exist_ok=True)
        bounds = EXTENTS[args.area]
        (target / 'frame.json').write_text(json.dumps(dict(bounds_wgs84=bounds,crs=CRS),indent=2))
        {'osm':osm,'dem':dem}[args.mode](bounds,target)
