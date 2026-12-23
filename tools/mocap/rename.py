"""python rename.py <retarget glb named wren_runjump> <out glb>: game clip names."""
import sys

import bpy

SRC, DST = sys.argv[-2:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.render.fps = 30
bpy.ops.import_scene.gltf(filepath=SRC)
for a in list(bpy.data.actions):
    n = a.name.split("_Rig")[0]
    a.name = {"wren_runjump_full": "Jump_Run_Full"}.get(n, n.replace("wren_runjump_", ""))
    a.use_fake_user = True
rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
if rig.animation_data:
    for t in list(rig.animation_data.nla_tracks):
        rig.animation_data.nla_tracks.remove(t)
    rig.animation_data.action = None
bpy.ops.export_scene.gltf(filepath=DST, export_format="GLB",
                          export_animations=True, export_animation_mode="ACTIONS", export_optimize_animation_size=False)
print("RESULT", sorted(a.name for a in bpy.data.actions))
