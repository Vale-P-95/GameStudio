"""Grips and contacts: keep hands where the game needs them for a range of frames.

A constraint file is {"constraints": [...]} and every entry has "frames": [first, last]
(inclusive), "hand": "hand_r" or "hand_l" and an optional "blend" (frames in and out, default 6).
Points are world metres in the output clip's space (Y up, character faces +Z).

  {"type": "grip", "point": [x,y,z]}                 palm held on a fixed point
  {"type": "grip", "bone": "DEF-hips", "offset": [..]}  palm held on a point carried by a bone
  {"type": "grip", "track": [[x,y,z], ...]}          one point per frame of the range
  {"type": "two_hands", "other": "hand_l", "distance": -0.4, "axis": [0,1,0]}
        "hand" leads (free, or gripped by another entry); "other" stays on the pole, `distance`
        metres from it along `axis`, a direction carried by the leading hand (given at rest;
        default: across its knuckles, little finger to index)
  {"type": "surface", "point": [..], "normal": [..], "pin": false}
        palm kept on the plane (it may slide along it; "pin" freezes it where it first touched)
"""
from __future__ import annotations

import json

import numpy as np

from .mathutil import slerp


def load(path: str) -> list[dict]:
    """Read a constraint file."""
    with open(path) as f:
        data = json.load(f)
    return data["constraints"] if isinstance(data, dict) else data


def palm_offset(rig, side: str) -> np.ndarray:
    """Centre of the palm from the wrist, at rest."""
    hand = rig.roles[f"hand.{side}"]
    knuckle = rig.roles.get(f"knuckle.{side}", -1)
    if knuckle >= 0:
        return (rig.rest_pos[knuckle] - rig.rest_pos[hand]) * 0.6
    fore = rig.roles[f"forearm.{side}"]
    return (rig.rest_pos[hand] - rig.rest_pos[fore]) * 0.2


def weights(frames: int, first: int, last: int, blend: int) -> np.ndarray:
    """1 inside the range, easing to 0 over `blend` frames on each side."""
    k = np.arange(frames)
    away = np.maximum(np.maximum(first - k, k - last), 0)
    x = np.clip(1 - away / (blend + 1), 0, 1)
    return x * x * (3 - 2 * x)


def apply(solver, pos: np.ndarray, hips: np.ndarray, items: list[dict], removed: np.ndarray):
    """Re-solve constrained arms. `removed` is the travel taken out by in_place, subtracted from points."""
    rig, T = solver.rig, solver.T
    held = {s: np.zeros(T, bool) for s in ("L", "R")}
    report = []
    order = sorted(items, key=lambda c: c["type"] == "two_hands")  # leaders first
    for item in order:
        kind = item["type"]
        first, last = item["frames"]
        first, last = max(0, int(first)), min(T - 1, int(last))
        if first > last:
            raise ValueError(f"{kind}: frames {item['frames']} outside the {T} frame clip")
        lead = item["hand"][-1].upper()
        side = item["other"][-1].upper() if kind == "two_hands" else lead
        upper, fore, hand = (rig.roles[f"{n}.{side}"] for n in ("upper_arm", "forearm", "hand"))
        off = palm_offset(rig, side)
        w = weights(T, first, last, int(item.get("blend", 6)))
        free = pos[:, hand] + solver.D[:, hand] @ off
        if kind == "grip":
            if "track" in item:
                track = np.asarray(item["track"], float)
                idx = np.clip(np.arange(T) - first, 0, len(track) - 1)
                target = track[idx] - removed
            elif "bone" in item:
                j = rig.index(item["bone"])
                target = pos[:, j] + solver.D[:, j] @ np.asarray(item.get("offset", [0, 0, 0]), float)
            else:
                target = np.asarray(item["point"], float) - removed
        elif kind == "two_hands":
            h = rig.roles[f"hand.{lead}"]
            index, pinky = rig.roles.get(f"index.{lead}", -1), rig.roles.get(f"pinky.{lead}", -1)
            if "axis" in item:
                axis = np.asarray(item["axis"], float)
            elif index >= 0 and pinky >= 0:
                axis = rig.rest_pos[index] - rig.rest_pos[pinky]
            else:
                axis = np.array([0.0, 0.0, 1.0])
            axis = axis / np.linalg.norm(axis)
            origin = pos[:, h] + solver.D[:, h] @ palm_offset(rig, lead)
            target = origin + solver.D[:, h] @ axis * float(item["distance"])
        elif kind == "surface":
            n = np.asarray(item["normal"], float)
            n = n / np.linalg.norm(n)
            point = np.asarray(item["point"], float) - removed
            target = free - n * np.sum((free - point) * n, -1, keepdims=True)
            if item.get("pin"):
                target = target[first] + removed[first] - removed
        else:
            raise ValueError(f"unknown constraint type {kind}")
        target = np.broadcast_to(target, (T, 3))

        a, b, *_ = solver.arms_rest[side]
        error = np.zeros(T)
        _, roll = solver.arm_data[side]
        chest = rig.spine[-1] if rig.spine else rig.roles["hips"]
        relaxed = np.array([0.6 if side == "L" else -0.6, -0.7, -0.45])  # elbow down, out and back
        previous = None
        for f in np.flatnonzero(w > 0):
            previous = roll[f] if previous is None else previous
            goal = target[f]
            shoulder = pos[f, upper]
            bend = solver.D[f, chest] @ relaxed
            free_D = solver.D[f, [upper, fore, hand]].copy()
            Dh = free_D[2]
            D3 = Dh
            for _ in range(20):  # the wrist limit depends on the forearm: settle both
                wrist = goal - D3 @ off
                to = wrist - shoulder
                u = to / max(np.linalg.norm(to), 1e-9)
                dist = np.clip(np.linalg.norm(to), abs(a - b) + 1e-4, (a + b) * 0.9995)
                p = bend - u * (bend @ u)
                p = p / max(np.linalg.norm(p), 1e-9)
                ca = np.clip((a * a + dist * dist - b * b) / (2 * a * dist), -1, 1)
                mid = shoulder + u * a * ca + p * a * np.sqrt(1 - ca * ca)
                D1, D2, new, angle = solver.pose_arm(side, f, mid - shoulder, shoulder + u * dist - mid,
                                                     -p, Dh, previous)
                D3 = slerp(D3, new, 0.6)  # damped, or the wrist limit can oscillate
            previous = angle
            D3 = new
            mid = shoulder + D1 @ solver.offset[fore]
            error[f] = np.linalg.norm(mid + D2 @ solver.offset[hand] + D3 @ off - goal)
            for j, start, end in zip((upper, fore, hand), free_D, (D1, D2, D3)):
                solver.D[f, j] = slerp(start, end, w[f])  # in and out of the grip in rotation space
            if w[f] < 1:  # halfway between two elbow planes: make it a hinge again
                D1, D2, D3 = solver.D[f, [upper, fore, hand]]
                *again, previous = solver.pose_arm(side, f, D1 @ solver.offset[fore], D2 @ solver.offset[hand],
                                                   D1 @ np.array([0.0, 0.0, 1.0]), D3, previous)
                solver.D[f, [upper, fore, hand]] = again
        pos = solver.fk(hips)
        held[side][first:last + 1] = True
        worst = float(error[first:last + 1].max() * 100)
        report.append({"type": kind, "hand": f"hand_{side.lower()}", "frames": [first, last],
                       "palm_error_cm_max": round(worst, 2), "ok": worst <= 2.0})
    return {"held": held, "report": report}, pos
