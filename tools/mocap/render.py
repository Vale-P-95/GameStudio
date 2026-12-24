"""python render.py <outfit glb> <clips glb> <action> <frames dir> [width height samples]"""
import sys, math
import bpy
from mathutils import Vector

outfit, clips, action, out = sys.argv[1:5]
W, H_, S = (int(v) for v in (sys.argv[5:8] or (480, 540, 6)))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = 30
bpy.ops.import_scene.gltf(filepath=outfit)
rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
for o in bpy.data.objects:
    if o.name.startswith("Icosphere"):
        o.hide_render = True
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=clips)
for o in set(bpy.data.objects) - before:
    o.hide_render = True
# As in the game: the outfit keeps its own skin and is posed by the body skeleton (char rig).
body = next(o for o in set(bpy.data.objects) - before if o.type == "ARMATURE")
act = next(a for a in bpy.data.actions if a.name == action or a.name.startswith(action + "_Rig"))
for r in (rig, body):
    r.animation_data_create()
    for t in list(r.animation_data.nla_tracks):
        r.animation_data.nla_tracks.remove(t)
    r.animation_data.action = None
body.animation_data.action = act
body.animation_data.action_slot = act.slots[0]
rest = {b.name: b.matrix_local.copy() for b in rig.data.bones}
par = {b.name: (b.parent.name if b.parent else None) for b in rig.data.bones}


def follow():
    G = {}
    for b in rig.data.bones:  # parents come before children
        n, p = b.name, par[b.name]
        rel = (rest[p].inverted() @ rest[n]) if p else rest[n]
        if n in body.pose.bones:
            G[n] = body.pose.bones[n].matrix.copy()
        else:
            G[n] = G[p] @ rel
        rig.pose.bones[n].matrix_basis = (rel.inverted() @ G[p].inverted() @ G[n]) if p else (rest[n].inverted() @ G[n])
bpy.ops.mesh.primitive_plane_add(size=60)
mat = bpy.data.materials.new("floor")
mat.use_nodes = True
mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.22, 0.25, 0.24, 1)
bpy.context.object.data.materials.append(mat)
world = bpy.data.worlds.new("w")
sc.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.35, 0.37, 0.4, 1)
bg.inputs["Strength"].default_value = 0.9
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sun.data.energy = 3.0
sun.rotation_euler = (math.radians(50), 0, math.radians(55))
sc.collection.objects.link(sun)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.data.lens = 85
sc.collection.objects.link(cam)
sc.camera = cam
sc.render.engine = "CYCLES"
sc.cycles.samples = S
sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = W, H_
sc.render.use_persistent_data = True
sc.view_settings.view_transform = "Standard"
f0, f1 = (int(v) for v in act.frame_range)
for i, f in enumerate(range(f0, f1 + 1)):
    sc.frame_set(f)
    follow()
    y = (rig.matrix_world @ rig.pose.bones["DEF-hips"].matrix).translation.y
    # side view turned 20 degrees, as in the source video; the camera follows along the run
    a = math.radians(20)
    cam.location = Vector((math.cos(a) * 7.2, y - math.sin(a) * 7.2, 1.15))
    cam.rotation_euler = (Vector((0, y, 0.9)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = f"{out}/{i:04d}.jpg"
    sc.render.image_settings.file_format = "JPEG"
    bpy.ops.render.render(write_still=True)
print("RESULT", f1 - f0 + 1)
