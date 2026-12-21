"""Rusalka: nel riquadro del viso la base color viene dalla sola vista di fronte.

Nei profili della tavola il viso non registra sulla mesh (i capelli allungano la sagoma all'indietro e la faccia Hunyuan
sta piu' avanti del disegno): la proiezione laterale dipinge un secondo profilo sulla guancia e sui capelli. Nel
riquadro (|x - cx| < --volto-x, z tra --volto-z, davanti a y < --volto-y) si usa la proiezione della vista di fronte
(--fronte, power basso), con bordo morbido di --bordo m. Fuori resta --proiezione (due passate: fianchi poi fronte/retro).

Uso: blender -b rusalka.blend --python 02_volto_dal_fronte.py -- --proiezione p.png --fronte f.png --out textures/T_Rusalka_BC.png
"""
import bpy, sys, os, argparse
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _texel3d import texel_positions
ap = argparse.ArgumentParser(); ap.add_argument("--obj", default="rusalka"); ap.add_argument("--proiezione", required=True)
ap.add_argument("--fronte", required=True); ap.add_argument("--out", required=True); ap.add_argument("--cx", type=float, default=-0.0085)
ap.add_argument("--volto-x", type=float, default=0.075); ap.add_argument("--volto-z", default="1.35,1.53")
ap.add_argument("--volto-y", type=float, default=-0.12); ap.add_argument("--bordo", type=float, default=0.02)
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
def load(p):
    im = bpy.data.images.load(bpy.path.abspath(p), check_existing=False); W, H = im.size
    return im, np.array(im.pixels[:], np.float32).reshape(H, W, 4)
im, pr = load(a.proiezione); _, fr = load(a.fronte); H, W = pr.shape[:2]
ob = bpy.data.objects[a.obj]; N = 1024
pos = texel_positions(ob, N, N); pos = np.repeat(np.repeat(pos, W // N, 0), W // N, 1); P = np.nan_to_num(pos, nan=-9)
z0, z1 = [float(v) for v in a.volto_z.split(",")]
dx = a.volto_x - np.abs(P[..., 0] - a.cx); dz = np.minimum(P[..., 2] - z0, z1 - P[..., 2]); dy = a.volto_y - P[..., 1]
w = np.clip(np.minimum(np.minimum(dx, dz), dy) / a.bordo, 0, 1)[..., None]
pr[..., :3] = pr[..., :3] * (1 - w) + fr[..., :3] * w
im.pixels.foreach_set(pr.ravel()); im.filepath_raw = bpy.path.abspath(a.out); im.file_format = 'PNG'; im.save()
print("RESULT", {"texel_volto_dal_fronte": int((w[..., 0] > 0.5).sum())})
