#!/usr/bin/env python3
"""Takes the modelled flames and coals out of the kit pieces that burn with HearthFire.

The kit generators still build orange cones, lumps and flat glowing panes in the hearths. The game
now lights a real fire there (src/levels/kit/kit_fires.json), so this script drops those triangles
from the .glb files, in every level of detail, and blackens the panes that must stay as a wall.
Run it again after a rebuild of the kit; it changes nothing the second time.

    python tools/blender/fire_beds/strip_painted_fire.py [--check] [piece ...]

--check only reports, and exits with 1 when a piece still has painted fire.
Needs numpy, not Blender.
"""

import json
import struct
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
KIT = ROOT / "assets/art/3d/environments"
FIRES = ROOT / "src/levels/kit/kit_fires.json"
LEVELS = ("", "_LOD1", "_LOD2")
TYPES = {5120: "i1", 5121: "u1", 5122: "<i2", 5123: "<u2", 5125: "<u4", 5126: "<f4"}
WIDTH = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
# The cell of the kit atlas that shines (u, v).
LIT = ((0.490, 0.510), (0.365, 0.385))
# Around a fire the flames may have been modelled this much wider (m).
MARGIN = 0.16
# Pieces whose coals or flames are plain colours, not the shining cell.
COLOURED = {
    "brazier_great", "torch_post", "cauldron_tripod", "workshop_kiln", "shop_bakery",
    "shop_potter", "floe_cook_tripod", "floe_camp_hearth", "floe_summit_beacon",
    "floe_great_brazier", "forest_drying_rack",
}  # fmt: skip
# Glowing panes and walls that close a mouth: they stay, black with soot. Box in the metres of
# the model: [min, max].
SOOT = {
    "forest_charcoal_kiln": [[-0.6, -0.1, 0.9], [0.6, 1.2, 1.0]],
    "coast_clay_oven": [[-0.3, 0.0, 0.5], [0.3, 0.5, 0.7]],
    "shop_bakery": [[2.6, 0.6, 0.8], [4.0, 1.5, 2.2]],
    "shop_potter": [[2.0, -0.1, 0.2], [3.3, 1.2, 1.2]],
}
# The pieces whose blackened wall is the shining pane itself, and how far it comes forward (m): the
# belly of the clay oven hid the lower half of its mouth.
PANES = {"forest_charcoal_kiln": 0.0, "coast_clay_oven": 0.05}
# Pale ash of the floor that would shine white next to a real flame.
PALE = {"shop_bakery"}
# Panes that shone with no room and no fire behind them, and the plain colour (linear) they get.
DULL = {"floe_gut_window": (0.50, 0.41, 0.27)}
# Panes wider than the fire in front of them.
WIDE = {
    "mountain_bread_oven": [[-0.6, 0.8, 0.55], [0.6, 1.6, 0.77]],
    "mountain_potter_kiln": [[-1.9, 0.3, 1.2], [-0.8, 1.2, 1.5]],
    "hold_arch_foundry": [[1.9, 0.7, 1.5], [3.5, 1.5, 2.3]],
    "forest_charcoal_kiln": [[-0.6, 0.0, 1.0], [0.6, 0.7, 1.8]],
}
# Where the coals lie on something of nearly their colour: only this box is searched.
TIGHT = {
    "brazier_great": [[-0.56, 0.93, -0.4], [0.45, 1.05, 0.36]],
    "torch_post": [[-0.16, 1.84, -0.16], [0.16, 2.0, 0.16]],
    "workshop_kiln": [[-0.4, 0.0, 1.7], [0.4, 0.08, 1.9]],
}


class Model:
    """A .glb with its accessors open for writing."""

    def __init__(self, path):
        self.path = path
        raw = path.read_bytes()
        size = struct.unpack("<I", raw[12:16])[0]
        self.head = json.loads(raw[20 : 20 + size])
        self.body = bytearray(raw[28 + size :])

    def view(self, index):
        info = self.head["accessors"][index]
        part = self.head["bufferViews"][info["bufferView"]]
        kind, width = np.dtype(TYPES[info["componentType"]]), WIDTH[info["type"]]
        start = part.get("byteOffset", 0) + info.get("byteOffset", 0)
        stride = part.get("byteStride") or width * kind.itemsize
        return np.ndarray(
            (info["count"], width), kind, self.body, start, (stride, kind.itemsize)
        )

    def read(self, index):
        info, raw = self.head["accessors"][index], self.view(index)
        top = np.iinfo(raw.dtype).max if info.get("normalized") else 1
        return raw.astype(np.float64) / top

    def save(self):
        text = json.dumps(self.head, separators=(",", ":")).encode()
        text += b" " * (-len(text) % 4)
        total = 28 + len(text) + len(self.body)
        self.path.write_bytes(
            struct.pack("<4sII", b"glTF", 2, total)
            + struct.pack("<I4s", len(text), b"JSON")
            + text
            + struct.pack("<I4s", len(self.body), b"BIN\0")
            + self.body
        )


def regions(piece, fires):
    """Boxes where the fires of a piece burn."""
    if piece in TIGHT:
        return [tuple(np.array(corner) for corner in TIGHT[piece])]
    boxes = []
    for fire in fires:
        at, size = np.array(fire["at"]), fire["size"]
        bed = fire.get("bed_size", [size[0], size[0]])
        half = max(size[0], *bed) / 2 + MARGIN
        low = at - [half, 0.15, half]
        boxes.append((low, at + [half, size[1] * 1.9 + 0.1, half]))
    if piece in WIDE:
        boxes.append(tuple(np.array(corner) for corner in WIDE[piece]))
    return boxes


def inside(points, box):
    return ((points > box[0]) & (points < box[1])).all(1)


def strip(path, piece, fires, check):
    """Returns how many triangles were dropped and blackened."""
    model, dropped, sooty = Model(path), 0, 0
    for mesh in model.head["meshes"]:
        for part in list(mesh["primitives"]):
            names = part["attributes"]
            if "COLOR_0" not in names or "TEXCOORD_0" not in names:
                continue
            where = model.read(names["POSITION"])
            place, colour = model.read(names["TEXCOORD_0"]), model.read(names["COLOR_0"])[:, :3]
            faces = model.view(part["indices"]).reshape(-1, 3).astype(int)
            (left, right), (top, foot) = LIT
            shines = (place[:, 0] > left) & (place[:, 0] < right)
            shines &= (place[:, 1] > top) & (place[:, 1] < foot)
            glow = shines[faces].all(1)
            tint = colour[faces].mean(1)
            red, green, blue = tint.T
            ember = (red > 0.16) & (green < red * 0.45) & (blue < red * 0.12)
            yellow = (red > 0.7) & (green > red * 0.55) & (blue < red * 0.5)
            if piece in COLOURED:
                glow |= ember | yellow
            middle = where[faces].mean(1)
            soot = np.zeros(len(faces), bool)
            if piece in SOOT:
                soot = glow & inside(middle, np.array(SOOT[piece]))
                if piece not in PANES:
                    # Flames and coals are small or shine; the walls of the mouth are neither.
                    soot &= ~shines[faces].all(1)
                if piece in PALE:
                    soot |= (tint.min(1) > 0.4) & inside(middle, np.array(SOOT[piece]))
            drop = np.zeros(len(faces), bool)
            for box in regions(piece, fires):
                drop |= glow & inside(middle, box)
            drop &= ~soot
            dropped, sooty = dropped + int(drop.sum()), sooty + int(soot.sum())
            if check or not (drop.any() or soot.any()):
                continue
            if soot.any():
                touched = np.unique(faces[soot])
                raw = model.view(names["COLOR_0"])
                raw[touched, :3] = (raw[touched, :3] * 0.06).astype(raw.dtype)
                if PANES.get(piece):
                    model.view(names["POSITION"])[touched, 2] += PANES[piece]
                plain = np.flatnonzero(~shines)[0]
                model.view(names["TEXCOORD_0"])[touched] = model.view(names["TEXCOORD_0"])[plain]
            kept = faces[~drop]
            if not kept.size:
                # A material that was all flames: an empty surface does not load.
                mesh["primitives"].remove(part)
                continue
            flat = model.view(part["indices"])
            flat[: kept.size] = kept.reshape(-1, 1)
            model.head["accessors"][part["indices"]]["count"] = int(kept.size)
            for edge in ("min", "max"):
                model.head["accessors"][part["indices"]].pop(edge, None)
    if not check and dropped + sooty:
        model.save()
    return dropped, sooty


def dull(path, colour, check):
    """Turns the shining panes of a piece into plain ones; returns how many triangles."""
    model, changed = Model(path), 0
    for mesh in model.head["meshes"]:
        for part in mesh["primitives"]:
            names = part["attributes"]
            if "COLOR_0" not in names or "TEXCOORD_0" not in names:
                continue
            place = model.read(names["TEXCOORD_0"])
            (left, right), (top, foot) = LIT
            shines = (place[:, 0] > left) & (place[:, 0] < right)
            shines &= (place[:, 1] > top) & (place[:, 1] < foot)
            changed += int(shines.sum()) // 3
            if check or not shines.any():
                continue
            raw, spots = model.view(names["COLOR_0"]), model.view(names["TEXCOORD_0"])
            top_value = np.iinfo(raw.dtype).max if raw.dtype.kind == "u" else 1
            raw[shines, :3] = (np.array(colour) * top_value).astype(raw.dtype)
            spots[shines] = spots[np.flatnonzero(~shines)[0]]
    if changed and not check:
        model.save()
    return changed


def main():
    check = "--check" in sys.argv
    wanted = [name for name in sys.argv[1:] if name != "--check"]
    fires = json.loads(FIRES.read_text())
    homes = {path.stem: path for path in KIT.rglob("*.glb") if path.stem in fires}
    dirty = 0
    for piece, colour in DULL.items():
        home = next(KIT.rglob(f"{piece}.glb"))
        panes = [dull(home.with_name(f"{piece}{level}.glb"), colour, check) for level in LEVELS]
        dirty += any(panes)
        print(piece, "dull", *panes)
    for piece in wanted or sorted(fires):
        counts = []
        for level in LEVELS:
            path = homes[piece].with_name(f"{piece}{level}.glb")
            counts.append(strip(path, piece, fires[piece], check))
        dirty += any(sum(count) for count in counts)
        print(piece, " ".join(f"-{gone}/{black}" for gone, black in counts))
    sys.exit(1 if check and dirty else 0)


if __name__ == "__main__":
    main()
