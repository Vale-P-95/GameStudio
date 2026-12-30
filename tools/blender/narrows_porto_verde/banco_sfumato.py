"""Insabbia i due bordi dritti del banco di roccia dell'angolo di marea, dove la sua maglia finisce contro la spiaggia.

    python3 banco_sfumato.py ANGOLO.glb

Le quote delle due maglie combaciano gia'; cambiava di colpo la materia, da roccia piena a sabbia, e dalla spiaggia si vedeva una lastra
tagliata col righello. Qui la sabbia sale sul banco a lingue: prima negli avvallamenti, per ultimo sui denti degli strati. Tocca solo i
colori del terreno (R = roccia, G = bagnato), quindi alghe, patelle e collisioni restano dove sono. Rifarlo non cambia nulla di piu'.
"""
import json
import struct
import sys

import numpy as np
from scipy.ndimage import gaussian_filter, zoom

OVEST, SUD = 11.5, 8.0  # i due bordi, in metri di Godot
UMIDA = 0.27  # la sabbia della spiaggia li' accanto
FATTO = "banco_sfumato"


def macchie(forma, passi, caso):
    """Rumore morbido fra -1 e 1, a grana di `passi` nodi."""
    grana = caso.uniform(-1, 1, [int(n / passi) + 3 for n in forma])
    return zoom(grana, passi, order=3)[: forma[0], : forma[1]]


def scoperta(x, z, y):
    """Quanta roccia resta scoperta (0-1) su una griglia di nodi."""
    caso = np.random.default_rng(1230)
    lontano = np.minimum(x - OVEST, SUD - z)
    denti = y - gaussian_filter(y, 9)
    lingue = 0.75 * macchie(x.shape, 24, caso) + 0.35 * macchie(x.shape, 9, caso)
    t = np.clip((lontano - 1.15 + lingue + denti * 9.0) / 0.55, 0, 1) * np.clip(lontano / 0.35, 0, 1)
    return t * t * (3 - 2 * t)


def vista(gltf, corpo, quale):
    a = gltf["accessors"][quale]
    b = gltf["bufferViews"][a["bufferView"]]
    tipo = {5126: np.float32, 5123: np.uint16, 5121: np.uint8}[a["componentType"]]
    larga = {"VEC3": 3, "VEC4": 4}[a["type"]]
    da = b.get("byteOffset", 0) + a.get("byteOffset", 0)
    assert b.get("byteStride", 0) in (0, larga * np.dtype(tipo).itemsize), "dati intrecciati"
    return np.frombuffer(corpo, tipo, a["count"] * larga, da).reshape(-1, larga)


def main(dove):
    dati = open(dove, "rb").read()
    lungo = struct.unpack_from("<I", dati, 12)[0]
    gltf = json.loads(dati[20 : 20 + lungo])
    if gltf["asset"].get("extras", {}).get(FATTO):
        return print("gia' sfumato")
    corpo = bytearray(dati[28 + lungo :])
    pezzo = next(m for m in gltf["meshes"] if m["name"] == "terreno")["primitives"][0]["attributes"]
    p, c = vista(gltf, corpo, pezzo["POSITION"]), vista(gltf, corpo, pezzo["COLOR_0"])
    pieno = 1.0 if c.dtype == np.float32 else np.iinfo(c.dtype).max
    xs, i = np.unique(p[:, 0].round(3), return_inverse=True)
    zs, j = np.unique(p[:, 2].round(3), return_inverse=True)
    alto = np.zeros((len(xs), len(zs)))
    alto[i, j] = p[:, 1]
    resta = scoperta(*np.meshgrid(xs, zs, indexing="ij"), alto)[i, j]
    c[:, 0] = (c[:, 0] * resta).astype(c.dtype)
    c[:, 1] = (c[:, 1] * resta + np.minimum(c[:, 1], UMIDA * pieno) * (1 - resta)).astype(c.dtype)
    gltf["asset"].setdefault("extras", {})[FATTO] = True
    testa = json.dumps(gltf, separators=(",", ":")).encode()
    testa += b" " * (-len(testa) % 4)
    with open(dove, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, 28 + len(testa) + len(corpo)))
        f.write(struct.pack("<II", len(testa), 0x4E4F534A) + testa)
        f.write(struct.pack("<II", len(corpo), 0x004E4942) + corpo)
    print("roccia scoperta: da", round(float((c[:, 0] > 0).mean()), 2))


if __name__ == "__main__":
    main(sys.argv[1])
