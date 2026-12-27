#!/usr/bin/env python3
"""Lights every hearth of the rooms: finds the beds of glowing coals and the glowing doors of the
stoves in the room models and gives each its flame in interiors.json.

`flame` is width, height and depth of the fire in metres, measured on its coals; `yaw` (degrees)
turns it with the stove. A flat orange pane behind the bars of a stove door is darkened to embers,
because the flame now burns in front of it. Run it again after a rebuild of the rooms; it changes
nothing the second time.

    python tools/blender/fire_beds/room_fires.py [--check]

--check only reports, and exits with 1 when a bed of coals or a stove has no flame.
Needs numpy, not Blender.
"""

import json
import math
import sys

import numpy as np
from strip_painted_fire import ROOT, Model

ROOMS = ROOT / "assets/art/3d/environments/hollow_plains/interiors"
# Share of its coals a flame covers.
SPREAD = 0.68
# Coals of one hearth are nearer than this (m); a listed fire this near is theirs.
SAME_BED = 0.16
SAME_FIRE = 0.75
# Crumbs of coal fallen aside make no fire of their own (coals, metres).
FEW = 8
# Height of the flames over a bed that had none, by the width of the bed, and its limits (m).
RISE, LOW, HIGH = 0.45, 0.13, 0.32
# No fire indoors stands taller than this (m).
TALLEST = 0.45
# A pot over the middle of the coals (within OVER metres), with a gap below it, stops the flames:
# their tongues rise LICK times the height of the fire.
OVER, GAP, LICK = 0.12, 0.08, 1.35


def shells(faces, where):
    """Label of the connected shell of every triangle."""
    _, weld = np.unique(where.round(4), axis=0, return_inverse=True)
    corner = weld.reshape(-1)[faces]
    label = np.arange(corner.max() + 1)
    while True:
        least = label[corner].min(1)
        fresh = label.copy()
        for side in range(3):
            np.minimum.at(fresh, corner[:, side], least)
        fresh = fresh[fresh]
        if (fresh == label).all():
            return label[corner[:, 0]]
        label = fresh


def beds(boxes):
    """Joins the coals that touch into beds: [low, high, how many]."""
    found = []
    for box in boxes:
        joined = [*box, 1]
        apart = []
        for bed in found:
            near = (bed[0] - SAME_BED < joined[1]).all() and (bed[1] + SAME_BED > joined[0]).all()
            if near:
                low, high = np.minimum(bed[0], joined[0]), np.maximum(bed[1], joined[1])
                joined = [low, high, bed[2] + joined[2]]
            else:
                apart.append(bed)
        found = [*apart, joined]
    return found


def look(path, darken):
    """The beds of coals, the glowing panes and all points of a room; darkens the panes if asked."""
    model, coals, panes, points = Model(path), [], [], []
    names = [stuff["name"] for stuff in model.head["materials"]]
    for node in model.head["nodes"]:
        if "mesh" not in node:
            continue
        for part in model.head["meshes"][node["mesh"]]["primitives"]:
            data = part["attributes"]
            points.append(model.read(data["POSITION"]))
            if "Glow" not in names[part["material"]] or "TEXCOORD_1" not in data:
                continue
            where, kind = model.read(data["POSITION"]), model.read(data["TEXCOORD_1"])[:, 0]
            colour = model.read(data["COLOR_0"])[:, :3]
            faces = model.view(part["indices"]).reshape(-1, 3).astype(int)
            label = shells(faces, where)
            for shell in np.unique(label):
                mine = faces[label == shell]
                own = np.unique(mine)
                low, high = where[own].min(0), where[own].max(0)
                if kind[own].mean() > 0.9 and kind[own].max() < 1.5:
                    coals.append((low, high))
                    continue
                if node.get("name") != "Base" or kind[own].max() > 0.1 or len(mine) > 4:
                    continue
                red, green, blue = colour[own].mean(0)
                wide = math.hypot(high[0] - low[0], high[2] - low[2])
                tall = high[1] - low[1]
                burns = red > 0.4 and green < red * 0.42 and blue < red * 0.12
                if not (burns and 0.08 < wide < 0.35 and 0.08 < tall < 0.35):
                    continue
                edges = where[mine[0]]
                normal = np.cross(edges[1] - edges[0], edges[2] - edges[0])
                panes.append((low, high, wide, tall, math.degrees(math.atan2(normal[0], normal[2]))))
                raw = model.view(data["COLOR_0"])
                raw[own, :3] = (raw[own, :3] * 0.12).astype(raw.dtype)
    if darken and panes:
        model.save()
    return beds(coals), panes, np.concatenate(points)


def under_pot(tall, foot, points):
    """Height of a fire at `foot` that would be `tall`, kept below the pot that hangs over it."""
    above = points[np.hypot(points[:, 0] - foot[0], points[:, 2] - foot[2]) < OVER][:, 1] - foot[1]
    # What rises from the bed without a gap is its wood.
    above = np.concatenate([[0.0], np.sort(above[above > 0.0])])
    hung = above[1:][np.diff(above) > GAP]
    return min(tall, TALLEST, max(hung[0] / LICK, LOW) if len(hung) else TALLEST)


def nearest(fire, coals):
    """Index of the bed a listed fire burns on, or -1."""
    best, reach = -1, math.inf
    for index, (low, high, _) in enumerate(coals):
        middle, span = (low + high) / 2, high - low
        far = math.dist((fire["pos"][0], fire["pos"][2]), (middle[0], middle[2]))
        limit = max(SAME_FIRE, max(span[0], span[2]) * 0.6)
        if far < min(limit, reach) and abs(fire["pos"][1] - middle[1]) < 0.4:
            best, reach = index, far
    return best


def light(room, coals, panes, points):
    """Gives the fires of a room their measures; returns how many it added or changed."""
    fires, before = room.setdefault("fires", []), json.dumps(room.get("fires", []))
    whole = [bed for bed in coals if bed[2] >= FEW]
    coals = whole or coals
    homes = [-1 if "yaw" in fire else nearest(fire, coals) for fire in fires]
    owned = [[f for f, home in zip(fires, homes) if home == index] for index in range(len(coals))]
    for (low, high, many), mine in zip(coals, owned):
        middle, span = (low + high) / 2, high - low
        if not mine:
            if many < FEW:
                continue
            tall = min(max(max(span[0], span[2]) * RISE, LOW), HIGH)
            foot = [middle[0], high[1] - 0.03, middle[2]]
            mine = [{"pos": foot, "size": [span[0] * SPREAD / 1.9, tall / 1.15]}]
            fires.append(mine[0])
        if len(mine) > 2:
            # Many small tongues on one bed are one fire.
            mine[0]["size"] = [mine[0]["size"][0], max(fire["size"][1] for fire in mine)]
            for spare in mine[1:]:
                fires.remove(spare)
            mine = mine[:1]
        for fire in mine:
            wide, deep = span[0] * SPREAD, span[2] * SPREAD
            if len(mine) == 1:
                fire["pos"][0], fire["pos"][2] = middle[0], middle[2]
            else:
                wide *= 0.6
            fire["pos"] = [round(float(value), 3) for value in fire["pos"]]
            tall = under_pot(max(fire["size"][1] * 1.15, 0.12), fire["pos"], points)
            fire["flame"] = [round(float(value), 2) for value in (wide, tall, deep)]
            fire["size"] = [round(float(value), 3) for value in fire["size"]]
    for low, high, wide, tall, yaw in panes:
        middle = (low + high) / 2
        out = np.array([math.sin(math.radians(yaw)), 0, math.cos(math.radians(yaw))]) * 0.015
        # A fire of no size stood behind this pane.
        fires[:] = [
            fire for fire in fires if "yaw" in fire or math.dist(fire["pos"], middle) > 0.35
        ]
        foot = [middle[0] + out[0], low[1] + 0.005, middle[2] + out[2]]
        fires.append(
            {
                "pos": [round(float(value), 3) for value in foot],
                "size": [round(wide, 2), round(float(tall), 2)],
                "flame": [round(wide * 0.8, 2), round(float(tall) * 0.72, 2), 0.07],
                "yaw": round(yaw, 1),
            }
        )
    return json.dumps(fires) != before


def main():
    check = "--check" in sys.argv
    book = ROOMS / "interiors.json"
    data, changed = json.loads(book.read_text()), []
    for name, room in sorted(data["rooms"].items()):
        coals, panes, points = look(ROOMS / name / f"{name}.glb", not check)
        if light(room, coals, panes, points):
            changed.append(name)
            print(name, len(room["fires"]), "fires", len(panes), "panes")
    if not check and changed:
        book.write_text(json.dumps(data, sort_keys=True))
    sys.exit(1 if check and changed else 0)


if __name__ == "__main__":
    main()
