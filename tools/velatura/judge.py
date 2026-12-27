#!/usr/bin/env python3
"""How far each way of shading is from the master, on the same eyes drawn by Godot.

Usage: python tools/velatura/judge.py <compare_dir> <zones_dir> [--sheet out.png] [--net net.pt]
<compare_dir> comes from compare.gd, <zones_dir> from capture.gd. "fit" is the error once the way
has been stretched to be as deep as the master: a taste for darkness does not count. With --net
the darkness of Godot is checked against that of the network in PyTorch: they must agree.
In a zone with things a second row counts only the points whose light they change.
"""

import argparse
import re
from collections import defaultdict
from pathlib import Path

import baked
import net
import numpy as np
import torch
import torch.nn.functional as F
from lesson import LEAST_MOVED
from master import (
    calm_slopes,
    features,
    land_of,
    lens_of,
    load,
    load_land,
    openness,
    slopes,
    to_land,
    unproject,
)
from PIL import Image

MODES = ("sky_shade", "baked", "velatura")
FARTHEST = 120
FEWEST_POINTS = 2000


def quarter(stem, depth, card):
    """The points that the network looks at: where they are, their slopes, the axes of the eye."""
    height, width = depth.shape
    x = (torch.arange((width + 3) // 4) * 4 + 2).clamp(max=width - 1)
    y = (torch.arange((height + 3) // 4) * 4 + 2).clamp(max=height - 1)
    picked = depth[y][:, x]
    place = unproject(picked, card, x, y)
    return (x, y), picked > 0, place, slopes(place)


def darkness(stem, card):
    width, height = card["size"]
    values = np.fromfile(f"{stem}.shade.f32", dtype=np.float32).reshape(height, width)
    return torch.from_numpy(values.copy())


def off(shade, master):
    """Error, error once fitted, likeness."""
    error = (shade - master).abs().mean()
    if shade.std() < 1e-3:
        return error, (master - master.mean()).abs().mean(), torch.tensor(0.0)
    a, b = shade - shade.mean(), master - master.mean()
    fitted = (b - a * (a * b).mean() / a.var()).abs().mean()
    return error, fitted, torch.corrcoef(torch.stack([shade, master]))[0, 1]


def agree(trained, stem, card, light):
    """The mean difference between Godot and PyTorch, at the points of the network."""
    depth, _ = load(stem)
    (x, y), known, place, slope = quarter(stem, depth, card)
    axes, origin = to_land(card)
    lean, _ = calm_slopes(slope, known, axes)
    points, corner = light
    spot = place @ axes + origin
    base = baked.read(points, corner, spot.reshape(-1, 3), lean.reshape(-1, 3)).view(known.shape)
    at = spot + lean * baked.PUSH - corner
    edge = torch.minimum(at, torch.tensor(points.shape[:1:-1]) - 1 - at)
    within = (torch.minimum(edge[..., 0], edge[..., 2]) * 0.25 + 1).clamp(0, 1).float()
    base = 0.85 * (1 - within) + base * within  # open_beyond in velatura.gd
    base[~known] = 1
    seen = features(place, slope, axes, known, float(lens_of(card)[1, 1].abs()))
    pad = (0, seen.shape[1] % 2, 0, seen.shape[0] % 2)
    seen = F.pad(seen.permute(2, 0, 1)[None], pad, mode="replicate")
    ours = trained(seen, F.pad(base[None, None], pad, mode="replicate"))[0, 0]
    ours = ours[: len(y), : len(x)]
    # The point of the shader falls on a corner of four: here it takes the nearest, at 2 + 4 n.
    theirs = darkness(stem, card)[y][:, x]
    strength = (1 - theirs[known]).mean() / (1 - ours[known]).mean()
    return (1 - (1 - ours) * strength - theirs)[known].abs().mean()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pictures", type=Path)
    parser.add_argument("zones", type=Path)
    parser.add_argument("--sheet", type=Path)
    parser.add_argument("--net", type=Path)
    args = parser.parse_args()
    torch.set_grad_enabled(False)
    trained = net.load(args.net) if args.net else None
    scores = defaultdict(list)
    rows = []
    for path in sorted(args.pictures.glob("*_plain.json")):
        stem = str(path).removesuffix("_plain.json")
        zone = re.sub(r"_\d+$", "", Path(stem).name)
        depth, card = load(f"{stem}_plain")
        land = land_of(args.zones / zone)
        (x, y), known, place, slope = quarter(stem, depth, card)
        axes, origin = to_land(card)
        lean, _ = calm_slopes(slope, known, axes)
        used = known & (-place[..., 2] < FARTHEST)
        master, held = torch.ones(known.shape), torch.zeros(known.shape, dtype=torch.bool)
        maps, frames, things = load_land(args.zones / zone)
        spot = place @ axes + origin
        master[used], held[used] = openness(spot[used], lean[used], maps, frames, things)
        if held.sum() < FEWEST_POINTS:
            continue
        near = torch.zeros_like(held)
        if things is not None:
            still, _ = openness(spot[used], lean[used], maps, frames)
            near[used] = (master[used] - still).abs() > LEAST_MOVED
            near &= held
        row = [master]
        scores[zone, "nothing"].append(off(torch.ones(int(held.sum())), master[held]))
        for mode in MODES:
            if not Path(f"{stem}_{mode}.shade.f32").exists():
                continue
            shade = darkness(f"{stem}_{mode}", card)[y][:, x]
            row.append(shade)
            scores[zone, mode].append(off(shade[held], master[held]))
            if near.sum() > FEWEST_POINTS // 10:
                scores[f"{zone} near the things", mode].append(off(shade[near], master[near]))
        if trained and Path(f"{stem}_velatura.json").exists():
            light = baked.load(args.pictures / land)
            print(f"{Path(stem).name}: {agree(trained, f'{stem}_velatura', card, light):.4f} apart")
        rows.append(torch.cat(row, 1))
    print("zone, way: error, fit, likeness, views")
    for (zone, mode), values in scores.items():
        error, fit, like = (sum(value) / len(values) for value in zip(*values, strict=True))
        print(f"{zone}, {mode}: {error:.4f}, {fit:.4f}, {like:.2f}, {len(values)}")
    if args.sheet:
        sheet = torch.cat([row for row in rows if row.shape == rows[0].shape])
        Image.fromarray((sheet * 255).byte().numpy()).save(args.sheet)


if __name__ == "__main__":
    main()
