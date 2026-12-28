"""41_capelli_stretti.py: ritaglia le strisce dei capelli sulla parte dipinta.

Il 58% dell'area delle strisce era trasparente: la scheda video la calcolava per niente. Ogni anello di vertici si stringe
fino al bordo del dipinto, con un margine per le mipmap; posizione e UV scorrono insieme, quindi l'immagine non cambia.
Uso: python3 41_capelli_stretti.py rig.blend uscita.blend capelli_colore.png
"""

import sys

import bpy
import numpy as np
from PIL import Image
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

MARGINE = 14  # pixel a 4096
bpy.ops.wm.open_mainfile(filepath=sys.argv[1])
ob = bpy.data.objects["wren_capelli"]
me = ob.data
n = len(me.vertices)
A = np.asarray(Image.open(sys.argv[3]))[..., 3] > 3
H, W = A.shape
V = np.array([v.co for v in me.vertices])
E = np.array([e.vertices for e in me.edges])
k, lab = connected_components(coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), (n, n)))
giri = np.array([q.vertex_index for q in me.loops])
uvl = np.array([d.uv for d in me.uv_layers["UV"].data])
uv = np.zeros((n, 2))
uv[giri] = uvl


def area():
    q = np.array([p.vertices for p in me.polygons])
    a = np.linalg.norm(np.cross(V[q[:, 2]] - V[q[:, 0]], V[q[:, 3]] - V[q[:, 1]]), axis=1) / 2
    return a[vivi].sum()


vivi = np.ones(len(me.polygons), bool)
prima = area()
profili = {}


def profilo(a, b):
    """Bordo sinistro e destro del dipinto, riga per riga, dentro la colonna u in [a, b]."""
    if (a, b) not in profili:
        z = A[:, int(round(a * W)) : int(round(b * W))]
        c = z.any(1)
        s = np.where(c, z.argmax(1), 10**6)
        d = np.where(c, z.shape[1] - 1 - z[:, ::-1].argmax(1), -1)
        profili[a, b] = (int(round(a * W)), s, d)
    return profili[a, b]


vuoti = np.zeros(n, bool)
for i in range(k):
    vs = np.where(lab == i)[0]
    righe = np.unique(uv[vs, 1].round(5))[::-1]  # dalla radice (v alta) alla punta
    a, b = uv[vs, 0].min(), uv[vs, 0].max()
    base, s, d = profilo(round(a, 5), round(b, 5))
    r = [((1 - v) * H) for v in righe]
    anelli = [sorted(vs[np.abs(uv[vs, 1] - v) < 2e-5], key=lambda j: uv[j, 0]) for v in righe]
    # ogni anello deve contenere il dipinto dei due tratti che tocca
    lim = []
    for j in range(len(r) - 1):
        q = slice(max(int(r[j]) - MARGINE, 0), min(int(r[j + 1]) + MARGINE, H))
        lim.append((s[q].min(), d[q].max()))
    for j, an in enumerate(anelli):
        vicini = [lim[t] for t in (j - 1, j) if 0 <= t < len(lim) and lim[t][1] >= 0]
        if not vicini:
            vuoti[an] = True
            continue
        u0 = max(a, (base + min(t[0] for t in vicini) - MARGINE) / W)
        u1 = min(b, (base + max(t[1] for t in vicini) + 1 + MARGINE) / W)
        ua = uv[an, 0]
        nuovi = [u0, u1] if len(an) == 2 else [u0, ua[1] if u0 + 0.004 < ua[1] < u1 - 0.004 else (u0 + u1) / 2, u1]
        P = np.array([np.interp(nuovi, ua, V[an][:, c]) for c in range(3)]).T
        V[an] = P
        uv[an, 0] = nuovi
morti = np.array([vuoti[list(p.vertices)].any() for p in me.polygons])
vivi = ~morti
print(f"area {prima * 1e4:.0f} -> {area() * 1e4:.0f} cm2, facce tolte {morti.sum()}")
norma = np.array([c.vector for c in me.corner_normals])
me.vertices.foreach_set("co", V.astype("f4").ravel())
me.uv_layers["UV"].data.foreach_set("uv", uv[giri].astype("f4").ravel())
me.normals_split_custom_set(norma.tolist())
me.update()
import bmesh  # noqa: E402  (dopo bpy)

bm = bmesh.new()
bm.from_mesh(me)
bm.faces.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.where(morti)[0]], context="FACES")
bm.to_mesh(me)
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[2], copy=True, compress=False)
