"""Writes the work gestures of the villagers into one library of clips, and checks them.

  python3 export.py            writes villager_work_anims.glb and work_clips.json
  python3 export.py check      only prints the checks; names of clips after it check those only

A gesture passes when no bone turns more than 14 degrees in a frame, a loop closes, and the feet
of who stands do not slide (gestures that step on purpose are listed in STEPS_ON_PURPOSE).
"""

import importlib
import json
import struct
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation

sys.path.insert(0, str(Path(__file__).parent))
from rig import FPS, VILLAGERS, Gesture, base, handle_axes

# One module for each kind of work, each with a dictionary CLIPS of its own.
GROUPS = ("carry", "ground", "bench", "hang", "rest", "craft")
DATA = Path(__file__).resolve().parents[7] / "src/resources/villagers/work_clips.json"
OUT = VILLAGERS / "villager_work_anims.glb"
MOST_TURN = 14.0
# The common walk turns its shins this much by itself.
MOST_TURN_WALKING = 16.0
STEPS_ON_PURPOSE = ("Walk", "Sweep")
# When and with what hand the clips of the common library touch the work.
# `speed` slows down a clip made for a fight or for show: nobody chops for an hour at that pace.
COMMON = {
    "Farm_Harvest": {"at": 0.45, "hand": "R"},
    "Hammer": {"at": 0.05, "hand": "R"},
    "Interact": {"at": 0.4, "hand": "L"},
    "PickUp_Table": {"at": 0.3, "hand": "L"},
    "Saw": {"at": 0.45, "hand": "R"},
    "Sitting_Whittle": {"at": 0.2, "hand": "R"},
    "Stir": {"at": 0.3, "hand": "R"},
    "TreeChopping": {"at": 0.25, "hand": "R", "speed": 0.72},
}


def gestures() -> dict[str, Gesture]:
    found: dict[str, Gesture] = {}
    for group in GROUPS:
        if not (Path(__file__).parent / f"{group}.py").exists():
            continue
        clips = importlib.import_module(group).CLIPS
        assert not found.keys() & clips.keys(), f"same name twice: {found.keys() & clips.keys()}"
        found.update(clips)
    return dict(sorted(found.items()))


def sample(gesture: Gesture):
    """Times, local turns as quaternions and places of the hips; and the poses."""
    count = max(2, round(gesture.seconds * FPS) + 1)
    phases = np.linspace(0.0, 1.0, count)
    if gesture.loop:
        phases[-1] = 0.0
    poses = [gesture.pose(p) for p in phases]
    turns = np.array([Rotation.from_matrix(p.local).as_quat() for p in poses])
    for i in range(1, count):
        flip = (turns[i] * turns[i - 1]).sum(1) < 0
        turns[i][flip] *= -1
    return np.linspace(0.0, gesture.seconds, count), turns, np.array([p.place[1] for p in poses]), poses


def made(name: str):
    """One gesture, sampled: each runs in a process of its own."""
    return sample(gestures()[name])


def check(name: str, turns: np.ndarray, poses: list) -> bool:
    cos = np.abs((turns[1:] * turns[:-1]).sum(2)).clip(0, 1)
    angles = np.degrees(2 * np.arccos(cos))
    where = np.unravel_index(angles.argmax(), angles.shape)
    feet = [np.ptp([p.joint(f"DEF-foot.{s}") for p in poses], axis=0).max() for s in "LR"]
    steps = any(word in name for word in STEPS_ON_PURPOSE)
    most = MOST_TURN_WALKING if "Walk" in name else MOST_TURN
    good = angles.max() <= most and (steps or max(feet) < 0.004)
    bone = base().bones[where[1]]
    print(
        f"{'ok ' if good else 'NO '} {name:22s} turn {angles.max():5.1f} deg at frame {where[0]:3d}"
        f" ({bone}), feet {1000 * feet[0]:.0f} {1000 * feet[1]:.0f} mm"
    )
    return good


class Glb:
    def __init__(self):
        self.bin = bytearray()
        self.json = {
            "asset": {"version": "2.0", "generator": "GameStudio villagers"},
            "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [], "accessors": [],
            "bufferViews": [], "buffers": [{}], "animations": [],
        }

    def add(self, values: np.ndarray, kind: str, component=5126, limits=False) -> int:
        values = np.ascontiguousarray(values)
        self.bin += b"\0" * (-len(self.bin) % 4)
        self.json["bufferViews"].append(
            {"buffer": 0, "byteOffset": len(self.bin), "byteLength": values.nbytes}
        )
        self.bin += values.tobytes()
        entry = {
            "bufferView": len(self.json["bufferViews"]) - 1, "componentType": component,
            "count": len(values), "type": kind,
        }
        if limits:
            flat = values.reshape(len(values), -1)
            entry |= {"min": flat.min(0).tolist(), "max": flat.max(0).tolist()}
        self.json["accessors"].append(entry)
        return len(self.json["accessors"]) - 1

    def write(self, path: Path) -> None:
        self.json["buffers"][0]["byteLength"] = len(self.bin)
        text = json.dumps(self.json, separators=(",", ":")).encode()
        text += b" " * (-len(text) % 4)
        data = bytes(self.bin) + b"\0" * (-len(self.bin) % 4)
        head = struct.pack("<III", 0x46546C67, 2, 28 + len(text) + len(data))
        path.write_bytes(
            head + struct.pack("<II", len(text), 0x4E4F534A) + text
            + struct.pack("<II", len(data), 0x004E4942) + data
        )


def skeleton(glb: Glb) -> None:
    """The bones, and one triangle skinned to them: without a skin Godot makes no Skeleton3D."""
    library = base()
    glb.json["nodes"].append({"name": "Rig", "children": [1, len(library.bones) + 1]})
    rest = library.pose(library.names()[0], 0.0)
    rest.local = Rotation.from_quat(library.rest_turn).as_matrix()
    rest.place = library.rest_place.copy()
    rest.update()
    binds = np.repeat(np.eye(4, dtype="f4")[None], len(library.bones), 0)
    for i, bone in enumerate(library.bones):
        node = {
            "name": bone,
            "rotation": library.rest_turn[i].tolist(),
            "translation": library.rest_place[i].tolist(),
        }
        children = [k + 1 for k, p in enumerate(library.parents) if p == i]
        if children:
            node["children"] = children
        glb.json["nodes"].append(node)
        matrix = np.eye(4)
        matrix[:3, :3] = rest.turn[i].T
        matrix[:3, 3] = -rest.turn[i].T @ rest.at[i]
        binds[i] = matrix.T
    corners = np.array([[0, 0, 0], [0.001, 0, 0], [0, 0.001, 0]], "f4")
    glb.json["skins"] = [{
        "name": "Rig", "joints": list(range(1, len(library.bones) + 1)), "skeleton": 1,
        "inverseBindMatrices": glb.add(binds.reshape(-1, 16), "MAT4"),
    }]
    glb.json["materials"] = [{"name": "none"}]
    glb.json["meshes"] = [{"name": "Marker", "primitives": [{
        "attributes": {
            "POSITION": glb.add(corners, "VEC3", limits=True),
            "NORMAL": glb.add(np.tile(np.array([0, 0, 1], "f4"), (3, 1)), "VEC3"),
            "JOINTS_0": glb.add(np.zeros((3, 4), "u1"), "VEC4", 5121),
            "WEIGHTS_0": glb.add(np.tile(np.array([1, 0, 0, 0], "f4"), (3, 1)), "VEC4"),
        },
        "indices": glb.add(np.array([0, 1, 2], "<u4"), "SCALAR", 5125), "material": 0,
    }]}]
    glb.json["nodes"].append({"name": "Marker", "mesh": 0, "skin": 0})


def add_clip(glb: Glb, name: str, times, turns, hips) -> None:
    clip = {"name": name, "samplers": [], "channels": []}
    every = glb.add(times.astype("<f4")[:, None], "SCALAR", limits=True)
    ends = glb.add(times[[0, -1]].astype("<f4")[:, None], "SCALAR", limits=True)

    def channel(bone, path, values, kind, still):
        values = (values[[0, -1]] if still else values).astype("<f4")
        clip["samplers"].append(
            {"input": ends if still else every, "output": glb.add(values, kind), "interpolation": "LINEAR"}
        )
        clip["channels"].append(
            {"sampler": len(clip["samplers"]) - 1, "target": {"node": bone + 1, "path": path}}
        )

    for bone in range(1, turns.shape[1]):
        still = np.abs(turns[:, bone] - turns[0, bone]).max() < 2e-4
        channel(bone, "rotation", turns[:, bone], "VEC4", still)
    channel(1, "translation", hips, "VEC3", False)
    glb.json["animations"].append(clip)


def main() -> None:
    glb = Glb()
    skeleton(glb)
    data, good = {}, True
    every = gestures()
    wanted = [a for a in sys.argv[1:] if a in every] or list(every)
    with ProcessPoolExecutor() as pool:
        samples = dict(zip(wanted, pool.map(made, wanted)))
    for name in wanted:
        gesture = every[name]
        times, turns, hips, poses = samples[name]
        good &= check(name, turns, poses)
        add_clip(glb, name + ("_Loop" if gesture.loop else ""), times, turns, hips)
        entry = {"at": gesture.at, "hand": gesture.hand}
        if gesture.tool:
            entry |= {"tool": gesture.tool, "tip": gesture.tip}
        data[name] = entry
    if "check" in sys.argv:
        sys.exit(0 if good else 1)
    glb.write(OUT)
    up, front = handle_axes(base(), "R")
    grip = {"up": up.round(5).tolist(), "front": front.round(5).tolist()}
    DATA.write_text(json.dumps({"grip": grip, "clips": COMMON | data}, indent="\t") + "\n")
    print(len(data), "clips,", OUT.stat().st_size // 1024, "KB")
    sys.exit(0 if good else 1)


if __name__ == "__main__":
    main()
