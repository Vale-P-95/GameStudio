"""Props di The Landing: mappa emissiva gialla (finestra, lanterna) dalla base color cotta.

Ogni texel viene riportato in 3D (rasterizzazione delle UV); e' acceso se ha la tinta giallo-arancio della luce
(tinta 0,06-0,17, saturazione e valore alti) ed e' dentro uno dei box 3D dati (cosi' la paglia del tetto resta spenta).
Scrive textures/T_<Name>_E.png (1024, nero dove spento), la collega all'Emission del materiale (forza --strength).

Uso: blender -b <id>.blend --python emissivo.py -- --obj <id> --box xmin,xmax,ymin,ymax,zmin,zmax [--box ...]
     [--strength 4] [--diag out.png] [--save <id>.blend]
"""
import bpy, sys, os, json, argparse
import numpy as np

ap = argparse.ArgumentParser(); ap.add_argument("--obj"); ap.add_argument("--box", action="append", default=[])
ap.add_argument("--strength", type=float, default=4.0); ap.add_argument("--diag"); ap.add_argument("--save")
ap.add_argument("--sat", type=float, default=0.5); ap.add_argument("--val", type=float, default=0.7)
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
ob = bpy.data.objects[a.obj]; me = ob.data; mw = ob.matrix_world; mat = ob.active_material; nt = mat.node_tree
img = next(n.image for n in nt.nodes if n.type == 'TEX_IMAGE' and n.image and "_BC" in n.image.name)
W, H = img.size; rgb = np.array(img.pixels[:], np.float32).reshape(H, W, 4)[..., :3]
S = 1024; f = W // S; rgb = rgb.reshape(S, f, S, f, 3).mean((1, 3)); W = H = S     # si lavora a 1024

co = np.array([mw @ v.co for v in me.vertices], np.float32)
me.calc_loop_triangles()
tri_v = np.zeros((len(me.loop_triangles), 3), np.int64); me.loop_triangles.foreach_get("vertices", tri_v.ravel())
tri_l = np.zeros((len(me.loop_triangles), 3), np.int64); me.loop_triangles.foreach_get("loops", tri_l.ravel())
luv = np.zeros((len(me.loops), 2), np.float32); me.uv_layers.active.data.foreach_get("uv", luv.ravel())
pos = np.full((H, W, 3), np.nan, np.float32)
for tv, tl in zip(tri_v, tri_l):
    P = luv[tl] * (W, H); x0, y0 = np.floor(P.min(0)).astype(int); x1, y1 = np.ceil(P.max(0)).astype(int)
    x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, W - 1), min(y1, H - 1)
    if x1 < x0 or y1 < y0: continue
    yy, xx = np.mgrid[y0:y1 + 1, x0:x1 + 1]; q = np.stack([xx + 0.5, yy + 0.5], -1)
    v0, v1 = P[1] - P[0], P[2] - P[0]; d = v0[0] * v1[1] - v0[1] * v1[0]
    if abs(d) < 1e-9: continue
    r = q - P[0]; b1 = (r[..., 0] * v1[1] - r[..., 1] * v1[0]) / d; b2 = (v0[0] * r[..., 1] - v0[1] * r[..., 0]) / d; b0 = 1 - b1 - b2
    m = (b0 >= -0.05) & (b1 >= -0.05) & (b2 >= -0.05)
    if not m.any(): continue
    C = co[tv]; p3 = b0[..., None] * C[0] + b1[..., None] * C[1] + b2[..., None] * C[2]
    sub = pos[y0:y1 + 1, x0:x1 + 1]; sub[m] = p3[m]
ok = ~np.isnan(pos[..., 0]); X, Y, Z = (np.nan_to_num(pos[..., i], nan=-1e9) for i in range(3))

mx_ = rgb.max(-1); mn_ = rgb.min(-1); val = mx_; sat = np.where(mx_ > 1e-4, (mx_ - mn_) / np.maximum(mx_, 1e-4), 0)
rr, gg, bb = rgb[..., 0], rgb[..., 1], rgb[..., 2]; dd = np.maximum(mx_ - mn_, 1e-5)
hue = np.where(mx_ == rr, ((gg - bb) / dd) % 6, np.where(mx_ == gg, (bb - rr) / dd + 2, (rr - gg) / dd + 4)) / 6
light = ok & (hue > 0.06) & (hue < 0.17) & (sat > a.sat) & (val > a.val)
inbox = np.zeros_like(ok)
for b in a.box:
    x0, x1, y0, y1, z0, z1 = map(float, b.split(","))
    inbox |= (X > x0) & (X < x1) & (Y > y0) & (Y < y1) & (Z > z0) & (Z < z1)
info = {"candidati": int(light.sum())}
if light.any():
    P = pos[light]; info["candidati_bbox"] = [np.round(P.min(0), 2).tolist(), np.round(P.max(0), 2).tolist()]
    hz, edges = np.histogram(P[:, 2], bins=14); info["candidati_per_quota"] = {f"{e:.1f}": int(h) for e, h in zip(edges, hz) if h}
em = light & inbox if a.box else np.zeros_like(light)
info["accesi"] = int(em.sum())
w = em.astype(np.float32)
for _ in range(2):                                                                  # bordo morbido di 2 texel
    w = np.maximum(w, 0.6 * np.maximum.reduce([np.roll(w, s, ax) for ax in (0, 1) for s in (-1, 1)]))
out = np.clip(rgb * 1.25, 0, 1) * w[..., None]
if a.diag:
    d = bpy.data.images.new("diag", W, H); dg = np.zeros((H, W, 4), np.float32); dg[..., 3] = 1
    dg[..., :3] = rgb * 0.35; dg[light] = (1, 0, 0, 1); dg[em] = (1, 1, 0, 1)
    d.pixels.foreach_set(dg.ravel()); d.filepath_raw = a.diag; d.file_format = 'PNG'; d.save()
if a.box:
    name = img.name.replace("_BC", "_E"); path = os.path.join(os.path.dirname(bpy.path.abspath(img.filepath)), os.path.basename(bpy.path.abspath(img.filepath)).replace("_BC", "_E"))
    e = bpy.data.images.get(name) or bpy.data.images.new(name, W, H)
    e.scale(W, H); o4 = np.ones((H, W, 4), np.float32); o4[..., :3] = out
    e.pixels.foreach_set(o4.ravel()); e.filepath_raw = path; e.file_format = 'PNG'; e.save()
    e.filepath = bpy.path.relpath(path)
    bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    tn = next((n for n in nt.nodes if n.type == 'TEX_IMAGE' and n.image == e), None) or nt.nodes.new("ShaderNodeTexImage")
    tn.image = e; tn.location = (bsdf.location.x - 400, bsdf.location.y - 700)
    nt.links.new(tn.inputs["Vector"], next(n for n in nt.nodes if n.type == 'TEX_IMAGE' and n.image == img).inputs["Vector"].links[0].from_socket) \
        if next(n for n in nt.nodes if n.type == 'TEX_IMAGE' and n.image == img).inputs["Vector"].links else None
    nt.links.new(tn.outputs["Color"], bsdf.inputs["Emission Color"]); bsdf.inputs["Emission Strength"].default_value = a.strength
if a.save: bpy.ops.wm.save_mainfile(filepath=a.save)
print("RESULT " + json.dumps(info))
