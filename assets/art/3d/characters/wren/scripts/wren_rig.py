"""Fit the UAL mannequin skeleton (CC0) to the Wren mesh and skin it.
Usage: blender -b wren_dec_uv.blend --python wren_rig.py -- <mannequin.glb> <out.blend>
Keeps the mannequin's bone names so its 46 clips can be retargeted (wren_retarget.py)."""
import bpy, sys, mathutils
from mathutils import Vector, Matrix
manq_glb, out = sys.argv[-2], sys.argv[-1]
wren = bpy.data.objects['wren']
mw = wren.matrix_world
verts = [mw @ v.co for v in wren.data.vertices]

def slice_y(x, z, r=0.04, mode='mid'):
    ys = [v.y for v in verts if abs(v.x - x) < r and abs(v.z - z) < r]
    if not ys: return 0.0
    return (min(ys) + max(ys)) / 2 if mode == 'mid' else min(ys)

# --- landmarks in metres, +X = character's left (mesh faces -Y) ---------------------------------
L = {  # name: (head(x,z), tail(x,z))
 'DEF-hips': ((0, .74), (0, .82)), 'DEF-spine.001': ((0, .84), (0, .97)),
 'DEF-spine.002': ((0, .97), (0, 1.12)), 'DEF-spine.003': ((0, 1.12), (0, 1.32)),
 'DEF-neck': ((0, 1.33), (0, 1.42)), 'DEF-head': ((0, 1.42), (0, 1.62)),
 'DEF-shoulder.L': ((.02, 1.30), (.15, 1.31)), 'DEF-upper_arm.L': ((.16, 1.30), (.32, 1.07)),
 'DEF-forearm.L': ((.32, 1.07), (.385, .875)), 'DEF-hand.L': ((.385, .875), (.40, .825)),
 'DEF-thigh.L': ((.09, .72), (.09, .40)), 'DEF-shin.L': ((.09, .40), (.09, .09)),
}
HAND_SCALE = 0.8

bpy.ops.import_scene.gltf(filepath=manq_glb)
for o in list(bpy.data.objects):
    if o.name.startswith('Icosphere'): bpy.data.objects.remove(o)
arm = bpy.data.objects['Rig']; manq = bpy.data.objects['Mannequin']
arm.data.pose_position = 'REST'
for o in (arm, manq): o.animation_data_clear() if o is manq else None

bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='EDIT')
eb = arm.data.edit_bones
src = {b.name: (b.head.copy(), b.tail.copy(), b.matrix.copy()) for b in eb}

def put(name, h, t):
    b = eb[name]; b.head = h; b.tail = t

for name, (h, t) in L.items():
    for side in ('L', 'R') if name.endswith('.L') else (None,):
        n = name if side != 'R' else name[:-2] + '.R'
        sx = -1 if side == 'R' else 1
        hx, hz = h; tx, tz = t
        dy_h = src[n][0].y; dy_t = src[n][1].y        # keep mannequin's small fore/aft offsets
        yh = slice_y(sx * hx, hz) + (dy_h - src['DEF-spine.002'][0].y if hx == 0 else 0)
        yt = slice_y(sx * tx, tz) + (dy_t - src['DEF-spine.002'][0].y if tx == 0 else 0)
        if n.startswith('DEF-shoulder'):
            yh = slice_y(sx * hx, hz) + dy_h - src['DEF-spine.003'][0].y
            yt = slice_y(sx * tx, tz) + dy_t - src['DEF-spine.003'][0].y
        put(n, Vector((sx * hx, yh, hz)), Vector((sx * tx, yt, tz)))

# feet: ankle at shin tail, toe base and tip from the boot's front
for side, sx in (('L', 1), ('R', -1)):
    ank = eb[f'DEF-shin.{side}'].tail
    boot = [v for v in verts if v.z < .06 and abs(v.x - sx * .09) < .07]
    ytip = min(v.y for v in boot)
    eb[f'DEF-foot.{side}'].head = ank
    eb[f'DEF-foot.{side}'].tail = Vector((ank.x, ytip + .07, .03))
    eb[f'DEF-toe.{side}'].head = eb[f'DEF-foot.{side}'].tail
    eb[f'DEF-toe.{side}'].tail = Vector((ank.x, ytip + .005, .03))

# fingers: rigid move with the hand plus a uniform scale
for side in ('L', 'R'):
    h = eb[f'DEF-hand.{side}']
    s_h, s_t, s_m = src[h.name]
    S = Matrix.Diagonal((HAND_SCALE,) * 3).to_4x4()
    # rotation aligning source hand to new hand, keeping the source roll as far as possible
    q = (s_t - s_h).rotation_difference(h.tail - h.head)
    X = Matrix.Translation(h.head) @ q.to_matrix().to_4x4() @ S @ Matrix.Translation(-s_h)
    h.tail = h.head + (h.tail - h.head).normalized() * (s_t - s_h).length * HAND_SCALE
    for b in eb:
        if b.name.startswith(('DEF-f_', 'DEF-thumb')) and b.name.endswith(side):
            b.head = X @ src[b.name][0]; b.tail = X @ src[b.name][1]
            b.roll = 0; b.align_roll(X.to_3x3() @ src[b.name][2].to_3x3().col[2])
# keep source rolls everywhere else
for b in eb:
    if not b.name.startswith(('DEF-f_', 'DEF-thumb')):
        b.align_roll(src[b.name][2].to_3x3().col[2])
bpy.ops.object.mode_set(mode='OBJECT')
arm.data.pose_position = 'POSE'

# --- skin: bone heat on the Wren mesh, mannequin mesh removed ----------------------------------
bpy.data.objects.remove(manq)
for o in bpy.context.view_layer.objects: o.select_set(False)
wren.select_set(True); arm.select_set(True); bpy.context.view_layer.objects.active = arm
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
bpy.context.view_layer.objects.active = wren
for o in bpy.context.view_layer.objects: o.select_set(o is wren)
bpy.ops.object.mode_set(mode='WEIGHT_PAINT')
bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL', limit=4)
bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL', lock_active=False)
bpy.ops.object.mode_set(mode='OBJECT')
groups = {g.index: g.name for g in wren.vertex_groups}
unw = sum(1 for v in wren.data.vertices if not any(g.weight > 0 for g in v.groups))
print('RESULT', {'ok': True, 'groups': len(groups), 'unweighted_verts': unw, 'verts': len(wren.data.vertices)})
bpy.ops.wm.save_as_mainfile(filepath=out)
