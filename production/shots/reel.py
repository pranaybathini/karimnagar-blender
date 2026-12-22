"""Vertical reel shots. Every shot is 144 frames (eight beats at 80 bpm).
blender -b --factory-startup -P production/shots/reel.py -- shot width samples start end step folder"""
import bpy as b,sys,os,random,time,math,bmesh
from mathutils import noise,Vector
from math import sin,cos,tau,pi,sqrt
from pathlib import Path
shot,width,samples,start,end,step,folder=sys.argv[sys.argv.index('--')+1:]
LIBRARY_ONLY=True
sys.path.insert(0,os.path.abspath('production'))
if shot=='bridge':
 b.ops.wm.open_mainfile(filepath=os.path.abspath('cache/Manair.blend'))
 from mathutils import Vector
else:
 exec(open('production/shots/temples.py').read())

def grp(start,drop=30,length=30,p=None):
 """Rise into place with a small overshoot."""
 e=obj('g',(0,0,0),None,p)
 for f,z in [(1,-drop),(start,-drop),(start+length-8,drop*.025),(start+length,0)]:
  e.location.z=z;e.keyframe_insert('location',index=2,frame=f)
 return e
def pop(x,y,z,start,length=16):
 e=obj('pop',(x,y,z))
 for f,v in [(1,0),(start,0),(start+length-6,1.18),(start+length,1)]:
  e.scale=(v,v,v);e.keyframe_insert('scale',frame=f)
 return e
def move(o,frames):
 for f,p in frames:o.location=p;o.keyframe_insert('location',frame=f)
def base(w,d,m=None,y=0):
 block(wood,0,y,-3.4,w+5,d+5,1.6,edge=.6);block(m or soil,0,y,-1.8,w,d,1.8,edge=.5)
def tree(x,y,start,r=1.8,z=0):
 e=pop(x,y,z,start)
 rod(wood,(0,0,0),(0,0,r*1.3),r*.14,e)
 for dx,dy,dz,k in [(0,0,1.9,1),(.6,.2,1.4,.65),(-.55,-.3,1.5,.7),(.1,-.5,2.5,.55)]:
  part(leaf,(dx*r,dy*r,dz*r),(r*k*.8,r*k*.55,r*k*1.3),e,8,r*k*.22)
def extra():
 global sand,stone2,clay,cream,yellow,green,glass,black,water,foam,granite_big,tar,wire,iron
 wire=material('Drawn silver',(.52,.47,.33),(.98,.94,.82),.47,.28,1,.01)
 iron=material('Patina',(.014,.02,.022),(.075,.12,.105),.65,.4,1,.03)
 sand=material('Sand',(.3,.19,.09),(.55,.4,.21),0,.9,.6,.08)
 stone2=material('Fort stone',(.06,.05,.04),(.25,.2,.14),0,.85,.7,.25)
 granite_big=material('Dome granite',(.08,.045,.028),(.33,.2,.12),0,.75,.16,.6,(1,1,.2))
 clay=material('Terracotta',(.3,.07,.03),(.5,.14,.06),0,.7,1,.03)
 cream=material('Cream plaster',(.62,.47,.26),(.82,.68,.42),0,.65,1,.02)
 yellow=material('Lamp glow',(1,.55,.12),(1,.7,.25),0,.4,1,.01)
 green=material('Bus green',(.01,.14,.07),(.02,.25,.12),.2,.35,1,.01)
 glass=material('Window glass',(.01,.025,.04),(.03,.07,.1),.5,.15,1,.005)
 black=material('Rubber',(.004,.004,.004),(.015,.015,.015),0,.6,1,.01)
 tar=material('Tar',(.012,.013,.014),(.04,.04,.042),0,.8,2,.02)
 water=material('Reservoir',(.004,.045,.06),(.015,.16,.18),.35,.16,.35,.22,(.5,1.5,1))
 foam=material('Foam',(.55,.68,.7),(.85,.9,.9),0,.5,1.8,.5)
 p=yellow.node_tree.nodes.get('Principled BSDF')
 p.inputs['Emission Color'].default_value=(1,.55,.15,1);p.inputs['Emission Strength'].default_value=4

def elgandal():
 base(84,66)
 def dome(x,y,w,d,h,start):
  g=grp(start,h+8,38)
  bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=6,radius=1)
  for v in bm.verts:
   n=v.co.copy();k=1+.13*noise.noise(n*2.2+Vector((x,y,0)))+.035*noise.noise(Vector((n.x*11,n.y*11,n.z*2)))
   # Squared-off shoulders give the sheer granite faces.
   v.co=Vector((math.copysign(abs(n.x)**.8,n.x)*w/2*k,math.copysign(abs(n.y)**.8,n.y)*d/2*k,max(-.05,math.copysign(abs(n.z)**.55,n.z))*h*k))
  for f_ in bm.faces:f_.smooth=True
  m=b.data.meshes.new('Dome');bm.to_mesh(m);bm.free();m.materials.append(granite_big)
  obj('Dome',(x,y,0),m,g)
 dome(-14,4,30,24,27,1);dome(15,6,28,24,32,8);dome(0,12,30,20,16,4)
 for i in range(150):
  a=random.uniform(0,tau);r=random.uniform(.7,1.05)
  o=part(rock,(cos(a)*r*34,6+sin(a)*r*19,.3),(2,1.4,2.6),None,7,.45);o.rotation_euler=(random.random(),random.random(),a)
 def wall(x0,x1,y,z,h,start,drop):
  g=grp(start,drop,26)
  n=int(abs(x1-x0)/1.6)
  for i in range(n):
   x=x0+(x1-x0)*(i+.5)/n
   block(stone2,x,y,z,1.68,2,h,g,.14)
   if i%2==0:block(stone2,x,y,z+h,1,1.8,1.1,g,.2)
  for x in [x0,x1]:part(stone2,(x,y,z+h*.65),(2.3,1.9,h*1.3),g,10,.2)
 wall(-36,36,-22,0,5,30,9);wall(-27,27,-13,0,8,40,14)
 g=grp(52,16)
 block(stone2,15,5,30.6,13,10,4.4,g,.4)
 for i in range(9):block(stone2,9.4+i*1.4,.2,35,.8,.8,1,g,.15)
 g=grp(66,18)
 block(stone2,-14,3,26,13,9,2.4,g,.3);block(cream,-14,3,28.4,11,6,4.2,g,.2)
 for x in [-18,-15.3,-12.6,-10]:block(dark,x,-.05,28.6,1.5,.2,3,g)
 block(cream,-14,3,32.6,12,7,.6,g)
 for i,x in enumerate([-19.6,-14,-8.4]):
  g2=grp(78+i*7,22)
  z=28.4 if x!=-14 else 33
  y=.5 if x!=-14 else 5
  part(cream,(x,y,z+4),(.75,.55,8),g2,10,.1);part(cream,(x,y,z+8.4),(1.2,1.2,.5),g2,10,.1)
  part(cream,(x,y,z+9.4),(.9,.3,1.6),g2,12,.2);rod(gold,(x,y,z+10),(x,y,z+11.6),.09,g2)
 for i in range(70):
  x=random.uniform(-39,39);y=random.uniform(-31,-15)
  if abs(y+22)>2.4:tree(x,y,20+i//2,random.uniform(1.2,2.4))
 return dict(target=(0,0,17),frames=[(1,(-62,-168,30)),(144,(30,-148,66))],lens=62,sky=(.62,.52,.5),sun=(1,.66,.42))

def college():
 base(70,96,sand)
 g=grp(1,3,20)
 for i in range(72):
  a=tau*i/72;x=21*cos(a);y=-4+32*sin(a)
  if i%2==0:part(white,(x,y,.12),(.5,.5,.24),g,8)
 for k,r in enumerate([(14,22),(17.5,27)]):
  for i in range(90):
   a=tau*i/90;p=pop(r[0]*cos(a),-4+r[1]*sin(a),.1,8+i//4+k*5,9)
   block(white,0,0,0,.45,.45,.14,p,.03)
 p=pop(0,-4,0,30);block(clay,0,0,0,4.4,15,.3,p)
 for y in [-6.5,6.5]:
  for x in [-.7,0,.7]:rod(wire,(x,y,0),(x,y,2.6),.14,p)
  block(wire,0,y,2.6,1.9,.22,.18,p)
 # College block at the far end.
 g=grp(34,26,36)
 block(cream,0,39,0,40,9,11,g,.2);block(clay,0,39,11,42,10.4,.9,g);block(cream,0,36.5,0,10,6,15,g,.2);block(clay,0,36.5,15,11.4,7.2,.9,g)
 for i in range(14):
  x=-18.2+i*2.8
  if abs(x)<6:continue
  for z in [1.8,6.4]:block(glass,x,34.4,z,1.5,.3,2.8,g)
 for x in [-3,0,3]:
  for z in [1,6,10.4]:block(glass,x,33.4,z,1.6,.3,3,g)
 # Tiered stand, marquee stage and floodlights.
 for i in range(6):
  s_=grp(50+i*4,9,18);block(stone2 if i%2 else clay,-28-i*1.2,-4,0,1.5,40,1+i*.85,s_)
 g=grp(62,14)
 block(clay,27,-2,0,9,20,2,g)
 for y in [-11,-4,3,7.5]:
  for x in [23,31]:rod(wire,(x,y,2),(x,y,8),.18,g)
 block(yellow,27,-2,8,10,21,.3,g);block(clay,27,-2,8.3,10.6,21.6,.8,g)
 for i,(x,y) in enumerate([(-30,-40),(30,-40),(-30,28),(30,28)]):
  g=grp(70+i*5,24)
  rod(iron,(x,y,0),(x,y,17),.35,g);block(iron,x,y,16.6,4,.5,2.4,g)
  for k in [-1.3,0,1.3]:block(yellow,x+k,y-.35,17,.9,.2,1.4,g)
 for i in range(34):
  side=-1 if i%2 else 1
  tree(side*random.uniform(32.5,34),-45+i*2.7,44+i*2,random.uniform(1.5,2.3))
 for i in range(130):
  p=pop(random.uniform(-19,19),random.uniform(-30,24),0,76+i//3,10)
  m=random.choice([white,red,blue,cream]);part(m,(0,0,.65),(.32,.22,1.3),p,8);part(clay,(0,0,1.55),(.26,.26,.5),p,8,.1)
 return dict(target=(0,0,3),frames=[(1,(-40,-150,95)),(144,(22,-120,108))],lens=58,sky=(.45,.62,.9),sun=(1,.85,.66))

def bus(start,colour,x,y,path=None):
 e=obj('bus',(x,y,0))
 block(colour,0,0,1,3.6,11,3.4,e,.4);block(white,0,0,3.3,3.66,11.06,.25,e);block(white,0,0,4.4,3.3,10.4,.4,e,.2)
 for side in [-1,1]:
  for i in range(7):block(glass,side*1.8,-4.2+i*1.4,2.3,.1,1.05,1,e,.02)
  for dy in [-3.6,3.6]:part(black,(side*1.7,dy,.95),(.95,.95,.7),e,16,.1).rotation_euler.y=pi/2
 block(glass,0,-5.52,2.2,3,.1,1.4,e)
 for k in [-1.1,1.1]:block(yellow,k,-5.55,1.35,.55,.1,.4,e)
 move(e,path or [(1,(x,y-90,0)),(start,(x,y-90,0)),(start+26,(x,y+.8,0)),(start+32,(x,y,0))])
 return e
def busstand():
 base(66,96,tar)
 g=grp(1,24,34)
 block(cream,0,30,0,56,10,8,g,.2);block(clay,0,30,8,58,11.6,1,g);block(cream,0,28,9,14,5,3.4,g,.2)
 for i in range(19):block(glass,-25.2+i*2.8,24.9,1,1.8,.3,4.4,g)
 block(white,0,25.3,9.6,11,.3,2.2,g)
 g=grp(14,14,30)
 for i in range(9):
  x=-28+i*7
  block(stone2,x,16,0,.9,17,.45,g)
  for y in [9,23]:rod(wire,(x,y,0),(x,y,7),.2,g)
 block(red,0,17,7,59,16,.5,g);block(white,0,9,6.6,59.4,.4,1.3,g)
 for i in range(8):
  bus(30+i*9,[red,green,blue,red,green,red,blue,green][i],-24.5+i*7,14)
 bus(0,red,0,0,[(1,(-60,-28,0)),(144,(52,-28,0))]).rotation_euler.z=pi/2
 bus(0,green,0,0,[(1,(75,-37,0)),(144,(-40,-37,0))]).rotation_euler.z=-pi/2
 for i in range(30):block(white,-30+i*2.1,-32.5,.02,1.1,.25,.05)
 for i in range(120):
  p=pop(random.uniform(-28,28),random.uniform(3,6.5),0,50+i//2,10)
  m=random.choice([white,red,blue,cream,clay]);part(m,(0,0,.65),(.32,.22,1.3),p,8);part(clay,(0,0,1.55),(.26,.26,.5),p,8,.1)
 for i in range(14):tree(-31+i*4.8,42,40+i*3,2)
 return dict(target=(0,3,3),frames=[(1,(-58,-138,72)),(144,(40,-128,58))],lens=60,sky=(.5,.62,.85),sun=(1,.8,.6))

def shops(y_values,x,start):
 for i,y in enumerate(y_values):
  g=grp(start+i*4,16,24)
  h=random.uniform(5,11);m=random.choice([cream,white,clay,cream])
  block(m,x,y,0,8,7.4,h,g,.2);block(stone2,x,y,h,8.6,8,.6,g)
  side=-1 if x>0 else 1
  block(random.choice([red,blue,green,yellow]),x+side*4.3,y,3.1,.5,6.8,1.1,g)
  for k in [-2,0,2]:
   block(dark,x+side*4.02,y+k,0,.15,1.6,2.8,g)
   if h>7:block(glass,x+side*4.02,y+k,5,.15,1.2,1.8,g)
def circle():
 base(90,150,tar,y=25)
 for r,z,m,h in [(13,0,stone2,.7),(11,.7,soil,.3),(8,1,white,.8)]:part(m,(0,0,z+h/2),(r,r,h),None,48,.15)
 for i in range(20):
  a=tau*i/20;tree(9.6*cos(a),9.6*sin(a),6+i,.75,1)
 g=grp(10,20,30)
 block(white,0,0,1.8,7.6,7.6,9,g,.3);block(clay,0,0,10.8,8.6,8.6,.7,g,.15)
 for x,y,w,d in [(0,-3.85,2.8,.3),(-3.85,0,.3,2.8),(3.85,0,.3,2.8)]:block(dark,x,y,2,w,d,5.4,g)
 g=grp(28,22,30)
 block(cream,0,0,11.5,5.8,5.8,9,g,.25);block(clay,0,0,20.5,6.8,6.8,.6,g,.15)
 for x,y,w,d in [(0,-2.95,1.6,.2),(-2.95,0,.2,1.6),(2.95,0,.2,1.6)]:block(dark,x,y,12.5,w,d,5,g)
 g=grp(46,26,30)
 block(white,0,0,21.1,5.2,5.2,6.6,g,.25)
 hands=[]
 for face,(px,py,rz) in enumerate([(0,-2.75,0),(-2.75,0,-pi/2),(2.75,0,pi/2)]):
  e=obj('face',(px,py,24.4),None,g);e.rotation_euler.z=rz
  part(gold,(0,0,0),(2.15,2.15,.25),e,32).rotation_euler.x=pi/2
  part(white,(0,-.1,0),(1.85,1.85,.25),e,32).rotation_euler.x=pi/2
  for i in range(12):
   a=tau*i/12;part(black,(1.5*sin(a),-.27,1.5*cos(a)),(.16,.08,.16),e)
  for length,w,turns in [(1.45,.14,6),(1,.22,.5)]:
   h=obj('hand',(0,-.34,0),None,e);block(black,0,0,-.1,w,.08,length,h,.02)
   h.rotation_euler.y=0;h.keyframe_insert('rotation_euler',index=1,frame=1)
   h.rotation_euler.y=turns*tau;h.keyframe_insert('rotation_euler',index=1,frame=144)
 g=grp(62,18,28)
 block(clay,0,0,27.7,6.4,6.4,.6,g,.15)
 for x in [-2.4,2.4]:
  for y in [-2.4,2.4]:part(cream,(x,y,29),(.6,.3,2.4),g,10,.1)
 part(clay,(0,0,29.6),(2.9,2.3,2.4),g,8,.2);part(clay,(0,0,31.8),(2.3,.3,2.2),g,16,.3);rod(gold,(0,0,32.6),(0,0,35.6),.14,g)
 ys=[-34,-25,-16,16,25,34,43,52,61,70,79]
 shops(ys,-24,1);shops(ys,24,4)
 # Kaman: one broad pointed arch under a square parapet with turrets.
 g=grp(68,30,34);Y=58
 for side in [-1,1]:
  block(cream,side*11,Y,0,6.5,5,17,g,.3);block(white,side*11,Y-2.6,2,3.4,.4,10,g,.2);block(dark,side*11,Y-2.85,3,1.8,.2,6,g)
 for i in range(33):
  u=-1+2*i/32;x=u*7.9;z=8+8.2*(1-abs(u)**1.8)
  block(cream,x,Y,z,.62,5,19.5-z,g,.02);block(white,x,Y-2.6,z,.72,.5,1,g,.05)
 block(white,0,Y,18.8,30,6,1.1,g,.15);block(cream,0,Y,19.9,28,4.6,4,g,.2);block(white,0,Y,23.9,30,6,.9,g,.15)
 for x in [-13,-6.5,0,6.5,13]:
  part(cream,(x,Y,26.3),(.9,.9,3),g,8,.1);part(white,(x,Y,28.6),(1.1,.15,1.8),g,12,.2)
 for i,(cm,r,sp) in enumerate([(red,17,0),(yellow,18.5,.3),(blue,17,.55),(green,18.5,.8)]):
  e=obj('car',(0,0,0))
  block(cm,r,0,.6,2,4,1.4,e,.4);block(glass,r,0,1.9,1.8,2,1,e,.3)
  e.rotation_euler.z=sp*tau;e.keyframe_insert('rotation_euler',index=2,frame=1)
  e.rotation_euler.z=sp*tau+tau*.6;e.keyframe_insert('rotation_euler',index=2,frame=144)
 return dict(target=None,frames=[(1,(-46,-112,30),(0,0,17)),(62,(8,-120,42),(0,2,19)),(144,(20,-72,44),(0,45,13))],lens=50,sky=(.85,.55,.42),sun=(1,.6,.36))

def dam():
 base(120,110,water)
 block(water,0,28,-.6,118,52,3.2,edge=.1)
 g=grp(1,14,26)
 for side in [-1,1]:
  for i in range(8):block(sand if i<6 else stone2,side*46,0,i*1.25,27,19-i*1.7,1.25,g,.2)
  block(tar,side*46,0,10,27,6,.4,g)
 for i in range(8):
  x=-28.7+i*8.2
  p=grp(8+i*3,18,24)
  block(stone2,x,0,0,1.9,13,13,p,.3);block(white,x,-1,13,1.9,7,3,p,.2)
 g=grp(34,20,28)
 block(white,0,0,13.4,61,7,.8,g);block(cream,0,1.5,16,59,3,2.6,g,.2);block(clay,0,1.5,18.6,60,4,.5,g)
 for z in [14.2,15.2]:rod(wire,(-30,-3.4,z),(30,-3.4,z),.14,g)
 for i in range(22):block(glass,-27+i*2.6,-.05,16.6,1.2,.15,1.4,g)
 for i in range(7):
  x=-24.6+i*8.2;t=62+i*5
  gate=obj('gate',(x,.5,0))
  block(red,0,0,0,6.3,1,11,gate,.15)
  for z in [2,5,8]:block(iron,0,-.65,z,6.3,.4,.5,gate)
  move(gate,[(1,(x,.5,0)),(t,(x,.5,0)),(t+22,(x,.5,6.5))])
  for k in [-2,2]:rod(iron,(x+k,.5,11),(x+k,.5,18),.16)
  # Spill jet: a falling sheet of overlapping beads grows downstream.
  jet=obj('jet',(x,-.5,0))
  for f,v in [(1,0),(t+6,0),(t+30,1)]:
   jet.scale=(1 if v else 0,v,1 if v else 0);jet.keyframe_insert('scale',frame=f)
  for j in range(150):
   u=random.random();o=part(foam,(random.uniform(-2.7,2.7),-u*19,max(.2,6.4*(1-u*1.7)**2 if u<.58 else .25)),(random.uniform(.3,.75),random.uniform(.3,.75),random.uniform(.5,1.1)),jet,8,.15)
 for i in range(520):
  p=pop(random.uniform(-33,33),-random.uniform(17,30)-random.random()**2*18,0,84+int(random.random()*40),12)
  part(foam,(0,0,.05),(random.uniform(.2,.7),.05,.2),p,7)
 for side in [-1,1]:
  for i in range(70):
   o=part(rock,(side*random.uniform(33,58),-random.uniform(7,48),.5),(2,1.3,2.4),None,7,.4);o.rotation_euler=(random.random(),random.random(),random.random()*6)
  for i in range(16):tree(side*random.uniform(36,58),-random.uniform(14,50),10+i*3,random.uniform(1.4,2.2))
 return dict(target=(0,-4,7),frames=[(1,(-86,-128,52)),(144,(14,-138,48))],lens=58,sky=(.4,.6,.85),sun=(1,.82,.6))

def ujwala():
 base(80,104,leaf)
 block(water,0,32,0,78,38,.5)
 g=grp(1,4,20)
 for i in range(150):
  y=-52+i*.45;x=13*sin(y*.085)
  block(sand,x,y,0,7,.7,.35,g,.05)
 for i in range(150):
  x=random.uniform(-38,38);y=random.uniform(-50,10)
  if abs(x-13*sin(y*.085))<7 or (x+19)**2+(y+14)**2<130 or (x-20)**2+(y+18)**2<150:continue
  tree(x,y,8+int((y+50)*1.3),random.uniform(1.2,2.6))
 for i in range(520):
  x=random.uniform(-38,38);y=random.uniform(-50,11)
  if abs(x-13*sin(y*.085))<4.5:continue
  p=pop(x,y,0,24+int(random.random()*80),12);part(random.choice([red,yellow,white,clay]),(0,0,.45),(.35,.35,.5),p,6)
 p=pop(-19,-14,0,40,26)
 part(stone2,(0,0,.6),(9,9,1.2),p,8,.2)
 for i in range(8):
  a=tau*i/8;part(white,(7*cos(a),7*sin(a),4),(.5,.5,5.6),p,10,.1)
 part(clay,(0,0,7.6),(9.5,1.5,2.6),p,8,.2);part(clay,(0,0,9.6),(2,.2,1.6),p,8,.2)
 wheel=obj('wheel',(20,-18,13))
 for y in [-1.5,1.5]:
  for i in range(32):
   a=tau*i/32;c=tau*(i+1)/32;rod(wire,(11*cos(a),y,11*sin(a)),(11*cos(c),y,11*sin(c)),.25,wheel)
  for i in range(8):
   a=tau*i/8;rod(red,(0,y,0),(11*cos(a),y,11*sin(a)),.18,wheel)
 for i in range(8):
  a=tau*i/8;car=obj('car',(11*cos(a),0,11*sin(a)),None,wheel)
  block([red,yellow,blue,white][i%4],0,0,-2,2.2,2.4,1.9,car,.4)
  car.rotation_euler.y=0;car.keyframe_insert('rotation_euler',index=1,frame=1);car.rotation_euler.y=-1.6;car.keyframe_insert('rotation_euler',index=1,frame=144)
 wheel.rotation_euler.y=0;wheel.keyframe_insert('rotation_euler',index=1,frame=1);wheel.rotation_euler.y=1.6;wheel.keyframe_insert('rotation_euler',index=1,frame=144)
 g=grp(30,26)
 for side in [-1,1]:rod(iron,(20+side*7,-21,0),(20,-19.8,13),.45,g);rod(iron,(20+side*7,-15,0),(20,-16.2,13),.45,g)
 for i in range(6):
  e=obj('boat',(0,0,0));x=-28+i*11;y=22+(i%3)*8
  part([red,yellow,blue][i%3],(0,0,.9),(1.5,2,1),e,10,.3).scale.x=2.2;block(white,0,0,1.4,2,1.4,1.1,e,.3)
  move(e,[(1,(x-7,y,0)),(144,(x+7,y+2,0))])
 return dict(target=(0,-8,5),frames=[(1,(-34,-150,62)),(144,(30,-122,70))],lens=58,sky=(.55,.68,.85),sun=(1,.78,.5))

def nagunur_shot():
 nagunur()
 for i in range(30):
  side=-1 if i%2 else 1;tree(side*random.uniform(24,29),random.uniform(-14,22),20+i*3,random.uniform(1.3,2.2))
 return dict(target=(0,0,9),frames=[(1,(-52,-112,26)),(144,(16,-118,40))],lens=62,sky=(.36,.55,.85),sun=(1,.8,.6))
def rekurthi_shot():
 rekurthi()
 return dict(target=None,frames=[(1,(-44,-128,22),(0,-6,8)),(144,(10,-142,62),(0,0,16))],lens=58,sky=(.75,.45,.5),sun=(1,.75,.55))

def setup(c):
 s=b.context.scene
 s.world=b.data.worlds.new('Sky');s.world.use_nodes=True
 bg=s.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(*c['sky'],1);bg.inputs[1].default_value=.65
 part(material('Backdrop',(.008,.018,.024),(.014,.032,.04),0,.85,.02,.01),(0,0,-4),(4000,4000,1))
 for kind,energy,colour,rot,angle in [('SUN',4.6,c['sun'],(.9,0,-.7),.06),('SUN',1.1,(.45,.62,1),(.7,0,2.2),.3)]:
  d=b.data.lights.new(kind,kind);d.energy=energy;d.color=colour;d.angle=angle
  obj('Sun',(0,0,60),d).rotation_euler=rot
 frames=[(f[0],f[1],f[2] if len(f)>2 else c['target']) for f in c['frames']]
 return frames,c['lens']

if shot=='bridge':
 s=b.context.scene
 frames=[(1,(-232,-80,38),(-108,0,2)),(72,(-222,-118,58),(-110,0,18)),(144,(-205,-135,66),(-106,0,17)),(288,(-300,-230,150),(-40,0,5))]
 lens=50
 cam=s.camera;cam.animation_data_clear();cam.data.animation_data_clear();cam.data.dof.use_dof=False
else:
 s=b.context.scene
 extra()
 frames,lens=setup(globals()[{'nagunur':'nagunur_shot','rekurthi':'rekurthi_shot'}.get(shot,shot)]())
 cam=s.camera=obj('Camera',(0,0,0),b.data.cameras.new('Lens'))
 cam.data.dof.use_dof=True;cam.data.dof.aperture_fstop=.16
# Portrait framing: the sensor's long side is vertical, lens sets the field.
cam.data.sensor_fit='VERTICAL';cam.data.sensor_height=36;cam.data.lens=lens*.86;cam.data.clip_end=20000
def steeper(p,t):
 v=Vector(p)-Vector(t);flat=math.hypot(v.x,v.y);e=max(math.atan2(v.z,flat)+.16,.48);r=v.length
 return Vector(t)+Vector((v.x/flat*r*math.cos(e),v.y/flat*r*math.cos(e),r*math.sin(e)))
for f,p,t in frames:
 p=steeper(p,t)
 cam.location=p;cam.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
 cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f)
 if cam.data.dof.use_dof:
  cam.data.dof.focus_distance=(Vector(t)-Vector(p)).length-4;cam.data.dof.keyframe_insert('focus_distance',frame=f)
s.view_settings.look='AgX - Medium High Contrast'
s.render.engine='CYCLES'
pref=b.context.preferences.addons['cycles'].preferences
pref.compute_device_type='METAL';pref.refresh_devices()
for d in pref.devices:d.use=d.type=='METAL'
s.cycles.device='GPU';s.cycles.samples=int(samples);s.cycles.use_denoising=True;s.cycles.max_bounces=4
s.render.use_persistent_data=True
s.render.resolution_percentage=100;s.render.resolution_x=int(width);s.render.resolution_y=int(width)*16//9
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
out=Path(folder).resolve();out.mkdir(parents=True,exist_ok=True)
for i in range(int(start),int(end)+1,int(step)):
 f=out/f'{i:04}.png'
 if f.exists():continue
 s.frame_set(i);t=time.monotonic();s.render.filepath=str(out/'partial.png');b.ops.render.render(write_still=True);(out/'partial.png').replace(f)
 print('FRAME',i,round(time.monotonic()-t,2),flush=True)
