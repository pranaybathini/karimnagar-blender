"""Weathered rock, laid stone and flowing water for the natural places."""
from common import *
from mathutils import Matrix
_r={}
def weathered(name,asset,size,light,stain,bump=.08,wet=False,local=False,streak=.55):
    """Photographed rock with rain streaks running down it."""
    m=scanned(name,asset,size,bump=bump,local=local,tint=light);t=m.node_tree;n=t.nodes.new;L=t.links.new;p=t.nodes['Principled BSDF'];c=p.inputs['Base Color'].links[0].from_socket
    mp=n('ShaderNodeMapping');mp.inputs['Scale'].default_value=(.55,.55,.05);L(n('ShaderNodeNewGeometry').outputs['Position'],mp.inputs[0]);z=n('ShaderNodeTexNoise');z.inputs['Scale'].default_value=1.4;z.inputs['Detail'].default_value=7;L(mp.outputs[0],z.inputs[0])
    r=n('ShaderNodeMapRange');r.inputs[1].default_value=.44;r.inputs[2].default_value=.62;r.inputs[4].default_value=streak;L(z.outputs[0],r.inputs[0])
    x=n('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';L(r.outputs[0],x.inputs[0]);L(c,x.inputs[6]);x.inputs[7].default_value=(*stain,1);L(x.outputs[2],p.inputs['Base Color'])
    if wet:p.inputs['Coat Weight'].default_value=.7;p.inputs['Coat Roughness'].default_value=.12
    return m
def boulder(mat,loc,size,seed=0,rot=0,sub=5,parent=None,square=3.0,lump=1):
    k=('b',seed%14,sub,mat.name,square,lump)
    if k not in _r:
        bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1);s=Vector((seed%14*9.1,seed%14*3.7,0))
        for v in bm.verts:
            d=v.co.normalized();q=(abs(d.x)**square+abs(d.y)**square+abs(d.z)**square)**(-1/square)
            v.co=d*q*(1+lump*.24*noise.noise(d*1.1+s)+lump*.09*noise.fractal(d*3+s,1,2,4)+.02*noise.noise(d*14+s))
        o=mesh('boulder',bm,mat,loc,parent,True);_r[k]=o.data
    else:o=bpy.data.objects.new('boulder',_r[k]);o.location=loc;link(o,parent)
    o.scale=size if hasattr(size,'__len__') else (size,)*3;o.rotation_euler.z=rot;return o
def block(mat,loc,size,seed=0,rot=0,cuts=5,rough=.05,parent=None,edge=1):
    """Rough squared stone. Its shape is stored at unit size, so thousands of them stay light."""
    k=('k',seed%12,cuts,mat.name,rough,edge)
    if k not in _r:
        bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=cuts,use_grid_fill=True);s=Vector((seed%12*5.3,2,7))
        for v in bm.verts:
            c=v.co.copy();e=sorted(abs(a)*2 for a in c);v.co*=1-edge*(.09*max(0,e[1]-.72)/.28+.05*max(0,e[0]-.72)/.28)
            v.co+=noise.noise_vector(c*2.2+s)*rough*1.6+noise.noise_vector(c*7+s)*rough*.55
        o=mesh('block',bm,mat,loc,parent,True);_r[k]=o.data
    else:o=bpy.data.objects.new('block',_r[k]);o.location=loc;link(o,parent)
    o.scale=size;o.rotation_euler.z=rot;return o
def stream(path,width,arrive,run,seed=0,density=.5,layers=2):
    """Falling water laid along a path of points, top to bottom. Foam runs down it; arrive and run set when the front passes."""
    pts=[Vector(p) for p in path];L_=[0]
    for a,b in zip(pts,pts[1:]):L_.append(L_[-1]+(b-a).length)
    def at(l):   # point on the path at distance l
        l=max(0,min(L_[-1]-1e-4,l));i=max(0,next(k for k,q in enumerate(L_) if q>l)-1);return pts[i].lerp(pts[i+1],(l-L_[i])/max(1e-6,L_[i+1]-L_[i]))
    for y in range(layers):
        bm=bmesh.new();uv=bm.loops.layers.uv.new('UVMap');ed=bm.loops.layers.uv.new('Edge');rows=[];W=width if callable(width) else (lambda k:width);n=28
        for p,l in zip(pts,L_):
            w=W(l/L_[-1])*(1+.35*noise.noise(Vector((l*.45,seed*3.1,1))));p=p+Vector((.55*noise.noise(Vector((l*.3,seed*5.7,4))),0,0));row=[];c0=p-at(l)
            for i in range(n+1):
                u=i/n-.5;p=c0+at(l+1.5*noise.noise(Vector((u*w*.55+seed*3.3,l*.04,9)))+.5*noise.noise(Vector((u*w*1.7,seed,2))));j=noise.noise(Vector((u*w*.9+seed*7,l*.35,y*3)));row.append((bm.verts.new(p+Vector((u*w+.25*noise.noise(Vector((l*.7,seed+y,u*3))),-.12*y-.22*j-.1,.10*noise.noise(Vector((u*w*2,l,seed)))))),(u*w,l),(i/n,l)))
            rows.append(row)
        for a,b in zip(rows,rows[1:]):
            for i in range(n):
                f=bm.faces.new((a[i][0],b[i][0],b[i+1][0],a[i+1][0]));f.smooth=True
                for lp,q in zip(f.loops,(a[i][1],b[i][1],b[i+1][1],a[i+1][1])):lp[uv].uv=q
                for lp,q in zip(f.loops,(a[i][2],b[i][2],b[i+1][2],a[i+1][2])):lp[ed].uv=q
        m,t,p=shader('Falls');N=t.nodes.new;K=t.links.new;p.inputs['Base Color'].default_value=(.86,.91,.94,1);p.inputs['Roughness'].default_value=.35;p.inputs['Subsurface Weight'].default_value=0
        g_=N('ShaderNodeUVMap');g_.uv_map='UVMap';tc=g_.outputs[0];mp=N('ShaderNodeMapping');mp.inputs['Scale'].default_value=(4.2,.55,1);K(tc,mp.inputs[0]);lo=mp.inputs['Location']
        for f in (1,144):lo.default_value=(seed*3+y,-f*.115*(1+.2*y),0);lo.keyframe_insert('default_value',frame=f)
        for c in curves(t):
            for q in c.keyframe_points:q.interpolation='LINEAR'
        z=N('ShaderNodeTexNoise');z.inputs['Scale'].default_value=1.5;z.inputs['Detail'].default_value=8;z.inputs['Roughness'].default_value=.68;K(mp.outputs[0],z.inputs[0])
        r=N('ShaderNodeMapRange');r.inputs[1].default_value=.60-density*.28;r.inputs[2].default_value=.72-density*.22;
        eg=N('ShaderNodeUVMap');eg.uv_map='Edge';es=N('ShaderNodeSeparateXYZ');K(eg.outputs[0],es.inputs[0]);pp=N('ShaderNodeMath');pp.operation='PINGPONG';pp.inputs[1].default_value=.5;K(es.outputs[0],pp.inputs[0])
        er=N('ShaderNodeMapRange');er.inputs[2].default_value=.24;er.inputs[3].default_value=-.30;er.inputs[4].default_value=0;K(pp.outputs[0],er.inputs[0]);ad=N('ShaderNodeMath');K(z.outputs[0],ad.inputs[0]);K(er.outputs[0],ad.inputs[1]);K(ad.outputs[0],r.inputs[0])
        sp=N('ShaderNodeSeparateXYZ');K(tc,sp.inputs[0]);fr=N('ShaderNodeMath');fr.operation='LESS_THAN';K(sp.outputs[1],fr.inputs[0]);v=fr.inputs[1]
        for f,q in ((1,-1),(arrive,-1),(arrive+run,L_[-1]+1)):v.default_value=q;v.keyframe_insert('default_value',frame=f)
        mu=N('ShaderNodeMath');mu.operation='MULTIPLY';K(r.outputs[0],mu.inputs[0]);K(fr.outputs[0],mu.inputs[1]);K(mu.outputs[0],p.inputs['Alpha']);b=N('ShaderNodeBump');b.inputs['Distance'].default_value=.08;K(z.outputs[0],b.inputs['Height']);K(b.outputs[0],p.inputs['Normal'])
        mesh('Falls',bm,m)
