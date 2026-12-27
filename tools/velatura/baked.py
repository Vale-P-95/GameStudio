"""The light baked for a zone: how open the sky is at points one metre apart.

Four numbers each: the open share, and how it leans along x, y and z.
"""

import json
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F

ACROSS, HIGH = 81, 40
# How far from the surface the light is read (m), and how much sky a buried point still sees.
PUSH = 0.5
BURIED = 0.02


def bake(maps, frames, centre, lowest):
    """The points around `centre`, as a (1, 4, z, y, x) stack, and the first of them."""
    line = torch.arange(ACROSS, dtype=torch.float64) - ACROSS // 2
    corner = torch.tensor(
        [line[0] + centre[0].floor(), lowest, line[0] + centre[2].floor()], dtype=torch.float64
    )
    rows = [torch.arange(n, dtype=torch.float64) for n in (ACROSS, HIGH, ACROSS)]
    points = torch.stack(torch.meshgrid(*rows, indexing="ij"), -1).reshape(-1, 3) + corner
    side = maps.shape[-1]
    seen = torch.zeros(len(points), len(frames))
    for index, (axis_x, axis_y, axis_z, origin, lens) in enumerate(frames):
        axes = torch.tensor([axis_x, axis_y, axis_z], dtype=torch.float64)
        lens = torch.tensor(lens, dtype=torch.float64).view(4, 4).T
        clip = (points - torch.tensor(origin, dtype=torch.float64)) @ axes.T @ lens[:3, :3].T
        clip = clip + lens[:3, 3]
        x, y = (((clip[:, k] * 0.5 + 0.5) * side).long().clamp(0, side - 1) for k in (0, 1))
        nearest = torch.from_numpy(np.array(maps[index]))[y, x]
        seen[:, index] = (nearest <= clip[:, 2] + 0.1 * abs(lens[2, 2])).float()
    ways = torch.tensor([frame[2] for frame in frames], dtype=torch.float32)
    base = torch.cat([torch.ones(len(frames), 1), ways], 1)
    light = (seen @ torch.linalg.pinv(base).T).view(ACROSS, HIGH, ACROSS, 4)
    share = seen.mean(1).view(ACROSS, HIGH, ACROSS).permute(2, 1, 0)[None, None]
    return _unbury(light.permute(3, 2, 1, 0)[None], share), corner


def _unbury(light, share):
    """Buried points see nothing and would stain the walls: they take what their neighbours see."""
    good = (share > BURIED).float()
    around = torch.ones(1, 1, 3, 3, 3)
    count = F.conv3d(good, around, padding=1)
    mean = F.conv3d(light * good, around.repeat(4, 1, 1, 1, 1), padding=1, groups=4)
    return torch.where((good < 1) & (count > 0), mean / count.clamp_min(1), light)


def read(light, corner, place, slope):
    """The open share at each place for its slope. As `open_at` in velatura.glsl.in."""
    size = torch.tensor(light.shape[:1:-1], dtype=torch.float64)
    at = (place + slope * PUSH - corner) / (size - 1) * 2 - 1
    lean = F.grid_sample(
        light, at.float().view(1, 1, 1, -1, 3), align_corners=True, padding_mode="border"
    )[0, :, 0, 0].T
    # The middle of the sky that a slope faces, weighed as light falls: a fit, off by 0.02 at most.
    slope = slope.float()
    t = slope[:, 1].clamp_min(-0.6)
    side = ((-0.1142 * t + 0.3207) * t - 0.2795) * t + 0.6530
    high = (-0.0255 * t + 0.2369) * t + 0.4556
    leaning = (lean[:, 1] * slope[:, 0] + lean[:, 3] * slope[:, 2]) * side
    return (lean[:, 0] + leaning + lean[:, 2] * high).clamp(0, 1)


def save(light, corner, stem):
    """Writes `<stem>.baked` and its card as compare.gd reads them."""
    points = light[0].float().permute(1, 2, 3, 0).contiguous()
    points.numpy().astype("<f4").tofile(f"{stem}.baked")
    card = {"points": list(points.shape[2::-1]), "corner": [float(value) for value in corner]}
    Path(f"{stem}.baked.json").write_text(json.dumps(card))


def load(stem):
    card = json.loads(Path(f"{stem}.baked.json").read_text())
    x, y, z = card["points"]
    points = torch.from_numpy(np.fromfile(f"{stem}.baked", dtype="<f4").reshape(z, y, x, 4))
    corner = torch.tensor(card["corner"], dtype=torch.float64)
    return points.permute(3, 0, 1, 2)[None], corner
