"""A drawn or rendered pose board (one pose per panel) -> a key-pose take."""
from __future__ import annotations

import re

import numpy as np

from ..motion import Motion
from . import observe as o
from .build import fill_lost, joint_confidence, keypoints, solve_motion, to_studio
from .confidence import landmark_confidence
from .skeleton import NAMES, PARENTS, REST, quats

DEPTH_CAP = 0.6  # one still picture: depth is a guess, so nothing is "certain"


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


def read_board(panels: list[np.ndarray], hands: bool = True):
    """(Motion with one key pose per panel, observation, extra 2D data)."""
    h, w = panels[0].shape[:2]
    obs = o.empty(len(panels), (w, h))
    reader = o.Reader(video=False, hands=hands)
    try:
        for i, panel in enumerate(panels):
            reader.see(obs, i, panel)
            if not obs.found[i]:
                reader.retry(obs, i, panel, (0, 0, w, h))
    finally:
        reader.close()
    return board_motion(obs)


def board_motion(obs: o.Observation):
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
    turned = np.minimum(turned, DEPTH_CAP) * found[:, None]
    point = point * found[:, None]
    t = len(found)
    take = Motion(30.0, list(NAMES), PARENTS.copy(), REST - [0, REST[:, 1].min(), 0], pos, quats(rot), turned,
                  np.zeros((t, 4), bool), np.flatnonzero(found),
                  {"stage": "capture", "from": "mediapipe-board", "keyposes_only": True, "depth_conf": 0.2,
                   "empty_panels": [int(i) for i in np.flatnonzero(~found)],
                   "note": "one pose per panel; frame rate, contacts and root path mean nothing; "
                           "depth is a guess from a single picture"})
    return take, obs, {"kp": keypoints(obs), "vis": point}
