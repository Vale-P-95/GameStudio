# PROTOTYPE - NOT FOR PRODUCTION
"""Writes how many layers of cloth lie behind every vertex, and how far the hem is, in the unused
alpha of COLOR_0 of the cloth surface of a kit GLB. No byte is added to the model.

    python3 -I tools/bake_layers.py in.glb out.glb
"""
import json, struct, sys
import numpy as np

CLOTH = "M_HP_HouseCloth"
REACH = 0.25  # metres looked behind a vertex: a garment is thinner than this
TYPES = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
WIDTH = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


def view(doc, blob, index):
    acc = doc["accessors"][index]
    buf = doc["bufferViews"][acc["bufferView"]]
    kind, wide = np.dtype(TYPES[acc["componentType"]]), WIDTH[acc["type"]]
    start = buf.get("byteOffset", 0) + acc.get("byteOffset", 0)
    step = buf.get("byteStride", kind.itemsize * wide)
    return np.ndarray((acc["count"], wide), kind, blob, start, (step, kind.itemsize))


def layers_behind(points, normals, tris):
    """Other sheets crossed going into the garment, mean over a cone of directions."""
    a, e1, e2 = tris[:, 0], tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0]
    total = np.zeros(len(points))
    rays = [(0.0, 0.0)] + [(0.55, k * np.pi / 3) for k in range(6)]
    for i, (p, n) in enumerate(zip(points, normals)):
        near = np.abs(a - p).max(1) < REACH + 0.1
        t0, u1, u2 = a[near], e1[near], e2[near]
        side = np.cross(n, [0.0, 1.0, 0.0] if abs(n[1]) < 0.9 else [1.0, 0.0, 0.0])
        side /= np.linalg.norm(side)
        up = np.cross(n, side)
        counts = []
        for lean, turn in rays:
            d = -n * np.cos(lean) + (side * np.cos(turn) + up * np.sin(turn)) * np.sin(lean)
            q = np.cross(d, u2)
            det = np.einsum("ij,ij->i", u1, q)
            det = np.where(np.abs(det) < 1e-12, 1e-12, det)
            s = p - t0
            u = np.einsum("ij,ij->i", s, q) / det
            r = np.cross(s, u1)
            v = r @ d / det
            t = np.einsum("ij,ij->i", u2, r) / det
            hit = np.sort(t[(u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0.0015) & (t < REACH)])
            # A ray through an edge meets two triangles of one sheet.
            counts.append(0 if len(hit) == 0 else 1 + int((np.diff(hit) > 0.002).sum()))
        total[i] = np.median(counts)
    return total


def hem_distance(points, faces):
    """Metres from the free edge of the sheet each vertex belongs to."""
    key = np.round(points / 2e-4).astype(np.int64)
    _, weld = np.unique(key, axis=0, return_inverse=True)
    weld = weld.ravel()
    f = weld[faces]
    edges = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), axis=1)
    unique, count = np.unique(edges, axis=0, return_counts=True)
    where = np.zeros((weld.max() + 1, 3))
    where[weld] = points
    free = unique[count == 1]
    parent = np.arange(weld.max() + 1)
    while True:  # label every sheet: smallest index spreads along the edges
        low = np.minimum(parent[unique[:, 0]], parent[unique[:, 1]])
        before = parent.copy()
        np.minimum.at(parent, unique[:, 0], low)
        np.minimum.at(parent, unique[:, 1], low)
        if (before == parent).all():
            break
    out = np.full(len(points), 1.0)
    for sheet in np.unique(parent[free[:, 0]]):
        mine = np.where(parent[weld] == sheet)[0]
        rim = free[parent[free[:, 0]] == sheet]
        a, b = where[rim[:, 0]], where[rim[:, 1]]
        ab = b - a
        t = np.einsum("nij,ij->ni", points[mine][:, None] - a, ab) / np.maximum((ab * ab).sum(1), 1e-12)
        near = a + np.clip(t, 0, 1)[..., None] * ab
        out[mine] = np.linalg.norm(points[mine][:, None] - near, axis=2).min(1)
    return out


def main(source, target):
    data = bytearray(open(source, "rb").read())
    size = struct.unpack("<I", data[12:16])[0]
    doc = json.loads(data[20 : 20 + size])
    blob = memoryview(data)[20 + size + 8 :]
    for mesh in doc["meshes"]:
        for part in mesh["primitives"]:
            if doc["materials"][part["material"]]["name"] != CLOTH:
                continue
            at = part["attributes"]
            points = view(doc, blob, at["POSITION"]).astype(float)
            normals = view(doc, blob, at["NORMAL"]).astype(float)
            faces = view(doc, blob, part["indices"]).astype(int).reshape(-1, 3)
            behind = layers_behind(points, normals, points[faces])
            hem = hem_distance(points, faces)
            code = np.clip(np.round(hem / 0.004), 0, 15) * 16 + np.clip(np.round(behind * 4), 0, 15)
            colour = view(doc, blob, at["COLOR_0"])
            colour[:, 3] = np.round(code / 255 * np.iinfo(colour.dtype).max)
            print("vertices", len(points), "layers behind", np.unique(behind, return_counts=True),
                  "in hem", int((hem < 0.026).sum()))
    open(target, "wb").write(data)


main(sys.argv[1], sys.argv[2])
