"""Le clip del kelpie di Stillmere: un cavallo da tiro d'acqua, calmo sulla riva e violento quando parte.

Legge lo scheletro di `kelpie_rigged.glb` e scrive `kelpie_gesti.glb`: solo ossa e animazioni (un triangolo fittizio tiene in
piedi lo scheletro in Godot), così mesh e texture non si ricaricano in Git LFS. Gli zoccoli sono risolti con la cinematica
inversa: a terra restano piantati e, nel passo e nel galoppo, scorrono all'indietro alla velocità del corpo.

Spazio glTF: +Y alto, +Z avanti, +X sinistra del cavallo. Rotazione positiva su X: un arto va indietro, il collo scende.

Uso: python clip_kelpie.py [kelpie_rigged.glb] [kelpie_gesti.glb]   (solo numpy e scipy)
"""

import json
import struct
import sys
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation

FPS = 30
CREATURE = Path(__file__).resolve().parents[2] / "assets/art/creatures/kelpie"
LEGS = ["hind.L", "front.L", "hind.R", "front.R"]
NECK = ["neck_01", "neck_02", "head"]
TAIL = [f"tail_{i:02d}" for i in range(1, 6)]
## Speed (m/s) at which the hooves stay put on the ground, per gait, for a model of scale 1.
SPEEDS: dict[str, float] = {}


def rx(a):
    return Rotation.from_euler("x", a, degrees=True)


def ry(a):
    return Rotation.from_euler("y", a, degrees=True)


def rz(a):
    return Rotation.from_euler("z", a, degrees=True)


def smooth(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * t * (t * (t * 6.0 - 15.0) + 10.0)


def curve(t, *keys):
    """Value at time t through keys (time, value), eased between one key and the next."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys[:-1], keys[1:]):
        if t <= t1:
            return v0 + (v1 - v0) * smooth((t - t0) / (t1 - t0))
    return keys[-1][1]


class Skeleton:
    def __init__(self, path):
        blob = Path(path).read_bytes()
        size = struct.unpack("<I", blob[12:16])[0]
        self.doc = json.loads(blob[20 : 20 + size])
        nodes = self.doc["nodes"]
        self.index = {n["name"]: i for i, n in enumerate(nodes)}
        self.parent = {nodes[c]["name"]: n["name"] for n in nodes for c in n.get("children", [])}
        self.order, stack = [], [n["name"] for n in nodes if n["name"] not in self.parent]
        while stack:
            name = stack.pop(0)
            self.order.append(name)
            stack += [nodes[c]["name"] for c in nodes[self.index[name]].get("children", [])]
        self.local_q, self.local_p, self.rest_q, self.rest_p = {}, {}, {}, {}
        for name in self.order:
            node = nodes[self.index[name]]
            q = Rotation.from_quat(node.get("rotation", [0, 0, 0, 1]))
            p = np.array(node.get("translation", [0.0, 0.0, 0.0]))
            self.local_q[name], self.local_p[name] = q, p
            up = self.parent.get(name)
            if up is None:
                self.rest_q[name], self.rest_p[name] = q, p
            else:
                self.rest_q[name] = self.rest_q[up] * q
                self.rest_p[name] = self.rest_p[up] + self.rest_q[up].apply(p)


class Pose:
    """World rotations from the rest pose (`turn`) for every bone, resolved parent first."""

    def __init__(self):
        self.turn: dict[str, Rotation] = {}  # extra rotation in the world, inherited by children
        self.shift = np.zeros(3)  # of the hips (m)
        self.hoof: dict[str, np.ndarray] = {}  # fetlock target minus its rest place
        self.cannon: dict[str, float] = {}  # pitch of the cannon bone (deg, + folds back)
        self.pastern: dict[str, float] = {}

    def add(self, bone, rotation):
        self.turn[bone] = rotation * self.turn.get(bone, Rotation.identity())


def solve(sk: Skeleton, pose: Pose):
    world_q, world_p, acc = {}, {}, {}
    for name in sk.order:
        up = sk.parent.get(name)
        base = acc[up] if up else Rotation.identity()
        place = world_p[up] + world_q[up].apply(sk.local_p[name]) if up else sk.rest_p[name].copy()
        if name == "hips":
            place = place + pose.shift
        leg = _leg_of(name)
        if leg and name.split(".")[0].endswith("_upper"):
            angles = _ik(sk, leg, place, pose)
            for part, angle in zip(("upper", "lower", "foot", "toe"), angles):
                bone = _bone(leg, part)
                acc[bone] = rx(angle)
        if not leg:
            acc[name] = pose.turn.get(name, Rotation.identity()) * base
        world_q[name] = acc[name] * sk.rest_q[name]
        world_p[name] = place
    return world_q, world_p


def _bone(leg, part):
    pair, side = leg.split(".")
    return f"{pair}_{part}.{side}"


def _leg_of(name):
    for pair in ("hind", "front"):
        if name.startswith(pair + "_"):
            return f"{pair}.{name.split('.')[1]}"
    return None


def _angle(v):
    """Direction in the side plane: 0 is straight down, positive towards the back."""
    return np.degrees(np.arctan2(-v[2], -v[1]))


def _ik(sk, leg, root, pose):
    a, b, c, t = (sk.rest_p[_bone(leg, p)] for p in ("upper", "lower", "foot", "toe"))
    cannon = pose.cannon.get(leg, 0.0)
    pastern = pose.pastern.get(leg, 0.0)
    target_t = t + pose.hoof.get(leg, np.zeros(3))
    # A turned pastern would push the tip of the hoof into the ground: lift the fetlock by that much.
    p = np.radians(pastern)
    target_t = target_t + np.array([0.0, max(0.127 * np.cos(p) + 0.1 * np.sin(p) - 0.127, 0.0), 0.0])
    target_c = target_t - rx(cannon).apply(t - c)
    l1 = np.linalg.norm((b - a)[1:])
    l2 = np.linalg.norm((c - b)[1:])
    reach = target_c - root
    dist = np.clip(np.hypot(reach[1], reach[2]), abs(l1 - l2) + 0.02, l1 + l2 - 0.002)
    towards = _angle(reach)
    bend = np.degrees(np.arccos(np.clip((l1 * l1 + dist * dist - l2 * l2) / (2 * l1 * dist), -1, 1)))
    # The elbow goes back, the stifle goes forward.
    sign = 1.0 if leg.startswith("front") else -1.0
    upper_dir = towards + sign * bend
    knee = root[1:] + l1 * np.array([-np.cos(np.radians(upper_dir)), -np.sin(np.radians(upper_dir))])
    end = root[1:] + dist * np.array([-np.cos(np.radians(towards)), -np.sin(np.radians(towards))])
    low = end - knee
    lower_dir = np.degrees(np.arctan2(-low[1], -low[0]))
    return (
        upper_dir - _angle(b - a),
        lower_dir - _angle(c - b),
        cannon,
        pastern,
    )


# ------------------------------------------------------------------ pieces of a pose


def breathe(p, t, rate=0.28, depth=1.0):
    s = np.sin(2 * np.pi * rate * t)
    p.shift[1] += 0.006 * depth * s
    p.add("chest", rx(-0.7 * depth * s))
    p.add("neck_01", rx(0.7 * depth * s))


def tail(p, t, sway=9.0, rate=0.45, lift=0.0, wave=0.55):
    for i, bone in enumerate(TAIL):
        phase = 2 * np.pi * rate * t - i * wave
        p.add(bone, rz(sway * np.sin(phase) * (0.35 + 0.18 * i)))
        # Positive turns what hangs towards the back: a lifted tail streams behind the croup.
        p.add(bone, rx(lift * (1.0 - 0.17 * i)))


def neck(p, low, high, head, turn=0.0, tilt=0.0):
    """Pitch of the two neck bones and the head (deg, + down), and how far it looks aside."""
    for bone, pitch, share in zip(NECK, (low, high, head), (0.3, 0.3, 0.4)):
        p.add(bone, rx(pitch))
        p.add(bone, ry(turn * share))
    p.add("head", rz(tilt))


def gait(p, phase, offsets, duty, stride, lift, fold, hind_fold):
    """Hooves of a cycle in place: on the ground they slide back, then swing forward folded."""
    for leg, offset in zip(LEGS, offsets):
        u = (phase - offset) % 1.0
        front = leg.startswith("front")
        if u < duty:
            k = u / duty
            z, y = stride * (0.5 - k), 0.0
            # The heel comes up just before the hoof leaves the ground.
            roll = smooth((k - 0.72) / 0.28)
            cannon, pastern = 8.0 * roll, 42.0 * roll
        else:
            k = (u - duty) / (1.0 - duty)
            z = stride * (smooth(k) - 0.5)
            y = lift * np.sin(np.pi * k) ** 1.2 * (1.0 if front else 0.75)
            bend = np.sin(np.pi * min(k * 1.12, 1.0))
            cannon = (fold if front else hind_fold) * bend + 8.0 * (1.0 - smooth(k * 3.0))
            pastern = 42.0 * (1.0 - smooth(k * 2.2)) + (fold * 0.55) * bend - 10.0 * np.sin(np.pi * smooth((k - 0.6) / 0.4))
        p.hoof[leg] = np.array([0.0, y + 0.01 * (y > 0), z])
        p.cannon[leg] = cannon
        p.pastern[leg] = pastern


# ------------------------------------------------------------------ the clips


def graze(t, T):
    """Head down in the grass at the water's edge, a near foreleg set forward, the jaw working."""
    p = Pose()
    nibble = np.sin(2 * np.pi * 1.5 * t) * curve(t % 3.0, (0, 0), (0.4, 1), (2.2, 1), (2.8, 0), (3, 0))
    reach = np.sin(2 * np.pi * t / T)
    breathe(p, t, 1 / 3.0)
    p.add("chest", rx(9.0))
    p.shift[1] -= 0.05
    neck(p, 68 + 2 * reach, 18, -58 + 4 * nibble, turn=10 * reach, tilt=3 * nibble)
    p.hoof["front.L"] = np.array([0.02, 0.0, 0.2])
    p.hoof["front.R"] = np.array([0.0, 0.0, -0.14])
    tail(p, t, 12.0, 2 / T, 0.0)
    return p


def stand(t, T):
    p = Pose()
    breathe(p, t, 1 / (T / 1.0))
    neck(p, 4 * np.sin(2 * np.pi * t / T), 0, 2 * np.sin(4 * np.pi * t / T), turn=8 * np.sin(2 * np.pi * t / T + 1))
    tail(p, t, 8.0, 1 / T)
    return p


def look(t, T):
    """From the grass the head comes up and finds whoever is there; ends as `Idle` begins."""
    p = Pose()
    g = graze(0.0, 6.0)
    k = smooth(t / 1.5)
    over = curve(t, (0, 0), (1.1, 1), (T, 0))
    p.shift = g.shift * (1 - k)
    for bone, q in g.turn.items():
        p.turn[bone] = Rotation.from_rotvec(q.as_rotvec() * (1 - k))
    p.add("neck_01", rx(-9 * over))
    p.add("head", rx(5 * over))
    for leg, v in g.hoof.items():
        step = smooth((t - 0.5) / 0.7)
        p.hoof[leg] = v * (1 - step) + np.array([0, 0.07 * np.sin(np.pi * step), 0])
        p.cannon[leg] = 30 * np.sin(np.pi * step)
    tail(p, t, 8.0 * k, 0.25, 6 * over)
    return p


def walk(t, T):
    p = Pose()
    ph = t / T
    gait(p, ph, (0.0, 0.25, 0.5, 0.75), 0.66, 0.62, 0.13, 62, 45)
    p.shift[1] = -0.035 + 0.014 * np.cos(4 * np.pi * ph)
    p.add("hips", rz(1.6 * np.sin(2 * np.pi * ph)))
    p.add("hips", ry(2.0 * np.sin(2 * np.pi * ph)))
    p.add("chest", ry(-3.0 * np.sin(2 * np.pi * ph)))
    nod = np.sin(4 * np.pi * ph - 0.9)
    neck(p, 3 + 4.0 * nod, 0, -3.0 * nod)
    tail(p, t, 8.0, 1 / T, 2.0)
    return p


def gallop(t, T):
    p = Pose()
    ph = t / T
    gait(p, ph, (0.0, 0.45, 0.12, 0.58), 0.30, 1.0, 0.38, 118, 70)
    a = 2 * np.pi * ph
    p.shift[1] = -0.075 + 0.06 * np.sin(a - 1.1)
    p.add("hips", rx(6.0 * np.sin(a + 0.4)))
    p.add("spine_02", rx(-4.0 * np.sin(a - 0.3)))
    p.add("chest", rx(-3.0 * np.sin(a - 0.6)))
    # Head low and stretched out: it drives, it does not prance.
    neck(p, 24 - 9 * np.sin(a + 0.2), 2, -18 + 7 * np.sin(a - 0.4))
    tail(p, t, 6.0, 2 / T, 24.0, 0.8)
    return p


def bowed_forequarters(p, k):
    """The front legs fold under the chest until the knees touch the grass; k from 0 to 1."""
    p.add("hips", rx(17.0 * k))
    p.shift += np.array([0.0, -0.2, 0.02]) * k
    for leg in ("front.L", "front.R"):
        late = 1.0 if leg == "front.L" else 0.86
        e = smooth(np.clip(k / late, 0, 1))
        p.hoof[leg] = np.array([0.0, 0.05 * np.sin(np.pi * e) + 0.045 * e, -0.42 * e])
        p.cannon[leg] = 92.0 * e
        p.pastern[leg] = 112.0 * e
    for leg in ("hind.L", "hind.R"):
        p.hoof[leg] = np.array([0.0, 0.0, -0.06 * k])


def invite(t, T):
    """It goes down on its knees and turns its head to the one it wants on its back."""
    p = Pose()
    k = curve(t, (0, 0), (0.35, 0.05), (1.8, 1.0))
    bowed_forequarters(p, k)
    look_back = smooth((t - 1.2) / 1.0)
    neck(p, 4 * k + 8 * np.sin(np.pi * smooth(t / 1.4)), -6 * k, -6 * k, turn=46 * look_back, tilt=12 * look_back)
    tail(p, t, 5.0, 0.4)
    return p


def invite_hold(t, T):
    p = invite(2.6, 2.6)
    q = Pose()
    bowed_forequarters(q, 1.0)
    breathe(q, t, 2 / T, 1.6)
    slow = np.sin(2 * np.pi * t / T)
    neck(q, 4 + 2 * slow, -6, -6 + 3 * slow, turn=46 + 4 * slow, tilt=12 + 3 * slow)
    tail(q, t, 7.0, 2 / T)
    assert p.hoof.keys() == q.hoof.keys()
    return q


def rise(t, T):
    p = Pose()
    k = 1.0 - smooth(t / T)
    bowed_forequarters(p, k)
    neck(p, -14 * np.sin(np.pi * smooth(t / T)), -6 * k, -6 * k, turn=46 * k * k, tilt=12 * k)
    tail(p, t, 6.0, 0.6, 12 * np.sin(np.pi * t / T))
    return p


def rear(t, T):
    """The warning before the charge: it gathers on the quarters, rears, and strikes the water."""
    p = Pose()
    up = curve(t, (0, 0), (0.3, -0.12), (0.85, 1.0), (1.1, 0.94), (1.45, -0.06), (T, 0))
    lift = max(up, 0.0)
    crouch = curve(t, (0, 0), (0.3, 1), (0.8, 0.45), (1.3, 0.2), (1.5, 0.8), (T, 0))
    p.add("hips", rx(-38.0 * lift))
    p.add("spine_02", rx(-5.0 * lift))
    p.shift += np.array([0.0, -0.13 * crouch, -0.14 * lift])
    paw = np.sin(2 * np.pi * 2.4 * (t - 0.6))
    hang = smooth(lift * 1.6)
    for i, leg in enumerate(("front.L", "front.R")):
        beat = paw if i == 0 else -paw
        p.hoof[leg] = np.array([0.0, (0.82 + 0.13 * beat) * lift, (0.1 + 0.12 * beat) * lift])
        p.cannon[leg] = (80 + 28 * beat) * hang
        p.pastern[leg] = (70 + 25 * beat) * hang
    for leg in ("hind.L", "hind.R"):
        p.hoof[leg] = np.array([0.0, 0.0, 0.14 * lift])
    toss = np.sin(2 * np.pi * 3.0 * t) * curve(t, (0, 0), (0.7, 1), (1.3, 0), (T, 0))
    neck(p, -6 * lift + 26 * max(crouch - lift, 0), 8 * lift, 26 * lift, turn=6 * toss, tilt=9 * toss)
    tail(p, t, 10.0, 1.4, 22 * lift)
    return p


def shake(t, T):
    """The whole hide shudders and throws water, from the head back to the tail."""
    p = Pose()
    for i, (bone, amp) in enumerate((("head", 16), ("neck_02", 9), ("neck_01", 7), ("chest", 6), ("spine_02", 5), ("hips", 3.5))):
        env = curve(t - 0.11 * i, (0, 0), (0.25, 1), (0.85, 1), (1.35, 0))
        p.add(bone, rz(amp * env * np.sin(2 * np.pi * 5.2 * (t - 0.05 * i))))
    neck(p, curve(t, (0, 0), (0.3, 18), (1.2, 18), (T, 0)), 6 * curve(t, (0, 0), (0.3, 1), (1.3, 1), (T, 0)), 0)
    p.shift[1] = -0.04 * curve(t, (0, 0), (0.3, 1), (1.2, 1), (T, 0))
    tail(p, t, 30 * curve(t - 0.5, (0, 0), (0.2, 1), (0.8, 0)), 4.0, 8)
    return p


def yield_(t, T):
    """The bridle is taken: a last pull of the head, then it gives in and bows it to the hand."""
    p = Pose()
    pull = curve(t, (0, 0), (0.22, 1), (0.6, -0.5), (1.0, 0.25), (1.5, 0))
    down = curve(t, (0, 0), (1.1, 0), (2.4, 1))
    neck(p, -20 * pull + 34 * down, -8 * pull + 8 * down, 18 * pull + 16 * down, turn=22 * pull, tilt=-14 * pull)
    p.shift += np.array([0.0, -0.05 * down - 0.05 * abs(pull), -0.08 * max(pull, 0)])
    p.add("hips", rx(-4 * max(pull, 0)))
    step = smooth((t - 0.3) / 0.45)
    p.hoof["front.L"] = np.array([0.0, 0.14 * np.sin(np.pi * step), 0.1 * step])
    p.cannon["front.L"] = 50 * np.sin(np.pi * step)
    tail(p, t, 12 * (1 - down) + 3, 0.6, -4 * down)
    return p


def bowed_still(t, T):
    p = yield_(2.6, 3.0)
    breathe(p, t, 1 / T, 1.4)
    tail(p, t, 3.0, 1 / T)
    return p


CLIPS = {
    "Graze": (graze, 6.0),
    "Idle": (stand, 4.0),
    "Look": (look, 2.0),
    "Walk": (walk, 1.5),
    "Run": (gallop, 0.6),
    "Invite": (invite, 2.6),
    "InviteHold": (invite_hold, 4.0),
    "Rise": (rise, 1.2),
    "Rear": (rear, 1.8),
    "Shake": (shake, 1.8),
    "Yield": (yield_, 3.0),
    "Bowed": (bowed_still, 4.0),
}


def build(source, target):
    sk = Skeleton(source)
    joints = [sk.doc["nodes"][i]["name"] for i in sk.doc["skins"][0]["joints"]]
    chunk = bytearray()
    views, accessors = [], []

    def add(array, kind, component=5126, minmax=False):
        raw = array.tobytes()
        while len(chunk) % 4:
            chunk.append(0)
        views.append({"buffer": 0, "byteOffset": len(chunk), "byteLength": len(raw)})
        chunk.extend(raw)
        acc = {"bufferView": len(views) - 1, "componentType": component, "count": len(array), "type": kind}
        if minmax:
            flat = array.reshape(len(array), -1)
            acc["min"], acc["max"] = flat.min(0).tolist(), flat.max(0).tolist()
        accessors.append(acc)
        return len(accessors) - 1

    nodes = [dict(n) for n in sk.doc["nodes"]]
    position = add(np.zeros((3, 3), np.float32), "VEC3", minmax=True)
    joint0 = add(np.zeros((3, 4), np.uint8), "VEC4", 5121)
    weight = add(np.tile(np.array([1, 0, 0, 0], np.float32), (3, 1)), "VEC4")
    inverse = []
    for name in joints:
        m = np.eye(4)
        m[:3, :3] = sk.rest_q[name].as_matrix()
        m[:3, 3] = sk.rest_p[name]
        inverse.append(np.linalg.inv(m).T)  # column major
    bind = add(np.array(inverse, np.float32).reshape(len(joints), 16), "MAT4")

    animations = []
    for clip, (make, seconds) in CLIPS.items():
        count = int(round(seconds * FPS)) + 1
        times = (np.arange(count) / FPS).astype(np.float32)
        quats = {n: np.zeros((count, 4), np.float32) for n in joints}
        hips = np.zeros((count, 3), np.float32)
        for f, t in enumerate(times):
            world_q, world_p = solve(sk, make(float(t), seconds))
            for name in joints:
                up = sk.parent[name]
                q = (world_q[up].inv() * world_q[name]).as_quat()
                if f and np.dot(q, quats[name][f - 1]) < 0:
                    q = -q
                quats[name][f] = q
            up = sk.parent["hips"]
            hips[f] = world_q[up].inv().apply(world_p["hips"] - world_p[up])
        clock = add(times, "SCALAR", minmax=True)
        samplers, channels = [], []

        def channel(node, path, data, kind):
            samplers.append({"input": clock, "output": add(data, kind), "interpolation": "LINEAR"})
            channels.append({"sampler": len(samplers) - 1, "target": {"node": node, "path": path}})

        for name in joints:
            channel(sk.index[name], "rotation", quats[name], "VEC4")
        channel(sk.index["hips"], "translation", hips, "VEC3")
        animations.append({"name": clip, "samplers": samplers, "channels": channels})

    doc = {
        "asset": {"version": "2.0", "generator": "clip_kelpie.py"},
        "scene": 0,
        "scenes": sk.doc["scenes"],
        "nodes": nodes,
        "meshes": [{"name": "kelpie", "primitives": [{"attributes": {"POSITION": position, "JOINTS_0": joint0, "WEIGHTS_0": weight}}]}],
        "skins": [{"name": sk.doc["skins"][0].get("name", "Rig"), "joints": sk.doc["skins"][0]["joints"], "inverseBindMatrices": bind}],
        "animations": animations,
        "accessors": accessors,
        "bufferViews": views,
        "buffers": [{"byteLength": len(chunk)}],
    }
    text = json.dumps(doc, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    while len(chunk) % 4:
        chunk.append(0)
    total = 12 + 8 + len(text) + 8 + len(chunk)
    Path(target).write_bytes(
        struct.pack("<4sII", b"glTF", 2, total)
        + struct.pack("<I4s", len(text), b"JSON") + text
        + struct.pack("<I4s", len(chunk), b"BIN\0") + bytes(chunk)
    )
    print(f"{target}: {len(animations)} clip, {total / 1024:.0f} KiB")


if __name__ == "__main__":
    build(
        sys.argv[1] if len(sys.argv) > 1 else CREATURE / "kelpie_rigged.glb",
        sys.argv[2] if len(sys.argv) > 2 else CREATURE / "kelpie_gesti.glb",
    )
