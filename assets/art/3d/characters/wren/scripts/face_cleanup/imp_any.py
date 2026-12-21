import bpy, os
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.environ['GLB'])
for o in list(bpy.data.objects):
    if o.type=='MESH' and o.name!=os.environ['OBJ']: bpy.data.objects.remove(o)
for o in bpy.data.objects:
    if o.type=='ARMATURE': o.data.pose_position='REST'
