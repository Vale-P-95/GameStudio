"""Esporta un pezzo di Wren per la prova in Godot, con la luce nei vertici se c'e'. uso: blend uscita.glb oggetto [luce.npy]"""
import bpy,sys,numpy as np
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]); o=bpy.data.objects[sys.argv[3]]; me=o.data
if len(sys.argv)>4:
    L=np.load(sys.argv[4]).mean(1); z=np.ones((len(me.vertices),4),np.float32); t=me.color_attributes.get('tinta')
    if t: a=np.zeros(len(z)*4,np.float32); t.data.foreach_get('color',a); z[:,:3]=np.clip(a.reshape(-1,4)[:,:3]/1.7,0,1)
    z[:,3]=np.sqrt(np.clip(L,0,1))
    for c in list(me.color_attributes): me.color_attributes.remove(c)
    c=me.color_attributes.new('Color','FLOAT_COLOR','POINT'); c.data.foreach_set('color',z.ravel()); me.color_attributes.active_color=c; me.color_attributes.render_color_index=0
CON=len(sys.argv)>4 or 'Color' in me.color_attributes
if me.shape_keys: o.shape_key_clear()
if 'occhio' in o.name:   # il disco dell'iride guarda dritto: la sua normale e' l'asse dell'occhio, anche sull'orlo della pupilla
    u=me.uv_layers.active.data; nn=[x.vector[:] for x in me.corner_normals]
    for i in range(len(nn)):
        if ((u[i].uv[0]-.5)**2+(u[i].uv[1]-.5)**2)**.5<.27: nn[i]=(0,-1,0)
    me.normals_split_custom_set(nn)
me.materials.clear()
for x in list(bpy.data.objects):
    if x!=o: bpy.data.objects.remove(x)
o.modifiers.clear(); o.parent=None
for g in list(o.vertex_groups): o.vertex_groups.remove(g)
bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
bpy.ops.export_scene.gltf(filepath=sys.argv[2],use_selection=True,export_tangents=True,export_vertex_color='ACTIVE' if CON else 'NONE',export_active_vertex_color_when_no_material=True,export_materials='NONE',export_animations=False,export_skins=False)
print('OK esportato',o.name)
