"""Shared helpers for part 2: photographed materials, real-size parts, mechanical moves.
Units are metres. Materials are box-projected, so parts need no UVs."""
import bpy,bmesh,math,os,random
from mathutils import Vector,noise
ASSETS=os.path.abspath('cache/assets')

def link(o,parent=None):
    bpy.context.collection.objects.link(o);o.parent=parent;return o
def empty(loc=(0,0,0),parent=None,name='rig'):
    o=bpy.data.objects.new(name,None);o.location=loc;return link(o,parent)
def mesh(name,bm,mat,loc=(0,0,0),parent=None,smooth=False):
    me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free()
    if mat:me.materials.append(mat)
    if smooth:
        for p in me.polygons:p.use_smooth=True
    o=bpy.data.objects.new(name,me);o.location=loc;return link(o,parent)
def box(size,mat,loc=(0,0,0),parent=None,bevel=.015,name='box'):
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
    bmesh.ops.scale(bm,vec=size,verts=bm.verts)
    if bevel:bmesh.ops.bevel(bm,geom=bm.edges[:],offset=min(bevel,min(size)*.3),segments=2,affect='EDGES')
    return mesh(name,bm,mat,loc,parent)
def rod(a,c,r,mat,parent=None,seg=14):
    a,c=Vector(a),Vector(c);d=c-a
    bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=r,radius2=r,depth=d.length)
    o=mesh('rod',bm,mat,(a+c)/2,parent);o.rotation_euler=d.to_track_quat('Z','Y').to_euler();return o
def ibeam(length,h,w,mat,loc=(0,0,0),parent=None,t=.03):
    """I-section running along local Z from 0 to length."""
    p=[(-w/2,-h/2),(w/2,-h/2),(w/2,-h/2+t),(t/2,-h/2+t),(t/2,h/2-t),(w/2,h/2-t),(w/2,h/2),(-w/2,h/2),(-w/2,h/2-t),(-t/2,h/2-t),(-t/2,-h/2+t),(-w/2,-h/2+t)]
    return extrude(p,length,mat,loc,parent)
def extrude(outline,depth,mat,loc=(0,0,0),parent=None,name='extrusion'):
    bm=bmesh.new();f=bm.faces.new([bm.verts.new((x,y,0)) for x,y in outline])
    top=bmesh.ops.extrude_face_region(bm,geom=[f])['geom']
    bmesh.ops.translate(bm,vec=(0,0,depth),verts=[v for v in top if isinstance(v,bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    return mesh(name,bm,mat,loc,parent)
def gear(r,teeth,depth,mat,loc,parent=None):
    out=[]
    for i in range(teeth):
        for k,q in [(0,.9),(.28,.9),(.38,1.03),(.72,1.03),(.82,.9)]:
            a=math.tau*(i+k)/teeth;out.append((r*q*math.cos(a),r*q*math.sin(a)))
    g=extrude(out,depth,mat,loc,parent,'gear')
    extrude([(r*.72*math.cos(a*math.tau/48),r*.72*math.sin(a*math.tau/48)) for a in range(48)],.06,mat,(0,0,depth-.02),g)
    extrude([(r*.2*math.cos(a*math.tau/24),r*.2*math.sin(a*math.tau/24)) for a in range(24)],.2,mat,(0,0,depth-.02),g)
    for a in range(6):
        t=a*math.tau/6;rod((r*.45*math.cos(t),r*.45*math.sin(t),depth),(r*.45*math.cos(t),r*.45*math.sin(t),depth+.1),r*.06,mat,g)
    return g

# ---- animation ----
def curves(o):
    for layer in o.animation_data.action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:yield from bag.fcurves
def key(o,prop,frames):
    for f,v in frames:
        setattr(o,prop,bool(v) if prop=='hide_render' else v);o.keyframe_insert(prop,frame=f)
def travel(o,start,length,offset,settle=.02):
    """Slide home from an offset, running slightly past the stop and back."""
    home=Vector(o.location);off=Vector(offset)
    key(o,'location',[(start,home+off),(start+length*.82,home-off*settle),(start+length,home)])
def hinge(o,start,length,rot,settle=.03):
    home=Vector(o.rotation_euler);r=Vector(rot)
    key(o,'rotation_euler',[(start,home+r),(start+length*.82,home-r*settle),(start+length,home)])
def spin(o,axis,turns,start,end):
    home=Vector(o.rotation_euler);v=home.copy();v[axis]+=turns*math.tau
    key(o,'rotation_euler',[(start,home),(end,v)])
    for c in curves(o):
        for k in c.keyframe_points:k.interpolation='LINEAR'

# ---- materials ----
def shader(name):
    m=bpy.data.materials.new(name);m.use_nodes=True;t=m.node_tree
    return m,t,t.nodes['Principled BSDF']
def scanned(name,asset,size,metal=0,bump=.02,rough_mul=1,tint=None,wet=0,local=True):
    """Photographed surface. size is the metres one tile covers; wet adds puddles."""
    m,t,p=shader(name);n=t.nodes.new;L=t.links.new
    co=n('ShaderNodeTexCoord').outputs['Object'] if local else n('ShaderNodeNewGeometry').outputs['Position']
    mp=n('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1/size,)*3;L(co,mp.inputs[0])
    def img(kind):
        i=n('ShaderNodeTexImage');i.image=bpy.data.images.load(f'{ASSETS}/{asset}_{kind}.jpg',check_existing=True)
        i.projection='BOX';i.projection_blend=.2;L(mp.outputs[0],i.inputs[0])
        if kind!='diff':i.image.colorspace_settings.name='Non-Color'
        return i.outputs[0]
    col=img('diff')
    if tint:
        x=n('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1
        L(col,x.inputs[6]);x.inputs[7].default_value=(*tint,1);col=x.outputs[2]
    mul=n('ShaderNodeMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=rough_mul;mul.use_clamp=True
    L(img('rough'),mul.inputs[0]);rough=mul.outputs[0]
    b=n('ShaderNodeBump');b.inputs['Distance'].default_value=bump;L(img('disp'),b.inputs['Height'])
    if wet:
        nz=n('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=.35;nz.inputs['Detail'].default_value=5
        L(n('ShaderNodeNewGeometry').outputs['Position'],nz.inputs[0])
        r=n('ShaderNodeMapRange');r.inputs[1].default_value=.56-wet*.2;r.inputs[2].default_value=.62-wet*.2;L(nz.outputs[0],r.inputs[0])
        a=n('ShaderNodeMix');L(r.outputs[0],a.inputs[0]);L(rough,a.inputs[2]);a.inputs[3].default_value=.04;rough=a.outputs[0]
        s=n('ShaderNodeMapRange');s.inputs[3].default_value=1;s.inputs[4].default_value=.06;L(r.outputs[0],s.inputs[0]);L(s.outputs[0],b.inputs['Strength'])
        d=n('ShaderNodeMix');d.data_type='RGBA';d.blend_type='MULTIPLY';L(r.outputs[0],d.inputs[0]);L(col,d.inputs[6]);d.inputs[7].default_value=(.4,.38,.36,1);col=d.outputs[2]
    L(col,p.inputs['Base Color']);L(rough,p.inputs['Roughness']);L(b.outputs[0],p.inputs['Normal'])
    p.inputs['Metallic'].default_value=metal;return m
def land(name,layers,scale=.03,seed=0):
    """Ground that drifts between photographed surfaces: layers of (asset, metres per tile, tint)."""
    m,t,p=shader(name);n=t.nodes.new;L=t.links.new;pos=n('ShaderNodeNewGeometry').outputs['Position'];col=None
    for i,(a,size,tint) in enumerate(layers):
        mp=n('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1/size,)*3;L(pos,mp.inputs[0]);im=n('ShaderNodeTexImage');im.image=bpy.data.images.load(f'{ASSETS}/{a}_diff.jpg',check_existing=True);im.projection='BOX';L(mp.outputs[0],im.inputs[0])
        x=n('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;L(im.outputs[0],x.inputs[6]);x.inputs[7].default_value=(*tint,1);c=x.outputs[2]
        if col is None:col=c;continue
        z=n('ShaderNodeTexNoise');z.noise_dimensions='4D';z.inputs['W'].default_value=seed+i*7.3;z.inputs['Scale'].default_value=scale*(1+i*.6);z.inputs['Detail'].default_value=9;z.inputs['Roughness'].default_value=.62;L(pos,z.inputs[0]);r=n('ShaderNodeMapRange');r.inputs[1].default_value=.46;r.inputs[2].default_value=.56;L(z.outputs[0],r.inputs[0])
        y=n('ShaderNodeMix');y.data_type='RGBA';L(r.outputs[0],y.inputs[0]);L(col,y.inputs[6]);L(c,y.inputs[7]);col=y.outputs[2]
    L(col,p.inputs['Base Color']);p.inputs['Roughness'].default_value=.95;return m
def plain(name,colour,rough,metal=0,emit=0):
    m,t,p=shader(name);p.inputs['Base Color'].default_value=(*colour,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
    if emit:p.inputs['Emission Color'].default_value=(*colour,1);p.inputs['Emission Strength'].default_value=emit
    return m
def stucco(name,colour,age=.35,rough=.75):
    """Painted plaster: even colour with faint cloudiness and rain streaks, and a photographed grain in the relief only."""
    m,t,p=shader(name);n=t.nodes.new;L=t.links.new;pos=n('ShaderNodeNewGeometry').outputs['Position']
    def noise_(scale,stretch,detail):
        mp=n('ShaderNodeMapping');mp.inputs['Scale'].default_value=stretch;L(pos,mp.inputs[0]);z=n('ShaderNodeTexNoise');z.inputs['Scale'].default_value=scale;z.inputs['Detail'].default_value=detail;L(mp.outputs[0],z.inputs[0]);return z.outputs[0]
    def dirt(c,src,lo,hi,amt,tint):
        r=n('ShaderNodeMapRange');r.inputs[1].default_value=lo;r.inputs[2].default_value=hi;r.inputs[4].default_value=amt;L(src,r.inputs[0]);x=n('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';L(r.outputs[0],x.inputs[0]);x.inputs[7].default_value=(*tint,1)
        if isinstance(c,tuple):x.inputs[6].default_value=(*c,1)
        else:L(c,x.inputs[6])
        return x.outputs[2]
    c=dirt(colour,noise_(.5,(1,1,1),6),.4,.75,age,(.72,.68,.62));c=dirt(c,noise_(2.2,(1,1,.06),6),.52,.72,age*.9,(.55,.5,.45));L(c,p.inputs['Base Color'])
    b=n('ShaderNodeBump');b.inputs['Distance'].default_value=.004;L(noise_(38,(1,1,1),5),b.inputs['Height']);L(b.outputs[0],p.inputs['Normal']);p.inputs['Roughness'].default_value=rough;return m
def granite(name,ground,crystal,fleck,polish=1,coords=None,sweep=None):
    """Interlocking crystals. polish 0 is sawn stone, 1 is mirror.
    sweep=(empty) polishes everything left of that empty along its local X."""
    m,t,p=shader(name);n=t.nodes.new;L=t.links.new
    tc=n('ShaderNodeTexCoord');tc.object=coords;co=tc.outputs['Object']
    warp=n('ShaderNodeTexNoise');warp.inputs['Scale'].default_value=14;L(co,warp.inputs[0])
    add=n('ShaderNodeVectorMath');add.operation='MULTIPLY_ADD';add.inputs[1].default_value=(.05,)*3;L(warp.outputs[1],add.inputs[0]);L(co,add.inputs[2])
    def cells(scale,lo,hi):
        v=n('ShaderNodeTexVoronoi');v.inputs['Scale'].default_value=scale;L(add.outputs[0],v.inputs[0])
        r=n('ShaderNodeMapRange');r.inputs[1].default_value=lo;r.inputs[2].default_value=hi;r.inputs[3].default_value=1;r.inputs[4].default_value=0;L(v.outputs['Distance'],r.inputs[0]);return r.outputs[0],v.outputs['Color']
    def mix(f,a,c):
        x=n('ShaderNodeMix');x.data_type='RGBA';L(f,x.inputs[0])
        for s,i in ((a,6),(c,7)):
            if isinstance(s,tuple):x.inputs[i].default_value=(*s,1)
            else:L(s,x.inputs[i])
        return x.outputs[2]
    big,var=cells(27,.34,.52);small,_=cells(85,.18,.34)
    sep=n('ShaderNodeSeparateColor');L(var,sep.inputs[0])
    tone=mix(sep.outputs[0],tuple(c*.45 for c in crystal),crystal)
    col=mix(small,mix(big,ground,tone),fleck)
    soft=n('ShaderNodeTexNoise');soft.inputs['Scale'].default_value=1.3;L(co,soft.inputs[0])
    x=n('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=.5;L(col,x.inputs[6]);L(soft.outputs[0],x.inputs[7]);col=x.outputs[2]
    grit=n('ShaderNodeTexNoise');grit.inputs['Scale'].default_value=22;grit.inputs['Detail'].default_value=8;L(co,grit.inputs[0])
    b=n('ShaderNodeBump');b.inputs['Distance'].default_value=.03;L(grit.outputs[0],b.inputs['Height'])
    if sweep:
        tw=n('ShaderNodeTexCoord');tw.object=sweep;s=n('ShaderNodeSeparateXYZ');L(tw.outputs['Object'],s.inputs[0])
        r=n('ShaderNodeMapRange');r.inputs[1].default_value=-.06;r.inputs[2].default_value=.06;L(s.outputs[0],r.inputs[0]);raw=r.outputs[0]
    else:
        v=n('ShaderNodeValue');v.outputs[0].default_value=1-polish;raw=v.outputs[0]
    ro=n('ShaderNodeMapRange');ro.inputs[3].default_value=.035;ro.inputs[4].default_value=.8;L(raw,ro.inputs[0]);L(ro.outputs[0],p.inputs['Roughness'])
    L(raw,b.inputs['Strength']);L(b.outputs[0],p.inputs['Normal'])
    dust=mix(raw,(0,0,0),(.085,.082,.08));a=n('ShaderNodeMix');a.data_type='RGBA';a.blend_type='ADD';a.inputs[0].default_value=1;L(col,a.inputs[6]);L(dust,a.inputs[7])
    L(a.outputs[2],p.inputs['Base Color']);return m

# ---- lights, camera, render ----
def area(loc,target,power,colour,size,parent=None):
    l=bpy.data.lights.new('Lamp','AREA');l.energy=power;l.color=colour;l.size=size
    o=bpy.data.objects.new('Lamp',l);o.location=loc;o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler();return link(o,parent)
def render(width,samples,frames,folder):
    s=bpy.context.scene;r=s.render;r.engine='CYCLES'
    p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='METAL';p.refresh_devices()
    for d in p.devices:d.use=d.type=='METAL'
    s.cycles.device='GPU';s.cycles.samples=samples;s.cycles.use_denoising=True;s.cycles.max_bounces=6
    r.use_motion_blur=True;r.motion_blur_shutter=.45;r.use_persistent_data=True
    r.resolution_x=width;r.resolution_y=width*16//9;r.image_settings.file_format='PNG'
    s.view_settings.look='AgX - High Contrast'
    s.cycles.transparent_max_bounces=max(24,s.cycles.transparent_max_bounces);s.cycles.volume_bounces=0;s.cycles.sample_clamp_indirect=4
    import time;os.makedirs(folder,exist_ok=True)
    for f in frames:
        out=os.path.abspath(f'{folder}/{f:04}.png')
        if os.path.exists(out):continue
        t=time.monotonic();s.frame_set(f);r.filepath=out+'.part.png';bpy.ops.render.render(write_still=True);os.replace(out+'.part.png',out)
        print('FRAME',f,round(time.monotonic()-t,2),flush=True)

# ---- shared outdoor kit ----
_kit={}
def plant(asset,loc,height,rot=0,parent=None):
    """Instance of a scanned plant, scaled to a height in metres."""
    if asset not in _kit:
        with bpy.data.libraries.load(f'{ASSETS}/models/{asset}/{asset}.blend') as (src,dst):dst.objects=list(src.objects)
        col=bpy.data.collections.new(asset);obs=[o for o in dst.objects if o and o.type=='MESH' and not any(w in o.name.upper() for w in ('LOD1','LOD2','LOD3'))]
        if 'tree' in asset:obs=[o for o in obs if 'geometry_nodes' not in o.name and o.dimensions.z>2]   # the files also hold loose twigs and a bare skeleton
        for o in obs:col.objects.link(o)
        for i in bpy.data.images:
            if i.filepath and not os.path.exists(bpy.path.abspath(i.filepath)):
                p=f'{ASSETS}/models/{asset}/textures/'+os.path.basename(i.filepath.replace('\\','/'))
                if os.path.exists(p):i.filepath=p
        for m in {q.material for o in obs for q in o.material_slots if q.material and q.material.use_nodes}:   # fresher green than the dry scans
            if not any(w in m.name.lower() for w in ('lea','shrub','jacaranda','foliage','grass')) or any(w in m.name.lower() for w in ('trunk','bark','branch')):continue
            t=m.node_tree
            for p in [n for n in t.nodes if n.type=='BSDF_PRINCIPLED' and n.inputs['Base Color'].is_linked]:
                c=p.inputs['Base Color'].links[0].from_socket;h=t.nodes.new('ShaderNodeHueSaturation');h.inputs['Hue'].default_value=.53;h.inputs['Saturation'].default_value=1.05;h.inputs['Value'].default_value=1.3;t.links.new(c,h.inputs['Color']);t.links.new(h.outputs[0],p.inputs['Base Color'])
                # sunlight passes through leaves, so they glow when the sun is behind them
                w=[l.to_socket for l in p.outputs[0].links];g=t.nodes.new('ShaderNodeBsdfTranslucent');t.links.new(h.outputs[0],g.inputs[0]);x=t.nodes.new('ShaderNodeMixShader');x.inputs[0].default_value=.38
                if p.inputs['Alpha'].is_linked:
                    tr=t.nodes.new('ShaderNodeBsdfTransparent');y=t.nodes.new('ShaderNodeMixShader');t.links.new(p.inputs['Alpha'].links[0].from_socket,y.inputs[0]);t.links.new(tr.outputs[0],y.inputs[1]);t.links.new(g.outputs[0],y.inputs[2]);g=y
                t.links.new(p.outputs[0],x.inputs[1]);t.links.new(g.outputs[0],x.inputs[2]);[t.links.new(x.outputs[0],q) for q in w]
            print('LEAF',asset,m.name)
        bpy.context.view_layer.update();z=[(o.matrix_basis@Vector(c)).z for o in obs for c in o.bound_box]
        _kit[asset]=(col,max(z)-min(0,min(z)))
    col,h=_kit[asset];o=bpy.data.objects.new(asset,None);o.instance_type='COLLECTION';o.instance_collection=col
    o.location=loc;s=height/h;o.scale=(s,s,s);o.rotation_euler.z=rot;return link(o,parent)
_sprig={}
def sprig(asset,part,loc,size=1,rot=0):
    """One single scanned grass clump, centred, at size times its real height."""
    if (asset,part) not in _sprig:
        if asset not in _kit:bpy.data.objects.remove(plant(asset,(0,0,-99),.1))
        src=next(o for o in _kit[asset][0].objects if o.name.split('.')[0]==f'{asset}_{part}');o=src.copy();o.location=(0,0,0);c=bpy.data.collections.new(f'{asset}_{part}');c.objects.link(o);_sprig[(asset,part)]=c
    o=bpy.data.objects.new('sprig',None);o.instance_type='COLLECTION';o.instance_collection=_sprig[(asset,part)];o.location=loc;o.scale=(size,)*3;o.rotation_euler.z=rot;return link(o)
def show(o,f):
    """Keep a part and its children out of the picture until frame f."""
    for c in [o,*o.children_recursive]:key(c,'hide_render',[(1,f>1),(max(1,int(f)),False)])
def lettering(text,font,size,depth,mat,loc,parent=None):
    c=bpy.data.curves.new(text,'FONT');c.body=text;c.font=bpy.data.fonts.load(font,check_existing=True);c.size=size;c.extrude=depth;c.bevel_depth=.01;c.align_x='CENTER';c.materials.append(mat)
    o=bpy.data.objects.new(text,c);o.location=loc;o.rotation_euler.x=math.pi/2;return link(o,parent)
def sky(name,strength,turn=0):
    s=bpy.context.scene;w=s.world=bpy.data.worlds.new('Sky');w.use_nodes=True;n=w.node_tree.nodes;L=w.node_tree.links.new
    e=n.new('ShaderNodeTexEnvironment');e.image=bpy.data.images.load(f'{ASSETS}/{name}.hdr');m=n.new('ShaderNodeMapping');m.inputs['Rotation'].default_value[2]=turn
    L(n.new('ShaderNodeTexCoord').outputs['Generated'],m.inputs[0]);L(m.outputs[0],e.inputs[0]);L(e.outputs[0],n['Background'].inputs[0]);n['Background'].inputs[1].default_value=strength
def mist(density,size=(300,300,30),loc=(0,40,14)):
    m=bpy.data.materials.new('Mist');m.use_nodes=True;t=m.node_tree;t.nodes.clear();v=t.nodes.new('ShaderNodeVolumeScatter');v.inputs['Density'].default_value=density;v.inputs['Anisotropy'].default_value=.4
    
    # thins out towards the top so the bank has no visible lid
    q=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(t.nodes.new('ShaderNodeTexCoord').outputs['Generated'],q.inputs[0]);r=t.nodes.new('ShaderNodeMapRange');r.interpolation_type='SMOOTHERSTEP';r.inputs[1].default_value=.15;r.inputs[2].default_value=1;r.inputs[3].default_value=density*1.5;r.inputs[4].default_value=0;t.links.new(q.outputs[2],r.inputs[0]);t.links.new(r.outputs[0],v.inputs['Density'])
    t.links.new(v.outputs[0],t.nodes.new('ShaderNodeOutputMaterial').inputs['Volume']);box(size,m,loc,None,0,'Mist')
def shoot(path,lens,fstop=4):
    """One continuous camera move. path holds (frame, position, look-at)."""
    s=bpy.context.scene;cam=bpy.data.cameras.new('Camera');co=s.camera=link(bpy.data.objects.new('Camera',cam))
    cam.sensor_fit='VERTICAL';cam.sensor_height=36;cam.lens=lens;cam.clip_end=2000;cam.dof.use_dof=True;cam.dof.aperture_fstop=fstop;aim=empty(name='aim')
    for f,p,t in path:
        co.location=p;co.keyframe_insert('location',frame=f);aim.location=t;aim.keyframe_insert('location',frame=f)
    c=co.constraints.new('TRACK_TO');c.target=aim;c.track_axis='TRACK_NEGATIVE_Z';c.up_axis='UP_Y';cam.dof.focus_object=aim
def frames(span):
    return [int(x) for x in span.split(',')] if '-' not in span else range(int(span.split('-')[0]),int(span.split('-')[1])+1)
def sunsky(name,strength,azimuth):
    """Photographed sky turned so its sun stands at azimuth (radians from +X)."""
    import numpy as np
    sky(name,strength);i=bpy.data.images.load(f'{ASSETS}/{name}.hdr',check_existing=True);w,h=i.size
    a=np.empty(w*h*4,np.float32);i.pixels.foreach_get(a);v=a.reshape(h,w,4)[:,:,:3].sum(2);r,c=divmod(int(v.argmax()),w)
    az=-((c+.5)/w-.5)*math.tau;el=((r+.5)/h-.5)*math.pi
    for n in bpy.context.scene.world.node_tree.nodes:
        if n.type=='MAPPING':n.inputs['Rotation'].default_value[2]=az-azimuth
    print('SKY',name,'sun elevation',round(math.degrees(el),1),'peak',round(float(v.max())))
def sunlamp(towards,energy,colour,angle=.01):
    s=bpy.data.lights.new('Sun','SUN');s.energy=energy;s.color=colour;s.angle=angle
    o=link(bpy.data.objects.new('Sun',s));o.rotation_euler=(-Vector(towards)).to_track_quat('-Z','Y').to_euler();return o
def hills(mat,items,seed=0):
    """Low rounded ridges for the horizon: items of (x, y, radius, height)."""
    for k,(x,y,r,h) in enumerate(items):
        bm=bmesh.new();bmesh.ops.create_grid(bm,x_segments=70,y_segments=70,size=r)
        for v in bm.verts:
            d=min(1,v.co.length/r);q=Vector((v.co.x/r*2.2+k*7+seed,v.co.y/r*2.2,0));v.co.z=h*max(0,(1-d*d))**1.5*(.75+.6*noise.fractal(q,1,2,5))-.5
        mesh('Hill',bm,mat,(x,y,-.3),smooth=True)
_tuft={}
def tuft(loc,h,seed=0,dry=.3):
    """Clump of bent grass blades. Six shapes are shared by every clump."""
    k=seed%6
    if k not in _tuft:
        r=random.Random(k);m=[plain(f'Blade {k}{j}',c,.6) for j,c in enumerate(((.10,.17,.035),(.16,.22,.05),(.34,.26,.10)))];bm=bmesh.new()
        for i in range(110):
            a=r.uniform(0,math.tau);q=abs(r.gauss(0,.22));b=Vector((q*math.cos(a),q*math.sin(a),-.05));l=r.uniform(.5,1.05);bend=r.uniform(.1,.55);d=Vector((math.cos(a+r.uniform(-1,1)),math.sin(a+r.uniform(-1,1)),0));s=Vector((-d.y,d.x,0))*.012;prev=None;mi=2 if r.random()<dry else r.randrange(2)
            for j in range(5):
                u=j/4;c=b+Vector((0,0,l*u*(1-.25*bend*u)))+d*bend*l*u*u;w=s*(1-u*.92);row=(bm.verts.new(c-w),bm.verts.new(c+w))
                if prev:bm.faces.new((prev[0],prev[1],row[1],row[0])).material_index=mi
                prev=row
        o=mesh('tuft',bm,None,loc);[o.data.materials.append(x) for x in m];_tuft[k]=o.data
    else:o=bpy.data.objects.new('tuft',_tuft[k]);o.location=loc;link(o)
    o.scale=(h,h,h);o.rotation_euler.z=seed*1.9;return o
