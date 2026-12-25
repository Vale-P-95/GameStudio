"""Crafts: the ones done sitting on a stool, and the ones that take two hands and the whole body.

The tables are in seconds: {second: value}. Points are where the middle of a fist goes. The seated
gestures leave hips and legs as Sitting_Idle_Loop has them, so the game can sit a figure down and
stand it up around them.
"""

import numpy as np
from scipy.spatial.transform import Rotation

from rig import GRIP, UP, Gesture, base, between, keys, unit

SITTING = "Sitting_Idle_Loop"
STANDING = "Idle_Loop"
# One quiet breath of who works (s).
BREATH = 2.6
# How much of the turn of a wrist goes into the forearm, as the two bones of a real one do.
FOREARM_SHARE = 0.55
# Bend of the joints of each finger (degrees): index, the other three, thumb.
PINCH = (38.0, 48.0, 22.0)
PEN = (34.0, 58.0, 24.0)
RELAXED = (16.0, 24.0, 8.0)
AROUND = (42.0, 46.0, 18.0)
HOOKED = (58.0, 62.0, 26.0)
# The idle stance has the right shoulder behind: this turns the trunk square to the work.
SQUARE = np.array([0.0, 13.0, 0.0])
# From the head bone to the middle of a fist that brings food to the mouth.
MOUTH = np.array([-0.02, 0.065, 0.21])


# --- time ---------------------------------------------------------------------------------------


def curve(table: dict, clock: float, seconds: float, smooth: bool = False) -> np.ndarray:
    """`keys` with the table in seconds."""
    return keys({k / seconds: v for k, v in table.items()}, clock / seconds, smooth)


def alive(t: float, seconds: float, seed: int, size: float) -> np.ndarray:
    """The small drift of a hand or a trunk that is never quite still; it closes with the loop."""
    slow = max(1, round(seconds / 3.1))
    waves = [(slow, 1.0), (slow + 1, 0.7), (2 * slow + 1, 0.35)]
    phases = np.array([[1.3, 4.1, 2.2], [0.4, 2.9, 5.3], [3.7, 0.9, 1.8]]) * (1 + 0.37 * seed)
    turns = [a * np.sin(2 * np.pi * n * t + p) for (n, a), p in zip(waves, phases)]
    return size * 0.5 * np.sum(turns, 0)


def blows(clock: float, seconds: float, hits, lift=0.38, fall=0.24, bounce=0.07) -> float:
    """How far a tool is raised: 0 on the work, up to the height of each of `hits` (second, height).

    It climbs slowly, falls faster and faster, meets the work at full speed and bounces a little.
    """
    raised = 0.0
    for i, (second, height) in enumerate(hits):
        since = (clock - second + seconds / 2) % seconds - seconds / 2
        gap = (second - hits[i - 1][0]) % seconds or seconds
        climb = min(lift, gap - fall)
        if -fall <= since < 0:
            raised += height * (1 - ((since + fall) / fall) ** 1.7)
        elif -fall - climb <= since < -fall:
            u = (since + fall + climb) / climb
            raised += height * u * u * (3 - 2 * u)
        elif 0 <= since < 0.16:
            raised += bounce * np.sin(np.pi * since / 0.16) ** 2
    return raised


# --- body ---------------------------------------------------------------------------------------


def seated(t: float, seconds: float, trunk):
    """Who sits, with the trunk bent by `trunk`: lean, turn, side (degrees)."""
    pose = base().pose(SITTING, (t * max(1, round(seconds / BREATH))) % 1)
    lean, turn, side = np.asarray(trunk, float) + alive(t, seconds, 1, 0.9)
    pose.bend(lean=lean, turn=turn, side=side)
    return pose


def standing(t: float, seconds: float, trunk, hips=(0.0, 0.0, 0.0), knees=0.15):
    """Who stands: the hips move by `hips` and take their part of `trunk`; the feet stay."""
    pose = base().pose(STANDING, (t * max(1, round(seconds / BREATH))) % 1)
    lean, turn, side = np.asarray(trunk, float) + alive(t, seconds, 2, 0.8) + SQUARE
    pose.move_hips(hips)
    pose.turn_hips(lean=lean * 0.45, turn=turn * 0.35, side=side * 0.3)
    pose.bend(lean=lean * 0.55, turn=turn * 0.65, side=side * 0.7)
    pose.plant(base().pose(STANDING, 0.0), knees=knees)
    return pose


def before_face(pose, offset) -> np.ndarray:
    """A point given from the head bone, for a head that looks straight ahead."""
    head = pose.index("DEF-head")
    front = pose.turn[head] @ pose.library_front()
    up = unit(UP - front * (UP @ front))
    return pose.at[head] + np.stack([np.cross(up, front), up, front], 1) @ offset


def clavicle(pose, side: str, forward: float, up: float = 0.0) -> None:
    """The shoulder goes with an arm that reaches far (degrees)."""
    out = 1.0 if side == "L" else -1.0
    turn = Rotation.from_euler("yz", [-out * forward, out * up], degrees=True)
    pose.rotate(f"DEF-shoulder.{side}", turn.as_matrix())


# --- hands --------------------------------------------------------------------------------------


def shape(pose, side: str, bend) -> None:
    """Bends the fingers: index, the other three, thumb (degrees for each joint)."""
    index, others, thumb = bend
    rest = Rotation.from_quat(pose.library.rest_turn).as_matrix()
    for i, bone in enumerate(pose.library.bones):
        if not bone.endswith(side) or not ("DEF-f_" in bone or "thumb" in bone):
            continue
        amount = thumb if "thumb" in bone else index if "index" in bone else others
        pose.local[i] = rest[i] @ Rotation.from_euler("x", amount, degrees=True).as_matrix()
    pose.update()


def elbow_out(side: str, pole) -> np.ndarray:
    """A pole written for the right arm, mirrored for the left one."""
    x, y, z = pole
    return np.array([-x if side == "L" else x, y, z])


def ease_wrist(pose, side: str) -> None:
    """Gives the forearm its share of the turn that `hold` and `palm` leave to the wrist alone."""
    hand, forearm = pose.index(f"DEF-hand.{side}"), pose.index(f"DEF-forearm.{side}")
    rest = Rotation.from_quat(pose.library.rest_turn[hand])
    x, y, z, w = (rest.inv() * Rotation.from_matrix(pose.local[hand])).as_quat()
    twist = (2 * np.arctan2(y, w) + np.pi) % (2 * np.pi) - np.pi
    share = Rotation.from_rotvec(UP * twist * FOREARM_SHARE).as_matrix()
    pose.local[forearm] = pose.local[forearm] @ share
    pose.local[hand] = share.T @ pose.local[hand]
    pose.update()


def on_tool(
    pose, side: str, point, up, front, pole=(-0.7, -0.7, -0.5), free=False, bend=None
) -> None:
    """A hand on a handle that points `up` and shows its front to `front`: a fist, or `bend`."""
    if bend is None:
        pose.fist(side)
    else:
        shape(pose, side, bend)
    pose.hold(side, point, up, front, elbow_out(side, pole), free=free)
    ease_wrist(pose, side)


def helping(pose, point, up, front, pole=(-0.7, -0.7, -0.5), free=False, slant=32.0) -> None:
    """The left fist on a tool: the handle may lie across the palm by up to `slant` degrees.

    The right hand cannot do it, because the game fixes the tool square in its fist.
    """
    pose.fist("L")
    pole = elbow_out("L", pole)
    pose.hold("L", point, up, front, pole, free=free)
    hand, point = pose.index("DEF-hand.L"), np.asarray(point, float)
    held = pose.turn[hand].copy()
    for _ in range(3):
        arm = pose.at[hand] - pose.joint("DEF-forearm.L")
        turn = Rotation.from_matrix(between(held @ UP, arm)).as_rotvec()
        most = np.radians(slant)
        turn *= most * np.tanh(0.8 * np.linalg.norm(turn) / most) / (np.linalg.norm(turn) + 1e-9)
        wanted = Rotation.from_rotvec(turn).as_matrix() @ held
        arm_bones = ("DEF-upper_arm.L", "DEF-forearm.L", "DEF-hand.L")
        pose.reach(*arm_bones, point - wanted @ GRIP, pole, wanted)
    ease_wrist(pose, "L")


def bare(pose, side: str, point, fingers, palm, bend=PINCH, pole=(-0.7, -0.7, -0.5)) -> None:
    """A hand without a tool at `point`: where its fingers point and where its palm looks."""
    shape(pose, side, bend)
    pose.palm(side, point, -np.asarray(palm, float), fingers, elbow_out(side, pole))
    ease_wrist(pose, side)


# --- sitting ------------------------------------------------------------------------------------

MEND = 7.8


def sitting_mend(t: float):
    """Two stitches in the net on the knees: in, through, a wide pull; then a look at the knot."""
    now = t * MEND
    lean, turn, side = curve(
        {0.2: [17, 2, 0], 0.8: [18, 3, 0], 1.85: [11, -9, 3], 2.15: [10, -10, 3], 3.1: [17, 1, 0],
         3.6: [18, 3, -1], 4.6: [10, -7, 4], 4.95: [9, -8, 4], 5.8: [15, 3, -1],
         6.4: [12, 5, -4], 7.1: [12, 4, -4]}, now + 0.10, MEND)
    pose = seated(t, MEND, (lean, turn, side))
    knot = np.array([0.03, 0.835, 0.085])
    net = curve(
        {0.0: knot, 0.9: knot + [0.0, 0.004, 0], 1.7: knot + [-0.015, 0.02, 0.005],
         2.1: knot + [-0.025, 0.03, 0.005], 3.0: knot, 3.7: knot, 4.5: knot + [-0.015, 0.02, 0],
         4.85: knot + [-0.03, 0.035, 0], 5.6: knot + [0, 0.01, 0],
         6.3: knot + [0.0, 0.07, 0.0], 7.0: knot + [0.01, 0.08, 0.0]}, now, MEND)
    pull = curve(
        {0.0: [-0.10, 0.07, 0.0], 0.35: [-0.055, 0.03, 0.0], 0.75: [-0.015, -0.005, 0.02],
         1.0: [-0.05, 0.035, 0.045], 1.8: [-0.38, 0.12, 0.10], 2.0: [-0.395, 0.13, 0.095],
         2.15: [-0.415, 0.14, 0.09], 2.4: [-0.37, 0.115, 0.085], 3.0: [-0.10, 0.075, 0.01],
         3.3: [-0.055, 0.03, 0.0], 3.7: [-0.015, -0.005, 0.02], 3.95: [-0.05, 0.04, 0.045],
         4.65: [-0.36, 0.165, 0.05], 4.8: [-0.38, 0.175, 0.045], 4.92: [-0.36, 0.165, 0.05],
         5.05: [-0.40, 0.185, 0.04], 5.7: [-0.12, 0.03, 0.05], 6.2: [-0.085, 0.0, 0.03],
         6.5: [-0.075, 0.01, 0.03], 6.7: [-0.09, 0.0, 0.03], 7.1: [-0.10, 0.02, 0.02]},
        now, MEND)
    # The needle leans over while it goes through, and trails behind the hand that pulls.
    up = curve(
        {0.0: [-0.7, 0.6, -0.3], 0.35: [-0.6, 0.7, -0.35], 0.75: [-0.35, 0.8, -0.45],
         1.1: [-0.5, 0.7, -0.4], 1.9: [-0.5, 0.75, 0.2], 2.9: [-0.7, 0.6, -0.25],
         3.7: [-0.35, 0.8, -0.45], 4.7: [-0.45, 0.8, 0.25], 5.8: [-0.4, 0.8, -0.3],
         6.8: [-0.4, 0.8, -0.3]}, now, MEND)
    thread = curve({0.0: 0.25, 1.0: 0.3, 2.0: 1.0, 2.2: 1.0, 3.0: 0.2, 3.9: 0.3, 4.8: 1.0,
                    5.1: 1.0, 5.8: 0.0, 7.2: 0.0}, now, MEND)[0]
    pose.look_at(net * (1 - 0.35 * thread) + (net + pull) * 0.35 * thread, 0.62)
    bare(pose, "L", net + [0.055, 0.005, 0] + alive(t, MEND, 3, 0.004),
         (-0.75, 0.05, 0.5), (-0.45, -0.35, -0.75), PINCH)
    on_tool(pose, "R", net + pull + alive(t, MEND, 4, 0.004), up, (0.75, 0.1, 0.6), (-1.0, -0.15, -0.35), True, PEN)
    return pose


WRITE = 8.8


def sitting_write(t: float):
    """Two lines on a low desk, ink in between, and a thought that looks for the next word."""
    now = t * WRITE
    trunk = curve(
        {0.3: [19, 2, 0], 2.8: [19, -2, 1], 3.5: [15, -7, 3], 4.4: [19, 2, 0], 6.4: [20, -2, 1],
         7.2: [9, 2, -2], 8.0: [9, 3, -2]}, now + 0.12, WRITE)
    pose = seated(t, WRITE, trunk)
    page = 0.70
    tip = curve(
        {0.3: [0.06, page, 0.28], 2.7: [-0.13, page, 0.28], 3.0: [-0.18, page + 0.07, 0.28],
         3.4: [-0.24, page + 0.07, 0.31], 3.6: [-0.245, page + 0.02, 0.31],
         3.75: [-0.245, page + 0.065, 0.31], 3.88: [-0.23, page + 0.05, 0.305],
         4.0: [-0.235, page + 0.07, 0.305], 4.5: [0.05, page + 0.02, 0.255],
         4.6: [0.05, page, 0.255], 6.4: [-0.11, page, 0.255], 6.8: [-0.13, page + 0.06, 0.24],
         7.3: [-0.13, page + 0.10, 0.20], 8.0: [-0.12, page + 0.10, 0.20],
         8.6: [0.05, page + 0.03, 0.30]}, now, WRITE)
    writes = curve({0.3: 0, 0.4: 1, 1.15: 1, 1.25: 0, 1.4: 0, 1.5: 1, 2.6: 1, 2.7: 0, 4.6: 0,
                    4.7: 1, 5.5: 1, 5.6: 0, 5.75: 0, 5.85: 1, 6.3: 1, 6.4: 0}, now, WRITE)[0]
    quick = np.sin(2 * np.pi * 2.6 * now) + 0.5 * np.sin(2 * np.pi * 4.1 * now + 1)
    tip = tip + writes * np.array([0.003 * np.cos(2 * np.pi * 2.6 * now), 0.0, 0.006 * quick])
    # Between two words the pen leaves the page.
    lifted = curve({1.15: 0, 1.32: 0.010, 1.5: 0, 5.5: 0, 5.68: 0.012, 5.85: 0}, now, WRITE)[0]
    tip[1] += lifted
    up = unit(np.array([-0.28, 0.88, -0.38]) + writes * np.array([0.02, 0, 0.03]) * quick)
    gaze = curve(
        {0.3: [0.05, 0.70, 0.33], 2.8: [-0.09, 0.70, 0.33], 3.4: [-0.25, 0.72, 0.36],
         3.9: [-0.22, 0.72, 0.36], 4.5: [0.05, 0.70, 0.28], 6.4: [-0.08, 0.70, 0.28],
         7.1: [0.55, 1.30, 1.2], 7.9: [0.60, 1.34, 1.2]}, now + 0.12, WRITE)
    pose.look_at(gaze, 0.6)
    # The left hand keeps the page still, and pushes it up before the new line.
    sheet = curve({0.0: 0.0, 3.1: 0.0, 3.6: -0.012, 4.1: 0.022, 7.0: 0.022, 8.3: 0.0}, now, WRITE)[0]
    bare(pose, "L", np.array([0.16, page + 0.045, 0.235 + sheet]), (-0.55, -0.08, 0.8),
         (0.0, -1.0, 0.0), (9.0, 12.0, 4.0))
    on_tool(pose, "R", tip + up * 0.10, up, (0.55, 0.1, 0.8), free=True, bend=PEN)
    return pose


PEEL = 7.0


def sitting_peel(t: float):
    """The knife takes the skin off away from the thumb, the left hand offers a new side."""
    now = t * PEEL
    trunk = curve({0.4: [15, 2, 0], 2.6: [17, 3, -1], 3.7: [13, -6, 2], 4.4: [16, 2, 0],
                   5.6: [13, 4, -3], 6.4: [12, 5, -4]}, now + 0.1, PEEL)
    pose = seated(t, PEEL, trunk)
    fruit = curve({0.0: [0.045, 0.875, 0.100], 2.9: [0.045, 0.870, 0.100], 3.5: [0.055, 0.860, 0.090],
                   4.2: [0.045, 0.875, 0.100], 5.2: [0.045, 0.875, 0.100], 5.8: [0.04, 0.925, 0.085],
                   6.4: [0.04, 0.93, 0.085]}, now, PEEL) + alive(t, PEEL, 3, 0.004)
    # Each stroke goes from the top of the fruit over its front; in between the left hand turns it.
    stroke = curve({0.3: 0, 0.85: 1, 1.0: 1.1, 1.3: 0, 1.8: 1, 1.95: 1.1, 2.25: 0, 3.0: 1.05,
                    3.12: 1.1, 3.6: 0.35, 4.35: 0, 4.8: 1, 4.95: 1.1, 5.25: 0.4, 6.5: 0.2}, now, PEEL)[0]
    away = curve({0.3: 0, 0.88: 0, 1.1: 0.045, 1.3: 0, 1.82: 0, 2.05: 0.05, 2.25: 0, 3.05: 0,
                  3.4: 0.1, 4.0: 0.08, 4.35: 0, 4.82: 0, 5.1: 0.05, 5.7: 0.09, 6.4: 0.08},
                 now, PEEL)[0]
    spin = curve({0.0: 0, 0.9: 0, 1.25: 22, 1.85: 22, 2.2: 44, 3.1: 44, 4.2: -14, 4.85: -14,
                  5.25: 10, 5.7: 5, 6.0: 40, 6.4: -20}, now, PEEL)[0]
    around = np.radians(20 + 75 * stroke)
    out = np.array([0.0, np.cos(around), np.sin(around)])
    along = np.array([0.0, -np.sin(around), np.cos(around)])
    up = unit([0.95, 0.10, 0.12])
    edge = fruit + out * (0.036 + away)
    # The skin that hangs from the blade goes into the bowl at the right foot.
    drop = curve({3.1: [0, 0, 0], 3.55: [-0.20, -0.02, 0.03], 3.7: [-0.215, -0.045, 0.035],
                  3.82: [-0.205, -0.015, 0.03], 4.3: [0, 0, 0]}, now, PEEL)
    pose.look_at(fruit + drop * 0.7, 0.62)
    turned = Rotation.from_euler("x", spin * 0.8, degrees=True).as_matrix()
    bare(pose, "L", fruit + [0.05, -0.022, -0.005], turned @ np.array([-0.62, 0.05, 0.7]),
         turned @ np.array([-0.55, 0.75, -0.45]), AROUND)
    front = unit(along * 0.65 - out * 0.35 + np.array([0.15, 0, 0.45]))
    on_tool(pose, "R", edge + drop - up * 0.095, up, front)
    return pose


SHARPEN = 7.8


def sitting_sharpen(t: float):
    """Three passes over the stone on the lap, then the thumb feels the edge near the eyes."""
    now = t * SHARPEN
    trunk = curve(
        {0.3: [17, 0, 0], 0.95: [20, 2, 0], 1.5: [16, 0, 0], 2.1: [20, 2, 0], 2.7: [16, 0, 0],
         3.5: [21, 3, 0], 4.5: [9, -2, 2], 6.4: [8, -3, 3], 7.4: [15, 0, 0]}, now + 0.08, SHARPEN)
    pose = seated(t, SHARPEN, trunk)
    pushed = curve({0.3: 0, 0.95: 1, 1.45: 0.05, 2.1: 1.05, 2.65: 0, 3.55: 1.1, 4.2: 0.8,
                    7.0: 0.0}, now, SHARPEN)[0]
    lifted = curve({0.3: 0, 0.95: 0, 1.2: 0.028, 1.45: 0, 2.1: 0, 2.4: 0.03, 2.65: 0, 3.55: 0,
                    3.9: 0.03, 7.1: 0.03}, now, SHARPEN)[0]
    on_stone = np.array([-0.055, 0.835, 0.035]) + pushed * np.array([-0.085, -0.004, 0.125])
    on_stone[1] += lifted
    test = curve({3.8: 0, 4.6: 1, 6.6: 1, 7.45: 0}, now, SHARPEN)[0]
    tilt = curve({4.6: 0.0, 5.3: 0.0, 5.7: 0.25, 6.3: -0.15, 6.6: 0.0}, now, SHARPEN)[0]
    shown = np.array([-0.10, 0.95, 0.08])
    arc = np.array([-0.02, 0.0, 0.05]) * np.sin(np.pi * test)
    fist = on_stone * (1 - test) + shown * test + arc
    up = unit(np.array([0.95, 0.02, 0.22]) * (1 - test) + np.array([0.72, 0.62, 0.12]) * test)
    front = np.array([0.0, -0.28, 1.0]) * (1 - test) + np.array([0.15, 0.25 + tilt, 0.9]) * test
    thumb = curve({4.6: 0.0, 5.0: 0.0, 5.45: 1.0, 5.65: 0.1, 6.15: 1.0, 6.5: 0.6}, now, SHARPEN)[0]
    blade = fist + up * (0.06 + 0.09 * thumb)
    pose.look_at((np.array([0.0, 0.79, 0.09]) * (1 - test) + blade * test), 0.62)
    on_tool(pose, "R", fist + alive(t, SHARPEN, 4, 0.003), up, front)
    # The left hand holds the stone by its side, and comes up to try the edge.
    felt = curve({3.9: 0, 4.8: 1, 6.4: 1, 7.15: 0}, now, SHARPEN)[0]
    stone = np.array([0.105, 0.825, 0.095])
    near = blade + [0.075, 0.012, 0.055]
    place = stone * (1 - felt) + near * felt + np.array([0.05, 0, 0.02]) * np.sin(np.pi * felt)
    fingers = np.array([-0.80, -0.15, 0.55]) * (1 - felt) + np.array([-0.85, 0.35, 0.1]) * felt
    palm = np.array([-0.35, -0.75, -0.55]) * (1 - felt) + np.array([-0.1, -0.25, -0.95]) * felt
    bare(pose, "L", place, fingers, palm, AROUND)
    return pose


WEAVE = 8.2


def sitting_weave(t: float):
    """A rod goes in and out along the rim, is bent down, turned with the basket and beaten."""
    now = t * WEAVE
    trunk = curve(
        {0.2: [15, 5, 0], 1.6: [16, -2, 0], 2.5: [9, -10, 3], 3.3: [17, -2, 0], 4.2: [15, 6, -2],
         4.9: [13, -3, 0], 5.6: [16, 0, 0], 6.8: [16, 1, 0], 7.6: [11, 5, -3]}, now + 0.1, WEAVE)
    pose = seated(t, WEAVE, trunk)
    basket = np.array([0.0, 0.78, 0.10])
    right = curve(
        {0.0: [0.02, 0.115, 0.135], 0.45: [-0.02, 0.095, 0.15], 0.8: [-0.055, 0.125, 0.12],
         1.2: [-0.09, 0.095, 0.115], 1.6: [-0.125, 0.125, 0.07], 2.4: [-0.34, 0.22, 0.10],
         2.6: [-0.35, 0.215, 0.095], 3.2: [-0.17, 0.12, 0.06], 3.45: [-0.15, 0.085, 0.05],
         3.9: [-0.145, 0.09, 0.05], 4.5: [-0.145, 0.09, 0.05], 4.9: [-0.13, 0.13, 0.08],
         5.3: [-0.105, 0.20, 0.09], 5.5: [-0.10, 0.125, 0.09], 5.8: [-0.09, 0.185, 0.10],
         6.0: [-0.085, 0.125, 0.10], 6.4: [-0.06, 0.20, 0.12], 6.62: [-0.055, 0.122, 0.12],
         7.3: [-0.10, 0.10, 0.09], 7.7: [-0.08, 0.13, 0.11]}, now, WEAVE)
    left = curve(
        {0.0: [0.135, 0.095, 0.03], 1.6: [0.135, 0.095, 0.03], 2.5: [0.135, 0.10, 0.03],
         3.5: [0.14, 0.095, 0.0], 3.9: [0.12, 0.095, 0.07], 4.5: [0.145, 0.095, -0.02],
         4.9: [0.14, 0.12, 0.0], 5.3: [0.135, 0.095, 0.03], 7.3: [0.14, 0.095, 0.02]}, now, WEAVE)
    # Both hands turn the basket on the knees: the right one goes away, the left one comes back.
    turned = curve({3.9: 0, 4.5: 1, 4.9: 0, 7.0: 0, 7.4: 0.5, 7.8: 0}, now, WEAVE)[0]
    right = right + np.array([0.02, 0.0, 0.06]) * turned
    beat = curve({4.7: 0, 5.2: 1, 6.65: 1, 7.1: 0}, now, WEAVE)[0]
    over = curve({0.0: 0.3, 0.45: -0.3, 0.8: 0.4, 1.2: -0.3, 1.6: 0.3, 2.5: 0.5, 3.4: -0.5,
                  4.6: 0.0}, now, WEAVE)[0]
    gaze = basket + right * [0.6, 0.6, 0.6] + [0, 0.02, 0.02]
    pose.look_at(gaze, 0.6)
    bare(pose, "L", basket + left + alive(t, WEAVE, 3, 0.004), (-0.45, -0.45, 0.75),
         (-0.85, 0.0, -0.45), AROUND)
    fingers = np.array([0.72, -0.35 + 0.25 * over, 0.55]) * (1 - beat)
    fingers = fingers + np.array([0.60, -0.15, 0.75]) * beat
    palm = np.array([0.35, -0.75 + 0.2 * over, -0.6]) * (1 - beat) + np.array([0.75, -0.2, -0.6]) * beat
    bend = np.array(PINCH) * (1 - beat) + np.array(HOOKED) * beat
    bare(pose, "R", basket + right + alive(t, WEAVE, 4, 0.004), fingers, palm, bend)
    return pose


EAT = 8.6


def sitting_eat(t: float):
    """Breaks a piece from the bread, brings it to the mouth twice, chews and looks around."""
    now = t * EAT
    trunk = curve(
        {0.3: [9, 0, 0], 0.9: [12, 0, 0], 1.4: [8, -3, 1], 2.5: [14, 0, 0], 3.3: [5, 2, -1],
         4.7: [5, 3, -1], 5.7: [14, 0, 0], 6.5: [4, -2, 1], 7.6: [5, 0, 0]}, now + 0.08, EAT)
    pose = seated(t, EAT, trunk)
    chew = curve({2.8: 0, 3.0: 1, 4.6: 1, 5.0: 0, 5.9: 0, 6.1: 1, 7.6: 1, 8.0: 0}, now, EAT)[0]
    gaze = curve(
        {0.0: [0.0, 0.80, 0.15], 1.5: [-0.03, 0.82, 0.15], 2.2: [-0.03, 0.95, 0.5],
         2.65: [-0.03, 0.98, 0.7], 3.1: [0.10, 1.10, 1.0], 3.7: [0.50, 1.15, 1.2], 4.6: [0.45, 1.12, 1.2],
         5.3: [0.0, 0.94, 0.5], 5.85: [-0.03, 0.98, 0.7], 6.4: [-0.12, 1.10, 1.0], 7.2: [-0.35, 1.12, 1.2],
         8.2: [0.0, 0.84, 0.2]}, now, EAT)
    pose.look_at(gaze, 0.75)
    pose.look(up=chew * 1.3 * np.sin(2 * np.pi * 1.55 * now))
    mouth = before_face(pose, MOUTH)
    pull = curve({0.0: 0, 0.55: 0, 0.8: 0.12, 0.95: 0.08, 1.15: 0.3, 1.45: 1, 8.0: 1, 8.35: 0},
                 now, EAT)[0]
    twist = curve({0.0: 0, 0.4: 0, 0.8: 26, 0.95: 18, 1.2: 40, 1.6: 10, 2.2: 0}, now, EAT)[0]
    eaten = curve({1.6: 0, 2.45: 1, 2.75: 1, 3.6: 0, 4.9: 0, 5.65: 1, 5.95: 1, 6.9: 0}, now, EAT)[0]
    bread = np.array([0.0, 0.865, 0.095])
    lap = curve({0.0: [0, 0, 0], 1.5: [0, 0, 0], 2.8: [0.03, -0.03, 0.0], 7.4: [0.03, -0.03, 0.0],
                 8.2: [0, 0, 0]}, now, EAT)
    away = curve({3.4: [0, 0, 0], 4.0: [0.02, -0.035, 0], 4.7: [0.02, -0.035, 0], 5.1: [0, 0, 0],
                  6.7: [0, 0, 0], 7.3: [0.03, -0.04, 0], 7.8: [0.02, -0.015, 0], 8.2: [0, 0, 0]},
                 now, EAT)
    right = bread + [-0.05, 0, 0] + pull * np.array([-0.075, 0.015, 0.0]) + away
    place = right * (1 - eaten) + mouth * eaten + np.array([-0.05, 0, 0.05]) * np.sin(np.pi * eaten)
    left = bread + [0.05, 0.004, 0] + pull * np.array([0.045, 0.006, 0]) + lap
    roll = Rotation.from_euler("x", -twist, degrees=True).as_matrix()
    counter = Rotation.from_euler("x", twist * 0.5, degrees=True).as_matrix()
    fingers = roll @ np.array([0.62, 0.10, 0.75]) * (1 - eaten) + np.array([0.62, 0.72, 0.05]) * eaten
    palm = roll @ np.array([0.65, -0.35, -0.60]) * (1 - eaten) + np.array([0.25, -0.35, -0.9]) * eaten
    bare(pose, "R", place + alive(t, EAT, 4, 0.004), fingers, palm, PINCH, (-0.8, -0.8, -0.2))
    bare(pose, "L", left + alive(t, EAT, 3, 0.004), counter @ np.array([-0.62, 0.0, 0.75]),
         counter @ np.array([-0.70, 0.35, -0.55]), AROUND)
    return pose


READ = 9.4


def sitting_read(t: float):
    """The eyes run along the lines, the right hand turns the leaf and smooths it."""
    now = t * READ
    trunk = curve({0.5: [9, 0, 0], 3.6: [11, 1, -1], 4.6: [9, -4, 1], 5.6: [10, 3, -1],
                   7.8: [7, 0, 1], 8.8: [8, 0, 0]}, now + 0.1, READ)
    pose = seated(t, READ, trunk)
    book = np.array([0.0, 0.87, 0.11]) + curve(
        {0.0: [0, 0, 0], 3.4: [0, -0.012, 0], 4.6: [0.012, -0.004, 0], 6.0: [0, -0.005, 0],
         7.8: [0, 0.018, -0.005]}, now, READ) + alive(t, READ, 3, 0.005)
    # From left to right along a line, quickly back, and a little lower each time.
    gaze = curve(
        {0.0: [0.10, 0.93, 0.18], 0.9: [-0.09, 0.93, 0.18], 1.15: [0.10, 0.90, 0.17],
         2.05: [-0.09, 0.90, 0.17], 2.3: [0.10, 0.87, 0.16], 3.3: [-0.10, 0.86, 0.16],
         4.1: [-0.10, 0.92, 0.18], 5.2: [0.07, 0.92, 0.16], 5.9: [0.10, 0.93, 0.18],
         6.9: [-0.09, 0.93, 0.18], 7.15: [0.10, 0.90, 0.17], 8.0: [-0.08, 0.90, 0.17],
         8.25: [0.09, 0.87, 0.16], 9.0: [-0.03, 0.87, 0.16]}, now, READ)
    pose.look_at(gaze, 0.72)
    held = book + [-0.115, 0.0, 0.0]
    leaf = curve(
        {3.3: [0, 0, 0], 3.8: [-0.02, 0.055, 0.045], 4.05: [-0.01, 0.055, 0.05],
         4.25: [0.0, 0.065, 0.05], 4.75: [0.10, 0.13, 0.03], 5.2: [0.185, 0.085, 0.03],
         5.55: [0.185, 0.07, -0.005], 6.0: [0.06, 0.075, 0.0], 6.5: [0, 0, 0]}, now, READ)
    turns = curve({3.3: 0, 3.8: 1, 5.6: 1, 6.4: 0}, now, READ)[0]
    fingers = np.array([0.60, 0.25, 0.75]) * (1 - turns) + np.array([0.60, 0.25, 0.70]) * turns
    palm = np.array([0.40, 0.75, -0.55]) * (1 - turns) + np.array([0.60, -0.45, -0.60]) * turns
    bend = np.array(RELAXED) * (1 - turns) + np.array(PINCH) * turns
    bare(pose, "R", held + leaf, fingers, palm, bend)
    bare(pose, "L", book + [0.115, 0, 0], (-0.60, 0.25, 0.75), (-0.40, 0.75, -0.55), RELAXED)
    return pose


# --- standing -----------------------------------------------------------------------------------

SCRAPE = 7.4


def scrape_hide(t: float):
    """Three long strokes down the hide with the weight behind them, then the blade is cleaned."""
    now = t * SCRAPE
    down = curve({0.35: 0, 1.25: 1, 1.45: 1.02, 2.05: 0.08, 2.9: 1.08, 3.1: 1.1, 3.7: 0.0,
                  4.35: 0.7, 4.5: 0.72, 5.2: 0.3, 6.6: 0.25}, now, SCRAPE)[0]
    lifted = curve({0.3: 0, 1.3: 0, 1.7: 0.035, 2.05: 0, 2.95: 0, 3.35: 0.035, 3.7: 0, 4.4: 0,
                    4.9: 0.05, 5.4: 0.05, 6.8: 0.05}, now, SCRAPE)[0]
    # The hips push before the hands go down and are already coming back when these stop.
    push = curve({0.35: 0, 1.25: 1, 1.65: 1, 2.15: 0.05, 2.9: 1.08, 3.3: 1.08, 3.7: 0,
                  4.35: 0.72, 5.2: 0.1, 6.6: 0.1}, now + 0.12, SCRAPE)[0]
    rest = curve({4.5: 0, 5.2: 1, 6.5: 1, 7.2: 0}, now, SCRAPE)[0]
    trunk = np.array([17 + 16 * push - 4 * rest, -3 + 13 * push, -3 * rest])
    hips = np.array([0.02 * push - 0.01, -0.025 - 0.035 * push, -0.06 + 0.10 * push])
    pose = standing(t, SCRAPE, trunk, hips, knees=0.2)
    for side in "LR":
        clavicle(pose, side, (12 if side == "R" else 6) * push)
    hide = np.array([0.0, 1.05, 0.29]) + down * np.array([0.0, -0.24, 0.21])
    out, along = unit([0, 0.68, 0.73]), unit([0, -0.73, 0.68])
    slant = curve({0.0: 0.05, 1.7: -0.10, 3.4: 0.10, 4.5: 0.0, 5.3: -0.30, 6.4: -0.30, 7.1: 0.0}, now, SCRAPE)[0]
    bar = unit([1.0, 0.03 - 0.2 * min(slant + 0.1, 0.0), slant])
    blade = hide + out * (0.068 + lifted)
    shown = np.array([0.0, 1.02, 0.31])
    knock = curve({5.2: 0, 5.45: 0.03, 5.6: -0.025, 5.85: 0.025, 6.0: -0.025, 6.3: 0}, now, SCRAPE)[0]
    blade = blade * (1 - rest) + (shown + [0, knock, 0]) * rest
    front = unit(along * 0.9 - out * 0.22) * (1 - rest) + np.array([0.35, 0.1, 0.9]) * rest
    pose.look_at(blade + front * 0.08, 0.65)
    wide = (-0.9, -0.6, -0.5)
    on_tool(pose, "R", blade - bar * 0.15, bar, front, wide)
    helping(pose, pose.fist_at("R") + bar * 0.30, -bar, front, wide)
    return pose


SPIN = 8.0


def spin_thread(t: float):
    """A flick of the spindle, the fibre drawn up while it turns, then the thread is wound on."""
    now = t * SPIN
    drawn = curve({0.5: 0.0, 1.7: 0.55, 2.0: 0.55, 3.2: 1.0, 3.7: 1.0, 4.9: 0.1, 6.6: 0.05, 7.4: 0},
                  now, SPIN)[0]
    # Three twirls while the thread grows, then small circles that wind it on.
    twirl = curve({0.0: -30, 0.35: -36, 0.6: 34, 0.95: 28, 1.35: -34, 1.62: 34, 2.0: 26, 2.45: -30,
                   2.72: 34, 3.3: 20, 4.6: 0, 6.8: 0}, now, SPIN)[0]
    winding = curve({4.7: 0, 5.1: 1, 6.5: 1, 6.9: 0}, now, SPIN)[0]
    angle = 2 * np.pi * 1.5 * (now - 4.7)
    trunk = np.array([5 - 3 * drawn, -4 + 4 * drawn, 1 - 4 * drawn]) + winding * np.array([4, 0, 0])
    weight = curve({0.0: -0.02, 2.0: 0.02, 3.6: 0.03, 5.5: -0.02}, now, SPIN)[0]
    pose = standing(t, SPIN, trunk, (weight, -0.012, 0.0))
    clavicle(pose, "L", 3, 9 * drawn)
    spindle = np.array([-0.13, 1.09, 0.30]) + drawn * np.array([-0.02, -0.13, 0.0])
    spindle = spindle + winding * np.array([0.0, 0.05 + 0.02 * np.sin(angle), 0.022 * np.cos(angle)])
    fibre = np.array([0.10, 1.27, 0.29]) + drawn * np.array([0.18, 0.22, 0.03])
    fibre = fibre + winding * np.array([0.02, 0.03, 0.02]) + alive(t, SPIN, 3, 0.007)
    pose.look_at(spindle * (1 - 0.55 * drawn) + fibre * 0.55 * drawn + [0, 0.02, 0.05], 0.6)
    bare(pose, "L", fibre, (-0.45, 0.70, 0.55), (-0.60, -0.05, -0.40), PINCH, (-0.8, -0.6, -0.2))
    yaw = np.radians(twirl)
    front = np.array([0.45 + np.sin(yaw), 0.0, 1.05 * np.cos(yaw) + 0.1])
    # The spindle hangs straight down whatever the hand does.
    on_tool(pose, "R", spindle + alive(t, SPIN, 4, 0.003), UP, front)
    return pose


CHISEL = 7.6
CHISEL_HITS = ((0.62, 0.9), (1.28, 1.0), (1.98, 0.85), (4.62, 0.75), (5.24, 1.0), (5.90, 0.95))


def chisel_stone(t: float):
    """Three blows, a breath on the dust and a look; the chisel moves, and three more."""
    now = t * CHISEL
    raised = blows(now, CHISEL, CHISEL_HITS, fall=0.27)
    ahead = blows(now + 0.09, CHISEL, CHISEL_HITS, fall=0.27, bounce=0.0)
    blowing = curve({2.4: 0, 2.95: 1, 3.35: 1, 3.9: 0}, now, CHISEL)[0]
    looking = curve({6.2: 0, 6.7: 1, 7.1: 1, 7.5: 0}, now, CHISEL)[0]
    aside = curve({2.15: 0, 2.75: 1, 3.5: 1, 4.05: 0, 6.1: 0, 6.6: 0.8, 7.1: 0.8, 7.55: 0},
                  now, CHISEL)[0]
    trunk = np.array([16 - 3 * ahead + 14 * blowing + 5 * looking, 3 - 10 * ahead, 2 * ahead - 5 * looking])
    hips = np.array([-0.02 * ahead + 0.01, -0.02 - 0.02 * blowing, -0.055 - 0.02 * ahead])
    pose = standing(t, CHISEL, trunk, hips)
    # The point of the chisel moves along the edge of the block between the two bursts.
    along = curve({0.0: 0.0, 2.2: 0.0, 3.9: -0.045, 6.1: -0.045, 7.2: 0.0}, now, CHISEL)[0]
    point = np.array([0.05 + along, 0.955, 0.46])
    axis = unit([0.35, -0.55, 0.75])
    sunk = 0.004 * np.exp(-10 * min((now - h) % CHISEL for h, _ in CHISEL_HITS))
    chisel = point - axis * (0.135 - sunk) + aside * np.array([0.02, 0.012, -0.03])
    pose.look_at(point + looking * np.array([0.03, 0.0, 0.0]), 0.6 + 0.12 * blowing)
    helping(pose, chisel, -axis, (-0.75, 0.15, 0.55), (-1.0, -0.25, -0.2), free=True)
    head = point - axis * 0.225
    up = unit(np.array([0.85, 0.50, -0.03]))
    up = unit(up - axis * (up @ axis))
    swing = Rotation.from_rotvec(unit(np.cross(axis, up)) * np.radians(42 * raised))
    lifted, front = swing.apply(up), swing.apply(axis)
    fist = head - up * 0.22 - axis * 0.075 + raised * np.array([-0.12, 0.10, -0.05])
    waiting = np.array([-0.30, 0.95, 0.22])
    fist = fist * (1 - aside) + waiting * aside
    lifted = lifted * (1 - aside) + unit([0.65, 0.60, 0.2]) * aside
    front = front * (1 - aside) + unit([0.15, -0.35, 0.9]) * aside
    on_tool(pose, "R", fist, lifted, front, (-0.9, -0.6, -0.5))
    return pose


ADZE = 7.2
ADZE_HITS = ((0.62, 0.85), (1.36, 1.0), (2.10, 0.9), (2.86, 1.0), (5.90, 0.8))


def adze_beam(t: float):
    """Small bites towards the feet along the beam, a hand that brushes the chips, a trial bite."""
    now = t * ADZE
    raised = blows(now, ADZE, ADZE_HITS, lift=0.42, fall=0.25)
    ahead = blows(now + 0.10, ADZE, ADZE_HITS, lift=0.42, fall=0.25, bounce=0.0)
    rest = curve({3.0: 0, 3.65: 1, 4.7: 1, 5.25: 0}, now, ADZE)[0]
    bite = curve({0.0: 0.06, 0.7: 0.06, 1.3: 0.03, 2.05: 0.0, 2.8: -0.035, 3.4: -0.035, 5.2: 0.05,
                  6.2: 0.05}, now, ADZE)[0]
    trunk = np.array([46 - 10 * ahead - 5 * rest, -7 + 3 * ahead + 1 * rest, -2 * rest])
    hips = np.array([0.01, -0.115 + 0.03 * ahead, -0.145 - 0.02 * ahead - bite * 0.2])
    pose = standing(t, ADZE, trunk, hips, knees=0.25)
    clavicle(pose, "L", 13)
    edge = np.array([0.0, 0.555, 0.50 + bite])
    up = unit([0.12, -0.25, 0.96])
    front = unit(np.array([0, -1.0, 0]) - up * (up @ np.array([0, -1.0, 0])))
    swing = Rotation.from_rotvec(unit(np.cross(front, up)) * np.radians(41 * raised))
    # The blade hangs below the end of the handle.
    fist = edge - up * 0.42 - front * 0.05 + raised * np.array([-0.01, 0.11, 0.01])
    lifted, turned = swing.apply(up), swing.apply(front)
    fist = fist * (1 - rest) + np.array([-0.13, 0.80, 0.19]) * rest
    lifted = lifted * (1 - rest) + unit([0.45, 0.36, 0.82]) * rest
    turned = turned * (1 - rest) + unit([0.1, -1.0, 0.0]) * rest
    pose.look_at(edge + rest * np.array([0.04, 0, 0]), 0.6)
    on_tool(pose, "R", fist, lifted, turned, (-0.9, -0.4, -0.6))
    up = unit(lifted)
    helping(pose, pose.fist_at("R") + up * 0.125, up, turned, (-0.9, -0.4, -0.6), slant=42.0)
    return pose


LOOM = 8.4


def loom_beat(t: float):
    """The shuttle goes from hand to hand through the threads, then the comb beats the weft."""
    now = t * LOOM
    trunk = curve(
        {0.2: [5, -8, 2], 1.0: [7, 1, 0], 1.7: [5, 9, -3], 2.5: [8, 0, 0], 3.6: [9, 0, 0],
         4.3: [5, 8, -3], 5.1: [7, -1, 0], 5.8: [5, -9, 3], 6.6: [8, -2, 0], 7.7: [9, -2, 0]},
        now + 0.12, LOOM)
    weight = curve({0.2: -0.03, 1.8: 0.03, 3.0: 0.005, 4.4: 0.03, 5.9: -0.03, 7.2: -0.005},
                   now + 0.15, LOOM)[0]
    beat = curve({2.5: 0, 2.78: 1, 2.95: 0.2, 3.25: 1, 3.6: 1, 6.7: 0, 6.98: 1, 7.15: 0.2, 7.42: 1,
                  7.7: 1, 8.1: 0}, now, LOOM)[0]
    pose = standing(t, LOOM, trunk + beat * np.array([2, 0, 0]), (weight, -0.01 - 0.012 * beat, 0.02))
    cloth = 0.395
    right = curve(
        {0.0: [-0.30, 1.06, cloth - 0.01], 0.35: [-0.28, 1.05, cloth], 1.0: [-0.055, 1.05, cloth],
         1.15: [-0.055, 1.05, cloth], 1.7: [-0.22, 1.10, cloth - 0.05],
         2.3: [-0.07, 1.20, cloth], 2.55: [-0.06, 1.21, cloth], 2.78: [-0.06, 1.09, cloth],
         2.98: [0.03, 1.18, cloth], 3.25: [0.03, 1.085, cloth], 3.6: [0.03, 1.085, cloth],
         4.2: [-0.20, 1.08, cloth - 0.05], 5.0: [-0.055, 1.05, cloth], 5.2: [-0.055, 1.05, cloth],
         5.9: [-0.33, 1.07, cloth - 0.03], 6.2: [-0.30, 1.08, cloth - 0.04],
         6.6: [-0.11, 1.20, cloth], 6.75: [-0.11, 1.205, cloth], 6.98: [-0.11, 1.09, cloth],
         7.18: [-0.02, 1.18, cloth], 7.42: [-0.02, 1.085, cloth], 7.7: [-0.02, 1.085, cloth]},
        now, LOOM)
    left = curve(
        {0.0: [0.20, 1.10, cloth - 0.02], 0.9: [0.065, 1.05, cloth], 1.1: [0.065, 1.05, cloth],
         1.8: [0.34, 1.08, cloth - 0.03], 2.4: [0.27, 1.14, cloth - 0.01],
         3.6: [0.26, 1.14, cloth - 0.01], 4.2: [0.30, 1.05, cloth], 4.95: [0.065, 1.05, cloth],
         5.15: [0.065, 1.05, cloth], 5.8: [0.21, 1.12, cloth - 0.02],
         7.8: [0.21, 1.12, cloth - 0.01]}, now, LOOM)
    # The shuttle and the comb are where the eyes go.
    follow = curve({0.0: -1, 1.05: 0, 1.7: 1, 2.5: 0, 3.6: 0, 4.2: 1, 5.1: 0, 5.8: -1, 6.6: -0.2,
                    7.7: -0.1}, now + 0.1, LOOM)[0]
    pose.look_at((0.26 * follow, 1.11, cloth + 0.08), 0.62)
    comb = curve({1.6: 0, 2.3: 1, 3.7: 1, 4.3: 0, 6.0: 0, 6.6: 1, 7.8: 1, 8.2: 0}, now, LOOM)[0]
    bend = np.array(PINCH) * (1 - comb) + np.array(HOOKED) * comb
    fingers = np.array([0.55, 0.15, 0.8]) * (1 - comb) + np.array([0.35, 0.05, 0.95]) * comb
    palm = np.array([0.45, -0.75, -0.2]) * (1 - comb) + np.array([0.45, -0.9, -0.1]) * comb
    pole = (-0.9, -0.6, -0.4)
    bare(pose, "R", right + alive(t, LOOM, 4, 0.004), fingers, palm, bend, pole)
    spread = curve({0.9: 0, 1.8: 0, 2.4: 1, 3.6: 1, 4.2: 0, 5.8: 0, 6.4: 1, 7.7: 1, 8.2: 0}, now, LOOM)[0]
    rests = np.array(PINCH) * (1 - spread) + np.array(RELAXED) * spread
    bare(pose, "L", left + alive(t, LOOM, 3, 0.004), (-0.45, 0.2, 0.85), (-0.35, -0.75, 0.15),
         rests, pole)
    return pose


ROPE = 7.8


def twist_rope(t: float):
    """The hands twist in turn, one holds while the other goes back; then the weight pulls."""
    now = t * ROPE
    pull = curve({0.0: 0.12, 3.9: 0.15, 4.15: 0.05, 4.9: 1.0, 5.4: 0.85, 5.8: 1.05, 6.2: 1.0, 7.0: 0.12},
                 now + 0.08, ROPE)[0]
    right_turn = curve(
        {0.0: -38, 0.15: -38, 0.75: 42, 0.95: 42, 1.45: -38, 1.6: -38, 2.15: 45, 2.35: 45,
         2.85: -36, 3.0: -36, 3.6: 44, 6.4: 40, 7.3: -38}, now, ROPE)[0]
    left_turn = curve({0.0: 20, 0.8: 26, 0.95: 26, 1.4: -28, 1.55: -28, 2.2: 28, 2.4: 28, 2.8: -26,
                       3.0: -26, 3.65: 24, 6.4: 22}, now, ROPE)[0]
    # A hand that goes back opens and leaves the rope a little.
    right_open = curve({0.9: 0, 1.2: 1, 1.5: 0, 2.3: 0, 2.6: 1, 2.9: 0, 6.5: 0, 6.9: 1, 7.4: 0},
                       now, ROPE)[0]
    left_open = curve({0.95: 0, 1.18: 0.6, 1.45: 0, 2.38: 0, 2.6: 0.6, 2.85: 0}, now, ROPE)[0]
    sway = np.sin(np.radians(right_turn))
    trunk = np.array([11 - 18 * pull, -9 - 5 * sway, 2 * sway - 2 * pull])
    pose = standing(t, ROPE, trunk, (0.01, -0.02 - 0.045 * pull, -0.02 - 0.13 * pull), knees=0.22)
    back = np.array([0.0, 0.0, -0.09]) * pull
    rope = unit([0.0, 0.04, 1.0])
    near = np.array([-0.01, 1.01, 0.225]) + back
    far = near + rope * 0.175
    pose.look_at(far + [0, 0, 0.10 + 0.6 * max(pull - 0.2, 0)], 0.62)
    near = near + right_open * np.array([-0.035, 0.012, 0])

    def around(degrees, side):
        by = Rotation.from_rotvec(rope * np.radians(degrees))
        return by.apply(np.array([side * 0.8, 0.0, 0.0])) + rope * 0.75

    grip = np.array(HOOKED)
    bare(pose, "R", near, around(right_turn, 1.0), -np.cross(rope, around(right_turn, 1.0)),
         grip * (1 - 0.55 * right_open), (-0.9, -0.7, -0.4))
    bare(pose, "L", far, around(left_turn, -1.0), np.cross(rope, around(left_turn, -1.0)),
         grip * (1 - 0.55 * left_open), (-0.9, -0.7, -0.4))
    return pose


PUNT = 6.4


def punt_check(t: float):
    """Bends to a mooring knot, feels it, gives it two tugs, and nods: it holds."""
    now = t * PUNT
    down = curve({0.0: 0.35, 0.7: 1, 3.4: 1, 4.3: 0.45, 5.5: 0.35}, now + 0.12, PUNT)[0]
    tug = curve({0.0: 0, 1.9: -0.05, 2.28: 1, 2.42: 1, 2.8: 0, 2.88: -0.05, 3.28: 1.2, 3.45: 1.15, 3.9: 0},
                now, PUNT)[0]
    early = curve({0.0: 0, 1.9: 0, 2.28: 1, 2.42: 1, 2.8: 0, 2.88: 0, 3.28: 1.2, 3.45: 1.15, 3.9: 0},
                  now + 0.09, PUNT)[0]
    trunk = np.array([12 + 25 * down - 8 * early, 3 - 4 * early, 2])
    hips = np.array([0.02, -0.03 - 0.09 * down - 0.01 * early, -0.02 - 0.10 * down - 0.05 * early])
    pose = standing(t, PUNT, trunk, hips, knees=0.25)
    knot = np.array([0.0, 0.765, 0.39])
    feel = curve({0.0: [0, 0, 0], 0.9: [0, 0, 0], 1.2: [0.02, 0.012, 0.0], 1.5: [-0.015, 0.0, 0.01],
                  1.8: [0, 0, 0], 4.0: [0, 0, 0]}, now, PUNT)
    nod = curve({4.1: 0, 4.35: 7, 4.6: 0, 4.85: 5, 5.15: 0}, now, PUNT)[0]
    gaze = curve({0.0: knot, 4.6: knot, 5.2: knot + [0.35, 0.35, 0.9], 5.7: knot + [0.35, 0.35, 0.9],
                  6.3: knot}, now, PUNT)
    pose.look_at(gaze, 0.66)
    pose.look(up=-nod)
    # Up from the knot the hands rest near the thighs, ready to go down again.
    free = curve({0.0: 0.55, 0.65: 0, 3.75: 0, 4.5: 0.9, 5.4: 1.0}, now, PUNT)[0]
    pulled = np.array([-0.015, 0.065, -0.11]) * tug
    ready = np.array([-0.15, 0.90, 0.27])
    right = (knot + [-0.045, 0.005, -0.015] + feel + pulled) * (1 - free) + ready * free
    left = (knot + [0.05, -0.005, 0.01] - 0.5 * feel + pulled * 0.9) * (1 - free)
    left = left + (ready * [-1.15, 1, 1] + [0, -0.03, 0.01]) * free
    firm = curve({1.7: 0, 2.0: 1, 3.5: 1, 3.9: 0}, now, PUNT)[0]
    bend = np.array(PINCH) * (1 - firm) + np.array(HOOKED) * firm
    bend = bend * (1 - 0.45 * free)
    pole = (-0.9, -0.5, -0.5)
    bare(pose, "R", right, (0.40, -0.55, 0.75), (0.75, -0.25, -0.55), bend, pole)
    bare(pose, "L", left, (-0.45, -0.50, 0.75), (-0.75, -0.25, -0.50), bend, pole)
    return pose


CLIPS = {
    "Sitting_Mend": Gesture(sitting_mend, MEND, at=0.35 / MEND, tool="needle", tip=-0.05),
    "Sitting_Write": Gesture(sitting_write, WRITE, at=1.0 / WRITE, tool="quill", tip=-0.10),
    "Sitting_Peel": Gesture(sitting_peel, PEEL, at=0.6 / PEEL, tool="knife", tip=0.17),
    "Sitting_Sharpen": Gesture(sitting_sharpen, SHARPEN, at=0.6 / SHARPEN, tool="knife", tip=0.17),
    "Sitting_Weave": Gesture(sitting_weave, WEAVE, at=0.45 / WEAVE, hand="both"),
    "Sitting_Eat": Gesture(sitting_eat, EAT, at=0.5 / EAT, hand="both"),
    "Sitting_Read": Gesture(sitting_read, READ, at=2.0 / READ, hand="both"),
    "Scrape_Hide": Gesture(scrape_hide, SCRAPE, at=0.8 / SCRAPE, hand="both", tool="scraper"),
    "Spin_Thread": Gesture(spin_thread, SPIN, at=0.6 / SPIN, tool="spindle", tip=-0.22),
    "Chisel_Stone": Gesture(chisel_stone, CHISEL, at=1.28 / CHISEL, tool="mallet", tip=0.22),
    "Adze_Beam": Gesture(adze_beam, ADZE, at=1.36 / ADZE, hand="both", tool="adze", tip=0.42),
    "Loom_Beat": Gesture(loom_beat, LOOM, at=1.05 / LOOM, hand="both"),
    "Twist_Rope": Gesture(twist_rope, ROPE, at=0.45 / ROPE, hand="both"),
    "Punt_Check": Gesture(punt_check, PUNT, at=1.8 / PUNT, hand="both"),
}
