"""The living map: Karimnagar district from satellite pictures and measured terrain. The land rises, the border draws itself,
roads light up from the city, then the camera travels to every place by its real coordinates.
blender -b --factory-startup -P scenes/karimnagar_map.py -- WIDTH SAMPLES FRAMES FOLDER [te|en names]
Without 'names' the map has no text at all; with it, only the text is drawn, to be laid over the map in the edit.
Units are kilometres; heights are exaggerated. Shots: see SPANS, printed at start."""
import sys,os,json
sys.path.insert(0,os.path.abspath("scenes"))
from common import *
import numpy as np
from mathutils import Matrix
bpy.ops.wm.read_factory_settings(use_empty=True)
width,samples,span,folder,*rest=sys.argv[sys.argv.index("--")+1:];lang=rest[0] if rest else 'te';names=len(rest)>1   # names: draw only the see-through layer of place names
M=os.path.abspath('cache/map');W,S,E,N=78.90,17.98,79.70,18.70;LA,LO=18.36,79.26;KX=111.32*math.cos(math.radians(18.34));KY=110.7;UP=2.6
xy=lambda lat,lon:((lon-LO)*KX,(lat-LA)*KY)
my=lambda a:np.log(np.tan(np.pi/4+np.radians(a)/2))
# name, Telugu, English, latitude, longitude, closest camera distance
STOPS=[('raikal','రాయికల్ జలపాతం','RAIKAL FALLS',18.1404,79.2911,6.0),('ellandakunta','ఇల్లందకుంట రామాలయం','ELLANDAKUNTA',18.2933,79.5066,6.0),('deerpark','జింకల పార్క్','DEER PARK',18.4072,79.1328,3.4),('ittower','ఐటీ టవర్','IT TOWER',18.4057,79.1294,2.8),('stadium','అంబేద్కర్ స్టేడియం','AMBEDKAR STADIUM',18.4288,79.1277,3.0),('court','జిల్లా కోర్టు','DISTRICT COURT',18.4452,79.1237,2.8),('mahashakti','మహాశక్తి దేవాలయం','MAHASHAKTI TEMPLE',18.4491,79.1168,2.8),('university','శాతవాహన విశ్వవిద్యాలయం','SATAVAHANA UNIVERSITY',18.4552,79.0964,3.4),('bavupet','బావుపేట గ్రానైట్','BAVUPET GRANITE',18.4357,79.0261,4.2)]
OPEN,FIRST=84,36;HOP=[36,36,24,24,24,24,24,24];OUT=96   # every length is a multiple of 12 frames, one beat at 120 bpm
SPANS=[(1,OPEN+FIRST)]
for h in HOP:SPANS.append((SPANS[-1][1]+1,SPANS[-1][1]+h))
SPANS.append((SPANS[-1][1]+1,SPANS[-1][1]+OUT));LAST=SPANS[-1][1];print('SPANS',SPANS)
s=bpy.context.scene;s.render.fps=24;s.frame_end=LAST;random.seed(4)
# ---- land ----
H=np.load(M+'/height.npy').astype(np.float64)/1000;GY,GX=H.shape
for _ in range(2):H[1:-1,1:-1]=(H[1:-1,1:-1]*4+H[:-2,1:-1]+H[2:,1:-1]+H[1:-1,:-2]+H[1:-1,2:])/8
BASE=.18;lon=np.linspace(W,E,GX);lat=np.linspace(N,S,GY)
ed=np.minimum(np.minimum(np.arange(GX)[None,:],np.arange(GX)[None,::-1]),np.minimum(np.arange(GY)[:,None],np.arange(GY)[::-1][:,None]))/90;ed=np.clip(ed,0,1);ed=ed*ed*(3-2*ed)
Z=(np.clip(H,.05,None)-BASE)*UP*ed
def zat(x,y):
    u=(x/KX+LO-W)/(E-W)*(GX-1);v=(N-(y/KY+LA))/(N-S)*(GY-1);i,j=int(max(0,min(GX-2,u))),int(max(0,min(GY-2,v)));a,b=u-i,v-j
    return float((Z[j,i]*(1-a)+Z[j,i+1]*a)*(1-b)+(Z[j+1,i]*(1-a)+Z[j+1,i+1]*a)*b)
def grid(name,X,Y,Z_,U,V,mat):
    ny,nx=X.shape;me=bpy.data.meshes.new(name);n=nx*ny;f=(nx-1)*(ny-1);me.vertices.add(n);me.vertices.foreach_set('co',np.stack([X,Y,Z_],2).astype('f4').ravel())
    i=(np.arange(ny-1)[:,None]*nx+np.arange(nx-1)[None,:]).ravel();q=np.stack([i,i+nx,i+nx+1,i+1],1).ravel();me.loops.add(f*4);me.loops.foreach_set('vertex_index',q.astype('i4'));me.polygons.add(f);me.polygons.foreach_set('loop_start',np.arange(0,f*4,4,dtype='i4'));me.update(calc_edges=True)
    uv=me.uv_layers.new(name='uv');uv.data.foreach_set('uv',np.stack([U.ravel()[q],V.ravel()[q]],1).astype('f4').ravel());me.polygons.foreach_set('use_smooth',np.ones(f,bool));me.materials.append(mat);return link(bpy.data.objects.new(name,me))
def haze(t,out,near,far,amount):
    """Air between the camera and the land, by distance."""
    n=t.nodes.new;d=n('ShaderNodeCameraData');r=n('ShaderNodeMapRange');r.interpolation_type='SMOOTHSTEP';r.inputs[1].default_value=near;r.inputs[2].default_value=far;r.inputs[4].default_value=amount;t.links.new(d.outputs['View Distance'],r.inputs[0])
    e=n('ShaderNodeEmission');e.inputs[0].default_value=(.78,.60,.44,1);e.inputs[1].default_value=.9;x=n('ShaderNodeMixShader');t.links.new(r.outputs[0],x.inputs[0]);t.links.new(out,x.inputs[1]);t.links.new(e.outputs[0],x.inputs[2]);t.links.new(x.outputs[0],next(q for q in t.nodes if q.type=='OUTPUT_MATERIAL').inputs[0])
def ground(name,pic,masks):
    m,t,p=shader(name);n=t.nodes.new;K=t.links.new;uv=n('ShaderNodeUVMap').outputs[0]
    def img(f,raw=False):
        i=n('ShaderNodeTexImage');i.image=bpy.data.images.load(f'{M}/{f}');i.interpolation='Cubic';i.extension='EXTEND';K(uv,i.inputs[0])
        if raw:i.image.colorspace_settings.name='Non-Color'
        return i.outputs[0]
    def mix(f,a,b,kind='MIX'):
        x=n('ShaderNodeMix');x.data_type='RGBA';x.blend_type=kind
        for v,k in ((f,0),(a,6),(b,7)):
            if isinstance(v,(int,float)):x.inputs[k].default_value=v
            elif isinstance(v,tuple):x.inputs[k].default_value=(*v,1)
            else:K(v,x.inputs[k])
        return x.outputs[2]
    g=n('ShaderNodeHueSaturation');g.inputs['Hue'].default_value=.485;g.inputs['Saturation'].default_value=1.12;g.inputs['Value'].default_value=1.8;K(mix(1.0,img(pic),(1.06,1.0,.70),'MULTIPLY'),g.inputs['Color']);c=g.outputs[0];pos=n('ShaderNodeNewGeometry').outputs['Position']
    # field boundaries and tree lines finer than the satellite can see
    v=n('ShaderNodeTexVoronoi');v.inputs['Scale'].default_value=7;K(pos,v.inputs[0]);sp=n('ShaderNodeSeparateColor');K(v.outputs['Color'],sp.inputs[0]);r=n('ShaderNodeMapRange');r.inputs[3].default_value=.72;r.inputs[4].default_value=1.25;K(sp.outputs[0],r.inputs[0]);c=mix(.8,c,r.outputs[0],'MULTIPLY')
    z=n('ShaderNodeTexNoise');z.inputs['Scale'].default_value=30;z.inputs['Detail'].default_value=8;z.inputs['Roughness'].default_value=.7;K(pos,z.inputs[0]);r=n('ShaderNodeMapRange');r.inputs[1].default_value=.35;r.inputs[2].default_value=.65;r.inputs[3].default_value=.55;r.inputs[4].default_value=1.35;K(z.outputs[0],r.inputs[0]);c=mix(.75,c,r.outputs[0],'MULTIPLY')
    b=n('ShaderNodeBump');b.inputs['Distance'].default_value=.02;K(z.outputs[0],b.inputs['Height'])
    if masks:
        dim=n('ShaderNodeHueSaturation');dim.inputs['Saturation'].default_value=.35;dim.inputs['Value'].default_value=.30;K(c,dim.inputs['Color']);c=mix(img('inside.png',True),dim.outputs[0],c);w=img('water.png',True);c=mix(w,c,(.008,.045,.065));r=n('ShaderNodeMapRange');r.inputs[3].default_value=.92;r.inputs[4].default_value=.10;K(w,r.inputs[0]);K(r.outputs[0],p.inputs['Roughness']);r=n('ShaderNodeMapRange');r.inputs[3].default_value=1;r.inputs[4].default_value=.12;K(w,r.inputs[0]);K(r.outputs[0],b.inputs['Strength'])
    else:
        dim=n('ShaderNodeHueSaturation');dim.inputs['Saturation'].default_value=.35;dim.inputs['Value'].default_value=.30;K(c,dim.inputs['Color']);c=dim.outputs[0];p.inputs['Roughness'].default_value=.95
    K(c,p.inputs['Base Color']);K(b.outputs[0],p.inputs['Normal']);haze(t,p.outputs[0],115,460,.8);return m
X,Yk=np.meshgrid((lon-LO)*KX,(lat-LA)*KY);U,V=np.meshgrid((lon-W)/(E-W),(my(lat)-my(S))/(my(N)-my(S)))
land_=grid('District',X,Yk,Z,U,V,ground('Satellite','ground.jpg',True))
fw,fs,fe,fn=77.3,16.6,81.3,20.1;a=np.linspace(fw,fe,60);b=np.linspace(fn,fs,60);X2,Y2=np.meshgrid((a-LO)*KX,(b-LA)*KY);U2,V2=np.meshgrid((a-fw)/(fe-fw),(my(b)-my(fs))/(my(fn)-my(fs)));grid('Country',X2,Y2,X2*0-.03,U2,V2,ground('Satellite far','far.jpg',False))
rise=[(1,Vector((1,1,.03))),(14,Vector((1,1,.03))),(62,Vector((1,1,1.06))),(74,Vector((1,1,1)))]
key(land_,'scale',rise)
# ---- glowing lines: 'at' runs 0..1 and the light front passes along it ----
def glow(name,colour,power,front,soft=.02,fade=None):
    m,t,p=shader(name);n=t.nodes.new;K=t.links.new;p.inputs['Base Color'].default_value=(*colour,1);p.inputs['Emission Color'].default_value=(*colour,1);p.inputs['Emission Strength'].default_value=power
    a=n('ShaderNodeAttribute');a.attribute_name='at';r=n('ShaderNodeMapRange');r.inputs[3].default_value=1;r.inputs[4].default_value=0;K(a.outputs['Fac'],r.inputs[0])
    for f,v in front:
        for k,q in ((1,v-soft),(2,v)):r.inputs[k].default_value=q;r.inputs[k].keyframe_insert('default_value',frame=f)
    out=r.outputs[0]
    if fade:   # wide lines are for the high view; they thin out as the camera comes down
        d=n('ShaderNodeMapRange');d.inputs[1].default_value=fade[0];d.inputs[2].default_value=fade[1];K(n('ShaderNodeCameraData').outputs['View Distance'],d.inputs[0]);q=n('ShaderNodeMath');q.operation='MULTIPLY';K(out,q.inputs[0]);K(d.outputs[0],q.inputs[1]);out=q.outputs[0]
    K(out,p.inputs['Alpha']);return m
def ribbon(name,paths,mat,parent=None):
    """paths: (points, half width, values)"""
    vs,fs,at=[],[],[]
    for pts,w,val in paths:
        k=len(vs);n=len(pts)
        for i,(x,y,z) in enumerate(pts):
            a,b=pts[max(0,i-1)],pts[min(n-1,i+1)];dx,dy=b[0]-a[0],b[1]-a[1];l=math.hypot(dx,dy) or 1;ox,oy=-dy/l*w,dx/l*w;vs+=[(x-ox,y-oy,z),(x+ox,y+oy,z)];at+=[val[i]]*2
            if i:fs.append((k+2*i-2,k+2*i-1,k+2*i+1,k+2*i))
    me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.attributes.new('at','FLOAT','POINT').data.foreach_set('value',np.array(at,'f4'));me.materials.append(mat);o=link(bpy.data.objects.new(name,me),parent);o.visible_shadow=False;return o
lines=json.load(open(M+'/lines.json'));CX,CY=xy(18.4386,79.1288)
bd=[xy(b,a) for a,b in lines['border']][::3];bd.append(bd[0]);n=len(bd);k=min(range(n-1),key=lambda i:bd[i][1]);bd=bd[k:-1]+bd[:k+1];pts=[(x,y,zat(x,y)+.10) for x,y in bd]
for w,p_,nm in ((.16,1.7,'Border'),(.03,1.7,'Border line'),(.8,.25,'Border halo')):
    m=glow(nm,(1,.36,.05),p_,[(1,0),(8,0),(66,1.05),(LAST,1.05)],.02,None if nm=='Border line' else (18,80));o=ribbon(nm,[(pts,w,[i/len(pts) for i in range(len(pts))])],m);key(o,'scale',rise)
rp=[];cp=[]
for kind,g in lines['roads']:
    q=[xy(b,a) for a,b in g];q=[(x,y,zat(x,y)+.035) for x,y in q];v=[math.hypot(x-CX,y-CY)/60 for x,y,_ in q]
    if kind in ('motorway','trunk','primary','secondary'):rp.append((q,.045 if kind!='secondary' else .024,v))
    else:cp.append((q,.0045 if kind!='tertiary' else .009,v))
o=ribbon('Roads',rp,glow('Road light',(1,.52,.16),1.0,[(1,0),(34,0),(84,1.05),(LAST,1.05)],.12,(10,75)));key(ribbon('Road lines',[(q,.010,v) for q,_,v in rp],glow('Road line',(1,.60,.24),.8,[(1,0),(34,0),(84,1.05),(LAST,1.05)],.12)),'scale',rise);key(o,'scale',rise);ribbon('Streets',cp,glow('Street light',(1,.60,.26),.4,[(1,0),(60,0),(80,.3),(LAST,.3)],.05))
# ---- the city: houses along every mapped street, rising block by block before the camera arrives ----
cells={};arrive=SPANS[2][0]
walls=[plain(f'House {i}',c,.8) for i,c in enumerate(((.40,.34,.27),(.33,.25,.18),(.46,.42,.36),(.30,.17,.11),(.22,.26,.29)))];leafy=plain('Tree tops',(.06,.12,.03),.9)
wm=bpy.data.images.load(M+'/water.png',check_existing=True);ww,wh=wm.size;wa=np.empty(ww*wh*4,'f4');wm.pixels.foreach_get(wa);wa=wa.reshape(wh,ww,4)[:,:,0]
def wet(x,y):lo,la=x/KX+LO,y/KY+LA;return wa[int((my(la)-my(S))/(my(N)-my(S))*(wh-1)),int((lo-W)/(E-W)*(ww-1))]>.4
for q,_,_ in cp:
    for a,b in zip(q,q[1:]):
        l=math.hypot(b[0]-a[0],b[1]-a[1])
        if l<1e-4:continue
        for _ in range(int(l/.017+random.random())):
            u=random.random();sd=random.choice((-1,1))*random.uniform(.012,.034);x,y=a[0]+(b[0]-a[0])*u-(b[1]-a[1])/l*sd,a[1]+(b[1]-a[1])*u+(b[0]-a[0])/l*sd
            if any(math.hypot(x-xy(p[3],p[4])[0],y-xy(p[3],p[4])[1])<.07 for p in STOPS) or wet(x,y):continue
            cells.setdefault((int(x//.6),int(y//.6)),[]).append((x,y,math.atan2(b[1]-a[1],b[0]-a[0])))
count=0
for (i,j),items in cells.items():
    vs,fs,mi=[],[],[]
    for x,y,r in items:
        tree=random.random()<.30;w,d,h=(random.uniform(.007,.012),)*2+(random.uniform(.012,.026),) if tree else (random.uniform(.007,.013),random.uniform(.006,.011),random.choice((.012,.017,.017,.024,.034)));c,s_=math.cos(r),math.sin(r);z=zat(x,y)-.01;k=len(vs);t=.55 if tree else 1
        for q,f in ((0,1),(h*1.6+.01,t)):vs+=[(x+(a*w*c-b*d*s_)*f,y+(a*w*s_+b*d*c)*f,z+q) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
        fs+=[(k+4,k+5,k+6,k+7)]+[(k+e,k+(e+1)%4,k+4+(e+1)%4,k+4+e) for e in range(4)];mi+=[5 if tree else random.randrange(5)]*5;count+=1
    me=bpy.data.meshes.new('Block');me.from_pydata(vs,[],fs);[me.materials.append(m) for m in walls+[leafy]];me.polygons.foreach_set('material_index',mi);o=link(bpy.data.objects.new('Block',me));dist=math.hypot(i*.6-CX,j*.6-CY);t=arrive+2+dist*2.2;key(o,'location',[(t,Vector((0,0,-.12))),(t+10,Vector((0,0,.004))),(t+13,Vector((0,0,0)))]);show(o,t)
print('HOUSES',count)
# ---- camera ----
ease=lambda u:(lambda u:u*u*u*(u*(u*6-15)+10))(max(0,min(1,u)))
def look(T,d,az,el):T=Vector(T);return T+Vector((math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el),math.sin(el)))*d
P_=[Vector((*xy(p[3],p[4]),0)) for p in STOPS]
for p in P_:p.z=zat(p.x,p.y)
deg=math.radians;AZ=[deg(q) for q in (14,-22,-10,16,-14,12,-16,14,-12)];EL=[deg(46),deg(44)]+[deg(38)]*7
wide=(Vector((0,6,0)),116.0,0.0,deg(80));wide2=(Vector((0,3.0,0)),108.0,deg(-6),deg(60));end=(Vector((0,-2,0)),112.0,deg(8),deg(60))
def between(a,b,u,lift):
    e=ease(u);T=a[0].lerp(b[0],e);d=math.exp(math.log(a[1])*(1-e)+math.log(b[1])*e)+lift*math.sin(math.pi*e)**1.0;return T,d,a[2]+(b[2]-a[2])*e,a[3]+(b[3]-a[3])*e+(deg(8)*math.sin(math.pi*e) if lift else 0)
def stop(i,k=1):return P_[i]+Vector((0,0,.05*STOPS[i][5])),STOPS[i][5]*k,AZ[i],EL[i]
def pose(f):
    if f<=OPEN:u=(f-1)/(OPEN+FIRST*.6-1);return between(wide,wide2,u*.85,0)
    if f<=SPANS[0][1]:return between(pose(OPEN),stop(0,.8),(f-OPEN)/FIRST,0)
    for i,(a,b) in enumerate(SPANS[1:-1]):
        if f<=b:return between(stop(i,1.0),stop(i+1,.8),(f-a)/(b-a),(P_[i+1]-P_[i]).length*.75)
    a,b=SPANS[-1];return between(stop(8,1.0),end,(f-a)/(b-a),0)
cam=bpy.data.cameras.new('Camera');co=s.camera=link(bpy.data.objects.new('Camera',cam));cam.sensor_fit='VERTICAL';cam.sensor_height=36;cam.lens=32;cam.clip_start=.05;cam.clip_end=2000
pin=[]
gold=plain('Pin gold',(1,.42,.07),.4,0,2.2);white=plain('Pin core',(1,.72,.36),.4,0,5)
def beam_mat():
    m=bpy.data.materials.new('Beam');m.use_nodes=True;t=m.node_tree;t.nodes.clear();n=t.nodes.new;K=t.links.new;g=n('ShaderNodeSeparateXYZ');K(n('ShaderNodeTexCoord').outputs['Generated'],g.inputs[0]);r=n('ShaderNodeMapRange');r.inputs[3].default_value=.75;r.inputs[4].default_value=0;K(g.outputs[2],r.inputs[0]);e=n('ShaderNodeEmission');e.inputs[0].default_value=(1,.62,.25,1);e.inputs[1].default_value=5;x=n('ShaderNodeMixShader');K(r.outputs[0],x.inputs[0]);K(n('ShaderNodeBsdfTransparent').outputs[0],x.inputs[1]);K(e.outputs[0],x.inputs[2]);K(x.outputs[0],n('ShaderNodeOutputMaterial').inputs[0]);return m
bmt=beam_mat()
def label(text,file):
    p=f'{M}/{file}.png'
    if not os.path.exists(p):import subprocess;subprocess.run([os.path.abspath('cache/sign'),p,text,'FFFFFF','000000','1600','260'],check=True)
    soft=p[:-4]+'-soft.png'
    if not os.path.exists(soft):import subprocess;subprocess.run(['ffmpeg','-v','error','-y','-i',p,'-vf','format=gray,gblur=sigma=26,lutyuv=y=min(val*2.6\\,215)','-frames:v','1',soft],check=True)
    o=card(p,file,(1,.80,.52,1),2.1);b=card(soft,file+' shade',(.01,.007,.004,1),1);b.parent=o;b.location.z=-.06;b.visible_shadow=False;return o
def card(p,file,colour,power):
    m=bpy.data.materials.new(file);m.use_nodes=True;t=m.node_tree;t.nodes.clear();n=t.nodes.new;K=t.links.new;i=n('ShaderNodeTexImage');i.image=bpy.data.images.load(p);i.image.colorspace_settings.name='Non-Color';e=n('ShaderNodeEmission');e.inputs[0].default_value=colour;e.inputs[1].default_value=power;x=n('ShaderNodeMixShader');K(i.outputs[0],x.inputs[0]);K(n('ShaderNodeBsdfTransparent').outputs[0],x.inputs[1]);K(e.outputs[0],x.inputs[2]);K(x.outputs[0],n('ShaderNodeOutputMaterial').inputs[0])
    bm=bmesh.new();uv=bm.loops.layers.uv.new();f=bm.faces.new([bm.verts.new((x_,y_,0)) for x_,y_ in ((-8,0),(8,0),(8,2.6),(-8,2.6))])
    for lp,q in zip(f.loops,((0,0),(1,0),(1,1),(0,1))):lp[uv].uv=q
    return mesh('Label',bm,m)
for i,p in enumerate(P_):
    e=empty(p,name='Pin');bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=False,segments=20,radius1=.16,radius2=.05,depth=7);b=mesh('Beam',bm,bmt,(0,0,3.5),e)
    bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=20,v_segments=12,radius=.34);o=mesh('Core',bm,white,(0,0,.3),e,True)
    rings=[]
    for r0 in (.95,1.5):
        bm=bmesh.new();q=[[bm.verts.new((r*math.cos(a*math.tau/60),r*math.sin(a*math.tau/60),.06)) for r in (r0,r0+.13)] for a in range(60)]
        for a in range(60):bm.faces.new((q[a][0],q[a][1],q[(a+1)%60][1],q[(a+1)%60][0]))
        rings.append(mesh('Ring',bm,gold,(0,0,0),e))
    for o in e.children:o.visible_shadow=False
    l=label(STOPS[i][1] if lang=='te' else STOPS[i][2],f'label-{lang}-{STOPS[i][0]}');l.visible_shadow=False;pin.append((e,rings,l))
title=label('కరీంనగర్' if lang=='te' else 'KARIMNAGAR',f'label-{lang}-title');title.visible_shadow=False
# route: an arc of light that runs ahead of the camera
for i,(a,b) in enumerate(SPANS[1:-1]):
    A,B=P_[i],P_[i+1];L=(B-A).length;K_=48;pts=[A.lerp(B,k/K_)+Vector((0,0,math.sin(math.pi*k/K_)*L*.16+.02*L**.5)) for k in range(K_+1)]
    m=glow(f'Route {i}',(1,.50,.12),2.2,[(1,-.1),(a,.0),(a+(b-a)*.62,1.05),(LAST,1.05)],.10);o=ribbon('Route',[([tuple(p) for p in pts],.010*max(.5,L**.35),[k/K_ for k in range(K_+1)])],m);show(o,a)
import mathutils
for f in range(1,LAST+1):
    T,d,az,el=pose(f);p=look(T,d,az,el);co.location=p;rot=(T-p).to_track_quat('-Z','Y');co.rotation_mode='QUATERNION'
    if f>1 and co.rotation_quaternion.dot(rot)<0:rot.negate()
    co.rotation_quaternion=rot;co.keyframe_insert('location',frame=f);co.keyframe_insert('rotation_quaternion',frame=f)
    seg=next(i for i,(a,b) in enumerate(SPANS) if f<=b);a,b=SPANS[seg]
    for i,(e,rings,l) in enumerate(pin):
        q=(e.location-p).length;born=40+i*4;pop=max(0,min(1,(f-born)/8));pop=pop*(1+.5*math.sin(math.pi*pop));dest=(i==min(seg,8)) if seg<9 else True
        k=q*.0105*pop*(1 if dest or f<OPEN else .55);e.scale=(max(k,1e-5),)*3;e.keyframe_insert('scale',frame=f)
        for j,r in enumerate(rings):g=1+.35*((f/26+j*.5)%1);r.scale=(g,g,1);r.keyframe_insert('scale',frame=f)
        on=(seg<9 and i==seg and f>a+(b-a)*.58 and f>OPEN+12);l.location=e.location+(co.location-e.location)*.02+Vector((0,0,1))*q*.085;l.rotation_mode='QUATERNION';l.rotation_quaternion=rot;l.scale=(q*.0215,)*3
        for w in ('location','rotation_quaternion','scale'):l.keyframe_insert(w,frame=f)
        
        for w in (l,*l.children):w.hide_render=not on;w.keyframe_insert('hide_render',frame=f)
    t_=min(1,max(0,(f-16)/12));title.location=p+rot@Vector((0,.30*10,-10));title.rotation_mode='QUATERNION';title.rotation_quaternion=rot;title.scale=(.33*(.9+.1*ease(t_)),)*3;
    for w in (title,*title.children):w.hide_render=not(16<f<OPEN+6);w.keyframe_insert('hide_render',frame=f)
    for w in ('location','rotation_quaternion','scale'):title.keyframe_insert(w,frame=f)
for c in curves(co):
    for k in c.keyframe_points:k.interpolation='LINEAR'
sunsky('qwantani_sunset_puresky',.55,deg(195));sunlamp((-.80,-.22,.40),5.2,(1,.74,.48),.01);s.view_settings.exposure=.35;s.cycles.transparent_max_bounces=48
text={o for l in [title]+[q[2] for q in pin] for o in (l,*l.children)}
for o in s.objects:
    if o.type in ('CAMERA','EMPTY') or (o in text)==names:continue
    if o.animation_data and o.animation_data.action:
        for c in list(curves(o)):
            if c.data_path=='hide_render':c.mute=True
    o.hide_render=True
if names:s.render.film_transparent=True;s.render.image_settings.color_mode='RGBA'
render(int(width),int(samples),frames(span),folder)
