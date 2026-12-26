"""Mini zoo and boating pond pieces for the deer park: animals (CC BY, see README credits), wire cages, pedal boats."""
from common import *
from mathutils import Matrix
_z={}
def animal(name,height,turn=0,drop=()):
    """Collection with a downloaded animal, feet on the ground at the origin, looking along +X."""
    if name in _z:return _z[name]
    old=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=f'{ASSETS}/models/deer/{name}.glb');new=[o for o in bpy.data.objects if o not in old];bpy.context.scene.frame_set(1);bpy.context.view_layer.update();ms=[]
    for o in list(new):
        if o.type=='MESH' and (o.name.startswith('Ico') or o.name.split('.')[0] in drop):new.remove(o);bpy.data.objects.remove(o)
        elif o.type=='MESH':ms.append(o)
    dg=bpy.context.evaluated_depsgraph_get();P=[]
    for o in ms:
        e=o.evaluated_get(dg);w=o.matrix_world;v=e.data.vertices;P+=[w@v[i].co for i in range(0,len(v),max(1,len(v)//400))]
        for f in o.data.polygons:f.use_smooth=True
    lo=Vector([min(p[i] for p in P) for i in range(3)]);hi=Vector([max(p[i] for p in P) for i in range(3)]);s=height/(hi.z-lo.z);c=bpy.data.collections.new(name);e=bpy.data.objects.new('fit',None);c.objects.link(e)
    e.matrix_world=Matrix.Rotation(turn,4,'Z')@Matrix.Scale(s,4)@Matrix.Translation(-Vector(((lo.x+hi.x)/2,(lo.y+hi.y)/2,lo.z)))
    for o in new:
        for q in list(o.users_collection):q.objects.unlink(o)
        c.objects.link(o)
        if o.parent is None:o.parent=e
    print('ANIMAL',name,'size',[round(q*s,2) for q in hi-lo]);_z[name]=c;return c
def put(col,loc,rot=0,size=1,parent=None):
    o=bpy.data.objects.new(col.name,None);o.instance_type='COLLECTION';o.instance_collection=col;o.location=loc;o.rotation_euler.z=rot;o.scale=(size,)*3;return link(o,parent)
def _hull(l,w,h,mat,loc,parent):
    """Fibreglass float with a raised, pointed bow at +X."""
    bm=bmesh.new();rows=[]
    for i in range(17):
        u=i/16;x=(u-.5)*l;k=1-max(0,(u-.62)/.38)**2.2*.93;up=max(0,(u-.55)/.45)**2*.24+max(0,(.12-u)/.12)*.05
        rows.append([bm.verts.new((x,w/2*k*math.copysign(abs(math.cos(a))**.6,math.cos(a)),up+h/2+h/2*math.copysign(abs(math.sin(a))**.6,math.sin(a)))) for a in [math.tau*j/20 for j in range(20)]])
    for a,b in zip(rows,rows[1:]):
        for j in range(20):bm.faces.new((a[j],a[(j+1)%20],b[(j+1)%20],b[j]))
    bm.faces.new(rows[0]);bm.faces.new(rows[-1]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);return mesh('Float',bm,mat,loc,parent,True)
_paint={}
def pedalo(colour,loc,rot):
    """Two-seat pedal boat with a striped canopy."""
    def gel(c):
        if c not in _paint:
            m,t,p=shader('Gelcoat');n=t.nodes.new;z=n('ShaderNodeTexNoise');z.inputs['Scale'].default_value=3;z.inputs['Detail'].default_value=8;r=n('ShaderNodeMapRange');r.inputs[1].default_value=.4;r.inputs[2].default_value=.7;r.inputs[3].default_value=1;r.inputs[4].default_value=.72;t.links.new(z.outputs[0],r.inputs[0]);x=n('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;x.inputs[6].default_value=(*c,1);t.links.new(r.outputs[0],x.inputs[7]);t.links.new(x.outputs[2],p.inputs['Base Color']);p.inputs['Roughness'].default_value=.28;p.inputs['Coat Weight'].default_value=.4;_paint[c]=m
        return _paint[c]
    A,W,K=gel(colour),gel((.72,.72,.68)),plain('Boat rubber',(.02,.02,.02),.6);steel=plain('Boat rail',(.6,.6,.58),.25,.9);e=empty(loc,name='pedalo');e.rotation_euler.z=rot
    for s in (-1,1):_hull(2.9,.52,.42,A,(0,s*.52,-.16),e)
    box((2.0,1.0,.09),W,(-.15,0,.26),e,.03);box((.5,.36,.34),A,(.85,0,.42),e,.1);box((.62,1.36,.10),W,(-.1,0,.36),e,.04)
    for s in (-1,1):
        o=box((.46,.46,.10),W,(-.32,s*.30,.50),e,.045);o=box((.09,.46,.52),W,(-.58,s*.30,.76),e,.04);o.rotation_euler.y=-.22
        rod((.62,s*.30-.1,.50),(.62,s*.30+.1,.50),.03,K,e,8)
        for x in (-.85,.72):rod((x,s*.62,.25),(x*.96,s*.60,1.72),.018,steel,e,8)
    bm=bmesh.new();N,M=14,10;v=[[bm.verts.new((-1.05+2.0*i/M,-.74+1.48*j/N,1.72+.16*math.cos((j/N-.5)*math.pi)-.02*math.cos(i*math.pi/5))) for j in range(N+1)] for i in range(M+1)]
    for i in range(M):
        for j in range(N):bm.faces.new((v[i][j],v[i+1][j],v[i+1][j+1],v[i][j+1])).material_index=(j//2)%2
    o=mesh('Canopy',bm,None,(0,0,0),e,True);o.data.materials.append(A);o.data.materials.append(W);m=o.modifiers.new('t','SOLIDIFY');m.thickness=.012;return e
_wire={}
def wire(axis):
    """Chain link drawn in a plane; axis is the sideways direction, 0 for X and 1 for Y."""
    if axis in _wire:return _wire[axis]
    m,t,p=shader(f'Cage wire {axis}');n=t.nodes.new;K=t.links.new;s=n('ShaderNodeSeparateXYZ');K(n('ShaderNodeNewGeometry').outputs['Position'],s.inputs[0]);mx=None
    for g in (1,-1):
        a=n('ShaderNodeMath');a.operation='MULTIPLY_ADD';a.inputs[1].default_value=g;K(s.outputs[2],a.inputs[0]);K(s.outputs[axis],a.inputs[2]);b=n('ShaderNodeMath');b.operation='PINGPONG';b.inputs[1].default_value=.05;K(a.outputs[0],b.inputs[0]);c=n('ShaderNodeMath');c.operation='LESS_THAN';c.inputs[1].default_value=.0045;K(b.outputs[0],c.inputs[0])
        if mx is None:mx=c.outputs[0]
        else:q=n('ShaderNodeMath');q.operation='MAXIMUM';K(mx,q.inputs[0]);K(c.outputs[0],q.inputs[1]);K(q.outputs[0],p.inputs['Alpha'])
    p.inputs['Base Color'].default_value=(.40,.42,.38,1);p.inputs['Metallic'].default_value=.7;p.inputs['Roughness'].default_value=.45;_wire[axis]=m;return m
def cage(x,y,w,d,h,start,paint,wall,roof):
    """Wire cage on a low painted wall: posts rise, mesh unrolls, the tin roof lands."""
    for sx in (-1,1):
        for sy in (-1,0,1):o=box((.07,.07,h),paint,(x+sx*w/2,y+sy*d/2,h/2),bevel=.008);travel(o,start+abs(sy)*3,12,(0,0,-h-.2),.01);show(o,start+abs(sy)*3)
    for sx in (-1,1):o=box((.16,d+.16,.5),wall,(x+sx*w/2,y,.25),bevel=.02);travel(o,start+4,10,(0,0,-.7));show(o,start+4)
    for sy in (-1,1):o=box((w+.16,.16,.5),wall,(x,y+sy*d/2,.25),bevel=.02);travel(o,start+6,10,(0,0,-.7));show(o,start+6)
    for z in (1.4,h):
        for sx in (-1,1):o=rod((x+sx*w/2,y-d/2,z),(x+sx*w/2,y+d/2,z),.025,paint,None,8);show(o,start+12)
        for sy in (-1,1):o=rod((x-w/2,y+sy*d/2,z),(x+w/2,y+sy*d/2,z),.025,paint,None,8);show(o,start+12)
    for k,(a,b,ax) in enumerate((((-w/2,-d/2),(-w/2,d/2),1),((w/2,-d/2),(w/2,d/2),1),((-w/2,-d/2),(w/2,-d/2),0),((-w/2,d/2),(w/2,d/2),0))):
        bm=bmesh.new();bm.faces.new([bm.verts.new((x+p[0],y+p[1],z)) for p,z in ((a,.5),(b,.5),(b,h),(a,h))]);o=mesh('Cage mesh',bm,wire(ax));travel(o,start+12+k,10,(0,0,-h),.0);show(o,start+12+k)
    for s in (-1,1):o=box((w*.62,d+.7,.035),roof,(x+s*w*.27,y,h+.24),bevel=0);o.rotation_euler.y=s*.30;travel(o,start+18,12,(0,0,4),.01);show(o,start+18)
