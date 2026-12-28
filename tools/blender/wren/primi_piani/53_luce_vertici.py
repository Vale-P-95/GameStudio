"""Luce che arriva a ogni punto dei capelli sotto un cielo bianco uniforme, rimbalzi compresi, scritta nell'alfa del colore dei vertici.
uso: cuoci_capelli.py blend oggetto uscita.npy"""
import bpy,sys,numpy as np
src,nome,out=sys.argv[1:4]
bpy.ops.wm.open_mainfile(filepath=src); S=bpy.context.scene
for o in list(bpy.data.objects):
    if o.type in('LIGHT','CAMERA'): bpy.data.objects.remove(o)
for q in bpy.data.objects:
    if 'cornea' in q.name: q.hide_render=True
pieno=not nome.startswith('wren_capelli')
o=bpy.data.objects[nome]; me=o.data
S.render.engine='CYCLES'; S.cycles.samples=96; S.cycles.max_bounces=6; S.cycles.transparent_max_bounces=32; S.cycles.use_adaptive_sampling=False
w=bpy.data.worlds.new('b'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=1
m=o.material_slots[0].material; n=m.node_tree.nodes; l=m.node_tree.links; O=[x for x in n if x.type=='OUTPUT_MATERIAL'][0]; prima=O.inputs[0].links[0].from_socket
lp=n.new('ShaderNodeLightPath'); mt=n.new('ShaderNodeMath'); mt.operation='GREATER_THAN'; mt.inputs[1].default_value=.5; l.new(lp.outputs['Ray Depth'],mt.inputs[0])
d=n.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value=(1,1,1,1); t=n.new('ShaderNodeBsdfTranslucent'); t.inputs[0].default_value=(1,1,1,1)
x=n.new('ShaderNodeMixShader'); x.inputs[0].default_value=0 if pieno else .5; l.new(d.outputs[0],x.inputs[1]); l.new(t.outputs[0],x.inputs[2])
y=n.new('ShaderNodeMixShader'); l.new(mt.outputs[0],y.inputs[0]); l.new(x.outputs[0],y.inputs[1]); l.new(prima,y.inputs[2]); l.new(y.outputs[0],O.inputs[0])
a=me.color_attributes.new('luce','FLOAT_COLOR','POINT'); me.color_attributes.active_color=a
bpy.ops.object.select_all(action='DESELECT'); o.hide_set(False); o.select_set(True); bpy.context.view_layer.objects.active=o
r=S.render.bake; r.target='VERTEX_COLORS'; bpy.ops.object.bake(type='COMBINED',target='VERTEX_COLORS')
v=np.zeros(len(me.vertices)*4,np.float32); me.color_attributes['luce'].data.foreach_get('color',v); v=v.reshape(-1,4)[:,:3]; np.save(out,v)
print('OK luce',np.percentile(v.mean(1),[1,10,25,50,75,90,99]).round(3),v.mean(0).round(3))
if pieno: sys.exit()
q=me.color_attributes['tinta']; z=np.zeros(len(q.data)*4,np.float32); q.data.foreach_get('color',z); z=z.reshape(-1,4); print(q.domain,q.data_type,'tinta',z.min(0),z.max(0),z.mean(0))
