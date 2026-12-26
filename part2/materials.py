"""Downloads the skies, surfaces and plants used by the scenes from Poly Haven (CC0) into cache/assets.
Run from part2/ with: python3 materials.py. Files that are already there are kept."""
import json,urllib.request,hashlib,os
from concurrent.futures import ThreadPoolExecutor
O='cache/assets/'
SKIES={'kloofendal_43d_clear_puresky':'2k','kloppenheim_06_puresky':'2k','qwantani_dusk_2_puresky':'2k','qwantani_sunrise_puresky':'2k','qwantani_sunset_puresky':'2k',
 'nature_reserve_forest':'4k','pretoria_gardens':'4k','spruit_sunrise':'4k','qwantani_night_puresky':'2k'}
SURFACES='aerial_rocks_02 cliff_side concrete_floor_worn_001 corrugated_iron_02 green_metal_rust interlocking_concrete_pavers leafy_grass red_dirt_mud_01 rock_face_03 rocky_gravel rusty_metal_02 sparse_grass white_rough_plaster withered_grass'.split()
MODELS='grass_bermuda_01 grass_medium_02 island_tree_02 jacaranda_tree namaqualand_boulder_02 namaqualand_boulder_05 pachira_aquatica_01 shrub_02 shrub_04 street_lamp_01'.split()
def raw(u):return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'blender-asset-fetch/1.0'}),timeout=180).read()
def files(a):return json.loads(raw('https://api.polyhaven.com/files/'+a))
def save(e,n):
    if os.path.exists(O+n):return 0
    d=raw(e['url']);assert hashlib.md5(d).hexdigest()==e['md5'],n
    os.makedirs(os.path.dirname(O+n),exist_ok=True);open(O+n,'wb').write(d);return 1
def sky(a):return save(files(a)['hdri'][SKIES[a]]['hdr'],{'qwantani_night_puresky':'night'}.get(a,a)+'.hdr')
def surface(a):f=files(a);return sum(save(f[m]['2k']['jpg'],f'{a}_{s}.jpg') for m,s in (('Diffuse','diff'),('Rough','rough'),('Displacement','disp')))
def model(a):
    b=files(a)['blend']['1k']['blend'];n=0
    for p,e in b.get('include',{}).items():
        assert '..' not in p and not p.startswith('/');n+=save(e,f'models/{a}/{p}')
    return n+save(b,f'models/{a}/{a}.blend')
if __name__=='__main__':
    jobs=[(sky,a) for a in SKIES]+[(surface,a) for a in SURFACES]+[(model,a) for a in MODELS]
    with ThreadPoolExecutor(6) as x:print('downloaded',sum(x.map(lambda j:j[0](j[1]),jobs)),'files')
