import bpy as b
def material(name,a,c,metal,rough,scale,depth,stretch=(1,1,1),clip=False):
 m=b.data.materials.new(name);m.use_nodes=True
 t=m.node_tree;n=t.nodes.new;link=t.links.new
 p=t.nodes.get('Principled BSDF')
 p.inputs['Metallic'].default_value=metal
 p.inputs['Roughness'].default_value=rough
 v=n('ShaderNodeVectorMath');v.operation='MULTIPLY';v.inputs[1].default_value=stretch
 link(n('ShaderNodeTexCoord').outputs['Object'],v.inputs[0])
 noise=n('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=scale;noise.inputs['Detail'].default_value=4
 link(v.outputs[0],noise.inputs[0])
 ramp=n('ShaderNodeValToRGB')
 for e,pos,col in zip(ramp.color_ramp.elements,[.26,.74],[a,c]):e.position=pos;e.color=(*col,1)
 link(noise.outputs[0],ramp.inputs[0]);link(ramp.outputs[0],p.inputs['Base Color'])
 bump=n('ShaderNodeBump');bump.inputs['Distance'].default_value=depth
 link(noise.outputs[0],bump.inputs['Height']);link(bump.outputs[0],p.inputs['Normal'])
 if clip:
  # Invisible below the roadway, so lift sections can telescope up out of the deck.
  below=n('ShaderNodeMath');below.operation='LESS_THAN';below.inputs[1].default_value=0
  split=n('ShaderNodeSeparateXYZ');link(n('ShaderNodeNewGeometry').outputs['Position'],split.inputs[0])
  link(split.outputs['Z'],below.inputs[0])
  mix=n('ShaderNodeMixShader');link(below.outputs[0],mix.inputs[0]);link(p.outputs[0],mix.inputs[1])
  link(n('ShaderNodeBsdfTransparent').outputs[0],mix.inputs[2])
  link(mix.outputs[0],t.nodes.get('Material Output').inputs['Surface'])
 return m
