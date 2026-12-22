"""Alleggerisce la testa per il gioco: circa 100.000 triangoli, il viso quasi intero (22/12/2026).

Uso:
  blender -b --python lighten_head.py -- <testa di locks_head.glb> <testa.glb> [triangoli]

Le normali della testa intera vengono riportate su quella leggera, cosi' le ciocche restano morbide; texture e bulbi
degli occhi non cambiano.
"""
import sys

import bpy
import numpy as np

args = sys.argv[sys.argv.index("--") + 1:]
src, dst, goal = args[0], args[1], int(args[2]) if len(args) > 2 else 60000

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
meshes = [o for o in bpy.data.objects if o.type == "MESH" and not o.name.startswith("Icos")]
eyes = next(o for o in meshes if o.name.startswith("Wren_Eyes"))
locks = [o for o in meshes if o.name.startswith("Wren_Locks")]  # gia' leggere: passano intatte
head = next(o for o in meshes if o is not eyes and o not in locks)
bpy.context.view_layer.objects.active = head
head.data.materials[0].name = "Wren_Head"
full = head.copy()
full.data = head.data.copy()
bpy.context.scene.collection.objects.link(full)
# saldare le cuciture serve a non aprire crepe con la riduzione: le UV restano per angolo
bpy.ops.object.select_all(action="DESELECT")
head.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.mesh.remove_doubles(threshold=1e-6)
bpy.ops.object.mode_set(mode="OBJECT")


def reduce(mask, triangles):
    """Riduce solo le facce con tutti i vertici in mask; il confine con il resto non si muove."""
    me = head.data
    corner = np.empty(len(me.loops), int)
    me.loops.foreach_get("vertex_index", corner)
    pick = mask[corner.reshape(-1, 3)].all(1)
    me.vertices.foreach_set("select", np.zeros(len(me.vertices), bool))
    me.edges.foreach_set("select", np.zeros(len(me.edges), bool))
    me.polygons.foreach_set("select", pick)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_mode(type="FACE")
    bpy.ops.mesh.decimate(ratio=triangles / pick.sum())
    bpy.ops.object.mode_set(mode="OBJECT")


def fine():
    """Sopracciglia, palpebre e attaccatura: li' le UV della base sono a pezzetti e ridurle strappa il disegno."""
    me = head.data
    v = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", v)
    v = v.reshape(-1, 3) @ np.array(head.matrix_world)[:3, :3].T + np.array(head.matrix_world)[:3, 3]
    return (v[:, 1] < -0.12) & (np.abs(v[:, 0] - 0.007) < 0.25) & (v[:, 2] > 0.47) & (v[:, 2] < 0.72)


def is_face():
    me = head.data
    v = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", v)
    v = v.reshape(-1, 3) @ np.array(head.matrix_world)[:3, :3].T + np.array(head.matrix_world)[:3, 3]
    return (v[:, 1] < -0.05) & (np.abs(v[:, 0] - 0.007) < 0.22) & (v[:, 2] > 0.22) & (v[:, 2] < 0.68)


keep = fine()
print("LIGHT triangoli intatti", int(keep.sum() * 2), "viso", int(is_face().sum() * 2))
reduce(is_face() & ~keep, goal * 0.25)
reduce(~is_face() & ~fine(), goal * 0.75)
bpy.context.view_layer.objects.active = eyes
thin = eyes.modifiers.new("dec", "DECIMATE")
thin.ratio = 6000 / len(eyes.data.polygons)
bpy.ops.object.modifier_apply(modifier="dec")
bpy.context.view_layer.objects.active = head
nor = head.modifiers.new("nor", "DATA_TRANSFER")
nor.object, nor.use_loop_data, nor.data_types_loops = full, True, {"CUSTOM_NORMAL"}
nor.loop_mapping = "POLYINTERP_NEAREST"
bpy.ops.object.modifier_apply(modifier="nor")
bpy.data.objects.remove(full)
print("LIGHT triangoli testa", len(head.data.polygons), "occhi", len(eyes.data.polygons))
bpy.ops.object.select_all(action="DESELECT")
head.select_set(True)
for o in (eyes, *locks):
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=dst, use_selection=True, export_format="GLB", export_image_format="AUTO")
