"""One continuous flight over a map of Karimnagar. Each place assembles as the camera arrives.
blender -b --factory-startup -P production/shots/mapfilm.py -- width samples start end step folder"""
import bpy as b,sys,os,json,math,random,time,bmesh
from math import sin,cos,tau,pi
from pathlib import Path
from mathutils import Vector,Matrix,noise,geometry
ARGS=sys.argv[sys.argv.index('--')+1:]
width,samples,start,end,step,folder=ARGS
# Reuse the scene builders without running the single-shot main program.
sys.argv=['blender','--','map','0','0','0','0','0','.']
src=open('production/shots/reel.py').read()
exec(src[:src.index('def setup(c):')])
extra()
width,samples,start,end,step,folder=ARGS
ORIGIN=(18.4195,79.1150);M=4.0   # one map unit is four metres
def xy(lat,lon):return ((lon-ORIGIN[1])*111320*cos(math.radians(ORIGIN[0]))/M,(lat-ORIGIN[0])*110700/M)

def shift_keys(objects,offset):
 for o in objects:
  ad=o.animation_data
  if not ad or not ad.action:continue
  for layer in ad.action.layers:
   for strip in layer.strips:
    for bag in strip.channelbags:
     for fc in bag.fcurves:
      for k in fc.keyframe_points:
       for c in (k.co,k.handle_left,k.handle_right):c.x+=offset
      fc.update()

def kaman():
 base(44,24)
 g=grp(20,30,34);Y=0
 for side in [-1,1]:
  block(cream,side*11,Y,0,6.5,5,17,g,.3);block(white,side*11,Y-2.6,2,3.4,.4,10,g,.2);block(dark,side*11,Y-2.85,3,1.8,.2,6,g)
 for i in range(33):
  u=-1+2*i/32;x=u*7.9;z=8+8.2*(1-abs(u)**1.8)
  block(cream,x,Y,z,.62,5,19.5-z,g,.02);block(white,x,Y-2.6,z,.72,.5,1,g,.05)
 block(white,0,Y,18.8,30,6,1.1,g,.15);block(cream,0,Y,19.9,28,4.6,4,g,.2);block(white,0,Y,23.9,30,6,.9,g,.15)
 for x in [-13,-6.5,0,6.5,13]:
  part(cream,(x,Y,26.3),(.9,.9,3),g,8,.1);part(white,(x,Y,28.6),(1.1,.15,1.8),g,12,.2)
 return dict(target=(0,0,13),frames=[(1,(-42,-96,34)),(144,(26,-88,40))],lens=58)

def tower_only():
 c=circle()
 # The arch has its own stop, so drop the one built behind the clock tower.
 return dict(target=(0,0,15),frames=[(1,(-52,-112,44)),(144,(34,-100,52))],lens=54)

def bridge():
 with b.data.libraries.load(os.path.abspath('cache/Manair.blend')) as (data,into):into.objects=list(data.objects)
 keep=[]
 for o in into.objects:
  names=[m.name for m in o.data.materials] if o.type=='MESH' else []
  if o.type in ('CAMERA','LIGHT') or 'Manair' in names or 'Bank' in names:continue
  b.context.collection.objects.link(o);keep.append(o)
 return dict(target=(-110,0,16),frames=[(1,(-232,-80,48)),(72,(-222,-118,64)),(144,(-205,-135,70))],lens=50,objects=keep)

def nagunur_stop():return nagunur_shot()
def rekurthi_stop():return rekurthi_shot()
# name, builder, latitude, longitude, scale, heading in degrees, caption index
STOPS=[('elgandal',elgandal,18.42052,79.04152,1.5,0),('rekurthi',rekurthi_stop,18.4655,79.0995,1.2,0),
 ('college',college,18.45276,79.11575,1.0,0),('nagunur',nagunur_stop,18.5058,79.1410,1.4,0),
 ('busstand',busstand,18.43256,79.12943,.85,0),('circle',tower_only,18.43400,79.13520,.9,0),
 ('kaman',kaman,18.42801,79.13525,1.3,0),('ujwala',ujwala,18.40509,79.12806,.95,0),
 ('dam',dam,18.39972,79.13111,1.0,0),('bridge',bridge,18.42035,79.15440,.5,-43)]
INTRO=144;SLOT=144;TRAVEL=48;LAST=1728

# circle() also builds the arch at y=58; remove those parts by tracking the group it adds last.
_src=src[src.index('def circle():'):src.index('def dam():')]
_src=_src[:_src.index(' # Kaman:')]+_src[_src.index(' for i,(cm,r,sp)'):]
exec(_src.replace('base(90,150,tar,y=25)','base(84,92,tar)').replace('ys=[-34,-25,-16,16,25,34,43,52,61,70,79]','ys=[-34,-25,-16,16,25,34]'))

shots=[];footprints=[]
for i,(name,build,la,lo,k,head) in enumerate(STOPS):
 arrive=INTRO+1+i*SLOT+TRAVEL
 before=set(b.data.objects)
 c=build()
 new=c.pop('objects',None) or [o for o in b.data.objects if o not in before]
 x,y=xy(la,lo);z=5.0 if name=='bridge' else 0
 anchor=obj('stop-'+name,(x,y,z));anchor.scale=(k,k,k);anchor.rotation_euler.z=math.radians(head)
 for o in new:
  if o.parent is None and o!=anchor:o.parent=anchor
 offset=arrive-(1 if name=='bridge' else 40)
 shift_keys(new,offset)
 if name=='busstand':
  for o in new:
   if o.name.startswith('bus') or (o.parent and o.parent.name.startswith('bus')):
    for f,h in [(1,True),(arrive-30,False)]:
     o.hide_render=h;o.keyframe_insert('hide_render',frame=f)
 if name=='bridge':
  # The telescoping shader hides geometry below the deck, which now sits at z.
  for m_ in b.data.materials:
   if m_.name.startswith('Rising'):
    for n in m_.node_tree.nodes:
     if n.type=='MATH':n.inputs[1].default_value=z
 rot=Matrix.Rotation(math.radians(head),3,'Z');base_=Vector((x,y,z))
 frames=[]
 for f in c['frames']:
  t=Vector(f[2] if len(f)>2 else c['target']);p=Vector(f[1])
  v=p-t;flat=math.hypot(v.x,v.y);e=max(math.atan2(v.z,flat)+.16,.48);r=v.length
  p=t+Vector((v.x/flat*r*cos(e),v.y/flat*r*cos(e),r*sin(e)))
  frames.append((f[0],base_+rot@p*k,base_+rot@t*k))
 shots.append(dict(name=name,arrive=arrive,frames=frames,lens=c['lens']*.86))
 footprints.append((x,y,(170 if name=='bridge' else 55*k)))

# ---- The map itself ----
ground=material('Map ground',(.045,.075,.035),(.14,.17,.075),0,.9,.012,.6)
river=material('Map water',(.006,.07,.11),(.02,.2,.25),.45,.14,.06,.5)
road=material('Road inlay',(.3,.17,.05),(.62,.42,.14),.7,.35,.5,.01)
lane=material('Road lane',(.12,.1,.07),(.24,.2,.14),.2,.6,.5,.01)
silver=material('Route silver',(.8,.75,.6),(1,.95,.8),.5,.25,1,.005)
pn=silver.node_tree.nodes.get('Principled BSDF');pn.inputs['Emission Color'].default_value=(1,.72,.35,1);pn.inputs['Emission Strength'].default_value=2.5
part(ground,(0,0,-4.5),(16000,16000,2))
part(ground,(0,0,-8),(60000,60000,2))   # keeps the map's edge out of the overview shots
def mesh_obj(name,verts,faces,mat):
 me=b.data.meshes.new(name);me.from_pydata(verts,[],faces);me.materials.append(mat);return obj(name,(0,0,0),me)
def rings(ways):
 ways=[list(w) for w in ways if len(w)>1];out=[]
 while ways:
  r=ways.pop(0)
  while r[0]!=r[-1]:
   for i,w in enumerate(ways):
    if w[0]==r[-1]:r+=w[1:];ways.pop(i);break
    if w[-1]==r[-1]:r+=w[::-1][1:];ways.pop(i);break
   else:break
  if len(r)>3:out.append(r)
 return out
def pts(g):return [xy(p['lat'],p['lon']) for p in g]
def polygon(loops,z):
 loops=[[Vector((x,y,0)) for x,y in (l[:-1] if l[0]==l[-1] else l)] for l in loops]
 flat=[v for l in loops for v in l]
 faces=geometry.tessellate_polygon(loops)
 faces=[f if (flat[f[1]]-flat[f[0]]).cross(flat[f[2]]-flat[f[0]]).z>0 else f[::-1] for f in faces]
 mesh_obj('Water',[(v.x,v.y,z) for v in flat],faces,river)
ribbons={}
def ribbon(path,w,z,mat):
 vs,fs=ribbons.setdefault(mat,([],[]))
 for (x0,y0),(x1,y1) in zip(path,path[1:]):
  dx,dy=x1-x0,y1-y0;L=math.hypot(dx,dy)
  if L<1e-3:continue
  ox,oy=-dy/L*w/2,dx/L*w/2;ex,ey=dx/L*w*.35,dy/L*w*.35;n=len(vs)
  vs.extend([(x0-ex-ox,y0-ey-oy,z),(x1+ex-ox,y1+ey-oy,z),(x1+ex+ox,y1+ey+oy,z),(x0-ex+ox,y0-ey+oy,z)])
  fs.append((n,n+1,n+2,n+3))
water_data=json.load(open('gis/cache/water.json'))['elements']
for e in water_data:
 t=e.get('tags',{})
 if e['type']=='relation':
  outer=rings([pts(m_['geometry']) for m_ in e['members'] if m_.get('role')=='outer' and m_.get('geometry')])
  inner=rings([pts(m_['geometry']) for m_ in e['members'] if m_.get('role')=='inner' and m_.get('geometry')])
  for o in outer:
   o=[tuple(p) for p in o]
   holes=[h for h in inner if geometry.intersect_point_tri_2d is not None and any(True for _ in [0]) and min(p[0] for p in o)<h[0][0]<max(p[0] for p in o) and min(p[1] for p in o)<h[0][1]<max(p[1] for p in o)]
   polygon([o]+holes,-3.3+random.random()*.02)
 elif t.get('natural')=='water':
  p=pts(e['geometry'])
  if len(p)>3 and p[0]==p[-1]:polygon([p],-3.27)
 else:
  w={'river':16,'canal':4}.get(t.get('waterway'),1.6)
  ribbon(pts(e['geometry']),w,-3.22,river)
road_paths=[]
for e in json.load(open('gis/cache/roads.json'))['elements']:
 kind=e['tags']['highway'];p=pts(e['geometry']);road_paths.append(p)
 major=kind in ('motorway','trunk','primary')
 ribbon(p,8 if major else 4.5,-3.05 if major else -3.1,road if major else lane)
for mat_,(vs,fs) in ribbons.items():mesh_obj('Lines',vs,fs,mat_)
# A patchwork of fields, under the water and roads.
crops=[material('Field '+str(i),c,tuple(v*1.35 for v in c),0,.95,.05,.3) for i,c in enumerate([(.07,.13,.03),(.17,.16,.05),(.2,.11,.05),(.04,.09,.03),(.11,.15,.07)])]
random.seed(5)
for gx in range(-2600,1900,95):
 for gy in range(-1200,2900,95):
  if random.random()<.66:
   o=part(random.choice(crops),(gx+random.uniform(-20,20),gy+random.uniform(-20,20),-3.6+random.random()*.06),(random.uniform(55,90),random.uniform(45,88),.2))
# Little houses and trees along the roads, kept clear of every stop.
roof=[material('Roof '+str(i),c,tuple(v*1.5 for v in c),0,.7,.3,.02) for i,c in enumerate([(.25,.07,.03),(.35,.3,.22),(.08,.14,.2),(.45,.42,.36)])]
def clear(x,y,pad=12):return all(math.hypot(x-a,y-c)>r+pad for a,c,r in footprints)
random.seed(11)
protos={}
def scatter(x,y):
 if random.random()<.7:
  i=random.randrange(4);h=random.choice([2.5,3.5,5])
  o=part(white if i%2 else cream,(x,y,-3.5+h/2),(3.4,3.4,h),None,0,.2)
  o.rotation_euler.z=random.random()
  part(roof[i],(x,y,-3.5+h+.35),(3.8,3.8,.7),None,0,.15).rotation_euler.z=o.rotation_euler.z
 else:part(leaf,(x,y,-.9),(2,1.4,5),None,7,.7)
count=0
for path in road_paths:
 for (x0,y0),(x1,y1) in zip(path,path[1:]):
  L=math.hypot(x1-x0,y1-y0)
  if L<1e-3:continue
  town=max(0,1-math.hypot(x0-xy(18.4386,79.1288)[0],y0-xy(18.4386,79.1288)[1])/1100)
  for _ in range(int(L/7*(.15+2.2*town)+random.random())):
   u=random.random();side=random.choice([-1,1])*random.uniform(5,34)
   x=x0+(x1-x0)*u-(y1-y0)/L*side;y=y0+(y1-y0)*u+(x1-x0)/L*side
   if count<9000 and clear(x,y):scatter(x,y);count+=1
for _ in range(12000):
 x=random.uniform(-2100,1300);y=random.uniform(-900,2500)
 if clear(x,y):part(leaf,(x,y,-1.6),(1.8,1.2,3.6),None,7,.6)
# A silver thread runs to each next stop just ahead of the camera.
for i in range(len(shots)-1):
 a=Vector((*footprints[i][:2],-2.6));c=Vector((*footprints[i+1][:2],-2.6))
 n=max(2,int((c-a).length/9));leave=INTRO+1+(i+1)*SLOT-8
 for j in range(n):
  p=a.lerp(c,(j+.15)/n);q=a.lerp(c,(j+.72)/n)
  if not (clear(p.x,p.y,-8) and clear(q.x,q.y,-8)):continue
  o=rod(silver,p,q,.8)
  for f,h in [(1,True),(leave+int(44*j/n),False)]:o.hide_render=h;o.keyframe_insert('hide_render',frame=f)

# Glowing markers so every stop can be found from high above.
for x,y,r in footprints:
 m_=ring(silver,0,-2.4,min(r,75)+26,13,1.2);m_.location=(x,y,-2.4)
 for f,h in [(1,False),(INTRO-10,True),(LAST-16,False)]:m_.hide_render=h;m_.keyframe_insert('hide_render',frame=f)
# ---- One camera for the whole film ----
def ease(u):return u*u*u*(u*(u*6-15)+10)
def along(shot,f):
 """Pose inside a stop, f counted from arrival; clamps to its first and last keys."""
 ks=shot['frames'];span=(SLOT-TRAVEL) if shot['name']!='bridge' else 190
 local=1+min(1,max(0,f/span))*(ks[-1][0]-1)
 for (f0,p0,t0),(f1,p1,t1) in zip(ks,ks[1:]):
  if local<=f1:
   u=(local-f0)/(f1-f0);return p0.lerp(p1,u),t0.lerp(t1,u)
 return ks[-1][1],ks[-1][2]
# Fit every stop inside the portrait frame, leaving room for the title.
def fit(tilt,margin):
 xs=[f[0] for f in footprints];ys=[f[1] for f in footprints]
 target=Vector(((min(xs)+max(xs))/2,(min(ys)+max(ys))/2,0));back=Vector(tilt).normalized()
 rot=(-back).to_track_quat('-Z','Y').to_matrix().inverted();d=1000
 while True:
  p=target+back*d
  seen=[rot@(Vector((x,y,0))-p) for x,y,_ in footprints]
  if all(abs(v.x/v.z)<18*9/16/32*margin and abs(v.y/v.z)<18/32*.66 for v in seen):return p,target+Vector((0,120,0))
  d+=50
wide=fit((-.08,-.55,.83),.84)
wide_end=fit((.1,-.6,.8),.86)
def fly(a,c,u,lift):
 e=ease(u);p=a[0].lerp(c[0],e);t=a[1].lerp(c[1],ease(min(1,u*1.25)))
 arc=sin(pi*e)*lift;p.z+=arc;p.y-=arc*.45
 return p,t
def pose(f):
 if f<=INTRO:
  first=along(shots[0],0)
  if f<=72:return wide[0].lerp(wide_end[0],(f-1)/71*.35),wide[1]
  return fly((wide[0].lerp(wide_end[0],.35),wide[1]),first,(f-72)/(INTRO-72+TRAVEL),0) if False else fly((wide[0].lerp(wide_end[0],.35),wide[1]),first,(f-72)/(INTRO-72+TRAVEL-1),0)
 i=min(len(shots)-1,(f-INTRO-1)//SLOT);s_=shots[i];since=f-s_['arrive']
 if since<0:
  if i==0:return fly((wide[0].lerp(wide_end[0],.35),wide[1]),along(s_,0),(f-72)/(INTRO-72+TRAVEL-1),0)
  a=along(shots[i-1],SLOT-TRAVEL);c=along(s_,0)
  dist=(c[1]-a[1]).length
  return fly(a,c,(since+TRAVEL)/TRAVEL,min(700,dist*.42))
 if s_['name']=='bridge' and since>190:
  return fly(along(s_,190),wide_end,(since-190)/(LAST-s_['arrive']-190),0)
 return along(s_,since)
cam=b.context.scene.camera=obj('Camera',(0,0,0),b.data.cameras.new('Lens'))
cam.data.sensor_fit='VERTICAL';cam.data.sensor_height=36;cam.data.clip_start=2;cam.data.clip_end=40000
for f in range(1,LAST+1):
 p,t=pose(f)
 cam.location=p;cam.rotation_euler=(t-p).to_track_quat('-Z','Y').to_euler('XYZ')
 cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f)
 i=max(0,min(len(shots)-1,(f-INTRO-1)//SLOT))
 near=max(0,min(1,1-((p-t).length-300)/900))
 cam.data.lens=32+(shots[i]['lens']-32)*near;cam.data.keyframe_insert('lens',frame=f)

s=b.context.scene;s.frame_end=LAST
s.world=b.data.worlds.new('Sky')
s.world.use_nodes=True
bg=s.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.45,.55,.8,1);bg.inputs[1].default_value=.7
for energy,colour,rot,angle in [(4.4,(1,.76,.54),(.9,0,-.7),.05),(1.1,(.45,.62,1),(.7,0,2.2),.3)]:
 l=b.data.lights.new('Sun','SUN');l.energy=energy;l.color=colour;l.angle=angle
 obj('Sun',(0,0,900),l).rotation_euler=rot
s.view_settings.look='AgX - Medium High Contrast'
s.render.engine='CYCLES'
pref=b.context.preferences.addons['cycles'].preferences
pref.compute_device_type='METAL';pref.refresh_devices()
for d in pref.devices:d.use=d.type=='METAL'
s.cycles.device='GPU';s.cycles.samples=int(samples);s.cycles.use_denoising=True;s.cycles.max_bounces=4
s.render.use_persistent_data=True
s.render.resolution_x=int(width);s.render.resolution_y=int(width)*16//9
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
print('OBJECTS',len(b.data.objects),'SCATTER',count)
out=Path(folder).resolve();out.mkdir(parents=True,exist_ok=True)
for i in [int(x) for x in start.split(',')] if ',' in start else range(int(start),int(end)+1,int(step)):
 f=out/f'{i:04}.png'
 if f.exists():continue
 s.frame_set(i);t=time.monotonic();s.render.filepath=str(out/'partial.png');b.ops.render.render(write_still=True);(out/'partial.png').replace(f)
 print('FRAME',i,round(time.monotonic()-t,2),flush=True)
