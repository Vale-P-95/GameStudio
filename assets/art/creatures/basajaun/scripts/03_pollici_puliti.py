"""Basajaun: toglie la macchia scura lucida sulla punta dei pollici (difetto della texture della base Higgsfield, sembra
un occhio). Nelle due zone delle mani cerca i texel molto scuri e li ridipinge col colore mediano della pelle intorno,
con un bordo sfumato. Si lancia dopo il bake (scrive T_Basajaun_BC.png).

Uso: blender -b basajaun.blend --python 03_pollici_puliti.py -- [--lum 0.18]
"""
import bpy, sys, json, argparse
import numpy as np

ap = argparse.ArgumentParser(); ap.add_argument("--obj", default="basajaun"); ap.add_argument("--lum", type=float, default=0.18)
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
ob = bpy.data.objects[a.obj]; me = ob.data; mw = ob.matrix_world
img = next(n.image for n in ob.active_material.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image and "_BC" in n.image.name)
W, H = img.size; px = np.array(img.pixels[:], np.float32).reshape(H, W, 4)
co = np.array([mw @ v.co for v in me.vertices]); lo, hi = co.min(0), co.max(0); sz = hi - lo
hand = ((co[:, 0] < lo[0] + 0.2 * sz[0]) | (co[:, 0] > hi[0] - 0.2 * sz[0])) & (co[:, 2] > lo[2] + 0.28 * sz[2]) & (co[:, 2] < lo[2] + 0.5 * sz[2])
luv = np.zeros((len(me.loops), 2)); me.uv_layers.active.data.foreach_get("uv", luv.ravel())
lv = np.array([l.vertex_index for l in me.loops]); uv = luv[hand[lv]]
done = 0
lum = px[..., :3] @ np.array([0.3, 0.59, 0.11])
mask = np.zeros((H, W), bool)
vl = lum[(uv[:, 1] * (H - 1)).astype(int), (uv[:, 0] * (W - 1)).astype(int)]
dark = uv[vl < a.lum]                                          # solo i vertici della mano che cadono sulla macchia
for u, v in dark:
    x, y = int(u * (W - 1)), int(v * (H - 1)); r = 8
    win = lum[max(y - r, 0):y + r, max(x - r, 0):x + r]
    mask[max(y - r, 0):y + r, max(x - r, 0):x + r] |= win < a.lum + 0.1
ys, xs = np.nonzero(mask)
if len(ys):
    from collections import deque
    # colore della pelle: mediana dei texel della mano non scuri
    skin = np.median(np.array([px[int(v * (H - 1)), int(u * (W - 1)), :3] for u, v in uv
                               if lum[int(v * (H - 1)), int(u * (W - 1))] > 0.35]), axis=0)
    for y, x in zip(ys, xs):
        for dy in range(-3, 4):
            for dx in range(-3, 4):
                yy, xx = y + dy, x + dx
                if 0 <= yy < H and 0 <= xx < W:
                    w = max(0.0, 1 - (dx * dx + dy * dy) ** 0.5 / 4)
                    px[yy, xx, :3] = px[yy, xx, :3] * (1 - w) + skin * w
    done = len(ys)
    img.pixels.foreach_set(px.ravel()); img.update(); img.save()
print("RESULT " + json.dumps({"vertici_scuri": int(len(dark)), "texel_scuri_ridipinti": int(done)}))
