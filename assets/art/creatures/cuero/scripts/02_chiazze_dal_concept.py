"""Cuero: mantello a chiazze come nella vista dall'alto della tavola (la base Hunyuan l'aveva fatto quasi tutto bruno).

La vista dall'alto si adatta al modello con una deformazione morbida guidata da punti corrispondenti (coda, incavi, lobi,
artigli, occhi), poi il suo colore va sui soli texel del dorso visti dall'alto. Restano della base: il bordo con gli
artigli, gli occhi con le palpebre, il muso arricciato e tutto il ventre. Il pelo fine della base si somma al colore nuovo.

Uso: blender -b cuero.blend --python 02_chiazze_dal_concept.py -- cuero_vista_alto.jpg textures/T_Cuero_BC.png
"""
import os, sys
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy.interpolate import RBFInterpolator
from scipy.ndimage import binary_opening, distance_transform_edt, gaussian_filter, map_coordinates
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _texel3d import texel_positions
vista, bcf = sys.argv[-2:]; ob = bpy.data.objects['cuero']; S = 900 / 3.2      # pixel per metro nella vista dall'alto (900 px)

# punti corrispondenti: (modello, vista), in pixel su una tela di 900
PT = [((434, 30), (424, 118)), ((130, 437), (243, 440)), ((770, 437), (648, 430)), ((70, 360), (118, 350)), ((825, 360), (780, 355)),
      ((222, 185), (245, 237)), ((678, 185), (653, 240)), ((345, 150), (380, 195)), ((540, 150), (525, 190)), ((97, 500), (163, 510)),
      ((805, 500), (725, 510)), ((190, 660), (230, 635)), ((720, 640), (655, 635)), ((330, 770), (355, 720)), ((575, 745), (535, 715)),
      ((400, 835), (410, 770)), ((520, 840), (520, 740)), ((387, 547), (400, 512)), ((509, 547), (497, 512)), ((377, 612), (392, 567)),
      ((521, 612), (504, 568)), ((448, 250), (445, 300))]
OCCHI = [p for p, _ in PT[17:21]]
warp = RBFInterpolator(np.array([p for p, _ in PT], float), np.array([q for _, q in PT], float), kernel='thin_plate_spline', smoothing=20)

# profondita' e sagoma del modello dall'alto
bv = BVHTree.FromPolygons([ob.matrix_world @ v.co for v in ob.data.vertices], [p.vertices[:] for p in ob.data.polygons])
Z = np.full((900, 900), -9.0, np.float32)
for r in range(900):
    for c in range(900):
        h = bv.ray_cast(Vector(((c + .5 - 450) / S, (450 - r - .5) / S, 5)), Vector((0, 0, -1)))[0]
        if h: Z[r, c] = h.z
yy, xx = np.mgrid[-24:25, -24:25]; dist = distance_transform_edt(binary_opening(Z > .12, xx ** 2 + yy ** 2 <= 24 ** 2))   # senza artigli
ss = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
R, C = np.mgrid[0:900, 0:900]; peso = ss((dist - 26) / 26) * ss((715 - R) / 60)
for x, y in OCCHI: peso *= ss((np.hypot(C - x, R - y) - 46) / 26)
peso *= 1 - ss((95 - np.hypot((C - 448) * .75, R - 580)) / 30) * .85      # fronte tra gli occhi: bruno della base

im = bpy.data.images.load(os.path.abspath(vista)); vw, vh = im.size
V = np.array(im.pixels[:], np.float32).reshape(vh, vw, 4)[::-1, :, :3]
b = bpy.data.images.load(os.path.abspath(bcf), check_existing=False); W, H = b.size; px = np.array(b.pixels[:], np.float32).reshape(H, W, 4)
pos = texel_positions(ob, W, H); ok = ~np.isnan(pos[..., 0]); r, c = np.nonzero(ok); p = pos[r, c]
mx, my = 450 + p[:, 0] * S, 450 - p[:, 1] * S
camp = lambda a, y, x, o=1: map_coordinates(a, [y - .5, x - .5], order=o, mode='nearest')
s = (camp(Z, my, mx) - p[:, 2] < .025) * camp(peso.astype(np.float32), my, mx); k = s > .002
r, c, mx, my, s = r[k], c[k], mx[k], my[k], s[k]
# deformazione valutata su una griglia e interpolata sui texel
g = np.arange(0, 901, 10.0); G = np.stack(np.meshgrid(g, g), -1).reshape(-1, 2); D = warp(G).reshape(len(g), len(g), 2)
u, v = [map_coordinates(D[..., i], [my / 10, mx / 10], order=3, mode='nearest') for i in (0, 1)]
col = np.stack([camp(V[..., i], v * vh / 900, u * vw / 900, 3) for i in range(3)], -1)
old = px[r, c, :3]; lum = lambda q: q @ np.array([.3, .59, .11], np.float32)
# stesso bruno della base: la mediana delle zone scure della vista va su quella del modello
bruno_v = np.median(col[lum(col) < np.percentile(lum(col), 40)], 0); bruno_m = np.median(old[lum(old) < np.percentile(lum(old), 40)], 0)
col = col * (bruno_m / bruno_v) ** .7
det = lum(px[..., :3]); den = gaussian_filter(ok.astype(np.float32), 7); fine = det / np.maximum(gaussian_filter(det * ok, 7) / np.maximum(den, 1e-3), 1e-3)
verde = old[:, 1] > old[:, 0] * 1.05                                     # lenticchie grandi della base: niente dettaglio, spariscono
f = np.where(verde, 1, np.clip(fine[r, c], .85, 1.15))
px[r, c, :3] = old * (1 - s[:, None]) + np.clip(col * f[:, None], 0, 1) * s[:, None]
fuori = ~ok; pieno = ok.copy()                                             # margine delle isole
for _ in range(8):
    for ax, d in ((0, 1), (0, -1), (1, 1), (1, -1)):
        q = np.roll(pieno, d, ax) & ~pieno; px[q, :3] = np.roll(px[..., :3], d, ax)[q]; pieno |= q
b.pixels.foreach_set(px.ravel()); b.filepath_raw = os.path.abspath(bcf); b.file_format = 'PNG'; b.save()
print("RESULT texel del mantello", len(r), "bruno", bruno_v.round(3), "->", bruno_m.round(3))
