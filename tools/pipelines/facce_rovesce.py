"""Cerca le facce rovesce nei modelli del kit: Blender le mostra lo stesso, il gioco no.

Nel gioco una faccia girata al contrario sparisce e al suo posto si vede il guscio seppia del contorno: la scalinata del
borgo sembrava di tronchi scuri invece che di pietra chiara. Si tirano raggi da fuori (dall'alto e dai quattro lati) e si
conta quanti colpiscono per prima cosa il retro di una faccia. Sotto il 3% va bene; il retro dei muri di contenimento sta
nella terra e puo' essere alto. Erba e stoffe hanno due facce e non contano.

    python tools/pipelines/facce_rovesce.py modello.glb [modello.glb ...]        (servono numpy ed embreex)
"""
import json
import struct
import sys

import numpy as np
from embreex import rtcore_scene
from embreex.mesh_construction import TriangleMesh

RAYS = 40000
SIDES = {"alto": (0.05, -1, 0.05), "fronte": (0.1, -0.35, -1), "retro": (0.1, -0.35, 1), "sinistra": (1, -0.35, 0.1), "destra": (-1, -0.35, 0.1)}
TYPES = {5126: "<f4", 5123: "<u2", 5125: "<u4"}
TWO_SIDED = ("Grass", "Cloth", "Leaf")


def triangles(path):
    """I triangoli delle parti a una faccia sola: (n, 3, 3), in metri."""
    raw = open(path, "rb").read()
    size = struct.unpack("<I", raw[12:16])[0]
    doc, body, found = json.loads(raw[20:20 + size]), raw[28 + size:], []

    def read(index):
        a = doc["accessors"][index]
        view, kind = doc["bufferViews"][a["bufferView"]], np.dtype(TYPES[a["componentType"]])
        wide = {"SCALAR": 1, "VEC3": 3}[a["type"]]
        step = view.get("byteStride") or kind.itemsize * wide
        return np.ndarray((a["count"], wide), kind, body, view.get("byteOffset", 0) + a.get("byteOffset", 0), (step, kind.itemsize))

    for mesh in doc["meshes"]:
        for part in mesh["primitives"]:
            name = doc["materials"][part["material"]]["name"] if "material" in part else ""
            if not any(word in name for word in TWO_SIDED):
                found.append(read(part["attributes"]["POSITION"])[read(part["indices"]).reshape(-1, 3).astype(int)])
    return np.vstack(found).astype(np.float32)


def reversed_share(tri):
    """Per ogni lato, la quota (0-1) dei primi colpi che cadono sul retro di una faccia."""
    scene = rtcore_scene.EmbreeScene()
    TriangleMesh(scene, tri)
    normal = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    low, high = tri.min((0, 1)), tri.max((0, 1))
    aim = low + (high - low) * np.random.default_rng(1).random((RAYS, 3))
    away, out = float(np.linalg.norm(high - low)) + 1, {}
    for side, way in SIDES.items():
        way = np.array(way, np.float32) / np.linalg.norm(way)
        hit = scene.run((aim - way * away).astype(np.float32), np.repeat(way[None].astype(np.float32), RAYS, 0))
        hit = hit[hit >= 0]
        out[side] = float((normal[hit] @ way > 0).mean()) if len(hit) else 0.0
    return out


if __name__ == "__main__":
    for glb in sys.argv[1:]:
        print(glb.rsplit("/", 1)[-1], "  ".join("%s %.1f%%" % (k, v * 100) for k, v in reversed_share(triangles(glb)).items()))
