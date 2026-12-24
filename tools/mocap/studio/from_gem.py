"""GEM-X take (tools/mocap/extract.py npz) -> studio motion file.

python -m tools.mocap.studio.from_gem take.npz out.npz [video.mp4]
"""
import sys

import numpy as np
from scipy.spatial.transform import Rotation

from .motion import Motion

PARENT_OF = {"Hips": None, "Spine1": "Hips", "Spine2": "Spine1", "Chest": "Spine2", "Neck1": "Chest",
             "Neck2": "Neck1", "Head": "Neck2", "HeadEnd": "Head", "Jaw": "Head", "LeftEye": "Head",
             "RightEye": "Head"}
for side in ("Left", "Right"):
    PARENT_OF.update({f"{side}Shoulder": "Chest", f"{side}Arm": f"{side}Shoulder",
                      f"{side}ForeArm": f"{side}Arm", f"{side}Hand": f"{side}ForeArm",
                      f"{side}Leg": "Hips", f"{side}Shin": f"{side}Leg", f"{side}Foot": f"{side}Shin",
                      f"{side}ToeBase": f"{side}Foot", f"{side}ToeEnd": f"{side}ToeBase"})
    for finger in ("Thumb", "Index", "Middle", "Ring", "Pinky"):
        previous = f"{side}Hand"
        for part in ("1", "2", "3", "4", "End"):
            if finger == "Thumb" and part == "4":
                continue
            PARENT_OF[f"{side}Hand{finger}{part}"] = previous
            previous = f"{side}Hand{finger}{part}"


def convert(path: str, video: str = "") -> Motion:
    """Camera-space GEM result to the studio space: Y up, pelvis facing +Z on average."""
    d = np.load(path, allow_pickle=False)
    names = [str(n) for n in d["names"]][1:]  # transforms carry a Root, positions do not
    missing = [n for n in names if n not in PARENT_OF]
    if missing:
        raise ValueError(f"unknown joints: {missing}")
    parents = np.array([names.index(PARENT_OF[n]) if PARENT_OF[n] else -1 for n in names])

    def orthonormal(m):
        u, _, vt = np.linalg.svd(m)
        return u @ vt

    rest = orthonormal(d["rest_T"][1:, :3, :3])
    world = orthonormal(d["cam_T"][:, 1:, :3, :3])
    flip = np.diag([1.0, -1.0, -1.0])  # OpenCV camera (y down, z away) -> y up
    hips = names.index("Hips")
    face = (flip @ world[:, hips] @ rest[hips].T @ [0, 0, 1]).mean(0)
    yaw = Rotation.from_euler("y", -np.arctan2(face[0], face[2])).as_matrix()
    turn = yaw @ flip
    delta = turn @ world @ rest.transpose(0, 2, 1)
    t, j = world.shape[:2]
    rot = Rotation.from_matrix(delta.reshape(-1, 3, 3)).as_quat().reshape(t, j, 4)
    for f in range(1, t):  # same hemisphere frame to frame
        rot[f][(rot[f] * rot[f - 1]).sum(1) < 0] *= -1
    pos = d["cam_P"] @ turn.T
    feet = [names.index(f"{s}{p}") for s in ("Left", "Right") for p in ("ToeBase", "ToeEnd")]
    floor = np.percentile(pos[:, feet, 1].min(1), 5)
    start = pos[0, hips] * [1, 0, 1]
    pos = pos - start - [0, floor, 0]
    rest_pos = d["rest_P"] - [0, d["rest_P"][:, 1].min(), 0]
    toes = [names.index("LeftToeBase"), names.index("RightToeBase")]
    speed = np.linalg.norm(np.diff(pos[:, toes], axis=0, prepend=pos[:1, toes]), axis=2) * 30
    contacts = np.zeros((t, 4), bool)
    contacts[:, :2] = (speed < 0.5) & (pos[:, toes, 1] < 0.09)
    take = Motion(30.0, names, parents, rest_pos, pos, rot, np.ones((t, j)), contacts,
                  meta={"stage": "capture", "source": video, "from": "gem-x",
                        "note": "conf is 1 everywhere: GEM does not say what it guessed"})
    take.validate()
    return take


if __name__ == "__main__":
    convert(sys.argv[1], sys.argv[3] if len(sys.argv) > 3 else "").save(sys.argv[2])
