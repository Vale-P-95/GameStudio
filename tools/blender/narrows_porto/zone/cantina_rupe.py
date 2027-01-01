"""La rupe della riva senza le falde che attraversavano la cantina sul mare.

    python3 cantina_rupe.py CARTELLA_NARROWS_RIVA USCITA.glb

La cantina e' scavata dietro la rupe disegnata per il porto, e tre pezzi di quella (rupe_nord_1, 2 e 5) le passavano dentro come tende
di pietra; altri due tratti ne chiudevano a vista la bocca sulla cengia e la porta sul mare, dove pero' si passava. Qui si tolgono solo i triangoli dentro quei vuoti: il resto e' lo stesso file, byte per byte. riva_porto.glb non
cambia, perche' il porto senza le zone nuove ne ha bisogno intero; nella scena a zone i tre pezzi si lasciano fuori e questo li sostituisce.
Non serve Blender.
"""

import json
import struct
import sys
from pathlib import Path

import numpy as np
from shapely import contains_xy
from shapely.geometry import Polygon

PEZZI = ("rupe_nord_1", "rupe_nord_2", "rupe_nord_5")
SALONE = [(3, 52), (18.5, 52), (23, 56), (23, 60), (18, 65), (4.9, 65), (4.9, 58.4), (3, 58.4)]  # come in scaletta.py
CUPOLA = [(5, 53.5), (21, 53.5), (21, 63.5), (5, 63.5)]
PORTE = ((1, 4.3, 49.6, 52.4, 0.5, 5.2), (4.3, 6.4, 50.6, 52.4, 0.5, 5.2), (0.6, 3.4, 54.4, 58.4, -1.5, 4.6),
         (2.75, 5.2, 58.3, 59.5, -1.5, 8.7), (2.75, 5.2, 51.0, 54.4, 0.5, 8.7))  # la bocca, la sua svasatura, il mare; la parete di qua e di la' della barca: x, y, z
SPORGENTI = ((-0.5, 4.85, 48.6, 52.4, 0.45, 5.3), (-0.5, 2.9, 49.0, 54.3, 0.3, 5.3))  # quello che restava a mezz'aria davanti alla bocca: ora li' c'e' la roccia di riempimenti.py
GRIGLIA = np.array([(a, b, 12 - a - b) for a in range(13) for b in range(13 - a)]) / 12
MARGINE = 0.35  # la roccia della grotta si ritira fin qui dietro il grigio
TIPI = {5121: "u1", 5123: "<u2", 5125: "<u4"}


def main(riva, uscita):
    b = (Path(riva) / "riva_porto.glb").read_bytes()
    n = struct.unpack("<I", b[12:16])[0]
    j, dati = json.loads(b[20 : 20 + n]), b[28 + n :]
    assert "KHR_draco_mesh_compression" not in j.get("extensionsUsed", [])
    sala, cupola = (Polygon(p).buffer(MARGINE) for p in (SALONE, CUPOLA))
    fuori = dict(asset=j["asset"], scene=0, scenes=[dict(nodes=[0, 1, 2])], nodes=[], meshes=[], materials=j["materials"], accessors=[], bufferViews=[])
    corpo = bytearray()

    def crudo(i):
        a = j["accessors"][i]
        v = j["bufferViews"][a["bufferView"]]
        da = v.get("byteOffset", 0) + a.get("byteOffset", 0)
        largo = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]] * {5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4}[a["componentType"]]
        assert v.get("byteStride", largo) == largo
        return a, dati[da : da + largo * a["count"]]

    def aggiungi(a, pezzo, meta):
        corpo.extend(b"\0" * (-len(corpo) % 4))
        fuori["bufferViews"].append(dict(buffer=0, byteOffset=len(corpo), byteLength=len(pezzo), target=meta))
        corpo.extend(pezzo)
        fuori["accessors"].append({k: v for k, v in a.items() if k != "byteOffset"} | dict(bufferView=len(fuori["bufferViews"]) - 1))
        return len(fuori["accessors"]) - 1

    for nodo in (q for q in j["nodes"] if q.get("name") in PEZZI):
        assert not {"translation", "rotation", "scale", "matrix"} & set(nodo)
        parti = []
        for q in j["meshes"][nodo["mesh"]]["primitives"]:
            p = np.frombuffer(crudo(q["attributes"]["POSITION"])[1], "<f4").reshape(-1, 3)
            a, pezzo = crudo(q["indices"])
            f = np.frombuffer(pezzo, TIPI[a["componentType"]]).reshape(-1, 3)
            x, z, y = p[:, 0], p[:, 1], -p[:, 2]
            vuoto = contains_xy(sala, x, y) & (z < 8.4 + MARGINE) & (z > -1.6) | contains_xy(cupola, x, y) & (z < 10 + MARGINE) & (z > 8)
            for x0, x1, y0, y1, z0, z1 in PORTE:
                vuoto |= (x > x0) & (x < x1) & (y > y0) & (y < y1) & (z > z0) & (z < z1)
            via = vuoto[f].any(1)
            grandi = np.flatnonzero(~via)  # una faccia grande puo' attraversare la bocca senza avere un vertice dentro
            dentro = np.einsum("gk,fkc->fgc", GRIGLIA, p[f[grandi]])
            x, z, y = dentro[..., 0], dentro[..., 1], -dentro[..., 2]
            for x0, x1, y0, y1, z0, z1 in SPORGENTI:
                via[grandi] |= ((x > x0) & (x < x1) & (y > y0) & (y < y1) & (z > z0) & (z < z1)).any(1)
            resta = f[~via]
            print(nodo["name"], len(f), "->", len(resta), "triangoli")
            parti.append(dict(material=q["material"], attributes={k: aggiungi(*crudo(i), 34962) for k, i in q["attributes"].items()},
                              indices=aggiungi(a | dict(count=resta.size), resta.tobytes(), 34963)))
        fuori["meshes"].append(dict(name=nodo["name"], primitives=parti))
        fuori["nodes"].append(dict(name=nodo["name"], mesh=len(fuori["meshes"]) - 1))
    for a in fuori["accessors"]:  # minimo e massimo degli indici non servono e non sarebbero piu' veri
        if a["type"] == "SCALAR":
            a.pop("min", None), a.pop("max", None)
    corpo.extend(b"\0" * (-len(corpo) % 4))
    fuori["buffers"] = [dict(byteLength=len(corpo))]
    testo = json.dumps(fuori, separators=(",", ":")).encode()
    testo += b" " * (-len(testo) % 4)
    Path(uscita).write_bytes(struct.pack("<III", 0x46546C67, 2, 28 + len(testo) + len(corpo)) + struct.pack("<II", len(testo), 0x4E4F534A) + testo
                             + struct.pack("<II", len(corpo), 0x004E4942) + corpo)


if __name__ == "__main__":
    main(*sys.argv[1:])
