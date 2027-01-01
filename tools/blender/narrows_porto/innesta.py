"""Mette in un modello già finito i pezzi rifatti, senza toccare gli altri.

    from innesta import innesta
    innesta("discesa.glb", "nuovi.glb", ["FuneAlta", "Lontano_FuneAlta"])

Rifare tutto il modello dal suo script sposta di qualche millimetro pietre e assi approvate, perché i pezzi comuni cambiano nel
tempo. Qui si sostituisce solo la maglia dei nodi chiamati per nome; il resto del file resta identico, byte per byte.
`aggiungi`: il pezzo nuovo si somma a quello che c'è, invece di prenderne il posto.
"""
import json
import struct
from pathlib import Path

TIPI = {5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4}
QUANTI = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


def leggi(file):
    b = Path(file).read_bytes()
    n = struct.unpack("<I", b[12:16])[0]
    return json.loads(b[20:20 + n]), b[28 + n:]


def fetta(g, corpo, i):
    a = g["accessors"][i]
    v = g["bufferViews"][a["bufferView"]]
    passo = TIPI[a["componentType"]] * QUANTI[a["type"]]
    assert v.get("byteStride", passo) == passo, "accessor intrecciati"
    da = v.get("byteOffset", 0) + a.get("byteOffset", 0)
    return corpo[da:da + a["count"] * passo], v.get("target")


def usati(pezzo):
    return [("indices", pezzo["indices"])] + list(pezzo["attributes"].items())


def innesta(dove, nuovi, nomi, aggiungi=False):
    g, corpo = leggi(dove)
    h, altro = leggi(nuovi)
    nodi, venuti = {n.get("name"): n for n in g["nodes"]}, {n.get("name"): n for n in h["nodes"]}
    materiali = [m["name"] for m in g["materials"]]
    fette = {}  # accessor nuovo -> (byte, target)
    for nome in nomi:
        qui, la = nodi[nome], venuti[nome]
        for k in ("translation", "rotation", "scale"):
            assert qui.get(k) == la.get(k), f"{nome}: l'origine è cambiata"
        pezzi = []
        for p in h["meshes"][la["mesh"]]["primitives"]:
            p = {**p, "attributes": dict(p["attributes"])}
            for k, i in usati(p):
                a = {c: w for c, w in h["accessors"][i].items() if c not in ("bufferView", "byteOffset")}
                g["accessors"].append(a)
                fette[len(g["accessors"]) - 1] = fetta(h, altro, i)
                if k == "indices":
                    p["indices"] = len(g["accessors"]) - 1
                else:
                    p["attributes"][k] = len(g["accessors"]) - 1
            if "material" in p:
                m = h["materials"][p["material"]]["name"]
                if m not in materiali:
                    materiali.append(m)
                    g["materials"].append(h["materials"][p["material"]])
                p["material"] = materiali.index(m)
            pezzi.append(p)
        maglia = g["meshes"][qui["mesh"]]
        maglia["primitives"] = maglia["primitives"] + pezzi if aggiungi else pezzi
    scrivi(dove, g, corpo, fette)
    return {n: sum(g["accessors"][p["indices"]]["count"] // 3 for p in g["meshes"][nodi[n]["mesh"]]["primitives"]) for n in nomi}


def scrivi(dove, g, corpo, fette):
    """Restano solo gli accessor che qualcuno usa, nell'ordine di prima. `fette`: quelli che non stanno in `corpo`."""
    vivi = sorted({i for m in g["meshes"] for p in m["primitives"] for _, i in usati(p)})
    numero, fuori, viste, acc = {v: k for k, v in enumerate(vivi)}, bytearray(), [], []
    for i in vivi:
        byte, che = fette.get(i) or fetta(g, corpo, i)
        viste.append({"buffer": 0, "byteOffset": len(fuori), "byteLength": len(byte), **({"target": che} if che else {})})
        a = {k: w for k, w in g["accessors"][i].items() if k != "byteOffset"}
        acc.append({**a, "bufferView": len(viste) - 1})
        fuori += byte + b"\0" * (-len(byte) % 4)
    for m in g["meshes"]:
        for p in m["primitives"]:
            p["indices"] = numero[p["indices"]]
            p["attributes"] = {k: numero[i] for k, i in p["attributes"].items()}
    g["accessors"], g["bufferViews"], g["buffers"] = acc, viste, [{"byteLength": len(fuori)}]
    testo = json.dumps(g, separators=(",", ":")).encode()
    testo += b" " * (-len(testo) % 4)
    Path(dove).write_bytes(struct.pack("<III", 0x46546C67, 2, 28 + len(testo) + len(fuori)) + struct.pack("<II", len(testo), 0x4E4F534A) + testo
                           + struct.pack("<II", len(fuori), 0x004E4942) + bytes(fuori))
