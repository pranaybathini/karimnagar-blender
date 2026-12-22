s.world=b.data.worlds.new('Dusk');s.world.use_nodes=True
bg=s.world.node_tree.nodes.get('Background')
bg.inputs[0].default_value=(.39,.55,.78,1);bg.inputs[1].default_value=.42
s.view_settings.look='AgX - Medium High Contrast'
def light(kind,pos,color,power,size):
 d=b.data.lights.new(kind,kind);d.energy=power;d.color=color
 if kind=='SUN':d.angle=size
 else:d.shape='DISK';d.size=size
 o=obj(kind,pos,d);o.rotation_euler=(Vector((-100,0,0))-o.location).to_track_quat('-Z','Y').to_euler()
light('SUN',(-114,186,118),(1,.42,.32),7,.12)
light('AREA',(-150,-65,80),(1,.78,.53),165000,65)
cam=s.camera=obj('Dolly',(-205,-87,46),b.data.cameras.new('Macro'))
cam.data.clip_end=20000;cam.data.lens=37
dof=cam.data.dof;dof.use_dof=True;dof.aperture_fstop=.042;dof.aperture_blades=9
for f,loc,target,focus in [(1,(-190,-94,42),(-108,0,-3),(-112,-14,-14)),(57,(-196,-132,60),(-104,0,9),(-110,0,28)),(144,(-180,-136,70),(-101,0,11),(-110,0,23))]:
 cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
 dof.focus_distance=(Vector(focus)-cam.location).length
 for key in ['location','rotation_euler']:cam.keyframe_insert(data_path=key,frame=f)
 dof.keyframe_insert(data_path='focus_distance',frame=f)
