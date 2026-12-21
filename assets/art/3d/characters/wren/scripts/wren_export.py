"""Export Wren for Godot: 2K texture, skinned mesh 'Wren' under armature 'Rig', all clips.
Usage: blender -b wren_anim.blend --python wren_export.py -- <out.glb>"""
import bpy, sys
out = sys.argv[-1]
mesh = [o for o in bpy.data.objects if o.type == 'MESH'][0]
mesh.name = 'Wren'; mesh.data.name = 'Wren'
mat = mesh.data.materials[0]; mat.name = 'M_Wren'
for im in bpy.data.images:
    if im.size[0] > 2048:
        im.scale(2048, 2048)
    im.name = 'T_Wren_BC'; im.filepath_raw = '//T_Wren_BC.png'
rig = bpy.data.objects['Rig']
rig.animation_data.action = None
for pb in rig.pose.bones:
    pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.scale = (1, 1, 1)
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', use_selection=False,
    export_animations=True, export_animation_mode='ACTIONS', export_skins=True,
    export_force_sampling=True, export_frame_range=False, export_def_bones=False,
    export_image_format='AUTO', export_yup=True, export_apply=False)
tris = sum(len(p.vertices) - 2 for p in mesh.data.polygons)
print('RESULT', {'ok': True, 'tris': tris, 'actions': len(bpy.data.actions)})
bpy.ops.wm.save_as_mainfile(filepath=out.replace('.glb', '.blend'))
