"""Kelpie: base color verso il canone, dopo il bake (bestiario-note-interne.md, riferimento 711ce6d2).

1. mantello: il bianco della base diventa grigio pomellato (rete grigio scuro con macchie tonde chiare, rumore 3D), piu'
   scuro dalle ginocchia in giu' fino agli zoccoli;
2. via le macchie rosse sul petto e sulle spalle;
3. criniera e coda: le alghe vanno al verde scuro #3F5A3A alla loro luminosita', con i riflessi gialli smorzati
   (lucide ma senza gocce), le vescicole restano appena piu' chiare.
Riscrive T_Kelpie_BC.png; salva la .blend con --save.

Uso: blender -b kelpie.blend --python 02_mantello_alghe.py -- [--save kelpie.blend]
"""
import bpy, sys, os, json, argparse
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _texel3d import texel_positions, hsv, noise3, dilate_into

ap = argparse.ArgumentParser(); ap.add_argument("--obj", default="kelpie"); ap.add_argument("--save")
ap.add_argument("--grigio", type=float, default=0.5, help="luminosita' media del mantello (sRGB)")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
ob = bpy.data.objects[a.obj]
img = next(n.image for n in ob.active_material.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image and "_BC" in n.image.name)
W, H = img.size; px = np.array(img.pixels[:], np.float32).reshape(H, W, 4); rgb = px[..., :3].copy()
pos = texel_positions(ob, W, H); ok = ~np.isnan(pos[..., 0]); Z = np.nan_to_num(pos[..., 2], nan=-9)
hue, sat, val = hsv(rgb); lum = rgb @ np.array([0.3, 0.59, 0.11], np.float32); info = {}
def sm(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)

# 1. mantello grigio pomellato
coat = ok & (sat < 0.16) & (lum > 0.3)
n1 = noise3(pos, 0.032, 1); n2 = noise3(pos, 0.012, 2)
spots = sm((n1 + 0.4 * n2 - 0.72) / 0.22)                          # macchie tonde chiare, piccole e morbide
lc = np.where(coat, lum, np.nan); lm = float(np.nanmedian(lc))
base = a.grigio * (0.5 + 0.5 * lum / max(lm, 1e-3))                # conserva le pieghe cotte
Y = np.nan_to_num(pos[..., 1], nan=9); head = sm((np.nanmin(pos[..., 1]) + 0.55 - Y) / 0.15)   # testa: muso liscio
L = base * (0.9 + (0.22 * spots - 0.06 * n2) * (1 - 0.8 * head))
zk = 0.5                                                           # ginocchia, m
L = L * (1 - 0.45 * sm((zk - Z) / 0.25))                           # gambe piu' scure in basso
new = np.stack([L * 0.98, L * 1.0, L * 1.04], -1)                  # grigio appena freddo
rgb = np.where(coat[..., None], np.clip(new, 0, 1), rgb); info["texel_mantello"] = int(coat.sum())

# 2. macchie rosse
red = ok & ((hue < 0.04) | (hue > 0.95)) & (sat > 0.3) & (Z > 0.6)
rgb[red] = np.clip(np.stack([L[red] * 0.98, L[red], L[red] * 1.04], -1), 0, 1); info["texel_rossi"] = int(red.sum())

# 3. alghe verso #3F5A3A
alga = ok & (hue > 0.12) & (hue < 0.45) & (sat > 0.25)
tgt = np.array([63, 90, 58], np.float32) / 255; tl = float(tgt @ np.array([0.3, 0.59, 0.11]))
la = np.where(alga, lum, np.nan); lam = float(np.nanmedian(la))
La = 0.75 * tl * (1 + 0.6 * (lum - lam) / max(lam, 1e-3)); La = np.minimum(La, tl * 1.3)   # riflessi smorzati
na = np.clip(La[..., None] * (0.85 * tgt / tl + 0.15)[None, None], 0, 1)    # un po' meno saturo
rgb = np.where(alga[..., None], 0.2 * rgb + 0.8 * na, rgb); info["texel_alghe"] = int(alga.sum())

edited = coat | red | alga
rgb = dilate_into(rgb, edited, ok)
px[..., :3] = rgb; img.pixels.foreach_set(px.ravel()); img.save()
if a.save: bpy.ops.wm.save_mainfile(filepath=a.save)
print("RESULT " + json.dumps(info))
