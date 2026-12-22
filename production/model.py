import bpy as b,bmesh
from mathutils import Vector
from math import sin,cos,tau
library={}
def obj(name,pos,data=None,parent=None):
 o=b.data.objects.new(name,data);b.context.collection.objects.link(o);o.parent=parent;o.location=pos
 return o
def part(mat,pos,size,parent=None,sides=0,edge=0):
 key=(mat,size,sides,edge)
 if key not in library:
  bm=bmesh.new()
  if sides:bmesh.ops.create_cone(bm,cap_ends=True,segments=sides,radius1=size[0],radius2=size[1],depth=size[2])
  else:
   bmesh.ops.create_cube(bm,size=1)
   bmesh.ops.scale(bm,vec=size,verts=list(bm.verts))
  if edge:bmesh.ops.bevel(bm,geom=list(bm.edges),offset=edge,segments=3,affect='EDGES')
  m=b.data.meshes.new(mat.name);bm.to_mesh(m);bm.free();m.materials.append(mat);library[key]=m
 return obj(mat.name,pos,library[key],parent)
def rod(mat,a,c,r,parent=None):
 v=Vector(c)-Vector(a)
 o=part(mat,(Vector(c)+Vector(a))/2,(r,r,v.length),parent,12)
 o.rotation_euler=v.to_track_quat('Z','Y').to_euler()
 return o
def ring(mat,x,z,r,w,h,parent=None,teeth=0):
 N=teeth*4 or 128
 vs=[];fs=[]
 for i in range(N):
  a=tau*i/N
  R=r+(w*.55 if teeth and i%4<2 else 0)
  for d,k in [(r-w,-h),(R,-h),(R,h),(r-w,h)]:vs.append((d*cos(a),d*sin(a),k/2))
  for j in range(4):
   q=(j+1)%4;l=i*4;n=(i+1)%N*4
   fs.append((l+j,n+j,n+q,l+q))
 m=b.data.meshes.new('Turned rim');m.from_pydata(vs,[],fs);m.materials.append(mat)
 o=obj('Escapement',(x,0,z),m,parent)
 mod=o.modifiers.new('Machined lip','BEVEL');mod.width=min(.075,h*.25);mod.segments=2
 return o
def animate(o,field,index,start,end,a,c):
 for f,v in [(start,a),(end,c)]:
  getattr(o,field)[index]=v;o.keyframe_insert(data_path=field,index=index,frame=f)
