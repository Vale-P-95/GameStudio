"""Wear masks for Wren's clothes, painted from the geometry onto the UVs the model already has.

  python tools/art/material_maker/wren_wear_masks.py <wren_intero.glb> <out.png> [--size 2048]

R = creases (concave folds, where dirt and darkening collect), G = edges (borders and sharp turns,
where leather goes pale), B = rubbing (outward bulges: elbows, knees, shoulders, toes).
Only the garments (meshes w_*.001, material wren_abiti) are painted. Needs numpy, scipy, Pillow.
"""
import argparse
import json
import struct

import numpy as np
from PIL import Image
from scipy import ndimage, sparse
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree

CORDS = ("w_lacci", "w_lacci_farsetto", "w_occhielli_farsetto", "w_colletto_bordo")  # thin tubes: no masks
TYPES = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
WIDTH = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


def garments(path):
    """(name, positions, normals, uv, triangles) of every full-detail garment in the .glb."""
    data = open(path, "rb").read()
    n = struct.unpack("<I", data[12:16])[0]
    doc = json.loads(data[20:20 + n])
    blob = data[20 + n + 8:]

    def read(i):
        a = doc["accessors"][i]
        view = doc["bufferViews"][a["bufferView"]]
        kind, width = TYPES[a["componentType"]], WIDTH[a["type"]]
        start = view.get("byteOffset", 0) + a.get("byteOffset", 0)
        stride = view.get("byteStride", width * np.dtype(kind).itemsize)
        raw = np.frombuffer(blob, np.uint8, (a["count"] - 1) * stride + width * np.dtype(kind).itemsize, start)
        rows = np.lib.stride_tricks.as_strided(raw, (a["count"], width * np.dtype(kind).itemsize), (stride, 1))
        return np.ascontiguousarray(rows).view(kind).reshape(a["count"], width)

    for mesh in doc["meshes"]:
        if not mesh["name"].startswith("w_") or mesh["name"].endswith(("_l1", "_l2")):
            continue
        for p in mesh["primitives"]:
            if doc["materials"][p["material"]]["name"] != "wren_abiti":
                continue
            at = p["attributes"]
            yield (mesh["name"][:-4], read(at["POSITION"]).astype(float), read(at["NORMAL"]).astype(float),
                   read(at["TEXCOORD_0"]).astype(float), read(p["indices"]).reshape(-1, 3).astype(int))


def fields(pos, normal, tri):
    """Per vertex: concavity, convexity and distance (m) to the nearest border or sharp edge."""
    _, first, weld = np.unique(np.round(pos * 20000).astype(np.int64), axis=0, return_index=True, return_inverse=True)
    weld = weld.ravel()
    p = pos[first]
    nrm = np.zeros_like(p)
    np.add.at(nrm, weld, normal)
    nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-9)
    t = weld[tri]
    t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 2] != t[:, 0])]
    edges = np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), axis=1)
    edges, count = np.unique(edges, axis=0, return_counts=True)
    a, b = edges[:, 0], edges[:, 1]
    d = p[b] - p[a]
    length = np.maximum(np.linalg.norm(d, axis=1), 1e-5)
    # signed curvature along each edge (1/m), positive where the surface folds inwards
    bend = ((nrm[a] - nrm[b]) * d).sum(1) / length ** 2
    n = len(p)
    adj = sparse.coo_matrix((np.ones(len(a) * 2), (np.r_[a, b], np.r_[b, a])), (n, n)).tocsr()
    degree = np.maximum(np.asarray(adj.sum(1)).ravel(), 1)
    curve = np.bincount(np.r_[a, b], np.r_[bend, bend], n) / degree
    curve = np.clip(curve, -400, 400)

    def smooth(v, times):
        for _ in range(times):
            v = 0.5 * v + 0.5 * (adj @ v) / degree
        return v

    fine, broad = smooth(curve, 3), smooth(curve, 40)
    sharp = (nrm[a] * nrm[b]).sum(1) < np.cos(np.radians(75))
    border = np.unique(edges[(count == 1) | sharp])
    graph = sparse.coo_matrix((np.r_[length, length], (np.r_[a, b], np.r_[b, a])), (n, n)).tocsr()
    far = dijkstra(graph, indices=border, min_only=True, limit=0.05) if len(border) else np.full(n, 1.0)
    far = np.where(np.isfinite(far), far, 0.05)
    return fine[weld], broad[weld], far[weld]


def raster(size, uv, tri, values, out, hit):
    """Barycentric fill of per-vertex values (k columns) into the UV atlas."""
    xy = uv * size - 0.5
    for i0, i1, i2 in tri:
        a, b, c = xy[i0], xy[i1], xy[i2]
        lo = np.maximum(np.floor(np.minimum(np.minimum(a, b), c)).astype(int), 0)
        hi = np.minimum(np.ceil(np.maximum(np.maximum(a, b), c)).astype(int), size - 1)
        det = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(det) < 1e-9 or (hi < lo).any():
            continue
        x, y = np.meshgrid(np.arange(lo[0], hi[0] + 1), np.arange(lo[1], hi[1] + 1))
        w1 = ((x - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (y - a[1])) / det
        w2 = ((b[0] - a[0]) * (y - a[1]) - (x - a[0]) * (b[1] - a[1])) / det
        w0 = 1 - w1 - w2
        inside = (w0 >= -0.02) & (w1 >= -0.02) & (w2 >= -0.02)
        out[y[inside], x[inside]] = (w0[inside, None] * values[i0] + w1[inside, None] * values[i1]
                                     + w2[inside, None] * values[i2])
        hit[y[inside], x[inside]] = True


def noise3(p, cell, seed):
    """Value noise in model space, so the breakup is continuous across UV seams."""
    q = p / cell
    i = np.floor(q).astype(np.int64)
    f = q - i
    f = f * f * (3 - 2 * f)

    def rnd(v):
        h = (v[..., 0] * 73856093) ^ (v[..., 1] * 19349663) ^ (v[..., 2] * 83492791) ^ (seed * 2654435761)
        h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
        return (h & 0xFFFF) / 65535.0

    total = 0
    for corner in np.ndindex(2, 2, 2):
        w = np.prod(np.where(np.array(corner) == 1, f, 1 - f), axis=-1)
        total = total + w * rnd(i + np.array(corner))
    return total


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("glb")
    ap.add_argument("out")
    ap.add_argument("--size", type=int, default=2048)
    a = ap.parse_args()
    size = a.size
    acc = np.zeros((size, size, 6), np.float32)  # fine, broad, border distance, position
    hit = np.zeros((size, size), bool)
    for name, pos, normal, uv, tri in garments(a.glb):
        fine, broad, far = fields(pos, normal, tri)
        if name in CORDS:
            fine, broad, far = fine * 0, broad * 0, far * 0 + 1
        raster(size, uv, tri, np.column_stack([fine, broad, far, pos]), acc, hit)
        print(name, len(tri), "triangles", flush=True)
    idx = ndimage.distance_transform_edt(~hit, return_distances=False, return_indices=True)
    acc = acc[idx[0], idx[1]]                    # bleed every island outwards
    fine, broad, far, pos = acc[..., 0], acc[..., 1], acc[..., 2], acc[..., 3:].astype(float)
    grain = noise3(pos, 0.006, 1) * 0.6 + noise3(pos, 0.002, 2) * 0.4
    patch = noise3(pos, 0.035, 3) * 0.7 + noise3(pos, 0.012, 4) * 0.3
    ramp = lambda v, lo, hi: np.clip((v - lo) / (hi - lo), 0, 1)
    creases = ramp(fine, 6, 55) * (0.55 + 0.9 * patch)
    edges = np.maximum(1 - ramp(far + (grain - 0.5) * 0.003, 0.0005, 0.005), ramp(-fine, 45, 160)) * (0.35 + 1.2 * patch * grain + 0.3 * grain)
    rubbing = ramp(-broad, 6, 35) * ramp(patch * 0.7 + grain * 0.3, 0.3, 0.75)
    out = np.stack([creases, edges, rubbing], -1)
    Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8)).save(a.out)
    print("coverage", round(float(hit.mean()), 3), "mean", out[hit].mean(0).round(3))


if __name__ == "__main__":
    main()
