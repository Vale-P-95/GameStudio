"""Riscrive il rosso dei vertici di "spiaggia" in riva_porto.glb, senza Blender e senza toccare altro.

Il rosso dice a sabbia.gdshader quanto sono lontane le pozze (0,5 = lontane). Ai bordi deve restare 0,5, come nel
fondale che continua oltre: se scende, lo shader stende sabbia scura da pozza e si vede una cornice (E-292).
Stessa formula di posa_porto.py. Uso: python3 tinta_spiaggia.py riva_porto.glb
"""
import json
import struct
import sys

import numpy as np

AX0, AX1, AZ = 11.5, 24.5, 8.0  # l'angolo di marea, come in posa_porto.py


def vista(dati, doc, inizio, quale):
    a = doc["accessors"][quale]
    tipo = {5126: "<f4", 5123: "<u2"}[a["componentType"]]
    largo = {"VEC3": 3, "VEC4": 4}[a["type"]]
    da = inizio + doc["bufferViews"][a["bufferView"]].get("byteOffset", 0) + a.get("byteOffset", 0)
    return np.frombuffer(dati, tipo, a["count"] * largo, da).reshape(-1, largo)


def rosso(x, z):
    fuori = np.hypot(np.maximum(np.maximum(AX0 - x, x - AX1), 0), np.maximum(z - AZ, 0))
    t = np.clip(fuori / 2.5, 0, 1)
    return 0.5 * t * t * (3 - 2 * t)


def main(percorso):
    dati = bytearray(open(percorso, "rb").read())
    lungo = struct.unpack_from("<I", dati, 12)[0]
    doc = json.loads(dati[20 : 20 + lungo])
    pezzi = next(m for m in doc["meshes"] if m["name"] == "spiaggia")["primitives"][0]["attributes"]
    p = vista(dati, doc, 28 + lungo, pezzi["POSITION"])
    c = vista(dati, doc, 28 + lungo, pezzi["COLOR_0"])
    nuovo = np.round(rosso(p[:, 0], p[:, 2]) * 65535).astype(np.uint16)
    # lontano dai bordi il rosso era gia' giusto: se non torna, la formula non e' piu' quella di posa_porto.py
    x, z = p[:, 0], p[:, 2]
    dentro = (x > 6) & (x < 52) & (z < 30)
    scarto = np.abs(nuovo[dentro].astype(int) - c[dentro, 0]).max() / 65535
    if scarto > 0.002:
        sys.exit(f"il rosso lontano dai bordi non corrisponde ({scarto:.3f}): niente scritto")
    print("vertici cambiati:", int((np.abs(nuovo.astype(int) - c[:, 0]) > 64).sum()), "su", len(c))
    c[:, 0] = nuovo
    open(percorso, "wb").write(dati)


if __name__ == "__main__":
    main(sys.argv[1])
