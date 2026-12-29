"""Ginocchio pulito quando la gamba si chiude: python3 74_risvolto_stivale.py wren_intero.glb uscita.glb
                                             python3 74_risvolto_stivale.py mossa.blend uscita.blend

Il risvolto dello stivale prendeva fino al 45% del movimento da coscia e ginocchio: a gamba molto piegata il cuoio si schiacciava
e il ginocchio sembrava deforme (segnalato da Valerio, 29/12). Resta un quarto di quel peso, perche' il cuoio cede un poco.
Cosi' pero' si vede la stoffa che prima il risvolto copriva, e li' la texture delle braghe e' nera: prende la stoffa buona di sopra,
con lo stesso metodo di 73_vita_braghe.py a testa in giu'. Vale per il modello pieno e per i LOD.
"""

import importlib
import os
import sys

import bpy  # prima di 73_vita_braghe, che usa bmesh
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
vita = importlib.import_module("73_vita_braghe")
RESTA = 0.25
GINOCCHIO = 0.513  # altezza del centro del ginocchio, uguale nei due formati
COPERTA = GINOCCHIO - 0.045  # sotto questa quota la texture delle braghe e' nera


def stivali(w, ossa):
    """Pesi densi (punti per ossa) con il risvolto quasi rigido sullo stinco."""
    w = w.copy()
    for lato in "LR":
        for osso in ("knee", "thigh", "thigh.tw3"):
            i = ossa.index(f"DEF-{osso}.{lato}")
            w[:, ossa.index(f"DEF-shin.{lato}")] += w[:, i] * (1 - RESTA)
            w[:, i] *= RESTA
    return w


def stoffa(pos, uv, facce):
    """UV nuove delle facce coperte dallo stivale: {faccia: (3, k)}."""
    facce = np.array(facce)
    giu = pos.copy()
    giu[:, 2] = vita.PULITA + COPERTA - pos[:, 2]
    basse = pos[facce, 2].min(1) < COPERTA
    return {i: u for i, u in vita.specchia(giu, uv, facce).items() if basse[i]}


def su_glb(entra, esce):
    g = importlib.import_module("72_collo")
    j, dati = g.apri(entra)
    ossa = [j["nodes"][i]["name"] for i in j["skins"][0]["joints"]]
    for coda in ("", "_l1", "_l2"):
        for m in j["meshes"]:
            nome = m["name"].removesuffix(".001")
            if nome not in ("w_stivali" + coda, "w_braghe" + coda):
                continue
            for p in m["primitives"]:
                a = {k: g.leggi(j, dati, i) for k, i in p["attributes"].items()}
                if nome.startswith("w_stivali"):
                    w = np.zeros((len(a["JOINTS_0"]), len(ossa)))
                    for k in range(4):
                        w[np.arange(len(w)), a["JOINTS_0"][:, k]] += a["WEIGHTS_0"][:, k]
                    n = stivali(w, ossa)
                    cambia = np.abs(n - w).sum(1) > 1e-4
                    i4, w4 = vita.quattro(n)
                    a["JOINTS_0"][cambia], a["WEIGHTS_0"][cambia] = i4[cambia], w4[cambia]
                    for k in ("JOINTS_0", "WEIGHTS_0"):
                        p["attributes"][k] = g.aggiungi(j, dati, a[k], "VEC4", 34962)
                    print(f"{nome}: pesi nuovi su {cambia.sum()} punti di {len(w)}")
                    continue
                facce = g.leggi(j, dati, p["indices"]).reshape(-1, 3).astype(int)
                pos = np.column_stack([a["POSITION"][:, 0], -a["POSITION"][:, 2], a["POSITION"][:, 1]])
                pieno = np.iinfo(a["COLOR_0"].dtype).max
                ombra = vita.liscia((COPERTA + 0.01 - pos[:, 2]) / 0.02) * 0.5 * pieno
                a["COLOR_0"][:, 3] = np.maximum(a["COLOR_0"][:, 3], ombra).astype(a["COLOR_0"].dtype)
                uv = np.hstack([a["TEXCOORD_0"], a["TEXCOORD_1"], a["COLOR_0"][:, 1:3] / pieno])
                cambiate, coppie, da, uvn, nf = stoffa(pos, uv, facce), {}, [], [], facce.copy()
                for i, f in enumerate(facce):
                    for c, v in enumerate(f):
                        u = cambiate[i][c] if i in cambiate else uv[v]
                        k = (v, *np.round(u, 5))
                        if k not in coppie:
                            coppie[k] = len(da)
                            da.append(v)
                            uvn.append(u)
                        nf[i, c] = coppie[k]
                b, uvn = {k: v[da] for k, v in a.items()}, np.array(uvn, np.float32)
                b["TEXCOORD_0"], b["TEXCOORD_1"] = uvn[:, :2].copy(), uvn[:, 2:4].copy()
                b["COLOR_0"][:, 1:3] = np.round(np.clip(uvn[:, 4:], 0, 1) * pieno).astype(b["COLOR_0"].dtype)
                vita.tangenti(b, nf, list(cambiate))
                assert len(da) < 65536
                for k, v in b.items():
                    vecchio = j["accessors"][p["attributes"][k]]
                    p["attributes"][k] = g.aggiungi(j, dati, v, vecchio["type"], 34962)
                    if vecchio.get("normalized"):
                        j["accessors"][-1]["normalized"] = True
                p["indices"] = g.aggiungi(j, dati, nf.astype(np.uint16).reshape(-1), "SCALAR", 34963)
                print(f"{nome}: stoffa nuova su {len(cambiate)} triangoli, +{len(da) - len(pos)} punti")
    g.salva(j, dati, esce)


def su_blend(entra, esce):
    bpy.ops.wm.open_mainfile(filepath=entra)
    ossa = [b.name for b in next(o for o in bpy.data.objects if o.type == "ARMATURE").data.bones]
    for o in bpy.data.objects:
        if o.type != "MESH" or not o.name.startswith(("w_stivali", "w_braghe")):
            continue
        me = o.data
        if o.name.startswith("w_stivali"):
            nomi = {g.index: ossa.index(g.name) for g in o.vertex_groups if g.name in ossa}
            w = np.zeros((len(me.vertices), len(ossa)))
            for v in me.vertices:
                for x in v.groups:
                    if x.group in nomi:
                        w[v.index, nomi[x.group]] = x.weight
            n = stivali(w, ossa)
            for i in np.flatnonzero(np.abs(n - w).sum(1) > 1e-4):
                for k in np.flatnonzero(np.abs(n[i] - w[i]) > 1e-6):
                    gruppo = o.vertex_groups.get(ossa[k]) or o.vertex_groups.new(name=ossa[k])
                    gruppo.add([int(i)], float(n[i, k]), "REPLACE")
            continue
        pos, strati = np.array([o.matrix_world @ v.co for v in me.vertices]), list(me.uv_layers)
        coppie, uv, facce = {}, [], []
        for f in me.polygons:
            g = []
            for x in f.loop_indices:
                u, v = [c for s in strati for c in s.data[x].uv], me.loops[x].vertex_index
                k = (v, *(round(c, 5) for c in u))
                if k not in coppie:
                    coppie[k] = len(uv)
                    uv.append(u)
                g.append(coppie[k])
            facce.append(g)
        cambiate = stoffa(pos[[k[0] for k in coppie]], np.array(uv), facce)
        for i, u in cambiate.items():
            for c, x in enumerate(me.polygons[i].loop_indices):
                for k, s in enumerate(strati):
                    s.data[x].uv = u[c, 2 * k : 2 * k + 2]
        print(f"{o.name}: stoffa nuova su {len(cambiate)} triangoli")
    bpy.ops.wm.save_as_mainfile(filepath=esce, compress=True)


if __name__ == "__main__":
    (su_glb if sys.argv[1].endswith(".glb") else su_blend)(sys.argv[1], sys.argv[2])
