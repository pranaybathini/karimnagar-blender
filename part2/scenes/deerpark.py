"""Karimnagar Deer Park in the afternoon: pillars, ironwork and sign assemble, the gate swings open, a hedge maze grows ring by ring, the boating pond fills, the zoo cages rise and the flight ends at the herd. 216 frames at 24 fps.
blender -b --factory-startup -P scenes/deerpark.py -- WIDTH SAMPLES FRAMES FOLDER"""
import sys,os
sys.path.insert(0,os.path.abspath("scenes"))
from common import *
bpy.ops.wm.read_factory_settings(use_empty=True)
from rocks import *
import chital as herd_file
from chital import *
from campus import hedge
from zoo import *
herd_file.STOP=182;D=40.0
width,samples,span,folder=sys.argv[sys.argv.index("--")+1:]
scene=bpy.context.scene;scene.render.fps=24;scene.frame_end=216
random.seed(8);R=random.uniform
dirt=scanned('Park earth','red_dirt_mud_01',4,bump=.03,local=False,tint=(1.25,1.12,.95));gravel=scanned('Gravel','rocky_gravel',2.5,bump=.02,local=False,tint=(1.5,1.25,1.0));lawn=scanned('Lawn','leafy_grass',3,bump=.12,local=False,tint=(.8,1.2,.45));cap=scanned('Capital','white_rough_plaster',2,bump=.003,tint=(1,.93,.8));rubble=weathered('Pillar stone','rock_face_03',1.2,(1.3,.95,.8),(.6,.5,.5),.02,local=False)
P=lambda n,c,r=.5,m=0:plain(n,c,r,m)
blue,green=P('Pillar blue',(.12,.36,.56)),P('Pillar green',(.02,.22,.11));iron=P('Black iron',(.018,.018,.02),.35,.6);silver=P('Pale iron',(.62,.62,.58),.35,.5);gold=P('Gilt',(.75,.5,.1),.35,.8)
PX,PY,PA,PB=0,30.6,9.6,5.9
def pond(x,y):a=math.atan2((y-PY)/PB,(x-PX)/PA);return math.hypot((x-PX)/PA,(y-PY)/PB)/(1+.05*math.sin(3*a+1)+.03*math.sin(5*a))
xs=[-200,-90,-45]+[-24+.4*i for i in range(121)]+[45,90,200];ys=[-200,-80,-30]+[-14+.4*i for i in range(231)]+[110,200];bm=bmesh.new()
gv=[[bm.verts.new((x,y,-.12-max(0,min(1,(1.03-pond(x,y))/.22))*1.1+.03*noise.noise(Vector((x*.3,y*.3,0))))) for x in xs] for y in ys]
for a,b in zip(gv,gv[1:]):
    for i in range(len(xs)-1):bm.faces.new((a[i],a[i+1],b[i+1],b[i]))
mesh('Lawn',bm,land('Park ground',[('leafy_grass',3,(.28,.44,.14)),('red_dirt_mud_01',4,(.62,.52,.38)),('withered_grass',3,(.32,.40,.16))],.12,4),smooth=True)
for i in range(8):
    for j in range(5):o=box((4.0,4.0,.4),dirt,(-14+4*i,-14+4*j,-.2),bevel=0);travel(o,1+math.hypot(i-3.5,j-3)*2.5,14,(0,0,-1))
W=5.4
def pillar(x,h=3.0,w=.62,t=12):
    t=t*.5
    e=empty((x,0,0));box((w,w,h),blue,(0,0,h/2),e,.015)
    bm=bmesh.new();a=[bm.verts.new((sx*w/2*1.004,-w/2*1.01-d,z)) for d in (0,.012) for sx,z in ((1,0),(1,h),(-1,0))];bm.faces.new(a[3:]);mesh('Diagonal',bm,green,(0,0,0),e)
    box((w*1.35,w*1.35,.12),cap,(0,0,h+.06),e,.02);box((w*1.6,w*1.6,.14),cap,(0,0,h+.19),e,.03);travel(e,t,20,(0,0,-h-.5),.01)
    for k in range(2):
        for a,b in ((-.15,-.15),(.15,-.15),(-.15,.15),(.15,.15)):o=block(rubble,(x+a,b,h+.42+k*.3),(.31,.31,.3),int(R(0,50)),0,4,.02);travel(o,t+18+k*4,10,(0,-1.5,.8));show(o,t+18+k*4)
    o=box((w*1.25,w*1.25,.08),cap,(x,0,h+.9),bevel=.02);travel(o,t+27,10,(0,0,1));show(o,t+27)
for x,t in ((-W/2-.31,12),(W/2+.31,15),(W/2+3.4,20),(-W/2-3.4,20)):pillar(x,t=t)
def bar(a,b,r,m,e):return rod(a,b,r,m,e,8)
def leaf(w,rise,low,high,x,sign,t,name):
    """One gate leaf, hung at x, its top rail sweeping up towards the middle."""
    e=empty((x,0,0),name=name);top=lambda u:low+(high-low)*(.5-.5*math.cos(math.pi*u/w))
    n=int(w/.125)
    for i in range(n+1):
        u=.04+(w-.08)*i/n;z=top(u);o=bar((sign*u,0,.12),(sign*u,0,z),.011 if i%n else .028,iron if i%n else silver,e);travel(o,t+i*.7,12,(0,0,-3.6),.01);show(o,t+i*.7)
        if i%2==0:
            c=bmesh.new();bmesh.ops.create_cone(c,cap_ends=True,segments=6,radius1=.03,radius2=0,depth=.16);q=mesh('Spear',c,gold,(sign*u,0,z+.09),e);travel(q,t+20+i*.6,8,(0,0,.8));show(q,t+20+i*.6)
            c=bmesh.new();bmesh.ops.create_cone(c,cap_ends=True,segments=6,radius1=.022,radius2=0,depth=.12);q=mesh('Spear',c,gold,(sign*(u+.06),0,.86),e);show(q,t+20+i*.6)
    for d,r in ((0,.022),(-.14,.016),(-.42,.02)):
        for i in range(18):a,b=w*i/18,w*(i+1)/18;o=bar((sign*a,0,top(a)+d),(sign*b,0,top(b)+d),r,silver,e);show(o,t+22+i*.4)
    for i in range(int(w/.28)):   # scroll rings between the two upper rails
        u=.16+i*.28
        if u<w-.05:c=bmesh.new();bmesh.ops.create_circle(c,segments=18,radius=.1);q=[(v.co.x,v.co.y) for v in c.verts];c.free();[show(bar((sign*u+q[k][0],0,top(u)-.28+q[k][1]),(sign*u+q[(k+1)%18][0],0,top(u)-.28+q[(k+1)%18][1]),.008,iron,e),t+26) for k in range(18)]
    for z in (.12,.55,.8):o=bar((0,0,z),(sign*w,0,z),.02,silver,e);show(o,t+18)
    return e
L=leaf(W/2-.03,0,2.35,3.75,-W/2,1,18,'Left leaf');Q=leaf(W/2-.03,0,2.35,3.75,W/2,-1,19,'Right leaf')
key(L,'rotation_euler',[(50,Vector((0,0,0))),(76,Vector((0,0,1.5)))]);key(Q,'rotation_euler',[(52,Vector((0,0,0))),(78,Vector((0,0,-1.5)))])
leaf(2.75,0,2.1,2.9,W/2+.64,1,24,'Side right');leaf(2.75,0,2.1,2.9,-W/2-.64,-1,24,'Side left')
# the wavy sign, carried on lattice legs behind the pillars
SW,SH=W+1.7,.98
wave=lambda u:.55*math.exp(-((u+.02)/.24)**2)+.13*math.cos(u*math.tau)*-1
sg=empty((0,.42,5.05));m,t_,p=shader('Park sign');im=t_.nodes.new('ShaderNodeTexImage');im.image=bpy.data.images.load(os.path.abspath('signs/sign-deerpark.png'));t_.links.new(im.outputs[0],p.inputs['Base Color']);p.inputs['Roughness'].default_value=.4
bm=bmesh.new();uv=bm.loops.layers.uv.new();rows=[]
for i in range(61):u=i/60-.5;rows.append([bm.verts.new((u*SW,0,wave(u)+z)) for z in (0,SH)])
for i in range(60):
    f=bm.faces.new((rows[i][0],rows[i+1][0],rows[i+1][1],rows[i][1]))
    for lp,q in zip(f.loops,((i/60,0),((i+1)/60,0),((i+1)/60,1),(i/60,1))):lp[uv].uv=q
mesh('Sign',bm,m,(0,-.09,0),sg)
bm=bmesh.new();rows=[[bm.verts.new((u*SW,y,wave(u)+z)) for y,z in ((-.08,-.05),(.08,-.05),(.08,SH+.05),(-.08,SH+.05))] for u in [i/60-.5 for i in range(61)]]
for a,b in zip(rows,rows[1:]):
    for k in range(4):bm.faces.new((a[k],b[k],b[(k+1)%4],a[(k+1)%4]))
bm.faces.new(rows[0]);bm.faces.new(rows[-1]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);mesh('Sign box',bm,iron,(0,0,0),sg)
for s in (-1,1):
    x=s*(W/2+.55);e=empty((x,.55,0))
    for a in (-.16,.16):rod((a,0,0),(a,0,5.2),.03,iron,e)
    for k in range(12):rod((-.16,0,.3+k*.4),(.16,0,.5+k*.4),.014,iron,e)
    travel(e,30,16,(0,0,-6.4),.006);show(e,30)
travel(sg,42,16,(-12,0,0),.006);show(sg,42)
# ---- the enclosure: posts drive up and chain link unrolls between them ----
FY=25.0+D;pale=P('Fence post',(.5,.5,.48),.8);wire,t_,p=shader('Chain link');wire.node_tree.nodes;n=t_.nodes.new;K=t_.links.new;s=n('ShaderNodeSeparateXYZ');K(n('ShaderNodeNewGeometry').outputs['Position'],s.inputs[0]);mx=None
for sg_ in (1,-1):
    m1=n('ShaderNodeMath');m1.operation='MULTIPLY_ADD';m1.inputs[1].default_value=sg_;K(s.outputs[2],m1.inputs[0]);K(s.outputs[0],m1.inputs[2]);m2=n('ShaderNodeMath');m2.operation='PINGPONG';m2.inputs[1].default_value=.055;K(m1.outputs[0],m2.inputs[0]);m3=n('ShaderNodeMath');m3.operation='LESS_THAN';m3.inputs[1].default_value=.006;K(m2.outputs[0],m3.inputs[0])
    if mx is None:mx=m3.outputs[0]
    else:q=n('ShaderNodeMath');q.operation='MAXIMUM';K(mx,q.inputs[0]);K(m3.outputs[0],q.inputs[1]);K(q.outputs[0],p.inputs['Alpha'])
p.inputs['Base Color'].default_value=(.45,.45,.44,1);p.inputs['Metallic'].default_value=.8;p.inputs['Roughness'].default_value=.4
for i in range(15):
    x=-21+3*i;o=box((.13,.13,2.7),pale,(x,FY,1.35),bevel=.015);t=120+i*1.6;travel(o,t,14,(0,0,-2.9),.01);show(o,t)
    if i<14:
        bm=bmesh.new();v=[bm.verts.new(c) for c in ((x,FY,.05),(x+3,FY,.05),(x+3,FY,2.55),(x,FY,2.55))];bm.faces.new(v);o=mesh('Mesh',bm,wire);travel(o,t+8,12,(-3,0,0),.01);show(o,t+8)
# ---- the herd: walkers come in from both sides and settle among the grazing deer ----
K_,SPEED=herd()
herd_=((-1.0,11.3,-.35,'doe-up',.97),(1.75,13.0,3.5,'stag-up',1.04),(.35,14.0,2.9,'doe-graze2',.84),(-1.5,14.9,.35,'doe-graze',.95),(-2.7,13.9,.15,'stag-graze',1.0),(2.9,14.9,3.3,'doe-graze2',.95),(-.9,16.4,2.7,'doe-walk',.92),(1.9,16.8,.3,'doe-up',.94),(-3.9,17.2,.2,'doe-graze2',.93),(4.6,17.9,3.0,'stag-up',1.0),(.6,18.9,3.3,'doe-graze',.9),(-2.0,19.6,.1,'stag-up',1.02),(2.8,20.4,2.9,'doe-walk',.93),(-5.2,20.6,.3,'doe-up',.95),(5.9,21.2,3.2,'doe-graze',.92),(-.4,21.9,.2,'doe-graze2',.9))
for i,(x,y,r,k,z) in enumerate(herd_):side=-1 if (i*7)%3 else 1;arrive(K_[k],(x,y+D,0),r,z,side*(8.5+.45*(y-11)+i%4*.7),SPEED)
# ---- trees grow in around the clearing ----
near=((-13,2,8.5),(12.5,3,8),(-14,11,10),(13.5,13,10),(-13.5,22,10),(14,21,11),(-13.5,31,10),(13.5,33,11),(-24,39.5,9),(11,40,10),(-18,16,12),(18,26,12))+tuple((x,y+D,h) for x,y,h in ((-27,5,8.5),(8.6,8.5,8),(-28,14,9),(10.5,17,10),(-10.5,27,10),(8.6,24,11),(-3.8,28,12),(3.6,29,13),(0,33,13),(-29,21,10),(14,22,11),(-9,31,12),(10,32,12)))
for k,(x,y,h) in enumerate(near):o=plant(('jacaranda_tree','island_tree_02')[k%2],(x,y,-.1),h,k*2.1);t=16+max(0,y)*1.7;travel(o,t,24,(0,0,-h-1),.01);show(o,t)
for k in range(230):
    y=R(1.5,30+D);s=random.choice((-1,1));w=R(4.4,7.5)+(3.4 if 8<y-D<24 else 0) if y>39 else R(10.6,13.5)
    o=plant(('shrub_02','shrub_04')[k%2],(s*w,y,-.05),R(.6,1.5),R(0,6));t=30+y*1.6+R(0,14);travel(o,t,14,(0,0,-1.8));show(o,t)
def turf(x,y,part,size):o=sprig('grass_medium_02',part,(x,y,-.09),size,R(0,6));t=20+y*1.8+R(0,16);travel(o,t,12,(0,0,-.5));show(o,t)
for k in range(15000):   # the clearing
    y=R(46.5,74);x=R(-13,13);d=noise.fractal(Vector((x*.35,y*.35,3)),1,2,4)+max(0,abs(x)-3.2)*.22-(.55 if y<49 and abs(x)<2.2 else 0)
    if d<-.12:continue
    turf(x,y,'abcde'[min(4,int(max(0,abs(x)-3)*.6+R(0,2.6)))],R(1.0,1.8))
for k in range(16000):   # thick where the flight ends
    y=46.6+R(0,1)*14;x=R(-1,1)*(2.4+(y-46)*.5);q=min(1,(y-46.6)/4+abs(x)*.12)
    if noise.fractal(Vector((x*.5,y*.5,5)),1,2,4)>.30-.42*q:turf(x,y,'abcde'[int(R(0,5))],R(.5,.8)+.55*q*R(.3,1))
for k in range(9000):   # round the maze, the shore and the zoo path
    y=R(2,47);x=R(-15,15);q=pond(x,y)
    if q<1.07 or (3.6<y<22.4 and abs(x)<9.4) or (abs(x)<2.6 and (y>36 or y<5)) or (39<y<46.4 and abs(x)<6.2):continue
    if q>1.25 and noise.fractal(Vector((x*.35,y*.35,9)),1,2,4)<-.1:continue
    turf(x,y,'abcde'[int(R(0,5))],R(.9,1.7))
# ---- the puzzle garden: square hedges push up ring by ring from the middle ----
MY=13.0;bm=bmesh.new();bm.faces.new([bm.verts.new((x,MY+y,-.055)) for x,y in ((-9.2,-9.2),(9.2,-9.2),(9.2,9.2),(-9.2,9.2))]);mesh('Maze floor',bm,scanned('Maze gravel','rocky_gravel',2.5,bump=.02,local=False,tint=(1.5,1.2,.92)))
def wall(a,b,t):hedge((a[0],a[1]+MY,0),(b[0],b[1]+MY,0),1.45,t,.62)
for k,(h,gap) in enumerate(((2.0,'back'),(3.8,'left'),(5.6,'front'),(7.4,'back'),(9.0,'front'))):
    t=52+k*7
    for side,(a,b) in dict(front=((-h,-h),(h,-h)),back=((h,h),(-h,h)),left=((-h,h),(-h,-h)),right=((h,-h),(h,h))).items():
        a,b=Vector(a),Vector(b)
        if side==gap or (k==4 and side=='back'):u=(b-a).normalized()*.95;wall(a,-u+(a+b)/2,t);wall(u+(a+b)/2,b,t+4)
        else:wall(a,b,t+'front left back right'.split().index(side))
for a,b,t in (((3.8,-1.2),(5.6,-1.2),92),((-5.6,2.4),(-7.4,2.4),94),((2.0,3.8),(2.0,5.6),92),((-2.6,-5.6),(-2.6,-7.4),95),((7.4,4),(9,4),97),((-7.4,-4.4),(-9,-4.4),97),((-1.2,-3.8),(-1.2,-5.6),93)):wall(a,b,t)
[hedge((-w/2,MY,z),(w/2,MY,z),h,54+int(z*8),w) for w,h,z in ((1.5,.7,0),(1.0,.7,.68),(.6,.8,1.34))]
# ---- the boating pond fills, then the pedal boats drift out ----
wm,t_,p=shader('Pond water');p.inputs['Base Color'].default_value=(.012,.030,.020,1);p.inputs['Roughness'].default_value=.045;p.inputs['IOR'].default_value=1.33;n=t_.nodes.new;q=n('ShaderNodeTexNoise');q.noise_dimensions='4D';q.inputs['Scale'].default_value=1.5;q.inputs['Detail'].default_value=5;t_.links.new(n('ShaderNodeNewGeometry').outputs['Position'],q.inputs[0])
for f,v in ((1,0),(216,2.6)):q.inputs['W'].default_value=v;q.inputs['W'].keyframe_insert('default_value',frame=f)
b_=n('ShaderNodeBump');b_.inputs['Distance'].default_value=.045;t_.links.new(q.outputs[0],b_.inputs['Height']);t_.links.new(b_.outputs[0],p.inputs['Normal'])
shore=lambda a,m:next((PX+PA*d*m*math.cos(a),PY+PB*d*m*math.sin(a)) for d in (1+.05*math.sin(3*a+1)+.03*math.sin(5*a),))
bm=bmesh.new();bm.faces.new([bm.verts.new((*shore(i*math.tau/90,1.05),0)) for i in range(90)]);o=mesh('Pond',bm,wm,(0,0,-.30));travel(o,84,34,(0,0,-1.15),0)
kerb=weathered('Pond kerb','rock_face_03',1.2,(1.15,1.0,.88),(.5,.5,.42),.02,local=False)
for i in range(104):
    a=i*math.tau/104;x,y=shore(a,1.045);o=block(kerb,(x,y,-.10),(R(.40,.5),R(.36,.46),R(.26,.34)),i%50,0,4,.03);o.rotation_euler.z=a+math.pi/2+R(-.12,.12);t=80+i*.28;travel(o,t,10,(0,0,1.6));show(o,t)
for k,(c,x,y,r,dx) in enumerate((((.62,.02,.015),-3.5,27.8,.5,-6),((.70,.36,.01),3.5,30.2,2.5,6),((.01,.10,.42),-3.9,33.0,-.35,-5),((.01,.28,.10),5.6,33.4,3.5,5))):
    o=pedalo(c,(x,y,-.26),r);d=Vector((math.cos(r),math.sin(r),0));show(o,106+k*3)
    key(o,'location',[(f,Vector((x,y,-.26+.022*math.sin(f*.13+k*2)))+d*((f-150)*.022)-Vector((0,0,1.0))*max(0,1-(f-106-k*3)/14)**2) for f in range(106+k*3,217,5)])
    key(o,'rotation_euler',[(f,Vector((.022*math.sin(f*.11+k),.018*math.sin(f*.14+k*3),r+.0012*(f-150)))) for f in range(106,217,5)])
# ---- the mini zoo ----
bm=bmesh.new();bm.faces.new([bm.verts.new((x,y,-.05)) for x,y in ((-2.3,36.9),(2.3,36.9),(1.7,49),(-1.7,49))]);mesh('Zoo path',bm,dirt)
cg,cw,cr=P('Cage green',(.02,.16,.09),.45),stucco('Cage wall',(.62,.55,.36),.6),scanned('Cage roof','corrugated_iron_02',2,.3,bump=.02)
pea,emu,tor=animal('peacock',1.05),animal('emu',1.6,drop=('Object_10',)),animal('tortoise',.34)
for k,(x,y) in enumerate(((-4.3,40.6),(4.3,40.9),(-4.3,44.6),(4.3,44.9))):
    t=112+k*5;cage(x,y,3.4,3.4,2.7,t,cg,cw,cr);s=-1 if x<0 else 1
    for c,dx,dy,r in (((pea,.4,-.5,2.4),(pea,-.7,.7,.6)),((emu,-.3,-.3,-.5),(emu,.8,.8,1.2)),((tor,.9,-.7,-.4),(tor,.6,.3,2.2),(tor,-.4,-.2,.9)),((pea,-.5,-.4,-2.2),))[k]:o=put(c,(x+dx,y+dy,0),r);show(o,t+16)
o=put(emu,(1.7,41.2,-.05),2.95);show(o,130);o=put(pea,(-1.9,42.2,-.05),2.7);show(o,130)
straw=[P('Straw',(.42,.30,.13),.9),P('Leaf litter',(.24,.14,.06),.9)]
for m in straw:
    bm=bmesh.new()
    for k in range(9000):
        x,y=R(-9,9),R(41,25+D);a=R(0,6.3);l=R(.012,.04);w=R(.0004,.001);d=Vector((math.cos(a),math.sin(a),0))*l;s=Vector((-d.y,d.x,0)).normalized()*w;c=Vector((x,y,R(.006,.02)));bm.faces.new([bm.verts.new(q) for q in (c-d-s,c+d-s,c+d+s+Vector((0,0,.01)),c-d+s)])
    mesh('Litter',bm,m)
for k in range(110):plant(('jacaranda_tree','island_tree_02')[k%2],(*random.choice(((R(-60,60),R(38+D,80+D)),(lambda q,y:(q if y<30 or q>0 else q-40,y))(R(17,60)*random.choice((-1,1)),R(0,80)))),-.2),R(9,14),R(0,6))
sunsky('pretoria_gardens',.95,math.radians(118));sunlamp((-.86,.16,.42),8.0,(1,.78,.53),.012)
mist(.0055,(160,120,14),(0,64+D,6));mist(.0009,(80,74,12),(0,34,5.6))
shoot([(1,(-3.2,-8.5,1.0),(0,2,1.7)),(30,(-1.9,-9.6,1.5),(0,2,2.8)),(56,(-.4,-7.4,1.7),(0,5,2.2)),(76,(0,-.6,2.1),(0,9,1.2)),(98,(.3,5.0,8.0),(0,17,-.5)),(120,(.2,16.5,7.4),(0,29.5,-.4)),(142,(-.3,26.5,1.7),(0,38,.7)),(164,(0,36.6,1.35),(0,46,1.15)),(186,(0,44.2,1.2),(0,52.5,1.15)),(216,(.1,47.0,.92),(.1,52.0,1.12))],25,2.0)
cam=scene.camera.data
for f,l in ((1,25),(164,25),(216,35)):cam.lens=l;cam.keyframe_insert('lens',frame=f)
for f,v in ((1,2.0),(70,2.8),(90,5.6),(135,5.6),(160,2.8),(190,2.0)):cam.dof.aperture_fstop=v;cam.dof.keyframe_insert('aperture_fstop',frame=f)
scene.view_settings.exposure=.62
render(int(width),int(samples),frames(span),folder)
