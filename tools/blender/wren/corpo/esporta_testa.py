"""GLB della sola testa (testa, collo, occhi, ciglia, bocca, capelli e colletto) per le prove dei materiali"""
import bpy
bpy.ops.wm.open_mainfile(filepath='/tmp/wren-corpo/wren_rig.blend')
T=[o for o in bpy.data.objects if o.type=='MESH' and (o.name.startswith('wren_') and 'mano' not in o.name or (o.name in('w_giacca','w_farsetto_sotto') or o.name.startswith(('w_farsetto','w_colletto','w_lacci_f','w_occh'))))]
bpy.ops.object.select_all(action='DESELECT')
for o in T:
    o.vertex_groups.clear();o.modifiers.clear();mw=o.matrix_world.copy();o.parent=None;o.matrix_world=mw;o.select_set(True)
    if o.data.shape_keys:
        bpy.context.view_layer.objects.active=o
        for k in list(o.data.shape_keys.key_blocks)[1:]:o.shape_key_remove(k)
        o.shape_key_remove(o.data.shape_keys.key_blocks[0])
    print(o.name,[(m.name,[n.image.name+str(tuple(n.image.size)) for n in m.node_tree.nodes if n.type=='TEX_IMAGE']) for m in o.data.materials if m],o.data.color_attributes.keys())
o=bpy.data.objects['wren_capelli'];a=o.data.color_attributes['tinta']
for x in a.data:x.color=(*[min(q/3.2,1) for q in x.color[:3]],1)
o.data.color_attributes.active_color=a;o.data.color_attributes.render_color_index=list(o.data.color_attributes).index(a)
import os;os.makedirs('/tmp/wren-volto/prova/testa',exist_ok=True)
bpy.ops.export_scene.gltf(filepath='/tmp/wren-volto/prova/testa/wren_testa.glb',use_selection=True,export_format='GLB',export_image_format='NONE',export_tangents=True,export_vertex_color='ACTIVE',export_all_vertex_colors=False,export_apply=True,export_animations=False)
