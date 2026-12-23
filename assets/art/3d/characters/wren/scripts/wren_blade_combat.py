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
The guard and the first cut are traced on a Higgsfield reference video
(AI_ASSET_LOG.md): wren_blade_cut1.json holds their poses, with the arms from a
3D pose of the video frames and the legs and head set per frame. The other clips
are keys written here, still to be traced."""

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
BLADE_OPEN = (30.0, 92.0)
# The traced poses were measured with a slightly wider wrist.
BLADE_OPEN_TRACED = (22.0, 94.0)
# The smallest finger closes tightest, following the slant of the handle.
FINGER_CLOSE = {"index": 0.86, "middle": 0.95, "ring": 1.04, "pinky": 1.12}
# The free hand: loose curl per finger and where its thumb rests.
RELAXED_CLOSE = {"index": 0.6, "middle": 0.95, "ring": 1.25, "pinky": 1.5}
RELAXED_THUMB_MID = Vector((-0.040, 0.055, 0.050))
RELAXED_THUMB_TIP = Vector((-0.050, 0.085, 0.048))
# Blade tip speed (m/s) from which the edge starts to lead the swing, and fully does.
SWING_SPEED = (2.0, 6.0)
BLADE_LENGTH = 0.7
TRACED = os.path.join(os.path.dirname(os.path.abspath(__file__)), "wren_blade_cut1.json")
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
    dist = max(min(reach.length, (l1 + l2) * 0.998), abs(l1 - l2) + 0.01)
    way = reach.normalized()
    along = (l1 * l1 - l2 * l2 + dist * dist) / (2 * dist)
    out = math.sqrt(max(l1 * l1 - along * along, 0.0))
    side = (hint - way * hint.dot(way)).normalized()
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
# A low, wide fencing guard: sword side back, free arm out for balance.
GUARD = dict(
    hip=(0.00, -0.215, -0.01),
    yaw=-24.0,
    twist=-10.0,
    lean=18.0,
    rh=(-0.20, -0.06, 0.32),
    blade=(0.20, 0.46, 0.86),
    lh=(0.42, 0.02, -0.04),
    rf=(-0.17, 0.09, 0.30),
    lf=(0.25, 0.09, -0.24),
    rfy=-6.0,
    lfy=52.0,
    # Sword arm stretched at the target: 0 = the hand sits at `rh`, 1 = the arm
    # is straight along `aim` from the shoulder.
    ext=0.0,
    aim=(0.0, 0.0, 1.0),
)


def pose(base=GUARD, **changes):
    out = dict(base)
    out.update(changes)
    return out


# Cut 2: the backhand returns from low left to high right, left foot stepping through.
C2_COIL = pose(
    hip=(0.07, -0.29, 0.14), yaw=50.0, twist=36.0, lean=26.0,
    rh=(0.32, -0.18, 0.14), blade=(0.70, -0.15, -0.68), lh=(0.34, -0.14, -0.12),
    lf=(0.22, 0.18, 0.04), rf=(-0.17, 0.09, 0.40), lfy=20.0, rfy=-10.0,
    ext=0.0, aim=(0.0, 0.0, 1.0),
)
C2_SWING = pose(
    C2_COIL, hip=(0.02, -0.24, 0.20), yaw=22.0, twist=14.0, lean=18.0,
    rh=(0.24, -0.02, 0.44), blade=(0.92, 0.00, 0.40), lh=(0.40, -0.08, -0.14),
    lf=(0.22, 0.14, 0.22), rf=(-0.18, 0.09, 0.36),
    ext=0.5, aim=(0.45, -0.2, 0.87),
)
C2_HIT = pose(
    hip=(-0.03, -0.30, 0.22), yaw=-12.0, twist=-20.0, lean=27.0,
    rh=(-0.10, 0.08, 0.54), blade=(-0.1, 0.02, 0.99), lh=(0.46, -0.02, -0.26),
    rf=(-0.20, 0.09, 0.12), lf=(0.18, 0.09, 0.52), rfy=-30.0, lfy=10.0,
    ext=1.0, aim=(-0.12, -0.02, 0.99),
)
C2_THROUGH = pose(
    C2_HIT, hip=(-0.07, -0.28, 0.20), yaw=-44.0, twist=-36.0, lean=18.0,
    rh=(-0.52, 0.20, 0.12), blade=(-0.94, 0.30, -0.18), lh=(0.34, 0.06, 0.34),
    ext=0.85, aim=(-0.75, 0.15, 0.64),
)
C2_REST = pose(
    C2_THROUGH, hip=(-0.05, -0.19, 0.12), yaw=-36.0, twist=-28.0, lean=6.0,
    rh=(-0.46, 0.20, 0.06), blade=(-0.80, 0.45, -0.40),
    ext=0.35, aim=(-0.75, 0.15, 0.64),
)

# Cut 3: a rising coil on the toes, then everything drops into a long lunge.
C3_LIFT = pose(
    hip=(-0.02, -0.07, -0.06), yaw=-16.0, twist=-18.0, lean=-18.0,
    rh=(-0.16, 0.54, -0.12), blade=(0.00, 0.40, -0.92), lh=(0.26, 0.24, 0.40),
    rf=(-0.16, 0.24, 0.24), lf=(0.22, 0.09, -0.18), rfy=-6.0, lfy=40.0,
    ext=0.0, aim=(0.0, 0.0, 1.0),
)
C3_TOP = pose(
    C3_LIFT, hip=(-0.01, -0.05, 0.12), lean=-4.0,
    rh=(-0.12, 0.55, 0.14), blade=(0.02, 0.98, 0.18), rf=(-0.17, 0.30, 0.54),
    ext=0.0, aim=(0.0, 0.0, 1.0),
)
C3_HIT = pose(
    hip=(0.00, -0.38, 0.33), yaw=14.0, twist=14.0, lean=42.0,
    rh=(-0.08, -0.02, 0.55), blade=(0.0, -0.16, 0.99), lh=(0.46, 0.16, -0.34),
    rf=(-0.19, 0.09, 0.78), lf=(0.26, 0.09, -0.24), rfy=-4.0, lfy=60.0,
    ext=1.0, aim=(-0.02, -0.1, 0.99),
)
C3_DEEP = pose(
    C3_HIT, hip=(0.00, -0.40, 0.35), lean=48.0,
    rh=(-0.08, -0.20, 0.50), blade=(0.04, -0.62, 0.78),
    ext=0.95, aim=(-0.02, -0.42, 0.91),
)

# Back step: a real evasion. Crouch, throw the body back off both feet, land
# low and skid, the blade always between Wren and the enemy.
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


def breathe(a):
    return pose(
        hip=(0.0, -0.215 - 0.016 * a, -0.01), lean=18.0 + 2.0 * a,
        rh=(-0.20, -0.06 - 0.014 * a, 0.32), blade=(0.20, 0.46 - 0.04 * a, 0.86),
        lh=(0.42, 0.02 - 0.03 * a, -0.04),
    )


def as_pose(raw):
    return {c: tuple(v) if isinstance(v, list) else v for c, v in raw.items()}


with open(TRACED, encoding="utf-8") as file:
    CUT = json.load(file)
CUT_KEYS = [(k["t"], as_pose(k["pose"])) for k in CUT["keys"]]
# The traced guard, in the channels of the keyed clips, so they start and end on it.
READY = {c: CUT_KEYS[0][1].get(c, v) for c, v in GUARD.items()}

# name: [(seconds, pose)], times matched to windup / active / recovery.
CLIPS = {
    "Blade_Cut2": [(0.0, READY), (0.065, C2_COIL), (0.115, C2_SWING), (0.155, C2_HIT), (0.225, C2_THROUGH),
                   (0.31, C2_REST), (0.44, READY)],
    "Blade_Cut3": [(0.0, C2_REST), (0.08, C3_LIFT), (0.13, C3_TOP), (0.185, C3_HIT),
                   (0.25, C3_DEEP), (0.33, C3_DEEP), (0.46, READY)],
    "Dodge_Back": [(0.0, READY), (0.055, B_PUSH), (0.14, B_AIR), (0.23, B_LAND), (0.34, READY)],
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


def face(yaw, pitch, roll):
    """Turn the head where it looks (body frame, degrees; positive yaw is toward
    Wren's left, positive pitch is down). The neck goes half way from the chest."""
    chest = (PB["DEF-spine.003"].matrix.to_3x3()
             @ B["DEF-spine.003"].matrix_local.to_3x3().inverted()).to_quaternion()
    head = (yaw_matrix(yaw) @ pitch_matrix(pitch)
            @ Matrix.Rotation(math.radians(roll), 3, vec(0, 0, 1))).to_quaternion()
    for name, turn in (("DEF-neck", chest.slerp(head, 0.45)), ("DEF-head", head)):
        place(name, turn.to_matrix() @ B[name].matrix_local.to_3x3())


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
    back = yaw_matrix(-(p["yaw"] + p["twist"]) * p.get("gaze", 0.45))
    if "fyaw" in p:
        face(p["fyaw"], p["fpitch"], p["froll"])
    else:
        for name in ("DEF-neck", "DEF-head"):
            place(name, back @ pitch_matrix(-p["lean"] * 0.3) @ PB[name].matrix.to_3x3())
    for side, key, angle in (("R", "rf", p["rfy"]), ("L", "lf", p["lfy"])):
        out = -1.0 if side == "R" else 1.0
        foot = f"DEF-foot.{side}"
        knee = yaw_matrix(angle * 0.6) @ vec(out * 0.15, 0.0, 1.0)
        solve_limb(f"DEF-thigh.{side}", f"DEF-shin.{side}", foot, vec(*p[key]), knee, vec(0.0, 0.0, 1.0))
        # pitch: positive points the toes down, negative lands on the heel
        toes = pitch_matrix(p.get(key + "p", 0.0))
        place(foot, yaw_matrix(angle) @ toes @ B[foot].matrix_local.to_3x3())
    chest = PB["DEF-spine.003"].head.copy()
    # Right hand on the grip.
    tip = vec(*p["blade"]).normalized()
    grip = chest + vec(*p["rh"])
    shoulder = PB["DEF-upper_arm.R"].head.copy()
    stretched = shoulder + vec(*p["aim"]).normalized() * (ARM_LENGTH * 0.99 + GRIP_ALONG)
    grip = grip.lerp(stretched, min(max(p["ext"], 0.0), 1.0))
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
    frame = hand_frame(blade, forearm)
    roll_forearm(frame)
    place("DEF-hand.R", frame, PB["DEF-forearm.R"].tail.copy())
    fist("R")
    # Free left hand, for balance.
    solve_limb("DEF-upper_arm.L", "DEF-forearm.L", "DEF-hand.L", chest + vec(*p["lh"]),
               vec(*p.get("lhint", (0.35, -1.0, -0.35))), vec(0.0, 0.0, -1.0))
    fist("L", 0.55)
    return forearm, tip, grip + tip * BLADE_LENGTH - chest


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
        forearm, blade, tip = apply(pose_now)
        seen.append((forearm, blade, tip, neutral_side(forearm)))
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


def monotone(times, values, t):
    """Monotone cubic (PCHIP): no overshoot, so a planted foot does not slide."""
    n = len(times)
    h = [times[i + 1] - times[i] for i in range(n - 1)]
    d = [(values[i + 1] - values[i]) / h[i] for i in range(n - 1)]

    def end(h0, h1, d0, d1):
        m = ((2 * h0 + h1) * d0 - h0 * d1) / (h0 + h1)
        if m * d0 <= 0:
            return 0.0
        return 3 * d0 if d0 * d1 <= 0 and abs(m) > 3 * abs(d0) else m

    def slope(i):
        if i == 0:
            return end(h[0], h[1], d[0], d[1])
        if i == n - 1:
            return end(h[-1], h[-2], d[-1], d[-2])
        if d[i - 1] * d[i] <= 0:
            return 0.0
        w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
        return (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])

    i = 0
    while i < n - 2 and t > times[i + 1]:
        i += 1
    s = min(max((t - times[i]) / h[i], 0.0), 1.0)
    s2, s3 = s * s, s * s * s
    return (values[i] * (2 * s3 - 3 * s2 + 1) + slope(i) * h[i] * (s3 - 2 * s2 + s)
            + values[i + 1] * (-2 * s3 + 3 * s2) + slope(i + 1) * h[i] * (s3 - s2))


def body_at(t):
    """Hips, feet and head of the traced clips at `t` seconds."""
    out = {}
    for channel, values in CUT["body"].items():
        if isinstance(values[0], list):
            out[channel] = tuple(monotone(CUT["body_times"], [v[i] for v in values], t) for i in range(3))
        else:
            out[channel] = monotone(CUT["body_times"], values, t)
    return out


def held_blade(p):
    """`p` with its blade kept inside the angle a wrist allows on the solved arm."""
    low, high = (math.radians(a) for a in BLADE_OPEN_TRACED)
    p = dict(p)
    want = vec(*p["blade"]).normalized()
    for _ in range(3):
        forearm = apply(p)[0]
        side = across(want, forearm).normalized()
        opening = min(max(forearm.angle(want), low), high)
        want = forearm * math.cos(opening) + side * math.sin(opening)
        p["blade"] = (want.x, want.z, -want.y)
    return p


ARMS = [f"DEF-{part}.{side}" for side in "RL" for part in ("shoulder", "upper_arm", "forearm", "hand")]


def traced_cut():
    """Frame poses of the traced cut. The arms are turned joint by joint between
    the key poses: solving them on every frame made the elbow and the wrist snap
    from one side to the other. The free arm follows the measured poses only."""
    arms = [n for n in ARMS if n in PB]
    quats = []
    for t, pose_now in CUT_KEYS:
        apply(held_blade(dict(pose_now, **body_at(t))))
        now = {n: PB[n].matrix_basis.to_quaternion() for n in arms}
        if quats:
            for n in arms:
                if now[n].dot(quats[-1][1][n]) < 0:
                    now[n].negate()
        quats.append((t, now))
    measured = [q for q in quats if any(abs(q[0] - m) < 1e-3 for m in CUT["main"])]
    tracks = {n: [[(t, {"q": q[n][i]}) for t, q in (quats if n.endswith(".R") else measured)]
                  for i in range(4)] for n in arms}
    length = CUT_KEYS[-1][0]
    frames = round(length * FPS)
    channels = [c for c in CUT_KEYS[0][1] if c not in CUT["body"]]
    for f in range(frames + 1):
        t = length * f / frames
        p = {c: spline(CUT_KEYS, c, t) for c in channels}
        p.update(body_at(t))
        apply(p)
        for n in arms:
            q = Quaternion([spline(tracks[n][i], "q", t) for i in range(4)])
            PB[n].matrix_basis = Matrix.LocRotScale(PB[n].matrix_basis.to_translation(), q.normalized(), None)
        update()
        yield


def traced_guard(seconds=2.0):
    """The traced ready pose, breathing."""
    ready = dict(CUT_KEYS[0][1], **body_at(0.0))
    for f in range(round(seconds * FPS) + 1):
        a = 0.5 - 0.5 * math.cos(2.0 * math.pi * f / (seconds * FPS))
        p = dict(ready, lean=ready["lean"] + 2.0 * a)
        for channel, drop in (("hip", 0.016), ("rh", 0.014), ("lh", 0.03), ("blade", 0.04)):
            x, y, z = p[channel]
            p[channel] = (x, y - drop * a, z)
        apply(held_blade(p))
        yield


def bake(name, keys):
    frames = round(keys[-1][0] * FPS)
    channels = list(keys[0][1])
    poses = [{c: spline(keys, c, keys[-1][0] * f / frames) for c in channels} for f in range(frames + 1)]
    plan = plan_wrist(poses)

    def posed():
        for f in range(frames + 1):
            apply(poses[f], plan[f])
            yield

    record(name, posed())


def record(name, posed):
    """Write an action from a generator that poses the rig once per frame."""
    data = {n: [] for n in ORDER}
    previous = {}
    for f, _ in enumerate(posed):
        for n in ORDER:
            pb = PB[n]
            q = pb.matrix_basis.to_quaternion()
            if n in previous and previous[n].dot(q) < 0:
                q.negate()
            previous[n] = q
            data[n].append((f, q, pb.matrix_basis.to_translation()))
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


record("Blade_Guard_Loop", traced_guard())
record("Blade_Cut1", traced_cut())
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
print("RESULT", sorted(a.name for a in bpy.data.actions))
