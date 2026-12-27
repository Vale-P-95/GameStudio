"""Geometry shared by the flora builders: curved strips, cupped discs, petals, husks and stalks,
with UVs into the atlas of the land and the vertex colour read by storybook_leaves.gdshader
(R = sway, G = openness, B = random per element). Exports like make_tree.py: one GLB per level,
surfaces "bark" and "leaves"."""

import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "trees"))
import bark_relief  # noqa: E402
from make_tree import BARKS, UP, Mesh, side_axes, to_object, unit  # noqa: E402

ATLAS = 2048.0


class Plant:
    """One level of detail of one plant."""

    def __init__(self, layout, level, height, coat=None):
        self.bark, self.leaves = Mesh(coat, coat is not None and level == 0), Mesh()
        self.layout, self.level, self.height = layout, level, height

    def uv(self, piece, u, v):
        x, y, w, h = self.layout[piece][0]
        inset = 1.0
        return ((x + inset + u * (w - 2 * inset)) / ATLAS, 1.0 - (y + h - inset - v * (h - 2 * inset)) / ATLAS)

    def sway(self, z, share):
        return float(min(1.0, max(0.0, z / self.height)) ** 1.3 * share)

    def grid(self, piece, points, normals, uvs, tone, share=0.6, openness=None, mesh=None):
        """`points[row][column]`: a sheet of quads."""
        mesh = mesh or self.leaves
        rows, cols = len(points), len(points[0])
        v, n, t, c, f = [], [], [], [], []
        for i in range(rows):
            for j in range(cols):
                p = np.asarray(points[i][j], float)
                v.append(p)
                n.append(unit(np.asarray(normals[i][j], float)))
                t.append(self.uv(piece, *uvs[i][j]))
                open_ = openness if openness is not None else 0.45 + 0.5 * min(1.0, max(0.0, p[2] / self.height))
                c.append((self.sway(p[2], share), float(open_), tone, 1.0))
        for i in range(rows - 1):
            for j in range(cols - 1):
                q = i * cols + j
                f.append((q, q + 1, q + cols + 1, q + cols))
        mesh.add(v, n, t, c, f)

    def strip(self, piece, path, widths, side, tone, share=0.6, fold=0.0, normal=UP, openness=None):
        """A leaf along `path` (points from root to tip) as a ribbon of `widths`, folded by
        `fold` metres along its middle. `side` is the direction across it."""
        cols = 3 if fold else 2
        points, normals, uvs = [], [], []
        total = len(path) - 1
        for i, p in enumerate(path):
            along = unit(path[min(i + 1, total)] - path[max(i - 1, 0)])
            across = unit(side - along * np.dot(side, along))
            face = unit(np.cross(across, along))
            if np.dot(face, normal) < 0:
                face = -face
            row, nrow, urow = [], [], []
            for j in range(cols):
                x = j / (cols - 1) - 0.5
                lift = fold * (abs(x) * 2 - 1) * math.sin(math.pi * i / total)
                row.append(p + across * widths[i] * x + face * lift)
                nrow.append(unit(face * 0.6 + UP * 0.6 + across * x * 0.3))
                urow.append((x + 0.5, i / total))
            points.append(row)
            normals.append(nrow)
            uvs.append(urow)
        self.grid(piece, points, normals, uvs, tone, share, openness)

    def disc(self, piece, centre, axis, turn, radius, cup, rings, sectors, tone, wave=0.0, share=0.45):
        """A round leaf around `centre` facing `axis`, cupped by `cup` metres, with a wavy rim.
        The painted leaf is planar mapped, its stalk notch towards `turn`."""
        axis = unit(axis)
        a, b = side_axes(axis)
        a2 = a * math.cos(turn) + b * math.sin(turn)
        b2 = np.cross(axis, a2)
        points, normals, uvs = [], [], []
        for i in range(rings + 1):
            r = i / rings
            row, nrow, urow = [], [], []
            for j in range(sectors + 1):
                ang = math.tau * j / sectors
                lift = cup * r * r + wave * radius * math.sin(ang * 5 + turn) * r ** 3
                flat = a2 * math.cos(ang) + b2 * math.sin(ang)
                row.append(centre + flat * r * radius + axis * lift)
                nrow.append(unit(axis - flat * (2 * cup / radius) * r * 0.8))
                urow.append((0.5 + 0.485 * r * math.sin(ang), 0.5 - 0.485 * r * math.cos(ang)))
            points.append(row)
            normals.append(nrow)
            uvs.append(urow)
        self.grid(piece, points, normals, uvs, tone, share)

    def petal(self, piece, root, out, up, length, width, rise, curl, tone, segments=3, share=0.6):
        """A petal from `root`: it leaves along `out`, climbs by `rise` and bends by `curl`."""
        path = []
        for i in range(segments + 1):
            t = i / segments
            path.append(root + out * length * t + up * length * (rise * t + curl * t * t))
        side = unit(np.cross(out, up))
        taper = [width * (0.34 + 0.66 * math.sin(math.pi * min(1.0, 0.15 + 0.85 * i / segments) * 0.8))
                 for i in range(segments + 1)]
        self.strip(piece, path, taper, side, tone, share, normal=unit(up - out * curl), openness=0.95)

    def husk(self, top, length, radius, sides, tone, turn=0.0):
        """A hanging seed lantern: a closed, pointed paper bulb under `top`."""
        rows = [(0.0, 0.10), (0.16, 0.66), (0.42, 1.0), (0.70, 0.82), (0.90, 0.36), (1.0, 0.04)]
        if sides < 5:
            rows = [rows[0], rows[2], rows[3], rows[5]]
        points, normals, uvs = [], [], []
        for t, r in rows:
            row, nrow, urow = [], [], []
            for j in range(sides + 1):
                ang = math.tau * j / sides + turn
                rib = 1.0 + (0.12 if j % 2 == 0 else -0.04)
                out = np.array([math.cos(ang), math.sin(ang), 0.0])
                row.append(top + out * radius * r * rib - UP * length * t)
                nrow.append(unit(out + UP * (0.4 - t)))
                urow.append((j / sides, 1.0 - t))
            points.append(row)
            normals.append(nrow)
            uvs.append(urow)
        self.grid("husk", points, normals, uvs, tone, 0.5, openness=0.9)

    def stalk(self, piece, path, radii, sides, tone, share=0.5):
        """A thin round stem painted with a piece of the atlas."""
        points, normals, uvs = [], [], []
        total = len(path) - 1
        for i, p in enumerate(path):
            along = unit(path[min(i + 1, total)] - path[max(i - 1, 0)])
            a, b = side_axes(along)
            row, nrow, urow = [], [], []
            for j in range(sides + 1):
                ang = math.tau * j / sides
                out = a * math.cos(ang) + b * math.sin(ang)
                row.append(p + out * radii[i])
                nrow.append(out)
                urow.append((j / sides, i / total))
            points.append(row)
            normals.append(nrow)
            uvs.append(urow)
        self.grid(piece, points, normals, uvs, tone, share)


def arc(start, way, length, rise, droop, steps):
    """Points of a shoot that leaves `start` towards `way` (horizontal) climbing and then drooping."""
    t = np.linspace(0, 1, steps + 1)
    return [start + way * length * k + UP * length * (rise * k - droop * k * k) for k in t]


def export(name, out, layout, height, build, levels=3):
    """Builds the three levels with `build(plant, rng)` and writes GLB files and the report.
    A plant listed in textures/bark/barks.json wears that bark, with its relief at the first level."""
    worn = json.loads((BARKS / "barks.json").read_text())["models"].get(name)
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    report = {"name": name, "lods": []}
    for level in range(levels):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        materials = [bpy.data.materials.new("bark"), bpy.data.materials.new("leaves")]
        coat = bark_relief.Bark(BARKS, worn) if worn else None
        plant = Plant(layout, level, height, coat)
        build(plant, np.random.default_rng(sum(map(ord, name))))
        obj = to_object(f"{name}_LOD{level}", [plant.bark, plant.leaves], materials)
        bpy.context.view_layer.objects.active = obj
        obj.select_set(True)
        path = out / f"{name}_LOD{level}.glb"
        bpy.ops.export_scene.gltf(filepath=str(path), use_selection=True, export_format="GLB",
                                  export_yup=True, export_tangents=False, export_vertex_color="ACTIVE",
                                  export_materials="EXPORT", export_apply=False)
        tris = [sum(len(f) - 2 for f in m.f) for m in (plant.bark, plant.leaves)]
        report["lods"].append({"bark_tris": tris[0], "leaf_tris": tris[1], "bytes": path.stat().st_size})
    verts = np.array(plant.bark.v + plant.leaves.v)
    report["size_m"] = [round(float(x), 2) for x in np.ptp(verts, 0)]
    if worn:
        report["bark"] = worn
    (out / f"{name}.json").write_text(json.dumps(report, indent=1) + "\n")
    print(name, [(l["bark_tris"], l["leaf_tris"]) for l in report["lods"]], report["size_m"])
