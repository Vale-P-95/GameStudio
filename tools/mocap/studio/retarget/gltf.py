"""Minimal .glb reading and writing: enough for skeletons and animations."""
from __future__ import annotations

import json
import struct

import numpy as np
from scipy.spatial.transform import Rotation

TYPES = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
WIDTH = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT2": 4, "MAT3": 9, "MAT4": 16}


def read(path: str) -> tuple[dict, bytes]:
    """JSON document and binary chunk of a .glb."""
    with open(path, "rb") as f:
        data = f.read()
    if data[:4] != b"glTF":
        raise ValueError(f"{path}: not a .glb (Git LFS pointer? run git lfs pull -I <path>)")
    size = struct.unpack("<I", data[12:16])[0]
    doc = json.loads(data[20:20 + size])
    rest = data[20 + size:]
    blob = rest[8:8 + struct.unpack("<I", rest[:4])[0]] if rest else b""
    return doc, blob


def write(path: str, doc: dict, blob: bytes) -> None:
    """Write a .glb with one binary chunk."""
    blob = blob + b"\0" * (-len(blob) % 4)
    doc["buffers"] = [{"byteLength": len(blob)}]
    text = json.dumps(doc, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    with open(path, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(text) + 8 + len(blob)))
        f.write(struct.pack("<I4s", len(text), b"JSON") + text)
        f.write(struct.pack("<I4s", len(blob), b"BIN\0") + blob)


def accessor(doc: dict, blob: bytes, index: int) -> np.ndarray:
    """[count, width] float array of an accessor (dense only)."""
    acc = doc["accessors"][index]
    view = doc["bufferViews"][acc["bufferView"]]
    dtype, width = TYPES[acc["componentType"]], WIDTH[acc["type"]]
    item = np.dtype(dtype).itemsize * width
    stride = view.get("byteStride") or item
    start = view.get("byteOffset", 0) + acc.get("byteOffset", 0)
    raw = np.frombuffer(blob, np.uint8, (acc["count"] - 1) * stride + item, start)
    rows = np.lib.stride_tricks.as_strided(raw, (acc["count"], item), (stride, 1)).copy()
    out = rows.view(dtype).reshape(acc["count"], width).astype(float)
    if acc.get("normalized"):
        out = np.maximum(out / np.iinfo(dtype).max, -1.0)
    return out


def local_matrix(node: dict) -> np.ndarray:
    """4x4 local rest transform of a node."""
    if "matrix" in node:
        return np.array(node["matrix"], float).reshape(4, 4).T
    m = np.eye(4)
    m[:3, :3] = Rotation.from_quat(node.get("rotation", [0, 0, 0, 1])).as_matrix() * node.get("scale", [1, 1, 1])
    m[:3, 3] = node.get("translation", [0, 0, 0])
    return m


def parents(doc: dict) -> dict[int, int]:
    """child node -> parent node."""
    return {c: i for i, n in enumerate(doc["nodes"]) for c in n.get("children", [])}


def node_order(doc: dict) -> list[int]:
    """Node indices, parents before children."""
    up = parents(doc)
    stack = [i for i in range(len(doc["nodes"])) if i not in up][::-1]
    out = []
    while stack:
        i = stack.pop()
        out.append(i)
        stack.extend(doc["nodes"][i].get("children", [])[::-1])
    return out


def rest_world(doc: dict) -> list[np.ndarray]:
    """World rest matrix of every node."""
    up = parents(doc)
    out: list = [None] * len(doc["nodes"])
    for i in node_order(doc):
        m = local_matrix(doc["nodes"][i])
        out[i] = out[up[i]] @ m if i in up else m
    return out


def orthonormal(m: np.ndarray) -> np.ndarray:
    """Closest rotation to each 3x3 matrix of a stack."""
    u, _, vt = np.linalg.svd(m)
    u[..., :, -1] *= np.sign(np.linalg.det(u @ vt))[..., None]
    return u @ vt


def prune(doc: dict, blob: bytes) -> tuple[dict, bytes]:
    """Drop accessors and buffer views nothing refers to any more; mesh bytes are copied unchanged."""
    used: list[tuple[dict, object]] = []  # (container, key) holding an accessor index
    for mesh in doc.get("meshes", []):
        for prim in mesh["primitives"]:
            used += [(prim["attributes"], k) for k in prim["attributes"]]
            if "indices" in prim:
                used.append((prim, "indices"))
            for target in prim.get("targets", []):
                used += [(target, k) for k in target]
    used += [(s, "inverseBindMatrices") for s in doc.get("skins", []) if "inverseBindMatrices" in s]
    for anim in doc.get("animations", []):
        for s in anim["samplers"]:
            used += [(s, "input"), (s, "output")]
    keep = sorted({c[k] for c, k in used})
    new_acc = {old: i for i, old in enumerate(keep)}
    accessors = [doc["accessors"][i] for i in keep]
    for c, k in used:
        c[k] = new_acc[c[k]]
    holders = []
    for a in accessors:
        if "bufferView" in a:
            holders.append(a)
        if "sparse" in a:
            holders += [a["sparse"]["indices"], a["sparse"]["values"]]
    holders += [im for im in doc.get("images", []) if "bufferView" in im]
    views = sorted({h["bufferView"] for h in holders})
    new_view = {old: i for i, old in enumerate(views)}
    out, table = bytearray(), []
    for i in views:
        view = dict(doc["bufferViews"][i])
        start = view.get("byteOffset", 0)
        out += b"\0" * (-len(out) % 4)
        view["byteOffset"] = len(out)
        out += blob[start:start + view["byteLength"]]
        table.append(view)
    for h in holders:
        h["bufferView"] = new_view[h["bufferView"]]
    doc["accessors"], doc["bufferViews"] = accessors, table
    return doc, bytes(out)
