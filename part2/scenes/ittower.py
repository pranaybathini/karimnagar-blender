"""Karimnagar IT Tower assembling at blue hour. 144 frames at 24 fps.
blender -b --factory-startup -P scenes/ittower.py -- WIDTH SAMPLES FRAMES FOLDER"""
import sys,os
sys.path.insert(0,os.path.abspath('scenes'))
from common import *
width,samples,span,folder=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.render.fps=24;scene.frame_end=144;random.seed(4);R=random.uniform

grass=scanned('Lawn','leafy_grass',3,bump=.08,local=False,tint=(.75,.9,.6))
pavers=scanned('Pink pavers','interlocking_concrete_pavers',2.2,bump=.012,wet=.02,local=False,tint=(1.7,1.42,1.32))
conc=plain('Slab concrete',(.36,.355,.34),.8);white=plain('White render',(.6,.59,.56),.75)
def clad(n,c,r=.32,m=.35):return plain(n,c,r,m)
light=clad('Silver panel',(.52,.54,.56));grey=clad('Grey panel',(.105,.112,.125));red=plain('Red fin',(.62,.012,.016),.28)
black=granite('Black granite',(.006,.006,.007),(.02,.021,.024),(.05,.05,.055));frame=plain('Mullion',(.72,.75,.76),.3,.8);steel=plain('Porch steel',(.68,.78,.76),.35,.5);dark=plain('Void',(.02,.022,.025),.6)
def glassy(name,tint,rough=.02):
    m,t,p=shader(name);n=t.nodes.new;t.nodes.remove(p);tr=n('ShaderNodeBsdfTransparent');tr.inputs[0].default_value=(*tint,1);g=n('ShaderNodeBsdfGlossy');g.inputs['Roughness'].default_value=rough;g.inputs[0].default_value=(.72,.86,1,1)
    f=n('ShaderNodeFresnel');f.inputs[0].default_value=1.9;x=n('ShaderNodeMixShader')
    for a,b_ in ((f.outputs[0],x.inputs[0]),(tr.outputs[0],x.inputs[1]),(g.outputs[0],x.inputs[2]),(x.outputs[0],t.nodes['Material Output'].inputs[0])):t.links.new(a,b_)
    return m
glass=glassy('Blue glass',(.42,.6,.74));clearg=glassy('Porch glass',(.72,.86,.86))

# ---- ground ----
bm=bmesh.new();bmesh.ops.create_grid(bm,x_segments=2,y_segments=2,size=260);mesh('Field',bm,grass,(0,60,-.06))
for i in range(9):
    for j in range(9):
        o=box((7.97,7.97,.6),pavers,(-32+8*i,-24+8*j,-.25),bevel=.02);travel(o,1+math.hypot(i-4,j-3)*2.4,16,(0,0,-1.5))

# ---- structure: columns, then floor slabs climbing them ----
X,D=14.0,38.0;LV=[5.0,8.7,12.4,16.1,19.8,23.5]
def rise(o,t,d,n=18):travel(o,t,n,(0,0,-d),.012)
for i,x in enumerate((-12.6,-5.6,4.6,9.4,13.2)):
    for j,y in enumerate((.9,9,17,25,33,37)):
        t=8+i*1.5+j*2;h=5.0 if j==0 and x<8 else 23.4
        o=box((.95,.95,h),light if j<2 else conc,(x,y,h/2),bevel=.03);rise(o,t,h+.6,30)
        if j==0:o=box((1.04,1.04,1.5),black,(x,y,.75),bevel=.02);rise(o,t+20,2.2)
for k,z in enumerate(LV):
    o=box((2*X-.5,D-.6,.42),white,(0,D/2,z-.21),bevel=.02);travel(o,22+k*4.5,18,(0,0,-z-1),.008)
core=box((13,D-13,18.4),white,(1.5,8+(D-13)/2+3,14.2),bevel=.02);rise(core,34,25,26)
# Ceiling lights and desks behind the glass; every floor strikes in turn.
for k in range(5):
    m,t_,p=shader(f'Office light {k}');p.inputs['Emission Color'].default_value=(1,.83,.6,1);s_=p.inputs['Emission Strength'];on=98+k*4
    for f,v in ((1,0),(on,0),(on+1,13),(on+3,2),(on+5,15)):s_.default_value=v;s_.keyframe_insert('default_value',frame=f)
    z=LV[k+1]-.5
    for y in range(2,36,3):
        for x in (-11.5,-8.5) if y>4 else (-11.5,-8.5,-3,0,3):
            if R(0,1)<.82:o=box((1.3,.3,.06),m,(x,y,z),bevel=0);show(o,60)
    for y in range(3,34,3):
        o=box((1.5,.7,.75),dark,(-10.5+R(-.5,.5),y,LV[k]+.4),bevel=0);show(o,60)
    l=area((-10,16,z-.1),(-10,16,0),1500,(1,.82,.6),5);l.visible_glossy=False;key(l.data,'energy',[(1,0),(on,0),(on+1,1200),(on+3,200),(on+5,1500)])

# ---- skin: every panel flies in from just outside the wall and seats itself ----
def tile(mat,x0,x1,z0,z1,nx,nz,put,t0,step=.5,gap=.03,th=.1,far=7,order=None,bars=False):
    """Panels over a rectangle. put(u,z) gives position and Z rotation for the wall."""
    w=(x1-x0)/nx;h=(z1-z0)/nz
    for i in range(nx):
        for j in range(nz):
            loc,rz,out,*lean=put(x0+w*(i+.5),z0+h*(j+.5));e=empty(loc);e.rotation_euler=(lean[0] if lean else 0,0,rz)
            box((w-gap,th,h-gap),mat,(0,0,0),e,.012)
            if bars:
                box((.07,.16,h),frame,(-w/2,-.03,0),e,.01);box((w,.16,.07),frame,(0,-.03,-h/2),e,.01)
            t=t0+(i+j)*step;travel(e,t,13,Vector(out)*far,.01);show(e,t)
front=lambda y:(lambda u,z:((u,y,z),0,(0,-1,0)))
left=lambda x:(lambda u,z:((x,u,z),-math.pi/2,(-1,0,0)))
tile(grey,-14,-6.6,22.3,23.5,5,1,front(-.45),58);tile(grey,-14,-6.6,5.0,6.0,5,1,front(-.45),50)
tile(grey,-14,-13.1,6,22.3,1,11,front(-.45),50);tile(grey,-7.5,-6.6,6,22.3,1,11,front(-.45),52)
tile(glass,-13.1,-7.5,6,22.3,5,11,front(-.3),62,bars=True,th=.05)
tile(light,-6.6,-3.6,5,23.5,2,5,front(-.05),54)
for z in LV[:5]:
    o=box((.95,.12,1.5),glass,(-5.1,-.16,z+1.9),bevel=0);travel(o,76,12,(0,-5,0));show(o,76)
    for a,b_ in (((1.1,.1,.08),(0,.78)),((1.1,.1,.08),(0,-.78)),((.08,.1,1.6),(-.5,0)),((.08,.1,1.6),(.5,0)),((.06,.1,1.5),(0,0))):o=box(a,frame,(-5.1+b_[0],-.2,z+1.9+b_[1]),bevel=.01);travel(o,78,12,(0,-5,0));show(o,78)
def swell(u,z):   # the central bay leans out to its crease, then back to the roof
    k=(z-5)/(19-5) if z<19 else 1-(z-19)/4;return (u,-.35-1.35*max(0,min(1,k)),z),0,(0,-1,0),.096 if z<19 else -.326
tile(glass,-3.1,4.0,5.2,19,7,9,swell,66,bars=True,th=.05);tile(glass,-3.1,4.0,19,22.9,7,3,swell,71,bars=True,th=.05)
for x in (-3.4,4.3):   # red fins follow the same crease
    pr=[(.4,5.0),(-.75,5.0),(-2.35,19),(-.95,23.1),(.4,23.1)]
    f=extrude([(a,b_) for a,b_ in pr],.42,red,(x-.21,0,0),None,'Fin');f.rotation_euler=(math.pi/2,0,math.pi/2);rise(f,72,26,24)
o=box((7.6,.6,.35),red,(.45,-.55,4.95),bevel=.03);travel(o,84,14,(0,-6,0));show(o,84)
tile(grey,4.6,14,22.0,23.5,6,1,front(-.05),60);tile(light,-14,14,23.5,24.6,14,1,front(-.05),70);tile(grey,4.6,14,4.5,5.4,6,1,front(-.05),56)
for z in (12.4,19.8):   # open terraces on the right
    for h in (.35,.7,1.05):o=rod((4.8,.2,z+h),(13.8,.2,z+h),.03,frame);travel(o,86,14,(12,0,0));show(o,86)
    for x in range(5,14):o=rod((x,.2,z),(x,.2,z+1.05),.025,frame);rise(o,88,1.4,10);show(o,88)
o=box((.2,9,18),white,(5,5,14),bevel=.01);rise(o,48,25)
for z in LV[:5]:
    for x in (7,10.5):o=box((1.6,.1,2.3),glass,(x,11.0,z+1.2),bevel=0);show(o,66)
o=box((9,.3,18.4),white,(9.5,11.2,14.2),bevel=.01);rise(o,44,25)
# long west side
tile(black,3.5,38,0,5.6,14,3,left(-14.02),46,.35);tile(grey,0,38,5.6,8.7,16,2,left(-14.1),52,.35)
tile(grey,0,4.2,8.7,23.5,2,8,left(-14.1),58,.4);tile(glass,4.2,32,9.0,21.8,18,9,left(-14.75),60,.55,bars=True,th=.05)
tile(grey,4.2,32,21.8,23.5,12,1,left(-14.1),70,.35);tile(light,32,38,8.7,23.5,3,6,left(-14.1),72,.35);tile(light,0,38,23.5,24.6,16,1,left(-14.1),76,.3)
for y in range(5,37,4):
    for z in (7.1,3.6):
        o=box((.12,1.5,1.3),glass,(-14.24,y,z),bevel=0);show(o,76);travel(o,76,12,(-5,0,0))
        for a,b_ in (((.12,1.7,.09),(0,.68)),((.12,1.7,.09),(0,-.68)),((.12,.09,1.4),(-.8,0)),((.12,.09,1.4),(.8,0)),((.12,.07,1.3),(0,0))):o=box(a,frame,(-14.28,y+b_[0],z+b_[1]),bevel=.01);travel(o,78,12,(-5,0,0));show(o,78)
for y in (4.15,32.05):   # returns that close the gap behind the projecting glass
    o=box((.85,.12,13.2),grey,(-14.42,y,15.4),bevel=.01);travel(o,74,14,(-6,0,0));show(o,74)
# ground floor: dark stone recess and a lit lobby
o=box((26,.3,4.6),black,(0,5.6,2.3),bevel=.01);rise(o,40,6)
lob=plain('Lobby',(1,.8,.55),.5,0,0);sl=lob.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
for f,v in ((1,0),(94,0),(97,.45)):sl.default_value=v;sl.keyframe_insert('default_value',frame=f)
o=box((6.4,.1,3.6),lob,(.6,5.38,1.9),bevel=0);rise(o,46,6)
for i in range(5):o=box((.08,.12,3.6),frame,(-2.6+1.6*i,5.28,1.9),bevel=.01);rise(o,48,6)
for x in (-9,-3,3,9):l=area((x,2.6,4.6),(x,2.6,0),260,(1,.8,.55),1);l.visible_glossy=False;key(l.data,'energy',[(1,0),(94,0),(96,260)])

# ---- steel and glass porch ----
P0,P1,PY,PZ=-3.6,4.6,-10.5,5.0
for i in range(5):
    y=-1.0+(PY+1.0)*i/4;t=78+i*3
    for x in (P0,P1):o=rod((x,y,0),(x,y,PZ),.09,steel);rise(o,t,6,14)
    for z in (PZ,PZ+.75):o=rod((P0,y,z),(P1,y,z),.08,steel);travel(o,t+6,12,(0,-8,0));show(o,t+6)
    for k in range(6):
        a=P0+(P1-P0)*k/6;o=rod((a,y,PZ+(.75 if k%2 else 0)),(a+(P1-P0)/6,y,PZ+(0 if k%2 else .75)),.045,steel);travel(o,t+8,12,(0,-8,0));show(o,t+8)
    if i<4:
        y1=-1.0+(PY+1.0)*(i+1)/4
        for k in range(3):
            a=P0+(P1-P0)*(k+.5)/3;o=box(((P1-P0)/3-.06,abs(y1-y)-.06,.04),clearg,(a,(y+y1)/2,PZ+.86),bevel=0);travel(o,t+13,12,(0,0,5));show(o,t+13)
for x in (P0,P1):o=rod((x,-1,PZ),(x,PY,PZ),.09,steel);travel(o,84,14,(0,-12,0));show(o,84)

# ---- rooftop sign ----
FB='/System/Library/Fonts/Supplemental/Arial Bold.ttf'
for text,z,size,col,t in (('IT TOWER',26.7,2.5,(.95,.03,.03),100),('KARIMNAGAR',25.0,1.55,(.05,.12,.75),104)):
    m=plain(text,col,.35);s_=m.node_tree.nodes['Principled BSDF'];s_.inputs['Emission Color'].default_value=(*col,1);e_=s_.inputs['Emission Strength']
    for f,v in ((1,0),(120,0),(121,1.6),(123,.2),(126,1.1)):e_.default_value=v;e_.keyframe_insert('default_value',frame=f)
    o=lettering(text,FB,size,.12,m,(-7.4,-.1,z));travel(o,t,16,(0,0,-7));show(o,t)
for x in range(-13,-1,2):o=rod((x,.25,24.4),(x,.25,28.6),.05,dark);rise(o,94,5,14);show(o,94)
for z in (25.0,26.6,28.5):o=rod((-13,.25,z),(-3,.25,z),.04,dark);travel(o,98,12,(-12,0,0));show(o,98)

# ---- planting, wall, street lamps ----
for i in range(22):
    a=plant('shrub_02' if i%2 else 'shrub_04',(-12+i*1.2 if not -4<-12+i*1.2<5 else -15.5-R(0,1),-1.5-R(0,.5) if not -4<-12+i*1.2<5 else R(1,30),.05),R(.7,1.2),R(0,6));travel(a,92+i*.6,14,(0,0,-1.6))
for i,(x,y,h) in enumerate([(-27,2,9),(-31,14,11),(-25,26,10),(-36,-3,8),(24,10,10),(29,24,12),(22,34,11),(-30,40,12),(34,4,9)]):
    a=plant('jacaranda_tree',(x,y,-.1),h,R(0,6));travel(a,30+i*4,30,(0,0,-h-1),.01)
warmwin=plain('Town window',(1,.72,.4),.4,0,2.2);warm=plain('Lamp',(1,.8,.5),.4,0,40)
for x,y in ((-20,-8),(-20,10),(14,-13),(19,-5)):
    e=empty((x,y,0));rod((0,0,0),(0,0,6.5),.07,dark,e);rod((0,0,6.4),(1.1,0,6.7),.05,dark,e);box((.6,.2,.08),warm,(1.2,0,6.68),e,.01);rise(e,70,7,18)
    l=area((x+1.2,y,6.5),(x+1.2,y,0),380,(1,.75,.45),.5);key(l.data,'energy',[(1,0),(100,0),(101,300),(103,60),(105,380)])
sky('qwantani_dusk_2_puresky',.36,2.2)
sun=bpy.data.lights.new('Afterglow','SUN');sun.energy=.5;sun.color=(1,.62,.42);sun.angle=.12;o=link(bpy.data.objects.new('Afterglow',sun));o.rotation_euler=(1.15,0,-.9)
for i in range(46):   # distant town and trees
    a=math.pi*(.02+.96*i/45);q=R(75,120);x,y=q*math.cos(a),30+q*math.sin(a)
    if i%3:plant('jacaranda_tree',(x,y,-.2),R(8,13),R(0,6))
    else:
        h=R(5,13);box((R(9,16),R(8,12),h),white,(x,y,h/2),bevel=.05)
        for k in range(int(h/3)):
            for u in (-3,0,3):
                if R(0,1)<.6:box((1.1,.1,1.2),warmwin,(x+u,y-6.1,1.8+3*k),bevel=0)
mist(.0030)
shoot([(1,(-26,-36,2.4),(-3,4,3.5)),(50,(-29,-37,5),(-2,6,10)),(100,(-27,-37,9),(-1,8,13.0)),(144,(-21,-37,11.5),(-1,6,13.6))],25,2.8)
scene.view_settings.exposure=.3
render(int(width),int(samples),frames(span),folder)
