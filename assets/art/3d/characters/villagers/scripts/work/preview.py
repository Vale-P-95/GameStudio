"""Draws gestures on a sheet, without Godot: a real figure, its tool, and two views.

  python3 preview.py out.png Knead Lift_Low      one row of eight moments per view of each clip
  python3 preview.py out.png Knead --figure smith --box 0,0.75,0.45,0.6,0.1,0.4

`--box` draws the work: centre x, height, z and sizes (m), to see whether the hands meet it.
The upper half of each clip is seen from the front, the lower one from its right side.
"""

import argparse
import json
import struct

import numpy as np
from PIL import Image, ImageDraw

from export import gestures
from rig import GRIP, VILLAGERS, base, handle_axes, rot

TOOLS = VILLAGERS.parents[1] / "props/village_tools"
SIZE = (190, 270)
SCALE = 122.0
# In the space of the view, so that both views are lit.
LIGHT = np.array([-0.35, 0.7, 0.6])


class Mesh:
    def __init__(self, path, wanted):
        data = path.read_bytes()
        size = struct.unpack("<I", data[12:16])[0]
        self.json, self.bin = json.loads(data[20 : 20 + size]), data[28 + size :]
        self.points, self.faces, self.bones, self.weights = [], [], [], []
        self.colours = []
        count = 0
        for node in self.json["nodes"]:
            if "mesh" not in node or not wanted(node["name"]):
                continue
            for part in self.json["meshes"][node["mesh"]]["primitives"]:
                made = part["attributes"]
                points = self.read(made["POSITION"]).astype(float)
                self.points.append(points + np.array(node.get("translation", [0, 0, 0])))
                faces = self.read(part["indices"]).reshape(-1, 3).astype(int)
                self.faces.append(faces + count)
                self.colours += [self.colour(part)] * len(faces)
                count += len(points)
                if "JOINTS_0" in made:
                    self.bones.append(self.read(made["JOINTS_0"]).astype(int))
                    self.weights.append(self.read(made["WEIGHTS_0"]).astype(float))
        self.points, self.faces = np.concatenate(self.points), np.concatenate(self.faces)
        if self.bones:
            self.bones, self.weights = np.concatenate(self.bones), np.concatenate(self.weights)
            self.weights /= self.weights.sum(1, keepdims=True)
            self.binds = self.read(self.json["skins"][0]["inverseBindMatrices"])
            self.binds = self.binds.reshape(-1, 4, 4).transpose(0, 2, 1).astype(float)
            joints = self.json["skins"][0]["joints"]
            self.names = [self.json["nodes"][j]["name"] for j in joints]

    def colour(self, part):
        name = self.json.get("materials", [{}])[part.get("material", 0)].get("name", "")
        return {"head": (214, 170, 140), "body": (150, 140, 170), "extra": (170, 130, 90)}.get(
            name, (120, 90, 60)
        )

    def read(self, index):
        a = self.json["accessors"][index]
        view = self.json["bufferViews"][a["bufferView"]]
        kind = {5120: "i1", 5121: "u1", 5122: "<i2", 5123: "<u2", 5125: "<u4", 5126: "<f4"}
        kind = np.dtype(kind[a["componentType"]])
        width = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}[a["type"]]
        start = view.get("byteOffset", 0) + a.get("byteOffset", 0)
        step = view.get("byteStride", kind.itemsize * width)
        rows = np.ndarray((a["count"], width), kind, self.bin, start, (step, kind.itemsize))
        return rows.copy()


def bones_of(figure: Mesh, pose, scale: float) -> np.ndarray:
    """The pose on the bones of the figure: turns from the clip, lengths from the figure."""
    nodes = {n["name"]: n for n in figure.json["nodes"]}
    out = {}
    for i, name in enumerate(pose.library.bones):
        node = nodes.get(name, {})
        local = np.eye(4)
        local[:3, :3] = pose.local[i]
        local[:3, 3] = node.get("translation", pose.place[i])
        if name == "DEF-hips":
            local[:3, 3] = pose.place[i] * scale
        parent = pose.library.parents[i]
        out[name] = local if parent < 0 else out[pose.library.bones[parent]] @ local
    return out


def draw(sheet, corner, layers, view):
    points, faces, colours = [], [], []
    count = 0
    for p, f, c in layers:
        points.append(p)
        faces.append(f + count)
        colours.append(np.array(c, float))
        count += len(p)
    p = np.concatenate(points)
    f, c = np.concatenate(faces), np.concatenate(colours)
    normals = np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]])
    normals /= np.linalg.norm(normals, axis=1, keepdims=True) + 1e-12
    q = p @ view.T
    seen = normals @ view.T
    shade = 0.45 + 0.55 * np.clip(seen @ (LIGHT / np.linalg.norm(LIGHT)), 0, 1)
    away = seen[:, 2] < 0
    x = q[:, 0] * SCALE + SIZE[0] / 2 + corner[0]
    y = corner[1] + SIZE[1] - 14 - q[:, 1] * SCALE
    order = np.argsort(q[f].mean(1)[:, 2])
    tint = (c * shade[:, None]).astype(int)
    for i in order:
        if not away[i]:
            a, b, d = f[i]
            sheet.polygon([(x[a], y[a]), (x[b], y[b]), (x[d], y[d])], fill=tuple(tint[i]))


def box(numbers):
    middle, size = np.array(numbers[:3]), np.array(numbers[3:])
    corners = np.array([[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]) / 2
    quads = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    faces = [t for a, b, c, d in quads for t in ((a, b, c), (a, c, d))]
    return corners * size + middle, np.array(faces), [(150, 160, 120)] * 12


def main():
    ask = argparse.ArgumentParser()
    ask.add_argument("out")
    ask.add_argument("clips", nargs="+")
    ask.add_argument("--figure", default="smith")
    ask.add_argument("--box", type=lambda t: [float(n) for n in t.split(",")], action="append")
    ask.add_argument("--moments", type=int, default=8)
    ask = ask.parse_args()
    data = json.loads((VILLAGERS.parents[4] / "src/resources/villagers/villagers.json").read_text())
    entry = data["figures"][ask.figure]
    shape = entry.get("model", ask.figure)
    figure = Mesh(VILLAGERS / shape / f"{shape}.glb", lambda n: n.startswith("Body_LOD1"))
    every = gestures()
    image = Image.new("RGB", (SIZE[0] * ask.moments, SIZE[1] * 2 * len(ask.clips)), (236, 230, 216))
    sheet = ImageDraw.Draw(image)
    up, front = handle_axes(base(), "R")
    grip = np.stack([np.cross(up, front), up, front], 1)
    for row, name in enumerate(ask.clips):
        gesture = every[name]
        tool = None
        if gesture.tool:
            path = TOOLS / gesture.tool / f"{gesture.tool}.glb"
            tool = Mesh(path, lambda n: True) if path.exists() else None
        for column in range(ask.moments):
            last = ask.moments if gesture.loop else ask.moments - 1
            phase = column / last
            bones = bones_of(figure, gesture.pose(phase), entry["motion_scale"])
            move = np.array([bones.get(n, np.eye(4)) @ b for n, b in zip(figure.names, figure.binds)])
            wide = np.c_[figure.points, np.ones(len(figure.points))]
            skinned = np.einsum("vj,vjab,vb->va", figure.weights, move[figure.bones], wide)[:, :3]
            layers = [(skinned, figure.faces, figure.colours)]
            hand = bones["DEF-hand.R"]
            fist = hand[:3, :3] @ GRIP + hand[:3, 3]
            if tool is not None:
                held = tool.points @ (hand[:3, :3] @ grip).T + fist
                layers.append((held, tool.faces, tool.colours))
            elif gesture.tool:
                # Until the model exists, a stick as long as the tool.
                stick = box([0, gesture.tip / 2, 0, 0.03, abs(gesture.tip), 0.03])
                held = stick[0] @ (hand[:3, :3] @ grip).T + fist
                layers.append((held, stick[1], [(110, 70, 40)] * 12))
            layers += [box(b) for b in ask.box or []]
            for half, view in enumerate((rot("x", 12) @ rot("y", -35), rot("y", 90))):
                corner = (column * SIZE[0], (row * 2 + half) * SIZE[1])
                draw(sheet, corner, layers, view)
                if half == 0:
                    sheet.text((corner[0] + 5, corner[1] + 4), f"{name} {phase:.2f}", fill=(60, 45, 30))
    image.save(ask.out)


if __name__ == "__main__":
    main()
