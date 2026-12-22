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

import math
import sys

import bpy
from bpy_extras import anim_utils
from mathutils import Matrix, Vector

SRC, OUT = sys.argv[-2], sys.argv[-1]
FPS = 60
GRIP_ALONG = 0.042  # wrist to the middle of the grip, along the hand bone
GRIP_PALM = 0.028  # and toward the palm (player.tscn PoleSocket)
# Where the closed thumb goes, right hand's space (-x is the palm side).
THUMB_MID = Vector((-0.052, 0.058, 0.036))
THUMB_TIP = Vector((-0.056, 0.078, 0.018))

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


def hand_frame(tip, fingers):
    """Hand basis: Z (thumb side) along the blade, Y toward the fingers."""
    z = tip.normalized()
    y = fingers - z * fingers.dot(z)
    if y.length < 1e-3:
        y = vec(0, 0, 1) - z * vec(0, 0, 1).dot(z)
    y.normalize()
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
        turn = Matrix.Rotation(math.radians((70.0, 80.0, 55.0)[joint] * close), 3, axis.normalized())
        place(name, turn @ bone)
    if close < 1.0:
        return
    # The thumb wraps over the handle onto the first two fingers: aim its two
    # outer joints at points given in the hand's space.
    wrist = PB[hand].matrix
    for name, point in (("DEF-thumb.02", THUMB_MID), ("DEF-thumb.03", THUMB_TIP)):
        target = wrist @ Vector((point.x * sign, point.y, point.z))
        aim_bone(f"{name}.{side}", target - PB[f"{name}.{side}"].head)


# --- Poses ---------------------------------------------------------------------------
GUARD = dict(
    hip=(0.00, -0.110, 0.00),
    yaw=22.0,
    twist=4.0,
    lean=6.0,
    rh=(-0.17, -0.04, 0.30),
    blade=(0.18, 0.50, 0.85),
    lh=(0.30, -0.10, 0.20),
    rf=(-0.16, 0.09, 0.25),
    lf=(0.20, 0.09, -0.21),
    rfy=-8.0,
    lfy=38.0,
)


def pose(base=GUARD, **changes):
    out = dict(base)
    out.update(changes)
    return out


# Cut 1: from high on the right, down across to the left, stepping in.
C1_WIND = pose(
    hip=(-0.04, -0.105, -0.08), yaw=-14.0, twist=-28.0, lean=-4.0,
    rh=(-0.34, 0.36, -0.08), blade=(-0.25, 0.60, -0.76), lh=(0.20, 0.08, 0.38),
    lf=(0.19, 0.15, -0.03), lfy=20.0,
)
C1_TOP = pose(
    C1_WIND, hip=(-0.02, -0.115, 0.00), yaw=-6.0, twist=-18.0, lean=2.0,
    rh=(-0.28, 0.40, 0.16), blade=(-0.30, 0.90, 0.30), lf=(0.19, 0.13, 0.18),
)
C1_HIT = pose(
    hip=(0.02, -0.175, 0.16), yaw=18.0, twist=16.0, lean=16.0,
    rh=(-0.02, 0.02, 0.46), blade=(0.25, -0.05, 0.97), lh=(0.34, -0.02, -0.06),
    lf=(0.20, 0.09, 0.38), rf=(-0.17, 0.09, 0.07), lfy=12.0, rfy=-30.0,
)
C1_THROUGH = pose(
    C1_HIT, hip=(0.04, -0.195, 0.18), yaw=34.0, twist=26.0, lean=20.0,
    rh=(0.24, -0.24, 0.28), blade=(0.85, -0.50, 0.12), lh=(0.30, -0.08, -0.22),
)
C1_REST = pose(
    C1_THROUGH, hip=(0.03, -0.155, 0.12), yaw=30.0, twist=20.0, lean=13.0,
    rh=(0.20, -0.20, 0.26), blade=(0.80, -0.35, 0.25),
)

# Cut 2: the backhand returns from low left to high right, right foot stepping.
C2_COIL = pose(
    C1_THROUGH, hip=(0.05, -0.195, 0.08), yaw=40.0, twist=30.0, lean=18.0,
    rh=(0.27, -0.16, 0.16), blade=(0.70, -0.15, -0.68), lh=(0.34, -0.14, -0.04),
    lf=(0.19, 0.09, 0.18), rf=(-0.17, 0.14, 0.18), rfy=-10.0,
)
C2_HIT = pose(
    hip=(-0.02, -0.145, 0.14), yaw=0.0, twist=-6.0, lean=10.0,
    rh=(-0.06, 0.04, 0.47), blade=(-0.10, 0.12, 0.99), lh=(0.36, -0.10, -0.08),
    rf=(-0.17, 0.09, 0.47), lf=(0.20, 0.09, -0.03), rfy=0.0, lfy=40.0,
)
C2_SWING = pose(
    C2_HIT, hip=(0.01, -0.165, 0.11), yaw=20.0, twist=12.0, lean=14.0,
    rh=(0.20, -0.04, 0.40), blade=(0.92, 0.0, 0.40), lh=(0.36, -0.12, -0.06),
    rf=(-0.17, 0.14, 0.30), lf=(0.20, 0.09, 0.08), rfy=-4.0,
)
C2_THROUGH = pose(
    C2_HIT, hip=(-0.05, -0.155, 0.16), yaw=-24.0, twist=-28.0, lean=6.0,
    rh=(-0.45, 0.12, 0.18), blade=(-0.95, 0.24, -0.18), lh=(0.32, -0.04, 0.24),
)
C2_REST = pose(
    C2_THROUGH, hip=(-0.04, -0.135, 0.10), yaw=-18.0, twist=-22.0, lean=4.0,
    rh=(-0.42, 0.14, 0.10), blade=(-0.82, 0.42, -0.38),
)

# Cut 3: both heels drive an overhead cut into a deep lunge.
C3_LIFT = pose(
    hip=(-0.01, -0.030, -0.04), yaw=-4.0, twist=-12.0, lean=-10.0,
    rh=(-0.14, 0.52, -0.06), blade=(0.0, 0.42, -0.91), lh=(0.22, 0.20, 0.34),
    rf=(-0.17, 0.18, 0.22), lf=(0.20, 0.09, -0.20), rfy=-6.0,
)
C3_TOP = pose(
    C3_LIFT, hip=(-0.01, -0.020, 0.10), lean=-2.0,
    rh=(-0.12, 0.52, 0.16), blade=(0.02, 0.98, 0.18), rf=(-0.18, 0.20, 0.47),
)
C3_HIT = pose(
    hip=(0.00, -0.245, 0.30), yaw=10.0, twist=4.0, lean=24.0,
    rh=(-0.08, -0.02, 0.50), blade=(0.04, -0.22, 0.97), lh=(0.38, 0.04, -0.24),
    rf=(-0.18, 0.09, 0.70), lf=(0.23, 0.09, -0.25), rfy=-4.0, lfy=55.0,
)
C3_DEEP = pose(
    C3_HIT, hip=(0.00, -0.275, 0.32), lean=30.0,
    rh=(-0.08, -0.18, 0.46), blade=(0.04, -0.62, 0.78),
)

# Back step: a low hop that keeps the blade between Wren and the enemy.
B_PUSH = pose(
    hip=(0.00, -0.205, 0.05), lean=16.0, rh=(-0.16, -0.06, 0.34), blade=(0.15, 0.40, 0.90),
    lh=(0.34, -0.06, 0.12),
)
B_AIR = pose(
    hip=(0.00, -0.040, -0.07), lean=10.0, yaw=16.0, rh=(-0.20, 0.02, 0.34),
    blade=(0.10, 0.55, 0.83), lh=(0.40, 0.04, 0.02),
    rf=(-0.17, 0.17, 0.33), lf=(0.22, 0.15, -0.18),
)
B_LAND = pose(
    hip=(0.00, -0.225, -0.02), lean=18.0, rh=(-0.17, -0.10, 0.30), blade=(0.18, 0.46, 0.87),
    lh=(0.34, -0.12, 0.16),
)


def breathe(a):
    return pose(
        hip=(0.0, -0.11 - 0.014 * a, 0.0), lean=6.0 + 1.5 * a,
        rh=(-0.17, -0.04 - 0.012 * a, 0.30), blade=(0.18, 0.50 - 0.04 * a, 0.85),
        lh=(0.30, -0.10 - 0.016 * a, 0.20),
    )


# name: [(seconds, pose)], times matched to windup / active / recovery.
CLIPS = {
    "Blade_Guard_Loop": [(0.0, GUARD), (0.5, breathe(0.5)), (1.0, breathe(1.0)),
                         (1.5, breathe(0.5)), (2.0, GUARD)],
    "Blade_Cut1": [(0.0, GUARD), (0.085, C1_WIND), (0.13, C1_TOP), (0.18, C1_HIT),
                   (0.245, C1_THROUGH), (0.32, C1_REST), (0.44, GUARD)],
    "Blade_Cut2": [(0.0, C1_REST), (0.065, C2_COIL), (0.115, C2_SWING), (0.155, C2_HIT), (0.225, C2_THROUGH),
                   (0.31, C2_REST), (0.44, GUARD)],
    "Blade_Cut3": [(0.0, C2_REST), (0.08, C3_LIFT), (0.13, C3_TOP), (0.185, C3_HIT),
                   (0.25, C3_DEEP), (0.33, C3_DEEP), (0.46, GUARD)],
    "Dodge_Back": [(0.0, GUARD), (0.05, B_PUSH), (0.14, B_AIR), (0.22, B_LAND), (0.34, GUARD)],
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


def apply(p, memory):
    """Pose the rig; `memory` carries the wrist's last heading through a clip."""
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
    reach = (grip - shoulder).normalized()
    last = memory.get("fingers", reach + vec(0.0, -0.25, 0.0))
    frame = hand_frame(tip, reach + last * 0.6)
    wrist = grip - frame.col[1] * GRIP_ALONG + frame.col[0] * GRIP_PALM
    solve_limb("DEF-upper_arm.R", "DEF-forearm.R", "DEF-hand.R", wrist, vec(-0.8, -0.7, -0.4), vec(0.0, 0.0, -1.0))
    forearm = PB["DEF-forearm.R"].matrix.to_3x3().col[1]
    frame = hand_frame(tip, forearm + memory.get("fingers", forearm) * 0.6)
    memory["fingers"] = frame.col[1].copy()
    place("DEF-hand.R", frame, PB["DEF-forearm.R"].tail.copy())
    fist("R")
    # Free left hand, for balance.
    solve_limb("DEF-upper_arm.L", "DEF-forearm.L", "DEF-hand.L", chest + vec(*p["lh"]),
               vec(0.35, -1.0, -0.35), vec(0.0, 0.0, -1.0))
    fist("L", 0.3)


def bake(name, keys):
    frames = round(keys[-1][0] * FPS)
    channels = list(keys[0][1])
    data = {n: [] for n in ORDER}
    previous = {}
    memory = {}
    for f in range(frames + 1):
        t = keys[-1][0] * f / frames
        apply({c: spline(keys, c, t) for c in channels}, memory)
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
