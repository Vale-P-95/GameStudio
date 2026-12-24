"""A drawn or rendered pose board (one pose per panel) -> a key-pose take."""
from __future__ import annotations

import re

import cv2
import numpy as np

from ..motion import Motion
from . import observe as o
from .build import fill_lost, foreshortened, joint_confidence, keypoints, solve_motion, to_studio
from .confidence import landmark_confidence
from .skeleton import NAMES, PARENTS, REST, quats

DEPTH_CAP = 0.6  # one still picture: depth is a guess, so nothing is "certain"
DOUBT_CAP = 0.45  # a doubtful panel counts as not measured


def grid(spec: str, width: int, height: int) -> tuple[int, int, int]:
    """(columns, rows, panels) from "COLSxROWS" or a panel count (the most upright-person cells)."""
    m = re.fullmatch(r"(\d+)[xX](\d+)", spec.strip())
    if m:
        cols, rows = int(m[1]), int(m[2])
        return cols, rows, cols * rows
    n = int(spec)
    if n < 1:
        raise ValueError("need at least one panel")
    best = min(range(1, n + 1), key=lambda c: (abs(np.log((width / c) / (height / -(-n // c)) / 0.7)),
                                               -(-n // c) * c - n))
    return best, -(-n // best), n


def split(board: np.ndarray, spec: str) -> list[np.ndarray]:
    """Equal cells, left to right then top to bottom."""
    h, w = board.shape[:2]
    cols, rows, n = grid(spec, w, h)
    cw, ch = w // cols, h // rows
    return [board[r * ch:(r + 1) * ch, c * cw:(c + 1) * cw] for r in range(rows) for c in range(cols)][:n]


# Thresholds come from 40 panels of the game's concept sheets and renders (see README).
CUT_SHARE = 0.2  # body points outside the panel: a bust, or a figure the grid cut
OFF_FIGURE = 0.6  # share of body points on the drawing, on a plain background
MIRROR_DOUBT, MIRROR_REFUSE = 0.2, 0.5  # disagreement with the mirrored reading, in torso lengths
_BODY = [*range(11, 17), *range(23, 33)]
_CORE = [o.NOSE, o.SH_L, o.SH_R, o.HIP_L, o.HIP_R, o.KN_L, o.KN_R, o.AN_L, o.AN_R]


def figure_mask(panel: np.ndarray) -> np.ndarray | None:
    """[H,W] bool of the drawing on a plain background, None when the background is not plain."""
    edge = np.concatenate([panel[:8].reshape(-1, 3), panel[:, :8].reshape(-1, 3),
                           panel[:, -8:].reshape(-1, 3)]).astype(float)
    away = np.linalg.norm(edge - np.median(edge, 0), axis=1)
    if (away < 28).mean() < 0.8:
        return None
    mask = (np.linalg.norm(panel - np.median(edge, 0), axis=2) > 28).astype(np.uint8)
    size = max(3, panel.shape[0] // 60)
    return cv2.dilate(mask, np.ones((size, size), np.uint8)).astype(bool)


def judge(px: np.ndarray, mirrored: np.ndarray | None, mask: np.ndarray | None, size) -> tuple[str, str]:
    """(why the panel cannot be read, why it is doubtful), "" when neither.

    px [33,2] the reading; mirrored [33,2] the reading of the flipped panel, flipped back with
    left and right exchanged (None: nothing found there). A real body reads the same both ways.
    """
    w, h = size
    body = px[_BODY]
    inside = (body >= 0).all(1) & (body[:, 0] < w) & (body[:, 1] < h)
    if 1 - inside.mean() > CUT_SHARE:
        return "body not whole in the panel (bust, close-up or wrong grid)", ""
    if mask is not None:
        at = np.clip(body, 0, [w - 1, h - 1]).astype(int)
        if mask[at[:, 1], at[:, 0]].mean() < OFF_FIGURE:
            return "skeleton does not lie on the drawing", ""
    if mirrored is None:
        return "", "not found in the mirrored panel"
    torso = np.linalg.norm(px[[o.SH_L, o.SH_R]].mean(0) - px[[o.HIP_L, o.HIP_R]].mean(0)) + 1e-9
    off = float(np.median(np.linalg.norm(mirrored[_CORE] - px[_CORE], axis=1)) / torso)
    if off > MIRROR_REFUSE:
        return "not a readable human body (mirrored reading disagrees)", ""
    if off > MIRROR_DOUBT:
        return "", "mirrored reading differs: limbs may be wrong"
    return "", ""


def read_board(panels: list[np.ndarray], hands: bool = True):
    """(Motion with one key pose per panel, observation, extra 2D data)."""
    h, w = panels[0].shape[:2]
    obs = o.empty(len(panels), (w, h))
    reader = o.Reader(video=False, hands=hands)
    refused, doubtful = {}, {}

    def look(into, i, panel):
        reader.see(into, i, panel)
        if not into.found[i]:
            reader.retry(into, i, panel, (0, 0, w, h))

    try:
        for i, panel in enumerate(panels):
            look(obs, i, panel)
            if not obs.found[i]:
                refused[i] = "no person found"
                continue
            flip = o.empty(1, (w, h))
            look(flip, 0, np.ascontiguousarray(panel[:, ::-1]))
            back = flip.px[0][o.MIRROR] * [-1, 1] + [w - 1, 0] if flip.found[0] else None
            no, maybe = judge(obs.px[i], back, figure_mask(panel), (w, h))
            if no:
                refused[i], obs.found[i] = no, False
                obs.hand_score[i] = 0
            elif maybe:
                doubtful[i] = maybe
    finally:
        reader.close()
    if not obs.found.any():
        raise ValueError("no panel can be read: " + "; ".join(f"{i}: {why}" for i, why in refused.items()))
    return board_motion(obs, refused, doubtful)


def board_motion(obs: o.Observation, refused: dict | None = None, doubtful: dict | None = None):
    """Poses of independent pictures: no smoothing, no path, each one standing on the floor."""
    found = obs.found.copy()
    conf = np.zeros((len(found), 33))
    for i in np.flatnonzero(found):  # one at a time: neighbours are unrelated poses
        one = o.Observation(obs.size, *(getattr(obs, n)[i:i + 1] for n in (
            "px", "world", "vis", "found", "hand_px", "hand_world", "hand_score")))
        conf[i] = landmark_confidence(one)[0]
    fill_lost(obs)
    rot, root, hands = solve_motion(obs, conf, 1.0, smooth=0, static_root=True)
    for k in range(2):  # no borrowing fingers from another panel
        side = "Left" if k == 0 else "Right"
        ids = [i for i, n in enumerate(NAMES) if n.startswith(f"{side}Hand") and n != f"{side}Hand"]
        for t in np.flatnonzero(~hands[:, k]):
            wrist = NAMES.index(f"{side}Hand")
            rot[t, wrist] = rot[t, NAMES.index(f"{side}ForeArm")]
            rot[t, ids] = rot[t, wrist]
    rot, pos = to_studio(rot, root, per_frame_floor=True)
    rot[~found] = np.eye(3)
    pos[~found] = REST - [0, REST[:, 1].min(), 0]
    turned, point, _ = joint_confidence(conf, hands, obs.hand_score)
    turned = np.minimum(foreshortened(turned, obs), DEPTH_CAP) * found[:, None]
    point = point * found[:, None]
    for i in doubtful or {}:  # read, but not to be trusted
        turned[i] = np.minimum(turned[i], DOUBT_CAP)
    t = len(found)
    take = Motion(30.0, list(NAMES), PARENTS.copy(), REST - [0, REST[:, 1].min(), 0], pos, quats(rot), turned,
                  np.zeros((t, 4), bool), np.flatnonzero(found),
                  {"stage": "capture", "from": "mediapipe-board", "keyposes_only": True, "depth_conf": 0.2,
                   "empty_panels": [int(i) for i in np.flatnonzero(~found)],
                   "refused_panels": {str(i): why for i, why in (refused or {}).items()},
                   "doubtful_panels": {str(i): why for i, why in (doubtful or {}).items()},
                   "note": "one pose per panel; frame rate, contacts and root path mean nothing; "
                           "depth is a guess from a single picture"})
    return take, obs, {"kp": keypoints(obs), "vis": point}
