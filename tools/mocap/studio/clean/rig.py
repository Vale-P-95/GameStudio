"""Joint roles, the local-pose form of a Motion, forward kinematics and the soles.

A Motion holds world rotations from rest. The cleanup works on the *local* form:
``Q[t,j] = D[parent]^-1 D[j]`` and ``off[t,j] = D[parent]^-1 (pos[j] - pos[parent])``.
It is exact for any skeleton (stretch and translated bones included), so what the
cleanup does not touch comes back identical.
"""
from __future__ import annotations

import json

import numpy as np
from scipy.spatial.transform import Rotation

from ..motion import Motion

SIDES = ("l", "r")


def _preset(pelvis, chest, neck, head, side_names, sides):
    out = {"pelvis": pelvis, "chest": chest, "neck": neck, "head": head}
    for s, tag in zip(SIDES, sides):
        for role, pattern in side_names.items():
            out[f"{s}_{role}"] = pattern.format(tag)
    return out


PRESETS = {
    "soma": _preset("Hips", "Chest", "Neck1", "Head",
                    {"shoulder": "{}Shoulder", "upper_arm": "{}Arm", "forearm": "{}ForeArm", "hand": "{}Hand",
                     "palm": "{}HandMiddle1", "thigh": "{}Leg", "shin": "{}Shin", "foot": "{}Foot",
                     "toe": "{}ToeBase", "toe_end": "{}ToeEnd"}, ("Left", "Right")),
    "wren": _preset("DEF-hips", "DEF-spine.003", "DEF-neck", "DEF-head",
                    {"shoulder": "DEF-shoulder.{}", "upper_arm": "DEF-upper_arm.{}", "forearm": "DEF-forearm.{}",
                     "hand": "DEF-hand.{}", "palm": "DEF-f_middle.01.{}", "thigh": "DEF-thigh.{}",
                     "shin": "DEF-shin.{}", "foot": "DEF-foot.{}", "toe": "DEF-toe.{}",
                     "toe_end": "DEF-toe_end.{}"}, ("L", "R")),
}
REQUIRED = ["pelvis"] + [f"{s}_{r}" for s in SIDES for r in ("thigh", "shin", "foot", "toe")]
MINOR = ("Thumb", "Index", "Middle", "Ring", "Pinky", "thumb", "f_", "Eye", "Jaw", "ToeEnd", "HeadEnd")


class Roles:
    """Role -> joint index. Built from a preset (auto-detected) or a JSON file {role: joint name}."""

    def __init__(self, take: Motion, mapping=None):
        if isinstance(mapping, str) and mapping in PRESETS:
            table = PRESETS[mapping]
        elif isinstance(mapping, str):
            with open(mapping, encoding="utf-8") as handle:
                table = json.load(handle)
        elif mapping:
            table = mapping
        else:
            table = max(PRESETS.values(), key=lambda p: sum(n in take.names for n in p.values()))
        self.ids = {role: take.names.index(n) for role, n in table.items() if n in take.names}
        missing = [r for r in REQUIRED if r not in self.ids]
        if missing:
            raise ValueError(f"name map lacks {missing}; pass --map with a JSON role:joint file")

    def __getitem__(self, role):
        return self.ids[role]

    def __contains__(self, role):
        return role in self.ids

    def major(self, take: Motion):
        """Joints that carry the pose (no fingers, eyes, jaw or end markers)."""
        return [i for i, n in enumerate(take.names) if not any(m in n for m in MINOR)]


def order(parents):
    """Joint indices with every parent before its children."""
    out, seen = [], set()

    def add(j):
        if j in seen:
            return
        if parents[j] >= 0:
            add(int(parents[j]))
        seen.add(j)
        out.append(j)

    for j in range(len(parents)):
        add(j)
    return out


def descendants(parents, j):
    """All joints below j."""
    out = set()
    for k in order(parents):
        if parents[k] == j or int(parents[k]) in out:
            out.add(k)
    return out


def matrices(quats):
    """[...,4] quaternions -> [...,3,3]."""
    q = np.asarray(quats)
    return Rotation.from_quat(q.reshape(-1, 4)).as_matrix().reshape(q.shape[:-1] + (3, 3))


def continuous(q):
    """Flip signs so that consecutive quaternions [T,...,4] share a hemisphere."""
    q = q.copy()
    for t in range(1, len(q)):
        flip = (q[t] * q[t - 1]).sum(-1) < 0
        q[t] = np.where(flip[..., None], -q[t], q[t])
    return q


def quats(mats):
    """[T,J,3,3] -> continuous quaternions [T,J,4]."""
    return continuous(Rotation.from_matrix(mats.reshape(-1, 3, 3)).as_quat().reshape(mats.shape[:-2] + (4,)))


def angle_between(qa, qb):
    """Angle in degrees between two quaternion arrays."""
    return np.degrees(2 * np.arccos(np.clip(np.abs((qa * qb).sum(-1)), 0, 1)))


def to_local(take: Motion):
    """(Q [T,J,4], off [T,J,3]); for a root, off is its world position."""
    D = matrices(take.rot)
    Q = D.copy()
    off = take.pos.copy()
    for j, p in enumerate(take.parents):
        if p >= 0:
            inv = D[:, p].transpose(0, 2, 1)
            Q[:, j] = inv @ D[:, j]
            off[:, j] = np.einsum("tab,tb->ta", inv, take.pos[:, j] - take.pos[:, p])
    return quats(Q), off


def fk(parents, Q, off):
    """Local form -> (world matrices D [T,J,3,3], positions [T,J,3])."""
    L = matrices(Q)
    D, pos = L.copy(), off.copy()
    for j in order(parents):
        p = parents[j]
        if p >= 0:
            D[:, j] = D[:, p] @ L[:, j]
            pos[:, j] = pos[:, p] + np.einsum("tab,tb->ta", D[:, p], off[:, j])
    return D, pos


def soles(take: Motion, roles: Roles, side: str):
    """Sole points of one foot as (joint, offset from the joint at rest): heel, ball and, when the
    rig has a toe-end joint, the toe tip (a guessed tip would invent ground penetrations).

    The ground at rest is y = 0; the heel sits 5 cm behind the ankle.
    """
    foot, toe = roles[f"{side}_foot"], roles[f"{side}_toe"]
    rest = take.rest_pos
    heel = np.array([rest[foot, 0], 0.0, rest[foot, 2] - 0.05])
    ball = np.array([rest[toe, 0], 0.0, rest[toe, 2]])
    out = [(foot, heel - rest[foot]), (foot, ball - rest[foot])]
    end = roles.ids.get(f"{side}_toe_end")
    if end is not None:
        out.append((toe, np.array([rest[end, 0], 0.0, rest[end, 2]]) - rest[toe]))
    return out


def sole_positions(D, pos, points):
    """[T,points,3] world positions of the sole points."""
    return np.stack([pos[:, j] + D[:, j] @ offset for j, offset in points], axis=1)


def spans(mask):
    """[(first, last)] of the True runs of a 1-D mask."""
    edges = np.flatnonzero(np.diff(np.r_[0, np.asarray(mask, int), 0]))
    return [(int(a), int(b) - 1) for a, b in zip(edges[::2], edges[1::2])]


def load_kp2d(path, take: Motion, roles: "Roles" = None):
    """(pixels [T,J,2], visibility [T,J], size) of a reader file, columns in the order of the take.

    The file uses the captured skeleton's joint names; a take on another rig is matched by role.
    Joints the file does not cover come back as NaN with visibility NaN.
    """
    with np.load(path, allow_pickle=False) as d:
        kp, vis, size = d["kp"].astype(float), d["vis"].astype(float), d["size"]
        names = [str(n) for n in d["names"]] if "names" in d.files else None
    if names is None:
        if take.meta.get("stage") != "rig" and kp.shape[1] == len(take.names):
            names = take.names
        else:
            from ..read.skeleton import NAMES as names
            names = list(names)
    out_kp = np.full((len(kp), len(take.names), 2), np.nan)
    out_vis = np.full((len(kp), len(take.names)), np.nan)
    for k, name in enumerate(names):
        j = take.names.index(name) if name in take.names else None
        if j is None and roles is not None:
            role = next((r for r, n in PRESETS["soma"].items() if n == name), None)
            j = roles.ids.get(role)
        if j is not None:
            out_kp[:, j], out_vis[:, j] = kp[:, k], vis[:, k]
    return out_kp, out_vis, size
