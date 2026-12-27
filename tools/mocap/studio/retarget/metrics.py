"""Measures of a retargeted take (the numbered rows of ../QUALITA.md that need no eyes)."""
from __future__ import annotations

import numpy as np
from scipy.spatial.transform import Rotation

from ..motion import CONTACTS, Motion
from .rig import Rig
from .solve import spans, unit


def measure(take: Motion, rig: Rig, src: Motion | None = None) -> dict:
    """Foot slide, ground penetration, largest joint turn and, with the capture, limb direction error."""
    R = Rotation.from_quat(take.rot.reshape(-1, 4)).as_matrix().reshape(take.frames, -1, 3, 3)
    slide, sink = 0.0, 0.0
    for i, side in enumerate("LR"):
        foot, toe = rig.roles[f"foot.{side}"], rig.roles.get(f"toe.{side}", -1)
        j = toe if toe >= 0 else foot
        for a, b in spans(take.contacts[:, i]):
            p = take.pos[a:b + 1, j][:, [0, 2]]
            if take.meta.get("root_path"):  # in place clips: give the ground path back
                p = p + np.array(take.meta["root_path"])[a:b + 1]
            slide = max(slide, float(np.linalg.norm(p - p[0], axis=1).max()))
        ankle = rig.rest_pos[foot]
        heel = np.array([0.0, -ankle[1], -0.05 * max(ankle[1] / 0.09, 0.3)])
        sink = max(sink, float(-(take.pos[:, foot, 1] + (R[:, foot] @ heel)[:, 1]).min()))
        if toe >= 0:
            ball = np.array([0.0, -rig.rest_pos[toe, 1], 0.0])
            sink = max(sink, float(-(take.pos[:, toe, 1] + (R[:, toe] @ ball)[:, 1]).min()))
    local = R.copy()
    for j, p in enumerate(rig.parents):
        if p >= 0:
            local[:, j] = R[:, p].transpose(0, 2, 1) @ R[:, j]
    turn, where = 0.0, ""
    if take.frames > 1:
        step = local[:-1].transpose(0, 1, 3, 2) @ local[1:]
        deg = np.degrees(np.arccos(np.clip((np.trace(step, axis1=-1, axis2=-2) - 1) / 2, -1, 1)))
        f, j = np.unravel_index(deg.argmax(), deg.shape)
        turn, where = float(deg[f, j]), f"{take.names[j]} f{f + 1}"
    out = {"foot_slide_cm": round(slide * 100, 2), "ground_penetration_cm": round(max(sink, 0) * 100, 2),
           "max_turn_deg": round(turn, 1), "max_turn_at": where}
    if src is not None and src.frames == take.frames:
        errors = {}
        for side, name in (("L", "Left"), ("R", "Right")):
            for role, child, a, b in (("upper_arm", "forearm", "Arm", "ForeArm"), ("forearm", "hand", "ForeArm", "Hand"),
                                      ("thigh", "shin", "Leg", "Shin"), ("shin", "foot", "Shin", "Foot")):
                mine = take.pos[:, rig.roles[f"{child}.{side}"]] - take.pos[:, rig.roles[f"{role}.{side}"]]
                theirs = src.pos[:, src.index(name + b)] - src.pos[:, src.index(name + a)]
                seen = src.conf[:, src.index(name + b)] > 0.5
                m, t = unit(mine[:, :2]), unit(theirs[:, :2])  # as seen from the camera
                err = np.degrees(np.arccos(np.clip((m * t).sum(1), -1, 1)))
                if seen.any():
                    errors[f"{role}.{side}"] = round(float(err[seen].mean()), 1)
        out["limb_error_deg"] = round(float(np.mean(list(errors.values()))), 1)
        out["limb_error_by_bone"] = errors
    out["contact_frames"] = {c: int(take.contacts[:, i].sum()) for i, c in enumerate(CONTACTS)}
    return out
