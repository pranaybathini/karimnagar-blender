import sys,json,time,urllib.request,urllib.parse
B='17.98,78.90,18.70,79.70';k=sys.argv[1]
Q={'border':f'relation["boundary"="administrative"]["name"~"^Karimnagar( district)?$",i]["admin_level"~"^[45]$"]({B});out geom;',
 'roads':f'way["highway"~"^(motorway|trunk|primary|secondary)$"]({B});out geom;',
 'cityroads':'way["highway"~"^(tertiary|residential|unclassified)$"](18.38,79.00,18.49,79.17);out geom;',
 'water':f'(way["natural"="water"]({B});relation["natural"="water"]({B}););out geom;'}
for h in ('overpass-api.de','overpass.private.coffee','maps.mail.ru/osm/tools/overpass','overpass-api.de'):
    try:
        d=urllib.request.urlopen(urllib.request.Request(f'https://{h}/api/interpreter',data=urllib.parse.urlencode({'data':'[out:json][timeout:80];'+Q[k]}).encode(),headers={'User-Agent':'map-study/1.0'}),timeout=85).read();j=json.loads(d)
        if j['elements']:open(k+'.json','wb').write(d);print(k,h,len(d),len(j['elements']),[e.get('tags',{}).get('name') for e in j['elements']][:3]);break
        print(k,h,'empty')
    except Exception as e:print(k,h,e);time.sleep(4)
