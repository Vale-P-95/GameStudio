"""Posizione 3D di ogni punto della texture di un materiale: serve a dipingere per anatomia. uso: blend materiale lato uscita.npy"""
import bpy,sys,numpy as np
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]); L=int(sys.argv[3]); S=bpy.context.scene; S.render.engine='CYCLES'; S.cycles.samples=1
m=bpy.data.materials[sys.argv[2]]; n=m.node_tree.nodes; l=m.node_tree.links; O=[x for x in n if x.type=='OUTPUT_MATERIAL'][0]
g=n.new('ShaderNodeNewGeometry'); e=n.new('ShaderNodeEmission'); l.new(g.outputs['Position'],e.inputs[0]); l.new(e.outputs[0],O.inputs[0])
im=bpy.data.images.new('p',L,L,float_buffer=True); im.colorspace_settings.name='Non-Color'; t=n.new('ShaderNodeTexImage'); t.image=im; n.active=t
bpy.ops.object.select_all(action='DESELECT'); oo=[o for o in bpy.data.objects if o.type=='MESH' and any(s.material==m for s in o.material_slots)]
for o in oo: o.select_set(True)
bpy.context.view_layer.objects.active=oo[0]; bpy.ops.object.bake(type='EMIT',margin=0)
a=np.zeros(L*L*4,np.float32); im.pixels.foreach_get(a); a=a.reshape(L,L,4)[::-1]; np.save(sys.argv[4],a[...,:3]); print('OK',a[...,:3][a[...,2]>0].min(0),a[...,2].max())
