"""Braccio anatomico sulle ossa di Wren: python3 braccio_guida.py wren_intero.glb cartella_mpfb2 braccio_guida.npz

La forma e' di MakeHuman (CC0), la stessa fonte della testa: uomo giovane, muscoli a 0,35. `cartella_mpfb2` e' `anny/data/mpfb2`
del pacchetto PyPI `anny` 0.6.2, che contiene gli stessi dati. Il braccio si stacca dal corpo, si piega come il riposo di Wren con una
mezza piega al gomito (senza perdere volume), si scala sulle sue ossa e si suddivide due volte. Serve `bpy` (PyPI) per la suddivisione.
"""

import gzip
import importlib
import json
import os
import sys
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
g = importlib.import_module("72_collo")
MUSCOLI = 0.35
SCALA = 1.80 / 17.4813  # dall'altezza di MakeHuman a quella di Wren
DAVANTI = np.array([0.15, 0.26, 0.95])  # l'interno del gomito di Wren a riposo, lato sinistro


def carica(dati):
    punti, facce, gruppi, gruppo = [], [], [], ""
    for riga in Path(dati, "3dobjs/base.obj").read_text().splitlines():
        p = riga.split()
        if not p:
            continue
        if p[0] == "v":
            punti.append([float(q) for q in p[1:4]])
        elif p[0] == "g":
            gruppo = p[1]
        elif p[0] == "f":
            facce.append([int(q.split("/")[0]) - 1 for q in p[1:]])
            gruppi.append(gruppo)
    punti = np.array(punti)
    pesi = {"caucasian-male-young": 1.0, "universal-male-young-averagemuscle-averageweight": 1 - MUSCOLI, "universal-male-young-maxmuscle-averageweight": MUSCOLI}
    for nome, quanto in pesi.items():
        for riga in gzip.decompress(Path(dati, f"targets/macrodetails/{nome}.target.gz").read_bytes()).decode().splitlines():
            p = riga.split()
            if len(p) == 4 and p[0][0] != "#":
                punti[int(p[0])] += quanto * np.array([float(q) for q in p[1:]])
    return punti * SCALA, facce, gruppi


def base(lungo, interno):
    y = lungo / np.linalg.norm(lungo)
    z = interno - (interno @ y) * y
    z /= np.linalg.norm(z)
    return np.stack([np.cross(y, z), y, z], 1)


def suddividi(punti, facce):
    import bpy

    maglia = bpy.data.meshes.new("braccio")
    maglia.from_pydata(punti.tolist(), [], facce)
    o = bpy.data.objects.new("braccio", maglia)
    bpy.context.scene.collection.objects.link(o)
    o.modifiers.new("s", "SUBSURF").levels = 2
    o.modifiers.new("t", "TRIANGULATE")
    fatta = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    return np.array([v.co for v in fatta.vertices], np.float32), np.array([f.vertices for f in fatta.polygons], np.int32)


def main(modello, dati, esce):
    j, b = g.apri(modello)
    pelle = j["skins"][0]
    ossa = [j["nodes"][i]["name"] for i in pelle["joints"]]
    inv = np.asarray(g.leggi(j, b, pelle["inverseBindMatrices"]), float).reshape(-1, 4, 4).transpose(0, 2, 1)
    teste = np.linalg.inv(inv)[:, :3, 3]
    punti, facce, gruppi = carica(dati)
    pesi = json.loads(Path(dati, "rigs/standard/weights.default.json").read_text())["weights"]
    corpo = [f for f, k in zip(facce, gruppi) if k == "body"]
    out = {}
    for lato, segno in (("L", 1), ("R", -1)):
        centro = lambda n: punti[sorted({i for f, k in zip(facce, gruppi) if k == n for i in f})].mean(0)
        sp, go, ma = (centro(f"joint-{lato.lower()}-{n}") for n in ("shoulder", "elbow", "hand"))
        omero, avambraccio = np.zeros(len(punti)), np.zeros(len(punti))
        for osso, v in pesi.items():
            if osso.endswith("." + lato) and osso.startswith(("upperarm", "shoulder01", "lowerarm", "wrist")):
                dove = omero if osso.startswith(("upperarm", "shoulder01")) else avambraccio
                for i, x in v:
                    dove[i] += x
        suo = omero + avambraccio > 0.02
        tenute = [f for f in corpo if suo[f].all()]
        usati = sorted({i for f in tenute for i in f})
        nuovo = {k: i for i, k in enumerate(usati)}
        q, av = punti[usati], avambraccio[usati][:, None]
        wsp, wgo, wma = (teste[ossa.index(f"DEF-{n}.{lato}")] for n in ("upper_arm", "forearm", "hand"))
        interno = DAVANTI * [segno, 1, 1]
        da_o, da_a, a_o, a_a = base(go - sp, ma - go), base(ma - go, sp - go), base(wgo - wsp, interno), base(wma - wgo, interno)
        k_o = np.linalg.norm(wgo - wsp) / np.linalg.norm(go - sp)
        k_a = np.linalg.norm(wma - wgo) / np.linalg.norm(ma - go)
        mezza = Rotation.from_rotvec(Rotation.from_matrix(a_a @ da_a.T @ da_o @ a_o.T).as_rotvec() / 2).as_matrix() @ a_o
        porta = lambda da, a, o, verso, k, q=q: verso + ((q - o) @ da * [1, k, 1]) @ a.T
        m = 2 * av * (1 - av)
        fine = porta(da_o, a_o, sp, wsp, k_o) * (1 - av - m / 2) + porta(da_o, mezza, go, wgo, (k_o + k_a) / 2) * m + porta(da_a, a_a, go, wgo, k_a) * (av - m / 2)
        out[f"punti_{lato}"], out[f"facce_{lato}"] = suddividi(fine, [[nuovo[i] for i in f] for f in tenute])
    np.savez_compressed(esce, **out)


if __name__ == "__main__":
    main(*sys.argv[1:4])
