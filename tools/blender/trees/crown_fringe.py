"""Hangs sprigs under the crown of the tall cedars, so the bole does not end in a straight cut.

The crown of a column or giant cedar closes all at once: from the ground the lit trunk stopped on
a line, like a sawn log with a tree standing on it. This step works on the exported .glb: it copies
boughs from the lowest part of the crown, turns them round the trunk and hangs them lower and lower,
rarer and smaller. Every level hangs its own boughs in the same places, so none moves when the
level changes.

Usage: python3 crown_fringe.py <folder of the trees> [model ...]
The step replaces what it added before: running it twice gives the same file. Numpy and scipy only.
"""

import math
import sys
import zlib
from pathlib import Path

import numpy as np
from root_feet import Glb, Level, pieces, unit

MARK = "crown_fringe"
LEVELS = 3
# model: share of the height where the crown closes, where the last sprig hangs, sprigs.
TREES = {
    "cedar_column_a": (0.45, 0.29, 20),
    "cedar_column_b": (0.45, 0.29, 20),
    "cedar_giant_a": (0.45, 0.29, 20),
    "cedar_giant_b": (0.45, 0.29, 20),
}
# Half width of the wedge of crown a sprig is cut from, and its height as a share of the tree.
WEDGE = math.radians(17)
SLICE = 0.045
# How deep a sprig sits in the bark (share of its radius), and how much its tip droops.
ROOTED = 0.75
DROOP = 0.35


def apart(a, b):
    """Angle between two directions round the trunk."""
    return np.abs((a - b + math.pi) % math.tau - math.pi)


class Crown:
    """The leaves of one level, without what this step added before, and the trunk they hang from."""

    def __init__(self, path):
        self.path, self.file = path, Glb(path)
        wood, leaves = self.file.tree["meshes"][0]["primitives"]
        self.bark = self.file.arrays[wood["attributes"]["POSITION"]].astype(float)
        self.slots = [leaves["attributes"][k] for k in ("POSITION", "NORMAL", "TEXCOORD_0", "COLOR_0")]
        self.index = leaves["indices"]
        self.data = [self.file.arrays[i] for i in self.slots]
        self.faces = self.file.arrays[self.index].reshape(-1, 3).astype(np.int64)
        extras = self.file.tree["asset"].setdefault("extras", {})
        if MARK in extras:
            vertices, tris = extras[MARK]
            self.data, self.faces = [d[:vertices] for d in self.data], self.faces[:tris]
        extras[MARK] = [len(self.data[0]), len(self.faces)]
        at = self.data[0].astype(float)
        self.label = pieces(at, self.faces)
        count = self.label.max() + 1
        size = np.bincount(self.label, minlength=count)
        self.middle = np.stack([np.bincount(self.label, at[:, k], count) / size for k in range(3)], 1)

    def hang(self, sprigs, trunk):
        """Copies the boughs of each sprig to its place; `trunk`: middle and radius at a height."""
        news, faces, count = [], [], len(self.data[0])
        turn = np.arctan2(self.middle[:, 2], self.middle[:, 0])
        for source, high, to, low, size in sprigs:
            tall = self.bark[:, 1].max()
            mine = (apart(turn, source) < WEDGE) & (np.abs(self.middle[:, 1] / tall - high) < SLICE)
            inside = mine[self.label]
            chosen = self.faces[inside[self.faces].all(1)]
            if not len(chosen):
                continue
            points, normals, uvs, colours = (d[inside] for d in self.data)
            old, girth = trunk(high * tall)
            new, wide = trunk(low * tall)
            spin = to - source
            c, s = math.cos(spin), math.sin(spin)
            around = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
            local = (points - old) @ around.T
            out = np.array([math.cos(to), 0, math.sin(to)])
            inner = np.percentile(local @ out, 8)
            local += out * (girth * ROOTED - min(inner, girth))
            far = np.maximum(local @ out - girth, 0)
            local = local * size + out * (wide * ROOTED - girth * ROOTED * size)
            local[:, 1] -= DROOP * far * size
            light = unit(normals @ around.T + [0, 0.25, 0])
            news.append(((local + new).astype("<f4"), light.astype("<f4"), uvs, colours))
            order = np.cumsum(inside) - 1
            faces.append(order[chosen] + count)
            count += len(points)
        for slot, base, extra in zip(self.slots, self.data, zip(*news)):
            self.file.arrays[slot] = np.concatenate([base, *extra])
        whole = np.concatenate([self.faces, *faces])
        big = count > 65535
        self.file.tree["accessors"][self.index]["componentType"] = 5125 if big else 5123
        self.file.arrays[self.index] = whole.reshape(-1, 1).astype("<u4" if big else "<u2")
        self.file.write(self.path)
        return len(whole) - len(self.faces)


def dress(folder, model):
    close, last, count = TREES[model]
    dice = np.random.default_rng(zlib.crc32(model.encode()))
    # Round the trunk by the golden angle: no side stays bare and no two sprigs line up.
    sprigs = []
    for i in range(count):
        depth = ((i + 0.5) / count) ** 1.5
        to = i * 2.39996 + dice.uniform(-0.3, 0.3)
        low = close + (last - close) * depth
        size = (0.95 - 0.45 * depth) * dice.uniform(0.85, 1.1)
        sprigs.append((dice.uniform(0, math.tau), close + dice.uniform(0.02, 0.09), to, low, size))
    levels = [Crown(folder / f"tree_{model}_LOD{i}.glb") for i in range(LEVELS)]
    trunk = Level(folder / f"tree_{model}_LOD0.glb").bark.width
    return [level.hang(sprigs, trunk) for level in levels]


def main():
    folder, wanted = Path(sys.argv[1]), sys.argv[2:] or list(TREES)
    for model in wanted:
        print(model, "triangles added by level:", dress(folder, model))


if __name__ == "__main__":
    main()
