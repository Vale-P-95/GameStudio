"""Anguana: base color verso il canone, dopo il bake (bestiario-note-interne.md, riferimento 818c3130).

1. gambe sotto l'orlo della veste: la pelle diventa pelo bruno di capra a ciocche verticali fino agli zoccoli, con il
   ciuffo al nodello piu' scuro (zoccoli di capra, non piedi);
2. cintura intrecciata: l'arancione della base va all'ocra #C9A961, conservando trama e nodo (luminosita' della base);
3. veste di lino #D8D2BE: le macchie scure dell'orlo dimezzate (nessuna macchia, il lino resta grezzo).
Riscrive T_Anguana_BC.png; salva la .blend con --save.

Uso: blender -b anguana.blend --python 01_zoccoli_cintura.py -- [--orlo 0.255] [--save anguana.blend]
"""
import bpy, sys, os, json, argparse
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _texel3d import texel_positions, hsv, noise3, dilate_into

ap = argparse.ArgumentParser(); ap.add_argument("--obj", default="anguana"); ap.add_argument("--save")
ap.add_argument("--orlo", type=float, default=0.255, help="quota dell'orlo della veste (m)")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
ob = bpy.data.objects[a.obj]
img = next(n.image for n in ob.active_material.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image and "_BC" in n.image.name)
W, H = img.size; px = np.array(img.pixels[:], np.float32).reshape(H, W, 4); rgb = px[..., :3].copy()
pos = texel_positions(ob, W, H); ok = ~np.isnan(pos[..., 0])
X, Y, Z = (np.nan_to_num(pos[..., i], nan=-9) for i in range(3))
hue, sat, val = hsv(rgb); lum = rgb @ np.array([0.3, 0.59, 0.11], np.float32); info = {}
def sm(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)

# 1. gambe di capra
skin = ok & (Z < a.orlo) & (hue > 0.0) & (hue < 0.12) & (sat > 0.12) & (val > 0.32)
lo = pos[skin]; info["pelle_gambe"] = int(skin.sum())
if skin.any(): info["pelle_quote"] = [round(float(lo[:, 2].min()), 3), round(float(lo[:, 2].max()), 3)]
strand = 0.5 + 0.5 * np.sin(260 * X + 9 * np.sin(23 * Z) + 4 * np.sin(61 * Y)) * np.sin(190 * Y + 7 * np.sin(31 * Z))
nz = noise3(pos, 0.01, 3)
dark, light = np.array([0.2, 0.13, 0.09]), np.array([0.4, 0.28, 0.2])
t = np.clip(0.25 + 0.5 * strand * nz + 0.35 * (lum - 0.5), 0, 1)
fur = dark + (light - dark) * t[..., None]
zh = float(lo[:, 2].min()) if skin.any() else 0.1
fur = fur * (1 - 0.3 * sm((zh + 0.05 - Z) / 0.05))[..., None]                       # ciuffo al nodello piu' scuro
rgb = np.where(skin[..., None], fur, rgb)

# 2. cintura ocra #C9A961
belt = ok & (Z > 0.6) & (Z < 1.15) & (np.abs(X) < 0.3) & (hue > 0.05) & (hue < 0.13) & (sat > 0.5) & (val > 0.45)
bp = pos[belt]; info["cintura"] = int(belt.sum())
if belt.any(): info["cintura_quote"] = [round(float(bp[:, 2].min()), 3), round(float(bp[:, 2].max()), 3)]
tgt = np.array([201, 169, 97], np.float32) / 255; tl = float(tgt @ np.array([0.3, 0.59, 0.11]))
lb = float(np.median(lum[belt])) if belt.any() else 0.5
Lb = tl * (1 + 0.9 * (lum - lb) / max(lb, 1e-3))                                    # trama e nodo restano
rgb = np.where(belt[..., None], np.clip(Lb[..., None] * (tgt / tl)[None, None], 0, 1), rgb)

# 3. macchie dell'orlo dimezzate
linen = np.array([216, 210, 190], np.float32) / 255
dress = ok & (Z > a.orlo - 0.03) & (Z < 0.75) & (sat < 0.35) & ~belt
ld = float(np.median(lum[dress & (Z > 0.55)])) if dress.any() else 0.75
stain = dress & (lum < ld * 0.92)
w = np.clip((ld - lum) / ld, 0, 1) * 0.5
lift = rgb + (linen * (lum / max(ld, 1e-3))[..., None] * 0 + linen - rgb) * w[..., None]
rgb = np.where(stain[..., None], lift, rgb); info["texel_macchie"] = int(stain.sum())

rgb = dilate_into(rgb, skin | belt | stain, ok)
px[..., :3] = rgb; img.pixels.foreach_set(px.ravel()); img.save()
if a.save: bpy.ops.wm.save_mainfile(filepath=a.save)
print("RESULT " + json.dumps(info))
