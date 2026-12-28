"""Luce del cielo sull'occhio, rimbalzi e ciglia compresi, in una texture 512 per occhio: nei vertici era a chiazze lungo le palpebre.
uso: 62_luce_occhio.py blend oggetto uscita.png"""
import bpy,sys,bmesh,numpy as np
from scipy import ndimage as nd
from PIL import Image
src,nome,out=sys.argv[1:4]; N=512
bpy.ops.wm.open_mainfile(filepath=src); S=bpy.context.scene
for o in list(bpy.data.objects):
    if o.type in('LIGHT','CAMERA'): bpy.data.objects.remove(o)
for q in bpy.data.objects:
    if 'cornea' in q.name: q.hide_render=True
o=bpy.data.objects[nome]; me=o.data
c=sum((v.co for v in me.vertices),me.vertices[0].co*0)/len(me.vertices)
fuori=np.mean([v.co.y for v in me.vertices if v.co.y<c.y])
bm=bmesh.new(); bm.from_mesh(me); uv=bm.loops.layers.uv.active
via=[f for f in bm.faces if f.calc_center_median().y>c.y]; print('OK facce',len(bm.faces),'dietro',len(via)); bmesh.ops.delete(bm,geom=via,context='FACES'); bm.to_mesh(me); bm.free()
S.render.engine='CYCLES'; S.cycles.samples=200; S.cycles.max_bounces=6; S.cycles.transparent_max_bounces=32; S.cycles.use_adaptive_sampling=False
w=bpy.data.worlds.new('b'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1)
im=bpy.data.images.new('luce',N,N,float_buffer=True,is_data=True); im.generated_color=(-1,-1,-1,1)
for s in o.material_slots:
    m=s.material=s.material.copy(); n=m.node_tree.nodes; l=m.node_tree.links; O=[x for x in n if x.type=='OUTPUT_MATERIAL'][0]
    d=n.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value=(.8,.8,.8,1); l.new(d.outputs[0],O.inputs[0]); t=n.new('ShaderNodeTexImage'); t.image=im; n.active=t
for q in bpy.context.selected_objects: q.select_set(False)
o.select_set(True); bpy.context.view_layer.objects.active=o
S.render.bake.margin=0; S.render.bake.use_clear=False
bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},use_clear=False)
a=np.zeros(N*N*4,np.float32); im.pixels.foreach_get(a); a=a.reshape(N,N,4)[::-1,:,:3].mean(2)
ok=a>=0; k=ok.astype(np.float32); v=np.where(ok,a,0)
f=nd.gaussian_filter(v,3.2)/np.maximum(nd.gaussian_filter(k,3.2),1e-4); i=nd.distance_transform_edt(~ok,return_distances=False,return_indices=True); f=np.where(ok,f,f[tuple(i)])
Image.fromarray((np.sqrt(f.clip(0,1))*255+.5).astype(np.uint8)).save(out); print('OK',nome,ok.mean().round(3),np.percentile(f[ok],[5,50,95]).round(3))
