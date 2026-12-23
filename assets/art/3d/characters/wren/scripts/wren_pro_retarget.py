"""Candidate clips for Wren from hand-animated CC0 libraries (UAL1, UAL2, Mesh2Motion).

Writes a clips-only GLB on Wren's outfit skeleton (the model files are not touched).
On top of the rotation retarget it fixes what a plain copy gets wrong on Wren:
planted feet stay put (two-bone IK), soles never go under the floor, the wrist
keeps a natural bend (excess twist goes to the forearm) and the fingers relax.

Usage: python wren_pro_retarget.py <spec.json> <out.glb>   (bpy 5.3 module)
The spec lists the sources and, per clip, source, action, frame range and mode:
"stance" (planted feet are locked), "gait" (in-place cycle, planted feet move at
constant speed), "air" (no contacts).
"""

import json
import math
import os
import sys

import bpy
from bpy_extras import anim_utils
from mathutils import Matrix, Quaternion, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
TARGET = os.path.join(HERE, "..", "outfits", "wren_outfit_default.glb")
FPS = 60
WRIST_BEND = math.radians(40.0)  # most the hand bends away from the forearm
WRIST_TWIST = 0.65  # share of the hand's twist carried by the forearm
FINGER_RELAX = 0.65  # how far the source fingers go toward the relaxed pose
CONTACT_HEIGHT = 0.035  # ankle this close to its rest height counts as planted
CONTACT_SPEED = 0.35  # m/s, stance clips only

UE_TO_DEF = {
    "pelvis": "DEF-hips",
    "spine_01": "DEF-spine.001",
    "spine_02": "DEF-spine.002",
    "spine_03": "DEF-spine.003",
    "neck_01": "DEF-neck",
    "head": "DEF-head",
    "Head": "DEF-head",
}
for _side in "lr":
    _s = _side.upper()
    for _ue, _def in (
        ("clavicle", "shoulder"), ("upperarm", "upper_arm"), ("lowerarm", "forearm"),
        ("hand", "hand"), ("thigh", "thigh"), ("calf", "shin"), ("foot", "foot"),
        ("ball", "toe"),
    ):
        UE_TO_DEF[f"{_ue}_{_side}"] = f"DEF-{_def}.{_s}"
    for _finger in ("index", "middle", "pinky", "ring"):
        for _k in (1, 2, 3):
            UE_TO_DEF[f"{_finger}_0{_k}_{_side}"] = f"DEF-f_{_finger}.0{_k}.{_s}"
    for _k in (1, 2, 3):
        UE_TO_DEF[f"thumb_0{_k}_{_side}"] = f"DEF-thumb.0{_k}.{_s}"

# The bone each one points at, to align rest poses whatever the bone axes are.
AIM = {"DEF-hips": "DEF-spine.001", "DEF-neck": "DEF-head"}
for _k in (1, 2):
    AIM[f"DEF-spine.00{_k}"] = f"DEF-spine.00{_k + 1}"
AIM["DEF-spine.003"] = "DEF-neck"
for _s in "LR":
    for _a, _b in (
        ("shoulder", "upper_arm"), ("upper_arm", "forearm"), ("forearm", "hand"),
        ("thigh", "shin"), ("shin", "foot"), ("foot", "toe"),
    ):
        AIM[f"DEF-{_a}.{_s}"] = f"DEF-{_b}.{_s}"
    AIM[f"DEF-hand.{_s}"] = f"DEF-f_middle.01.{_s}"
    for _finger in ("f_index", "f_middle", "f_ring", "f_pinky", "thumb"):
        AIM[f"DEF-{_finger}.01.{_s}"] = f"DEF-{_finger}.02.{_s}"
        AIM[f"DEF-{_finger}.02.{_s}"] = f"DEF-{_finger}.03.{_s}"


def load_source(path, action):
    """Open a library file and return (armature, DEF name -> source bone name)."""
    if path.endswith(".blend"):
        bpy.ops.wm.open_mainfile(filepath=path, use_scripts=False)
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=path)
    rig = [o for o in bpy.data.objects if o.type == "ARMATURE"][0]
    names = {UE_TO_DEF.get(b.name, b.name): b.name for b in rig.data.bones}
    if action:
        act = bpy.data.actions[action]
        rig.animation_data_create()
        rig.animation_data.action = act
        if act.slots:
            rig.animation_data.action_slot = act.slots[0]
    return rig, names


def sample(clip):
    """World matrices of the source bones, at FPS, plus its rest pose."""
    rig, names = load_source(clip["file"], clip.get("action"))
    scene = bpy.context.scene
    src_fps = scene.render.fps / scene.render.fps_base
    act = rig.animation_data.action
    first, last = clip.get("frames", list(act.frame_range))
    world = rig.matrix_world.copy()
    rest = {d: world @ rig.data.bones[s].matrix_local for d, s in names.items()}
    count = max(1, round((last - first) / src_fps * FPS))
    poses = []
    for i in range(count + 1):
        t = first + (last - first) * i / count
        scene.frame_set(int(t), subframe=t - int(t))
        bpy.context.view_layer.update()
        poses.append({d: rig.matrix_world @ rig.pose.bones[s].matrix for d, s in names.items()})
    return rest, poses


class Wren:
    def __init__(self):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=TARGET)
        self.rig = [o for o in bpy.data.objects if o.type == "ARMATURE"][0]
        bones = self.rig.data.bones
        self.order = [b.name for b in bones if not b.name.startswith("CLOTH")]
        self.rest = {n: bones[n].matrix_local.copy() for n in self.order}
        self.parent = {n: bones[n].parent.name if bones[n].parent else None for n in self.order}
        self.local = {
            n: (self.rest[p].inverted() @ self.rest[n]) if p else self.rest[n]
            for n, p in self.parent.items()
        }

    def head(self, name):
        return self.rest[name].translation

    def leg(self):
        return (self.head("DEF-thigh.L") - self.head("DEF-shin.L")).length + (
            self.head("DEF-shin.L") - self.head("DEF-foot.L")
        ).length


def forward_of(matrices):
    """Flat facing of a skeleton, from its feet."""
    d = Vector()
    for s in "LR":
        d += matrices[f"DEF-toe.{s}"].translation - matrices[f"DEF-foot.{s}"].translation
    d.z = 0.0
    return d.normalized()


class Pose:
    """World matrices of Wren built parent first from world rotations."""

    def __init__(self, wren, rotations, hips):
        self.wren = wren
        self.rot = rotations  # name -> world Matrix 3x3
        self.hips = hips
        self.world = {}
        self.solve()

    def solve(self, start=None):
        w = self.wren
        for n in w.order:
            p = w.parent[n]
            position = (self.world[p] @ w.local[n]).translation if p else w.head(n)
            if n == "DEF-hips":
                position = self.hips
            if n in self.rot:
                m = self.rot[n].to_4x4()
            else:  # unmapped: rest relative to the parent
                m = (self.world[p] @ w.local[n]).to_3x3().to_4x4() if p else w.rest[n].to_3x3().to_4x4()
                self.rot[n] = m.to_3x3()
            m.translation = position
            self.world[n] = m

    def subtree(self, root):
        found = [root]
        for n in self.wren.order:
            if self.wren.parent[n] in found:
                found.append(n)
        return found

    def turn(self, root, rotation):
        """Rotate a bone and everything under it, about its head, in world space."""
        for n in self.subtree(root):
            self.rot[n] = rotation @ self.rot[n]
        self.solve()


def retarget_clip(wren, clip):
    rest, poses = sample(clip)
    wren = Wren()  # the source replaced the scene: load Wren again
    yaw = forward_of(rest).rotation_difference(forward_of(wren.rest)).to_matrix()

    def point(m):
        return yaw @ m.translation

    align = {}
    for n in wren.order:
        if n not in rest:
            continue
        aim = AIM.get(n)
        # Trunk, head and clavicles rest the same way on both bodies: copying the
        # motion alone keeps Wren's own posture (joint lines would hunch the back).
        if any(part in n for part in ("hips", "spine", "neck", "head", "shoulder")):
            align[n] = Matrix.Identity(3)
        elif aim and aim in rest and aim in wren.rest:
            ds = point(rest[aim]) - point(rest[n])
            dt = wren.head(aim) - wren.head(n)
            align[n] = dt.rotation_difference(ds).to_matrix()
        else:
            p = wren.parent[n]
            align[n] = align.get(p, Matrix.Identity(3))
    ankle_rest = {s: wren.head(f"DEF-foot.{s}").z for s in "LR"}
    src_leg = sum(
        (point(rest[a]) - point(rest[b])).length
        for a, b in (("DEF-thigh.L", "DEF-shin.L"), ("DEF-shin.L", "DEF-foot.L"))
    )
    k = wren.leg() / src_leg
    src_hips = point(rest["DEF-hips"])
    built = []
    for frame in poses:
        rot = {}
        for n in align:
            delta = (yaw @ frame[n].to_3x3().normalized()) @ (yaw @ rest[n].to_3x3().normalized()).inverted()
            rot[n] = delta @ align[n] @ wren.rest[n].to_3x3()
        hips = wren.head("DEF-hips") + (point(frame["DEF-hips"]) - src_hips) * k
        built.append(Pose(wren, rot, hips))
    feet = contacts(clip, poses, rest, yaw, k, built, ankle_rest)
    for f, pose in enumerate(built):
        for s in "LR":
            target, weight = feet[s][f]
            if weight > 0.0:
                reach_foot(pose, s, target, weight)
    lift_from_floor(wren, built)
    relaxed = relaxed_hand(wren)
    for pose in built:
        for s in "LR":
            relax_fingers(pose, s, relaxed)
            ease_wrist(pose, s)
    return wren, built, k


def runs(flags):
    start = None
    for i, on in enumerate(flags + [False]):
        if on and start is None:
            start = i
        elif not on and start is not None:
            yield start, i - 1
            start = None


def contacts(clip, poses, rest, yaw, k, built, ankle_rest):
    """Per side and frame: where the ankle should be and how much that counts."""
    mode = clip.get("mode", "stance")
    result = {}
    for s in "LR":
        name = f"DEF-foot.{s}"
        n = len(built)
        result[s] = [(None, 0.0)] * n
        if mode == "air":
            continue
        src = [yaw @ p[name].translation for p in poses]
        base = (yaw @ rest[name].translation).z
        flags = []
        for i, at in enumerate(src):
            low = (at.z - base) * k < CONTACT_HEIGHT
            if mode == "stance":
                step = src[min(i + 1, n - 1)] - src[max(i - 1, 0)]
                step.z = 0.0
                low = low and step.length * k * FPS / 2 < CONTACT_SPEED
            flags.append(low)
        for a, b in runs(flags):
            if b - a < 3:
                continue
            here = [built[i].world[name].translation for i in range(a, b + 1)]
            count = len(here)
            mean = sum(here, Vector()) / count
            slope = Vector()
            if mode == "gait" and count > 1:
                mid = (count - 1) / 2
                slope = sum((here[j] * (j - mid) for j in range(count)), Vector()) / sum(
                    (j - mid) ** 2 for j in range(count)
                )
                clip.setdefault("speeds", []).append(slope.y * FPS)
            for i in range(a, b + 1):
                target = mean + slope * (i - a - (count - 1) / 2)
                target.z = ankle_rest[s] + max(0.0, (src[i].z - base) * k)
                edge = min(i - a + 1, b - i + 1) / 4.0
                if a == 0:
                    edge = (b - i + 1) / 4.0
                if b == n - 1:
                    edge = (i - a + 1) / 4.0 if a else 1.0
                result[s][i] = (target, min(1.0, edge))
    return result


def reach_foot(pose, side, target, weight):
    """Two-bone IK: move the ankle to the target, keeping knee plane and sole."""
    thigh, shin, foot = (f"DEF-{p}.{side}" for p in ("thigh", "shin", "foot"))
    hip = pose.world[thigh].translation
    knee = pose.world[shin].translation
    ankle = pose.world[foot].translation
    goal = ankle.lerp(target, weight)
    a, b = (knee - hip).length, (ankle - knee).length
    reach = min((goal - hip).length, (a + b) * 0.999)
    keep = {n: pose.rot[n].copy() for n in pose.subtree(foot)}
    # Bend the knee to the right length, then swing the whole leg onto the goal.
    axis = (knee - hip).cross(ankle - knee)
    if axis.length < 1e-5:
        axis = pose.rot[thigh] @ Vector((1, 0, 0))
    axis.normalize()
    now = (knee - hip).angle(ankle - knee)
    wanted = math.pi - math.acos(max(-1.0, min(1.0, (a * a + b * b - reach * reach) / (2 * a * b))))
    pose.turn(shin, Matrix.Rotation(wanted - now, 3, axis))
    ankle = pose.world[foot].translation
    pose.turn(thigh, (ankle - hip).rotation_difference(goal - hip).to_matrix())
    for n, m in keep.items():
        pose.rot[n] = m
    pose.solve()


def lift_from_floor(wren, built):
    """Raise a foot (never the whole body) whose sole would go under the floor."""
    for pose in built:
        for s in "LR":
            foot, toe = f"DEF-foot.{s}", f"DEF-toe.{s}"
            depth = min(
                pose.world[foot].translation.z - wren.head(foot).z,
                pose.world[toe].translation.z - wren.head(toe).z,
            )
            if depth < -0.005:
                at = pose.world[foot].translation.copy()
                at.z -= depth
                reach_foot(pose, s, at, 1.0)


def relaxed_hand(wren):
    """Finger rotations relative to the hand for a loose, natural curl."""
    curls = {"f_index": 14.0, "f_middle": 20.0, "f_ring": 25.0, "f_pinky": 30.0, "thumb": 8.0}
    result = {}
    for s in "LR":
        hand = wren.head(f"DEF-hand.{s}")
        across = (wren.head(f"DEF-f_pinky.01.{s}") - wren.head(f"DEF-f_index.01.{s}")).normalized()
        along = (wren.head(f"DEF-f_middle.01.{s}") - hand).normalized()
        palm = across.cross(along).normalized()
        # The thumb sits on the palm side of the knuckles.
        if (wren.head(f"DEF-thumb.02.{s}") - hand).dot(palm) < 0:
            palm.negate()
        for finger, angle in curls.items():
            total = Matrix.Identity(3)
            for i in (1, 2, 3):
                n = f"DEF-{finger}.0{i}.{s}"
                direction = (wren.rest[n].to_3x3() @ Vector((0, 1, 0))).normalized()
                axis = direction.cross(palm).normalized()
                total = Matrix.Rotation(math.radians(angle), 3, axis) @ total
                result[n] = total @ wren.rest[n].to_3x3()
        result[f"DEF-hand.{s}"] = wren.rest[f"DEF-hand.{s}"].to_3x3()
    return result


def relax_fingers(pose, side, relaxed):
    hand = f"DEF-hand.{side}"
    carry = pose.rot[hand] @ relaxed[hand].inverted()
    for n, m in relaxed.items():
        if n == hand or not n.endswith(f".{side}"):
            continue
        aim = (carry @ m).to_quaternion()
        pose.rot[n] = pose.rot[n].to_quaternion().slerp(aim, FINGER_RELAX).to_matrix()
    pose.solve()


def ease_wrist(pose, side):
    """Limit the wrist: the forearm takes most of the twist, the bend is capped."""
    wren = pose.wren
    fore, hand = f"DEF-forearm.{side}", f"DEF-hand.{side}"
    neutral = pose.rot[fore] @ wren.rest[fore].to_3x3().inverted() @ wren.rest[hand].to_3x3()
    delta = (pose.rot[hand] @ neutral.inverted()).to_quaternion()
    if delta.w < 0:
        delta.negate()
    axis = (pose.world[hand].translation - pose.world[fore].translation).normalized()
    part = axis * Vector((delta.x, delta.y, delta.z)).dot(axis)
    twist = Quaternion((delta.w, part.x, part.y, part.z))
    if twist.magnitude < 1e-6:
        twist = Quaternion()
    twist.normalize()
    swing = delta @ twist.inverted()
    angle = swing.angle if swing.angle <= math.pi else swing.angle - 2 * math.pi
    if abs(angle) > WRIST_BEND:
        swing = Quaternion(swing.axis, math.copysign(WRIST_BEND, angle))
    carried = Quaternion().slerp(twist, WRIST_TWIST)
    hand_delta = swing @ twist
    pose.rot[fore] = carried.to_matrix() @ pose.rot[fore]
    target = hand_delta.to_matrix() @ neutral
    change = target @ pose.rot[hand].inverted()
    pose.turn(hand, change)


def write_action(wren, name, built, loop):
    frames = []
    previous = {}
    for pose in built:
        local = {}
        for n in wren.order:
            p = wren.parent[n]
            m = pose.world[n]
            basis = (pose.world[p] @ wren.local[n]).inverted() @ m if p else wren.rest[n].inverted() @ m
            at, q, _ = basis.decompose()
            if n in previous and previous[n].dot(q) < 0:
                q.negate()
            previous[n] = q
            local[n] = (q, at)
        frames.append(local)
    if loop:
        for n in wren.order:
            gap = frames[0][n][0] @ frames[-1][n][0].inverted()
            if gap.w < 0:
                gap.negate()
            drift = frames[0][n][1] - frames[-1][n][1]
            last = max(1, len(frames) - 1)
            for f, frame in enumerate(frames):
                q, at = frame[n]
                frame[n] = (Quaternion().slerp(gap, f / last) @ q, at + drift * (f / last))
    action = bpy.data.actions.new(name)
    slot = action.slots.new(id_type="OBJECT", name="Rig")
    bag = anim_utils.action_ensure_channelbag_for_slot(action, slot)
    for n in wren.order:
        for prop, size, at in (("rotation_quaternion", 4, 0), ("location", 3, 1)):
            for i in range(size):
                curve = bag.fcurves.new(f'pose.bones["{n}"].{prop}', index=i, group_name=n)
                curve.keyframe_points.add(len(frames))
                co = []
                for f, frame in enumerate(frames):
                    co += [f, frame[n][at][i]]
                curve.keyframe_points.foreach_set("co", co)
                curve.update()
    action.use_fake_user = True


def report(clip, wren, built):
    """Numbers for the hand-over: length, fastest bone turn, sinking, gait speed."""
    turn, sink = 0.0, 0.0
    speeds = sorted(clip.get("speeds", []))
    for a, b in zip(built, built[1:]):
        for n in wren.order:
            if "f_" in n or "thumb" in n or not wren.parent[n]:
                continue
            p = wren.parent[n]
            qa = (a.rot[p].inverted() @ a.rot[n]).to_quaternion()
            qb = (b.rot[p].inverted() @ b.rot[n]).to_quaternion()
            angle = math.degrees(qa.rotation_difference(qb).angle)
            turn = max(turn, min(angle, 360 - angle))
    for pose in built:
        for s in "LR":
            for part in ("foot", "toe"):
                n = f"DEF-{part}.{s}"
                sink = max(sink, wren.head(n).z - pose.world[n].translation.z)
    out = {
        "seconds": round((len(built) - 1) / FPS, 2),
        "max_turn_deg": round(turn),
        "sink_cm": round(sink * 100, 1),
    }
    if speeds:
        out["speed_mps"] = round(speeds[len(speeds) // 2], 2)
    return out


def main():
    spec_path, out = sys.argv[-2], os.path.abspath(sys.argv[-1])
    spec = json.load(open(spec_path))
    results = []
    for entry in spec["clips"]:
        clip = dict(entry, file=os.path.expandvars(spec["sources"][entry["source"]]).format(**entry))
        wren, built, k = retarget_clip(None, clip)
        results.append((clip, built))
        print("CLIP", clip["name"], report(clip, wren, built), flush=True)
    wren = Wren()
    bpy.context.scene.render.fps = FPS
    for clip, built in results:
        write_action(wren, clip["name"], built, clip.get("loop", False))
    for o in list(bpy.data.objects):
        if o != wren.rig:
            bpy.data.objects.remove(o)
    for pb in wren.rig.pose.bones:
        pb.matrix_basis = Matrix.Identity(4)
    wren.rig.animation_data_create()
    wren.rig.animation_data.action = None
    bpy.ops.export_scene.gltf(
        filepath=out,
        export_format="GLB",
        export_animations=True,
        export_animation_mode="ACTIONS",
        export_optimize_animation_size=False,
        export_def_bones=False,
    )
    print("RESULT", sorted(a.name for a in bpy.data.actions))


main()
