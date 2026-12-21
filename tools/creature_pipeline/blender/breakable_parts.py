"""Parti rompibili delle creature della pipeline (dopo la consegna, sul .blend finale).

Uso: blender -b <id>.blend --python breakable_parts.py -- <ricetta> [--save out.blend] [--preview out.png]
Ricette:
  khodumodumo  Breakable_Teeth (denti della bocca) e Breakable_ForeLegs (zampe anteriori); crea anche la mappa
               emissiva T_Khodumodumo_E.png con l'oro #E8C468 solo nelle crepe dorate del ventre e la collega al
               materiale (l'unico emissivo ammesso dallo stile c).
  orochi       Breakable_Fangs_1..8, una per testa: le teste si trovano dagli occhi rossi (8 coppie), le zanne sono i
               vertici chiari e poco saturi sotto e davanti agli occhi.
Per ogni parte: un gruppo di vertici con quel nome e un attributo intero per vertice "_breakable" (0 = corpo, poi
1, 2... nell'ordine dei gruppi), esportato nel glTF come attributo personalizzato (opzione export_attributes).
Le maschere si leggono dalla texture del colore cotta (T_<Name>_BC.png) alle UV di ogni vertice.
"""
import bpy, sys, os, json, numpy as np

argv = sys.argv[sys.argv.index("--") + 1:]
RECIPE = argv[0]
SAVE = argv[argv.index("--save") + 1] if "--save" in argv else bpy.data.filepath
PREVIEW = argv[argv.index("--preview") + 1] if "--preview" in argv else None
ob = bpy.data.objects[RECIPE]; me = ob.data
mat = ob.active_material
bc_node = next(n for n in mat.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image and "_BC" in n.image.name)
img = bc_node.image; W, H = img.size
px = np.empty(W * H * 4, np.float32); img.pixels.foreach_get(px); px = px.reshape(H, W, 4)[:, :, :3]

n = len(me.vertices)
co = np.empty(n * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
uvl = me.uv_layers.active.data; lv = np.empty(len(me.loops), np.int64); me.loops.foreach_get("vertex_index", lv)
uv = np.empty(len(me.loops) * 2); uvl.foreach_get("uv", uv); uv = uv.reshape(-1, 2)
vuv = np.zeros((n, 2)); vuv[lv] = uv                                  # una UV qualsiasi per vertice basta per la maschera
col = px[np.clip((vuv[:, 1] * H).astype(int), 0, H - 1), np.clip((vuv[:, 0] * W).astype(int), 0, W - 1)]
lum = col.max(1); sat = (col.max(1) - col.min(1)) / (col.max(1) + 1e-6)
lo, hi = co.min(0), co.max(0); L = hi - lo
groups = {}

def grow(mask, rings=1):
    ed = np.empty(len(me.edges) * 2, np.int64); me.edges.foreach_get("vertices", ed); ed = ed.reshape(-1, 2)
    for _ in range(rings):
        m2 = mask.copy(); m2[ed[mask[ed[:, 0]], 1]] = True; m2[ed[mask[ed[:, 1]], 0]] = True; mask = m2
    return mask

def kmeans(P, k, it=30):
    C = [P[0]]
    for _ in range(k - 1):
        d = np.min([np.linalg.norm(P - c, axis=1) for c in C], axis=0); C.append(P[np.argmax(d)])
    C = np.array(C)
    for _ in range(it):
        lab = np.argmin(np.linalg.norm(P[:, None] - C[None], axis=2), 1)
        C = np.array([P[lab == j].mean(0) if (lab == j).any() else C[j] for j in range(k)])
    return C, lab

info = {}
if RECIPE == "khodumodumo":
    head = co[:, 1] < lo[1] + 0.24 * L[1]                                  # la bocca e' a -Y
    teeth = head & (sat < 0.4) & (lum > 0.56) & (co[:, 2] < lo[2] + 0.5 * L[2])      # sotto l'altezza degli occhi
    groups["Breakable_Teeth"] = grow(teeth, 1)
    feet = co[:, 2] < lo[2] + 0.04 * L[2]
    fy = co[feet, 1]; ymid = 0.5 * (fy.min() + fy.max()); front = fy[fy < ymid]
    y0, y1 = front.min() - 0.03 * L[1], front.max() + 0.03 * L[1]
    groups["Breakable_ForeLegs"] = (co[:, 1] > y0) & (co[:, 1] < y1) & (co[:, 2] < lo[2] + 0.36 * L[2]) & \
                                   (np.abs(co[:, 0] - (lo[0] + hi[0]) / 2) > 0.16 * L[0])
    # mappa emissiva: crepe dorate = pixel chiari, caldi e mediamente saturi, fuori dalla testa
    pm = px.max(2); ps = (pm - px.min(2)) / (pm + 1e-6)
    crack = (pm > 0.84) & (ps > 0.3) & (ps < 0.66) & (px[:, :, 0] > px[:, :, 2] * 1.5)
    gold = np.array([0xE8, 0xC4, 0x68]) / 255.0; gold_lin = np.where(gold <= 0.04045, gold / 12.92, ((gold + 0.055) / 1.055) ** 2.4)
    E = np.zeros((H, W, 4), np.float32); E[:, :, 3] = 1; E[crack, :3] = gold_lin
    headuv = vuv[head]; 
    em = bpy.data.images.new("T_Khodumodumo_E", W, H); em.pixels.foreach_set(E.ravel())
    path = os.path.join(os.path.dirname(bpy.data.filepath), "textures", "T_Khodumodumo_E.png")
    em.filepath_raw = path; em.file_format = 'PNG'; em.save()
    em2 = bpy.data.images.load(path, check_existing=False); em2.colorspace_settings.name = 'sRGB'
    nt = mat.node_tree; bsdf = next(nd for nd in nt.nodes if nd.type == 'BSDF_PRINCIPLED')
    tn = nt.nodes.new("ShaderNodeTexImage"); tn.image = em2; tn.name = tn.label = "Emissione_crepe"
    nt.links.new(tn.outputs["Color"], bsdf.inputs["Emission Color"]); bsdf.inputs["Emission Strength"].default_value = 2.0
    info["crack_pixels_pct"] = round(float(crack.mean() * 100), 3)
elif RECIPE == "orochi":
    red = (col[:, 0] > 0.55) & (col[:, 1] < 0.3) & (sat > 0.6) & (co[:, 2] > lo[2] + 0.35 * L[2])
    C, lab = kmeans(co[red], 8)
    info["eye_clusters_verts"] = np.bincount(lab, minlength=8).tolist()
    hl = 6.0                                                             # lunghezza della testa (m)
    owner = np.argmin(np.linalg.norm(co[:, None] - C[None], axis=2), 1)
    dist = np.linalg.norm(co - C[owner], axis=1)
    light = (lum > np.percentile(lum[co[:, 2] > lo[2] + 0.35 * L[2]], 80)) & (sat < 0.2)
    order = np.argsort(-C[:, 2])                                          # numerate dall'alto in basso
    body_c = np.median(co[co[:, 2] < lo[2] + 0.3 * L[2]], 0); taken = np.zeros(n, bool)
    for k, j in enumerate(order, 1):
        eyes = co[red][lab == j]                                            # le due macchie rosse di questa testa
        E2, l2 = kmeans(eyes, 2) if len(eyes) > 4 else (np.array([eyes.mean(0)] * 2), None)
        side = E2[1] - E2[0]; info.setdefault("eye_gap_m", []).append(round(float(np.linalg.norm(side)), 2)); side[2] = 0
        fwd = np.cross(side, [0, 0, 1.0]); fwd /= np.linalg.norm(fwd) + 1e-9   # muso: orizzontale, perpendicolare agli occhi
        out = C[j] - body_c; out[2] = 0                                     # verso: le teste guardano in fuori dal corpo
        if out @ fwd < 0: fwd = -fwd
        rel = co - C[j]; t = rel @ fwd
        lat = np.linalg.norm(rel - t[:, None] * fwd - rel[:, 2:3] * np.array([0, 0, 1.0]), axis=1)
        m = (t > 0.2 * hl) & (t < 1.0 * hl) & (lat < 0.4 * hl) & (rel[:, 2] < -0.04 * hl) & (rel[:, 2] > -0.45 * hl) & ~taken
        groups[f"Breakable_Fangs_{k}"] = grow(m, 1) & ~taken; taken |= groups[f"Breakable_Fangs_{k}"]
    info["heads_found"] = int(len(C))
for name in [g.name for g in ob.vertex_groups if g.name.startswith("Breakable_")]:
    ob.vertex_groups.remove(ob.vertex_groups[name])
attr = me.attributes.get("_breakable") or me.attributes.new("_breakable", 'INT', 'POINT')
vals = np.zeros(n, np.int32)
for k, (name, m) in enumerate(groups.items(), 1):
    vg = ob.vertex_groups.new(name=name); idx = np.nonzero(m)[0].tolist(); vg.add(idx, 1.0, 'REPLACE'); vals[m] = k
    info[name] = len(idx)
attr.data.foreach_set("value", vals)
if PREVIEW:                                                           # anteprima: parti colorate a falsi colori
    pal = np.array([[0.55, 0.55, 0.55], [0.9, 0.2, 0.2], [0.2, 0.5, 0.95], [0.95, 0.8, 0.1], [0.2, 0.8, 0.3],
                    [0.8, 0.3, 0.9], [0.1, 0.9, 0.9], [1.0, 0.5, 0.1], [0.6, 0.9, 0.2]])
    ca = me.color_attributes.new("parti_anteprima", 'FLOAT_COLOR', 'POINT')
    ca.data.foreach_set("color", np.concatenate([pal[vals % len(pal)], np.ones((n, 1))], 1).ravel().astype(np.float32))
    me.color_attributes.active_color = ca
    s = bpy.context.scene; s.render.engine = 'BLENDER_WORKBENCH'; s.display.shading.color_type = "VERTEX"; s.display.shading.light = "STUDIO"
    s.render.resolution_x, s.render.resolution_y = 1400, 900
    from mathutils import Vector
    import math
    for o in [o for o in s.objects if o.type == 'CAMERA']: bpy.data.objects.remove(o)
    cd = bpy.data.cameras.new("Anteprima"); cam = bpy.data.objects.new("Anteprima", cd); s.collection.objects.link(cam); s.camera = cam
    c = Vector(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, (lo[2] + hi[2]) / 2)); d = max(L) * 1.6
    cam.location = c + Vector((d * 0.6, -d * 0.75, d * 0.35)); cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler()
    s.render.filepath = PREVIEW; bpy.ops.render.render(write_still=True)
    me.color_attributes.remove(me.color_attributes["parti_anteprima"])
bpy.ops.wm.save_as_mainfile(filepath=SAVE)
print("RESULT " + json.dumps(info))
