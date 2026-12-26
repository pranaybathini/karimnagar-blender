"""Parts for South Indian temples: tiered towers, parapet shrines, pillars, garlands, strings of light."""
from common import *
from mathutils import Matrix
_mesh={}
class Part:
    """Simple solids gathered into one mesh. Material slots: 0 wall, 1 trim, 2 roof, 3 accent, 4 finial."""
    def __init__(s):s.bm=bmesh.new()
    def box(s,size,loc,m=0):
        r=bmesh.ops.create_cube(s.bm,size=1,matrix=Matrix.Translation(loc)@Matrix.Diagonal((*size,1)))
        for f in {f for v in r['verts'] for f in v.link_faces}:f.material_index=m
    def lathe(s,prof,loc,m=0,seg=16,rib=0):
        rings=[]
        for q,z in prof:
            rings.append([s.bm.verts.new((loc[0]+q*(1+rib*(i%2))*math.cos(math.tau*(i+.5)/seg),loc[1]+q*(1+rib*(i%2))*math.sin(math.tau*(i+.5)/seg),loc[2]+z)) for i in range(seg)])
        for a,b in zip(rings,rings[1:]):
            for i in range(seg):
                f=s.bm.faces.new((a[i],a[(i+1)%seg],b[(i+1)%seg],b[i]));f.material_index=m;f.smooth=rib==0 and seg>8
        f=s.bm.faces.new(rings[-1]);f.material_index=m
    def barrel(s,length,w,h,loc,axis=0,m=2,end=3):
        """Horseshoe vault along X (axis 0) or Y (axis 1)."""
        pr=[(w/2*1.08*math.cos(a)*(1 if a>.35 and a<2.79 else .93),h*(.16+.84*math.sin(a))) for a in [math.pi*i/12 for i in range(13)]];pr=[(w*.43,0)]+pr+[(-w*.43,0)]
        P=lambda u,p:(loc[0]+(u if axis==0 else p[0]),loc[1]+(p[0] if axis==0 else u),loc[2]+p[1])
        a=[s.bm.verts.new(P(-length/2,p)) for p in pr];b=[s.bm.verts.new(P(length/2,p)) for p in pr]
        for i in range(len(pr)-1):f=s.bm.faces.new((a[i],a[i+1],b[i+1],b[i]));f.material_index=m
        for q in (a,b):f=s.bm.faces.new(q);f.material_index=end
    def frustum(s,x,y,z0,z1,out,m=1):
        """Sloping eave: size x,y at the top, wider by out at the bottom."""
        v=[s.bm.verts.new((sx*(x/2+o),sy*(y/2+o),z)) for z,o in ((z0,out),(z1,0)) for sx,sy in ((-1,-1),(1,-1),(1,1),(-1,1))]
        for f in ((0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):s.bm.faces.new([v[i] for i in f]).material_index=m
    def pot(s,loc,h):s.lathe([(.05*h,0),(.2*h,.08*h),(.28*h,.25*h),(.2*h,.42*h),(.07*h,.5*h),(.13*h,.58*h),(.05*h,.7*h),(.01*h,h)],loc,4,10)
    def kuta(s,w,h,loc):
        x,y,z=loc;s.box((w,w,h*.1),(x,y,z+h*.05),1);s.box((w*.78,w*.78,h*.34),(x,y,z+h*.27));s.box((w*.36,w*.84,h*.22),(x,y,z+h*.25),3);s.box((w*.84,w*.36,h*.22),(x,y,z+h*.25),3)
        s.box((w*1.02,w*1.02,h*.07),(x,y,z+h*.47),1);s.lathe([(w*.33,0),(w*.33,h*.06),(w*.47,h*.12),(w*.46,h*.2),(w*.32,h*.3),(w*.1,h*.36)],(x,y,z+h*.5),2,12);s.pot((x,y,z+h*.84),h*.2)
    def sala(s,l,w,h,loc,axis=0):
        x,y,z=loc;d=lambda a,b,c:(a,b,c) if axis==0 else (b,a,c)
        s.box(d(l,w,h*.1),(x,y,z+h*.05),1);s.box(d(l*.88,w*.78,h*.34),(x,y,z+h*.27));n=max(1,int(l/w))
        for i in range(n):
            u=l*.8*((i+.5)/n-.5);s.box(d(l*.4/n,w*.84,h*.24),(x+(u if axis==0 else 0),y+(u if axis else 0),z+h*.25),3)
        s.box(d(l*1.02,w*1.02,h*.07),(x,y,z+h*.47),1);s.barrel(l*.92,w*.9,h*.36,(x,y,z+h*.5),axis)
        for i in range(3):
            u=l*.3*(i-1);s.pot((x+(u if axis==0 else 0),y+(u if axis else 0),z+h*.85),h*.16)
    def done(s,mats,loc=(0,0,0),parent=None,name='part'):
        o=mesh(name,s.bm,None,loc,parent)
        for m in mats:o.data.materials.append(m)
        return o
def stamp(keyname,make,mats,loc,rot=0,parent=None):
    """Copies share one mesh, so long rows cost almost nothing."""
    k=(keyname,tuple(m.name for m in mats))
    if k not in _mesh:
        p=Part();make(p);o=p.done(mats,loc,parent);_mesh[k]=o.data
    else:o=bpy.data.objects.new('stamp',_mesh[k]);o.location=loc;link(o,parent)
    o.rotation_euler.z=rot;return o
def tower(loc,wx,wy,height,tiers,mats,start,crown='dome',gap=6,top=.46,opening=None):
    """Tiers telescope out of one another, then the crown and finials."""
    x,y,z=loc;tot=sum(.86**i for i in range(tiers));body=height*(.74 if crown=='dome' else .8);last=start
    for i in range(tiers):
        k=1-(1-top)*i/max(1,tiers);h=body*.86**i/tot;ax,ay=wx*k,wy*k;p=Part()
        p.box((ax*.84,ay*.84,h*1.02),(0,0,h*.51));p.box((ax*.98,ay*.98,h*.09),(0,0,h*.045),1)
        for s in (-1,1):
            nx=max(3,round(ax/.55));ny=max(3,round(ay/.55))
            for j in range(nx):p.box((ax*.05,.1*ax*.3+.05,h*.52),(ax*.84*((j+.5)/nx-.5),s*ay*.42,h*.35),1)
            for j in range(ny):p.box((.1*ay*.3+.05,ay*.05,h*.52),(s*ax*.42,ay*.84*((j+.5)/ny-.5),h*.35),1)
            if opening:p.box((ax*.16,.12,h*.42),(0,s*(ay*.42+.03),h*.33),5);p.box((.12,ay*.16,h*.42),(s*(ax*.42+.03),0,h*.33),5)
        p.box((ax*.94,ay*.94,h*.05),(0,0,h*.63),1);p.box((ax*1.03,ay*1.03,h*.07),(0,0,h*.69),1)
        q=min(ax,ay)*.2;sh=h*.62
        for sx in (-1,1):
            for sy in (-1,1):p.kuta(q,sh,(sx*(ax/2-q/2),sy*(ay/2-q/2),h*.72))
        for s in (-1,1):
            p.sala(ax*.4,q*.9,sh*1.06,(0,s*(ay/2-q/2),h*.72),0);p.sala(ay*.4,q*.9,sh*1.06,(s*(ax/2-q/2),0,h*.72),1)
        o=p.done(mats,(x,y,z),name='tier');t=start+i*gap;travel(o,t,20,(0,0,-h*1.6-(.6 if i==0 else 0)),.01);show(o,t);z+=h;last=t
    t=last+gap;w=min(wx,wy)*top;H=height-body;p=Part()
    if crown=='dome':
        p.lathe([(w*.42,0),(w*.42,H*.22),(w*.62,H*.27),(w*.66,H*.36),(w*.6,H*.48),(w*.42,H*.6),(w*.16,H*.68)],(0,0,0),2,24,.04);p.lathe([(w*.52,H*.23),(w*.68,H*.27),(w*.52,H*.3)],(0,0,0),1,24);p.pot((0,0,H*.67),H*.36)
    else:
        L=(wx if wx>wy else wy)*top*1.02;a=0 if wx>wy else 1;p.box((wx*top*.8,wy*top*.8,H*.3),(0,0,H*.15));p.barrel(L,min(wx,wy)*top*1.05,H*.62,(0,0,H*.2),a)
        for i in range(5):
            u=L*.82*(i/4-.5);p.pot((u if a==0 else 0,u if a else 0,H*.8),H*.3)
    o=p.done(mats,(x,y,z),name='crown');travel(o,t,20,(0,0,-H*1.3),.01);show(o,t);return t+20
def parapet(a,b,h,schemes,start,step=.4,unit=1.7,parent=None):
    """Alternating barrel and dome shrines from a to b, each lifting out of the roof edge in turn."""
    a,b=Vector(a),Vector(b);d=b-a;n=max(1,round(d.length/unit));rot=math.atan2(d.y,d.x);w=d.length/n
    for i in range(n):
        m=schemes[i%len(schemes)];pos=a+d*((i+.5)/n)
        if i%2:o=stamp(('k',round(w,2),h),lambda p:p.kuta(min(w*.62,h*.62),h*.86,(0,0,0)),m,pos,rot,parent)
        else:o=stamp(('s',round(w,2),h),lambda p:p.sala(w*1.18,h*.55,h,(0,0,0)),m,pos,rot,parent)
        t=start+i*step;travel(o,t,12,(0,0,-h*1.15),.03);show(o,t)
    return start+n*step+12
def pillar(h,w,mats,loc):
    def make(p):
        p.box((w*1.5,w*1.5,h*.08),(0,0,h*.04),1);p.box((w*1.15,w*1.15,h*.16),(0,0,h*.16));p.lathe([(w*.5,0),(w*.5,h*.4)],(0,0,h*.24),0,8)
        for z in (.26,.44,.62):p.lathe([(w*.56,0),(w*.62,h*.015),(w*.56,h*.03)],(0,0,h*z),3,16)
        p.box((w*1.1,w*1.1,h*.12),(0,0,h*.72));p.lathe([(w*.5,0),(w*.8,h*.05),(w*.5,h*.09)],(0,0,h*.78),3,16);p.box((w*1.5,w*1.5,h*.05),(0,0,h*.89),1);p.box((w*2.2,w*1.1,h*.09),(0,0,h*.955),1)
    return stamp(('pillar',h,w),make,mats,loc)
def beads(points,r,mat,sub=0,parent=None,name='beads'):
    bm=bmesh.new()
    for q in points:
        if sub:bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=r,matrix=Matrix.Translation(q))
        else:
            c=[bm.verts.new((q[0]+d[0]*r,q[1]+d[1]*r,q[2]+d[2]*r)) for d in ((1,0,0),(0,1,0),(-1,0,0),(0,-1,0),(0,0,1),(0,0,-1))]
            for i in range(4):bm.faces.new((c[i],c[(i+1)%4],c[4]));bm.faces.new((c[(i+1)%4],c[i],c[5]))
    return mesh(name,bm,mat,(0,0,0),parent)
def line(a,b,step,sag=0):
    a,b=Vector(a),Vector(b);n=max(1,int((b-a).length/step));return [a.lerp(b,i/n)-Vector((0,0,sag*4*(i/n)*(1-i/n))) for i in range(n+1)]
def swags(a,b,width,drop,step):
    a,b=Vector(a),Vector(b);n=max(1,round((b-a).length/width));out=[]
    for i in range(n):out+=line(a.lerp(b,i/n),a.lerp(b,(i+1)/n),step,drop)
    return out
def outline(loc,w,h,step,top=.42,bands=4):
    """Gold bulb lines that follow a tapering tower."""
    x,y,z=loc;out=[];W=lambda k:w*(1-(1-top)*k)/2+.12
    R=lambda s,u,q:((u,-q),(q,u),(u,q),(-q,u))[s]
    for s in range(4):
        for u in (-1,-.34,.34,1):
            n=int(h/step)
            for i in range(n+1):
                k=i/n;q=W(k);a,b=R(s,u*q,q);out.append((x+a,y+b,z+h*k))
        for j in range(bands+1):
            k=j/bands;q=W(k);n=int(2*q/step)
            for i in range(n+1):a,b=R(s,-q+2*q*i/n,q);out.append((x+a,y+b,z+h*k))
    return out
def board(png,w,h,loc,rot,emit=.4,parent=None):
    m,t,p=shader('Sign');i=t.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(os.path.abspath(png));t.links.new(i.outputs[0],p.inputs['Base Color']);t.links.new(i.outputs[0],p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=emit
    me=bpy.data.meshes.new('Sign');me.from_pydata([(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)],[],[(0,1,2,3)]);uv=me.uv_layers.new()
    for l,c in zip(uv.data,((0,0),(1,0),(1,1),(0,1))):l.uv=c
    me.materials.append(m);o=bpy.data.objects.new('Sign',me);o.location=loc;o.rotation_euler=rot;link(o,parent);box((w+.16,.1,h+.16),plain('Sign frame',(.05,.05,.06),.5),(0,.07,0),o,.01);return o
_palm={}
def palmyra(loc,h,seed=0):
    """Fan palm of the Telangana fields: ringed trunk and a round head of fan leaves."""
    k=seed%3
    if k not in _palm:
        r=random.Random(k);bark=plain(f'Palm bark {k}',(.09,.075,.06),.9);leaf=plain(f'Palm leaf {k}',(.07,.13,.03),.5);dry=plain(f'Dry leaf {k}',(.22,.15,.07),.8)
        p=Part();p.lathe([(.034 if j%2 else .031,j/60*.86) for j in range(61)] ,(0,0,0),0,12)
        for i in range(46):
            az=r.uniform(0,math.tau);el=r.uniform(-.9,1.35);d=Vector((math.cos(az)*math.cos(el),math.sin(az)*math.cos(el),math.sin(el)));side=d.cross(Vector((0,0,1))).normalized();up=side.cross(d);c=Vector((0,0,.86));q=c+d*.09
            m=2 if el<-.45 else 1
            for s in range(-9,10):
                a=s*.15;v=(d*math.cos(a)+side*math.sin(a));n=side*math.cos(a)-d*math.sin(a);l=.115*(1-.25*abs(a));e=q+v*l+up*(-.03*abs(a));mid=q+v*l*.55+up*.006
                f=p.bm.faces.new([p.bm.verts.new(x) for x in (q,mid+n*.0065,e,mid-n*.0065)]);f.material_index=m
            f=p.bm.faces.new([p.bm.verts.new(x) for x in (c+side*.003,c-side*.003,q-side*.003,q+side*.003)]);f.material_index=m
        o=p.done((bark,leaf,dry),loc,name='palmyra');_palm[k]=o.data
    else:o=bpy.data.objects.new('palmyra',_palm[k]);o.location=loc;link(o)
    o.scale=(h,h,h);o.rotation_euler.z=seed*1.3;return o
