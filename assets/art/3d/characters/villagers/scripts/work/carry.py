"""Carrying: with both hands before the body, on the shoulder, hanging from the right hand.

The first half holds what the gestures of `carry` and `rest` share: a body moved by named curves
(`act`), and hands that travel from one thing to the next (`Goal`, `travel`).
"""

from dataclasses import dataclass
from functools import lru_cache
from itertools import pairwise

import numpy as np
from scipy.spatial.transform import Rotation, Slerp

from rig import FRONT, UP, Gesture, Pose, base, frame, keys, rot, unit

CALMED = (
    "DEF-spine.001", "DEF-spine.002", "DEF-spine.003", "DEF-shoulder.L", "DEF-shoulder.R",
)
# Of a turn of the trunk, what the hips take.
HIPS_LEAN, HIPS_TURN = 0.4, 0.3
# How stretched an arm is, of its length, when it begins to resist.
SOFT = 0.935


# --- Shared: body and hands -------------------------------------------------------------------


def mix(a: np.ndarray, b: np.ndarray, share: float) -> np.ndarray:
    """The turn at `share` of the way from a to b."""
    return Slerp([0.0, 1.0], Rotation.from_matrix([a, b]))(np.clip(share, 0.0, 1.0)).as_matrix()


def ease(x: float) -> float:
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3.0 - 2.0 * x)


def between_poses(a: Pose, b: Pose, share: float) -> Pose:
    """Every bone at `share` of the way from a to b; exactly a or b at the ends."""
    if share <= 0.0 or share >= 1.0:
        return (a if share <= 0.0 else b).copy()
    by = Rotation.from_matrix(np.swapaxes(a.local, 1, 2) @ b.local).as_rotvec() * share
    local = a.local @ Rotation.from_rotvec(by).as_matrix()
    return Pose(a.library, local, a.place * (1 - share) + b.place * share)


def stand(pose: Pose, like: Pose, knees=0.0) -> None:
    """Keeps the feet of `like`; the knees bend where they already did, `knees` opens them."""
    for side, out in (("L", 1.0), ("R", -1.0)):
        hip, knee, foot = (like.joint(f"DEF-{b}.{side}") for b in ("thigh", "shin", "foot"))
        line = unit(foot - hip)
        pole = unit((knee - hip) - line * (line @ (knee - hip))) + np.array([out * knees, 0, 0])
        end = like.turn[like.index(f"DEF-foot.{side}")]
        pose.reach(f"DEF-thigh.{side}", f"DEF-shin.{side}", f"DEF-foot.{side}", foot, pole, end)


def act(pose: Pose, t: float, loop: bool, **tracks) -> None:
    """Moves the body on its feet; each track is {phase: value}, and what is missing is still.

    x, y, z: hips (m). lean, turn, side: trunk forward, to the left, to the right. roll: the left
    hip up. up, gaze, tilt: head up, to the left, to the right (degrees). knees: how open.
    """
    now = {name: keys(track, t, loop=loop)[0] for name, track in tracks.items()}
    at = lambda name: now.get(name, 0.0)
    like = pose.copy()
    pose.move_hips((at("x"), at("y"), at("z")))
    pose.turn_hips(at("lean") * HIPS_LEAN, at("turn") * HIPS_TURN, at("roll"))
    pose.bend(at("lean") * (1 - HIPS_LEAN), at("turn") * (1 - HIPS_TURN), at("side") - at("roll"))
    pose.look(at("up"), at("gaze"))
    pose.rotate("DEF-head", rot("z", at("tilt")))
    stand(pose, like, at("knees"))


@dataclass
class Goal:
    """Where a hand is to be: wrist, turn of the hand, way of the elbow, bend of the fingers."""

    wrist: np.ndarray
    turn: np.ndarray
    pole: np.ndarray
    fingers: np.ndarray


@lru_cache(maxsize=None)
def finger_bones(side: str) -> tuple:
    names = base().bones
    return tuple(
        i for i, b in enumerate(names) if b.endswith(side) and ("DEF-f_" in b or "thumb" in b)
    )


@lru_cache(maxsize=None)
def finger_shape(side: str, shape) -> np.ndarray:
    """The local turns of the fingers: "fist", "point", or a curl in degrees."""
    pose = base().pose("Idle_Loop", 0.0)
    if shape == "fist":
        pose.fist(side)
    elif shape == "point":
        pose.fist(side)
        straight = base().pose("Idle_Loop", 0.0)
        straight.open_hand(side, 5.0)
        for i in finger_bones(side):
            if "index" in pose.library.bones[i]:
                pose.local[i] = straight.local[i]
    else:
        pose.open_hand(side, float(shape))
    return pose.local[list(finger_bones(side))].copy()


def hand_of(pose: Pose, side: str) -> Goal:
    """The hand as the pose has it."""
    i = pose.index(f"DEF-hand.{side}")
    fingers = pose.local[list(finger_bones(side))].copy()
    return Goal(pose.at[i].copy(), pose.turn[i].copy(), pose.elbow(side), fingers)


def laid(pose: Pose, side: str, point, normal, fingers, pole, shape=12.0) -> Goal:
    """The palm on a surface at `point`; see Pose.palm."""
    far = pose.copy()
    far.palm(side, point, normal, fingers, pole)
    return _goal(far, side, pole, shape)


def held(pose: Pose, side: str, point, up, front, pole, free=False, shape="fist") -> Goal:
    """The fist around a handle at `point`; see Pose.hold."""
    far = pose.copy()
    far.hold(side, point, up, front, pole, free)
    return _goal(far, side, pole, shape)


def _goal(far: Pose, side: str, pole, shape) -> Goal:
    i = far.index(f"DEF-hand.{side}")
    return Goal(far.at[i].copy(), far.turn[i].copy(), unit(pole), finger_shape(side, shape))


def bring(pose: Pose, side: str, goal: Goal) -> None:
    pose.local[list(finger_bones(side))] = goal.fingers
    bend_arm(pose, side, goal.wrist, goal.pole, goal.turn)


def bend_arm(pose: Pose, side: str, wrist, pole, end) -> None:
    """As Pose.reach, but the elbow stays a hinge: a much folded arm never flips its forearm."""
    a, b, c = (pose.index(f"DEF-{bone}.{side}") for bone in ("upper_arm", "forearm", "hand"))
    pa, pb, pc = pose.at[a].copy(), pose.at[b].copy(), pose.at[c].copy()
    upper, lower = np.linalg.norm(pb - pa), np.linalg.norm(pc - pb)
    line = np.asarray(wrist, float) - pa
    far = np.clip(np.linalg.norm(line) / (upper + lower), 0.2, 2.0)
    # Slows down before the arm is straight, or the elbow would snap out of it; an arm that the
    # pose already has straighter than that stays as it is.
    soft = np.clip(np.linalg.norm(pc - pa) / (upper + lower), SOFT, 0.985)
    if far > soft:
        far = soft + (0.995 - soft) * (1 - np.exp((soft - far) / (0.995 - soft)))
    far *= upper + lower
    line = unit(line)
    along = (upper**2 - lower**2 + far**2) / (2 * far)
    out = unit(np.asarray(pole, float) - line * (line @ np.asarray(pole, float)))
    elbow = pa + line * along + out * np.sqrt(max(upper**2 - along**2, 0.0))
    hand = pa + line * far
    before, after = np.cross(pc - pa, pb - pa), np.cross(line, out)
    upper_turn = frame(elbow - pa, after) @ frame(pb - pa, before).T @ pose.turn[a]
    lower_turn = frame(hand - elbow, after) @ frame(pc - pb, before).T @ pose.turn[b]
    pose.local[a] = pose.turn[pose.library.parents[a]].T @ upper_turn
    pose.local[b] = upper_turn.T @ lower_turn
    pose.local[c] = lower_turn.T @ end
    pose.update()


def midway(a: Goal, b: Goal, share: float, arc=None) -> Goal:
    """From a to b; `arc` is how far the hand leaves the straight line half way."""
    if share <= 0.0 or share >= 1.0:
        return a if share <= 0.0 else b
    wrist = a.wrist * (1 - share) + b.wrist * share
    if arc is not None:
        wrist = wrist + np.asarray(arc, float) * np.sin(np.pi * share)
    by = Rotation.from_matrix(np.swapaxes(a.fingers, 1, 2) @ b.fingers).as_rotvec() * share
    fingers = a.fingers @ Rotation.from_rotvec(by).as_matrix()
    return Goal(wrist, mix(a.turn, b.turn, share), a.pole * (1 - share) + b.pole * share, fingers)


def travel(pose: Pose, side: str, t: float, stops: list) -> None:
    """Takes a hand along `stops`: (phase, goal) or (phase, goal, arc on the way there).

    A goal is a function without arguments that gives a Goal, or None for the arm of the pose.
    Goals may move with the body or with the time: the hand rests on what it is at.
    """
    own = hand_of(pose, side)
    find = lambda goal: own if goal is None else goal()
    if t <= stops[0][0] or t >= stops[-1][0]:
        bring(pose, side, find(stops[0 if t <= stops[0][0] else -1][1]))
        return
    a, b = next((a, b) for a, b in pairwise(stops) if a[0] <= t < b[0])
    if a[1] is b[1]:
        bring(pose, side, find(a[1]))
        return
    share = ease((t - a[0]) / (b[0] - a[0]))
    bring(pose, side, midway(find(a[1]), find(b[1]), share, b[2] if len(b) > 2 else None))


# --- Walking and waiting with a load ----------------------------------------------------------


def _calm(pose, share: float):
    """Takes away part of the swing of the spine that the walk has."""
    still = base().pose("Idle_Loop", 0.0)
    for bone in CALMED:
        i = pose.index(bone)
        pose.local[i] = mix(pose.local[i], still.local[i], share)
    pose.update()


def _belly_hand(pose, side: str, middle, half=0.19) -> Goal:
    """One palm under the edge of a load whose hands-line has its middle at `middle`."""
    out = 1.0 if side == "L" else -1.0
    point = np.asarray(middle, float) + np.array([out * half, 0.0, 0.0])
    # The palm looks up and inwards, the elbow stays by the ribs.
    return laid(
        pose, side, point, (out * 0.85, -0.8, -0.1), (-out * 0.35, 0.08, 1.0),
        (out * 0.6, -0.35, -1.0), 24.0,
    )


def _belly_middle(pose) -> np.ndarray:
    hips = pose.joint("DEF-hips")
    return np.array([0.0, hips[1] + 0.14, hips[2] + 0.37])


def _belly(pose, sway: float, sink: float, tip: float):
    """Both forearms under a load at the height of the belt, close to the body."""
    _calm(pose, 0.7)
    pose.bend(lean=-5.0, side=sway)
    pose.look(up=3.0)
    middle = _belly_middle(pose) + np.array([0.0, sink, 0.0])
    for side, by in (("L", tip), ("R", -tip)):
        bring(pose, side, _belly_hand(pose, side, middle + np.array([0.0, by, 0.0])))
    return pose


def _step(t: float) -> float:
    """The dip of a load just after each foot lands, later than the hips and never even."""
    return keys({0.0: 0.55, 0.10: 1.0, 0.34: 0.0, 0.50: 0.45, 0.60: 0.9, 0.84: 0.05}, t)[0]


def carry_walk(t: float):
    swing = np.sin(2 * np.pi * (t - 0.05))
    pose = base().pose("Walk_Loop", t)
    return _belly(pose, 1.4 * swing, 0.006 - 0.016 * _step(t), 0.005 * swing)


def carry_idle(t: float):
    # Breath lifts the load a little; half way it is hitched up.
    hitch = keys({0.0: 0.0, 0.42: 0.0, 0.52: -0.007, 0.62: 0.012, 0.80: 0.0}, t)[0]
    return _belly(base().pose("Idle_Loop", t), 0.8 * np.sin(2 * np.pi * t), hitch, 0.0)


# Middle of a load on the right shoulder, from the joint: where VillagerHands puts it (its foot at
# OVER_SHOULDER), for something 0.22 m high.
ON_SHOULDER = np.array([-0.034, 0.255, -0.017])


def _steady_hand(pose, give=0.0) -> Goal:
    """The right palm on the front of the load, ahead of the ear and outside it, elbow low."""
    point = pose.joint("DEF-upper_arm.R") + np.array([-0.075, 0.185 + give, 0.235])
    return laid(pose, "R", point, (-0.35, -0.15, 1.0), (0.22, 1.0, 0.12), (-0.75, -0.9, 0.35), 20.0)


def _shoulder(pose, sway: float, give: float):
    """The right hand steadies the load on the shoulder, the left arm balances."""
    _calm(pose, 0.55)
    pose.bend(lean=5.0, side=-6.0 + sway)
    pose.look(up=3.0, turn=6.0)
    pose.rotate("DEF-head", rot("z", -7.0))
    # The collar bone rises to make a shelf for the load.
    pose.rotate("DEF-shoulder.R", rot("z", 5.0))
    bring(pose, "R", _steady_hand(pose, give))
    return pose


def shoulder_walk(t: float):
    sway = 1.5 * np.sin(2 * np.pi * t)
    return _shoulder(base().pose("Walk_Loop", t), sway, 0.004 - 0.010 * _step(t))


def shoulder_idle(t: float):
    give = keys({0.0: 0.0, 0.45: 0.0, 0.58: 0.010, 0.75: 0.0}, t)[0]
    return _shoulder(base().pose("Idle_Loop", t), 0.8 * np.sin(2 * np.pi * t), give)


def _bucket(pose, sway: float, swing: float, bob: float):
    """A weight in the right hand: the trunk leans away and the left arm goes out."""
    _calm(pose, 0.55)
    pose.bend(lean=2.0, side=-7.0 + sway)
    # The eyes stay level while the trunk leans.
    pose.look(up=1.0, turn=0.0)
    pose.rotate("DEF-head", rot("z", 4.0))
    pose.rotate("DEF-shoulder.R", rot("z", -4.0 - bob * 100))
    shoulder = pose.joint("DEF-upper_arm.R")
    point = shoulder + np.array([-0.15, -0.60, 0.05 + swing])
    bring(pose, "R", held(pose, "R", point, FRONT, UP, (-0.45, -0.1, -1.0), free=True))
    out = pose.joint("DEF-upper_arm.L") + np.array([0.29, -0.44, 0.05 - swing])
    arm = hand_of(pose, "L")
    bring(pose, "L", Goal(out, rot("z", -12) @ arm.turn, unit((0.4, 0.1, -1.0)), arm.fingers))
    return pose


def bucket_walk(t: float):
    # A full bucket hardly swings, and lags behind the step.
    swing = 0.030 * np.sin(2 * np.pi * (t - 0.06)) + 0.006 * np.sin(4 * np.pi * t)
    return _bucket(base().pose("Walk_Loop", t), 1.5 * np.sin(2 * np.pi * t), swing, 0.01 * _step(t))


def bucket_idle(t: float):
    swing = keys({0.0: 0.0, 0.30: 0.004, 0.65: -0.005}, t)[0]
    return _bucket(base().pose("Idle_Loop", t), 0.7 * np.sin(2 * np.pi * t), swing, 0.0)


# --- Picking up and putting down --------------------------------------------------------------


def _rising(t: float, end: Pose, turn_from: float, turn_to: float) -> tuple:
    """The body between rest and the pose that carries, before anything is bent."""
    start = base().pose("Idle_Loop", 0.0)
    return start, between_poses(start, end, ease((t - turn_from) / (turn_to - turn_from)))


def _both(t: float, end: Pose, load: dict, half: float, meet: float, leave: float, **tracks):
    """Both hands go to a load, take it at `meet` along `load`, and end as `end` has them."""
    _, pose = _rising(t, end, leave, 0.95)
    act(pose, t, False, **tracks)
    middle = keys(load, t, loop=False)
    for side, out in (("L", 1.0), ("R", -1.0)):
        on_load = lambda side=side: _belly_hand(pose, side, middle, half)
        # The left hand gets there a moment later, as hands do.
        first = meet if side == "R" else meet + 0.02
        travel(pose, side, t, [
            (0.05, None),
            (first, on_load, (out * 0.07, 0.0, 0.08)),
            (0.76, on_load),
            (0.98, lambda side=side: hand_of(end, side)),
        ])
    return pose


def lift_low(t: float):
    """Down with the knees, hands on the load, up with the legs while the load comes close."""
    end = carry_idle(0.0)
    x, y, z = _belly_middle(end)
    return _both(
        t, end,
        {0.0: [0, 0.30, 0.47], 0.52: [0, 0.30, 0.47], 0.61: [0, 0.38, 0.45],
         0.75: [0, 0.76, 0.44], 0.89: [0, y + 0.01, z + 0.02], 0.97: [x, y, z]},
        0.19, 0.38, 0.62,
        y={0.0: 0, 0.06: 0, 0.36: -0.40, 0.50: -0.41, 0.57: -0.37, 0.80: 0.0},
        z={0.0: 0, 0.36: -0.09, 0.55: -0.08, 0.80: 0.02, 0.96: 0.0},
        x={0.0: 0, 0.30: 0.015, 0.52: 0.02, 0.80: -0.01, 0.97: 0.0},
        lean={0.0: 0, 0.10: 6, 0.38: 46, 0.50: 45, 0.60: 42, 0.84: -4, 0.97: 0},
        up={0.0: 0, 0.08: -10, 0.38: -2, 0.55: 6, 0.80: 4, 0.97: 0},
        knees={0.0: 0, 0.36: 0.40, 0.55: 0.40, 0.85: 0.0},
    )


def lift_table(t: float):
    end = carry_idle(0.0)
    x, y, z = _belly_middle(end)
    return _both(
        t, end,
        {0.0: [0, 0.88, 0.50], 0.50: [0, 0.88, 0.50], 0.64: [0, 0.96, 0.47],
         0.88: [0, y + 0.02, z + 0.02], 0.97: [x, y, z]},
        0.19, 0.38, 0.55,
        y={0.0: 0, 0.34: -0.05, 0.48: -0.07, 0.66: 0.0},
        z={0.0: 0, 0.34: -0.04, 0.52: -0.05, 0.76: 0.02, 0.96: 0.0},
        x={0.0: 0, 0.30: 0.015, 0.60: -0.01, 0.95: 0.0},
        lean={0.0: 0, 0.36: 20, 0.50: 19, 0.76: -5, 0.96: 0},
        up={0.0: 0, 0.10: -9, 0.40: -5, 0.72: 3, 0.96: 0},
        knees={0.0: 0, 0.40: 0.12, 0.70: 0.0},
    )


def _on_the_way(t: float, joint: np.ndarray, ground: np.ndarray) -> np.ndarray:
    """The middle of a load from the ground, up along the body, onto the shoulder at `joint`."""
    up_front = keys(
        {0.0: ground, 0.38: ground, 0.45: ground + [0, 0.06, -0.02], 0.56: [-0.03, 0.88, 0.40],
         0.61: [-0.05, 1.02, 0.33], 0.65: [-0.06, 1.05, 0.32], 0.80: [-0.27, 1.45, 0.29],
         0.90: [-0.26, 1.70, 0.05]}, t, loop=False)
    return up_front + (joint + ON_SHOULDER - up_front) * ease((t - 0.72) / 0.18)


LOAD_ON_GROUND = np.array([0.0, 0.20, 0.47])


def shoulder_lift(t: float):
    """Squat, up to the belt with the legs, a dip of the knees, and the heave to the shoulder."""
    end = shoulder_idle(0.0)
    _, pose = _rising(t, end, 0.66, 0.95)
    act(
        pose, t, False,
        y={0.0: 0, 0.05: 0, 0.28: -0.45, 0.38: -0.46, 0.44: -0.42, 0.60: -0.02, 0.68: -0.09,
           0.76: 0.0, 0.84: -0.035, 0.96: 0.0},
        z={0.0: 0, 0.28: -0.09, 0.44: -0.08, 0.62: 0.015, 0.97: 0.0},
        x={0.0: 0, 0.28: 0.02, 0.62: 0.0, 0.70: 0.03, 0.84: -0.03, 0.97: 0.0},
        lean={0.0: 0, 0.08: 6, 0.30: 52, 0.39: 51, 0.46: 46, 0.62: -6, 0.69: 4, 0.77: -9,
              0.86: 4, 0.97: 0},
        side={0.0: 0, 0.62: 0, 0.70: 3, 0.79: -10, 0.88: 2, 0.97: 0},
        turn={0.0: 0, 0.64: 0, 0.70: 7, 0.79: -9, 0.90: -2, 0.98: 0},
        up={0.0: 0, 0.08: -10, 0.32: 0, 0.50: 8, 0.68: 0, 0.78: 5, 0.97: 0},
        tilt={0.0: 0, 0.66: 0, 0.78: -9, 0.95: 0},
        knees={0.0: 0, 0.28: 0.45, 0.45: 0.40, 0.62: 0.05, 0.69: 0.15, 0.80: 0.0},
    )
    middle = _on_the_way(t, pose.joint("DEF-upper_arm.R"), LOAD_ON_GROUND)
    # From the sides of the load the hands roll to its front as it goes back over the shoulder.
    roll = ease((t - 0.63) / 0.21)

    def on_load(side: str, out: float) -> Goal:
        low = _belly_hand(pose, side, middle, 0.135)
        front = middle + np.array([out * 0.06, -0.12 if side == "L" else -0.05, 0.215])
        over = laid(
            pose, side, front, (out * 0.35, -0.35, 1.0), (-out * 0.15, 1.0, 0.3),
            (out, -0.7, -0.1), 20.0,
        )
        return midway(low, over, roll)

    travel(pose, "R", t, [
        (0.03, None), (0.30, lambda: on_load("R", -1.0), (-0.06, 0.0, 0.10)),
        (0.88, lambda: on_load("R", -1.0)), (0.98, lambda: hand_of(end, "R"), (0, 0, 0.03)),
    ])
    travel(pose, "L", t, [
        (0.04, None), (0.32, lambda: on_load("L", 1.0), (0.06, 0.0, 0.10)),
        (0.75, lambda: on_load("L", 1.0)), (0.98, lambda: hand_of(end, "L"), (0.12, 0, 0.12)),
    ])
    return pose


# The handle of a bucket that stands beside the right foot.
HANDLE = np.array([-0.40, 0.32, -0.06])


def bucket_lift(t: float):
    """The knees and the trunk go down to the right; the weight pulls the trunk to the left."""
    end = bucket_idle(0.0)
    _, pose = _rising(t, end, 0.52, 0.92)
    act(
        pose, t, False,
        y={0.0: 0, 0.05: 0, 0.36: -0.27, 0.48: -0.28, 0.56: -0.25, 0.82: 0.0},
        x={0.0: 0, 0.34: -0.05, 0.50: -0.04, 0.72: 0.03, 0.95: 0.0},
        z={0.0: 0, 0.36: -0.05, 0.50: -0.05, 0.80: 0.01, 0.95: 0.0},
        lean={0.0: 0, 0.08: 4, 0.38: 34, 0.48: 34, 0.58: 29, 0.84: -3, 0.97: 0},
        side={0.0: 0, 0.38: 17, 0.48: 17, 0.60: 9, 0.80: -4, 0.97: 0},
        turn={0.0: 0, 0.36: -14, 0.50: -13, 0.80: 2, 0.96: 0},
        gaze={0.0: 0, 0.10: -16, 0.40: -12, 0.62: -4, 0.80: 0},
        up={0.0: 0, 0.10: -14, 0.40: -6, 0.70: 2, 0.95: 0},
        knees={0.0: 0, 0.36: 0.10, 0.55: 0.08, 0.82: 0.0},
    )
    handle = lambda: held(pose, "R", HANDLE, FRONT, UP, (-0.5, 0.1, -1.0), free=True)
    travel(pose, "R", t, [
        (0.05, None), (0.38, handle, (-0.05, 0.04, 0.02)), (0.50, handle),
        (0.88, lambda: hand_of(end, "R"), (-0.035, 0.0, 0.0)),
    ])
    # The free hand goes to the knee, then out for balance.
    knee = lambda: laid(
        pose, "L", pose.joint("DEF-shin.L") + np.array([0.02, 0.13, 0.03]),
        (0.25, 1.0, 0.45), (-0.25, -0.5, 1.0), (1.0, 0.1, -0.6), 28.0,
    )
    travel(pose, "L", t, [
        (0.06, None), (0.36, knee, (0.05, 0.0, 0.08)), (0.54, knee),
        (0.94, lambda: hand_of(end, "L"), (0.10, 0.03, 0.04)),
    ])
    return pose


# The grip of a broom that leans on a wall or a bench.
LEANING = np.array([-0.16, 1.05, 0.50])


def staff_take(t: float):
    """A step of the trunk towards a long handle, the fist closes, and it comes upright beside."""
    end = base().pose("Idle_Staff_Loop", 0.0)
    _, pose = _rising(t, end, 0.50, 0.94)
    act(
        pose, t, False,
        x={0.0: 0, 0.34: -0.02, 0.52: -0.02, 0.92: 0.0},
        y={0.0: 0, 0.20: -0.015, 0.42: -0.03, 0.70: -0.01, 0.94: 0.0},
        z={0.0: 0, 0.38: 0.035, 0.50: 0.035, 0.80: -0.01, 0.97: 0.0},
        lean={0.0: 0, 0.10: 2, 0.40: 11, 0.50: 10, 0.78: -2, 0.97: 0},
        turn={0.0: 0, 0.40: 9, 0.50: 8, 0.80: -4, 0.97: 0},
        gaze={0.0: 0, 0.14: -9, 0.46: -8, 0.80: 0},
        up={0.0: 0, 0.14: -9, 0.46: -5, 0.80: 0},
    )
    handle = lambda: held(pose, "R", LEANING, (0.0, 1.0, 0.10), FRONT, (-0.6, -0.7, -0.5), free=True)
    travel(pose, "R", t, [
        (0.05, None), (0.42, handle, (-0.06, 0.02, 0.03)), (0.50, handle),
        (0.93, lambda: hand_of(end, "R"), (-0.05, 0.05, 0.0)),
    ])
    return pose


def _back(lift, pace: dict):
    """The same road back with a pace of its own: {phase now: phase of `lift`}."""
    return lambda t: lift(keys(pace, t, loop=False)[0])


# Down slowly with the weight, up lightly without it.
set_low = _back(lift_low, {0.0: 1.0, 0.52: 0.52, 0.62: 0.40, 1.0: 0.0})
set_table = _back(lift_table, {0.0: 1.0, 0.50: 0.50, 0.62: 0.38, 1.0: 0.0})
shoulder_set = _back(shoulder_lift, {0.0: 1.0, 0.15: 0.90, 0.64: 0.38, 0.72: 0.30, 1.0: 0.0})
bucket_set = _back(bucket_lift, {0.0: 1.0, 0.52: 0.50, 0.62: 0.38, 1.0: 0.0})
staff_set = _back(staff_take, {0.0: 1.0, 0.50: 0.50, 0.60: 0.42, 1.0: 0.0})

_WALK, _IDLE = base().seconds("Walk_Loop"), base().seconds("Idle_Loop")

CLIPS = {
    "Carry_Walk": Gesture(carry_walk, _WALK, hand="both"),
    "Carry_Idle": Gesture(carry_idle, _IDLE, hand="both"),
    "Shoulder_Walk": Gesture(shoulder_walk, _WALK),
    "Shoulder_Idle": Gesture(shoulder_idle, _IDLE),
    "Bucket_Walk": Gesture(bucket_walk, _WALK),
    "Bucket_Idle": Gesture(bucket_idle, _IDLE),
    "Lift_Low": Gesture(lift_low, 3.0, loop=False, at=0.46, hand="both"),
    "Set_Low": Gesture(set_low, 3.2, loop=False, at=0.55, hand="both"),
    "Lift_Table": Gesture(lift_table, 2.2, loop=False, at=0.46, hand="both"),
    "Set_Table": Gesture(set_table, 2.4, loop=False, at=0.54, hand="both"),
    "Shoulder_Lift": Gesture(shoulder_lift, 4.8, loop=False, at=0.36, hand="both"),
    "Shoulder_Set": Gesture(shoulder_set, 4.8, loop=False, at=0.65, hand="both"),
    "Bucket_Lift": Gesture(bucket_lift, 2.4, loop=False, at=0.46),
    "Bucket_Set": Gesture(bucket_set, 2.4, loop=False, at=0.54),
    "Staff_Take": Gesture(staff_take, 1.9, loop=False, at=0.46),
    "Staff_Set": Gesture(staff_set, 2.0, loop=False, at=0.54),
}
