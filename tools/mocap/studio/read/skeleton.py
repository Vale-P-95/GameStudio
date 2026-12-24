"""The captured skeleton (SOMA, same joint names as from_gem) and forward kinematics."""
from __future__ import annotations

import json
import os

import numpy as np
from scipy.spatial.transform import Rotation

from ..from_gem import PARENT_OF

with open(os.path.join(os.path.dirname(__file__), "rest_skeleton.json"), encoding="utf-8") as _f:
    _REST = json.load(_f)["joints"]

NAMES: list[str] = list(_REST)  # parents always come before children
INDEX = {n: i for i, n in enumerate(NAMES)}
PARENTS = np.array([INDEX[PARENT_OF[n]] if PARENT_OF[n] else -1 for n in NAMES])
REST = np.array([_REST[n] for n in NAMES], float)  # Hips at the origin
FINGERS = ("Thumb", "Index", "Middle", "Ring", "Pinky")


def fk(rot: np.ndarray, root: np.ndarray, rest: np.ndarray = REST, parents: np.ndarray = PARENTS) -> np.ndarray:
    """[T,J,3] positions from world rotations [T,J,3,3] and root positions [T,3]."""
    pos = np.zeros((len(rot), len(parents), 3))
    for j, p in enumerate(parents):
        pos[:, j] = root if p < 0 else pos[:, p] + rot[:, p] @ (rest[j] - rest[p])
    return pos


def quats(rot: np.ndarray) -> np.ndarray:
    """[T,J,4] quaternions from matrices, same hemisphere frame to frame."""
    t, j = rot.shape[:2]
    q = Rotation.from_matrix(rot.reshape(-1, 3, 3)).as_quat().reshape(t, j, 4)
    for f in range(1, t):
        q[f][(q[f] * q[f - 1]).sum(1) < 0] *= -1
    return q


def matrices(quat: np.ndarray) -> np.ndarray:
    """[..,3,3] matrices from quaternions."""
    return Rotation.from_quat(quat.reshape(-1, 4)).as_matrix().reshape(*quat.shape[:-1], 3, 3)
