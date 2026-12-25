"""Rests and small gestures: what people do between one job and the next, or while they talk.

The breaks start and end exactly in the first pose of Idle_Loop (Idle_Staff_Loop for who leans on
a staff); the breath of that clip goes on under every gesture.
"""

import numpy as np

from carry import Goal, act, ease, finger_shape, hand_of, held, laid, travel
from rig import FRONT, UP, Gesture, base, keys, rot, unit

BREATH = base().seconds("Idle_Loop")
# How far over a surface the bones of a flat hand are (m).
PALM = 0.035


def _breathing(t: float, seconds: float, clip="Idle_Loop"):
    """The clip of rest at phase t of a gesture, with a whole number of breaths in it."""
    return base().pose(clip, (t * max(1, round(seconds / BREATH))) % 1.0)


def _head(pose, right: float, up: float, ahead: float) -> np.ndarray:
    """A point that follows the head, from its joint (m)."""
    turn = pose.turn[pose.index("DEF-head")]
    rest = pose.library_front()
    side = np.array([-1.0, 0.0, 0.0])
    front = turn @ rest
    across = unit(side - front * (front @ side))
    return pose.joint("DEF-head") + across * right + np.cross(front, across) * -up + front * ahead


def _hip_hand(pose, side: str) -> Goal:
    """The hand on the hip bone, thumb behind, elbow out."""
    out = 1.0 if side == "L" else -1.0
    point = pose.joint("DEF-hips") + np.array([out * 0.19, 0.12, 0.04])
    return laid(
        pose, side, point, (out, 0.25, 0.1), (-out * 0.25, -0.55, 0.8), (out, 0.1, -0.75), 22.0
    )


# --- Breaks ------------------------------------------------------------------------------------


def wipe_brow(t: float):
    """The back of the right hand goes across the forehead; a breath out, and the arm drops."""
    pose = _breathing(t, 4.0)
    act(
        pose, t, False,
        x={0.0: 0, 0.25: 0.025, 0.65: 0.03, 1.0: 0},
        roll={0.0: 0, 0.28: 2, 0.65: 2, 1.0: 0},
        lean={0.0: 0, 0.10: 3, 0.34: -4, 0.56: -3, 0.70: 6, 0.82: 4, 1.0: 0},
        turn={0.0: 0, 0.28: 5, 0.52: -4, 0.80: 0},
        up={0.0: 0, 0.16: -8, 0.32: -5, 0.54: 5, 0.68: -7, 0.84: -3, 1.0: 0},
        gaze={0.0: 0, 0.30: -7, 0.52: 9, 0.70: 3, 1.0: 0},
        tilt={0.0: 0, 0.30: 5, 0.52: -4, 0.80: 0},
    )

    def on_brow() -> Goal:
        along = ease((t - 0.33) / 0.22)
        point = _head(pose, -0.09 + 0.16 * along, 0.225 - 0.015 * along, 0.095 - 0.025 * along)
        # The back of the hand faces the skin.
        back = (0.10 - 0.45 * along, -0.15, -1.0)
        return laid(pose, "R", point, back, (1.0, 0.30, 0.25 - 0.1 * along), (-1.0, -0.2, 0.3), 18.0)

    travel(pose, "R", t, [
        (0.02, None), (0.34, on_brow, (-0.08, 0.0, 0.16)), (0.56, on_brow),
        (0.88, None, (-0.13, 0.0, 0.02)),
    ])
    return pose


def look_around(t: float):
    """The eyes go first, then the head, then the trunk: to the left, and long to the right."""
    pose = _breathing(t, 4.8)
    act(
        pose, t, False,
        x={0.0: 0, 0.20: 0.035, 0.36: 0.035, 0.56: -0.040, 0.78: -0.040, 1.0: 0},
        roll={0.0: 0, 0.20: 3, 0.36: 3, 0.56: -3, 0.78: -3, 1.0: 0},
        turn={0.0: 0, 0.06: 0, 0.24: 13, 0.36: 12, 0.58: -17, 0.78: -18, 0.98: 0},
        gaze={0.0: 0, 0.17: 38, 0.27: 34, 0.34: 40, 0.52: -36, 0.62: -33, 0.76: -41, 0.95: 0},
        up={0.0: 0, 0.18: 4, 0.34: 1, 0.44: -4, 0.56: 6, 0.78: 8, 0.96: 0},
        lean={0.0: 0, 0.55: 0, 0.70: 5, 0.80: 4, 1.0: 0},
        side={0.0: 0, 0.20: -2, 0.36: -2, 0.58: 2, 0.78: 2, 1.0: 0},
    )
    # The far look to the right comes with a hand on the hip.
    hip = lambda: _hip_hand(pose, "L")
    travel(pose, "L", t, [(0.34, None), (0.54, hip, (0.08, 0, 0.03)), (0.80, hip), (0.98, None)])
    return pose


def stretch_back(t: float):
    """Both hands on the small of the back: the hips go forward, the chest opens, and lets go."""
    pose = _breathing(t, 4.9)
    act(
        pose, t, False,
        z={0.0: 0, 0.10: -0.01, 0.40: 0.055, 0.62: 0.06, 0.80: -0.005, 1.0: 0},
        y={0.0: 0, 0.20: -0.022, 0.45: -0.024, 0.62: -0.024, 0.80: -0.015, 1.0: 0},
        lean={0.0: 0, 0.12: 5, 0.24: 4, 0.42: -17, 0.52: -18, 0.62: -19, 0.80: 5, 1.0: 0},
        turn={0.0: 0, 0.38: 0, 0.48: 6, 0.60: -6, 0.72: 0},
        side={0.0: 0, 0.38: 0, 0.48: -3, 0.60: 3, 0.74: 0},
        up={0.0: 0, 0.14: -7, 0.26: -5, 0.44: 10, 0.62: 13, 0.80: -9, 1.0: 0},
        tilt={0.0: 0, 0.40: 0, 0.50: 5, 0.61: -5, 0.74: 0},
    )

    def kidney(side: str) -> Goal:
        out = 1.0 if side == "L" else -1.0
        i = pose.index("DEF-spine.001")
        trunk = pose.turn[i] @ still.turn[i].T
        point = pose.at[i] + trunk @ np.array([out * 0.12, 0.03, -0.165])
        normal, fingers = trunk @ np.array([out * 0.35, 0.1, -1.0]), trunk @ np.array([-out * 0.8, -0.75, 0])
        return laid(pose, side, point, normal, fingers, (out, -0.35, -0.8), 16.0)

    still = base().pose("Idle_Loop", 0.0)
    travel(pose, "R", t, [
        (0.05, None), (0.26, lambda: kidney("R"), (-0.10, 0, -0.03)), (0.70, lambda: kidney("R")),
        (0.92, None, (-0.10, 0, 0)),
    ])
    travel(pose, "L", t, [
        (0.09, None), (0.31, lambda: kidney("L"), (0.13, 0, -0.03)), (0.72, lambda: kidney("L")),
        (0.96, None, (0.12, 0, 0)),
    ])
    return pose


def rub_hands(t: float):
    """The palms rub each other before the belt, four strokes that die out, and come apart."""
    pose = _breathing(t, 3.6)
    act(
        pose, t, False,
        y={0.0: 0, 0.28: -0.015, 0.70: -0.015, 1.0: 0},
        lean={0.0: 0, 0.24: 7, 0.40: 5, 0.62: 7, 0.90: 0},
        turn={0.0: 0, 0.30: 2, 0.37: -2, 0.46: 2, 0.55: -1.5, 0.72: 0},
        up={0.0: 0, 0.22: -9, 0.62: -5, 0.76: 4, 1.0: 0},
        gaze={0.0: 0, 0.55: 0, 0.74: 10, 0.95: 0},
        x={0.0: 0, 0.30: -0.015, 0.70: 0.015, 1.0: 0},
    )
    rub = keys({0.24: 0, 0.30: 1, 0.37: -1, 0.44: 0.9, 0.51: -0.8, 0.59: 0.6, 0.68: 0}, t, loop=False)[0]
    chest = pose.joint("DEF-spine.003")
    middle = np.array([-0.01, chest[1] - 0.17, chest[2] + 0.33])
    along = unit((0.05, 0.42, 1.0))

    def palm(side: str) -> Goal:
        out = 1.0 if side == "L" else -1.0
        normal = np.array([out, 0.25 * out, 0.0])
        point = middle + unit(normal) * PALM + along * rub * out * 0.045
        return laid(pose, side, point, normal, along + [-out * 0.10, 0, 0], (out, -0.75, -0.6), 7.0)

    travel(pose, "R", t, [
        (0.04, None), (0.24, lambda: palm("R"), (-0.03, 0, 0.08)), (0.70, lambda: palm("R")),
        (0.95, None, (-0.05, 0, 0.05)),
    ])
    travel(pose, "L", t, [
        (0.02, None), (0.24, lambda: palm("L"), (0.05, 0, 0.08)), (0.68, lambda: palm("L")),
        (0.97, None, (0.06, 0, 0.05)),
    ])
    return pose


def shift_weight(t: float):
    """The weight goes to the left leg, rests there, and comes back through the right one."""
    pose = _breathing(t, 3.7)
    act(
        pose, t, False,
        x={0.0: 0, 0.08: -0.012, 0.30: 0.075, 0.55: 0.070, 0.80: -0.030, 1.0: 0},
        y={0.0: 0, 0.16: -0.020, 0.30: -0.006, 0.55: -0.008, 0.68: -0.024, 0.82: -0.004, 1.0: 0},
        z={0.0: 0, 0.30: 0.03, 0.55: 0.03, 0.85: 0.0},
        roll={0.0: 0, 0.30: 7, 0.55: 7, 0.80: -3, 1.0: 0},
        side={0.0: 0, 0.12: 2, 0.34: -3, 0.55: -3, 0.82: 1.5, 1.0: 0},
        turn={0.0: 0, 0.32: -6, 0.55: -6, 0.82: 3, 1.0: 0},
        lean={0.0: 0, 0.16: 3, 0.38: -2, 0.66: 3, 1.0: 0},
        gaze={0.0: 0, 0.22: 14, 0.44: 10, 0.66: -6, 1.0: 0},
        up={0.0: 0, 0.16: -5, 0.40: 3, 0.64: -5, 1.0: 0},
        tilt={0.0: 0, 0.34: 4, 0.55: 3, 0.85: 0},
    )
    # The right hand hitches the belt while the weight is on the left.
    belt = lambda: laid(
        pose, "R", pose.joint("DEF-hips") + [-0.15, 0.10 + tug, 0.17], (-0.45, 0.2, 1.0),
        (0.75, -0.65, 0.1), (-1.0, -0.2, -0.6), 34.0,
    )
    tug = keys({0.40: 0, 0.46: 0.022, 0.53: 0.0}, t, loop=False)[0]
    travel(pose, "R", t, [
        (0.12, None), (0.38, belt, (-0.07, 0, 0.06)), (0.57, belt), (0.86, None, (-0.06, 0, 0.04)),
    ])
    return pose


# --- With a staff in the right hand -------------------------------------------------------------


def _on_staff(pose, elbow=(0.0, 0.0, 0.0)) -> None:
    """The staff stands on the ground: the fist stays where Idle_Staff_Loop starts."""
    still = base().pose("Idle_Staff_Loop", 0.0)
    fist = hand_of(still, "R")
    fist.pole = fist.pole + np.asarray(elbow, float)
    travel(pose, "R", 0.0, [(0.0, lambda: fist), (1.0, lambda: fist)])


def staff_shift(t: float):
    """Off the staff onto the left leg, then all the weight against it."""
    pose = _breathing(t, 4.4, "Idle_Staff_Loop")
    act(
        pose, t, False,
        x={0.0: 0, 0.26: 0.055, 0.40: 0.050, 0.62: -0.055, 0.80: -0.055, 1.0: 0},
        y={0.0: 0, 0.14: -0.020, 0.28: -0.008, 0.50: -0.034, 0.64: -0.022, 0.80: -0.024, 1.0: 0},
        z={0.0: 0, 0.40: 0.01, 0.62: 0.045, 0.80: 0.045, 1.0: 0},
        roll={0.0: 0, 0.28: 5, 0.40: 5, 0.62: -7, 0.80: -7, 1.0: 0},
        side={0.0: 0, 0.28: -3, 0.40: -2, 0.64: 6, 0.80: 6, 1.0: 0},
        turn={0.0: 0, 0.28: 4, 0.42: 3, 0.64: -7, 0.80: -6, 1.0: 0},
        lean={0.0: 0, 0.14: 3, 0.30: -2, 0.62: 6, 0.80: 6, 1.0: 0},
        gaze={0.0: 0, 0.24: 15, 0.40: 12, 0.60: -5, 0.80: 8, 1.0: 0},
        up={0.0: 0, 0.16: -6, 0.30: 2, 0.50: -7, 0.68: 1, 1.0: 0},
        tilt={0.0: 0, 0.42: 0, 0.66: 5, 0.80: 5, 1.0: 0},
    )
    _on_staff(pose)
    hip = lambda: _hip_hand(pose, "L")
    travel(pose, "L", t, [(0.40, None), (0.60, hip, (0.08, 0, 0.03)), (0.78, hip), (0.98, None)])
    return pose


def staff_look(t: float):
    """Leaning on the staff, the left hand over the eyes: who is coming down the road?"""
    pose = _breathing(t, 4.9, "Idle_Staff_Loop")
    act(
        pose, t, False,
        x={0.0: 0, 0.30: -0.020, 0.75: -0.025, 1.0: 0},
        z={0.0: 0, 0.32: 0.045, 0.74: 0.050, 1.0: 0},
        y={0.0: 0, 0.15: -0.018, 0.32: -0.022, 0.74: -0.024, 1.0: 0},
        roll={0.0: 0, 0.32: -3, 0.74: -3, 1.0: 0},
        lean={0.0: 0, 0.32: 7, 0.50: 9, 0.74: 8, 1.0: 0},
        turn={0.0: 0, 0.32: 5, 0.46: 6, 0.68: -5, 0.80: -3, 1.0: 0},
        gaze={0.0: 0, 0.24: 14, 0.44: 18, 0.64: -14, 0.74: -15, 0.96: 0},
        up={0.0: 0, 0.12: -5, 0.30: 6, 0.50: 8, 0.74: 6, 0.88: -4, 1.0: 0},
        tilt={0.0: 0, 0.44: -3, 0.66: 3, 1.0: 0},
    )
    _on_staff(pose)

    def visor() -> Goal:
        point = _head(pose, -0.085, 0.26, 0.225)
        return laid(pose, "L", point, (0.10, 1.0, 0.30), (-0.95, 0.05, 0.35), (1.0, -0.35, 0.25), 9.0)

    travel(pose, "L", t, [
        (0.06, None), (0.31, visor, (0.08, 0, 0.14)), (0.74, visor), (0.97, None, (0.08, 0, 0.12)),
    ])
    return pose


# --- While one waits, eats or talks -------------------------------------------------------------


def warm_hands(t: float):
    """Palms to the fire, then the backs, a rub, and out again."""
    pose = _breathing(t, 7.5)
    act(
        pose, t, True,
        x={0.0: 0.015, 0.30: 0.025, 0.55: -0.025, 0.80: -0.01},
        y={0.0: -0.045, 0.30: -0.055, 0.55: -0.035, 0.75: -0.03},
        z={0.0: -0.03, 0.30: -0.035, 0.62: -0.015, 0.75: -0.01},
        roll={0.0: 1, 0.30: 2, 0.55: -2, 0.80: -1},
        lean={0.0: 15, 0.28: 19, 0.50: 15, 0.66: 9, 0.76: 9},
        turn={0.0: 2, 0.30: 3, 0.55: -4, 0.70: 0},
        up={0.0: -4, 0.28: -8, 0.50: 0, 0.62: 7, 0.76: 1},
        gaze={0.0: 0, 0.28: 4, 0.44: 0, 0.55: -16, 0.64: -14, 0.78: 0},
        knees={0.0: 0.1},
    )
    chest = pose.joint("DEF-spine.003")
    rub = keys({0.0: 0, 0.62: 0, 0.655: 1, 0.695: -1, 0.74: 0.8, 0.78: 0}, t)[0]

    def open_to(side: str, over: float) -> Goal:
        out = 1.0 if side == "L" else -1.0
        # The right hand stays nearer to the body and lower than the left.
        near = 0.0 if side == "L" else -0.045
        drift = keys({0.0: 0.0, 0.16: 0.03, 0.30: 0.01, 0.42: 0.035, 0.56: 0.0}, t)[0]
        point = np.array([out * 0.15, 0.87 + near * 0.6 + drift * 0.5, 0.50 + near + drift])
        if over < 0.5:
            normal, fingers = (out * 0.15, 0.55, -0.8), (-out * 0.08, 0.75, 0.75)
            return laid(pose, side, point, normal, fingers, (out, -0.75, -0.5), 8.0)
        normal, fingers = (-out * 0.15, -0.65, 0.7), (-out * 0.55, 0.35, 0.6)
        return laid(pose, side, point, normal, fingers, (out, -0.75, -0.5), 20.0)

    def rubbing(side: str) -> Goal:
        out = 1.0 if side == "L" else -1.0
        along = unit((0.05, 0.35, 1.0))
        middle = np.array([0.0, chest[1] - 0.20, chest[2] + 0.31])
        normal = np.array([out, 0.3 * out, 0.0])
        point = middle + unit(normal) * PALM + along * rub * out * 0.045
        return laid(pose, side, point, normal, along + [-out * 0.1, 0, 0], (out, -0.75, -0.6), 8.0)

    for side, late in (("L", 0.0), ("R", 0.025)):
        palms = lambda side=side: open_to(side, 0.0)
        backs = lambda side=side: open_to(side, 1.0)
        rubs = lambda side=side: rubbing(side)
        travel(pose, side, t, [
            (0.0, palms), (0.27 + late, palms), (0.38 + late, backs), (0.50 + late, backs),
            (0.62, rubs), (0.78, rubs), (0.91 + late, palms), (1.0, palms),
        ])
    return pose


def drink(t: float):
    """The mug rests at the chest, goes to the mouth for a long sip, and the sleeve wipes after."""
    pose = _breathing(t, 7.5)
    act(
        pose, t, True,
        x={0.0: 0.03, 0.25: 0.035, 0.45: 0.01, 0.70: -0.03, 0.88: -0.02},
        roll={0.0: 3, 0.25: 3, 0.50: 0, 0.70: -3, 0.88: -2},
        lean={0.0: 1, 0.22: 2, 0.32: -3, 0.44: -7, 0.52: -5, 0.64: 3, 0.80: 1},
        turn={0.0: 3, 0.25: 0, 0.50: 0, 0.75: -6, 0.90: 0},
        gaze={0.0: 14, 0.14: 10, 0.26: 0, 0.55: 0, 0.74: -16, 0.86: -13},
        up={0.0: 1, 0.17: -3, 0.26: -4, 0.42: 15, 0.48: 17, 0.60: -5, 0.76: 2},
    )
    chest = pose.joint("DEF-spine.003")

    def rest() -> Goal:
        sway = keys({0.0: 0.0, 0.12: -0.015, 0.70: 0.0, 0.85: 0.015}, t)[0]
        point = chest + np.array([-0.13, -0.16 + sway, 0.27])
        return held(pose, "R", point, (0.05, 1.0, 0.05), (0.75, 0, 0.65), (-0.7, -1.0, -0.45))

    def sip() -> Goal:
        tip = np.radians(keys({0.0: 0, 0.24: 8, 0.36: 34, 0.46: 58, 0.55: 12}, t)[0])
        up = np.array([0.0, np.cos(tip), -np.sin(tip)])
        front = np.array([1.0, 0.0, 0.0])
        # The rim, 5 cm over the fist and towards the face, stays on the lips.
        lips = _head(pose, 0.01, 0.085, 0.20)
        back = np.cross(front, up)
        rim = up * 0.05 - back * np.sign(back[2]) * 0.045
        return held(pose, "R", lips - rim - front * 0.075, up, front, (-1.0, -0.65, 0.25))

    travel(pose, "R", t, [
        (0.0, rest), (0.12, rest), (0.28, sip, (-0.02, 0, 0.05)), (0.52, sip),
        (0.70, rest, (-0.02, 0, 0.05)), (1.0, rest),
    ])

    def wipe() -> Goal:
        along = ease((t - 0.66) / 0.09)
        point = _head(pose, 0.03 - 0.12 * along, 0.085, 0.225 - 0.02 * along)
        return laid(pose, "L", point, (-0.1 + 0.4 * along, 0, -1.0), (-1.0, 0.25, 0.2), (1.0, -0.6, 0.3), 24.0)

    hip = lambda: _hip_hand(pose, "L")
    travel(pose, "L", t, [
        (0.0, hip), (0.47, hip), (0.66, wipe, (0.08, 0, 0.12)), (0.76, wipe),
        (0.94, hip, (0.10, 0, 0.10)), (1.0, hip),
    ])
    return pose


def count_goods(t: float):
    """The finger goes from one thing to the next, four of them, and the sum is told on a palm."""
    pose = _breathing(t, 7.5)
    # Where the finger points, from the left to the right, and how deep each tap is.
    spot = keys(
        {0.0: 0.20, 0.10: 0.20, 0.17: 0.06, 0.25: 0.06, 0.31: -0.12, 0.38: -0.12, 0.46: -0.34,
         0.57: -0.34, 0.84: 0.10}, t)[0]
    tap = keys(
        {0.0: 0.5, 0.05: 1, 0.11: 0, 0.17: 0.2, 0.215: 0.9, 0.27: 0, 0.31: 0.2, 0.35: 0.85, 0.41: 0,
         0.47: 0.3, 0.52: 1.0, 0.58: 0.1, 0.90: 0}, t)[0]
    act(
        pose, t, True,
        x={0.0: 0.035, 0.12: 0.03, 0.48: -0.035, 0.62: -0.02, 0.85: 0.025},
        roll={0.0: 3, 0.12: 2, 0.48: -3, 0.62: -2, 0.85: 2},
        lean={0.0: 9, 0.12: 7, 0.22: 9, 0.40: 8, 0.52: 11, 0.68: 0, 0.80: 1},
        turn={0.0: 11, 0.12: 10, 0.30: 3, 0.50: -9, 0.60: -7, 0.72: 2, 0.85: 3},
        gaze={0.0: 11, 0.11: 10, 0.20: 3, 0.35: -5, 0.50: -14, 0.60: -8, 0.72: 5, 0.82: 14, 0.92: 12},
        up={0.0: -14, 0.05: -17, 0.11: -13, 0.215: -17, 0.27: -13, 0.35: -16, 0.41: -13, 0.52: -18,
            0.64: -15, 0.76: 3, 0.86: 1},
        tilt={0.0: 0, 0.66: 0, 0.78: 6, 0.90: 2},
    )
    shoulder = pose.joint("DEF-upper_arm.R")
    chest = pose.joint("DEF-spine.003")

    def pointing() -> Goal:
        aim = np.array([spot, 0.80, 0.95])
        way = unit(aim - shoulder - np.array([0.0, 0.10, 0.0]))
        point = shoulder + way * (0.45 + 0.055 * tap) + np.array([0, 0.035 * (1 - tap), 0])
        return laid(pose, "R", point, (-0.35, 1.0, 0.2), way - UP * 0.22 * tap, (-0.8, -1.0, -0.2), "point")

    on_palm = chest + np.array([0.06, -0.20, 0.30])

    def sum_up() -> Goal:
        beat = keys({0.0: 0, 0.66: 0.6, 0.70: 0, 0.74: 1.0, 0.79: 0.0}, t)[0]
        point = on_palm + np.array([-0.085, 0.075 + 0.05 * beat, -0.035])
        return laid(pose, "R", point, (-0.65, 0.8, 0.1), (0.95, -0.55, 0.45), (-1.0, -0.6, -0.3), "point")

    travel(pose, "R", t, [
        (0.0, pointing), (0.56, pointing), (0.68, sum_up, (0, 0.02, 0.04)), (0.80, sum_up),
        (0.94, pointing), (1.0, pointing),
    ])
    left = lambda: laid(
        pose, "L", on_palm, (0.25, -1.0, -0.05), (-0.75, 0.12, 0.75), (0.9, -0.9, -0.5), 15.0
    )
    travel(pose, "L", t, [(0.0, left), (1.0, left)])
    return pose


def scatter_feed(t: float):
    """The left arm holds the bowl of feed; the right hand takes and throws, once near, once wide."""
    pose = _breathing(t, 7.5)
    act(
        pose, t, True,
        x={0.0: 0.03, 0.10: 0.035, 0.28: -0.035, 0.45: 0.0, 0.54: 0.03, 0.72: -0.05, 0.88: 0.0},
        y={0.0: -0.005, 0.26: -0.03, 0.48: -0.01, 0.72: -0.02, 0.90: -0.005},
        roll={0.0: 2, 0.10: 3, 0.28: -3, 0.54: 2, 0.72: -4, 0.90: 0},
        lean={0.0: 5, 0.10: 7, 0.27: 15, 0.40: 9, 0.52: 6, 0.70: 9, 0.88: 3},
        turn={0.0: 6, 0.12: 10, 0.29: -8, 0.42: -4, 0.54: 12, 0.72: -19, 0.88: -2},
        gaze={0.0: 5, 0.10: 6, 0.24: -4, 0.36: -8, 0.52: 7, 0.68: -14, 0.80: -8, 0.90: 8},
        up={0.0: -12, 0.10: -18, 0.26: -13, 0.40: -9, 0.52: -17, 0.70: -5, 0.88: -6},
    )
    hips = pose.joint("DEF-hips")
    bowl = np.array([0.10, hips[1] + 0.17, hips[2] + 0.31])

    def dip() -> Goal:
        dig = keys({0.0: 0, 0.04: 0.0, 0.10: 1.0, 0.15: 0, 0.47: 0, 0.52: 1.0, 0.57: 0}, t)[0]
        point = bowl + np.array([-0.02, 0.095 - 0.045 * dig, 0.0])
        fist = {0.0: 10, 0.08: 10, 0.13: 40, 0.20: 40, 0.35: 10, 0.50: 10, 0.55: 40, 0.75: 40, 0.90: 10}
        curl = keys(fist, t)[0]
        shape = float(round(curl))
        return laid(pose, "R", point, (-0.45, 0.8, -0.3), (0.75, -0.55, 0.45), (-1.0, -0.2, -0.7), shape)

    # Low from the left to the right, the fingers opening on the way.
    near = lambda: laid(
        pose, "R", (-0.30, 0.86, 0.43), (0.2, -0.9, -0.25), (-0.45, -0.25, 1.0), (-0.7, -0.6, -0.9), 6.0
    )
    wide = lambda: laid(
        pose, "R", (-0.58, 1.02, 0.28), (0.35, -0.9, -0.2), (-1.0, 0.1, 0.65), (-0.5, -0.8, -0.8), 5.0
    )
    calm = lambda: laid(
        pose, "R", (-0.29, 0.93, 0.27), (-0.9, 0.35, 0.1), (0.1, -0.35, 1.0), (-0.6, -0.5, -1.0), 20.0
    )
    travel(pose, "R", t, [
        (0.0, dip), (0.13, dip), (0.27, near, (0.03, 0.03, 0.13)), (0.31, near), (0.47, dip, (0, 0.05, 0.04)),
        (0.56, dip), (0.71, wide, (0.04, 0.02, 0.17)), (0.75, wide), (0.88, calm), (0.91, calm), (1.0, dip),
    ])
    # The forearm goes under the bowl, the hand closes on its far edge.
    under = lambda: laid(
        pose, "L", bowl + np.array([0.035, -0.06, 0.03]), (0.35, -1.0, 0.1), (-0.8, 0.2, 0.55),
        (0.9, -0.6, -0.7), 26.0,
    )
    travel(pose, "L", t, [(0.0, under), (1.0, under)])
    return pose


def greet(t: float):
    """A nod and the right hand up beside the head: three waves from the elbow, each smaller."""
    pose = _breathing(t, 2.9)
    act(
        pose, t, False,
        x={0.0: 0, 0.30: 0.025, 0.70: 0.025, 1.0: 0},
        roll={0.0: 0, 0.30: 2, 0.70: 2, 1.0: 0},
        lean={0.0: 0, 0.12: 2, 0.34: -3, 0.60: 3, 0.75: 1, 1.0: 0},
        side={0.0: 0, 0.32: -3, 0.65: -2, 1.0: 0},
        turn={0.0: 0, 0.32: 4, 0.68: 3, 1.0: 0},
        up={0.0: 0, 0.24: 7, 0.44: 4, 0.56: -9, 0.70: 3, 1.0: 0},
        tilt={0.0: 0, 0.34: 5, 0.68: 4, 1.0: 0},
    )
    wave = keys({0.26: 0, 0.35: 1.0, 0.44: -0.9, 0.52: 0.8, 0.60: -0.6, 0.68: 0.2}, t, loop=False)[0]

    def hand() -> Goal:
        shoulder = pose.joint("DEF-upper_arm.R")
        point = shoulder + np.array([-0.23 - 0.075 * wave, 0.27 - 0.012 * wave * wave, 0.24])
        fingers = (-0.12 - 0.42 * wave, 1.0, 0.08)
        return laid(pose, "R", point, (0.12, 0.05, -1.0), fingers, (-0.75, -1.0, 0.0), 9.0)

    travel(pose, "R", t, [
        (0.03, None), (0.31, hand, (-0.06, 0, 0.12)), (0.67, hand), (0.96, None, (-0.06, 0, 0.12)),
    ])
    return pose


def chat_point(t: float):
    """Talks with both hands, shows a place far to the right, and comes back to who listens."""
    pose = _breathing(t, 7.5)
    act(
        pose, t, True,
        x={0.0: 0.025, 0.22: 0.03, 0.42: -0.035, 0.62: -0.03, 0.80: 0.015},
        roll={0.0: 2, 0.22: 3, 0.42: -3, 0.62: -3, 0.82: 1},
        lean={0.0: 1, 0.10: 4, 0.20: 2, 0.42: -1, 0.60: 1, 0.76: 5, 0.88: 2},
        turn={0.0: 2, 0.20: 6, 0.42: -15, 0.60: -14, 0.78: 4, 0.90: 1},
        gaze={0.0: 2, 0.18: 4, 0.32: -34, 0.46: -30, 0.52: 0, 0.57: -24, 0.70: 7, 0.88: 0},
        up={0.0: 0, 0.06: -5, 0.12: 2, 0.18: -3, 0.36: 6, 0.60: 4, 0.72: -6, 0.80: 2, 0.92: -2},
        tilt={0.0: 3, 0.18: -2, 0.45: 0, 0.74: 6, 0.90: 4},
    )
    chest = pose.joint("DEF-spine.003")
    shoulder = pose.joint("DEF-upper_arm.R")
    beat = keys(
        {0.0: 0, 0.05: 1, 0.11: -0.5, 0.16: 0.8, 0.22: 0, 0.66: 0, 0.73: 1, 0.80: 0.2, 0.86: 0.7}, t
    )[0]

    def talk(side: str, share: float, open_out: float) -> Goal:
        out = 1.0 if side == "L" else -1.0
        point = chest + np.array([
            out * (0.17 + 0.06 * open_out), -0.22 - 0.045 * beat * share + 0.03 * open_out,
            0.29 + 0.02 * beat * share,
        ])
        # Half open to the listener, palms in and up.
        normal = (out * 0.75, -0.55 - 0.55 * open_out, 0.0)
        return laid(
            pose, side, point, normal, (-out * 0.25 + out * 0.45 * open_out, 0.28, 1.0),
            (out * 0.8, -1.0, -0.5), 17.0,
        )

    def far_away() -> Goal:
        nudge = keys({0.0: 0, 0.42: 0, 0.47: 1, 0.52: 0, 0.57: 0.7, 0.62: 0}, t)[0]
        way = unit((-0.75, 0.10 + 0.05 * nudge, 0.70))
        point = shoulder + way * (0.50 + 0.03 * nudge)
        return laid(pose, "R", point, (-0.25, 1.0, -0.15), way + UP * 0.05, (-0.4, -1.0, -0.3), "point")

    travel(pose, "R", t, [
        (0.0, lambda: talk("R", 1.0, 0.0)), (0.24, lambda: talk("R", 1.0, 0.0)),
        (0.41, far_away, (-0.03, 0, 0.05)), (0.60, far_away),
        (0.74, lambda: talk("R", 0.6, 1.0)), (0.83, lambda: talk("R", 0.6, 1.0)),
        (0.95, lambda: talk("R", 1.0, 0.0)), (1.0, lambda: talk("R", 1.0, 0.0)),
    ])
    hip = lambda: _hip_hand(pose, "L")
    travel(pose, "L", t, [
        (0.0, hip), (0.60, hip), (0.75, lambda: talk("L", 0.8, 1.0), (0.05, 0, 0.06)),
        (0.84, lambda: talk("L", 0.8, 1.0)), (0.97, hip, (0.05, 0, 0.06)), (1.0, hip),
    ])
    return pose


def rod_fishing(t: float):
    """Waits over the line: small twitches of the tip, a hopeful pull, and the rod comes down."""
    pose = _breathing(t, 10.0)
    act(
        pose, t, True,
        x={0.0: 0.03, 0.34: 0.03, 0.50: -0.01, 0.60: -0.03, 0.80: -0.02},
        y={0.0: -0.012, 0.52: -0.012, 0.58: -0.028, 0.72: -0.01},
        z={0.0: 0, 0.54: 0.01, 0.62: -0.03, 0.80: 0},
        roll={0.0: 3, 0.34: 3, 0.60: -2, 0.80: -1},
        lean={0.0: 4, 0.34: 5, 0.52: 9, 0.61: -3, 0.72: 0, 0.86: 5},
        turn={0.0: 0, 0.30: 2, 0.60: -6, 0.80: -1},
        gaze={0.0: 2, 0.14: 4, 0.22: 24, 0.31: 22, 0.38: 3, 0.60: 0, 0.86: -8, 0.94: 0},
        up={0.0: -7, 0.14: -6, 0.24: 1, 0.32: 0, 0.42: -10, 0.54: -11, 0.64: 0, 0.78: -6},
        tilt={0.0: 0, 0.78: 0, 0.86: 5, 0.95: 0},
    )
    chest = pose.joint("DEF-spine.003")
    # Degrees of the rod over the water.
    rise = np.radians(keys(
        {0.0: 19, 0.10: 18, 0.13: 23, 0.17: 18, 0.36: 19, 0.39: 25, 0.42: 19, 0.445: 23, 0.48: 18,
         0.54: 16, 0.61: 47, 0.68: 44, 0.82: 20}, t)[0])
    way = unit((0.10, np.tan(rise), 1.0))
    pull = keys({0.0: 0, 0.53: 0, 0.61: 1, 0.68: 0.9, 0.82: 0}, t)[0]
    right = chest + np.array([-0.145, -0.25 + 0.03 * pull, 0.24 - 0.05 * pull])
    front = np.cross(way, np.cross(UP, way))
    travel(pose, "R", t, [
        (0.0, lambda: held(pose, "R", right, way, front, (-0.9, -0.55, -0.9), free=True)),
        (1.0, lambda: held(pose, "R", right, way, front, (-0.9, -0.55, -0.9), free=True)),
    ])
    # The left hand is ahead on the same rod, the palm under it.
    left = right + way * 0.24
    fore = lambda: held(pose, "L", left, way, (0.9, -0.5, 0.0), (0.9, -0.9, -0.3), free=True)
    travel(pose, "L", t, [(0.0, fore), (1.0, fore)])
    return pose


CLIPS = {
    "Wipe_Brow": Gesture(wipe_brow, 4.4, loop=False, at=0.42),
    "Look_Around": Gesture(look_around, 4.8, loop=False, at=0.70, hand="L"),
    "Stretch_Back": Gesture(stretch_back, 4.9, loop=False, at=0.55, hand="both"),
    "Rub_Hands": Gesture(rub_hands, 3.6, loop=False, at=0.45, hand="both"),
    "Shift_Weight": Gesture(shift_weight, 3.7, loop=False, at=0.45),
    "Staff_Shift": Gesture(staff_shift, 4.4, loop=False, at=0.70),
    "Staff_Look": Gesture(staff_look, 4.9, loop=False, at=0.50),
    "Warm_Hands": Gesture(warm_hands, 7.5, at=0.16, hand="both"),
    "Drink": Gesture(drink, 7.5, at=0.42, tool="mug"),
    "Count_Goods": Gesture(count_goods, 7.5, at=0.35),
    "Scatter_Feed": Gesture(scatter_feed, 7.5, at=0.10),
    "Greet": Gesture(greet, 2.9, loop=False, at=0.45),
    "Chat_Point": Gesture(chat_point, 7.5, at=0.47),
    "Rod_Fishing": Gesture(rod_fishing, 10.0, at=0.10, tool="rod", tip=2.2),
}
