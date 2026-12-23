"""Brake-to-idle clips for Wren from the 100STYLE mocap (CC BY 4.0, zenodo 8127870).

Usage: python -I wren_pro_brake.py <dir with Neutral_FR.bvh> <out.glb>   (bpy module)
Reuses wren_pro_retarget.py (not edited). The mocap is retargeted in world space
(so planted feet lock to the ground), settled into UAL1 Idle_Loop with real foot
steps, then the travel is removed. The removed travel is written next to the GLB
(<out>.travel.json): the game must move the body by it for the feet not to slide.
"""

import json
import math
import os
import sys
import tempfile
import types

import bpy
from mathutils import Matrix, Quaternion, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
UAL1 = os.environ.get("PRO_UAL1", os.path.join(
    HERE, "..", "..", "mannequin", "char_mannequin_ual_v01.glb"))

# Load the retargeter's functions without running its main().
R = types.ModuleType("retarget")
R.__file__ = os.path.join(HERE, "wren_pro_retarget.py")
with open(R.__file__) as handle:
    source = handle.read().rstrip()
assert source.endswith("main()")
exec(compile(source[: -len("main()")], R.__file__, "exec"), R.__dict__)

BVH_NAMES = {"DEF-hips": "Hips", "DEF-spine.001": "Chest", "DEF-spine.002": "Chest2",
             "DEF-spine.003": "Chest4", "DEF-neck": "Neck", "DEF-head": "Head"}
for side, word in (("L", "Left"), ("R", "Right")):
    for d, s in (("shoulder", "Collar"), ("upper_arm", "Shoulder"), ("forearm", "Elbow"),
                 ("hand", "Wrist"), ("thigh", "Hip"), ("shin", "Knee"),
                 ("foot", "Ankle"), ("toe", "Toe")):
        BVH_NAMES[f"DEF-{d}.{side}"] = word + s

# name, BVH file, first and last mocap frame (60 fps), settle seconds
CLIPS = [
    ("Pro_Brake_100STYLE", "Neutral_FR", 3262, 3305, 0.62),
    ("Pro_Brake_100STYLE_B", "Neutral_FR", 3483, 3520, 0.65),
]

library_sample = R.sample


def sample_bvh(clip):
    """Source matrices of a BVH window: metres, floor at 0, running toward rest forward."""
    with open(clip["file"]) as handle:
        lines = handle.read().split("\n")
    start = lines.index("MOTION")
    first, last = clip["window"]
    rows = lines[start + 3 + first: start + 4 + last]
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "window.bvh")
        with open(path, "w") as handle:
            handle.write("\n".join(lines[:start + 1] + [f"Frames: {len(rows)}", lines[start + 2]] + rows))
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.context.scene.render.fps = 60
        bpy.ops.import_anim.bvh(filepath=path, global_scale=0.01, axis_forward="-Z", axis_up="Y")
    rig = bpy.context.object
    world = rig.matrix_world.copy()
    rest = {d: world @ rig.data.bones[s].matrix_local for d, s in BVH_NAMES.items()}
    poses = []
    for i in range(len(rows)):
        bpy.context.scene.frame_set(1 + i)
        bpy.context.view_layer.update()
        poses.append({d: rig.matrix_world @ rig.pose.bones[s].matrix for d, s in BVH_NAMES.items()})
    feet = ("DEF-foot.L", "DEF-foot.R")
    # The BVH rest has the hips at the origin: stand it on the captured floor.
    floor = min(p[n].translation.z for p in poses for n in feet)
    lift = floor - min(rest[n].translation.z for n in feet)
    for m in rest.values():
        m.translation.z += lift
    forward = R.forward_of(rest)
    travel = poses[min(12, len(poses) - 1)]["DEF-hips"].translation - poses[0]["DEF-hips"].translation
    travel.z = 0.0
    turn = travel.normalized().rotation_difference(forward).to_matrix().to_4x4()
    origin = poses[0]["DEF-hips"].translation.copy()
    origin.z = 0.0
    move = turn @ Matrix.Translation(-origin)
    poses = [{n: move @ m for n, m in p.items()} for p in poses]
    # Feet rest flat on both bodies: give the source Wren's ankle-to-toe slope.
    wren = R.Wren()
    yaw = forward.rotation_difference(R.forward_of(wren.rest)).to_matrix()
    for s in "LR":
        foot, toe = f"DEF-foot.{s}", f"DEF-toe.{s}"
        direction = yaw.inverted() @ (wren.head(toe) - wren.head(foot))
        rest[toe].translation = rest[foot].translation + direction
    return rest, poses


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * t * (t * (t * 6 - 15) + 10)


def decay(x0, v0, t, length):
    """Quintic from value x0 and speed v0 to rest at zero after length seconds."""
    u = min(1.0, t / length)
    u3, u4, u5 = u ** 3, u ** 4, u ** 5
    return (x0 * (1 - 10 * u3 + 15 * u4 - 6 * u5)
            + v0 * length * (u - 6 * u3 + 8 * u4 - 3 * u5))


def rotvec(q):
    if q.w < 0:
        q = -q
    axis, angle = q.to_axis_angle()
    return Vector(axis) * angle


def from_rotvec(v):
    return Quaternion(v.normalized(), v.length) if v.length > 1e-8 else Quaternion()


def locals_of(wren, pose):
    out = {}
    for n in wren.order:
        p = wren.parent[n]
        out[n] = (pose.rot[p].inverted() @ pose.rot[n] if p else pose.rot[n].copy()).to_quaternion()
    return out


def settle(wren, built, idle, seconds):
    """Inertialise into idle at the end of the mocap; feet step, never slide."""
    fps = R.FPS
    last, before = built[-1], built[-4]
    now, past, goal = locals_of(wren, last), locals_of(wren, before), locals_of(wren, idle)
    offset, speed = {}, {}
    for n in wren.order:
        offset[n] = rotvec(now[n] @ goal[n].inverted())
        speed[n] = rotvec(now[n] @ past[n].inverted()) * (fps / 3)
    velocity = (last.hips - before.hips) * (fps / 3)
    # Where the body comes to rest: between the two feet, and a bit of glide.
    stance = sum((idle.world[f"DEF-foot.{s}"].translation for s in "LR"), Vector()) / 2
    feet_now = sum((last.world[f"DEF-foot.{s}"].translation for s in "LR"), Vector()) / 2
    glide = last.hips + velocity * 0.12
    anchor = glide.lerp(feet_now + (idle.hips - stance), 0.6)
    anchor.z = 0.0
    home = idle.hips + anchor
    moves = {}
    for s in "LR":
        at = last.world[f"DEF-foot.{s}"].translation.copy()
        to = idle.world[f"DEF-foot.{s}"].translation + anchor
        moves[s] = (at, to)
    # A foot in the air lands first; otherwise the one further from home steps first.
    height = {s: moves[s][0].z - moves[s][1].z for s in "LR"}
    if max(height.values()) > 0.03:
        order = sorted("LR", key=lambda s: -height[s])
    else:
        order = sorted("LR", key=lambda s: -(moves[s][0] - moves[s][1]).length)
    step = {order[0]: (0.0, 0.26), order[1]: (0.28, 0.54)}
    count = round(seconds * fps)
    out = []
    for i in range(1, count + 1):
        t = i / fps
        rot, world = {}, {}
        for n in wren.order:
            off = Vector([decay(offset[n][k], speed[n][k], t, seconds * 0.9) for k in range(3)])
            q = from_rotvec(off) @ goal[n]
            p = wren.parent[n]
            world[n] = (world[p] @ q.to_matrix()) if p else q.to_matrix()
        hips = home + Vector([decay(last.hips[k] - home[k], velocity[k], t, seconds * 0.9) for k in range(3)])
        pose = R.Pose(wren, world, hips)
        for s in "LR":
            foot, toe = f"DEF-foot.{s}", f"DEF-toe.{s}"
            at, to = moves[s]
            a, b = step[s]
            u = smooth((t - a) / (b - a))
            target = at.lerp(to, u)
            gap = Vector((to.x - at.x, to.y - at.y)).length
            target.z += math.sin(math.pi * max(0.0, min(1.0, (t - a) / (b - a)))) * min(0.08, 0.02 + gap * 0.2)
            R.reach_foot(pose, s, target, 1.0)
            for n, end in ((foot, idle.rot[foot]), (toe, idle.rot[toe])):
                pose.rot[n] = last.rot[n].to_quaternion().slerp(end.to_quaternion(), u).to_matrix()
            pose.solve()
        out.append(pose)
    return out


def blur(values, sigma):
    """Gaussian smoothing; the ends extend at their own speed, so no phase pull."""
    radius = int(3 * sigma)
    n = len(values)
    head = (values[6] - values[0]) / 6
    pad = ([values[0] - head * k for k in range(radius, 0, -1)] + values + [values[-1]] * radius)
    weights = [math.exp(-0.5 * (k / sigma) ** 2) for k in range(-radius, radius + 1)]
    total = sum(weights)
    return [sum((pad[i + j] * w for j, w in enumerate(weights)), Vector()) / total for i in range(n)]


def curve(points, u):
    for (a, x), (b, y) in zip(points, points[1:]):
        if u <= b:
            return x + (y - x) * smooth((u - a) / (b - a))
    return points[-1][1]


def posture(wren, built):
    """Sell the weight: trunk leans back into the brake, hips sink, eyes stay ahead."""
    forward = R.forward_of(wren.rest)
    up = Vector((0, 0, 1))
    lateral = up.cross(forward).normalized()
    across = wren.head("DEF-upper_arm.L") - wren.head("DEF-upper_arm.R")

    def pitch(pose):
        v = pose.world["DEF-neck"].translation - pose.world["DEF-hips"].translation
        return math.atan2(v.dot(forward), v.z)

    raw = [Vector((pitch(p), 0, 0)) for p in built]
    measured = [v.x for v in blur(raw, 5.0)]
    want = [(0.0, measured[0]), (0.45, math.radians(-11)), (0.7, math.radians(-15)),
            (1.0, math.radians(-2))]
    for i, pose in enumerate(built):
        u = i / (len(built) - 1)
        pose.turn("DEF-spine.001", Matrix.Rotation(curve(want, u) - measured[i], 3, lateral))
        # Shoulders square to the travel.
        now = pose.world["DEF-upper_arm.L"].translation - pose.world["DEF-upper_arm.R"].translation
        twist = math.atan2(across.x * now.y - across.y * now.x, across.x * now.x + across.y * now.y)
        pose.turn("DEF-spine.001", Matrix.Rotation(-0.7 * twist * smooth(u / 0.3), 3, up))
        # Head: eyes on the horizon, a few degrees down.
        look = pose.rot["DEF-head"] @ wren.rest["DEF-head"].to_3x3().inverted() @ forward
        yaw = math.atan2(forward.x * look.y - forward.y * look.x, forward.x * look.x + forward.y * look.y)
        pose.turn("DEF-neck", Matrix.Rotation(-0.8 * yaw * smooth(u / 0.3), 3, up))
        look = pose.rot["DEF-head"] @ wren.rest["DEF-head"].to_3x3().inverted() @ forward
        down = math.asin(max(-1.0, min(1.0, -look.z)))
        pose.turn("DEF-neck", Matrix.Rotation((math.radians(6) - down) * 0.85 * smooth(u / 0.25), 3, lateral))
        # Sink into the legs while the feet stay where they are.
        keep = {s: (pose.world[f"DEF-foot.{s}"].translation.copy(),
                    pose.rot[f"DEF-foot.{s}"].copy(), pose.rot[f"DEF-toe.{s}"].copy()) for s in "LR"}
        pose.hips = pose.hips - up * curve([(0.0, 0.0), (0.65, 0.09), (1.0, 0.04)], u)
        pose.solve()
        for s, (at, foot, toe) in keep.items():
            R.reach_foot(pose, s, at, 1.0)
            pose.rot[f"DEF-foot.{s}"], pose.rot[f"DEF-toe.{s}"] = foot, toe
            pose.solve()


def pin(wren, built):
    """No drag at touch-down: on the ground the ankle holds its settled spot."""
    for s in "LR":
        foot, toe = f"DEF-foot.{s}", f"DEF-toe.{s}"
        rest = wren.head(foot).z
        at = [p.world[foot].translation.copy() for p in built]
        goal = [(a, 0.0) for a in at]
        for a, b in R.runs([v.z - rest < 0.02 for v in at]):
            if b - a < 3:
                continue
            spot = sum(at[(a + b) // 2: b + 1], Vector()) / (b + 1 - (a + b) // 2)
            for i in range(max(0, a - 4), min(len(at), b + 5)):
                weight = min(1.0, max(0.0, 1.0 - max(a - i, i - b) / 5))
                if weight > goal[i][1]:
                    goal[i] = (Vector((spot.x, spot.y, at[i].z)), weight)
        for pose, (to, weight) in zip(built, goal):
            if weight:
                keep = pose.rot[foot].copy(), pose.rot[toe].copy()
                R.reach_foot(pose, s, to, weight)
                pose.rot[foot], pose.rot[toe] = keep
                pose.solve()


def make(name, file, first, last, seconds, folder):
    R.sample, R.CONTACT_SPEED = library_sample, 0.35
    _, idle_clip, _ = R.retarget_clip(None, {"file": UAL1, "action": "Idle_Loop"})
    idle = idle_clip[0]
    idle_rot, idle_hips = {n: m.copy() for n, m in idle.rot.items()}, idle.hips.copy()

    R.sample = sample_bvh
    R.CONTACT_SPEED = 0.8  # braking feet drag a little: still lock them
    clip = {"name": name, "file": os.path.join(folder, file + ".bvh"), "window": (first, last)}
    wren, built, k = R.retarget_clip(None, clip)
    idle = R.Pose(wren, {n: m.copy() for n, m in idle_rot.items()}, idle_hips)
    mocap = len(built)
    posture(wren, built)
    pin(wren, built)
    built = built + settle(wren, built, idle, seconds)

    # In place: take out the smoothed hip travel, ending on the idle spot.
    ground = [Vector((p.hips.x, p.hips.y, 0.0)) for p in built]
    travel = blur(ground, 6.0)
    end = Vector((built[-1].hips.x - idle.hips.x, built[-1].hips.y - idle.hips.y, 0.0))
    for i in range(len(travel)):
        travel[i] += (end - travel[-1]) * smooth((i - mocap) / (len(travel) - 1 - mocap))
    feet_world = {s: [p.world[f"DEF-foot.{s}"].translation.copy() for p in built] for s in "LR"}
    for pose, shift in zip(built, travel):
        pose.hips = pose.hips - shift
        pose.solve()

    # Foot slide while on the ground, in world space (in place + travel).
    slide = 0.0
    for s in "LR":
        rest = wren.head(f"DEF-foot.{s}").z
        for a, b in zip(feet_world[s], feet_world[s][1:]):
            if a.z - rest < 0.015 and b.z - rest < 0.015:
                slide = max(slide, Vector((b.x - a.x, b.y - a.y)).length * R.FPS)
    forward = R.forward_of(wren.rest)
    distance = (travel[-1] - travel[0]).dot(forward)
    info = {
        "seconds": round((len(built) - 1) / R.FPS, 3),
        "brake_seconds": round((mocap - 1) / R.FPS, 3),
        "entry_speed_mps": round((travel[6] - travel[0]).length * R.FPS / 6, 2),
        "stop_distance_m": round(distance, 3),
        "max_planted_slide_mps": round(slide, 2),
        "source": f"{file}.bvh frames {first}-{last}",
        "travel_forward_m": [round((t - travel[0]).dot(forward), 4) for t in travel],
        "travel_side_m": [round((t - travel[0]).dot(Vector((-forward.y, forward.x, 0))), 4) for t in travel],
    }
    report = R.report(clip, wren, built)
    info.update(max_turn_deg=report["max_turn_deg"], sink_cm=report["sink_cm"])
    return name, built, info


def main():
    folder, out = os.path.abspath(sys.argv[-2]), os.path.abspath(sys.argv[-1])
    made = [make(*entry, folder) for entry in CLIPS]
    wren = R.Wren()
    bpy.context.scene.render.fps = R.FPS
    for name, built, info in made:
        R.write_action(wren, name, built, False)
        print("CLIP", name, {k: v for k, v in info.items() if not k.startswith("travel")}, flush=True)
    for o in list(bpy.data.objects):
        if o != wren.rig:
            bpy.data.objects.remove(o)
    for pb in wren.rig.pose.bones:
        pb.matrix_basis = Matrix.Identity(4)
    wren.rig.animation_data_create()
    wren.rig.animation_data.action = None
    bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_animations=True,
                              export_animation_mode="ACTIONS",
                              export_optimize_animation_size=False, export_def_bones=False)
    with open(os.path.splitext(out)[0] + ".travel.json", "w") as handle:
        json.dump({"fps": R.FPS, "clips": {n: i for n, _, i in made}}, handle)
    print("RESULT", sorted(a.name for a in bpy.data.actions))


main()
