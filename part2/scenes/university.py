"""Satavahana University gate at sunrise: guard rooms rise, stone pillars, sweeping red wings and the white arch close over them. 144 frames at 24 fps.
blender -b --factory-startup -P scenes/university.py -- WIDTH SAMPLES FRAMES FOLDER"""
import sys,os
sys.path.insert(0,os.path.abspath("scenes"))
from common import *
bpy.ops.wm.read_factory_settings(use_empty=True)
from rocks import *
from campus import *
width,samples,span,folder=sys.argv[sys.argv.index("--")+1:]
scene=bpy.context.scene;scene.render.fps=24;scene.frame_end=144
random.seed(6);R=random.uniform
white=stucco('Gate white',(.80,.79,.76),.25);red=stucco('Gate maroon',(.33,.028,.03),.25,.55);beige=stucco('Campus wall',(.56,.49,.40),.3);trim=stucco('Campus trim',(.72,.67,.58),.25)
pebble,t_,p=shader('Pebble dash');n=t_.nodes.new;v=n('ShaderNodeTexVoronoi');v.inputs['Scale'].default_value=11;t_.links.new(n('ShaderNodeNewGeometry').outputs['Position'],v.inputs[0]);hs=n('ShaderNodeSeparateColor');t_.links.new(v.outputs['Color'],hs.inputs[0]);r_=n('ShaderNodeValToRGB');t_.links.new(hs.outputs[0],r_.inputs[0]);e_=r_.color_ramp.elements;e_[0].color=(.07,.07,.07,1);e_[1].color=(.42,.40,.37,1)
dk=n('ShaderNodeMapRange');dk.inputs[1].default_value=.25;dk.inputs[2].default_value=.6;dk.inputs[3].default_value=1;dk.inputs[4].default_value=.25;t_.links.new(v.outputs['Distance'],dk.inputs[0]);mm=n('ShaderNodeMix');mm.data_type='RGBA';mm.blend_type='MULTIPLY';mm.inputs[0].default_value=1;t_.links.new(r_.outputs[0],mm.inputs[6]);t_.links.new(dk.outputs[0],mm.inputs[7]);t_.links.new(mm.outputs[2],p.inputs['Base Color']);b_=n('ShaderNodeBump');b_.invert=True;b_.inputs['Distance'].default_value=.04;t_.links.new(v.outputs['Distance'],b_.inputs['Height']);t_.links.new(b_.outputs[0],p.inputs['Normal']);p.inputs['Roughness'].default_value=.8;road=scanned('Road','concrete_floor_worn_001',5,bump=.008,local=False,tint=(1.3,1.1,.9));earth=scanned('Earth','red_dirt_mud_01',4,bump=.03,local=False,tint=(1.25,1.02,.85));lawn=scanned('Lawn','leafy_grass',2.6,bump=.08,local=False,tint=(.50,.74,.30));kerb=stucco('Kerb',(.6,.58,.54),.4)
iron=plain('Black iron',(.012,.012,.014),.35,.6);glass=plain('Window',(.02,.035,.045),.06);tank=plain('Tank',(.01,.01,.012),.45);gilt=plain('Letters',(.62,.40,.10),.35,.7);bronze=plain('Bronze letters',(.12,.07,.03),.4,.7)
bm=bmesh.new();bmesh.ops.create_grid(bm,x_segments=2,y_segments=2,size=500);mesh('Earth',bm,earth,(0,0,-.14))
for i in range(12):
    for j in range(8):x,y=-33+6*i,-32+6*j;o=box((6.002,6.002,.4),road if -8<x+4*(1 if y<0 else 0)<8 and y<16 else earth,(x,y,-.2),bevel=0);travel(o,1+math.hypot(x/6,(y+6)/6)*1.7,13,(0,0,-1.1),.02)
# ---- centre: two guard rooms with a wall and the university's disc between them ----
def room(x,w,t):
    e=empty((x,0,0));box((w,3.0,2.85),white,(0,.1,1.42),e,.02);box((w+.5,3.6,.2),white,(0,.1,2.95),e,.02);box((w+.1,3.1,.35),kerb,(0,.1,.12),e,.01)
    for u in (-.42,.42):box((.74,.06,1.15),glass,(u,-1.42,1.72),e,0)
    for u in (-.82,0,.82):box((.07,.1,1.25),trim,(u,-1.44,1.72),e,.008)
    for z in (1.1,1.72,2.34):box((1.72,.1,.06),trim,(0,-1.44,z),e,.008)
    travel(e,t,20,(0,0,-3.4),.01);return e
room(-2.75,2.5,14);room(2.55,2.1,17)
o=box((3.2,.5,2.0),white,(0,.6,1.0),bevel=.03);travel(o,24,16,(0,0,-2.4));show(o,24)
disc=empty((0,-.35,0));N=48;half=[(1.42*math.cos(math.pi*i/N),.95+1.42*math.sin(math.pi*i/N)) for i in range(N+1)];front([(1.42,0)]+half+[(-1.42,0)],.3,white,(0,0,0),disc,.02)
for r0,r1,m,y in ((1.36,1.30,bronze,-.02),(.92,.88,bronze,-.02)):
    for i in range(N):
        a,b=math.pi*i/N,math.pi*(i+1)/N;bm=bmesh.new();bm.faces.new([bm.verts.new((r*math.cos(t),y,.95+r*math.sin(t))) for r,t in ((r0,a),(r0,b),(r1,b),(r1,a))]);mesh('Ring',bm,m,(0,0,0),disc)
F='/System/Library/Fonts/Supplemental/Arial Bold.ttf';word='SATAVAHANA UNIVERSITY'
for i,c in enumerate(word):
    if c==' ':continue
    a=math.radians(168-156*i/(len(word)-1));l=lettering(c,F,.25,.015,gilt,(1.02*math.cos(a),-.03,.95+1.02*math.sin(a)),disc);l.rotation_euler=(math.pi/2,-(a-math.pi/2),0)
outline=[(.52*math.cos(t),1.42+.62*math.sin(t)) for t in [math.pi*i/18 for i in range(19)]]+[(-.52,.7),(.52,.7)]
front(outline,.05,bronze,(0,-.05,0),disc);front([(x*.86,.72+(z-.7)*.9) for x,z in outline],.03,white,(0,-.08,0),disc)   # plain niche in place of the crest
for k in range(5):rod((-.3+.15*k,-.12,.82),(-.3+.15*k,-.12,1.5+.18*math.cos((k-2)*.7)),.02,bronze,disc)
box((3.1,.7,.55),white,(0,-.25,.27),disc,.06);travel(disc,44,18,(0,0,-3.0),.01);show(disc,44)
# ---- stone half-round pillars, each with a maroon blade on its outer face ----
def tower_(x,s,h,t):
    pts=[(1.0*math.cos(a),.95*math.sin(a)) for a in [math.pi*(i/20)-math.pi/2 for i in range(21)]]
    pts=[(-s*u,v) for u,v in pts];pts=pts if s<0 else pts[::-1];o=extrude(pts,h-2.9,pebble,(x,.1,3.0));travel(o,t,18,(0,0,-h),.008);show(o,t)
tower_(-3.0,-1,5.9,34);tower_(2.9,1,5.3,37)
# ---- the wings: maroon beams that spring from the pillars and sweep up and out ----
def wing(s,x0,span_,z0,rise,t,w=2.1):
    """Beam cross-section w deep, following a rising curve that flattens and tips at the end."""
    c=[]
    for i in range(41):u=i/40;c.append((s*(x0+span_*u),z0+rise*math.sin(u*1.75)/math.sin(1.571)*(1-.0*u)))
    e=empty((s*x0,0,z0));bm=bmesh.new();th=.42
    for a,b in zip(c,c[1:]):
        v=[bm.verts.new((p[0]-s*x0,y,p[1]-z0+q)) for p in (a,b) for y in (-w/2,w/2) for q in (0,th)]
        for f in ((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(1,5,7,3),(0,2,6,4)):bm.faces.new([v[i] for i in f])
    bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=.0005);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);mesh('Wing',bm,red,(0,0,0),e)
    hinge(e,t,26,(0,s*1.35,0),.03);show(e,t);b=box((.42,w,z0+.2),red,(s*x0-s*.05,0,(z0+.2)/2),bevel=.02);travel(b,t-14,18,(0,0,-z0-.4),.008);show(b,t-14);return c
Lw=wing(-1,4.05,8.3,4.6,3.6,58);Rw=wing(1,3.75,6.2,4.2,2.7,64)
# ---- white S-shaped pylons that catch the tips ----
def pylon(s,x,top,t,k=1.0):
    """Head curls out under the beam, waist pinches in, foot curls the other way. x is the waist."""
    def spine(u):   # outer edge from ground to head
        return (x+s*k*(.95*math.sin(u*math.tau*.98+.35)*(1 if u<.5 else 1.08)),top*u)
    n=44;outer=[spine(i/n) for i in range(n+1)]
    inner=[]
    for i in range(n+1):
        u=i/n;wd=k*(1.0+.62*(2*abs(u-.47))**2.2+(1.5*max(0,u-.80)/.2 if u>.8 else 0));inner.append((x-s*k*(.95+wd*.55),top*u) if u<.8 else (x-s*k*(.95+wd*.55+.6*((u-.8)/.2)**2),top*u))
    pts=outer+inner[::-1];pts=pts if s<0 else pts[::-1]
    e=empty((0,0,0));front([(a,b) for a,b in pts][::-1],.95,white,(0,-.48,0),e,.02)
    for a,b in zip(outer,outer[1:]):
        o=rod((a[0]+s*.02,-.0,a[1]),(b[0]+s*.02,0,b[1]),.085,red,e,10);o.scale.y=1;o=rod((a[0]-s*.10,-.5,a[1]),(b[0]-s*.10,-.5,b[1]),.05,red,e,8)
    for u,q in ((.80,1),(.17,-1)):   # maroon half-moons
        cx,cz=spine(u);cx-=s*k*.80;r=.52*k;m=[(cx+r*math.cos(a),cz+r*1.02*math.sin(a)) for a in [math.pi*i/20*q+(.35*s) for i in range(21)]];o=front(m,.05,red,(0,-.52,0),e)
    travel(e,t,20,(0,0,-top-.5),.006);show(e,t);return e
pylon(-1,-10.9,7.75,40);pylon(1,8.85,6.55,44,.86)
# ---- the thin white arch over the middle drops in last ----
arch=empty((0,0,0));bm=bmesh.new();c=[(-3.1+6.0*i/48,5.75-.45*i/48+1.95*math.sin(math.pi*i/48)**.8) for i in range(49)]
for a,b in zip(c,c[1:]):
    v=[bm.verts.new((p[0],y,p[1]+q)) for p in (a,b) for y in (-.95,1.15) for q in (0,.2)]
    for f in ((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(1,5,7,3),(0,2,6,4)):bm.faces.new([v[i] for i in f])
bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=.0005);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);mesh('Arch',bm,white,(0,0,0),arch,True);travel(arch,82,18,(0,0,9),.012);show(arch,82)
for x in (-1.75,1.55):
    e=empty((x,1.0,3.05));rod((0,0,0),(0,0,1.05),.5,tank,e,28)
    for z in (.25,.5,.75):rod((0,0,z),(0,0,z+.05),.53,tank,e,28)
    rod((0,0,1.05),(0,0,1.18),.22,tank,e,20);travel(e,70,12,(0,0,2.5));show(e,70)
# ---- wrought iron gates, side walls ----
for x,s in ((-9.6,1),(-4.35,-1),(4.1,1),(8.0,-1)):
    e=empty((x,.3,0));w=2.55 if x<0 else 1.9;iron_gate(w,2.7 if x<0 else 2.4,3.5 if x<0 else 2.9,iron,e,s,66);key(e,'rotation_euler',[(100,Vector((0,0,0))),(134,Vector((0,0,s*1.15)))])
for s,x in ((-1,-12.2),(1,9.9)):
    o=box((12,.35,2.2),white,(x+s*6,.2,1.1),bevel=.02);travel(o,46,16,(0,0,-2.5));show(o,46);o=box((12.2,.5,.16),red,(x+s*6,.2,2.26),bevel=.02);travel(o,56,14,(s*14,0,0));show(o,56)
# ---- garden in front, campus and boulder hill behind ----
def bed(x,y,rx,ry,t):
    P_=[(rx*math.cos(a*math.tau/48),ry*math.sin(a*math.tau/48)) for a in range(48)];o=extrude([(a*1.05,b*1.07) for a,b in P_],.26,kerb,(x,y,0));travel(o,t,14,(0,0,-.5));show(o,t);o=extrude(P_,.30,lawn,(x,y,0));travel(o,t+3,14,(0,0,-.6));show(o,t+3)
    for i in range(int(rx*ry*26)):
        a,q=R(0,6.28),R(0,1)**.5*.93;o=tuft((x+rx*q*math.cos(a),y+ry*q*math.sin(a),.28),R(.05,.11),i,.05);show(o,t+16)
bed(0,-4.3,3.6,2.1,48)
hedge((-3.0,-3.0,.28),(-1.7,-3.0,.28),.6,72,.6,.4);hedge((1.7,-3.0,.28),(3.0,-3.0,.28),.6,72,.6,.4);hedge((-2.4,-5.6,.28),(2.4,-5.6,.28),.32,76,.45,.6)
bed(-13.6,-6.4,4.4,2.6,46);bed(13.5,-7,5.2,3.4,48);hedge((-17,-5.8,.28),(-10.4,-5.8,.28),.6,74,.7,.55);hedge((-16,-7.6,.28),(-11.4,-7.6,.28),.35,78,.5,.75);hedge((10,-6,.28),(17,-6,.28),.6,74,.7,.5)
def block_(x,y,w,d,h,t):
    e=empty((x,y,0));box((w,d,h),beige,(0,0,h/2),e,.03);box((w+.3,d+.3,.22),trim,(0,0,h+.05),e,.02);n=int(w/3.2)
    for i in range(n+1):box((.45,.35,h+.1),trim,(-w/2+i*w/n,-d/2-.1,h/2),e,.02)
    for i in range(n):
        for k in range(int(h/3.4)):
            c=(-w/2+(i+.5)*w/n,-d/2-.02,1.8+3.4*k);box((1.5,.12,1.4),trim,c,e,.01);box((1.25,.12,1.15),glass,(c[0],c[1]-.03,c[2]),e,0);box((.05,.16,1.15),trim,(c[0],c[1]-.04,c[2]),e,0)
    travel(e,t,26,(0,0,-h-.6),.004);show(e,t)
block_(-3,46,44,14,7.4,26);block_(-34,52,30,14,7.4,30);block_(30,52,30,14,7.4,32);block_(-3,43,13,10,9.2,38)
hill=weathered('Hill rock','rock_face_03',6,(.72,.58,.46),(.42,.36,.32),.12)
green=scanned('Hill scrub','leafy_grass',5,bump=.3,local=False,tint=(.42,.55,.24));hills(green,[(-8,112,62,21),(52,130,60,15),(-70,125,60,16)],3)
for i in range(46):
    x=random.gauss(-8,17);y=112+R(-26,12);d=min(1,math.hypot(x+8,y-112)/62);z=21*(1-d*d)**1.5*.9;boulder(hill,(x,y,z),(R(2,5),R(2,4),R(1.8,4.4)),i,R(0,6),4)
for i,(x,y,z,a) in enumerate(((-12,104,20,7),(-4,106,21,6),(-8,107,26,5),(3,105,18.5,5.5),(-20,106,17,5.5))):boulder(hill,(x,y,z),(a,a*.85,a*.9),i+3,i*1.3,5)
for k in range(130):
    x=R(-75,65);y=R(80,112);d=min(1,math.hypot(x+8,y-112)/62);plant(('shrub_02','jacaranda_tree','island_tree_02')[k%3],(x,y,max(0,21*(1-d*d)**1.5*.85)-.2),R(3,6),R(0,6))
for k,(x,y,h) in enumerate(((-17,8,7),(-24,14,9),(14.5,9,7),(20,15,9),(-13,22,7),(9,22,6.5),(27,6,8),(-29,5,8),(1,24,5.5))):o=plant(('island_tree_02','jacaranda_tree')[k%2],(x,y,-.1),h,k*2.3);t=36+k*3;travel(o,t,24,(0,0,-h-1),.01);show(o,t)
for k in range(60):
    x,y=R(-40,40),R(9,36)
    if abs(x+7)<3.5 or abs(x-6)<2.5:continue
    o=plant(('shrub_02','shrub_04')[k%2],(x,y,-.05),R(.8,2.2),R(0,6));show(o,40);travel(o,40+k*.3,14,(0,0,-2.5))
for k in range(2200):
    x,y=R(-34,-8),R(-22,-1)
    if x+4<-8.2 and ((x+13.6)/4.7)**2+((y+6.4)/2.9)**2>1:o=sprig('grass_medium_02','abcde'[k%5],(x,y,-.05),R(.7,1.5),R(0,6)) if noise.fractal(Vector((x*.3,y*.3,1)),1,2,4)>-.15 else tuft((x,y,-.02),R(.07,.22),k,.35);show(o,40+R(0,20))
hedge((-24,-11.6,0),(-13.6,-11.2,0),.45,78,.6,.6);hedge((-24,-12.8,0),(-14.2,-12.4,0),.35,80,.6,.8)
sunsky('spruit_sunrise',.42,math.radians(35));sunlamp((.74,-.44,.34),7.0,(1,.70,.42),.012)
mist(.0026,(320,320,40),(0,60,18))
shoot([(1,(-6,-11,1.1),(-1,0,2.0)),(48,(-15.5,-13.5,1.7),(-3,1.5,3.4)),(100,(-18.4,-18.6,2.5),(-2.6,2,4.0)),(144,(-16.4,-21,3.0),(-1.4,2,4.2))],25,3.2)
scene.view_settings.exposure=.35
render(int(width),int(samples),frames(span),folder)
