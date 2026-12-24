"""Best path: body motion from GEM (depth), honesty, hands and 2D from MediaPipe on the same video."""
from __future__ import annotations

import numpy as np

from ..motion import Motion
from . import observe as o
from .build import LIMB_BONES, fill_lost, joint_confidence, keypoints, motion_from_observation, resample
from .camera import project, robust_fit
from .confidence import fix_swaps, landmark_confidence, pixels_per_metre, swap_sides
from .skeleton import NAMES, matrices, quats

ANCHORS = ("Head", *(s + p for s in ("Left", "Right")
                     for p in ("Arm", "ForeArm", "Hand", "Leg", "Shin", "Foot", "ToeBase")))
DISAGREE = 0.45  # confidence cap where the picture's points and the 3D take do not match


def align_times(gem: Motion, obs: o.Observation, conf: np.ndarray, source_fps: float,
                offset: float | None = None):
    """(offset seconds, median error px): where in the video the take starts.

    The take may be a trimmed, re-timed (30 fps) copy of the video, so every start is tried:
    a static camera is fitted to the take and the one that matches the pixels best wins.
    """
    ids = [gem.index(n) for n in ANCHORS]
    kp_ids = [NAMES.index(n) for n in ANCHORS]
    last = (len(obs.found) - 1) / source_fps - (gem.frames - 1) / gem.fps

    def score(t0):
        times = t0 + np.arange(gem.frames) / gem.fps
        inside = (times >= -0.5 / source_fps) & (times <= (len(obs.found) - 0.5) / source_fps)
        if inside.sum() < max(3, gem.frames // 2):
            return np.inf
        seen, c = resample(obs, conf, times, source_fps)
        kp = keypoints(seen)[:, kp_ids]
        points = joint_confidence(c, np.zeros((len(times), 2), bool), seen.hand_score)[1][:, kp_ids]
        points = points * inside[:, None]
        try:
            _, err = robust_fit(gem.pos[:, ids], kp, points)
        except ValueError:
            return np.inf
        return float(np.median(err[points.reshape(-1) > 0.5]))

    if offset is not None:
        return offset, score(offset)
    step = 1 / source_fps / 2
    grid = np.arange(min(0.0, last) - 0.25, max(0.0, last) + 0.25 + 1e-9, step)
    scores = [score(t) for t in grid]
    best = int(np.argmin(scores))
    fine = grid[best] + np.linspace(-step, step, 9)
    fine_scores = [score(t) for t in fine]
    k = int(np.argmin(fine_scores))
    return float(fine[k]), float(fine_scores[k])


def merge(gem: Motion, obs: o.Observation, source_fps: float, offset: float | None = None):
    """(Motion, resampled observation, extra) for a GEM take and the observation of its video."""
    fix_swaps(obs)
    conf = landmark_confidence(obs)
    offset, error = align_times(gem, obs, conf, source_fps, offset)
    times = offset + np.arange(gem.frames) / gem.fps
    inside = (times >= -0.5 / source_fps) & (times <= (len(obs.found) - 0.5) / source_fps)
    mp_take, seen, extra = motion_from_observation(obs, source_fps, gem.fps)  # poses for hands and keys
    # Half a frame always rounds the same way, or the poses would advance unevenly.
    at = np.clip(np.floor(times * gem.fps + 0.501).astype(int), 0, mp_take.frames - 1)
    seen, c = resample(obs, conf, times, source_fps)
    found = seen.found & inside
    fill_lost(seen)

    # Left/right exchanges are obvious against a 3D take: undo them, then fit the camera again.
    ids = [gem.index(n) for n in ANCHORS]
    kp_ids = [NAMES.index(n) for n in ANCHORS]
    ppm = pixels_per_metre(seen)
    swapped = {"legs": [], "arms": []}
    for _ in range(2):
        kp = keypoints(seen)
        points = joint_confidence(c, np.zeros((len(c), 2), bool), seen.hand_score)[1] * found[:, None]
        camera, _ = robust_fit(gem.pos[:, ids], kp[:, kp_ids], points[:, kp_ids])
        expected = project(camera, gem.pos)
        for label, group, joints in (("legs", o.LEGS, ("Shin", "Foot")), ("arms", o.ARMS, ("ForeArm", "Hand"))):
            left = [gem.index("Left" + j) for j in joints]
            right = [gem.index("Right" + j) for j in joints]
            lk = [NAMES.index("Left" + j) for j in joints]
            rk = [NAMES.index("Right" + j) for j in joints]
            for i in np.flatnonzero(found):
                keep = (np.linalg.norm(kp[i, lk] - expected[i, left], axis=1).sum()
                        + np.linalg.norm(kp[i, rk] - expected[i, right], axis=1).sum())
                swap = (np.linalg.norm(kp[i, rk] - expected[i, left], axis=1).sum()
                        + np.linalg.norm(kp[i, lk] - expected[i, right], axis=1).sum())
                if keep > 0.6 * ppm and swap < 0.5 * keep and int(i) not in swapped[label]:
                    swap_sides(seen, i, group)
                    c[i, group] = c[i, o.MIRROR[group]]
                    swapped[label].append(int(i))

    # Hands: finger shapes from MediaPipe, carried by GEM's wrists.
    index = {n: i for i, n in enumerate(gem.names)}
    mp_rot = matrices(mp_take.rot[at])
    rot = matrices(gem.rot)
    used = extra["hands"][at] & inside[:, None]
    pos = gem.pos.copy()
    for k, side in enumerate(("Left", "Right")):
        if not used[:, k].any():
            continue
        wrist = f"{side}Hand"
        for name in gem.names:  # parents come first
            if name.startswith(wrist) and name != wrist:
                j, p = index[name], int(gem.parents[index[name]])
                local = mp_rot[:, NAMES.index(wrist)].transpose(0, 2, 1) @ mp_rot[:, NAMES.index(name)]
                rot[:, j] = rot[:, index[wrist]] @ local
                pos[:, j] = pos[:, p] + rot[:, p] @ (gem.rest_pos[j] - gem.rest_pos[p])

    _, point, seen_conf = joint_confidence(c, used, seen.hand_score)
    seen_conf, point = seen_conf * found[:, None], point * found[:, None]
    kp = keypoints(seen)
    camera, _ = robust_fit(gem.pos[:, ids], kp[:, kp_ids], point[:, kp_ids])
    off = np.linalg.norm(project(camera, gem.pos) - kp, axis=2) > 0.12 * ppm
    off[:, [i for i, n in enumerate(NAMES) if n not in ANCHORS]] = False
    seen_conf[off] = np.minimum(seen_conf[off], DISAGREE)
    # A bone whose far end was not seen has a direction GEM made up, however clear its near end.
    for side in ("Left", "Right"):
        for upper, lower, _, _ in LIMB_BONES:
            j, child = NAMES.index(side + upper), NAMES.index(side + lower)
            hid = seen_conf[:, child] < 0.5
            seen_conf[hid, j] = np.minimum(seen_conf[hid, j], DISAGREE)

    order = [NAMES.index(n) for n in gem.names]
    events = [{"frame": 0, "type": "start"}]
    for event in mp_take.meta["events"]:
        k = int(np.argmin(np.abs(at - event["frame"])))
        if at.min() <= event["frame"] <= at.max() and 4 < k < gem.frames - 5:
            events.append({"frame": k, "type": event["type"]})
    events.append({"frame": gem.frames - 1, "type": "end"})
    keys = [e["frame"] for e in events]
    meta = dict(gem.meta)
    meta.update({"from": "gem-x+mediapipe", "note": "body motion from GEM; conf, hands, 2D and key poses "
                 "from MediaPipe; conf below 0.5 = the video did not show it", "events": events,
                 "video_offset_s": round(offset, 4), "camera_error_px": round(error, 2),
                 "conf_meaning": "seen in the picture, not 3D accuracy: GEM depth is unverified",
                 "camera": np.round(camera, 8).tolist(), "swapped_frames": swapped,
                 "times": [round(float(x), 4) for x in times]})
    # Planted feet are read better on the picture than on the 3D take's small speeds.
    meta["contacts_gem"] = gem.contacts[:, :2].astype(int).tolist()
    contacts = gem.contacts.copy()
    contacts[:, :2] = mp_take.contacts[at, :2] & inside[:, None]
    take = Motion(gem.fps, list(gem.names), gem.parents, gem.rest_pos, pos, quats(rot), seen_conf[:, order],
                  contacts, np.array(keys, int), meta)
    return take, seen, {"kp": kp[:, order], "vis": point[:, order]}
