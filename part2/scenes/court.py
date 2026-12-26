"""Karimnagar District Court at midday: frame, fins, red louvred tower and sign lock together. 144 frames at 24 fps.
blender -b --factory-startup -P scenes/court.py -- WIDTH SAMPLES FRAMES FOLDER"""
import sys,os
sys.path.insert(0,os.path.abspath("scenes"))
from common import *
bpy.ops.wm.read_factory_settings(use_empty=True)
from campus import *
width,samples,span,folder=sys.argv[sys.argv.index("--")+1:]
scene=bpy.context.scene;scene.render.fps=24;scene.frame_end=144
random.seed(4);R=random.uniform
paint=stucco
cream=paint('Cream wall',(.74,.52,.19));pale=paint('Pale cream',(.78,.64,.36));brick=paint('Red oxide',(.50,.075,.03));teal=paint('Teal fin',(.13,.33,.31));white=paint('White jali',(.76,.74,.68));grey=scanned('Concrete','concrete_floor_worn_001',3,bump=.004,tint=(1.3,1.25,1.2))
glass=plain('Dark window',(.012,.03,.045),.08);dark=plain('Hall',(.008,.008,.01),.6);steel=plain('Pipe',(.55,.52,.45),.5,.3);blue=plain('Sign edge',(.03,.28,.48),.4);board_=plain('Sign black',(.006,.008,.01),.35)
lawn=scanned('Lawn','leafy_grass',2.6,bump=.08,local=False,tint=(.26,.42,.14));drive=scanned('Drive','concrete_floor_worn_001',5,bump=.008,local=False,tint=(1.25,1.1,.92));earth=scanned('Earth','red_dirt_mud_01',4,bump=.03,local=False,tint=(1.2,1.05,.9))
bm=bmesh.new();bmesh.ops.create_grid(bm,x_segments=2,y_segments=2,size=260);mesh('Earth',bm,earth,(0,0,-.14))
# ground plates slide together
for i in range(12):
    for j in range(8):
        x,y=-33+6*i,-39+6*j+2;m=lawn if y<-8 and abs(x)>2 else drive
        o=box((6.002,6.002,.4),m,(x,y,-.2),bevel=0);travel(o,1+math.hypot(x/6,(y+18)/6)*1.8,13,(0,0,-1.1),.02)
for j in range(5):o=box((5.8,5.98,.12),drive,(0,-13-6*j+2,-.03),bevel=0);travel(o,12+j*2,14,(0,-30,0),.004);show(o,12+j*2)
for s in (-1,1):   # kerbs along the approach
    o=box((.22,30,.26),pale,(s*2.95,-23,.06),bevel=.02);travel(o,14,18,(0,-34,0),.003);show(o,14)
TW,TH,D=9.4,14.6,9.0;WH,WL,BAY=8.7,33.0,2.75
o=box((2*WL+TW+1,D+1,.6),grey,(0,D/2,.2),bevel=.02);travel(o,8,16,(0,0,-1.2))
# ---- two long wings: floors stack, then every fin swings out like a page ----
for s in (-1,1):
    cx=s*(TW/2+WL/2)
    for k,(z,h) in enumerate(((.5,3.0),(3.5,3.0),(6.5,2.2))):
        o=box((WL,D-1.4,h),pale if k==2 else cream,(cx,D/2+.7,z+h/2),bevel=.01);t=16+k*6;travel(o,t,18,(0,0,-h-z),.006);show(o,t)
    o=box((WL+.2,D+.2,.16),brick,(cx,D/2-.1,WH+.05),bevel=.02);travel(o,38,14,(0,0,-WH),.006);show(o,38)
    n=int(WL/BAY)
    for z in (.55,3.5,6.45):o=box((WL,1.0,.13),brick,(cx,.45,z),bevel=.012);travel(o,30+z,16,(s*(WL+4),0,0),.004);show(o,30+z)
    for i in range(n+1):
        x=s*(TW/2+.06+i*BAY)
        for r in range(2):
            z=.62+2.95*r;e=empty((x,.95,z));box((.10,1.0,2.85),teal,(0,-.5,1.42),e,.01);box((.13,.05,2.87),brick,(0,-1.0,1.42),e,.008);t=40+i*1.6+r*5;hinge(e,t,12,(0,0,s*1.5),.05);show(e,t)
            if i==n:continue
            c=x+s*BAY/2;narrow=.82   # each bay is part cream panel, part deep-set window
            o=box((BAY-narrow-.1,.10,2.8),cream,(c+s*narrow/2,.88,z+1.42),bevel=.01);travel(o,t+4,10,(0,0,-3.2),.02);show(o,t+4)
            g=empty((c-s*(BAY/2-narrow/2),1.25,z+1.42));box((narrow,.05,2.7),glass,(0,0,0),g,0)
            for q in (-.9,0,.62):box((narrow,.07,.06),teal,(0,-.02,q),g,.005)
            for q in (-narrow/2+.03,0,narrow/2-.03):box((.05,.07,2.7),teal,(q,-.02,0),g,.005)
            travel(g,t+6,10,(0,1.5,0));show(g,t+6)
            if i%4==1 and r==0:   # air conditioner on its bracket
                a=box((.85,.32,.58),plain('AC',(.7,.7,.68),.5),(c+s*.4,.6,z+2.0),bevel=.03);show(a,90);travel(a,90,8,(0,-2,0));f=rod((c+s*.52,.42,z+2.0),(c+s*.52,.45,z+2.0),.22,dark);show(f,97)
    for i in range(0,n,3):x=s*(TW/2+2+i*BAY);o=rod((x,-.62+.5,6.5),(x,-.12,WH+.3),.05,steel);show(o,66);travel(o,66,10,(0,0,3))
    for i in range(1,4):o=box((3.4,3,1.5),pale,(s*(TW/2+i*8),D*.6,WH+.8),bevel=.03);travel(o,62+i*3,14,(0,0,-1.8));show(o,62+i*3)
# ---- the tall centre: side walls rise, screens drop in, louvres slide from alternate sides ----
for s in (-1,1):o=box((1.05,D+1.6,TH),pale,(s*(TW/2-.52),D/2-.8,TH/2),bevel=.02);travel(o,26+3*(s>0),26,(0,0,-TH-.2),.004);show(o,26+3*(s>0))
o=box((TW-2,D-1,TH-.4),cream,(0,D/2+.8,TH/2-.2),bevel=0);travel(o,28,24,(0,0,-TH-.2),.004);show(o,28)
IW=TW-2.1;Z0,Z1=5.1,TH-.55;rows=11;rh=(Z1-Z0)/rows
cols=[(-IW/2,.18),(-IW*.30,.62),(-IW*.105,.16),(IW*.105,.16),(IW*.30,.62),(IW/2,.18)]
def jali(w,h):
    """Pierced screen block: a frame with a woven star of bars."""
    p=bmesh.new();from mathutils import Matrix as M
    def b(sx,sz,x,z,a=0):bmesh.ops.create_cube(p,size=1,matrix=M.Translation((x,0,z))@M.Rotation(a,4,'Y')@M.Diagonal((sx,.09,sz,1)))
    for z in (-h/2,h/2):b(w,.06,0,z)
    for x in (-w/2,w/2):b(.06,h,x,0)
    nx=max(2,round(w/.36));u=w/nx
    for i in range(nx):
        for j in (-1,1):
            x=-w/2+u*(i+.5);z=j*h/4;l=math.hypot(u,h/2);a=math.atan2(h/2,u);b(l,.035,x,z,a);b(l,.035,x,z,-a);b(.035,h/2,x,z)
        b(u*.5,u*.5,-w/2+u*(i+.5),0,math.pi/4)
    return p
for c in range(5):
    x0=cols[c][0]+cols[c][1]/2;x1=cols[c+1][0]-cols[c+1][1]/2;w=x1-x0;me=None
    for r in range(rows):
        if me is None:o=mesh('Jali',jali(w,rh-.06),white,(0,0,0));me=o.data
        else:o=link(bpy.data.objects.new('Jali',me))
        o.location=((x0+x1)/2,.35,Z0+rh*(r+.5));t=54+r*1.5+c;travel(o,t,12,(0,0,TH-Z0+1),.01);show(o,t)
for x,w in cols:o=box((w,.62,Z1-Z0),brick,(x,.12,(Z0+Z1)/2),bevel=.015);travel(o,46+abs(x),16,(0,0,-TH),.005);show(o,46+abs(x))
for r in range(rows+1):o=box((IW+.05,.95,.13),pale,(0,-.15,Z0+rh*r),bevel=.012);t=66+r*2;travel(o,t,12,((-1)**r*13,0,0),.012);show(o,t)
o=box((IW,.3,Z1-Z0),dark,(0,.85,(Z0+Z1)/2),bevel=0);show(o,58)
cap=empty((0,0,TH));box((TW+.9,D+3.0,.95),brick,(0,D/2-1.1,.42),cap,.02);box((TW+.3,D+2,.25),pale,(0,D/2-1.0,-.16),cap,.02);travel(cap,88,16,(0,0,7),.02);show(cap,88)
# porch, sign, doors, steps
porch=empty((0,-2.6,4.25));box((TW+1.4,4.4,.34),pale,(0,0,0),porch,.02);box((TW+1.3,.18,.98),blue,(0,-2.2,.36),porch,.015);box((TW+1.12,.2,.82),board_,(0,-2.22,.36),porch,.01)
picture('signs/sign-court.png',7.4,.79*.86,(0,-2.335,.46),(0,0,0),0,porch);picture('signs/sign-court2.png',1.5,.22,(0,-2.337,.06),(0,0,0),0,porch);travel(porch,76,16,(0,-16,0),.006);show(porch,76)
for x in (-4.6,-3.1,3.1,4.6):o=box((.42,.42,4.1),cream if abs(x)>4 else grey,(x,-4.2 if abs(x)>4 else -.8,2.1),bevel=.02);travel(o,60,16,(0,0,-4.6));show(o,60)
o=box((TW-2.4,.2,3.5),dark,(0,-.55,2.2),bevel=0);show(o,62)
for x in (-1.3,1.3):o=box((1.1,.08,2.7),glass,(x,-.72,1.9),bevel=.01);travel(o,92,12,(x*3,0,0));show(o,92)
for k in range(4):o=box((TW+2-.0*k,.42*(4-k)+4.6,.16),grey,(0,-2.6-.21*(4-k)+.4,.08+.16*k),bevel=.012);travel(o,48+k*3,12,(0,-9,0));show(o,48+k*3)
# ---- forecourt: round flag platform with chain rail, hedges, lamps, trees ----
FX,FY=0,-16.5
for k,(r,z) in enumerate(((3.1,.0),(2.5,.16),(1.0,.32))):o=extrude([(r*math.cos(a*math.tau/64),r*math.sin(a*math.tau/64)) for a in range(64)],.18,(grey,pale,brick)[k],(FX,FY,z));travel(o,66+k*4,12,(0,0,-.9));show(o,66+k*4)
for i in range(12):
    a=i*math.tau/12;b=a+math.tau/12;p=Vector((FX+2.8*math.cos(a),FY+2.8*math.sin(a),.15));q=Vector((FX+2.8*math.cos(b),FY+2.8*math.sin(b),.15));o=rod(p,p+Vector((0,0,.85)),.035,plain('Post',(.7,.7,.7),.3,.8));travel(o,80+i,10,(0,0,-1.2));show(o,80+i)
    pts=[p.lerp(q,k/8)+Vector((0,0,.8-.9*(k/8)*(1-k/8))) for k in range(9)]
    for u,v in zip(pts,pts[1:]):show(rod(u,v,.012,steel),96+i)
flag((FX,FY,.5),9.5,84,2.5)
for s in (-1,1):
    hedge((s*3.6,-8.6,0),(s*31,-8.6,0),.85,58,.7);hedge((s*3.7,-9.4,0),(s*3.7,-34,0),.42,62,.5,.35)
    for i in range(26):plant('shrub_02',(s*R(6,24),-3.0+R(-.6,.6),0),R(.8,1.5),R(0,6))
trees=((-12,-13,9),(13.5,-14,8.5),(-19,-19,10),(20,-20,10),(-24,-8,9),(25,-9,10),(-15,-29,8),(16.5,-30,8))
for k,(x,y,h) in enumerate(trees):o=plant(('island_tree_02','jacaranda_tree')[k%2],(x,y,-.1),h,k*1.9);t=50+k*3;travel(o,t,26,(0,0,-h-1),.01);show(o,t)
for k in range(46):plant(('jacaranda_tree','island_tree_02')[k%2],(R(-75,75),R(18,60),-.2),R(9,14),R(0,6))
for k in range(9000):x=random.choice((-1,-1,1))*R(4.1,24);y=R(-34,-9.8);o=sprig('grass_medium_02','abcde'[k%5],(x,y,-.10),R(.45,.95),R(0,6));show(o,30)
wall_=plain('Town wall',(.55,.50,.44),.85)
for i in range(16):h=R(8,17);box((R(9,14),R(9,14),h),wall_,(-90+12*i,R(70,95),h/2),bevel=.05)
sunsky('pretoria_gardens',.85,math.radians(-28));sunlamp((.78,-.42,.42),7.0,(1,.78,.53),.012)
mist(.0034,(260,260,40),(0,40,18))
shoot([(1,(-7,-22,1.5),(0,0,2.5)),(46,(-13,-30,4.2),(0,0,4.6)),(100,(-9.8,-33,6.0),(1.0,0,5.6)),(144,(-7.4,-33,6.0),(1.7,0,5.9))],27,3.2)
scene.view_settings.exposure=.4
render(int(width),int(samples),frames(span),folder)
