import sys,os
sys.path.insert(0,os.path.abspath('production'))
from model import *
from surface import material
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene;s.frame_end=144;s.render.fps=24
gold=material('Honey brass',(.24,.083,.018),(.94,.57,.16),.83,.26,1,.024)
iron=material('Patina',(.014,.02,.022),(.075,.12,.105),.65,.4,1,.03)
stone=material('Granite',(.15,.17,.16),(.56,.5,.36),.22,.38,2,.045)
wire=material('Drawn silver',(.52,.47,.33),(.98,.94,.82),.47,.28,1,.01)
wood=material('Walnut',(.04,.009,.004),(.42,.16,.05),.13,.37,.35,.065,(.14,2,3))
paint=material('Pylon paint',(.20,.25,.21),(.31,.37,.31),.05,.55,1,.02)
lift_paint=material('Rising paint',(.20,.25,.21),(.31,.37,.31),.05,.55,1,.02,clip=True)
lift_gold=material('Rising brass',(.24,.083,.018),(.94,.57,.16),.83,.26,1,.024,clip=True)
blue=material('Rail blue',(.23,.42,.5),(.42,.64,.72),.15,.42,1,.01)
earth=material('Bank',(.025,.018,.012),(.11,.075,.045),0,.8,.05,.2)
water=material('Manair',(.006,.039,.047),(.023,.16,.17),.46,.24,.39,.14,(.4,1.4,1))
part(water,(0,0,-16.5),(20000,20000,1))
part(paint,(0,0,-2.1),(500,12,3.4),edge=.6)
part(wood,(0,0,-.45),(500,21.5,.86),edge=.11)
part(iron,(0,0,.01),(500,17,.1))
part(gold,(0,0,.22),(500,1.5,.44),edge=.09)
for side in [-1,1]:
 for y,z,w,h,m in [(10.7,-.42,.18,.42,gold),(8.5,.38,.5,.76,stone),(10.5,.18,.5,.36,gold),(10.5,1.39,.14,.15,blue),(10.5,.9,.1,.1,blue),(.92,.07,.1,.03,wire),(8,.07,.1,.03,wire)]:
  part(m,(0,y*side,z),(500,w,h))
 for x in range(-250,251,2):part(stone,(x,side*10.5,.83),(.22,.22,1.12))
 for x in range(-248,249,8):part(wire,(x,side*4.5,.07),(3,.16,.03))
 for x in range(-248,249,4):rod(gold,(x,side*5,-2.5),(x,side*10,-.7),.14)
 for x in range(-240,241,24):
  if abs(abs(x)-110)<15:continue
  y=side*8.5
  y=side*10.1;curve=[(x,y,.6),(x,y,4.5),(x,y-side*.3,6.6),(x,y-side*1,8.1),(x,y-side*2.1,9.1)]
  for u,v in zip(curve,curve[1:]):rod(blue,u,v,.11)
  part(wire,curve[-1],(.45,.9,.18),edge=.08)
 x=220*side
 part(stone,(x,0,-9),(5,12,14),edge=.5)
 # Abstract carved banks for the optical study only
 for i in range(10):
  z=-17+i*1.45
  vs=[];faces=[]
  for k in range(241):
   y=k*5-500
   X=250+4*i+(.5-.5*cos(.024*y))*45+sin(.066*y)*8+sin(.15*y)*2
   for a,h in [(X,z-2),(X,z),(950,z),(950,z-2)]:vs.append((side*a,y,h))
   if k:
    for j in range(3):
     q=k*4+j
     face=(q-4,q,q+1,q-3)
     faces.append(face if side<0 else face[::-1])
  mesh=b.data.meshes.new('Contour');mesh.from_pydata(vs,[],faces);mesh.materials.append(earth)
  bank=obj('Contour',(0,0,0),mesh);mod=bank.modifiers.new('Router','BEVEL');mod.width=.32;mod.segments=3
 x=110*side;t=0 if x<0 else 14
 drive=ring(gold,x,-15.3,21,2,1.3,None,64)
 animate(drive,'rotation_euler',2,t+1,t+100,0,side*1.4)
 ring(iron,x,-15.6,18.8,3,1.4)
 ring(wire,x,-14.85,18,.23,.2)
 ring(gold,x,-15.1,14,.55,.6)
 for i in range(48):
  a=tau*i/48
  part(gold,(17*cos(a),17*sin(a),.53),(.85 if i%4 else 1.65,.155,.18),drive).rotation_euler.z=a
 for i in range(24):
  a=tau*i/24
  for j in [-1,1]:
   points=[((15+1.3*cos(k*tau/16))*cos(a+j*.05*sin(k*tau/16)),(15+1.3*cos(k*tau/16))*sin(a+j*.05*sin(k*tau/16)),.6) for k in range(17)]
   if j==1:
    for u,v in zip(points,points[1:]):rod(wire,u,v,.086,drive)
 part(iron,(x,0,-14),(16,11,3),None,8,.25)
 part(gold,(x,0,-12.5),(15,11,.55),None,8,.15)
 for j in [-1,1]:part(stone,(x+j*3.6,0,-8),(3,7,9),edge=.45)
 part(stone,(x,0,-2.6),(13,13,2.6),edge=.8)
 # Three nested sections: splayed legs, then two lengths of mast.
 def section(name,drop,begin,finish):
  e=obj(name,(x,0,0));animate(e,'location',2,begin+t,finish+t,-drop,0)
  return e
 legs=section('Legs',19,1,24)
 lower=section('Mast',32,8,42)
 upper=section('Crown',46,16,58)
 for j in [-1,1]:
  foot=Vector((j*4.3,0,-.5));head=Vector((j*1.25,0,17))
  o=part(lift_paint,(foot+head)/2,(2.3,2.6,(head-foot).length+1),legs,edge=.18)
  o.rotation_euler=(head-foot).to_track_quat('Z','Y').to_euler()
 part(lift_paint,(0,0,17),(4.9,2.65,3),legs,edge=.2)
 part(lift_gold,(0,0,18.6),(5.1,2.85,.3),legs,edge=.08)
 part(lift_paint,(0,0,24.5),(4.6,2.45,13),lower,edge=.2)
 part(lift_gold,(0,0,31.1),(4.8,2.65,.3),lower,edge=.08)
 part(lift_paint,(0,0,38),(4.3,2.25,13.6),upper,edge=.2)
 part(lift_gold,(0,0,44.8),(3.6,2.1,.4),upper,edge=.1)
 rod(wire,(0,0,44.8),(0,0,47),.07,upper)
 # Thirteen stays each side, anchored in the median.
 for k in [-1,1]:
  for i in range(13):
   z=19.5+i*1.9
   face=2.3 if z<31 else 2.15
   a=Vector((x+k*face,0,z));c=Vector((x+k*(20+7.2*i),0,.5))
   o=rod(wire,a,c,.17)
   o.data=o.data.copy()
   for v in o.data.vertices:v.co.z+=(c-a).length/2
   o.location=a
   for frame,hidden in [(0,True),(59+t+i*2,False)]:
    o.hide_render=hidden;o.keyframe_insert(data_path="hide_render",frame=frame)
    o.hide_viewport=hidden;o.keyframe_insert(data_path="hide_viewport",frame=frame)
   animate(o,'scale',2,59+t+i*2,83+t+i*2,.0001,1)
   part(iron,a,(.8,.9,.55),upper if z>31 else lower,edge=.08)
   rod(gold,c,c.lerp(a,.045),.34)
   rod(iron,c,c.lerp(a,.025),.42)
exec(open('production/camera.py').read())
s.frame_set(136)
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('cache/Manair.blend'))
