"""B: import del GLB Hunyuan grezzo, saldatura, pulizia, orientamento (fronte -Y), scala 1,80 m al garrese."""
import bpy, sys, bmesh, math, numpy as np, os, time
from mathutils import Matrix, Vector
argv = sys.argv[sys.argv.index("--") + 1:]; GLB, OUT = argv[0], argv[1]
T0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
ob = [o for o in bpy.context.scene.objects if o.type == 'MESH'][0]
ob.name = "B_high"; ob.data.name = "B_high"
bpy.context.view_layer.objects.active = ob; ob.select_set(True)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
me = ob.data
# colore base per vertice (per trovare la criniera)
img = [n.image for n in me.materials[0].node_tree.nodes if n.type == 'TEX_IMAGE' and n.outputs[0].links and n.outputs[0].links[0].to_socket.name == 'Base Color'][0]
W, H = img.size; px = np.empty(W * H * 4, np.float32); img.pixels.foreach_get(px); px = px.reshape(H, W, 4)
uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get("uv", uv); uv = uv.reshape(-1, 2)
lv = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", lv)
col = px[np.clip((uv[:, 1] * H).astype(int), 0, H - 1), np.clip((uv[:, 0] * W).astype(int), 0, W - 1), :3]
vcol = np.zeros((len(me.vertices), 3), np.float32); vcol[lv] = col
lum = vcol @ np.array([0.3, 0.59, 0.11])
bm = bmesh.new(); bm.from_mesh(me)
nv0 = len(bm.verts)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
print("saldati", nv0 - len(bm.verts), "vertici")
# parti staccate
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
keep = sizes >= max(200, 0.002 * len(bm.verts))
print("parti", len(sizes), "dimensioni", sorted(sizes.tolist(), reverse=True)[:10], "tengo", int(keep.sum()))
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not keep[comp[v.index]]], context='VERTS')
# buchi: chiudo solo i bordi corti (i buchi grandi restano da vedere)
edges = [e for e in bm.edges if e.is_boundary]
print("spigoli di bordo dopo la saldatura", len(edges))
res = bmesh.ops.holes_fill(bm, edges=edges, sides=64)
print("buchi chiusi", len(res["faces"]))
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
print("bordi residui", sum(1 for e in bm.edges if e.is_boundary), "non manifold", sum(1 for e in bm.edges if not e.is_manifold))
bm.to_mesh(me); bm.free()
# ricalcolo il colore per vertice sui vertici rimasti (via posizione: semplice campionamento uv di nuovo)
uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get("uv", uv); uv = uv.reshape(-1, 2)
lv = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", lv)
col = px[np.clip((uv[:, 1] * H).astype(int), 0, H - 1), np.clip((uv[:, 0] * W).astype(int), 0, W - 1), :3]
vcol = np.zeros((len(me.vertices), 3), np.float32); vcol[lv] = col
lum = vcol @ np.array([0.3, 0.59, 0.11]); sat = vcol.max(1) - vcol.min(1)
co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
lo, hi = co.min(0), co.max(0); print("bbox", lo, hi)
# asse lungo = testa? la testa sta dove c'e' il muso scuro e basso: confronto le due estremita' dell'asse lungo
ax = int(np.argmax((hi - lo)[:2])); up = 2
print("asse lungo", "XY"[ax])
# orientamento: testa verso -Y. La testa e' all'estremita' con piu' criniera (lum alta) in alto
mid = (lo[ax] + hi[ax]) / 2
mane = lum > np.percentile(lum, 85)
head_neg = (co[mane, ax] < mid).mean() > 0.5
print("testa sul lato", "-" if head_neg else "+", "XY"[ax])
R = Matrix.Identity(4)
if ax == 0: R = Matrix.Rotation(math.radians(90 if head_neg else -90), 4, 'Z')
elif not head_neg: R = Matrix.Rotation(math.radians(180), 4, 'Z')
me.transform(R)
co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
lo, hi = co.min(0), co.max(0)
# garrese: punto piu' alto del corpo (non criniera) nella meta' anteriore del tronco
L = hi[1] - lo[1]
body = (~mane) & (co[:, 1] > lo[1] + 0.30 * L) & (co[:, 1] < lo[1] + 0.55 * L) & (np.abs(co[:, 0] - (lo[0] + hi[0]) / 2) < 0.06 * L)
wz = np.percentile(co[body, 2], 99.5) - lo[2]
s = 1.8 / wz
print("altezza garrese grezza", wz, "scala", s, "altezza totale", (hi[2] - lo[2]) * s)
c = Vector(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]))
me.transform(Matrix.Scale(s, 4) @ Matrix.Translation(-c))
# attributo colore per vertice (serve dopo per maschere: criniera, corna, zoccoli, muso)
a = me.color_attributes.new("Col", 'FLOAT_COLOR', 'POINT')
a.data.foreach_set("color", np.concatenate([vcol, np.ones((len(vcol), 1), np.float32)], 1).ravel())
for p in me.polygons: p.use_smooth = True
os.makedirs(os.path.join(os.path.dirname(OUT), "tex"), exist_ok=True)
for im in bpy.data.images:
    if im.source == 'FILE' or im.packed_file:
        im.filepath_raw = os.path.join(os.path.dirname(OUT), "tex", im.name + ".png"); im.file_format = 'PNG'; im.save()
tris = sum(len(p.vertices) - 2 for p in me.polygons)
print("TRIANGOLI", tris, "dimensioni", tuple(round(x, 3) for x in ob.dimensions), f"tempo {time.time()-T0:.0f}s")
bpy.ops.wm.save_as_mainfile(filepath=OUT)
