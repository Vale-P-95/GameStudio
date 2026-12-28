"""Controlla che la luce cotta di una stanza sia attaccata alla maglia giusta.

    python controlla_luce.py STANZA.glb STANZA_luce.exr

Ogni punto della maglia legge un solo pixel dell'EXR (cuoci_luce.py). Se l'uno viene rifatto senza
l'altro la luce finisce a chiazze sui muri: qui si misura quanto cambia il cielo fra due punti vicini
dello stesso muro, che con la luce giusta è quasi niente. Esce con errore se un materiale salta.
"""
import json
import struct
import sys

import bpy
import numpy as np

STRATI, SALTO = 8, 0.5
TIPI = {5126: np.float32, 5123: np.uint16, 5125: np.uint32, 5121: np.uint8}
NUMERI = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


def apri(percorso):
    crudo = open(percorso, "rb").read()
    lungo = struct.unpack("<I", crudo[12:16])[0]
    j, dati = json.loads(crudo[20:20 + lungo]), crudo[28 + lungo:]

    def leggi(i):
        a = j["accessors"][i]
        v = j["bufferViews"][a["bufferView"]]
        k = NUMERI[a["type"]]
        return np.frombuffer(dati, TIPI[a["componentType"]], a["count"] * k,
                             v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k)
    return j, leggi


if __name__ == "__main__":
    j, leggi = apri(sys.argv[1])
    foglio = bpy.data.images.load(sys.argv[2])
    largo, alto = foglio.size
    luce = np.empty(largo * alto * foglio.channels, "f4")
    foglio.pixels.foreach_get(luce)
    luce = luce.reshape(alto, largo, -1)[::-1, :, :3]
    righe, male = alto // STRATI, 0
    for m in j["meshes"]:
        for p in m["primitives"]:
            uv = leggi(p["attributes"]["TEXCOORD_1"])
            f = leggi(p["indices"]).ravel().reshape(-1, 3)
            cielo = luce[(uv[:, 1] * righe).astype(int), (uv[:, 0] * largo).astype(int)].mean(1)
            salto = float(np.median(np.abs(cielo[f[:, 0]] - cielo[f[:, 1]]) / (cielo[f].mean(1) + 1e-3)))
            male += salto > SALTO
            print(f"{m['name']:22s} {j['materials'][p['material']]['name']:10s} salto mediano {salto:.3f}", "<<<" if salto > SALTO else "")
    sys.exit(1 if male else 0)
