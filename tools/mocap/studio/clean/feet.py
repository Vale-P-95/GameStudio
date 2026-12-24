"""Contacts, ground level, foot locking with two-bone IK and balance of still poses."""
from __future__ import annotations

import numpy as np
from scipy.ndimage import gaussian_filter1d, maximum_filter1d
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation

from . import rig

ON_SPEED, OFF_SPEED = 0.6, 0.9  # m/s: a sole point slower than this starts / keeps a contact
ON_HEIGHT, OFF_HEIGHT = 0.07, 0.11  # m above the local floor
MAX_LIFT = 0.15  # m above the local floor: a given contact this high is a reading error
FLAT = 0.012  # m: sole points within this of the lowest one carry weight together
STRAIGHT = 0.985  # longest leg, as a share of thigh + shin, that a correction may ask for


def belt_velocity(soles_by_side, fps):
    """Ground velocity (xz, m/s) of an in-place clip: the median speed of the lowest sole point."""
    pts = np.concatenate(soles_by_side, axis=1)
    low = pts[..., 1].argmin(1)
    step = np.diff(pts, axis=0) * fps
    v = step[np.arange(len(step)), low[:-1]][:, [0, 2]]
    near = pts[:-1, :, 1].min(1) < np.percentile(pts[:, :, 1].min(1), 50) + 0.01
    return np.median(v[near], axis=0) if near.any() else np.zeros(2)


def _without_belt(points, fps, belt):
    out = points.copy()
    t = np.arange(len(points))[:, None] / fps
    out[..., 0] -= belt[0] * t
    out[..., 2] -= belt[1] * t
    return out


def heights(soles_by_side, fps):
    """[T,2] height of each foot above the local floor (lowest sole within +-0.7 s)."""
    lows = np.stack([p[..., 1].min(1) for p in soles_by_side], axis=1)
    half = max(1, int(0.7 * fps))
    floor = np.array([lows[max(0, t - half):t + half + 1].min() for t in range(len(lows))])
    return lows - floor[:, None]


def detect(soles_by_side, fps, belt=(0.0, 0.0), on_speed=ON_SPEED, off_speed=OFF_SPEED, min_len=2):
    """[T,2] bool foot contacts from speed and height of the slowest sole point, with hysteresis.

    The floor is local (lowest sole within +-0.7 s), so a capture whose height drifts still works.
    """
    T = len(soles_by_side[0])
    out = np.zeros((T, 2), bool)
    above = heights(soles_by_side, fps)
    for s, points in enumerate(soles_by_side):
        p = _without_belt(points, fps, belt)
        v = np.gradient(p, axis=0) * fps if T > 1 else np.zeros_like(p)
        speed = np.linalg.norm(v, axis=2)
        near = p[..., 1] < p[..., 1].min(1, keepdims=True) + 0.04
        speed = np.where(near, speed, np.inf).min(1)
        height = above[:, s]
        strong = (speed < on_speed) & (height < ON_HEIGHT)
        weak = (speed < off_speed) & (height < OFF_HEIGHT)
        for a, b in rig.spans(weak):  # holes of one or two frames are flicker, not steps
            if a > 0 and out[max(a - 3, 0):a, s].any():
                a = max(t for t in range(max(a - 3, 0), a) if out[t, s]) + 1
                weak[a:b + 1] = True
        for a, b in rig.spans(weak):
            if strong[a:b + 1].any() and b - a + 1 >= min_len:
                out[a:b + 1, s] = True
    return out


def pivots(points, a, b):
    """Weight-bearing sole point between each pair of frames of a span: [(t, index)] for t-1 -> t."""
    out = []
    for t in range(a + 1, b + 1):
        h = np.maximum(points[t - 1, :, 1], points[t, :, 1])
        low = np.flatnonzero(h <= h.min() + FLAT)
        # among the points on the ground, the one that moves least is the pivot
        move = np.linalg.norm(points[t, low][:, [0, 2]] - points[t - 1, low][:, [0, 2]], axis=1)
        out.append((t, int(low[move.argmin()])))
    return out


def slide(points, a, b, fps, belt=(0.0, 0.0)):
    """Largest horizontal drift (m) of the supporting point over a contact span (roll is not slide)."""
    p = _without_belt(points, fps, belt)
    path = [np.zeros(2)]
    for t, k in pivots(p, a, b):
        path.append(path[-1] + p[t, k, [0, 2]] - p[t - 1, k, [0, 2]])
    path = np.array(path)
    return float(np.linalg.norm(path[:, None] - path[None], axis=2).max())


def level(soles_by_side, contacts, sigma=3.0):
    """[T] vertical offset that puts the supporting soles on y = 0 (flat ground assumed).

    The offset is smoothed only inside each stretch of support, never across a take-off or a
    touchdown (that would leave a landing hovering). In between (swing, flight) it is
    interpolated, so jump arcs keep their shape.
    """
    T = len(contacts)
    lows = np.stack([p[..., 1].min(1) for p in soles_by_side], axis=1)
    support = np.where(contacts, lows, np.inf).min(1)
    seen = np.isfinite(support)
    if not seen.any():
        return np.zeros(T)
    raw = -np.interp(np.arange(T), np.flatnonzero(seen), support[seen])
    joined = seen.copy()  # holes of up to three frames are flicker, not flight
    for a, b in rig.spans(~seen):
        if a > 0 and b < T - 1 and b - a < 3:
            joined[a:b + 1] = True
    smooth = raw.copy()
    for a, b in rig.spans(joined):
        smooth[a:b + 1] = gaussian_filter1d(raw[a:b + 1], sigma, mode="nearest")
    return np.interp(np.arange(T), np.flatnonzero(joined), smooth[joined])


def lock_targets(points, contact, fps, belt=(0.0, 0.0), ramp=5, skid=None):
    """[T,3] correction of one foot: supporting point pinned during contacts, soles on the ground.

    The pinned position is chosen as the mean of the source one, so the foot moves as little
    as possible; the correction fades in and out over ``ramp`` frames. Steps marked in ``skid``
    [T] are on purpose: the foot stays on the ground and keeps its own horizontal travel.
    """
    T = len(points)
    p = _without_belt(points, fps, belt)
    fix = np.zeros((T, 3))
    inside = np.zeros(T, bool)
    grounded = p.copy()  # the pivot is chosen as it will be once the foot is set on the ground
    grounded[..., 1] -= p[..., 1].min(1, keepdims=True)
    for a, b in rig.spans(contact):
        shift = np.zeros((b - a + 1, 2))
        for t, k in pivots(grounded, a, b):
            free = skid is not None and skid[t] and skid[t - 1]
            shift[t - a] = shift[t - a - 1] - (0 if free else p[t, k, [0, 2]] - p[t - 1, k, [0, 2]])
        shift -= shift.mean(0)
        fix[a:b + 1, 0], fix[a:b + 1, 2] = shift[:, 0], shift[:, 1]
        fix[a:b + 1, 1] = -points[a:b + 1, :, 1].min(1)
        inside[a:b + 1] = True
    if inside.any():
        frames = np.arange(T)
        known = np.flatnonzero(inside)
        for axis in range(3):
            between = np.interp(frames, known, fix[known, axis])
            gap = np.abs(frames[:, None] - known[None]).min(1)
            fade = np.clip(1 - gap / (ramp + 1), 0, 1)
            fix[:, axis] = np.where(inside, fix[:, axis], between * fade * fade * (3 - 2 * fade))
    # never under the ground, in contact or not
    under = -(points[..., 1].min(1) + fix[:, 1])
    fix[:, 1] += np.maximum(under, 0)
    return fix


def _align(a, b):
    """Rotation matrix taking direction a onto direction b."""
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b)
    axis = np.cross(a, b)
    n = np.linalg.norm(axis)
    if n < 1e-10:
        return np.eye(3)
    return Rotation.from_rotvec(axis / n * np.arctan2(n, a @ b)).as_matrix()


def two_bone(hip, knee, ankle, target, side_axis, straight=STRAIGHT):
    """World rotations (thigh, shin extra) that bring the ankle to the target, keeping the bend plane.

    ``side_axis`` is the axis a knee bends about (positive = the right way): a straight or
    hyperextended leg is always bent that way, never backwards. The leg is never straightened
    past ``straight`` (98.5%) of its length unless the source already had it there.
    """
    u, v = knee - hip, ankle - knee
    lu, lv = np.linalg.norm(u), np.linalg.norm(v)
    longest = max(np.linalg.norm(ankle - hip), (lu + lv) * straight)
    reach = np.clip(np.linalg.norm(target - hip), abs(lu - lv) + 1e-5, longest)
    axis = np.cross(u, v)
    sign = 1.0 if axis @ side_axis >= 0 else -1.0
    if np.linalg.norm(axis) < 0.17 * lu * lv:  # under 10 degrees: the plane comes from the rig
        axis = side_axis - u * (side_axis @ u) / (lu * lu)
    else:
        axis = axis * sign
    axis /= np.linalg.norm(axis)
    now = sign * np.arccos(np.clip(u @ v / (lu * lv), -1, 1))
    want = np.arccos(np.clip((reach**2 - lu**2 - lv**2) / (2 * lu * lv), -1, 1))
    bend = Rotation.from_rotvec(axis * (want - now)).as_matrix()
    swing = _align(u + bend @ v, target - hip)
    return swing, swing @ bend


def solve_leg(parents, Q, off, roles, side, fix):
    """Edit Q so the ankle of one leg moves by fix [T,3]; the foot keeps its world orientation.

    Assumes thigh -> shin -> foot are direct parent and child (twist bones hang off them).
    """
    hip, knee, foot = (roles[f"{side}_{r}"] for r in ("thigh", "shin", "foot"))
    D, pos = rig.fk(parents, Q, off)
    new = {hip: D[:, hip].copy(), knee: D[:, knee].copy(), foot: D[:, foot]}
    changed = np.linalg.norm(fix, axis=1) > 2e-4
    for t in np.flatnonzero(changed):
        # knees hinge about the character's side axis, carried by the thigh
        thigh, shin = two_bone(pos[t, hip], pos[t, knee], pos[t, foot], pos[t, foot] + fix[t],
                               D[t, hip] @ [1.0, 0, 0])
        new[hip][t] = thigh @ D[t, hip]
        new[knee][t] = shin @ D[t, knee]
    L = rig.matrices(Q)
    for j in (hip, knee, foot):
        p = parents[j]
        parent_world = new[p] if p in new else D[:, p]
        L[changed, j] = (parent_world.transpose(0, 2, 1) @ new[j])[changed]
    out = Q.copy()
    for j in (hip, knee, foot):
        out[changed, j] = Rotation.from_matrix(L[changed, j]).as_quat()
    return rig.continuous(out)


def out_of_reach(pos, roles, side, fix, slack=0.015):
    """[T] frames where pinning the foot would pull the leg (almost) straight: the foot is leaving."""
    hip, knee, foot = (roles[f"{side}_{r}"] for r in ("thigh", "shin", "foot"))
    length = np.linalg.norm(pos[:, knee] - pos[:, hip], axis=1) + np.linalg.norm(pos[:, foot] - pos[:, knee], axis=1)
    source = np.linalg.norm(pos[:, foot] - pos[:, hip], axis=1) / length
    wanted = np.linalg.norm(pos[:, foot] + fix - pos[:, hip], axis=1) / length
    return (wanted > STRAIGHT) & (wanted > source + slack)


def pelvis_drop(parents, Q, off, roles, fixes, cap=0.05):
    """[T] how far the pelvis must come down so both ankle targets stay within leg reach."""
    _, pos = rig.fk(parents, Q, off)
    drop = np.zeros(len(Q))
    for side, fix in zip(rig.SIDES, fixes):
        hip, knee, foot = (roles[f"{side}_{r}"] for r in ("thigh", "shin", "foot"))
        length = np.linalg.norm(pos[:, knee] - pos[:, hip], axis=1) + np.linalg.norm(pos[:, foot] - pos[:, knee], axis=1)
        d = pos[:, foot] + fix - pos[:, hip]
        flat = d[:, 0] ** 2 + d[:, 2] ** 2
        allowed = np.sqrt(np.maximum((length * STRAIGHT) ** 2 - flat, 0))
        need = -d[:, 1] - allowed
        need[np.linalg.norm(fix, axis=1) < 2e-4] = 0
        drop = np.maximum(drop, need)
    drop = np.clip(drop, 0, cap)
    if not drop.any():
        return drop
    return np.maximum(gaussian_filter1d(maximum_filter1d(drop, 7), 2.0), drop)


MASS = {"head": 0.08, "trunk": 0.50, "upper_arm": 0.027, "forearm": 0.016, "hand": 0.006, "thigh": 0.10,
        "shin": 0.047, "foot": 0.014}


def center_of_mass(pos, roles):
    """[T,3] centre of mass from segment mass fractions."""
    parts = []
    if "head" in roles:
        parts.append((pos[:, roles["head"]], MASS["head"]))
    top = roles.ids.get("neck", roles.ids.get("chest", roles["pelvis"]))
    parts.append(((pos[:, roles["pelvis"]] + pos[:, top]) / 2, MASS["trunk"]))
    for s in rig.SIDES:
        for name, a, b in (("upper_arm", "upper_arm", "forearm"), ("forearm", "forearm", "hand"),
                           ("hand", "hand", "palm"), ("thigh", "thigh", "shin"), ("shin", "shin", "foot"),
                           ("foot", "foot", "toe")):
            if f"{s}_{a}" in roles and f"{s}_{b}" in roles:
                parts.append(((pos[:, roles[f"{s}_{a}"]] + pos[:, roles[f"{s}_{b}"]]) / 2, MASS[name]))
    total = sum(m for _, m in parts)
    return sum(p * m for p, m in parts) / total


def outside_support(com_xz, sole_xz, half_width=0.05):
    """(distance outside the support polygon, vector back to it) for one frame."""
    pts = np.concatenate([sole_xz + [dx, 0] for dx in (-half_width, half_width)])
    hull = pts[ConvexHull(pts).vertices]  # counter-clockwise
    inside, best, vector = True, np.inf, np.zeros(2)
    for a, b in zip(hull, np.roll(hull, -1, axis=0)):
        e, w = b - a, com_xz - a
        if e[0] * w[1] - e[1] * w[0] < 0:
            inside = False
        q = a + e * np.clip(w @ e / (e @ e), 0, 1)
        d = np.linalg.norm(com_xz - q)
        if d < best:
            best, vector = d, q - com_xz
    return (0.0, np.zeros(2)) if inside else (float(best), vector)


def still_frames(pos, joints, fps, speed=0.15, min_len=10):
    """[T] bool: stretches where no major joint moves faster than ``speed`` m/s."""
    v = np.linalg.norm(np.gradient(pos[:, joints], axis=0), axis=2).max(1) * fps if len(pos) > 1 else np.zeros(len(pos))
    out = np.zeros(len(pos), bool)
    for a, b in rig.spans(v < speed):
        if b - a + 1 >= min(min_len, len(pos)):
            out[a:b + 1] = True
    return out


def balance_shift(pos, soles_by_side, contacts, roles, joints, fps, margin=0.08, cap=0.10):
    """[T,2] pelvis shift (xz) that brings the weight of still poses back over the feet."""
    T = len(pos)
    shift = np.zeros((T, 2))
    com = center_of_mass(pos, roles)
    for t in np.flatnonzero(still_frames(pos, joints, fps) & contacts.any(1)):
        sole = np.concatenate([soles_by_side[s][t][:, [0, 2]] for s in range(2) if contacts[t, s]])
        dist, back = outside_support(com[t, [0, 2]], sole)
        if dist > margin:
            shift[t] = back / dist * min(dist - margin, cap)
    if shift.any():
        shift = gaussian_filter1d(shift, 4.0, axis=0, mode="nearest")
    return shift
