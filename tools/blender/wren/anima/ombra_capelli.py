"""Forma liscia e leggera che fa l'ombra al posto delle ciocche: python3 ombra_capelli.py rig.blend uscita.glb [voxel giri rientro]

Le ciocche sono piu' sottili di un punto della mappa delle ombre: la loro ombra sul viso compare e sparisce (E-267).
Qui i capelli diventano un volume a cubetti di `voxel` metri, lisciato `giri` volte e rientrato di `rientro` cubetti.
"""

import sys

import bpy

bpy.ops.wm.open_mainfile(filepath=sys.argv[1])
o = bpy.data.objects["wren_capelli"]
o.hide_set(False)
me = o.data.copy()
n = bpy.data.objects.new("ombra_capelli", me)
bpy.context.scene.collection.objects.link(n)
n.matrix_world = o.matrix_world
bpy.context.view_layer.objects.active = n
bpy.ops.object.select_all(action="DESELECT")
n.select_set(True)
for v in list(n.vertex_groups):
    n.vertex_groups.remove(v)
V, GIRI, RIENTRO = [float(x) for x in (sys.argv[3:6] or (0.006, 6, 3.0))]
s = n.modifiers.new("s", "SOLIDIFY")
s.thickness = V * 1.1
s.offset = 0
r = n.modifiers.new("r", "REMESH")
r.mode = "VOXEL"
r.voxel_size = V
k = n.modifiers.new("k", "SMOOTH")
k.factor = 0.5
k.iterations = int(GIRI)
d = n.modifiers.new("d", "DISPLACE")
d.strength = -V * RIENTRO
d.mid_level = 0
for m in ("s", "r", "k", "d"):
    bpy.ops.object.modifier_apply(modifier=m)
# via le isole piccole
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.separate(type="LOOSE")
bpy.ops.object.mode_set(mode="OBJECT")
p = sorted(bpy.context.selected_objects, key=lambda x: -len(x.data.vertices))
print("ISOLE", [len(x.data.vertices) for x in p][:8])
for x in p[1:]:
    if len(x.data.vertices) < 150:
        bpy.data.objects.remove(x)
q = [x for x in bpy.data.objects if x.name.startswith("ombra_capelli")]
bpy.ops.object.select_all(action="DESELECT")
for x in q:
    x.select_set(True)
bpy.context.view_layer.objects.active = q[0]
bpy.ops.object.join() if len(q) > 1 else 0
n = q[0]
n.name = "ombra_capelli"
g = n.modifiers.new("g", "DECIMATE")
g.ratio = min(1, 9000 / len(n.data.polygons) / 2)
bpy.ops.object.modifier_apply(modifier="g")
n.data.materials.clear()
print("TRI", sum(len(f.vertices) - 2 for f in n.data.polygons))
bpy.ops.export_scene.gltf(filepath=sys.argv[2], use_selection=True, export_format="GLB", export_materials="NONE")
