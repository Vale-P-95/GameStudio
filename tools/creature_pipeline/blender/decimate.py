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
# zone protette dalla riduzione: protect_top_frac (fascia piu' alta, es. il piatto del kappa) e protect_boxes, scatole
# in frazioni del bounding box [x0, y0, z0, x1, y1, z1] (es. testa, occhi, mani)
boxes = [list(b) for b in job.get("protect_boxes", [])]
if job.get("protect_top_frac"):
    boxes.append([0, 0, 1 - job["protect_top_frac"], 1, 1, 1])
protect = bool(boxes)
if protect:
    co = [v.co for v in low.data.vertices]
    lo = [min(c[i] for c in co) for i in range(3)]; hi = [max(c[i] for c in co) for i in range(3)]
    def inside(c, b):
        return all(lo[i] + b[i] * (hi[i] - lo[i]) <= c[i] <= lo[i] + b[i + 3] * (hi[i] - lo[i]) for i in range(3))
    inz = [any(inside(v.co, bx) for bx in boxes) for v in low.data.vertices]
    prot = [all(inz[i] for i in p.vertices) for p in low.data.polygons]
    fp = sum(prot); fu = len(prot) - fp
    r = job["target_tris"] / before
    rp = min(1.0, job.get("protect_density", 2.5) * r)        # le zone protette restano piu' dense del resto
    ru = (job["target_tris"] - rp * fp) / max(fu, 1)
    if ru < 0.25 * r:                                          # zone protette troppo grandi: si riduce anche la loro densita'
        rp = job["target_tris"] * 0.5 / max(fp, 1); ru = job["target_tris"] * 0.5 / max(fu, 1)
    bpy.context.view_layer.objects.active = low
    for o in bpy.context.view_layer.objects: o.select_set(o == low)
    vg = low.vertex_groups.new(name="protetto"); vg.add([i for i, f in enumerate(inz) if f], 1.0, 'REPLACE')
    low.vertex_groups.active_index = vg.index
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE')
    for sel_prot, ratio in ((False, ru), (True, rp)):          # Decimate (collasso) sulla selezione, una zona alla volta
        if sel_prot:
            bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.vertex_group_select()
        else:
            bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.object.vertex_group_deselect()
        if ratio < 1.0:
            bpy.ops.mesh.decimate(ratio=max(0.01, min(1.0, ratio)))
    bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.quads_convert_to_tris()
    bpy.ops.object.mode_set(mode='OBJECT')
    low.vertex_groups.remove(vg)
    protect_info = {"protected_faces_before": fp, "ratio_protected": round(rp, 4), "ratio_rest": round(ru, 4)}
else:
    d = low.modifiers.new("Decimate", "DECIMATE"); d.decimate_type = "COLLAPSE"
    d.ratio = min(1.0, job["target_tris"] / before); d.use_collapse_triangulate = True
    bpy.context.view_layer.objects.active = low
    for o in bpy.context.view_layer.objects: o.select_set(o == low)
    bpy.ops.object.modifier_apply(modifier=d.name)
    protect_info = {}
bm = bmesh.new(); bm.from_mesh(low.data)
flipped = sum(1 for e in bm.edges if len(e.link_faces) == 2 and e.link_faces[0].normal.dot(e.link_faces[1].normal) < 0)
n_edges = len(bm.edges); bm.free()
low.data.materials.clear()                 # materiale proprio: il bake non deve scrivere nel materiale dell'high
low.data.materials.append(bpy.data.materials.new("M_" + job["name"] + "_bake"))
src.hide_render = True
bpy.ops.wm.save_as_mainfile(filepath=job["low_blend"])
print("RESULT " + json.dumps({"step": "decimate", "tris_before": before, "tris_low": len(low.data.polygons),
                              "opposite_face_edges": flipped, **protect_info, "edges": n_edges, "seconds": round(time.time() - T0, 1)}))
