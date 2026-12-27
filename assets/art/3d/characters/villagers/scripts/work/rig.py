"""Skeleton, poses and curves for the work gestures of the villagers.

Space of the mannequin: metres, Y up, the figure looks at +Z and its left is +X. Everything is
read from villager_anims.glb: the rest pose and the clips the gestures start from.
Needs numpy and scipy only.
"""

import json
import struct
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Callable

import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.spatial.transform import Rotation, Slerp

VILLAGERS = Path(__file__).resolve().parents[2]
LIBRARY = VILLAGERS / "villager_anims.glb"
FPS = 30
UP = np.array([0.0, 1.0, 0.0])
FRONT = np.array([0.0, 0.0, 1.0])
SPINE = (("DEF-spine.001", 0.30), ("DEF-spine.002", 0.35), ("DEF-spine.003", 0.35))
# From the wrist to the middle of the closed fist, in the space of the hand bone.
GRIP = np.array([0.0, 0.085, 0.0])


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def rot(axis: str, degrees: float) -> np.ndarray:
    """Rotation about a world axis: x leans forward, y turns to the left, z leans to the right."""
    return Rotation.from_euler(axis, degrees, degrees=True).as_matrix()


def frame(up, front) -> np.ndarray:
    """Axes of a thing that points `up` and shows its front towards `front`."""
    a = unit(up)
    b = np.asarray(front, float)
    b = unit(b - a * (a @ b))
    return np.stack([a, b, np.cross(a, b)], 1)


def between(a, b) -> np.ndarray:
    """The shortest rotation that brings direction a onto b."""
    return Rotation.align_vectors([unit(b)], [unit(a)])[0].as_matrix()


def keys(table: dict, t: float, smooth: bool = False, loop: bool = True) -> np.ndarray:
    """Value at phase t of {phase: value or list}.

    By default the curve never overshoots its keys, so a hand rests where two keys are equal;
    `smooth` passes through them without stopping. `loop` joins the end to the start; without it
    the curve holds its first and last key.
    """
    x = np.array(sorted(table), float)
    y = np.array([np.atleast_1d(table[k]) for k in sorted(table)], float)
    if len(x) == 1:
        return y[0]
    if not loop:
        # Still before the first key and after the last: a gesture starts and ends at rest.
        wide = np.r_[x[0] - 1, x, x[-1] + 1]
        held = PchipInterpolator(wide, np.r_[y[:1], y, y[-1:]])
        curve = CubicSpline(x, y, bc_type="clamped") if smooth else held
        return curve(np.clip(t, x[0], x[-1]))
    if smooth:
        curve = CubicSpline(np.r_[x, x[0] + 1], np.r_[y, y[:1]], bc_type="periodic")
        return curve((t - x[0]) % 1 + x[0])
    wide = np.r_[x[-2:] - 1, x, x[:2] + 1]
    return PchipInterpolator(wide, np.r_[y[-2:], y, y[:2]])(t % 1)


class Library:
    """The clips and the rest pose of a .glb with one skeleton."""

    def __init__(self, path: Path):
        data = path.read_bytes()
        size = struct.unpack("<I", data[12:16])[0]
        self.json = json.loads(data[20 : 20 + size])
        self._bin = data[20 + size + 8 :]
        nodes = self.json["nodes"]
        joints = self.json["skins"][0]["joints"]
        self.bones = [nodes[j]["name"] for j in joints]
        self._of_node = {j: i for i, j in enumerate(joints)}
        parent = {c: j for j in joints for c in nodes[j].get("children", [])}
        self.parents = [self._of_node[parent[j]] if j in parent else -1 for j in joints]
        self.rest_turn = np.array([nodes[j].get("rotation", [0, 0, 0, 1]) for j in joints], float)
        self.rest_place = np.array([nodes[j].get("translation", [0, 0, 0]) for j in joints], float)

    def accessor(self, index: int) -> np.ndarray:
        a = self.json["accessors"][index]
        view = self.json["bufferViews"][a["bufferView"]]
        width = {"SCALAR": 1, "VEC3": 3, "VEC4": 4}[a["type"]]
        start = view.get("byteOffset", 0) + a.get("byteOffset", 0)
        raw = np.frombuffer(self._bin, "<f4", a["count"] * width, start)
        return raw.reshape(-1, width).astype(float)

    def names(self) -> list[str]:
        return [a["name"] for a in self.json["animations"]]

    @lru_cache(maxsize=None)
    def _tracks(self, name: str):
        clip = next(a for a in self.json["animations"] if a["name"] == name)
        turns, hips, end = {}, None, 0.0
        for channel in clip["channels"]:
            bone = self._of_node[channel["target"]["node"]]
            sampler = clip["samplers"][channel["sampler"]]
            times = self.accessor(sampler["input"])[:, 0]
            values = self.accessor(sampler["output"])
            end = max(end, times[-1])
            if channel["target"]["path"] == "rotation":
                turns[bone] = (times, Slerp(times, Rotation.from_quat(values)))
            else:
                hips = (times, values)
        return turns, hips, end

    def seconds(self, name: str) -> float:
        return self._tracks(name)[2]

    def pose(self, name: str, phase: float) -> "Pose":
        """The pose of a clip at a phase from 0 to 1."""
        turns, hips, end = self._tracks(name)
        now = phase * end
        local = Rotation.from_quat(self.rest_turn).as_matrix()
        for bone, (times, slerp) in turns.items():
            local[bone] = slerp(np.clip(now, times[0], times[-1])).as_matrix()
        place = self.rest_place.copy()
        if hips is not None:
            place[1] = [np.interp(now, hips[0], hips[1][:, k]) for k in range(3)]
        return Pose(self, local, place)


class Pose:
    """One pose of the skeleton, changed in place: local turns, and the world ones after it."""

    def __init__(self, library: Library, local: np.ndarray, place: np.ndarray):
        self.library = library
        self.local = local.copy()
        self.place = place.copy()
        self.update()

    def copy(self) -> "Pose":
        return Pose(self.library, self.local, self.place)

    def index(self, bone: str) -> int:
        return self.library.bones.index(bone)

    def update(self) -> None:
        count = len(self.library.bones)
        self.turn = np.zeros((count, 3, 3))
        self.at = np.zeros((count, 3))
        for i, p in enumerate(self.library.parents):
            if p < 0:
                self.turn[i], self.at[i] = self.local[i], self.place[i]
            else:
                self.turn[i] = self.turn[p] @ self.local[i]
                self.at[i] = self.at[p] + self.turn[p] @ self.place[i]

    def joint(self, bone: str) -> np.ndarray:
        """Where a bone starts."""
        return self.at[self.index(bone)].copy()

    def rotate(self, bone: str, by: np.ndarray) -> None:
        """Turns a bone, and what hangs from it, in the space of the world."""
        i = self.index(bone)
        parent = self.library.parents[i]
        self.local[i] = self.turn[parent].T @ by @ self.turn[i]
        self.update()

    def move_hips(self, by) -> None:
        self.place[1] += self.turn[0].T @ np.asarray(by, float)
        self.update()

    def turn_hips(self, lean=0.0, turn=0.0, side=0.0) -> None:
        self.rotate("DEF-hips", rot("y", turn) @ rot("x", lean) @ rot("z", side))

    def bend(self, lean=0.0, turn=0.0, side=0.0) -> None:
        """Trunk: forward, to the left, to the right (degrees), shared along the spine."""
        for bone, share in SPINE:
            by = rot("y", turn * share) @ rot("x", lean * share) @ rot("z", side * share)
            self.rotate(bone, by)

    def look(self, up=0.0, turn=0.0) -> None:
        """Head and neck: up and to the left (degrees)."""
        self.rotate("DEF-neck", rot("y", turn * 0.4) @ rot("x", -up * 0.4))
        self.rotate("DEF-head", rot("y", turn * 0.6) @ rot("x", -up * 0.6))

    def look_at(self, point, share=1.0) -> None:
        """Turns the head so that the eyes meet `point`; `share` below 1 leaves some to the eyes."""
        head = self.index("DEF-head")
        gaze = self.turn[head] @ self.library_front()
        wanted = np.asarray(point, float) - self.at[head] - np.array([0, 0.08, 0])
        by = Rotation.from_matrix(between(gaze, wanted)).as_rotvec() * share
        self.rotate("DEF-neck", Rotation.from_rotvec(by * 0.35).as_matrix())
        self.rotate("DEF-head", Rotation.from_rotvec(by * 0.65).as_matrix())

    def library_front(self) -> np.ndarray:
        """The direction of the eyes in the space of the head bone."""
        rest = Pose(self.library, Rotation.from_quat(self.library.rest_turn).as_matrix(), self.library.rest_place)
        return rest.turn[self.index("DEF-head")].T @ FRONT

    def reach(self, a: str, b: str, c: str, goal, pole, end=None) -> None:
        """Two bones: brings c to `goal`, the joint b towards `pole`; `end` is the turn c keeps."""
        ia, ib, ic = self.index(a), self.index(b), self.index(c)
        pa, pb, pc = self.at[ia].copy(), self.at[ib].copy(), self.at[ic].copy()
        end = self.turn[ic].copy() if end is None else end
        upper, lower = np.linalg.norm(pb - pa), np.linalg.norm(pc - pb)
        line = np.asarray(goal, float) - pa
        far = np.clip(np.linalg.norm(line), abs(upper - lower) * 1.02, (upper + lower) * 0.995)
        line = unit(line)
        along = (upper**2 - lower**2 + far**2) / (2 * far)
        out = np.sqrt(max(upper**2 - along**2, 0.0))
        side = np.asarray(pole, float)
        side = unit(side - line * (side @ line))
        elbow, hand = pa + line * along + side * out, pa + line * far
        parent = self.library.parents
        self.local[ia] = self.turn[parent[ia]].T @ between(pb - pa, elbow - pa) @ self.turn[ia]
        self.update()
        now = self.at[ic] - self.at[ib]
        self.local[ib] = self.turn[ia].T @ between(now, hand - self.at[ib]) @ self.turn[ib]
        self.update()
        self.local[ic] = self.turn[ib].T @ end
        self.update()

    def elbow(self, side: str) -> np.ndarray:
        """The direction the elbow points to now: a `pole` that leaves the arm as it is."""
        shoulder, elbow, hand = (self.joint(f"DEF-{b}.{side}") for b in ("upper_arm", "forearm", "hand"))
        line = unit(hand - shoulder)
        return unit((elbow - shoulder) - line * (line @ (elbow - shoulder)))

    def fingers(self, side: str, clip: str, phase=0.0) -> None:
        """Closes or opens a hand as another clip has it."""
        other = self.library.pose(clip, phase)
        for i, bone in enumerate(self.library.bones):
            if bone.endswith(side) and ("DEF-f_" in bone or "thumb" in bone):
                self.local[i] = other.local[i]
        self.update()

    def fist(self, side: str) -> None:
        """The hand closed around a handle."""
        self.fingers(side, "Idle_Staff_Loop" if side == "R" else "TreeChopping_Loop")

    def open_hand(self, side: str, curl=12.0) -> None:
        """The hand open and at ease; `curl` bends each joint of the fingers (degrees)."""
        rest = Rotation.from_quat(self.library.rest_turn).as_matrix()
        for i, bone in enumerate(self.library.bones):
            if not bone.endswith(side) or not ("DEF-f_" in bone or "thumb" in bone):
                continue
            amount = curl * (0.4 if "thumb" in bone else 1.0)
            self.local[i] = rest[i] @ rot("x", amount)
        self.update()

    def palm(self, side: str, point, normal, fingers, pole) -> None:
        """Lays the palm on `point`: `normal` leaves the surface, `fingers` is where they point."""
        axes = palm_axes(self.library, side)
        turn = frame(fingers, normal) @ axes.T
        wrist = np.asarray(point, float) - turn @ (GRIP + palm_out(self.library, side) * -0.02)
        self._arm(side, wrist, pole, turn)

    def hold(self, side: str, point, up, front, pole, free=False) -> None:
        """Closes on a handle at `point` that points `up` and shows its front towards `front`.

        `free` lets the fist turn around the handle until the wrist follows the forearm.
        """
        up_in, front_in = handle_axes(self.library, side)
        turn = frame(up, front) @ frame(up_in, front_in).T
        point = np.asarray(point, float)
        for _ in range(4 if free else 1):
            self._arm(side, point - turn @ GRIP, pole, turn)
            if not free:
                break
            axis = unit(up)
            arm = self.joint(f"DEF-hand.{side}") - self.joint(f"DEF-forearm.{side}")
            along = unit(arm - axis * (axis @ arm))
            now = turn @ UP
            now = unit(now - axis * (axis @ now))
            angle = np.arctan2(np.cross(now, along) @ axis, now @ along)
            turn = Rotation.from_rotvec(axis * angle).as_matrix() @ turn

    def _arm(self, side: str, wrist, pole, turn) -> None:
        self.reach(f"DEF-upper_arm.{side}", f"DEF-forearm.{side}", f"DEF-hand.{side}", wrist, pole, turn)

    def fist_at(self, side: str) -> np.ndarray:
        """Middle of the closed hand."""
        i = self.index(f"DEF-hand.{side}")
        return self.at[i] + self.turn[i] @ GRIP

    def plant(self, like: "Pose", left=(0, 0, 0), right=(0, 0, 0), knees=0.15) -> None:
        """Keeps the feet where `like` has them, moved by `left` and `right`: they never slide."""
        for side, by, out in (("L", left, knees), ("R", right, -knees)):
            foot = f"DEF-foot.{side}"
            goal = like.joint(foot) + np.asarray(by, float)
            pole = np.array([out, 0.0, 1.0])
            self.reach(f"DEF-thigh.{side}", f"DEF-shin.{side}", foot, goal, pole, like.turn[like.index(foot)])


@lru_cache(maxsize=None)
def handle_axes(library: Library, side: str):
    """In the hand bone: where a held handle points, and where its front looks."""
    if side == "R":
        hand = library.pose("Idle_Staff_Loop", 0.0)
        turn = hand.turn[hand.index("DEF-hand.R")]
        return turn.T @ UP, turn.T @ FRONT
    up, front = handle_axes(library, "R")
    mirror = np.diag([-1.0, 1.0, 1.0])
    rest = library.pose(library.names()[0], 0.0)
    rest = Pose(library, Rotation.from_quat(library.rest_turn).as_matrix(), library.rest_place)
    right = rest.turn[rest.index("DEF-hand.R")]
    left = rest.turn[rest.index("DEF-hand.L")]
    return left.T @ mirror @ right @ up, left.T @ mirror @ right @ front


@lru_cache(maxsize=None)
def palm_out(library: Library, side: str) -> np.ndarray:
    """In the hand bone: the direction the palm looks at (down, when the arms are spread)."""
    rest = Pose(library, Rotation.from_quat(library.rest_turn).as_matrix(), library.rest_place)
    return rest.turn[rest.index(f"DEF-hand.{side}")].T @ -UP


def palm_axes(library: Library, side: str) -> np.ndarray:
    """Axes of the hand bone as `frame(fingers, away from the palm)`."""
    return frame(UP, -palm_out(library, side))


@dataclass
class Gesture:
    """A clip: `pose` gives the pose at a phase from 0 to 1.

    `at` is the phase at which the hands touch the work, `hand` which one does ("L", "R" or
    "both"): the game moves the hands from there onto the real thing. `tool` is a model of
    assets/art/3d/props/village_tools that the right hand holds, with its handle at the origin,
    pointing +Y and showing its front to +Z.
    """

    pose: Callable[[float], Pose]
    seconds: float
    loop: bool = True
    at: float = 0.5
    hand: str = "R"
    tool: str = ""
    # Metres along the tool, from the fist to the part that works.
    tip: float = 0.0


@lru_cache(maxsize=1)
def base() -> Library:
    return Library(LIBRARY)
