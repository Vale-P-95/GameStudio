#!/usr/bin/env python3
# PROTOTYPE - NOT FOR PRODUCTION
"""Finds maps kept twice: the same bytes in several GLBs, or an LOD map that is a level of LOD0.

lod_twins.py <img> <work>  ->  prints a table, writes <work>/twins.json
"""
import collections
import json
import sys

import numpy as np
from PIL import Image

import bench


def main(img: str, work: str) -> None:
    with open(f"{img}/manifest.json") as handle:
        entries = json.load(handle)
    users = collections.defaultdict(list)
    for m in entries:
        users[m["file"]].append(m["source"].rsplit("/", 1)[1])
    twins = {"same": {f: u for f, u in users.items() if len(u) > 1}, "level": []}
    for f, u in twins["same"].items():
        print("same bytes:", next(m["name"] for m in entries if m["file"] == f), u)
    by_name = collections.defaultdict(dict)
    for m in entries:
        by_name[(m["name"], m["source"].rsplit("/", 1)[0])][m["file"]] = m
    for (name, _), files in by_name.items():
        if len(files) < 2:
            continue
        pics = {f: np.asarray(Image.open(f"{img}/{f}").convert("RGB")) for f in files}
        big, small = sorted(files, key=lambda f: -pics[f].shape[0])[:2]
        if pics[big].shape[0] != pics[small].shape[0] * 2:
            continue
        role = bench.role_of(files[big]["role"])
        half = bench.halved(pics[big], role)
        other = pics[small]
        busy = np.ptp(other.reshape(other.shape[0] // 4, 4, -1, 4, 3), axis=(1, 3)).max(-1) > 1
        busy = busy.repeat(4, 0).repeat(4, 1)
        if role == "normal":
            d = np.degrees(np.arccos(np.clip((bench.vectors(half) * bench.vectors(other)).sum(-1), -1, 1)))[busy]
            text = f"mean {d.mean():.2f} deg, p99 {np.percentile(d, 99):.1f}"
        else:
            d = np.abs(half.astype(int) - other).max(-1)[busy]
            text = f"mean {d.mean():.2f}/255, p99 {np.percentile(d, 99):.0f}"
        twins["level"].append({"name": name, "role": role, "difference": text})
        print("level 1 of LOD0:", name, text)
    with open(f"{work}/twins.json", "w") as handle:
        json.dump(twins, handle, indent=1)


if __name__ == "__main__":
    main(*sys.argv[1:])
