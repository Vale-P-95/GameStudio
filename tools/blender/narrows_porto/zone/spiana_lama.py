"""Rimette in parete la lama di roccia dietro la locanda: il taglio della rupe a x = 3,95 sporgeva come un foglio piegato fino al prato.

    python3 spiana_lama.py     (corregge cantina_rupe.glb; rilanciarlo non cambia altro; da ripetere dopo cantina_rupe.py)

I punti attorno al taglio che sporgono oltre la roccia ai due lati tornano alla sua profondita'; le normali si rifanno.
"""
import json
import struct

import numpy as np

from passaggi import AMBIENTI, apri, dati, onda

FILE, FOGLIO = AMBIENTI / "narrows_porto/cantina_rupe.glb", "rupe_nord_1"
TAGLIO, VICINO, ALTO = 3.95, 0.45, (22.6, 34.0)  # x del taglio, mezza larghezza, quote (m)


def main():
    j, blocco = apri(FILE)
    p = next(j["meshes"][n["mesh"]] for n in j["nodes"] if n["name"] == FOGLIO)["primitives"][0]
    v = dati(j, blocco, p["attributes"]["POSITION"]).copy()
    n = dati(j, blocco, p["attributes"]["NORMAL"]).copy()
    f = dati(j, blocco, p["indices"]).reshape(-1, 3).astype(int)
    accanto = (np.abs(v[:, 0] - TAGLIO) > VICINO) & (np.abs(v[:, 0] - TAGLIO) < 1.5)
    mossi = np.zeros(len(v), bool)
    for i in np.nonzero((np.abs(v[:, 0] - TAGLIO) <= VICINO) & (v[:, 1] > ALTO[0]) & (v[:, 1] < ALTO[1]))[0]:
        fianchi = []
        for lato in (-1, 1):
            k = accanto & ((v[:, 0] - TAGLIO) * lato > 0) & (np.abs(v[:, 1] - v[i, 1]) < 0.6)
            if k.sum() > 3:
                fianchi.append(np.percentile(v[k, 2], 60))
        if len(fianchi) == 2:
            t = (v[i, 0] - TAGLIO) / (2 * VICINO) + 0.5
            z = fianchi[0] * (1 - t) + fianchi[1] * t + (onda(v[i : i + 1, :2], 0.5, 91)[0] - 0.5) * 0.25
            if v[i, 2] > z + 0.15:
                v[i, 2], mossi[i] = z, True
    for a, b, c in f[mossi[f].any(1)]:
        q = np.cross(v[b] - v[a], v[c] - v[a])
        if np.linalg.norm(q) > 1e-7:
            n[[a, b, c]] = q / np.linalg.norm(q)
    nuovo = bytearray(blocco)
    for nome, x in (("POSITION", v), ("NORMAL", n)):
        a = j["accessors"][p["attributes"][nome]]
        da = j["bufferViews"][a["bufferView"]].get("byteOffset", 0) + a.get("byteOffset", 0)
        nuovo[da : da + x.nbytes] = np.float32(x).tobytes()
        if "min" in a:
            a["min"], a["max"] = x.min(0).tolist(), x.max(0).tolist()
    testo = json.dumps(j, separators=(",", ":")).encode()
    testo += b" " * (-len(testo) % 4)
    FILE.write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(testo) + len(nuovo)) + struct.pack("<I4s", len(testo), b"JSON") + testo + struct.pack("<I4s", len(nuovo), b"BIN\0") + nuovo)
    print("punti spostati", mossi.sum())


if __name__ == "__main__":
    main()
