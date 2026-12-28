"""cuoci.py colore|normale|rug : da Tripo ad atlante"""
import bpy,sys
q=sys.argv[1];bpy.ops.wm.open_mainfile(filepath='/tmp/wren-corpo/uvb.blend');sc=bpy.context.scene;L=[o for o in bpy.data.objects]
f='/tmp/wren-corpo/corpo.blend' if q=='normale' else '/tmp/wren-corpo/dec.blend'
with bpy.data.libraries.load(f) as (a,b):b.objects=['corpo']
h=b.objects[0];sc.collection.objects.link(h);h.scale=(1.7,)*3
m=bpy.data.materials.new('alto');m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF'];im={i.name.split('_')[0]:i for i in bpy.data.images}
x=t.nodes.new('ShaderNodeTexImage')
if q=='normale':x.image=im['NormalGL'];x.image.colorspace_settings.name='Non-Color';n=t.nodes.new('ShaderNodeNormalMap');t.links.new(x.outputs[0],n.inputs[1]);t.links.new(n.outputs[0],b.inputs['Normal'])
else:
    x.image=im['Color' if q=='colore' else 'ORM'];x.image.colorspace_settings.name='Non-Color';e=t.nodes.new('ShaderNodeEmission');t.links.new(x.outputs[0],e.inputs[0]);t.links.new(e.outputs[0],t.nodes['Material Output'].inputs[0])
h.data.materials.clear();h.data.materials.append(m)
R=4096;I=bpy.data.images.new('out',R,R,float_buffer=q=='normale',alpha=True);I.generated_color=(0,0,0,0);I.colorspace_settings.name='Non-Color';ml=bpy.data.materials.new('basso');ml.use_nodes=True;y=ml.node_tree.nodes.new('ShaderNodeTexImage');y.image=I;ml.node_tree.nodes.active=y
for o in L:o.data.materials.clear();o.data.materials.append(ml)
bpy.ops.object.select_all(action='DESELECT')
for o in L:o.select_set(True)
bpy.context.view_layer.objects.active=L[0];bpy.ops.object.join();lo=bpy.context.view_layer.objects.active
h.select_set(True);sc.render.engine='CYCLES';sc.cycles.samples=1;sc.cycles.use_denoising=False;bk=sc.render.bake;bk.use_selected_to_active=True;bk.cage_extrusion=.004;bk.max_ray_distance=.012;bk.margin=8
bpy.ops.object.bake(type='NORMAL' if q=='normale' else 'EMIT',use_clear=True)
import numpy as np
p=np.empty(R*R*4,'f');I.pixels.foreach_get(p);p=p.reshape(R,R,4)[::-1];np.save(f'/tmp/wren-corpo/b_{q}.npy',(p.clip(0,1)*(65535 if q=='normale' else 255)).astype('u2' if q=='normale' else 'u1'))
