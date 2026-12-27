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

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wren_arms_keys  # noqa: E402
import wren_pole_keys  # noqa: E402
import wren_sling_keys  # noqa: E402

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
# Largest turn of an arm bone between two frames of a traced cut, degrees.
MAX_ARM_STEP = 52.0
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
# The body's own clips that the game still shows: kept aside to be cleaned up below, with
# how far the right and left hands close (None is an empty hand at ease).
BODY_CLIPS = {
    "Idle_Loop": (None, None), "Crouch_Idle_Loop": (None, None),
    "Crouch_Fwd_Loop": (None, None), "Vault": (None, None), "Slide": (None, None),
    "Ledge_Climb": (1.0, 1.0), "Climb_Loop": (1.0, 1.0), "Push_Loop": (None, None),
    "Interact": (None, None), "Fixing_Kneeling": (None, None), "PickUp_Table": (None, None),
    "Use_Tool": (1.0, None), "Bow": (None, None), "Sword_Idle": (1.0, None),
    "Sling_Idle_Loop": (1.0, None), "Twin_Idle_Loop": (1.0, 1.0),
}
body_actions = {}
for action in list(bpy.data.actions):
    name = action.name.removesuffix("_Rig")
    if name in BODY_CLIPS:
        action.name = "body_" + name
        body_actions[name] = action
    else:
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


def hand_frame(tip, fingers, flat=0.0):
    """Hand basis holding a blade that points at `tip`, edge toward `fingers`.
    `flat` turns the edge level, so a thrust shows a straight blade from the side."""
    tip = tip.normalized()
    edge = across(fingers, tip)
    if flat > 0.0:
        level = tip.cross(vec(0, 1, 0)).normalized()
        edge = edge.normalized().lerp(level if level.x > 0 else -level, min(flat, 1.0))
    if edge.length < 1e-3:
        edge = across(vec(0, 0, 1), tip)
    edge.normalize()
    z = tip * math.cos(TILT) - edge * math.sin(TILT)
    y = tip * math.sin(TILT) + edge * math.cos(TILT)
    x = y.cross(z).normalized()
    return Matrix((x, y, z)).transposed()


def open_hand(side, thumb=False):
    """Fingers back to rest, so closing them twice does not curl them twice."""
    for name in ORDER:
        if name.endswith("." + side) and ("f_" in name or (thumb and "thumb" in name)):
            PB[name].matrix_basis = Matrix.Identity(4)
    update()


def fist(side, close=1.0):
    """Close the fingers toward the palm; `close` 1 is a full fist on the grip."""
    open_hand(side, thumb=True)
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


# A hand at ease, degrees for the three joints of each finger (measured on the rig).
RELAXED_BEND = {
    "index": (20.0, 30.0, 16.0), "middle": (18.0, 28.0, 14.0), "ring": (24.0, 34.0, 18.0),
    "pinky": (30.0, 38.0, 20.0), "thumb": (0.0, 15.0, 12.0),
}


def relax(side):
    """Let the fingers of an empty hand hang with a slight curl."""
    open_hand(side, thumb=True)
    sign = 1.0 if side == "R" else -1.0
    palm_axis = PB[f"DEF-hand.{side}"].matrix.to_3x3().col[0].normalized() * -sign
    for name in ORDER:
        if not name.endswith("." + side) or not ("f_" in name or "thumb" in name):
            continue
        finger = "thumb" if "thumb" in name else name.split("f_")[1].split(".")[0]
        joint = 0 if ".01." in name else (1 if ".02." in name else 2)
        bone = PB[name].matrix.to_3x3()
        axis = bone.col[1].cross(palm_axis)
        if axis.length < 1e-4:
            continue
        turn = Matrix.Rotation(math.radians(RELAXED_BEND[finger][joint]), 3, axis.normalized())
        place(name, turn @ bone)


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
        frame = (wrist_only(blade) if "sling" in p
                 else hand_frame(blade, knuckles(p, "R", forearm, blade), p.get("flat", 0.0)))
        wrist = grip - frame.col[1] * GRIP_ALONG + frame.col[0] * GRIP_PALM
        solve_limb("DEF-upper_arm.R", "DEF-forearm.R", "DEF-hand.R", wrist, vec(*((p["rhx"], p["rhy"], p["rhz"]) if "rhx" in p else p.get("rhint", (-0.8, -0.7, -0.4)))),
                   vec(0.0, 0.0, -1.0))
        forearm = PB["DEF-forearm.R"].matrix.to_3x3().col[1].normalized()
    frame = (wrist_only(blade) if "sling" in p
             else hand_frame(blade, knuckles(p, "R", forearm, blade), p.get("flat", 0.0)))
    if "lshaft" in p:
        frame = ease_wrist(frame, "R")
        # The pole goes where the eased hand points it.
        blade = frame @ Vector((0.0, math.sin(TILT), math.cos(TILT)))
    roll_forearm(frame, "R", "lshaft" in p or "sling" in p)
    if "lshaft" in p:
        frame = ease_wrist(frame, "R", True)
    place("DEF-hand.R", frame, PB["DEF-forearm.R"].tail.copy())
    fist("R")
    if "lshaft" in p:
        hold_shaft(grip + blade.normalized() * p["lshaft"], blade, p)
        return forearm, tip, grip + tip * BLADE_LENGTH - chest
    if "lblade" in p:
        hold_left(chest + vec(*p["lh"]), vec(*p["lblade"]).normalized(), p)
        return forearm, tip, grip + tip * BLADE_LENGTH - chest
    if "lblade" in p:
        hold_left(chest + vec(*p["lh"]), vec(*p["lblade"]).normalized(), p)
        return forearm, tip, grip + tip * BLADE_LENGTH - chest
    # Free left hand, for balance.
    solve_limb("DEF-upper_arm.L", "DEF-forearm.L", "DEF-hand.L", chest + vec(*p["lh"]),
               vec(*p.get("lhint", (0.35, -1.0, -0.35))), vec(0.0, 0.0, -1.0))
    fist("L", 0.55)
    return forearm, tip, grip + tip * BLADE_LENGTH - chest


def hold_left(grip, blade, p):
    """A second weapon in the left hand, steered by the wrist."""
    forearm = (grip - PB["DEF-upper_arm.L"].head).normalized()
    hint = vec(p.get("lhx", 0.8), p.get("lhy", -0.8), p.get("lhz", -0.2))
    frame = wrist_only(blade, "L")
    for _ in range(4):
        wrist = grip - frame.col[1] * GRIP_ALONG - frame.col[0] * GRIP_PALM
        solve_limb("DEF-upper_arm.L", "DEF-forearm.L", "DEF-hand.L", wrist, hint, vec(0.0, 0.0, -1.0))
        forearm = PB["DEF-forearm.L"].matrix.to_3x3().col[1].normalized()
        frame = ease_wrist(wrist_only(blade, "L"), "L")
    roll_forearm(frame, "L", True)
    place("DEF-hand.L", ease_wrist(frame, "L", True), PB["DEF-forearm.L"].tail.copy())
    fist("L")


def wrist_only(blade, side="R"):
    """The hand that points its grip along `blade` by bending the wrist alone,
    with no turn of its own: the way a fist whirls a sling."""
    fore = PB["DEF-forearm." + side].matrix.to_3x3()
    rest = (B["DEF-forearm." + side].matrix_local.to_3x3().inverted()
            @ B["DEF-hand." + side].matrix_local.to_3x3())
    neutral = fore @ rest
    along = (neutral @ Vector((0.0, math.sin(TILT), math.cos(TILT)))).normalized()
    return along.rotation_difference(blade.normalized()).to_matrix() @ neutral


def hold_left(grip, blade, p):
    """A second weapon in the left hand, steered by the wrist."""
    hint = vec(p.get("lhx", 0.8), p.get("lhy", -0.8), p.get("lhz", -0.2))
    PB["DEF-forearm.L"].matrix_basis = Matrix.Identity(4)
    update()
    frame = wrist_only(blade, "L")
    for _ in range(4):
        wrist = grip - frame.col[1] * GRIP_ALONG - frame.col[0] * GRIP_PALM
        solve_limb("DEF-upper_arm.L", "DEF-forearm.L", "DEF-hand.L", wrist, hint, vec(0.0, 0.0, -1.0))
        frame = ease_wrist(wrist_only(blade, "L"), "L")
    roll_forearm(frame, "L", True)
    place("DEF-hand.L", ease_wrist(frame, "L", True), PB["DEF-forearm.L"].tail.copy())
    fist("L")


def hold_shaft(grip, blade, p):
    """Close the left hand on the shaft at `grip`, thumb toward the pole's head."""
    forearm = (grip - PB["DEF-upper_arm.L"].head).normalized()

    def holding(forearm):
        # The second hand is free to take the haft from either side: on the
        # long families it takes the side its wrist is already on.
        if "smooth" in p:
            return wrist_only(blade, "L")
        return hand_frame(blade, knuckles(p, "L", forearm, blade))

    frame = holding(forearm)
    for _ in range(4):
        wrist = grip - frame.col[1] * GRIP_ALONG - frame.col[0] * GRIP_PALM
        solve_limb("DEF-upper_arm.L", "DEF-forearm.L", "DEF-hand.L", wrist,
                   vec(p.get("lhx", 0.8), p.get("lhy", -0.8), p.get("lhz", -0.2)), vec(0.0, 0.0, -1.0))
        forearm = PB["DEF-forearm.L"].matrix.to_3x3().col[1].normalized()
        frame = ease_wrist(holding(forearm), "L")
    roll_forearm(frame, "L", True)
    place("DEF-hand.L", ease_wrist(frame, "L", True), PB["DEF-forearm.L"].tail.copy())
    fist("L")


# What a wrist does without pinching the sleeve (tools/audit/wren_motion_check.py),
# degrees: bend, its own twist, and the roll the forearm takes for it.
WRIST_BEND, WRIST_TWIST, FOREARM_ROLL = 62.0, 46.0, 44.0
FOREARM_TWIST = 56.0
# Clips whose arms are brought inside those limits as they are written.
LIMITED = ("Blade_", "Bow_", "Dodge_", "Sling_", "Maul_", "Flail_", "Hook_", "Twin_", "Crossbow_")
LAST_TURN = {}


def ease_wrist(hand, side, rolled=False):
    """`hand` brought inside the wrist's reach: the forearm takes the roll it
    can, the wrist keeps the rest up to its limits. The shaft then crosses the
    palm a little off square, as it does in a real grip."""
    fore = PB["DEF-forearm." + side].matrix.to_3x3()
    rest = (B["DEF-forearm." + side].matrix_local.to_3x3().inverted()
            @ B["DEF-hand." + side].matrix_local.to_3x3())
    q = ((fore @ rest).inverted() @ hand).to_quaternion()
    if q.w < 0.0:
        q.negate()
    twist = Quaternion((q.w, 0.0, q.y, 0.0))
    twist.normalize()
    swing = q @ twist.inverted()
    turn = 2.0 * math.atan2(twist.y, twist.w)
    # Stay on the branch of the previous frame: no jump across half a turn.
    last = LAST_TURN.get(side, turn)
    turn = (turn - last + math.pi) % (2.0 * math.pi) - math.pi + last
    most = math.radians(WRIST_TWIST if rolled else WRIST_TWIST + FOREARM_ROLL)
    turn = max(min(turn, most), -most)
    if rolled:
        LAST_TURN[side] = turn
    axis, angle = swing.to_axis_angle()
    angle = min(angle, math.radians(WRIST_BEND))
    eased = Quaternion(axis, angle) @ Quaternion((0.0, 1.0, 0.0), turn)
    return fore @ rest @ eased.to_matrix()


LAST_KNUCKLES = {}


def knuckles(p, side, forearm, blade=None):
    """Where the fingers head round the grip. The pole uses a direction fixed to
    the body: following the forearm alone flips the hand when it lines up with
    the shaft."""
    if "lshaft" not in p:
        return forearm
    inward = 0.6 if side == "R" else -0.6
    wanted = vec(*p["kn"]) if "kn" in p else forearm * 0.35 + vec(inward, -0.45, 0.65)
    if "smooth" not in p or blade is None:
        return wanted
    # Where the wanted direction runs along the haft it says nothing: there the
    # knuckles stay as they were, so the fist never flips round the haft.
    along = blade.normalized()
    want = wanted - along * wanted.dot(along)
    clear = min(want.length / wanted.length, 1.0) ** 2
    before = LAST_KNUCKLES.get(side, want)
    before = before - along * before.dot(along)
    mix = want.normalized() * clear + before.normalized() * (1.0 - clear) * 1.5
    LAST_KNUCKLES[side] = mix.normalized()
    return LAST_KNUCKLES[side]


LAST_ROLL = {}


def roll_forearm(hand, side="R", follow=False):
    """Give the forearm half of the hand's roll, so the wrist does not wring."""
    fore = PB["DEF-forearm." + side].matrix.to_3x3()
    rest = (B["DEF-forearm." + side].matrix_local.to_3x3().inverted()
            @ B["DEF-hand." + side].matrix_local.to_3x3())
    q = (hand @ (fore @ rest).inverted()).to_quaternion()
    axis = fore.col[1].normalized()
    angle = 2.0 * math.atan2(Vector((q.x, q.y, q.z)).dot(axis), q.w)
    centre = math.radians(ROLL_CENTRE if side == "R" else -ROLL_CENTRE)
    if follow:
        # Stay on the turn of the previous frame instead of wrapping round.
        centre = LAST_ROLL.get(side, centre)
    angle = (angle - centre + math.pi) % (2.0 * math.pi) - math.pi + centre
    if follow:
        angle = max(min(angle, math.radians(2.0 * FOREARM_ROLL)), math.radians(-2.0 * FOREARM_ROLL))
        LAST_ROLL[side] = angle
    place("DEF-forearm." + side, Matrix.Rotation(angle * 0.5, 3, axis) @ fore)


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


def body_at(t, data=None):
    """Hips, feet and head of the traced clips at `t` seconds."""
    out = {}
    data = data or CUT
    for channel, values in data["body"].items():
        if isinstance(values[0], list):
            out[channel] = tuple(monotone(data["body_times"], [v[i] for v in values], t) for i in range(3))
        else:
            out[channel] = monotone(data["body_times"], values, t)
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


def traced(number):
    with open(TRACED.replace("cut1", "cut%d" % number), encoding="utf-8") as file:
        return json.load(file)


def traced_cut(data):
    """Frame poses of the traced cut. The arms are turned joint by joint between
    the key poses: solving them on every frame made the elbow and the wrist snap
    from one side to the other. The free arm follows the measured poses only."""
    arms = [n for n in ARMS if n in PB]
    keys = [(k["t"], as_pose(k["pose"])) for k in data["keys"]]
    quats = []
    for t, pose_now in keys:
        apply(held_blade(dict(pose_now, **body_at(t, data))))
        now = {n: PB[n].matrix_basis.to_quaternion() for n in arms}
        if quats:
            for n in arms:
                if now[n].dot(quats[-1][1][n]) < 0:
                    now[n].negate()
        quats.append((t, now))
    measured = [q for q in quats if any(abs(q[0] - m) < 1e-3 for m in data["main"])]
    tracks = {n: [[(t, {"q": q[n][i]}) for t, q in (quats if n.endswith(".R") else measured)]
                  for i in range(4)] for n in arms}
    length = keys[-1][0]
    frames = round(length * FPS)
    channels = [c for c in keys[0][1] if c not in data["body"]]
    posed_frames, turns = [], []
    for f in range(frames + 1):
        t = length * f / frames
        p = {c: spline(keys, c, t) for c in channels}
        p.update(body_at(t, data))
        apply(p)
        posed_frames.append(p)
        turns.append({n: Quaternion([spline(tracks[n][i], "q", t) for i in range(4)]).normalized() for n in arms})
    calm_arms(posed_frames, turns, arms)
    for p, turn in zip(posed_frames, turns):
        apply(p)
        turn_arms(turn)
        yield


def turn_arms(turn):
    for n, q in turn.items():
        PB[n].matrix_basis = Matrix.LocRotScale(PB[n].matrix_basis.to_translation(), q, None)
    update()


def calm_arms(poses, turns, arms):
    """Spread the fastest turns of the arms over their neighbour frames. A cut
    played faster than it is baked (AttackData.tempo) must still not snap."""
    for _ in range(40):
        seen = []
        for p, turn in zip(poses, turns):
            apply(p)
            turn_arms(turn)
            seen.append([PB[n].matrix.to_quaternion() for n in arms])
        fast = set()
        for f in range(1, len(seen)):
            for a, b in zip(seen[f - 1], seen[f]):
                if abs(a.dot(b)) < math.cos(math.radians(MAX_ARM_STEP / 2)):
                    fast.update((f - 1, f))
        if not fast:
            return
        old = [dict(t) for t in turns]
        for f in fast:
            if 0 < f < len(turns) - 1:
                for n in arms:
                    mid = old[f][n]
                    total = [2.0 * c for c in mid]
                    for near in (old[f - 1][n], old[f + 1][n]):
                        sign = 1.0 if near.dot(mid) >= 0 else -1.0
                        total = [t + sign * c for t, c in zip(total, near)]
                    turns[f][n] = Quaternion(total).normalized()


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


def keyed_free(keys):
    """Frame poses of `keys` with the weapon aimed exactly as written."""
    frames = round(keys[-1][0] * FPS)
    channels = list(keys[0][1])
    LAST_ROLL.clear()
    LAST_TURN.clear()
    LAST_KNUCKLES.clear()
    for f in range(frames + 1):
        apply({c: spline(keys, c, keys[-1][0] * f / frames) for c in channels})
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


def limit_arm(side, last):
    """Bring a posed arm inside what the skeleton can bend without pinching:
    the forearm takes the wrist's spare roll, then the wrist is eased. The hand
    stays where it is; only its turn changes, and only when past the limits."""
    upper, fore, hand = ("DEF-%s.%s" % (part, side) for part in ("upper_arm", "forearm", "hand"))

    def parts(parent, child):
        rest = B[parent].matrix_local.to_3x3().inverted() @ B[child].matrix_local.to_3x3()
        q = ((PB[parent].matrix.to_3x3() @ rest).inverted() @ PB[child].matrix.to_3x3()).to_quaternion()
        if q.w < 0.0:
            q.negate()
        twist = Quaternion((q.w, 0.0, q.y, 0.0))
        twist.normalize()
        return q @ twist.inverted(), 2.0 * math.atan2(twist.y, twist.w)

    def near(value, key):
        """`value` on the turn of the previous frame's."""
        before = last.get((key, side), value)
        return (value - before + math.pi) % (2.0 * math.pi) - math.pi + before

    wanted = PB[hand].matrix.to_3x3()
    _, turn = parts(fore, hand)
    turn = near(turn, "wrist")
    last[("wrist", side)] = max(min(turn, math.pi), -math.pi)
    most = math.radians(WRIST_TWIST)
    spare = turn - max(min(turn, most), -most)
    _, rolled = parts(upper, fore)
    limit = math.radians(FOREARM_TWIST)
    roll = max(min(rolled + spare, limit), -limit) - rolled
    if abs(roll) > 1e-4:
        matrix = PB[fore].matrix.to_3x3()
        place(fore, Matrix.Rotation(roll, 3, matrix.col[1].normalized()) @ matrix)
        update()
    swing, turn = parts(fore, hand)
    axis, angle = swing.to_axis_angle()
    angle = min(angle, math.radians(WRIST_BEND))
    turn = max(min(near(turn, "eased"), most), -most)
    last[("eased", side)] = turn
    rest = B[fore].matrix_local.to_3x3().inverted() @ B[hand].matrix_local.to_3x3()
    eased = Quaternion(axis, angle) @ Quaternion((0.0, 1.0, 0.0), turn)
    target = PB[fore].matrix.to_3x3() @ rest @ eased.to_matrix()
    if wanted.to_quaternion().rotation_difference(target.to_quaternion()).angle > 1e-3 or abs(roll) > 1e-4:
        place(hand, target, PB[fore].tail.copy())
        update()


# No joint of an arm turns faster than this in one frame at 60 fps: under the
# 45 degrees per 1/30 s of tools/audit/wren_motion_check.py.
SOFTENED = ("Pole_", "Blade_", "Bow_", "Sling_", "Dodge_", "Maul_", "Flail_", "Hook_", "Twin_", "Crossbow_")
SOFT_STEP = math.radians(21.0)
ARM_CHAIN = [n for n in ORDER if n in ARMS or "f_" in n or "thumb" in n or n.startswith("DEF-spine")]


def soften(data):
    """Where a shoulder, arm or finger turns too fast in the world, average the
    arm's own turns with the frames around, so a strike keeps its path but takes
    one or two frames more. The first and last frames stay as written."""
    last = len(data[ORDER[0]]) - 1
    for _ in range(200):
        seen = []
        for f in range(last + 1):
            for n in ORDER:
                _, q, at = data[n][f]
                PB[n].matrix_basis = Matrix.LocRotScale(at, q, None)
            update()
            seen.append({n: PB[n].matrix.to_quaternion() for n in ARM_CHAIN})
        fast = {}
        for f in range(1, last + 1):
            for n in ARM_CHAIN:
                if abs(seen[f - 1][n].dot(seen[f][n])) < math.cos(SOFT_STEP / 2):
                    # A torso that whips round carries both arms with it.
                    side = "T" if n.startswith("DEF-spine") else n[-1]
                    for near in (f - 2, f - 1, f, f + 1):
                        if 0 < near < last:
                            fast.setdefault(near, set()).add(side)
        if not fast:
            return
        old = {n: [q.copy() for _, q, _ in data[n]] for n in ARM_CHAIN}
        for f, sides in fast.items():
            for n in ARM_CHAIN:
                if ("T" if n.startswith("DEF-spine") else n[-1]) not in sides:
                    continue
                mid = old[n][f]
                total = [2.0 * c for c in mid]
                for near in (old[n][f - 1], old[n][f + 1]):
                    sign = 1.0 if near.dot(mid) >= 0 else -1.0
                    total = [t + sign * c for t, c in zip(total, near)]
                data[n][f] = (data[n][f][0], Quaternion(total).normalized(), data[n][f][2])


def retime(data):
    """Give more frames to the steps where the body itself whips round, and take
    them from the slow ones. Every bone moves on the same new clock, so hands,
    grips and planted feet stay as posed and the clip keeps its length."""
    last = len(data[ORDER[0]]) - 1
    for _ in range(12):
        seen = []
        for f in range(last + 1):
            for n in ORDER:
                _, q, at = data[n][f]
                PB[n].matrix_basis = Matrix.LocRotScale(at, q, None)
            update()
            seen.append([PB[n].matrix.to_quaternion() for n in ORDER])
        need = [max(2.0 * math.acos(min(abs(a.dot(b)), 1.0)) for a, b in zip(seen[f], seen[f + 1]))
                / SOFT_STEP for f in range(last)]
        if max(need) <= 1.02:
            return
        # Frames a step asks for; the slow steps share what is left.
        slow = [i for i, w in enumerate(need) if w <= 1.0]
        over = sum(w - 1.0 for w in need if w > 1.0)
        share = max(1.0 - over / len(slow), 0.6)
        width = [max(w, 1.0) if w > 1.0 else share for w in need]
        clock = [0.0]
        for w in width:
            clock.append(clock[-1] + w * last / sum(width))
        old = {n: list(keys) for n, keys in data.items()}
        i = 0
        for f in range(1, last):
            while clock[i + 1] < f:
                i += 1
            s = (f - clock[i]) / (clock[i + 1] - clock[i])
            for n in ORDER:
                _, qa, a = old[n][i]
                _, qb, b = old[n][i + 1]
                data[n][f] = (f, qa.slerp(qb, s), a.lerp(b, s))


def record(name, posed, loop=False):
    """Write an action from a generator that poses the rig once per frame."""
    data = {n: [] for n in ORDER}
    previous = {}
    turned = {}
    for f, _ in enumerate(posed):
        if name.startswith(LIMITED):
            for side in "RL":
                limit_arm(side, turned)
        for n in ORDER:
            pb = PB[n]
            q = pb.matrix_basis.to_quaternion()
            if n in previous and previous[n].dot(q) < 0:
                q.negate()
            previous[n] = q
            data[n].append((f, q, pb.matrix_basis.to_translation()))
    if loop:
        # A captured cycle does not end quite where it began: spread the gap.
        for n, keys in data.items():
            gap = keys[0][1] @ keys[-1][1].inverted()
            if gap.w < 0:
                gap.negate()
            drift = keys[0][2] - keys[-1][2]
            last = len(keys) - 1
            data[n] = [
                (f, Quaternion().slerp(gap, f / last) @ q, at + drift * (f / last))
                for f, q, at in keys
            ]
    if name.startswith(SOFTENED):
        soften(data)
        retime(data)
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


# --- Bow ---------------------------------------------------------------------
# Side-on archery, traced by eye on a Higgsfield reference video. The bow hangs
# from the left fist as EquipmentRig.off_hand_offset places it and its string
# follows bow_visual.gd, so the drawing hand is solved from the same numbers.
BOW_STRING_REST, BOW_STRING_DRAWN = 0.157, 0.602
BOW_GRIP_OFFSET = (0.028, 0.042, 0.0)
# Draw amounts that get their own clip; the game blends between them.
BOW_DRAWS = {"Bow_00": 0.0, "Bow_25": 0.25, "Bow_50": 0.5, "Bow_75": 0.75, "Bow_100": 1.0}
BOW_BODY = pose(
    hip=(0.0, -0.10, 0.0), yaw=-28.0, twist=-52.0, lean=3.0, lf=(0.12, 0.09, 0.27), rf=(-0.17, 0.09, -0.24),
    lfy=4.0, rfy=-68.0, gaze=1.0, fyaw=4.0, fpitch=3.0, froll=0.0,
)
# draw amount: bow arm (pitch below level, degrees; grip lowered, m; drawn in, m)
BOW_RAISE = ((0.0, 34.0, 0.24, 0.23), (0.25, 17.0, 0.11, 0.09), (0.5, 5.0, 0.03, 0.02), (1.0, 0.0, 0.0, 0.0))


def bow_raise(d):
    for (d0, *a), (d1, *b) in zip(BOW_RAISE, BOW_RAISE[1:]):
        if d <= d1:
            k = (d - d0) / (d1 - d0)
            return [x + (y - x) * k for x, y in zip(a, b)]
    return list(BOW_RAISE[-1][1:])


def bow_pose(d, breath=0.0, past=0.0, tip_over=0.0, lower=0.0):
    """Pose the archer with the string pulled `d` (0-1). `past` slides the string
    hand back beyond the anchor and `tip_over` rolls the bow forward: the shot."""
    body = dict(BOW_BODY, hip=(0.0, BOW_BODY["hip"][1] - 0.008 * breath, 0.0), lean=BOW_BODY["lean"] + 0.8 * breath)
    apply(body)
    ahead, up = vec(0.0, 0.0, 1.0), vec(0.0, 1.0, 0.0)
    head = PB["DEF-head"].head.copy()
    anchor = head + vec(-0.095, 0.02, 0.07)  # beside the cheek
    pitch, drop, closer = bow_raise(d if lower <= 0.0 else 1.0 - lower)
    turn = pitch_matrix(pitch)
    forward, rise = turn @ ahead, turn @ up
    # The bow's grip when fully raised: one arrow length ahead of the anchor.
    origin = anchor + forward * (BOW_STRING_DRAWN - closer) + vec(0.0, -0.03 - drop, 0.0)
    shoulder = PB["DEF-upper_arm.L"].head.copy()
    reach = ARM_LENGTH * 0.995 + 0.05
    if (origin - shoulder).length > reach:
        origin = shoulder + (origin - shoulder).normalized() * reach
    tipped = pitch_matrix(pitch + tip_over)
    bow_forward, bow_up = tipped @ ahead, tipped @ up
    frame = hand_frame(bow_up, bow_forward)
    wrist = origin - frame @ Vector(BOW_GRIP_OFFSET)
    for _ in range(2):
        solve_limb("DEF-upper_arm.L", "DEF-forearm.L", "DEF-hand.L", wrist, vec(0.5, -0.8, 0.1), vec(0.0, 0.0, -1.0))
    place("DEF-hand.L", frame, PB["DEF-forearm.L"].tail.copy())
    fist("L")
    # The string hand: its fingers hook the string where the arrow is nocked.
    pull = BOW_STRING_REST + (BOW_STRING_DRAWN - BOW_STRING_REST) * d
    # A loosed hand keeps the line of the shot: it does not follow the bow.
    nock = origin - (bow_forward if past <= 0.0 else forward) * pull + up * 0.03 - forward * past + vec(-0.04, 0.01, 0.0) * (past * 8.0)
    fingers = vec(0.75, 0.05, 0.65).normalized()
    grip = hand_frame(bow_up, fingers)
    hold = nock - grip.col[1] * 0.085 - vec(0.01, 0.0, 0.0)
    for _ in range(2):
        solve_limb("DEF-upper_arm.R", "DEF-forearm.R", "DEF-hand.R", hold, vec(-0.7, 0.25 * d + 0.05, -0.65),
                   vec(0.0, 0.0, -1.0))
    roll_forearm(grip)
    place("DEF-hand.R", grip, PB["DEF-forearm.R"].tail.copy())
    fist("R", 0.75 if past <= 0.0 else 0.45)
    update()


def bow_hold(d, seconds=2.0):
    """A held draw, breathing."""
    for f in range(round(seconds * FPS) + 1):
        bow_pose(d, 0.5 - 0.5 * math.cos(2.0 * math.pi * f / (seconds * FPS)))
        yield


def bow_release(seconds=0.5):
    """From the full draw: the string hand slips back past the ear, the bow
    rocks forward, then both arms come down toward the next arrow."""
    for f in range(round(seconds * FPS) + 1):
        t = seconds * f / (round(seconds * FPS))
        snap = 1.0 - (1.0 - min(t / 0.09, 1.0)) ** 3
        down = min(max((t - 0.24) / (seconds - 0.24), 0.0), 1.0)
        down = down * down * (3.0 - 2.0 * down)
        if down <= 0.0:
            bow_pose(1.0, past=0.14 * snap, tip_over=22.0 * snap)
        else:
            bow_pose(1.0 - down, past=0.14 * (1.0 - down), tip_over=22.0 * (1.0 - down))
        yield


# --- Road run ---
# Flat out on a known road: two strides of 1.8 m in 0.4 s is 9 m/s, and each
# foot moves back at that speed while it is down, so nothing slides.
ROAD_FRAMES = 24
ROAD_SPEED = 9.0
ROAD_STANCE = 0.17  # share of the cycle a foot is on the ground
# Swing of one foot: (phase, ahead, ankle height, toes down in degrees).
ROAD_SWING = (
    (ROAD_STANCE, -0.332, 0.16, 40.0), (0.31, -0.43, 0.42, 65.0), (0.49, -0.16, 0.48, 40.0),
    (0.67, 0.22, 0.40, 5.0), (0.85, 0.39, 0.23, -12.0), (1.0, 0.28, 0.09, -4.0),
)


def road_foot(p):
    """Ahead, height and pitch of a foot at phase `p` of its own cycle."""
    if p <= ROAD_STANCE:
        k = p / ROAD_STANCE
        travelled = ROAD_SPEED * p * ROAD_FRAMES / FPS
        return 0.28 - travelled, 0.09 + 0.07 * k**3, -4.0 + 44.0 * k**2
    keys = ROAD_SWING
    i = next(i for i in range(len(keys) - 1) if p <= keys[i + 1][0])
    a, b = keys[i], keys[i + 1]
    t = (p - a[0]) / (b[0] - a[0])
    out = []
    for c in (1, 2, 3):
        m0 = (b[c] - keys[max(i - 1, 0)][c]) / (b[0] - keys[max(i - 1, 0)][0])
        m1 = (keys[min(i + 2, len(keys) - 1)][c] - a[c]) / (keys[min(i + 2, len(keys) - 1)][0] - a[0])
        h = b[0] - a[0]
        out.append(
            (2 * t**3 - 3 * t**2 + 1) * a[c] + (t**3 - 2 * t**2 + t) * h * m0
            + (-2 * t**3 + 3 * t**2) * b[c] + (t**3 - t**2) * h * m1
        )
    return tuple(out)


def road_run():
    for f in range(ROAD_FRAMES + 1):
        p = (f % ROAD_FRAMES) / ROAD_FRAMES
        swing = math.cos(2.0 * math.pi * (p - 0.06))  # left leg ahead at 1
        bounce = math.cos(4.0 * math.pi * (p - ROAD_STANCE / 2.0))
        lz, ly, lp = road_foot(p)
        rz, ry, rp = road_foot((p + 0.5) % 1.0)
        apply(pose(
            hip=(0.0, -0.095 - 0.028 * bounce, 0.02), yaw=-7.0 * swing, twist=13.0 * swing,
            lean=21.0 + 2.0 * bounce, gaze=1.0, lf=(0.075, ly, lz), rf=(-0.075, ry, rz),
            lfp=lp, rfp=rp, lfy=2.0, rfy=-2.0, ext=0.0, aim=(0.0, 0.0, 1.0),
            rh=(-0.19, -0.19 + 0.11 * swing, 0.08 + 0.23 * swing), blade=(0.1, 0.45, 0.89),
            lh=(0.20, -0.19 - 0.11 * swing, 0.08 - 0.23 * swing),
        ))
        yield


# --- Walk, jog, sprint -------------------------------------------------------
# Retargeted from motion capture (wren_mocap_gaits.json, see wren_mocap_extract.py).
# All three cycles are the same length, so their phases stay together in the blend.
GAITS = {"Gait_Walk": "walk", "Gait_Jog": "jog", "Gait_Sprint": "sprint"}
MOCAP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "wren_mocap_gaits.json")
# Stride lengthening: Wren's short legs cannot cover the game's speeds otherwise.
MOCAP_STRIDE = {"walk": 1.0, "jog": 1.4, "sprint": 1.5}
# The sprinting actor leans more than Wren should, in degrees.
MOCAP_UPRIGHT = {"walk": 0.0, "jog": 0.0, "sprint": 14.0}
# One-off moves of the same capture: clip name -> entry of the data file.
SHOTS = {
    "Move_Stop": "stop",
    "Move_Roll": "roll",
    "Move_Jump_Start": "jump_start",
    "Move_Jump": "jump_air",
    "Move_Land": "jump_land",
    "Move_Jump_Run_Start": "run_jump_start",
    "Move_Jump_Run": "run_jump",
    "Move_Land_Run": "run_land",
}
ANKLE = 0.09
# How far the right (weapon) and left hands close; None is an empty hand at ease.
MOCAP_GRIP = {"walk": (1.0, None), "stand": (1.0, None), "jog": (1.0, None), "sprint": (1.0, None)}
# Weight going into the legs bends the back and swings the arms ahead, in degrees at the
# deepest point of the load and of the landing.
CROUCH_LEAN = {"jump_start": 16.0, "jump_land": 26.0}
CROUCH_REACH = {"jump_start": 30.0, "jump_land": 75.0}
# The captured walk is shy at this size: arm swing and hip bounce are turned up.
WALK_ARM_SWING, WALK_BOUNCE = 1.45, 1.6
# How much higher than the actor the free foot comes off the ground, so the knee bends.
WALK_LIFT = 1.45
# Degrees the chest opens and closes with each breath while standing, and breaths per clip.
BREATH, BREATHS = 2.2, 2


# The captured flight keeps the legs straight: the knees are pulled up by hand, rising
# through the take-off and opening again for the landing. Weight at the first and last
# frame of the clip.
TUCK = {"jump_start": (0.0, 1.0), "jump_air": (1.0, 0.0)}
# Added to each ankle at full tuck, in leg lengths (up, ahead): the left leg leads.
TUCK_FEET = {"Left": (0.42, 0.18), "Right": (0.24, -0.14)}
# The actor's arm swing is shy for a game: degrees added upwards at the top of the jump,
# and weight at the first and last frame of the clip.
ARM_RAISE = 55.0
ARM_SWING = {"jump_start": (0.0, 1.0), "jump_air": (1.0, 0.1),
             "run_jump_start": (0.0, 0.7), "run_jump": (0.7, 0.2)}
# How much further than the actor the hips sink to load the jump and absorb the landing.
DEEPEN = {"jump_start": 1.5, "jump_land": 1.8}
STANDING_HIP = 0.975  # hip height of the standing actor over the ankles, in leg lengths


def smooth(start, end, k):
    return start + (end - start) * k * k * (3.0 - 2.0 * k)


def deepen(kind, data):
    scale = DEEPEN.get(kind, 1.0)
    for f in range(len(data["Hips"])):
        mid = (data["LeftUpLeg"][f].y + data["RightUpLeg"][f].y) * 0.5
        sink = max(STANDING_HIP - mid, 0.0) * (scale - 1.0)
        for name in ("LeftUpLeg", "RightUpLeg"):
            data[name][f] = data[name][f] - Vector((0.0, sink, 0.0))


def raised(v, degrees):
    """`v` (x left, y up, z ahead) swung from hanging towards ahead and up."""
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    return Vector((v.x, v.y * c + v.z * s, v.z * c - v.y * s))


# Jumping with a weapon in the right hand: that arm stays low by the body and the free one
# counter-balances without flying wide. Weight of the pull on the weapon arm, per clip.
WEAPON_ARM = {"jump_start": 0.8, "jump_air": 0.85, "jump_land": 0.6,
              "run_jump_start": 0.8, "run_jump": 0.85, "run_land": 0.6}
FREE_ARM_SPREAD = 0.3


# Set while the unarmed clips are posed: both hands empty and at ease.
FREE = False


def arm_hold(kind, side, k, arm, low):
    """The arm directions (x left, y up, z ahead) after the game's own constraints."""
    sign = 1.0 if side == "L" else -1.0
    if kind == "roll":
        # Coming up from the tumble the arms settle instead of staying out.
        w = smooth(0.0, 1.0, max(k - 0.6, 0.0) / 0.4)
        return (arm.lerp(Vector((sign * 0.25, -1.0, 0.1)), w).normalized(),
                low.lerp(Vector((sign * 0.1, -0.8, 0.55)), w).normalized())
    if kind not in WEAPON_ARM:
        return arm, low
    if FREE:
        # Both arms stay low and a little out, for balance rather than a shove.
        w = 0.6
        return (arm.lerp(Vector((sign * 0.35, -1.0, 0.05)), w).normalized(),
                low.lerp(Vector((sign * 0.25, -0.8, 0.45)), w).normalized())
    if side == "R" and not FREE:
        w = WEAPON_ARM[kind]
        return (arm.lerp(Vector((sign * 0.3, -1.0, 0.1)), w).normalized(),
                low.lerp(Vector((sign * 0.12, -0.7, 0.7)), w).normalized())
    for v in (arm, low):
        v.x = sign * min(max(sign * v.x, 0.1), FREE_ARM_SPREAD)
    return arm.normalized(), low.normalized()


def braced(k):
    """How far into the brace a stop is at `k` of its clip: in fast, held, mostly recovered."""
    return smooth(0.0, 1.0, min(k / 0.45, 1.0)) * smooth(1.0, 0.25, max(k - 0.65, 0.0) / 0.35)


def brace(kind, data):
    """The captured stop barely reads: plant the lead foot ahead and sink onto it."""
    if kind != "stop":
        return
    frames = len(data["Hips"])
    for f in range(frames):
        w = braced(f / (frames - 1))
        for prefix, ahead in (("Left", 0.50), ("Right", -0.28)):
            for part in ("Foot", "ToeBase", "Leg"):
                v = data[prefix + part][f]
                share = 0.5 if part == "Leg" else 1.0
                data[prefix + part][f] = Vector((v.x, v.y * (1.0 - 0.8 * w * share), v.z + ahead * w * share))
        for name in ("LeftUpLeg", "RightUpLeg"):
            data[name][f] = data[name][f] - Vector((0.0, 0.16 * w, 0.09 * w))


def tuck(kind, data):
    start, end = TUCK.get(kind, (0.0, 0.0))
    frames = len(data["Hips"])
    for f in range(frames):
        k = f / (frames - 1)
        if kind == "jump_start":
            # A beat with the legs driven long behind the hips before the knees come up.
            long = math.sin(math.pi * min(max((k - 0.25) / 0.55, 0.0), 1.0))
            for prefix in TUCK_FEET:
                for part, share in (("Foot", 1.0), ("ToeBase", 1.0), ("Leg", 0.4)):
                    data[prefix + part][f] += Vector((0.0, -0.2, -0.1)) * long * share
        if start < end:
            k = max(k - 0.65, 0.0) / 0.35  # the push comes first, legs long
        weight = smooth(start, end, k)
        for prefix, (up, ahead) in TUCK_FEET.items():
            data[prefix + "Foot"][f] += Vector((0.0, up, ahead)) * weight
            data[prefix + "ToeBase"][f] += Vector((0.0, up - 0.06, ahead - 0.04)) * weight
            data[prefix + "Leg"][f] += Vector((0.0, up * 0.5, ahead * 0.5 + 0.12)) * weight


def straighten_wrist(side, keep=3.0):
    """Bring the hand onto the line of the forearm, leaving `keep` degrees of give."""
    hand, fore = PB["DEF-hand." + side], PB["DEF-forearm." + side]
    along = (hand.head - fore.head).normalized()
    out = (PB["DEF-f_middle.01." + side].head - hand.head).normalized()
    turn = out.rotation_difference(along)
    if math.degrees(turn.angle) > keep:
        turn = Quaternion(turn.axis, turn.angle - math.radians(keep))
        place(hand.name, turn.to_matrix() @ hand.matrix.to_3x3())


STANCE = (0.11, 0.035)  # standing feet: half the width, and the left one ahead
# Where the walk looks, degrees from level (negative is down). The exported head
# reads 3 degrees higher than this, so -6 gives the wanted -3.
WALK_GAZE = -6.0
NECK_ROLL = -1.0  # the neck's mean sideways lean in a gait, degrees


def mocap_clip(kind, cyclic=True):
    with open(MOCAP, encoding="utf-8") as file:
        raw = json.load(file)[kind]
    data = {k: [Vector(v) for v in raw[k]] for k in raw if k != "seconds" and not k.endswith("_turn")}
    turns = {
        k: [Matrix(m).to_quaternion() for m in raw[k + "_turn"]] for k in ("Hips", "Spine1", "Head")
    }
    frames = len(data["Hips"])
    deepen(kind, data)
    tuck(kind, data)
    brace(kind, data)
    swing = ARM_SWING.get(kind, (0.0, 0.0))
    upright = pitch_matrix(-MOCAP_UPRIGHT.get(kind, 0.0))
    to_blender = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))
    thigh = B["DEF-thigh.L"]
    leg = (thigh.tail_local - thigh.head_local).length + (
        B["DEF-foot.L"].head_local - B["DEF-shin.L"].head_local
    ).length
    stride = MOCAP_STRIDE.get(kind, 1.0)
    hip_joints = (thigh.head_local + B["DEF-thigh.R"].head_local) * 0.5
    above = HIPS_REST - hip_joints
    mids = [(data["LeftUpLeg"][f] + data["RightUpLeg"][f]) * 0.5 for f in range(frames)]
    mean_mid = sum(mids, Vector()) / frames
    mean_foot = sum(data["LeftFoot"] + data["RightFoot"], Vector()) / (2 * frames)

    def turn_of(quaternion):
        return upright @ to_blender @ quaternion.to_matrix() @ to_blender.transposed()

    def ankle(prefix, f):
        v = data[prefix + "Foot"][f]
        ahead = mean_foot.z + (v.z - mean_foot.z) * stride - mean_mid.z
        x = math.copysign(max(abs(v.x * leg), 0.065), v.x)
        return vec(x, ANKLE + v.y * leg * (WALK_LIFT if kind == "walk" else 1.0), ahead * leg)

    # Hips low enough for the longer stride to reach the planted foot.
    drops = [] if cyclic else [0.0] * frames
    for f in range(frames if cyclic else 0):
        drop = 0.0
        for prefix, side in (("Left", "L"), ("Right", "R")):
            if data[prefix + "Foot"][f].y > 0.12:
                continue
            target = ankle(prefix, f)
            joint = vec(B["DEF-thigh." + side].head_local.x, ANKLE + mids[f].y * leg,
                        (mids[f].z - mean_mid.z) * leg)
            flat = Vector((target.x - joint.x, target.y - joint.y)).length
            height = math.sqrt(max((leg * 0.985) ** 2 - flat**2, 0.04))
            drop = max(drop, (joint.z - target.z) - height)
        drops.append(drop)
    cycle = frames - 1
    for _ in range(2 if cyclic else 0):
        drops = [max(drops[f], 0.5 * (drops[(f - 3) % cycle] + drops[(f + 3) % cycle])) for f in range(frames)]
    for _ in range(3 if cyclic else 0):
        drops = [(drops[(f - 1) % cycle] + 2 * drops[f] + drops[(f + 1) % cycle]) / 4 for f in range(frames)]

    def pitch_of(prefix, f):
        d = data[prefix + "ToeBase"][f] - data[prefix + "Foot"][f]
        return math.degrees(math.atan2(-d.y, math.hypot(d.x, d.z)))

    flat_pitch = {}
    for prefix in ("Left", "Right"):
        planted = sorted(pitch_of(prefix, f) for f in range(frames) if data[prefix + "Foot"][f].y < 0.08)
        flat_pitch[prefix] = planted[len(planted) // 2] if planted else 25.0

    if kind == "walk":
        level = sum(m.y for m in mids) / frames
        for m in mids:
            m.y = level + (m.y - level) * WALK_BOUNCE

    # The walking actor looks at the floor: lift the head to just under level.
    lift = 0.0
    if kind == "walk":
        looks = sorted((turn_of(q) @ vec(0.0, 0.0, 1.0)).normalized().z for q in turns["Head"])
        lift = WALK_GAZE - math.degrees(math.asin(looks[len(looks) // 2]))

    standing = kind == "stand"
    if standing:
        # The captured stand shifts its weight mid-step: hold the body square instead.
        turns = {k: [Quaternion()] * frames for k in turns}
        mids = [Vector((0.0, STANDING_HIP, mean_mid.z))] * frames
        drops = [0.0] * frames

    def gaze(f, name):
        q = turns["Head"][f]
        if name == "DEF-neck":
            q = turns["Spine1"][f].slerp(q, 0.5)
        return pitch_matrix(-lift * (0.4 if name == "DEF-neck" else 1.0)) @ turn_of(q)

    # A gait carries its head upright on average; the sway around that stays.
    level_head = {}
    if cyclic and kind in GAITS.values():
        for name, wanted in (("DEF-neck", NECK_ROLL), ("DEF-head", 0.0)):
            rolls = []
            for f in range(frames - 1):
                up = gaze(f, name) @ Vector((0.0, 0.0, 1.0))
                rolls.append(math.degrees(math.atan2(up.x, up.z)))
            excess = sum(rolls) / len(rolls) - wanted
            level_head[name] = Matrix.Rotation(math.radians(excess), 3, vec(0.0, 0.0, 1.0))

    for f in range(frames):
        for pb in PB:
            pb.matrix_basis = Matrix.Identity(4)
        update()
        # 0 standing, 1 as low as the load or the landing gets.
        low_down = min(max(STANDING_HIP - mids[f].y, 0.0) / 0.4, 1.0) if kind in CROUCH_LEAN else 0.0
        bend = pitch_matrix(CROUCH_LEAN.get(kind, 0.0) * low_down)
        if kind == "stand":
            bend = pitch_matrix(-BREATH * math.sin(2.0 * math.pi * BREATHS * f / (frames - 1)))
        if kind == "stop":
            bend = pitch_matrix(-17.0 * braced(f / (frames - 1)))
        hips_turn = turns["Hips"][f]
        chest_turn = turns["Spine1"][f]
        mid = mids[f]
        centre = vec(mid.x * leg, ANKLE + mid.y * leg - drops[f], (mid.z - mean_mid.z) * leg)
        place("DEF-hips", turn_of(hips_turn) @ B["DEF-hips"].matrix_local.to_3x3(),
              centre + turn_of(hips_turn) @ above)
        for i, name in enumerate(("DEF-spine.001", "DEF-spine.002", "DEF-spine.003")):
            q = hips_turn.slerp(chest_turn, (i + 1) / 3.0)
            place(name, bend @ turn_of(q) @ B[name].matrix_local.to_3x3())
        for name in ("DEF-neck", "DEF-head"):
            place(name, level_head.get(name, Matrix.Identity(3)) @ gaze(f, name)
                  @ B[name].matrix_local.to_3x3())
        for prefix, side, sign in (("Left", "L", 1.0), ("Right", "R", -1.0)):
            foot = "DEF-foot." + side
            knee = data[prefix + "Leg"][f] - (data[prefix + "UpLeg"][f] + data[prefix + "Foot"][f]) * 0.5
            bend_to = vec(knee.x, knee.y, knee.z + 0.02)
            if cyclic and kind in GAITS.values():
                # Seen from the front the knee stays over the hip-ankle line.
                bend_to = turn_of(hips_turn) @ vec(0.04 * sign, 0.0, 1.0)
            target = ankle(prefix, f)
            if standing:
                target = vec(sign * STANCE[0], ANKLE, sign * STANCE[1])
                bend_to = vec(sign * 0.12, 0.0, 1.0)
            solve_limb("DEF-thigh." + side, "DEF-shin." + side, foot, target,
                       bend_to, vec(0.0, 0.0, 1.0))
            d = data[prefix + "ToeBase"][f] - data[prefix + "Foot"][f]
            rest_foot = B[foot].matrix_local.to_3x3()
            if standing:
                place(foot, yaw_matrix(sign * 8.0) @ rest_foot)
            elif not cyclic:
                # Tumbling and flying, the foot keeps the actor's ankle angle to the shin:
                # that never flips, however far the leg turns.
                actor_shin = data[prefix + "Foot"][f] - data[prefix + "Leg"][f]
                bend = actor_shin.angle(d) - math.radians(90.0 - flat_pitch[prefix])
                shin = B["DEF-shin." + side].matrix_local.to_3x3()
                angle = shin.col[1].angle(rest_foot.col[1]) + bend
                place(foot, PB["DEF-shin." + side].matrix.to_3x3() @ shin.inverted() @ rest_foot,
                      PB["DEF-shin." + side].tail.copy())
                along = PB["DEF-shin." + side].matrix.to_3x3().col[1].normalized()
                toward = across(vec(*d.normalized()), along).normalized()
                aim_bone(foot, along * math.cos(angle) + toward * math.sin(angle))
            else:
                yaw = max(min(math.degrees(math.atan2(d.x, d.z)), 14.0), -14.0)
                toes = pitch_matrix(pitch_of(prefix, f) - flat_pitch[prefix])
                place(foot, yaw_matrix(yaw) @ toes @ rest_foot)

            names = ["DEF-upper_arm." + side, "DEF-forearm." + side, "DEF-hand." + side]
            upper = (B[names[0]].tail_local - B[names[0]].head_local).length
            fore = (B[names[2]].head_local - B[names[1]].head_local).length
            arm = (data[prefix + "ForeArm"][f] - data[prefix + "Arm"][f]).normalized()
            low = (data[prefix + "Hand"][f] - data[prefix + "ForeArm"][f]).normalized()
            swung = smooth(*swing, f / (frames - 1))
            reach = CROUCH_REACH.get(kind, 0.0) * low_down
            arm = raised(arm, reach).normalized()
            low = raised(low, reach).normalized()
            arm.x += sign * 0.2 * reach / 75.0
            if kind == "walk":
                arm.z *= WALK_ARM_SWING
                low.z *= WALK_ARM_SWING
                arm, low = arm.normalized(), low.normalized()
            arm = raised(arm, ARM_RAISE * swung).normalized()
            low = raised(low, ARM_RAISE * swung).normalized()
            arm.x += sign * 0.22 * swung
            # A touch wider than the actor, to clear Wren's coat and belt.
            if standing:
                # Arms hang easy; the left one clears the satchel.
                arm = Vector((sign * (0.46 if side == "L" else 0.30), -1.0, 0.0))
                low = Vector((sign * (0.26 if side == "L" else 0.16), -1.0, 0.22))
            arm.x += sign * (0.0 if standing else 0.16)
            if FREE and side == "L" and not standing:
                arm.x += 0.14  # round the satchel on the left hip
            low.x += sign * 0.05
            if kind == "stop":
                # Arms thrown ahead against the weight going back.
                w = braced(f / (frames - 1))
                arm, low = raised(arm, 30.0 * w).normalized(), raised(low, 35.0 * w).normalized()
            arm, low = arm_hold(kind, side, f / (frames - 1), arm.normalized(), low.normalized())
            shoulder = PB[names[0]].head.copy()
            elbow_at = shoulder + vec(*arm.normalized()) * upper
            wrist = elbow_at + vec(*low.normalized()) * fore
            hint = elbow_at - (shoulder + wrist) * 0.5
            for _ in range(3):
                solve_limb(names[0], names[1], names[2], wrist, hint, vec(0.0, 0.0, -1.0))
            rest = B[names[1]].matrix_local.to_3x3().inverted() @ B[names[2]].matrix_local.to_3x3()
            place(names[2], PB[names[1]].matrix.to_3x3() @ rest, PB[names[1]].tail.copy())
            if cyclic or FREE:
                straighten_wrist(side)
            close = None if FREE else MOCAP_GRIP.get(kind, (1.0, None))[0 if side == "R" else 1]
            if close is None:
                relax(side)
            else:
                fist(side, close)
        update()
        yield


# How far the body reaches from each joint, so a tumble can be kept on the floor: the
# outfit's thickness at head, trunk, arms, legs and soles.
FLESH = {
    "DEF-head": 0.13, "DEF-spine.001": 0.13, "DEF-spine.003": 0.14, "DEF-hips": 0.14,
    "DEF-upper_arm.L": 0.11, "DEF-upper_arm.R": 0.11, "DEF-forearm.L": 0.07,
    "DEF-forearm.R": 0.07, "DEF-hand.L": 0.06, "DEF-hand.R": 0.06, "DEF-shin.L": 0.14,
    "DEF-shin.R": 0.14, "DEF-foot.L": 0.09, "DEF-foot.R": 0.09, "DEF-toe.L": 0.03,
    "DEF-toe.R": 0.03, "DEF-f_middle.03.L": 0.07, "DEF-f_middle.03.R": 0.07,
    "DEF-f_index.03.L": 0.07, "DEF-f_index.03.R": 0.07,
}
GROUNDED = ("Move_Roll",)


def on_floor(kind):
    """The captured clip with the hips lifted, frame by frame, until nothing is below ground."""
    needs = [
        max(max(r - PB[n].head.z for n, r in FLESH.items() if n in ORDER), 0.0)
        for _ in mocap_clip(kind, cyclic=False)
    ]
    last = len(needs) - 1
    wide = [max(needs[max(f - 2, 0) : f + 3]) for f in range(last + 1)]
    lifts = [sum(wide[min(max(f + k, 0), last)] for k in (-2, -1, 0, 1, 2)) / 5 for f in range(last + 1)]
    for f, _ in enumerate(mocap_clip(kind, cyclic=False)):
        hips = PB["DEF-hips"]
        place("DEF-hips", hips.matrix.to_3x3(), hips.head + Vector((0.0, 0.0, lifts[f])))
        yield


record("Blade_Guard_Loop", traced_guard())
for number in (1, 2, 3):
    record("Blade_Cut%d" % number, traced_cut(traced(number)))
for name, amount in BOW_DRAWS.items():
    record(name, bow_hold(amount))
record("Bow_Release", bow_release())
record("Road_Run", road_run())
for name, kind in GAITS.items():
    record(name, mocap_clip(kind), loop=True)
record("Stand_Armed_Loop", mocap_clip("stand"), loop=True)
for name, kind in SHOTS.items():
    record(name, on_floor(kind) if name in GROUNDED else mocap_clip(kind, cyclic=False))
# --- Body clips, cleaned -----------------------------------------------------
# Same poses, with elbows and knees on their hinge, wrists within reach and hands that
# are not fists unless they hold something.
WRIST_SWING, WRIST_TWIST = 55.0, 40.0
LIMBS = (("DEF-upper_arm", "DEF-forearm", "DEF-hand", -1.0), ("DEF-thigh", "DEF-shin", "DEF-foot", 1.0))


def clamped_wrist(side):
    fore, hand = PB["DEF-forearm." + side].matrix.to_3x3(), PB["DEF-hand." + side].matrix.to_3x3()
    rest = B["DEF-forearm." + side].matrix_local.to_3x3().inverted() @ B["DEF-hand." + side].matrix_local.to_3x3()
    turn = (rest.inverted() @ (fore.inverted() @ hand)).to_quaternion()
    if turn.w < 0:
        turn.negate()
    twist = Quaternion((turn.w, 0.0, turn.y, 0.0)).normalized()
    swing = turn @ twist.inverted()
    axis, angle = swing.to_axis_angle()
    angle = max(min(math.remainder(angle, 2 * math.pi), math.radians(WRIST_SWING)), -math.radians(WRIST_SWING))
    swing = Quaternion(axis, angle)
    angle = math.remainder(2.0 * math.atan2(twist.y, twist.w), 2 * math.pi)
    angle = max(min(angle, math.radians(WRIST_TWIST)), -math.radians(WRIST_TWIST))
    twist = Quaternion((0.0, 1.0, 0.0), angle)
    place("DEF-hand." + side, fore @ rest @ (swing @ twist).to_matrix())


def cleaned(name, action):
    scene = bpy.context.scene
    rig.animation_data.action = action
    rig.animation_data.action_slot = action.slots[0]
    poses = []
    for f in range(int(action.frame_range[0]), int(action.frame_range[1]) + 1):
        scene.frame_set(f)
        poses.append({n: PB[n].matrix_basis.copy() for n in ORDER})
    rig.animation_data.action = None
    rest_hips = B["DEF-hips"].matrix_local.to_3x3().inverted()
    planes = {}
    for posed in poses:
        for n in ORDER:
            PB[n].matrix_basis = posed[n]
        update()
        ahead = PB["DEF-hips"].matrix.to_3x3() @ rest_hips @ vec(0.0, 0.0, 1.0)
        for side, close in zip("RL", BODY_CLIPS[name]):
            for upper, lower, end, sign in LIMBS:
                upper, lower, end = (part + "." + side for part in (upper, lower, end))
                start, joint, tip = PB[upper].head.copy(), PB[lower].head.copy(), PB[end].head.copy()
                held = PB[end].matrix.to_3x3()
                # A nearly straight limb has no plane of its own: knees lead, elbows trail.
                hint = joint - (start + tip) * 0.5
                if sign > 0:
                    # A knee never points back: take out whatever of it does.
                    hint += ahead * (max(-hint.dot(ahead), 0.0) + 0.07)
                else:
                    hint -= ahead * 0.035
                # Eased from frame to frame, so the plane never jumps across.
                hint = hint.normalized()
                if lower in planes:
                    hint = (planes[lower] * 2.5 + hint).normalized()
                planes[lower] = hint.copy()
                rest_bend = vec(0.0, 0.0, sign)
                for _ in range(2):
                    solve_limb(upper, lower, end, tip, hint, rest_bend)
                place(end, held, PB[lower].tail.copy())
            clamped_wrist(side)
            for n in ORDER:
                if n.endswith("." + side) and ("f_" in n or "thumb" in n):
                    PB[n].matrix_basis = Matrix.Identity(4)
            update()
            if close is None:
                relax(side)
            else:
                fist(side, close)
        update()
        yield


# ---- Unarmed locomotion and the gestures that draw and put away a weapon ----
# Where the rig stows a weapon (equipment_rig.gd), in the bone's own frame.
BACK_GRIP = Vector((0.07, -0.132, -0.12))  # the grip, at the default back depth
BACK_AXIS = Vector((-0.5, 0.866, 0.0))  # the way the haft leaves it
HIP_GRIP = Vector((-0.147, 0.161, -0.152))
SOCKET_FORWARD = Vector((0.0, 0.4695, 0.8829))  # the weapon's forward in the hand
HAFT_REACH = 0.36  # how far up the stowed haft the hand takes hold


def ramp(a, b, x):
    """0 at `a` to 1 at `b`, eased and held outside; `a` may be the larger."""
    return smooth(0.0, 1.0, max(0.0, min(1.0, (x - a) / (b - a))))


def still_pose(kind, free):
    global FREE
    FREE = free
    shot = mocap_clip(kind)
    next(shot)
    posed = {n: PB[n].matrix_basis.copy() for n in ORDER}
    shot.close()
    FREE = False
    return posed


def show_pose(posed):
    for n in ORDER:
        PB[n].matrix_basis = posed[n]
    update()


def reach(side, wrist, turn):
    """Arm to `wrist` with the elbow out and down, the hand turned `turn` from the
    line of the forearm."""
    sign = 1.0 if side == "L" else -1.0
    names = [f"DEF-upper_arm.{side}", f"DEF-forearm.{side}", f"DEF-hand.{side}"]
    # The elbow trails while the hand is low and leads as it goes over the shoulder.
    shoulder = PB[names[0]].head.copy()
    high = ramp(-0.35, 0.02, wrist.z - shoulder.z)
    hint = vec(sign * 0.35, -0.2, -1.0).lerp(vec(sign * 0.45, 0.15, 1.0), high)
    # Never so close to the shoulder that the elbow folds flat.
    if (wrist - shoulder).length < 0.18:
        wrist = shoulder + (wrist - shoulder).normalized() * 0.18
    for _ in range(3):
        solve_limb(*names, wrist, hint, vec(0.0, 0.0, -1.0))
    rest = B[names[1]].matrix_local.to_3x3().inverted() @ B[names[2]].matrix_local.to_3x3()
    place(names[2], turn.to_matrix() @ PB[names[1]].matrix.to_3x3() @ rest, PB[names[1]].tail.copy())
    clamped_wrist(side)


FINGERS = {}  # side -> (names, at ease, closed), worked out once


def grasp(side, close):
    """Fingers between hanging at ease (0) and closed on a grip (1)."""
    if side not in FINGERS:
        names = [n for n in ORDER if n.endswith("." + side) and ("f_" in n or "thumb" in n)]
        relax(side)
        easy = [PB[n].matrix_basis.to_quaternion() for n in names]
        fist(side)
        FINGERS[side] = (names, easy, [PB[n].matrix_basis.to_quaternion() for n in names])
    for n, a, b in zip(*FINGERS[side]):
        PB[n].matrix_basis = a.slerp(b, close).to_matrix().to_4x4()
    update()


def path(points, u):
    """Catmull-Rom through `points` [(time, value)] at time `u`."""
    i = max(k for k, (t, _) in enumerate(points[:-1]) if t <= u)
    (t0, a), (t1, b) = points[i], points[i + 1]
    before, after = points[max(i - 1, 0)][1], points[min(i + 2, len(points) - 1)][1]
    k = smooth(0.0, 1.0, (u - t0) / (t1 - t0)) * 0.5 + (u - t0) / (t1 - t0) * 0.5
    return 0.5 * (2 * a + (b - before) * k + (2 * before - 5 * a + 4 * b - after) * k * k
                  + (3 * a - before - 3 * b + after) * k * k * k)


def stow_point(where, hand_side="R"):
    """Wrist target and hand turn that take hold of the stowed weapon."""
    bone = "DEF-hips" if where == "hip" else "DEF-spine.003"
    local = HIP_GRIP if where == "hip" else BACK_GRIP + BACK_AXIS * HAFT_REACH
    grip = PB[bone].matrix @ local
    names = [f"DEF-upper_arm.{hand_side}", f"DEF-forearm.{hand_side}", f"DEF-hand.{hand_side}"]
    shoulder = PB[names[0]].head.copy()
    # The palm is a few centimetres past the wrist, toward the grip.
    wrist = grip + (shoulder - grip).normalized() * 0.06
    turn = Quaternion()
    if where != "hip":
        reach(hand_side, wrist, turn)
        axis = (PB[bone].matrix.to_3x3() @ BACK_AXIS).normalized()
        now = (PB[names[2]].matrix.to_3x3() @ SOCKET_FORWARD).normalized()
        turn = Quaternion().slerp(now.rotation_difference(axis), 0.6)
    return wrist, turn


def gesture(where, stow=False, to_left=False, seconds=0.7):
    """Reach for the stowed weapon and bring it to the ready, or the reverse.

    The weapon changes parent at 0.45 of the clip (drawing) or 0.55 (stowing).
    With `to_left` the bow goes on into the left hand at 0.75."""
    free, armed = still_pose("stand", True), still_pose("stand", False)
    show_pose(free)
    rest_at = {s: PB[f"DEF-hand.{s}"].head.copy() for s in "RL"}
    wrist, turn = stow_point(where)
    show_pose(armed)
    ready = PB["DEF-hand.R"].head.copy()
    shoulder = PB["DEF-upper_arm.R"].head.copy()
    back = where != "hip"
    # Up in front of the shoulder with the elbow bent, never out to the side.
    via = (shoulder + vec(-0.12, 0.10, 0.20) if back
           else (rest_at["R"] + wrist) * 0.5 + vec(-0.10, 0.04, 0.0))
    over = shoulder + vec(-0.08, 0.24, 0.10) if back else wrist + vec(-0.08, 0.12, 0.10)
    out = shoulder + vec(-0.16, 0.02, 0.32) if back else ready + vec(-0.04, 0.10, 0.08)
    meet = Vector((0.0, shoulder.y, shoulder.z)) + vec(0.0, -0.18, 0.30)
    if to_left:
        right = [(0.0, rest_at["R"]), (0.22, via), (0.42, wrist), (0.50, wrist), (0.62, over),
                 (0.75, meet + vec(-0.07, 0.04, 0.0)), (1.0, rest_at["R"])]
        left = [(0.0, rest_at["L"]), (0.45, rest_at["L"]), (0.75, meet + vec(0.05, -0.04, 0.0)),
                (1.0, rest_at["L"] + vec(0.04, 0.12, 0.16))]
    else:
        right = [(0.0, rest_at["R"]), (0.22, via), (0.42, wrist), (0.50, wrist), (0.64, over),
                 (0.80, out), (1.0, ready)]
        # The free hand gives a little the other way.
        left = [(0.0, rest_at["L"]), (0.45, rest_at["L"] + vec(0.03, 0.05, 0.08)),
                (1.0, rest_at["L"])]
    # Solve the arm only at the key points, then turn the joints between them:
    # no solver runs in between, so the elbow cannot flip.
    def keys(side, points, turned):
        out = []
        names = [f"DEF-upper_arm.{side}", f"DEF-forearm.{side}", f"DEF-hand.{side}"]
        for t, wrist_at in points:
            show_pose(free)
            reach(side, wrist_at, turned.get(t, Quaternion()))
            quats = [PB[n].matrix_basis.to_quaternion() for n in names]
            if out:
                for i, q in enumerate(quats):
                    if Vector(q).dot(out[-1][1][i]) < 0:
                        q.negate()
            out.append((t, [Vector(q) for q in quats]))
        return names, out

    turned = {t: turn for t, w in right if w is wrist}
    arms = {"R": keys("R", right, turned)}
    if left:
        arms["L"] = keys("L", left, {})
    frames = round(seconds * FPS)
    for f in range(frames + 1):
        u = f / frames
        v = 1.0 - u if stow else u
        show_pose(free)
        look = ramp(0.1, 0.4, v) * ramp(0.75, 0.5, v)
        # The chest turns to the reaching hand and dips, the eyes follow it, then
        # the body opens the other way as the weapon comes through.
        through = ramp(0.5, 0.68, v) * ramp(1.0, 0.8, v)
        turn_by = (-16.0 if where != "hip" else -10.0) * look + 9.0 * through
        for name, share in (("DEF-spine.001", 0.35), ("DEF-spine.002", 0.35),
                            ("DEF-spine.003", 0.45), ("DEF-neck", 0.1), ("DEF-head", 0.25)):
            place(name, yaw_matrix(turn_by * share) @ PB[name].matrix.to_3x3())
        nod = Matrix.Rotation(math.radians(7.0 * look), 3, "X")
        for name in ("DEF-spine.002", "DEF-head"):
            place(name, nod @ PB[name].matrix.to_3x3())
        for names, track in arms.values():
            for i, name in enumerate(names):
                q = Quaternion(path([(t, quats[i]) for t, quats in track], v))
                PB[name].matrix_basis = q.normalized().to_matrix().to_4x4()
        update()
        grasp("R", ramp(0.32, 0.46, v) * (ramp(0.86, 0.72, v) if to_left else 1.0))
        if left:
            grasp("L", ramp(0.64, 0.78, v))
        update()
        yield


# Read from a reference video by tools/mocap/video_keys.py: arms and elbows from
# each shoulder in arm lengths, chest and head turns in degrees.
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "wren_draw_back.json")) as ref:
    DRAW_REF = json.load(ref)
HILT_UP = 0.56  # a blade rides hilt up: its grip, along the back axis
# (clip time, video frame): the hand is on the hilt at 0.45 drawing, 0.55 stowing.
DRAW_WARP = [(0.0, 0), (0.36, 20), (0.45, 30), (0.75, 46), (1.0, 54)]
STOW_WARP = [(0.0, 66), (0.3, 83), (0.55, 95), (0.7, 104), (1.0, 118)]


# The pole, two hands in the video, ends carried in one: the clip leaves the
# reference before the guard it settles into.
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "wren_draw_pole.json")) as ref:
    POLE_REF = json.load(ref)
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "wren_draw_bow.json")) as ref:
    BOW_REF = json.load(ref)
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "wren_draw_hip.json")) as ref:
    HIP_REF = json.load(ref)
VIDEO = {
    # reference, grip along the back axis, weapon tip along (+) or against (-) it,
    # warps, whether the clip ends on the armed guard
    "blade": (DRAW_REF, HILT_UP, -1.0, DRAW_WARP, STOW_WARP, True),
    "pole": (POLE_REF, HAFT_REACH, 1.0,
             [(0.0, 0), (0.36, 14), (0.45, 24), (0.62, 40), (0.8, 52), (1.0, 60)],
             [(0.0, 60), (0.2, 52), (0.38, 40), (0.55, 24), (0.64, 14), (1.0, 0)],
             False),
    # Over the shoulder by the upper limb, then both hands meet in front. The
    # reference holds there, so the stow is the draw read backwards.
    "bow": (BOW_REF, HAFT_REACH, 1.0,
            [(0.0, 0), (0.36, 22), (0.45, 30), (0.6, 40), (0.75, 56), (0.88, 70), (1.0, 88)],
            [(0.0, 88), (0.25, 56), (0.4, 40), (0.55, 30), (0.7, 22), (1.0, 0)],
            False),
    # The sling off the right hip and up, into the whirl that follows.
    "hip": (HIP_REF, 0.0, 1.0, [(0.0, 0), (0.45, 17), (1.0, 30)],
            [(0.0, 30), (0.55, 17), (1.0, 0)], False),
}


def video_at(track, frame):
    """A track of the reference at a video frame: a vector, or a plain angle."""
    i = min(int(frame), len(track) - 2)
    a, b = Vector(track[i] + [0.0] * (3 - len(track[i]))), Vector(track[i + 1] + [0.0] * (3 - len(track[i + 1])))
    at = a.lerp(b, frame - i)
    return at if len(track[i]) > 1 else at.x


def video_frame(warp, u):
    for (t0, a), (t1, b) in zip(warp, warp[1:]):
        if u <= t1:
            return a + (b - a) * (u - t0) / (t1 - t0)
    return warp[-1][1]


def video_gesture(stow=False, seconds=1.1, kind="blade"):
    """Draw a blade from the back, or stow it, as the reference video does.

    The arms follow the video; around the change of hands the right wrist is
    pulled onto the real hilt of the stowed weapon."""
    ref, reach_up, tip, draw_warp, stow_warp, guarded = VIDEO[kind]
    free, armed = still_pose("stand", True), still_pose("stand", False)
    if not guarded:
        armed = free
    warp = stow_warp if stow else draw_warp
    grab = 0.55 if stow else 0.45
    lengths = {s: (B[f"DEF-upper_arm.{s}"].tail_local - B[f"DEF-upper_arm.{s}"].head_local).length
               + (B[f"DEF-hand.{s}"].head_local - B[f"DEF-forearm.{s}"].head_local).length
               for s in "RL"}
    hold = None  # the right hand's turn on the hilt, found at the grab

    def pose(u, turn_weight):
        frame = video_frame(warp, u)
        show_pose(free)
        chest = 1.5 * video_at(ref["chest_yaw"], frame)
        head = video_at(ref["head_yaw"], frame)
        for name in ("DEF-spine.001", "DEF-spine.002", "DEF-spine.003"):
            place(name, yaw_matrix(chest / 3) @ PB[name].matrix.to_3x3())
        for name, share in (("DEF-neck", 0.35), ("DEF-head", 0.65)):
            place(name, yaw_matrix(head * share) @ PB[name].matrix.to_3x3())
        delta = PB["DEF-spine.003"].matrix.to_3x3() @ B["DEF-spine.003"].matrix_local.to_3x3().inverted()
        near = ramp(grab - 0.3, grab - 0.04, u) * ramp(grab + 0.28, grab + 0.04, u)
        for side in "RL":
            names = [f"DEF-upper_arm.{side}", f"DEF-forearm.{side}", f"DEF-hand.{side}"]
            shoulder = PB[names[0]].head.copy()

            def seen(at):
                return shoulder + delta @ vec(*video_at(ref[f"wrist_{side}"], at)) * lengths[side]

            wrist = seen(frame)
            if side == "R":
                if kind == "hip":
                    grip = PB["DEF-hips"].matrix @ HIP_GRIP
                else:
                    grip = PB["DEF-spine.003"].matrix @ (BACK_GRIP + BACK_AXIS * reach_up)
                hilt = grip + (shoulder - grip).normalized() * 0.06
                wrist += (hilt - seen(video_frame(warp, grab))) * near
            if side == "R" and kind == "blade":
                # Out past the shoulder while the hilt is high, so the fist never
                # covers her face on the way out, or back.
                after = grab - u if stow else u - grab
                clear = ramp(-0.04, 0.09, after) * ramp(0.42, 0.2, after)
                wrist += delta @ vec(-0.2, 0.05, -0.02) * clear
            if (wrist - shoulder).length < 0.18:
                wrist = shoulder + (wrist - shoulder).normalized() * 0.18
            hint = delta @ vec(*video_at(ref[f"elbow_{side}"], frame))
            for _ in range(3):
                solve_limb(*names, wrist, hint, vec(0.0, 0.0, -1.0))
            rest = B[names[1]].matrix_local.to_3x3().inverted() @ B[names[2]].matrix_local.to_3x3()
            turn = Quaternion()
            if side == "R" and hold is not None:
                turn = Quaternion().slerp(hold, turn_weight)
            place(names[2], turn.to_matrix() @ PB[names[1]].matrix.to_3x3() @ rest,
                  PB[names[1]].tail.copy())
            clamped_wrist(side)

    pose(grab, 0.0)
    axis = tip * (PB["DEF-spine.003"].matrix.to_3x3() @ BACK_AXIS).normalized()
    now = (PB["DEF-hand.R"].matrix.to_3x3() @ SOCKET_FORWARD).normalized()
    hold = Quaternion().slerp(now.rotation_difference(axis), 0.0 if kind == "hip" else 0.6)

    arm = [n for n in ORDER if n.endswith((".R", ".L"))
           and any(part in n for part in ("upper_arm", "forearm", "hand"))]
    frames = round(seconds * FPS)
    for f in range(frames + 1):
        u = f / frames
        pose(u, ramp(grab - 0.2, grab - 0.02, u) * ramp(grab + 0.3, grab + 0.05, u))
        # In and out of the standing poses, so the clip joins the idles.
        out_of = armed if stow else free
        into = free if stow else armed
        first = 1.0 - ramp(0.0, 0.16, u)
        last = ramp(0.76, 1.0, u)
        for n in arm:
            if n.endswith(".L") and into is armed:
                target, weight = free, max(first, last)
            else:
                target, weight = (out_of, first) if first > last else (into, last)
            if weight > 0.0:
                q = PB[n].matrix_basis.to_quaternion().slerp(target[n].to_quaternion(), weight)
                PB[n].matrix_basis = q.to_matrix().to_4x4()
        update()
        grasp("R", ramp(grab + 0.13, grab, u) if stow else ramp(grab - 0.1, grab, u))
        update()
        yield


FREE = True
for name, kind in GAITS.items():
    record(name.replace("Gait_", "Free_"), mocap_clip(kind), loop=True)
record("Free_Stand_Loop", mocap_clip("stand"), loop=True)
for name, kind in SHOTS.items():
    free_name = name.replace("Move_", "Free_")
    record(free_name, on_floor(kind) if name in GROUNDED else mocap_clip(kind, cyclic=False))
FREE = False
record("Draw_Back", video_gesture(seconds=1.1))
record("Stow_Back", video_gesture(stow=True, seconds=1.2))
record("Draw_Pole", video_gesture(seconds=1.3, kind="pole"))
record("Stow_Pole", video_gesture(stow=True, seconds=1.35, kind="pole"))
record("Draw_Bow", video_gesture(seconds=1.25, kind="bow"))
record("Stow_Bow", video_gesture(stow=True, seconds=1.3, kind="bow"))
record("Draw_Hip", video_gesture(seconds=0.55, kind="hip"))
record("Stow_Hip", video_gesture(stow=True, seconds=0.6, kind="hip"))

for name, action in sorted(body_actions.items()):
    record(name, cleaned(name, action))
for action in body_actions.values():
    bpy.data.actions.remove(action)
for clip, clip_keys in CLIPS.items():
    bake(clip, clip_keys)
for clip, clip_keys in {**wren_pole_keys.CLIPS, **wren_sling_keys.CLIPS, **wren_arms_keys.CLIPS}.items():
    record(clip, keyed_free(clip_keys))
# Posture pass over every clip but the gaits: the hand is turned back towards the
# line of the forearm and the knee stays over the foot. Only the frames past these
# limits change. Bows keep their hands: turning one would move the aim.
WRIST_LINE = 35.0
KNEE_IN = 0.035  # metres the knee may sit inside the hip-ankle line
AIMED = ("Bow", "Crossbow")
TWO_HANDED = ("Pole_", "Maul_")  # the left hand stays where it was on the shaft


def wrist_excess(side):
    hand = PB["DEF-hand." + side].head
    out = PB["DEF-f_middle.01." + side].head - hand
    return math.degrees((hand - PB["DEF-forearm." + side].head).angle(out)) - WRIST_LINE


def knee_turn(side):
    """Smallest turn of the leg about hip-ankle that keeps the knee over the foot."""
    start = PB["DEF-thigh." + side].head
    joint, tip = PB["DEF-shin." + side].head, PB["DEF-foot." + side].head
    hips = PB["DEF-hips"].matrix.to_3x3() @ B["DEF-hips"].matrix_local.to_3x3().inverted()
    axis = (tip - start).normalized()
    sign = 1.0 if side == "L" else -1.0

    def outward(degrees):
        knee = Matrix.Rotation(math.radians(degrees), 3, axis) @ (joint - start)
        thigh, leg = hips.inverted() @ knee, hips.inverted() @ (tip - start)
        return (thigh - leg * (thigh.dot(leg) / leg.dot(leg))).x * sign

    if outward(0) >= -KNEE_IN:
        return 0.0
    turns = sorted(range(-32, 33, 4), key=abs)
    good = [t for t in turns if outward(t) >= -KNEE_IN]
    return float(good[0] if good else max(turns, key=outward))


def swivel(upper, lower, end, degrees):
    """Turn a whole limb about its root-to-tip line; the tip keeps its pose."""
    tip = PB[end].head.copy()
    held = PB[end].matrix.to_3x3()
    turn = Matrix.Rotation(math.radians(degrees), 3, (tip - PB[upper].head).normalized())
    for name in (upper, lower):
        basis = turn @ PB[name].matrix.to_3x3()
        place(name, basis, None if name == upper else PB[upper].tail.copy())
        update()
    place(end, held, PB[lower].tail.copy())
    update()


def move_wrist(side, target):
    """Carry the wrist to `target` by bending the elbow and turning the shoulder
    from the current pose, so neither bone picks up any new roll."""
    upper, fore = "DEF-upper_arm." + side, "DEF-forearm." + side
    start, joint = PB[upper].head.copy(), PB[fore].head.copy()
    tip = PB["DEF-hand." + side].head.copy()
    a, b = (joint - start).length, (tip - joint).length
    reach = max(min((target - start).length, (a + b) * 0.999), abs(a - b) * 1.001)
    inner = math.acos(max(min((a * a + b * b - reach * reach) / (2 * a * b), 1.0), -1.0))
    now = (start - joint).angle(tip - joint)
    axis = (start - joint).cross(tip - joint).normalized()
    opened = Matrix.Rotation(inner - now, 3, axis)
    reached = joint + opened @ (tip - joint)
    turn = (reached - start).rotation_difference(target - start).to_matrix()
    forearm = turn @ opened @ PB[fore].matrix.to_3x3()
    place(upper, turn @ PB[upper].matrix.to_3x3())
    update()
    place(fore, forearm, PB[upper].tail.copy())
    update()


def follow_shaft(held, last, first):
    """Put the left hand back on the shaft at `held`, rolled round it as far as its
    wrist likes (a fist can sit at any angle round a haft). Returns that roll."""
    parts = ["DEF-upper_arm.L", "DEF-forearm.L", "DEF-hand.L"]
    knuckle = held @ (B[parts[2]].matrix_local.inverted() @ B["DEF-f_middle.01.L"].head_local)
    palm = (held.translation + knuckle) * 0.5
    right = (PB["DEF-hand.R"].head + PB["DEF-f_middle.01.R"].head) * 0.5
    shaft = (palm - right).normalized()
    elbow = PB[parts[1]].head.copy()

    before = {n: PB[n].matrix_basis.copy() for n in parts}
    rest = B[parts[1]].matrix_local.to_3x3().inverted() @ B[parts[2]].matrix_local.to_3x3()

    def pose(degrees):
        for n in parts:
            PB[n].matrix_basis = before[n]
        update()
        turn = Matrix.Rotation(math.radians(degrees), 3, shaft)
        wrist = palm + turn @ (held.translation - palm)
        move_wrist("L", wrist)
        place(parts[2], turn @ held.to_3x3(), PB[parts[1]].tail.copy())
        update()

    def cost(degrees):
        pose(degrees)
        fore, hand = PB[parts[1]].matrix.to_3x3(), PB[parts[2]].matrix.to_3x3()
        q = (rest.inverted() @ fore.inverted() @ hand).to_quaternion()
        twist = abs(math.degrees(math.remainder(2.0 * math.atan2(q.y, q.w), 2 * math.pi)))
        return (max(wrist_excess("L"), 0.0) + max(twist - 42.0, 0.0)
                + 0.03 * abs(degrees) + 0.2 * abs(degrees - last))

    best = min(range(-180, 181, 10), key=cost)
    if not first:
        best = last + max(min(best - last, 14.0), -14.0)
    pose(best)
    return best


def eased(values):
    """Spread each correction over its neighbours so nothing snaps into place."""
    n = len(values)
    wide = [max(values[max(i - 3, 0):i + 4], key=abs) for i in range(n)]
    for _ in range(2):
        wide = [sum(wide[max(i - 2, 0):i + 3]) / len(wide[max(i - 2, 0):i + 3]) for i in range(n)]
    return wide


def tidy(action):
    scene = bpy.context.scene
    rig.animation_data.action = action
    rig.animation_data.action_slot = action.slots[0]
    frames = range(int(action.frame_range[0]), int(action.frame_range[1]) + 1)
    poses, turns = [], []
    for f in frames:
        scene.frame_set(f)
        poses.append({n: PB[n].matrix_basis.copy() for n in ORDER})
    rig.animation_data.action = None

    def show(posed):
        for n in ORDER:
            PB[n].matrix_basis = posed[n]
        update()

    for posed in poses:
        show(posed)
        turns.append([(max(wrist_excess(side), 0.0), 0.0 if action.name == "Bow" else knee_turn(side))
                      for side in "LR"])
    aimed = action.name.startswith(AIMED)
    hands = [eased([t[i][0] for t in turns]) for i in range(2)]
    legs = [eased([t[i][1] for t in turns]) for i in range(2)]
    changed = []
    spun = 0.0
    for k, posed in enumerate(poses):
        show(posed)
        names = []
        grip = None
        if action.name.startswith(TWO_HANDED):
            grip = PB["DEF-hand.R"].matrix.inverted() @ PB["DEF-hand.L"].matrix
        for i, side in enumerate("RL"):
            i = 1 - i  # the weapon hand first, the other follows it
            if side == "L" and grip is not None:
                if wrist_excess("L") > 0.0 or "DEF-hand.R" in names or abs(spun) > 1.0:
                    held = PB["DEF-hand.R"].matrix @ grip
                    parts = ["DEF-upper_arm.L", "DEF-forearm.L", "DEF-hand.L"]
                    spun = follow_shaft(held, spun, k == 0)
                    names += parts
            if abs(legs[i][k]) > 0.5:
                parts = [f"DEF-{b}.{side}" for b in ("thigh", "shin", "foot")]
                swivel(*parts, legs[i][k])
                names += parts
            if hands[i][k] > 0.5 and not aimed and not (side == "L" and grip is not None):
                hand = PB["DEF-hand." + side]
                out = PB["DEF-f_middle.01." + side].head - hand.head
                turn = out.rotation_difference(hand.head - PB["DEF-forearm." + side].head)
                part = min(hands[i][k] / max(math.degrees(turn.angle), 1.0), 1.0)
                place(hand.name, Quaternion().slerp(turn, part).to_matrix() @ hand.matrix.to_3x3())
                update()
                names.append(hand.name)
        changed.append({n: (PB[n].matrix_basis.to_quaternion(), PB[n].matrix_basis.to_translation())
                        for n in set(names)})
    touched = set().union(*changed)
    if not touched:
        return
    rig.animation_data.action = action
    rig.animation_data.action_slot = action.slots[0]
    for n in touched:
        previous = None
        for k, f in enumerate(frames):
            q, at = changed[k].get(n) or (poses[k][n].to_quaternion(), poses[k][n].to_translation())
            if previous is not None and previous.dot(q) < 0:
                q.negate()
            previous = q.copy()
            PB[n].rotation_quaternion, PB[n].location = q, at
            PB[n].keyframe_insert("rotation_quaternion", frame=f)
            PB[n].keyframe_insert("location", frame=f)
    rig.animation_data.action = None


for action in sorted(bpy.data.actions, key=lambda a: a.name):
    if not action.name.startswith(("Gait_", "Free_Walk", "Free_Jog", "Free_Sprint")):
        tidy(action)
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
