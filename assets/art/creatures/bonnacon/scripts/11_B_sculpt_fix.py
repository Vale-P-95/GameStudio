"""Workflow B: ritocchi di scultura procedurale sul GLB Hunyuan pulito, solo dove era impastato.

Uso: blender -b B_high.blend --python 11_B_sculpt_fix.py -- <out.blend>
Le maschere vengono dal colore del GLB (attributo Col, scritto da 10_B_prep.py) e dalla posizione:
- corna: lisciatura locale (3 passate) e anelli di crescita in rilievo, dalla base verso la punta;
- muso: narici scavate di 8 mm nei due punti piu' scuri della parte anteriore del musello;
- criniera: solchi tra i fili (rumore stirato lungo la caduta della ciocca), 2,5 mm;
- zoccoli: lisciatura e fessura tra gli unghioni scavata di 6 mm.
E' l'equivalente headless dei pennelli Smooth, Draw Sharp e Crease (la Sculpt Mode non gira con -b,
vedi skill blender-sculpting): spostamenti lungo la normale con maschera e caduta morbida.
"""
import bpy, bmesh, sys, numpy as np
argv = sys.argv[sys.argv.index("--") + 1:]; OUT = argv[0]
ob = bpy.data.objects["B_high"]; me = ob.data
# prima passata: infittisco le corna (2 tagli per spigolo) perche' gli anelli abbiano vertici a sufficienza
def arrays():
    n = len(me.vertices)
    co = np.empty(n * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    col = np.empty(n * 4, np.float32); me.color_attributes["Col"].data.foreach_get("color", col); col = col.reshape(-1, 4)[:, :3]
    return n, co, col
n, co, col = arrays(); lum = col @ np.array([0.3, 0.59, 0.11]); sat = col.max(1) - col.min(1)
hm = (co[:, 1] < co[:, 1].min() + 0.55) & (np.abs(co[:, 0]) > 0.26) & (co[:, 2] > 1.10) & (sat < 0.28) & (lum < 0.62)
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
faces = [f for f in bm.faces if any(hm[v.index] for v in f.verts)]
edges = list({e for f in faces for e in f.edges})
res = bmesh.ops.subdivide_edges(bm, edges=edges, cuts=2, use_grid_fill=True)
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
bm.to_mesh(me); bm.free(); me.update()
print("corna infittite: facce", len(faces), "-> triangoli totali", len(me.polygons))
n = len(me.vertices)
co = np.empty(n * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
col = np.empty(n * 4, np.float32); me.color_attributes["Col"].data.foreach_get("color", col); col = col.reshape(-1, 4)[:, :3]
lum = col @ np.array([0.3, 0.59, 0.11]); sat = col.max(1) - col.min(1)
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
# adiacenza come liste di indici
ei = np.array([[e.verts[0].index, e.verts[1].index] for e in bm.edges])
def normals(P):
    me.vertices.foreach_set("co", P.ravel()); me.update()
    nn = np.empty(n * 3); me.vertices.foreach_get("normal", nn); return nn.reshape(-1, 3)
deg = np.bincount(ei.ravel(), minlength=n).astype(float)
def neigh_mean(X):
    S = np.zeros_like(X); np.add.at(S, ei[:, 0], X[ei[:, 1]]); np.add.at(S, ei[:, 1], X[ei[:, 0]])
    return S / np.maximum(deg, 1)[:, None] if X.ndim == 2 else S / np.maximum(deg, 1)
def blur(m, it=4):
    for _ in range(it): m = 0.5 * m + 0.5 * neigh_mean(m)
    return m
def smooth(P, mask, it=3, lam=0.5):
    for _ in range(it):
        P = P + lam * mask[:, None] * (neigh_mean(P) - P)
        P = P - 0.53 * mask[:, None] * (neigh_mean(P) - P)   # Taubin: passo di ritorno per non restringere
    return P
ymin = co[:, 1].min()
head = co[:, 1] < ymin + 0.55
horn = head & (np.abs(co[:, 0]) > 0.28) & (co[:, 2] > 1.12) & (sat < 0.28) & (lum < 0.62)
horn = blur(horn.astype(float), 3) > 0.5
hoof = (co[:, 2] < 0.13) & (lum < 0.22)
mane = (lum > 0.42) & (co[:, 2] > 0.35) & (sat > 0.08) & ~horn
muzzle = (co[:, 1] < ymin + 0.13) & (co[:, 2] < 1.05)
print("maschere: corna", int(horn.sum()), "zoccoli", int(hoof.sum()), "criniera", int(mane.sum()), "muso", int(muzzle.sum()))
P = co.copy()
# --- corna: lisciatura, poi anelli dalla base
mh = blur(horn.astype(float), 2)
P = smooth(P, mh, it=6)
N = normals(P)
import heapq
adj = [[] for _ in range(n)]
for a_, b_ in ei:
    if horn[a_] and horn[b_]:
        d_ = float(np.linalg.norm(P[a_] - P[b_])); adj[a_].append((b_, d_)); adj[b_].append((a_, d_))
for sx in (1, -1):
    idx = np.where(horn & (np.sign(co[:, 0]) == sx))[0]
    if len(idx) == 0: continue
    # distanza geodetica dalla base (vertici del corno piu' vicini al piano mediano): segue anche la spirale
    base = idx[np.abs(P[idx, 0]) < np.abs(P[idx, 0]).min() + 0.02]
    dist = {int(i): 0.0 for i in base}; hq = [(0.0, int(i)) for i in base]; heapq.heapify(hq)
    while hq:
        d0, i = heapq.heappop(hq)
        if d0 > dist.get(i, 1e9): continue
        for j, w_ in adj[i]:
            if d0 + w_ < dist.get(j, 1e9): dist[j] = d0 + w_; heapq.heappush(hq, (d0 + w_, j))
    sf = np.zeros(n); has = np.zeros(n)
    for i, d_ in dist.items(): sf[i] = d_; has[i] = 1
    for _ in range(80):                                   # campo liscio: anelli perpendicolari all'asse, non a zig-zag
        sf = np.where(has > 0, 0.5 * sf + 0.5 * neigh_mean(sf * has) / np.maximum(neigh_mean(has), 1e-6), sf)
    ok = np.array([i for i in idx if i in dist]); s_ = sf[ok]; smax = s_.max()
    ring = np.maximum(0, np.sin(2 * np.pi * s_ / 0.03)) ** 2 * (1 - 0.5 * s_ / smax)
    P[ok] += N[ok] * (0.006 * ring * mh[ok])[:, None]
    print("corno", sx, "vertici", len(ok), "lunghezza geodetica", round(float(smax), 3))
# --- muso: narici
N = normals(P)
mi = np.where(muzzle)[0]
front = mi[P[mi, 1] < ymin + 0.06]
dark = front[np.argsort(lum[front])[: max(20, len(front) // 25)]]
nos = np.zeros(n); nos[dark] = 1.0; nos = blur(nos, 6); nos /= max(nos.max(), 1e-9)
P -= N * (0.008 * nos)[:, None]
# --- criniera: solchi tra i fili lungo la caduta
def vnoise(X, seed):
    Xi = np.floor(X).astype(np.int64); f = X - Xi; u = f * f * (3 - 2 * f); r = 0.0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                h = (Xi[:, 0] + dx) * 73856093 ^ (Xi[:, 1] + dy) * 19349663 ^ (Xi[:, 2] + dz) * 83492791 ^ seed * 2654435761
                h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFF
                w = (u[:, 0] if dx else 1 - u[:, 0]) * (u[:, 1] if dy else 1 - u[:, 1]) * (u[:, 2] if dz else 1 - u[:, 2])
                r = r + w * h / float(0xFFFFFF)
    return r * 2 - 1
mm = blur(mane.astype(float), 3)
gro = vnoise(P * np.array([90.0, 90.0, 6.0]), 3) * 0.6 + vnoise(P * np.array([35.0, 35.0, 3.0]), 5) * 0.4
P += N * (0.0025 * gro * mm * (1 - mh))[:, None]
# --- zoccoli: lisciatura e fessura
mf = blur(hoof.astype(float), 2)
P = smooth(P, mf, it=2)
N = normals(P)
for sx in (1, -1):
    for sy in (1, -1):
        idx = np.where(hoof & (np.sign(co[:, 0]) == sx) & (np.sign(co[:, 1]) == sy))[0]
        if len(idx) < 50: continue
        xc = np.median(P[idx, 0])
        frontness = np.clip(-N[idx, 1], 0, 1)                 # solo davanti e sotto, dove si apre la fessura
        g = np.exp(-((P[idx, 0] - xc) / 0.006) ** 2) * frontness
        P[idx] -= N[idx] * (0.006 * g)[:, None]
me.vertices.foreach_set("co", P.ravel()); me.update()
print("spostamento massimo", float(np.linalg.norm(P - co, axis=1).max()))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
