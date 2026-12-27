"""The master of Velatura: the share of open sky that each point of a picture sees.

A zone is a folder written by tools/godot/velatura/capture.gd: `sky.f32` holds the depth of the
land seen from each side of the sky, `eye_*.f32` the depth of the pictures to learn from.
Whatever is out of the picture counts too: the sky maps hold the whole zone.
"""

import json
import math
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F

UP = torch.tensor([0.0, 1.0, 0.0], dtype=torch.float64)
QUARTER_WIDTH = 480
# Reach (m) of the first guess of what stands close: also in velatura.glsl.in.
NEAR_REACH = (0.3, 1.2)


def lens_of(card):
    return torch.tensor(card["projection"], dtype=torch.float64).view(4, 4).T


def load(stem, step=1):
    """The depth of a picture, one point in `step` a side, and its card."""
    card = json.loads(Path(f"{stem}.json").read_text())
    width, height = card["size"]
    step = 1 if width <= QUARTER_WIDTH else step
    depth = np.fromfile(f"{stem}.f32", dtype=np.float32).reshape(height, width)
    return torch.from_numpy(depth[step // 2 :: step, step // 2 :: step].copy()), card


def load_sky(zone):
    """The maps from the sky and, for each, its axes, its place and its lens."""
    frames = json.loads(Path(zone, "sky.json").read_text())
    maps = np.memmap(Path(zone, "sky.f32"), dtype=np.float32, mode="r")
    side = round((maps.size / len(frames)) ** 0.5)
    return maps.reshape(len(frames), side, side), frames


def land_of(zone):
    """The name of the zone without things, or its own."""
    card = Path(zone, "things.json")
    return json.loads(card.read_text())["land"] if card.exists() else Path(zone).name


def load_land(zone):
    """The maps of the still land, their axes, and the maps of the things that stand on it."""
    maps, frames = load_sky(zone)
    land = land_of(zone)
    if land == Path(zone).name:
        return maps, frames, None
    return load_sky(Path(zone).parent / land)[0], frames, maps


def _shorter_step(place, axis):
    """The step to the neighbour nearest in depth: it does not jump over an edge."""
    back = torch.diff(place, dim=axis, prepend=place.narrow(axis, 0, 1))
    ahead = torch.diff(place, dim=axis, append=place.narrow(axis, -1, 1))
    back.narrow(axis, 0, 1).fill_(1e9)
    ahead.narrow(axis, place.shape[axis] - 1, 1).fill_(1e9)
    return torch.where(back[..., 2:].abs() < ahead[..., 2:].abs(), back, ahead)


def slopes(place):
    """The slope at each point, facing the eye, from the places of its neighbours."""
    slope = torch.linalg.cross(_shorter_step(place, 1), _shorter_step(place, 0))
    slope = slope / slope.norm(dim=-1, keepdim=True).clamp_min(1e-9)
    return torch.where((slope * place).sum(-1, keepdim=True) > 0, -slope, slope)


def unproject(depth, card, x=None, y=None):
    """Where each point is for the eye (m). x and y: its column and row in the whole picture."""
    height, width = depth.shape
    if x is None:
        whole_width, whole_height = width, height
        x, y = torch.arange(width), torch.arange(height)
    else:
        whole_width, whole_height = card["size"]
    row, column = torch.meshgrid(y.double(), x.double(), indexing="ij")
    clip = torch.stack(
        [
            (column + 0.5) / whole_width * 2 - 1,
            (row + 0.5) / whole_height * 2 - 1,
            depth.double().clamp_min(1e-7),
            torch.ones_like(column),
        ],
        -1,
    )
    place = clip @ torch.linalg.inv(lens_of(card)).T
    return place[..., :3] / place[..., 3:]


def to_land(card):
    """The axes of the eye as rows, and where it stands."""
    axes = torch.tensor(card["basis"], dtype=torch.float64)
    return axes, torch.tensor(card["origin"], dtype=torch.float64)


def calm(slope, known):
    """1 where the slopes around agree, 0 in grass and leaves. As `calm` in velatura.glsl.in."""
    height, width = known.shape
    sums = torch.cat([slope.float() * known[..., None], known[..., None].float()], -1)
    sums = F.pad(sums.permute(2, 0, 1)[None], (0, width % 2, 0, height % 2), mode="replicate")
    sums = F.pad(F.avg_pool2d(sums, 2), (1, 1, 1, 1), mode="replicate")
    sums = F.avg_pool2d(sums, 3, 1)[0]
    share = sums[:3].norm(dim=0) / sums[3].clamp_min(1e-6)
    share = ((share - 0.4) / 0.3).clamp(0, 1)
    share = share * share * (3 - 2 * share)
    return share.repeat_interleave(2, 0).repeat_interleave(2, 1)[:height, :width]


def calm_slopes(slope, known, axes):
    """Slopes in the land; blades and leaves take the light of the ground they stand on."""
    share = calm(slope, known)[..., None].double()
    lean = slope @ axes * share + UP * (1 - share)
    return lean / lean.norm(dim=-1, keepdim=True).clamp_min(1e-6), share[..., 0]


def close_by(place, slope, up, known, lens):
    """What stands close above each slope: a first guess. As `nearby` in velatura.glsl.in."""
    height, width, _ = place.shape
    place, slope, up = place.float(), slope.float(), up.float()
    row, column = torch.meshgrid(torch.arange(height), torch.arange(width), indexing="ij")
    guesses = []
    for reach in NEAR_REACH:
        points = reach * lens * 0.5 * height / (-place[..., 2]).clamp_min(0.05)
        points = points.clamp(1, 32)
        total = 0
        for k in range(8):
            turn = (k + 0.5) * math.pi / 4
            x = column + torch.floor(math.cos(turn) * points + 0.5).long()
            y = row + torch.floor(math.sin(turn) * points + 0.5).long()
            inside = (x >= 0) & (x < width) & (y >= 0) & (y < height)
            x, y = x.clamp(0, width - 1), y.clamp(0, height - 1)
            way = place[y, x] - place
            far = way.norm(dim=-1).clamp_min(1e-4)
            total = total + (inside & known[y, x]) * ((way * slope).sum(-1) / far).clamp(0, 1) * (
                (way @ up) / far * 4
            ).clamp(0, 1) * (1 - (far / (2 * reach)) ** 2).clamp(0, 1)
        total = (total * 0.25).clamp(0, 1)
        total[~known] = 0
        guesses.append(total)
    return torch.stack(guesses, -1)


def features(place, slope, axes, known, lens):
    """What the network reads at each point, in the order of the layers of velatura.glsl.in."""
    far = torch.log2((-place[..., 2:]).clamp(0.1, 500)) / 4 - 1
    height = (slope @ axes)[..., 1:2]
    near = close_by(place, slope, axes[:, 1], known, lens)
    seen = torch.cat([far.float(), slope.float(), height.float(), near], -1)
    seen[~known] = torch.tensor([1.25, 0, 0, 0, 1, 0, 0])
    return seen


def openness(place, slope, maps, frames, things=None, bias=0.10, push=0.06):
    """The open share of the sky at each place (N x 3), weighed as light falls on its slope, and
    whether the maps hold every side it needs. `things` are the maps of what stands on the land.
    bias and push in metres, against stains."""
    side = maps.shape[-1]
    place = place + slope * push
    light, total = torch.zeros(len(place)), torch.zeros(len(place))
    held = torch.ones(len(place), dtype=torch.bool)
    for index, (axis_x, axis_y, axis_z, origin, lens) in enumerate(frames):
        axes = torch.tensor([axis_x, axis_y, axis_z], dtype=torch.float64)
        weight = (slope @ axes[2]).clamp_min(0).float()  # the eye looks along -z
        lens = torch.tensor(lens, dtype=torch.float64).view(4, 4).T
        clip = (place - torch.tensor(origin, dtype=torch.float64)) @ axes.T @ lens[:3, :3].T
        clip = clip + lens[:3, 3]
        x, y = ((clip[:, axis] * 0.5 + 0.5) * side - 0.5 for axis in (0, 1))
        held &= ((x > 0) & (x < side - 2) & (y > 0) & (y < side - 2)) | (weight <= 0)
        x0, y0 = (value.floor().long().clamp(0, side - 2) for value in (x, y))
        part_x, part_y = (x - x0).float().clamp(0, 1), (y - y0).float().clamp(0, 1)
        nearest = torch.from_numpy(np.array(maps[index]))
        if things is not None:
            nearest = torch.maximum(nearest, torch.from_numpy(np.array(things[index])))
        limit = clip[:, 2] + bias * abs(lens[2, 2])  # depth is reversed: more is nearer the sky
        seen = 0
        for right in (0, 1):
            for down in (0, 1):
                share = (part_x if right else 1 - part_x) * (part_y if down else 1 - part_y)
                seen = seen + share * (nearest[y0 + down, x0 + right] <= limit).float()
        light += weight * seen
        total += weight
    return light / total.clamp_min(1e-3), held & (total > 0.5)
