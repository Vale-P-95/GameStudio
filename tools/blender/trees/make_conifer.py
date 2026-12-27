"""Builds the conifers of Cedar Deep (young, narrow, wide, giant with buttress roots) with LODs.

Usage: python make_conifer.py <recipe> <out_dir> [--seed N] [--name NAME] [--bark NAME]
Same conventions, vertex colours and outputs as make_tree.py: one GLB per LOD, a "bark" and a
"leaves" surface, painted by storybook_bark.gdshader and storybook_leaves.gdshader. Afterwards
root_feet.py gives the model its roots and the collars of its limbs.
The column and giant cedars then need crown_fringe.py, the boughs under the edge of the crown.

The crown is made of tiers of drooping boughs. Each bough carries overlapping alpha-cut sprays
(conifer_sprays.py paints them): left and right, over and under its wood, at the tip and beside
the trunk. The cards are cut on the outline of the picture, so little empty card is drawn.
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
from conifer_sprays import OUTLINE  # noqa: E402
from make_tree import BARKS, UP, Mesh, to_object, tube, unit  # noqa: E402

# height and bole: top of the tree and first boughs (m); reach: longest bough (m); tiers and
# boughs per tier; droop: how far a bough falls, as a share of its length; roots: lobes of the
# buttress, their reach and height against the radius of the trunk. storey: tiers of boughs in one
# storey of a giant, parted by a gap in shade, how much darker (+) its needles are, end
# of the last spray as a share of the bough. leaf: longest spray (m), distance between the sprays
# of a bough as a share of it, spray of a short bough as a share of its length, and for the second and third level the share of the sprays kept and their growth.
RECIPES = {
    "young": {"relief_tris": 2500, "height": 6.2, "bole": 1.0, "radius": 0.11, "reach": 1.75, "tiers": 15, "boughs": 7,
              "droop": 0.10, "lift": 0.42, "roots": (4, 0.7, 1.2), "shape": 0.85, "wide": 0.74,
              "leaf": {"size": 0.52, "step": 0.585, "short": 0.6, "keep": (0.52, 0.163), "grow": (1.155, 1.775)}},
    "narrow": {"relief_tris": 5000, "height": 17.0, "bole": 3.2, "radius": 0.36, "reach": 2.9, "tiers": 27, "boughs": 8,
               "droop": 0.42, "lift": 0.18, "roots": (5, 0.9, 1.4), "shape": 0.72, "wide": 0.78,
              "leaf": {"size": 0.955, "step": 0.555, "short": 0.6, "keep": (0.475, 0.146), "grow": (1.23, 2.07)}},
    "wide": {"relief_tris": 5000, "height": 15.0, "bole": 1.5, "radius": 0.42, "reach": 4.7, "tiers": 23, "boughs": 9,
             "droop": 0.36, "lift": 0.24, "roots": (5, 1.0, 1.4), "shape": 0.80, "wide": 0.66,
              "leaf": {"size": 1.41, "step": 0.6, "short": 0.6, "keep": (0.49, 0.148), "grow": (1.25, 2.08)}},
    # Trunk of 3.5 m of radius at 12 m from the ground: the platforms of the Watch Ridge fit it.
    "giant": {"height": 54.0, "bole": 25.0, "radius": 3.4, "reach": 11.0, "tiers": 24, "boughs": 7,
              "droop": 0.40, "lift": 0.16, "roots": (8, 1.9, 1.5), "shape": 0.55, "wide": 0.52,
              "bark_metres": 2.6, "low": 4, "furrows": (19, 0.055), "relief_tris": 26000,
              "storey": (3, -0.28, 1.03),
              "leaf": {"size": 2.8, "step": 0.41, "short": 0.6, "keep": (0.60, 0.163), "grow": (1.22, 1.78)}},
    # The pillars of the wood: a bare red trunk and a crown that starts half way up.
    "column": {"height": 34.0, "bole": 15.5, "radius": 0.95, "reach": 5.4, "tiers": 21, "boughs": 6,
               "droop": 0.42, "lift": 0.16, "roots": (6, 1.7, 1.5), "shape": 0.6, "wide": 0.60,
               "bark_metres": 1.7, "low": 4, "furrows": (11, 0.075), "relief_tris": 16000,
              "storey": (3, -0.23, 1.05),
              "leaf": {"size": 1.38, "step": 0.41, "short": 0.6, "keep": (0.62, 0.168), "grow": (1.21, 1.77)}},
    # The great cedar of the Seven Fires.
    "great": {"height": 78.0, "bole": 27.0, "radius": 6.6, "reach": 17.0, "tiers": 24, "boughs": 8,
              "droop": 0.38, "lift": 0.16, "roots": (10, 2.1, 1.35), "shape": 0.5, "wide": 0.50,
              "bark_metres": 3.4, "low": 7, "furrows": (25, 0.050), "relief_tris": 34000,
              "storey": (4, -0.02, 1.06),
              "leaf": {"size": 3.8, "step": 0.45, "short": 0.6, "keep": (0.63, 0.156), "grow": (1.22, 1.84)}},
}
# Sides and rings of the trunk, share of the wooden boughs kept, folded cards or plain kites, and
# openness given back to the levels whose fewer sprays let the eye deeper in the crown.
LODS = [
    {"sides": 2.6, "rings": 1.0, "keep": 1.0, "fold": True, "open": 0.0, "wood": True},
    {"sides": 1.2, "rings": 0.5, "keep": 0.62, "fold": False, "open": 0.17, "wood": False},
    {"sides": 0.6, "rings": 0.28, "keep": 0.42, "fold": False, "open": 0.20, "wood": False},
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


def storey_shade(spec, tier, angle):
    """How deep in the gap between two storeys a bough of a giant lies: 1 at the foot of a
    storey, under the one above nothing of it is lit, 0 at its top. The storeys wind a little."""
    if "storey" not in spec:
        return 0.0
    many = spec["storey"][0]
    place = (tier + 0.35 * math.sin(2 * angle + tier // many * 1.7)) % many
    return float(np.clip(1.5 - place / many * 2.7, 0, 1))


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
            out[-1]["shade"] = storey_shade(spec, tier, angle)
    if "storey" in spec:
        # The farthest bough on each side stays whole, or the tree would lose its width.
        tips = np.array([bough["p"][-1] for bough in out])
        for k in {int(pick(tips[:, axis])) for axis in (0, 1) for pick in (np.argmin, np.argmax)}:
            out[k]["shade"] = 0.0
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


# Weight in the order in which the coarse levels lose their sprays, and shade, by kind of spray.
RANK = {"side": 1.0, "tip": 0.55, "roof": 0.9, "under": 1.35, "heart": 0.9}
DARK = {"side": 0.02, "tip": 0.0, "roof": 0.10, "under": 0.16, "heart": 0.34}


def wood_radius(bough):
    return min(bough["girth"] * 0.55, bough["length"] * 0.028)


def drawn_share(bough, spec):
    """Share of a bough that carries sprays: less at the foot of a storey and at the top of a giant."""
    if "storey" not in spec:
        return 1.0
    return (1 - 0.46 * bough.get("shade", 0.0)) * (1 - 0.38 * max(0.0, (bough["t"] - 0.70) / 0.30))


def hidden_wood(bough, spec):
    """The drawn wood of a bough: thinner and lower than the room that its sprays leave to it, and
    ended before the tip, so no splinter comes out over the needles."""
    points, thick = bough["p"], wood_radius(bough)
    reach = np.linspace(0, 0.8 * drawn_share(bough, spec), len(points))
    low = np.array([at_share(points, t) for t in reach]) - UP * (thick * 0.45 * np.minimum(1, reach * 5))[:, None]
    return {"p": low, "r": thick * np.linspace(0.8, 0.10, len(points))}


def sprays(spec, crown, rng, bend):
    """Every spray of the full tree. They leave each bough left and right and droop, lie along
    its flanks and under it so its wood is hidden from the side and from the ground, close its tip,
    and cover the trunk in the dark heart of the crown."""
    out, order = [], {}
    leaf = spec["leaf"]
    reach = max(bough["length"] for bough in crown)
    for bough in crown:
        points, long = bough["p"], bough["length"]
        # A short bough of the top wears short sprays.
        size = min(leaf["size"], long * leaf["short"] + 0.08 * leaf["size"])
        full = 0.55 + 0.45 * min(1.0, long / reach * 1.4)

        shade = bough.get("shade", 0.0)
        # The foot of a storey draws back: a gap in shade, not a hole on the sky.
        # Near the top of a giant the boughs shorten more, to a ragged point.
        thin = max(0.0, (bough["t"] - 0.70) / 0.30) if "storey" in spec else 0.0
        ends_at = drawn_share(bough, spec)
        size *= 1 - 0.45 * thin
        fall = 0.45 if "storey" in spec else 1.0

        def put(start, turn, pitch, roll, length, lift, kind):
            start, length = start * ends_at, length * (1 - 0.16 * shade)
            base = at_share(points, start)
            ahead = unit(at_share(points, min(start + 0.12, 1.0)) - at_share(points, max(start - 0.12, 0.0)))
            flat = unit(np.array([ahead[0], ahead[1], 0.0]))
            c, s = math.cos(turn), math.sin(turn)
            way = np.array([flat[0] * c - flat[1] * s, flat[0] * s + flat[1] * c, 0.0])
            slope = math.asin(np.clip(ahead[2], -1, 1)) * (0.4 + 0.6 * c) + pitch
            way = unit(way * math.cos(slope) + UP * math.sin(slope))
            length *= rng.uniform(0.86, 1.14)
            # Clear of the wood, which is thicker near the trunk.
            thick = wood_radius(bough) * (1 - 0.88 * start)
            clear = lift * size + (-thick * 1.3 if kind in ("tip", "under") else 0.0)
            if kind in ("roof", "under", "tip"):
                # It follows the bend of the bough, or the wood would come out through the card.
                ends = at_share(points, min(1.0, start + length / long))
                way = unit(unit(ends - base) + 0.8 * turn * np.cross(UP, flat))
            order[kind] = order.get(kind, 0) + 1
            out.append({"at": base + UP * clear, "d": way, "roll": roll, "size": length, "kind": kind,
                        "long": long, "tone": bough["tone"] * 0.45 + float(rng.random()) * 0.55,
                        "cell": int(rng.integers(0, 4)),
                        # The coarse levels keep the lowest ranks: tips first, wood covers last,
                        # evenly spaced through the crown. A giant is seen from below at every
                        # level: there the sprays under the wood stay.
                        "rank": (order[kind] * 0.618034) % 1.0 * (0.8 if kind == "under" and "low" in spec else RANK[kind]),
                        "off": thick * 1.5 + 0.01 * size if kind == "roof" else 0.0, "shade": shade})

        count = max(1, round((long - 0.10 * size) / (size * leaf["step"])))
        for k in range(count):
            share = 0.10 + 0.78 * (k + 0.5) / count
            grown = size * (0.70 + 0.42 * math.sin(math.pi * min(1.0, share + 0.14)) ** 0.8) * full
            for side in (-1, 1):
                at = float(np.clip(share + side * 0.18 / count + rng.uniform(-0.12, 0.12) / count, 0.03, 0.95))
                put(at, side * (rng.uniform(0.86, 1.16) - 0.42 * share), rng.uniform(-0.62, -0.16) * fall,
                    side * rng.uniform(0.28, 0.80), grown, rng.uniform(-0.02, 0.03), "side")
            # Sprays that lean on the flanks of the wood, one side and then the other: a flat one
            # is seen edge-on from the ground beside it, and would leave the wood in sight.
            put(max(0.01, share - 0.55 / count), 0.0, 0.0, (1 if k % 2 else -1) * rng.uniform(0.75, 1.05),
                max(grown, 2.1 * long * 0.78 / count) if count > 1 else grown, 0.0, "roof")
            # Under the wood, for the eye that looks up from the ground.
            if k % 2 == 0:
                put(max(0.01, share - 0.55 / count), rng.uniform(-0.08, 0.08), 0.0, rng.uniform(-0.35, 0.35),
                    max(grown, 2.1 * long * 0.78 / count) if count > 1 else grown, -0.015, "under")
        # The bough ends in a spray, not in a bare point: its tip stays where the bough ends.
        put(max(0.0, (spec["storey"][2] if "storey" in spec else 1.03) - size * 0.80 / long), rng.uniform(-0.12, 0.12), -0.06, rng.uniform(-0.25, 0.25),
            size * 0.86, -0.01, "tip")
        if long > 0.2 * reach and bough["z"] > spec["bole"]:
            # Its face to the outside, it climbs or falls along the trunk and hides it. On the bare
            # trunk of a giant it would read as a dark hole: there it never hangs.
            low_down = "storey" in spec and bough["z"] - size < spec["bole"]
            climb = 1 if low_down or (len(out) % 2 and bough["t"] < 0.8) else -1
            put(0.05, rng.uniform(-0.45, 0.45), climb * rng.uniform(1.0, 1.35), rng.uniform(-0.3, 0.3) + (math.pi if climb > 0 else 0.0),
                min(size, long * 0.6), 0.0, "heart")
    if "storey" in spec:
        # The leader: a few narrow sprays that rise from the end of the trunk.
        for k in range(4):
            way = np.array([math.cos(k * 1.7), math.sin(k * 1.7), 0.0])
            z = spec["height"] * (0.950 - 0.012 * k)
            out.append({"at": np.array([*bend(z), z]), "d": unit(UP + way * (0.10 + 0.16 * k)), "roll": k * 0.8,
                        "size": spec["height"] * 0.030, "kind": "tip", "long": reach * 0.1, "tone": 0.3 + 0.1 * k,
                        "cell": k, "rank": 0.0, "off": 0.0, "shade": 0.0})
    # Sprays that hang along the trunk from the first boughs up, evenly around it: between two
    # boughs the bare wood would show in the middle of the crown.
    bole, height = spec["bole"], spec["height"]
    size, turn = leaf["size"], float(rng.uniform(0, math.tau))
    z = bole + (1.15 if "storey" in spec else 0.45) * size
    while z < bole + 0.72 * (height - bole):
        girth = spec["radius"] * (1 - z / height) ** 0.72 * 1.08
        way = np.array([math.cos(turn), math.sin(turn), 0.0])
        foot = np.array([*bend(z), z]) + way * (girth + 0.04 * size)
        out.append({"at": foot, "d": unit(way * 0.30 - UP + rng.normal(0, 0.08, 3)),
                    "roll": float(rng.uniform(-0.3, 0.3)), "size": size * float(rng.uniform(0.85, 1.1)), "kind": "heart",
                    "long": reach * 0.8, "tone": float(rng.random()), "cell": int(rng.integers(0, 4)),
                    "rank": float(rng.random()) * RANK["heart"], "off": 0.0})
        turn += 2.39996
        z += size * size * (0.28 if "low" in spec else 0.42) / (math.tau * (girth + 0.12 * size))
    return out


def spray(mesh, spec, item, lod):
    """One card cut on the outline of the picture (conifer_sprays.OUTLINE), folded as a roof and
    bent down at the tip; the coarse levels wear a plain kite."""
    size = item["size"] * lod["grow"]
    way = item["d"]
    base = item["at"] - way * (size - item["size"]) * 0.62
    across = unit(np.cross(way, UP))
    above = np.cross(across, way)
    c, s = math.cos(item["roll"]), math.sin(item["roll"])
    side, top = across * c + above * s, above * c - across * s
    base = base + top * item["off"]
    cx, cy = item["cell"] % 2 * 0.5, item["cell"] // 2 * 0.5
    dark = DARK[item["kind"]]
    if lod["fold"]:
        # Foot, the two sides, the two corners of the tip; the raised heart folds them.
        wide, tip = OUTLINE[1], OUTLINE[2]
        fall = {"roof": 0.0, "heart": 0.0, "under": -0.04}.get(item["kind"], -0.18)
        spots = [(0.0, 0.0, -0.02), (wide[1], wide[0], -0.01), (tip[1], 1.0, fall), (-tip[1], 1.0, fall),
                 (-wide[1], wide[0], -0.01), (0.0, 0.46, -0.02 if item["kind"] == "under" else 0.12)]
        faces = [(k, (k + 1) % 5, 5) for k in range(5)]
    else:
        spots = [(0.0, 0.0, 0.0), (0.5, 0.40, 0.0), (0.0, 1.0, 0.0), (-0.5, 0.40, 0.0)]
        faces = [(0, 1, 2, 3)]
    verts, norms, uvs, cols = [], [], [], []
    for x, v, high in spots:
        p = base + (way * v + side * x + top * high) * size
        middle = spec["bend"](p[2])
        out = np.array([p[0] - middle[0], p[1] - middle[1], 0.0])
        n = unit(unit(out) * 0.55 + UP * 0.75 + side * x * 0.7 + way * 0.15)
        if "storey" in spec:
            # Shade gathers under and behind each storey, light stays on its upper outer rim.
            shade = item.get("shade", 0.9)
            rim = float(np.clip(np.linalg.norm(out) / (item["long"] + 1e-6), 0, 1)) ** 2 * (0.4 + 0.6 * v)
            low = np.clip(shade * 1.1 + (0.30 if item["kind"] in ("under", "heart") else 0.0) + 0.45 * (1 - rim)
                          + spec["storey"][1], 0, 1.6)
            n = unit(unit(out) * 0.62 + UP * (0.85 - 0.55 * low) + side * x * 0.7 + way * 0.15)
        tip = float(np.clip(np.linalg.norm(out) / (item["long"] + 1e-6), 0, 1))
        openness = np.clip(0.01 + 0.70 * tip ** 1.5 + 0.22 * v + 0.08 * abs(x) * 2 - dark + lod["open"], 0, 1)
        if "storey" in spec:
            openness = float(np.clip(0.13 + openness * (1.02 - 0.42 * min(low, 1.3)), 0, 1))
        verts.append(p)
        norms.append(n)
        uvs.append((cx + (x + 0.5) * 0.5, 1 - (cy + 0.5) + v * 0.5))
        sway = (max(p[2], 0) / spec["height"]) ** 1.3 * 0.55 + 0.35 * tip * tip
        cols.append((min(1.0, float(sway)), float(openness), item["tone"], 1.0))
    mesh.add(verts, norms, uvs, cols, faces)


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
    # The leaves draw from their own numbers: they can change while the wood stays the same.
    needles = sprays(spec, crown, np.random.default_rng(args.seed + 9000), bend)
    spec["bend"] = bend
    keep, grow = (1.0, *spec["leaf"]["keep"]), (1.0, *spec["leaf"]["grow"])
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
                tube(bark, hidden_wood(bough, spec),
                     5 if "low" in spec else 3, 2, spec["height"], None, coat.wide if coat else 0.8)
        for item in sorted(needles, key=lambda i: i["rank"])[:round(len(needles) * keep[level])]:
            spray(leaves, spec, item, lod | {"grow": grow[level]})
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
