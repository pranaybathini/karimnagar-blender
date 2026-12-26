"""Mahashakti Temple at dusk: one hall, three equal shrines for Durga, Lakshmi and Saraswati, a golden pavilion, then strings of light. 144 frames at 24 fps.
blender -b --factory-startup -P scenes/mahashakti.py -- WIDTH SAMPLES FRAMES FOLDER"""
import sys,os
sys.path.insert(0,os.path.abspath('scenes'))
from common import *
bpy.ops.wm.read_factory_settings(use_empty=True)
from temple import *
width,samples,span,folder=sys.argv[sys.argv.index('--')+1:]
scene=bpy.context.scene;scene.render.fps=24;scene.frame_end=144;random.seed(9);R=random.uniform
stone=scanned('Plinth granite','concrete_floor_worn_001',3,bump=.004,tint=(1.5,1.4,1.3));ground=scanned('Yard','interlocking_concrete_pavers',3,bump=.008,rough_mul=.55,wet=.12,local=False,tint=(1.5,1.35,1.25));earth=scanned('Earth','red_dirt_mud_01',4,bump=.04,local=False)
P=lambda n,c,r=.55:plain(n,c,r)
cream,white,pink,aqua,yellow,blue,green=P('Cream',(.72,.6,.4)),P('White',(.75,.73,.68)),P('Pink',(.7,.26,.3)),P('Aqua',(.12,.5,.5)),P('Yellow',(.78,.5,.09)),P('Blue',(.14,.27,.6)),P('Green',(.2,.45,.2));gold=plain('Gold',(.85,.55,.16),.28,1)
A=(cream,white,pink,aqua,gold);B=(aqua,white,cream,pink,gold);C=(pink,white,yellow,blue,gold);D=(white,cream,aqua,yellow,gold)
tan=(P('Tower ochre',(.62,.42,.22)),P('Tower trim',(.74,.6,.4)),P('Tower roof',(.66,.42,.16)),P('Tower niche',(.4,.2,.1)),gold)
W,L,PH,CH=18.0,30.0,1.3,4.3;RZ=PH+CH
bm=bmesh.new();bmesh.ops.create_grid(bm,x_segments=1,y_segments=1,size=200);mesh('Earth',bm,earth,(0,0,-.05))
for i in range(9):
    for j in range(9):o=box((5.97,5.97,.5),ground,(-24+6*i,-30+6*j,-.24),bevel=.015);travel(o,1+math.hypot(i-4,j-4)*2,14,(0,0,-1.2))
o=box((W+3,L+3,PH),stone,(W/2,L/2,PH/2),bevel=.03);travel(o,8,20,(0,0,-PH-.1),.01)
for i in range(6):   # broad steps slide out from under the plinth, on the entrance side
    o=box((.42*(6-i)+.1,9,PH/6),stone,(-1.5-.21*(6-i),7.5,PH/6*(i+.5)),bevel=.015);travel(o,22+i*2,14,(3.2,0,0));show(o,22+i*2)
for i in range(5):
    for j in range(8):
        if 0<i<4 and 0<j<7 and i>1:continue
        o=pillar(CH,.62,(white,cream,pink,(aqua,pink,yellow)[(i+j)%3],gold),(i*W/4,j*L/7,PH));t=24+(i+j)*2;travel(o,t,18,(0,0,-CH-.2),.01);show(o,t)
for x,y,w,l,m in ((13.2,6,5.6,6,pink),(13.2,15,5.6,6,aqua),(13.2,24,5.6,6,yellow)):   # shrines under the towers
    o=box((w,l,CH-.1),m,(x,y,PH+CH/2),bevel=.02);travel(o,30,20,(0,0,-CH-.2),.01);show(o,30)
    for s in (-1,1):
        for k in range(3):o=box((.25,.14,CH-.4),white,(x+w*(k-1)*.44,y+s*l/2,PH+CH/2),bevel=.02);travel(o,34,20,(0,0,-CH-.2),.01);show(o,34)
p=Part();p.box((W+1.6,L+1.6,.3),(0,0,.15));p.frustum(W+1.8,L+1.8,-.28,.32,.95,1);p.box((W+2.2,L+2.2,.16),(0,0,.4),3);p.box((W+1.6,L+1.6,.5),(0,0,.7));p.box((W+2,L+2,.12),(0,0,1.0),1)
roof=p.done((cream,white,pink,pink,gold),(W/2,L/2,RZ),name='Roof');travel(roof,44,22,(0,0,-CH-1.4),.006);show(roof,44)
rz=RZ+1.06;e=.75
S=[A,B,C,D]
parapet((-e,L+e,rz),(-e,-e,rz),1.45,S,64,.7);parapet((-e,-e,rz),(W+e,-e,rz),1.45,S,70,.9);parapet((W+e,-e,rz),(W+e,L+e,rz),1.45,S,70,.7);parapet((W+e,L+e,rz),(-e,L+e,rz),1.45,S,70,.7)
TW=((12.6,5.6,5.0,10.2),(12.6,15,5.0,10.2),(12.6,24.4,5.0,10.2))   # the same tower three times; only distance makes them look different
for i,(x,y,w,h) in enumerate(TW):tower((x,y,rz-.05),w,w,h,5,tan,64+i*5,gap=4,top=.42)
# ---- the small pavilion with a golden dome beside the hall ----
PX,PY=11.5,-7.2
o=box((5.2,5.2,1.0),stone,(PX,PY,.5),bevel=.03);travel(o,40,16,(0,0,-1.3));show(o,40)
for sx in (-1,1):
    for sy in (-1,1):o=pillar(3.0,.42,(white,cream,pink,yellow,gold),(PX+sx*1.8,PY+sy*1.8,1.0));travel(o,50,16,(0,0,-3.4),.01);show(o,50)
p=Part();p.box((4.4,4.4,.25),(0,0,.12));p.frustum(4.2,4.2,-.3,.35,.75,2);p.frustum(2.9,2.9,.35,1.35,.65,2);p.box((3.0,3.0,.2),(0,0,1.4),1);p.box((2.2,2.2,.5),(0,0,1.7));p.lathe([(1.0,0),(1.45,.25),(1.5,.6),(1.25,1.05),(.8,1.4),(.3,1.6)],(0,0,1.95),2,24,.05);p.pot((0,0,3.5),1.0)
gilded=P('Pavilion gold',(.80,.46,.07),.35);o=p.done((cream,white,gilded,pink,gold),(PX,PY,4.0));travel(o,62,16,(0,0,8),.012);show(o,62)
# marigolds under the eave
mari=[P('Marigold',(.95,.42,.02),.7),P('Marigold red',(.75,.1,.01),.7)]
ez=RZ-.25;q=1.75
for k,(d,m) in enumerate(((.62,0),(.4,1),(.2,0))):
    for a,b in (((-q,L,ez),(-q,-q,ez)),((-q,-q,ez),(W+q,-q,ez))):
        o=beads(swags(a,b,1.9,d,.075),.05,mari[m],1,name='Garland');travel(o,92+k*2,12,(0,0,.5));show(o,92+k*2)
for x,y,h in ((-6,-5.0,13),(-6.5,14,12),(-6,24,12)):   # brass lamp poles
    o=empty((x,y,0));rod((0,0,0),(0,0,h),.09,gold,o)
    for z in range(1,int(h)):rod((0,0,z),(0,0,z+.12),.15,gold,o)
    for z in (h-.2,h-.7,h-1.2):rod((-.45,0,z),(.45,0,z),.035,gold,o);rod((0,-.45,z),(0,.45,z),.035,gold,o)
    travel(o,50,24,(0,0,-h-.5),.004)
steel=plain('Rail',(.6,.6,.6),.25,1)
for z in (.45,.8,1.1):
    o=rod((-1.2,-1.35,PH+z),(W+1.4,-1.35,PH+z),.025,steel);travel(o,58,14,(-22,0,0));show(o,58)
for i in range(12):o=rod((-1.2+i*1.87,-1.35,PH),(-1.2+i*1.87,-1.35,PH+1.1),.025,steel);travel(o,54+i*.5,12,(0,0,-1.3));show(o,54+i*.5)
sg=board('signs/sign-mahashakti.png',4.6,.95,(-1.95,7.5,RZ+.55),(0,0,-math.pi/2),.9);travel(sg,88,14,(-7,0,0));show(sg,88)
# ---- lights ----
def glow(n,c,s):return plain(n,c,.4,0,s)
warm,ivory,vio,grn=glow('Warm bulbs',(1,.42,.07),7),glow('Ivory bulbs',(1,.75,.42),7),glow('Blue bulbs',(.10,.16,1),16),glow('Green bulbs',(.05,1,.20),7)
ruby=glow('Red bulbs',(1,.03,.02),12)
def drape(loc,w,h):
    x,y,z=loc;out=[]
    for s in range(4):
        for j in range(9):
            u=-.9+1.8*j/8
            for i in range(int(h/.26)):
                k=i*.26/h;q=w*(1-.56*k)/2+.16;a,b=((u*q,-q),(q,u*q),(u*q,q),(-q,u*q))[s];out.append((x+a,y+b,z+h*k))
    return out
def lit(pts,m,f,r=.032):o=beads(pts,r,m,name='Bulbs');show(o,f);return o
for i,(x,y,w,h) in enumerate(TW):
    lit(outline((x,y,rz+.4),w,h*.76,.12,.44,6),warm,104+i*4);lit(drape((x,y,rz+.4),w,h*.76),(ruby,vio,grn)[i],108+i*4,.042)
    l=area((x-5,y-6,rz+2),(x,y,rz+h*.5),1,(1,.6,.28),2);l.visible_glossy=False;key(l.data,'energy',[(1,0),(103+i*4,0),(105+i*4,130)])
crest=rz+1.75
for a,b in (((-1.5,L,0),(-1.5,-1.5,0)),((-1.5,-1.5,0),(W+1.5,-1.5,0))):
    a,b=Vector(a),Vector(b);n=int((b-a).length/.11);wave=[a.lerp(b,i/n)+Vector((0,0,rz+.75+.62*math.sin(i*.11*math.tau/3.4))) for i in range(n)]
    lit(wave,ivory,112);lit([v+Vector((0,0,-.22)) for v in wave],grn,114,.025);lit(line(a+Vector((0,0,RZ+.42)),b+Vector((0,0,RZ+.42)),.13),warm,108)
    c=[]
    for i in range(int((b-a).length/.5)):   # blue curtain hanging from the parapet edge
        g=a.lerp(b,i*.5/(b-a).length);c+=[g+Vector((0,0,rz-.1-.14*k)) for k in range(4+i%3)]
    lit(c,vio,116,.028)
top=[(x,y,rz+h) for x,y,w,h in TW]
lit(line(top[0],top[1],.4,1.2)+line(top[1],top[2],.4,1.0)+line(top[0],(W+14,-2,9),.4,1.5)+line(top[2],(-6.5,14,11.6),.4,1.3),warm,118,.045)
lit(line((-1.5,-1.55,PH-.05),(W+1.5,-1.55,PH-.05),.14)+line((-1.6,L,PH-.05),(-1.6,12,PH-.05),.14),warm,106)
for x,y,h in ((-6,-5.0,13),(-6.5,14,12),(-6,24,12)):lit([(x+.16*math.cos(i*.6),y+.16*math.sin(i*.6),1+i*.07) for i in range(int((h-2)/.07))],warm,110,.026)
for i,(x,y) in enumerate(((3,3),(8,3),(3,9),(3,16),(3,23),(14,2.5))):   # hall chandeliers
    f=98+i;o=beads([(x+.35*math.cos(a)*(1-.3*k),y+.35*math.sin(a)*(1-.3*k),RZ-.75-.22*k) for k in range(2) for a in [j*math.tau/9 for j in range(9)]],.055,ivory,1);show(o,f)
    r=rod((x,y,RZ-1),(x,y,RZ),.02,gold);show(r,f-6)
    l=area((x,y,RZ-.6),(x,y,0),1,(1,.72,.4),2);l.visible_glossy=False;key(l.data,'energy',[(1,0),(f,0),(f+1,330),(f+3,90),(f+5,330)])
c=[]
for sx,sy,ex,ey in ((-1,-1,1,-1),(1,-1,1,1),(1,1,-1,1),(-1,1,-1,-1)):
    for q,z in ((2.85,3.72),(2.1,4.36),(1.46,5.3)):c+=line((PX+sx*q,PY+sy*q,z),(PX+ex*q,PY+ey*q,z),.11)
    for q0,z0,q1,z1 in ((2.85,3.72,2.1,4.36),(2.1,4.36,1.46,5.35)):c+=line((PX+sx*q0,PY+sy*q0,z0),(PX+sx*q1,PY+sy*q1,z1),.1)
for k in range(16):a_=k*math.tau/16;c+=[(PX+r*math.cos(a_),PY+r*math.sin(a_),5.98+z) for r,z in ((1.5,.25),(1.56,.6),(1.3,1.05),(.85,1.42),(.5,1.55))]
lit(c,warm,120,.034);l=area((PX,PY,3.7),(PX,PY,0),1,(1,.72,.4),1.5);key(l.data,'energy',[(1,0),(119,0),(122,220)])
# ---- surroundings ----
wall=P('Town wall',(.42,.38,.35),.8);win=glow('Town window',(1,.7,.38),1.6)
for i in range(40):
    a=math.pi*(-.05+1.1*i/39);d=R(52,95);x,y=d*math.cos(a)+6,d*math.sin(a)+8
    if i%3==0:plant('jacaranda_tree',(x*.8,y*.8,-.1),R(7,11),R(0,6))
    else:
        h=R(5,12);box((R(9,15),R(8,12),h),wall,(x,y,h/2),bevel=.05)
        for k in range(int(h/3)):
            for u in (-3,0,3):
                if R(0,1)<.5:box((1.1,.1,1.2),win,(x+u,y-6.1,1.8+3*k),bevel=0)
for x,y,h in ((-13,20,10),(31,4,8),(-15,34,11),(27,16,10)):t=plant('jacaranda_tree',(x,y,-.1),h,R(0,6));travel(t,26,30,(0,0,-h-1),.01)
sky('qwantani_dusk_2_puresky',.34,2.2)
s=bpy.data.lights.new('Afterglow','SUN');s.energy=1.0;s.color=(1,.55,.36);s.angle=.15;o=link(bpy.data.objects.new('Afterglow',s));o.rotation_euler=(1.2,0,-.75)
for x,y in ((-9,-6),(6,-9),(-10,8)):   # spill from the festival lights onto the yard
    l=area((x,y,7),(x,y,0),1,(1,.68,.38),5);l.visible_glossy=False;key(l.data,'energy',[(1,0),(104,0),(116,230)])
mist(.0036)
# rangoli before the steps, festival strings overhead, rows of chairs as on festival nights
rang=[P('Rangoli '+c[0],c[1],.9) for c in (('w',(.8,.8,.78)),('r',(.75,.03,.05)),('y',(.9,.55,.03)),('g',(.05,.45,.10)),('b',(.05,.18,.65)),('p',(.75,.08,.35)))]
def petal(r0,r1,n,w,m,phase=0):
    bm=bmesh.new()
    for i in range(n):
        a=math.tau*(i+phase)/n;pts=[(r0,0),((r0+r1)/2,w),(r1,0),((r0+r1)/2,-w)];bm.faces.new([bm.verts.new((RX+q*math.cos(a+u/q),RY+q*math.sin(a+u/q),.014)) for q,u in pts])
    o=mesh('Rangoli',bm,rang[m]);show(o,70+r1*9);return o
RX,RY=-10.5,1.5
for q in ((.2,.9,8,.2,1),(.7,1.5,12,.22,2,.5),(1.3,2.1,16,.24,5),(1.9,2.7,20,.26,3,.5),(2.6,3.3,28,.24,4),(3.2,3.7,40,.17,0,.5)):petal(*q)
chair=P('White chair',(.75,.75,.74),.35)
def seat(p):
    p.box((.44,.44,.04),(0,0,.42));p.box((.44,.04,.46),(0,.21,.66))
    for x in (-.19,.19):
        for y in (-.18,.2):p.box((.04,.04,.42),(x,y,.21))
        p.box((.04,.42,.04),(x,0,.62))
for i in range(4):
    for j in range(7):o=stamp('chair',seat,(chair,)*5,(-7.5-i*1.0,-9.5+j*.72,0),math.pi/2+R(-.12,.12));show(o,84+i*2+j);travel(o,84+i*2+j,8,(0,0,1.6))
shoot([(1,(-12,-6,1.4),(2,6,2.2)),(50,(-18,-11,3.0),(4,10,5.0)),(100,(-24,-13.5,5.2),(5,11.5,6.8)),(144,(-24.5,-12,5.8),(5,12.2,7.4))],25,2.8)
scene.view_settings.exposure=.45
render(int(width),int(samples),frames(span),folder)
