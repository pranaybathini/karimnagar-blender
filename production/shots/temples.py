"""Miniature studies of two temples, modelled by eye from one photograph each.
blender -b --factory-startup -P production/shots/temples.py -- nagunur|rekurthi width samples out.png"""
import bpy as b,sys,os,random
from math import sin,cos,tau
sys.path.insert(0,os.path.abspath('production'))
from model import *
from surface import material
if not globals().get('LIBRARY_ONLY'):name,width,samples,out=sys.argv[sys.argv.index('--')+1:]
random.seed(7)
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene;s.frame_end=216;s.render.fps=24
grey=material('Temple granite',(.09,.095,.09),(.36,.34,.3),0,.72,1.3,.07)
dark=material('Shadow stone',(.004,.004,.004),(.012,.01,.008),0,.9,1,.02)
rose=material('Rose stone',(.14,.07,.065),(.32,.19,.17),0,.7,1.5,.06)
soil=material('Red earth',(.12,.045,.018),(.3,.14,.055),0,.95,.25,.3)
rock=material('Boulder',(.035,.035,.04),(.2,.18,.17),0,.85,.3,.5)
leaf=material('Scrub',(.006,.028,.006),(.04,.12,.02),0,.9,.6,.4)
white=material('Limewash',(.62,.64,.62),(.82,.81,.75),0,.6,1,.02)
blue=material('Blue trim',(.02,.1,.32),(.06,.2,.5),0,.5,1,.01)
red=material('Red door',(.2,.01,.008),(.38,.03,.015),0,.5,1,.01)
gold=material('Honey brass',(.24,.083,.018),(.94,.57,.16),.83,.26,1,.024)
wood=material('Walnut',(.04,.009,.004),(.42,.16,.05),.13,.37,.35,.065,(.14,2,3))
def group(label,start,drop=30):
 e=obj(label,(0,0,0))
 animate(e,'location',2,start,start+36,-drop,0)
 return e
def block(m,x,y,z,w,d,h,p=None,edge=.08):
 return part(m,(x,y,z+h/2),(w,d,h),p,edge=edge)
def nagunur():
 block(wood,0,4,-3.4,66,44,1.6,edge=.5);block(soil,0,4,-1.8,62,40,1.8,edge=.7)
 base=group('Plinth',1,8)
 # Stacked mouldings give the high plinth its banded shadow lines.
 def plinth(x,y,w,d):
  z=0
  for dw,h in [(2,.6),(1.2,.45),(1.7,.35),(.5,.7),(1.4,.35),(.8,.55)]:
   block(grey,x,y,z,w+dw,d+dw,h,base);z+=h
 plinth(0,1,20,13);plinth(-15.5,2,10,10);plinth(15.5,2,10,10);plinth(0,12,10,10)
 walls=group('Walls',30,12)
 for x,y in [(-15.5,2),(15.5,2),(0,12)]:
  block(grey,x,y,3,9,9,6.2,walls,.15)
  for k in range(-4,5):
   for dx,dy,w,d in [(k,-4.6,.45,.5),(k,4.6,.45,.5),(-4.6,k,.5,.45),(4.6,k,.5,.45)]:
    block(grey,x+dx,y+dy,3.2,w,d,5.6,walls)
    block(grey,x+dx,y+dy,8.2,w+.25,d+.25,.3,walls,.05)
  for z,w,h in [(9.2,10.4,.35),(9.55,9.8,.5),(10.05,10.6,.25)]:block(grey,x,y,z,w,w,h,walls)
 # Mandapa: dark interior, open porch, lathe-turned pillars.
 hall=group('Mandapa',54,14)
 block(dark,0,3,3,17,8,6,hall)
 for x,y in [(-9,-4),(-4,-5.6),(4,-5.6),(9,-4),(-7,-1.5),(7,-1.5)]:
  block(grey,x,y,3,1.35,1.35,1.1,hall)
  for z,r,h in [(4.1,.48,1.7),(5.8,.68,.35),(6.15,.42,1.1),(7.25,.72,.3),(7.55,.5,.7),(8.25,.8,.3)]:
   part(grey,(x,y,z+h/2),(r,r,h),hall,8,.05)
  block(grey,x,y,8.55,1.9,1.9,.45,hall)
 for x in [-6.8,6.8]:
  block(grey,x,-4.7,3,4.2,.6,1.5,hall);block(rose,x,-4.9,4.5,4.5,.9,.35,hall)
 block(grey,0,1,9,21,12,.7,hall,.2);block(grey,0,-4.6,9.6,11,4.4,.6,hall,.15)
 def crest(x,y,z,w,p):
  block(rose,x,y,z,w,.8,.9,p);block(rose,x,y,z+.9,w+.3,1,.25,p)
  n=int(w/1.7)
  for i in range(n):
   u=x-w/2+w*(i+.5)/n
   block(rose,u,y,z+1.15,.8,.7,.55,p,.18);part(rose,(u,y,z+1.95),(.34,.05,.5),p,8)
 crest(-7.6,-4.8,9.7,5.2,hall);crest(7.6,-4.8,9.7,5.2,hall);crest(0,-6.3,10.2,9.6,hall)
 block(rose,0,-6.3,11.6,3,.8,.9,hall);part(rose,(0,-6.3,13),(.7,.1,1),hall,8)
 # Two visible stepped towers, as photographed. The rear shrine stays flat.
 for side,start in [(-1,78),(1,88)]:
  for i in range(11):
   tier=group('Tier',start+i*5,26)
   w=9.4-i*.62;z=10.3+i*.78
   block(dark,side*15.5,2,z,w-.7,w-.7,.3,tier,.02)
   block(grey,side*15.5,2,z+.3,w,w,.48,tier,.12)
  cap=group('Cap',start+58,20)
  block(grey,side*15.5,2,18.9,2.2,2.2,.8,cap,.3);part(grey,(side*15.5,2,20.2),(1,.35,1),cap,12,.1)
 stair=group('Steps',42,10)
 for i in range(12):block(grey,0,-13.2+i*.6,0,6,.65,.3*(i+1),stair,.04)
 for x in [-3.5,3.5]:
  rod(grey,(x,-13.4,1),(x,-6.6,4.6),.38,stair)
  block(grey,x,-13.6,0,1.1,1.1,1.7,stair,.2)
 return (0,0,8),(-17,-66,27),52
def rekurthi():
 def height(x,y):
  r=((x/34)**2+(y/28)**2)**.5
  return 24*max(0,min(1,(1.15-r)/.93))
 block(wood,0,0,-3.2,92,80,1.8,edge=.6);block(soil,0,0,-1.4,88,76,1.4,edge=.4)
 def lump(m,x,y,z,size,p=None):
  o=part(m,(x,y,z),(size,size*.7,size*1.4),p,7,size*.18)
  o.rotation_euler=(random.uniform(-.5,.5),random.uniform(-.5,.5),random.uniform(0,6))
 hill=group('Hill',1,28)
 for i in range(2600):
  x=random.uniform(-40,40);y=random.uniform(-32,32);h=height(x,y)
  if h<=0:continue
  green=h<13 and random.random()<.7
  lump(leaf if green else rock,x,y,h-1,random.uniform(.9,2.1),hill)
 for i in range(12):block(rock,0,0,i*1.9,54-i*3.9,42-i*3.2,1.9,hill,1.5)
 # Switchback retaining walls on the near face.
 path=group('Walls',40,28)
 pts=[(-22,7),(14,11),(-16,15),(12,19),(-6,23)]
 for (x0,z0),(x1,z1) in zip(pts,pts[1:]):
  for i in range(30):
   u=i/30;x=x0+(x1-x0)*u;z=z0+(z1-z0)*u
   y=-28*max(0,(1.15-z*.93/24)**2-(x/34)**2)**.5-1.6
   block(rock,x,y+.8,z-1.6,1.5,2.4,1.6,path,.2)
   block(white,x,y,z,1.45,.35,.55,path,.04)
 temple=group('Temple',84,40)
 block(rock,1,0,22,18,12,2.2,temple,.6)
 block(white,2,0,24.2,13,8,6.4,temple)
 for z,w in [(24.2,13.4),(27.3,13.5),(30.4,13.8)]:block(blue,2,0,z,w,w-5,.28,temple,.03)
 for x in [-1.5,5.5]:block(red,x,-4.1,24.4,1.5,.2,2.6,temple,.02)
 for i in range(5):
  for z in [25,28.2]:
   if z<26 and i in [1,3]:continue
   block(blue,-2.8+i*2.4,-4.08,z,.8,.12,1.4,temple,.01)
 for i in range(14):block(white,-4.2+i*.95,-4,30.7,.35,.35,.8,temple,.04)
 for w,z,h in [(3.4,30.7,1.1),(2.6,31.8,.9),(1.8,32.7,.8)]:block(white,2,0,z,w,w,h,temple,.15)
 part(white,(2,0,34.1),(1,.3,1.2),temple,12,.1);rod(gold,(2,0,34.7),(2,0,36),.1,temple)
 for x in [-8,13]:rod(gold,(x,-2,23),(x,-2,33),.07,temple)
 town=group('Houses',20,8)
 for i in range(16):
  x=-36+i*4.6+random.uniform(-1,1);y=-34+random.uniform(-2,2);w=random.uniform(2.6,3.8);h=random.uniform(2,3.6)
  block(white,x,y,0,w,3,h,town);block(blue,x,y,h,w+.3,3.3,.35,town)
  block(dark,x,y-1.52,0,.7,.1,1.5,town,.01)
 return (0,-4,11),(-26,-146,56),58
if not globals().get('LIBRARY_ONLY'):
 target,pos,lens=globals()[name]()
 s.frame_set(216)
 s.world=b.data.worlds.new('Sky');s.world.use_nodes=True
 bg=s.world.node_tree.nodes.get('Background')
 bg.inputs[0].default_value=(.36,.55,.85,1) if name=='nagunur' else (.75,.45,.5,1);bg.inputs[1].default_value=.6
 floor=material('Backdrop',(.02,.04,.05),(.03,.06,.07),0,.8,.1,.01)
 part(floor,(0,0,-4),(3000,3000,1))
 sun=b.data.lights.new('Sun','SUN');sun.energy=4.5;sun.color=(1,.8,.6);sun.angle=.05
 obj('Sun',(0,0,50),sun).rotation_euler=(.85,0,-.65)
 cam=s.camera=obj('Camera',pos,b.data.cameras.new('Lens'))
 cam.data.lens=lens
 cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
 cam.data.dof.use_dof=True;cam.data.dof.aperture_fstop=.12
 cam.data.dof.focus_distance=(Vector(target)-cam.location).length-6
 s.view_settings.look='AgX - Medium High Contrast'
 b.ops.wm.save_as_mainfile(filepath=os.path.abspath(f'cache/{name}.blend'))
 s.render.engine='CYCLES'
 p=b.context.preferences.addons['cycles'].preferences
 p.compute_device_type='METAL';p.refresh_devices()
 for d in p.devices:d.use=d.type=='METAL'
 s.cycles.device='GPU';s.cycles.samples=int(samples);s.cycles.use_denoising=True
 s.render.resolution_x=int(width);s.render.resolution_y=int(width)*9//16
 s.render.filepath=os.path.abspath(out)
 b.ops.render.render(write_still=True)
