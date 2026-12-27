"""Work on the ground: broom, hoe, rake and shovel with both hands, scrubbing and picking.

The right hand carries the tool and the left follows its handle. The blade of `hoe` and the teeth
of `rake` look at -Z of the model, back to who works: with the thumb towards the end of the
handle no wrist can turn them the other way.
"""

from dataclasses import dataclass
from functools import lru_cache

import numpy as np
from scipy.spatial.transform import Rotation

from rig import UP, Gesture, Pose, base, between, keys, unit

BROOM, HOE, RAKE, SHOVEL = 1.05, 1.10, 1.15, 0.95
ARM = 0.548
MIRROR = np.diag([-1.0, 1.0, 1.0])


# Shared with hang.py.


def standing(t: float, breaths: int = 2) -> Pose:
    """The quiet stance, breathing: left foot ahead, right foot behind."""
    return base().pose("Idle_Loop", (t * breaths) % 1.0)


def feet() -> Pose:
    """Where the feet of the quiet stance are."""
    return base().pose("Idle_Loop", 0.0)


def work_body(pose: Pose, shift, lean=0.0, turn=0.0, side=0.0) -> None:
    """Moves the hips and shares a lean between them and the spine."""
    pose.move_hips(shift)
    pose.turn_hips(lean * 0.45, turn * 0.35, side * 0.35)
    pose.bend(lean * 0.55, turn * 0.65, side * 0.65)


def shoulder_to(pose: Pose, side: str, point) -> None:
    """The shoulder blade follows a hand that goes far or high."""
    clavicle, arm = pose.joint(f"DEF-shoulder.{side}"), pose.joint(f"DEF-upper_arm.{side}")
    way = np.asarray(point, float) - arm
    far = np.clip((np.linalg.norm(way) / (ARM + 0.07) - 0.62) / 0.45, 0.0, 1.0)
    share = 0.24 * far * far * (3 - 2 * far)
    by = Rotation.from_matrix(between(arm - clavicle, way)).as_rotvec() * share
    pose.rotate(f"DEF-shoulder.{side}", Rotation.from_rotvec(by).as_matrix())


def grasp(pose: Pose, side: str, point, up, pole, front=None, ease=0.0) -> None:
    """Closes a hand on a handle; without `front` the fist turns to where the wrist is at ease.

    `ease` lets the handle lie a little across the palm, as it does in a hand that slides on it.
    """
    shoulder_to(pose, side, point)
    pose.fist(side)
    up = unit(up)
    # The first guess is the way the arm goes; `hold` turns it from there.
    guess = np.asarray(point, float) - pose.joint(f"DEF-upper_arm.{side}") + UP * 0.12
    pose.hold(side, point, up, guess if front is None else front, pole, free=front is None)
    if ease:
        arm = unit(pose.joint(f"DEF-hand.{side}") - pose.joint(f"DEF-forearm.{side}"))
        pose.hold(side, point, up - arm * (arm @ up) * ease, guess, pole, free=True)


def lay(pose: Pose, side: str, point, normal, fingers, pole, curl=12.0) -> None:
    """Lays an open hand on something."""
    shoulder_to(pose, side, point)
    pose.open_hand(side, curl)
    pose.palm(side, point, normal, fingers, pole)


def bump(t: float, start: float, end: float) -> float:
    """0 outside of a span of phase and a soft hill up to 1 inside."""
    x = np.clip((t - start) / (end - start), 0.0, 1.0)
    return float(np.sin(np.pi * x) ** 2)


def mirrored(pose: Pose) -> Pose:
    """The same pose with left and right exchanged."""
    library = pose.library
    rest = Pose(library, Rotation.from_quat(library.rest_turn).as_matrix(), library.rest_place)
    out = pose.copy()
    out.place[1] = MIRROR @ pose.place[1]
    out.update()
    for i, bone in enumerate(library.bones):
        twin = bone[:-1] + {"L": "R", "R": "L"}[bone[-1]] if bone[-2:] in (".L", ".R") else bone
        j = pose.index(twin)
        turn = MIRROR @ pose.turn[j] @ rest.turn[j].T @ MIRROR @ rest.turn[i]
        parent = library.parents[i]
        out.local[i] = turn if parent < 0 else out.turn[parent].T @ turn
        out.update()
    return out


@dataclass
class Haft:
    """How a long handle is held, in the space of the trunk."""

    length: float  # from the right fist to the part that works
    second: float  # from the right fist to the left one, positive towards the top
    middle: tuple  # where the right fist wants to be, from the middle of the chest
    right: tuple  # where the elbows point
    left: tuple
    thumb: float = 1.0  # the left thumb points to the top (1) or to the blade (-1)
    flat: bool = True  # the tool has an upper side, that has to look up
    roll: float = 0.0  # degrees the blade may lean, to spare the wrist

    def put(self, pose: Pose, tip, away=(0.0, 0.0, 0.0), roll=0.0) -> None:
        """The far end goes to `tip`; the fists follow the trunk as near as the length allows."""
        tip = np.asarray(tip, float)
        wanted = pose.joint("DEF-spine.003") + np.array(self.middle) + np.asarray(away, float)
        up = unit(wanted - tip)
        right = tip + up * self.length
        upper = Rotation.from_rotvec(up * np.radians(self.roll + roll)).apply(unit(UP - up * up[1]))
        grasp(pose, "R", right, up, self.right, upper if self.flat else None)
        grasp(pose, "L", right + up * self.second, up * self.thumb, self.left, ease=0.35)


# Sweep: seven phases in the space of the body, which goes a step to the left and comes back.

SWEEP_BODY = {
    # hips x, y, z, lean, turn, side
    0.00: [-0.03, -0.03, -0.01, 13, -13, 2], 0.115: [0.04, -0.045, 0.01, 17, 13, -2],
    0.21: [-0.03, -0.03, -0.01, 13, -14, 2], 0.315: [0.045, -0.05, 0.015, 19, 14, -2],
    0.42: [0.03, -0.03, 0.0, 12, 0, -1], 0.52: [-0.03, -0.035, 0.0, 14, -15, 2],
    0.645: [0.05, -0.055, 0.02, 20, 17, -3], 0.74: [0.03, -0.03, 0.01, 13, 13, -1],
    0.84: [0.02, -0.02, 0.0, 10, 9, -1], 0.92: [-0.03, -0.03, 0.0, 9, -4, 1],
}
SWEEP_TIP = {
    # x, height, z of the end of the straw
    0.00: [-0.36, 0.05, 0.62], 0.025: [-0.34, 0.0, 0.64], 0.075: [0.02, 0.0, 0.76],
    0.12: [0.36, 0.01, 0.70], 0.145: [0.38, 0.09, 0.68], 0.20: [-0.22, 0.10, 0.62],
    0.23: [-0.30, 0.0, 0.66], 0.28: [0.06, 0.0, 0.80], 0.325: [0.42, 0.01, 0.72],
    0.355: [0.40, 0.08, 0.70], 0.45: [0.0, 0.09, 0.66], 0.52: [-0.36, 0.05, 0.60],
    0.545: [-0.36, 0.0, 0.62], 0.60: [0.02, 0.0, 0.79], 0.65: [0.45, 0.01, 0.74],
    0.675: [0.44, 0.09, 0.72], 0.70: [0.30, 0.0, 0.72], 0.72: [0.30, 0.055, 0.72],
    0.742: [0.29, 0.0, 0.72], 0.83: [0.26, 0.0, 0.71], 0.88: [0.10, 0.06, 0.67],
    0.95: [-0.22, 0.09, 0.63],
}
STEP = 0.17
SWEEP_HAFT = Haft(BROOM, 0.26, (-0.13, 0.04, 0.38), (-0.5, -0.4, -0.8), (0.93, -0.36, 0.1), flat=False)
HOE_HAFT = Haft(HOE, -0.25, (-0.15, -0.03, 0.34), (-0.37, -0.2, -0.91), (0.74, -0.65, -0.17))
RAKE_HAFT = Haft(RAKE, -0.25, (-0.19, -0.03, 0.34), (-0.37, -0.2, -0.91), (0.74, -0.65, -0.17))
SHOVEL_HAFT = Haft(SHOVEL, -0.25, (-0.15, -0.02, 0.40), (-0.47, -0.6, -0.65), (0.5, -0.8, 0.1), -1.0)


def _steps(t: float):
    """Offsets of the two feet and of the body: left and right go, right and left come back."""
    out = []
    for go, back in ((0.375, 0.925), (0.455, 0.845)):
        x = keys({go: 0.0, go + 0.075: STEP, back: STEP, back + 0.075: 0.0}, t, loop=False)[0]
        lift = 0.055 * (bump(t, go, go + 0.075) + bump(t, back, back + 0.075))
        out.append(np.array([x, lift, 0.0]))
    body = keys({0.36: 0.0, 0.52: STEP, 0.85: STEP, 1.0: 0.0}, t, loop=False)[0]
    return out[0], out[1], body


def sweep(t: float) -> Pose:
    pose = standing(t, 3)
    left, right, away = _steps(t)
    x, y, z, lean, turn, side = keys(SWEEP_BODY, t + 0.012, smooth=True)
    work_body(pose, (x + away, y, z), lean, turn, side)
    tip = keys(SWEEP_TIP, t) + np.array([away, 0, 0])
    # The hands stay in the middle of the body: the straw makes the wide arc.
    SWEEP_HAFT.put(pose, tip, (0.22 * (tip[0] - away), 0.0, 0.0))
    rest = bump(t, 0.68, 0.90)
    pose.look_at(tip + np.array([0.25 * rest, 0.55 * rest, 0.6 * rest]), 0.75)
    pose.plant(feet(), left, right)
    return pose


# Hoe: three strokes that come nearer, then the clods are broken with the edge.

HOE_BODY = {
    0.00: [0.0, -0.05, -0.01, 12, -4, 0], 0.09: [-0.01, -0.02, -0.04, 1, -9, 1],
    0.155: [0.02, -0.12, 0.03, 20, 3, -1], 0.27: [0.0, -0.09, -0.07, 14, -7, 1],
    0.36: [-0.01, -0.02, -0.04, 0, -11, 1], 0.425: [0.025, -0.13, 0.035, 22, 5, -2],
    0.54: [0.0, -0.10, -0.08, 15, -9, 1], 0.625: [0.0, -0.04, -0.04, 5, -9, 1],
    0.685: [0.02, -0.12, 0.02, 20, 2, 0], 0.79: [0.0, -0.09, -0.06, 14, -7, 1],
    0.90: [0.01, -0.08, -0.01, 15, -3, 0],
}
HOE_TIP = {
    0.00: [0.12, 0.10, 0.74], 0.085: [0.08, 0.55, 1.04], 0.105: [0.08, 0.56, 0.98],
    0.155: [0.12, -0.01, 0.86], 0.175: [0.12, -0.01, 0.845], 0.275: [0.11, -0.01, 0.56],
    0.355: [0.12, 0.60, 0.98], 0.375: [0.12, 0.61, 1.02], 0.425: [0.18, -0.01, 0.86],
    0.445: [0.18, -0.01, 0.845], 0.55: [0.16, -0.01, 0.53], 0.62: [0.11, 0.42, 0.98],
    0.637: [0.11, 0.43, 0.98], 0.685: [0.13, -0.01, 0.80], 0.705: [0.13, -0.01, 0.79],
    0.785: [0.12, 0.0, 0.54], 0.83: [0.12, 0.09, 0.66], 0.86: [0.12, 0.0, 0.68],
    0.915: [0.12, 0.0, 0.57], 0.955: [0.12, 0.04, 0.64],
}


def hoe_row(t: float) -> Pose:
    pose = standing(t, 3)
    x, y, z, lean, turn, side = keys(HOE_BODY, t + 0.012, smooth=True)
    work_body(pose, (x, y, z), lean, turn, side)
    tip = keys(HOE_TIP, t)
    lift = np.clip(tip[1], 0.0, 1.0)
    HOE_HAFT.put(pose, tip, (0.0, 0.04 * lift, 0.06 * lift))
    pose.look_at((tip[0], 0.0, 0.85), 0.7)
    pose.plant(feet())
    return pose


# Rake: long pulls towards the feet, each on its own strip, and a shake to free the teeth.

RAKE_BODY = {
    0.00: [0.0, -0.05, 0.0, 9, 0, 0], 0.08: [0.02, -0.09, 0.07, 19, 8, -1],
    0.24: [-0.01, -0.06, -0.09, 3, -11, 1], 0.36: [0.03, -0.10, 0.075, 20, 11, -2],
    0.54: [-0.02, -0.07, -0.10, 2, -13, 2], 0.65: [0.01, -0.08, 0.04, 15, 3, 0],
    0.78: [-0.01, -0.05, -0.07, 4, -9, 1], 0.88: [0.0, -0.04, -0.03, 6, -5, 0],
}
RAKE_TIP = {
    0.00: [0.12, 0.13, 0.82], 0.065: [0.12, 0.05, 0.97], 0.09: [0.12, 0.0, 0.98],
    0.25: [0.08, 0.0, 0.53], 0.285: [0.11, 0.10, 0.62], 0.35: [0.30, 0.07, 0.97],
    0.375: [0.30, 0.0, 0.98], 0.55: [0.13, 0.0, 0.50], 0.585: [0.08, 0.10, 0.60],
    0.64: [0.0, 0.05, 0.93], 0.665: [0.0, 0.0, 0.95], 0.79: [0.07, 0.0, 0.54],
    0.825: [0.08, 0.10, 0.58], 0.85: [0.08, 0.01, 0.58], 0.875: [0.08, 0.085, 0.59],
    0.90: [0.08, 0.01, 0.59], 0.93: [0.09, 0.03, 0.62],
}


def rake_yard(t: float) -> Pose:
    pose = standing(t, 3)
    x, y, z, lean, turn, side = keys(RAKE_BODY, t + 0.012, smooth=True)
    work_body(pose, (x, y, z), lean, turn, side)
    tip = keys(RAKE_TIP, t)
    RAKE_HAFT.put(pose, tip)
    pose.look_at((tip[0], 0.0, 0.55 * tip[2] + 0.42), 0.7)
    pose.plant(feet())
    return pose


# Shovel: the weight goes on the blade, the legs lift, the trunk throws to the left.

SHOVEL_BODY = {
    0.00: [0.0, -0.06, 0.0, 14, 0, 0], 0.06: [0.0, -0.05, -0.03, 10, -4, 0],
    0.12: [0.02, -0.20, 0.08, 27, 2, -1], 0.17: [0.02, -0.23, 0.10, 30, 3, -1],
    0.24: [-0.01, -0.22, -0.04, 27, -3, 0], 0.32: [-0.01, -0.09, -0.05, 9, -3, 2],
    0.375: [-0.03, -0.07, -0.04, 5, -10, 4], 0.435: [0.05, -0.06, 0.0, 8, 40, -3],
    0.48: [0.05, -0.06, 0.0, 9, 42, -3], 0.56: [0.0, -0.07, 0.0, 14, 3, 0],
    0.62: [0.02, -0.21, 0.08, 28, 2, -1], 0.665: [0.02, -0.24, 0.105, 31, 3, -1],
    0.73: [-0.01, -0.22, -0.04, 27, -3, 0], 0.80: [-0.01, -0.09, -0.05, 9, -4, 2],
    0.845: [-0.03, -0.07, -0.04, 4, -12, 4], 0.90: [0.055, -0.06, 0.0, 7, 44, -4],
    0.94: [0.05, -0.06, 0.0, 9, 38, -3],
}
SHOVEL_TIP = {
    0.00: [0.12, 0.22, 0.70], 0.06: [0.10, 0.26, 0.62], 0.115: [0.10, -0.05, 0.70],
    0.165: [0.10, -0.15, 0.74], 0.185: [0.10, -0.15, 0.75], 0.245: [0.10, 0.06, 0.92],
    0.32: [0.10, 0.44, 0.98], 0.37: [0.04, 0.50, 1.00], 0.435: [0.80, 0.72, 0.72],
    0.465: [0.94, 0.72, 0.48], 0.50: [0.86, 0.58, 0.50], 0.565: [0.18, 0.25, 0.68],
    0.615: [0.14, -0.05, 0.71], 0.66: [0.14, -0.16, 0.75], 0.68: [0.14, -0.16, 0.76],
    0.735: [0.14, 0.06, 0.92], 0.80: [0.13, 0.46, 0.98], 0.84: [0.05, 0.52, 1.00],
    0.90: [0.82, 0.78, 0.70], 0.925: [0.95, 0.77, 0.46], 0.955: [0.80, 0.56, 0.54],
}


def shovel_heap(t: float) -> Pose:
    pose = standing(t, 3)
    x, y, z, lean, turn, side = keys(SHOVEL_BODY, t + 0.01, smooth=True)
    work_body(pose, (x, y, z), lean, turn, side)
    tip = keys(SHOVEL_TIP, t)
    # Over the heap the blade turns and lets the earth fall.
    SHOVEL_HAFT.put(pose, tip, roll=-35.0 * (bump(t, 0.42, 0.53) + bump(t, 0.885, 0.985)))
    pose.look_at((tip[0], max(tip[1], 0.0), tip[2]), 0.7)
    pose.plant(feet())
    return pose


# On both knees, the left hand on the floor: long strokes, circles, a look at the result.


@lru_cache(maxsize=1)
def _knees() -> Pose:
    """Both knees on the floor, the trunk still upright."""
    right = base().pose("Fixing_Kneeling", 0.5)
    left = mirrored(right)
    pose = feet()
    pose.place[1] = right.place[1] * np.array([0.0, 1.0, 1.0])
    for source, side in ((right, "R"), (left, "L")):
        for bone in ("thigh", "shin", "foot", "toe"):
            i = pose.index(f"DEF-{bone}.{side}")
            pose.local[i] = source.local[i]
    pose.update()
    return pose


SCRUB_BODY = {
    0.00: [0.0, -0.01, 0.0, 61, 0, 0], 0.10: [0.0, 0.01, 0.06, 71, 6, -1],
    0.19: [0.0, -0.01, -0.02, 61, -4, 0], 0.29: [0.0, 0.01, 0.065, 72, 7, -1],
    0.38: [0.0, -0.01, -0.02, 61, -5, 1], 0.50: [-0.015, 0.0, 0.03, 68, -5, 3],
    0.62: [-0.015, -0.01, 0.01, 64, -4, 3], 0.74: [0.0, -0.01, 0.0, 63, -3, 1],
    0.87: [0.0, -0.03, -0.05, 53, -2, 0],
}
SCRUB_HAND = {
    0.00: [-0.12, 0.0, 0.52], 0.10: [-0.06, 0.0, 0.76], 0.19: [-0.14, 0.0, 0.50],
    0.29: [-0.12, 0.0, 0.78], 0.38: [-0.20, 0.0, 0.52], 0.44: [-0.27, 0.0, 0.62],
    0.49: [-0.20, 0.0, 0.71], 0.54: [-0.12, 0.0, 0.63], 0.59: [-0.19, 0.0, 0.54],
    0.64: [-0.27, 0.0, 0.62], 0.69: [-0.20, 0.0, 0.70], 0.75: [-0.13, 0.0, 0.62],
    0.83: [-0.17, 0.0, 0.50], 0.90: [-0.17, 0.0, 0.48],
}


def scrub_knee(t: float) -> Pose:
    pose = _knees().copy()
    x, y, z, lean, turn, side = keys(SCRUB_BODY, t + 0.012, smooth=True)
    work_body(pose, (x, y, z - 0.03), lean, turn, side)
    hand = keys(SCRUB_HAND, t, smooth=True)
    hand[1] = 0.0
    grasp(pose, "R", hand, (0.85, 0.12, 0.45), (-1.0, 0.1, -0.5))
    lay(pose, "L", (0.20, -0.03, 0.46), UP, (0.15, 0.0, 1.0), (0.8, 0.1, -0.5), 4.0)
    rest = bump(t, 0.76, 0.99)
    pose.look_at((hand[0] * 0.6, 0.0, hand[2] + 0.12 * rest), 0.55 + 0.15 * rest)
    pose.plant(_knees(), knees=0.0)
    return pose


# Crouching over the row: two fruits, one looked at, both laid in the basket on the left.


@lru_cache(maxsize=1)
def _crouch() -> Pose:
    """The left knee low and the right one up, so that the way to the basket is free."""
    pose = mirrored(base().pose("Farm_PlantSeed", 0.36))
    # The arms start hanging, as everywhere else.
    for side in "LR":
        for bone in ("shoulder", "upper_arm", "forearm", "hand"):
            i = pose.index(f"DEF-{bone}.{side}")
            pose.local[i] = feet().local[i]
    pose.update()
    return pose


PICK_BODY = {
    0.00: [0.0, 0.0, 0.0, -4, -2, 0], 0.13: [0.0, -0.01, 0.04, 13, 4, 0],
    0.21: [0.0, -0.01, 0.04, 13, 4, 0], 0.32: [0.0, 0.0, 0.0, -8, 6, 0],
    0.44: [0.02, 0.0, 0.01, 4, 26, -5], 0.50: [0.02, 0.0, 0.01, 4, 25, -5],
    0.63: [-0.01, -0.01, 0.04, 15, -4, 2], 0.71: [-0.01, -0.01, 0.04, 14, -4, 2],
    0.84: [0.02, 0.0, 0.01, 5, 25, -5], 0.89: [0.02, 0.0, 0.01, 3, 23, -4],
}
PICK_HAND = {
    0.00: [0.02, 0.27, 0.44], 0.12: [0.04, 0.12, 0.54], 0.16: [0.05, 0.095, 0.56],
    0.195: [0.03, 0.10, 0.55], 0.22: [0.03, 0.13, 0.54], 0.32: [0.04, 0.42, 0.46],
    0.375: [0.06, 0.43, 0.45], 0.45: [0.27, 0.33, 0.38], 0.48: [0.31, 0.26, 0.36],
    0.515: [0.27, 0.34, 0.38], 0.605: [-0.06, 0.15, 0.56], 0.645: [-0.10, 0.095, 0.59],
    0.69: [-0.11, 0.10, 0.575], 0.715: [-0.10, 0.13, 0.56], 0.785: [0.06, 0.32, 0.48],
    0.845: [0.26, 0.32, 0.38], 0.87: [0.30, 0.25, 0.36], 0.91: [0.25, 0.34, 0.38]
}
PICK_CURL = {
    0.00: 16.0, 0.12: 14.0, 0.17: 40.0, 0.465: 40.0, 0.495: 10.0, 0.62: 14.0, 0.67: 42.0,
    0.86: 42.0, 0.89: 10.0,
}


def pick_ground(t: float) -> Pose:
    pose = _crouch().copy()
    x, y, z, lean, turn, side = keys(PICK_BODY, t + 0.015, smooth=True)
    work_body(pose, (x, y, z), lean, turn, side)
    hand = keys(PICK_HAND, t)
    # Looking at the fruit, the palm turns up for a moment.
    show = bump(t, 0.24, 0.42)
    normal = unit((-0.55 - 0.5 * show, 1.0 - 0.9 * show, -0.25))
    curl = keys(PICK_CURL, t)[0]
    lay(pose, "R", hand, normal, (0.35, -0.75 + 0.75 * show, 0.75), (-1.0, -0.35, 0.35), curl)
    tilt = 0.015 * (bump(t, 0.44, 0.52) + bump(t, 0.83, 0.90))
    rim = np.array([0.40, 0.27 - tilt, 0.20])
    lay(pose, "L", rim, (0.45, 1.0, 0.0), (0.2, -0.55, 1.0), (0.9, 0.0, -0.6), 30.0)
    basket = bump(t, 0.38, 0.56) + bump(t, 0.76, 0.96)
    gaze = hand * (1 - basket) + np.array([0.33, 0.15, 0.33]) * basket
    pose.look_at(gaze, 0.65)
    pose.plant(_crouch(), knees=0.35)
    return pose


CLIPS = {
    "Sweep": Gesture(sweep, 8.4, at=0.075, hand="both", tool="broom", tip=-BROOM),
    "Hoe_Row": Gesture(hoe_row, 7.2, at=0.16, hand="both", tool="hoe", tip=-HOE),
    "Rake_Yard": Gesture(rake_yard, 7.4, at=0.17, hand="both", tool="rake", tip=-RAKE),
    "Shovel_Heap": Gesture(shovel_heap, 8.0, at=0.165, hand="both", tool="shovel", tip=-SHOVEL),
    "Scrub_Knee": Gesture(scrub_knee, 6.0, at=0.10, tool="rolling_cloth"),
    "Pick_Ground": Gesture(pick_ground, 9.6, at=0.165),
}
