"""Appoggia il collare dei camini tondi del kit (round_chimney) nei .glb gia' fatti, senza riesportarli.

Il collare di pietre in cima alla canna era vuoto dentro e non toccava niente. I primi due anelli del comignolo si allargano
e scendono fino alla testa della canna: la sua base diventa il cono che regge le pietre. E' lo stesso spostamento fatto in
tools/blender/village_kit/parts.py (CHIMNEY_SEAT). Cambiano solo posizioni e normali di quegli anelli, e i limiti dichiarati:
triangoli, UV, colori e materiali restano gli stessi.

Uso:  python3 tools/pipelines/chimney_collar_fix.py [--check] <file .glb o cartella> [...]
      --check  sola lettura: elenca i modelli col difetto (uscita 1 se ce ne sono)
Rifarlo e' innocuo: un comignolo gia' corretto ha un'altra altezza e non viene piu' riconosciuto. Servono numpy e scipy.
"""
import glob
import json
import os
import struct
import sys

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

SEAT = ((0, .11, -.11), (.16, .03, .15))         # anello di partenza, quanto esce dal raggio alto della canna, quota nuova (CHIMNEY_SEAT in parts.py)
HEIGHT, CAP = .42, 1.35                           # altezza del comignolo e larghezza della sua tesa rispetto alla canna
LEVELS = ((0, .16, .17, .24, .42), (0, .17, .42))  # quote degli anelli: LOD0 e LOD1, poi LOD2
EPS = .0015
TYPES = {5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}
WIDTH = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


class Glb:
    def __init__(self, path):
        self.path, self.raw = path, bytearray(open(path, "rb").read())
        size = struct.unpack("<I", self.raw[12:16])[0]
        self.json, self.start = json.loads(self.raw[20:20 + size]), 28 + size

    def view(self, index):
        """Vista scrivibile sui dati di un accessor."""
        a = self.json["accessors"][index]
        v, k = self.json["bufferViews"][a["bufferView"]], WIDTH[a["type"]]
        assert v.get("byteStride", 0) in (0, k * np.dtype(TYPES[a["componentType"]]).itemsize), "dati intrecciati"
        return np.frombuffer(self.raw, TYPES[a["componentType"]], a["count"] * k, self.start + v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k)

    def save(self):
        text = json.dumps(self.json, separators=(",", ":"), ensure_ascii=False).encode()
        text += b" " * (-len(text) % 4)
        rest = bytes(self.raw[self.start - 8:])
        with open(self.path, "wb") as out:
            out.write(bytes(self.raw[:8]) + struct.pack("<II", 20 + len(text) + len(rest), len(text)) + b"JSON" + text + rest)


def pieces(pos, tri):
    """Vertici di ogni gruppo di facce collegate, saldando quelli nello stesso punto; etichetta di saldatura a parte."""
    _, weld = np.unique(np.round(pos * 2000).astype(np.int64), axis=0, return_inverse=True)
    weld = weld.ravel()
    t = weld[tri]
    a, b = np.r_[t[:, 0], t[:, 1]], np.r_[t[:, 1], t[:, 2]]
    n = weld.max() + 1
    label = connected_components(coo_matrix((np.ones(len(a), bool), (a, b)), shape=(n, n)), directed=False)[1][weld]
    order = np.argsort(label, kind="stable")
    return np.split(order, np.flatnonzero(np.diff(label[order])) + 1), weld


def cap_of(p):
    """Asse, quota di base e raggio della canna se i punti sono quelli di un comignolo da correggere, altrimenti None."""
    low, high = p[:, 1].min(), p[:, 1].max()
    if len(p) > 80 or abs(high - low - HEIGHT) > EPS:
        return None
    up = p[:, 1] - low
    if not any(all(np.min(np.abs(up - z)) < EPS for z in rings) and max(min(abs(q - z) for z in rings) for q in up) < EPS for rings in LEVELS):
        return None
    tip = p[up > HEIGHT - EPS]
    axis = tip[0, [0, 2]]
    far = np.hypot(*(p[:, [0, 2]] - axis).T)
    base, brim = far[up < EPS], far[np.abs(up - .17) < EPS]
    if np.ptp(tip, axis=0).max() > EPS or np.ptp(base) > EPS or np.ptp(brim) > EPS or abs(brim[0] / base[0] - CAP / .9) > .01:
        return None
    return axis, low, base[0] / .9


def smooth_normals(pos, tri, weld, members):
    """Normali medie per area delle facce attorno a ogni punto saldato."""
    face = np.cross(pos[tri[:, 1]] - pos[tri[:, 0]], pos[tri[:, 2]] - pos[tri[:, 0]])
    total = np.zeros((weld.max() + 1, 3))
    for k in range(3):
        np.add.at(total, weld[tri[:, k]], face)
    n = total[weld[members]]
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)


def fix(path, write):
    glb, found = Glb(path), []
    for mesh in glb.json["meshes"]:
        for prim in mesh["primitives"]:
            if prim.get("mode", 4) != 4 or "indices" not in prim or "NORMAL" not in prim["attributes"]:
                continue
            where = glb.json["accessors"][prim["attributes"]["POSITION"]]
            if where["componentType"] != 5126:
                continue
            pos, tri = glb.view(prim["attributes"]["POSITION"]), glb.view(prim["indices"]).reshape(-1, 3).astype(np.int64)
            groups, weld = pieces(pos, tri)
            for group in groups:
                cap = cap_of(pos[group])
                if cap is None:
                    continue
                axis, low, radius = cap
                found.append((radius, axis[0], low, axis[1]))
                if not write:
                    continue
                up, moved = pos[group, 1] - low, []
                for old, wider, new in SEAT:
                    ring = group[np.abs(up - old) < EPS]
                    out = pos[ring][:, [0, 2]] - axis
                    out /= np.linalg.norm(out, axis=1, keepdims=True)
                    pos[ring[:, None], [0, 2]] = axis + out * (radius + wider)
                    pos[ring, 1] = low + new
                    moved.append(ring)
                ring = np.concatenate(moved)
                mine = tri[np.isin(tri[:, 0], group)]
                touched = np.unique(mine[np.isin(mine, ring).any(1)])
                glb.view(prim["attributes"]["NORMAL"])[touched] = smooth_normals(pos, mine, weld, touched)
            if write and found:
                where["min"], where["max"] = pos.min(0).tolist(), pos.max(0).tolist()
    if write and found:
        glb.save()
    return found


def main(args):
    check = "--check" in args
    paths = [a for a in args if not a.startswith("--")]
    if not paths:
        sys.exit(__doc__)
    files = sorted({f for p in paths for f in (glob.glob(os.path.join(p, "**", "*.glb"), recursive=True) if os.path.isdir(p) else [p])})
    hit = 0
    for f in files:
        try:
            found = fix(f, not check)
        except (ValueError, KeyError, AssertionError, struct.error) as error:
            print("SALTATO", f, repr(error))
            continue
        if found:
            hit += 1
            print("DA CORREGGERE" if check else "CORRETTO", f, len(found), " ".join("r%.2f@(%.2f %.2f %.2f)" % c for c in found))
    print("%d modelli %s su %d" % (hit, "col difetto" if check else "corretti", len(files)))
    return 1 if check and hit else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
