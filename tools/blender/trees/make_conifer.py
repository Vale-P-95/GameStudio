"""Builds the conifers of Cedar Deep (young, narrow, wide, giant with buttress roots) with LODs.

Usage: python make_conifer.py <recipe> <out_dir> [--seed N] [--name NAME] [--bark NAME]
Same conventions, vertex colours and outputs as make_tree.py: one GLB per LOD, a "bark" and a
"leaves" surface, painted by storybook_bark.gdshader and storybook_leaves.gdshader.

The crown is made of tiers of drooping boughs. Each bough is a tent of alpha-cut fronds from
the atlas of tree_textures.py: a flat one on top and two that hang at its sides, so it has a
body from below and from the side too.
"""

import argparse
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bark_relief  # noqa: E402
from make_tree import BARKS, UP, Mesh, to_object, tube, unit  # noqa: E402

# height and bole: top of the tree and first boughs (m); reach: longest bough (m); tiers and
# boughs per tier; droop: how far a bough falls, as a share of its length; roots: lobes of the
# buttress, their reach and height against the radius of the trunk.
RECIPES = {
    "young": {"relief_tris": 2500, "height": 6.2, "bole": 1.0, "radius": 0.11, "reach": 1.75, "tiers": 15, "boughs": 7,
              "droop": 0.10, "lift": 0.42, "roots": (4, 0.7, 1.2), "shape": 0.85, "wide": 0.74},
    "narrow": {"relief_tris": 5000, "height": 17.0, "bole": 3.2, "radius": 0.36, "reach": 2.9, "tiers": 27, "boughs": 8,
               "droop": 0.42, "lift": 0.18, "roots": (5, 0.9, 1.4), "shape": 0.72, "wide": 0.78},
    "wide": {"relief_tris": 5000, "height": 15.0, "bole": 1.5, "radius": 0.42, "reach": 4.7, "tiers": 23, "boughs": 9,
             "droop": 0.36, "lift": 0.24, "roots": (5, 1.0, 1.4), "shape": 0.80, "wide": 0.66},
    # Trunk of 3.5 m of radius at 12 m from the ground: the platforms of the Watch Ridge fit it.
    "giant": {"height": 54.0, "bole": 25.0, "radius": 3.4, "reach": 11.0, "tiers": 24, "boughs": 7,
              "droop": 0.40, "lift": 0.16, "roots": (8, 1.9, 1.5), "shape": 0.55, "wide": 0.52,
              "bark_metres": 2.6, "low": 4, "furrows": (19, 0.055), "relief_tris": 26000},
    # The pillars of the wood: a bare red trunk and a crown that starts half way up.
    "column": {"height": 34.0, "bole": 15.5, "radius": 0.95, "reach": 5.4, "tiers": 21, "boughs": 6,
               "droop": 0.42, "lift": 0.16, "roots": (6, 1.7, 1.5), "shape": 0.6, "wide": 0.60,
               "bark_metres": 1.7, "low": 4, "furrows": (11, 0.075), "relief_tris": 16000},
    # The great cedar of the Seven Fires.
    "great": {"height": 78.0, "bole": 27.0, "radius": 6.6, "reach": 17.0, "tiers": 24, "boughs": 8,
              "droop": 0.38, "lift": 0.16, "roots": (10, 2.1, 1.35), "shape": 0.5, "wide": 0.50,
              "bark_metres": 3.4, "low": 7, "furrows": (25, 0.050), "relief_tris": 34000},
}
# Sides and rings of the trunk, share of the boughs kept and their growth, fronds per bough.
LODS = [
    {"sides": 2.6, "rings": 1.0, "keep": 1.0, "grow": 1.0, "fronds": 3, "folds": 4, "wood": True},
    {"sides": 1.2, "rings": 0.5, "keep": 0.62, "grow": 1.28, "fronds": 2, "folds": 2, "wood": False},
    {"sides": 0.6, "rings": 0.28, "keep": 0.42, "grow": 1.6, "fronds": 2, "folds": 1, "wood": False},
]


def trunk(mesh, spec, rng, lod, bend, coat=None):
    """The bole: flutes, a buttress whose lobes run out into roots, a thin top."""
    count, spread, rise = spec["roots"]
    radius, height = spec["radius"], spec["height"]
    giant = "bark_metres" in spec
    sides = int(max(6, (34 if giant else 8) * lod["sides"]))
    cuts, depth = spec.get("furrows", (0, 0.0))
    if cuts and lod["wood"]:
        sides = int(sides * 1.5)
    cut_at = np.array([math.tau * (i + rng.uniform(-0.3, 0.3)) / cuts for i in range(cuts)])
    cut_deep, cut_phase = rng.uniform(0.45, 1.0, cuts), rng.uniform(0, math.tau, cuts)
    foot = -0.55 * radius - 0.35
    low = np.linspace(0, 1, max(4, int((26 if giant else 9) * lod["rings"]))) ** 1.7
    cut = spec.get("cut")
    rings = np.linspace(foot, cut, max(4, int(12 * lod["rings"]))) if cut else np.concatenate([foot + (radius * rise * 3.2 - foot) * low,
                            np.linspace(radius * rise * 3.2, height * 0.97,
                                                    max(4, int(16 * lod["rings"])))[1:]])
    turns = np.array([math.tau * (i + rng.uniform(-0.26, 0.26)) / count for i in range(count)])
    longs = rng.uniform(0.62, 1.15, count)
    thins = rng.uniform(0.17, 0.25, count) * 8 / count
    metres = coat.wide if coat else spec.get("bark_metres", 0.8)
    tiles = max(1, round(math.tau * radius / metres))
    if coat:
        metres = max(math.tau * radius / tiles, 0.3 * metres)
    phase = rng.uniform(0, 6.28, 4)
    verts, norms, uvs, cols, faces = [], [], [], [], []
    angles = np.linspace(0, math.tau, sides + 1)
    grid = np.zeros((len(rings), sides + 1, 3))
    along = 0.0
    for k, z in enumerate(rings):
        up = max(z, 0) / height
        taper = max(0.012, (1 - up) ** 0.72) if not giant else max(0.02, (1 - up ** 1.5) ** 0.8)
        flare = math.exp(-max(z, 0) / (radius * rise * (0.36 if giant else 0.62)))
        flute = math.exp(-max(z, 0) / (radius * rise * 1.6))
        fade = 1.0 if z > 0 else 1.0 - 0.10 * z / foot
        gap = np.angle(np.exp(1j * (angles[:, None] - turns[None])))
        # The roots wander a little sideways while they run out.
        lobes = np.exp(-(gap / (thins[None] * (0.72 + 0.9 * (1 - flare)))) ** 2) * longs[None]
        shape = 1 + spread * flare ** 1.2 * lobes.max(1) * fade + 0.12 * flare
        shape += 0.30 * flute * (lobes.max(1) - 0.35)
        shape *= 1 + 0.045 * np.cos(7 * angles + phase[0] + z * 0.16 / max(radius, 0.3))
        shape *= 1 + 0.030 * np.cos(13 * angles + phase[1] - z * 0.25 / max(radius, 0.3))
        if cuts:
            # Deep furrows wander up the bole. The coarse levels keep to their bottom, so the
            # shadow that they cast never lies over the ridges.
            deep = np.ones(sides + 1)
            if lod["wood"]:
                swing = 0.34 / cuts * math.tau * np.sin(cut_phase + z / (radius * 1.7))
                off = np.angle(np.exp(1j * (angles[:, None] - (cut_at + swing)[None])))
                alive = 0.55 + 0.45 * np.sin(cut_phase * 2.3 + z / (radius * 2.6))
                deep = (np.exp(-np.abs(off) * cuts / 0.75) * (cut_deep * alive)[None]).max(1)
            shape *= 1 - depth * deep
        r = radius * taper * shape
        middle = bend(z)
        grid[k] = np.stack([middle[0] + np.cos(angles) * r, middle[1] + np.sin(angles) * r,
                            np.full(sides + 1, z)], 1)
        # The back of a root stands above the hollow beside it.
        grid[k, :, 2] += radius * 0.10 * flare * (lobes.max(1) - 0.4) * (z > foot * 0.5)
    ds = np.gradient(grid, axis=1)
    ds[:, 0] = ds[:, -1] = (grid[:, 1] - grid[:, -2]) / 2
    dz = np.gradient(grid, axis=0)
    normal = np.cross(ds, dz)
    normal /= np.linalg.norm(normal, axis=2, keepdims=True) + 1e-9
    # How much wider than its share of the picture the bark is, 1 to 4: the shader repeats the
    # plates there, on the flare and on the backs of the roots.
    width = np.linalg.norm(ds, axis=2) * sides / (tiles * metres)
    width = (np.roll(width[:, :-1], 1, 1) + width[:, :-1] * 2 + np.roll(width[:, :-1], -1, 1)) / 4
    width = np.concatenate([width, width[:, :1]], 1) if giant else np.ones((len(rings), sides + 1))
    moss = spec.get("moss", radius * rise * 1.6 if giant else 1.2)
    # On the roots the bark follows the path of its own column, or it would be pulled long there.
    steps = np.linalg.norm(np.diff(grid, axis=0), axis=2)
    climb = np.vstack([np.zeros(sides + 1), np.cumsum(steps, 0)])
    level = int(np.searchsorted(rings, radius * rise * 1.6)) if coat else 0
    level = min(level, len(rings) - 1)
    middle_climb = climb.mean(1)
    for k, z in enumerate(rings):
        if k:
            along += float(np.linalg.norm(grid[k] - grid[k - 1], axis=1).mean())
        for s in range(sides + 1):
            verts.append(grid[k, s])
            norms.append(normal[k, s])
            high = along if k >= level else middle_climb[level] - (climb[level, s] - climb[k, s])
            uvs.append((s / sides * tiles, high / (2 * metres)))
            hollow = np.linalg.norm(grid[k, s, :2]) / (np.linalg.norm(grid[k, :, :2], axis=1).max() + 1e-9)
            open_ = 1.0 - 0.5 * (1 - hollow) * math.exp(-max(z, 0) / (radius * rise))
            sway = (max(z, 0) / height) ** 2 * (0.10 if giant else 0.3)
            cols.append((sway, float(open_), float(np.clip(z / moss, 0, 1)),
                         float(1 - np.clip((width[k, s] - 1) / 3, 0, 1))))
    w = sides + 1
    for k in range(len(rings) - 1):
        for s in range(sides):
            q = k * w + s
            faces.append((q, q + 1, q + w + 1, q + w))
    start = len(mesh.v)
    mesh.add(verts, norms, uvs, cols, faces)
    if coat and lod.get("wood", lod["rings"] == 1.0):
        # The relief is full where Wren walks and climbs; higher up the normal map is enough.
        reach = height if cut else min(spec["bole"] * 1.1, 3.0 + radius * 2.2)
        bark_relief.roughen(mesh, start, len(rings), sides, coat, spec.get("relief_tris", 9000),
                            reach, max(0.012, radius * (0.014 if giant else 0.04)))
    return grid[-1]


def boughs(spec, rng, bend):
    """Every bough: spine (points), length, tone and order for the levels of detail."""
    out = []
    height, bole = spec["height"], spec["bole"]
    for tier in range(spec["tiers"]):
        t = tier / (spec["tiers"] - 1)
        z = bole + (height - bole) * (1 - (1 - t) ** 1.12) * 0.985
        # Widest a little above the first boughs, a point at the top.
        full = spec["reach"] * min(1.0, 0.72 + t * 2.2) * (1 - t) ** spec["shape"] + spec["reach"] * 0.05
        count = max(3, round(spec["boughs"] * (1 - 0.35 * t)))
        for i in range(count):
            angle = math.tau * (i + rng.uniform(-0.2, 0.2)) / count + tier * 2.39996
            length = full * rng.uniform(0.72, 1.12)
            up = z + rng.uniform(-0.5, 0.5) * (height - bole) / spec["tiers"]
            out.append(spine(spec, rng, bend, up, angle, length, t))
    for i in range(spec.get("low", 0)):
        # Lone boughs hang from the bare trunk, in sight from the ground.
        up = bole * rng.uniform(0.56, 0.95)
        out.append(spine(spec, rng, bend, up, math.tau * (i * 0.382) + 0.5, spec["reach"] * rng.uniform(0.6, 0.85), 0.0))
    order = rng.permutation(len(out))
    for bough, rank in zip(out, order):
        bough["rank"] = (rank + 0.5) / len(out)
    return out


def spine(spec, rng, bend, z, angle, length, t):
    z = min(z, spec["height"] * 0.985)
    way = np.array([math.cos(angle), math.sin(angle), 0.0])
    middle = bend(z)
    girth = spec["radius"] * max(0.02, (1 - z / spec["height"]) ** 0.72) * 0.8
    start = np.array([middle[0], middle[1], z]) + way * girth
    steps = np.linspace(0, 1, 9)
    # Leaves the trunk a little upwards, falls with its weight, lifts the tip to the light.
    droop = spec["droop"] * (1 - 0.55 * t) * rng.uniform(0.7, 1.2)
    lift = spec["lift"] * (1 + 0.9 * t)
    rise = lift * steps * 0.7 - (droop + lift * 0.3) * steps ** 2 * 1.5 + droop * 0.75 * steps ** 4
    side = np.array([-way[1], way[0], 0.0]) * rng.uniform(-0.12, 0.12)
    points = start + (way * steps[:, None] + side * steps[:, None] ** 2 + UP * rise[:, None]) * length
    return {"p": points, "length": length, "way": way, "tone": rng.random(), "t": t,
            "cells": rng.integers(0, 4, 6), "z": z, "girth": girth}


def at_share(points, share):
    index = np.clip(share * (len(points) - 1), 0, len(points) - 1.001)
    low = int(index)
    return points[low] + (points[low + 1] - points[low]) * (index - low)


def frond(mesh, spec, bough, start, end, roll, wide, sag, cell, dark, folds, turn=0.0):
    """One card along the spine from `start` to `end`, rolled around it and folded as a roof."""
    points = bough["p"]
    cx, cy = cell % 2 * 0.5, cell // 2 * 0.5
    verts, norms, uvs, cols, faces = [], [], [], [], []
    base = at_share(points, start)
    for i in range(folds + 1):
        v = i / folds
        share = start + (end - start) * v
        middle = at_share(points, min(share, 1.0))
        ahead = unit(at_share(points, min(share + 0.12, 1.0)) - at_share(points, max(share - 0.12, 0.0)))
        if turn:
            # A side frond leaves the spine and keeps its fall.
            c, s = math.cos(turn), math.sin(turn)
            flat = np.array([ahead[0] * c - ahead[1] * s, ahead[0] * s + ahead[1] * c, ahead[2]])
            middle = base + (flat * v - UP * 0.10 * v * v) * (end - start) * bough["length"]
            ahead = unit(flat)
        across = unit(np.cross(ahead, UP))
        above = np.cross(across, ahead)
        c, s = math.cos(roll), math.sin(roll)
        side, top = across * c + above * s, above * c - across * s
        for x in (-0.5, 0.0, 0.5):
            p = middle + side * x * wide + top * (0.0 if x == 0 else -sag * wide)
            out = np.array([p[0], p[1], 0.0])
            n = unit(unit(out) * 0.55 + UP * 0.75 + side * x * 0.7 + ahead * 0.15)
            tip = float(np.clip(share, 0, 1))
            openness = np.clip(0.10 + 0.86 * tip ** 1.3 + 0.10 * abs(x) * 2 - dark, 0, 1)
            verts.append(p)
            norms.append(n)
            uvs.append((cx + (x + 0.5) * 0.5, 1 - (cy + 0.5) + v * 0.5))
            sway = (max(p[2], 0) / spec["height"]) ** 1.3 * 0.55 + 0.35 * tip * tip
            cols.append((min(1.0, float(sway)), float(openness), bough["tone"], 1.0))
    for i in range(folds):
        for j in range(2):
            q = i * 3 + j
            faces.append((q, q + 1, q + 4, q + 3))
    mesh.add(verts, norms, uvs, cols, faces)


def dress(mesh, spec, bough, lod):
    wide = max(bough["length"] * spec["wide"], 0.35) * lod["grow"]
    folds, cells = lod["folds"], bough["cells"]
    long = "low" in spec
    # Long boughs carry side fronds, or a single card would be a giant leaf.
    frond(mesh, spec, bough, 0.36 if long else 0.02, 1.04, 0.0, wide * (0.8 if long else 1.0), 0.20,
          cells[0], 0.0, folds)
    if lod["fronds"] > 1:
        for k, way in enumerate((-1, 1)):
            frond(mesh, spec, bough, 0.10, 0.90, way * 1.02, wide * 0.72, 0.10, cells[1 + k], 0.26, folds)
            if lod["fronds"] == 2:
                break
    if long:
        many = {3: 5, 2: 3}[lod["fronds"]] if lod["folds"] > 1 else 1
        for k in range(many * 2):
            way = 1 if k % 2 else -1
            start = 0.16 + 0.62 * (k + 0.5) / (many * 2)
            frond(mesh, spec, bough, start, start + 0.44 * (1.1 - start * 0.6), way * 0.32, wide * 0.52, 0.16,
                  cells[k % 6], 0.08, max(1, folds // 2), way * 0.85)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    parser = argparse.ArgumentParser()
    parser.add_argument("recipe", choices=RECIPES)
    parser.add_argument("out")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--name", default="")
    parser.add_argument("--bark", default="")
    args = parser.parse_args(argv)
    spec = RECIPES[args.recipe]
    name = args.name or f"tree_{args.recipe}"
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(args.seed)
    lean, phase = rng.uniform(0, 0.018, 2) * spec["height"], rng.uniform(0, 6.28)

    def bend(z):
        up = max(z, 0) / spec["height"]
        return np.array([lean[0] * math.sin(up * 3.0 + phase) - lean[0] * math.sin(phase),
                         lean[1] * (math.cos(up * 2.4 + phase) - math.cos(phase))])

    crown = boughs(spec, rng, bend)
    seed = int(rng.integers(1 << 30))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    coat = bark_relief.Bark(BARKS, args.bark) if args.bark else None
    materials = [bpy.data.materials.new("bark"), bpy.data.materials.new("leaves")]
    report = {"name": name, "recipe": args.recipe, "seed": args.seed, "lods": []}
    for level, lod in enumerate(LODS):
        bark, leaves = Mesh(), Mesh()
        trunk(bark, spec, np.random.default_rng(seed), lod, bend, coat)
        for bough in crown:
            if bough["rank"] > lod["keep"]:
                continue
            if lod["wood"] or ("low" in spec and level == 1):
                thick = min(bough["girth"] * 0.55, bough["length"] * 0.028)
                tube(bark, {"p": bough["p"], "r": np.linspace(thick, thick * 0.12, len(bough["p"]))},
                     5 if "low" in spec else 3, 2, spec["height"], None, coat.wide if coat else 0.8)
            dress(leaves, spec, bough, lod)
        obj = to_object(f"{name}_LOD{level}", [bark, leaves], materials)
        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        path = out / f"{name}_LOD{level}.glb"
        bpy.ops.export_scene.gltf(filepath=str(path), use_selection=True, export_format="GLB",
                                  export_yup=True, export_tangents=False, export_vertex_color="ACTIVE",
                                  export_materials="EXPORT", export_apply=False)
        report["lods"].append({"bark_tris": sum(len(f) - 2 for f in bark.f),
                               "leaf_tris": sum(len(f) - 2 for f in leaves.f), "bytes": path.stat().st_size})
    report["size_m"] = [round(spec["reach"] * 2.2, 2), round(spec["reach"] * 2.2, 2), spec["height"]]
    report["trunk_radius_m"] = spec["radius"]
    if coat:
        report["bark"] = coat.name
    (out / f"{name}.json").write_text(json.dumps(report, indent=1) + "\n")
    print(json.dumps(report))


if __name__ == "__main__":
    main()
