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
  {"type": "grip", "weapon": "punt_pole", "point": [..], "axis": [0,1,0]}
        "weapon" puts the rig's weapon socket (where the game hangs the model) on the point, not
        the palm centre; "axis" turns the hand so the haft points that way (with "bone" it is
        carried by that bone)
  {"type": "two_hands", "weapon": "punt_pole", "other": "hand_l"}
        second hand on the haft of the leader's weapon, 0.5 m up the haft unless "distance" says
  {"type": "surface", "point": [..], "normal": [..], "pin": false}
        palm kept on the plane (it may slide along it; "pin" freezes it where it first touched)
"""
from __future__ import annotations

import json

import numpy as np
from scipy.spatial.transform import Rotation

from .mathutil import rate_limit, slerp, unwrapped

# most a constraint may turn one arm joint, on top of the take, from one frame to the next
STEP_DEG = 15.0

# The weapons Wren carries (src/resources/weapons/*.tres): family and metres between the two
# hands on the haft (HaftCarry.SPREAD for poles; None = one hand).
WEAPONS = {
    "punt_pole": ("pole", 0.5), "pole_billhook": ("pole", 0.5), "marsh_fork": ("pole", 0.5),
    "serpent_blade": ("blade", None), "reed_sickle": ("blade", None), "hunting_bow": ("bow", None),
}


def socket(rig, side: str):
    """(grip point from the wrist, haft direction) of the weapon socket, rest world space."""
    if side not in rig.sockets:
        raise ValueError(f"profile {rig.profile} has no weapon socket for hand_{side.lower()}")
    R = rig.rest_rot[rig.roles[f"hand.{side}"]]
    at = R @ np.asarray(rig.sockets[side]["at"], float)
    axis = R @ np.asarray(rig.sockets[side]["axis"], float)
    return at, axis / np.linalg.norm(axis)


def aim_haft(rest_axis, rest_bone, axis, forearm):
    """Hand rotation that lays the haft along `axis`, rolled so the hand follows `forearm`."""
    base = shortest(rest_axis, axis)
    y = base @ rest_bone
    y = y - axis * (y @ axis)
    f = forearm - axis * (forearm @ axis)
    if np.linalg.norm(y) < 1e-6 or np.linalg.norm(f) < 1e-6:
        return base
    angle = np.arctan2(np.cross(y, f) @ axis, y @ f)
    return Rotation.from_rotvec(axis * angle).as_matrix() @ base


def shortest(a, b):
    """Smallest rotation taking unit vector a onto b."""
    v = np.cross(a, b)
    s, c = np.linalg.norm(v), float(a @ b)
    if s < 1e-8:
        side = np.cross(a, [1.0, 0, 0] if abs(a[0]) < 0.9 else [0, 1.0, 0])
        return np.eye(3) if c > 0 else Rotation.from_rotvec(np.pi * side / np.linalg.norm(side)).as_matrix()
    return Rotation.from_rotvec(v / s * np.arctan2(s, c)).as_matrix()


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
        return (rig.rest_pos[knuckle] - rig.rest_pos[hand]) * 0.5  # as the gate measures it
    fore = rig.roles[f"forearm.{side}"]
    return (rig.rest_pos[hand] - rig.rest_pos[fore]) * 0.15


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
    fist = {}  # side -> [T] how closed the fingers are
    goals = {s: np.full((T, 3), np.nan) for s in ("L", "R")}  # where the gripping point must be
    offsets = {s: np.zeros(3) for s in ("L", "R")}
    haft = {s: np.zeros((T, 3)) for s in ("L", "R")}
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
        weapon = item.get("weapon")
        if weapon is not None and (weapon not in WEAPONS or kind == "surface"):
            raise ValueError(f"unknown weapon {weapon!r}; known: {', '.join(WEAPONS)}")
        off, rest_axis = socket(rig, side) if weapon else (palm_offset(rig, side), None)
        aim = None  # [T,3] haft direction wanted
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
            if weapon and "axis" in item:
                axis = np.asarray(item["axis"], float)
                axis = axis / np.linalg.norm(axis)
                aim = solver.D[:, rig.index(item["bone"])] @ axis if "bone" in item else np.tile(axis, (T, 1))
        elif kind == "two_hands" and weapon:
            h = rig.roles[f"hand.{lead}"]
            lead_at, lead_axis = socket(rig, lead)
            aim = solver.D[:, h] @ lead_axis
            spread = WEAPONS[weapon][1]
            if spread is None:
                raise ValueError(f"{weapon} is held in one hand")
            target = pos[:, h] + solver.D[:, h] @ lead_at + aim * float(item.get("distance", spread))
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
        _, roll = solver.arm_data[side]
        chest = rig.spine[-1] if rig.spine else rig.roles["hips"]
        sign = 1.0 if side == "L" else -1.0
        relaxed = np.array([0.6 * sign, -0.7, -0.45])  # elbow down, out and back
        limits = dict(rig.limits)
        if weapon:  # a fist round a haft bends further than a free hand (wren_motion_check: 65)
            rig.limits["wrist_swing"] = max(limits["wrist_swing"], limits["grip_wrist_swing"])
        chain = (upper, fore, hand)
        above = (int(rig.parents[upper]), upper, fore)
        free_D = solver.D[:, list(chain)].copy()
        parent_D = solver.D[:, above[0]] if above[0] >= 0 else np.tile(np.eye(3), (T, 1, 1))
        base = [parent_D, free_D[:, 0], free_D[:, 1]]
        free_local = [p.transpose(0, 2, 1) @ free_D[:, k] for k, p in enumerate(base)]
        # 1. the arm that fully obeys, on every frame the constraint touches, warm started
        active = np.flatnonzero(w > 0)
        full = free_D.copy()
        previous, D3 = None, None
        for f in active:
            previous = roll[f] if previous is None else previous
            goal = target[f]
            shoulder = pos[f, upper]
            bend = solver.D[f, chest] @ relaxed
            spare = solver.D[f, chest] @ np.array([sign, 0.0, 0.0])
            Dh = free_D[f, 2]
            D3 = Dh if D3 is None else D3
            forearm = pos[f, hand] - pos[f, fore]
            for _ in range(20):  # the wrist limit depends on the forearm: settle both
                if aim is not None:
                    R = rig.rest_rot[hand]
                    Dh = aim_haft(rest_axis, R[:, 1], aim[f], forearm / np.linalg.norm(forearm))
                wrist = goal - D3 @ off
                to = wrist - shoulder
                u = to / max(np.linalg.norm(to), 1e-9)
                dist = np.clip(np.linalg.norm(to), abs(a - b) + 1e-4, (a + b) * 0.9995)
                p = bend - u * (bend @ u)
                q = spare - u * (spare @ u)  # takes over where the elbow hint runs along the arm
                p = p + q * max(0.0, 0.5 - np.linalg.norm(p))
                p = p / max(np.linalg.norm(p), 1e-9)
                ca = np.clip((a * a + dist * dist - b * b) / (2 * a * dist), -1, 1)
                mid = shoulder + u * a * ca + p * a * np.sqrt(1 - ca * ca)
                D1, D2, new, angle = solver.pose_arm(side, f, mid - shoulder, shoulder + u * dist - mid,
                                                     -p, Dh, previous)
                D3 = slerp(D3, new, 0.6)  # damped, or the wrist limit can oscillate
                forearm = D2 @ solver.offset[hand]
            previous, D3 = angle, new
            full[f] = D1, D2, new
        # 2. in and out of it as a share of each joint's turn (the elbow stays a hinge), never
        #    faster than STEP_DEG a frame: a longer way in takes more frames, outside the range
        full_local = [p.transpose(0, 2, 1) @ full[:, k]
                      for k, p in enumerate([parent_D, full[:, 0], full[:, 1]])]
        out_D = parent_D
        for k, j in enumerate(chain):
            turn = np.zeros((T, 3))
            if len(active):
                lo, hi = active[0], active[-1] + 1
                turn[lo:hi] = unwrapped(full_local[k][lo:hi] @ free_local[k][lo:hi].transpose(0, 2, 1))
            delta = Rotation.from_rotvec(turn * w[:, None]).as_matrix()
            step = np.radians(STEP_DEG)
            rate_limit(delta, step, range(first, last + 1))
            rate_limit(delta, step, range(last, first - 1, -1))
            rate_limit(delta, step, range(last, T))
            rate_limit(delta, step, range(first, -1, -1))
            out_D = out_D @ delta @ free_local[k]
            solver.D[:, j] = out_D
        rig.limits = limits
        if kind != "surface":  # a palm laid on a surface stays open
            fist[side] = np.maximum(fist.get(side, 0.0), w)
        error, short = np.zeros(T), np.zeros(T)
        for f in range(first, last + 1):
            D1, D2, new = solver.D[f, list(chain)]
            mid = pos[f, upper] + D1 @ solver.offset[fore]
            error[f] = np.linalg.norm(mid + D2 @ solver.offset[hand] + new @ off - target[f])
            short[f] = max(np.linalg.norm(target[f] - new @ off - pos[f, upper]) - (a + b), 0.0)
        pos = solver.fk(hips)
        held[side][first:last + 1] = True
        worst = float(error[first:last + 1].max() * 100)
        entry = {"type": kind, "hand": f"hand_{side.lower()}", "frames": [first, last],
                 "palm_error_cm_max": round(worst, 2), "ok": worst <= 2.0,
                 "reachable": bool(short.max() <= 0.01),
                 "unreachable_frames": [int(k) for k in np.flatnonzero(short > 0.01)],
                 "reach_short_cm_max": round(float(short.max()) * 100, 1)}
        if weapon:
            entry["weapon"] = weapon
        if aim is not None:
            got = solver.D[first:last + 1, hand] @ rest_axis
            cos = np.clip((got * aim[first:last + 1]).sum(1), -1, 1)
            entry["haft_error_deg_max"] = round(float(np.degrees(np.arccos(cos)).max()), 1)
        report.append(entry)
        if kind != "surface":
            goals[side][first:last + 1] = target[first:last + 1]
            offsets[side] = off
    return {"held": held, "report": report, "goals": goals, "offsets": offsets, "fist": fist}, pos


def grip_points(solver, pos: np.ndarray, grips: dict) -> dict:
    """meta["grips"] as ../clean/grips.py reads it: per gripping side, [T] of [x,y,z] | None, where
    the palm centre (the gate's: halfway wrist to knuckle) must be for the gripping point (weapon
    socket or palm) to sit on its target. None on frames without a grip."""
    rig, out = solver.rig, {}
    for side, goal in grips["goals"].items():
        held = np.isfinite(goal[:, 0])
        if not held.any():
            continue
        hand = rig.roles[f"hand.{side}"]
        palm = pos[:, hand] + solver.D[:, hand] @ palm_offset(rig, side)
        contact = pos[:, hand] + solver.D[:, hand] @ grips["offsets"][side]
        out[side.lower()] = points_json(palm + goal - contact)
    return out


def points_array(points: list) -> np.ndarray:
    """[T,3] with NaN where nothing is held."""
    return np.array([[np.nan] * 3 if p is None else p for p in points], float)


def points_json(points: np.ndarray) -> list:
    """Back to lists, None where not held."""
    return [None if not np.isfinite(p).all() else [round(float(v), 4) for v in p] for p in points]
