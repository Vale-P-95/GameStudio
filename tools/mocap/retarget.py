"""SOMA motion from GEM-X (extract.py npz) onto Wren's DEF-* rig.

python retarget.py <clips glb> <motion.npz> <out dir> <prefix>
Writes <prefix>_full (whole take, with travel) and the in-place game phases as actions,
exports skeleton + clips to <out dir>/<prefix>.glb and prints a RESULT line with the
phase frames and the foot slide measured on the retargeted skeleton.
"""

import sys

import bpy
import numpy as np
from bpy_extras import anim_utils
from mathutils import Matrix, Quaternion, Vector

WREN, NPZ, OUT, PREFIX = sys.argv[-4:]
FPS = 30
d = np.load(NPZ)
names = [str(n) for n in d["names"]]
J = {n: i for i, n in enumerate(names[1:])}  # joints arrays have no Root
TI = {n: i for i, n in enumerate(names)}     # transforms arrays do
T = len(d["cam_P"])

# cv camera (x right, y down, z away) -> Blender Z-up, then turn the runner to face -Y like Wren.
B_CV = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)
# SOMA model space (Y up, faces +Z) -> Blender
B_Y = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)

# heading: where the pelvis faces on average (more reliable than the travelled distance)
_rh = d["rest_T"][TI["Hips"], :3, :3]
_face = np.array([B_CV @ d["cam_T"][f, TI["Hips"], :3, :3] @ np.linalg.pinv(B_Y @ _rh) @ (0, -1, 0)
                  for f in range(T)]).mean(0)
heading = np.arctan2(_face[0], -_face[1])
c, s = np.cos(-heading), np.sin(-heading)
TURN = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
CAM = TURN @ B_CV
P = d["cam_P"] @ CAM.T
rest_P = d["rest_P"] @ B_Y.T
rot = lambda M: M[..., :3, :3]
rest_R = B_Y @ rot(d["rest_T"])
R = CAM @ rot(d["cam_T"])
# orthonormalise (the transforms may carry scale)
for A in (rest_R, R):
    u, _, vt = np.linalg.svd(A)
    A[...] = u @ vt

MAP = {"Hips": "DEF-hips", "Spine1": "DEF-spine.001", "Spine2": "DEF-spine.002", "Chest": "DEF-spine.003",
       "Neck1": "DEF-neck", "Head": "DEF-head"}
CHILD = {}
for S, t in (("Left", "L"), ("Right", "R")):
    MAP.update({S + "Shoulder": "DEF-shoulder." + t, S + "Arm": "DEF-upper_arm." + t,
                S + "ForeArm": "DEF-forearm." + t, S + "Hand": "DEF-hand." + t,
                S + "Leg": "DEF-thigh." + t, S + "Shin": "DEF-shin." + t,
                S + "Foot": "DEF-foot." + t, S + "ToeBase": "DEF-toe." + t})
    CHILD.update({S + "Arm": S + "ForeArm", S + "ForeArm": S + "Hand", S + "Hand": S + "HandMiddle1",
                  S + "Leg": S + "Shin", S + "Shin": S + "Foot"})

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.render.fps = FPS
bpy.ops.import_scene.gltf(filepath=WREN)
rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
bones = rig.data.bones
order = [b.name for b in bones]
par = {n: (bones[n].parent.name if bones[n].parent else None) for n in order}
rest_m = {n: bones[n].matrix_local.copy() for n in order}
rel = {n: (rest_m[par[n]].inverted() @ rest_m[n]) if par[n] else rest_m[n] for n in order}
for pb in rig.pose.bones:
    pb.rotation_mode = "QUATERNION"

# relaxed finger pose taken from the current idle clip
fingers = {}
idle = next((a for a in bpy.data.actions if a.name.startswith("Idle")), None)
if idle:
    rig.animation_data_create()
    rig.animation_data.action = idle
    if idle.slots:
        rig.animation_data.action_slot = idle.slots[0]
    bpy.context.scene.frame_set(int(idle.frame_range[0]))
    for n in order:
        if "f_" in n or "thumb" in n or "palm" in n:
            fingers[n] = rig.pose.bones[n].rotation_quaternion.copy()
    rig.animation_data.action = None
for a in list(bpy.data.actions):
    bpy.data.actions.remove(a)

head = lambda n: np.array(rest_m[n].translation)


def leg_len(pts):
    return np.linalg.norm(pts[0] - pts[1]) + np.linalg.norm(pts[1] - pts[2])


K = leg_len([head("DEF-thigh.L"), head("DEF-shin.L"), head("DEF-foot.L")]) / leg_len(
    [rest_P[J["LeftLeg"]], rest_P[J["LeftShin"]], rest_P[J["LeftFoot"]]])

# align Wren's A-pose limb directions onto SOMA's rest directions
ALIGN = {}
for src, dst in MAP.items():
    M = Matrix.Identity(3)
    if src in CHILD:
        sdir = Vector(rest_P[J[CHILD[src]]] - rest_P[J[src]]).normalized()
        wdir = (rest_m[dst].to_3x3() @ Vector((0, 1, 0))).normalized()
        M = wdir.rotation_difference(sdir).to_matrix()
    ALIGN[src] = M

Q = {}  # per source joint: world quaternion of the Wren bone over time
for src, dst in MAP.items():
    out, prev = [], None
    for f in range(T):
        D = Matrix((R[f, TI[src]] @ rest_R[TI[src]].T).tolist())
        q = (D @ ALIGN[src] @ rest_m[dst].to_3x3().normalized()).to_quaternion()
        if prev and prev.dot(q) < 0:
            q.negate()
        out.append(q)
        prev = q
    Q[src] = np.array(out)


def smooth(a, sigma):
    r = int(3 * sigma)
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2)
    k /= k.sum()
    pad = np.concatenate([np.repeat(a[:1], r, 0), a, np.repeat(a[-1:], r, 0)])
    return np.stack([np.convolve(pad[:, i], k, "valid") for i in range(a.shape[1])], 1)


for src in Q:
    Q[src] = smooth(Q[src], 0.8)
    Q[src] /= np.linalg.norm(Q[src], axis=1, keepdims=True)

# ---- trajectory, ground and foot contacts -------------------------------------------------
sm = smooth(P.reshape(T, -1), 1.0).reshape(P.shape)
feet = {S: sm[:, J[S + "Foot"]] for S in ("Left", "Right")}
toes = {S: sm[:, J[S + "ToeBase"]] for S in ("Left", "Right")}
ankle_rest_s = rest_P[J["LeftFoot"], 2] - min(rest_P[J["LeftToeEnd"], 2], rest_P[J["LeftToeBase"], 2])
# Flight is read from the picture (lowest pixel of the performer against the floor line); the
# 3D height of a single camera drifts with depth, so the floor is re-measured at every contact.
bottom = d["boxes"][:, 3].astype(float)
floor_px = np.percentile(bottom, 90)
grounded = bottom > floor_px - 14
toe_z = np.stack([toes["Left"][:, 2], toes["Right"][:, 2]], 1)
mid, lows = [], []
f = 0
while f < T:
    if not grounded[f]:
        f += 1
        continue
    g = f
    while g + 1 < T and grounded[g + 1] and g - f < 8:
        g += 1
    mid.append((f + g) / 2)
    lows.append(np.percentile(toe_z[f:g + 1].min(1), 25))
    f = g + 1
floor = np.interp(np.arange(T), mid, lows)
sm = sm.copy()
sm[:, :, 2] -= floor[:, None]
feet = {S: sm[:, J[S + "Foot"]] for S in ("Left", "Right")}
toes = {S: sm[:, J[S + "ToeBase"]] for S in ("Left", "Right")}
contact = {}
for S in feet:
    speed = np.r_[0, np.linalg.norm(np.diff(toes[S], axis=0), axis=1)] * FPS
    on = grounded & (speed < 1.5) & (toes[S][:, 2] < 0.09)
    for f in range(1, T - 1):  # drop one-frame flickers
        if on[f - 1] == on[f + 1] != on[f]:
            on[f] = on[f - 1]
    contact[S] = on
ground = 0.0

hips = sm[:, J["Hips"]].copy()
side = smooth(hips[:, :1], 6.0)[:, 0]  # depth wobble of a single camera: keep the path straight
shift = np.zeros((T, 3))
shift[:, 0] = -side
shift[:, 2] = -ground

ankle_w = head("DEF-foot.L")[2]
thigh_rest_w = head("DEF-thigh.L")[2]
hips_rest_w = head("DEF-hips")[2]


def to_wren(p_world, origin_y):
    """SOMA world point (already shifted to the ground) -> Wren scale."""
    return np.array([p_world[0] * K, (p_world[1] - origin_y) * K, p_world[2] * K])


y0 = hips[0, 1]
H = np.array([to_wren(hips[f] + shift[f], y0) for f in range(T)])
# ankle targets share the ground: SOMA's ankle height maps to Wren's ankle height
A = {}
for S in feet:
    A[S] = np.array([to_wren(sm[f, J[S + "Foot"]] + shift[f], y0) for f in range(T)])
    A[S][:, 2] += ankle_w - ankle_rest_s * K
H[:, 2] += ankle_w - ankle_rest_s * K


def spans(mask):
    out, f = [], 0
    while f < len(mask):
        if mask[f]:
            g = f
            while g + 1 < len(mask) and mask[g + 1]:
                g += 1
            out.append((f, g))
            f = g + 1
        else:
            f += 1
    return out


for S in A:  # plant the feet: one position for the whole contact, blended in and out
    raw = A[S].copy()
    for a, b in spans(contact[S]):
        if b - a < 2:
            continue
        pin = np.median(raw[a:b + 1], axis=0)
        pin[2] = max(pin[2], ankle_w) if pin[2] < ankle_w + 0.05 else pin[2]
        for f in range(max(0, a - 3), min(T, b + 4)):
            w = 1.0 if a <= f <= b else 1.0 - (a - f if f < a else f - b) / 4.0
            A[S][f] = raw[f] * (1 - w) + pin * w
    A[S][:, 2] = np.maximum(A[S][:, 2], ankle_w * 0.9)

airborne = ~grounded
air = max(spans(airborne), key=lambda s_: s_[1] - s_[0])
takeoff, landing = max(air[0] - 1, 0), min(air[1] + 1, T - 1)


# ---- pose building --------------------------------------------------------------------------
def pose_frame(f, hips_pos, ankles):
    """World matrices of every bone for source frame f, with legs solved to the ankle targets."""
    M = {}
    for n in order:
        p = par[n]
        src = next((k for k, v in MAP.items() if v == n), None)
        base = M[p] @ rel[n] if p else rest_m[n].copy()
        if src is None:
            M[n] = base @ fingers.get(n, Quaternion()).to_matrix().to_4x4()
            continue
        q = Quaternion(Q[src][f])
        pos = Vector(hips_pos) if n == "DEF-hips" else base.translation
        if src.endswith("Hand"):  # wrist: never bend more than a real one does
            neutral = base.to_quaternion()
            delta = neutral.rotation_difference(q)
            if delta.angle > np.radians(35):
                axis, ang = delta.to_axis_angle()
                ang = (ang + np.pi) % (2 * np.pi) - np.pi
                q = neutral @ (neutral.inverted() @ Quaternion(axis, np.clip(ang, -0.61, 0.61)) @ neutral)
        M[n] = Matrix.LocRotScale(pos, q, None)
        for S, side_ in (("Left", "L"), ("Right", "R")):
            if n == "DEF-thigh." + side_:
                M[n] = solve_thigh(M, n, side_, f, ankles[S], src)
            elif n == "DEF-shin." + side_:
                M[n] = solve_shin(M, n, side_, f, ankles[S])
    return M


L1 = {s_: np.linalg.norm(head("DEF-shin." + s_) - head("DEF-thigh." + s_)) for s_ in "LR"}
L2 = {s_: np.linalg.norm(head("DEF-foot." + s_) - head("DEF-shin." + s_)) for s_ in "LR"}


def aim(q, cur, want):
    return Vector(cur).normalized().rotation_difference(Vector(want).normalized()) @ q


def solve_thigh(M, n, side_, f, target, src):
    origin = (M[par[n]] @ rel[n]).translation
    q_thigh = Quaternion(Q[src][f])
    q_shin = Quaternion(Q[src.replace("Leg", "Shin")][f])
    knee_fk = q_thigh @ Vector((0, L1[side_], 0))
    end_fk = knee_fk + q_shin @ Vector((0, L2[side_], 0))
    to = Vector(target) - origin
    a, b = L1[side_], L2[side_]
    dist = min(max(to.length, abs(a - b) + 1e-4), (a + b) * 0.998)
    u = to.normalized()
    # keep the knee on the side the captured leg bends to
    pole = knee_fk - end_fk.normalized() * knee_fk.dot(end_fk.normalized())
    if pole.length < 0.03:
        pole = q_thigh @ Vector((0, 0, 1)) * 0.03 + Vector((0, -0.03, 0))
    pole = (pole - u * pole.dot(u)).normalized()
    cos_a = (a * a + dist * dist - b * b) / (2 * a * dist)
    knee = u * a * cos_a + pole * a * np.sqrt(max(0.0, 1 - cos_a * cos_a))
    return Matrix.LocRotScale(origin, aim(q_thigh, q_thigh @ Vector((0, 1, 0)), knee), None)


def solve_shin(M, n, side_, f, target):
    origin = (M[par[n]] @ rel[n]).translation
    q_shin = Quaternion(Q[("Left" if side_ == "L" else "Right") + "Shin"][f])
    return Matrix.LocRotScale(origin, aim(q_shin, q_shin @ Vector((0, 1, 0)), Vector(target) - origin), None)


def write(name, frames):
    """frames: list of dicts bone -> world matrix."""
    act = bpy.data.actions.new(name)
    slot = act.slots.new(id_type="OBJECT", name=rig.name)
    bag = anim_utils.action_ensure_channelbag_for_slot(act, slot)
    keys, prev = {n: [] for n in order}, {}
    for M in frames:
        for n in order:
            p = par[n]
            basis = (rel[n].inverted() @ M[p].inverted() @ M[n]) if p else (rest_m[n].inverted() @ M[n])
            loc, q, _ = basis.decompose()
            if n in prev and prev[n].dot(q) < 0:
                q.negate()
            prev[n] = q
            keys[n].append((loc, q))
    for n in order:
        for prop, size, idx in (("location", 3, 0), ("rotation_quaternion", 4, 1)):
            for i in range(size):
                fc = bag.fcurves.new(f'pose.bones["{n}"].{prop}', index=i, group_name=n)
                fc.keyframe_points.add(len(frames))
                co = []
                for k_, kv in enumerate(keys[n]):
                    co += [k_, kv[idx][i]]
                fc.keyframe_points.foreach_set("co", co)
                for kp in fc.keyframe_points:
                    kp.interpolation = "LINEAR"
                fc.update()
    act.use_fake_user = True
    return act


full = [pose_frame(f, H[f], {S: A[S][f] for S in A}) for f in range(T)]
write(PREFIX + "_full", full)

# game phases: the capsule moves Wren, so the hips stay over the origin and do not fly.
stand = hips_rest_w - 0.02


def in_place(f, hips_z=None):
    h = H[f].copy()
    ank = {S: A[S][f] - np.array([h[0], h[1], 0]) for S in A}
    h[0] = h[1] = 0.0
    if hips_z is not None:
        dz = hips_z - h[2]
        h[2] += dz
        for S in ank:
            ank[S] = ank[S] + np.array([0, 0, dz])
    return pose_frame(f, h, ank)


n_start = 8  # 0.25 s, the length the animator gives the jump one-shot
a0 = max(takeoff - 2, 0)
start = []
for i in range(n_start + 1):
    f = min(a0 + i, T - 1)
    w = min(max((f - takeoff) / max(1, a0 + n_start - takeoff), 0.0), 1.0)
    start.append(in_place(f, H[min(f, takeoff), 2] * (1 - w) + (stand + 0.03) * w))
write(PREFIX + "_Jump_Start", start)
# airborne loop: from the pose after take-off to the apex and back, closing on itself
mid0 = min(a0 + n_start, air[1])
mid1 = min(mid0 + 14, max(mid0 + 1, air[1] - 2))
ids = list(range(mid0, mid1 + 1)) + list(range(mid1 - 1, mid0, -1))
write(PREFIX + "_Jump_Loop", [in_place(f, stand + 0.03) for f in ids + [mid0]])
# absorb at captured speed, then drive up and out twice as fast: the game needs control back soon
ids = list(range(landing, min(landing + 9, T))) + [int(v) for v in np.linspace(landing + 10, min(landing + 27, T - 1), 13).round()]
land = [in_place(min(f, T - 1)) for f in ids]
write(PREFIX + "_Jump_Land", land)

# foot slide on the retargeted skeleton, during contact
slide = []
for S, s_ in (("Left", "L"), ("Right", "R")):
    for a, b in spans(contact[S]):
        for f in range(a + 1, b + 1):
            p0, p1 = full[f - 1]["DEF-foot." + s_].translation, full[f]["DEF-foot." + s_].translation
            slide.append((p1 - p0).length)
for pb in rig.pose.bones:
    pb.matrix_basis = Matrix.Identity(4)
for o in [o for o in bpy.data.objects if o.type == "MESH"]:
    bpy.data.objects.remove(o)
bpy.ops.export_scene.gltf(filepath=f"{OUT}/{PREFIX}.glb", export_format="GLB", export_animations=True,
                          export_animation_mode="ACTIONS", export_optimize_animation_size=False,
                          use_selection=False)
np.savez(f"{OUT}/{PREFIX}_info.npz", takeoff=takeoff, landing=landing, H=H, K=K,
         left=contact["Left"], right=contact["Right"])
print("RESULT", {"frames": T, "K": round(float(K), 3), "takeoff": int(takeoff), "landing": int(landing),
                 "slide_mm_mean": round(1000 * float(np.mean(slide)), 1) if slide else None,
                 "slide_mm_max": round(1000 * float(np.max(slide)), 1) if slide else None,
                 "travel_m": [round(float(v), 2) for v in H[-1] - H[0]]})
