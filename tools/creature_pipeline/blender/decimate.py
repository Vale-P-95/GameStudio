"""Passo 3 della pipeline creature: low poly al budget di triangoli con Decimate (collasso).

Uso: blender -b <high.blend> --python decimate.py -- <job.json>
Trova l'unica mesh del file (dopo i ritocchi puo' avere un altro nome), la chiama "<id>_high" e ne fa una copia
"<id>" ridotta a target_tris. Niente Shrinkwrap: su criniere a strati e pelo spostato la proiezione di
auto_retopo (skill blender-retopology-uv) fa saltare i vertici su altre superfici e spezza le UV.
Quadriflow non si usa: rifiuta le mesh con parti interne o si blocca sopra i 200 mila triangoli.
Stampa "RESULT {json}".
"""
import bpy, bmesh, json, sys, time

job = json.load(open(sys.argv[sys.argv.index("--") + 1], encoding="utf-8"))
T0 = time.time()
meshes = [o for o in bpy.data.objects if o.type == 'MESH']
if len(meshes) != 1:
    raise SystemExit(f"attesa una sola mesh nel file high, trovate {len(meshes)}")
src = meshes[0]; src.name = src.data.name = job["id"] + "_high"
low = src.copy(); low.data = src.data.copy(); low.name = low.data.name = job["id"]
src.users_collection[0].objects.link(low)
for m in list(low.modifiers): low.modifiers.remove(m)
before = sum(len(p.vertices) - 2 for p in low.data.polygons)
d = low.modifiers.new("Decimate", "DECIMATE"); d.decimate_type = "COLLAPSE"
d.ratio = min(1.0, job["target_tris"] / before); d.use_collapse_triangulate = True
bpy.context.view_layer.objects.active = low
for o in bpy.context.view_layer.objects: o.select_set(o == low)
bpy.ops.object.modifier_apply(modifier=d.name)
bm = bmesh.new(); bm.from_mesh(low.data)
flipped = sum(1 for e in bm.edges if len(e.link_faces) == 2 and e.link_faces[0].normal.dot(e.link_faces[1].normal) < 0)
n_edges = len(bm.edges); bm.free()
low.data.materials.clear()                 # materiale proprio: il bake non deve scrivere nel materiale dell'high
low.data.materials.append(bpy.data.materials.new("M_" + job["name"] + "_bake"))
src.hide_render = True
bpy.ops.wm.save_as_mainfile(filepath=job["low_blend"])
print("RESULT " + json.dumps({"step": "decimate", "tris_before": before, "tris_low": len(low.data.polygons),
                              "opposite_face_edges": flipped, "edges": n_edges, "seconds": round(time.time() - T0, 1)}))
