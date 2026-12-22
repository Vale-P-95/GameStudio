"""Apre la bocca di una creatura la cui base ha le labbra chiuse in una pelle sola, senza toccare l'aspetto a bocca chiusa.

La pelle si taglia lungo il solco delle labbra seguendo gli spigoli che ci sono già: nessun vertice si sposta e nessuna texture cambia.
Dentro nascono palato, fondo, gola, lingua e, se richiesti, due file di denti. La mandibola tira la guancia con pesi armonici, quindi
la pelle si tende dal mento allo zigomo senza gradini.

Voce `bocca` del file punti (metri, [x, avanti, alto] come in `rig_piccolo_popolo.py`):
  linea     [[x, alto], ...] del solco delle labbra visto di fronte, da un angolo all'altro (basta un'approssimazione di pochi millimetri)
  avanti    quota minima in avanti della pelle da considerare
  fondo     profondità della cavità; palato, pavimento: quanto si incurvano su e giù
  perno     [x, avanti, alto] del perno della mandibola
  mento     riquadri [x0, x1, a0, a1, z0, z1] che seguono la mandibola per intero
  fermo     riquadri che non si muovono mai (naso, occhi, collo)
  denti     facoltativo: numero, altezza, larghezza, rientro
  lingua    lunghezza, larghezza, spessore

Uso: blender -b --python-exit-code 1 --python apri_bocca.py -- modello.glb punti.json uscita.blend
Il .blend si passa poi a `rig_piccolo_popolo.py`: l'attributo `mandibola` dei vertici diventa il peso dell'osso `jaw`.
"""
import json
import os
import sys

import bpy
import numpy as np
from scipy.sparse import coo_matrix, diags
from scipy.sparse.csgraph import connected_components, dijkstra
from scipy.sparse.linalg import spsolve

arg = sys.argv[sys.argv.index("--") + 1 :]
with open(arg[1], encoding="utf-8") as f:
    conf = json.load(f)["bocca"]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.abspath(arg[0]))
bpy.context.view_layer.update()
corpo = max((o for o in bpy.data.objects if o.type == "MESH"), key=lambda o: len(o.data.polygons))
me = corpo.data
SEGNO = np.array([1, -1, 1])


def leggi(coll, campo, k, tipo=float):
    a = np.empty(len(coll) * k, tipo)
    coll.foreach_get(campo, a)
    return a.reshape(-1, k) if k > 1 else a


def liscio(v, a, b):
    k = np.clip((v - a) / (b - a), 0, 1)
    return k * k * (3 - 2 * k)


MW = np.array(corpo.matrix_world)
V = (leggi(me.vertices, "co", 3) @ MW[:3, :3].T + MW[:3, 3]) * SEGNO
F = leggi(me.polygons, "vertices", 3, int)
H = float(np.ptp(V[:, 2]))
_, di = np.unique(np.round(V / H, 6), axis=0, return_inverse=True)
di = di.ravel()
n = di.max() + 1
P = np.zeros((n, 3))
P[di] = V
T = di[F]                                                            # triangoli sui punti riuniti
T_ok = (T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])


# --- solco: cammino più breve sugli spigoli, che preferisce le pieghe rientranti vicine alla linea indicata ---
linea = np.array(conf["linea"], float)
s_l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(linea, axis=0), axis=1))]
fitta = np.stack([np.interp(np.linspace(0, s_l[-1], 400), s_l, linea[:, i]) for i in (0, 1)], 1)
largo = s_l[-1]
vicino = (P[:, 1] > conf["avanti"]) & (P[:, 0] > fitta[:, 0].min() - 0.1 * largo) & (P[:, 0] < fitta[:, 0].max() + 0.1 * largo)
vicino &= (P[:, 2] > fitta[:, 1].min() - 0.15 * largo) & (P[:, 2] < fitta[:, 1].max() + 0.15 * largo)
idx = np.where(vicino)[0]
dist = np.full(n, 1e3)
dist[idx] = np.linalg.norm(P[idx][:, None, [0, 2]] - fitta[None], axis=2).min(1)
N = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]) * -1  # avanti è -y: l'ordine si specchia
N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-15)
C = P[T].mean(1)
lati = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]])
di_chi = np.tile(np.arange(len(T)), 3)
ok = np.tile(T_ok, 3) & vicino[lati].all(1)
lati, di_chi = np.sort(lati[ok], 1), di_chi[ok]
chiave = lati[:, 0] * n + lati[:, 1]
o = np.argsort(chiave)
chiave, lati, di_chi = chiave[o], lati[o], di_chi[o]
primo = np.r_[True, chiave[1:] != chiave[:-1]]
coppia = np.where(primo[:-1] & ~primo[1:])[0]                        # spigoli con due facce
A, B = di_chi[coppia], di_chi[coppia + 1]
e = lati[coppia]
piega = np.einsum("ij,ij->i", N[A], C[B] - C[A]) / np.maximum(np.linalg.norm(C[B] - C[A], axis=1), 1e-12)      # > 0: rientrante
lung = np.linalg.norm(P[e[:, 0]] - P[e[:, 1]], axis=1)
sigma = conf.get("tolleranza", 0.02 * largo)
d_ = dist[e].mean(1)
costo = lung * (0.05 + (d_ / sigma) ** 2 + 1.2 * np.exp(-5 * piega.clip(0)))
G = coo_matrix((costo, (e[:, 0], e[:, 1])), shape=(n, n)).tocsr()
capi = [idx[np.argmin(np.linalg.norm(P[idx][:, [0, 2]] - q, axis=1) - 0.5 * P[idx][:, 1])] for q in (fitta[0], fitta[-1])]
_, prec = dijkstra(G, directed=False, indices=capi[0], return_predecessors=True)
via = [capi[1]]
while via[-1] != capi[0]:
    via.append(prec[via[-1]])
    if via[-1] < 0:
        raise SystemExit("il solco delle labbra non è collegato: controllare linea e avanti")
via = np.array(via[::-1])
print("SOLCO", len(via), "punti, distanza media dalla linea (mm)", round(1000 * dist[via].mean(), 1), "massima", round(1000 * dist[via].max(), 1))

# --- taglio: i triangoli sotto il solco ricevono vertici propri ---
interni = np.zeros(n, bool)
interni[via[1:-1]] = True
tocca = np.where(interni[T].any(1) & T_ok)[0]
del_solco = {tuple(sorted(x)) for x in zip(via[:-1], via[1:])}
per_lato = {}
for k, t in enumerate(tocca):
    a, b, c = T[t]
    for x in ((a, b), (b, c), (c, a)):
        x = tuple(sorted(x))
        if x not in del_solco and (interni[x[0]] or interni[x[1]]):
            per_lato.setdefault(x, []).append(k)
cop = np.array([v[:2] for v in per_lato.values() if len(v) > 1])
comp = connected_components(coo_matrix((np.ones(len(cop)), (cop[:, 0], cop[:, 1])), shape=(len(tocca),) * 2), False)[1]
fin = np.interp(C[tocca][:, 0], fitta[:, 0], fitta[:, 1])            # solo per dare il nome ai due lati
quota = [np.average((C[tocca][:, 2] - fin)[comp == k]) for k in range(comp.max() + 1)]
peso = np.bincount(comp)
print("LATI del taglio", [(int(p), round(1000 * q, 1)) for p, q in zip(peso, quota)])
sotto = np.zeros(len(T), bool)
sotto[tocca[np.array(quota)[comp] < np.average(quota, weights=peso)]] = True

nuovo_v = {}
F2 = F.copy()
for t in np.where(sotto)[0]:
    for k in range(3):
        if interni[T[t, k]]:
            F2[t, k] = nuovo_v.setdefault(F[t, k], len(V) + len(nuovo_v))
origine = np.r_[np.arange(len(V)), np.array(list(nuovo_v), int)]
VN = V[origine]
gemello = np.full(n, -1)                                             # punto del solco -> suo doppio sotto
gemello[via[1:-1]] = n + np.arange(len(via) - 2)
d2 = np.r_[di, gemello[di[origine[len(V) :]]]]
P2 = np.concatenate([P, P[via[1:-1]]])
n2 = len(P2)

# --- pesi della mandibola: armonici tra mento e volto ---
s_via = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[via], axis=0), axis=1))]
s_via /= s_via[-1]
apre = liscio(np.minimum(s_via, 1 - s_via), 0, conf.get("angolo", 0.16))      # agli angoli la bocca resta unita


def dentro(p, scatole):
    m = np.zeros(len(p), bool)
    for c in scatole:
        m |= ((p >= [c[0], c[2], c[4]]) & (p <= [c[1], c[3], c[5]])).all(1)
    return m


val = np.full(n2, np.nan)
val[dentro(P2, conf["mento"])] = 1
val[dentro(P2, conf["fermo"])] = 0
testa = dentro(P2, [conf["volto"]])
val[~testa] = 0
val[via] = 0
val[n:] = apre[1:-1]
e2 = d2[np.concatenate([F2[:, [0, 1]], F2[:, [1, 2]], F2[:, [2, 0]]])]
e2 = e2[e2[:, 0] != e2[:, 1]]
w_ = 1 / np.maximum(np.linalg.norm(P2[e2[:, 0]] - P2[e2[:, 1]], axis=1), 1e-5 * H)
A2 = coo_matrix((np.r_[w_, w_], (np.r_[e2[:, 0], e2[:, 1]], np.r_[e2[:, 1], e2[:, 0]])), shape=(n2, n2)).tocsr()
lab = connected_components(A2, False)[1]                             # ciocche staccate: prendono il valore più vicino dopo
Lp = diags(np.asarray(A2.sum(1)).ravel()) - A2
libero = np.isnan(val)
con_vincolo = np.isin(lab, np.unique(lab[~libero]))
ris = np.where(libero, 0, val)
u = np.where(libero & con_vincolo)[0]
f_ = np.where(~libero)[0]
ris[u] = spsolve(Lp[u][:, u].tocsc(), -Lp[u][:, f_] @ ris[f_])
orfani = np.where(libero & ~con_vincolo)[0]
if len(orfani):
    from scipy.spatial import cKDTree

    buoni = np.where(con_vincolo)[0]
    ris[orfani] = ris[buoni[cKDTree(P2[buoni]).query(P2[orfani])[1]]]
ris = ris.clip(0, 1)
print("MANDIBOLA", {"tutta": int((ris > 0.95).sum()), "guance": int(((ris > 0.05) & (ris <= 0.95)).sum()), "staccati": len(orfani)})

# --- si riscrive la mesh: stessi vertici, stesse uv e normali ---
liv = [(x.name, leggi(x.data, "uv", 2)) for x in me.uv_layers]
nor = leggi(me.corner_normals, "vector", 3)
mat = leggi(me.polygons, "material_index", 1, int)
m2 = bpy.data.meshes.new(me.name + "_aperta")
m2.from_pydata(((VN * SEGNO - MW[:3, 3]) @ np.linalg.inv(MW[:3, :3]).T).tolist(), [], F2.tolist())
for x in me.materials:
    m2.materials.append(x)
for nome, uv in liv:
    m2.uv_layers.new(name=nome).data.foreach_set("uv", uv.ravel())
m2.polygons.foreach_set("material_index", mat)
m2.polygons.foreach_set("use_smooth", np.ones(len(F2), bool))
m2.normals_split_custom_set(nor.tolist())
m2.attributes.new("mandibola", "FLOAT", "POINT").data.foreach_set("value", ris[d2].astype(np.float32))
nome = me.name
corpo.data = m2
bpy.data.meshes.remove(me)
m2.name = nome

# --- interno: palato e pavimento partono dal solco e si chiudono in gola ---
Q = P[via]
lato = Q[-1] - Q[0]
lato /= np.linalg.norm(lato)
su = np.array([0, 0, 1.0]) - lato[2] * lato
su /= np.linalg.norm(su)
dentro_ = np.cross(su, lato)
dentro_ *= -np.sign(dentro_[1])                                      # verso la nuca
mezzo = (Q[0] + Q[-1]) / 2
S, K = 64, 18
arco = np.stack([np.interp(np.linspace(0, 1, S), s_via, Q[:, i]) for i in range(3)], 1)
usa = np.interp(np.linspace(0, 1, S), s_via, apre)
t = np.linspace(0, 1, K) ** 1.4
largo_ = (arco - mezzo) @ lato
prof = (arco - mezzo) @ dentro_
alto = (arco - mezzo) @ su
gola = conf["fondo"] + prof.min()
pezzi = []                                                           # (vertici, facce, uv, mandibola, lingua)


def foglio(segno, quanto):
    bomba = (1 - (1 - t) ** 3.2) * (1 - t**4)
    x = largo_[:, None] * (1 - 0.5 * t**1.5)
    y = prof[:, None] + (gola - prof[:, None]) * t
    z = alto[:, None] * (1 - t) + segno * quanto * bomba * usa[:, None] ** 0.7
    p = mezzo + x[..., None] * lato + y[..., None] * dentro_ + z[..., None] * su
    i = np.arange(S * K).reshape(S, K)
    q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    if segno < 0:
        q = q[:, ::-1]
    uv = np.stack(np.meshgrid(np.linspace(0.02, 0.48, S), 1 - t * 0.96 - 0.02, indexing="ij"), -1).reshape(-1, 2)
    j = usa[:, None] * (1 - liscio(t, 0.55, 1.0)) if segno < 0 else np.zeros((S, K))
    pezzi.append((p.reshape(-1, 3), q, uv, np.broadcast_to(j, (S, K)).ravel(), np.zeros(S * K)))


foglio(1, conf["palato"])
foglio(-1, conf["pavimento"])


def superficie(p, uv, j, ling, chiusa=True):
    """Griglia (a, b, 3) chiusa lungo b."""
    a, b = p.shape[:2]
    i = np.arange(a * b).reshape(a, b)
    d = np.roll(i, -1, 1)
    q = np.stack([i[:-1], d[:-1], d[1:], i[1:]], -1).reshape(-1, 4)
    v = p.reshape(-1, 3)
    c = v.mean(0)
    f = v[q].mean(1)
    nn = np.cross(v[q[:, 1]] - v[q[:, 0]], v[q[:, 2]] - v[q[:, 0]])
    if (nn * (f - c)).sum() > 0:                                     # coordinate specchiate: il verso si legge al contrario
        q = q[:, ::-1]
    pezzi.append((v, q, uv.reshape(-1, 2), np.full(len(v), j) if np.isscalar(j) else j, np.zeros(len(v)) if ling is None else ling))


if "lingua" in conf:
    L, W, Z_ = (conf["lingua"][k] for k in ("lunga", "larga", "spessa"))
    a, b = 22, 20
    k = np.linspace(0.001, 1, a)                                     # 0 radice, 1 punta
    th = np.linspace(0, 2 * np.pi, b, endpoint=False)
    r = np.sqrt((1 - np.abs(2 * k - 1) ** 5).clip(1e-6)) * (1 - 0.22 * k)
    y0 = gola - 0.14 * conf["fondo"]
    x = np.cos(th)[None] * r[:, None] * W / 2
    solco = -0.32 * Z_ * np.exp(-((x / (0.16 * W)) ** 2)) * (np.sin(th)[None] > 0)
    z = np.sin(th)[None] * r[:, None] * Z_ / 2 + solco * r[:, None] + (0.35 * np.sin(np.pi * k) - 0.55 * k)[:, None] * Z_
    base = 0.5 * np.interp(0.5, s_via, (Q - mezzo) @ su) - conf["pavimento"] * 0.3
    y = np.broadcast_to((y0 - L * k)[:, None], x.shape)
    p = mezzo + x[..., None] * lato + y[..., None] * dentro_ + (z + base)[..., None] * su
    uv = np.stack(np.meshgrid(0.02 + 0.94 * k, np.linspace(0, 1, b), indexing="ij"), -1) * [0.46, 0.44] + [0.52, 0.52]
    superficie(p, uv, 1.0, np.repeat(liscio(k, 0.1, 0.7), b))
if "denti" in conf:
    d = conf["denti"]
    rng = np.random.default_rng(7)
    for segno in (1, -1):
        m = d["numero"] - (segno < 0)
        for i in range(m):
            s0 = 0.5 + (i - (m - 1) / 2) / m * d.get("arco", 0.66)
            w = d["largo"] * rng.uniform(0.86, 1.12) * (1.15 if abs(s0 - 0.5) < 0.1 else 1)
            h = d["alto"] * rng.uniform(0.85, 1.12) * (1.0 if segno > 0 else 0.86)
            c = np.array([np.interp(s0, np.linspace(0, 1, S), g) for g in (largo_ * 0.94, prof, alto)])
            c[1] += d["rientro"] + (0.35 * d["rientro"] if segno < 0 else 0)      # chiusi, quelli sopra coprono quelli sotto
            tg = np.array([np.interp(s0 + 0.03, np.linspace(0, 1, S), g) - np.interp(s0 - 0.03, np.linspace(0, 1, S), g) for g in (largo_, prof)])
            tg /= np.linalg.norm(tg)
            a, b = 9, 14
            k = np.linspace(0, 1, a)
            th = np.linspace(0, 2 * np.pi, b, endpoint=False)
            sq = 1 / (np.abs(np.cos(th)) ** 3.2 + np.abs(np.sin(th)) ** 3.2) ** (1 / 3.2)      # sezione squadrata, angoli tondi
            r = np.interp(k, [0, 0.3, 0.75, 0.93, 1], [0.82, 1.0, 0.94, 0.66, 0.02])
            x = np.cos(th)[None] * sq * r[:, None] * w / 2
            y = np.sin(th)[None] * sq * r[:, None] * w * 0.32
            z = segno * (d["alto"] * 0.72 - h * np.minimum(k * 1.06, 1)[:, None] * 1.0) * np.ones((1, b))
            X_ = c[0] + x * tg[0] - y * tg[1]
            Y_ = c[1] + x * tg[1] + y * tg[0]
            p = mezzo + X_[..., None] * lato + Y_[..., None] * dentro_ + (c[2] + z)[..., None] * su
            g = rng.uniform(0, 0.3)
            uv = np.stack(np.meshgrid(k, np.linspace(0, 1, b), indexing="ij"), -1) * [0.40, 0.12] + [0.54, 0.03 + g]
            superficie(p, uv, 0.0 if segno > 0 else 1.0, None)

vv, ff, uu, jj, ll, base = [], [], [], [], [], 0
for v, q, uv, j, l_ in pezzi:
    vv.append(v)
    ff += (q + base).tolist()
    uu.append(uv)
    jj.append(j)
    ll.append(l_)
    base += len(v)
vv, uu = np.concatenate(vv), np.concatenate(uu)
mb = bpy.data.meshes.new("Bocca")
mb.from_pydata((vv * SEGNO).tolist(), [], ff)
mb.polygons.foreach_set("use_smooth", np.ones(len(ff), bool))
ix = leggi(mb.loops, "vertex_index", 1, int)
mb.uv_layers.new(name="UVMap").data.foreach_set("uv", uu[ix].ravel())
mb.attributes.new("mandibola", "FLOAT", "POINT").data.foreach_set("value", np.concatenate(jj).astype(np.float32))
mb.attributes.new("lingua", "FLOAT", "POINT").data.foreach_set("value", np.concatenate(ll).astype(np.float32))
ob = bpy.data.objects.new(corpo.name.split(".")[0] + "_Bocca", mb)
bpy.context.scene.collection.objects.link(ob)

# --- texture dell'interno, dipinta come il resto: carne scura verso la gola, lingua con le papille, denti d'avorio macchiati ---
R = 1024
g = np.random.default_rng(3)
from scipy.ndimage import gaussian_filter, zoom

macchie = sum(zoom(g.normal(size=(k, k)), R / k, order=1)[:R, :R] * a for k, a in ((8, 0.5), (32, 0.35), (128, 0.25)))
fibre = gaussian_filter(g.normal(size=(R, R)), (2, 26)) * 14
vq, uq = np.mgrid[0:R, 0:R] / R                                      # righe dal basso, come in Blender
im = np.zeros((R, R, 3))
rosa, fondo_ = np.array(conf.get("carne", [0.50, 0.17, 0.13])), np.array([0.045, 0.012, 0.012])
k = liscio(1 - vq, 0.12, 0.85)[..., None]
im[:] = rosa * (1 - k) + fondo_ * k
im *= 1 + 0.10 * macchie[..., None] + 0.10 * np.sin((1 - vq) * 70 + macchie)[..., None] * (1 - k)      # pieghe del palato
z = (uq > 0.5) & (vq > 0.5)
kl = ((uq - 0.52) / 0.46).clip(0, 1)[..., None]
lin = np.array(conf.get("lingua_colore", [0.60, 0.24, 0.20]))
im[z] = (lin * (0.45 + 0.65 * kl) * (1 + 0.10 * macchie[..., None] + 0.08 * gaussian_filter(g.normal(size=(R, R)), 1.6)[..., None] * 4))[z]
z = (uq > 0.5) & (vq <= 0.5)
kd = ((uq - 0.54) / 0.40).clip(0, 1)[..., None]
im[z] = ((np.array([0.42, 0.27, 0.13]) * (1 - kd) + np.array([0.83, 0.74, 0.55]) * kd) * (1 + 0.07 * macchie[..., None] + 0.05 * fibre[..., None]))[z]
px = np.ones((R, R, 4), np.float32)
px[..., :3] = im.clip(0, 1)
img = bpy.data.images.new(f"T_{ob.name}", R, R)
img.pixels.foreach_set(px.ravel())
img.pack()
mm = bpy.data.materials.new(f"M_{ob.name}")
mm.use_nodes = True
nodi = mm.node_tree.nodes
bs = next(x for x in nodi if x.type == "BSDF_PRINCIPLED")
tx = nodi.new("ShaderNodeTexImage")
tx.image = img
mm.node_tree.links.new(tx.outputs["Color"], bs.inputs["Base Color"])
bs.inputs["Roughness"].default_value = 0.38
mm.use_backface_culling = False
mb.materials.append(mm)
corpo["bocca_lato"] = (lato * SEGNO).tolist()
corpo["bocca_perno"] = conf["perno"]
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(arg[2]))
print("RESULT", {"bocca_tris": sum(len(q) - 2 for q in ff), "lato": lato.round(3).tolist(), "fondo": round(float(gola), 3)})
