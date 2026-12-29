import bpy
bpy.ops.wm.open_mainfile(filepath='/tmp/wren-corpo/uvb.blend');m=bpy.data.materials.new('wren_abiti');m.use_nodes=True;m.use_backface_culling=False;t=m.node_tree;b=t.nodes['Principled BSDF']
def x(f,c):
    n=t.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(f);n.image.colorspace_settings.name='sRGB' if c else 'Non-Color';return n
t.links.new(x('/tmp/wren-corpo/W_colore.png',1).outputs[0],b.inputs['Base Color']);n=t.nodes.new('ShaderNodeNormalMap');t.links.new(x('/tmp/wren-corpo/W_normale.png',0).outputs[0],n.inputs[1]);t.links.new(n.outputs[0],b.inputs['Normal']);s=t.nodes.new('ShaderNodeSeparateColor');t.links.new(x('/tmp/wren-corpo/W_orm.png',0).outputs[0],s.inputs[0]);t.links.new(s.outputs[1],b.inputs['Roughness']);t.links.new(s.outputs[2],b.inputs['Metallic']);b.inputs['Specular IOR Level'].default_value=.4
for o in bpy.data.objects:o.data.materials.clear();o.data.materials.append(m)
bpy.ops.wm.save_as_mainfile(filepath='/tmp/wren-corpo/vesti.blend')
