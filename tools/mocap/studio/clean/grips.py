"""Grips (meta["grips"]): read where each palm has to be, and put it back there after cleanup.

The retargeter writes ``meta["grips"] = {side: [T][x,y,z] | null}`` (targets) and
``meta["grip_report"] = [{type, hand, frames, palm_error_cm_max, ok}]``: only the frames of the
report are held (the other points are just where the palm was). A take with no report holds every
stated point. Older takes carry the report itself in ``meta["grips"]``, with no targets: there the
target is where the palm of the take *given to the cleanup* is, expressed against whatever it is
steady on (world, other hand, chest or pelvis). The cleanup writes ``meta["grip_targets"]``.

The palm is the midpoint of the hand and palm joints, as the gate measures it.
"""
from __future__ import annotations

import numpy as np
from scipy.ndimage import binary_dilation

from . import feet, rig

STEADY = 0.01  # m: a palm that stays within this of one spot of an anchor is gripping that spot
RAMP = 5  # frames to ease in and out of a grip


def palm(pos, roles, side):
    """[T,3] palm centre of one side."""
    hand = roles[f"{side}_hand"]
    return (pos[:, hand] + pos[:, roles.ids.get(f"{side}_palm", hand)]) / 2


def reports(take):
    """The retargeter's report entries, or []."""
    g = take.meta.get("grip_report") or take.meta.get("grips")
    return g if isinstance(g, list) else []


def held_frames(take, side):
    """[T] bool: the frames the report says this hand holds, or None when it says nothing."""
    mine = [g for g in reports(take) if str(g["hand"])[-1].lower() == side]
    if not mine:
        return None
    out = np.zeros(take.frames, bool)
    for g in mine:
        out[max(0, int(g["frames"][0])):int(g["frames"][1]) + 1] = True
    return out


def targets(take, roles):
    """{side: [T,3] with NaN where not held} stated by the take, or None when it states none."""
    stated = take.meta.get("grip_targets") or take.meta.get("grips")
    if not isinstance(stated, dict):
        return None
    out = {}
    for side, points in stated.items():
        side = side[-1].lower()
        if f"{side}_hand" not in roles or len(points) != take.frames:
            raise ValueError(f"grip '{side}' does not match the take")
        out[side] = np.array([[np.nan] * 3 if p is None else p for p in points], float)
        held = held_frames(take, side)
        if held is not None:
            out[side][~held] = np.nan
    return out or None


def capture(take, roles):
    """What to re-satisfy later: [{side, held [T], anchor joint or None, local [T,3]}]."""
    T = take.frames
    found = []
    stated = targets(take, roles)
    if stated is not None:
        for side, points in stated.items():
            found.append({"side": side, "held": np.isfinite(points).all(1), "anchor": None,
                          "local": np.nan_to_num(points)})
        return found
    D = rig.matrices(take.rot)
    for entry in reports(take):
        side = str(entry["hand"])[-1].lower()
        if f"{side}_hand" not in roles:
            raise ValueError(f"grip on {entry['hand']}: no hand joint")
        first, last = max(0, int(entry["frames"][0])), min(T - 1, int(entry["frames"][1]))
        held = np.zeros(T, bool)
        held[first:last + 1] = True
        point = palm(take.pos, roles, side)
        anchor, local = None, point.copy()  # a moving target: the world path as given
        other = "r" if side == "l" else "l"
        world_spread = np.linalg.norm(point[held] - point[held].mean(0), axis=1).max()
        if world_spread > STEADY:
            best = STEADY
            for name in (f"{other}_hand", "chest", "pelvis"):
                if name not in roles:
                    continue
                j = roles[name]
                rel = np.einsum("tba,tb->ta", D[:, j], point - take.pos[:, j])
                spread = np.linalg.norm(rel[held] - rel[held].mean(0), axis=1).max()
                if spread <= best:
                    best, anchor, local = spread, j, rel
        found.append({"side": side, "held": held, "anchor": anchor, "local": local})
    return found


def retime(found, index):
    """Sample captured grips at source frames ``index`` (ints for tiling, floats for a time warp)."""
    index = np.asarray(index, float)
    frames = np.arange(len(found[0]["held"])) if found else None
    near = np.round(index).astype(int)
    return [dict(g, held=g["held"][near],
                 local=np.stack([np.interp(index, frames, g["local"][:, a]) for a in range(3)], 1))
            for g in found]


def _fade(fix, held):
    """Keep the correction on held frames and ease it to zero over RAMP frames around them."""
    frames = np.arange(len(held))
    known = np.flatnonzero(held)
    gap = np.abs(frames[:, None] - known[None]).min(1)
    fade = np.clip(1 - gap / (RAMP + 1), 0, 1)
    fade = fade * fade * (3 - 2 * fade)
    between = np.stack([np.interp(frames, known, fix[known, a]) for a in range(3)], 1)
    return np.where(held[:, None], fix, between * fade[:, None])


def _goal(g, D, pos):
    if g["anchor"] is None:
        return g["local"]
    return pos[:, g["anchor"]] + np.einsum("tab,tb->ta", D[:, g["anchor"]], g["local"])


def solve(parents, Q, off, roles, found):
    """Two-bone IK of the arms until every held palm is on its target. Returns (Q, targets).

    The hand keeps its world orientation; an arm is never pulled past its own length.
    """
    hands = {roles[f"{s}_hand"] for s in rig.SIDES if f"{s}_hand" in roles}
    out = {}
    for side in sorted({g["side"] for g in found}, key=lambda s: any(
            g["side"] == s and g["anchor"] in hands for g in found)):  # leading hands first
        mine = [g for g in found if g["side"] == side]
        D, pos = rig.fk(parents, Q, off)
        target = np.full((len(Q), 3), np.nan)
        for g in mine:
            target[g["held"]] = _goal(g, D, pos)[g["held"]]
        held = np.isfinite(target).all(1)
        if not held.any():
            continue
        out[side] = target
        upper, fore, hand = (roles[f"{side}_{r}"] for r in ("upper_arm", "forearm", "hand"))
        rest_axis = np.array([0.0, 0.0, 1.0])  # elbows close towards the front
        sign = 1.0 if side == "l" else -1.0
        for _ in range(3):  # the palm joint rides the hand: converges at once, repeated for safety
            D, pos = rig.fk(parents, Q, off)
            fix = np.nan_to_num(target - palm(pos, roles, side))
            fix = _fade(fix, held)
            todo = np.flatnonzero(np.linalg.norm(fix, axis=1) > 2e-4)
            if not len(todo):
                break
            axis = np.cross([sign, 0.0, 0.0], rest_axis)
            new = {upper: D[:, upper].copy(), fore: D[:, fore].copy(), hand: D[:, hand]}
            for t in todo:
                a, b = feet.two_bone(pos[t, upper], pos[t, fore], pos[t, hand], pos[t, hand] + fix[t],
                                     D[t, upper] @ axis, straight=0.999)
                new[upper][t] = a @ D[t, upper]
                new[fore][t] = b @ D[t, fore]
            Q = _write(parents, Q, D, new, todo)
    return Q, out


def _write(parents, Q, D, new, frames):
    """Local quaternions of the edited chain from its new world matrices."""
    L = rig.matrices(Q)
    for j in new:
        p = parents[j]
        parent_world = new[p] if p in new else D[:, p]
        L[frames, j] = (parent_world.transpose(0, 2, 1) @ new[j])[frames]
    out = Q.copy()
    out[frames] = rig.quats(L[frames])
    return rig.continuous(out)


def errors(pos, roles, wanted):
    """{side: worst palm distance in cm over the held frames}."""
    out = {}
    for side, points in wanted.items():
        d = np.linalg.norm(palm(pos, roles, side) - points, axis=1)
        if np.isfinite(d).any():
            out[side] = round(float(np.nanmax(d)) * 100, 2)
    return out


def as_json(wanted):
    """Targets as plain lists, null where not held."""
    return {s: [None if not np.isfinite(p).all() else [round(float(v), 5) for v in p] for p in points]
            for s, points in wanted.items()}
