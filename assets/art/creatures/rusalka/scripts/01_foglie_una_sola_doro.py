"""Rusalka: tra le foglie di betulla nei capelli una sola resta d'oro, le altre diventano giallo-verdi (scheda).

La tavola le ha dipinte tutte dorate. Texel dorati (tinta --tinta, saturazione > --sat, valore > --val) sopra --z m:
si raggruppano per vicinanza 3D (voxel di --voxel m); del gruppo piu' grande davanti (y < 0) resta oro solo una foglia
(entro --raggio m dal punto piu' denso della sua meta' anteriore), gli altri ruotano
la tinta verso il giallo-verde (--verde, tinta HSV) tenendo luminosita' e dettaglio, con croma un po' piu' bassa.

Uso: blender -b rusalka.blend --python 01_foglie_una_sola_doro.py -- --bc textures/T_Rusalka_BC.png
"""
import bpy, sys, os, argparse, colorsys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _texel3d import texel_positions, hsv
ap = argparse.ArgumentParser(); ap.add_argument("--obj", default="rusalka"); ap.add_argument("--bc", required=True)
ap.add_argument("--tinta", default="0.08,0.17"); ap.add_argument("--sat", type=float, default=0.40); ap.add_argument("--val", type=float, default=0.45)
ap.add_argument("--z", type=float, default=0.55); ap.add_argument("--voxel", type=float, default=0.03); ap.add_argument("--verde", type=float, default=0.20)
ap.add_argument("--raggio", type=float, default=0.022)
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
im = bpy.data.images.load(bpy.path.abspath(a.bc), check_existing=False); W, H = im.size
px = np.array(im.pixels[:], np.float32).reshape(H, W, 4)
ob = bpy.data.objects[a.obj]; N = W                              # piena risoluzione: le foglie hanno isole UV sottili
pos = texel_positions(ob, N, N); pos = np.repeat(np.repeat(pos, W // N, 0), W // N, 1)
h, s, v = hsv(px[..., :3]); t0, t1 = [float(x) for x in a.tinta.split(",")]
m = (h > t0) & (h < t1) & (s > a.sat) & (v > a.val) & (pos[..., 2] > a.z) & ~np.isnan(pos[..., 2])
ys, xs = np.nonzero(m); P = pos[ys, xs]; key = np.floor(P / a.voxel).astype(np.int64)
vox = {}; 
for i, k in enumerate(map(tuple, key)): vox.setdefault(k, []).append(i)
par = {k: k for k in vox}
def find(k):
    while par[k] != k: par[k] = par[par[k]]; k = par[k]
    return k
for k in vox:
    for d in [(1,0,0),(0,1,0),(0,0,1),(1,1,0),(1,0,1),(0,1,1),(1,-1,0),(1,0,-1),(0,1,-1)]:
        n = (k[0]+d[0], k[1]+d[1], k[2]+d[2])
        if n in vox: par[find(k)] = find(n)
groups = {}
for k, ids in vox.items(): groups.setdefault(find(k), []).extend(ids)
gl = sorted(groups.values(), key=len, reverse=True)
front = [g for g in gl if P[g, 1].mean() < 0 and len(g) > 200]
g0 = np.array(front[0] if front else gl[0])
Q = P[g0]; fr = Q[Q[:, 1] < np.percentile(Q[:, 1], 40)]                   # meta' anteriore del gruppo
cand = fr[np.random.default_rng(0).choice(len(fr), min(400, len(fr)), replace=False)]
c0 = cand[np.argmax([(np.linalg.norm(fr - c, axis=1) < a.raggio).sum() for c in cand])]   # centro della foglia piu' piena
keep = set(g0[np.linalg.norm(P[g0] - c0, axis=1) < a.raggio].tolist())      # una foglia sola, non il rametto intero
idx = np.array([i for g in gl for i in g if i not in keep], np.int64)
yy, xx = ys[idx], xs[idx]
rgb = px[yy, xx, :3]; hh, ss, vv = hsv(rgb)
for j in range(len(idx)):
    r, g, b = colorsys.hsv_to_rgb(a.verde + (hh[j] - 0.12) * 0.5, ss[j] * 0.85, vv[j] * 0.95); px[yy[j], xx[j], :3] = (r, g, b)
im.pixels.foreach_set(px.ravel()); im.filepath_raw = bpy.path.abspath(a.bc); im.file_format = 'PNG'; im.save()
print("RESULT", {"gruppi": len(gl), "texel_oro_tenuti": len(keep), "texel_verde": int(len(idx)), "centro_foglia_oro": P[list(keep)].mean(0).round(3).tolist()})
