"""39_peli_sguardo.py: porta nel personaggio lo sguardo della tavola.

Uso: 39_peli_sguardo.py personaggio.blend T_colore.png f_normale.png f_occhio.png peli.npz uscita.blend

Abbassa di 0,5 mm la palpebra di sopra senza toccare il battito, infittisce le ciglia e aggiunge un velo di peli
modellati sopra le sopracciglia dipinte: seguono la pelle in tutte le espressioni.
"""

import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

QUOTA = 1.592  # la stessa di 38_occhi_sopracciglia.py
ABBASSA = 0.05  # quota della corsa del battito
PER_LATO = 260
blend, f_colore, f_normale, f_occhio, f_peli, esce = sys.argv[1:7]
bpy.ops.wm.open_mainfile(filepath=blend)
for im in bpy.data.images:
    for chiave, nuovo in (("T_colore", f_colore), ("f_normale", f_normale), ("f_occhio", f_occhio)):
        if chiave in im.filepath:
            im.filepath = nuovo
            im.reload()


def leggi(k, n):
    c = np.empty(n * 3, "f")
    k.data.foreach_get("co", c)
    return c.reshape(-1, 3)


def scrivi(o, f):
    """Applica f(nome, coordinate) a tutte le espressioni e alla forma di base."""
    me, n = o.data, len(o.data.vertices)
    for k in me.shape_keys.key_blocks:
        k.data.foreach_set("co", f(k.name, leggi(k, n)).astype("f").ravel())
    base = np.empty(n * 3, "f")
    me.shape_keys.key_blocks[0].data.foreach_get("co", base)
    me.vertices.foreach_set("co", base)
    me.update()


# ciglia: nove vertici l'una, 135 sopra e 75 sotto per occhio
largo = np.where(np.repeat([1, 0, 1, 0], [135, 75, 135, 75]), 1.6, 1.15)[:, None]


def allarga(_, c):
    c = c.reshape(-1, 9, 3)
    for a in range(0, 8, 2):
        m = (c[:, a] + c[:, a + 1]) / 2
        c[:, a], c[:, a + 1] = m + (c[:, a] - m) * largo, m + (c[:, a + 1] - m) * largo
    return c.reshape(-1, 3)


scrivi(bpy.data.objects["wren_ciglia"], allarga)
for nome in ("wren_testa", "wren_ciglia"):
    o = bpy.data.objects[nome]
    K, n = o.data.shape_keys.key_blocks, len(o.data.vertices)
    B = leggi(K[0], n)
    corsa = leggi(K["eyeBlinkLeft"], n) + leggi(K["eyeBlinkRight"], n) - 2 * B
    d = ABBASSA * corsa * np.clip(-corsa[:, 2] * 1000 / 1.5, 0, 1)[:, None]

    def giu(nome_k, c, B=B, d=d):
        if nome_k.startswith("eyeBlink"):  # chiuso resta chiuso
            lato = B[:, 0] > 0 if nome_k.endswith("Left") else B[:, 0] < 0
            return np.where(lato[:, None], c, c + d)
        return c + d

    scrivi(o, giu)

# peli modellati
testa = bpy.data.objects["wren_testa"]
me = testa.data
me.calc_loop_triangles()
K, n = me.shape_keys.key_blocks, len(me.vertices)
B = leggi(K[0], n).astype(float)
tri = np.array([t.vertices for t in me.loop_triangles])
albero = BVHTree.FromPolygons([Vector(v) for v in B], tri.tolist())
D = np.load(f_peli)
rng = np.random.default_rng(39)
vv, ff, legame = [], [], []
for s in (1, -1):
    ix = np.where(D["lato"] == s)[0]
    peso = 0.35 + D["v"][ix].clip(0, 1) + 1.2 * (D["t"][ix] < 0.2)
    for i in rng.choice(ix, PER_LATO, replace=False, p=peso / peso.sum()):
        q = D["q"][i][[0, 2, 4, 5]]
        riga = []
        for k, (x, z) in enumerate(q):
            co, no, t, _ = albero.ray_cast(Vector((x / 1000, -0.3, z / 1000 + QUOTA)), Vector((0, 1, 0)))
            if co is None:
                break
            riga.append((np.array(co) + np.array(no) * (-0.0001, 0.00035, 0.0006, 0.0007)[k], np.array(no), t))
        if len(riga) < 4:
            continue
        a = len(vv)
        for k, (p, no, t) in enumerate(riga):
            u = riga[min(k + 1, 3)][0] - riga[max(k - 1, 0)][0]
            lato = np.cross(u, no)
            lato *= (0.00009, 0.00008, 0.00005, 0)[k] / np.linalg.norm(lato)
            for g in (-1, 1) if k < 3 else (0,):
                vv.append(p + lato * g)
                legame.append(t)
        ff += [(a, a + 1, a + 3, a + 2), (a + 2, a + 3, a + 5, a + 4), (a + 4, a + 5, a + 6)]
vv, legame = np.array(vv), np.array(legame)
m = bpy.data.meshes.new("wren_sopracciglia")
m.from_pydata(vv.tolist(), [], ff)
m.shade_smooth()
m.uv_layers.new(name="UV")
mat = bpy.data.materials.new("wren_sopracciglia")
mat.use_nodes = True
bs = mat.node_tree.nodes["Principled BSDF"]
bs.inputs["Base Color"].default_value = (0.020, 0.012, 0.008, 1)
bs.inputs["Roughness"].default_value = 0.8
bs.inputs["Specular IOR Level"].default_value = 0.15
m.materials.append(mat)
o = bpy.data.objects.new("wren_sopracciglia", m)
bpy.context.scene.collection.objects.link(o)
o.vertex_groups.new(name="DEF-head").add(list(range(len(vv))), 1.0, "REPLACE")
rig = bpy.data.objects["Wren"]
o.parent = rig
mod = o.modifiers.new("ossa", "ARMATURE")
mod.object = rig
o.shape_key_add(name="Basis")
# ogni pelo segue il triangolo di pelle su cui e' nato
c = B[tri[legame]]
w = np.stack([1 / np.maximum(np.linalg.norm(c[:, j] - vv, axis=1), 1e-6) for j in range(3)], 1)
w /= w.sum(1)[:, None]
for k in K[1:]:
    d = (leggi(k, n) - B)[tri[legame]]
    d = (d * w[..., None]).sum(1)
    if np.abs(d).max() < 2e-4:
        continue
    kk = o.shape_key_add(name=k.name)
    kk.data.foreach_set("co", (vv + d).astype("f").ravel())
    kk.value = 0
print("peli", len(ff) // 3, "triangoli", len(ff) // 3 * 5, "espressioni", len(m.shape_keys.key_blocks) - 1)


def misura_fili(o, coppie):
    """UV: x = lato del filo (0 o 1), y = dalla radice alla punta. Seconda UV: mezza larghezza in decimi di mm.
    Servono a wren_peli.gdshader, che disegna i fili piu' sottili di un pixel senza puntini."""
    me, passo = o.data, coppie * 2 + 1
    n = len(me.vertices)
    c = np.empty(n * 3, "f")
    me.vertices.foreach_get("co", c)
    c = c.reshape(-1, passo, 3)
    mezza = np.zeros((len(c), passo))
    for a in range(coppie):
        mezza[:, 2 * a] = mezza[:, 2 * a + 1] = np.linalg.norm(c[:, 2 * a] - c[:, 2 * a + 1], axis=1) * 5000
    lato = np.tile([0.0, 1.0] * coppie + [0.5], len(c))
    lungo = np.tile([k / coppie for k in range(coppie) for _ in (0, 1)] + [1.0], len(c))
    for nome, dati in (("UV", np.stack([lato, lungo], 1)), ("larghezza", np.stack([mezza.ravel(), lungo], 1))):
        strato = me.uv_layers.get(nome) or me.uv_layers.new(name=nome)
        ix = np.empty(len(me.loops), "i")
        me.loops.foreach_get("vertex_index", ix)
        strato.data.foreach_set("uv", dati[ix].astype("f").ravel())


misura_fili(bpy.data.objects["wren_ciglia"], 4)
misura_fili(o, 3)
bpy.ops.wm.save_as_mainfile(filepath=esce)
