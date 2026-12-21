"""Bacile del fuoco: tra i ciocchi, dove la proiezione lascia il grigio chiaro del fondo di pietra, brace scura.

Il fondo del bacile si vede tra i ciocchi; nelle viste e' nero di brace, la base color cotta da Hunyuan e' grigio
chiaro e nessuna vista lo copre del tutto. Qui i texel dentro la conca (raggio < --r-int x raggio esterno, quota tra
--z0 e --z1 in frazioni dell'altezza) e poco saturi diventano brace (#2A1E18, con la luminanza originale come
dettaglio). I ciocchi (saturi, rosso-bruni) restano.

Uso: blender -b cedar_fire_basin.blend --python bacile_brace_tra_i_ciocchi.py -- --bc textures/T_CedarFireBasin_BC.png --save
"""
import bpy, sys, os, argparse
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _texel3d import texel_positions, hsv
ap = argparse.ArgumentParser(); ap.add_argument("--obj", default="cedar_fire_basin"); ap.add_argument("--bc", required=True)
ap.add_argument("--r-int", type=float, default=0.72); ap.add_argument("--z0", type=float, default=0.35); ap.add_argument("--z1", type=float, default=0.92)
ap.add_argument("--save", action="store_true")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
ob = bpy.data.objects[a.obj]; im = bpy.data.images.load(bpy.path.abspath(a.bc), check_existing=False); W, H = im.size
px = np.array(im.pixels[:], np.float32).reshape(H, W, 4)
N = 1024; pos = texel_positions(ob, N, N); pos = np.repeat(np.repeat(pos, W // N, 0), W // N, 1)
co = np.array([ob.matrix_world @ v.co for v in ob.data.vertices]); R = np.hypot(co[:, 0], co[:, 1]).max(); Z = co[:, 2].max()
r = np.hypot(pos[..., 0], pos[..., 1]); z = pos[..., 2]
h, s, v = hsv(px[..., :3])
m = (r < a.r_int * R) & (z > a.z0 * Z) & (z < a.z1 * Z) & (s < 0.28) & ~np.isnan(z)
char = np.array([0x2A, 0x1E, 0x18]) / 255; lum = px[..., :3].mean(-1)
px[m, :3] = char * np.clip(0.6 + 0.8 * lum[m, None], 0.5, 1.4)
im.pixels.foreach_set(px.ravel()); im.filepath_raw = bpy.path.abspath(a.bc); im.file_format = 'PNG'; im.save()
print("RESULT", {"texel_brace": int(m.sum())})
