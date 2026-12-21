"""Ritocco del Tarantasio per la pipeline creature (touchups in tarantasio.toml).

La base Hunyuan ha la coda arrotolata di lato e un tronco tozzo per un drago di 28 m. Questo script:
1. trova la punta della coda (il punto piu' lontano dal muso lungo la superficie) e la linea centrale della coda
   (baricentri delle fasce di distanza geodetica dalla punta);
2. distende la coda dietro il corpo lungo +Y, conservandone sezione, spessore e profilo in altezza
   (ogni vertice e' riscritto nel sistema di riferimento locale della linea centrale);
3. allunga il tronco tra le zampe anteriori e posteriori del fattore STRETCH (solo la fascia senza zampe:
   testa e zampe non si deformano);
4. porta la lunghezza muso-coda a LENGTH_M, appoggia le zampe sul piano z = 0, centra l'oggetto.
Uso (dalla pipeline): blender -b <high.blend> --python 01_distendi.py -- <out.blend> [stretch] [length_m]
"""
import bpy, sys, json, heapq, numpy as np

argv = sys.argv[sys.argv.index("--") + 1:]
OUT = argv[0]; STRETCH = float(argv[1]) if len(argv) > 1 else 1.3; LENGTH_M = float(argv[2]) if len(argv) > 2 else 28.0
ob = [o for o in bpy.data.objects if o.type == 'MESH'][0]; me = ob.data
n = len(me.vertices)
co = np.empty(n * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
ed = np.empty(len(me.edges) * 2, np.int64); me.edges.foreach_get("vertices", ed); ed = ed.reshape(-1, 2)
w = np.linalg.norm(co[ed[:, 0]] - co[ed[:, 1]], axis=1)
adj = [[] for _ in range(n)]
for (a, b), l in zip(ed.tolist(), w.tolist()):
    adj[a].append((b, l)); adj[b].append((a, l))

def geodesic(src):
    d = np.full(n, np.inf); d[src] = 0.0; h = [(0.0, src)]
    while h:
        g, u = heapq.heappop(h)
        if g > d[u]: continue
        for v, l in adj[u]:
            nd = g + l
            if nd < d[v]: d[v] = nd; heapq.heappush(h, (nd, v))
    return d

lo, hi = co.min(0), co.max(0); H = hi[2] - lo[2]
muzzle = int(np.argmin(co[:, 1]))                       # il muso e' a -Y dopo la preparazione
g_head = geodesic(muzzle)
tip = int(np.argmax(np.where(np.isfinite(g_head), g_head, -1)))
g = geodesic(tip)                                       # distanza dalla punta della coda

# linea centrale: baricentri delle fasce di distanza dalla punta
step = H * 0.04
nb = int(np.nanmax(g[np.isfinite(g)]) / step) + 1
idx = np.minimum((g / step).astype(int), nb - 1)
C = np.array([co[idx == k].mean(0) if (idx == k).any() else [np.nan] * 3 for k in range(nb)])
# radice della coda: prima fascia, oltre il primo terzo, in cui il numero di vertici supera di 1,5 volte la mediana
# delle 8 fasce precedenti (li' la sezione comprende anche fianchi e zampe posteriori)
cnt = np.bincount(idx, minlength=nb)
k_root = None
for k in range(max(10, nb // 3), nb):
    if cnt[k] > 1.5 * np.median(cnt[k - 8:k]):
        k_root = k - 1; break
assert k_root, "radice della coda non trovata"
kk = np.arange(k_root + 1)
Cs = C[:k_root + 1].copy()
for _ in range(6):                                       # lisciatura della linea centrale
    Cs[1:-1] = 0.25 * Cs[:-2] + 0.5 * Cs[1:-1] + 0.25 * Cs[2:]
gk = (kk + 0.5) * step
T = np.gradient(Cs, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)

def frames(T):
    Z = np.array([0, 0, 1.0]); S = np.cross(T, Z); S /= np.linalg.norm(S, axis=1, keepdims=True); U = np.cross(S, T)
    return S, U
S, U = frames(T)
# linea distesa: parte dalla radice e va verso +Y (dietro il corpo), stesso profilo in altezza, stessa lunghezza
root = Cs[-1]
seg = np.linalg.norm(np.diff(Cs, axis=0), axis=1)
dz = np.diff(Cs[:, 2]); horiz = np.sqrt(np.maximum(seg ** 2 - dz ** 2, 1e-12))
a_from_root = np.concatenate([np.cumsum(horiz[::-1])[::-1], [0.0]])      # distanza orizzontale dalla radice
P2 = np.stack([np.full(len(Cs), root[0]), root[1] + a_from_root, Cs[:, 2]], 1)
T2 = -np.gradient(P2, axis=0); T2 = -T2 / np.linalg.norm(T2, axis=1, keepdims=True)
S2, U2 = frames(T2)

sel = g <= gk[-1]
gv = g[sel]
def interp(A):
    return np.stack([np.interp(gv, gk, A[:, i]) for i in range(3)], 1)
P, Tv, Sv, Uv = interp(Cs), interp(T), interp(S), interp(U)
off = co[sel] - P
c_t, c_s, c_u = (off * Tv).sum(1), (off * Sv).sum(1), (off * Uv).sum(1)
new = interp(P2) + c_t[:, None] * interp(T2) + c_s[:, None] * interp(S2) + c_u[:, None] * interp(U2)
blend = np.clip((gk[-1] - gv) / (6 * step), 0, 1)[:, None]               # raccordo morbido alla radice
co[sel] = blend * new + (1 - blend) * co[sel]
tail_len = float(seg.sum())

# tronco: fascia tra le zampe anteriori e posteriori (piedi = vertici bassi fuori dalla coda)
body = ~sel
feet = body & (co[:, 2] < lo[2] + 0.07 * H)
fy = co[feet, 1]; ymid = 0.5 * (fy.min() + fy.max())
front_end = np.percentile(fy[fy < ymid], 98); rear_start = np.percentile(fy[fy >= ymid], 2)
a, b = front_end, rear_start
y = co[:, 1]
co[:, 1] = np.where(y <= a, y, np.where(y >= b, y + (b - a) * (STRETCH - 1), a + (y - a) * STRETCH))

# scala a LENGTH_M di lunghezza, zampe sul piano, centro in x/y
lo, hi = co.min(0), co.max(0); s = LENGTH_M / (hi[1] - lo[1])
co = (co - np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]])) * s
# garrese: punto piu' alto del dorso sopra il bordo posteriore dei piedi anteriori, sulla linea mediana
yf = (front_end - (lo[1] + hi[1]) / 2) * s
band = (np.abs(co[:, 1] - yf) < 0.5) & (np.abs(co[:, 0]) < 1.0)
withers = float(np.percentile(co[band, 2], 99))
me.vertices.foreach_set("co", co.ravel()); me.update()
info = {"step": "distendi", "tail_bins": int(k_root), "tail_length_before_scale": round(tail_len, 3),
        "trunk_stretch": STRETCH, "stretch_zone_y": [round(float(a), 3), round(float(b), 3)],
        "length_m": LENGTH_M, "withers_m": round(withers, 2), "length_over_withers": round(LENGTH_M / withers, 2),
        "height_m": round(float(co[:, 2].max()), 2), "width_m": round(float(np.ptp(co[:, 0])), 2)}
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("RESULT " + json.dumps(info))
