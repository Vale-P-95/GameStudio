"""Intentional skids (braking, slides): feet that travel on the ground on purpose.

``meta["skids"] = [{"foot": "l", "frames": [first, last], "source": "declared" | "auto"}]``
(frames of the take, inclusive). Inside a skid the foot keeps its own horizontal path: it is
still held on the ground, but it is neither pinned by the cleanup nor judged as sliding.

The automatic detection is deliberately strict: a capture that under-reads the ground travel
drifts the feet the same way, so only a long, straight drift along a body that is braking counts.
Anything shorter or less clear has to be declared.
"""
from __future__ import annotations

import numpy as np
from scipy.ndimage import gaussian_filter1d

from . import feet, rig

FOOT_SPEED = 0.2  # m/s: under this the support is planted
ALIGN = 0.85  # cosine between the foot's and the body's direction
BODY_SPEED = 0.5  # m/s the body must have when the skid starts
BRAKING = 0.8  # body speed at the end, as a share of the speed at the start
MIN_STEPS = 6  # frame steps (0.2 s at 30 fps)
MIN_TRAVEL = 0.10  # m
STRAIGHTNESS = 0.9  # net displacement / path length


def parse(text):
    """"l:30:55,r:10:20" -> declared skid entries."""
    out = []
    for part in filter(None, (text or "").split(",")):
        foot, first, last = part.split(":")
        out.append({"foot": foot, "frames": [int(first), int(last)], "source": "declared"})
    return out


def mask(entries, frames):
    """[T,2] bool from skid entries; ValueError on an unknown foot or an empty span."""
    out = np.zeros((frames, 2), bool)
    for e in entries:
        side = str(e["foot"]).lower().removeprefix("foot_")
        first, last = (int(v) for v in e["frames"])
        if side not in rig.SIDES or not 0 <= first < last or first >= frames:
            raise ValueError(f"bad skid {e}: foot l/r and 0 <= first < last within {frames} frames")
        out[first:last + 1, rig.SIDES.index(side)] = True
    return out


def entries(flags, source):
    """[T,2] bool -> skid entries."""
    return [{"foot": s, "frames": [a, b], "source": source}
            for k, s in enumerate(rig.SIDES) for a, b in rig.spans(flags[:, k]) if b > a]


def planted_spans(a, b, skid):
    """The parts of a contact a..b that are planted: split at every step taken while skidding."""
    out, start = [], a
    for t in range(a + 1, b + 1):
        if skid[t] and skid[t - 1]:
            out.append((start, t - 1))
            start = t
    out.append((start, b))
    return [(x, y) for x, y in out if y > x]


def detect(soles_by_side, contacts, com, fps, belt=(0.0, 0.0)):
    """[T,2] bool: clear skids inside contacts (see the module text for the thresholds)."""
    T = len(com)
    out = np.zeros((T, 2), bool)
    if T < 2:
        return out
    body = gaussian_filter1d(np.gradient(com[:, [0, 2]], axis=0), 2.0, axis=0, mode="nearest") * fps - belt
    speed = np.linalg.norm(body, axis=1)
    for s, points in enumerate(soles_by_side):
        for a, b in rig.spans(contacts[:, s]):
            if b - a < MIN_STEPS:
                continue
            step = np.array([points[t, k, [0, 2]] - points[t - 1, k, [0, 2]] - np.asarray(belt) / fps
                             for t, k in feet.pivots(points, a, b)])
            fast = np.linalg.norm(step, axis=1) * fps
            cos = (step * body[a + 1:b + 1]).sum(1) / np.maximum(fast / fps * speed[a + 1:b + 1], 1e-9)
            for i, j in rig.spans((fast >= FOOT_SPEED) & (cos >= ALIGN)):
                first, last = a + i, a + j + 1
                net = np.linalg.norm(step[i:j + 1].sum(0))
                path = np.linalg.norm(step[i:j + 1], axis=1).sum()
                if (last - first >= MIN_STEPS and net >= MIN_TRAVEL and net >= STRAIGHTNESS * path
                        and speed[first] >= BODY_SPEED and speed[last] <= BRAKING * speed[first]):
                    out[first:last + 1, s] = True
    return out
