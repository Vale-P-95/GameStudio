"""24_lod.py: versioni leggere di Wren per la distanza, sullo stesso scheletro.

Il pezzo da vicino non cambia. Per ogni pezzo nascono `nome_l1` (dalla distanza di gioco in poi) e `nome_l2` (lontano).
Pesi e UV li interpola Blender; le espressioni si riportano dal pezzo intero, triangolo per triangolo.
I capelli si alleggeriscono togliendo anelli lungo la ciocca (l1) e poi ciocche, allargando quelle che restano (l2).

Uso: python3 24_lod.py rig.blend uscita.blend
"""

import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

# quota di triangoli tenuta a l1 e a l2; 0 = il pezzo a quella distanza non si vede
QUOTE = {
    "wren_testa": (0.36, 0.09), "wren_collo": (0.6, 0.25), "wren_bocca": (0.22, 0), "wren_sopracciglia": (0, 0),
    "wren_ciglia": (1, 0), "wren_umido": (0, 0), "wren_caruncola_l": (0, 0), "wren_caruncola_r": (0, 0),
    "wren_occhio_sx": (0.35, 0.1), "wren_occhio_dx": (0.35, 0.1), "wren_cornea_sx": (0.35, 0), "wren_cornea_dx": (0.35, 0),
    "wren_mano_sx": (0.35, 0.08), "wren_mano_dx": (0.35, 0.08),
    "w_giacca": (0.5, 0.13), "w_stivali": (0.42, 0.12), "w_farsetto": (0.45, 0.12), "w_farsetto_sotto": (0.4, 0),
    "w_braghe": (0.5, 0.14), "w_bracciale": (0.5, 0.15), "w_colletto": (0.45, 0.12), "w_colletto_camicia": (0.4, 0.12),
    "w_colletto_bordo": (0.35, 0), "w_lacci": (0.5, 0), "w_lacci_farsetto": (0.45, 0), "w_occhielli_farsetto": (0.3, 0),
    "w_borsa": (0.5, 0.16), "w_pendente_1": (0.45, 0.15), "w_pendente_2": (0.45, 0.15),
}  # fmt: skip
bpy.ops.wm.open_mainfile(filepath=sys.argv[1])


def triangoli(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


def copia(o, nome):
    n = o.copy()
    n.data = o.data.copy()
    n.name = n.data.name = nome
    for c in o.users_collection:
        c.objects.link(n)
    return n


def riduci(o, nome, quota):
    n = copia(o, nome)
    chiavi = None
    if o.data.shape_keys:
        chiavi = {b.name: np.array([q.co for q in b.data]) for b in o.data.shape_keys.key_blocks}
        n.shape_key_clear()
    if quota < 1:
        m = n.modifiers.new("riduci", "DECIMATE")
        m.ratio = quota
        m.use_collapse_triangulate = True
        bpy.context.view_layer.objects.active = n
        while n.modifiers[0] != m:
            bpy.ops.object.modifier_move_up(modifier=m.name)
        bpy.ops.object.modifier_apply(modifier=m.name)
    if chiavi and nome.endswith("_l1"):
        base = chiavi.pop("Basis", None)
        if base is None:
            base = np.array([v.co for v in o.data.vertices])
        o.data.calc_loop_triangles()
        T = [tuple(t.vertices) for t in o.data.loop_triangles]
        albero = BVHTree.FromPolygons(base.tolist(), T)
        dove, pesi = [], []
        E = [Vector(q) for q in ((1, 0, 0), (0, 1, 0), (0, 0, 1))]
        for v in n.data.vertices:
            p, _, i, _ = albero.find_nearest(v.co)
            t = T[i]
            w = np.clip(barycentric_transform(p, *[Vector(base[j]) for j in t], *E), 0, 1)
            dove.append(t)
            pesi.append(w / w.sum())
        dove, pesi = np.array(dove), np.array(pesi)
        co = np.array([v.co for v in n.data.vertices])
        n.shape_key_add(name="Basis", from_mix=False)
        for k, q in chiavi.items():
            d = ((q - base)[dove] * pesi[..., None]).sum(1)
            b = n.shape_key_add(name=k, from_mix=False)
            b.value = 0.0  # Blender la crea accesa
            b.data.foreach_set("co", (co + d).astype("f4").ravel())
    return n


def capelli(o, nome, ogni, tieni, allarga):
    """Toglie anelli e ciocche. `ogni`: si tiene un anello ogni tanti (radice e punta sempre)."""
    n = copia(o, nome)
    me = n.data
    nv = len(me.vertices)
    V = np.array([v.co for v in me.vertices])
    E = np.array([e.vertices for e in me.edges])
    k, lab = connected_components(coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), (nv, nv)))
    uv = np.zeros((nv, 2))
    giri = np.array([q.vertex_index for q in me.loops])
    uv[giri] = np.array([d.uv for d in me.uv_layers["UV"].data])
    norma = np.zeros((nv, 3))
    norma[giri] = np.array([c.vector for c in me.corner_normals])
    r = np.random.default_rng(7)
    lunghe = np.bincount(lab)
    scelte = set(np.where(r.random(k) < tieni * np.where(lunghe > np.median(lunghe), 1.25, 0.75))[0]) if tieni < 1 else set(range(k))
    P, F, dalle = [], [], []
    for i in range(k):
        if i not in scelte:
            continue
        vs = np.where(lab == i)[0]
        righe = np.unique(uv[vs, 1].round(5))[::-1]
        anelli = [sorted(vs[np.abs(uv[vs, 1] - v) < 2e-5], key=lambda j: uv[j, 0]) for v in righe]
        if len({len(a) for a in anelli}) != 1:
            continue
        idx = sorted({*range(0, len(anelli), ogni), len(anelli) - 1})
        prec = None
        for j in idx:
            a = anelli[j]
            a = [a[0], a[-1]] if allarga > 1 or len(a) == 2 else a
            c = V[a].mean(0)
            s = len(P)
            P += [c + (V[q] - c) * allarga for q in a]
            dalle += a
            if prec is not None:
                F += [(prec + t, prec + t + 1, s + t + 1, s + t) for t in range(len(a) - 1)]
            prec = s
    dalle = np.array(dalle)
    nuova = bpy.data.meshes.new(nome)
    nuova.from_pydata([tuple(p) for p in P], [], F)
    nuova.materials.append(me.materials[0])
    g = np.array([q.vertex_index for q in nuova.loops])
    nuova.uv_layers.new(name="UV").data.foreach_set("uv", uv[dalle][g].astype("f4").ravel())
    t = np.array([tuple(q.color) for q in me.color_attributes["tinta"].data])
    if me.color_attributes["tinta"].domain == "CORNER":
        z = np.zeros((nv, 4))
        z[giri] = t
        t = z
    nuova.color_attributes.new("tinta", "FLOAT_COLOR", "POINT").data.foreach_set("color", t[dalle].astype("f4").ravel())
    nuova.polygons.foreach_set("use_smooth", [True] * len(F))
    nuova.normals_split_custom_set_from_vertices(norma[dalle].tolist())
    pesi = [[(q.group, q.weight) for q in me.vertices[j].groups] for j in range(nv)]
    n.data = nuova
    for q in list(n.vertex_groups):
        n.vertex_groups.remove(q)
    for q in o.vertex_groups:
        n.vertex_groups.new(name=q.name)
    for j, d in enumerate(dalle):
        for q, w in pesi[d]:
            n.vertex_groups[q].add([j], w, "REPLACE")
    return n


somma = np.zeros(3, int)
for o in [o for o in bpy.data.objects if o.type == "MESH"]:
    if o.name.endswith(("_l1", "_l2")):
        raise SystemExit("versioni leggere gia' presenti")
    if o.name == "wren_capelli":
        fatti = [capelli(o, "wren_capelli_l1", 2, 1, 1), capelli(o, "wren_capelli_l2", 4, 0.42, 1.7)]
    else:
        a, b = QUOTE[o.name]
        fatti = [riduci(o, f"{o.name}_l{i}", q) if q else None for i, q in ((1, a), (2, b))]
    conta = [triangoli(o)] + [triangoli(q) if q else 0 for q in fatti]
    somma += conta
    print(f"LOD {o.name:22} {conta}")
print("LOD totale", somma.tolist())
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[2], copy=True, compress=False)
