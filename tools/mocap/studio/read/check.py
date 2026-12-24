"""Numbers on a take, after QUALITA.md (observations, not a verdict)."""
from __future__ import annotations

import numpy as np

from ..motion import Motion
from .build import frames_paths
from .camera import project, robust_fit
from .merge import ANCHORS
from .skeleton import matrices

LIMBS = [(s + a, s + b) for s in ("Left", "Right")
         for a, b in (("Arm", "ForeArm"), ("ForeArm", "Hand"), ("Leg", "Shin"), ("Shin", "Foot"))]
FEET = [s + p for s in ("Left", "Right") for p in ("ToeBase", "ToeEnd", "Foot")]


def measure(take: Motion, kp: np.ndarray | None = None, vis: np.ndarray | None = None) -> dict:
    """Contact slide and floor (cm), largest joint turn per 1/30 s (deg), limb match to 2D (deg)."""
    out = {"frames": take.frames, "fps": take.fps, "keyposes": len(take.keyposes)}
    body = [i for i, n in enumerate(take.names) if "Hand" not in n or n.endswith("Hand")]
    limbs = [take.index(n) for n in ANCHORS]
    out["hidden_limb_share"] = round(float(take.hidden()[:, limbs].mean()), 3)
    if take.meta.get("keyposes_only"):
        return out
    rot = matrices(take.rot[:, body])
    cos = (np.trace(rot[1:] @ rot[:-1].transpose(0, 1, 3, 2), axis1=2, axis2=3) - 1) / 2
    step = np.degrees(np.arccos(np.clip(cos, -1, 1))) * take.fps / 30
    if len(step):
        out["max_turn_deg"] = round(float(step.max()), 1)
        out["turns_over_45deg"] = int((step > 45).sum())
    slides = []
    for k, side in enumerate(("Left", "Right")):
        toe = take.pos[:, take.index(side + "ToeBase")]
        flag = take.contacts[:, k]
        edges = np.flatnonzero(np.diff(np.r_[0, flag.astype(int), 0]))
        for a, b in zip(edges[::2], edges[1::2]):
            slides.append(float(np.linalg.norm(toe[a:b, [0, 2]] - toe[a:b, [0, 2]].mean(0), axis=1).max()) * 100)
    out["contact_runs"] = len(slides)
    out["contact_slide_cm"] = round(float(np.median(slides)), 1) if slides else None
    out["contact_slide_max_cm"] = round(max(slides), 1) if slides else None
    lowest = take.pos[:, [take.index(n) for n in FEET], 1].min(1)
    out["under_floor_cm"] = round(float(max(0.0, -lowest.min()) * 100), 1)
    if kp is not None:
        matrix, err = robust_fit(take.pos, kp, vis)
        flat = project(matrix, take.pos)
        angles = []
        for a, b in LIMBS:
            i, j = take.index(a), take.index(b)
            seen = (vis[:, i] > 0.5) & (vis[:, j] > 0.5)
            u, v = flat[:, j] - flat[:, i], kp[:, j] - kp[:, i]
            cos = (u * v).sum(1) / (np.linalg.norm(u, axis=1) * np.linalg.norm(v, axis=1) + 1e-9)
            angles.extend(np.degrees(np.arccos(np.clip(cos[seen], -1, 1))))
        if angles:
            out["limb_error_deg_mean"] = round(float(np.mean(angles)), 1)
            out["limb_error_deg_p90"] = round(float(np.percentile(angles, 90)), 1)
        out["reprojection_px_median"] = round(float(np.median(err[vis.reshape(-1) > 0.5])), 1)
    return out


def measure_file(path: str) -> dict:
    """measure() of a take on disk, with its 2D file when there is one."""
    take = Motion.load(path)
    try:
        with np.load(frames_paths(path)[1]) as d:
            return measure(take, d["kp"], d["vis"])
    except FileNotFoundError:
        return measure(take)
