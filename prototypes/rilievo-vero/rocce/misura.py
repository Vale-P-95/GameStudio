"""PROTOTYPE - NOT FOR PRODUCTION
Checks the baked pieces against the old ones and counts the triangles of the real land.
  python3 misura.py <folder of the baked GLB> [repository with the real assets]"""
import collections
import glob
import json
import os
import sys

import numpy as np
from scipy.spatial import cKDTree

from spacca import loose, read_glb, sample

folder, game = sys.argv[1], (sys.argv + ["/home/user/GameStudio"])[2]
KIT = game + "/assets/art/3d/environments/hollow_plains/%s/%s%s.glb"
DATA = game + "/src/levels/hollow_plains/data/"


def triangles(path):
    return sum(len(p["F"]) for p in read_glb(path))


def solid(path):
    p = max((p for p in read_glb(path) if "Grass" not in p["material"]), key=lambda p: len(p["F"]))
    return p["P"][p["F"]]


counts = {}
print("piece | box grows mm | old skin to new, 50/95/99 % mm")
for path in sorted(glob.glob(folder + "/*_prima.glb")):
    name = os.path.basename(path)[:-10]
    old, new = solid(path), solid(f"{folder}/{name}.glb")
    a, b = old.reshape(-1, 3), new.reshape(-1, 3)
    grows = max((a.min(0) - b.min(0)).max(), (b.max(0) - a.max(0)).max()) * 1000
    gap = cKDTree(sample(new, 0.02)).query(sample(old, 0.05))[0] * 1000
    print(name, "| %.1f |" % grows, *np.percentile(gap, [50, 95, 99]).round(1))
    if os.path.exists(KIT % (name, name, "")):
        counts[name] = ([triangles(KIT % (name, name, s)) for s in ("", "_LOD1", "_LOD2")],
                        [triangles(f"{folder}/{name}{s}.glb") for s in ("", "_LOD1")]
                        + [triangles(KIT % (name, name, "_LOD2"))])

kinds = json.load(open(DATA + "hollow_plains_objects.json"))["kinds"]
things = json.load(open(DATA + "hollow_plains_layout.json"))["objects"]
for path in glob.glob(DATA + "zones/*.json"):
    zone = json.load(open(path))
    things += zone.get("objects", [])
    kinds.update(zone.get("kinds", {}))
things = [t for t in things if t["k"] in counts]
print({k: [n, *counts[k]] for k, n in collections.Counter(t["k"] for t in things).most_common()})
at = np.array([[t["x"], t["z"]] for t in things])
steps = np.array([kinds[t["k"]].get("steps", [22, 55]) for t in things])
both = np.array([counts[t["k"]] for t in things])
seen = []
for eye in np.r_[at + [0, 4], [[-52, 309]]]:  # beside each piece, then the picture of the fountain
    far = np.linalg.norm(at - eye, axis=1)
    level = (far > steps[:, 0]).astype(int) + (far > steps[:, 1])
    near = far < 450
    seen.append([both[near, k, level[near]].sum() for k in (0, 1)])
seen = np.array(seen)
for label, row in (("fountain", seen[-1]), ("median", np.median(seen, 0)), ("heaviest", seen[np.argmax(seen[:, 0])])):
    print("triangles all round, no ink nor shadow, before and after:", label, row)
