"""Toglie la fodera della giacca dove non si vede mai e lascia una fascia larga lungo le aperture (10 cm sul busto, 4,5 nelle maniche).

Con le braccia avanti o alzate la fodera bucava il cuoio sotto l'ascella. Uso: python3 20_fodera.py rig.blend uscita.blend cartella_texture/"""

import heapq
import sys

import bpy  # isort: skip  (va prima di bmesh: bpy da Python carica i moduli di Blender)
import bmesh  # isort: skip

ingresso, uscita, cartella = sys.argv[1:4]
bpy.ops.wm.open_mainfile(filepath=ingresso)
o = bpy.data.objects["w_giacca"]
b = bmesh.new()
b.from_mesh(o.data)
fodera = b.faces.layers.int["fodera"]
b.verts.ensure_lookup_table()
via, coda = {}, []
for v in b.verts:
    if len({f[fodera] for f in v.link_faces}) > 1:
        via[v.index] = 0.0
        coda.append((0.0, v.index))
heapq.heapify(coda)
while coda:
    d, i = heapq.heappop(coda)
    if d > via[i]:
        continue
    v = b.verts[i]
    for e in v.link_edges:
        if not any(f[fodera] for f in e.link_faces):
            continue
        w = e.other_vert(v)
        n = d + e.calc_length()
        if n < via.get(w.index, 9):
            via[w.index] = n
            heapq.heappush(coda, (n, w.index))


def fascia(c):
    return .045 if abs(c.x) > .20 else .10


togli = [f for f in b.faces if f[fodera] and min(via.get(v.index, 9) for v in f.verts) > fascia(f.calc_center_median())]
bmesh.ops.delete(b, geom=togli, context="FACES")
b.to_mesh(o.data)
print("tolte", len(togli), "restano", len(o.data.polygons))
for i in bpy.data.images:
    if i.name.startswith("W_"):
        i.filepath = cartella + i.name.split(".png")[0] + ".png"
bpy.ops.wm.save_as_mainfile(filepath=uscita, copy=True, compress=False)
