"""Toglie un pezzo da una stanza già finita e ricalcola la luce, senza toccare il resto.

    python3 togli_dalla_stanza.py STANZA OGGETTO X0 X1 Y0 Y1 Z0 Z1 [CAMPIONI]
    python3 togli_dalla_stanza.py casa_pescatori CasaArredo 17.95 18.75 30.2 31.3 11.2 14 256

    python3 togli_dalla_stanza.py STANZA ANTE [CAMPIONI]

Con ANTE leva porte e scuri: le scatole girate sono gli ingombri del nodo `Ante` della scena, quindi va lanciato prima di `ante.py`.

Rifare la stanza dal suo script sposterebbe di qualche millimetro pietre e assi approvate, perché nel frattempo i pezzi comuni
sono cambiati. Qui si tolgono solo i corpi interi dentro la scatola (misure di Blender), dal modello e dalla sagoma delle ombre;
le sonde della luce si rileggono dalla seconda UV, e la cottura riempie gli stessi texel.
CAMPIONI 0: toglie e basta, la luce resta quella di prima.
"""
import importlib
import json
import math
import re
import struct
import sys
from pathlib import Path

import bpy
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

sys.path.insert(0, str(Path(__file__).parent))
import cuoci_luce as cl  # noqa: E402

TIPI = {5120: "i1", 5121: "u1", 5122: "<i2", 5123: "<u2", 5125: "<u4", 5126: "<f4"}
QUANTI = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


def leggi(file):
    b = Path(file).read_bytes()
    n = struct.unpack("<I", b[12:16])[0]
    return json.loads(b[20:20 + n]), b[28 + n:]


def dati(g, corpo, i):
    a = g["accessors"][i]
    v = g["bufferViews"][a["bufferView"]]
    k, t = QUANTI[a["type"]], np.dtype(TIPI[a["componentType"]])
    assert v.get("byteStride", k * t.itemsize) == k * t.itemsize
    return np.frombuffer(corpo, t, a["count"] * k, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k)


def scrivi(file, g, fogli):
    """Ogni accessor nella sua vista, nell'ordine di prima."""
    corpo, viste = b"", []
    for a, q in zip(g["accessors"], fogli):
        v = {k: w for k, w in g["bufferViews"][a["bufferView"]].items() if k == "target"}
        viste.append({"buffer": 0, "byteOffset": len(corpo), "byteLength": q.nbytes, **v})
        a.update(bufferView=len(viste) - 1, count=len(q))
        a.pop("byteOffset", None)
        if "min" in a:
            a["min"], a["max"] = q.min(0).tolist(), q.max(0).tolist()
        corpo += q.tobytes() + b"\0" * (-q.nbytes % 4)
    g["bufferViews"], g["buffers"] = viste, [{"byteLength": len(corpo)}]
    testo = json.dumps(g, separators=(",", ":")).encode()
    testo += b" " * (-len(testo) % 4)
    Path(file).write_bytes(struct.pack("<III", 0x46546C67, 2, 28 + len(testo) + len(corpo)) + struct.pack("<II", len(testo), 0x4E4F534A) + testo
                           + struct.pack("<II", len(corpo), 0x004E4942) + corpo)


def ante(nome):
    """Le ante della stanza dalla sua scena: (centro, assi, mezze misure) in Godot."""
    t = (Path(__file__).parents[3] / f"src/levels/narrows_porto/{nome}.tscn").read_text()
    numeri = lambda q: np.array([float(v) for v in q.split(",")])
    misure = {k: numeri(v) for k, v in re.findall(r'id="(Anta_\d+)"\]\nsize = Vector3\((.*?)\)', t)}
    return [(numeri(m)[9:], numeri(m)[:9].reshape(3, 3), misure[k] / 2)
            for m, k in re.findall(r'parent="Ante"\]\ntransform = Transform3D\((.*?)\)\nshape = SubResource\("(Anta_\d+)"\)', t)]


def sporge(p, anta):
    """Quali punti escono da un'anta con i suoi cardini, le traverse e l'anello."""
    centro, assi, mezze = anta
    return (np.abs((p - centro) @ assi) > mezze + (0.06, 0.05, 0.09)).any(1)


def togli(file, oggetto, scatola=None, girate=(), salvi=("pietra", "calce", "assi", "coccio", "panno")):
    g, corpo = leggi(file)
    fogli = [dati(g, corpo, i) for i in range(len(g["accessors"]))]
    if scatola:
        x0, x1, y0, y1, z0, z1 = scatola
        basso, alto = np.array([x0, z0, -y1]), np.array([x1, z1, -y0])
        prove = [lambda p: ((p < basso) | (p > alto)).any(1)]
    else:
        prove = [lambda p, a=a: sporge(p, a) for a in girate]
    via = 0
    for nodo in g["nodes"]:
        if "mesh" not in nodo or not nodo["name"].startswith(oggetto):
            continue
        assert not {"translation", "rotation", "scale", "matrix"} & set(nodo)
        for pezzo in g["meshes"][nodo["mesh"]]["primitives"]:
            if girate and "material" in pezzo and g["materials"][pezzo["material"]]["name"] in salvi:
                continue
            p, f = fogli[pezzo["attributes"]["POSITION"]], fogli[pezzo["indices"]].reshape(-1, 3).astype(int)
            _, unico = np.unique(np.round(p, 5), axis=0, return_inverse=True)
            unico = unico.reshape(-1)
            h = unico[f]
            a, b = np.r_[h[:, 0], h[:, 1]], np.r_[h[:, 1], h[:, 2]]
            n, corpi = connected_components(coo_matrix((np.ones(len(a)), (a, b)), (unico.max() + 1,) * 2), directed=False)
            fuori = np.zeros(n, bool)
            for prova in prove:
                dentro = np.ones(n, bool)
                dentro[np.unique(corpi[unico[prova(p)]])] = False
                fuori |= dentro
            male = fuori[corpi[unico]]
            if not male.any():
                continue
            resta = np.flatnonzero(~male)
            nuovo = np.full(len(p), -1)
            nuovo[resta] = np.arange(len(resta))
            buone = ~male[f].any(1)
            via += int((~buone).sum())
            print(nodo["name"], g["materials"][pezzo["material"]]["name"] if "material" in pezzo else "", "tolti", int((~buone).sum()), "triangoli su", len(f), flush=True)
            for i in pezzo["attributes"].values():
                fogli[i] = fogli[i][resta]
            fogli[pezzo["indices"]] = nuovo[f[buone]].astype(fogli[pezzo["indices"]].dtype).reshape(-1, 1)
    assert via, "nella scatola non c'è niente"
    for m in g["meshes"]:  # un materiale rimasto senza facce esce dal modello
        m["primitives"] = [q for q in m["primitives"] if len(fogli[q["indices"]])]
    usati = sorted({i for m in g["meshes"] for q in m["primitives"] for i in (*q["attributes"].values(), q["indices"])})
    posto = {i: k for k, i in enumerate(usati)}
    for m in g["meshes"]:
        for q in m["primitives"]:
            q["attributes"], q["indices"] = {k: posto[i] for k, i in q["attributes"].items()}, posto[q["indices"]]
    g["accessors"], fogli = [g["accessors"][i] for i in usati], [fogli[i] for i in usati]
    scrivi(file, g, fogli)


def sonde(file, righe):
    """Dove stava ogni sonda di `cuoci_luce.sonde`, rilette dal modello: la seconda UV dice quale texel usa ogni punto."""
    g, corpo = leggi(file)
    p, n, t, f, base = [], [], [], [], 0
    for m in g["meshes"]:
        for pezzo in m["primitives"]:
            a = pezzo["attributes"]
            uv = dati(g, corpo, a["TEXCOORD_1"])
            t.append(np.floor(uv[:, 1] * righe).astype(int) * cl.LARGA + np.floor(uv[:, 0] * cl.LARGA).astype(int))
            p.append(dati(g, corpo, a["POSITION"]))
            n.append(dati(g, corpo, a["NORMAL"]))
            f.append(dati(g, corpo, pezzo["indices"]).reshape(-1, 3).astype(int) + base)
            base += len(p[-1])
    p, n, t, f = (np.concatenate(q).astype(float if i < 2 else int) for i, q in enumerate((p, n, t, f)))
    p, n = (q[:, [0, 2, 1]] * (1, -1, 1) for q in (p, n))
    usate, qui = np.unique(t, return_inverse=True)
    conta = np.bincount(qui)
    media = lambda q, chi=qui, c=conta: np.stack([np.bincount(chi, q[:, i]) for i in range(3)], 1) / c[:, None]
    dove, normali = media(p), media(n)
    normali /= np.maximum(np.linalg.norm(normali, axis=1, keepdims=True), 1e-9)
    chi = qui[f].ravel()
    verso = media(np.repeat(p[f].mean(1), 3, 0), chi, np.bincount(chi, minlength=len(usate))) - dove
    lungo = np.maximum(np.linalg.norm(verso, axis=1, keepdims=True), 1e-9)
    dove = dove + normali * 0.004 + verso / lungo * np.minimum(lungo * 0.35, 0.010)
    h = qui[f]
    return usate, dove, normali, np.r_[h[:, :2], h[:, 1:], h[:, [2, 0]]]


if __name__ == "__main__":
    nome, oggetto = sys.argv[1], sys.argv[2]
    if oggetto == "ANTE":
        sys.argv[2:3] = ["", *["0"] * 6]
    scatola = [float(v) for v in sys.argv[3:9]]
    campioni = int(sys.argv[9]) if len(sys.argv) > 9 else 256
    modello, luce = cl.CARTELLA / f"{nome}.glb", cl.CARTELLA / f"{nome}_luce.exr"
    if oggetto == "ANTE":
        togli(modello, "", girate=ante(nome))
        togli(cl.CARTELLA / f"{nome}_ombra.glb", "Ombra", girate=ante(nome))
    elif scatola[0] < scatola[1]:  # una scatola vuota (0 0 0 0 0 0) rifà solo la luce
        togli(modello, oggetto, scatola)
        togli(cl.CARTELLA / f"{nome}_ombra.glb", "Ombra", scatola)
    if campioni:
        stanza = importlib.import_module(nome)
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=str(modello))
        stanza.fuori()
        vecchia = bpy.data.images.load(str(luce))
        strati = 2 + len(cl.ORE_SOLE)
        righe = vecchia.size[1] // strati
        prima = np.empty(vecchia.size[0] * vecchia.size[1] * 4, "f4")
        vecchia.pixels.foreach_get(prima)
        prima = prima.reshape(righe * strati, cl.LARGA, 4)[::-1, :, :3].reshape(strati, -1, 3).copy()
        cl.ricuoci(sonde(modello, righe), stanza, prima, righe, Path(sys.argv[10]) / luce.name if len(sys.argv) > 10 else luce, campioni)
