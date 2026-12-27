"""Landmarks -> joint rotations and root path of the SOMA skeleton."""
from __future__ import annotations

import numpy as np
from scipy import ndimage
from scipy.spatial.transform import Rotation, Slerp

from . import observe as o
from .skeleton import FINGERS, INDEX, NAMES, PARENTS, REST

X, Y, Z = np.eye(3)


def unit(v):
    """Direction of v (zero stays zero)."""
    return v / (np.linalg.norm(v) + 1e-9)


def basis(primary, secondary):
    """Orthonormal columns: primary, then secondary made square to it, then their cross."""
    a = unit(primary)
    b = secondary - a * (a @ secondary)
    if np.linalg.norm(b) < 1e-6:
        b = np.cross(a, X if abs(a[0]) < 0.9 else Y)
    b = unit(b)
    return np.column_stack([a, b, np.cross(a, b)])


def align(rest_primary, rest_secondary, primary, secondary):
    """Rotation taking the rest pair of directions onto the observed one."""
    return basis(primary, secondary) @ basis(rest_primary, rest_secondary).T


def swing(a, b):
    """Smallest rotation taking direction a to direction b."""
    a, b = unit(a), unit(b)
    axis = np.cross(a, b)
    s, c = np.linalg.norm(axis), float(a @ b)
    if s < 1e-8:
        if c > 0:
            return np.eye(3)
        axis = unit(np.cross(a, X if abs(a[0]) < 0.9 else Y))
        return Rotation.from_rotvec(axis * np.pi).as_matrix()
    return Rotation.from_rotvec(axis / s * np.arctan2(s, c)).as_matrix()


def part(a, b, weight):
    """Rotation a moved `weight` of the way to b."""
    delta = Rotation.from_matrix(b @ a.T).as_rotvec()
    return Rotation.from_rotvec(delta * weight).as_matrix() @ a


def angle(m):
    """Angle of a rotation matrix, radians."""
    return float(np.arccos(np.clip((np.trace(m) - 1) / 2, -1, 1)))


def _rest(a, b):
    return REST[INDEX[b]] - REST[INDEX[a]]


def _limb(out, parent, names, points, hinge_rest, knee):
    """Two-bone chain. The bend plane gives the twist; a straight limb inherits the parent's."""
    upper, lower, end = names
    d1, d2 = unit(points[1] - points[0]), unit(points[2] - points[1])
    r1, r2 = _rest(upper, lower), _rest(lower, end)
    default = swing(parent @ r1, d1) @ parent @ hinge_rest
    n = np.cross(d1, d2)
    w = float(np.clip((np.linalg.norm(n) - 0.17) / (0.5 - 0.17), 0, 1))  # 10..30 degrees
    w = w * w * (3 - 2 * w)
    if n @ default < 0 and (knee or w < 0.5):
        w = 0.0  # a knee never bends forward; a barely bent elbow is noise
    hinge = unit((1 - w) * default + w * unit(n))
    out[INDEX[upper]] = align(r1, hinge_rest, d1, hinge)
    out[INDEX[lower]] = align(r2, hinge_rest, d2, hinge)


def body(world: np.ndarray) -> np.ndarray:
    """[J,3,3] world rotations for one picture from the 33 world points (hands follow forearms)."""
    rot = np.tile(np.eye(3), (len(NAMES), 1, 1))
    mid = lambda a, b: (world[a] + world[b]) / 2  # noqa: E731
    hips, shoulders = mid(o.HIP_L, o.HIP_R), mid(o.SH_L, o.SH_R)
    up = shoulders - hips
    rest_up = (REST[INDEX["LeftArm"]] + REST[INDEX["RightArm"]]
               - REST[INDEX["LeftLeg"]] - REST[INDEX["RightLeg"]]) / 2
    pelvis = align(rest_up, X, up, world[o.HIP_L] - world[o.HIP_R])
    chest = align(rest_up, X, up, world[o.SH_L] - world[o.SH_R])
    rot[INDEX["Hips"]] = pelvis
    rot[INDEX["Spine1"]] = part(pelvis, chest, 1 / 3)
    rot[INDEX["Spine2"]] = part(pelvis, chest, 2 / 3)
    ears = mid(o.EAR_L, o.EAR_R)
    head = align(X, np.array([0, -0.2, 1.0]), world[o.EAR_L] - world[o.EAR_R], world[o.NOSE] - ears)
    if angle(head @ chest.T) > np.radians(80):
        head = part(chest, head, np.radians(80) / angle(head @ chest.T))
    for name in ("Chest", "LeftShoulder", "RightShoulder"):
        rot[INDEX[name]] = chest
    rot[INDEX["Neck1"]] = part(chest, head, 1 / 3)
    rot[INDEX["Neck2"]] = part(chest, head, 2 / 3)
    for name in ("Head", "HeadEnd", "Jaw", "LeftEye", "RightEye"):
        rot[INDEX[name]] = head
    for side, (sh, el, wr) in o.SIDES.items():
        hinge = -Y if side == "Left" else Y  # elbows bend forward from the T pose
        _limb(rot, chest, (f"{side}Arm", f"{side}ForeArm", f"{side}Hand"), world[[sh, el, wr]], hinge, False)
        rot[INDEX[f"{side}Hand"]] = rot[INDEX[f"{side}ForeArm"]]
        hip, knee, ankle, heel, toe = ((o.HIP_L, o.KN_L, o.AN_L, o.HEEL_L, o.TOE_L) if side == "Left"
                                       else (o.HIP_R, o.KN_R, o.AN_R, o.HEEL_R, o.TOE_R))
        _limb(rot, pelvis, (f"{side}Leg", f"{side}Shin", f"{side}Foot"), world[[hip, knee, ankle]], X, True)
        shin = rot[INDEX[f"{side}Shin"]]
        foot = align(Z, Y, world[toe] - world[heel], world[ankle] - world[heel])
        bend = angle(foot @ shin.T)
        if bend > np.radians(85):
            foot = part(shin, foot, np.radians(85) / bend)
        for name in ("Foot", "ToeBase", "ToeEnd"):
            rot[INDEX[side + name]] = foot
    for name in NAMES:  # fingers ride the hand until a hand is seen
        if "Hand" in name and not name.endswith("Hand"):
            rot[INDEX[name]] = rot[INDEX["LeftHand" if name.startswith("Left") else "RightHand"]]
    return rot


# MediaPipe hand points behind each finger segment (joint name -> from, to).
def _segments(side):
    for k, finger in enumerate(FINGERS):
        base = 1 + 4 * k
        first = 1 if finger == "Thumb" else 2  # Index1..Pinky1 are metacarpals: they stay with the palm
        for n in range(3):  # knuckle to tip
            yield f"{side}Hand{finger}{first + n}", base + n, base + n + 1


def hand(side: str, points: np.ndarray):
    """(palm rotation, {joint: rotation}) from the 21 world points of one hand."""
    middle = f"{side}HandMiddle2"
    across = REST[INDEX[f"{side}HandIndex2"]] - REST[INDEX[f"{side}HandPinky2"]]
    palm = align(_rest(f"{side}Hand", middle), across, points[9] - points[0], points[5] - points[17])
    out = {}
    previous, finger = palm, ""
    for name, a, b in _segments(side):
        this = name.rstrip("1234")
        if this != finger:
            previous, finger = palm, this
        child = NAMES[int(np.flatnonzero(PARENTS == INDEX[name])[0])]
        carried = previous @ _rest(name, child)
        turn = swing(carried, points[b] - points[a])
        bend = angle(turn)
        if bend > np.radians(100):
            turn = Rotation.from_rotvec(Rotation.from_matrix(turn).as_rotvec() * np.radians(100) / bend).as_matrix()
        out[name] = previous = turn @ previous
    for name in NAMES:  # metacarpals and tips
        if name.startswith(f"{side}Hand") and name != f"{side}Hand" and name not in out:
            parent = NAMES[PARENTS[INDEX[name]]]
            out[name] = out.get(parent, palm)
    return palm, out


def fill_gaps(rot: np.ndarray, seen: np.ndarray) -> np.ndarray:
    """[T,3,3] rotations: unseen frames slerped between seen neighbours, held at the ends."""
    idx = np.flatnonzero(seen)
    if len(idx) == 0:
        return rot
    if len(idx) == 1:
        return np.tile(rot[idx[0]], (len(rot), 1, 1))
    times = np.clip(np.arange(len(rot)), idx[0], idx[-1])
    return Slerp(idx, Rotation.from_matrix(rot[idx]))(times).as_matrix()


def add_hands(rot: np.ndarray, hand_world: np.ndarray, hand_ok: np.ndarray) -> np.ndarray:
    """Put wrists and fingers on [T,J,3,3] in place. Returns [T,2] bool: hands really used."""
    used = np.zeros((len(rot), 2), bool)
    for k, side in enumerate(("Left", "Right")):
        wrist, fore = INDEX[f"{side}Hand"], INDEX[f"{side}ForeArm"]
        local = {n: np.tile(np.eye(3), (len(rot), 1, 1)) for n in NAMES
                 if n.startswith(f"{side}Hand") and n != f"{side}Hand"}
        bend = np.tile(np.eye(3), (len(rot), 1, 1))
        axis = unit(_rest(f"{side}ForeArm", f"{side}Hand"))
        for t in np.flatnonzero(hand_ok[:, k]):
            palm, fingers = hand(side, hand_world[t, k])
            relative = rot[t, fore].T @ palm
            if angle(relative) > np.radians(110):
                continue  # a wrist cannot do this: the hand was read wrong
            used[t, k] = True
            bend[t] = relative
            for name, m in fingers.items():
                local[name][t] = palm.T @ m
        # A small hand flickers: no single-frame reading may move a joint much on its own.
        bend = calm(fill_gaps(bend, used[:, k])[:, None], np.zeros((len(rot), 1)), 40.0)[:, 0]
        shapes = np.stack([fill_gaps(m, used[:, k]) for m in local.values()], 1)
        shapes = calm(shapes, np.zeros(shapes.shape[:2]), 35.0)
        for t in range(len(rot)):
            turn = angle(bend[t])
            if turn > np.radians(85):  # what is left after the forearm's share stays within a wrist
                bend[t] = part(np.eye(3), bend[t], np.radians(85) / turn)
            q = Rotation.from_matrix(bend[t]).as_quat()  # half of the roll goes to the forearm
            along = q[:3] @ axis
            roll = Rotation.from_rotvec(axis * 2 * np.arctan2(along, q[3])).as_rotvec()
            roll = (roll + np.pi * axis) % (2 * np.pi) - np.pi * axis if np.linalg.norm(roll) > np.pi else roll
            palm = rot[t, fore] @ bend[t]
            rot[t, fore] = rot[t, fore] @ Rotation.from_rotvec(roll * 0.5).as_matrix()
            rot[t, wrist] = palm
        for n, name in enumerate(local):
            rot[:, INDEX[name]] = rot[:, wrist] @ shapes[:, n]
    return used


def smooth_rotations(rot: np.ndarray, sigma: float) -> np.ndarray:
    """Short gaussian mean of [T,J,3,3] over time, back on the rotation group."""
    if sigma <= 0 or len(rot) < 3:
        return rot
    mean = ndimage.gaussian_filter1d(rot, sigma, axis=0, mode="nearest")
    u, _, vt = np.linalg.svd(mean)
    u[..., :, -1] *= np.sign(np.linalg.det(u @ vt))[..., None]
    return u @ vt


def calm(rot: np.ndarray, conf: np.ndarray, limit: float = 45.0) -> np.ndarray:
    """Replace impossible jumps of weakly seen joints (hidden limbs, twist flips) by a slerp.

    rot [T,J,3,3], conf [T,J]; `limit` degrees per frame. Changed frames keep their low confidence.
    """
    rot = rot.copy()
    cos_limit = np.cos(np.radians(limit))
    for j in range(rot.shape[1]):
        good = np.ones(len(rot), bool)
        last = 0
        for t in range(1, len(rot)):
            turn = (np.trace(rot[t, j] @ rot[last, j].T) - 1) / 2
            if conf[t, j] < 0.7 and turn < np.cos(min(np.pi, np.arccos(cos_limit) * (t - last))):
                good[t] = False  # too far from the last believable pose
                if t - last > 8:  # it stayed there: believe it after all
                    good[last + 1:t + 1] = True
                    last = t
            else:
                last = t
        if not good.all():
            rot[:, j] = fill_gaps(rot[:, j], good)
    return rot


def calm_body(rot: np.ndarray, conf: np.ndarray, limit: float) -> np.ndarray:
    """calm() for the body, before the hands are put on: hands and fingers follow their forearm."""
    body_ids = [i for i, n in enumerate(NAMES) if "Hand" not in n]
    out = rot.copy()
    out[:, body_ids] = calm(rot[:, body_ids], conf[:, body_ids], limit)
    for side in ("Left", "Right"):
        ids = [i for i, n in enumerate(NAMES) if n.startswith(f"{side}Hand")]
        out[:, ids] = out[:, [INDEX[f"{side}ForeArm"]]]
    return out


def camera_path(px: np.ndarray, points: np.ndarray, weight: np.ndarray, size, sigma_depth: float) -> np.ndarray:
    """[T,3] root path (y up, camera at the origin looking -Z) for a static camera.

    px [T,N,2] pixels, points [T,N,3] the same spots relative to the root (y up), weight [T,N].

    A lens of about 45 degrees is assumed: the distance is only as good as that guess.
    """
    w, h = size
    f = 1.2 * max(w, h)
    cv = points * [1, -1, -1]  # back to the camera convention
    n = px.shape[1]
    u = px - [w / 2, h / 2]
    t = len(px)

    def solve(i, depth=None):
        k = weight[i] ** 2 + 1e-6
        a = np.zeros((n, 2, 3))
        a[:, 0, 0] = a[:, 1, 1] = f
        a[:, 0, 2], a[:, 1, 2] = -u[i, :, 0], -u[i, :, 1]
        b = u[i] * cv[i, :, 2:] - f * cv[i, :, :2]
        if depth is not None:
            b = b - a[:, :, 2] * depth
            a = a[:, :, :2]
        a = (a * k[:, None, None]).reshape(2 * n, -1)
        return np.linalg.lstsq(a, (b * k[:, None]).reshape(2 * n), rcond=None)[0]

    seen = weight.max(1) > 0.05
    if not seen.any():
        return np.zeros((t, 3))
    idx = np.flatnonzero(seen)
    depth = np.interp(np.arange(t), idx, [solve(i)[2] for i in idx])
    depth = ndimage.median_filter(depth, size=max(3, int(sigma_depth * 2) | 1), mode="nearest")
    depth = ndimage.gaussian_filter1d(depth, sigma_depth, mode="nearest")
    flat = np.array([solve(i, depth[i]) for i in idx])
    x, y = (np.interp(np.arange(t), idx, flat[:, c]) for c in (0, 1))
    return np.column_stack([x, -y, -depth])
