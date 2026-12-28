"""Prepara gli abiti di Wren per i materiali di dettaglio.

uso: 56_abiti_dettaglio.py entra.blend W_colore.png cartella_materiali esce.blend classi.npy

Seconda UV in metri con V verso il basso (cordini: U lungo il filo) e colore dei vertici con strato del materiale e
rotazione fra le due UV. In Blender ogni strato diventa un materiale con lo stesso dettaglio che monta Godot.
"""
import sys

import bpy
import numpy as np
from PIL import Image
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

entra, f_col, mat, esce, f_classi = sys.argv[1:6]
STRATI = [("cuoio_giacca", 0.12), ("cuoio_bracciale", 0.12), ("cuoio_stivali", 0.12), ("lana_farsetto", 0.08),
          ("lino_camicia", 0.05), ("lana_calzoni", 0.08), ("cordino", 0.02), ("filo_cerato", 0.02)]
FORZA = [0.9, 0.9, 0.9, 1.0, 1.0, 1.0, 1.0, 1.0]
PEZZI = {"w_giacca": 0, "w_bracciale": 1, "w_stivali": 2, "w_farsetto": 3, "w_farsetto_sotto": 3, "w_colletto": 3,
         "w_colletto_bordo": 3, "w_colletto_camicia": 4, "w_braghe": 5, "w_lacci": 6, "w_lacci_farsetto": 6, "w_occhielli_farsetto": 7}
bpy.ops.wm.open_mainfile(filepath=entra)
im = np.asarray(Image.open(f_col).convert("RGB").resize((1024, 1024), Image.BOX)).astype(float)
base = bpy.data.materials["wren_abiti"]
materiali = []
for i, (nome, lato) in enumerate(STRATI):
    m = base.copy()
    m.name = f"wren_abiti_{nome}"
    nt = m.node_tree
    n, l = nt.nodes, nt.links
    bs = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    uv = n.new("ShaderNodeUVMap"); uv.uv_map = "metri"
    mp = n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / lato,) * 3
    l.new(uv.outputs[0], mp.inputs[0])
    det, nor = n.new("ShaderNodeTexImage"), n.new("ShaderNodeTexImage")
    for t, f in ((det, "dettaglio"), (nor, "normali")):
        t.image = bpy.data.images.load(f"{mat}/{nome}_{f}.png", check_existing=True)
        t.image.colorspace_settings.name = "Non-Color"
        l.new(mp.outputs[0], t.inputs[0])
    sep = n.new("ShaderNodeSeparateColor"); l.new(det.outputs[0], sep.inputs[0])
    # colore x dettaglio x occlusione fine
    molt = n.new("ShaderNodeMath"); molt.operation = "MULTIPLY"; molt.inputs[1].default_value = 255 / 128
    l.new(sep.outputs[0], molt.inputs[0])
    occ = n.new("ShaderNodeMath"); occ.operation = "MULTIPLY"; l.new(molt.outputs[0], occ.inputs[0]); l.new(sep.outputs[2], occ.inputs[1])
    sc = n.new("ShaderNodeVectorMath"); sc.operation = "SCALE"
    l.new(bs.inputs["Base Color"].links[0].from_socket, sc.inputs[0]); l.new(occ.outputs[0], sc.inputs["Scale"])
    l.new(sc.outputs[0], bs.inputs["Base Color"])
    # ruvidita': media fra quella dipinta e quella del materiale
    if bs.inputs["Roughness"].links:
        r = n.new("ShaderNodeMix"); r.inputs[0].default_value = 0.6
        l.new(bs.inputs["Roughness"].links[0].from_socket, r.inputs[2]); l.new(sep.outputs[1], r.inputs[3]); l.new(r.outputs[0], bs.inputs["Roughness"])
    # normale: quella del modello piu' lo scarto del dettaglio
    nm = n.new("ShaderNodeNormalMap"); nm.uv_map = "metri"; nm.inputs[0].default_value = FORZA[i]; l.new(nor.outputs[0], nm.inputs[1])
    g = n.new("ShaderNodeNewGeometry")
    a = n.new("ShaderNodeVectorMath"); a.operation = "SUBTRACT"; l.new(nm.outputs[0], a.inputs[0]); l.new(g.outputs["Normal"], a.inputs[1])
    b = n.new("ShaderNodeVectorMath"); b.operation = "ADD"; l.new(bs.inputs["Normal"].links[0].from_socket, b.inputs[0]); l.new(a.outputs[0], b.inputs[1])
    c = n.new("ShaderNodeVectorMath"); c.operation = "NORMALIZE"; l.new(b.outputs[0], c.inputs[0]); l.new(c.outputs[0], bs.inputs["Normal"])
    materiali.append(m)

for nome, strato in PEZZI.items():
    me = bpy.data.objects[nome].data
    me.calc_loop_triangles()
    T = np.array([t.vertices for t in me.loop_triangles]); L = np.array([t.loops for t in me.loop_triangles])
    V = np.array([v.co for v in me.vertices]); nl = len(me.loops)
    u = np.empty(nl * 2, "f"); me.uv_layers["UV"].data.foreach_get("uv", u); u = u.reshape(-1, 2).astype(float)
    lv = np.empty(nl, "i"); me.loops.foreach_get("vertex_index", lv)
    k = np.unique(np.round(np.c_[lv, u * 4096], 1), axis=0, return_inverse=True)[1].ravel()
    a, b, c = k[L].T
    n = k.max() + 1
    lab = connected_components(coo_matrix((np.ones(2 * len(a)), (np.r_[a, b], np.r_[b, c])), (n, n)))[1]
    isola = lab[k]  # per ogni angolo di faccia
    e1, e2 = V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]
    q1, q2 = u[L[:, 1]] - u[L[:, 0]], u[L[:, 2]] - u[L[:, 0]]
    area = np.linalg.norm(np.cross(e1, e2), axis=1) / 2
    det = q1[:, 0] * q2[:, 1] - q1[:, 1] * q2[:, 0]
    d = np.where(np.abs(det) < 1e-14, 1e-14, det)
    dPu = (e1 * q2[:, 1:2] - e2 * q1[:, 1:2]) / d[:, None]
    dPv = (e2 * q1[:, 0:1] - e1 * q2[:, 0:1]) / d[:, None]
    ti = isola[L[:, 0]]
    ni = lab.max() + 1
    somma = lambda x: np.bincount(ti, x, ni)
    metri = np.sqrt(somma(area) / np.maximum(somma(np.abs(det) / 2), 1e-14))  # metri per unita' di UV
    if strato >= 6:  # cordini: U lungo l'asse piu' lungo dell'isola
        cx, cy = somma(area * u[L].mean(1)[:, 0]) / np.maximum(somma(area), 1e-12), somma(area * u[L].mean(1)[:, 1]) / np.maximum(somma(area), 1e-12)
        p = u - np.c_[cx[isola], cy[isola]]
        sxx, syy, sxy = (np.bincount(isola, x, ni) for x in (p[:, 0] ** 2, p[:, 1] ** 2, p[:, 0] * p[:, 1]))
        ang = -0.5 * np.arctan2(2 * sxy, sxx - syy)
    else:  # il verso +V della seconda UV punta in alto nel mondo
        su_u, su_v = somma(area * dPu[:, 2] / np.maximum(np.linalg.norm(dPu, axis=1), 1e-9)), somma(area * dPv[:, 2] / np.maximum(np.linalg.norm(dPv, axis=1), 1e-9))
        ang = np.pi / 2 - np.arctan2(su_v, su_u)
    co, se = np.cos(ang)[isola], np.sin(ang)[isola]
    s = metri[isola]
    m2 = np.c_[(u[:, 0] * co - u[:, 1] * se) * s, (u[:, 0] * se + u[:, 1] * co) * s]
    me.uv_layers.new(name="metri").data.foreach_set("uv", m2.astype("f").ravel())
    # strato per faccia: risvolti di lino nella giacca, cintura di cuoio nel farsetto
    np_f = len(me.polygons)
    st = np.full(np_f, strato)
    if nome in ("w_giacca", "w_farsetto"):
        pl = np.empty(np_f, "i"); me.polygons.foreach_get("loop_start", pl); pt = np.empty(np_f, "i"); me.polygons.foreach_get("loop_total", pt)
        cuv = np.array([u[i : i + j].mean(0) for i, j in zip(pl, pt)])
        ce = np.array([V[lv[i : i + j]].mean(0) for i, j in zip(pl, pt)])
        col = im[np.clip(((1 - cuv[:, 1]) * 1024).astype(int), 0, 1023), np.clip((cuv[:, 0] * 1024).astype(int), 0, 1023)]
        # colore medio dei vicini, per non avere facce sparse
        from scipy.spatial import cKDTree
        _, j = cKDTree(ce).query(ce, k=14)
        col = np.median(col[j], axis=1)
        if nome == "w_giacca":
            sat = (col.max(1) - col.min(1)) / np.maximum(col.max(1), 1)
            st[(sat < 0.31) & (col.mean(1) > 95) & (np.abs(ce[:, 0]) > 0.2)] = 4
        else:
            st[(ce[:, 2] < 1.085) & (col[:, 0] - col[:, 1] > 13)] = 1
    lt = np.empty(np_f, "i"); me.polygons.foreach_get("loop_total", lt)
    sl = np.repeat(st, lt)
    dati = np.c_[sl / 8, co * 0.5 + 0.5, se * 0.5 + 0.5, np.ones(nl)]
    me.color_attributes.new("strato", "FLOAT_COLOR", "CORNER").data.foreach_set("color", dati.astype("f").ravel())
    me.materials.clear()
    usati = np.unique(st)
    for i in usati:
        me.materials.append(materiali[i])
    me.polygons.foreach_set("material_index", np.searchsorted(usati, st).astype("i"))
    me.update()
    print("OK", nome, "strati", [(STRATI[i][0], int((st == i).sum())) for i in usati], "px/mm", round(4.096 / np.median(metri), 2))
bpy.ops.wm.save_as_mainfile(filepath=esce, compress=False)
