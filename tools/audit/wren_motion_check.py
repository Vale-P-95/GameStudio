#!/usr/bin/env python3
"""Measures Wren's clips joint by joint: rubber, stiffness, broken joints.

Usage: wren_motion_check.py <clips.glb> [clip ...]   (needs numpy, no Blender)

Reads the skeleton and the animations from a .glb, samples every clip at 30 fps
and checks each joint against anatomical limits. Without clip names it checks
every clip in the file. A line with FAIL lists what is over the limit; the
limits and their meaning are in tools/godot/wren_bench.md.
"""
import json
import struct
import sys

import numpy as np

FPS = 30
TYPES = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
WIDTH = {"SCALAR": 1, "VEC3": 3, "VEC4": 4, "MAT4": 16}
FORWARD = np.array([0.0, 0.0, 1.0])  # Wren faces +Z in glTF

# Limits in degrees unless said otherwise.
LIMITS = {
    "stretch_pct": 1.0,  # bone length change: rubber
    "elbow_back": 10.0,  # elbow or knee bent the wrong way
    "off_hinge": 25.0,  # elbow or knee bent sideways
    "elbow_flex": 150.0,
    "knee_flex": 150.0,
    "forearm_twist": 60.0,  # no twist bones: more wrings the sleeve
    "wrist_twist": 50.0,
    "wrist_bend": 65.0,
    "finger_bend": 100.0,
    "finger_back": 20.0,
    "pop": 45.0,  # one joint turning more than this in 1/30 s
    "knee_in_cm": 4.0,  # knee inside the hip-ankle line, seen from the front
}
# Stricter limits for walk, jog, run and sprint.
GAIT_LIMITS = {
    "knee_in_cm": 2.0,
    "knee_out_cm": 6.0,  # knee outside the hip-ankle line
    "wrist_line": 8.0,
    "head_down": 8.0,  # gaze under level
    "head_up": 10.0,
    "head_tilt": 2.0,  # sideways lean of the head, averaged over the cycle
    "walk_gaze": 5.0,  # average gaze off level in a walk  # hand off the line of the forearm
}
# Walk only: the sole must land on the heel and lie flat in mid stance.
CONTACT_CM = 3.0  # a sole point this close to the ground is touching it
FLAT_CM = 2.0  # most heel-to-ball height difference in mid stance
# Locomotion must also move: below these a gait reads as a stick.
LIVELY = {"knee_range": 50.0, "arm_swing": 20.0, "elbow_range": 10.0, "pelvis_cm": 2.0, "counter_twist": 6.0}
GAITS = ("walk", "jog", "sprint", "run")


def read(path):
    data = open(path, "rb").read()
    size = struct.unpack("<I", data[12:16])[0]
    return json.loads(data[20 : 20 + size]), data[28 + size :]


def accessor(doc, blob, index):
    acc = doc["accessors"][index]
    view = doc["bufferViews"][acc["bufferView"]]
    dtype, width = TYPES[acc["componentType"]], WIDTH[acc["type"]]
    item = dtype().itemsize * width
    stride = view.get("byteStride") or item
    start = view.get("byteOffset", 0) + acc.get("byteOffset", 0)
    raw = np.frombuffer(blob, np.uint8, (acc["count"] - 1) * stride + item, start)
    rows = np.lib.stride_tricks.as_strided(raw, (acc["count"], item), (stride, 1)).copy()
    out = rows.view(dtype).reshape(acc["count"], width).astype(float)
    return out / np.iinfo(dtype).max if acc.get("normalized") else out


def matrix(q):
    x, y, z, w = q / np.linalg.norm(q)
    return np.array(
        [
            [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
            [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
            [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
        ]
    )


def blend(a, b, k, is_rotation):
    if is_rotation and np.dot(a, b) < 0:
        b = -b
    out = a + (b - a) * k
    return out / np.linalg.norm(out) if is_rotation else out


def sample(times, values, t, is_rotation):
    i = int(np.clip(np.searchsorted(times, t) - 1, 0, max(len(times) - 2, 0)))
    if len(times) == 1:
        return values[0]
    k = np.clip((t - times[i]) / max(times[i + 1] - times[i], 1e-9), 0, 1)
    return blend(values[i], values[i + 1], k, is_rotation)


class Skeleton:
    def __init__(self, doc):
        self.nodes = doc["nodes"]
        self.parent = {c: i for i, n in enumerate(self.nodes) for c in n.get("children", [])}
        self.index = {n.get("name", ""): i for i, n in enumerate(self.nodes)}
        self.order = []
        for root in [i for i in range(len(self.nodes)) if i not in self.parent]:
            stack = [root]
            while stack:
                i = stack.pop()
                self.order.append(i)
                stack.extend(self.nodes[i].get("children", []))

    def rest(self):
        return [
            [np.array(n.get("translation", [0, 0, 0]), float), np.array(n.get("rotation", [0, 0, 0, 1]), float), np.array(n.get("scale", [1, 1, 1]), float)]
            for n in self.nodes
        ]

    def world(self, local):
        out = [None] * len(self.nodes)
        for i in self.order:
            t, q, s = local[i]
            m = np.eye(4)
            m[:3, :3] = matrix(q) * s
            m[:3, 3] = t
            out[i] = m if i not in self.parent else out[self.parent[i]] @ m
        return out


def angle(a, b):
    return np.degrees(np.arccos(np.clip(np.dot(a, b) / np.linalg.norm(a) / np.linalg.norm(b), -1, 1)))


def rot(m):
    u, _, vt = np.linalg.svd(m[:3, :3])
    return u @ vt


def swing_twist(rest_rel, now_rel):
    """Rotation from rest of a child in its parent, split about the child's Y axis."""
    d = rest_rel.T @ now_rel
    w = np.sqrt(max(0.0, 1 + np.trace(d))) / 2
    y = (d[0, 2] - d[2, 0]) / (4 * w) if w > 1e-6 else np.sqrt(max(0.0, (1 + d[1, 1]) / 2))
    twist = 2 * np.degrees(np.arctan2(y, w))
    twist = (twist + 180) % 360 - 180
    return angle(d @ [0, 1, 0], [0, 1, 0]), twist


class Hinge:
    """An elbow or a knee: flexion in its own plane and how far it leaves it."""

    def __init__(self, sk, rest, upper, lower, end, bends_to):
        self.ids = [sk.index[upper], sk.index[lower], sk.index[end]]
        a, b, c = (rest[i][:3, 3] for i in self.ids)
        frame = rot(rest[self.ids[0]])
        self.straight = frame.T @ ((b - a) / np.linalg.norm(b - a))
        side = frame.T @ bends_to
        side -= self.straight * np.dot(side, self.straight)
        self.bend = side / np.linalg.norm(side)
        self.axis = np.cross(self.straight, self.bend)

    def read(self, world):
        a, b, c = (world[i][:3, 3] for i in self.ids)
        d = rot(world[self.ids[0]]).T @ ((c - b) / np.linalg.norm(c - b))
        flex = np.degrees(np.arctan2(np.dot(d, self.bend), np.dot(d, self.straight)))
        off = np.degrees(np.arcsin(np.clip(np.dot(d, self.axis), -1, 1)))
        return flex, abs(off) if abs(flex) > 20 else 0.0


def sole_points(sk, rest_world, side):
    """Heel and ball of the foot on the ground at rest, in the foot bone's frame."""
    foot = sk.index[f"DEF-foot.{side}"]
    ankle = rest_world[foot][:3, 3]
    toe = rest_world[sk.index[f"DEF-toe.{side}"]][:3, 3]
    inverse = np.linalg.inv(rest_world[foot])
    heel = np.array([ankle[0], 0.0, ankle[2] - 0.05, 1.0])
    ball = np.array([toe[0], 0.0, toe[2], 1.0])
    return inverse @ heel, inverse @ ball


def walk_contacts(heel, ball):
    """Faults of one foot over a looping walk, from heel and ball heights in metres."""
    heel, ball = np.asarray(heel[:-1]), np.asarray(ball[:-1])
    down = np.minimum(heel, ball) < min(heel.min(), ball.min()) + CONTACT_CM / 100
    if down.all() or not down.any():
        return ["walk: the foot never leaves or never touches the ground"]
    first_up = int(np.argmin(down))
    heel, ball, down = (np.roll(a, -first_up) for a in (heel, ball, down))
    edges = np.flatnonzero(np.diff(np.r_[down, False].astype(int)))
    out = []
    for start, end in zip(edges[::2] + 1, edges[1::2] + 1):
        if end - start < 3:
            continue
        lead = (ball[start] - heel[start]) * 100
        if lead < 0.5:
            out.append(f"walk: lands on the toes or flat (ball {lead:+.1f} cm over heel)")
        mid = slice(start + int((end - start) * 0.3), start + int((end - start) * 0.6) + 1)
        tilt = float(np.median(heel[mid] - ball[mid])) * 100
        if abs(tilt) > FLAT_CM:
            out.append(f"walk: sole not flat in stance (heel {tilt:+.1f} cm over ball)")
    return out


def check(sk, doc, blob, anim):
    channels = []
    end = 0.0
    for ch in anim["channels"]:
        s = anim["samplers"][ch["sampler"]]
        times = accessor(doc, blob, s["input"])[:, 0]
        values = accessor(doc, blob, s["output"])
        if s.get("interpolation") == "CUBICSPLINE":
            values = values[1::3]
        path = ch["target"]["path"]
        if path in ("translation", "rotation", "scale"):
            channels.append((ch["target"]["node"], ["translation", "rotation", "scale"].index(path), times, values))
            end = max(end, times[-1])
    rest_world = sk.world(sk.rest())
    frames = []
    for f in range(int(round(end * FPS)) + 1):
        local = sk.rest()
        for node, slot, times, values in channels:
            local[node][slot] = sample(times, values, f / FPS, slot == 1)
        frames.append(sk.world(local))

    def pos(world, name):
        return world[sk.index[name]][:3, 3]

    def rel(world, child, parent):
        return rot(world[sk.index[parent]]).T @ rot(world[sk.index[child]])

    worst = {}

    def worse(key, value, frame, where=""):
        if value > worst.get(key, (-1e9, 0, ""))[0]:
            worst[key] = (value, frame, where)

    series = {}
    hinges = {}
    for s in "LR":
        hinges["elbow", s] = Hinge(sk, rest_world, f"DEF-upper_arm.{s}", f"DEF-forearm.{s}", f"DEF-hand.{s}", FORWARD)
        hinges["knee", s] = Hinge(sk, rest_world, f"DEF-thigh.{s}", f"DEF-shin.{s}", f"DEF-foot.{s}", -FORWARD)
    soles = {s: sole_points(sk, rest_world, s) for s in "LR"}
    segments = [(n, sk.nodes[sk.parent[i]]["name"]) for n, i in sk.index.items() if n.startswith("DEF-") and sk.nodes[sk.parent.get(i, i)].get("name", "").startswith("DEF-")]
    turning = [sk.index[n] for n in sk.index if n.startswith("DEF-")]
    for f, world in enumerate(frames):
        for child, parent in segments:
            was = np.linalg.norm(pos(rest_world, child) - pos(rest_world, parent))
            if was > 0.02:
                worse("stretch_pct", abs(np.linalg.norm(pos(world, child) - pos(world, parent)) / was - 1) * 100, f)
        for (kind, s), hinge in hinges.items():
            flex, off = hinge.read(world)
            series.setdefault((kind, s), []).append(flex)
            worse("elbow_back", -flex, f, f"{kind}.{s}")
            worse("off_hinge", off, f, f"{kind}.{s}")
            worse(f"{kind}_flex", flex, f, s)
        for s in "LR":
            fore, upper, hand = f"DEF-forearm.{s}", f"DEF-upper_arm.{s}", f"DEF-hand.{s}"
            knuckle = f"DEF-f_middle.01.{s}"
            line = angle(pos(world, hand) - pos(world, fore), pos(world, knuckle) - pos(world, hand))
            worse("wrist_line", line, f, s)
            hips = rot(rest_world[sk.index["DEF-hips"]]) @ rot(world[sk.index["DEF-hips"]]).T
            top, mid, low = (pos(world, f"DEF-{b}.{s}") for b in ("thigh", "shin", "foot"))
            thigh, leg = hips @ (mid - top), hips @ (low - top)
            off = thigh - leg * np.dot(thigh, leg) / np.dot(leg, leg)
            outward = off[0] * 100 * (1 if s == "L" else -1)  # left is +X
            worse("knee_in_cm", -outward, f, s)
            worse("knee_out_cm", outward, f, s)
            heel, ball = (world[sk.index[f"DEF-foot.{s}"]] @ p for p in soles[s])
            series.setdefault(("heel", s), []).append(heel[1])
            series.setdefault(("ball", s), []).append(ball[1])
            _, twist = swing_twist(rel(rest_world, fore, upper), rel(world, fore, upper))
            worse("forearm_twist", abs(twist), f, s)
            bend, twist = swing_twist(rel(rest_world, hand, fore), rel(world, hand, fore))
            worse("wrist_twist", abs(twist), f, s)
            worse("wrist_bend", bend, f, s)
            for finger in ("f_index", "f_middle", "f_ring", "f_pinky"):
                chain = [hand] + [f"DEF-{finger}.0{i}.{s}" for i in (1, 2, 3)]
                for parent, child in zip(chain, chain[1:]):
                    d = rest_world[sk.index[child]][:3, :3]
                    now = rel(world, child, parent)
                    was = rel(rest_world, child, parent)
                    total = angle(now @ [0, 1, 0], was @ [0, 1, 0])
                    worse("finger_bend", total, f, child[4:])
            arm = pos(world, fore) - pos(world, upper)
            chest = rot(world[sk.index["DEF-spine.003"]]) @ rot(rest_world[sk.index["DEF-spine.003"]]).T
            local_arm = chest.T @ arm
            series.setdefault(("swing", s), []).append(np.degrees(np.arctan2(local_arm[2], -local_arm[1])))
        series.setdefault("pelvis", []).append(pos(world, "DEF-hips")[1])
        head = sk.index["DEF-head"]
        gaze = rot(world[head]) @ rot(rest_world[head]).T @ FORWARD
        pitch = np.degrees(np.arcsin(np.clip(gaze[1], -1, 1)))
        worse("head_down", -pitch, f)
        worse("head_up", pitch, f)
        crown = rot(world[head]) @ rot(rest_world[head]).T @ np.array([0.0, 1.0, 0.0])
        series.setdefault("tilt", []).append(np.degrees(np.arctan2(crown[0], crown[1])))
        series.setdefault("gaze", []).append(pitch)
        yaws = []
        for bone in ("DEF-hips", "DEF-spine.003"):
            turn = rot(world[sk.index[bone]]) @ rot(rest_world[sk.index[bone]]).T
            ahead = turn @ FORWARD
            yaws.append(np.degrees(np.arctan2(ahead[0], ahead[2])))
        series.setdefault("twist", []).append(yaws[1] - yaws[0])
        if f:
            for i in turning:
                delta = rot(frames[f - 1][i]).T @ rot(world[i])
                worse("pop", np.degrees(np.arccos(np.clip((np.trace(delta) - 1) / 2, -1, 1))), f, sk.nodes[i]["name"][4:])

    name = anim["name"]
    low = name.lower()
    gait = any(g in low for g in GAITS) and not any(x in low for x in ("stop", "start", "aim", "jump"))
    limits = {**LIMITS, **GAIT_LIMITS} if gait else LIMITS
    worst["head_tilt"] = (abs(float(np.mean(series["tilt"]))), 0, "mean")
    if "walk" in low:
        worst["walk_gaze"] = (abs(float(np.mean(series["gaze"]))), 0, "mean")
    fails = [f"{k} {v:.0f} ({w} f{f})" for k, (v, f, w) in worst.items() if k in limits and v > limits[k]]
    if gait and "walk" in low:
        for s in "LR":
            found = walk_contacts(series["heel", s], series["ball", s])
            fails += [f"{line} ({s})" for line in dict.fromkeys(found)]
    if gait:
        span = lambda key: float(np.ptp(series[key]))
        got = {
            "knee_range": min(span(("knee", s)) for s in "LR"),
            "arm_swing": min(span(("swing", s)) for s in "LR"),
            "elbow_range": min(span(("elbow", s)) for s in "LR"),
            "pelvis_cm": span("pelvis") * 100,
            "counter_twist": span("twist"),
        }
        fails += [f"stiff: {k} {v:.0f} < {LIVELY[k]:.0f}" for k, v in got.items() if v < LIVELY[k]]
        extra = " | " + " ".join(f"{k}={v:.0f}" for k, v in got.items())
    else:
        extra = ""
    peaks = " ".join(f"{k}={worst[k][0]:.0f}" for k in ("elbow_flex", "forearm_twist", "wrist_line", "knee_in_cm", "head_down", "head_tilt", "finger_bend", "pop") if k in worst)
    print(f"{'FAIL' if fails else 'ok  '} {name}: {peaks}{extra}")
    for line in fails:
        print("       ", line)
    return not fails


def main():
    doc, blob = read(sys.argv[1])
    sk = Skeleton(doc)
    wanted = sys.argv[2:]
    anims = [a for a in doc["animations"] if not wanted or a["name"] in wanted]
    passed = sum(check(sk, doc, blob, a) for a in anims)
    print(f"{passed}/{len(anims)} clips within limits")


if __name__ == "__main__":
    main()
