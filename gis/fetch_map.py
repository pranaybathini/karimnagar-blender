"""Roads, water and named places for the city crop, straight from Overpass (stdlib only)."""
import json,sys,time,urllib.request,urllib.parse
from pathlib import Path
B='18.36,79.02,18.52,79.19'
Q={'roads':f'way["highway"~"^(motorway|trunk|primary|secondary|tertiary)$"]({B});',
   'water':f'(way["natural"="water"]({B});relation["natural"="water"]({B});way["waterway"~"river|canal|stream"]({B}););',
   'places':f'(nwr["name"]["amenity"~"place_of_worship|bus_station|college"]({B});nwr["name"]["leisure"]({B});nwr["name"]["historic"]({B});nwr["name"]["man_made"]({B});nwr["name"~"Kaman|Tower|Ujwala|Narasimha|Trikut|SRR",i]({B}););'}
out=Path(__file__).parent/'cache'
for key,q in Q.items():
    f=out/f'{key}.json'
    if f.exists():continue
    for host in ['overpass-api.de','overpass.private.coffee','maps.mail.ru/osm/tools/overpass','overpass-api.de']:
        try:
            req=urllib.request.Request(f'https://{host}/api/interpreter',data=urllib.parse.urlencode({'data':f'[out:json][timeout:120];{q}out geom;'}).encode(),headers={'User-Agent':'map-study/1.0'})
            d=urllib.request.urlopen(req,timeout=150).read();json.loads(d);f.write_bytes(d);print(key,'ok',host,len(d));break
        except Exception as e:print(key,host,e);time.sleep(15)
