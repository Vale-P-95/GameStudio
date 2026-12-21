"""Props di The Landing: pulizia della base color cotta (macchie grigie, assi sbiancate), regione per regione in 3D.

Per ogni --zona zmin,zmax (quote in metri): i texel grigi (saturazione < --grigio) e quelli troppo chiari (valore sopra il
percentile --chiaro della zona) prendono la tinta mediana della zona (paglia sul tetto, legno sulle assi) alla loro
luminosita', compressa verso la mediana; cosi' restano le venature e le fibre ma spariscono le macchie.
Riscrive T_<Name>_BC.png; salva la .blend con --save.

Uso: blender -b <id>.blend --python pulizia_texture.py -- --obj <id> --zona 4.2,9 [--zona 0,3.5] [--grigio 0.22]
     [--chiaro 88] [--scuro 1.0] [--save <id>.blend]
"""
import bpy, sys, json, argparse
import numpy as np

ap = argparse.ArgumentParser(); ap.add_argument("--obj"); ap.add_argument("--zona", action="append", default=[])
ap.add_argument("--grigio", type=float, default=0.22); ap.add_argument("--chiaro", type=float, default=88)
ap.add_argument("--scuro", type=float, default=1.0, help="moltiplica la luminosita' dei texel corretti (assi piu' vissute)")
ap.add_argument("--tutto", action="append", default=[],
                help="zmin,zmax:forza:contrasto - riporta TUTTA la zona alla tinta mediana (strisce di assi gialle/bianche); "
                     "forza 0-1 = quanto della tinta nuova, contrasto = quanta variazione di luminosita' resta")
ap.add_argument("--tinta-da", help="zmin,zmax della zona da cui prendere la tinta per --tutto (default la zona stessa)")
ap.add_argument("--save")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
ob = bpy.data.objects[a.obj]; me = ob.data; mw = ob.matrix_world
img = next(n.image for n in ob.active_material.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image and "_BC" in n.image.name)
W, H = img.size; px = np.array(img.pixels[:], np.float32).reshape(H, W, 4); rgb = px[..., :3].copy()

co = np.array([mw @ v.co for v in me.vertices], np.float32)
me.calc_loop_triangles()
tri_v = np.zeros((len(me.loop_triangles), 3), np.int64); me.loop_triangles.foreach_get("vertices", tri_v.ravel())
tri_l = np.zeros((len(me.loop_triangles), 3), np.int64); me.loop_triangles.foreach_get("loops", tri_l.ravel())
luv = np.zeros((len(me.loops), 2), np.float32); me.uv_layers.active.data.foreach_get("uv", luv.ravel())
Zm = np.full((H, W), np.nan, np.float32)
for tv, tl in zip(tri_v, tri_l):
    P = luv[tl] * (W, H); x0, y0 = np.floor(P.min(0)).astype(int); x1, y1 = np.ceil(P.max(0)).astype(int)
    x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, W - 1), min(y1, H - 1)
    if x1 < x0 or y1 < y0: continue
    yy, xx = np.mgrid[y0:y1 + 1, x0:x1 + 1]; q = np.stack([xx + 0.5, yy + 0.5], -1)
    v0, v1 = P[1] - P[0], P[2] - P[0]; d = v0[0] * v1[1] - v0[1] * v1[0]
    if abs(d) < 1e-9: continue
    r = q - P[0]; b1 = (r[..., 0] * v1[1] - r[..., 1] * v1[0]) / d; b2 = (v0[0] * r[..., 1] - v0[1] * r[..., 0]) / d; b0 = 1 - b1 - b2
    m = (b0 >= -0.03) & (b1 >= -0.03) & (b2 >= -0.03)
    if not m.any(): continue
    C = co[tv][:, 2]; z = b0 * C[0] + b1 * C[1] + b2 * C[2]
    sub = Zm[y0:y1 + 1, x0:x1 + 1]; sub[m] = z[m]
ok = ~np.isnan(Zm); Z = np.nan_to_num(Zm, nan=-1e9)
mx_ = rgb.max(-1); mn_ = rgb.min(-1); sat = np.where(mx_ > 1e-4, (mx_ - mn_) / np.maximum(mx_, 1e-4), 0)
lum = rgb @ np.array([0.3, 0.59, 0.11], np.float32)
info = {}; edited = np.zeros((H, W), bool)
for zs in a.zona:
    z0, z1 = map(float, zs.split(",")); reg = ok & (Z >= z0) & (Z < z1)
    if reg.sum() < 100: continue
    good = reg & (sat >= a.grigio)
    ratio = np.median(rgb[good] / np.maximum(lum[good], 1e-4)[:, None], 0)           # tinta mediana della zona
    lmed = float(np.median(lum[good])); lhi = np.percentile(lum[reg], a.chiaro)
    bad = reg & (((sat < a.grigio) & (lum > 0.6 * lmed)) | (lum > lhi))           # i ferri scuri (cardini, chiodi) restano
    L = lmed + 0.6 * (lum - lmed); L = np.where(lum > lhi, lmed + 0.35 * (lum - lmed), L) * a.scuro
    rgb[bad] = np.clip(L[bad, None] * ratio[None], 0, 1)
    edited |= bad
    info[zs] = {"texel_corretti": int(bad.sum()), "quota_della_zona": round(float(bad.sum() / reg.sum()), 3),
                "tinta": np.round(ratio, 3).tolist()}
def tint(z0, z1):
    reg = ok & (Z >= z0) & (Z < z1) & (sat >= a.grigio)
    return np.median(rgb[reg] / np.maximum(lum[reg], 1e-4)[:, None], 0), float(np.median(lum[reg]))
for ts in a.tutto:
    zz, forza, k = ts.split(":"); z0, z1 = map(float, zz.split(",")); forza, k = float(forza), float(k)
    reg = ok & (Z >= z0) & (Z < z1)
    ratio, lmed = tint(*map(float, a.tinta_da.split(","))) if a.tinta_da else tint(z0, z1)
    lmed_reg = float(np.median(lum[reg]))
    L = (lmed_reg + k * (lum - lmed_reg)) * a.scuro
    new = np.clip(L[..., None] * ratio[None, None], 0, 1)
    rgb[reg] = (1 - forza) * rgb[reg] + forza * new[reg]; edited |= reg
    info["tutto " + ts] = {"texel": int(reg.sum()), "tinta": np.round(ratio, 3).tolist()}
# dilata nei texel fuori dai triangoli (niente cuciture)
for _ in range(8):
    grow = ~ok & ~edited
    acc = np.zeros_like(rgb); cnt = np.zeros((H, W), np.float32)
    for ax in (0, 1):
        for s in (-1, 1):
            e = np.roll(edited, s, ax); acc += np.roll(rgb, s, ax) * e[..., None]; cnt += e
    g = grow & (cnt > 0); rgb[g] = acc[g] / cnt[g, None]; edited |= g
px[..., :3] = rgb; img.pixels.foreach_set(px.ravel()); img.save()
if a.save: bpy.ops.wm.save_mainfile(filepath=a.save)
print("RESULT " + json.dumps(info))
