"""Export Wren with every action to the game GLB, keeping mesh, materials and textures as imported.
Usage: blender -b wren_clips.blend --python wren_clips_export.py -- <out.glb>"""
import bpy, sys
out = sys.argv[-1]
rig = bpy.data.objects['Rig']
rig.animation_data.action = None
for pb in rig.pose.bones: pb.matrix_basis.identity()
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', use_selection=False,
    export_animations=True, export_animation_mode='ACTIONS', export_skins=True,
    export_force_sampling=True, export_frame_range=False, export_def_bones=False,
    export_image_format='AUTO', export_yup=True, export_apply=False)
print('RESULT', {'ok': True, 'actions': sorted(a.name for a in bpy.data.actions)})
