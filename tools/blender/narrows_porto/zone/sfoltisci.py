"""Sfoltisce i triangoli di un .glb entro un errore in metri: dove togliere un punto sposta la superficie meno di cosi', il punto va via.

Serve `meshoptimizer` (lo stesso che usa Godot per i suoi livelli). Normali e colori contano nell'errore: luce e tinte restano al loro posto.
"""
import json
import struct

import numpy as np

TIPI = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
LARGO = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
PESO_NORMALE, PESO_COLORE = 0.02, 0.04  # metri di errore per una normale girata di 1 radiante, o un colore da 0 a 1


def sfoltisci(percorso, errore, salta=lambda nome: False):
    """Riscrive il file. `errore(nome, punti)`: quanto si puo' sbagliare li' (m). Ritorna i triangoli prima e dopo, per nome."""
    import ctypes as C

    import meshoptimizer as mo
    from meshoptimizer.simplifier import lib

    # il pacchetto (0.2.30a0) non dichiara gli argomenti di questa funzione: senza, ctypes rifiuta l'errore
    interi, reali = C.POINTER(C.c_uint), C.POINTER(C.c_float)
    lib.meshopt_simplifyWithAttributes.argtypes = [interi, interi, C.c_size_t, reali, C.c_size_t, C.c_size_t, reali, C.c_size_t, reali, C.c_size_t, C.POINTER(C.c_ubyte), C.c_size_t, C.c_float, C.c_uint, reali]
    lib.meshopt_simplifyWithAttributes.restype = C.c_size_t

    dati = open(percorso, "rb").read()
    lungo = struct.unpack_from("<I", dati, 12)[0]
    g, corpo = json.loads(dati[20:20 + lungo]), dati[28 + lungo:]
    nuovo, viste, voci, conti = bytearray(), [], [], {}

    def leggi(i):
        a = g["accessors"][i]
        v = g["bufferViews"][a["bufferView"]]
        assert "byteStride" not in v and "sparse" not in a
        q = np.frombuffer(corpo, TIPI[a["componentType"]], a["count"] * LARGO[a["type"]], v.get("byteOffset", 0) + a.get("byteOffset", 0))
        return q.reshape(a["count"], -1)

    def scrivi(i, q):
        a = dict(g["accessors"][i])  # una voce nuova: maglie diverse possono dividersi la stessa
        nuovo.extend(b"\0" * (-len(nuovo) % 4))
        q = np.ascontiguousarray(q)
        viste.append({"buffer": 0, "byteOffset": len(nuovo), "byteLength": q.nbytes, "target": 34963 if a["type"] == "SCALAR" else 34962})
        nuovo.extend(q.tobytes())
        a.update(bufferView=len(viste) - 1, count=len(q), componentType={v: k for k, v in TIPI.items()}[q.dtype.type])
        a.pop("byteOffset", None)
        if "min" in a:
            a["min"], a["max"] = q.min(0).tolist(), q.max(0).tolist()
        voci.append(a)
        return len(voci) - 1

    for m in g["meshes"]:
        for p in m["primitives"]:
            campi = {n: leggi(i) for n, i in p["attributes"].items()}
            facce = leggi(p["indices"]).ravel().astype(np.uint32)
            prima = len(facce) // 3
            if not salta(m["name"], g["materials"][p["material"]]["name"]):
                punti = campi["POSITION"].astype(np.float32)
                tinta = campi["COLOR_0"].astype(np.float32)[:, :3]
                tinta = tinta / (np.iinfo(campi["COLOR_0"].dtype).max if campi["COLOR_0"].dtype.kind == "u" else 1)
                segni = np.ascontiguousarray(np.c_[campi["NORMAL"], tinta], dtype=np.float32)
                scala = mo.simplify_scale(punti)
                pesi = np.array([PESO_NORMALE] * 3 + [PESO_COLORE] * 3, np.float32) / np.float32(scala)
                tetto = errore(m["name"], punti)
                fuori = []
                for e in np.unique(tetto):  # ogni triangolo con l'errore del suo punto piu' esigente
                    parte = facce.reshape(-1, 3)[tetto[facce.reshape(-1, 3)].min(1) == e].ravel()
                    if not len(parte):
                        continue
                    esito = np.empty_like(parte)
                    n = mo.simplify_with_attributes(esito, parte, punti, segni, pesi, target_index_count=3, target_error=float(e / scala),
                                                    options=mo.SIMPLIFY_LOCK_BORDER if len(np.unique(tetto)) > 1 else 0)
                    fuori.append(esito[:n])
                facce = np.concatenate(fuori)
            usati, facce = np.unique(facce, return_inverse=True)
            p["attributes"] = {n: scrivi(i, campi[n][usati]) for n, i in p["attributes"].items()}
            p["indices"] = scrivi(p["indices"], facce.ravel().astype(np.uint16 if len(usati) < 65535 else np.uint32)[:, None])
            a, b = conti.get(m["name"], (0, 0))
            conti[m["name"]] = (a + prima, b + len(facce) // 3)
    g["bufferViews"], g["accessors"] = viste, voci
    nuovo.extend(b"\0" * (-len(nuovo) % 4))
    g["buffers"] = [{"byteLength": len(nuovo)}]
    testo = json.dumps(g, separators=(",", ":"), ensure_ascii=False).encode()
    testo += b" " * (-len(testo) % 4)
    with open(percorso, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(testo) + len(nuovo)) + struct.pack("<I4s", len(testo), b"JSON") + testo + struct.pack("<I4s", len(nuovo), b"BIN\0") + nuovo)
    return conti
