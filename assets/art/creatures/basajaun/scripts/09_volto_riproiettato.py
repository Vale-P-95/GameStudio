"""Basajaun: il volto della vista di fronte riproiettato lungo la direzione vera della testa.

La testa della mesh guarda -Y ruotata di circa 35 gradi attorno a Z, mentre la vista di fronte del concept e' stata
proiettata lungo -Y: naso, occhi e bocca dipinti cadevano accanto a quelli modellati (il naso dipinto sulla guancia,
capelli dipinti su meta' viso). Qui la vista di fronte si riproietta lungo --yaw, con una mappa che fa coincidere gli
occhi, il naso e la bocca del concept con quelli modellati (lineare a tratti in verticale, scala unica in orizzontale).
Solo i texel visibili dalla direzione del viso, dentro un'ellisse attorno al volto con bordo sfumato.

Punti di riferimento: --geo in coordinate (u, z) della testa (u = laterale lungo l'asse ruotato, m), --img in pixel
della vista di fronte; nell'ordine occhio sinistro dell'immagine, occhio destro, punta del naso, centro della bocca.

Uso: blender -b basajaun.blend --python 09_volto_riproiettato.py -- --view front_rgba.png --yaw 35
     --geo "u,z;u,z;u,z;u,z" --img "x,y;x,y;x,y;x,y" --ellisse "uc,zc,ru,rz" --bc textures/T_Basajaun_BC.png
"""
import bpy, sys, os, argparse, math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _texel3d import texel_positions
ap = argparse.ArgumentParser(); ap.add_argument("--obj", default="basajaun"); ap.add_argument("--view", required=True)
ap.add_argument("--yaw", type=float, required=True); ap.add_argument("--geo", required=True); ap.add_argument("--img", required=True)
ap.add_argument("--ellisse", required=True); ap.add_argument("--sfuma", type=float, default=0.25); ap.add_argument("--bc", required=True)
ap.add_argument("--res", type=int, default=4096)
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
G = np.array([[float(v) for v in p.split(",")] for p in a.geo.split(";")]); I = np.array([[float(v) for v in p.split(",")] for p in a.img.split(";")])
uc, zc, ru, rz = [float(v) for v in a.ellisse.split(",")]
yaw = math.radians(a.yaw); R = np.array([math.cos(yaw), math.sin(yaw), 0.0]); F = Vector((math.sin(yaw), -math.cos(yaw), 0.0))
# orizzontale: scala unica dagli occhi, centrata fra gli occhi
s = (I[1, 0] - I[0, 0]) / (G[1, 0] - G[0, 0]); gu0 = G[:2, 0].mean(); iu0 = I[:2, 0].mean()
# verticale: lineare a tratti per occhi (media), naso, bocca; fuori, la pendenza media
gz = np.array([G[:2, 1].mean(), G[2, 1], G[3, 1]]); iy = np.array([I[:2, 1].mean(), I[2, 1], I[3, 1]])
sv = (iy[2] - iy[0]) / (gz[2] - gz[0])                                   # px per metro (negativo: z sale, y scende)
def map_y(z):
    o = np.interp(-z, -gz, iy)                                             # gz decrescente
    o = np.where(z > gz[0], iy[0] + (z - gz[0]) * sv, o); o = np.where(z < gz[2], iy[2] + (z - gz[2]) * sv, o); return o
vim = bpy.data.images.load(bpy.path.abspath(a.view)); VW, VH = vim.size
V = np.array(vim.pixels[:], np.float32).reshape(VH, VW, 4)[::-1]          # riga 0 in alto
bim = bpy.data.images.load(bpy.path.abspath(a.bc), check_existing=False); W, H = bim.size
bc = np.array(bim.pixels[:], np.float32).reshape(H, W, 4)
ob = bpy.data.objects[a.obj]; N = a.res; k = W // N
pos = texel_positions(ob, N, N)                                           # riga 0 = v 0 (in basso), come i pixel di Blender
u = pos @ R; z = pos[..., 2]
e = ((u - uc) / ru) ** 2 + ((z - zc) / rz) ** 2
cand = (e < 1.0) & ~np.isnan(z)
mw = ob.matrix_world; bvh = BVHTree.FromPolygons([mw @ v.co for v in ob.data.vertices], [tuple(p.vertices) for p in ob.data.polygons])
ys, xs = np.nonzero(cand); w = np.zeros((N, N), np.float32)
for y, x in zip(ys, xs):
    p = Vector(pos[y, x].tolist()); loc, nrm, fi, d0 = bvh.find_nearest(p)
    if nrm is None: continue
    c = nrm.dot(F)
    if c < 0.0: continue
    if bvh.ray_cast(p + F * 0.004, F, 1.0)[0] is not None: continue       # coperto da altro verso il viso
    edge = min(1.0, (1.0 - e[y, x]) / a.sfuma)
    w[y, x] = edge * min(1.0, c / 0.12)
px = iu0 + (u - gu0) * s; py = map_y(z)
ok = (w > 0) & (px >= 0) & (px < VW - 1) & (py >= 0) & (py < VH - 1)
yy, xx = np.nonzero(ok); fx = px[yy, xx]; fy = py[yy, xx]; x0 = np.floor(fx).astype(int); y0 = np.floor(fy).astype(int); tx = (fx - x0)[:, None]; ty = (fy - y0)[:, None]
col = (V[y0, x0] * (1 - tx) * (1 - ty) + V[y0, x0 + 1] * tx * (1 - ty) + V[y0 + 1, x0] * (1 - tx) * ty + V[y0 + 1, x0 + 1] * tx * ty)
ww = w[yy, xx] * col[:, 3]                                                # fuori sagoma (alfa 0) non conta
for dy in range(k):
    for dx in range(k):
        Y = yy * k + dy; X = xx * k + dx
        bc[Y, X, :3] = bc[Y, X, :3] * (1 - ww[:, None]) + col[:, :3] * ww[:, None]
bim.pixels.foreach_set(bc.ravel()); bim.filepath_raw = bpy.path.abspath(a.bc); bim.file_format = 'PNG'; bim.save()
print("RESULT", {"texel_volto": int(ok.sum()), "peso_medio": round(float(ww.mean()), 3), "scala_px_m": round(s, 1)})
