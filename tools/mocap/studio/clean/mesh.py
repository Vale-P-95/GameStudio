"""The feet of the skinned mesh: where the boot really is, not where the bones say.

A boot reaches further than the heel and ball bones (Wren: 2 cm behind, 7 cm ahead), so a
pitched foot can sink centimetres while every bone point reads 0. Takes made on a .glb
(``meta["skeleton"]``) are checked and cleaned on the vertices; other takes keep the bone soles.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np

from ..motion import Motion
from ..retarget import gltf
from . import rig

REPO = Path(__file__).resolve().parents[4]
WEIGHT = 0.5  # share of a vertex's weight on the foot and toe bones for it to be "foot"
SOLE = 0.02  # m above the lowest rest vertex that still counts as sole


class Foot:
    """Vertices of one foot: rest positions [V,3], joints of the take [V,4] and weights [V,4]."""

    def __init__(self, verts, joints, weights, rest_pos, own):
        self.verts, self.joints, self.weights, self.rest_pos = verts, joints, weights, rest_pos
        self.own = own  # the foot and toe joints

    def skin(self, D, pos):
        """[T,V,3] world positions from the joints' rotations-from-rest D [T,J,3,3] and positions."""
        out = np.zeros((len(pos), len(self.verts), 3))
        for k in range(self.joints.shape[1]):
            j = self.joints[:, k]
            local = self.verts - self.rest_pos[j]
            out += self.weights[:, k, None] * (pos[:, j] + np.einsum("tvab,vb->tva", D[:, j], local, optimize=True))
        return out

    def sole_points(self, cell=0.03):
        """[(joint, offset)] a few sole vertices (the lowest of each cell), each on the foot or toe
        joint that carries most of it (never the shin: the sole turns with the foot)."""
        low = np.flatnonzero(self.verts[:, 1] < self.verts[:, 1].min() + SOLE)
        best = {}
        for v in low:
            key = tuple(np.floor(self.verts[v, [0, 2]] / cell).astype(int))
            if key not in best or self.verts[v, 1] < self.verts[best[key], 1]:
                best[key] = v
        # the toe and heel tips are what digs in when the foot pitches
        chosen = set(best.values()) | {low[self.verts[low, 2].argmax()], low[self.verts[low, 2].argmin()]}
        out = []
        for v in sorted(chosen):
            j = int(self.joints[v, np.where(np.isin(self.joints[v], self.own), self.weights[v], -1).argmax()])
            point = self.verts[v].copy()
            point[1] = max(point[1], 0.0)  # the ground at rest is y = 0
            out.append((j, point - self.rest_pos[j]))
        return out


def _primitives(take: Motion, skeleton):
    """(rest positions [V,3], joints of the take [V,4], weights [V,4]) of every skinned primitive;
    nothing when there is no mesh to read. Weights on joints the take lacks are zeroed."""
    skeleton = skeleton or take.meta.get("skeleton")
    if not skeleton:
        return
    path = Path(skeleton) if Path(skeleton).is_file() else REPO / skeleton
    try:
        doc, blob = gltf.read(str(path))
    except (OSError, ValueError):
        return
    world, index = gltf.rest_world(doc), {n: i for i, n in enumerate(take.names)}
    for node in doc["nodes"]:
        if "mesh" not in node or "skin" not in node:
            continue
        skin = doc["skins"][node["skin"]]
        to_take = np.array([index.get(doc["nodes"][j].get("name"), -1) for j in skin["joints"]])
        if "inverseBindMatrices" in skin:
            bind = gltf.accessor(doc, blob, skin["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1)
        else:
            bind = np.tile(np.eye(4), (len(to_take), 1, 1))
        rest = np.stack([world[j] @ bind[k] for k, j in enumerate(skin["joints"])])
        for prim in doc["meshes"][node["mesh"]]["primitives"]:
            attr = prim["attributes"]
            if "JOINTS_0" not in attr:
                continue
            verts = gltf.accessor(doc, blob, attr["POSITION"])
            joints = gltf.accessor(doc, blob, attr["JOINTS_0"]).astype(int)
            weights = gltf.accessor(doc, blob, attr["WEIGHTS_0"])
            weights = np.where(to_take[joints] >= 0, weights, 0.0)
            total = np.maximum(weights.sum(1, keepdims=True), 1e-9)
            m = np.einsum("vk,vkab->vab", weights / total, rest[joints])
            v = np.einsum("vab,vb->va", m[:, :3, :3], verts) + m[:, :3, 3]
            yield v, np.maximum(to_take[joints], 0), weights


def _foot_joints(roles: rig.Roles, side: str):
    return [roles.ids[f"{side}_{r}"] for r in ("foot", "toe", "toe_end") if f"{side}_{r}" in roles]


def load(take: Motion, roles: rig.Roles, skeleton=None):
    """[left Foot, right Foot] of the take's skinned mesh, or None when there is none to read."""
    found, owns = [[], []], [_foot_joints(roles, s) for s in rig.SIDES]
    for verts, joints, weights in _primitives(take, skeleton):
        for s in range(2):
            part = (weights * np.isin(joints, owns[s])).sum(1) >= WEIGHT
            if part.any():
                w = weights[part] / weights[part].sum(1, keepdims=True)
                found[s].append((verts[part], joints[part], w))
    if not all(found):
        return None
    feet = [Foot(*(np.concatenate([p[k] for p in parts]) for k in range(3)), take.rest_pos, own)
            for parts, own in zip(found, owns)]
    # a mesh that is not standing on the rest skeleton's ground belongs to something else
    if any(abs(f.verts[:, 1].min()) > 0.05 for f in feet):
        return None
    return feet


def body_depth(take: Motion, roles: rig.Roles, skeleton=None, chunk=4000):
    """([T] metres the skinned mesh without the boots is under y = 0, [T] joint of that vertex),
    or None without a mesh. What is under the ground already at rest does not count."""
    if load(take, roles, skeleton) is None:
        return None
    boots = _foot_joints(roles, "l") + _foot_joints(roles, "r")
    D = rig.matrices(take.rot)
    depth, joint = np.zeros(take.frames), np.zeros(take.frames, int)
    for verts, joints, weights in _primitives(take, skeleton):
        total = weights.sum(1)
        keep = np.flatnonzero((total >= WEIGHT) & ((weights * np.isin(joints, boots)).sum(1) < WEIGHT))
        for start in range(0, len(keep), chunk):
            v = keep[start:start + chunk]
            part = Foot(verts[v], joints[v], weights[v] / total[v, None], take.rest_pos, [])
            under = np.minimum(part.verts[:, 1], 0.0) - part.skin(D, take.pos)[..., 1]
            worst = under.argmax(1)
            here = under[np.arange(take.frames), worst]
            deeper = here > depth
            depth[deeper] = here[deeper]
            joint[deeper] = joints[v][worst, weights[v].argmax(1)[worst]][deeper]
    return depth, joint


def soles(take: Motion, roles: rig.Roles, skeleton=None):
    """[left points, right points] as rig.soles gives them: from the mesh when there is one."""
    mesh = load(take, roles, skeleton)
    if mesh is None:
        return [rig.soles(take, roles, s) for s in rig.SIDES]
    return [f.sole_points() for f in mesh]


def lowest(take: Motion, roles: rig.Roles, skeleton=None):
    """[T,2] height of the lowest skinned vertex of each foot, or None without a mesh."""
    mesh = load(take, roles, skeleton)
    if mesh is None:
        return None
    D = rig.matrices(take.rot)
    return np.stack([f.skin(D, take.pos)[..., 1].min(1) for f in mesh], axis=1)
