"""Atlante 4K del kit case di Hollow Plains: ricompone le superfici Material Maker in un solo foglio e le ricolora
con la palette del concept (mappa di gradiente sulla luminanza). Uso: python make_atlas.py <surfaces_dir> <out_dir>"""
import sys, os
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as ndi
S, OUT = sys.argv[1], sys.argv[2]   # S: cartella con le superfici surface_* e surface_hp_*
rng = np.random.default_rng(7)
def load(n, k): return np.asarray(Image.open(f"{S}/surface_{n}_{k}.png").convert("RGB"), np.float32) / 255
def hexc(h): return np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], np.float32) / 255
def lum(a): return a @ np.array([.3, .59, .11], np.float32)
def norm(l, lo=3, hi=97):
    a, b = np.percentile(l[::4, ::4], [lo, hi]); return np.clip((l - a) / (b - a), 0, 1)
def ramp(t, stops):
    xs = [s[0] for s in stops]; cs = np.stack([hexc(s[1]) for s in stops])
    return np.stack([np.interp(t, xs, cs[:, i]) for i in range(3)], -1).astype(np.float32)
def rs(a, w, h): return np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).resize((w, h), Image.LANCZOS), np.float32) / 255
def cloud(w, h, cell, seed):
    r = np.random.default_rng(seed); g = r.random((h // cell + 3, w // cell + 3)).astype(np.float32)
    z = ndi.zoom(g, cell, order=3)[:h, :w]; return np.clip(z, 0, 1)
A = np.zeros((4096, 4096, 3), np.float32); N = np.zeros_like(A); N[:] = (.5, .5, 1)
WOOD = [(0, "#46332a"), (.3, "#7a5f4a"), (.65, "#a58668"), (1, "#d0b28a")]
STONE = [(0, "#6f584c"), (.35, "#a68f79"), (.7, "#cfb996"), (1, "#eedbb6")]
# --- legno: 8 strisce 2048x256 (fibra lungo U)
ta_, tn_ = load("hp_timber", "albedo"), load("hp_timber", "normal"); pa, pn = load("hp_planks", "albedo"), load("hp_planks", "normal")
def strips(al, no):
    """Trova le fughe scure tra le assi orizzontali e restituisce le strisce."""
    p = ndi.gaussian_filter1d(lum(al).mean(1), 5, mode="wrap"); g = [k for k in range(70, 4026) if p[k] == p[k-70:k+71].min() and p[k] < p.mean() - .3 * p.std()]
    return [(al[u+int((v-u)*.06):v-int((v-u)*.06), :2048], no[u+int((v-u)*.06):v-int((v-u)*.06), :2048]) for u, v in zip(g, g[1:]) if 150 < v - u < 700]
r90 = lambda n: np.stack([n[..., 1], 1 - n[..., 0], n[..., 2]], -1)
ST = strips(ta_, tn_)[:4]; S2 = strips(np.rot90(pa).copy(), r90(np.rot90(pn).copy()))[:8:2]; print("strisce", len(ST), len(S2)); ST = (ST + S2 + ST + S2)[:8]
for i, (al, no) in enumerate(ST):
    t, n = rs(al, 2048, 256), rs(no, 2048, 256); v = norm(lum(t), 1, 99) * .8 + .16 * cloud(2048, 256, 128, i); x, y = (i % 2) * 2048, (i // 2) * 256
    c = ramp(v, WOOD) * .7 + .3 * t; e = np.minimum(np.arange(256), 255 - np.arange(256)) / 14.; c *= np.clip(.66 + .34 * e, 0, 1)[:, None, None]
    A[y:y+256, x:x+2048] = c; N[y:y+256, x:x+2048] = n
# --- pietre: 16 riquadri 512 dalle pietre piu' grandi
sa, sn = load("stone_wall", "albedo"), load("stone_wall", "normal")
L = ndi.gaussian_filter(lum(sa), 5); d = ndi.distance_transform_edt(L > np.percentile(L[::4, ::4], 38))
pk = []; dd = d.copy()
while len(pk) < 16:
    y, x = np.unravel_index(dd.argmax(), dd.shape); r = dd[y, x]
    if min(x, y, 4096-x, 4096-y) > 220: pk.append((x, y, r))
    dd[max(0, y-260):y+260, max(0, x-260):x+260] = 0
print("raggio pietre px", [int(p[2]) for p in pk])
for i, (x, y, r) in enumerate(pk):
    r = int(max(r * .95, 70)); c = rs(sa[y-r:y+r, x-r:x+r], 512, 512); n = rs(sn[y-r:y+r, x-r:x+r], 512, 512)
    v = norm(lum(c), 1, 99); v = .25 + .45 * v + .3 * cloud(512, 512, 128, 40+i)
    a = ramp(np.clip(v, 0, 1), STONE); a = a * .85 + .15 * a.mean((0, 1)) * (1 + .035 * rng.normal(size=3) + .05 * rng.normal())
    X, Y = (i % 8) * 512, 1024 + (i // 8) * 512; A[Y:Y+512, X:X+512] = a; N[Y:Y+512, X:X+512] = n
# --- intonaco 2048x2048: tessuto della tela + macchie larghe e crepe
pl = load("hp_plaster", "albedo")[:2048, :2048]; pn_ = load("hp_plaster", "normal")[:2048, :2048]; A[2048:3072, :2048] = rs(pl, 2048, 1024); N[2048:3072, :2048] = rs(pn_, 2048, 1024)
# --- paglia 2048x1024 (2 m di larghezza, 1 m lungo la falda), un po' smorzata verso il concept
th = load("hp_thatch", "albedo")[:1024, :2048]; g = ramp(norm(lum(th)), [(0, "#6b4f2c"), (.5, "#b08a4c"), (1, "#dcc07e")]); A[3072:, :2048] = .5 * th + .5 * g; N[3072:, :2048] = load("hp_thatch", "normal")[:1024, :2048]
# --- zolla erbosa 2048x1024: paglia ricolorata in verde e oro
t = load("hp_turfroof", "albedo")[:1024, :2048]; m = norm(cloud(2048, 1024, 256, 9))[..., None]
go = ramp(norm(lum(t)), [(0, "#77623a"), (.5, "#b89a55"), (1, "#e2c67c")]); A[2048:3072, 2048:] = t * (1 - .6 * m) + go * .6 * m; N[2048:3072, 2048:] = load("hp_turfroof", "normal")[:1024, :2048]
# --- fila 3072: teste di tronco x2, cotto, vimini | ferro, scuro, erba lama, vetro
ga = load("wood_cut", "albedo")
yy, xx = np.mgrid[0:512, 0:512].astype(np.float32); 
for k in range(2):
    w = cloud(512, 512, 128, 60+k) * 34; rr = np.hypot(xx - 250 - 12*k, yy - 262) + w; ring = .5 + .5 * np.sin(rr / (6.5 + k))
    ray = cloud(512, 512, 32, 70+k); v = .48 + .22 * ring + .22 * ray - np.clip((rr - 215) / 60, 0, .5)
    A[3072:3584, 2048+k*512:2560+k*512] = ramp(np.clip(v, 0, 1), [(0, "#4a3021"), (.35, "#93683f"), (.7, "#c9985f"), (1, "#e8c58a")])
v = cloud(512, 512, 128, 80) * .6 + .4 * norm(ndi.gaussian_filter(rng.random((512, 512)), (2, 30)))
A[3072:3584, 3072:3584] = ramp(v, [(0, "#8a3a20"), (.5, "#bd5a32"), (1, "#dd8250")])
u = np.sin(xx / 512 * 2 * np.pi * 12) * np.sign(np.sin(yy / 512 * 2 * np.pi * 8 + .01)); v = .5 + .35 * u * np.abs(np.sin(yy / 512 * 2 * np.pi * 8)) + .15 * (cloud(512, 512, 32, 81) - .5)
A[3072:3584, 3584:] = ramp(np.clip(v, 0, 1), [(0, "#33211a"), (.5, "#6f4e33"), (1, "#a37a4e")])
ia = load("iron", "albedo"); A[3584:, 2048:2560] = rs(ia[:900, :900], 512, 512) * 1.1
A[3584:, 2560:3072] = ramp(cloud(512, 512, 128, 82), [(0, "#1d1512"), (1, "#33251f")])
g = 1 - yy / 511; vv = np.clip(g + .16 * (cloud(512, 512, 64, 83) - .5), 0, 1)     # lama: radice in basso, 4 tinte in U
tint = [[(0, "#666038"), (.5, "#918a4c"), (1, "#c9b96c")], [(0, "#786a3c"), (.5, "#b89e56"), (1, "#ecd28a")], [(0, "#565a36"), (.5, "#777c48"), (1, "#aeab62")], [(0, "#6d5428"), (.5, "#c39a4a"), (1, "#f2d58a")]]
for k in range(4): A[3584:, 3072+k*128:3200+k*128] = ramp(vv[:, k*128:k*128+128], tint[k])
A[3584:, 3584:] = ramp(np.clip(yy / 512 * .7 + xx / 512 * .3 + .2 * (cloud(512, 512, 128, 84) - .5), 0, 1), [(0, "#8fa9b0"), (.5, "#5f7480"), (1, "#3a4650")])
Image.fromarray((A.clip(0, 1) * 255).astype(np.uint8)).save(f"{OUT}/hp_house_kit_albedo.png")
Image.fromarray((N.clip(0, 1) * 255).astype(np.uint8)).resize((2048, 2048), Image.LANCZOS).save(f"{OUT}/hp_house_kit_normal.png")
