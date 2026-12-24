"""Foot contacts and key poses."""
from __future__ import annotations

import numpy as np
from scipy import ndimage


def clean_runs(flag: np.ndarray, shortest: int = 3) -> np.ndarray:
    """Close one-frame holes, then drop runs shorter than `shortest`."""
    f = flag.copy()
    f[1:-1] |= flag[:-2] & flag[2:]
    lab, n = ndimage.label(f)
    for k in range(1, n + 1):
        if (lab == k).sum() < shortest:
            f[lab == k] = False
    return f


def contacts_from_pixels(feet: np.ndarray, seen: np.ndarray, ppm: float, fps: float) -> np.ndarray:
    """[T,2] bool from the picture, where it is most exact.

    feet: [T,2,2,2] pixels (left/right, heel/toe, x/y); seen: [T,2] the foot was visible enough.
    A foot is planted when its heel or toe is still and on the ground line.
    """
    t = len(feet)
    out = np.zeros((t, 2), bool)
    if t < 3:
        return out
    speed = np.linalg.norm(np.gradient(feet, axis=0), axis=3) * fps / ppm  # m/s
    lowest = feet[..., 1].max((1, 2))
    ground = np.percentile(lowest, 85)
    for k in range(2):
        planted = np.zeros(t, bool)
        for p in range(2):  # heel, then toe
            still = (speed[:, k, p] < 0.45) & (feet[:, k, p, 1] > ground - 0.12 * ppm)
            anchor = None
            for i in range(t):  # a creeping foot is not planted, however slowly it goes
                if not still[i]:
                    anchor = None
                elif anchor is None:
                    anchor = feet[i, k, p]
                elif np.linalg.norm(feet[i, k, p] - anchor) > 0.12 * ppm:
                    still[i], anchor = False, None
            planted |= still
        out[:, k] = clean_runs(planted & seen[:, k])
    return out


def _peaks(x: np.ndarray, gap: int, prominence: float):
    from scipy.signal import find_peaks

    return find_peaks(x, distance=gap, prominence=prominence)[0]


def key_poses(pos: np.ndarray, names: list[str], fps: float):
    """(frames, events): first and last, extremes of height and reach, and the still moments."""
    t = len(pos)
    index = {n: i for i, n in enumerate(names)}
    ends = [index[n] for n in ("LeftHand", "RightHand", "LeftFoot", "RightFoot", "LeftForeArm",
                               "RightForeArm", "LeftShin", "RightShin", "Head")]
    hips = pos[:, index["Hips"]]
    if t < 3:
        return np.arange(t), []
    gap = max(2, int(round(fps / 6)))
    rel = pos[:, ends] - hips[:, None]
    speed = np.linalg.norm(np.gradient(rel, axis=0), axis=2).mean(1) * fps
    speed += 0.3 * np.linalg.norm(np.gradient(hips, axis=0), axis=1) * fps
    speed = ndimage.gaussian_filter1d(speed, fps / 30)
    height = ndimage.gaussian_filter1d(hips[:, 1], fps / 30)
    reach = ndimage.gaussian_filter1d(np.linalg.norm(rel[:, :4], axis=2).sum(1), fps / 30)
    found = [(0, "start"), (t - 1, "end")]
    found += [(i, "apex") for i in _peaks(height, gap, 0.08)]
    found += [(i, "low") for i in _peaks(-height, gap, 0.08)]
    found += [(i, "reach") for i in _peaks(reach, gap, 0.2)]
    found += [(i, "still") for i in _peaks(-speed, gap, 0.15)]
    kept: list[tuple[int, str]] = []
    for i, kind in found:  # earlier entries win when two fall almost together
        if all(abs(i - j) >= gap for j, _ in kept):
            kept.append((int(i), kind))
    kept.sort()
    return np.array([i for i, _ in kept], int), [{"frame": i, "type": kind} for i, kind in kept]
