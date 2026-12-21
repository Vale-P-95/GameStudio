"""Author Wren's weapon-family clips (idle grip and attacks) on top of a base clip.
Usage: blender -b char_wren_v01.blend --python wren_weapon_clips.py -- <out.blend>

Each clip is a list of key poses. A pose places the hands in the chest's frame
(x = Wren's left, y = up, z = forward, origin at DEF-spine.003, axes upright and
turned by the pose's twist, metres) and says
where the weapon tip points. Arms are solved with two-bone IK and the hand bone
is aimed so its +Z (thumb side of the fist) runs along the weapon, matching the
grip socket in Godot (weapon -Z on bone +Z, see player.tscn PoleSocket). Legs,
hips and head come from the base clip; the spine adds the pose's twist and lean.
Fingers close into a fist on any hand that holds something.

Clips ending in _Loop loop in Godot (the importer strips the suffix).
Set WREN_CLIPS_ONLY=Sling_Aim,Sling_Throw to rebuild only the clips with those prefixes."""
import bpy, sys, math, os
from mathutils import Matrix, Vector, Quaternion
from bpy_extras import anim_utils

out = sys.argv[-1]
rig = bpy.data.objects['Rig']
sc = bpy.context.scene
FPS = sc.render.fps
GRIP = 0.07          # wrist to fist centre, along the fingers (bone +Y)
ELBOW_R = Vector((-0.7, -1.0, -0.35))   # elbow hint, chest frame
ELBOW_L = Vector((0.7, -1.0, -0.35))


def P(r=None, rdir=None, l=None, ldir=None, twist=0.0, lean=0.0, lshaft=None, rfing=None, lfing=None):
    """A key pose. lshaft: put the left fist this far along the right-hand weapon."""
    return dict(r=r, rdir=rdir, l=l, ldir=ldir, twist=twist, lean=lean, lshaft=lshaft,
                rfing=rfing, lfing=lfing)


def V(*a):
    return Vector(a).normalized() if len(a) == 3 else Vector(a)


# --- Clip table -------------------------------------------------------------------
# (name, base clip, frames, [(frame, pose)...], loop)
POLE_READY = P(r=(-0.14, -0.2, 0.1), rdir=V(0.25, 0.55, 0.8), lshaft=0.42, twist=12)
BLADE_READY = P(r=(-0.24, -0.12, 0.22), rdir=V(0.15, 0.45, 1.0), twist=10)
TWIN_READY = P(r=(-0.14, -0.08, 0.26), rdir=V(0.0, 0.6, 1.0), l=(0.14, -0.1, 0.22), ldir=V(0.0, 0.6, 1.0))
MAUL_READY = P(r=(-0.12, -0.02, 0.14), rdir=V(-0.25, 0.55, -0.8), lshaft=0.16, twist=15)
FLAIL_READY = P(r=(-0.12, -0.2, 0.18), rdir=V(-0.2, 0.75, 0.6), lshaft=0.18, twist=10)
HOOK_READY = P(r=(-0.2, -0.15, 0.15), rdir=V(0.1, 0.7, 0.7), l=(0.16, -0.22, 0.12), ldir=V(0.0, -0.4, 1.0), twist=15)
SLING_READY = P(r=(-0.24, -0.38, 0.05), rdir=V(0.0, -1.0, 0.25), twist=5)
XBOW_READY = P(r=(-0.12, -0.18, 0.22), rdir=V(0.0, 0.1, 1.0), lshaft=0.26, twist=10)

SLING_LEFT = dict(l=(0.16, 0.16, 0.44), ldir=V(0.0, 0.2, 1.0))   # left arm points at the target


def sling_spin(frames, revs, centre=(-0.1, 0.56, 0.0), radius=0.07, twist=18, lean=0.0, phase=0.0):
    """Keys for a sling whirled flat above the head: the right fist circles the centre and the
    cord (hand +Z) points outward, so the pouch sweeps a wide circle. One key per frame."""
    keys = []
    for f in range(frames + 1):
        a = phase + 2.0 * math.pi * revs * f / frames
        out = Vector((math.cos(a), 0.12, math.sin(a))).normalized()
        c = Vector(centre)
        keys.append((f, P(r=(c.x + radius * math.cos(a), c.y, c.z + radius * math.sin(a)), rdir=out,
                          rfing=(0.0, -1.0, 0.0), twist=twist, lean=lean, **SLING_LEFT)))
    return keys


def sling_throw():
    """From the Sling_Aim_Loop first frame: three frames of faster, wider whirl (back, right
    side moving forward), release in front at frame 4, follow-through, back to SLING_READY."""
    keys = []
    for f, a, rad in ((0, 0.0, 0.07), (1, -1.6, 0.11), (2, -3.0, 0.17), (3, -4.1, 0.22)):
        out = Vector((math.cos(a), 0.12, math.sin(a))).normalized()
        keys.append((f, P(r=(-0.1 + rad * math.cos(a), 0.56 - 0.04 * f, rad * math.sin(a)), rdir=out,
                          rfing=(0.0, -1.0, 0.0), twist=18 + 6 * f, **SLING_LEFT)))
    keys += [
        (4, P(r=(-0.12, 0.36, 0.36), rdir=V(0.0, 0.35, 1.0), l=(0.2, -0.05, 0.2), ldir=V(0.0, -0.4, 1.0), twist=-12, lean=8)),
        (7, P(r=(-0.02, -0.08, 0.36), rdir=V(0.1, -0.6, 0.8), l=(0.2, -0.2, 0.08), ldir=V(0.0, -0.6, 1.0), twist=-20, lean=12)),
        (11, SLING_READY)]
    return keys


CLIPS = [
    ('Pole_Idle_Loop', 'Sword_Idle', 40, [(0, POLE_READY)], True),
    ('Pole_Thrust', 'Sword_Idle', 18, [
        (0, POLE_READY),
        (6, P(r=(-0.2, -0.12, -0.1), rdir=V(0.1, 0.12, 1.0), lshaft=0.38, twist=25)),
        (9, P(r=(-0.04, -0.04, 0.34), rdir=V(0.04, 0.04, 1.0), lshaft=0.42, twist=-12, lean=12)),
        (18, POLE_READY)], False),
    ('Pole_Spin', 'Sword_Idle', 22, [
        (0, POLE_READY),
        (7, P(r=(-0.26, 0.0, 0.08), rdir=V(-1.0, 0.1, 0.25), lshaft=0.38, twist=45)),
        (12, P(r=(0.02, 0.0, 0.3), rdir=V(1.0, 0.1, 0.45), lshaft=0.38, twist=-45, lean=6)),
        (22, POLE_READY)], False),
    ('Pole_Slam', 'Sword_Idle', 24, [
        (0, POLE_READY),
        (9, P(r=(-0.06, 0.34, -0.02), rdir=V(0.0, 0.9, -0.45), lshaft=0.36, twist=10, lean=-8)),
        (13, P(r=(-0.03, -0.12, 0.32), rdir=V(0.0, -0.35, 1.0), lshaft=0.4, twist=-5, lean=18)),
        (24, POLE_READY)], False),
    ('Blade_Idle_Loop', 'Sword_Idle', 40, [(0, BLADE_READY)], True),
    ('Blade_Attack', 'Sword_Idle', 16, [
        (0, BLADE_READY),
        (5, P(r=(-0.3, 0.24, -0.04), rdir=V(-0.3, 0.8, -0.35), twist=30, lean=-4)),
        (8, P(r=(0.06, -0.16, 0.34), rdir=V(0.65, -0.4, 0.65), twist=-28, lean=10)),
        (16, BLADE_READY)], False),
    ('Twin_Idle_Loop', 'Sword_Idle', 40, [(0, TWIN_READY)], True),
    ('Twin_Attack', 'Sword_Idle', 14, [
        (0, TWIN_READY),
        (3, P(r=(-0.06, 0.02, 0.44), rdir=V(0.0, 0.15, 1.0), l=(0.18, -0.12, 0.04), ldir=V(0.0, 0.7, 0.7), twist=-18, lean=6)),
        (7, P(r=(-0.18, -0.12, 0.06), rdir=V(0.0, 0.7, 0.7), l=(0.06, 0.02, 0.44), ldir=V(0.0, 0.15, 1.0), twist=18, lean=6)),
        (14, TWIN_READY)], False),
    ('Maul_Idle_Loop', 'Sword_Idle', 40, [(0, MAUL_READY)], True),
    ('Maul_Attack', 'Sword_Idle', 28, [
        (0, MAUL_READY),
        (12, P(r=(-0.04, 0.32, -0.08), rdir=V(0.0, 0.55, -0.85), lshaft=0.16, twist=8, lean=-10)),
        (16, P(r=(0.0, -0.3, 0.36), rdir=V(0.0, -0.65, 0.75), lshaft=0.16, twist=-4, lean=24)),
        (28, MAUL_READY)], False),
    ('Flail_Idle_Loop', 'Sword_Idle', 40, [(0, FLAIL_READY)], True),
    ('Flail_Attack', 'Sword_Idle', 24, [
        (0, FLAIL_READY),
        (9, P(r=(-0.26, 0.06, 0.02), rdir=V(-0.9, 0.35, -0.3), lshaft=0.18, twist=50)),
        (14, P(r=(0.04, 0.02, 0.3), rdir=V(0.9, 0.2, 0.45), lshaft=0.18, twist=-50, lean=8)),
        (24, FLAIL_READY)], False),
    ('Hook_Idle_Loop', 'Sword_Idle', 40, [(0, HOOK_READY)], True),
    ('Hook_Attack', 'Sword_Idle', 22, [
        (0, HOOK_READY),
        (7, P(r=(-0.24, 0.3, -0.18), rdir=V(0.0, 0.75, -0.65), l=(0.2, 0.05, 0.3), ldir=V(0.0, 0.3, 1.0), twist=30, lean=-6)),
        (10, P(r=(-0.08, 0.12, 0.44), rdir=V(0.0, 0.05, 1.0), l=(0.18, -0.2, 0.05), ldir=V(0.0, -0.3, 1.0), twist=-20, lean=14)),
        (15, P(r=(-0.18, -0.05, 0.05), rdir=V(0.1, 0.4, 1.0), l=(0.16, -0.2, 0.12), ldir=V(0.0, -0.4, 1.0), twist=10)),
        (22, HOOK_READY)], False),
    ('Sling_Idle_Loop', 'Idle_Loop', 60, [(0, SLING_READY)], True),
    # Aim: two turns a second over the head. 24 frames = the Walk_Loop cycle, so the
    # walking version keeps step and whirl in phase (Godot plays it on the upper body).
    ('Sling_Aim_Loop', 'Idle_Loop', 24, sling_spin(24, -2), True),
    ('Sling_Aim_Walk_Loop', 'Walk_Loop', 24, sling_spin(24, -2), True),
    # Throw (0.46 s): the whirl carries on and widens for a quarter turn, the pouch is
    # released in front at frame 4 (0.17 s), then follow-through and back to the idle grip.
    ('Sling_Throw', 'Idle_Loop', 11, sling_throw(), False),
    ('Crossbow_Idle_Loop', 'Sword_Idle', 40, [(0, XBOW_READY)], True),
    ('Crossbow_Aim_Loop', 'Sword_Idle', 40, [(0, P(r=(-0.15, 0.1, 0.24), rdir=V(0.0, 0.0, 1.0), lshaft=0.3, twist=12))], True),
    ('Crossbow_Shoot', 'Sword_Idle', 18, [
        (0, P(r=(-0.15, 0.1, 0.24), rdir=V(0.0, 0.0, 1.0), lshaft=0.3, twist=12)),
        (2, P(r=(-0.15, 0.12, 0.18), rdir=V(0.0, 0.18, 1.0), lshaft=0.3, twist=12, lean=-6)),
        (8, P(r=(-0.15, 0.1, 0.24), rdir=V(0.0, 0.0, 1.0), lshaft=0.3, twist=12)),
        (18, XBOW_READY)], False),
]

# --- Helpers ------------------------------------------------------------------------
B = rig.data.bones
PB = rig.pose.bones
ORDER = [b.name for b in B]
for pb in PB:
    pb.rotation_mode = 'QUATERNION'
FINGERS = {s: [n for n in ORDER if n.endswith('.' + s) and ('f_' in n or 'thumb' in n)] for s in 'RL'}


def ease(t):
    return t * t * (3.0 - 2.0 * t)


def lerp_pose(a, b, t):
    """Blend two poses; directions slerp through normalized lerp."""
    t = ease(t)
    out = {}
    for k in ('twist', 'lean'):
        out[k] = a[k] * (1 - t) + b[k] * t
    for k in ('r', 'l', 'rdir', 'ldir'):
        if a[k] is None or b[k] is None:
            out[k] = b[k] if t > 0.5 else a[k]
            if a[k] is not None and b[k] is None and k in ('l', 'ldir'):
                out[k] = None
            continue
        va, vb = Vector(a[k]), Vector(b[k])
        v = va.lerp(vb, t)
        out[k] = v.normalized() if k.endswith('dir') else v
    for k in ('rfing', 'lfing'):
        out[k] = b[k] if t > 0.5 else a[k]
    for k in ('lshaft',):
        if a[k] is not None and b[k] is not None:
            out[k] = a[k] * (1 - t) + b[k] * t
        else:
            out[k] = b[k] if t > 0.5 else a[k]
    return out


def pose_at(keys, f):
    for (f0, p0), (f1, p1) in zip(keys, keys[1:]):
        if f0 <= f <= f1:
            return lerp_pose(p0, p1, (f - f0) / max(f1 - f0, 1))
    return lerp_pose(keys[-1][1], keys[-1][1], 0.0)


def update():
    bpy.context.view_layer.update()


def aim_bone(name, direction):
    """Rotate bone `name` (armature space) so its Y axis points along `direction`."""
    pb = PB[name]
    m = pb.matrix.copy()
    y = m.to_3x3().col[1].normalized()
    q = y.rotation_difference(direction.normalized())
    r = q.to_matrix() @ m.to_3x3()
    nm = r.to_4x4(); nm.translation = m.translation
    pb.matrix = nm
    update()


def solve_arm(side, wrist, hint):
    up, fo, ha = f'DEF-upper_arm.{side}', f'DEF-forearm.{side}', f'DEF-hand.{side}'
    s = PB[up].head.copy()
    l1 = (B[up].tail_local - B[up].head_local).length
    l2 = (B[ha].head_local - B[fo].head_local).length
    d = wrist - s
    dist = min(d.length, (l1 + l2) * 0.999)
    dn = d.normalized()
    # Elbow in the plane of reach and hint, by the law of cosines.
    a = (l1 * l1 - l2 * l2 + dist * dist) / (2 * dist)
    h = math.sqrt(max(l1 * l1 - a * a, 0.0))
    side_v = (hint - dn * hint.dot(dn)).normalized()
    elbow = s + dn * a + side_v * h
    aim_bone(up, elbow - s)
    aim_bone(fo, (s + dn * dist) - PB[fo].head)


def set_hand(side, grip, tip_dir, fingers_hint):
    ha = f'DEF-hand.{side}'
    z = tip_dir.normalized()
    y = fingers_hint - z * fingers_hint.dot(z)
    if y.length < 1e-3:
        y = Vector((0, -1, 0)) - z * z[1] * -1
    y.normalize()
    x = y.cross(z).normalized()
    m = Matrix((x, y, z)).transposed().to_4x4()
    m.translation = PB[f'DEF-forearm.{side}'].tail.copy()
    PB[ha].matrix = m
    update()


CURL = {}


def find_curl_sign(side):
    """Curl direction around each finger's X so tips move towards the palm."""
    palm = Vector((1, 0, 0)) if side == 'R' else Vector((-1, 0, 0))
    signs = {}
    for n in FINGERS[side]:
        pb = PB[n]
        pb.rotation_quaternion = (1, 0, 0, 0); update()
        t0 = pb.tail.copy()
        pb.rotation_quaternion = Quaternion(Vector((1, 0, 0)), 0.5); update()
        t1 = pb.tail.copy()
        pb.rotation_quaternion = (1, 0, 0, 0); update()
        signs[n] = 1.0 if (t1 - t0).dot(palm) > 0 else -1.0
    return signs


def fist(side, amount):
    for n in FINGERS[side]:
        ang = (0.55 if 'thumb' in n else 1.25) * amount * CURL[side][n]
        if '.01.' in n and 'thumb' not in n:
            ang *= 0.8
        PB[n].rotation_quaternion = Quaternion(Vector((1, 0, 0)), ang)


def chest_frame():
    return PB['DEF-spine.003'].matrix.copy()


def apply_spine(twist, lean):
    """Spread twist (yaw, degrees) and lean (pitch forward) over three spine bones."""
    for n in ('DEF-spine.001', 'DEF-spine.002', 'DEF-spine.003'):
        pb = PB[n]
        m = pb.matrix.copy()
        r = Matrix.Rotation(math.radians(twist / 3.0), 3, 'Z') @ Matrix.Rotation(math.radians(-lean / 3.0), 3, 'X')
        nm = (r @ m.to_3x3()).to_4x4(); nm.translation = m.translation
        pb.matrix = nm
        update()


def bake_clip(name, base, frames, keys, loop):
    base_act = bpy.data.actions[base]
    rig.animation_data_create()
    b0, b1 = base_act.frame_range
    blen = int(b1 - b0)
    data = {n: {'loc': [], 'rot': []} for n in ORDER}
    prevq = {}
    for f in range(frames + 1):
        rig.animation_data.action = base_act
        if base_act.slots:
            rig.animation_data.action_slot = base_act.slots[0]
        bf = b0 + (f % blen if loop or f < blen else blen)
        sc.frame_set(int(bf))
        update()
        # Freeze the base pose into the pose bones, then edit on top of it.
        mats = {n: PB[n].matrix_basis.copy() for n in ORDER}
        rig.animation_data.action = None
        for n in ORDER:
            PB[n].matrix_basis = mats[n]
        update()
        p = pose_at(keys, f)
        # The base stance may turn the chest (Sword_Idle stands side-on): bring the
        # chest to face forward plus the pose's twist, and pose the hands in a frame
        # that has the chest's position but the body's upright, forward axes.
        fwd = chest_frame().to_3x3().col[2]
        base_yaw = math.degrees(math.atan2(fwd.x, -fwd.y))
        apply_spine(p['twist'] - base_yaw, p['lean'])
        C3 = Matrix.Rotation(math.radians(p['twist']), 3, 'Z') @ Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))
        C = C3.to_4x4(); C.translation = chest_frame().translation

        def world(v):
            return C @ Vector(v)

        down_hint = C3 @ Vector((0, -1, 0))
        if p['r'] is not None:
            grip = world(p['r'])
            tip = (C3 @ p['rdir']).normalized()
            fh = C3 @ Vector(p['rfing']) if p['rfing'] else down_hint
            y = (fh - tip * fh.dot(tip)).normalized() if (fh - tip * fh.dot(tip)).length > 1e-3 else (C3 @ Vector((0, 0, 1)))
            wrist = grip - y * GRIP
            solve_arm('R', wrist, C3 @ ELBOW_R)
            set_hand('R', grip, tip, fh if (fh - tip * fh.dot(tip)).length > 1e-3 else C3 @ Vector((0, 0, 1)))
            fist('R', 1.0)
        lgrip = ltip = None
        if p['lshaft'] is not None and p['r'] is not None:
            ltip = (C3 @ p['rdir']).normalized()
            lgrip = world(p['r']) + ltip * p['lshaft']
        elif p['l'] is not None:
            lgrip = world(p['l'])
            ltip = (C3 @ p['ldir']).normalized()
        if lgrip is not None:
            fh = C3 @ Vector(p['lfing']) if p['lfing'] else down_hint
            if (fh - ltip * fh.dot(ltip)).length < 1e-3:
                fh = C3 @ Vector((0, 0, 1))
            y = (fh - ltip * fh.dot(ltip)).normalized()
            solve_arm('L', lgrip - y * GRIP, C3 @ ELBOW_L)
            set_hand('L', lgrip, ltip, fh)
            fist('L', 1.0)
        update()
        for n in ORDER:
            pb = PB[n]
            q = pb.rotation_quaternion.copy()
            if n in prevq and prevq[n].dot(q) < 0:
                q.negate()
            prevq[n] = q
            data[n]['rot'].append((f, q))
            data[n]['loc'].append((f, pb.location.copy()))
    act = bpy.data.actions.get(name)
    if act:
        bpy.data.actions.remove(act)
    act = bpy.data.actions.new(name)
    slot = act.slots.new(id_type='OBJECT', name='Rig')
    cb = anim_utils.action_ensure_channelbag_for_slot(act, slot)
    for n in ORDER:
        for prop, size, key in (('location', 3, 'loc'), ('rotation_quaternion', 4, 'rot')):
            for i in range(size):
                fc = cb.fcurves.new(f'pose.bones["{n}"].{prop}', index=i, group_name=n)
                fc.keyframe_points.add(len(data[n][key]))
                co = []
                for (f, v) in data[n][key]:
                    co += [f, v[i]]
                fc.keyframe_points.foreach_set('co', co)
                fc.update()
    act.use_fake_user = True
    return act


rig.animation_data_create()
rig.animation_data.action = None
for pb in PB:
    pb.matrix_basis = Matrix.Identity(4)
update()
CURL['R'] = find_curl_sign('R')
CURL['L'] = find_curl_sign('L')
made = []
ONLY = [x for x in os.environ.get('WREN_CLIPS_ONLY', '').split(',') if x]
for name, base, frames, keys, loop in CLIPS:
    if ONLY and not any(name.startswith(o) for o in ONLY):
        continue
    keys = [(f, dict(p, r=Vector(p['r']) if p['r'] else None, l=Vector(p['l']) if p['l'] else None)) for f, p in keys]
    bake_clip(name, base, frames, keys, loop)
    made.append(name)
rig.animation_data.action = None
for pb in PB:
    pb.matrix_basis = Matrix.Identity(4)
bpy.ops.wm.save_as_mainfile(filepath=out)
print('RESULT', {'ok': True, 'clips': made})
