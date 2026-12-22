"""LOD2 del cedro con UV proprie: smart project sul LOD2 e bake di BC, R, AO (emissione) e normal dal LOD0.
Sostituisce le UV trasferite dal remesh voxel, che stiravano la texture.
Uso: blender -b cedar_mature.blend --python rebake_lod2.py -- <res> <out.blend>"""
import bpy, sys
res=int(sys.argv[-2]); out=sys.argv[-1]
src=bpy.data.objects['cedar_mature']; dst=bpy.data.objects['cedar_mature_LOD2']
for o in (src,dst): o.hide_render=False; o.hide_set(False); o.hide_viewport=False
scn=bpy.context.scene; scn.render.engine='CYCLES'; scn.cycles.device='CPU'; scn.cycles.samples=8
bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active=dst; dst.select_set(True)
me=dst.data
for u in list(me.uv_layers): me.uv_layers.remove(u)
me.uv_layers.new(name='UVMap')
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0.01)
bpy.ops.uv.pack_islands(margin=0.004)
bpy.ops.object.mode_set(mode='OBJECT')
srcmat=src.data.materials[0]
mat=srcmat.copy(); mat.name='M_Cedar_Mature_LOD2'; me.materials.clear(); me.materials.append(mat)
nt=mat.node_tree; texs={n.image.name.split('_')[-1].split('.')[0]:n for n in nt.nodes if n.type=='TEX_IMAGE'}
imgs={}
for ch in ['BC','R','AO','N']:
    im=bpy.data.images.new(f'T_Cedar_Mature_LOD2_{ch}',res,res,alpha=False)
    if ch!='BC': im.colorspace_settings.name='Non-Color'
    imgs[ch]=im
# nodo bersaglio attivo nel materiale del LOD2
tgt=nt.nodes.new('ShaderNodeTexImage')
snt=srcmat.node_tree; outn=[n for n in snt.nodes if n.type=='OUTPUT_MATERIAL'][0]; orig=outn.inputs[0].links[0].from_socket
em=snt.nodes.new('ShaderNodeEmission')
stex={n.image.name.split('_')[-1].split('.')[0]:n for n in snt.nodes if n.type=='TEX_IMAGE'}
bpy.ops.object.select_all(action='DESELECT'); src.select_set(True); dst.select_set(True); bpy.context.view_layer.objects.active=dst
bk=scn.render.bake; bk.use_selected_to_active=True; bk.cage_extrusion=0.15; bk.max_ray_distance=0.6; bk.margin=8
for ch in ['BC','R','AO','N']:
    tgt.image=imgs[ch]; nt.nodes.active=tgt
    if ch=='N':
        snt.links.new(orig,outn.inputs[0]); bpy.ops.object.bake(type='NORMAL',normal_space='TANGENT')
    else:
        snt.links.new(stex[ch].outputs['Color'],em.inputs['Color']); snt.links.new(em.outputs[0],outn.inputs[0])
        bpy.ops.object.bake(type='EMIT')
    imgs[ch].pack(); print("BAKED",ch)
snt.links.new(orig,outn.inputs[0]); snt.nodes.remove(em); nt.nodes.remove(tgt)
for ch,n in texs.items(): n.image=imgs[ch]
bpy.ops.wm.save_as_mainfile(filepath=out)
