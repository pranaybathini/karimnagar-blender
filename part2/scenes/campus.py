"""Shared pieces for civic buildings: flag, hedges, lawns, wrought iron, panels cut from an outline."""
from common import *
def front(outline,depth,mat,loc,parent=None,bevel=0):
    """Outline drawn in x and height, given thickness towards the back (+Y)."""
    o=extrude(outline,depth,mat,loc,parent);o.rotation_euler.x=math.pi/2
    o.data.transform(__import__('mathutils').Matrix.Translation((0,0,-depth)))
    if bevel:m=o.modifiers.new('edge','BEVEL');m.width=bevel;m.segments=2;m.limit_method='ANGLE'
    return o
def flag(loc,h,start,w=2.4):
    """Tiranga hoisted up its pole."""
    steel=plain('Flagpole',(.7,.7,.68),.3,.8);x,y,z=loc;p=rod((x,y,z),(x,y,z+h),.045,steel);travel(p,start,18,(0,0,-h-.3),.004);show(p,start)
    ms=[plain('Saffron',(.9,.22,.01),.7),plain('Flag white',(.85,.85,.83),.7),plain('Flag green',(.01,.2,.03),.7)];bm=bmesh.new();H=w*2/3;N=36;ripple=lambda x:.10*math.sin(x/w*N*.42)*(x/w)**.6
    v=[[bm.verts.new((w*i/N,.10*math.sin(i*.42)*(i/N)**.6,-H*j/12-.10*(i/N)**2)) for i in range(N+1)] for j in range(13)]
    for j in range(12):
        for i in range(N):bm.faces.new((v[j][i],v[j+1][i],v[j+1][i+1],v[j][i+1])).material_index=j//4
    o=mesh('Flag',bm,None,(x+.05,y,z+h-.1),smooth=True);[o.data.materials.append(m) for m in ms];blue=plain('Chakra',(.01,.02,.25),.6)
    for s in (-1,1):
        bm=bmesh.new();r=H/6*.86
        for k in range(48):
            a,b=k*math.tau/48,(k+1)*math.tau/48;bm.faces.new([bm.verts.new((w/2+q*math.cos(t),ripple(w/2+q*math.cos(t))+s*.012,-H/2-.03+q*math.sin(t))) for q,t in ((r,a),(r,b),(r*.86,b),(r*.86,a))])
        for k in range(24):
            a=k*math.tau/24;bm.faces.new([bm.verts.new((w/2+q*math.cos(a+d),ripple(w/2+q*math.cos(a+d))+s*.012,-H/2-.03+q*math.sin(a+d))) for q,d in ((r*.12,0),(r*.9,-.02),(r*.9,.02))])
        mesh('Chakra',bm,blue,(0,0,0),o)
    wv=o.modifiers.new('Wave','WAVE');wv.use_x=True;wv.use_y=False;wv.use_normal=False;wv.height=0;travel(o,start+14,26,(0,0,-h+H+1.2),0);show(o,start+14)
    key(o,'rotation_euler',[(f,Vector((0,0,.10*math.sin(f*.11)-.35))) for f in range(start+14,146,6)]);return o
_h={}
def hedge(a,b,h,start,w=.55,flowers=0):
    """Clipped hedge built from metre lengths of leaves, each pushing up out of the bed in turn."""
    a,b=Vector(a),Vector(b);d=b-a;n=max(1,round(d.length));k=(h,w,flowers)
    if k not in _h:
        r=random.Random(3);bm=bmesh.new();ms=[plain('Hedge a',(.07,.17,.025),.5),plain('Hedge b',(.12,.25,.035),.5),plain('Hedge c',(.2,.32,.055),.55),plain('Hedge core',(.022,.045,.010),.9),plain('Bloom red',(.55,.02,.05),.6),plain('Bloom gold',(.85,.45,.02),.6),plain('Bloom pink',(.75,.12,.25),.6)]
        for q in bmesh.ops.create_cube(bm,size=1,matrix=__import__('mathutils').Matrix.Translation((0,0,h*.44))@__import__('mathutils').Matrix.Diagonal((1.0,w*.8,h*.88,1)))['verts']:
            for f in q.link_faces:f.material_index=3
        for i in range(int(2600*(h+w))):
            f=r.random()*(2*h+w)
            c=Vector((r.uniform(-.52,.52),(-w/2 if f<h else w/2),r.uniform(0,h))) if f<2*h else Vector((r.uniform(-.52,.52),r.uniform(-w/2,w/2),h))
            c+=Vector((r.gauss(0,.02),r.gauss(0,.035),r.gauss(0,.03)));x=Vector((r.gauss(0,1),r.gauss(0,1),r.gauss(0,1))).normalized();y=x.orthogonal().normalized();l=r.uniform(.02,.042);mi=r.choice((0,0,1,1,2))
            if flowers and f>=2*h-.05 and r.random()<flowers:mi=r.choice((4,4,5,6));l*=1.1
            bm.faces.new([bm.verts.new(c+q) for q in (-x*l,-y*l*.45,x*l,y*l*.45)]).material_index=mi
        me=bpy.data.meshes.new('Hedge');bm.to_mesh(me);bm.free();[me.materials.append(m) for m in ms];_h[k]=me
    for i in range(n):
        o=bpy.data.objects.new('Hedge',_h[k]);o.location=a+d*((i+.5)/n);o.rotation_euler.z=math.atan2(d.y,d.x)+(math.pi if i%2 else 0);o.scale.x=d.length/n;link(o);t=start+i*20/n;travel(o,t,12,(0,0,-h-.2));show(o,t)
def iron_gate(w,h0,h1,mat,parent,sign=1,start=30):
    """Scrolled gate leaf from the hinge outwards; the head rises from h0 to h1."""
    n=int(w/.14);top=lambda u:h0+(h1-h0)*(u/w)
    for i in range(n+1):
        u=.03+(w-.06)*i/n;o=rod((sign*u,0,.1),(sign*u,0,top(u)+.16),.013 if i%n else .035,mat,parent,8);show(o,start+i*.5)
        c=bmesh.new();bmesh.ops.create_cone(c,cap_ends=True,segments=6,radius1=.035,radius2=0,depth=.14);show(mesh('Spear',c,mat,(sign*u,0,top(u)+.23),parent),start+i*.5+4)
    for q in (0,.36,.5,.86,1):
        z0,z1=.12+(top(0)-.12)*q,.12+(top(w)-.12)*q;o=rod((0,0,z0),(sign*w,0,z1),.022,mat,parent,8);show(o,start+6)
    for band,r in ((.43,.13),(.93,.12)):
        for i in range(int(w/.34)):
            u=.2+i*.34
            if u>w-.1:break
            z=.12+(top(u)-.12)*band;pts=[(sign*(u+r*(1-k/26)*math.cos(k*.55)),z+r*(1-k/26)*math.sin(k*.55)*(1 if i%2 else -1)) for k in range(24)]
            for p,q in zip(pts,pts[1:]):show(rod((p[0],0,p[1]),(q[0],0,q[1]),.011,mat,parent,6),start+12+i)
def picture(png,w,h,loc,rot,emit=0,parent=None):
    m,t,p=shader('Picture');i=t.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(os.path.abspath(png));t.links.new(i.outputs[0],p.inputs['Base Color']);p.inputs['Roughness'].default_value=.45
    me=bpy.data.meshes.new('Picture');me.from_pydata([(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)],[],[(0,1,2,3)]);uv=me.uv_layers.new()
    for l,c in zip(uv.data,((0,0),(1,0),(1,1),(0,1))):l.uv=c
    me.materials.append(m);o=bpy.data.objects.new('Picture',me);o.location=loc;o.rotation_euler=rot;return link(o,parent)
