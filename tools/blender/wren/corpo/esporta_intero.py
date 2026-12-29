"""esporta_intero.py [rig.blend] [uscita.glb]: GLB del personaggio intero con scheletro ed espressioni, senza texture (le assegna lo script di Godot)"""
import bpy,sys
blend,glb=(sys.argv[1:]+['/tmp/wren-corpo/wren_rig.blend','/tmp/wren-intero/prova/wren_intero.glb'][len(sys.argv)-1:])[:2]
bpy.ops.wm.open_mainfile(filepath=blend)
bpy.ops.object.select_all(action='DESELECT')
for o in bpy.data.objects:
    if o.type in('MESH','ARMATURE'):o.hide_set(False);o.select_set(True)
for o in [o for o in bpy.data.objects if o.name.startswith('wren_capelli')]:
    a=o.data.color_attributes['tinta']
    for x in a.data:x.color=(*[min(q/3.2,1) for q in x.color[:3]],1)
    o.data.color_attributes.active_color=a;o.data.color_attributes.render_color_index=list(o.data.color_attributes).index(a)
bpy.ops.export_scene.gltf(filepath=glb,use_selection=True,export_format='GLB',export_image_format='NONE',export_tangents=True,export_vertex_color='ACTIVE',export_all_vertex_colors=False,export_apply=False,export_skins=True,export_morph=True,export_morph_normal=True,export_morph_tangent=False,export_animations=False,export_influence_nb=4)
