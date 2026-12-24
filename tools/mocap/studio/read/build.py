"""Observation -> studio Motion (the `video` path), plus the pictures the other stages use."""
from __future__ import annotations

import os

import cv2
import numpy as np
from scipy import ndimage

from ..motion import Motion, check_target
from . import observe as o
from .confidence import fix_swaps, landmark_confidence, pixels_per_metre
from .events import contacts_from_pixels, key_poses
from .skeleton import FINGERS, INDEX, NAMES, PARENTS, REST, fk, quats
from .solve import add_hands, body, calm_body, camera_path, smooth_rotations


def resample(obs: o.Observation, conf: np.ndarray, times: np.ndarray, fps: float):
    """Observation and confidence at the given times (seconds) from rows at `fps`."""
    n = len(obs.found)
    at = np.clip(times * fps, 0, n - 1)
    lo = np.floor(at + 1e-6).astype(int)
    hi = np.minimum(lo + 1, n - 1)
    w = np.clip(at - lo, 0, 1)
    near = np.round(at).astype(int)

    def lerp(a, ok_lo, ok_hi):
        shape = (-1,) + (1,) * (a.ndim - 1)
        k = np.where(ok_lo & ok_hi, w, np.where(ok_hi, 1.0, 0.0)).reshape(shape)
        return a[lo] * (1 - k) + a[hi] * k

    found = obs.found[near]
    out = o.empty(len(times), obs.size)
    out.found = found
    for name in ("px", "world", "vis"):
        setattr(out, name, lerp(getattr(obs, name), obs.found[lo], obs.found[hi]))
    c = lerp(conf, obs.found[lo], obs.found[hi])
    c[~found] = 0
    for k in range(2):
        a, b = obs.hand_score[lo, k] > 0, obs.hand_score[hi, k] > 0
        for name in ("hand_px", "hand_world"):
            getattr(out, name)[:, k] = lerp(getattr(obs, name)[:, k], a, b)
        out.hand_score[:, k] = np.where(obs.hand_score[near, k] > 0, obs.hand_score[near, k], 0)
    return out, c


def fill_lost(obs: o.Observation) -> None:
    """Rows without a person borrow their neighbours (their confidence stays zero)."""
    idx = np.flatnonzero(obs.found)
    if len(idx) == 0:
        raise ValueError("no person found in any picture")
    lost = np.flatnonzero(~obs.found)
    for name in ("px", "world"):
        a = getattr(obs, name)
        flat = a.reshape(len(a), -1)
        for c in range(flat.shape[1]):
            flat[lost, c] = np.interp(lost, idx, flat[idx, c])


def joint_confidence(conf: np.ndarray, hands_used: np.ndarray, score: np.ndarray):
    """(rotation confidence, point confidence, "seen" confidence), each [T,J].

    A rotation is only as good as the points that give it, so it takes the weaker end.
    "rotation" also marks what this reader infers (spine, neck, collar bones); "seen" does not,
    for a source like GEM that estimates those from the picture itself.
    """
    t = len(conf)
    low = lambda *ids: conf[:, list(ids)].min(1)  # noqa: E731
    high = lambda *ids: conf[:, list(ids)].max(1)  # noqa: E731
    torso = np.minimum(high(o.HIP_L, o.HIP_R), high(o.SH_L, o.SH_R))
    head = np.minimum(high(o.EAR_L, o.EAR_R), conf[:, o.NOSE])
    values = {"Hips": torso, "Chest": torso, "Head": head, "HeadEnd": head, "Spine1": torso,
              "Spine2": torso, "Neck1": np.minimum(torso, head), "Neck2": np.minimum(torso, head),
              "Jaw": head, "LeftEye": conf[:, o.EYE_L], "RightEye": conf[:, o.EYE_R]}
    rotation = dict(values)
    for name, cap in (("Spine1", 0.45), ("Spine2", 0.45), ("Neck1", 0.45), ("Neck2", 0.45)):
        rotation[name] = np.minimum(values[name], cap)
    for name in ("Jaw", "LeftEye", "RightEye", "HeadEnd"):
        rotation[name] = np.zeros(t)
    for k, (side, (sh, el, wr)) in enumerate(o.SIDES.items()):
        hip, knee, ankle, heel, toe = ((o.HIP_L, o.KN_L, o.AN_L, o.HEEL_L, o.TOE_L) if side == "Left"
                                       else (o.HIP_R, o.KN_R, o.AN_R, o.HEEL_R, o.TOE_R))
        pairs = {"Shoulder": (conf[:, sh], np.minimum(conf[:, sh], 0.4)),
                 "Arm": (conf[:, sh], low(sh, el)), "ForeArm": (conf[:, el], low(el, wr)),
                 "Leg": (conf[:, hip], low(hip, knee)), "Shin": (conf[:, knee], low(knee, ankle)),
                 "Foot": (conf[:, ankle], low(ankle, heel, toe)),
                 "ToeBase": (conf[:, toe], low(heel, toe)), "ToeEnd": (conf[:, toe], np.zeros(t))}
        used = hands_used[:, k]
        palm = np.where(used, np.minimum(conf[:, wr], score[:, k]), 0.0)
        pairs["Hand"] = (conf[:, wr], np.where(used, palm, np.minimum(conf[:, wr], 0.3)))
        for part_, (seen, turned) in pairs.items():
            values[side + part_], rotation[side + part_] = seen, turned
        for finger in FINGERS:
            for n in ("1", "2", "3", "4", "End"):
                name = f"{side}Hand{finger}{n}"
                if name in INDEX:
                    # An unseen hand keeps interpolated fingers: flagged, never "measured".
                    values[name] = rotation[name] = np.where(used, palm, 0.15 * (palm > 0))
    seen_ = np.column_stack([values[n] for n in NAMES])
    turned = np.column_stack([rotation[n] for n in NAMES])
    return turned, seen_.copy(), seen_


LIMB_BONES = (("Arm", "ForeArm", o.SH_L, o.EL_L), ("ForeArm", "Hand", o.EL_L, o.WR_L),
              ("Leg", "Shin", o.HIP_L, o.KN_L), ("Shin", "Foot", o.KN_L, o.AN_L))
SHORT = 0.5  # a limb drawn this much shorter than its 3D length points at or away from the camera


def foreshortened(turned: np.ndarray, obs: o.Observation) -> np.ndarray:
    """[T,J] rotation confidence with limbs along the view axis marked as not measured.

    Their direction is all depth, and one camera only guesses whether they go towards it or away.
    """
    turned = turned.copy()
    for t in np.flatnonzero(obs.found):
        one = o.Observation(obs.size, *(getattr(obs, n)[t:t + 1] for n in (
            "px", "world", "vis", "found", "hand_px", "hand_world", "hand_score")))
        ppm = pixels_per_metre(one)
        for side, step in (("Left", 0), ("Right", 1)):  # right landmarks follow the left ones
            for upper, _, a, b in LIMB_BONES:
                length = np.linalg.norm(obs.world[t, a + step] - obs.world[t, b + step]) * ppm
                if np.linalg.norm(obs.px[t, a + step] - obs.px[t, b + step]) < SHORT * length:
                    j = INDEX[side + upper]
                    turned[t, j] = min(turned[t, j], 0.45)
    return turned


def keypoints(obs: o.Observation) -> np.ndarray:
    """[T,J,2] pixel position of every joint of the skeleton (nearest landmark or midpoint)."""
    px = obs.px
    t = len(px)
    mid = lambda a, b: (px[:, a] + px[:, b]) / 2  # noqa: E731
    hips, shoulders, ears = mid(o.HIP_L, o.HIP_R), mid(o.SH_L, o.SH_R), mid(o.EAR_L, o.EAR_R)
    up = lambda k: hips + (shoulders - hips) * k  # noqa: E731
    out = {"Hips": hips, "Spine1": up(0.15), "Spine2": up(0.3), "Chest": up(0.5), "Neck1": up(1.05),
           "Neck2": (shoulders + ears) / 2, "Head": ears, "HeadEnd": ears + (ears - shoulders) * 0.3,
           "Jaw": (ears + px[:, o.NOSE]) / 2, "LeftEye": px[:, o.EYE_L], "RightEye": px[:, o.EYE_R]}
    for k, (side, (sh, el, wr)) in enumerate(o.SIDES.items()):
        hip, knee, ankle, toe = ((o.HIP_L, o.KN_L, o.AN_L, o.TOE_L) if side == "Left"
                                 else (o.HIP_R, o.KN_R, o.AN_R, o.TOE_R))
        out.update({f"{side}Shoulder": shoulders * 0.6 + px[:, sh] * 0.4, f"{side}Arm": px[:, sh],
                    f"{side}ForeArm": px[:, el], f"{side}Hand": px[:, wr], f"{side}Leg": px[:, hip],
                    f"{side}Shin": px[:, knee], f"{side}Foot": px[:, ankle],
                    f"{side}ToeBase": px[:, toe] * 0.8 + px[:, ankle] * 0.2, f"{side}ToeEnd": px[:, toe]})
        has = (obs.hand_score[:, k] > 0)[:, None]
        for f, finger in enumerate(FINGERS):
            base = 1 + 4 * f
            chain = [base, base + 1, base + 2, base + 3]
            names = ["1", "2", "3", "End"] if finger == "Thumb" else ["1", "2", "3", "4", "End"]
            points = [obs.hand_px[:, k, i] for i in chain]
            if finger != "Thumb":
                points = [(obs.hand_px[:, k, 0] + points[0]) / 2] + points
            for n, p in zip(names, points):
                out[f"{side}Hand{finger}{n}"] = np.where(has, p, px[:, wr])
    return np.stack([out[n] for n in NAMES], 1).reshape(t, len(NAMES), 2)


def frames_paths(out: str) -> tuple[str, str]:
    """(<out>.frames folder, <out>.kp2d.npz) next to the take, <out> without ".npz"."""
    stem = out[:-4] if out.endswith(".npz") else out
    return stem + ".frames", stem + ".kp2d.npz"


def write_pictures(out: str, pictures, kp: np.ndarray, vis: np.ndarray, size, names=NAMES) -> str:
    """Write the JPEG frames and the 2D file. Returns the folder name, relative to the take."""
    check_target(out)
    folder, kp_path = frames_paths(out)
    check_target(folder)
    check_target(kp_path)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    os.makedirs(folder, exist_ok=True)
    for name in os.listdir(folder):  # frames of an earlier, longer read
        if name.startswith("f") and name.endswith(".jpg"):
            os.remove(os.path.join(folder, name))
    for i, image in enumerate(pictures):
        cv2.imwrite(os.path.join(folder, f"f{i:05d}.jpg"), image, [cv2.IMWRITE_JPEG_QUALITY, 90])
    np.savez_compressed(kp_path, kp=kp.astype(np.float32), vis=vis.astype(np.float32),
                        size=np.array(size, int), names=np.array(names))
    return os.path.basename(folder)


def solve_motion(obs: o.Observation, conf: np.ndarray, fps: float, smooth: float = 0.7,
                 static_root: bool = False):
    """(rot [T,J,3,3], root [T,3], hands used [T,2]) in camera-aligned space (y up)."""
    world = ndimage.gaussian_filter1d(obs.world, smooth, axis=0, mode="nearest") if smooth else obs.world
    rot = np.stack([body(w) for w in world])
    if not static_root:  # over time, a weakly seen limb may not leap
        unhanded = joint_confidence(conf, np.zeros((len(conf), 2), bool), obs.hand_score)[0]
        rot = calm_body(rot, unhanded, 40.0 * 30 / fps)
    # A "hand" found where the pose says the wrist is hidden is the other hand or a guess.
    hands = add_hands(rot, obs.hand_world, (obs.hand_score > 0) & (conf[:, [o.WR_L, o.WR_R]] >= 0.5))
    rot = smooth_rotations(rot, smooth)
    if static_root:
        return rot, np.zeros((len(rot), 3)), hands
    # The root is where our own skeleton, not MediaPipe's, lands on the pixels: feet count most.
    spots = ((o.SH_L, "LeftArm", 1), (o.SH_R, "RightArm", 1), (o.HIP_L, "LeftLeg", 1), (o.HIP_R, "RightLeg", 1),
             (o.KN_L, "LeftShin", 1), (o.KN_R, "RightShin", 1), (o.AN_L, "LeftFoot", 2),
             (o.AN_R, "RightFoot", 2), (o.TOE_L, "LeftToeEnd", 2), (o.TOE_R, "RightToeEnd", 2))
    pixels = obs.px[:, [s[0] for s in spots]]
    bodies = fk(rot, np.zeros((len(rot), 3)))[:, [INDEX[s[1]] for s in spots]]
    weight = conf[:, [s[0] for s in spots]] * [s[2] for s in spots]
    root = camera_path(pixels, bodies, weight, obs.size, sigma_depth=fps * 0.5)
    return rot, root, hands


def ground(pos: np.ndarray, contacts: np.ndarray, fps: float) -> np.ndarray:
    """[T] height to take away so that planted feet stand on y = 0 and no foot goes under it.

    This removes the camera's tilt and depth drift; in the air the correction is interpolated.
    """
    feet = [[INDEX[f"{s}{p}"] for p in ("ToeBase", "ToeEnd", "Foot")] for s in ("Left", "Right")]
    low = np.stack([(pos[:, ids, 1] - (REST[ids, 1] - REST[:, 1].min())).min(1) for ids in feet], 1)
    planted = contacts[:, :2].any(1)
    lowest = pos[:, sum(feet, []), 1].min(1)
    if not planted.any():
        return np.full(len(pos), np.percentile(lowest, 5))
    support = np.where(contacts[:, :2], low, np.inf).min(1)
    idx = np.flatnonzero(planted)
    floor = np.interp(np.arange(len(pos)), idx, support[idx])
    floor = ndimage.gaussian_filter1d(floor, fps / 15, mode="nearest")
    return np.minimum(floor, lowest)


def to_studio(rot: np.ndarray, root: np.ndarray, per_frame_floor: bool = False, contacts=None, fps=30.0):
    """Turn so the pelvis faces +Z on average, start at the origin, stand on y = 0."""
    from scipy.spatial.transform import Rotation

    face = (rot[:, INDEX["Hips"]] @ [0, 0, 1.0]).mean(0)
    yaw = Rotation.from_euler("y", -np.arctan2(face[0], face[2])).as_matrix()
    rot, root = yaw @ rot, root @ yaw.T
    pos = fk(rot, root)
    feet = [INDEX[f"{s}{p}"] for s in ("Left", "Right") for p in ("ToeBase", "ToeEnd", "Foot")]
    heights = pos[:, feet, 1].min(1)
    # The ankle stands higher than the sole: toes give the floor.
    if per_frame_floor:
        shift = np.column_stack([pos[:, 0, 0], heights, pos[:, 0, 2]])
    else:
        floor = (ground(pos, contacts, fps) if contacts is not None
                 else np.full(len(pos), np.percentile(heights, 5)))
        shift = np.column_stack([np.full(len(pos), pos[0, 0, 0]), floor, np.full(len(pos), pos[0, 0, 2])])
    return rot, pos - shift[:, None]


def motion_from_observation(obs: o.Observation, source_fps: float, fps: float = 30.0, smooth: float = 0.7):
    """Observation at the clip rate -> (Motion at `fps`, resampled observation, extra 2D data)."""
    swaps = fix_swaps(obs)
    conf = landmark_confidence(obs)
    for label, group in (("legs", o.LEGS), ("arms", o.ARMS)):
        for i in swaps[label]:
            conf[i, group] = np.minimum(conf[i, group], 0.4)
    duration = (len(obs.found) - 1) / source_fps
    times = np.arange(int(np.floor(duration * fps + 1e-6)) + 1) / fps
    obs, conf = resample(obs, conf, times, source_fps)
    found = obs.found.copy()
    fill_lost(obs)
    ppm = pixels_per_metre(obs)
    feet = np.stack([obs.px[:, [o.HEEL_L, o.TOE_L]], obs.px[:, [o.HEEL_R, o.TOE_R]]], 1)
    seen = np.column_stack([conf[:, [o.HEEL_L, o.TOE_L]].max(1), conf[:, [o.HEEL_R, o.TOE_R]].max(1)]) > 0.2
    contacts = np.zeros((len(times), 4), bool)
    contacts[:, :2] = contacts_from_pixels(feet, seen, ppm, fps)

    rot, root, hands = solve_motion(obs, conf, fps, smooth)
    turned, point, _ = joint_confidence(conf, hands, obs.hand_score)
    turned = foreshortened(turned, obs)
    turned[~found] = 0
    point[~found] = 0
    rot, pos = to_studio(rot, root, contacts=contacts, fps=fps)

    keys, events = key_poses(pos, NAMES, fps)
    take = Motion(fps, list(NAMES), PARENTS.copy(), REST - [0, REST[:, 1].min(), 0], pos, quats(rot), turned,
                  contacts, keys, {"stage": "capture", "from": "mediapipe", "events": events,
                                   "swapped_frames": swaps, "depth_conf": 0.3, "times": [round(float(x), 4) for x in times],
                                   "note": "depth comes from one camera: weak; conf below 0.5 = not measured"})
    return take, obs, {"kp": keypoints(obs), "vis": point, "conf": conf, "hands": hands}
