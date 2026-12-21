"""Lega un outfit completo di Wren (mesh intera dalla pipeline Higgsfield) allo scheletro di Wren.

Uso:
  blender -b --python rig_outfit_body.py -- <outfit.glb> <out.glb> [--wren <char_wren_v01.glb>] [--preview <png>]

Passi (skill blender-clothing e blender-character-rigging):
1. importa Wren (Rig + corpo) e l'outfit, che e' gia' in A-pose come Wren;
2. allinea l'outfit: stessa altezza di Wren (piedi a terra, cappello o capelli in cima), centrato sul bacino;
3. piega le braccia del Rig sull'A-pose dell'outfit e trasferisce i pesi dal corpo di Wren piegato (Data Transfer,
   faccia piu' vicina interpolata); il calore delle ossa fallisce sulle mesh Hunyuan, che non sono chiuse;
   lo scheletro esportato ha l'A-pose come riposo: in Godot la Skin porta le pose di legame e le animazioni
   muovono le ossa per nome, quindi non serve riportare la mesh in T-pose;
4. normalizza i pesi, al massimo 4 ossa per vertice, ed esporta Rig + outfit (senza il corpo originale).
In gioco il corpo di Wren si nasconde e la mesh dell'outfit si aggancia al suo Skeleton3D (stessi nomi d'osso).
"""
import argparse
import sys

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("outfit")
ap.add_argument("out")
ap.add_argument("--wren", default="assets/art/3d/characters/wren/char_wren_v01.glb")
ap.add_argument("--preview")
ap.add_argument(
    "--scale",
    type=float,
    help="scala fissa dell'outfit; senza, l'altezza totale si adatta a Wren (un cappello aggiunto la falserebbe)",
)
ap.add_argument(
    "--rigid",
    action="append",
    default=[],
    help="NOME=OSSO: le mesh il cui nome contiene NOME seguono solo OSSO (occhi, cappelli, borse)",
)
args = ap.parse_args(argv)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=args.wren)
rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
body = next(o for o in bpy.data.objects if o.type == "MESH" and o.parent == rig or o.name == "Wren")
for o in list(bpy.data.objects):
    if o.type == "MESH" and o is not body and o.find_armature() is None and o.parent is None:
        bpy.data.objects.remove(o)  # icosfera di servizio

before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=args.outfit)
new = [o for o in bpy.data.objects if o not in before]
meshes = [o for o in new if o.type == "MESH"]
bpy.ops.object.select_all(action="DESELECT")
for o in meshes:
    o.select_set(True)
bpy.context.view_layer.objects.active = meshes[0]
# pezzi rigidi: un gruppo segnaposto per oggetto, sopravvive all'unione
RIGID = [r.split("=", 1) for r in args.rigid]
for o in meshes:
    for key, bone in RIGID:
        if key in o.name:
            g = o.vertex_groups.new(name="_rigid_" + bone)
            g.add([v.index for v in o.data.vertices], 1.0, "REPLACE")
            print("RIGIDO", o.name, "->", bone)
if len(meshes) > 1:
    bpy.ops.object.join()
outfit = bpy.context.view_layer.objects.active
outfit.name = "WrenOutfit"
outfit.parent = None
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
for o in [o for o in bpy.data.objects if o in new]:  # le mesh unite non esistono piu'
    if o is not outfit:
        bpy.data.objects.remove(o)


def bounds(o):
    pts = [o.matrix_world @ v.co for v in o.data.vertices]
    mn = Vector([min(p[i] for p in pts) for i in range(3)])
    mx = Vector([max(p[i] for p in pts) for i in range(3)])
    return mn, mx


bmn, bmx = bounds(body)
omn, omx = bounds(outfit)
s = args.scale or (bmx.z - bmn.z) / (omx.z - omn.z)
outfit.scale = (s, s, s)
bpy.ops.object.transform_apply(scale=True)
omn, omx = bounds(outfit)
ctr_b = (bmn + bmx) / 2
# centro preso da gambe e stivali: un accessorio di lato (borsa, lanterna) non sposta il corpo
low = [outfit.matrix_world @ v.co for v in outfit.data.vertices]
low = [p for p in low if p.z < omn.z + 0.3 * (omx.z - omn.z)]
ctr_o = Vector([(min(p[i] for p in low) + max(p[i] for p in low)) / 2 for i in range(3)])
outfit.location = Vector((ctr_b.x - ctr_o.x, ctr_b.y - ctr_o.y, bmn.z - omn.z))
bpy.ops.object.transform_apply(location=True)

# L'outfit e' in A-pose, Wren nel file di gioco e' in T-pose: si piega il Rig sull'outfit (braccia giu'),
# si trasferiscono i pesi dal corpo piegato e si esporta uno scheletro con l'A-pose come riposo.
import math
from mathutils import Matrix

ow = outfit.matrix_world
overts = [ow @ v.co for v in outfit.data.vertices]
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="POSE")
rw = rig.matrix_world
for side, sign in (("L", 1), ("R", -1)):
    ua = rig.pose.bones["DEF-upper_arm." + side]
    hand = rig.pose.bones.get("DEF-hand." + side) or rig.pose.bones["DEF-forearm." + side]
    head = rw @ ua.head
    tip = rw @ hand.tail
    side_pts = [p for p in overts if p.x * sign > abs(head.x) + 0.1]
    target = max(side_pts, key=lambda p: p.x * sign)
    a_now = math.atan2(tip.z - head.z, abs(tip.x - head.x))
    a_out = math.atan2(target.z - head.z, abs(target.x - head.x))
    delta = (a_out - a_now) * sign
    rot = Matrix.Translation(head) @ Matrix.Rotation(-delta, 4, "Y") @ Matrix.Translation(-head)
    ua.matrix = rw.inverted() @ rot @ rw @ ua.matrix
    bpy.context.view_layer.update()
    print("BRACCIO", side, round(math.degrees(a_now), 1), "->", round(math.degrees(a_out), 1))
bpy.ops.object.mode_set(mode="OBJECT")

dt = outfit.modifiers.new("PesiDaWren", "DATA_TRANSFER")
dt.object = body
dt.use_vert_data = True
dt.data_types_verts = {"VGROUP_WEIGHTS"}
dt.vert_mapping = "POLYINTERP_NEAREST"
dt.layers_vgroup_select_src = "ALL"
dt.layers_vgroup_select_dst = "NAME"
bpy.ops.object.select_all(action="DESELECT")
outfit.select_set(True)
bpy.context.view_layer.objects.active = outfit
bpy.ops.object.datalayout_transfer(modifier=dt.name)
bpy.ops.object.modifier_apply(modifier=dt.name)

for g in [g for g in outfit.vertex_groups if g.name.startswith("_rigid_")]:
    bone = g.name[len("_rigid_"):]
    target = outfit.vertex_groups.get(bone) or outfit.vertex_groups.new(name=bone)
    ids = [v.index for v in outfit.data.vertices if any(e.group == g.index for e in v.groups)]
    for other in outfit.vertex_groups:
        if other not in (g, target):
            other.remove(ids)
    target.add(ids, 1.0, "REPLACE")
    outfit.vertex_groups.remove(g)

# scheletro temporaneo con l'A-pose come riposo
rig_a = rig.copy()
rig_a.data = rig.data.copy()
bpy.context.scene.collection.objects.link(rig_a)
bpy.ops.object.select_all(action="DESELECT")
rig_a.select_set(True)
bpy.context.view_layer.objects.active = rig_a
bpy.ops.object.mode_set(mode="POSE")
bpy.ops.pose.armature_apply(selected=False)
bpy.ops.object.mode_set(mode="OBJECT")
# lo scheletro esportato e' quello in A-pose: in Godot la Skin dell'outfit porta le pose di legame (A-pose) e le
# animazioni di Wren muovono le ossa per nome, quindi la mesh segue il corpo anche se il riposo e' diverso.
bpy.data.objects.remove(rig)
rig = rig_a
rig.name = "Rig"
outfit.parent = rig
arm = outfit.modifiers.new("Armature", "ARMATURE")
arm.object = rig

bpy.context.view_layer.objects.active = outfit
outfit.select_set(True)
bpy.ops.object.mode_set(mode="WEIGHT_PAINT")
bpy.ops.object.vertex_group_limit_total(group_select_mode="ALL", limit=4)
bpy.ops.object.vertex_group_normalize_all(group_select_mode="ALL", lock_active=False)
bpy.ops.object.mode_set(mode="OBJECT")

if args.preview:
    # posa di prova: braccia giu' e passo, per vedere se i pesi tengono
    import math
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="POSE")
    for name, rot in (("upper_arm.L", -0.6), ("upper_arm.R", 0.6), ("thigh.L", 0.5), ("shin.L", -0.6)):
        pb = rig.pose.bones.get(name) or rig.pose.bones.get("DEF-" + name)
        if pb:
            pb.rotation_mode = "XYZ"
            pb.rotation_euler.y = rot if "arm" in name else 0
            pb.rotation_euler.x = 0 if "arm" in name else rot
    bpy.ops.object.mode_set(mode="OBJECT")
    body.hide_render = True
    scn = bpy.context.scene
    cam = bpy.data.objects.new("C", bpy.data.cameras.new("C"))
    scn.collection.objects.link(cam)
    scn.camera = cam
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = 2.0
    cam.location = (0.6, -4, 0.9)
    cam.rotation_euler = (Vector((0, 0, 0.85)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    sun = bpy.data.objects.new("S", bpy.data.lights.new("S", "SUN"))
    scn.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(50), 0, math.radians(-30))
    sun.data.energy = 4
    scn.render.engine = "BLENDER_EEVEE"
    scn.render.resolution_x, scn.render.resolution_y = 600, 900
    scn.render.filepath = args.preview
    bpy.ops.render.render(write_still=True)
    for pb in rig.pose.bones:
        pb.rotation_euler = (0, 0, 0)
        pb.rotation_quaternion = (1, 0, 0, 0)

bpy.data.objects.remove(body)
bpy.ops.object.select_all(action="DESELECT")
rig.select_set(True)
outfit.select_set(True)
bpy.ops.export_scene.gltf(
    filepath=args.out, use_selection=True, export_format="GLB", export_skins=True,
    export_animations=False, export_apply=False, export_image_format="AUTO",
)
print("RESULT", args.out)
