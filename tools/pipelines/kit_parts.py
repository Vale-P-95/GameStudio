"""Lists the loose parts of a building kit piece, to choose what sways with the wind.

Run: python tools/pipelines/kit_parts.py <piece> [min_vertices]
One line per connected part of the solid surface: box in the metres of the piece (Godot axes),
vertices, mean atlas cell (u, v), mean vertex colour. Boxes go into src/levels/kit/data/sway/<land>.json
(format in src/levels/life/README.md). The model may be a Git LFS pointer: the cached object is read.
"""

import json
import os
import struct
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
KINDS = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
SIZES = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


def read_glb(path):
    data = path.read_bytes()
    if data.startswith(b"version"):
        oid = data.split(b"sha256:")[1][:64].decode()
        data = (ROOT / ".git/lfs/objects" / oid[:2] / oid[2:4] / oid).read_bytes()
    size = struct.unpack("<I", data[12:16])[0]
    return json.loads(data[20:20 + size]), data[28 + size:]


def accessor(doc, blob, index):
    acc = doc["accessors"][index]
    view = doc["bufferViews"][acc["bufferView"]]
    kind, width = KINDS[acc["componentType"]], SIZES[acc["type"]]
    start = view.get("byteOffset", 0) + acc.get("byteOffset", 0)
    step = view.get("byteStride", np.dtype(kind).itemsize * width)
    raw = np.frombuffer(blob, np.uint8, step * (acc["count"] - 1) + np.dtype(kind).itemsize * width, start)
    rows = np.lib.stride_tricks.as_strided(raw, (acc["count"], np.dtype(kind).itemsize * width), (step, 1))
    return np.frombuffer(rows.tobytes(), kind).reshape(acc["count"], width)


def parts(points, faces):
    """Root index of the connected part of each vertex; vertices at the same place are joined."""
    _, same = np.unique(np.round(points, 3), axis=0, return_inverse=True)
    same = same.reshape(-1)
    root = np.arange(same.max() + 1)
    faces = same[faces]
    while True:
        low = root[faces].min(axis=1)
        before = root.copy()
        for k in range(3):
            np.minimum.at(root, faces[:, k], low)
        root = root[root]
        if (root == before).all():
            return root[same]


def main():
    piece, least = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 12
    found = list((ROOT / "assets/art/3d/environments").glob(f"*/{piece}/{piece}.glb"))
    if not found:
        sys.exit(f"no piece named {piece}")
    doc, blob = read_glb(found[0])
    for mesh in doc["meshes"]:
        for prim in mesh["primitives"]:
            name = doc["materials"][prim["material"]]["name"]
            at = prim["attributes"]
            points = accessor(doc, blob, at["POSITION"])
            faces = accessor(doc, blob, prim["indices"]).reshape(-1, 3).astype(np.int64)
            uv = accessor(doc, blob, at["TEXCOORD_0"]) if "TEXCOORD_0" in at else np.zeros((len(points), 2))
            colour = accessor(doc, blob, at["COLOR_0"]).astype(float) if "COLOR_0" in at else None
            if colour is not None and colour.max() > 1.5:
                colour /= 65535 if colour.max() > 255 else 255
            print(f"{os.path.basename(piece)} · {name} · {len(points)} vertices")
            root = parts(points, faces)
            for part in np.unique(root):
                mine = root == part
                if mine.sum() < least:
                    continue
                low, high = points[mine].min(0), points[mine].max(0)
                tint = "" if colour is None else " col " + " ".join(f"{c:.2f}" for c in colour[mine].mean(0)[:3])
                print("  low [%.2f, %.2f, %.2f] high [%.2f, %.2f, %.2f]" % (*low, *high),
                      f"n {mine.sum()} uv {uv[mine].mean(0).round(2).tolist()}{tint}")


if __name__ == "__main__":
    main()
