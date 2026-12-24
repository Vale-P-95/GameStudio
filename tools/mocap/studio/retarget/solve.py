"""Capture Motion -> rig Motion.

Everything works on world rotations measured from rest (the Motion convention). The torso copies
the performer's rotations, legs are solved by IK to ankle targets scaled to the character (feet
planted during contacts), elbows and knees are true hinges, grips and surfaces pull the hands.
"""
from __future__ import annotations

import numpy as np
from scipy.ndimage import gaussian_filter1d, maximum_filter1d
from scipy.spatial.transform import Rotation

from ..motion import CONTACTS, Motion
from . import constraints as cons
from .mathutil import slerp
from .rig import SIDES, Rig, finger_bone

UP = np.array([0.0, 1.0, 0.0])
FORWARD = np.array([0.0, 0.0, 1.0])
SOURCE_SIDE = {"L": "Left", "R": "Right"}
# rig finger family -> capture finger
SOURCE_FINGER = {"thumb": "Thumb", "f_index": "Index", "f_middle": "Middle", "f_ring": "Ring", "f_pinky": "Pinky"}
SEEN = 0.5  # capture confidence from which finger motion is believed
FINGER_SLACK = 16.0  # degrees of measured bend already in the relaxed mesh (and MediaPipe's bias)
FINGER_STEP = 10.0  # most a finger joint may move in a frame, degrees


def unit(v: np.ndarray) -> np.ndarray:
    """Normalised along the last axis (zero stays zero)."""
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def perp(v: np.ndarray, axis: np.ndarray) -> np.ndarray:
    """Part of v at right angles to the unit vector axis."""
    return v - axis * np.sum(v * axis, -1, keepdims=True)


def frame(direction: np.ndarray, normal: np.ndarray) -> np.ndarray:
    """Rotation matrix whose x is `direction` and z is `normal` (made orthogonal)."""
    x = unit(direction)
    z = unit(perp(normal, x))
    if np.linalg.norm(z) < 0.5:
        z = unit(perp(np.roll(x, 1), x))
    return np.stack([x, np.cross(z, x), z], -1)


def shortest_arc(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Smallest rotation taking direction a onto direction b."""
    a, b = unit(a), unit(b)
    axis = np.cross(a, b)
    s, c = np.linalg.norm(axis), float(a @ b)
    if s < 1e-8:
        return np.eye(3) if c > 0 else Rotation.from_rotvec(np.pi * unit(perp(np.roll(a, 1), a))).as_matrix()
    return Rotation.from_rotvec(axis / s * np.arctan2(s, c)).as_matrix()


def smooth_rotations(q: np.ndarray, sigma: float) -> np.ndarray:
    """[T,J,4] quaternions low-passed, returned as [T,J,3,3] matrices."""
    q = q.copy()
    for f in range(1, len(q)):
        q[f][(q[f] * q[f - 1]).sum(1) < 0] *= -1
    if sigma > 0:
        q = gaussian_filter1d(q, sigma, axis=0, mode="nearest")
    q = unit(q)
    return Rotation.from_quat(q.reshape(-1, 4)).as_matrix().reshape(*q.shape[:2], 3, 3)


def spans(mask: np.ndarray) -> list[tuple[int, int]]:
    """Inclusive (start, end) of every run of True."""
    d = np.diff(np.r_[0, mask.astype(int), 0])
    return list(zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1) - 1))


def wrist_line(forearm: np.ndarray, hand: np.ndarray, degrees: float) -> np.ndarray:
    """[T,3,3] rotations bringing `hand` directions within `degrees` of `forearm` directions."""
    a, b = unit(hand), unit(forearm)
    axis = np.cross(a, b)
    s = np.linalg.norm(axis, axis=1)
    angle = np.arctan2(s, (a * b).sum(1))
    extra = np.maximum(angle - np.radians(degrees), 0)
    return Rotation.from_rotvec(axis / np.maximum(s, 1e-9)[:, None] * extra[:, None]).as_matrix()


def two_bone(root: np.ndarray, target: np.ndarray, a: float, b: float, pole: np.ndarray):
    """(mid joint, end joint) of a two bone chain reaching for target, bending towards pole."""
    to = target - root
    length = np.linalg.norm(to)
    u = unit(to)
    dist = np.clip(length, abs(a - b) + 1e-4, (a + b) * 0.9995)
    p = unit(perp(pole, u))
    cos_a = np.clip((a * a + dist * dist - b * b) / (2 * a * dist), -1, 1)
    return root + u * a * cos_a + p * a * np.sqrt(1 - cos_a * cos_a), root + u * dist


class Solver:
    """One retargeting job."""

    def __init__(self, src: Motion, rig: Rig, smooth: float = 0.8):
        self.src, self.rig = src, rig
        self.T, self.J = src.frames, len(rig.names)
        self.S = smooth_rotations(src.rot, smooth)
        self.P = gaussian_filter1d(src.pos, smooth, axis=0, mode="nearest") if smooth > 0 else src.pos.copy()
        self.D = np.tile(np.eye(3), (self.T, self.J, 1, 1))
        self.done = np.zeros(self.J, bool)
        self.offset = np.array([rig.rest_pos[j] - rig.rest_pos[p] if p >= 0 else rig.rest_pos[j]
                                for j, p in enumerate(rig.parents)])
        self.conf = np.zeros((self.T, self.J))
        self.curls = {j: np.full(self.T, c) for j, c in rig.fingers.items()}  # [T] degrees

    # ---- helpers -----------------------------------------------------------------------------
    def si(self, name: str) -> int:
        return self.src.index(name)

    def role(self, name: str) -> int:
        return self.rig.roles.get(name, -1)

    def put(self, j: int, D: np.ndarray, source: str | None = None) -> None:
        self.D[:, j] = D
        self.done[j] = True
        if source:
            self.conf[:, j] = self.src.conf[:, self.si(source)]

    def fk(self, hips: np.ndarray) -> np.ndarray:
        """Positions of every joint from D and the hips path; unsolved joints follow their parent."""
        pos = np.zeros((self.T, self.J, 3))
        for j, p in enumerate(self.rig.parents):
            if p >= 0 and not self.done[j]:
                self.D[:, j] = self.D[:, p]
                curl = self.curls.get(j)
                if curl is not None:
                    R = self.rig.rest_rot[j]
                    bend = Rotation.from_euler("x", curl[:, None], degrees=True).as_matrix()
                    self.D[:, j] = self.D[:, p] @ (R @ bend @ R.T)
            if j == self.role("hips"):
                pos[:, j] = hips
            elif p < 0:
                pos[:, j] = self.rig.rest_pos[j]
            else:
                pos[:, j] = pos[:, p] + self.D[:, p] @ self.offset[j]
                if self.rig.parents[p] < 0 and not self.done[j]:  # auras and the like travel with the body
                    rest = self.rig.rest_pos[self.role("hips")]
                    pos[:, j] += (hips - rest) * [1.0, 0.0, 1.0]
        return pos

    # ---- torso -------------------------------------------------------------------------------
    def chain_rotations(self, joints: list[int], source: list[str], base: str) -> None:
        """Spread the performer's chain over a chain with another number of bones."""
        stack = [base] + source
        for i, j in enumerate(joints):
            u = (i + 1) / len(joints) * len(source)
            k = min(int(u), len(source) - 1)
            a, b = self.S[:, self.si(stack[k])], self.S[:, self.si(stack[k + 1])]
            w = u - k
            D = b if w > 1 - 1e-6 else np.array([slerp(x, y, w) for x, y in zip(a, b)])
            self.put(j, D, stack[k + 1])

    def torso(self) -> None:
        self.put(self.role("hips"), self.S[:, self.si("Hips")], "Hips")
        self.chain_rotations(self.rig.spine, ["Spine1", "Spine2", "Chest"], "Hips")
        if self.rig.neck:
            self.chain_rotations(self.rig.neck, ["Neck1", "Neck2"], "Chest")
        self.put(self.role("head"), self.S[:, self.si("Head")], "Head")
        for s in SIDES:
            if self.role(f"shoulder.{s}") >= 0:
                self.put(self.role(f"shoulder.{s}"), self.S[:, self.si(f"{SOURCE_SIDE[s]}Shoulder")],
                         f"{SOURCE_SIDE[s]}Shoulder")

    # ---- pelvis path and legs ----------------------------------------------------------------
    def measure(self) -> None:
        """Proportions: K scales strides by leg length, Kv scales heights by hip height."""
        r, s = self.rig.rest_pos, self.src.rest_pos
        t = [self.role(f"{n}.L") for n in ("thigh", "shin", "foot")]
        u = [self.si(n) for n in ("LeftLeg", "LeftShin", "LeftFoot")]
        length = lambda p, ids: sum(np.linalg.norm(p[b] - p[a]) for a, b in zip(ids, ids[1:]))
        self.K = length(r, t) / length(s, u)
        self.Kv = (r[t[0], 1] - r[t[2], 1]) / (s[u[0], 1] - s[u[2], 1])
        hips = self.role("hips")
        self.hip_path = np.empty((self.T, 3))
        sp = self.P[:, self.si("Hips")]
        self.hip_path[:] = sp * self.K
        self.hip_path[:, 1] = r[hips, 1] + (sp[:, 1] - s[self.si("Hips"), 1]) * self.Kv

    def foot_points(self, s: str):
        """Toe offset and sole points (heel, ball) relative to the ankle at rest."""
        foot, toe = self.role(f"foot.{s}"), self.role(f"toe.{s}")
        ankle = self.rig.rest_pos[foot]
        if toe >= 0:
            tip = self.rig.rest_pos[toe] - ankle
        else:
            tip = np.array([0.0, -ankle[1] * 0.7, ankle[1]])
        scale = max(ankle[1] / 0.09, 0.3)
        heel = np.array([0.0, -ankle[1], -0.05 * scale])
        ball = np.array([tip[0], -ankle[1], tip[2]])
        return tip, [heel, ball]

    def ankle_targets(self) -> dict:
        r, s = self.rig.rest_pos, self.src.rest_pos
        out = {}
        hips = self.role("hips")
        fwd = self.S[:, self.si("Hips")] @ FORWARD
        yaw = Rotation.from_euler("y", np.arctan2(fwd[:, 0], fwd[:, 2])[:, None]).as_matrix()
        for side in SIDES:
            src = SOURCE_SIDE[side]
            thigh, foot = self.role(f"thigh.{side}"), self.role(f"foot.{side}")
            hip_t = self.hip_path + self.D[:, hips] @ (r[thigh] - r[hips])
            leg = self.P[:, self.si(f"{src}Foot")] - self.P[:, self.si(f"{src}Leg")]
            stance = (r[foot] - r[thigh]) - self.K * (s[self.si(f"{src}Foot")] - s[self.si(f"{src}Leg")])
            stance[1] = 0.0
            a = hip_t + leg * self.K + yaw @ stance
            a[:, 1] = r[foot, 1] + (self.P[:, self.si(f"{src}Foot"), 1] - s[self.si(f"{src}Foot"), 1]) * self.Kv
            out[side] = a
        return out

    def plant(self, ankles: dict, blend: int = 3) -> None:
        """Pin the ball of each foot to one spot for every contact, then keep soles above ground."""
        r = self.rig.rest_pos
        self.pinned = {}
        for side in SIDES:
            src = SOURCE_SIDE[side]
            foot, toe = self.role(f"foot.{side}"), self.role(f"toe.{side}")
            Df = self.S[:, self.si(f"{src}Foot")]
            Dt = self.S[:, self.si(f"{src}ToeBase")]
            self.put(foot, Df, f"{src}Foot")
            if toe >= 0:
                self.put(toe, Dt, f"{src}ToeBase")
            tip, sole = self.foot_points(side)
            off = Df @ tip
            ball = ankles[side] + off
            rest_y = r[foot, 1] + tip[1]
            mask = self.src.contacts[:, CONTACTS.index(f"foot_{side.lower()}")].copy()
            out = ankles[side].copy()
            weight = np.zeros(self.T)
            kept = np.zeros(self.T, bool)
            found = [(a, b) for a, b in spans(mask) if b > a]
            for a, b in found:
                pin = np.median(ball[a:b + 1], axis=0)
                pin[1] = rest_y
                kept[a:b + 1] = True
                for f in range(max(0, a - blend), min(self.T, b + blend + 1)):
                    w = 1.0 if a <= f <= b else 1.0 - (a - f if f < a else f - b) / (blend + 1)
                    if w > weight[f]:
                        weight[f] = w
                        out[f] = ankles[side][f] * (1 - w) + (pin - off[f]) * w
            low = np.full(self.T, np.inf)
            for p in sole:
                low = np.minimum(low, out[:, 1] + (Df @ p)[:, 1])
            if toe >= 0:  # the toe tip, a little ahead of the toe joint
                end = Dt @ np.array([0.0, -rest_y, 0.6 * max(tip[2], 0.02)])
                low = np.minimum(low, out[:, 1] + off[:, 1] + end[:, 1])
            out[:, 1] += np.maximum(-low, 0)
            ankles[side] = out
            self.pinned[side] = kept

    def reach(self, ankles: dict) -> None:
        """Lower the pelvis, smoothly, where a planted foot would be out of the leg's reach."""
        r = self.rig.rest_pos
        hips = self.role("hips")
        need = np.zeros(self.T)
        for side in SIDES:
            thigh, shin, foot = (self.role(f"{n}.{side}") for n in ("thigh", "shin", "foot"))
            length = (np.linalg.norm(r[shin] - r[thigh]) + np.linalg.norm(r[foot] - r[shin])) * 0.998
            hip = self.hip_path + self.D[:, hips] @ (r[thigh] - r[hips])
            d = hip - ankles[side]
            flat = np.hypot(d[:, 0], d[:, 2])
            drop = d[:, 1] - np.sqrt(np.maximum(length ** 2 - flat ** 2, (0.5 * length) ** 2))
            need = np.maximum(need, np.where(self.pinned[side], drop, 0))
        env = gaussian_filter1d(maximum_filter1d(need, 7), 1.5, mode="nearest")
        self.pelvis_drop = np.maximum(env, need)
        self.hip_path[:, 1] -= self.pelvis_drop

    def legs(self, ankles: dict) -> None:
        r = self.rig.rest_pos
        hips = self.role("hips")
        self.unreached = {}
        for side in SIDES:
            src = SOURCE_SIDE[side]
            thigh, shin, foot = (self.role(f"{n}.{side}") for n in ("thigh", "shin", "foot"))
            a, b = np.linalg.norm(r[shin] - r[thigh]), np.linalg.norm(r[foot] - r[shin])
            d1, d2 = r[shin] - r[thigh], r[foot] - r[shin]
            back = -unit(perp(FORWARD, unit(d1)))
            n0 = unit(np.cross(unit(d1), back))
            F1, F2 = frame(d1, n0), frame(d2, n0)
            hip = self.hip_path + self.D[:, hips] @ (r[thigh] - r[hips])
            sh, sk, sf = (self.P[:, self.si(f"{src}{n}")] for n in ("Leg", "Shin", "Foot"))
            bend = perp(sk - sh, unit(sf - sh))
            pole = bend + (self.S[:, self.si(f"{src}Leg")] @ FORWARD) * 0.04
            D1, D2 = np.empty((self.T, 3, 3)), np.empty((self.T, 3, 3))
            miss = np.zeros(self.T)
            for f in range(self.T):
                knee, end = two_bone(hip[f], ankles[side][f], a, b, pole[f])
                inward = 0.0
                for _ in range(4):  # a knee may not fall far inside the hip-ankle line
                    R = self.D[f, hips]
                    th, lg = R.T @ (knee - hip[f]), R.T @ (end - hip[f])
                    off = th - lg * (th @ lg) / (lg @ lg)
                    inward = -off[0] * (1 if side == "L" else -1) - self.rig.limits["knee_in"]
                    if inward <= 0:
                        break
                    out = R @ np.array([1.0 if side == "L" else -1.0, 0, 0])
                    knee, end = two_bone(hip[f], ankles[side][f], a, b,
                                         unit(perp(knee - hip[f], unit(end - hip[f]))) + out * (inward / a * 3))
                u = unit(end - hip[f])
                p = unit(perp(knee - hip[f], u))
                if np.linalg.norm(p) < 0.5:
                    p = unit(perp(pole[f], u))
                n = unit(np.cross(u, -p))
                D1[f] = frame(knee - hip[f], n) @ F1.T
                D2[f] = frame(end - knee, n) @ F2.T
                miss[f] = np.linalg.norm(end - ankles[side][f])
            self.put(thigh, D1, f"{src}Leg")
            self.put(shin, D2, f"{src}Shin")
            self.unreached[side] = miss

    # ---- arms --------------------------------------------------------------------------------
    def hand_align(self, side: str) -> np.ndarray:
        """Rotation turning the character's rest hand into the performer's rest hand."""
        r, s, src = self.rig.rest_pos, self.src.rest_pos, SOURCE_SIDE[side]
        hand = self.role(f"hand.{side}")
        knuckle, index, pinky = (self.role(f"{n}.{side}") for n in ("knuckle", "index", "pinky"))
        sh = s[self.si(f"{src}Hand")]
        along_s = s[self.si(f"{src}HandMiddle1")] - sh
        if knuckle < 0:
            fore = self.role(f"forearm.{side}")
            return shortest_arc(r[hand] - r[fore], along_s)
        along_t = r[knuckle] - r[hand]
        if index < 0 or pinky < 0:
            return shortest_arc(along_t, along_s)
        across_s = s[self.si(f"{src}HandIndex1")] - s[self.si(f"{src}HandPinky1")]
        return frame(along_s, across_s) @ frame(along_t, r[index] - r[pinky]).T

    def arm_frames(self, side: str):
        """Rest data of one arm: lengths and the frames its hinge rotations start from."""
        r = self.rig.rest_pos
        upper, fore, hand = (self.role(f"{n}.{side}") for n in ("upper_arm", "forearm", "hand"))
        d1, d2 = r[fore] - r[upper], r[hand] - r[fore]
        n0 = unit(np.cross(unit(d1), unit(perp(FORWARD, unit(d1)))))
        return (np.linalg.norm(d1), np.linalg.norm(d2), frame(d1, n0), frame(d2, n0), unit(d2))

    def pose_arm(self, side: str, f: int, u: np.ndarray, v: np.ndarray, pole: np.ndarray, Dh: np.ndarray,
                 previous: float = 0.0):
        """Rotations of upper arm, forearm and hand for upper direction u and forearm direction v.

        The elbow is a hinge: the upper arm is rolled so that v lies in its bending plane. The
        hand rotation asked for (Dh) is split into forearm roll and a wrist within its limits.
        """
        _, _, F1, F2, axis = self.arms_rest[side]
        u, v = unit(u), unit(v)
        g = perp(v, u)
        p = unit(perp(g + 0.25 * unit(perp(pole, u)), u))
        theta = np.clip(np.arctan2(max(v @ p, 0.0), v @ u), 0.0, np.radians(self.rig.limits["elbow_flex"]))
        v = u * np.cos(theta) + p * np.sin(theta)
        n = unit(np.cross(u, p))
        D1, F = frame(u, n) @ F1.T, frame(v, n) @ F2.T
        q = Rotation.from_matrix(F.T @ Dh).as_quat()
        if q[3] < 0:
            q = -q
        twist = 2 * np.arctan2(q[:3] @ axis, q[3])
        swing = Rotation.from_quat(q) * Rotation.from_rotvec(-axis * twist)
        near = np.clip(previous, -np.pi, np.pi)  # no flip when the hand passes half a turn
        twist = near + (twist - near + np.pi) % (2 * np.pi) - np.pi
        rv = swing.as_rotvec()
        limit = np.radians(self.rig.limits["wrist_swing"])
        if np.linalg.norm(rv) > limit:
            rv *= limit / np.linalg.norm(rv)
        fore_t = np.clip(0.5 * twist, *np.radians([-1, 1]) * self.rig.limits["forearm_twist"])
        hand_t = np.clip(twist - fore_t, *np.radians([-1, 1]) * self.rig.limits["wrist_twist"])
        D2 = F @ Rotation.from_rotvec(axis * fore_t).as_matrix()
        D3 = F @ Rotation.from_rotvec(rv).as_matrix() @ Rotation.from_rotvec(axis * (fore_t + hand_t)).as_matrix()
        return D1, D2, D3, twist

    def arms(self) -> None:
        """Free arms: the performer's bone directions, on the character's lengths."""
        self.arms_rest, self.arm_data = {}, {}
        for side in SIDES:
            src = SOURCE_SIDE[side]
            upper, fore, hand = (self.role(f"{n}.{side}") for n in ("upper_arm", "forearm", "hand"))
            self.arms_rest[side] = self.arm_frames(side)
            a, b, c = (self.P[:, self.si(f"{src}{n}")] for n in ("Arm", "ForeArm", "Hand"))
            u, v = unit(b - a), unit(c - b)
            out = self.rig.limits["arm_out"]
            if out:  # wide bellies: hold the upper arms away from the trunk
                sign = 1 if side == "L" else -1
                spread = Rotation.from_rotvec(self.D[:, self.role("hips")] @ FORWARD * np.radians(out) * sign).as_matrix()
                u, v = np.einsum("tij,tj->ti", spread, u), np.einsum("tij,tj->ti", spread, v)
            pole = self.S[:, self.si(f"{src}Arm")] @ FORWARD
            Dh = self.S[:, self.si(f"{src}Hand")] @ self.hand_align(side)
            res, roll = np.empty((self.T, 3, 3, 3)), np.zeros(self.T)
            for f in range(self.T):
                *res[f], roll[f] = self.pose_arm(side, f, u[f], v[f], pole[f], Dh[f], roll[f - 1] if f else 0.0)
            for k, (j, name) in enumerate(((upper, "Arm"), (fore, "ForeArm"), (hand, "Hand"))):
                self.put(j, res[:, k], f"{src}{name}")
            self.arm_data[side] = (Dh, roll)

    def align_wrists(self, degrees: float) -> None:
        """Turn each hand until wrist-to-knuckle is within `degrees` of the forearm line."""
        for side in SIDES:
            fore, hand, knuckle = (self.role(f"{n}.{side}") for n in ("forearm", "hand", "knuckle"))
            if knuckle < 0:
                continue
            line = self.D[:, fore] @ self.offset[hand]
            along = self.D[:, hand] @ (self.rig.rest_pos[knuckle] - self.rig.rest_pos[hand])
            self.D[:, hand] = wrist_line(line, along, degrees) @ self.D[:, hand]

    # ---- fingers -----------------------------------------------------------------------------
    def fingers(self) -> None:
        """Relaxed curls from the profile; where the capture saw the hand, the bend of each of the
        performer's finger joints instead, faded in and out."""
        rest = self.src.rest_pos
        for j, relaxed in self.rig.fingers.items():
            family, k, side = finger_bone(self.rig.names[j])
            if family not in SOURCE_FINGER:
                continue
            thumb = family == "thumb"
            parts = ["1", "2", "3", "End"] if thumb else ["1", "2", "3", "4", "End"]
            names = [f"{SOURCE_SIDE[side]}Hand{SOURCE_FINGER[family]}{n}" for n in parts]
            # thumb.0k bends the capture's joint k against k-1 (the root stays relaxed);
            # f_x.0k is the capture's phalanx k+1 against k (its first segment is in the palm)
            at = k - 1 if thumb else k
            if at < 1 or at + 1 >= len(names) or any(n not in self.src.names for n in names):
                continue
            a, b, c = (self.si(n) for n in names[at - 1:at + 2])
            seen = self.src.conf[:, b] >= SEEN
            if not seen.any():
                continue
            u, v = unit(self.S[:, a] @ (rest[b] - rest[a])), unit(self.S[:, b] @ (rest[c] - rest[b]))
            still = np.arccos(np.clip(unit(rest[b] - rest[a]) @ unit(rest[c] - rest[b]), -1, 1))
            bend = np.degrees(np.arccos(np.clip((u * v).sum(1), -1, 1)) - still) - FINGER_SLACK
            bend = np.clip(bend * (0.6 if k == 3 else 1.0), -10.0, 70.0)
            frames = np.arange(self.T)
            bend = gaussian_filter1d(np.interp(frames, frames[seen], bend[seen]), 1.5, mode="nearest")
            share = gaussian_filter1d(seen.astype(float), 2.5, mode="nearest")
            curl = relaxed + share * (bend - relaxed)
            for order in (range(1, self.T), range(self.T - 2, -1, -1)):
                for f in order:
                    before = curl[f - order.step]
                    curl[f] = np.clip(curl[f], before - FINGER_STEP, before + FINGER_STEP)
            self.curls[j] = curl
            self.conf[:, j] = np.where(seen, self.src.conf[:, b], 0.0)

    def close_fists(self, fist: dict) -> None:
        """Close the fingers of a gripping hand; `fist`: side -> [T] 0..1."""
        for j, closed in self.rig.grip_fingers.items():
            side = finger_bone(self.rig.names[j])[2]
            if side in fist:
                self.curls[j] = self.curls[j] + fist[side] * (closed - self.curls[j])

    # ---- clean-up ----------------------------------------------------------------------------
    def limit_pops(self, degrees: float = 40.0) -> int:
        """Spread out single-frame snaps of the torso (limbs keep their contacts, grips and hinges)."""
        limbs = {self.role(f"{n}.{s}") for n in ("thigh", "shin", "foot", "toe", "upper_arm", "forearm", "hand")
                 for s in SIDES}
        fixed = 0
        for j in range(self.J):
            if j in limbs or not self.done[j]:
                continue
            for _ in range(8):
                changed = False
                for i in range(1, self.T - 1):
                    step = Rotation.from_matrix(self.D[i - 1, j].T @ self.D[i, j]).magnitude()
                    if step > np.radians(degrees):
                        self.D[i, j] = slerp(self.D[i - 1, j], self.D[i + 1, j], 0.5)
                        changed, fixed = True, fixed + 1
                if not changed:
                    break
        return fixed


def retarget(src: Motion, rig: Rig, constraints: list | None = None, in_place: bool = False,
             smooth: float = 0.8, gait: bool = False) -> Motion:
    """A capture Motion moved onto `rig`. `constraints`: see constraints.py. `gait` (walk, jog, run)
    keeps free hands in line with the forearms (limits["wrist_line"], degrees)."""
    if src.meta.get("stage") not in (None, "capture"):
        raise ValueError("the input must be a capture Motion")
    solver = Solver(src, rig, smooth)
    solver.torso()
    solver.measure()
    ankles = solver.ankle_targets()
    solver.plant(ankles)
    solver.reach(ankles)
    solver.legs(ankles)
    solver.arms()
    if gait:
        solver.align_wrists(rig.limits["wrist_line"])
    solver.fingers()
    travel = solver.hip_path.copy()
    if in_place:  # the game moves the capsule: remove the ground path, keep height and sway
        rest = rig.rest_pos[rig.roles["hips"]]
        k = np.arange(solver.T)
        for axis in (0, 2):
            path = np.polyval(np.polyfit(k, travel[:, axis], 1), k) if solver.T > 1 else travel[:, axis]
            solver.hip_path[:, axis] -= path - rest[axis]
    hips = solver.hip_path
    pos = solver.fk(hips)
    grips, pos = cons.apply(solver, pos, hips, constraints or [], travel - hips)
    solver.close_fists(grips["fist"])
    popped = solver.limit_pops()
    pos = solver.fk(hips)
    points = cons.grip_points(solver, pos, grips)

    rot = Rotation.from_matrix(solver.D.reshape(-1, 3, 3)).as_quat().reshape(solver.T, solver.J, 4)
    for f in range(1, solver.T):
        rot[f][(rot[f] * rot[f - 1]).sum(1) < 0] *= -1
    contacts = np.zeros((solver.T, len(CONTACTS)), bool)
    for side in SIDES:
        contacts[:, CONTACTS.index(f"foot_{side.lower()}")] = solver.pinned[side]
        contacts[:, CONTACTS.index(f"hand_{side.lower()}")] = grips["held"][side]
    for j, p in enumerate(rig.parents):  # bones that only follow are not "seen"
        if not solver.done[j] and j not in rig.fingers:
            solver.conf[:, j] = 0.0
    meta = dict(src.meta)
    meta.update({
        "stage": "rig", "skeleton": rig.path, "profile": rig.profile, "scale": round(float(solver.K), 3),
        "height_scale": round(float(solver.Kv), 3), "in_place": in_place,
        "travel_m": [round(float(v), 3) for v in travel[-1] - travel[0]],
        "root_path": np.round((travel - hips)[:, [0, 2]], 4).tolist() if in_place else [],
        "pelvis_drop_cm_max": round(float(solver.pelvis_drop.max() * 100), 1),
        "ankle_unreached_cm_max": round(float(max(m.max() for m in solver.unreached.values()) * 100), 1),
        "pops_smoothed": popped, "grips": points, "grip_report": grips["report"],
        "rigid_bones": [n for j, n in enumerate(rig.names) if not solver.done[j] and j not in rig.fingers and n != "root"],
    })
    out = Motion(src.fps, list(rig.names), rig.parents.copy(), rig.rest_pos.copy(), pos, rot,
                 solver.conf, contacts, src.keyposes.copy(), meta)
    out.validate()
    return out
