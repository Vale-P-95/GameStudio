"""Work before the body and above it: lines, racks, shelves, ropes, a crank, a wall, a net."""

import numpy as np

from carry import mix
from ground import bump, feet, grasp, lay, standing, work_body
from rig import UP, Gesture, Pose, keys, rot, unit

RIGHT_OUT = (-0.8, -0.7, -0.3)
LEFT_OUT = (0.8, -0.7, -0.3)


def pinch(pose: Pose, side: str, point, fingers, normal, pole, curl=34.0) -> None:
    """Finger tips closed on something at `point`; `normal` is where the back of the hand looks."""
    fingers = unit(fingers)
    point = np.asarray(point, float) - fingers * 0.045
    lay(pose, side, point, normal, fingers, pole, curl)


# A cloth over the line: up with both hands, smoothed, one peg on the left and one on the right.

LINE = np.array([0.0, 1.65, 0.40])
CLOTH_BODY = {
    0.00: [0.0, -0.02, -0.02, 9, 0, 0], 0.07: [0.0, -0.03, -0.02, 12, 0, 0],
    0.17: [0.0, 0.0, 0.01, -3, 2, 0], 0.26: [0.0, 0.0, 0.01, -2, -3, 1],
    0.37: [0.01, -0.01, 0.0, 2, 5, -1], 0.47: [0.03, 0.0, 0.01, -3, 9, -3],
    0.57: [0.0, -0.01, 0.0, 2, -4, 1], 0.68: [-0.035, 0.0, 0.01, -3, -11, 3],
    0.78: [0.0, -0.02, 0.0, 3, 0, 0], 0.87: [0.0, -0.045, 0.0, 12, 2, 0],
}
CLOTH_LEFT = {
    0.00: [0.13, 1.03, 0.36], 0.07: [0.15, 1.00, 0.36], 0.155: [0.24, 1.72, 0.37],
    0.19: [0.25, 1.69, 0.42], 0.27: [0.31, 1.67, 0.42], 0.31: [0.30, 1.66, 0.40],
    0.385: [0.13, 1.08, 0.25], 0.41: [0.13, 1.07, 0.25], 0.47: [0.31, 1.68, 0.38],
    0.505: [0.31, 1.655, 0.38], 0.56: [0.27, 1.62, 0.38], 0.70: [0.24, 1.60, 0.38],
    0.77: [0.20, 1.56, 0.38], 0.88: [0.20, 1.10, 0.39], 0.92: [0.18, 1.08, 0.38],
}
CLOTH_RIGHT = {
    0.00: [-0.13, 1.02, 0.36], 0.07: [-0.15, 0.99, 0.36], 0.16: [-0.24, 1.72, 0.37],
    0.195: [-0.25, 1.69, 0.42], 0.28: [-0.24, 1.67, 0.42], 0.33: [-0.10, 1.64, 0.40],
    0.49: [-0.06, 1.64, 0.40], 0.53: [-0.10, 1.60, 0.36], 0.595: [-0.13, 1.08, 0.25],
    0.62: [-0.13, 1.07, 0.25], 0.68: [-0.31, 1.68, 0.38], 0.715: [-0.31, 1.655, 0.38],
    0.775: [-0.24, 1.58, 0.38], 0.89: [-0.21, 1.08, 0.39], 0.93: [-0.18, 1.06, 0.38],
}


def hang_cloth(t: float) -> Pose:
    pose = standing(t, 3)
    x, y, z, lean, turn, side = keys(CLOTH_BODY, t + 0.012, smooth=True)
    work_body(pose, (x, y - 0.018, z), lean, turn, side)
    left, right = keys(CLOTH_LEFT, t), keys(CLOTH_RIGHT, t)
    for name, hand, out, pole in (("L", left, 1, LEFT_OUT), ("R", right, -1, RIGHT_OUT)):
        high = np.clip((hand[1] - 1.05) / 0.5, 0.0, 1.0)
        fingers = (-0.45 * out, 0.15 + 0.75 * high, 1.0 - 0.45 * high)
        pinch(pose, name, hand, fingers, (0.55 * out, 0.8 - 0.5 * high, -0.6 * high), pole, 30.0)
    # The eyes follow the hand that works.
    on_left = bump(t, 0.33, 0.56)
    on_right = bump(t, 0.55, 0.77)
    both = (left + right) / 2
    gaze = both * (1 - on_left - on_right) + left * on_left + right * on_right
    pose.look_at(gaze, 0.6)
    pose.plant(feet())
    return pose


# Fish on a rack: from the basket on the right, up with both hands, two hooks.

FISH_BODY = {
    0.00: [0.0, -0.03, 0.0, 6, -8, 1], 0.075: [-0.04, -0.09, 0.0, 20, -30, 4],
    0.13: [-0.04, -0.09, 0.0, 19, -29, 4], 0.23: [0.0, -0.02, 0.0, 2, -2, 0],
    0.32: [0.02, 0.0, 0.02, -3, 6, -1], 0.41: [0.02, 0.0, 0.02, -2, 5, -1],
    0.49: [0.0, -0.03, 0.0, 5, -8, 1], 0.565: [-0.045, -0.10, 0.0, 21, -32, 4],
    0.62: [-0.045, -0.10, 0.0, 20, -31, 4], 0.71: [0.0, -0.02, 0.0, 2, -4, 0],
    0.80: [-0.02, 0.0, 0.02, -3, -5, 1], 0.90: [-0.01, 0.0, 0.01, -1, -4, 1],
}
FISH_RIGHT = {
    0.00: [-0.25, 1.10, 0.32], 0.075: [-0.43, 0.82, 0.32], 0.115: [-0.43, 0.80, 0.32],
    0.145: [-0.40, 0.87, 0.33], 0.23: [-0.10, 1.18, 0.34], 0.315: [0.05, 1.64, 0.38],
    0.345: [0.06, 1.60, 0.42], 0.395: [0.05, 1.60, 0.41], 0.44: [-0.05, 1.50, 0.33],
    0.56: [-0.44, 0.82, 0.30], 0.605: [-0.45, 0.80, 0.30], 0.635: [-0.42, 0.87, 0.32],
    0.71: [-0.14, 1.18, 0.34], 0.795: [-0.13, 1.64, 0.38], 0.825: [-0.13, 1.60, 0.42],
    0.88: [-0.13, 1.60, 0.41], 0.93: [-0.16, 1.42, 0.34],
}
FISH_LEFT = {
    0.00: [0.20, 1.06, 0.30], 0.09: [0.15, 1.02, 0.30], 0.17: [0.10, 1.06, 0.34],
    0.23: [0.07, 1.10, 0.36], 0.315: [0.15, 1.50, 0.38], 0.345: [0.15, 1.47, 0.41],
    0.42: [0.15, 1.40, 0.41], 0.50: [0.19, 1.12, 0.33], 0.57: [0.15, 1.02, 0.30],
    0.655: [0.08, 1.06, 0.34], 0.71: [0.03, 1.10, 0.36], 0.795: [-0.02, 1.50, 0.38],
    0.825: [-0.02, 1.47, 0.41], 0.87: [0.02, 1.36, 0.42], 0.91: [0.04, 1.38, 0.42],
}


def hang_fish(t: float) -> Pose:
    pose = standing(t, 3)
    x, y, z, lean, turn, side = keys(FISH_BODY, t + 0.012, smooth=True)
    work_body(pose, (x, y - 0.018, z), lean, turn, side)
    right, left = keys(FISH_RIGHT, t), keys(FISH_LEFT, t)
    high = np.clip((right[1] - 1.05) / 0.5, 0.0, 1.0)
    low = np.clip((1.05 - right[1]) / 0.2, 0.0, 1.0)
    fingers = (0.3 - 0.5 * low, 0.1 + 0.8 * high - 0.8 * low, 0.9 - 0.4 * high)
    pinch(pose, "R", right, fingers, (-0.6, 0.7 - 0.4 * high, -0.6 * high), RIGHT_OUT, 36.0)
    # The left hand holds the body of the fish from below.
    lift = np.clip((left[1] - 1.05) / 0.45, 0.0, 1.0)
    lay(pose, "L", left, (0.75, -0.35, -0.5 * lift), (-0.5, 0.3 + 0.6 * lift, 0.8), LEFT_OUT, 24.0)
    pose.look_at(right, 0.65)
    pose.plant(feet())
    return pose


# A shelf: the thing is turned, pushed back, looked at from a step of the head away, touched again.

SHELF_BODY = {
    0.00: [0.0, 0.0, -0.02, 1, 0, 0], 0.14: [0.0, 0.0, 0.03, 4, 9, 0],
    0.30: [0.005, 0.0, 0.035, 5, 12, -1], 0.42: [0.0, 0.0, 0.03, 4, 8, 0],
    0.54: [0.0, -0.005, -0.055, -4, -4, 3], 0.66: [0.0, -0.005, -0.05, -4, -5, 4],
    0.76: [0.0, 0.0, 0.03, 4, 9, 0], 0.85: [0.0, 0.0, 0.03, 4, 9, 0],
}
SHELF_RIGHT = {
    0.00: [-0.17, 1.16, 0.32], 0.13: [-0.10, 1.52, 0.42], 0.17: [-0.075, 1.50, 0.45],
    0.24: [-0.06, 1.50, 0.44], 0.30: [-0.08, 1.50, 0.48], 0.35: [-0.075, 1.50, 0.47],
    0.40: [-0.09, 1.50, 0.45], 0.52: [-0.15, 1.20, 0.27], 0.66: [-0.14, 1.21, 0.27],
    0.75: [-0.09, 1.52, 0.43], 0.785: [-0.075, 1.50, 0.45], 0.83: [-0.06, 1.50, 0.46],
    0.87: [-0.08, 1.51, 0.44],
}
SHELF_LEFT = {
    0.00: [0.20, 1.18, 0.32], 0.11: [0.21, 1.46, 0.36], 0.15: [0.21, 1.46, 0.38],
    0.42: [0.21, 1.46, 0.38], 0.55: [0.18, 1.14, 0.28], 0.65: [0.18, 1.14, 0.28],
    0.77: [0.20, 1.46, 0.38], 0.88: [0.20, 1.46, 0.38],
}


def reach_shelf(t: float) -> Pose:
    pose = standing(t, 3)
    x, y, z, lean, turn, side = keys(SHELF_BODY, t + 0.012, smooth=True)
    work_body(pose, (x, y - 0.018, z), lean, turn, side)
    right, left = keys(SHELF_RIGHT, t), keys(SHELF_LEFT, t)
    twist = keys({0.0: 0.0, 0.17: 0.0, 0.24: 0.35, 0.31: -0.1, 0.42: 0.0, 0.785: 0.0, 0.83: 0.3,
                  0.89: 0.0}, t)[0]
    high = np.clip((right[1] - 1.2) / 0.28, 0.0, 1.0)
    lay(pose, "R", right, (-0.9, 0.15, -0.3 - twist), (0.35 + twist, 0.55 - 0.25 * high, 0.85),
        RIGHT_OUT, 24.0)
    up = np.clip((left[1] - 1.14) / 0.30, 0.0, 1.0)
    lay(pose, "L", left, (0.6 * (1 - up), 0.35 + 0.65 * up, -0.35), (-0.3, 0.5 - 0.2 * up, 1.0),
        LEFT_OUT, 20.0)
    look = bump(t, 0.44, 0.74)
    pose.look_at((-0.03, 1.55, 0.50), 0.75)
    pose.rotate("DEF-head", rot("z", -9.0 * look))
    pose.plant(feet())
    return pose


# Ropes, hand over hand: each hand closes far, comes with the body, opens and goes over the other.


def _hand_over_hand(t: float, beats: int, first: float, uneven: float):
    """Phase 0..1 of one hand: 0-0.56 it pulls, then it goes back for more rope."""
    x = beats * t + first + uneven * np.sin(2 * np.pi * t + 1.0) / (2 * np.pi)
    return x % 1.0


PULL = 0.56


def _pull(x: float) -> float:
    """1 far, 0 near; slow to take the weight, then quick."""
    return keys({0.0: 1.0, 0.07: 0.97, 0.30: 0.50, 0.51: 0.03, PULL: 0.0, 0.66: 0.14,
                 0.88: 0.92, 0.97: 1.0}, x)[0]


def _open(x: float) -> float:
    """How far a hand is off the rope."""
    return keys({0.0: 0.0, PULL: 0.0, 0.66: 0.6, 0.77: 1.0, 0.87: 0.7, 0.98: 0.0}, x)[0]


def haul_rope(t: float) -> Pose:
    pose = standing(t, 2)
    beats = 3
    phases = {"L": _hand_over_hand(t, beats, 0.0, 0.3), "R": _hand_over_hand(t, beats, 0.5, 0.3)}
    far = {side: _pull(x) for side, x in phases.items()}
    # The legs push: the hips go back and down as a hand comes in, the trunk turns with it.
    turn = 13.0 * (far["R"] - far["L"])
    effort = np.sin(4 * np.pi * beats * t)
    slow = np.sin(2 * np.pi * t)
    back = -0.10 - 0.025 * effort - 0.02 * slow
    work_body(pose, (0.012 * (far["L"] - far["R"]), -0.13 - 0.015 * effort, back),
              -5.0 - 2.5 * effort - 2.0 * slow, turn, 0.0)
    for side, out in (("L", 1.0), ("R", -1.0)):
        free = _open(phases[side])
        point = np.array([out * (0.012 + 0.09 * free), 1.05 + 0.07 * free,
                          0.28 + 0.23 * far[side]])
        grasp(pose, side, point, (out * 0.35, 0.10, 1.0), (out, -0.45, -0.35), ease=0.35)
        _loosen(pose, side, free)
    pose.look_at((0.0, 1.02, 1.6), 0.55)
    pose.plant(BRACED)
    return pose


def _braced() -> Pose:
    """The feet a little wider, the left one ahead against the pull."""
    pose = feet().copy()
    pose.move_hips((0.0, -0.08, -0.08))
    pose.plant(feet(), left=(0.0, 0.0, 0.10), right=(-0.02, 0.0, -0.06))
    return pose


BRACED = _braced()


def _loosen(pose: Pose, side: str, free: float) -> None:
    """Opens the fist by a share."""
    if free <= 0.0:
        return
    closed = pose.copy()
    pose.open_hand(side, 24.0)
    for i, bone in enumerate(pose.library.bones):
        if bone.endswith(side) and ("DEF-f_" in bone or "thumb" in bone):
            pose.local[i] = mix(closed.local[i], pose.local[i], free)
    pose.update()


def haul_down(t: float) -> Pose:
    pose = standing(t, 2)
    beats = 3
    phases = {"L": _hand_over_hand(t, beats, 0.0, 0.3), "R": _hand_over_hand(t, beats, 0.5, 0.3)}
    far = {side: _pull(x) for side, x in phases.items()}
    effort = np.sin(4 * np.pi * beats * t)
    slow = np.sin(2 * np.pi * t)
    lift = far["L"] - far["R"]
    work_body(pose, (-0.012 * lift, -0.075 - 0.03 * effort - 0.015 * slow, -0.03),
              4.0 + 3.5 * effort + 2.0 * slow, -8.0 * lift, 4.0 * lift)
    for side, out in (("L", 1.0), ("R", -1.0)):
        free = _open(phases[side])
        height = 0.98 + 0.80 * far[side]
        point = np.array([out * (0.012 + 0.10 * free), height, 0.42 - 0.05 * free])
        grasp(pose, side, point, (0.0, 1.0, 0.12), (out, -0.6, -0.3))
        _loosen(pose, side, free)
    top = max(far["L"], far["R"])
    pose.look_at((0.0, 1.75 + 0.5 * top, 0.75), 0.6)
    pose.plant(feet())
    return pose


# A windlass: down with the weight of the trunk, up with the legs, two turns that are not alike.

AXLE = np.array([-0.19, 0.95, 0.46])
CRANK = 0.28


def turn_crank(t: float) -> Pose:
    pose = standing(t, 2)
    # Quick when it goes down in front, slow under and up; the second turn is heavier.
    whole = 2 * np.pi * t
    angle = 2 * whole + 0.30 * np.sin(2 * whole + 0.4) + 0.22 * np.sin(whole)
    high, ahead = np.cos(angle), np.sin(angle)
    grip = AXLE + CRANK * np.array([0.0, high, ahead])
    soon = angle + 0.25
    work_body(pose, (-0.04, -0.10 + 0.055 * np.cos(soon), 0.0 + 0.045 * np.sin(soon)),
              17.0 - 7.0 * np.cos(soon) + 7.0 * np.sin(soon), -22.0 + 4.0 * np.sin(soon),
              2.0 + 2.0 * np.cos(soon))
    grasp(pose, "R", grip + [-0.065, 0.0, 0.0], (1.0, 0.0, 0.0), (-1.0, -0.15, -0.6))
    # The forearm goes along the handle: the left fist cannot find its own turn, so it rolls with
    # the crank, forward above and down below.
    roll = 0.7 * (1.0 - np.cos(angle - 0.3))
    front = (-0.15, -np.sin(roll), np.cos(roll))
    grasp(pose, "L", grip + [0.065, 0.0, 0.0], (-1.0, -0.25, 0.25), (0.9, -0.5, 0.1), front)
    pose.look_at(AXLE + [0.0, -0.05, 0.45], 0.5)
    pose.plant(feet())
    return pose


# Limewash: long strokes up and down beside each other, then the brush goes to the bucket.

WALL_Z = 0.55
PAINT_BODY = {
    0.00: [-0.01, -0.10, 0.0, 17, -14, 2], 0.05: [-0.02, -0.16, 0.0, 27, -26, 4],
    0.11: [-0.02, -0.15, 0.0, 26, -25, 4], 0.21: [0.0, 0.0, 0.02, -1, 4, 0],
    0.35: [0.0, -0.12, 0.03, 18, 8, 0], 0.48: [0.0, 0.0, 0.02, -2, 6, 0],
    0.60: [0.015, -0.12, 0.03, 18, 11, -1], 0.73: [0.02, 0.0, 0.02, -2, 11, -1],
    0.86: [0.01, -0.09, 0.02, 14, 9, 0], 0.93: [0.0, -0.03, -0.02, 5, -2, 1],
}
PAINT_TIP = {
    # the end of the bristles
    0.00: [-0.38, 0.60, 0.36], 0.045: [-0.42, 0.42, 0.33], 0.07: [-0.42, 0.40, 0.33],
    0.09: [-0.43, 0.44, 0.31], 0.12: [-0.38, 0.62, 0.36], 0.215: [-0.14, 1.52, 0.47],
    0.24: [-0.13, 1.60, 0.55], 0.35: [-0.13, 0.94, 0.55], 0.365: [-0.12, 0.92, 0.55],
    0.475: [-0.03, 1.58, 0.55], 0.49: [-0.02, 1.60, 0.55], 0.61: [-0.02, 0.92, 0.55],
    0.625: [0.0, 0.90, 0.55], 0.73: [0.08, 1.55, 0.55], 0.745: [0.09, 1.57, 0.55],
    0.85: [0.09, 1.02, 0.55], 0.87: [0.08, 0.99, 0.54], 0.92: [-0.04, 1.02, 0.46],
}
PAINT_UP = {
    # where the bristles point: they trail behind the hand
    0.00: [0.05, -0.15, 1.0], 0.045: [0.05, -0.55, 0.85], 0.09: [0.05, -0.55, 0.85],
    0.155: [0.10, 0.1, 1.0], 0.235: [0.15, 0.75, 0.65], 0.34: [0.15, 0.85, 0.52],
    0.38: [0.25, 0.55, 0.80], 0.47: [0.25, 0.50, 0.85], 0.51: [0.15, 0.78, 0.62],
    0.60: [0.15, 0.85, 0.52], 0.64: [0.25, 0.55, 0.80], 0.73: [0.25, 0.50, 0.85],
    0.77: [0.15, 0.78, 0.62], 0.86: [0.15, 0.80, 0.60], 0.93: [0.1, 0.35, 0.93],
}
BRUSH = 0.24


def paint_wall(t: float) -> Pose:
    pose = standing(t, 3)
    x, y, z, lean, turn, side = keys(PAINT_BODY, t + 0.012, smooth=True)
    work_body(pose, (x, y, z - 0.03), lean, turn, side)
    tip, up = keys(PAINT_TIP, t), unit(keys(PAINT_UP, t))
    grasp(pose, "R", tip - up * BRUSH, up, (-1.0, -0.45, -0.3))
    # The left arm hangs and balances, and lifts a little when the right one goes down.
    dip = bump(t, -0.04, 0.17) + bump(t, 0.96, 1.17)
    arm = pose.joint("DEF-upper_arm.L")
    rest = arm + np.array([0.10 + 0.06 * dip, -0.47, 0.13 + 0.05 * dip])
    pose.open_hand("L", 26.0)
    pose.reach("DEF-upper_arm.L", "DEF-forearm.L", "DEF-hand.L", rest, (0.5, -0.1, -1.0))
    pose.look_at(tip + np.array([0.0, 0.05, 0.05]), 0.6)
    pose.plant(feet())
    return pose


# A nail in the wall: three taps to set it, the left hand away, three blows, the next nail.

NAIL = np.array([-0.16, 1.30, 0.50])
HAMMER = 0.24
# Phase of each blow, how far the hammer goes back (degrees), how far the nail still sticks out.
BLOWS = ((0.12, 26, 0.055), (0.19, 24, 0.050), (0.265, 32, 0.045), (0.42, 62, 0.030),
         (0.515, 66, 0.016), (0.62, 74, 0.004))


def _swing(t: float) -> float:
    """Degrees the hammer is back from the head of the nail."""
    table = {0.0: 38.0, 0.05: 34.0, 0.32: 20.0, 0.70: 30.0, 0.80: 22.0, 0.92: 26.0}
    for phase, back, _ in BLOWS:
        lift = 0.030 if back < 50 else 0.040
        table[phase - lift] = float(back)
        table[phase] = 0.0
        table[phase + 0.012] = 3.0
    return keys(table, t)[0]


def hammer_wall(t: float) -> Pose:
    pose = standing(t, 3)
    swing = _swing(t)
    soon = _swing(t + 0.012)
    strong = keys({0.0: 0.0, 0.30: 0.0, 0.38: 1.0, 0.63: 1.0, 0.72: 0.0}, t)[0]
    fetch = bump(t, 0.72, 1.0)
    share = soon / 74.0
    work_body(pose, (0.05, -0.03 - 0.02 * strong * (1 - share), 0.02 + 0.03 * strong * (1 - share)),
              4.0 - 8.0 * share * strong + 7.0 * fetch, 4.0 - 14.0 * share * strong + 4.0 * fetch,
              1.0 + 2.0 * share * strong)
    out = keys({0.0: 0.055, **{p + 0.002: d for p, _, d in BLOWS}, 0.66: 0.004, 0.72: 0.055}, t)[0]
    # The hammer turns about the wrist first and about the elbow in the strong blows.
    turn = np.radians(swing)
    up = np.array([0.04, np.cos(turn), -np.sin(turn)])
    front = np.array([0.0, np.sin(turn), np.cos(turn)])
    head = NAIL + np.array([0.0, 0.0, -out - 0.06])
    fist = head - np.array([0.01, HAMMER, 0.0])
    # The forearm goes back about the elbow, less than the hammer: the wrist does the rest.
    arm = np.array([-0.02, 0.04, 0.26])
    fist += rot("x", -swing * (0.40 + 0.25 * strong)) @ arm - arm
    fist += np.array([-0.04, -0.13, -0.05]) * fetch
    grasp(pose, "R", fist, up, (-0.35, -1.0, -0.25), front)
    left = keys({0.0: [-0.125, 1.27, 0.43], 0.285: [-0.125, 1.27, 0.43], 0.35: [0.10, 1.22, 0.47],
                 0.66: [0.10, 1.22, 0.47], 0.78: [0.17, 0.98, 0.20], 0.84: [0.17, 0.97, 0.20],
                 0.95: [-0.125, 1.27, 0.42]}, t)
    flat = keys({0.0: 0.0, 0.29: 0.0, 0.35: 1.0, 0.65: 1.0, 0.74: 0.0}, t)[0]
    fingers = np.array([-0.55, 0.35, 0.75]) * (1 - flat) + np.array([-0.25, 1.0, 0.1]) * flat
    normal = np.array([0.6, 0.35, -0.6]) * (1 - flat) + np.array([0.0, 0.0, -1.0]) * flat
    pinch(pose, "L", left, fingers, normal, (0.8, -0.8, -0.2), 38.0 - 32.0 * flat)
    pocket = bump(t, 0.70, 0.92)
    pose.look_at(NAIL * (1 - pocket) + np.array([0.15, 0.95, 0.35]) * pocket, 0.65)
    pose.plant(feet())
    return pose


# A net on a pole: the needle goes round the thread, through, and the knot is pulled tight.

KNOT = np.array([0.02, 1.25, 0.38])
NEEDLE = 0.05
MEND_RIGHT = {
    # from the knot to the point of the needle
    0.00: [-0.05, 0.02, -0.03], 0.05: [-0.01, 0.05, 0.01], 0.09: [0.03, 0.02, 0.03],
    0.13: [0.01, -0.035, 0.01], 0.17: [-0.05, -0.02, -0.03], 0.25: [-0.24, -0.05, -0.12],
    0.28: [-0.25, -0.05, -0.12], 0.36: [-0.05, 0.03, -0.03], 0.40: [0.0, 0.055, 0.01],
    0.45: [0.045, 0.015, 0.03], 0.49: [0.015, -0.04, 0.01], 0.53: [-0.05, -0.02, -0.03],
    0.62: [-0.21, 0.07, -0.13], 0.65: [-0.22, 0.075, -0.13], 0.68: [-0.18, 0.05, -0.12],
    0.71: [-0.23, 0.08, -0.14], 0.80: [-0.15, -0.05, -0.12], 0.90: [-0.13, -0.05, -0.11],
}
MEND_BODY = {
    0.00: [0.0, -0.01, 0.0, 6, 0, 0], 0.10: [0.005, -0.01, 0.01, 8, 5, -1],
    0.27: [-0.01, -0.01, -0.02, 3, -9, 2], 0.42: [0.005, -0.01, 0.01, 8, 5, -1],
    0.64: [-0.015, -0.005, -0.025, 1, -10, 2], 0.80: [0.01, -0.015, -0.01, 5, 4, -2],
    0.90: [0.015, -0.015, -0.005, 5, 5, -2],
}


def mend_net(t: float) -> Pose:
    pose = standing(t, 3)
    x, y, z, lean, turn, side = keys(MEND_BODY, t + 0.012, smooth=True)
    work_body(pose, (x, y, z), lean, turn, side)
    # The left hand gives a little to each pull, then slides to the next mesh and back.
    left = KNOT + keys(
        {0.0: [0.055, 0.0, -0.02], 0.20: [0.055, 0.0, -0.02], 0.27: [0.075, 0.005, -0.03],
         0.37: [0.055, 0.0, -0.02], 0.57: [0.055, 0.0, -0.02], 0.64: [0.085, 0.01, -0.03],
         0.74: [0.07, 0.0, -0.02], 0.83: [0.12, -0.10, -0.02], 0.89: [0.12, -0.10, -0.02],
         0.97: [0.055, 0.0, -0.02]}, t)
    pinch(pose, "L", left, (-0.6, 0.35, 0.75), (0.65, 0.3, -0.6), LEFT_OUT, 36.0)
    tip = KNOT + keys(MEND_RIGHT, t, smooth=True)
    loop = bump(t, 0.0, 0.17) + bump(t, 0.35, 0.54)
    up = unit((-0.45, 0.85 - 0.35 * loop, -0.35))
    grasp(pose, "R", tip + up * NEEDLE, up, RIGHT_OUT)
    check = bump(t, 0.74, 0.98)
    pose.look_at(KNOT + np.array([0.08, -0.08, 0.0]) * check, 0.75)
    pose.plant(feet())
    return pose


CLIPS = {
    "Hang_Cloth": Gesture(hang_cloth, 8.4, at=0.235, hand="both"),
    "Hang_Fish": Gesture(hang_fish, 7.6, at=0.36),
    "Reach_Shelf": Gesture(reach_shelf, 7.0, at=0.24),
    "Haul_Rope": Gesture(haul_rope, 6.4, at=0.01, hand="both"),
    "Haul_Down": Gesture(haul_down, 7.2, at=0.01, hand="both"),
    "Turn_Crank": Gesture(turn_crank, 7.4, at=0.25, hand="both"),
    "Paint_Wall": Gesture(paint_wall, 9.0, at=0.285, tool="brush", tip=BRUSH),
    "Hammer_Wall": Gesture(hammer_wall, 7.0, at=0.42, tool="nail_hammer", tip=HAMMER),
    "Mend_Net_Standing": Gesture(mend_net, 7.4, at=0.11, tool="needle", tip=-NEEDLE),
}
