"""Chital (spotted deer) from a rigged elk (CC BY, WildMesh 3D, see README credits): slimmer neck, a painted spotted coat, combed hair,
three-tined antlers, and the model's own trot, graze and stand clips. The animal looks along +X and stands .86 m at the shoulder."""
from common import *
import numpy as np
SIZE=.72;SRC=f'{ASSETS}/models/deer/elk.glb'
_s=lambda x,a,b:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1))
def _slim(o,doe):
    """Thin the elk's heavy neck and barrel in the rest pose, before the bones move it."""
    me=o.data;n=len(me.vertices);a=np.empty(n*3,np.float32);me.vertices.foreach_get('co',a);M=np.array(o.matrix_world);p=a.reshape(n,3)@M[:3,:3].T+M[:3,3];x,y,z=p.T.copy()
    ax=np.interp(-y,[.30,.48,.67,.82,.95],[1.12,1.13,1.24,1.36,1.52])   # centre line of the neck
    k=_s(-y,.34,.56)*(1-_s(-y,.86,1.0))*_s(z,.88,1.05);q=.66 if doe else .76
    p[:,0]=x*(1-k*(1-q));p[:,2]=ax*k+z*(1-k)+(z-ax)*k*(q+.04) if False else z+k*(q-.98)*(z-ax)*np.where(z<ax,1,.55)
    b=_s(y,-.35,-.1)*(1-_s(y,.55,.75))*_s(z,.72,.85);p[:,0]*=1-b*(.10 if doe else .05);p[:,2]+=b*np.clip(1.0-z,0,.3)*.32
    leg=1-_s(z,.45,.7);c=np.where(x>0,.095,-.095);p[:,0]=p[:,0]*(1-.26*leg)+c*.26*leg
    o.data.vertices.foreach_set('co',((p-M[:3,3])@np.linalg.inv(M[:3,:3]).T).astype(np.float32).ravel());me.update();return p
def _coat(o,p,doe,head,size=2048):
    """Paint the coat into the mesh's own texture layout, from where each texel sits on the animal."""
    me=o.data;me.calc_loop_triangles();t=np.empty(len(me.loop_triangles)*3,np.int32);me.loop_triangles.foreach_get('loops',t);uv=np.empty(len(me.loops)*2,np.float32);me.uv_layers[0].data.foreach_get('uv',uv);uv=uv.reshape(-1,2);lv=np.empty(len(me.loops),np.int32);me.loops.foreach_get('vertex_index',lv)
    P=np.zeros((size,size,3),np.float32);hit=np.zeros((size,size),bool)
    for tri in t.reshape(-1,3):
        q=uv[tri]*size-.5;w=p[lv[tri]];x0,y0=np.floor(q.min(0)-2).astype(int).clip(0,size-1);x1,y1=np.ceil(q.max(0)+2).astype(int).clip(0,size-1);X,Y=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1))
        d=(q[1,1]-q[2,1])*(q[0,0]-q[2,0])+(q[2,0]-q[1,0])*(q[0,1]-q[2,1])
        if abs(d)<1e-6:continue
        a=((q[1,1]-q[2,1])*(X-q[2,0])+(q[2,0]-q[1,0])*(Y-q[2,1]))/d;b=((q[2,1]-q[0,1])*(X-q[2,0])+(q[0,0]-q[2,0])*(Y-q[2,1]))/d;c=1-a-b;m=np.minimum(np.minimum(a,b),c);e=3/max(1,abs(d)**.5);inside=m>=-1e-4;ok=(inside|((m>-e)&~hit[y0:y1+1,x0:x1+1]))
        P[y0:y1+1,x0:x1+1][ok]=(a[...,None]*w[0]+b[...,None]*w[1]+c[...,None]*w[2])[ok];hit[y0:y1+1,x0:x1+1]|=inside
    mat=me.materials[0];b=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED');s=b.inputs['Base Color'].links[0].from_node
    while s.type!='TEX_IMAGE':s=next(i for i in s.inputs if i.is_linked and i.type=='RGBA').links[0].from_node
    im=s.image;w,h=im.size;old=np.empty(w*h*4,np.float32);im.pixels.foreach_get(old);old=old.reshape(h,w,4)[:,:,:3];gx=np.clip(((np.arange(size)+.5)/size*w).astype(int),0,w-1);gy=np.clip(((np.arange(size)+.5)/size*h).astype(int),0,h-1);old=old[gy][:,gx]
    lum=old@np.array([.3,.6,.1],np.float32);ref=np.median(lum[hit]);det=np.clip(lum/ref,.35,1.7)
    x,y,z=P[...,0],P[...,1],P[...,2];ax_=np.abs(x);rng=np.random.default_rng(3);tab=rng.random((64,64))
    def nz(u,v):
        i,j=np.floor(u).astype(int),np.floor(v).astype(int);f,g=u-i,v-j;f=f*f*(3-2*f);g=g*g*(3-2*g);T=lambda a,b:tab[a%64,b%64];return (T(i,j)*(1-f)+T(i+1,j)*f)*(1-g)+(T(i,j+1)*(1-f)+T(i+1,j+1)*f)*g
    # sRGB colours measured by eye from photographs of the herd in Karimnagar
    back=np.array((.43,.29,.18) if doe else (.36,.25,.17));side=np.array((.56,.39,.25) if doe else (.47,.345,.24));pale=np.array((.83,.76,.66));dark=np.array((.20,.13,.09))
    wob=.05*(nz(y*9,z*9)-.5);top=_s(z+wob,.92,1.22)[...,None];c=side*(1-top)+back*top
    if head:
        c=side*.95+0*c;up=_s(z,1.42,1.56)[...,None];c=c*(1-.3*up)+back*.3*up;th=((1-_s(z+(y+1.1)*.5,1.36,1.44))*_s(-y,.80,.9))[...,None];c=c*(1-th)+pale*th
        c=c*(.45+.55*det[...,None]);dk=np.clip((.62-lum/ref)*2.6,0,1)[...,None];c=c*(1-dk)+c*.35*dk
    else:
        belly=(1-_s(z+wob*.8,.80,.90))*_s(z,.55,.70);inner=(1-_s(ax_,.045,.10))*(1-_s(z,.6,.8));leg=(1-_s(z,.50,.98));throat=_s(-y,.62,.80)*(1-_s(z+(y+.7)*1.0,1.06,1.16));rump=_s(y,.80,.90)*(1-_s(ax_,.05,.10))*_s(z,.7,.8)
        for m,k in ((leg,.38),(belly,.9),(inner,.8),(throat,.9),(rump,.85)):m=(m*k)[...,None];c=c*(1-m)+pale*m
        spine=(1-_s(ax_,.018,.05))*_s(z,1.05,1.15)*(1-_s(-y,.62,.9));c=c*(1-.65*spine[...,None])+dark*.65*spine[...,None]
        c=c*(.72+.28*np.clip(det,.5,1.4))[...,None];hoof=(1-_s(z,.045,.075))[...,None];c=c*(1-hoof)+np.array((.07,.055,.05))*hoof
        # spots lie in rows that run along the body; the lowest row nearly joins into a line
        th=np.arctan2(ax_,z-.98)*.255;v=(th-.035)/.062;row=np.round(v);u=y/.074+.5*(row%2)+.9*nz(row*7.3+.5,y*1.7);col=np.round(u);jx,jy,jr=(tab[(col.astype(int)*k+row.astype(int)*7+j)%64,(row.astype(int)*13+col.astype(int)*5)%64]-.5 for k,j in ((3,1),(5,9),(11,4)))
        low=row>=5;d=np.hypot((u-col-jx*.45)*.074*np.where(low,.62,.86),(v-row-jy*.5)*.062);r=.0105+.006*jr+np.where(y<-.3,-.0025,0);on=(1-_s(d,r*.72,r*1.18))*(row>=0)*(row<=6)*_s(y,-.80,-.62)*(1-_s(y,.86,.94))*_s(z,.80,.87)
        c=c*(1-.93*on[...,None])+np.array((.88,.82,.72))*.93*on[...,None]
    c=np.clip(c,0,1);out=np.ones((size,size,4),np.float32);out[...,:3]=c;i=bpy.data.images.new(o.name+' coat',size,size);i.pixels.foreach_set(out.ravel());i.update();i.pack();return i
def _coatmat(name,img,hair):
    m=bpy.data.materials.new(name);m.use_nodes=True;t=m.node_tree;p=t.nodes['Principled BSDF'];i=t.nodes.new('ShaderNodeTexImage');i.image=img;g=t.nodes.new('ShaderNodeGamma') if False else None
    if hair:
        t.nodes.remove(p);info=t.nodes.new('ShaderNodeHairInfo');r=t.nodes.new('ShaderNodeMapRange');r.inputs[3].default_value=.72;r.inputs[4].default_value=1.22;t.links.new(info.outputs['Random'],r.inputs[0]);x=t.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;t.links.new(i.outputs[0],x.inputs[6]);t.links.new(r.outputs[0],x.inputs[7])
        h=t.nodes.new('ShaderNodeBsdfHairPrincipled');h.parametrization='COLOR';h.inputs['Roughness'].default_value=.38;h.inputs['Radial Roughness'].default_value=.55;t.links.new(x.outputs[2],h.inputs['Color']);t.links.new(h.outputs[0],t.nodes['Material Output'].inputs[0])
    else:t.links.new(i.outputs[0],p.inputs['Base Color']);p.inputs['Roughness'].default_value=.75;p.inputs['Specular IOR Level'].default_value=.25
    return m
def _antlers(arm,mat):
    """Lyre-shaped beams with a brow tine and a forked top, bound to the head bone."""
    bm=bmesh.new()
    def tube(pts,r0,r1):
        n=26;P=[Vector(q) for q in pts];C=[]
        for i in range(n):
            u=i/(n-1)*(len(P)-1);k=min(int(u),len(P)-2);f=u-k;a,b,c,d=P[max(k-1,0)],P[k],P[k+1],P[min(k+2,len(P)-1)];C.append(.5*((2*b)+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3))
        prev=None
        for i,c in enumerate(C):
            d=(C[min(i+1,n-1)]-C[max(i-1,0)]).normalized();e=d.orthogonal().normalized();g=d.cross(e);u=i/(n-1);r=(r0+(r1-r0)*u**.8);ring=[bm.verts.new(c+(e*math.cos(a)+g*math.sin(a))*r*(1+.14*math.sin(a*3+i*.4)+.10*noise.noise(c*60))) for a in [math.tau*j/12 for j in range(12)]]
            if prev:
                for j in range(12):bm.faces.new((prev[j],prev[(j+1)%12],ring[(j+1)%12],ring[j]))
            prev=ring
        bm.faces.new(prev)
    for s in (-1,1):
        b=(s*.055,-1.0,1.66);tube([b,(s*.10,-.93,1.80),(s*.24,-.80,2.02),(s*.31,-.78,2.26),(s*.24,-.88,2.52)],.021,.005);tube([(s*.066,-.985,1.70),(s*.10,-1.10,1.76),(s*.12,-1.17,1.90)],.014,.004);tube([(s*.305,-.78,2.20),(s*.26,-.70,2.32),(s*.20,-.68,2.42)],.012,.004)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);o=mesh('Antlers',bm,mat,smooth=True);bpy.context.view_layer.update();o.parent=arm;o.parent_type='BONE';b=arm.pose.bones['RigHead_00'];o.parent_bone=b.name
    o.matrix_parent_inverse=(arm.matrix_world@arm.data.bones[b.name].matrix_local@Matrix.Translation((0,arm.data.bones[b.name].length,0))).inverted();return o
from mathutils import Matrix
_coats={};SLOW=1.35;DRIFT={};ACT={}
def _inplace(arm,act,name):
    """Remove a clip's own travel, remember it as metres per frame, and centre the animal on its rest pose."""
    if name in DRIFT:return
    ad=arm.animation_data;ad.action=act
    if act.slots:ad.action_slot=act.slots[0]
    s=bpy.context.scene;L=act.frame_range[1];pb=arm.pose.bones['RigPelvis_02'];at=[]
    for f in (0,L):s.frame_set(int(f),subframe=f%1);at.append(arm.matrix_world@pb.head)
    d=at[1]-at[0];off=at[0]-arm.matrix_world@arm.data.bones['RigPelvis_02'].head_local
    if abs(d.y)<.3:d=Vector((0,0,0))
    top=arm.pose.bones['RigRoot_01'];M=(arm.matrix_world@top.bone.matrix_local).to_3x3().inverted()
    cs=[c for l in act.layers for st in l.strips for b in st.channelbags for c in b.fcurves if c.data_path=='pose.bones["RigRoot_01"].location'];print('ROOT',name,round(d.y,2),len(cs))
    if len(cs)<3:
        bag=act.layers[0].strips[0].channelbags[0]
        for i in range(3):
            if not any(c.array_index==i for c in cs):c=bag.fcurves.new('pose.bones["RigRoot_01"].location',index=i);c.keyframe_points.insert(0,0);c.keyframe_points.insert(L,0);cs.append(c)
    for c in cs:
        for k in c.keyframe_points:v=M@Vector((d.x*k.co.x/L+off.x,d.y*k.co.x/L+off.y,0));k.co.y-=v[c.array_index];k.interpolation='LINEAR'
        c.update()
    DRIFT[name]=abs(d.y)/L
def chital(kind,doe,clips,hairs=60000,seed=1):
    """Collection holding one animal. clips: (action, first frame, last frame, blend-in frames, phase)."""
    old=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=SRC);new=[o for o in bpy.data.objects if o not in old];bpy.context.view_layer.update();arm=next(o for o in new if o.type=='ARMATURE');col=bpy.data.collections.new(kind);root=next(o for o in new if o.parent is None and any(c==arm or arm in c.children_recursive for c in [o]))
    acts={a.name.split('.')[0]:a for a in bpy.data.actions}
    for o in new:
        if o.animation_data and o!=arm:o.animation_data_clear()
    for o in list(new):
        if o.type=='MESH' and (o.name.startswith('Ico') or 'Chifre' in o.name):new.remove(o);bpy.data.objects.remove(o)
    ad=arm.animation_data or arm.animation_data_create();ad.action=None
    for t in list(ad.nla_tracks):ad.nla_tracks.remove(t)
    for name in sorted({c[0] for c in clips}):ACT.setdefault(name,acts[name]);_inplace(arm,ACT[name],name)   # every animal shares the corrected clip
    ad.action=None
    for name,a,b,blend,phase in clips:
        act=ACT[name];tr=ad.nla_tracks.new();tr.name=name;st=tr.strips.new(name,int(a),act);L=act.frame_range[1];st.action_frame_start=0;st.action_frame_end=L;k_=SLOW if name=='Trot' else 1;st.scale=k_;st.repeat=(b-a)/L/k_+1;st.frame_start=a-phase*L*k_;st.blend_in=0;st.extrapolation='HOLD_FORWARD';st.use_animated_influence=blend>0
        if st.action_slot is None and act.slots:st.action_slot=act.slots[0]
        if blend:
            for f,v in ((a,0),(a+blend,1)):st.influence=v;st.keyframe_insert('influence',frame=f)
    for o in [q for q in new if q.type=='MESH']:
        head='Head' in o.data.materials[0].name;eye=o.data.materials[0].name.startswith('material');key_=(o.data.materials[0].name.split('.')[0],doe)
        for f in o.data.polygons:f.use_smooth=True
        if eye:
            p=next(n for n in o.data.materials[0].node_tree.nodes if n.type=='BSDF_PRINCIPLED');p.inputs['Roughness'].default_value=.06;p.inputs['Coat Weight'].default_value=1;continue
        p=_slim(o,doe)
        if key_ not in _coats:im=_coat(o,p,doe,head);_coats[key_]=(_coatmat('Hide',im,False),_coatmat('Hair',im,True))
        o.data.materials.clear();[o.data.materials.append(m) for m in _coats[key_]]
        s=o.modifiers.new('Smooth','SUBSURF');s.levels=s.render_levels=1
        g=o.vertex_groups.new(name='Fur');bare=lambda q:.0 if (q[2]<.09 or (head and q[1]<-1.27)) else 1.
        for i,q in enumerate(p):g.add([i],float(bare(q)),'REPLACE')
        lg=o.vertex_groups.new(name='Long')
        for i,q in enumerate(p):lg.add([i],float(np.clip(.30+.70*_s(q[2],.6,.95),0,1)*(.45 if head else 1)),'REPLACE')
        m=o.modifiers.new('Fur','PARTICLE_SYSTEM');ps=m.particle_system;ps.seed=seed;S=ps.settings;S.type='HAIR';S.count=int(hairs*(.35 if head else 1));S.use_advanced_hair=True;unit=1/o.matrix_world.to_scale().x
        S.hair_length=.024;S.hair_step=3;S.render_step=S.display_step=3;S.emit_from='FACE';S.use_modifier_stack=True;S.use_emit_random=True;S.distribution='RAND'
        S.normal_factor=.0030;S.object_align_factor=(0,.0075,-.0035);S.factor_random=.0011;S.length_random=.35;S.root_radius=.00055*unit;S.tip_radius=.00008*unit;S.radius_scale=1;S.shape=-.2;S.material=2;ps.vertex_group_density='Fur';ps.vertex_group_length='Long'
    if not doe:
        an,t,pp=shader('Antler');n=t.nodes.new;z=n('ShaderNodeTexNoise');z.inputs['Scale'].default_value=30;z.inputs['Detail'].default_value=6;r=n('ShaderNodeValToRGB');t.links.new(z.outputs[0],r.inputs[0]);r.color_ramp.elements[0].position=.35;r.color_ramp.elements[0].color=(.055,.030,.016,1);r.color_ramp.elements[1].position=.7;r.color_ramp.elements[1].color=(.30,.20,.12,1);t.links.new(r.outputs[0],pp.inputs['Base Color']);pp.inputs['Roughness'].default_value=.5;new.append(_antlers(arm,an))
    e=bpy.data.objects.new('turn',None);e.rotation_euler.z=math.pi/2;e.scale=(SIZE,)*3;col.objects.link(e)
    for o in new:
        for c in list(o.users_collection):c.objects.unlink(o)
        col.objects.link(o)
        if o.parent is None:o.parent=e
    return col

STOP=112
def herd(hairs=45000):
    G=lambda c,ph,stop=STOP:(('Trot',30,stop+6,0,ph),(c,stop-4,max(170,STOP+60),12,ph))
    k={'stag-up':chital('stag-up',False,G('Stand_Breathing_01',.1),hairs,1),'stag-graze':chital('stag-graze',False,G('Stand_Eating_01',.45),hairs,2),'doe-up':chital('doe-up',True,G('Stand_Breathing_01',.6),hairs,3),'doe-graze':chital('doe-graze',True,G('Stand_Eating_01',.3),hairs,4),'doe-graze2':chital('doe-graze2',True,G('Stand_Eating_01',.7),hairs,5),'doe-walk':chital('doe-walk',True,(('Trot',30,STOP+2,0,.4),('Stand_Breathing_01',STOP-4,max(170,STOP+60),12,.85)),hairs,6)}
    v=DRIFT['Trot']*SIZE/SLOW;print('TROT speed',round(v*24,2),'m/s');return k,v
def arrive(col,loc,rot,size,start_x,speed):
    """Trot in from start_x at the speed of the feet, then turn to face rot."""
    o=bpy.data.objects.new('Chital',None);o.instance_type='COLLECTION';o.instance_collection=col;o.location=loc;o.scale=(size,)*3;link(o);h=Vector(loc);side=0 if start_x<h.x else math.pi
    if side==0 and rot>math.pi:rot-=math.tau
    begin=max(31,STOP-abs(start_x-h.x)/(speed*size));x0=h.x-(STOP-begin)*speed*size*(1 if side==0 else -1);key(o,'location',[(begin,Vector((x0,h.y,0))),(STOP,h)])
    for c in curves(o):
        for q in c.keyframe_points:q.interpolation='LINEAR'
    key(o,'rotation_euler',[(begin,Vector((0,0,side))),(STOP-10,Vector((0,0,side))),(STOP+6,Vector((0,0,rot)))]);key(o,'hide_render',[(1,True),(begin,False)]);return o
