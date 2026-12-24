"""Overlay sheet to check a read by eye: solid = seen, hollow magenta = flagged hidden."""
from __future__ import annotations

import os

import cv2
import numpy as np

from ..motion import Motion, check_target
from .build import frames_paths
from .camera import project, robust_fit

SHOW = [s + n for s in ("Left", "Right") for n in ("Arm", "ForeArm", "Hand", "Leg", "Shin", "Foot", "ToeBase")]


def sheet(take_path: str, out: str, count: int = 8, columns: int = 4) -> None:
    """Sampled frames: 2D points of the video (green right, red left) and the 3D take reprojected (white)."""
    take = Motion.load(take_path)
    folder, kp_path = frames_paths(take_path)
    with np.load(kp_path) as d:
        kp, vis = d["kp"], d["vis"]
    flat = None
    if not take.meta.get("keyposes_only"):
        flat = project(robust_fit(take.pos, kp, vis)[0], take.pos)
    cells = []
    for t in np.linspace(0, take.frames - 1, min(count, take.frames)).round().astype(int):
        image = cv2.imread(os.path.join(folder, f"f{t:05d}.jpg"))
        hidden = take.hidden()[t]
        if not vis[t].max():  # nobody in this picture: nothing to draw
            cv2.putText(image, "no person", (20, 60), 0, 1.2, (255, 0, 255), 2)
            cells.append(cv2.resize(image, (480, 480)))
            continue
        for j, name in enumerate(take.names):
            parent = take.parents[j]
            if parent < 0 or "Eye" in name or name == "Jaw" or "Hand" in name and not name.endswith("Hand"):
                continue
            colour = (0, 0, 255) if name.startswith("Left") else (0, 220, 0)
            a, b = kp[t, parent].astype(int), kp[t, j].astype(int)
            if flat is not None:
                cv2.line(image, tuple(flat[t, parent].astype(int)), tuple(flat[t, j].astype(int)), (255, 255, 255), 1)
            cv2.line(image, tuple(a), tuple(b), colour, 2)
        for name in SHOW:
            j = take.index(name)
            p = tuple(kp[t, j].astype(int))
            if hidden[j]:
                cv2.circle(image, p, 7, (255, 0, 255), 2)
            else:
                cv2.circle(image, p, 4, (0, 220, 255), -1)
        for j, name in enumerate(take.names):
            if "Hand" in name and not name.endswith("Hand") and vis[t, j] > 0.5:
                cv2.circle(image, tuple(kp[t, j].astype(int)), 1, (255, 200, 0), -1)
        lo, hi = kp[t].min(0), kp[t].max(0)
        half = max((hi - lo).max() * 0.62, 40)
        mid = (lo + hi) / 2
        move = np.float32([[240 / half, 0, 240 - mid[0] * 240 / half], [0, 240 / half, 240 - mid[1] * 240 / half]])
        cell = cv2.warpAffine(image, move, (480, 480), borderValue=(128, 128, 128))
        mark = "K" if t in take.keyposes else ""
        feet = "".join(c for c, on in zip("LR", take.contacts[t, :2]) if on)
        cv2.putText(cell, f"{t} {mark} {'contact ' + feet if feet else ''}", (6, 24), 0, 0.7, (0, 0, 0), 2)
        cells.append(cell)
    while len(cells) % columns:
        cells.append(np.zeros_like(cells[0]))
    check_target(out, take_path)
    cv2.imwrite(out, np.vstack([np.hstack(cells[i:i + columns]) for i in range(0, len(cells), columns)]))
