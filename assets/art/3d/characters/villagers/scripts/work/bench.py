"""Standing at a bench: cutting, kneading, planing, weighing, washing, writing, folding.

The top of the bench is at 0.85 m and its edge at z 0.30; the work lies around z 0.47. Every
gesture is a few tables of keys: the trunk, what each hand does, and where the eyes go.
"""

from functools import lru_cache

import numpy as np
from scipy.spatial.transform import Rotation

from rig import UP, Gesture, base, handle_axes, keys, rot, unit

BENCH = 0.85
# From the idle stance to a squarer one: the right foot comes up beside the left.
STANCE = {"left": (0.0, 0.0, -0.01), "right": (0.0, 0.0, 0.17)}
WIDE = {"left": (0.09, 0.0, -0.05), "right": (-0.11, 0.0, 0.16)}
# Elbows hang behind the hands and a little out.
BACK = np.array([-0.4, -0.4, -1.0])
POLE = {"R": np.array([-0.55, -0.75, -0.6]), "L": np.array([0.55, -0.75, -0.6])}


# --- the body -------------------------------------------------------------------------------


def _stand(t: float, breaths: int, trunk):
    """The idle stance facing the bench, breathing.

    `trunk` is [hips to the left, hips down, hips ahead] in metres, then [forward, to the left,
    to the right] in degrees, shared between hips and spine.
    """
    aside, down, ahead, lean, turn, tilt = trunk
    pose = base().pose("Idle_Loop", t * breaths % 1.0)
    pose.move_hips((aside, 0.024 - down, 0.06 + ahead))
    pose.turn_hips(lean=lean * 0.55, turn=4 + turn * 0.35, side=-aside * 40)
    # The idle pose looks a little to its right: the work is straight ahead.
    pose.bend(lean=lean * 0.45, turn=11 + turn * 0.65, side=5 + tilt + aside * 40)
    return pose


def _finish(pose, stance=STANCE, knees=0.2):
    pose.plant(base().pose("Idle_Loop", 0.0), stance["left"], stance["right"], knees=knees)
    return pose


def _shoulder_follows(pose, side: str, goal) -> None:
    """The shoulder blade goes along with a hand that reaches far."""
    joint = pose.joint(f"DEF-upper_arm.{side}")
    away = np.asarray(goal, float) - joint
    far = np.linalg.norm(away)
    share = np.clip((far - 0.44) / 0.18, 0.0, 1.0)
    share = share * share * (3 - 2 * share)
    root = pose.joint(f"DEF-shoulder.{side}")
    axis = np.cross(joint - root, away)
    by = Rotation.from_rotvec(unit(axis) * np.radians(16.0) * share).as_matrix()
    pose.rotate(f"DEF-shoulder.{side}", by)


@lru_cache(maxsize=None)
def _hinge(side: str):
    """In the upper arm: the axis the elbow bends about, and the straight forearm."""
    rest = base().pose("Idle_Loop", 0.0)
    a, b, c = (rest.index(f"DEF-{n}.{side}") for n in ("upper_arm", "forearm", "hand"))
    upper, lower = unit(rest.at[b] - rest.at[a]), unit(rest.at[c] - rest.at[b])
    axis = unit(np.cross(upper, lower))
    angle = np.arccos(np.clip(upper @ lower, -1, 1))
    straight = Rotation.from_rotvec(-axis * angle).as_matrix() @ rest.turn[b]
    return rest.turn[a].T @ axis, rest.turn[a].T @ straight


def _settle_arm(pose, side: str) -> None:
    """The elbow bends about its own axis, and the forearm shares the roll of the hand.

    `reach` only looks at where the bones point: without this all the roll ends in the wrist.
    """
    a, b, c = (pose.index(f"DEF-{n}.{side}") for n in ("upper_arm", "forearm", "hand"))
    parent = pose.library.parents[a]
    hand = pose.turn[c].copy()
    upper, lower = unit(pose.at[b] - pose.at[a]), unit(pose.at[c] - pose.at[b])
    axis_in, straight_in = _hinge(side)
    axis = unit(np.cross(upper, lower))
    now = pose.turn[a] @ axis_in
    now = unit(now - upper * (upper @ now))
    roll = np.arctan2(np.cross(now, axis) @ upper, now @ axis)
    arm = Rotation.from_rotvec(upper * roll).as_matrix() @ pose.turn[a]
    angle = np.arccos(np.clip(upper @ lower, -1, 1))
    forearm = Rotation.from_rotvec(axis * angle).as_matrix() @ arm @ straight_in
    # How far the hand is rolled about the forearm, from its place at rest.
    rest = Rotation.from_quat(pose.library.rest_turn[c]).as_matrix()
    turned = Rotation.from_matrix(hand @ (forearm @ rest).T).as_quat()
    half = 0.55 * _wrap(2 * np.arctan2(turned[:3] @ lower, turned[3]))
    forearm = Rotation.from_rotvec(lower * half).as_matrix() @ forearm
    pose.local[a] = pose.turn[parent].T @ arm
    pose.local[b] = arm.T @ forearm
    pose.local[c] = forearm.T @ hand
    pose.update()


def _wrap(angle: float) -> float:
    return (angle + np.pi) % (2 * np.pi) - np.pi


def _close(pose, side: str) -> None:
    """A tight fist; the left one mirrors the right, which holds a staff in the library."""
    if side == "R":
        pose.fist("R")
        return
    held = base().pose("Idle_Staff_Loop", 0.0)
    mirror = np.diag([-1.0, 1.0, 1.0])
    for i, bone in enumerate(pose.library.bones):
        if bone.endswith(".L") and ("DEF-f_" in bone or "thumb" in bone):
            pose.local[i] = mirror @ held.local[pose.index(bone[:-1] + "R")] @ mirror
    pose.update()


def _grip(pose, side: str, point, up, front, pole=None) -> None:
    """The hand closed on a handle whose front has to look somewhere."""
    _close(pose, side)
    _shoulder_follows(pose, side, point)
    pose.hold(side, point, up, front, POLE[side] if pole is None else pole)
    _settle_arm(pose, side)


def _grip_round(pose, side: str, point, up, pole=None, twist=0.0) -> None:
    """The hand closed on something round: the wrist follows the forearm, turned by `twist`."""
    _close(pose, side)
    _shoulder_follows(pose, side, point)
    pole = POLE[side] if pole is None else pole
    pose.hold(side, point, up, (0.0, -0.1, 1.0), pole, free=True)
    front = pose.turn[pose.index(f"DEF-hand.{side}")] @ handle_axes(pose.library, side)[1]
    front = Rotation.from_rotvec(unit(up) * np.radians(twist)).apply(front)
    pose.hold(side, point, up, front, pole)
    _settle_arm(pose, side)


def _loosen(pose, side: str, opening: dict) -> None:
    """Opens single fingers of a fist: {name: how much, from 0 to 1}."""
    rest = Rotation.from_quat(pose.library.rest_turn).as_matrix()
    for i, bone in enumerate(pose.library.bones):
        for name, share in opening.items():
            if bone.endswith(side) and name in bone:
                step = Rotation.from_matrix(pose.local[i].T @ rest[i]).as_rotvec() * share
                pose.local[i] = pose.local[i] @ Rotation.from_rotvec(step).as_matrix()
    pose.update()


def _lay(pose, side: str, point, normal, fingers, curl=14.0, floor=BENCH) -> None:
    """The palm on `point`; `curl` closes the fingers (degrees for each joint).

    The hand rises as much as it takes to keep its finger tips above `floor`.
    """
    pose.open_hand(side, float(curl))
    _shoulder_follows(pose, side, point)
    pose.palm(side, point, normal, fingers, POLE[side])
    under = floor + 0.012 - _lowest_tip(pose, side)
    # A soft corner: no jerk when the tips meet the wood.
    rise = 0.006 * np.logaddexp(0.0, under / 0.006)
    pose.palm(side, np.asarray(point, float) + UP * rise, normal, fingers, POLE[side])
    _settle_arm(pose, side)


def _lowest_tip(pose, side: str) -> float:
    heights = []
    for finger in ("f_index", "f_middle", "f_ring", "f_pinky", "thumb"):
        middle, last = (pose.joint(f"DEF-{finger}.0{n}.{side}") for n in (2, 3))
        heights.append(min(last[1], last[1] + 0.022 * unit(last - middle)[1]))
    return min(heights)


def _blade(heading, pitch: float, roll=0.0):
    """Handle and edge of a blade that points along `heading`, `pitch` degrees above the bench.

    The edge looks down; `roll` leans it (degrees about the handle).
    """
    flat = unit([heading[0], 0.0, heading[1]])
    p = np.radians(pitch)
    up = flat * np.cos(p) + UP * np.sin(p)
    edge = flat * np.sin(p) - UP * np.cos(p)
    return up, Rotation.from_rotvec(up * np.radians(roll)).apply(edge)


def _wave(t: float, turns: int, late=0.0) -> float:
    return np.sin(2 * np.pi * (turns * t - late))


# --- food -----------------------------------------------------------------------------------


def chop_board(t: float):
    """Four cuts, the left feeds the piece; then the blade pushes the slices aside."""
    cuts = (0.09, 0.205, 0.315, 0.44)
    heights = (0.10, 0.075, 0.085, 0.12)
    lift = {}
    for cut, high in zip(cuts, heights):
        lift |= {cut - 0.056: high * 0.75, cut - 0.028: high, cut: 0.0, cut + 0.014: 0.0}
    lift |= {0.53: 0.05, 0.60: 0.004, 0.72: 0.004, 0.80: 0.05, 0.93: 0.045}
    up_now = keys(lift, t)[0]
    trunk = keys({0.0: [0.0, 0.01, 0.0, 13, 2, 2], 0.08: [-0.01, 0.02, 0.0, 15, 5, 3],
                  0.18: [0.0, 0.01, 0.0, 14, 3, 2], 0.31: [-0.01, 0.02, 0.0, 15, 5, 3],
                  0.40: [0.0, 0.005, 0.0, 12, 0, 1], 0.45: [-0.015, 0.025, 0.01, 17, 7, 4],
                  0.60: [0.0, 0.015, 0.0, 14, 3, 2], 0.72: [-0.03, 0.015, 0.0, 13, -6, 4],
                  0.86: [0.01, 0.0, -0.01, 9, 0, 0]}, t)
    pose = _stand(t, 2, trunk)
    # The slices go to the right, under the flat of a leaning blade.
    x, z, roll = keys({0.0: [-0.03, 0.48, 0], 0.50: [-0.03, 0.48, 0], 0.59: [-0.04, 0.49, 22],
                       0.72: [-0.17, 0.46, 26], 0.82: [-0.12, 0.45, 8], 0.93: [-0.03, 0.48, 0]}, t)
    pitch = up_now * 300 - 9
    up, edge = _blade((0.88, 0.48), pitch, roll - 20)
    contact = np.array([x, 0.87 + up_now, z])
    _grip(pose, "R", contact - up * 0.10 - edge * 0.06, up, edge, BACK)
    # The knuckles stay a hand's width from the edge; each cut the piece moves on.
    feed = {0.0: [0.165, 0], 0.095: [0.165, 0], 0.16: [0.152, 0], 0.21: [0.152, 0],
            0.27: [0.140, 0], 0.32: [0.140, 0], 0.38: [0.128, 0], 0.45: [0.128, 0],
            0.53: [0.18, 0.03], 0.62: [0.22, 0.05], 0.80: [0.19, 0.02], 0.90: [0.165, 0]}
    left, off = keys(feed, t)
    # The piece lies across the blade: its near end is at the left hand.
    along = np.array([0.55, 0.0, -0.84])
    curl = keys({0.0: 34, 0.46: 34, 0.62: 18, 0.76: 16, 0.90: 34}, t)
    _lay(pose, "L", np.array([-0.03, 0.905 + off, 0.48]) + left * along, (0.2, 1, -0.2),
         (-0.55, -0.3, 0.8), curl[0])
    gaze = keys({0.0: [-0.01, 0.87, 0.48], 0.5: [-0.01, 0.87, 0.48], 0.72: [-0.16, 0.87, 0.47],
                 0.86: [0.10, 0.87, 0.48]}, t)
    pose.look_at(gaze, 0.62)
    return _finish(pose)


def gut_fish(t: float):
    """Slits the belly with short draws of the wrist, scrapes it, and turns the fish over."""
    trunk = keys({0.0: [0.0, 0.01, 0.0, 17, 2, 3], 0.12: [0.01, 0.02, 0.0, 20, 6, 5],
                  0.30: [-0.02, 0.02, 0.0, 20, 0, 4], 0.46: [-0.01, 0.02, 0.0, 19, 2, 6],
                  0.62: [0.02, 0.005, -0.01, 12, 4, -1], 0.74: [0.0, 0.01, 0.0, 14, 2, 1],
                  0.84: [0.01, 0.025, 0.0, 20, 5, 4]}, t)
    pose = _stand(t, 3, trunk)
    # Where the middle of the blade works: along the belly, from the head back to the tail.
    cut = keys({0.0: [0.0, 0.925, 0.44], 0.05: [0.03, 0.885, 0.455], 0.11: [0.015, 0.885, 0.452],
                0.14: [0.03, 0.885, 0.455], 0.20: [-0.02, 0.885, 0.452],
                0.23: [-0.005, 0.885, 0.455], 0.30: [-0.07, 0.888, 0.45],
                0.35: [-0.05, 0.93, 0.44], 0.39: [0.0, 0.892, 0.46], 0.45: [-0.05, 0.878, 0.42],
                0.48: [-0.02, 0.895, 0.46], 0.54: [-0.09, 0.875, 0.41], 0.62: [-0.12, 0.93, 0.41],
                0.74: [-0.10, 0.94, 0.42], 0.81: [0.02, 0.89, 0.44], 0.86: [0.01, 0.882, 0.47],
                0.90: [0.01, 0.884, 0.445], 0.95: [0.01, 0.92, 0.44]}, t)
    yaw, pitch, roll = keys(
        {0.0: [52, 4, -30], 0.05: [46, -4, -34], 0.11: [60, 0, -34], 0.14: [48, -4, -34],
         0.20: [62, 0, -34], 0.23: [50, -4, -34], 0.30: [66, 2, -32], 0.39: [44, -6, -40],
         0.45: [66, 0, -42], 0.48: [46, -6, -40], 0.54: [70, 0, -44], 0.62: [56, 16, -30],
         0.74: [54, 18, -28], 0.81: [48, -2, -26], 0.86: [40, -2, -28], 0.90: [50, 0, -28]}, t)
    heading = (np.sin(np.radians(yaw + 10)), np.cos(np.radians(yaw + 10)))
    up, edge = _blade(heading, pitch - 11, roll)
    _grip(pose, "R", cut + UP * 0.022 - up * 0.12 - edge * 0.015, up, edge, BACK)
    # The left keeps the head down, opens the belly with the thumb, then rolls the fish over.
    left = keys({0.0: [0.165, 0.915, 0.46], 0.30: [0.165, 0.915, 0.46], 0.38: [0.145, 0.915, 0.475],
                 0.55: [0.145, 0.915, 0.475], 0.62: [0.11, 0.945, 0.46], 0.68: [0.10, 0.955, 0.47],
                 0.75: [0.165, 0.915, 0.46]}, t)
    over = keys({0.0: 0, 0.30: 0, 0.38: -18, 0.55: -18, 0.60: -30, 0.68: 48, 0.76: 0}, t)[0]
    normal = rot("z", -over) @ np.array([0.2, 1.0, -0.2])
    curl = keys({0.0: 26, 0.55: 28, 0.62: 36, 0.68: 36, 0.75: 24}, t)[0]
    _lay(pose, "L", left, normal, (-0.45, -0.2, 0.9), curl)
    gaze = keys({0.0: [0.0, 0.88, 0.46], 0.30: [-0.03, 0.88, 0.45], 0.62: [0.06, 0.93, 0.46],
                 0.86: [0.05, 0.88, 0.47]}, t)
    pose.look_at(gaze, 0.64)
    return _finish(pose)


def knead(t: float):
    """Three times: push with the weight, fold the far edge back, give a quarter turn."""
    starts, ends, force = (0.0, 0.33, 0.64), (0.33, 0.64, 1.0), (1.0, 0.85, 1.15)
    trunk, right, left = {}, {}, {}
    for start, end, push in zip(starts, ends, force):
        def when(u, start=start, end=end):
            return start + u * (end - start)

        trunk |= {when(0.02): [0.0, 0.0, -0.025, 13, 0, 0],
                  when(0.24): [0.005, 0.025 * push, 0.04 * push, 20 + 12 * push, 9, 0],
                  when(0.36): [0.005, 0.025 * push, 0.04 * push, 20 + 12 * push, 9, 0],
                  when(0.50): [0.0, 0.015, 0.03, 28, 8, 0],
                  when(0.66): [0.0, 0.005, 0.0, 20, 4, 0],
                  when(0.78): [-0.02, 0.01, 0.0, 17, 7 * push, 2]}
        # Each row: the palm, then how much it leans on its heel and how far the fingers close.
        right |= {when(0.05): [-0.062, 0.925, 0.40, 0.3, 16],
                  when(0.26): [-0.058, 0.895, 0.40 + 0.075 * push, 0.45, 10],
                  when(0.36): [-0.058, 0.892, 0.405 + 0.075 * push, 0.4, 10],
                  when(0.48): [-0.070, 0.935, 0.465, -0.1, 26],
                  when(0.55): [-0.070, 0.925, 0.46, -0.2, 40],
                  when(0.68): [-0.070, 0.945, 0.43, 0.1, 34],
                  when(0.76): [-0.125, 0.925, 0.44, 0.0, 20],
                  when(0.90): [-0.110, 0.925, 0.47, 0.0, 20]}
        left |= {when(0.03): [0.062, 0.925, 0.39, 0.3, 16],
                 when(0.25): [0.056, 0.895, 0.395 + 0.075 * push, 0.45, 10],
                 when(0.35): [0.056, 0.892, 0.40 + 0.075 * push, 0.4, 10],
                 when(0.46): [0.072, 0.930, 0.47, -0.1, 26],
                 when(0.53): [0.072, 0.925, 0.455, -0.2, 40],
                 when(0.66): [0.070, 0.940, 0.42, 0.1, 34],
                 when(0.76): [0.125, 0.925, 0.48, 0.0, 20],
                 when(0.90): [0.115, 0.925, 0.42, 0.0, 20]}
    pose = _stand(t, 3, keys(trunk, (t + 0.012) % 1.0))
    for side, table, out in (("R", right, -1.0), ("L", left, 1.0)):
        x, y, z, heel, curl = keys(table, t)
        # At the sides of the dough the palms look at each other.
        cup = np.clip((abs(x) - 0.06) / 0.045, 0.0, 1.0)
        normal = np.array([out * (0.1 + 0.9 * cup), 1.0 - 0.45 * cup, -heel])
        _lay(pose, side, (x, y, z), normal, (-out * 0.15, heel * 0.5 - 0.15 - 0.2 * cup, 1.0), curl)
    pose.look_at((0.0, 0.88, 0.47 + 0.02 * _wave(t, 3)), 0.57)
    return _finish(pose)


def grind_mortar(t: float):
    """Rounds against the wall of the mortar, three knocks, a look inside."""
    trunk = keys({0.0: [0.0, 0.01, 0.0, 13, 2, 1], 0.25: [-0.01, 0.015, 0.01, 15, 4, 2],
                  0.46: [0.0, 0.01, 0.0, 14, 2, 1], 0.55: [0.0, 0.0, 0.0, 10, -1, 0],
                  0.60: [0.0, 0.02, 0.0, 14, 4, 2], 0.72: [0.0, 0.025, 0.01, 15, 4, 2],
                  0.84: [0.015, 0.015, 0.02, 18, 0, -3], 0.94: [0.01, 0.01, 0.01, 15, 0, -1]}, t)
    turns = 2 * np.pi * keys({0.0: 0.0, 0.10: 0.75, 0.25: 2.1, 0.40: 3.45, 0.49: 4.0, 1.0: 4.0},
                             t, loop=False)[0]
    wide = keys({0.0: 0.4, 0.10: 1.0, 0.28: 0.8, 0.40: 1.1, 0.50: 0.25, 0.80: 0.2, 0.90: 0.3}, t)[0]
    lift = keys({0.0: 0.0, 0.48: 0.0, 0.545: 0.075, 0.575: 0.0, 0.59: 0.0, 0.625: 0.06,
                 0.655: 0.0, 0.67: 0.0, 0.71: 0.085, 0.74: 0.0, 0.76: 0.0, 0.83: 0.05,
                 0.90: 0.05, 0.97: 0.0}, t)[0]
    circle = np.array([np.sin(turns), 0.0, np.cos(turns)]) * wide
    sway = [0.006 * circle[0], 0, 0.006 * circle[2], 1.2 * circle[2], 0, -circle[0]]
    trunk = trunk + np.array(sway)
    pose = _stand(t, 3, trunk)
    low = np.array([0.0, 0.885 + lift, 0.47]) + circle * 0.022
    lean = np.array([-0.10, 1.0, 0.0]) + circle * 0.17
    up = unit(lean)
    _grip_round(pose, "R", low + up * 0.17, up)
    # The left hugs the bowl and gives a little at each knock.
    _lay(pose, "L", (0.115, 0.930, 0.44), (1.0, 0.2, -0.3), (0.05, -0.1, 1.0), 20)
    pose.look_at((0.0, 0.92, 0.47), 0.6 + 0.12 * keys({0.5: 0, 0.86: 1, 0.98: 0}, t)[0])
    return _finish(pose)


# --- wood, cloth and metal ------------------------------------------------------------------


def plane_wood(t: float):
    """Two long strokes towards the left with the weight, then a hand feels the board."""
    ahead = keys({0.0: -0.27, 0.05: -0.27, 0.16: -0.05, 0.27: 0.13, 0.31: 0.14, 0.43: -0.25,
                  0.48: -0.27, 0.59: -0.03, 0.69: 0.14, 0.72: 0.14, 0.80: 0.02, 0.89: -0.10,
                  0.97: -0.27}, t)[0]
    lift = keys({0.0: 0, 0.28: 0, 0.36: 0.028, 0.44: 0, 0.70: 0, 0.76: 0.02, 0.81: 0, 0.88: 0,
                 0.93: 0.02, 0.98: 0}, t)[0]
    # The plane is held askew to its road, as it cuts best and as the forearm likes.
    # The hips push first: the trunk reads the same stroke a little early.
    early = (t + 0.022) % 1.0
    trunk = keys({0.0: [-0.085, 0.045, 0.0, 16, -14, 4], 0.05: [-0.085, 0.05, 0.0, 16, -14, 5],
                  0.28: [0.085, 0.05, 0.02, 20, 17, -3], 0.33: [0.08, 0.045, 0.01, 17, 14, -2],
                  0.44: [-0.08, 0.04, 0.0, 15, -13, 4], 0.49: [-0.085, 0.055, 0.0, 17, -14, 5],
                  0.70: [0.09, 0.055, 0.02, 20, 18, -3], 0.80: [0.02, 0.02, 0.0, 15, 4, 0],
                  0.87: [0.04, 0.035, 0.03, 22, 8, -2], 0.95: [-0.05, 0.03, 0.0, 15, -8, 3]}, early)
    pose = _stand(t, 3, trunk)
    fist = np.array([ahead, 0.935 + lift, 0.44])
    way = np.array([0.88, -lift * 3.0, 0.47])
    _grip(pose, "R", fist, (-0.03, 1.0, 0.05), way, (-0.5, -0.5, -0.9))
    nose = fist + unit(way) * 0.104 + np.array([0.012, 0.022, -0.012])
    # Between the strokes the left leaves the nose and strokes the wood.
    feel = keys({0.0: [0, 0, 0], 0.71: [0, 0, 0], 0.765: [0.4, 1, 0.08], 0.81: [1, 1, 0],
                 0.87: [1.0, 1, 0], 0.91: [0.5, 1, 0.08], 0.96: [0, 0, 0]}, t)
    slide = keys({0.80: 0.12, 0.88: 0.25, 0.95: 0.14, 0.70: 0.14}, t)[0]
    felt = np.array([slide, 0.892, 0.47])
    palm = nose * (1 - feel[0]) + felt * feel[0] + UP * feel[2]
    normal = np.array([0.25, 1.0, -0.15]) * (1 - feel[0]) + UP * feel[0]
    fingers = np.array([-0.75, -0.3, 0.65]) * (1 - feel[0])
    fingers = fingers + np.array([-0.15, -0.05, 1.0]) * feel[0]
    _lay(pose, "L", palm, normal, fingers, 30 - 22 * feel[0], 0.885)
    work = fist + np.array([0.12, -0.05, 0.02])
    pose.look_at(work * (1 - feel[0]) + felt * feel[0], 0.57)
    return _finish(pose, WIDE, knees=0.3)


def wash_cloth(t: float):
    """Rubs the cloth between the fists in the basin, dips it, lifts it and wrings it."""
    trunk = keys({0.0: [0.0, 0.03, -0.02, 34, 0, 0], 0.40: [0.0, 0.035, -0.02, 36, 0, 1],
                  0.52: [0.0, 0.05, 0.0, 42, 0, 0], 0.64: [0.0, 0.0, -0.01, 19, 0, 0],
                  0.71: [0.01, 0.0, -0.02, 15, 3, -1], 0.80: [-0.01, 0.0, -0.02, 15, -2, 2],
                  0.90: [0.0, 0.015, -0.02, 24, 0, 0]}, t)
    # Six rubs, never of the same length.
    rub = keys({0.0: 0.2, 0.035: 1.0, 0.075: -0.9, 0.115: 1.05, 0.155: -1.0, 0.20: 0.75,
                0.235: -0.6, 0.28: -0.5, 0.32: 1.0, 0.36: -1.0, 0.40: 0.85, 0.44: -0.5,
                0.49: 0.0, 0.93: 0.0}, t)[0]
    trunk = trunk + np.array([0, 0, 0, 0, 3.5 * rub, 0.8 * rub])
    pose = _stand(t, 3, trunk)
    high, near, apart = keys(
        {0.0: [0.765, 0.45, 0.055], 0.44: [0.765, 0.45, 0.055], 0.51: [0.735, 0.46, 0.075],
         0.55: [0.745, 0.455, 0.075], 0.64: [1.00, 0.43, 0.085], 0.70: [1.01, 0.42, 0.075],
         0.75: [1.00, 0.43, 0.082], 0.80: [1.01, 0.42, 0.072], 0.86: [0.98, 0.44, 0.09],
         0.95: [0.775, 0.45, 0.06]}, t)
    wring = keys({0.0: 0, 0.60: 0, 0.695: 1.0, 0.72: 1.0, 0.75: 0.35, 0.80: 1.15, 0.83: 1.15,
                  0.90: 0}, t)[0]
    steep = np.clip((0.95 - high) / 0.2, 0.0, 1.0)
    for side, out, share in (("R", -1.0, 0.055), ("L", 1.0, -0.045)):
        point = np.array([out * apart, high + 0.012 * rub * out, near + rub * share])
        # The thumbs look at each other; wringing turns one fist up and the other down.
        twist = 34 * wring
        up = np.array([-out, 0.30 - 0.1 * steep, 0.12])
        pole = np.array([out * (0.75 + 0.25 * wring), -0.6, -0.55])
        _grip_round(pose, side, point, up, pole, twist)
    pose.look_at(keys({0.0: [0, 0.74, 0.47], 0.5: [0, 0.72, 0.48], 0.66: [0, 0.98, 0.45],
                       0.82: [0, 0.96, 0.45], 0.94: [0, 0.75, 0.47]}, t), 0.52)
    return _finish(pose)


def rub_polish(t: float):
    """Rounds with the cloth, a breath on the metal, small quick rounds, a look at the shine."""
    trunk = keys({0.0: [0.0, 0.01, 0.0, 13, 0, 2], 0.18: [-0.01, 0.02, 0.01, 17, 4, 3],
                  0.38: [0.0, 0.015, 0.0, 15, 2, 2], 0.49: [0.0, 0.03, 0.03, 26, 4, 0],
                  0.55: [0.0, 0.03, 0.03, 26, 4, 0], 0.66: [-0.01, 0.02, 0.01, 18, 4, 4],
                  0.80: [0.0, 0.015, 0.0, 15, 2, 2], 0.90: [0.02, 0.0, -0.01, 11, -3, -5]}, t)
    turns = 2 * np.pi * keys({0.0: 0.0, 0.08: 0.4, 0.38: 3.0, 0.45: 3.25, 0.57: 3.3, 0.64: 3.8,
                              0.80: 6.2, 0.86: 6.8, 0.92: 6.95, 1.0: 7.0}, t, loop=False)[0]
    wide = keys({0.0: 0.5, 0.10: 1.0, 0.25: 0.85, 0.36: 1.05, 0.46: 0.5, 0.58: 0.45,
                 0.66: 0.5, 0.80: 0.42, 0.90: 0.4}, t)[0]
    aside, off = keys({0.0: [0.0, 0.0], 0.38: [0.0, 0.0], 0.47: [-0.10, 0.03],
                       0.56: [-0.10, 0.03], 0.62: [0.01, 0.0], 0.83: [0.015, 0.0],
                       0.89: [-0.09, 0.035], 0.94: [-0.08, 0.03]}, t)
    circle = np.array([np.cos(turns) * 0.075, 0.0, np.sin(turns) * 0.048]) * wide
    sway = [circle[0] * 0.12, 0, circle[2] * 0.2, circle[2] * 35, circle[0] * 45, 0]
    trunk = trunk + np.array(sway)
    pose = _stand(t, 2, trunk)
    point = np.array([-0.075 + aside, 0.928 + off, 0.465]) + circle
    _grip_round(pose, "R", point, (0.80, 0.55, 0.15))
    _lay(pose, "L", (0.185, 0.90, 0.45), (0.75, 0.75, -0.1), (-0.35, -0.2, 0.9), 26)
    pose.look_at((0.0, 0.88, 0.47), 0.57)
    return _finish(pose)


def fold_cloth(t: float):
    """Smooths a cloth, folds the far side over, then the left side, and presses it flat."""
    trunk = keys({0.0: [0.0, 0.01, 0.0, 17, 0, 0], 0.10: [0.0, 0.015, 0.0, 19, 0, 0],
                  0.21: [0.0, 0.03, 0.045, 29, 2, 0], 0.27: [0.0, 0.03, 0.045, 29, 2, 0],
                  0.40: [0.0, 0.0, -0.015, 14, 0, 0], 0.50: [-0.01, 0.015, 0.01, 19, 3, 1],
                  0.58: [0.025, 0.01, 0.0, 17, 9, -2], 0.70: [-0.025, 0.01, 0.0, 16, -5, 2],
                  0.82: [-0.005, 0.025, 0.02, 23, 0, 0], 0.92: [0.0, 0.005, 0.0, 14, 0, 0]}, t)
    pose = _stand(t, 3, trunk)
    # x, height, z of the palm; fingers closed; how far the palm looks at the other hand.
    right = keys({0.0: [-0.09, 0.868, 0.42, 8, 0], 0.09: [-0.17, 0.866, 0.46, 6, 0],
                  0.15: [-0.17, 0.905, 0.52, 14, 0.2], 0.21: [-0.165, 0.885, 0.575, 34, 0.3],
                  0.26: [-0.165, 0.89, 0.575, 46, 0.3], 0.33: [-0.165, 1.08, 0.48, 46, 0.3],
                  0.40: [-0.165, 0.895, 0.38, 42, 0.3], 0.44: [-0.15, 0.880, 0.385, 14, 0],
                  0.51: [-0.09, 0.873, 0.45, 6, 0], 0.60: [-0.10, 0.873, 0.45, 8, 0],
                  0.655: [-0.13, 0.90, 0.44, 14, 0], 0.70: [-0.17, 0.905, 0.42, 14, 0],
                  0.77: [-0.15, 0.885, 0.42, 6, 0], 0.84: [-0.115, 0.880, 0.48, 6, 0],
                  0.90: [-0.12, 0.895, 0.46, 20, 0.7], 0.95: [-0.115, 0.90, 0.43, 14, 0.2]}, t)
    left = keys({0.0: [0.09, 0.868, 0.43, 8, 0], 0.10: [0.17, 0.866, 0.45, 6, 0],
                 0.155: [0.17, 0.905, 0.51, 14, 0.2], 0.215: [0.165, 0.885, 0.57, 34, 0.3],
                 0.26: [0.165, 0.89, 0.57, 46, 0.3], 0.335: [0.165, 1.08, 0.475, 46, 0.3],
                 0.41: [0.165, 0.895, 0.375, 42, 0.3], 0.45: [0.16, 0.885, 0.39, 16, 0],
                 0.52: [0.19, 0.90, 0.43, 22, 0.4], 0.56: [0.19, 0.89, 0.43, 46, 0.5],
                 0.63: [0.09, 1.04, 0.43, 46, 0.2], 0.70: [0.0, 0.905, 0.42, 42, 0],
                 0.75: [0.0, 0.888, 0.43, 14, 0], 0.83: [0.11, 0.880, 0.48, 6, 0],
                 0.90: [0.125, 0.895, 0.45, 20, 0.7], 0.95: [0.115, 0.90, 0.43, 14, 0.2]}, t)
    for side, row, out in (("R", right, -1.0), ("L", left, 1.0)):
        normal = np.array([out * row[4], 1.0 - 0.45 * row[4], -0.12])
        fingers = np.array([-out * 0.25, -0.12 - row[3] * 0.008, 1.0])
        _lay(pose, side, row[:3], normal, fingers, row[3])
    middle = (right[:3] + left[:3]) / 2
    pose.look_at(middle * 0.6 + np.array([0.0, 0.87, 0.46]) * 0.4, 0.54)
    return _finish(pose)


# --- shop and desk --------------------------------------------------------------------------


def weigh_goods(t: float):
    """A weight on the pan, eyes on the needle, a smaller one, and off again."""
    trunk = keys({0.0: [-0.03, 0.01, 0.0, 14, -4, 4], 0.07: [-0.035, 0.015, 0.0, 16, -5, 5],
                  0.20: [-0.01, 0.0, 0.01, 13, 3, 1], 0.32: [0.01, 0.0, -0.02, 4, 0, 0],
                  0.42: [0.01, 0.0, 0.0, 7, 2, -2], 0.53: [-0.03, 0.01, 0.0, 14, -4, 4],
                  0.65: [-0.01, 0.0, 0.015, 14, 3, 1], 0.77: [0.015, 0.0, -0.025, 2, 0, -1],
                  0.88: [0.0, 0.0, 0.01, 12, 3, 1]}, t)
    pose = _stand(t, 3, trunk)
    # x, height, z of the hand, and how far the fingers close on the weight.
    right = keys({0.0: [-0.27, 0.93, 0.42, 26], 0.05: [-0.28, 0.895, 0.42, 30],
                  0.08: [-0.28, 0.895, 0.42, 42], 0.15: [-0.21, 1.095, 0.44, 42],
                  0.21: [-0.15, 1.075, 0.48, 42], 0.235: [-0.15, 1.070, 0.48, 40],
                  0.27: [-0.16, 1.100, 0.46, 20], 0.35: [-0.20, 0.96, 0.38, 18],
                  0.44: [-0.21, 0.945, 0.38, 20], 0.53: [-0.29, 0.892, 0.45, 34],
                  0.56: [-0.29, 0.892, 0.45, 48], 0.62: [-0.21, 1.095, 0.45, 48],
                  0.67: [-0.13, 1.080, 0.48, 48], 0.70: [-0.13, 1.073, 0.48, 44],
                  0.73: [-0.145, 1.100, 0.455, 22], 0.79: [-0.17, 1.065, 0.40, 16],
                  0.85: [-0.16, 1.075, 0.42, 18], 0.89: [-0.14, 1.073, 0.48, 40],
                  0.95: [-0.21, 1.085, 0.44, 42]}, t)
    # While a hand is over its pan the finger tips stay above the pan, not above the bench.
    over = keys({0.0: [0, 0], 0.08: [0, 0], 0.17: [1, 0], 0.27: [1, 0], 0.31: [0.6, 0.8],
                 0.35: [0, 1], 0.42: [0, 1], 0.49: [0, 0], 0.56: [0, 0], 0.64: [1, 0],
                 0.75: [1, 0], 0.80: [0.7, 0], 0.86: [1, 0], 0.91: [1, 0]}, t)
    _lay(pose, "R", right[:3], (-0.35, 1.0, -0.35), (0.25, -0.45, 1.0), right[3],
         BENCH + 0.13 * over[0])
    # The left rests by the scale and calms the other pan with two fingers.
    left = keys({0.0: [0.15, 0.884, 0.40, 12], 0.25: [0.15, 0.884, 0.40, 12],
                 0.33: [0.16, 1.04, 0.42, 20], 0.37: [0.155, 1.055, 0.45, 22],
                 0.42: [0.155, 1.055, 0.45, 22], 0.50: [0.15, 0.884, 0.40, 12],
                 0.92: [0.155, 0.884, 0.40, 10]}, t)
    _lay(pose, "L", left[:3], (0.25, 1.0, -0.15), (-0.3, -0.3, 1.0), left[3],
         BENCH + 0.13 * over[1])
    gaze = keys({0.0: [-0.27, 0.88, 0.42], 0.07: [-0.27, 0.88, 0.42], 0.19: [-0.14, 0.98, 0.49],
                 0.25: [-0.13, 1.0, 0.49], 0.31: [0.0, 1.28, 0.50], 0.46: [0.0, 1.28, 0.50],
                 0.54: [-0.28, 0.88, 0.45], 0.65: [-0.13, 0.99, 0.49], 0.70: [-0.12, 1.0, 0.49],
                 0.75: [0.0, 1.28, 0.50], 0.84: [0.0, 1.28, 0.50], 0.90: [-0.13, 1.0, 0.49]}, t)
    pose.look_at(gaze, 0.64 + 0.3 * np.clip((gaze[1] - 1.0) / 0.28, 0, 1))
    return _finish(pose)


def sort_goods(t: float):
    """The right brings two things from the right,
    one goes over to the left; then a straight row."""
    trunk = keys({0.0: [-0.03, 0.01, 0.0, 15, -6, 4], 0.07: [-0.04, 0.02, 0.01, 18, -8, 6],
                  0.20: [0.0, 0.01, 0.01, 17, 5, 1], 0.33: [-0.04, 0.02, 0.01, 18, -8, 6],
                  0.46: [0.01, 0.01, 0.01, 17, 6, 0], 0.60: [0.03, 0.01, 0.01, 18, 10, -3],
                  0.72: [0.0, 0.02, 0.02, 21, 0, 0], 0.80: [0.0, 0.02, 0.02, 21, 0, 0],
                  0.90: [0.01, 0.0, -0.015, 9, -1, -2]}, t)
    pose = _stand(t, 3, trunk)
    right = keys({0.0: [-0.24, 0.94, 0.43, 22, 0.2], 0.05: [-0.29, 0.905, 0.45, 26, 0.2],
                  0.08: [-0.29, 0.90, 0.45, 40, 0.2], 0.14: [-0.17, 0.985, 0.45, 40, 0.2],
                  0.20: [-0.05, 0.905, 0.48, 40, 0.2], 0.225: [-0.05, 0.90, 0.48, 30, 0.2],
                  0.26: [-0.09, 0.945, 0.45, 20, 0.2], 0.31: [-0.27, 0.92, 0.48, 24, 0.2],
                  0.345: [-0.27, 0.90, 0.50, 42, 0.2], 0.41: [-0.14, 0.99, 0.46, 42, 0.2],
                  0.47: [-0.08, 0.915, 0.44, 40, 0.3], 0.51: [-0.08, 0.905, 0.44, 34, 0.3],
                  0.56: [-0.08, 0.95, 0.42, 18, 0.2], 0.62: [-0.15, 0.885, 0.42, 14, 0.2],
                  0.71: [-0.18, 0.895, 0.47, 14, 0.9], 0.76: [-0.140, 0.895, 0.475, 14, 1.0],
                  0.80: [-0.145, 0.895, 0.475, 14, 1.0], 0.88: [-0.16, 0.93, 0.41, 16, 0.4]}, t)
    left = keys({0.0: [0.16, 0.87, 0.40, 12, 0], 0.16: [0.14, 0.872, 0.41, 12, 0],
                 0.21: [0.13, 0.91, 0.46, 18, 0.7], 0.25: [0.12, 0.905, 0.475, 20, 0.8],
                 0.33: [0.10, 0.90, 0.43, 14, 0.3], 0.44: [0.09, 0.92, 0.44, 20, 0.6],
                 0.48: [0.125, 0.91, 0.45, 26, 0.6], 0.51: [0.125, 0.91, 0.45, 38, 0.5],
                 0.57: [0.17, 0.965, 0.45, 40, 0.3], 0.62: [0.26, 0.905, 0.47, 40, 0.2],
                 0.645: [0.26, 0.90, 0.47, 26, 0.2], 0.71: [0.185, 0.90, 0.46, 14, 0.9],
                 0.76: [0.140, 0.895, 0.47, 14, 1.0], 0.80: [0.145, 0.895, 0.47, 14, 1.0],
                 0.89: [0.17, 0.90, 0.40, 14, 0.3]}, t)
    for side, row, out in (("R", right, -1.0), ("L", left, 1.0)):
        normal = np.array([out * row[4], 1.0 - 0.6 * row[4], -0.2])
        _lay(pose, side, row[:3], normal, (-out * 0.25, -0.3, 1.0), row[3])
    gaze = keys({0.0: [-0.28, 0.88, 0.45], 0.07: [-0.28, 0.88, 0.45], 0.17: [-0.04, 0.88, 0.48],
                 0.23: [-0.04, 0.88, 0.48], 0.31: [-0.27, 0.88, 0.5], 0.45: [0.02, 0.88, 0.45],
                 0.60: [0.25, 0.88, 0.47], 0.72: [0.0, 0.88, 0.47], 0.85: [0.10, 0.88, 0.48],
                 0.93: [-0.12, 0.88, 0.47]}, t)
    pose.look_at(gaze, 0.62)
    return _finish(pose)


def write_standing(t: float):
    """Dips the quill, writes a line and a half in a small hand, reads it again."""
    trunk = keys({0.0: [-0.01, 0.01, 0.0, 17, -2, 3], 0.07: [-0.02, 0.015, 0.0, 18, -4, 4],
                  0.20: [0.0, 0.025, 0.0, 24, 2, 3], 0.45: [-0.01, 0.025, 0.0, 25, -1, 4],
                  0.72: [-0.005, 0.02, 0.0, 23, 1, 3], 0.82: [0.015, 0.0, -0.015, 12, 0, -2],
                  0.93: [0.01, 0.0, -0.01, 13, 0, -1]}, t)
    pose = _stand(t, 3, trunk)
    # Where the nib is; the lines go from the left hand of the writer to the right.
    nib = keys({0.0: [-0.21, 0.94, 0.47], 0.045: [-0.24, 0.90, 0.49], 0.075: [-0.24, 0.885, 0.49],
                0.10: [-0.235, 0.905, 0.485], 0.12: [-0.232, 0.90, 0.48], 0.17: [-0.02, 0.89, 0.45],
                0.195: [0.02, 0.863, 0.45], 0.30: [-0.045, 0.863, 0.45],
                0.325: [-0.05, 0.870, 0.45],
                0.35: [-0.058, 0.863, 0.45], 0.475: [-0.13, 0.863, 0.45],
                0.50: [-0.125, 0.878, 0.445],
                0.55: [0.015, 0.878, 0.435], 0.575: [0.02, 0.863, 0.433],
                0.70: [-0.05, 0.863, 0.433],
                0.725: [-0.070, 0.875, 0.43], 0.80: [-0.13, 0.935, 0.42],
                0.92: [-0.14, 0.935, 0.42]}, t)
    writes = keys({0.19: 0, 0.21: 1, 0.29: 1, 0.31: 0, 0.34: 0, 0.36: 1, 0.465: 1, 0.48: 0,
                   0.57: 0, 0.59: 1, 0.69: 1, 0.705: 0}, t)[0]
    # Letters: quick, small and uneven.
    stroke = _wave(t, 27) * (0.75 + 0.35 * _wave(t, 11, 0.2))
    nib = nib + writes * np.array([0.0016 * _wave(t, 31, 0.3), 0.0, 0.0038 * stroke])
    up = np.array([-0.30, 1.0, 0.16]) + writes * 0.018 * np.array([0.6, 0, -1.0]) * stroke
    _grip_round(pose, "R", nib + unit(up) * 0.10, up, BACK)
    _loosen(pose, "R", {"f_index": 0.45, "f_middle": 0.3, "f_ring": 0.12, "thumb": 0.2})
    left = keys({0.0: [0.15, 0.882, 0.42], 0.50: [0.15, 0.882, 0.42], 0.55: [0.152, 0.882, 0.432],
                 0.94: [0.152, 0.882, 0.432]}, t)
    _lay(pose, "L", left, (0.08, 1.0, 0.0), (-0.45, -0.32, 1.0), 6)
    reading = {0.77: [0.03, 0.86, 0.46], 0.85: [-0.12, 0.86, 0.46], 0.875: [0.03, 0.86, 0.445],
               0.94: [-0.08, 0.86, 0.445]}
    gaze = keys({0.0: [-0.20, 0.88, 0.48], 0.10: [-0.23, 0.88, 0.49], 0.19: [0.0, 0.86, 0.455],
                 0.47: [-0.11, 0.86, 0.455], 0.56: [0.02, 0.86, 0.44], 0.70: [-0.04, 0.86, 0.44]}
                | reading, t)
    pose.look_at(gaze, 0.62)
    return _finish(pose)


def stamp_ledger(t: float):
    """Two taps on the pad, one firm stamp with the shoulder, a lighter one; the left turns on."""
    trunk = keys({0.0: [-0.02, 0.01, 0.0, 14, -4, 4], 0.10: [-0.03, 0.015, 0.0, 16, -6, 5],
                  0.24: [0.0, -0.005, -0.01, 11, 0, 1], 0.315: [0.0, 0.03, 0.015, 23, 5, 2],
                  0.39: [0.0, 0.03, 0.015, 23, 5, 2], 0.50: [0.0, 0.0, 0.0, 14, 1, 1],
                  0.60: [-0.02, 0.01, 0.0, 15, -4, 4], 0.735: [0.0, 0.02, 0.01, 19, 4, 1],
                  0.86: [0.02, 0.005, 0.0, 14, 3, -2]}, t)
    pose = _stand(t, 2, trunk)
    foot = keys({0.0: [-0.20, 0.93, 0.45], 0.045: [-0.22, 0.875, 0.46], 0.06: [-0.22, 0.875, 0.46],
                 0.095: [-0.22, 0.905, 0.46], 0.125: [-0.22, 0.874, 0.46],
                 0.145: [-0.22, 0.874, 0.46],
                 0.20: [-0.15, 0.96, 0.44], 0.26: [-0.045, 0.99, 0.45], 0.305: [-0.03, 0.872, 0.47],
                 0.39: [-0.03, 0.872, 0.47], 0.46: [-0.07, 0.94, 0.45], 0.555: [-0.22, 0.90, 0.46],
                 0.59: [-0.22, 0.874, 0.46], 0.61: [-0.22, 0.874, 0.46], 0.67: [-0.12, 0.945, 0.44],
                 0.70: [-0.045, 0.925, 0.425], 0.735: [-0.03, 0.872, 0.42],
                 0.77: [-0.03, 0.872, 0.42], 0.84: [-0.12, 0.93, 0.41], 0.93: [-0.17, 0.95, 0.42]},
                 t)
    # The stamp rocks on its edges while the weight is on it.
    rock = keys({0.0: [0, 0], 0.305: [0, 0], 0.33: [0.10, 0.03], 0.36: [-0.08, -0.05],
                 0.39: [0, 0], 0.62: [0, 0], 0.93: [-0.12, -0.10]}, t)
    up = np.array([-0.06 + rock[0], 1.0, 0.10 + rock[1]])
    _grip_round(pose, "R", foot + unit(up) * 0.06, up, BACK)
    # The left keeps the page, then lifts its corner and lays it over.
    row = keys({0.0: [0.14, 0.884, 0.42, 8, 0], 0.77: [0.14, 0.884, 0.42, 8, 0],
                0.81: [0.10, 0.885, 0.40, 30, 0.1], 0.86: [0.11, 0.95, 0.42, 36, 0.35],
                0.92: [0.19, 0.91, 0.44, 24, 0.4], 0.97: [0.15, 0.888, 0.43, 8, 0]}, t)
    _lay(pose, "L", row[:3], (row[4], 1.0, -0.05), (-0.4, -0.3, 1.0), row[3])
    gaze = keys({0.0: [-0.20, 0.87, 0.46], 0.13: [-0.20, 0.87, 0.46], 0.23: [-0.03, 0.87, 0.47],
                 0.42: [-0.03, 0.87, 0.47], 0.56: [-0.18, 0.87, 0.46], 0.68: [-0.03, 0.87, 0.43],
                 0.78: [-0.03, 0.87, 0.43], 0.87: [0.10, 0.90, 0.43]}, t)
    pose.look_at(gaze, 0.62)
    return _finish(pose)


CLIPS = {
    "Chop_Board": Gesture(chop_board, 6.0, at=0.09, tool="cleaver", tip=0.16),
    "Gut_Fish": Gesture(gut_fish, 7.5, at=0.11, tool="knife", tip=0.17),
    "Knead": Gesture(knead, 7.2, at=0.08, hand="both"),
    "Plane_Wood": Gesture(plane_wood, 7.5, at=0.16, tool="hand_plane", tip=-0.045),
    "Weigh_Goods": Gesture(weigh_goods, 8.5, at=0.22),
    "Wash_Cloth": Gesture(wash_cloth, 8.5, at=0.055, hand="both"),
    "Rub_Polish": Gesture(rub_polish, 7.0, at=0.18, tool="rolling_cloth", tip=0.0),
    "Grind_Mortar": Gesture(grind_mortar, 7.0, at=0.18, tool="pestle", tip=-0.17),
    "Sort_Goods": Gesture(sort_goods, 8.5, at=0.22),
    "Write_Standing": Gesture(write_standing, 9.0, at=0.26, tool="quill", tip=-0.10),
    "Stamp_Ledger": Gesture(stamp_ledger, 6.5, at=0.35, tool="ledger_stamp", tip=-0.06),
    "Fold_Cloth": Gesture(fold_cloth, 8.5, at=0.09, hand="both"),
}
