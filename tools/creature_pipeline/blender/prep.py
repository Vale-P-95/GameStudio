"""Passo 1 della pipeline creature: import del GLB grezzo (Hunyuan 3D o simili), pulizia, orientamento e scala.

Uso: blender -b --factory-startup --python prep.py -- <job.json>
Il job (scritto da creature_pipeline.py) contiene: glb, out_blend, id, height_m, height_mode,
facing, withers_exclude_bright_pct, min_part_ratio.
Risultato: una mesh "<id>_high" in un pezzo unico, testa verso -Y, piedi a z=0, centrata in X e Y,
con l'attributo colore per vertice "Col" (campionato dalla texture base) per le maschere dei ritocchi.
Le texture del GLB vengono salvate accanto al .blend in tex_high/ (servono al bake del colore).
Stampa una riga finale "RESULT {json}".
"""
import bpy, bmesh, json, math, os, sys, time
import numpy as np
from mathutils import Matrix, Vector

job = json.load(open(sys.argv[sys.argv.index("--") + 1], encoding="utf-8"))
T0 = time.time()
rep = {"step": "prep"}
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=job["glb"])
meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
if not meshes:
    raise SystemExit("nessuna mesh nel GLB")
for o in bpy.context.view_layer.objects: o.select_set(o in meshes)
bpy.context.view_layer.objects.active = meshes[0]
if len(meshes) > 1:
    bpy.ops.object.join()
ob = bpy.context.view_layer.objects.active
for o in list(bpy.context.scene.objects):          # via empty e nodi vuoti dell'import
    if o != ob:
        bpy.data.objects.remove(o)
ob.parent = None
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
ob.name = ob.data.name = job["id"] + "_high"
me = ob.data
rep["tris_raw"] = sum(len(p.vertices) - 2 for p in me.polygons)

# colore base per vertice (dalla texture collegata a Base Color, se c'e')
def base_image():
    for m in me.materials:
        if m and m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type == 'TEX_IMAGE' and n.image and any(l.to_socket.name == 'Base Color' for l in n.outputs[0].links):
                    return n.image
    return None

def vertex_colors(img):
    if img is None or not me.uv_layers:
        return np.full((len(me.vertices), 3), 0.5, np.float32)
    W, H = img.size; px = np.empty(W * H * 4, np.float32); img.pixels.foreach_get(px); px = px.reshape(H, W, 4)
    uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get("uv", uv); uv = uv.reshape(-1, 2)
    lv = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", lv)
    col = px[np.clip((uv[:, 1] * H).astype(int), 0, H - 1), np.clip((uv[:, 0] * W).astype(int), 0, W - 1), :3]
    vc = np.zeros((len(me.vertices), 3), np.float32); vc[lv] = col
    return vc

img = base_image()

# saldatura, parti staccate piccole, buchi piccoli
bm = bmesh.new(); bm.from_mesh(me)
nv0 = len(bm.verts)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
rep["welded_verts"] = nv0 - len(bm.verts)
bm.verts.ensure_lookup_table(); comp = {}; cid = 0
for v in bm.verts:
    if v.index in comp: continue
    st = [v]; comp[v.index] = cid
    while st:
        x = st.pop()
        for e in x.link_edges:
            y = e.other_vert(x)
            if y.index not in comp: comp[y.index] = cid; st.append(y)
    cid += 1
sizes = np.bincount(np.array([comp[v.index] for v in bm.verts]))
keep = sizes >= max(200, job.get("min_part_ratio", 0.002) * len(bm.verts))
rep["parts_found"], rep["parts_kept"] = int(len(sizes)), int(keep.sum())
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not keep[comp[v.index]]], context='VERTS')
edges = [e for e in bm.edges if e.is_boundary]
rep["holes_filled"] = len(bmesh.ops.holes_fill(bm, edges=edges, sides=64)["faces"])
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
rep["boundary_edges"] = sum(1 for e in bm.edges if e.is_boundary)
rep["nonmanifold_edges"] = sum(1 for e in bm.edges if not e.is_manifold)
bm.to_mesh(me); bm.free()

vcol = vertex_colors(img)
lum = vcol @ np.array([0.3, 0.59, 0.11])
co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
lo, hi = co.min(0), co.max(0)

# orientamento: testa verso -Y
facing = job.get("facing", "auto")
ax = int(np.argmax((hi - lo)[:2]))                  # asse lungo sul piano (0 = X, 1 = Y)
if facing == "auto":
    # la testa (con collo, criniera, corna) occupa piu' sezione della coda: confronto il 20% estremo dei due lati
    L = hi[ax] - lo[ax]
    def slab_area(sel):
        p = co[sel]
        if len(p) < 10: return 0.0
        other = 1 - ax
        return float(np.ptp(p[:, other]) * np.ptp(p[:, 2]) * len(p) ** 0.25)
    a_neg = slab_area(co[:, ax] < lo[ax] + 0.2 * L); a_pos = slab_area(co[:, ax] > hi[ax] - 0.2 * L)
    head_sign = -1 if a_neg >= a_pos else 1
    facing = ("-" if head_sign < 0 else "+") + "XY"[ax]
    rep["facing_auto"] = {"axis": "XY"[ax], "area_neg": round(a_neg, 4), "area_pos": round(a_pos, 4)}
rep["facing"] = facing
rot = {"-Y": 0, "+Y": 180, "+X": -90, "-X": 90}[facing]
if rot:
    me.transform(Matrix.Rotation(math.radians(rot), 4, 'Z'))
co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
lo, hi = co.min(0), co.max(0)

# scala: altezza al garrese (punto alto del dorso nella parte anteriore del tronco) o altezza totale
if job.get("height_mode", "withers") == "withers":
    L = hi[1] - lo[1]
    sel = (co[:, 1] > lo[1] + 0.30 * L) & (co[:, 1] < lo[1] + 0.55 * L) & (np.abs(co[:, 0] - (lo[0] + hi[0]) / 2) < 0.06 * L)
    pct = job.get("withers_exclude_bright_pct")
    if pct:                                          # esclude criniere e piume chiare dal dorso
        sel &= lum <= np.percentile(lum, pct)
    raw = float(np.percentile(co[sel, 2], 99.5) - lo[2]) if sel.sum() > 20 else float(hi[2] - lo[2])
elif job.get("height_mode") == "length":            # props: misura data = lato orizzontale piu' lungo (molo, barca, sala)
    raw = float(max(hi[0] - lo[0], hi[1] - lo[1]))
else:
    raw = float(hi[2] - lo[2])
s = job["height_m"] / raw
c = Vector(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]))
me.transform(Matrix.Scale(s, 4) @ Matrix.Translation(-c))
rep["scale"] = round(s, 4)
rep["height_total_m"] = round(float(hi[2] - lo[2]) * s, 3)

a = me.color_attributes.new("Col", 'FLOAT_COLOR', 'POINT')
a.data.foreach_set("color", np.concatenate([vcol, np.ones((len(vcol), 1), np.float32)], 1).ravel())
for p in me.polygons: p.use_smooth = True

texdir = os.path.join(os.path.dirname(job["out_blend"]), "tex_high")
os.makedirs(texdir, exist_ok=True)
for im in bpy.data.images:
    if im.source == 'FILE' or im.packed_file:
        im.filepath_raw = os.path.join(texdir, im.name + ".png"); im.file_format = 'PNG'; im.save()
rep["tris_high"] = sum(len(p.vertices) - 2 for p in me.polygons)
rep["dimensions_m"] = [round(x, 3) for x in ob.dimensions]
rep["seconds"] = round(time.time() - T0, 1)
bpy.ops.wm.save_as_mainfile(filepath=job["out_blend"])
print("RESULT " + json.dumps(rep))
