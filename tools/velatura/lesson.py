#!/usr/bin/env python3
"""Prepares the lesson of a zone: what the network reads, what the master says, the baked light.

Usage: python tools/velatura/lesson.py <zone_dir> <lesson.pt>

In a zone with people, creatures and objects the baked light knows the land alone, and `moved` marks
where they change what the master says. The zone of the land is looked for beside it.
"""

import argparse
from pathlib import Path

import baked
import torch
from master import (
    calm_slopes,
    features,
    lens_of,
    load,
    load_land,
    openness,
    slopes,
    to_land,
    unproject,
)

# Beyond this (m) the sky maps say nothing useful; a picture full of what is nearer than 1 m, or
# of sky, teaches nothing.
FARTHEST = 120
MOST_TOO_NEAR = 0.12
LEAST_LAND = 0.25
# A thing counts where it hides or opens this much of the sky.
LEAST_MOVED = 0.05


def look(stem):
    depth, card = load(stem, 2)
    place = unproject(depth, card)
    axes, origin = to_land(card)
    return depth > 0, card, place, slopes(place), axes, place @ axes + origin


def lowest_ground(views, centre):
    spots = torch.cat([view[5][view[0]] for view in views])
    near = spots[(spots - centre).abs()[:, [0, 2]].amax(-1) < 40]
    return torch.floor(near[:: len(near) // 500_000 + 1, 1].quantile(0.02)) - 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zone", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    torch.set_grad_enabled(False)
    maps, frames, things = load_land(args.zone)
    views = [look(path.with_suffix("")) for path in sorted(args.zone.glob("eye_*.json"))]
    centre = torch.tensor(frames[0][3], dtype=torch.float64)
    light, corner = baked.bake(maps, frames, centre, lowest_ground(views, centre))
    rows = {key: [] for key in ("seen", "open", "held", "baked", "calm", "moved")}
    for known, card, place, slope, axes, spot in views:
        far = -place[..., 2]
        used = known & (far < FARTHEST)
        too_near = (far[used] < 1.0).float().mean()
        if used.float().mean() < LEAST_LAND or too_near > MOST_TOO_NEAR:
            continue
        lean, share = calm_slopes(slope, known, axes)
        answer, held = torch.ones(known.shape), torch.zeros(known.shape, dtype=torch.bool)
        answer[used], held[used] = openness(spot[used], lean[used], maps, frames)
        moved = torch.zeros(known.shape, dtype=torch.bool)
        if things is not None:
            still = answer.clone()
            answer[used], held[used] = openness(spot[used], lean[used], maps, frames, things)
            moved = held & ((answer - still).abs() > LEAST_MOVED)
        base = torch.ones(known.shape)
        base[used] = baked.read(light, corner, spot[used], lean[used])
        seen = features(place, slope, axes, known, float(lens_of(card)[1, 1].abs()))
        rows["seen"].append(seen.permute(2, 0, 1).half())
        rows["open"].append(answer.half())
        rows["held"].append(held)
        rows["baked"].append(base.half())
        rows["calm"].append(share.half())
        rows["moved"].append(moved)
    lesson = {key: torch.stack(row) for key, row in rows.items()}
    torch.save({**lesson, "light": light.half(), "corner": corner}, args.out)
    held = lesson["held"]
    answer, base = lesson["open"].float()[held], lesson["baked"].float()[held]
    print(
        f"{args.zone.name}: {len(lesson['open'])} of {len(views)} views, open {answer.mean():.3f},"
        f" error of the baked light {(base - answer).abs().mean():.4f},"
        f" of no shade at all {(1 - answer).abs().mean():.4f}"
    )
    if things is not None:
        moved = lesson["moved"]
        off = (lesson["baked"].float() - lesson["open"].float())[moved].abs().mean()
        print(f"  things change {moved.float().mean():.1%} of the points: there it is {off:.4f}")


if __name__ == "__main__":
    main()
