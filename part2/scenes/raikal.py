"""Raikal Waterfall in morning mist. One sculpted rock face, broken along its joints: slabs slide out of the hill, trees close in, then the water comes down.
Shape from photographs: a narrow stepped cascade, a dark bulging face where it fans out, a thin side stream on the left, and a red-brown slab at the foot. 144 frames at 24 fps.
blender -b --factory-startup -P scenes/raikal.py -- WIDTH SAMPLES FRAMES FOLDER"""
import sys,os
sys.path.insert(0,os.path.abspath("scenes"))
from common import *
import numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True)
from rocks import *
width,samples,span,folder=sys.argv[sys.argv.index("--")+1:]
scene=bpy.context.scene;scene.render.fps=24;scene.frame_end=144
random.seed(5);R=random.uniform;rng=np.random.default_rng(7)
# ---- noise helpers on arrays ----
TAB=rng.random((256,256))
def vnoise(x,y):
    xi,yi=np.floor(x).astype(int),np.floor(y).astype(int);u,v=x-xi,y-yi;u=u*u*(3-2*u);v=v*v*(3-2*v);g=lambda a,b:TAB[a%256,b%256]
    return (g(xi,yi)*(1-u)+g(xi+1,yi)*u)*(1-v)+(g(xi,yi+1)*(1-u)+g(xi+1,yi+1)*u)*v-.5
def fbm(x,y,o=5):return sum(vnoise(x*2**k+k*17.3,y*2**k+k*9.1)*.5**k for k in range(o))
def cells(x,y,seed=0):
    """Nearest and second-nearest jittered cell: returns a random value per cell and the distance to its joint."""
    xi,yi=np.floor(x).astype(int),np.floor(y).astype(int);d1=np.full(x.shape,9.);d2=d1.copy();v=np.zeros(x.shape);tx=v.copy();ty=v.copy()
    for i in (-1,0,1):
        for j in (-1,0,1):
            a,b=xi+i,yi+j;px=a+.15+.7*TAB[(a*3+seed)%256,(b*7+11)%256];py=b+.15+.7*TAB[(b*5+seed+31)%256,(a*2+90)%256];d=np.maximum(abs(px-x),abs(py-y)*1.0)*.6+np.hypot(px-x,py-y)*.4
            n=d<d1;d2=np.where(n,d1,np.minimum(d2,d));d1=np.where(n,d,d1);r=TAB[(a*13+seed*5)%256,(b*29+3)%256];v=np.where(n,r,v);tx=np.where(n,TAB[(a+77)%256,(b+5)%256]-.5,tx)
    return v,d2-d1,tx
# ---- profile of the fall, top to foot: (depth, height) ----
prof=[(17,22.4),(13.5,21.6),(12.2,21.3)]
y,z=12.0,21.2
for dz,dy in ((2.3,1.1),(1.5,1.5),(2.2,1.0),(1.7,1.7),(1.3,1.3),(2.0,1.3)):prof+=[(y-.15,z-dz*.5),(y-.25,z-dz),(y-.25-dy,z-dz-.12)];y-=.25+dy;z-=dz+.12
prof+=[(y-.35,z-.5),(y-.95,z-1.9),(y-1.35,z-3.7),(y-1.45,z-5.4),(y-1.25,z-7.0),(y-1.0,z-8.2),(y-2.0,z-8.7),(y-7,z-9.5),(y-14,z-10.7),(y-24,z-12.2)]
prof=np.array(prof);seg=np.r_[0,np.cumsum(np.hypot(*np.diff(prof,axis=0).T))];LEN=seg[-1];FACE=seg[-10];FOOT=seg[-4]
print('PROFILE length',round(LEN,1),'lip',round(FACE,1),'foot',round(FOOT,1),'base height',round(prof[-4][1],2))
def base(s):return np.interp(s,seg,prof[:,0]),np.interp(s,seg,prof[:,1])
def rock(x,s,fine=True):
    """Point on the rock for sideways x and distance s down the profile."""
    warp=1.5*fbm(x*.16,s*.10,3)+.5*np.floor(3*vnoise(x*.33,s*.02+4))/3*1.2;up=np.clip((FOOT+1-s)/3,0,1);q=s+warp*up*np.clip(s/3,0,1)*np.clip(1-(s-FACE)/4,.25,1);Y,Z=base(q)
    Y1,Z1=base(q-.35);Y2,Z2=base(q+.35);ny,nz=(Z2-Z1),-(Y2-Y1);l=np.hypot(ny,nz)+1e-6;ny,nz=ny/l,nz/l   # outward normal
    big,jb,tb=cells(x*.24+.3*fbm(x*.2,s*.2,2),s*.36+3,1);small,js,ts=cells(x*.62,s*.85+.2*fbm(x*.5,s*.5,2),9)
    on=np.clip(1-(s-FACE)/2.0,0,1);face=np.clip((s-FACE)/2,0,1)*up;slab=1-up
    d=(big-.5)*1.15*(on+.35*face)+tb*(x*.24%1-.5)*.5*on+(small-.5)*.42*(on+.4*face)-.32*np.exp(-jb*14)*(on+.55*face)-.13*np.exp(-js*16)*(on+.5*face)
    d+=fbm(x*.55,s*.3+2,5)*(.35+.75*face+.45*slab)+(.10*fbm(x*2.4,s*1.3,4) if fine else 0)
    if fine:d+=slab*.16*np.floor(fbm(x*.35+s*.12,s*.55,3)*7)/2
    Y=Y-.02*np.clip(np.abs(x)-4.5,0,30)**1.9*np.clip(1.15-slab,0.15,1)-1.0*face*np.exp(-((x-1.0)/3.2)**2)
    Z=Z+.05*x*up+slab*(.10*np.clip(x+1,0,20)**1.15-.05*np.clip(-x-3,0,9))
    return Y-d*np.clip(np.abs(ny),.25,1),Z+d*np.abs(nz)*.55
# ---- the water's line: centre and half width against s ----
CS=np.array([0,4,7,10,13,16,FACE-3.2,FACE-.6,FACE+1.2,FACE+4.5,FOOT-1.0,FOOT+.5,FOOT+3,FOOT+8,LEN]);CX=np.array([1.4,1.0,.3,.9,.2,1.0,.4,.7,1.0,1.15,1.1,.2,-2.2,-5.2,-9.5]);CW=np.array([.5,.55,.8,.75,1.0,1.15,1.5,2.3,2.9,3.2,3.3,3.2,2.3,1.7,1.9])
ctr=lambda s:np.interp(s,CS,CX)+.35*np.sin(s*.9)*(s<FACE);hw=lambda s:np.interp(s,CS,CW)*(1+.25*np.sin(s*1.7+1))
# ---- rock mesh, coloured by wetness, cut along the big joints into sliding slabs ----
NX,NS=640,760;xs=np.linspace(-19,19,NX);ss=np.linspace(0,LEN,NS);X,S=np.meshgrid(xs,ss);Y,Z=rock(X,S);dist=np.abs(X-ctr(S))/(hw(S)+.4);wet=np.exp(-(dist/1.9)**2);wet=np.maximum(wet,.75*np.exp(-((X+5.2)/1.7)**2)*np.clip((S-FACE+2)/2,0,1));slab=np.clip((S-FOOT+.8)/1.6,0,1)
m,t,p=shader('Raikal rock');n=t.nodes.new;K=t.links.new
mp=n('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1/4.2,)*3;K(n('ShaderNodeNewGeometry').outputs['Position'],mp.inputs[0])
def img(kind,a='rock_face_03'):
    i=n('ShaderNodeTexImage');i.image=bpy.data.images.load(f'{ASSETS}/{a}_{kind}.jpg',check_existing=True);i.projection='BOX';i.projection_blend=.25;K(mp.outputs[0],i.inputs[0])
    if kind!='diff':i.image.colorspace_settings.name='Non-Color'
    return i.outputs[0]
at=n('ShaderNodeAttribute');at.attribute_name='Zone';sc=n('ShaderNodeSeparateColor');K(at.outputs['Color'],sc.inputs[0])
def mix(f,a,b,kind='MIX'):
    x=n('ShaderNodeMix');x.data_type='RGBA';x.blend_type=kind
    if isinstance(f,(int,float)):x.inputs[0].default_value=f
    else:K(f,x.inputs[0])
    for v,i in ((a,6),(b,7)):
        if isinstance(v,tuple):x.inputs[i].default_value=(*v,1)
        else:K(v,x.inputs[i])
    return x.outputs[2]
hs=n('ShaderNodeHueSaturation');hs.inputs['Saturation'].default_value=.75;K(img('diff'),hs.inputs['Color']);col=hs.outputs[0]
tone=mix(sc.outputs[1],(.40,.335,.30),(.62,.43,.33));tone=mix(sc.outputs[0],tone,mix(sc.outputs[1],(.075,.072,.078),(.24,.135,.095)));col=mix(1.0,col,tone,'MULTIPLY');col=mix(sc.outputs[2],col,(.05,.085,.018));K(col,p.inputs['Base Color'])
ro=n('ShaderNodeMapRange');ro.inputs[3].default_value=.85;ro.inputs[4].default_value=.36;K(sc.outputs[0],ro.inputs[0]);K(ro.outputs[0],p.inputs['Roughness']);b=n('ShaderNodeBump');b.inputs['Distance'].default_value=.11;K(img('disp'),b.inputs['Height']);K(b.outputs[0],p.inputs['Normal'])
moss=np.clip(fbm(X*.7,S*.7+40,5)*3.2-.5,0,1)*np.clip(1.3-wet*2,0,1)*(1-slab*.8)*.75
chunk=np.round(cells(X*.17+.25*fbm(X*.3,S*.3,2),S*.21,4)[0],6);ids=chunk[:-1,:-1].ravel();V=np.stack([X,Y,Z],-1).reshape(-1,3).astype(np.float32);C=np.stack([wet,slab,moss,np.ones_like(wet)],-1).reshape(-1,4).astype(np.float32)
a=(np.arange(NS-1)[:,None]*NX+np.arange(NX-1)[None,:]).ravel();F=np.stack([a,a+NX,a+NX+1,a+1],1)
for j,c in enumerate(np.unique(ids)):
    f=F[ids==c];u,inv=np.unique(f,return_inverse=True);inv=inv.reshape(-1,4);me=bpy.data.meshes.new('Slab');me.vertices.add(len(u));me.vertices.foreach_set('co',V[u].ravel());me.loops.add(inv.size);me.loops.foreach_set('vertex_index',inv.ravel());me.polygons.add(len(inv));me.polygons.foreach_set('loop_start',np.arange(0,inv.size,4));me.update(calc_edges=True);me.polygons.foreach_set('use_smooth',np.ones(len(inv),bool))
    k=me.color_attributes.new('Zone','FLOAT_COLOR','POINT');k.data.foreach_set('color',C[u].ravel());me.materials.append(m);o=link(bpy.data.objects.new('Slab',me));mid=V[u].mean(0);t0=float(4+max(0,mid[2]+3)*1.6+abs(mid[0])*.5)
    if mid[2]<2.5:travel(o,max(1,t0-6),18,(0,0,-6),.01)
    else:travel(o,t0,20,((-1)**j*2.5,9,-1.5),.012)
    show(o,max(1,t0-6) if mid[2]<2.5 else t0)
print('ROCK slabs',len(np.unique(ids)))
# ---- water: sheets that hug the rock, frothing over every step ----
def sheet(cf,wf,s0,s1,arrive,run,density,off,seed,strand=1.0,nu=90):
    ns=int((s1-s0)/.09);s=np.linspace(s0,s1,ns);u=np.linspace(-1,1,nu);U,SS=np.meshgrid(u,s);xx=cf(SS)+U*wf(SS)+.35*fbm(U*2+seed,SS*.6,3)
    y,z=rock(xx,SS,False);k=np.hanning(13);k/=k.sum();pad=lambda a:np.pad(a,((6,6),(0,0)),mode='edge');sm=lambda a:np.apply_along_axis(lambda v:np.convolve(v,k,'valid'),0,pad(a));y,z=np.minimum(sm(y),y+.05),sm(z)
    y-=off+.10*vnoise(xx*3+seed,SS*2.2)+.06*vnoise(xx*9,SS*6);z+=off*.6
    fallen=np.clip(np.abs(np.gradient(z,axis=0))/.09,0,1)   # 1 where it drops, 0 where it slides
    me=bpy.data.meshes.new('Water');v=np.stack([xx,y,z],-1).reshape(-1,3).astype(np.float32);i=(np.arange(ns-1)[:,None]*nu+np.arange(nu-1)[None,:]).ravel();f=np.stack([i,i+nu,i+nu+1,i+1],1)
    me.from_pydata(v.tolist(),[],f.tolist());me.polygons.foreach_set('use_smooth',np.ones(len(f),bool));uv=me.uv_layers.new(name='Flow');uvv=np.stack([xx,SS],-1).reshape(-1,2);uv.data.foreach_set('uv',uvv[f.ravel()].astype(np.float32).ravel())
    k=me.color_attributes.new('Edge','FLOAT_COLOR','POINT');veil=np.exp(-((xx-1.0)/1.5)**2)*np.clip((SS-FACE-.8)/1.5,0,1)*np.clip((FOOT-.6-SS)/1.2,0,1);k.data.foreach_set('color',np.stack([np.clip((1-np.abs(U))*2.6,0,1),fallen,veil,np.ones_like(U)],-1).reshape(-1,4).astype(np.float32).ravel())
    w,t,p=shader('Water');n=t.nodes.new;K=t.links.new;p.inputs['Base Color'].default_value=(.90,.93,.95,1);p.inputs['Roughness'].default_value=.4;p.inputs['Transmission Weight'].default_value=0;p.inputs['Subsurface Weight'].default_value=.15
    um=n('ShaderNodeUVMap');um.uv_map='Flow'
    def layer(sx,sy,sc,speed,detail):
        mp=n('ShaderNodeMapping');mp.inputs['Scale'].default_value=(sx,sy,1);K(um.outputs[0],mp.inputs[0]);lo=mp.inputs['Location']
        for f in (1,144):lo.default_value=(seed*3.7,-f*speed*sy,seed);lo.keyframe_insert('default_value',frame=f)
        z=n('ShaderNodeTexNoise');z.inputs['Scale'].default_value=sc;z.inputs['Detail'].default_value=detail;z.inputs['Roughness'].default_value=.72;K(mp.outputs[0],z.inputs[0]);return z.outputs[0]
    A=layer(2.6*strand,.42,1.5,.21,9);B=layer(1.0,.8,5.5,.17,6)
    def M(op,a,b,c=None):
        q=n('ShaderNodeMath');q.operation=op
        for i,v in enumerate((a,b,c)):
            if v is None:continue
            if isinstance(v,(int,float)):q.inputs[i].default_value=v
            else:K(v,q.inputs[i])
        return q.outputs[0]
    at=n('ShaderNodeAttribute');at.attribute_name='Edge';se=n('ShaderNodeSeparateColor');K(at.outputs['Color'],se.inputs[0])
    h=M('ADD',M('MULTIPLY',A,.62),M('MULTIPLY',B,.38));h=M('ADD',h,M('MULTIPLY_ADD',se.outputs[0],.20,-.20));h=M('ADD',h,M('MULTIPLY',se.outputs[2],-.12));h=M('ADD',h,M('MULTIPLY',se.outputs[1],.02))
    r=n('ShaderNodeMapRange');r.interpolation_type='SMOOTHSTEP';r.inputs[1].default_value=.60-density*.28;r.inputs[2].default_value=.70-density*.24;K(h,r.inputs[0])
    sp=n('ShaderNodeSeparateXYZ');K(um.outputs[0],sp.inputs[0]);fr=n('ShaderNodeMath');fr.operation='LESS_THAN';K(M('ADD',sp.outputs[1],M('MULTIPLY',A,2.5)),fr.inputs[0]);v=fr.inputs[1]
    for f_,q in ((1,-9),(arrive,s0),(arrive+run,s1+3)):v.default_value=q;v.keyframe_insert('default_value',frame=f_)
    K(M('MULTIPLY',r.outputs[0],fr.outputs[0]),p.inputs['Alpha']);bp=n('ShaderNodeBump');bp.inputs['Distance'].default_value=.12;K(h,bp.inputs['Height']);K(bp.outputs[0],p.inputs['Normal']);me.materials.append(w);link(bpy.data.objects.new('Water',me))
    return xx,y,z,SS,fallen
main=sheet(ctr,hw,0,LEN-1,76,42,.74,.10,1,nu=130)
sheet(ctr,lambda s:hw(s)*.85,0,FOOT+3,77,40,.56,.24,2,.8,110)
left=lambda s:-5.0+.5*np.sin(s*.7)-.25*np.clip(s-FACE,0,9);sheet(left,lambda s:.55+.10*np.clip(s-FACE+3,0,9),FACE-4,FOOT+2,92,20,.52,.09,3,1.3,50)
sheet(lambda s:-6.9+.3*np.sin(s*1.1),lambda s:.35+0*s,FACE-1,FOOT+1,96,18,.44,.08,4,1.5,30)
# droplets thrown clear of the rock, streaked by the shutter
drop=plain('Droplets',(.93,.96,.98),.3);xx,y_,z_,SS,fl=main;pick=rng.random(xx.shape)<.055*fl+.012;q=np.stack([xx[pick],y_[pick],z_[pick]],-1);q+=rng.normal(0,1,q.shape)*np.array([.16,.10,.10])-np.array([0,.16,0]);order=np.argsort(SS[pick]);q=q[order]
def spray(pts,f,r=(.006,.022)):
    bm=bmesh.new()
    for c in pts:
        l=R(*r);h=l*R(1.5,5);v=[bm.verts.new((c[0]+a*l,c[1]+b*l,c[2]+k*h)) for a,b,k in ((1,0,0),(-.5,.87,0),(-.5,-.87,0),(0,0,1),(0,0,-1))]
        for i in range(3):bm.faces.new((v[i],v[(i+1)%3],v[3]));bm.faces.new((v[(i+1)%3],v[i],v[4]))
    o=mesh('Spray',bm,drop);show(o,f);key(o,'location',[(f,Vector((0,0,.6))),(144,Vector((0,0,-1.1)))]);return o
for i,part in enumerate(np.array_split(q,6)):spray(part,80+i*6)
fy,fz=rock(np.array([[1.0]]),np.array([[FOOT]]));fy,fz=float(fy[0,0]),float(fz[0,0]);print('FOOT',round(fy,2),round(fz,2),'drops',len(q))
foot=np.stack([rng.normal(.7,2.0,5200),fy-.5-np.abs(rng.normal(0,.7,5200)),fz+.1+np.abs(rng.normal(0,.55,5200))],-1);spray(foot,112,(.006,.03))
def haze(loc,size,d,f):
    v=bpy.data.materials.new('Haze');v.use_nodes=True;t=v.node_tree;t.nodes.clear();e=t.nodes.new('ShaderNodeVolumeScatter');e.inputs['Density'].default_value=d;e.inputs['Anisotropy'].default_value=.3;t.links.new(e.outputs[0],t.nodes.new('ShaderNodeOutputMaterial').inputs['Volume']);bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=3,radius=1);o=mesh('Haze',bm,v,loc);o.scale=size;show(o,f)
haze((.6,fy-.9,fz+.7),(4.2,1.7,1.5),.10,112);haze((.8,4.0,14),(1.8,1.6,2.2),.03,92)
# ---- fallen boulders, trees leaning in from both sides, ferns in the joints ----
def at_(x,s):y,z=rock(np.array([[float(x)]]),np.array([[float(s)]]));return float(y[0,0]),float(z[0,0])
for k,(x,s,h,r) in enumerate(((7.6,FACE-2,2.6,.4),(9.4,FOOT+2.0,3.4,2.0),(-8.6,FOOT+1,2.2,1.1),(-5.4,FACE-5,1.5,.8),(5.6,FACE-7,1.7,2.6),(-7.4,FACE-3,1.9,3.0),(12,FACE,3.0,1.2),(-12,FACE+2,2.8,.3),(7.2,FOOT+6,1.0,.9),(-3.2,FACE-6.5,1.1,2.2))):
    y,z=at_(x,s);o=plant(('namaqualand_boulder_02','namaqualand_boulder_05')[k%2],(x,y-.2,z-h*.25),h,r);t=44+k*2;travel(o,t,16,((1 if x>0 else -1)*4,0,3));show(o,t)
for m_ in bpy.data.materials:   # the scans are desert-pale; bring them to the same dark, damp rock
    if 'namaqualand' in m_.name.lower() and m_.use_nodes:
        t=m_.node_tree
        for q in [n for n in t.nodes if n.type=='BSDF_PRINCIPLED' and n.inputs['Base Color'].is_linked]:
            c=q.inputs['Base Color'].links[0].from_socket;x=t.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;x.inputs[7].default_value=(.42,.34,.29,1);t.links.new(c,x.inputs[6]);t.links.new(x.outputs[2],q.inputs['Base Color'])
T=((-8.2,FACE-1,9,.5),(-10,FACE+4,10,1.9),(-7.2,FACE-8,8,3.1),(-11,FOOT+4,11,.2),(8.8,FACE-5,8,1.2),(11,FACE+3,10,4.0),(7.4,FACE-12,8,2.2),(12.5,FOOT+5,11,5.1),(-5.6,6,7,4.4),(6.0,5,7,.9),(-13,FACE-6,10,2.8),(14,FACE-7,10,3.7),(-3.4,1,9,1),(4.9,.5,9,5),(-6.5,FACE-12,9,2.0),(-9.2,FACE-3,9,5.0),(9.6,FACE-9,9,.4),(-7.6,FOOT+3,8,1.4),(9.8,FOOT-2,8,2.6),(-15,FOOT+9,12,2),(16,FOOT+9,12,1))
for k,(x,s,h,r) in enumerate(T):
    y,z=at_(x,s);o=plant(('jacaranda_tree','island_tree_02')[k%3==1],(x,y,z-.3),h,r);o.rotation_euler.y=(-.22 if x>0 else .22);t=36+k*2.4;travel(o,t,26,(0,0,-h-2),.01);show(o,t)
for k in range(150):
    side=random.choice((-1,1));x=side*R(4.6,14);s=R(1,FOOT+7);y,z=at_(x,s);o=plant(('shrub_02','shrub_04')[k%2],(x,y+.1,z-.05),R(.5,1.5),R(0,6));t=56+k*.18;travel(o,t,14,(0,.8,-1.6));show(o,t)
g=scanned('Forest floor','leafy_grass',4,bump=.15,local=False,tint=(.30,.38,.17));bm=bmesh.new();bmesh.ops.create_grid(bm,x_segments=60,y_segments=40,size=1)
for v in bm.verts:x,y=v.co.x*60,41+v.co.y*27;v.co=(x,y,20.6+(y-12)*.35+3*noise.noise(Vector((x*.06,y*.06,0))))
mesh('Hilltop',bm,g,smooth=True)
# the bare hillside the rock is built against; it stays hidden behind the finished face
bm=bmesh.new();rows=[]
for i in range(61):
    y,z=base(LEN*i/60)
    rows.append([bm.verts.new((-60+120*j/120,y+3.6+1.3*noise.fractal(Vector((j*.22,i*.16,3)),1,2,4),z-1.3+.5*noise.fractal(Vector((j*.3,i*.3,8)),1,2,4))) for j in range(121)])
for a,b in zip(rows,rows[1:]):
    for j in range(120):bm.faces.new((a[j],b[j],b[j+1],a[j+1]))
bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);mesh('Hillside',bm,land('Hillside',(('leafy_grass',2,(.26,.36,.14)),('rock_face_03',2.5,(.34,.29,.22)),('leafy_grass',1.6,(.16,.25,.08))),.9,6),smooth=True)
hv=[tuple(v) for v in [q.co.copy() for q in bpy.data.objects['Hillside'].data.vertices] if abs(v[0])<14]
for k in range(5200):
    x,y,z=random.choice(hv);o=sprig('grass_medium_02','abcde'[k%5],(x+R(-.6,.6),y-.05,z-.15),R(.9,1.9),R(0,6))
for k in range(170):x,y,z=random.choice(hv);plant(('shrub_02','shrub_04')[k%2],(x,y+.1,z-.2),R(.5,1.3),R(0,6))
for o in bpy.data.objects:
    if o.name.split('.')[0]=='Water':show(o,74)   # nothing of the water before it starts to run
for k in range(80):x,y=R(-34,34),R(15,34);plant(('jacaranda_tree','island_tree_02')[k%3==0],(x,y,20+(y-12)*.35),R(8,13),R(0,6))
for s_ in (-1,1):
    for k in range(22):plant(('jacaranda_tree','island_tree_02')[k%3==0],(s_*R(17,34),R(-18,14),R(-6,8)+k*.4),R(9,14),R(0,6))
sunsky('nature_reserve_forest',.9,math.radians(-140));sunlamp((-.70,-.42,.50),8.0,(1,.79,.54),.012)
mist(.0062,(110,90,60),(0,10,16))
shoot([(1,(3.4,fy-8,fz+1.2),(1,fy+2,fz+4)),(50,(2.2,fy-13,fz+2.0),(.8,fy+3,fz+7)),(100,(.2,fy-18,fz+3.2),(.5,fy+4,fz+8.6)),(144,(-.8,fy-19.5,fz+3.8),(.4,fy+4,fz+9.0))],26,2.8)
scene.view_settings.exposure=.5
render(int(width),int(samples),frames(span),folder)
