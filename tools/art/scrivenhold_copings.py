"""Paints blue the copings along the canal of Scrivenhold (plate scrivenhold-1-rocce-terreni), in the
vertex colour of the canal pieces: shape, size, triangles and textures stay the same.

Usage: python3 tools/art/scrivenhold_copings.py <hold_canal_400*.glb ...>
The coping is the row of blocks on the edge of the quay: limestone faces between 4 and 24 cm of
height whose blocks reach from 12 cm over the water to 44 cm behind it (canal204.py). Running it
again changes nothing.
"""

import json
import struct
import sys
from pathlib import Path

import numpy as np

HALF_WIDTH = 1.8
LOW, HIGH = 0.04, 0.24
FRONT, BACK = HALF_WIDTH - 0.12, HALF_WIDTH + 0.44
# Linear multipliers of the limestone, strong because the stone and the sun are both warm: a slate
# blue, one of three shades a block.
BLUES = np.array([[0.07, 0.16, 0.60], [0.06, 0.13, 0.50], [0.09, 0.19, 0.64]])
TYPES = {5121: np.uint8, 5123: np.uint16, 5126: np.float32}


def view(doc, body, index, parts):
    """An accessor as an array over the file itself, with its stride."""
    spec = doc["accessors"][index]
    chunk = doc["bufferViews"][spec["bufferView"]]
    kind = np.dtype(TYPES[spec["componentType"]])
    start = chunk.get("byteOffset", 0) + spec.get("byteOffset", 0)
    stride = chunk.get("byteStride", kind.itemsize * parts)
    return np.ndarray((spec["count"], parts), kind, body, start, (stride, kind.itemsize))


def paint(path):
    data = bytearray(path.read_bytes())
    size = struct.unpack_from("<I", data, 12)[0]
    doc = json.loads(bytes(data[20:20 + size]))
    body = memoryview(data)[20 + size + 8:]
    done = 0
    for mesh in doc["meshes"]:
        for part in mesh["primitives"]:
            if "Limestone" not in doc["materials"][part["material"]]["name"]:
                continue
            at = view(doc, body, part["attributes"]["POSITION"], 3)
            spec = doc["accessors"][part["attributes"]["COLOR_0"]]
            colour = view(doc, body, part["attributes"]["COLOR_0"], int(spec["type"][-1]))
            out, up = np.abs(at[:, 0]), at[:, 1]
            near = lambda a, *b: np.min([np.abs(a - v) for v in b], 0) < 0.004  # noqa: E731
            block = near(up, LOW, HIGH) & near(out, FRONT, BACK)
            top = np.iinfo(colour.dtype).max if colour.dtype != np.float32 else 1.0
            # Blocks are 1 m or longer: the nearest metre picks the shade, the same for a whole face.
            shade = BLUES[(np.floor(at[:, 2] + 0.02 * np.sign(at[:, 2])).astype(int) // 2) % 3]
            colour[block, :3] = (shade[block] * top).astype(colour.dtype)
            done += int(block.sum())
    path.write_bytes(data)
    print(path.name, done, "corners")


for name in sys.argv[1:]:
    if "collision" not in name:
        paint(Path(name))
