"""Sweeps the floors of the baked interiors: loose litter and pieces that stand in the way are taken out
of the room models without baking the light again.

Valerio, 27/12/2026: floors and doors free, an object on the ground only if it has a use and stands
off the way. The rooms were built with shavings, crumbs, twigs, pebbles and moss thrown everywhere:
every such bit is a small separate piece of the mesh, so it can be recognised and removed.

What goes, room by room, is written in tools/art/interior_sweep.json:
  "keep":  [[x, z, radius], ...]  places where the litter belongs (under a bench, in the hearth)
  "moss":  true                   green tufts on the floor of a lived-in room go as well
  "flat":  true                   straws and sheets of paper trodden into the floor go as well
  "take":  [[x0, y0, z0, x1, y1, z1], ...]  every piece that lies wholly in the box goes, with its collision
Coordinates are those of interiors.json (metres, y up). Running it twice changes nothing.

Usage: python tools/art/interior_sweep.py <interiors dir> <out dir> [--try] [room ...]
"""

import json
import struct
import sys
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

PLAN = Path(__file__).with_suffix(".json")
TYPES = {5120: "i1", 5121: "u1", 5122: "<i2", 5123: "<u2", 5125: "<u4", 5126: "<f4"}
WIDTHS = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
LITTER = 0.17  # longest side of a loose bit (m)
LITTER_TOP = 0.14  # nothing higher than this above the floor is litter
LITTER_FOOT = 0.045  # what starts higher lies on something: embroidery of a cushion, pots on a slab
FLAT = 0.035  # boards, tiles and rugs: what the litter lies on
APART = 0.05  # farther than this from any piece of furniture (m)
HEARTH = 0.75  # embers and ash near a fire stay (m)


class Glb:
    """One room model: reads its attributes, writes it back without some of its triangles."""

    def __init__(self, raw: bytes) -> None:
        self.raw = raw
        size = struct.unpack("<I", raw[12:16])[0]
        self.doc = json.loads(raw[20 : 20 + size])
        self.bin = raw[28 + size :]

    def read(self, index: int) -> np.ndarray:
        accessor = self.doc["accessors"][index]
        view = self.doc["bufferViews"][accessor["bufferView"]]
        kind = np.dtype(TYPES[accessor["componentType"]])
        wide = WIDTHS[accessor["type"]]
        start = view.get("byteOffset", 0) + accessor.get("byteOffset", 0)
        stride = view.get("byteStride", 0) or kind.itemsize * wide
        count = accessor["count"]
        rows = np.lib.stride_tricks.as_strided(
            np.frombuffer(self.bin, "u1", stride * (count - 1) + kind.itemsize * wide, start),
            (count, kind.itemsize * wide),
            (stride, 1),
        )
        return rows.copy().view(kind)

    def primitives(self):
        for node in self.doc["nodes"]:
            if "mesh" in node:
                shift = np.array(node.get("translation", [0, 0, 0]), float)
                for primitive in self.doc["meshes"][node["mesh"]]["primitives"]:
                    yield node["name"], shift, primitive

    def packed(self, kept: list) -> "Glb":
        """The model with only some triangles: for every primitive those that stay (n x 3 vertex numbers)."""
        blob = bytearray()
        new_views, new_accessors = [], []

        def put(data: np.ndarray, old: dict, target: int) -> int:
            while len(blob) % 4:
                blob.append(0)
            rows = data.tobytes()
            stride = data.shape[1] * data.dtype.itemsize
            if stride % 4 and target == 34962:
                pad = np.zeros((len(data), 4 - stride % 4), "u1")
                rows = np.hstack([data.view("u1").reshape(len(data), -1), pad]).tobytes()
                stride += 4 - stride % 4
            view = {"buffer": 0, "byteOffset": len(blob), "byteLength": len(rows), "target": target}
            if target == 34962:
                view["byteStride"] = stride
            blob.extend(rows)
            new_views.append(view)
            entry = {k: v for k, v in old.items() if k not in ("bufferView", "byteOffset", "min", "max")}
            entry.update(bufferView=len(new_views) - 1, count=len(data))
            if "min" in old:
                entry.update(min=data.min(0).tolist(), max=data.max(0).tolist())
            new_accessors.append(entry)
            return len(new_accessors) - 1

        assert all("bufferView" not in image for image in self.doc.get("images", []))
        for (_name, _shift, primitive), faces in zip(self.primitives(), kept, strict=True):
            if not len(faces):
                primitive["empty"] = True
                continue
            used, faces = np.unique(faces, return_inverse=True)
            for name, index in primitive["attributes"].items():
                old = self.doc["accessors"][index]
                primitive["attributes"][name] = put(self.read(index)[used], old, 34962)
            old = dict(self.doc["accessors"][primitive["indices"]])
            old["componentType"] = 5123 if len(used) < 65535 else 5125
            order = faces.reshape(-1, 1).astype("<u2" if len(used) < 65535 else "<u4")
            old["type"] = "SCALAR"
            primitive["indices"] = put(order, old, 34963)
        for mesh in self.doc["meshes"]:
            mesh["primitives"] = [part for part in mesh["primitives"] if not part.pop("empty", False)]
        while len(blob) % 4:
            blob.append(0)
        self.doc["bufferViews"], self.doc["accessors"] = new_views, new_accessors
        self.doc["buffers"] = [{"byteLength": len(blob)}]
        text = json.dumps(self.doc, separators=(",", ":")).encode()
        text += b" " * (-len(text) % 4)
        head = struct.pack("<4sII", b"glTF", 2, 28 + len(text) + len(blob))
        head += struct.pack("<I4s", len(text), b"JSON")
        return Glb(head + text + struct.pack("<I4s", len(blob), b"BIN\0") + bytes(blob))


def pieces(points: np.ndarray, faces: np.ndarray) -> tuple:
    """Number of the separate piece of every vertex (corners in the same place are one), and the boxes."""
    _, same = np.unique(np.round(points * 2000).astype(int), axis=0, return_inverse=True)
    same = same.ravel()
    joined = same[faces]
    count = same.max() + 1
    row = np.r_[joined[:, 0], joined[:, 1]]
    column = np.r_[joined[:, 1], joined[:, 2]]
    total, label = connected_components(
        coo_matrix((np.ones(len(row)), (row, column)), (count, count)), False
    )
    label = label[same]
    low = np.full((total, 3), 9e9)
    high = -low
    np.minimum.at(low, label, points)
    np.maximum.at(high, label, points)
    return label, low, high


def sweep(model: Glb, room: dict, plan: dict) -> tuple:
    """Triangles that stay in every primitive, and how many pieces go (litter, moss, taken)."""
    points, faces, cloth, green, leafy, owner, start = [], [], [], [], [], [], 0
    parts = list(model.primitives())
    for number, (_name, shift, primitive) in enumerate(parts):
        attributes = primitive["attributes"]
        at = model.read(attributes["POSITION"]).astype(float) + shift
        points.append(at)
        faces.append(model.read(primitive["indices"]).reshape(-1, 3).astype(int) + start)
        owner.append(np.full(len(faces[-1]), number))
        kind = np.zeros(len(at), bool)
        if "TEXCOORD_1" in attributes:
            # KHR stores v upside down: only the sign of the first value matters here.
            kind = np.abs(model.read(attributes["TEXCOORD_1"])[:, 0]) > 0.5
        cloth.append(kind)
        # Tufts are in the foliage material; some moss is painted green on the common one.
        material = model.doc["materials"][primitive["material"]]["name"] if "material" in primitive else ""
        leafy.append(np.full(len(at), "Grass" in material))
        tone = model.read(attributes["COLOR_0"])[:, :3] if "COLOR_0" in attributes else np.ones((len(at), 3))
        tone = tone.astype(float)
        green.append((tone[:, 1] > tone[:, 0] * 1.06) & (tone[:, 1] > tone[:, 2] * 1.25))
        start += len(at)
    points, faces, owner = np.concatenate(points), np.concatenate(faces), np.concatenate(owner)
    label, low, high = pieces(points, faces)
    total = len(low)
    size = high - low
    longest = size.max(1)
    middle = (low + high) / 2
    members = np.bincount(label, minlength=total)
    cloth = np.bincount(label, np.concatenate(cloth), total) > members * 0.5
    green = np.bincount(label, np.concatenate(green), total) > members * 0.5
    leafy = np.bincount(label, np.concatenate(leafy), total) > members * 0.5
    small = (longest < LITTER) & (high[:, 1] < LITTER_TOP) & (low[:, 1] > -0.03) & (low[:, 1] < LITTER_FOOT)
    solid = ~small & ~((high[:, 1] < FLAT) & (longest > 0.10))
    near = points[solid[label] & (points[:, 1] < 0.4)]
    gap, _ = cKDTree(near).query(middle)
    # Flour, ash and sawdust lie flat: they are the colour of the floor, nobody trips on them.
    speck = (longest < 0.035) & (size[:, 1] < 0.006)
    # No thickness: painted on the floor (compass rose, brass inlay), it belongs to the room.
    paint = size[:, 1] < 0.003
    litter = small & ~cloth & ~speck & ~paint & (gap > APART + longest / 2)
    for fire in room["fires"]:
        away = np.hypot(middle[:, 0] - fire["pos"][0], middle[:, 2] - fire["pos"][2])
        litter &= away > HEARTH
    if plan.get("flat"):
        thin = (size[:, 1] < 0.03) & (longest < 0.45) & (members < 90)
        thin &= (low[:, 1] > 0.0005) & (high[:, 1] < 0.045)
        litter |= thin & ~cloth & ~speck & (gap > APART + longest / 2)
    moss = np.zeros(total, bool)
    if plan.get("moss"):
        moss = leafy & (low[:, 1] < 0.04) & (high[:, 1] < 0.25) & (longest < 0.7)
        # Painted green on the common material there are also cushions, rugs and tiles: only the specks go.
        specks = (low[:, 1] > -0.004) & (low[:, 1] < 0.04) & (high[:, 1] < 0.1) & (longest < 0.12)
        moss |= green & ~paint & specks
    for x, z, radius in plan.get("keep", []):
        far = np.hypot(middle[:, 0] - x, middle[:, 2] - z) > radius
        litter &= far
        moss &= far
    taken = np.zeros(total, bool)
    for box in plan.get("take", []):
        taken |= (low >= np.array(box[:3]) - 1e-3).all(1) & (high <= np.array(box[3:]) + 1e-3).all(1)
    gone = litter | moss | taken
    stay = ~gone[label[faces[:, 0]]]
    kept, start = [], 0
    for number, (_name, _shift, primitive) in enumerate(parts):
        mine = faces[(owner == number) & stay] - start
        kept.append(mine)
        start += model.doc["accessors"][primitive["attributes"]["POSITION"]]["count"]
    return kept, (int(litter.sum()), int((moss & ~litter).sum()), int((taken & ~litter & ~moss).sum()))


def main() -> None:
    words = [word for word in sys.argv[1:] if word != "--try"]
    source, target = Path(words[0]), Path(words[1])
    rooms = json.loads((source / "interiors.json").read_text())["rooms"]
    plans = json.loads(PLAN.read_text()) if PLAN.exists() else {}
    for name in words[2:] or list(plans):
        plan = plans.get(name, {})
        model = Glb((source / name / f"{name}.glb").read_bytes())
        gone = (0, 0, 0)
        # A tuft that goes can uncover bits that were leaning on it: again until nothing moves.
        while True:
            kept, more = sweep(model, rooms[name], plan)
            gone = tuple(map(sum, zip(gone, more, strict=True)))
            if not sum(more) or "--try" in sys.argv:
                break
            model = model.packed(kept)
        print(f"{name}: litter {gone[0]}, moss {gone[1]}, pieces in the way {gone[2]}", flush=True)
        if "--try" in sys.argv or not sum(gone):
            continue
        (target / name).mkdir(parents=True, exist_ok=True)
        (target / name / f"{name}.glb").write_bytes(model.raw)
        if plan.get("take"):
            walls = Glb((source / name / f"{name}_collision.glb").read_bytes())
            kept, gone = sweep(walls, {"fires": []}, {"take": plan["take"]})
            (target / name / f"{name}_collision.glb").write_bytes(walls.packed(kept).raw)


if __name__ == "__main__":
    main()
