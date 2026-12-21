"""Rusalka: via le macchie scure sotto e accanto agli occhi e sulle guance, che si vedevano di profilo.

Le viste di lato del concept, proiettate sul viso, hanno steso ombre e ciocche scure su tempie, zigomi e guance: di
profilo il volto sembrava grigio e sporco. Sui texel della pelle del viso (davanti a --y-max, entro il riquadro
--volto; pelle = poco satura e chiara, i capelli verdi restano), quelli piu' scuri della pelle attorno di oltre
--soglia (in proporzione) si riempiono dai vicini puliti, poi si fondono al 85% per tenere un'ombra lieve. Restano
le ciglia e la piega delle palpebre (un'ellisse di --ciglia m attorno a ogni occhio) e le sopracciglia: si
lavora solo sotto e accanto agli occhi e sulle guance.
Uso: blender -b rusalka.blend --python 03_profilo_pulito.py -- --bc textures/T_Rusalka_BC.png
"""
import bpy, sys, os, argparse
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _texel3d import texel_positions, hsv
ap = argparse.ArgumentParser(); ap.add_argument("--obj", default="rusalka"); ap.add_argument("--bc", required=True)
ap.add_argument("--volto", default="-0.11,0.10,1.36,1.52"); ap.add_argument("--y-max", type=float, default=-0.09)
ap.add_argument("--occhi", default="0.037,1.442;-0.054,1.441"); ap.add_argument("--ciglia", default="0.024,0.012")
ap.add_argument("--soglia", type=float, default=0.12); ap.add_argument("--forza", type=float, default=0.85)
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
im = bpy.data.images.load(bpy.path.abspath(a.bc), check_existing=False); W, H = im.size
px = np.array(im.pixels[:], np.float32).reshape(H, W, 4); rgb = px[..., :3]
ob = bpy.data.objects[a.obj]; pos = texel_positions(ob, W, H); ok = ~np.isnan(pos[..., 0])
X, Y, Z = [np.nan_to_num(pos[..., i], nan=9) for i in range(3)]
x0, x1, z0, z1 = [float(v) for v in a.volto.split(",")]
face = ok & (X > x0) & (X < x1) & (Z > z0) & (Z < z1) & (Y < a.y_max)
hue, sat, val = hsv(rgb); L = rgb @ np.array([0.2126, 0.7152, 0.0722], np.float32)
hair = (sat > 0.12) & (hue > 0.2) & (hue < 0.5)
skin = face & ~hair
ref = float(np.median(L[skin & (L > np.percentile(L[skin], 40))]))
cx, cz = [float(v) for v in a.ciglia.split(",")]
lash = np.zeros((H, W), bool)
for e in a.occhi.split(";"):
    ex, ez = [float(v) for v in e.split(",")]; lash |= ((X - ex) / cx) ** 2 + ((Z - ez) / cz) ** 2 < 1
zona = np.zeros((H, W), bool)                                             # sotto e accanto agli occhi, guance
for e in a.occhi.split(";"):
    ex, ez = [float(v) for v in e.split(",")]; out_x = np.sign(ex - (x0 + x1) / 2)
    dx = (X - ex) * out_x                                                  # positivo verso la tempia
    zona |= (dx > -0.03) & (dx < 0.06) & (Z > ez - 0.055) & (Z < ez + 0.004)
    zona |= (dx > 0.022) & (dx < 0.06) & (Z >= ez + 0.004) & (Z < ez + 0.02)   # accanto all'occhio, verso la tempia
dark = skin & zona & (L < ref * (1 - a.soglia)) & ~lash
know = skin & ~dark
out = rgb.copy(); fill = know.copy(); todo = dark.copy()
for _ in range(300):
    acc = np.zeros_like(out); cnt = np.zeros((H, W), np.float32)
    for ax in (0, 1):
        for s in (-1, 1):
            f = np.roll(fill, s, ax); acc += np.roll(out, s, ax) * f[..., None]; cnt += f
    g = todo & (cnt > 0); out[g] = acc[g] / cnt[g, None]; fill |= g; todo &= ~g
    if not todo.any(): break
done = dark & fill
# bordo morbido: i texel scuri appena sotto soglia si avvicinano un po'
soft = skin & zona & ~dark & ~lash & (L < ref * (1 - a.soglia * 0.5))
rgb[done] = rgb[done] * (1 - a.forza) + out[done] * a.forza
rgb[soft] = rgb[soft] * 0.6 + (rgb[soft] * (ref / np.maximum(L[soft], 1e-3))[:, None]) * 0.4
px[..., :3] = np.clip(rgb, 0, 1); im.pixels.foreach_set(px.ravel()); im.filepath_raw = bpy.path.abspath(a.bc); im.file_format = 'PNG'; im.save()
print("RESULT", {"texel_macchie": int(done.sum()), "texel_sfumati": int(soft.sum()), "luce_pelle": round(ref, 3)})
