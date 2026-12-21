"""Homo salvadego, volto: ciocche davanti alla faccia color capelli e clava che tiene il suo colore.

Dopo la riproiezione in due passate (fianchi con --power 6, poi fronte e retro sopra), sulla testa:
0. volto: nel riquadro del viso (|x| < --volto-x, z tra --volto-z, davanti a y < --volto-y) i profili della tavola non
   registrano sulla mesh (la faccia Hunyuan sporge piu' del disegno): il naso prendeva occhio e guancia dalla vista di
   lato e sembrava gonfio e sbavato. Li' si usa la proiezione della sola vista di fronte (--fronte, power basso, cosi'
   copre anche i lati del naso), con un bordo morbido di --bordo m;
1. ciocche: un texel della testa (sopra --z-testa, frazione dell'altezza) rivolto in avanti, da cui un raggio verso
   l'interno (+Y) incontra di nuovo la mesh entro --strato m, sta su uno strato davanti a un'altra superficie: una
   ciocca (o un sopracciglio) davanti alla fronte o alla guancia, su cui la vista di fronte ha steso la pelle. Torna
   il colore della base Hunyuan, che sa che li' ci sono capelli. La pelle vera ha dietro solo l'interno della testa.
   Lo stesso per le facce di lato nella meta' anteriore della testa (raggio verso il centro): ciocche sulla guancia;
2. clava: i texel delle sue isole UV (la clava e' un oggetto a parte e la proiezione corre sul corpo) riprendono la
   base color precedente (--precedente);
3. croma ridotta del 12% verso il grigio, come nella prima consegna (il render era piu' saturo della vista).

Uso: blender -b homo_salvadego.blend --python 02_volto_ciocche_e_clava.py -- --base bake.png --proiezione proj.png
     --precedente T_vecchia.png --out textures/T_Homo_Salvadego_BC.png
"""
import bpy, sys, os, argparse
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _texel3d import texel_positions, hsv
ap = argparse.ArgumentParser(); ap.add_argument("--obj", default="homo_salvadego"); ap.add_argument("--base", required=True)
ap.add_argument("--proiezione", required=True); ap.add_argument("--precedente", required=True); ap.add_argument("--out", required=True)
ap.add_argument("--fronte"); ap.add_argument("--volto-x", type=float, default=0.10)
ap.add_argument("--volto-z", default="1.78,2.02"); ap.add_argument("--volto-y", type=float, default=-0.09); ap.add_argument("--bordo", type=float, default=0.025)
ap.add_argument("--z-testa", type=float, default=0.84); ap.add_argument("--strato", type=float, default=0.10); ap.add_argument("--croma", type=float, default=0.88)
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
def load(p):
    im = bpy.data.images.load(bpy.path.abspath(p), check_existing=False); W, H = im.size
    return im, np.array(im.pixels[:], np.float32).reshape(H, W, 4)
_, base = load(a.base); im, pr = load(a.proiezione); _, prev = load(a.precedente); H, W = pr.shape[:2]
ob = bpy.data.objects[a.obj]; N = 1024
pos = texel_positions(ob, N, N); pos = np.repeat(np.repeat(pos, W // N, 0), W // N, 1)
Z = max((ob.matrix_world @ v.co).z for v in ob.data.vertices)
if a.fronte:
    _, fr = load(a.fronte); z0, z1 = [float(v) for v in a.volto_z.split(",")]; P = np.nan_to_num(pos, nan=-9)
    dx = a.volto_x - np.abs(P[..., 0]); dz = np.minimum(P[..., 2] - z0, z1 - P[..., 2]); dy = a.volto_y - P[..., 1]
    wv = np.clip(np.minimum(np.minimum(dx, dz), dy) / a.bordo, 0, 1)[..., None]
    pr[..., :3] = pr[..., :3] * (1 - wv) + fr[..., :3] * wv; nvolto = int((wv[..., 0] > 0.5).sum())
else:
    nvolto = 0
from mathutils import Vector
from mathutils.bvhtree import BVHTree
mw = ob.matrix_world; bvh = BVHTree.FromPolygons([mw @ v.co for v in ob.data.vertices], [tuple(p.vertices) for p in ob.data.polygons])
cand = (pos[..., 2] > a.z_testa * Z) & ~np.isnan(pos[..., 2])
ys, xs = np.nonzero(cand[::2, ::2]); ys, xs = ys * 2, xs * 2               # un texel su quattro, poi si allarga
m = np.zeros((H, W), bool)
for y, x in zip(ys, xs):
    p = Vector(pos[y, x].tolist())
    loc, nrm, fi, d0 = bvh.find_nearest(p)
    if nrm is None: continue
    if nrm.y < -0.25: d = Vector((0, 1, 0))                                 # rivolta in avanti: si guarda dietro (+Y)
    elif abs(nrm.x) > 0.5 and p.y < 0.02: d = Vector((-1 if p.x > 0 else 1, 0, 0))   # di lato, meta' anteriore: verso il centro
    else: continue
    hit = bvh.ray_cast(p + d * 0.004, d, a.strato)
    if hit[0] is not None: m[y:y + 2, x:x + 2] = True
out = pr.copy(); out[m, :3] = base[m, :3]
cl = bpy.data.objects.get(a.obj + "_Clava")
nclava = 0
if cl:
    pc = texel_positions(cl, N, N); pc = np.repeat(np.repeat(pc, W // N, 0), W // N, 1); mc = ~np.isnan(pc[..., 0]) & np.isnan(pos[..., 0])
    out[mc] = prev[mc]; nclava = int(mc.sum())
g = out[..., :3].mean(-1, keepdims=True); out[..., :3] = np.clip(g + (out[..., :3] - g) * a.croma, 0, 1)
im.pixels.foreach_set(out.ravel()); im.filepath_raw = bpy.path.abspath(a.out); im.file_format = 'PNG'; im.save()
print("RESULT", {"texel_volto_dal_fronte": nvolto, "texel_ciocche": int(m.sum()), "texel_clava": nclava})
