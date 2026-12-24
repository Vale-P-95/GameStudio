"""Body volumes measured from the mesh, and gentle fixes against them.

Every part is a capsule with an elliptical section (side to side, front to back) read from the
skinned mesh at rest. On a rig take: arms and hands are pushed out of torso, head and legs
(a gripping hand stays put, only its elbow swings), and whatever goes under the ground is
lifted back: hands by the arm, anything else by raising the whole body.
"""
from __future__ import annotations

from dataclasses import dataclass, replace

import numpy as np
from scipy.ndimage import gaussian_filter1d, maximum_filter1d
from scipy.spatial.transform import Rotation

from ..clean import rig as kin
from ..motion import Motion
from . import gltf
from .constraints import points_array, points_json
from .mathutil import rate_limit
from .rig import SIDES, Rig
from .solve import FORWARD, perp, shortest_arc as shortest, unit

# part: (from role, to role, how far past "to" as a share of the segment)
SEGMENTS = {"pelvis": ("hips", "waist", 0.0), "chest": ("waist", "neck_base", 0.0), "head": ("head", "crown", 0.0)}
for _s in SIDES:
    SEGMENTS.update({f"thigh.{_s}": (f"thigh.{_s}", f"shin.{_s}", 0.0), f"shin.{_s}": (f"shin.{_s}", f"foot.{_s}", 0.0),
                     f"upper_arm.{_s}": (f"upper_arm.{_s}", f"forearm.{_s}", 0.0),
                     f"forearm.{_s}": (f"forearm.{_s}", f"hand.{_s}", 0.0),
                     f"hand.{_s}": (f"hand.{_s}", f"knuckle.{_s}", 0.8)})
TARGETS = ["pelvis", "chest", "head"] + [f"{n}.{s}" for n in ("thigh", "shin") for s in SIDES]
# most a correction may add from one frame to the next: arm joints, wrist offset, body lift
STEP_DEG, STEP_PUSH, STEP_LIFT = 12.0, 0.025, 0.035
FALLBACK = {"pelvis": (0.085, 0.065), "chest": (0.09, 0.068), "head": (0.065, 0.07), "thigh": (0.047, 0.047),
            "shin": (0.034, 0.034), "upper_arm": (0.028, 0.028), "forearm": (0.022, 0.022),
            "hand": (0.022, 0.014)}  # shares of the body height, for skeletons without a mesh


@dataclass
class Capsule:
    """One part: segment a-b (rest, world), section axes and radii, the joint that carries it."""

    joint: int  # its rotation turns the section
    start: int  # joint the segment starts at
    a: np.ndarray  # rest offset from `start`
    b: np.ndarray
    axis: np.ndarray
    side: np.ndarray
    front: np.ndarray
    rx: float
    rz: float

    @property
    def length(self) -> float:
        return float(np.linalg.norm(self.b - self.a))

    def place(self, D: np.ndarray, pos: np.ndarray):
        """World (a, frame[axis, side, front]) for every frame."""
        R = D[:, self.joint]
        return pos[:, self.start] + R @ self.a, R @ np.stack([self.axis, self.side, self.front], 1)


def _children(parents, j):
    return [k for k, p in enumerate(parents) if p == j]


def _points(rig: Rig) -> dict:
    """Rest ends of the segments: name -> (joint index it sticks to, rest position)."""
    r, ro = rig.rest_pos, rig.roles
    out = {n: (j, r[j]) for n, j in ro.items() if j >= 0}
    waist = rig.spine[len(rig.spine) // 2] if rig.spine else ro["hips"]
    neck = rig.neck[0] if rig.neck else ro["head"]
    out["waist"], out["neck_base"] = (waist, r[waist]), (neck, r[neck])
    height = np.ptp(r[:, 1])
    out["crown"] = (ro["head"], r[ro["head"]] + [0, 0.11 * height, 0])
    for s in SIDES:
        if f"knuckle.{s}" not in out:
            h, f = ro[f"hand.{s}"], ro[f"forearm.{s}"]
            out[f"knuckle.{s}"] = (h, r[h] + 0.35 * (r[h] - r[f]))
    return out


def _owners(rig: Rig) -> dict:
    """Joint -> part that its mesh vertices belong to (cloth, tails and the like: none)."""
    ro = rig.roles
    out = {}
    waist_from = len(rig.spine) // 2
    for j in [ro["hips"], *rig.spine[:waist_from]]:
        out[j] = "pelvis"
    for j in rig.spine[waist_from:]:
        out[j] = "chest"
    out[ro["head"]] = "head"
    for j in rig.neck:
        out[j] = "head"
    for s in SIDES:
        for part in ("thigh", "shin", "upper_arm", "forearm", "hand"):
            out[ro[f"{part}.{s}"]] = f"{part}.{s}"
        stack = [ro[f"hand.{s}"]]
        while stack:
            for k in _children(rig.parents, stack.pop()):
                out[k] = f"hand.{s}"
                stack.append(k)
    return out


def skinned_vertices(rig: Rig):
    """(positions at rest, dominant rig joint) of every skinned vertex, or (None, None)."""
    doc, blob = gltf.read(rig.path)
    world = gltf.rest_world(doc)
    node_of = {n: j for j, n in enumerate(rig.nodes)}
    points, joints = [], []
    for node in doc["nodes"]:
        if "mesh" not in node or "skin" not in node:
            continue
        skin = doc["skins"][node["skin"]]
        if "inverseBindMatrices" in skin:
            ibm = gltf.accessor(doc, blob, skin["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1)
        else:
            ibm = np.tile(np.eye(4), (len(skin["joints"]), 1, 1))
        mats = np.array([world[n] for n in skin["joints"]]) @ ibm
        for prim in doc["meshes"][node["mesh"]]["primitives"]:
            attr = prim["attributes"]
            if "JOINTS_0" not in attr:
                continue
            v = gltf.accessor(doc, blob, attr["POSITION"])
            j = gltf.accessor(doc, blob, attr["JOINTS_0"]).astype(int)
            w = gltf.accessor(doc, blob, attr["WEIGHTS_0"])
            w = w / np.maximum(w.sum(1, keepdims=True), 1e-9)
            m = (mats[j] * w[..., None, None]).sum(1)
            points.append(np.einsum("nij,nj->ni", m[:, :3, :3], v) + m[:, :3, 3])
            main = j[np.arange(len(j)), w.argmax(1)]
            joints.append(np.array([node_of.get(skin["joints"][k], -1) for k in main]))
    if not points:
        return None, None
    return np.concatenate(points), np.concatenate(joints)


def capsules(rig: Rig, percentile: float = 60.0) -> dict:
    """Part name -> Capsule, radii from the mesh (from proportions when there is none)."""
    ends, owners = _points(rig), _owners(rig)
    points, joints = skinned_vertices(rig)
    height = np.ptp(rig.rest_pos[:, 1])
    part_of = None if points is None else np.array([owners.get(int(j), "") for j in joints])
    out = {}
    for name, (first, last, past) in SEGMENTS.items():
        start, a = ends[first]
        b = ends[last][1]
        b = b + (b - a) * past
        axis = unit(b - a)
        side = perp(np.array([1.0, 0, 0]), axis)
        if np.linalg.norm(side) < 0.3:  # arms held out along X
            side = perp(np.array([0.0, 1.0, 0]), axis)
        side = unit(side)
        front = unit(np.cross(axis, side))
        joint = {"pelvis": rig.roles["hips"], "chest": rig.spine[-1] if rig.spine else rig.roles["hips"]}.get(name, start)
        rx, rz = (v * height for v in FALLBACK[name.split(".")[0]])
        if part_of is not None:
            v = points[part_of == name] - a
            along = v @ axis
            v = v[(along >= 0) & (along <= np.linalg.norm(b - a))]
            if len(v) >= 20:
                rx = float(np.percentile(np.abs(v @ side), percentile))
                rz = float(np.percentile(np.abs(v @ front), percentile))
        out[name] = Capsule(joint, start, a - rig.rest_pos[start], b - rig.rest_pos[start], axis, side, front, rx, rz)
    return out


def radius(cap: Capsule, local: np.ndarray) -> np.ndarray:
    """Radius of the capsule in the directions of `local` [...,3] (axis, side, front)."""
    k = np.sqrt((local[..., 0] / min(cap.rx, cap.rz)) ** 2 + (local[..., 1] / cap.rx) ** 2
                + (local[..., 2] / cap.rz) ** 2)
    return np.linalg.norm(local, axis=-1) / np.maximum(k, 1e-9)


def penetration(cap: Capsule, a: np.ndarray, F: np.ndarray, p: np.ndarray, r: float):
    """(depth [T], outward direction [T,3]) of spheres of radius r at p [T,3] inside a capsule."""
    local = np.einsum("tij,ti->tj", F, p - a)
    out = local.copy()
    out[:, 0] -= np.clip(local[:, 0], 0, cap.length)
    dist = np.linalg.norm(out, axis=1)
    centre = dist < 1e-6
    out[centre] = [0, 0, 1]
    depth = np.where(centre, radius(cap, out) + r, radius(cap, out) + r - dist)
    return depth, np.einsum("tij,tj->ti", F, unit(out))


def lowest(cap: Capsule, D: np.ndarray, pos: np.ndarray, upto: float = 1.0) -> np.ndarray:
    """[T] height of the lowest point of a capsule."""
    a, F = cap.place(D, pos)
    down = np.einsum("tij,i->tj", F, np.array([0.0, -1.0, 0]))  # world down in capsule axes
    across = down.copy()
    across[:, 0] = 0
    r = np.where(np.linalg.norm(across, axis=1) > 1e-6, radius(cap, across), min(cap.rx, cap.rz))
    b = a + F[:, :, 0] * cap.length * upto
    return np.minimum(a[:, 1], b[:, 1]) - r


class _Take:
    """A take opened for editing: world rotations and positions, rebuilt from local form."""

    def __init__(self, take: Motion, rig: Rig):
        self.take, self.rig = take, rig
        self.D = kin.matrices(take.rot).copy()
        self.pos = take.pos.copy()
        _, self.off = kin.to_local(take)
        self.under = {j: sorted(kin.descendants(take.parents, j)) for j in
                      [rig.roles[f"{n}.{s}"] for n in ("upper_arm", "forearm", "hand") for s in SIDES]}

    def arm(self, side: str, D_new: list):
        """Set upper arm, forearm and hand rotations; fingers and the rest of the arm follow."""
        upper, fore, hand = (self.rig.roles[f"{n}.{side}"] for n in ("upper_arm", "forearm", "hand"))
        new = dict(zip((upper, fore, hand), D_new))
        for j in kin.order(self.take.parents):
            if j in new or j in self.under[upper]:
                p = self.take.parents[j]
                if j not in new:
                    new[j] = new[p] @ self.D[:, p].transpose(0, 2, 1) @ self.D[:, j]
        for j in kin.order(self.take.parents):
            if j in new:
                p = self.take.parents[j]
                self.pos[:, j] = self.pos[:, p] + np.einsum("tab,tb->ta", new.get(p, self.D[:, p]), self.off[:, j])
        for j, D in new.items():
            self.D[:, j] = D

    def reach(self, side: str, wrist: np.ndarray, swivel: np.ndarray, keep_hand: np.ndarray):
        """Arm rotations that put the wrist at `wrist`, elbow turned `swivel` radians about the
        shoulder-wrist line. Where keep_hand the hand keeps its world rotation."""
        upper, fore, hand = (self.rig.roles[f"{n}.{side}"] for n in ("upper_arm", "forearm", "hand"))
        r = self.rig.rest_pos
        a, b = np.linalg.norm(r[fore] - r[upper]), np.linalg.norm(r[hand] - r[fore])
        d1 = unit(r[fore] - r[upper])
        hinge = unit(np.cross(d1, unit(perp(FORWARD, d1))))  # elbow axis at rest (solve.arm_frames)
        flex = np.radians(self.rig.limits["elbow_flex"])
        S, E, W = (self.pos[:, j] for j in (upper, fore, hand))
        D1, D2, D3 = (self.D[:, j] for j in (upper, fore, hand))
        N1, N2, N3 = D1.copy(), D2.copy(), D3.copy()
        for f in range(len(S)):
            if np.linalg.norm(wrist[f] - W[f]) < 1e-5 and abs(swivel[f]) < 1e-5:
                continue
            # flex the elbow on its own hinge to the wanted distance, swing the whole arm there,
            # then turn it about that line: every step is a continuous change of the take's arm
            u0, v0 = unit(E[f] - S[f]), unit(W[f] - E[f])
            n = unit(D1[f] @ hinge)
            now = np.arctan2(np.cross(u0, v0) @ n, u0 @ v0)
            dist = np.linalg.norm(wrist[f] - S[f])
            want = np.arccos(np.clip((dist * dist - a * a - b * b) / (2 * a * b), -1, 1))
            was = np.arccos(np.clip((np.sum((W[f] - S[f]) ** 2) - a * a - b * b) / (2 * a * b), -1, 1))
            theta = np.clip(now + want - was, min(now, 0.0), max(now, flex))
            elbow = Rotation.from_rotvec(n * (theta - now)).as_matrix()
            bent = E[f] - S[f] + elbow @ (W[f] - E[f])
            to = unit(wrist[f] - S[f])
            swing = shortest(unit(bent), to)
            turn = Rotation.from_rotvec(to * swivel[f]).as_matrix() @ swing
            N1[f] = turn @ D1[f]
            N2[f] = turn @ elbow @ D2[f]
            N3[f] = D3[f] if keep_hand[f] else N2[f] @ D2[f].T @ D3[f]
        return [N1, N2, N3]

    def limit(self, side: str, before: list, loop: bool) -> None:
        """Hold the correction (the change from `before`) to STEP_DEG a frame in every arm joint."""
        upper, fore, hand = (self.rig.roles[f"{n}.{side}"] for n in ("upper_arm", "forearm", "hand"))
        above = int(self.take.parents[upper])
        top = self.D[:, above] if above >= 0 else np.tile(np.eye(3), (len(self.pos), 1, 1))
        now = [self.D[:, j] for j in (upper, fore, hand)]
        out, D = [], top
        order = list(range(len(top))) * (2 if loop else 1)
        for new, old, new_parent, old_parent in zip(now, before, [top, *now], [top, *before]):
            free = old_parent.transpose(0, 2, 1) @ old
            delta = new_parent.transpose(0, 2, 1) @ new @ free.transpose(0, 2, 1)
            rate_limit(delta, np.radians(STEP_DEG), order)
            rate_limit(delta, np.radians(STEP_DEG), order[::-1])
            D = D @ delta @ free
            out.append(D)
        self.arm(side, out)

    def motion(self, meta: dict) -> Motion:
        rot = kin.quats(self.D)
        return replace(self.take, pos=self.pos, rot=rot, meta={**self.take.meta, **meta})


def _arm_samples(t: _Take, caps: dict, side: str):
    """Spheres along the forearm and the hand: [(points [T,3], radius)]."""
    out = []
    for part, at in (("forearm", (0.35, 0.6, 0.85)), ("hand", (0.35, 0.7))):
        cap = caps[f"{part}.{side}"]
        a, F = cap.place(t.D, t.pos)
        r = 0.5 * (cap.rx + cap.rz)
        out += [(a + F[:, :, 0] * cap.length * k, r) for k in at]
    return out


def arm_depth(t: _Take, caps: dict, side: str, allowed: float):
    """(worst depth [T] beyond `allowed`, the push that would undo it [T,3])."""
    T = len(t.pos)
    depth, push = np.zeros(T), np.zeros((T, 3))
    for name in TARGETS:
        cap = caps[name]
        a, F = cap.place(t.D, t.pos)
        for p, r in _arm_samples(t, caps, side):
            d, out = penetration(cap, a, F, p, r)
            d = d - allowed
            worse = d > depth
            depth[worse] = d[worse]
            push[worse] = (out * d[:, None])[worse]
    return depth, push


def _envelope(size: np.ndarray, step: float) -> np.ndarray:
    """Smallest curve over `size` [T] that changes by at most `step` a frame."""
    k = np.arange(len(size))
    return np.max(size[None, :] - step * np.abs(k[:, None] - k[None, :]), axis=1)


def _ease(values: np.ndarray, sigma: float = 1.5) -> np.ndarray:
    """[T,3] pushes made continuous: they ramp in and out, and where neighbouring frames ask for
    opposite ways the push fades instead of flipping."""
    size = np.linalg.norm(values, axis=1)
    env = _envelope(size, STEP_PUSH)
    env = np.maximum(gaussian_filter1d(env, sigma, mode="nearest"), env)
    direction = gaussian_filter1d(values, 2 * sigma, axis=0, mode="nearest")
    agree = np.linalg.norm(direction, axis=1) / np.maximum(gaussian_filter1d(size, 2 * sigma, mode="nearest"), 1e-9)
    wide = gaussian_filter1d(maximum_filter1d(size, 9, mode="nearest"), 2 * sigma, mode="nearest") > 1e-6
    return unit(direction) * (env * np.clip(2 * agree, 0, 1) * wide)[:, None]


def _best_path(cost: np.ndarray, angles: np.ndarray) -> np.ndarray:
    """[T] angle per frame with the least cost [A,T] plus a price for changing it."""
    change = 0.03 * np.abs(angles[:, None] - angles[None, :])
    total, back = cost[:, 0].copy(), np.zeros(cost.shape, int)
    for t in range(1, cost.shape[1]):
        options = total[None, :] + change
        back[:, t] = options.argmin(1)
        total = options.min(1) + cost[:, t]
    path = np.zeros(cost.shape[1], int)
    path[-1] = total.argmin()
    for t in range(len(path) - 1, 0, -1):
        path[t - 1] = back[path[t], t]
    return angles[path]


def _held(take: Motion, side: str) -> np.ndarray:
    return take.contacts[:, 2 if side == "L" else 3].copy()


def check(take: Motion, rig: Rig, caps: dict | None = None, allowed: float = 0.015) -> dict:
    """Worst depth of arms in the body and of the body in the ground, in cm (beyond allowances)."""
    caps = caps or capsules(rig)
    t = _Take(take, rig)
    out = {}
    for s in SIDES:
        depth, _ = arm_depth(t, caps, s, allowed)
        out[f"arm_in_body_cm.{s}"] = round(float(depth.max()) * 100, 1)
        out[f"arm_in_body_frames.{s}"] = int((depth > 0.005).sum())
    low = _ground_depth(t, caps)
    out["under_ground_cm"] = round(float(max(low["body"].max(), low["L"].max(), low["R"].max())) * 100, 1)
    return out


def _ground_depth(t: _Take, caps: dict) -> dict:
    """[T] depth under y=0 of the body (torso, head, legs) and of each arm."""
    out = {"body": np.zeros(len(t.pos))}
    for name in TARGETS:
        upto = 0.85 if name.startswith("shin") else 1.0
        out["body"] = np.maximum(out["body"], -lowest(caps[name], t.D, t.pos, upto))
    for s in SIDES:
        arm = -lowest(caps[f"forearm.{s}"], t.D, t.pos)
        out[s] = np.maximum(np.maximum(arm, -lowest(caps[f"hand.{s}"], t.D, t.pos)), 0)
    return out


def fix(take: Motion, rig: Rig, caps: dict | None = None, allowed: float = 0.015, max_push: float = 0.12,
        ground: bool = True, arms: bool = True) -> Motion:
    """The corrected take; meta["body"] says what was found before and after.

    `allowed`: depth that clothes and flesh may sink into each other. `max_push`: farthest a wrist
    is moved from where the performer had it; what is left shows in the report.
    """
    caps = caps or capsules(rig)
    before = check(take, rig, caps, allowed)
    t = _Take(take, rig)
    T = take.frames
    zero = np.zeros(T)
    lift = np.zeros(T)
    if ground:
        need = _ground_depth(t, caps)["body"]
        if need.max() > 0:
            env = _envelope(maximum_filter1d(need, 7), STEP_LIFT)
            lift = np.maximum(gaussian_filter1d(env, 1.5, mode="nearest"), _envelope(need, STEP_LIFT))
            moving = np.array([not (p < 0 and n.lower() == "root") for n, p in zip(take.names, take.parents)])
            t.pos[:, moving, 1] += lift[:, None]
            for k in np.flatnonzero(moving):  # joints hanging from a static one carry the lift
                p = take.parents[k]
                if p < 0:
                    t.off[:, k] = t.pos[:, k]
                elif not moving[p]:
                    t.off[:, k] = np.einsum("tba,tb->ta", t.D[:, p], t.pos[:, k] - t.pos[:, p])
    for s in SIDES:
        upper, hand = rig.roles[f"upper_arm.{s}"], rig.roles[f"hand.{s}"]
        held = _held(take, s)
        start = [t.D[:, rig.roles[f"{n}.{s}"]].copy() for n in ("upper_arm", "forearm", "hand")]
        wrist0 = t.pos[:, hand].copy()
        total = np.zeros((T, 3))
        for _ in range(16):
            depth, push = arm_depth(t, caps, s, allowed) if arms else (zero, np.zeros((T, 3)))
            if ground:
                under = _ground_depth(t, caps)[s]
                push = push.copy()
                push[:, 1] += under
            push[held] = 0
            if np.linalg.norm(push, axis=1).max() < 0.002:
                break
            total = total + _ease(push)
            size = np.linalg.norm(total, axis=1, keepdims=True)
            total *= np.minimum(1, max_push / np.maximum(size, 1e-9))
            total[held] = 0
            t.arm(s, start)
            t.arm(s, t.reach(s, wrist0 + total, zero, held))
        if arms and held.any():  # the hand stays on its grip: turn the elbow out of the body
            options = []
            base = [t.D[:, rig.roles[f"{n}.{s}"]].copy() for n in ("upper_arm", "forearm", "hand")]
            angles = np.radians([0, -10, 10, -20, 20, -30, 30, -45, 45])
            for angle in angles:
                t.arm(s, t.reach(s, t.pos[:, hand].copy(), np.where(held, angle, 0.0), held))
                options.append(arm_depth(t, caps, s, allowed)[0])
                t.arm(s, base)
            options = np.array(options)
            best = _best_path(options + 0.01 * np.abs(angles)[:, None], angles)
            best = gaussian_filter1d(np.where(held, best, 0.0), 2.0, mode="nearest")
            t.arm(s, t.reach(s, t.pos[:, hand].copy(), best, held))
        t.limit(s, start, bool(take.meta.get("loop")))
    out = t.motion({})
    if lift.any() and out.meta.get("grips"):  # what she carries rises with her
        up = lift[:, None] * [0.0, 1.0, 0.0]
        out.meta["grips"] = {s: points_json(points_array(p) + up) for s, p in out.meta["grips"].items()}
    out.meta["body"] = {"before": before, "after": check(out, rig, caps, allowed),
                        "lift_cm_max": round(float(lift.max()) * 100, 1)}
    return out
