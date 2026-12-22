"""Author Wren's blade combat clips (guard, three cuts, back step) with the whole body.

Usage: blender -b --python wren_blade_combat.py -- <char_wren_v01.glb> <out.glb>
(in the cloud: python wren_blade_combat.py -- <in.glb> <out.glb> with the bpy module)

The output holds only the armature and these clips: PlayerAnimator adds them next
to the clips of Wren's body, so the outfit files stay untouched.

Poses are written in the body's frame: x = Wren's left, y = up, z = forward,
metres, origin on the ground under the hips. Hands are placed from the chest,
feet from the ground, so the weight can move over planted feet. Keys are joined
with a spline: the motion keeps its speed through a key instead of stopping on
every pose. Timings follow the attack data (windup, active, recovery).
Poses were matched by eye to a Higgsfield reference video (AI_ASSET_LOG.md)."""

import json
import math
import os
import sys

import bpy
from bpy_extras import anim_utils
from mathutils import Matrix, Quaternion, Vector

SRC, OUT = sys.argv[-2], sys.argv[-1]
FPS = 60
GRIP_ALONG = 0.042  # wrist to the middle of the grip, along the hand bone
GRIP_PALM = 0.028  # and toward the palm (player.tscn PoleSocket)
# Where the closed thumb goes, right hand's space (-x is the palm side).
THUMB_MID = Vector((-0.052, 0.058, 0.036))
THUMB_TIP = Vector((-0.056, 0.078, 0.018))
# The handle crosses the palm on a slant, as a real hammer grip does: the blade
# leans from the thumb axis toward the knuckles, the edge faces the knuckles
# (player.tscn PoleSocket and Weapon.hero_roll_degrees).
TILT = math.radians(28.0)
# Blade to forearm, degrees. Inside this range the wrist bends 30 degrees at most.
BLADE_OPEN = (22.0, 94.0)
# The smallest finger closes tightest, following the slant of the handle.
FINGER_CLOSE = {"index": 0.86, "middle": 0.95, "ring": 1.04, "pinky": 1.12}
# The free hand: loose curl per finger and where its thumb rests.
RELAXED_CLOSE = {"index": 0.6, "middle": 0.95, "ring": 1.25, "pinky": 1.5}
RELAXED_THUMB_MID = Vector((-0.040, 0.055, 0.050))
RELAXED_THUMB_TIP = Vector((-0.050, 0.085, 0.048))
# Blade tip speed (m/s) from which the edge starts to lead the swing, and fully does.
SWING_SPEED = (2.0, 6.0)
BLADE_LENGTH = 0.7
# Roll of the hand about the forearm, degrees: the guard's, how far either way a
# wrist goes from it, and the most it turns in one frame.
ROLL_CENTRE = 40.0
ROLL_RANGE = 110.0
ROLL_RATE = 24.0

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.render.fps = FPS
bpy.ops.import_scene.gltf(filepath=SRC)
rig = [o for o in bpy.data.objects if o.type == "ARMATURE"][0]
for action in list(bpy.data.actions):
    bpy.data.actions.remove(action)
for obj in list(bpy.data.objects):
    if obj != rig:
        bpy.data.objects.remove(obj)
rig.animation_data_create()
rig.animation_data.action = None
for track in list(rig.animation_data.nla_tracks):
    rig.animation_data.nla_tracks.remove(track)

B = rig.data.bones
PB = rig.pose.bones
ORDER = [b.name for b in B]
for pb in PB:
    pb.rotation_mode = "QUATERNION"
ARM_LENGTH = (B["DEF-upper_arm.R"].tail_local - B["DEF-upper_arm.R"].head_local).length + (
    B["DEF-hand.R"].head_local - B["DEF-forearm.R"].head_local
).length
CHEST_REST = B["DEF-spine.003"].head_local.copy()
HIPS_REST = B["DEF-hips"].head_local.copy()


def vec(x, y, z):
    """Body frame to armature space (Z up, facing -Y)."""
    return Vector((x, -z, y))


def yaw_matrix(degrees):
    """Turn about the vertical; positive turns toward Wren's left."""
    return Matrix.Rotation(math.radians(degrees), 3, "Z")


def pitch_matrix(degrees):
    """Lean; positive bends forward."""
    return Matrix.Rotation(math.radians(degrees), 3, "X")


def update():
    bpy.context.view_layer.update()


def place(name, basis3, head=None):
    pb = PB[name]
    m = basis3.to_4x4()
    m.translation = pb.matrix.translation.copy() if head is None else head
    pb.matrix = m
    update()


def aim_bone(name, direction):
    """Rotate bone `name` so its Y axis points along `direction`."""
    basis = PB[name].matrix.to_3x3()
    swing = basis.col[1].normalized().rotation_difference(direction.normalized())
    place(name, swing.to_matrix() @ basis)


def bone_frame(direction, normal):
    y = direction.normalized()
    x = (normal - y * normal.dot(y)).normalized()
    return Matrix((x, y, x.cross(y))).transposed()


def aim_in_plane(name, direction, normal, rest_bend):
    """Point bone `name` along `direction`, rolled with the limb's bend plane.

    `rest_bend` is the way the joint points in the rest pose. Tying the roll to
    the plane keeps it steady however far the limb swings."""
    rest = B[name].matrix_local.to_3x3()
    along = rest.col[1].normalized()
    rest_normal = along.cross(rest_bend)
    turn = bone_frame(direction, normal) @ bone_frame(along, rest_normal).transposed()
    place(name, turn @ rest)


def solve_limb(upper, lower, end, target, hint, rest_bend):
    """Two-bone IK: the joint bends toward `hint`."""
    start = PB[upper].head.copy()
    l1 = (B[upper].tail_local - B[upper].head_local).length
    l2 = (B[end].head_local - B[lower].head_local).length
    reach = target - start
    # A hand right next to its shoulder would whip the whole arm around.
    nearest = 0.55 * (l1 + l2) if "arm" in upper else abs(l1 - l2) + 0.01
    dist = max(min(reach.length, (l1 + l2) * 0.998), nearest)
    way = reach.normalized()
    along = (l1 * l1 - l2 * l2 + dist * dist) / (2 * dist)
    out = math.sqrt(max(l1 * l1 - along * along, 0.0))
    side = across(hint, way)
    if "arm" in upper and side.length < 0.8 * hint.length:
        # The arm points almost along the hint: lean the elbow outward and down
        # instead, or it would flip from one frame to the next.
        spare = vec(1.0 if upper.endswith(".L") else -1.0, -0.6, -0.5)
        side += across(spare, way) * (0.8 * hint.length - side.length)
    side.normalize()
    joint = start + way * along + side * out
    normal = way.cross(side)
    aim_in_plane(upper, joint - start, normal, rest_bend)
    aim_in_plane(lower, (start + way * dist) - PB[lower].head, normal, rest_bend)


def across(v, axis):
    """The part of `v` at right angles to the unit vector `axis`."""
    return v - axis * v.dot(axis)


def hand_frame(tip, fingers):
    """Hand basis holding a blade that points at `tip`, edge toward `fingers`."""
    tip = tip.normalized()
    edge = across(fingers, tip)
    if edge.length < 1e-3:
        edge = across(vec(0, 0, 1), tip)
    edge.normalize()
    z = tip * math.cos(TILT) - edge * math.sin(TILT)
    y = tip * math.sin(TILT) + edge * math.cos(TILT)
    x = y.cross(z).normalized()
    return Matrix((x, y, z)).transposed()


def fist(side, close=1.0):
    """Close the fingers toward the palm; `close` 1 is a full fist on the grip."""
    hand = f"DEF-hand.{side}"
    sign = 1.0 if side == "R" else -1.0
    basis = PB[hand].matrix.to_3x3()
    palm_axis = basis.col[0].normalized() * -sign
    for name in ORDER:
        if not name.endswith("." + side) or "f_" not in name:
            continue
        joint = 0 if ".01." in name else (1 if ".02." in name else 2)
        bone = PB[name].matrix.to_3x3()
        axis = bone.col[1].cross(palm_axis)
        if axis.length < 1e-4:
            continue
        finger = name.split("f_")[1].split(".")[0]
        bend = (70.0, 80.0, 55.0)[joint] * close
        # In a fist the slant of the handle sets each finger; an open hand curls
        # more toward the little finger.
        bend *= FINGER_CLOSE[finger] if close >= 1.0 else RELAXED_CLOSE[finger]
        turn = Matrix.Rotation(math.radians(bend), 3, axis.normalized())
        place(name, turn @ bone)
    if close < 1.0:
        wrist = PB[hand].matrix
        for name, point in (("DEF-thumb.02", RELAXED_THUMB_MID), ("DEF-thumb.03", RELAXED_THUMB_TIP)):
            aim_bone(f"{name}.{side}", wrist @ Vector((point.x * sign, point.y, point.z))
                     - PB[f"{name}.{side}"].head)
        return
    # The thumb wraps over the handle onto the first two fingers: aim its two
    # outer joints at points given in the hand's space.
    wrist = PB[hand].matrix
    for name, point in (("DEF-thumb.02", THUMB_MID), ("DEF-thumb.03", THUMB_TIP)):
        target = wrist @ Vector((point.x * sign, point.y, point.z))
        aim_bone(f"{name}.{side}", target - PB[f"{name}.{side}"].head)


# --- Poses ---------------------------------------------------------------------------
# The guard and the three cuts are traced from a reference video: the rig was fitted
# to the joints of every frame (wren_blade_reference.json) and the sword direction was
# read off the image. Here the reference frames are retimed to the game's windows.
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "wren_blade_reference.json")) as handle:
    REFERENCE = json.load(handle)
BLADE_MARKS = {int(k): Vector(v).normalized() for k, v in REFERENCE["blade"].items()}
# Horizontal hip of the guard; the controller moves the body, not the clip.
GUARD_HIP = (0.0, -0.02)


def sword(frame):
    """Blade direction at a reference frame, turning evenly between the marks."""
    marks = sorted(BLADE_MARKS)
    low = max([m for m in marks if m <= frame], default=marks[0])
    high = min([m for m in marks if m >= frame], default=marks[-1])
    if low == high:
        return tuple(BLADE_MARKS[low])
    return tuple(BLADE_MARKS[low].slerp(BLADE_MARKS[high], (frame - low) / (high - low)))


def traced(frame):
    """The pose of the reference at a (fractional) frame."""
    low = int(math.floor(frame))
    high = min(low + 1, len(REFERENCE["channels"]["yaw"]) - 1)
    s = frame - low
    out = {"ext": 0.0, "aim": (0.0, 0.0, 1.0), "blade": sword(frame)}
    for name, values in REFERENCE["channels"].items():
        a, b = values[low], values[high]
        if isinstance(a, list):
            out[name] = tuple(x + (y - x) * s for x, y in zip(a, b))
        else:
            out[name] = a + (b - a) * s
    # The elbows are barely seen in the video: half way to the usual bend.
    for name, usual in (("rhint", (-0.8, -0.7, -0.4)), ("lhint", (0.35, -1.0, -0.35))):
        out[name] = tuple(u + (v - u) * 0.3 for u, v in zip(usual, out[name]))
    return out


def shifted(p, dx, dz):
    """The same pose moved over the ground."""
    out = dict(p)
    for name in ("hip", "rf", "lf"):
        out[name] = (p[name][0] + dx, p[name][1], p[name][2] + dz)
    return out


def centred(p):
    return shifted(p, GUARD_HIP[0] - p["hip"][0], GUARD_HIP[1] - p["hip"][2])


def mix(a, b, s):
    out = {}
    for name in a:
        if isinstance(a[name], tuple):
            out[name] = tuple(x + (y - x) * s for x, y in zip(a[name], b[name]))
        else:
            out[name] = a[name] + (b[name] - a[name]) * s
    out["blade"] = tuple(Vector(a["blade"]).normalized().slerp(Vector(b["blade"]).normalized(), s))
    return out


def pchip(points, t):
    """Monotone cubic through (time, value): the retiming never stops or runs back."""
    x = [p[0] for p in points]
    y = [p[1] for p in points]
    slope = [(y[i + 1] - y[i]) / (x[i + 1] - x[i]) for i in range(len(x) - 1)]
    tangent = [slope[0]] + [0.0 if a * b <= 0 else 2.0 * a * b / (a + b)
                            for a, b in zip(slope, slope[1:])] + [slope[-1]]
    i = 0
    while i < len(x) - 2 and t > x[i + 1]:
        i += 1
    h = x[i + 1] - x[i]
    s = min(max((t - x[i]) / h, 0.0), 1.0)
    return (y[i] * (2 * s ** 3 - 3 * s * s + 1) + tangent[i] * h * (s ** 3 - 2 * s * s + s)
            + y[i + 1] * (-2 * s ** 3 + 3 * s * s) + tangent[i + 1] * h * (s ** 3 - s * s))


def smoothstep(s):
    return s * s * (3.0 - 2.0 * s)


GUARD = centred(traced(0.0))


def cut(timing, back_to_guard, end, at_hit=None):
    """Dense keys for one cut. `timing` maps game seconds to reference frames;
    from `back_to_guard` on the pose eases to the guard until `end`. `at_hit` is
    (seconds, direction): the sword at contact, where the video hides it."""
    start = centred(traced(timing[0][1]))
    finish = traced(pchip(timing, back_to_guard))
    first = traced(timing[0][1])
    keys = []
    frames = round(end * FPS)
    for f in range(frames + 1):
        t = end * f / frames
        ref = pchip(timing, min(t, back_to_guard))
        now = traced(ref)
        # Take out the travel of the reference but keep its weight shifts.
        s = smoothstep(min(t / back_to_guard, 1.0))
        travel_x = first["hip"][0] + (finish["hip"][0] - first["hip"][0]) * s
        travel_z = first["hip"][2] + (finish["hip"][2] - first["hip"][2]) * s
        now = shifted(now, GUARD_HIP[0] - travel_x, GUARD_HIP[1] - travel_z)
        if at_hit:
            weight = max(0.0, 1.0 - abs(t - at_hit[0]) / 0.05)
            now["blade"] = tuple(Vector(now["blade"]).normalized().slerp(
                Vector(at_hit[1]).normalized(), smoothstep(weight)))
        if t > back_to_guard:
            now = mix(now, GUARD, smoothstep((t - back_to_guard) / (end - back_to_guard)))
        keys.append((t, now))
    keys[0] = (0.0, start if timing[0][1] else GUARD)
    keys[-1] = (end, GUARD)
    return keys


def pose(base=GUARD, **changes):
    out = dict(base)
    out.update(changes)
    return out


def breathe(a):
    hip, rh, lh = GUARD["hip"], GUARD["rh"], GUARD["lh"]
    return pose(
        hip=(hip[0], hip[1] - 0.016 * a, hip[2]), lean=GUARD["lean"] + 2.0 * a,
        rh=(rh[0], rh[1] - 0.014 * a, rh[2]), lh=(lh[0], lh[1] - 0.03 * a, lh[2]),
    )


B_PUSH = pose(
    hip=(0.00, -0.31, 0.10), yaw=-8.0, lean=30.0, rh=(-0.16, -0.10, 0.40),
    blade=(0.20, 0.34, 0.92), lh=(0.40, -0.10, 0.22), rf=(-0.17, 0.09, 0.28),
    ext=0.0, aim=(0.0, 0.0, 1.0),
)
B_AIR = pose(
    hip=(0.00, 0.02, -0.16), yaw=-30.0, twist=-8.0, lean=-20.0,
    rh=(-0.24, 0.10, 0.40), blade=(0.08, 0.60, 0.80), lh=(0.50, 0.28, -0.20),
    rf=(-0.16, 0.34, 0.34), lf=(0.22, 0.24, -0.12),
    ext=0.0, aim=(0.0, 0.0, 1.0),
)
B_LAND = pose(
    hip=(0.00, -0.38, -0.10), yaw=-20.0, lean=36.0, rh=(-0.14, -0.18, 0.40),
    blade=(0.22, 0.44, 0.87), lh=(0.48, -0.26, -0.14), rf=(-0.17, 0.09, 0.44),
    lf=(0.26, 0.09, -0.38),
    ext=0.0, aim=(0.0, 0.0, 1.0),
)


# name: [(seconds, pose)], times matched to windup / active / recovery.
CLIPS = {
    "Blade_Guard_Loop": [(0.0, GUARD), (0.5, breathe(0.5)), (1.0, breathe(1.0)),
                         (1.5, breathe(0.5)), (2.0, GUARD)],
    # Overhead wind-up and diagonal cut (reference frames 0-39).
    "Blade_Cut1": cut([(0.0, 10), (0.09, 17), (0.14, 23), (0.18, 28), (0.23, 31),
                       (0.32, 36), (0.44, 39)], 0.34, 0.44, (0.18, (0.45, -0.15, 0.88))),
    # Backhand to the sword side (frames 36-48).
    "Blade_Cut2": cut([(0.0, 36), (0.065, 37.5), (0.115, 38.5), (0.155, 40), (0.225, 43),
                       (0.31, 48)], 0.31, 0.44),
    # Rise overhead and slam low into a wide squat (frames 48-66).
    "Blade_Cut3": cut([(0.0, 48), (0.08, 54), (0.13, 57), (0.185, 60.5), (0.25, 63),
                       (0.34, 66)], 0.34, 0.46),
    "Dodge_Back": [(0.0, GUARD), (0.055, B_PUSH), (0.14, B_AIR), (0.23, B_LAND), (0.34, GUARD)],
}


def spline(keys, name, t):
    """Catmull-Rom (uneven key times) of channel `name` at `t` seconds."""
    times = [k[0] for k in keys]
    values = [Vector(k[1][name]) if isinstance(k[1][name], tuple) else k[1][name] for k in keys]
    last = len(keys) - 1
    i = 0
    while i < last - 1 and t > times[i + 1]:
        i += 1
    t0, t1 = times[i], times[i + 1]
    s = min(max((t - t0) / (t1 - t0), 0.0), 1.0)

    def tangent(j):
        # A held pose (two equal keys) stays still instead of drifting.
        a, b = max(j - 1, 0), min(j + 1, last)
        if j in (0, last):
            return (values[j] - values[j]) / 1.0
        if values[a] == values[j] or values[b] == values[j]:
            return values[j] - values[j]
        return (values[b] - values[a]) / (times[b] - times[a])

    m0, m1 = tangent(i) * (t1 - t0), tangent(i + 1) * (t1 - t0)
    s2, s3 = s * s, s * s * s
    return (values[i] * (2 * s3 - 3 * s2 + 1) + m0 * (s3 - 2 * s2 + s)
            + values[i + 1] * (-2 * s3 + 3 * s2) + m1 * (s3 - s2))


def around(hand, shoulder, out):
    """Keep a hand that passes by its shoulder going round it, on the outer side."""
    short = 0.36 - (hand - shoulder).length
    if short > 0.0:
        hand = hand + vec(out, 0.25, 0.35).normalized() * (short * short / 0.36 + short * 0.6)
    return hand


def apply(p, plan=None):
    """Pose the rig. Without a `plan` the blade points as written in the pose and
    the result is (forearm, blade, tip position) for `plan_wrist`; with a plan
    (roll, open) the blade is set from the forearm, so the wrist stays in line."""
    for pb in PB:
        pb.matrix_basis = Matrix.Identity(4)
    update()
    hips = PB["DEF-hips"]
    turn = yaw_matrix(p["yaw"])
    place("DEF-hips", turn @ hips.matrix.to_3x3(), HIPS_REST + vec(*p["hip"]))
    for name in ("DEF-spine.001", "DEF-spine.002", "DEF-spine.003"):
        bend = yaw_matrix(p["twist"] / 3.0) @ turn @ pitch_matrix(p["lean"] / 3.0) @ turn.inverted()
        place(name, bend @ PB[name].matrix.to_3x3())
    # The head stays on the enemy while the body turns under it.
    back = yaw_matrix(-(p["yaw"] + p["twist"]) * 0.45)
    for name in ("DEF-neck", "DEF-head"):
        place(name, back @ pitch_matrix(-p["lean"] * 0.3) @ PB[name].matrix.to_3x3())
    for side, key, angle in (("R", "rf", p["rfy"]), ("L", "lf", p["lfy"])):
        out = -1.0 if side == "R" else 1.0
        foot = f"DEF-foot.{side}"
        knee = yaw_matrix(angle * 0.6) @ vec(out * 0.15, 0.0, 1.0)
        solve_limb(f"DEF-thigh.{side}", f"DEF-shin.{side}", foot, vec(*p[key]), knee, vec(0.0, 0.0, 1.0))
        place(foot, yaw_matrix(angle) @ B[foot].matrix_local.to_3x3())
    chest = PB["DEF-spine.003"].head.copy()
    # Right hand on the grip.
    tip = vec(*p["blade"]).normalized()
    grip = chest + vec(*p["rh"])
    shoulder = PB["DEF-upper_arm.R"].head.copy()
    stretched = shoulder + vec(*p["aim"]).normalized() * (ARM_LENGTH * 0.99 + GRIP_ALONG)
    grip = grip.lerp(stretched, min(max(p["ext"], 0.0), 1.0))
    grip = around(grip, shoulder, -1.0)
    reach = (grip - shoulder).normalized()
    forearm = reach
    for _ in range(3):
        if plan is None:
            blade = tip
        else:
            roll, opening = plan
            side = Matrix.Rotation(math.radians(roll), 3, forearm) @ neutral_side(forearm)
            blade = forearm * math.cos(opening) + side * math.sin(opening)
        frame = hand_frame(blade, forearm)
        wrist = grip - frame.col[1] * GRIP_ALONG + frame.col[0] * GRIP_PALM
        solve_limb("DEF-upper_arm.R", "DEF-forearm.R", "DEF-hand.R", wrist, vec(*p.get("rhint", (-0.8, -0.7, -0.4))),
                   vec(0.0, 0.0, -1.0))
        forearm = PB["DEF-forearm.R"].matrix.to_3x3().col[1].normalized()
    # The wrist's resting side, read before the forearm takes its share of roll:
    # the same forearm the roll of a plan is measured from.
    neutral = neutral_side(forearm)
    frame = hand_frame(blade, forearm)
    roll_forearm(frame)
    place("DEF-hand.R", frame, PB["DEF-forearm.R"].tail.copy())
    fist("R")
    # Free left hand, for balance.
    free = around(chest + vec(*p["lh"]), PB["DEF-upper_arm.L"].head.copy(), 1.0)
    solve_limb("DEF-upper_arm.L", "DEF-forearm.L", "DEF-hand.L", free,
               vec(*p.get("lhint", (0.35, -1.0, -0.35))), vec(0.0, 0.0, -1.0))
    fist("L", 0.55)
    return forearm, tip, grip + tip * BLADE_LENGTH - chest, neutral


def roll_forearm(hand):
    """Give the forearm half of the hand's roll, so the wrist does not wring."""
    fore = PB["DEF-forearm.R"].matrix.to_3x3()
    rest = B["DEF-forearm.R"].matrix_local.to_3x3().inverted() @ B["DEF-hand.R"].matrix_local.to_3x3()
    q = (hand @ (fore @ rest).inverted()).to_quaternion()
    axis = fore.col[1].normalized()
    angle = 2.0 * math.atan2(Vector((q.x, q.y, q.z)).dot(axis), q.w)
    centre = math.radians(ROLL_CENTRE)
    angle = (angle - centre + math.pi) % (2.0 * math.pi) - math.pi + centre
    place("DEF-forearm.R", Matrix.Rotation(angle * 0.5, 3, axis) @ fore)


def neutral_side(forearm):
    """The side the blade leans to with the wrist at rest on this forearm."""
    fore = PB["DEF-forearm.R"].matrix.to_3x3()
    rest = B["DEF-forearm.R"].matrix_local.to_3x3().inverted() @ B["DEF-hand.R"].matrix_local.to_3x3()
    blade = fore @ rest @ Vector((0.0, math.sin(TILT), math.cos(TILT)))
    return across(blade, forearm).normalized()


def roll_to(direction, forearm, neutral):
    """Signed angle from `neutral` to `direction` about the forearm, in degrees,
    on the branch centred on the guard's roll (a wrist cannot go all the way round)."""
    angle = math.degrees(math.atan2(forearm.dot(neutral.cross(direction)), neutral.dot(direction)))
    return (angle - ROLL_CENTRE + 180.0) % 360.0 - 180.0 + ROLL_CENTRE


def plan_wrist(poses):
    """For each frame (roll of the forearm, blade to forearm angle). While the
    blade is fast it trails the hand, so the edge leads the cut. The roll stays
    inside what a wrist can do and never turns faster than ROLL_RATE."""
    seen = []
    for pose_now in poses:
        seen.append(apply(pose_now))
    last = len(seen) - 1
    low, high = (math.radians(a) for a in BLADE_OPEN)
    rolls, weights, openings = [], [], []
    for i, (forearm, blade, _, neutral) in enumerate(seen):
        a, b = max(i - 1, 0), min(i + 1, last)
        speed = (seen[b][2] - seen[a][2]) * (FPS / max(b - a, 1))
        side = across(blade, forearm)
        weight = side.length
        roll = roll_to(side, forearm, neutral) if weight > 1e-3 else ROLL_CENTRE
        swing = across(across(speed, blade), forearm)
        lead = min(max((speed.length - SWING_SPEED[0]) / (SWING_SPEED[1] - SWING_SPEED[0]), 0.0), 1.0)
        # The clip starts and ends on the pose as written, to join its neighbours.
        lead *= min(i / 5.0, (last - i) / 8.0, 1.0)
        if swing.length > 1e-3:
            roll += (roll_to(-swing, forearm, neutral) - roll) * lead
            weight = max(weight, lead)
        rolls.append(min(max(roll, ROLL_CENTRE - ROLL_RANGE), ROLL_CENTRE + ROLL_RANGE))
        weights.append(max(weight, 0.05))
        openings.append(min(max(forearm.angle(blade), low), high))
    smooth_rolls, smooth_openings = list(rolls), list(openings)
    for i in range(1, last):
        spread = min(i, last - i, 6)
        total = opening = norm = weighted = 0.0
        for k in range(-spread, spread + 1):
            g = math.exp(-(k * k) / 10.0)
            total += rolls[i + k] * g * weights[i + k]
            weighted += g * weights[i + k]
            opening += openings[i + k] * g
            norm += g
        smooth_rolls[i] = total / weighted
        smooth_openings[i] = opening / norm
    for order in (range(1, last), range(last - 1, 0, -1)):
        for i in order:
            back = i - 1 if order.step > 0 else i + 1
            step = smooth_rolls[i] - smooth_rolls[back]
            smooth_rolls[i] = smooth_rolls[back] + min(max(step, -ROLL_RATE), ROLL_RATE)
    return list(zip(smooth_rolls, smooth_openings))


def bake(name, keys):
    frames = round(keys[-1][0] * FPS)
    channels = list(keys[0][1])
    data = {n: [] for n in ORDER}
    previous = {}
    poses = [{c: spline(keys, c, keys[-1][0] * f / frames) for c in channels} for f in range(frames + 1)]
    plan = plan_wrist(poses)
    for f in range(frames + 1):
        apply(poses[f], plan[f])
        for n in ORDER:
            pb = PB[n]
            q = pb.matrix_basis.to_quaternion()
            if n in previous and previous[n].dot(q) < 0:
                q.negate()
            previous[n] = q
            data[n].append((f, q, pb.matrix_basis.to_translation()))
    # The free arm carries no weapon: round off what the video made jumpy.
    for n in ("DEF-upper_arm.L", "DEF-forearm.L", "DEF-hand.L"):
        raw = [key[1].copy() for key in data[n]]
        for f in range(1, frames):
            spread = min(f, frames - f, 6)
            total = [0.0] * 4
            for k in range(-spread, spread + 1):
                g = math.exp(-(k * k) / 12.0)
                for c in range(4):
                    total[c] += raw[f + k][c] * g
            data[n][f] = (f, Quaternion(total).normalized(), data[n][f][2])
    action = bpy.data.actions.new(name)
    slot = action.slots.new(id_type="OBJECT", name="Rig")
    bag = anim_utils.action_ensure_channelbag_for_slot(action, slot)
    for n in ORDER:
        for prop, size, at in (("rotation_quaternion", 4, 1), ("location", 3, 2)):
            for i in range(size):
                curve = bag.fcurves.new(f'pose.bones["{n}"].{prop}', index=i, group_name=n)
                curve.keyframe_points.add(len(data[n]))
                co = []
                for key in data[n]:
                    co += [key[0], key[at][i]]
                curve.keyframe_points.foreach_set("co", co)
                curve.update()
    action.use_fake_user = True


for clip, clip_keys in CLIPS.items():
    bake(clip, clip_keys)
for pb in PB:
    pb.matrix_basis = Matrix.Identity(4)
rig.animation_data.action = None
bpy.ops.export_scene.gltf(
    filepath=OUT,
    export_format="GLB",
    export_animations=True,
    export_animation_mode="ACTIONS",
    export_optimize_animation_size=False,
    export_def_bones=False,
)
print("RESULT", sorted(CLIPS))
