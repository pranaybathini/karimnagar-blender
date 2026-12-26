"""Ellandakunta Sita Rama temple in morning light: walls unfold, shrine and towers telescope up. 144 frames at 24 fps.
blender -b --factory-startup -P scenes/ellandakunta.py -- WIDTH SAMPLES FRAMES FOLDER"""
import sys,os
sys.path.insert(0,os.path.abspath('scenes'))
from common import *
bpy.ops.wm.read_factory_settings(use_empty=True)
from temple import *
width,samples,span,folder=sys.argv[sys.argv.index('--')+1:]
scene=bpy.context.scene;scene.render.fps=24;scene.frame_end=144;random.seed(12);R=random.uniform
grass=land('Meadow',(('sparse_grass',5,(.36,.62,.22)),('withered_grass',6,(.34,.50,.20))),.05);path=scanned('Path','concrete_floor_worn_001',6,bump=.01,local=False,tint=(2.3,2.0,1.7));dirt=scanned('Dirt','red_dirt_mud_01',5,bump=.04,local=False,tint=(1.2,1.1,1));crop=scanned('Crop','leafy_grass',4,bump=.2,local=False,tint=(.95,1.15,.5))
lime=scanned('Limewash','white_rough_plaster',3,bump=.004,tint=(1.0,1.0,1.02));court=scanned('Court','concrete_floor_worn_001',4,bump=.004,local=False,tint=(2.6,2.5,2.35))
P=lambda n,c,r=.55,m=0:plain(n,c,r,m)
white=stucco('White',(.66,.64,.60),.45);shade=stucco('Soft white',(.55,.55,.56),.45);panel=P('Pale blue',(.55,.64,.8));red=P('Red stripe',(.62,.05,.02));blue=P('Wall blue',(.16,.3,.52));dark=P('Opening',(.02,.02,.025));gold=P('Gold paint',(.78,.42,.06),.35,.35);ochre=P('Deep gold',(.5,.23,.03),.45,.2);lemon=P('Lemon gold',(.85,.62,.16),.4,.2);pot=plain('Kalasha',(.9,.6,.18),.25,1)
WH=(white,white,white,shade,white,dark);GD=(gold,lemon,gold,ochre,pot,dark);LG=(lemon,lemon,lemon,gold,pot,dark)
X,Y,H,T=60.0,36.0,4.0,4.2
bm=bmesh.new();bmesh.ops.create_grid(bm,x_segments=1,y_segments=1,size=1600);mesh('Meadow',bm,grass,(0,0,-.06))
box((300,9,.1),path,(20,60,-.02),bevel=0);box((130,4.2,.1),path,(20,-9,-.03),bevel=0);box((90,16,.08),dirt,(30,76,-.03),bevel=0)
for i in range(16):box((R(30,60),R(18,30),.12),crop if i%3 else dirt,(-120+17*i,R(105,190),-.02),bevel=0)
o=box((X+1.4,Y+1.4,.5),court,(X/2,Y/2,-.1),bevel=.02);travel(o,3,18,(0,0,-.7))
# ---- the four outer walls lie flat, then swing upright on their foot ----
def wall(x,y,length,rz,rot,t,gate=None):
    e=empty((x,y,0));e.rotation_euler.z=rz;f=empty((0,0,0),e)
    n=round(length/3.3)
    for i in range(n):
        u=(i+.5)*length/n
        if gate is not None and abs(u-gate)<1.7:continue
        box((length/n,.35,H),lime,(u,.18,H/2),f,.01);box((length/n-.5,.06,H-.5),panel,(u,-.01,H/2-.1),f,.01)
    for i in range(n+1):
        u=i*length/n
        if gate is None or abs(u-gate)>1.2:box((.36,.2,H),red,(u,-.04,H/2),f,.01)
    box((length+.3,.6,.18),white,(length/2,.1,H+.05),f,.02);box((length+.7,.9,.14),white,(length/2,.05,H+.2),f,.02);hinge(f,t,22,(rot,0,0),.015);return f
wall(0,0,X,0,math.pi/2,14,20);wall(X,0,Y,math.pi/2,math.pi/2,18);wall(X,Y,X,math.pi,math.pi/2,22);wall(0,Y,Y,-math.pi/2,math.pi/2,18,14)
# cloister roof and pillars round the court
for (w,d,x,y),t in zip(((X,T,X/2,T/2),(X,T,X/2,Y-T/2),(T,Y-2*T,T/2,Y/2),(T,Y-2*T,X-T/2,Y/2)),(34,38,36,36)):
    o=box((w-.4,d-.4,.35),court,(x,y,H+.1),bevel=.02);travel(o,t,20,(0,0,-H-.6),.008)
def posts(a,b,t):
    a,b=Vector(a),Vector(b);n=round((b-a).length/3.2)
    for i in range(n+1):
        o=box((.36,.36,H),white,a.lerp(b,i/n)+Vector((0,0,H/2)),bevel=.02);travel(o,t+i*.5,16,(0,0,-H-.2),.01);show(o,t+i*.5)
    d=(b-a).normalized();o=box((abs(d.x)*(b-a).length+.45,abs(d.y)*(b-a).length+.45,.4),red,(a+b)/2+Vector((0,0,H+.1)),bevel=.02);travel(o,t+8,18,(0,0,-H-.7),.008)
I=((T,T),(X-T,T),(X-T,Y-T),(T,Y-T))
for a,b in zip(I,I[1:]+I[:1]):posts((*a,0),(*b,0),30)
z=H+.27;S=[WH]
C=((0,0),(X,0),(X,Y),(0,Y))
for (a,b),t in zip(zip(C,C[1:]+C[:1]),(48,52,56,52)):parapet((*a,z),(*b,z),1.55,S,t,.6 if t!=56 else .35)
for a,b in zip(I,I[1:]+I[:1]):parapet((*a,z),(*b,z),1.1,S,58,.35,1.5)
# ---- inner shrine ----
SX,SY,SW,SD,SH=31,16.5,24,14,3.7
o=box((SW+2,SD+2,.7),court,(SX,SY,.4),bevel=.03);travel(o,26,14,(0,0,-1))
o=box((SW,SD,SH),blue,(SX,SY,.7+SH/2),bevel=.03);travel(o,34,22,(0,0,-SH-1),.008);show(o,34)
for i in range(9):
    for s in (-1,1):o=box((.4,.2,SH),shade,(SX+SW*(i/8-.5)*.98,SY+s*SD/2,.7+SH/2),bevel=.02);travel(o,38,22,(0,0,-SH-1),.008);show(o,38)
for i in range(6):
    for s in (-1,1):o=box((.2,.4,SH),shade,(SX+s*SW/2,SY+SD*(i/5-.5)*.98,.7+SH/2),bevel=.02);travel(o,38,22,(0,0,-SH-1),.008);show(o,38)
p=Part();p.box((SW+.6,SD+.6,.25),(0,0,.1),3);p.frustum(SW+.6,SD+.6,-.1,.35,.6,1);p.box((SW+1,SD+1,.2),(0,0,.42),1);o=p.done((court,white,white,red),(SX,SY,.7+SH));travel(o,46,18,(0,0,-SH-2),.008);show(o,46)
q=.7+SH+.5;G=[(SX-SW/2,SY-SD/2),(SX+SW/2,SY-SD/2),(SX+SW/2,SY+SD/2),(SX-SW/2,SY+SD/2)]
for a,b in zip(G,G[1:]+G[:1]):parapet((*a,q),(*b,q),1.35,S,62,.6,1.6)
tower((38.6,17,q-.1),5.4,5.4,9.2,5,GD,70,gap=5,top=.4)
tower((33.4,16.5,q-.1),3.9,3.9,5.2,3,LG,78,gap=6,top=.5)
o=box((6,7,3.4),white,(15.5,17,1.8),bevel=.03);travel(o,52,18,(0,0,-3.8));show(o,52)   # entrance hall and small shrines
for a,b in (((12.3,13.3),(18.7,13.3)),((18.7,13.3),(18.7,20.7)),((18.7,20.7),(12.3,20.7)),((12.3,20.7),(12.3,13.3))):parapet((*a,3.5),(*b,3.5),1.1,S,72,.8,1.5)
tower((17,9.2,.1),2.4,2.4,5.0,2,GD,82,top=.6);tower((10,28,H+.2),2,2,3.4,2,GD,86,top=.6);tower((52,30,H+.2),2,2,3.4,2,GD,86,top=.6)
o=rod((22,17,0),(22,17,11),.13,pot);travel(o,84,18,(0,0,-11.4),.005);show(o,84)
# ---- gopurams: white over the west gate, small white over the side gate, gold at the east ----
def gate(x,y,wx,wy,h,m,t):
    p=Part();along=wx>wy
    for s in (-1,1):
        off=(s*wx*.33,0) if along else (0,s*wy*.33);p.box((wx*.34 if along else wx,wy if along else wy*.34,h),(off[0],off[1],h/2))
        for k in (.12,.5,.92):p.box((wx*.36 if along else wx*1.05,wy*1.05 if along else wy*.36,h*.05),(off[0],off[1],h*k),1)
    p.box((wx,wy,h*.22),(0,0,h*.89));p.box((wx*1.1,wy*1.1,.22),(0,0,h),1);o=p.done(m,(x,y,0));travel(o,t,20,(0,0,-h-.6),.01);show(o,t)
gate(1.2,22,6.4,9.0,5.4,WH,60);tower((1.2,22,5.4),5.6,8.2,12.6,5,WH,74,'barrel',5,.5,True)
gate(20,.6,3.6,2.6,4.3,WH,58);tower((20,.6,4.3),3.4,2.3,3.4,2,WH,72,'barrel',6,.7)
gate(X+1.5,22,5,7,4.8,(blue,white,gold,ochre,pot),62);tower((X+1.5,22,4.8),4.2,6,6.2,3,GD,78,'barrel',5,.6)
# ---- garden, palms, trees, shed, lamps ----
o=extrude([(4.2*math.cos(a*math.tau/40),3.2*math.sin(a*math.tau/40)) for a in range(40)],.7,court,(49,11.5,.1));travel(o,60,14,(0,0,-1))
o=extrude([(3.9*math.cos(a*math.tau/40),2.9*math.sin(a*math.tau/40)) for a in range(40)],.72,crop,(49,11.5,.12));travel(o,60,14,(0,0,-1))
for i in range(12):a=plant('shrub_02' if i%2 else 'shrub_04',(49+R(-3,3),11.5+R(-2,2),.8),R(.9,1.7),R(0,6));travel(a,76+i,14,(0,0,-2.8));show(a,76+i)
for i,(x,y,h) in enumerate(((50.5,12.5,8.5),(47.3,10.8,6.5),(64,-13,9),(40,-14,10.5),(-9,-12,12),(74,40,13),(-22,34,14),(12,-19,8))):a=palmyra((x,y,0),h,i);t=66+i*3;travel(a,t,22,(0,0,-h-.6),.01);show(a,t)
a=plant('jacaranda_tree',(43,29.5,0),8,1);travel(a,66,24,(0,0,-9),.01);show(a,66)
for i in range(150):
    x,y=R(-110,120),R(68,210)
    if i<18:x,y=(R(-60,-14),R(-5,55)) if i%2 else (R(70,120),R(30,100))
    if i%5==0:palmyra((x,y,0),R(9,15),i)
    else:plant(('jacaranda_tree','island_tree_02')[i%2],(x,y,-.2),R(6,11),R(0,6))
bl,wh2=P('Shed blue',(.03,.22,.6),.4),P('Shed white',(.7,.72,.74),.4)
for i in range(20):o=box((1.75,13,.15),bl if i%2 else wh2,(28+1.75*i,78,5.4),bevel=0)
for i in range(6):
    for y in (72,84):rod((28.5+6.4*i,y,0),(28.5+6.4*i,y,5.3),.14,bl)
box((33,.2,2),bl,(44.5,84,4),bevel=0)
for x in (8,24,40,56):e=empty((x,-6,0));rod((0,0,0),(0,0,4.6),.05,dark,e);o=box((1.3,.8,.05),P('Solar',(.02,.05,.16),.15),(0,0,4.7),e,.01);o.rotation_euler.x=.35;travel(e,96,14,(0,0,-5.2));show(e,96)
paddy=[land(f'Paddy {k}',(('leafy_grass',2.2,t),('leafy_grass',3.1,tuple(v*.78 for v in t))),.2,k) for k,t in enumerate(((.42,.80,.20),(.55,.86,.24),(.34,.66,.20)))];bund=scanned('Bund','red_dirt_mud_01',3,bump=.05,local=False,tint=(.75,.62,.46))
box((150,46,.06),bund,(45,-37.5,.0),bevel=0)
for i in range(6):
    for j in range(2):
        w=23.6;o=box((w,20.6,.34),paddy[(i*2+j)%3],(-18+25*i+(3 if j else 0),-25.6-22*j,.05),bevel=.12)
for i in range(5200):   # rough grass and scrub on the near field, longer away from the path
    x,y=R(5,100),R(-52,-1)
    if -11.6<y<-6.4 or (x<62 and y>-2) or y<-14.6:continue
    q=noise.fractal(Vector((x*.09,y*.09,2)),1,2,4)
    if q<-.12:continue
    if i%26==0 and abs(y+9)>5:o=plant(('shrub_02','shrub_04')[i%4==0],(x,y,-.1),R(.6,1.9),R(0,6))
    else:o=sprig('grass_medium_02','abcde'[i%5],(x,y,-.08),R(1.6,3.2),R(0,6))
for x,y,h in ((79,-3,8),(101,-14.5,7),(28,-14.6,6.5),(88,12,9)):plant('jacaranda_tree',(x,y,-.2),h,x)
hills(plain('Far green',(.07,.12,.05),.9),[(-900,900,420,60),(600,980,420,52),(-300,1100,500,70),(150,1200,500,58),(-420,520,240,46),(-120,760,300,60),(260,700,260,38),(-640,240,220,40)])
for i in range(620):
    x,y=R(-420,260),110+450*R(0,1)**1.6;plant(('jacaranda_tree','island_tree_02')[i%2],(x,y,-.2),R(7,12),R(0,6)) if i%6 else palmyra((x,y,0),R(9,14),i)
sunsky('kloofendal_43d_clear_puresky',.55,math.radians(-20));sunlamp((.80,-.34,.36),7.0,(1,.74,.48),.012)
mist(.0019,(1500,1500,60),(20,300,28))
shoot([(1,(74,-24,6),(38,12,3)),(50,(92,-40,22),(32,15,3)),(100,(104,-58,41),(32,16,2)),(144,(97,-61,42),(33,16,2.5))],35,4)
scene.view_settings.exposure=.25
render(int(width),int(samples),frames(span),folder)
