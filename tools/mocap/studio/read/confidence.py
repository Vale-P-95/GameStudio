"""How much of each landmark the camera really saw, and left/right swaps.

The model's own visibility is optimistic for the far limb, so a geometric test is added:
the body is a set of thick segments, and a landmark that falls behind one of them is hidden.
"""
from __future__ import annotations

import numpy as np

from . import observe as o

# (end a, end b, radius in metres, landmarks that belong to this part and cannot be hidden by it)
_ARM_L = (o.SH_L, o.EL_L, o.WR_L, o.PINKY_L, o.INDEX_L, o.THUMB_L)
_ARM_R = (o.SH_R, o.EL_R, o.WR_R, o.PINKY_R, o.INDEX_R, o.THUMB_R)
CAPSULES = (
    (o.SH_L, o.EL_L, 0.05, _ARM_L), (o.EL_L, o.WR_L, 0.04, _ARM_L[1:]),
    (o.SH_R, o.EL_R, 0.05, _ARM_R), (o.EL_R, o.WR_R, 0.04, _ARM_R[1:]),
    (o.HIP_L, o.KN_L, 0.075, (o.HIP_L, o.HIP_R, o.KN_L)),
    (o.KN_L, o.AN_L, 0.055, (o.KN_L, o.AN_L, o.HEEL_L, o.TOE_L)),
    (o.HIP_R, o.KN_R, 0.075, (o.HIP_L, o.HIP_R, o.KN_R)),
    (o.KN_R, o.AN_R, 0.055, (o.KN_R, o.AN_R, o.HEEL_R, o.TOE_R)),
)
TORSO_OWN = (o.SH_L, o.SH_R, o.HIP_L, o.HIP_R)
HIDDEN, OUTSIDE = 0.3, 0.1


def pixels_per_metre(obs: o.Observation) -> float:
    """Scale of the person in the picture (median over the clip)."""
    ratios = []
    for i in np.flatnonzero(obs.found):
        for a, b in ((o.SH_L, o.HIP_L), (o.SH_R, o.HIP_R), (o.HIP_L, o.KN_L), (o.HIP_R, o.KN_R)):
            metres = np.linalg.norm(obs.world[i, a, :2] - obs.world[i, b, :2])
            if metres > 0.15:
                ratios.append(np.linalg.norm(obs.px[i, a] - obs.px[i, b]) / metres)
    return float(np.median(ratios)) if ratios else 1.0


def _closest(p, a, b):
    ab = b - a
    s = float(np.clip((p - a) @ ab / (ab @ ab + 1e-9), 0, 1))
    return float(np.linalg.norm(p - a - s * ab)), s


def occluded(px: np.ndarray, world: np.ndarray, ppm: float) -> np.ndarray:
    """[33] bool for one picture: the landmark lies behind another body part."""
    out = np.zeros(33, bool)
    z = world[:, 2]  # larger = closer to the camera
    shoulders, hips = px[[o.SH_L, o.SH_R]].mean(0), px[[o.HIP_L, o.HIP_R]].mean(0)
    z_sh, z_hip = z[[o.SH_L, o.SH_R]].mean(), z[[o.HIP_L, o.HIP_R]].mean()
    for j in range(o.SH_L, 33):
        if j not in TORSO_OWN:
            away, s = _closest(px[j], shoulders, hips)
            if away < 0.11 * ppm and z_sh + s * (z_hip - z_sh) > z[j] + 0.09:
                out[j] = True
                continue
        for a, b, radius, own in CAPSULES:
            if j in own:
                continue
            away, s = _closest(px[j], px[a], px[b])
            if away < 0.9 * radius * ppm and z[a] + s * (z[b] - z[a]) > z[j] + 0.08:
                out[j] = True
                break
    return out


def landmark_confidence(obs: o.Observation) -> np.ndarray:
    """[T,33] 0..1: model visibility, lowered for hidden, out of picture and jumping points."""
    conf = np.clip(obs.vis.copy(), 0, 1)
    conf[~obs.found] = 0
    ppm = pixels_per_metre(obs)
    w, h = obs.size
    for i in np.flatnonzero(obs.found):
        conf[i] = np.where(occluded(obs.px[i], obs.world[i], ppm), np.minimum(conf[i], HIDDEN), conf[i])
        x, y = obs.px[i, :, 0], obs.px[i, :, 1]
        outside = (x < 1) | (y < 1) | (x > w - 2) | (y > h - 2)
        conf[i][outside] = np.minimum(conf[i][outside], OUTSIDE)
    if len(conf) > 2:  # a point that leaps away and comes straight back was guessed
        mid = obs.px[1:-1] - (obs.px[:-2] + obs.px[2:]) / 2
        leap = np.linalg.norm(mid, axis=2) > 0.2 * ppm
        conf[1:-1][leap] = np.minimum(conf[1:-1][leap], 0.4)
    return conf


def swap_sides(obs: o.Observation, i: int, group: list[int]) -> None:
    """Exchange left and right of a group of landmarks in row i; depth stays with the side."""
    other = o.MIRROR[group]
    for arr in (obs.px, obs.world[:, :, :2], obs.vis):
        arr[i, group] = arr[i, other]


def fix_swaps(obs: o.Observation) -> dict[str, list[int]]:
    """Undo frames where the model exchanged the two legs or arms. Returns the frames changed."""
    ppm = pixels_per_metre(obs)
    changed = {}
    for label, group, keys in (("legs", o.LEGS, [o.KN_L, o.KN_R, o.AN_L, o.AN_R]),
                               ("arms", o.ARMS, [o.EL_L, o.EL_R, o.WR_L, o.WR_R])):
        frames = []
        previous = velocity = None
        for i in np.flatnonzero(obs.found):
            now = obs.px[i, keys]
            if previous is not None:
                guess = previous + 0.7 * velocity
                keep = np.linalg.norm(now - guess, axis=1).sum()
                swap = np.linalg.norm(obs.px[i, o.MIRROR[keys]] - guess, axis=1).sum()
                if keep > 0.6 * ppm and swap < 0.45 * keep:
                    swap_sides(obs, i, group)
                    frames.append(int(i))
                    now = obs.px[i, keys]
                velocity = now - previous
            else:
                velocity = np.zeros_like(now)
            previous = now.copy()
        changed[label] = frames
    return changed
