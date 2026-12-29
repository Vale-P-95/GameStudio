"""L'avambraccio continua dentro la manica: python3 76_avambraccio.py wren_intero.glb uscita.glb
                                         python3 76_avambraccio.py mossa.blend uscita.blend

La pelle si fermava 4 cm dopo il gomito. A braccio piegato la manica si ritira e nella piega si vedeva il bordo aperto, come una macchia
scura. Il bordo si prolunga di 5 cm verso il gomito, un poco piu' stretto: resta sempre nella stoffa. Vale anche per i LOD.
"""

import importlib
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ANELLI = ((0.025, 0.95), (0.050, 0.78))  # metri verso il gomito, larghezza rispetto al bordo
BORDO = 0.075  # il bordo aperto sta entro questa distanza dal gomito


def orlo(pos, facce, gomito, asse):
    """Lati aperti dell'avambraccio (indici nel verso della faccia) e centro del bordo. I doppi punti delle cuciture contano una volta."""
    _, salda = np.unique(np.round(pos, 5), axis=0, return_inverse=True)
    salda = salda.reshape(-1)
    lati = np.vstack([facce[:, [0, 1]], facce[:, [1, 2]], facce[:, [2, 0]]])
    chiave = np.sort(salda[lati], 1)
    _, quale, quanti = np.unique(chiave, axis=0, return_inverse=True, return_counts=True)
    aperti = lati[(quanti[quale.reshape(-1)] == 1) & (chiave[:, 0] != chiave[:, 1])]
    t = (pos - gomito) @ asse
    aperti = aperti[(t[aperti] < BORDO).all(1)]
    return aperti, pos[np.unique(aperti)].mean(0)


def allunga(pos, facce, gomito, polso):
    """Punti nuovi, da quale punto copiano tutto il resto, e triangoli nuovi."""
    asse = (polso - gomito) / np.linalg.norm(polso - gomito)
    aperti, centro = orlo(pos, facce, gomito, asse)
    punti = np.unique(aperti)
    posto = {v: i for i, v in enumerate(punti)}
    nuovi, da, tri, prima = [], [], [], {v: v for v in punti}
    for giu, largo in ANELLI:
        d = pos[punti] - centro
        lungo = (d @ asse)[:, None] * asse
        nuovi.append(centro + lungo * largo + (d - lungo) * largo - asse * giu)
        ora = {v: len(pos) + len(da) + posto[v] for v in punti}
        da += list(punti)
        for a, b in aperti:  # il lato della faccia nuova corre al contrario di quello vecchio
            tri += [(prima[b], prima[a], ora[a]), (prima[b], ora[a], ora[b])]
        prima = ora
    return np.vstack(nuovi), np.array(da), np.array(tri)


def su_glb(entra, esce):
    g = importlib.import_module("72_collo")
    j, dati = g.apri(entra)
    pelle = j["skins"][0]
    ossa = [j["nodes"][i]["name"] for i in pelle["joints"]]
    inv = np.asarray(g.leggi(j, dati, pelle["inverseBindMatrices"]), float).reshape(-1, 4, 4).transpose(0, 2, 1)
    teste = np.linalg.inv(inv)[:, :3, 3]
    for m in j["meshes"]:
        if not m["name"].startswith("wren_mano_"):
            continue
        lato = "R" if "_dx" in m["name"] else "L"
        gomito, polso = (teste[ossa.index(f"DEF-{o}.{lato}")] for o in ("forearm", "hand"))
        for p in m["primitives"]:
            a = {k: g.leggi(j, dati, i) for k, i in p["attributes"].items()}
            facce = g.leggi(j, dati, p["indices"]).reshape(-1, 3).astype(int)
            nuovi, da, tri = allunga(a["POSITION"].astype(float), facce, gomito, polso)
            for k, v in a.items():
                piu = nuovi.astype(v.dtype) if k == "POSITION" else v[da]
                vecchio = j["accessors"][p["attributes"][k]]
                p["attributes"][k] = g.aggiungi(j, dati, np.vstack([v, piu]), vecchio["type"], 34962)
                if vecchio.get("normalized"):
                    j["accessors"][-1]["normalized"] = True
            assert len(a["POSITION"]) + len(da) < 65536
            p["indices"] = g.aggiungi(j, dati, np.vstack([facce, tri]).astype(np.uint16).reshape(-1), "SCALAR", 34963)
            print(f"{m['name']}: +{len(da)} punti, +{len(tri)} triangoli")
    g.salva(j, dati, esce)


def su_blend(entra, esce):
    import bmesh

    bpy.ops.wm.open_mainfile(filepath=entra)
    rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    for o in bpy.data.objects:
        if o.type != "MESH" or not o.name.startswith("wren_mano_"):
            continue
        lato = "R" if "_dx" in o.name else "L"
        verso = o.matrix_world.inverted() @ rig.matrix_world
        gomito, polso = (np.array(verso @ rig.data.bones[f"DEF-{x}.{lato}"].head_local) for x in ("forearm", "hand"))
        b = bmesh.new()
        b.from_mesh(o.data)
        asse = (polso - gomito) / np.linalg.norm(polso - gomito)
        lati = [e for e in b.edges if e.is_boundary and all((np.array(v.co) - gomito) @ asse < BORDO for v in e.verts)]
        base = {v: np.array(v.co) for e in lati for v in e.verts}
        centro, n = np.mean(list(base.values()), 0), len(b.verts)
        for giu, largo in ANELLI:
            esito = bmesh.ops.extrude_edge_only(b, edges=lati)["geom"]
            lati = [x for x in esito if isinstance(x, bmesh.types.BMEdge) and x.is_boundary]
            nuova = {}
            for v in {v for e in lati for v in e.verts}:
                sotto = next(w for e in v.link_edges for w in e.verts if w in base)
                nuova[v] = base[sotto]
                v.co = centro + (base[sotto] - centro) * largo - asse * giu
            base = nuova
        b.to_mesh(o.data)
        b.free()
        print(f"{o.name}: +{len(o.data.vertices) - n} punti")
    bpy.ops.wm.save_as_mainfile(filepath=esce, compress=True)


if __name__ == "__main__":
    (su_glb if sys.argv[1].endswith(".glb") else su_blend)(sys.argv[1], sys.argv[2])
