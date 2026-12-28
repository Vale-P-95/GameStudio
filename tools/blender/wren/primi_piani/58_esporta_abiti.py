"""Esporta gli abiti con UV in metri e strato del materiale. uso: blend cartella"""
import bpy,sys
bpy.ops.wm.open_mainfile(filepath=sys.argv[1])
pz=[o for o in bpy.data.objects if o.type=='MESH' and o.data.color_attributes.get('strato')]
for x in list(bpy.data.objects):
    if x not in pz: bpy.data.objects.remove(x)
for o in pz:
    if o.data.shape_keys: o.shape_key_clear()
    o.data.materials.clear(); o.modifiers.clear(); o.parent=None
    c=o.data.color_attributes['strato']; o.data.color_attributes.active_color=c
    for g in list(o.vertex_groups): o.vertex_groups.remove(g)
for o in pz:
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
    bpy.ops.export_scene.gltf(filepath=f'{sys.argv[2]}/{o.name}.glb',use_selection=True,export_tangents=True,export_vertex_color='ACTIVE',export_active_vertex_color_when_no_material=True,export_materials='NONE',export_animations=False,export_skins=False)
print('OK abiti',len(pz))
