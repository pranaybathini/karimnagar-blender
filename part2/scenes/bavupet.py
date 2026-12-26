"""Bavupet granite factory: a covered shed assembling itself at night. 144 frames at 24 fps.
blender -b --factory-startup -P scenes/bavupet.py -- WIDTH SAMPLES FRAMES FOLDER
FRAMES is a comma list or first-last."""
import sys,os
sys.path.insert(0,os.path.abspath('scenes'))
from common import *
width,samples,span,folder=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.render.fps=24;scene.frame_end=144
random.seed(7);R=random.uniform

dirt=scanned('Red earth','red_dirt_mud_01',3.5,bump=.06,wet=.3,local=False)
concrete=scanned('Shed floor','concrete_floor_worn_001',4,bump=.01,wet=.4,local=False,tint=(.86,.83,.78))
wall=scanned('Limewash','concrete_floor_worn_001',5,bump=.02,tint=(1.0,.97,.9))
sheet=scanned('Roof sheet','corrugated_iron_02',2.4,metal=.6,bump=.03)
rust=scanned('Old steel','rusty_metal_02',1.6,metal=.55,bump=.008,tint=(.34,.24,.2))
paint=scanned('Machine paint','green_metal_rust',2.2,metal=.2,bump=.005,tint=(.35,.62,1.0))
steel=plain('Blade steel',(.23,.25,.28),.42,1);window=plain('Window',(.25,.4,.62),.3,0,1.2)
tube=plain('Tube light',(.93,.96,1),.4,0,16)
TAN=((.012,.009,.008),(.085,.04,.025),(.03,.026,.025));RED=((.035,.012,.01),(.2,.05,.032),(.02,.016,.016));BLACK=((.006,.006,.007),(.025,.026,.03),(.09,.09,.1))
polished=[granite('Tan Brown',*TAN),granite('Maple Red',*RED),granite('Black',*BLACK)]
sawn=granite('Sawn edge',(.10,.095,.09),(.17,.15,.14),(.05,.05,.05),polish=.1)

def show(o,f):
    """Keep a part out of the picture until frame f."""
    key(o,'hide_render',[(1,f>1),(max(1,int(f)),False)])
    for c in o.children_recursive:key(c,'hide_render',[(1,f>1),(max(1,int(f)),False)])

# ---- ground and floor plates ----
W,EAVE,RISE=10.5,6.0,2.6;Y0,BAY,NB=-3.0,5.2,7
bm=bmesh.new();bmesh.ops.create_grid(bm,x_segments=160,y_segments=160,size=80)
for v in bm.verts:
    d=max(abs(v.co.x)-13,abs(v.co.y-12)-22,0);v.co.z=-.02+min(1,d/6)*(noise.noise(v.co*.22)*.5+noise.noise(v.co*.9)*.12)
mesh('Ground',bm,dirt,smooth=True)
for i in range(6):
    for j in range(11):
        o=box((3.96,3.96,.5),concrete,(-10+4*i,-8+4*j,-.13),bevel=.03);travel(o,1+j*1.5+abs(i-2.5)*2.5,18,(0,0,-1.2))
for x,y,r,t,dr in [(-3.6,-11.6,1.7,20,1),(-.45,-12.0,1.3,15,-1.33),(2.05,-11.7,1.05,12,1.67)]:
    e=empty((x,y,.05));g=gear(r,t,.22,rust,(0,0,0),e);spin(g,2,.6*dr,1,90)
    key(e,'location',[(1,(x,y,.05)),(58,(x,y,.05)),(78,(x,y,-.8))])

# ---- portal frames: posts telescope, rafters hinge up to the ridge ----
slope=math.atan2(RISE,W);raf=math.hypot(W,RISE)
for i in range(NB):
    y=Y0+BAY*i;t=8+i*3
    for s in (-1,1):
        box((.7,.7,.3),concrete,(s*W,y,.2));o=ibeam(EAVE,.4,.24,rust,(s*W,y,0));o.rotation_euler.z=math.pi/2;travel(o,t,20,(0,0,-EAVE-.4))
        e=empty((s*W,y,EAVE));e.rotation_euler.y=-s*slope if s<0 else -s*slope+math.pi
        e.rotation_euler=(0,(-slope if s<0 else math.pi+slope),0)
        b_=ibeam(raf,.36,.2,rust,(0,0,0),e);b_.rotation_euler=(0,math.pi/2,0)
        hinge(e,t+14,20,(0,(1.45 if s<0 else -1.45),0));show(e,t+14)
    if i:
        p=box((1.7,.16,.09),tube,(-4.2,y-BAY/2,EAVE+.55),None,.01);q=box((1.7,.16,.09),tube,(4.2,y-BAY/2,EAVE+.55),None,.01)
        for l in (p,q):travel(l,60+i*2,14,(0,0,1.6));show(l,60+i*2)
for s in (-1,1):          # purlins
    for k in range(5):
        x=s*W*(1-k/5);z=EAVE+RISE*k/5+.24;o=box((.08,BAY*(NB-1)+1,.12),rust,(x,Y0+BAY*(NB-1)/2,z),None,.01);travel(o,42+k*3,18,(0,44,0),.002);show(o,42+k*3)
def corrugated(w,l):
    bm=bmesh.new();n=int(w/.045);rows=[[bm.verts.new((-w/2+w*i/n,y,.028*math.sin(i*math.tau/5))) for i in range(n+1)] for y in (-l/2,l/2)]
    for i in range(n):bm.faces.new((rows[0][i],rows[0][i+1],rows[1][i+1],rows[1][i]))
    return bm
clear=plain('Roof light',(.32,.42,.6),.4,0,.5)
L=BAY*(NB-1)+2;n=int(L/1.24)
for s in (-1,1):          # sheets run up each slope from the eave and lock
    for i in range(n):
        e=empty((s*(W+.4),Y0-.6+1.24*i,EAVE+.24));e.rotation_euler=(0,0,s*math.pi/2)
        a=empty((0,0,0),e);a.rotation_euler=(slope,0,0)
        o=mesh('Sheet',corrugated(1.32,raf+.5),clear if i%6==3 else sheet,(0,raf/2+.2,.02*(i%2)),a,True)
        t=50+i*.95+(s>0)*2;travel(o,t,16,(0,-raf-2,0),.008);show(o,t)
for s in (-1,1):          # side walls rise between the posts
    for i in range(NB-1):
        y=Y0+BAY*(i+.5);e=empty((s*(W+.1),y,0));travel(e,26+i*3,22,(0,0,-EAVE))
        box((.2,BAY-.3,3.4),wall,(0,0,1.7),e,.01);o=mesh('Clad',corrugated(BAY-.1,2.5),sheet,(0,0,4.7),e,True);o.rotation_euler=(math.pi/2,0,math.pi/2)
        if i%2:box((.24,1.5,1.2),window,(0,0,2.1),e,.01)
yb=Y0+BAY*(NB-1)+.3;e=empty((0,yb,0));travel(e,34,26,(0,0,-9));box((2*W,.2,EAVE),wall,(0,0,EAVE/2),e,.01)
tri=extrude([(-W,0),(W,0),(0,RISE)],.15,sheet,(0,0,EAVE),e);tri.rotation_euler.x=math.pi/2
for x in (-6,0,6):box((1.6,.24,1.2),window,(x,-.02,3.4),e,.01)

# ---- rows of standing slabs rise out of the floor, front to back ----
def bundle(x,y,rot,t,mat,n):
    e=empty((x,y,.12));e.rotation_euler.z=rot;r=empty((0,0,0),e);h=R(1.0,1.5);l=R(2.7,3.2)
    for u in (-.9,.9):box((.12,n*.05+.5,.12),rust,(u,0,.06),r,.01)
    for i in range(n):
        o=box((l+R(-.05,.05),.03,h+R(-.03,.03)),sawn if i%4==1 else mat,(R(-.04,.04),(i-n/2)*.047,.13+h/2),r,.003);o.rotation_euler.x=.05
    travel(r,t,18,(0,0,-1.9),.015)
random.seed(21)
for side in (-1,1):
    for row,x in enumerate((3.9,7.6)):
        for j in range(8):
            y=-1.8+j*3.3+row*.7
            if row==0 and 3.4<y<9.4:continue
            bundle(side*x+R(-.12,.12),y,math.pi/2+side*R(.0,.08) if row else side*R(.18,.3),52+j*3.2+row*4,polished[(j+row+(side>0))%3],int(R(8,15)))

# ---- the block arrives on a rail bogie; eight slabs that read as one stone ----
CY,N,LX,TH,HZ=6.4,8,3.6,.24,1.9
for s in (-1,1):
    o=box((.1,27,.12),rust,(s*1.1,CY+7.5,.17),None,.01);travel(o,30,24,(0,30,0),.003)
bog=empty((0,CY,.2));key(bog,'location',[(1,(0,CY+20,-3)),(47,(0,CY+20,-3)),(48,(0,CY+20,.2)),(84,(0,CY,.2)),(144,(0,CY,.2))]);show_from=48
box((4.0,2.6,.3),rust,(0,0,.45),bog)
for x in (-1.1,1.1):
    for y in (-.9,.9):rod((x-.09,y,.2),(x+.09,y,.2),.22,steel,bog,24)
sweep=empty((-3,0,0));core=empty((0,0,0),bog)
cut=granite('Hero stone',*TAN,polish=0,coords=core);hero=granite('Hero polished',*TAN,coords=core,sweep=sweep)
block=empty((0,0,.6+HZ/2),bog);slabs=[]
for i in range(N):
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);bmesh.ops.scale(bm,vec=(LX,TH,HZ),verts=bm.verts)
    bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if e.calc_length()>1],cuts=34,use_grid_fill=True)
    y0=(i-(N-1)/2)*TH
    for v in bm.verts:
        q=v.co+Vector((0,y0,0));d=noise.noise(q*1.7)*.1+noise.noise(q*6)*.035
        if abs(abs(v.co.x)-LX/2)<1e-4:v.co.x+=math.copysign(d,v.co.x)
        if abs(abs(v.co.z)-HZ/2)<1e-4:v.co.z+=math.copysign(d*.8,v.co.z)
    slabs.append(mesh('Slab',bm,hero if i==0 else cut,(0,y0,0),block))
o=slabs[0];y0=o.location.y
key(o,'location',[(114,(0,y0,0)),(131,(0,y0-3.0,-.42))]);key(o,'rotation_euler',[(114,(0,0,0)),(131,(-.07,0,-.12))])
sweep.parent=o;key(sweep,'location',[(112,(-2.3,0,0)),(134,(2.3,0,0))])
rest=empty((0,CY-3.85,0));travel(rest,104,16,(0,0,-1.2))
for x in (-1.2,1.2):box((.14,1.0,.46),rust,(x,0,.35),rest,.01)

# ---- the saw: gantry rises from the floor, blade carriage crosses the stone ----
fr=empty((0,CY,0));travel(fr,56,24,(0,0,-8))
for s in (-1,1):
    box((.7,1.5,4.9),paint,(s*3.5,.9,2.45),fr,.04);box((1.0,2.1,.35),rust,(s*3.5,.9,.2),fr)
    for z in (1.2,2.4,3.6):box((.74,.5,.5),rust,(s*3.5,.05,z),fr,.03)
box((7.9,.9,.8),paint,(0,.9,5.0),fr,.05);box((7.0,.1,.14),steel,(0,.42,5.1),fr,.01);box((7.0,.1,.14),steel,(0,.42,4.8),fr,.01)
CUT=-(N-2)/2*TH;RAD=1.45
car=empty((2.4,0,0),fr);key(car,'location',[(56,(2.35,0,.9)),(84,(2.35,0,.9)),(92,(2.35,0,0)),(114,(-2.35,0,0)),(122,(-2.35,0,1.0))])
box((1.1,.5,1.5),paint,(0,.35,4.7),car,.05);box((.34,.3,2.0),rust,(0,.25,3.6),car,.03)
arbor=empty((0,CUT,2.75),car);spin(arbor,1,30,60,144);pts=[]
for k in range(64):
    for u,q in ((0,RAD),(.72,RAD),(.73,RAD-.09),(.99,RAD-.09)):
        a=math.tau*(k+u)/64;pts.append((q*math.cos(a),q*math.sin(a)))
d=extrude(pts,.03,steel,(0,.015,0),arbor,'Disc');d.rotation_euler.x=math.pi/2
for q in (.3,.4):rod((0,-.05,0),(0,.05,0),q,paint if q<.35 else rust,arbor,36)
for k in range(8):
    t=k*math.tau/8;rod((.22*math.cos(t),-.09,.22*math.sin(t)),(.22*math.cos(t),0,.22*math.sin(t)),.03,steel,arbor,6)
rod((0,CUT,2.75),(0,1.1,2.75),.12,steel,car);guard=[]
for k in range(25):
    a=math.pi*(.04+.92*k/24);guard.append(((RAD+.16)*math.cos(a),(RAD+.16)*math.sin(a)))
for k in range(24,-1,-1):
    a=math.pi*(.04+.92*k/24);guard.append(((RAD-.35)*math.cos(a),(RAD-.35)*math.sin(a)))
g=extrude(guard,.2,paint,(0,CUT+.22,2.75),car,'Guard');g.rotation_euler.x=math.pi/2
# Coolant: streams down the blade and spray thrown out of the cut.
wm,wt,wp=shader('Water');wp.inputs['Base Color'].default_value=(.85,.92,.97,1);wp.inputs['Roughness'].default_value=.08;wp.inputs['Transmission Weight'].default_value=.55
drop=bpy.data.meshes.new('drop');bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=1,radius=1);bm.to_mesh(drop);bm.free();drop.materials.append(wm)
for i in range(620):
    o=link(bpy.data.objects.new('Drop',drop));born=R(90,115);sheet_=i%3==0;life=R(5,9) if sheet_ else R(9,16);r=R(.006,.02);o.scale=(r,r,r*(5 if sheet_ else 1.7))
    bx=2.35-max(0,born-92)/22*4.7
    if sheet_:p=Vector((bx+R(-.9,.9),CY+CUT-.05,R(2.7,3.6)));v=Vector((0,R(-.3,0),-1))
    else:p=Vector((bx+R(-.2,.5),CY+CUT+R(-.05,.05),2.6));v=Vector((R(.8,4.5),R(-2.4,.4),R(.4,3.4)))
    for k in range(5):
        s_=life/24*k/4;o.location=p+v*s_+Vector((0,0,-4.9*s_*s_));o.keyframe_insert('location',frame=born+life*k/4)
    key(o,'hide_render',[(1,True),(int(born)-1,True),(int(born),False),(int(born+life)+1,True)])

# ---- light ----
def strike(l,t):
    e=l.data.energy;key(l.data,'energy',[(1,0),(t,0),(t+1,e*.8),(t+3,e*.15),(t+5,e)])
for i in range(1,NB):
    y=Y0+BAY*(i-.5)
    for x in (-4.2,4.2):l=area((x,y,EAVE+.4),(x*.6,y,0),330,(1,.95,.86),1.8);l.visible_glossy=False;strike(l,68+i*2)
for loc,to,p,c,s in [((-9,-20,8),(0,2,1.5),3000,(.42,.58,1),7),((7,-14,5),(0,3,1.5),1100,(1,.72,.45),3),((3,-15,1.4),(-1,-9,.2),380,(1,.6,.3),2)]:
    l=area(loc,to,p,c,s);l.visible_glossy=False
    if p==3000:key(l.data,'energy',[(1,14000),(50,12000),(84,3000)])   # moonlight carries the opening
# A soft sky glow behind the camera, for the polished face to mirror.
m,t_,p=shader('Glow');nd=t_.nodes;t_.nodes.remove(p);em=nd.new('ShaderNodeEmission');gr=nd.new('ShaderNodeTexGradient');gr.gradient_type='SPHERICAL';mp=nd.new('ShaderNodeMapping');tc=nd.new('ShaderNodeTexCoord')
mp.inputs['Scale'].default_value=(1/17,1/9,1);t_.links.new(tc.outputs['Object'],mp.inputs[0]);t_.links.new(mp.outputs[0],gr.inputs[0])
ml=nd.new('ShaderNodeMath');ml.operation='MULTIPLY';ml.inputs[1].default_value=4.5;t_.links.new(gr.outputs[1],ml.inputs[0]);t_.links.new(ml.outputs[0],em.inputs[1]);em.inputs[0].default_value=(1,.8,.62,1);t_.links.new(em.outputs[0],nd['Material Output'].inputs[0])
bm=bmesh.new();bmesh.ops.create_grid(bm,x_segments=1,y_segments=1,size=1);bmesh.ops.scale(bm,vec=(17,9,1),verts=bm.verts);o=mesh('Glow',bm,m,(-13,-34,8));o.rotation_euler.x=math.pi/2;o.visible_diffuse=False
far=plain('Trees',(.012,.018,.012),.9);bm=bmesh.new();pv=None
for i in range(700):
    t=math.pi*(i/699);q=72;x,y=q*math.cos(t),q*math.sin(t)-4;h=2.6+2.6*abs(noise.noise((i*.06,0,0)))+1.6*noise.noise((i*.31,3,0))+.7*noise.noise((i*1.3,9,0))
    v=(bm.verts.new((x,y,-1)),bm.verts.new((x,y,h)))
    if pv:bm.faces.new((pv[0],v[0],v[1],pv[1]))
    pv=v
mesh('Treeline',bm,far)
fog=bpy.data.materials.new('Mist');fog.use_nodes=True;ft=fog.node_tree;ft.nodes.clear();vs=ft.nodes.new('ShaderNodeVolumeScatter');vs.inputs['Density'].default_value=.0035;vs.inputs['Anisotropy'].default_value=.4
ft.links.new(vs.outputs[0],ft.nodes.new('ShaderNodeOutputMaterial').inputs['Volume']);box((150,150,16),fog,(0,20,7.5),None,0,'Mist')
w=scene.world=bpy.data.worlds.new('Night');w.use_nodes=True;n=w.node_tree.nodes
e=n.new('ShaderNodeTexEnvironment');e.image=bpy.data.images.load(ASSETS+'/night.hdr');w.node_tree.links.new(e.outputs[0],n['Background'].inputs[0]);n['Background'].inputs[1].default_value=.16

# ---- one move: gears at ground level, up over the slabs, down to the polished face ----
cam=bpy.data.cameras.new('Camera');co=scene.camera=link(bpy.data.objects.new('Camera',cam))
cam.sensor_fit='VERTICAL';cam.sensor_height=36;cam.lens=27;cam.dof.use_dof=True;cam.dof.aperture_fstop=2.8
path=[(1,(-5.6,-18.0,2.0),(-.8,-9,.6)),(40,(-5.2,-18.4,3.6),(0,1,3.0)),(84,(-1.6,-13.0,4.2),(0,CY,3.2)),(116,(1.0,-7.6,3.2),(0,CY-1,2.5)),(144,(1.5,-5.0,2.3),(0,CY-3.4,1.75))]
aim=empty((0,0,0))
for f,p,t in path:
    co.location=p;co.keyframe_insert('location',frame=f);aim.location=t;aim.keyframe_insert('location',frame=f)
c=co.constraints.new('TRACK_TO');c.target=aim;c.track_axis='TRACK_NEGATIVE_Z';c.up_axis='UP_Y';cam.dof.focus_object=aim
frames=[int(x) for x in span.split(',')] if '-' not in span else range(int(span.split('-')[0]),int(span.split('-')[1])+1)
scene.view_settings.exposure=.35
render(int(width),int(samples),frames,folder)
