"""Ciocche davanti al volto: color capelli, non color pelle.

La proiezione della vista di fronte stende la pelle del viso anche sulle ciocche che pendono davanti a fronte, occhi e
guance. Visto esattamente di fronte non si nota (la ciocca ha il colore di cio' che copre), ma da qualsiasi altro angolo
- la camera di gioco guarda dall'alto e di lato - la ciocca si stacca dal viso e sembra un velo trasparente con la
faccia dipinta sopra. Un texel della testa (sopra --z-testa, frazione dell'altezza) rivolto in avanti, o di lato nella
meta' anteriore, da cui un raggio verso l'interno esce dal retro della ciocca entro --spessore m e poi entra in
un'altra superficie entro --strato m, sta su una ciocca davanti alla pelle: riprende il colore della base Hunyuan (--base), che li' sa che ci sono capelli.

Uso: blender -b X.blend --python 06_ciocche_davanti_al_volto.py -- --obj basajaun --base T_BC_bake.png
     --bc textures/T_Basajaun_BC.png [--z-testa 0.8] [--strato 0.10]
"""
import bpy, sys, os, argparse
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _texel3d import texel_positions
ap = argparse.ArgumentParser(); ap.add_argument("--obj", required=True); ap.add_argument("--base", required=True); ap.add_argument("--bc", required=True)
ap.add_argument("--z-testa", type=float, default=0.80); ap.add_argument("--strato", type=float, default=0.10)
ap.add_argument("--spessore", type=float, default=0.03); ap.add_argument("--out")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
def load(p):
    im = bpy.data.images.load(bpy.path.abspath(p), check_existing=False); W, H = im.size
    return im, np.array(im.pixels[:], np.float32).reshape(H, W, 4)
_, base = load(a.base); im, bc = load(a.bc); H, W = bc.shape[:2]
if base.shape != bc.shape: sys.exit("base e bc con risoluzioni diverse")
ob = bpy.data.objects[a.obj]; N = 1024; k = W // N
pos = texel_positions(ob, N, N)
mw = ob.matrix_world; Z = max((mw @ v.co).z for v in ob.data.vertices)
bvh = BVHTree.FromPolygons([mw @ v.co for v in ob.data.vertices], [tuple(p.vertices) for p in ob.data.polygons])
m = np.zeros((N, N), bool)
ys, xs = np.nonzero((pos[..., 2] > a.z_testa * Z) & ~np.isnan(pos[..., 2]))
for y, x in zip(ys, xs):
    p = Vector(pos[y, x].tolist()); loc, nrm, fi, d0 = bvh.find_nearest(p)
    if nrm is None: continue
    if nrm.y < -0.25: d = Vector((0, 1, 0))
    elif abs(nrm.x) > 0.5 and p.y < 0.02: d = Vector((-1 if p.x > 0 else 1, 0, 0))
    else: continue
    # ciocca = strato sottile: il raggio esce subito dal retro della ciocca (normale concorde) e poi entra in un'altra
    # superficie rivolta verso di lui (pelle). Naso e guance, che sono pieni, non passano: dietro c'e' solo l'interno.
    h1 = bvh.ray_cast(p + d * 0.002, d, a.spessore)
    if h1[0] is None or h1[1].dot(d) <= 0: continue
    h2 = bvh.ray_cast(h1[0] + d * 0.002, d, a.strato)
    if h2[0] is not None and h2[1].dot(d) < 0: m[y, x] = True
M = np.repeat(np.repeat(m, k, 0), k, 1)
bc[M, :3] = base[M, :3]
im.pixels.foreach_set(bc.ravel()); im.filepath_raw = bpy.path.abspath(a.out or a.bc); im.file_format = 'PNG'; im.save()
print("RESULT", {"texel_ciocche": int(M.sum()), "quota": round(float(M.mean()), 4)})
