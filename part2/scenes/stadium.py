"""Dr B. R. Ambedkar Stadium at sunset: the ring of stands runs round the oval. 144 frames at 24 fps.
blender -b --factory-startup -P scenes/stadium.py -- WIDTH SAMPLES FRAMES FOLDER"""
import sys,os
sys.path.insert(0,os.path.abspath('scenes'))
from common import *
width,samples,span,folder=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.render.fps=24;scene.frame_end=144;random.seed(21);R=random.uniform
earth=scanned('Red earth','red_dirt_mud_01',6,bump=.05,local=False,tint=(1.05,.98,.88));track=scanned('Track','red_dirt_mud_01',4,bump=.015,local=False,tint=(2.3,1.35,.85));turf=scanned('Turf','sparse_grass',5,bump=.04,local=False,tint=(.85,1.75,.5));road=scanned('Road','concrete_floor_worn_001',5,bump=.004,local=False,tint=(.45,.45,.47));conc=scanned('Concrete','concrete_floor_worn_001',4,bump=.004,tint=(1.3,1.27,1.2))
P=lambda n,c,r=.55,m=0:plain(n,c,r,m)
white=P('White',(.76,.74,.72));pink=P('Pink step',(.62,.25,.36));violet=P('Violet step',(.26,.17,.42));dark=P('Shade',(.03,.03,.035));blue=P('Blue steel',(.03,.17,.5),.35,.4);teal=P('Teal roof',(.03,.42,.47),.3,.3);line_=P('Lime',(.85,.85,.82),.8)
A,B=44.0,72.0   # half axes of the inner edge of the stands: X, Y
bm=bmesh.new();bmesh.ops.create_grid(bm,x_segments=1,y_segments=1,size=700);mesh('Earth',bm,earth,(0,0,-.1))
def arc(a0,a1,prof,mats,n=5,name='arc'):
    """Sweep a (radius offset, height, material) profile along part of the oval. Origin sits at the centre."""
    bm=bmesh.new();rows=[]
    for i in range(n+1):
        a=a0+(a1-a0)*i/n;rows.append([bm.verts.new(((A+d)*math.cos(a),(B+d)*math.sin(a),z)) for d,z,_ in prof])
    for r,s in zip(rows,rows[1:]):
        for k in range(len(prof)-1):bm.faces.new((r[k],s[k],s[k+1],r[k+1])).material_index=prof[k][2]
    for r in (rows[0],rows[-1]):bm.faces.new(r).material_index=0
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);o=mesh(name,bm,None)
    for m in mats:o.data.materials.append(m)
    return o
def oval(d,z,mat,name):
    bm=bmesh.new();bm.faces.new([bm.verts.new(((A+d)*math.cos(i*math.tau/160),(B+d)*math.sin(i*math.tau/160),0)) for i in range(160)]);return mesh(name,bm,mat,(0,0,z))
N=56;S=math.tau/N
o=oval(-13,.05,turf,'Infield');travel(o,4,18,(0,0,-.4))
o=oval(-1,-.02,turf,'Apron');travel(o,2,14,(0,0,-.3))
for i in range(N):o=arc(i*S,(i+1)*S,[(-13,-.3,0),(-13,.07,0),(-4,.07,0),(-4,-.3,0)],(track,));t=10+(i%(N//2))*.9;travel(o,t,12,(0,0,-.6));show(o,t)
for k in range(7):   # lane lines draw themselves round the track
    c=bpy.data.curves.new('lane','CURVE');c.dimensions='3D';c.bevel_depth=.035;sp=c.splines.new('POLY');sp.points.add(160);sp.use_cyclic_u=False
    for i,q in enumerate(sp.points):a=i*math.tau/160-math.pi/2;d=-4.3-1.4*k;q.co=((A+d)*math.cos(a),(B+d)*math.sin(a),.09,1)
    c.materials.append(line_);link(bpy.data.objects.new('lane',c));c.bevel_factor_end=0;c.keyframe_insert('bevel_factor_end',frame=30+k*2);c.bevel_factor_end=1;c.keyframe_insert('bevel_factor_end',frame=80+k*2)
# stepped stands: seat bands in pink, violet and white, with an open arcade behind
steps=[(0,-.3,0),(0,.5,0)]
for k in range(6):steps+=[(.95*k,.5+.48*k,(1,2,0)[k%3]),(.95*(k+1),.5+.48*k,(0,1,2)[k%3])]
steps=[(d,z,m) for d,z,m in steps]+[(5.7,3.9,0),(6.1,3.9,0),(6.1,2.9,3),(5.0,2.9,3),(1.6,.6,3),(1.6,-.3,3)]
gates={7,20,34,48}
for i in range(N):
    t=34+min(i,N-i)*1.5
    if i in gates:
        for s in (0,.75):o=arc((i+s)*S,(i+s+.25)*S,[(0,-.3,0),(0,1.2,0),(5.9,4.6,0),(6.2,4.6,0),(6.2,-.3,0)],(white,),2);travel(o,t,16,(0,0,-5));show(o,t)
        continue
    o=arc(i*S,(i+1)*S,steps,(white,pink,violet,dark));travel(o,t,16,(0,0,-4.6),.015);show(o,t)
    for q in (.02,.5):
        a=(i+q)*S;o=box((.35,.35,3.1),white,((A+5.9)*math.cos(a),(B+5.9)*math.sin(a),1.45),bevel=.02);travel(o,t+4,14,(0,0,-3.6));show(o,t+4)
# pavilion with a blue canopy, on the road side
e=empty((-A-3,-6,0))
box((7,26,3.6),white,(-3,0,1.8),e,.04);box((6,30,3.4),white,(-7.5,0,5.2),e,.04)
for y in range(-12,13,4):
    box((.1,2,1.3),dark,(.52,y,2.2),e,0);rod((3.4,y,0),(3.4,y,6.6),.1,blue,e);rod((3.4,y,6.6),(-4.6,y,7.5),.09,blue,e)
o=box((9.2,27,.16),blue,(-.4,0,7.15),e,.01);o.rotation_euler.y=.11;travel(e,52,22,(0,0,-9),.008);show(e,52)
# curved three-storey complex along the road
RC=70;CX=-A-30+RC
def curved(d0,d1,z0,z1,mat,t,a=.36,n=18):
    bm=bmesh.new();v=[]
    for i in range(n+1):
        q=math.pi-a+2*a*i/n;v.append([bm.verts.new((CX+(RC+d)*math.cos(q),-14+(RC+d)*math.sin(q),z)) for d,z in ((d0,z0),(d1,z0),(d1,z1),(d0,z1))])
    for r,s in zip(v,v[1:]):
        for k in range(4):bm.faces.new((r[k],s[k],s[(k+1)%4],r[(k+1)%4]))
    bm.faces.new(v[0]);bm.faces.new(v[-1]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);o=mesh('Complex',bm,mat);travel(o,t,20,(0,0,-z1-.6),.008);show(o,t);return o
for f in range(3):
    z=.2+3.5*f;curved(0,11,z,z+3.1,white,46+f*8);curved(-.9,11.9,z+3.1,z+3.5,conc,52+f*8);curved(-.8,-.65,z+3.5,z+4.3,white,56+f*8);curved(11.65,11.8,z+3.5,z+4.3,white,56+f*8)
    for i in range(23):
        q=math.pi-.34+.68*i/22
        for d in (-.05,11.05):
            o=box((.14,1.25,1.6),dark,(CX+(RC+d)*math.cos(q),-14+(RC+d)*math.sin(q),z+1.6),bevel=0);o.rotation_euler.z=q;travel(o,60+f*8,14,(0,0,-z-3));show(o,60+f*8)
        if i%2==0:
            for d in (-.75,11.75):o=box((.3,.3,3.1),white,(CX+(RC+d)*math.cos(q),-14+(RC+d)*math.sin(q),z+1.55),bevel=.01);o.rotation_euler.z=q;travel(o,50+f*8,16,(0,0,-z-3.4));show(o,50+f*8)
for y in (-32,2):o=box((6,5,3.4),white,(-A-24.5,y,12.2),bevel=.04);travel(o,78,16,(0,0,-9));show(o,78)
# indoor hall with its arched teal roof and painted front
h=empty((58,92,0));box((34,24,8),white,(0,0,4),h,.05)
bm=bmesh.new();pr=[(-18.4+36.8*i/20,8+4.2*math.sin(math.pi*i/20)) for i in range(21)];a=[bm.verts.new((x,-13,z)) for x,z in pr];b=[bm.verts.new((x,13,z)) for x,z in pr]
for i in range(20):bm.faces.new((a[i],a[i+1],b[i+1],b[i]))
bm.faces.new(a);bm.faces.new(b);mesh('Roof',bm,teal,(0,0,0),h)
for i in range(60):   # abstract mural, no lettering
    x=R(-16,16);c=random.choice(((.7,.06,.04),(.85,.4,.03),(.06,.35,.12),(.05,.2,.6),(.8,.7,.1)));o=box((R(1,3.2),.08,R(1,2.6)),P('Mural',c),(x,-12.05-R(0,.05),R(1.4,7.2)),h,0);o.rotation_euler.y=R(-.7,.7)
travel(h,60,24,(0,0,-13.5),.008);show(h,60)
# lamp poles, goal posts, road
for i,(x,y) in enumerate(((-20,30),(-13,37),(-6,43),(24,34))):
    e=empty((x,y,0));rod((0,0,0),(0,0,11),.1,dark,e);rod((-.9,0,10.6),(.9,0,10.6),.06,dark,e)
    for s in (-.8,0,.8):o=box((.6,.3,.45),P('Flood',(.7,.72,.75),.2,.6),(s,-.2,10.9),e,.02)
    travel(e,84+i*3,20,(0,0,-12),.006);show(e,84+i*3)
for y in (-38,38):
    e=empty((0,y,0));rod((-3.66,0,0),(-3.66,0,2.44),.06,line_,e);rod((3.66,0,0),(3.66,0,2.44),.06,line_,e);rod((-3.7,0,2.44),(3.7,0,2.44),.06,line_,e);travel(e,92,12,(0,0,-3));show(e,92)
box((11,500,.1),road,(-A-50,40,-.04),bevel=0);box((.4,300,1.6),white,(-A-42,20,.7),bevel=.03);box((260,8,.1),road,(80,112,-.04),bevel=0)
for i in range(60):box((.18,3,.02),line_,(-A-50,-190+8*i,.03),bevel=0)
# city and trees
tones=[P(f'House {i}',c,.8) for i,c in enumerate(((.62,.6,.56),(.55,.5,.44),(.66,.64,.62),(.5,.36,.32),(.4,.46,.52)))];bases=[]
for m in tones:
    for k in range(5):
        w,d,q=R(9,16),R(9,16),R(6,15);bm=bmesh.new()
        for sx,sy,sz,x,y,z in [(w,d,q,0,0,q/2),(w*.3,d*.3,2.6,w*.2,d*.2,q+1.3),(w+.5,d+.5,.5,0,0,q)]:bmesh.ops.scale(bm,vec=(1,1,1),verts=[]);g=bmesh.ops.create_cube(bm,size=1);[setattr(v,'co',Vector((v.co.x*sx+x,v.co.y*sy+y,v.co.z*sz+z))) for v in g['verts']]
        n0=len(bm.faces)
        for fl in range(int(q/3)):
            for u in (-.3,0,.3):
                for s in (-1,1):
                    g=bmesh.ops.create_cube(bm,size=1);[setattr(v,'co',Vector((v.co.x*1.2+u*w,v.co.y*.1+s*d/2,v.co.z*1.3+1.7+3*fl))) for v in g['verts']]
                    g=bmesh.ops.create_cube(bm,size=1);[setattr(v,'co',Vector((v.co.x*.1+s*w/2,v.co.y*1.2+u*d,v.co.z*1.3+1.7+3*fl))) for v in g['verts']]
        for i,f in enumerate(bm.faces):f.material_index=int(i>=n0)
        o=mesh('House',bm,m,(0,0,-500));o.data.materials.append(dark);bases.append(o.data)
def clear(x,y):return (x/(A+16))**2+(y/(B+16))**2>1 and not(-A-58<x<-A-8 and y<60) and not(34<x<82 and 72<y<118) and y>-150
c=0
while c<900:
    x,y=R(-330,330),R(-60,620)
    if not clear(x,y) or (abs(x)<75 and y<125):continue
    o=bpy.data.objects.new('House',random.choice(bases));o.location=(x,y,0);o.rotation_euler.z=random.choice((0,.1,-.12,math.pi/2));link(o);c+=1
c=0
while c<330:
    x,y=R(-170,170),R(-150,330)
    if not clear(x,y) or (y<-70 and abs(x-10-.48*(-66-y))<15):continue
    a=plant('jacaranda_tree',(x,y,-.2),R(7,12),R(0,6));c+=1
    if y<100:t=40+R(0,40);travel(a,t,24,(0,0,-14),.008);show(a,t)
sunsky('qwantani_sunset_puresky',.42,math.radians(97));sunlamp((-.12,.98,.16),3.4,(1,.52,.26),.02)
mist(.0011,(900,900,60),(0,250,28))
shoot([(1,(10,-66,2.2),(-2,0,3)),(45,(22,-94,17),(-6,0,2)),(100,(48,-150,50),(-5,0,1)),(144,(58,-166,60),(-6,-2,4))],24.5,11)
scene.view_settings.exposure=.2
render(int(width),int(samples),frames(span),folder)
