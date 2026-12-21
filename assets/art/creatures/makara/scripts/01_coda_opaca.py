"""Makara: ventaglio della coda opaco (scheda: penne-pinna piene, niente lucido). Nella roughness i texel della coda
(y > --y m, oltre la fine del corpo) salgono almeno a --r, con passaggio morbido di --bordo m.

Uso: blender -b makara.blend --python 01_coda_opaca.py -- --rough textures/T_Makara_R.png
"""
import bpy, sys, os, argparse
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _texel3d import texel_positions
ap = argparse.ArgumentParser(); ap.add_argument("--obj", default="makara"); ap.add_argument("--rough", required=True)
ap.add_argument("--y", type=float, default=1.80); ap.add_argument("--r", type=float, default=0.92); ap.add_argument("--bordo", type=float, default=0.15)
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
im = bpy.data.images.load(bpy.path.abspath(a.rough), check_existing=False); W, H = im.size
px = np.array(im.pixels[:], np.float32).reshape(H, W, 4)
pos = texel_positions(bpy.data.objects[a.obj], 1024, 1024); pos = np.repeat(np.repeat(pos, W // 1024, 0), W // 1024, 1)
w = np.clip((np.nan_to_num(pos[..., 1], nan=-9) - a.y) / a.bordo, 0, 1)[..., None]
px[..., :3] = px[..., :3] * (1 - w) + np.maximum(px[..., :3], a.r) * w
im.pixels.foreach_set(px.ravel()); im.filepath_raw = bpy.path.abspath(a.rough); im.file_format = 'PNG'; im.save()
print("RESULT", {"texel_coda": int((w[..., 0] > 0.5).sum()), "roughness_media_coda": float(px[..., 0][w[..., 0] > 0.5].mean())})
