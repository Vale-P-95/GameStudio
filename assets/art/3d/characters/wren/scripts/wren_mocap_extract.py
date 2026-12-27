"""Cut one gait cycle out of CMU motion capture trials into wren_mocap_gaits.json.

Source: mocap.cs.cmu.edu, BVH conversion by B. Hahne (github.com/una-dinosauria/cmu-mocap),
free for research and commercial use. The database was created with funding from NSF EIA-0196217.

Usage: python wren_mocap_extract.py <folder holding the .bvh trials of CYCLES and SHOTS>
Axes of the output are Wren's: x left, y up, z forward; lengths are in leg lengths.
"""

import json
import os
import sys

import numpy as np

# clip name: trial, first and last frame of the cycle (left foot strike to the next one)
CYCLES = {"walk": ("07_01", 185, 311), "jog": ("35_17", 27, 115), "sprint": ("127_06", 63, 140)}
FRAMES = 40
# One-off moves: trial, first and last frame. Wren's controller moves the body, so these stay on
# the spot; "lift" also takes out the rise of the jump.
SHOTS = {
    "stop": ("127_20", 92, 140, False),
    "roll": ("127_23", 75, 190, False),
    # One standing forward jump: load and push with the arms swinging up, the flight,
    # and the absorbed landing.
    "jump_start": ("13_11", 212, 262, True),
    "jump_air": ("13_11", 258, 286, True),
    "jump_land": ("13_11", 282, 356, True),
    # A jump taken at a run, one take: push off one leg, split flight, landing that runs on.
    "run_jump_start": ("49_05", 42, 80, True),
    "run_jump": ("49_05", 80, 108, True),
    "run_land": ("49_05", 108, 160, True),
    # Standing at ease, the hands low.
    "stand": ("137_28", 1450, 1930, False),
}
# Trials that wander on the spot: their heading comes from the hips.
FACE_HIPS = ("137_28",)
JOINTS = ("LeftUpLeg", "LeftLeg", "LeftFoot", "LeftToeBase", "RightUpLeg", "RightLeg", "RightFoot",
          "RightToeBase", "LeftArm", "LeftForeArm", "LeftHand", "RightArm", "RightForeArm", "RightHand")
TURNS = ("Hips", "Spine1", "Head")


def load(path):
    """Joint names, world positions and world rotations of every motion frame."""
    lines = open(path).read().split("\n")
    names, parent, offset, channels, stack = [], [], [], [], []
    last = None
    i = 0
    while lines[i].strip() != "MOTION":
        t = lines[i].split()
        if t and t[0] in ("ROOT", "JOINT", "End"):
            names.append(names[last] + "_end" if t[0] == "End" else t[1])
            parent.append(stack[-1] if stack else -1)
            offset.append(None)
            channels.append([])
            last = len(names) - 1
        elif t and t[0] == "{":
            stack.append(last)
        elif t and t[0] == "}":
            stack.pop()
            last = stack[-1] if stack else None
        elif t and t[0] == "OFFSET":
            offset[stack[-1]] = np.array(t[1:4], float)
        elif t and t[0] == "CHANNELS":
            channels[stack[-1]] = t[2:]
        i += 1
    count = int(lines[i + 1].split()[-1])
    data = np.array([row.split() for row in lines[i + 3 : i + 3 + count] if row], float)
    pos = np.zeros((len(data), len(names), 3))
    rot = np.zeros((len(data), len(names), 3, 3))
    column = 0
    for j in range(len(names)):
        move = np.repeat(offset[j][None], len(data), 0)
        spin = np.repeat(np.eye(3)[None], len(data), 0)
        for channel in channels[j]:
            v = data[:, column]
            column += 1
            axis = "XYZ".index(channel[0])
            if channel.endswith("position"):
                move[:, axis] = v
                continue
            c, s = np.cos(np.radians(v)), np.sin(np.radians(v))
            a, b = (axis + 1) % 3, (axis + 2) % 3
            m = np.zeros((len(data), 3, 3))
            m[:, axis, axis] = 1.0
            m[:, a, a] = m[:, b, b] = c
            m[:, b, a] = s
            m[:, a, b] = -s
            spin = spin @ m
        p = parent[j]
        if p < 0:
            pos[:, j], rot[:, j] = move, spin
        else:
            pos[:, j] = pos[:, p] + np.einsum("nij,nj->ni", rot[:, p], move)
            rot[:, j] = rot[:, p] @ spin
    return names, pos, rot


def cycle(folder, trial, first, last, shot=False, lift=False):
    names, pos, rot = load(os.path.join(folder, trial + ".bvh"))
    pos, rot = pos[1:], rot[1:]  # the first frame is the T pose
    joint = {n: pos[:, i] for i, n in enumerate(names)}
    hips = joint["Hips"]
    # A one-off move may end where it began: take the heading from the whole trial.
    travel = hips[-1] - hips[0] if shot else hips[last] - hips[first]
    travel[1] = 0.0
    if shot and (np.linalg.norm(travel) < 20.0 or trial in FACE_HIPS):
        # Jumping on the spot: face where the hips face.
        travel = np.cross(joint["LeftUpLeg"][first] - joint["RightUpLeg"][first], (0.0, 1.0, 0.0))
    forward = travel / np.linalg.norm(travel)
    up = np.array([0.0, 1.0, 0.0])
    axes = np.stack((np.cross(up, forward), up, forward))  # world -> character
    leg = np.median(
        np.linalg.norm(joint["LeftLeg"] - joint["LeftUpLeg"], axis=1)
        + np.linalg.norm(joint["LeftFoot"] - joint["LeftLeg"], axis=1)
    )
    ankles = np.stack((joint["LeftFoot"][:, 1], joint["RightFoot"][:, 1]))
    floor = np.percentile(ankles[:, first:last].min(axis=0), 10)
    if shot:
        floor = np.percentile(ankles.min(axis=0), 10)
    count = round((last - first) / 2) if shot else FRAMES  # 60 frames a second
    at = np.linspace(first, last, count + 1)

    def sample(v):
        flat = v.reshape(len(v), -1)
        frames = np.arange(len(v))
        return np.stack([np.interp(at, frames, c) for c in flat.T], 1).reshape((len(at),) + v.shape[1:])

    # The clip is in place: the root runs on at the cycle's mean speed.
    if shot:
        origin = sample(hips)
    else:
        origin = hips[first] + np.linspace(0.0, 1.0, count + 1)[:, None] * travel
    origin[:, 1] = floor
    out = {}
    for n in ("Hips",) + JOINTS:
        out[n] = ((sample(joint[n]) - origin) @ axes.T) / leg
    centre = out["Hips"][:, 0].mean()
    for v in out.values():
        v[:, 0] -= centre
    if lift:
        # Off the ground the hips stay at standing height: the body's rise is the game's.
        standing = np.median((hips[:60, 1] - floor) / leg)
        low = np.minimum(out["LeftFoot"][:, 1], out["RightFoot"][:, 1])
        rise = np.where(low > 0.06, np.maximum(out["Hips"][:, 1] - standing, 0.0), 0.0)
        for v in out.values():
            v[:, 1] -= rise
    for n in TURNS:
        m = sample(rot[:, names.index(n)])
        u, _, vt = np.linalg.svd(m)
        # The T pose faces +z, so the turn from it only loses the trial's heading.
        out[n + "_turn"] = axes @ (u @ vt)
    seconds = (last - first) / 120.0
    return {"seconds": seconds, **{n: np.round(v, 4).tolist() for n, v in out.items()}}


if __name__ == "__main__":
    data = {name: cycle(sys.argv[1], *span) for name, span in CYCLES.items()}
    for name, (trial, first, last, lift) in SHOTS.items():
        data[name] = cycle(sys.argv[1], trial, first, last, True, lift)
    target = os.path.join(os.path.dirname(os.path.abspath(__file__)), "wren_mocap_gaits.json")
    json.dump(data, open(target, "w"), separators=(",", ":"))
    print(target, os.path.getsize(target))
