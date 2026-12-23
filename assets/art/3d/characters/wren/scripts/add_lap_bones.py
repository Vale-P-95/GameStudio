"""Ossa del grembo nei cappotti di Wren: le falde davanti coprono la coscia quando si alza (23/12/2026).

Uso:
  python3 add_lap_bones.py <outfit.glb> <out.glb> <outfit prima di fix_strain_weights.glb>

Da eseguire dopo fix_strain_weights.py; aggiunge solo ossa e pesi, texture e forma restano identiche byte per byte.

Le falde davanti seguono un po' il bacino e un po' lo stinco: giusto quando si cammina, ma con la coscia oltre
l'orizzontale (accovacciata, capriola, atterraggio) la stoffa resta indietro e il ginocchio la buca. Qui quelle due
quote passano a due ossa nuove per lato, CLOTH-lap e CLOTH-knee, figlie di bacino e stinco: ferme non cambiano nulla.
Quando la coscia si alza il gioco (coat_lap.gd) le porta sulla coscia, e la falda ci si appoggia sopra intera.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from fix_strain_weights import Glb  # noqa: E402

FRONT = (-0.10, 0.0)  # z in metri: da dove a dove la falda passa da dietro (invariata) a davanti
WAIST = (-0.02, 0.10)  # metri sotto e sopra l'articolazione dell'anca: sopra la stoffa resta sul bacino
LEG = (0.36, 0.80)  # y in metri: il tratto di gamba nascosto dalla falda
MIDDLE = 0.02  # mezza larghezza della sfumatura tra falda sinistra e destra


def smooth(x, low, high):
    x = np.clip((x - low) / (high - low), 0, 1)
    return x * x * (3 - 2 * x)


def soften(field, p, tri, still, rounds=20):
    """sfuma un campo lungo la superficie, saldando i vertici doppi; dove still e' vero resta a zero"""
    _, first, weld = np.unique(np.round(p / 2e-5).astype(np.int64), axis=0, return_index=True, return_inverse=True)
    weld = weld.ravel()
    t, n = weld[tri], len(first)
    edge = np.unique(np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), 1), axis=0)
    edge = np.concatenate([edge, edge[:, ::-1]])
    many = np.maximum(np.bincount(edge[:, 0], minlength=n), 1)
    now, zero = field[first], still[first]
    for _ in range(rounds):
        now = np.where(zero, 0, (now + np.bincount(edge[:, 0], now[edge[:, 1]], n) / many) / 2)
    return now[weld]


def quaternion(m):
    """matrice di rotazione -> (x, y, z, w)"""
    k = np.array([[m[0, 0] - m[1, 1] - m[2, 2], 0, 0, 0], [m[0, 1] + m[1, 0], m[1, 1] - m[0, 0] - m[2, 2], 0, 0],
                  [m[0, 2] + m[2, 0], m[1, 2] + m[2, 1], m[2, 2] - m[0, 0] - m[1, 1], 0],
                  [m[2, 1] - m[1, 2], m[0, 2] - m[2, 0], m[1, 0] - m[0, 1], np.trace(m)]]) / 3
    return np.linalg.eigh(k)[1][:, -1]


def main(src, dst, before):
    """before: lo stesso vestito prima di fix_strain_weights, dove le falde si riconoscono dalle ossa CLOTH"""
    outfit, old = Glb(src), Glb(before)
    doc = outfit.doc
    skin = doc["skins"][0]
    names = [doc["nodes"][i]["name"] for i in skin["joints"]]
    binds = outfit.read(skin["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1)
    at = doc["meshes"][0]["primitives"][0]["attributes"]
    p = outfit.read(at["POSITION"]).astype(float)

    def weights(glb):
        bones = [glb.doc["nodes"][i]["name"] for i in glb.doc["skins"][0]["joints"]]
        a = glb.doc["meshes"][0]["primitives"][0]["attributes"]
        table = np.zeros((len(p), len(bones)))
        for k in (0, 1):
            if f"JOINTS_{k}" in a:
                joints, values = glb.read(a[f"JOINTS_{k}"]), glb.read(a[f"WEIGHTS_{k}"])
                for c in range(4):
                    np.add.at(table, (np.arange(len(p)), joints[:, c]), values[:, c])
        return bones, table

    _, w = weights(outfit)
    bones, was = weights(old)
    coat = was[:, [i for i, k in enumerate(bones) if k.startswith("CLOTH-") and k[6].isdigit() and k[6] != "7"]].sum(1) > 1e-4
    rest = np.linalg.inv(binds)
    hip = rest[names.index("DEF-thigh.L")][1, 3]
    front = coat * smooth(p[:, 2], *FRONT) * smooth(-p[:, 1], -hip - WAIST[1], -hip - WAIST[0])
    tri = outfit.read(doc["meshes"][0]["primitives"][0]["indices"]).reshape(-1, 3).astype(int)
    front = soften(front, p, tri, ~coat & (p[:, 1] < hip - 0.03))
    left = smooth(p[:, 0], -MIDDLE, MIDDLE)
    limbs = w[:, [i for i, k in enumerate(names) if "thigh" in k or "shin" in k]].sum(1)
    leg = ~coat * (limbs > 0.4) * smooth(p[:, 1], LEG[0], LEG[0] + 0.12) * smooth(-p[:, 1], -LEG[1], -LEG[1] + 0.12)
    leg = soften(leg.astype(float), p, tri, coat, 6)
    new, extra = [], []
    for side, share in (("L", left), ("R", 1 - left)):
        thigh = rest[names.index(f"DEF-thigh.{side}")]
        for bone, parent in (("lap", "DEF-hips"), ("knee", f"DEF-shin.{side}"), ("leg", f"DEF-thigh.{side}")):
            i, moved = names.index(parent), np.zeros_like(w)
            if bone == "leg":
                moved[:, i] = w[:, i] * leg
            elif bone == "knee":
                moved[:, i] = w[:, i] * front * share
            else:  # bacino, e i resti di schiena, spalle e altra gamba che i pesi automatici avevano lasciato nelle falde
                own = [names.index(f"DEF-{k}.{side}") for k in ("thigh", "shin")]
                moved[:] = w * (front * share)[:, None]
                moved[:, own] = 0
            local = binds[i] @ thigh  # a riposo coincide con la coscia
            new.append((f"CLOTH-{bone}.{side}", skin["joints"][i], local, np.linalg.inv(thigh)))
            extra.append(moved)
    w = np.maximum(np.c_[w - sum(extra), np.stack([m.sum(1) for m in extra], 1)], 0)
    w = np.maximum(w - np.sort(w, 1)[:, -9][:, None], 0)
    w /= w.sum(1, keepdims=True)
    for name, parent, local, _ in new:
        doc["nodes"].append({"name": name, "translation": local[:3, 3].tolist(), "rotation": quaternion(local[:3, :3]).tolist()})
        doc["nodes"][parent].setdefault("children", []).append(len(doc["nodes"]) - 1)
        skin["joints"].append(len(doc["nodes"]) - 1)
    table = np.concatenate([binds, np.stack([b for *_, b in new])]).transpose(0, 2, 1).reshape(-1, 16)
    raw = table.astype(np.float32).tobytes()
    outfit.data += b"\0" * (-len(outfit.data) % 4)
    doc["bufferViews"].append({"buffer": 0, "byteOffset": len(outfit.data), "byteLength": len(raw)})
    outfit.data += raw
    doc["buffers"][0]["byteLength"] = len(outfit.data)
    doc["accessors"].append({"bufferView": len(doc["bufferViews"]) - 1, "componentType": 5126, "count": len(table), "type": "MAT4"})
    skin["inverseBindMatrices"] = len(doc["accessors"]) - 1
    order = np.argsort(-w, 1)[:, :8]
    top = np.take_along_axis(w, order, 1)
    top /= top.sum(1, keepdims=True)
    order[top == 0] = 0
    for k in (0, 1):
        outfit.write(at[f"JOINTS_{k}"], order[:, 4 * k:4 * k + 4])
        outfit.write(at[f"WEIGHTS_{k}"], top[:, 4 * k:4 * k + 4])
    outfit.save(dst)
    print(f"grembo: {int((front > 0.5).sum())} vertici davanti, quota spostata {sum(m.sum() for m in extra[:2] + extra[3:5]) / max(front.sum(), 1e-9):.2f}")


if __name__ == "__main__":
    main(*sys.argv[1:])
