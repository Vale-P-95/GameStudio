"""Retarget the 46 UAL mannequin clips onto Wren's fitted skeleton (same bone names).
Each target bone takes the source bone's world orientation, corrected by the rest-pose
alignment of the two bones; translations are scaled by the hip-height ratio.
Usage: blender -b wren_rigged.blend --python wren_retarget.py -- <mannequin.glb> <out.blend>"""
import bpy, sys
from mathutils import Matrix, Vector
from bpy_extras import anim_utils
manq_glb, out = sys.argv[-2], sys.argv[-1]
tgt = bpy.data.objects['Rig']
for a in list(bpy.data.actions): bpy.data.actions.remove(a)
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=manq_glb)
new = set(bpy.data.objects) - before
src = [o for o in new if o.type == 'ARMATURE'][0]
for o in new:
    if o.type == 'MESH': bpy.data.objects.remove(o)
src_actions = list(bpy.data.actions)
tb, sb = tgt.data.bones, src.data.bones
order = [b.name for b in tb]                      # parents come before children
Mt = {n: tb[n].matrix_local.copy() for n in order}
Ms = {n: sb[n].matrix_local.copy() for n in order}
par = {n: (tb[n].parent.name if tb[n].parent else None) for n in order}
corr = {}
for n in order:
    ds = (Ms[n].to_3x3() @ Vector((0, 1, 0))); dt = (Mt[n].to_3x3() @ Vector((0, 1, 0)))
    A = ds.rotation_difference(dt).to_matrix()
    corr[n] = Ms[n].to_3x3().inverted() @ A.inverted() @ Mt[n].to_3x3()
k = Mt['DEF-hips'].translation.z / Ms['DEF-hips'].translation.z
off_t = {n: (Mt[par[n]].inverted() @ Mt[n]).translation if par[n] else Mt[n].translation for n in order}
off_s = {n: (Ms[par[n]].inverted() @ Ms[n]).translation if par[n] else Ms[n].translation for n in order}
rel_t = {n: (Mt[par[n]].inverted() @ Mt[n]) if par[n] else Mt[n] for n in order}
for pb in tgt.pose.bones: pb.rotation_mode = 'QUATERNION'
sc = bpy.context.scene
src.animation_data_create(); tgt.animation_data_create()
done = []
for act in src_actions:
    name = act.name
    src.animation_data.action = act
    if act.slots: src.animation_data.action_slot = act.slots[0]
    f0, f1 = int(round(act.frame_range[0])), int(round(act.frame_range[1]))
    keys = {n: {'loc': [], 'rot': []} for n in order}
    prevq = {}
    for f in range(f0, f1 + 1):
        sc.frame_set(f)
        Ps = {n: src.pose.bones[n].matrix.copy() for n in order}
        Pt = {}
        for n in order:
            R = Ps[n].to_3x3().normalized() @ corr[n]
            p = par[n]
            if p:
                ds = Ps[n].translation - (Ps[p] @ off_s[n])
                pos = (Pt[p] @ off_t[n]) + ds * k
            else:
                pos = Ps[n].translation * k
            M = R.to_4x4(); M.translation = pos
            Pt[n] = M
            B = (rel_t[n].inverted() @ Pt[p].inverted() @ M) if p else (Mt[n].inverted() @ M)
            loc, q, _ = B.decompose()
            if n in prevq and prevq[n].dot(q) < 0: q.negate()
            prevq[n] = q
            keys[n]['loc'].append((f, loc)); keys[n]['rot'].append((f, q))
    new_act = bpy.data.actions.new('W_' + name)
    slot = new_act.slots.new(id_type='OBJECT', name='Rig')
    cb = anim_utils.action_ensure_channelbag_for_slot(new_act, slot)
    for n in order:
        for prop, size in (('location', 3), ('rotation_quaternion', 4)):
            data = keys[n]['loc' if prop == 'location' else 'rot']
            for i in range(size):
                fc = cb.fcurves.new(f'pose.bones["{n}"].{prop}', index=i, group_name=n)
                fc.keyframe_points.add(len(data))
                co = []
                for (f, v) in data: co += [f, v[i]]
                fc.keyframe_points.foreach_set('co', co)
                fc.update()
    new_act.use_fake_user = True
    done.append((name, f1 - f0 + 1))
src_name = src.data.name
bpy.data.objects.remove(src)
for a in src_actions: bpy.data.actions.remove(a)
for a in list(bpy.data.actions):
    if a.name.startswith('W_'): a.name = a.name[2:]
tgt.animation_data.action = bpy.data.actions.get('Idle_Loop')
if tgt.animation_data.action: tgt.animation_data.action_slot = tgt.animation_data.action.slots[0]
print('RESULT', {'ok': True, 'clips': len(done), 'frames': sum(d[1] for d in done), 'hip_ratio': round(k, 3)})
bpy.ops.wm.save_as_mainfile(filepath=out)
