import bpy
bpy.ops.wm.open_mainfile(filepath='v2_montato.blend'); o=bpy.data.objects['Fazzoletto']
for q in list(bpy.data.objects):
    if q is not o: bpy.data.objects.remove(q)
s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=64; w=bpy.data.worlds.new('w'); s.world=w; w.light_settings.distance=.012
m=o.data.materials[0]; m.use_nodes=True; n=m.node_tree.nodes.new('ShaderNodeTexImage'); n.image=bpy.data.images.new('a',1024,1024); n.image.colorspace_settings.name='Non-Color'; m.node_tree.nodes.active=n; o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.bake(type='AO',margin=4); n.image.filepath_raw='/home/user/work/n3d2/tex/ao_faz.png'; n.image.file_format='PNG'; n.image.save()
