"""Put the retargeted Higgsfield clips into Wren's model and build Sprint_Start.
Usage: blender -b --python wren_clips_assemble.py -- <char_wren_v01.glb> <out.blend> <clip.blend>...
Each clip .blend comes from wren_meshy_retarget.py and holds one action; an action with the same
name already in the model (Walk_Loop, Roll...) is replaced. Sprint_Start (0.3 s) blends the first
frame of Idle_Loop into Sprint_Loop and ends exactly on Sprint_Loop's first frame, so the loop
can follow without a seam. Then run wren_weapon_clips.py (WREN_CLIPS_ONLY=Sling_Aim,Sling_Throw)
on <out.blend>, and export with wren_clips_export.py."""
import bpy, sys
from mathutils import Quaternion, Vector
from bpy_extras import anim_utils
argv = sys.argv[sys.argv.index('--') + 1:]
wren, out, libs = argv[0], argv[1], argv[2:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=wren)
rig = bpy.data.objects['Rig']
sc = bpy.context.scene
replaced = []
for lib in libs:
    with bpy.data.libraries.load(lib) as (src, dst):
        names = list(src.actions)
    for n in names:
        old = bpy.data.actions.get(n)
        if old:
            old.name = n + '__old'; replaced.append(n)
    with bpy.data.libraries.load(lib) as (src, dst):
        dst.actions = names
for a in list(bpy.data.actions):
    if a.name.endswith('__old'): bpy.data.actions.remove(a)
for a in bpy.data.actions: a.use_fake_user = True
ORDER = [b.name for b in rig.data.bones]
def sample(act, f):
    rig.animation_data_create(); rig.animation_data.action = act; rig.animation_data.action_slot = act.slots[0]
    sc.frame_set(int(f // 1), subframe=f % 1)
    return {n: (rig.pose.bones[n].location.copy(), rig.pose.bones[n].rotation_quaternion.copy()) for n in ORDER}
def smooth(t): return t * t * (3 - 2 * t)
idle, sprint = bpy.data.actions['Idle_Loop'], bpy.data.actions['Sprint_Loop']
P = sprint.frame_range[1] - sprint.frame_range[0]
N = 7                                   # 0.29 s at 24 fps, ends on Sprint_Loop frame 0
phase = P - N
I0 = sample(idle, idle.frame_range[0])
frames = []
for f in range(N + 1):
    S = sample(sprint, sprint.frame_range[0] + (phase + f) % P if f < N else sprint.frame_range[0])
    w = smooth(f / N) ** 0.8
    fr = {}
    for n in ORDER:
        (l0, q0), (l1, q1) = I0[n], S[n]
        if q0.dot(q1) < 0: q1 = -q1
        fr[n] = (l0.lerp(l1, w), q0.slerp(q1, w))
    frames.append(fr)
act = bpy.data.actions.new('Sprint_Start')
slot = act.slots.new(id_type='OBJECT', name='Rig')
cb = anim_utils.action_ensure_channelbag_for_slot(act, slot)
for n in ORDER:
    for prop, size, idx in (('location', 3, 0), ('rotation_quaternion', 4, 1)):
        for c in range(size):
            fc = cb.fcurves.new(f'pose.bones["{n}"].{prop}', index=c, group_name=n)
            fc.keyframe_points.add(len(frames))
            co = []
            for f, fr in enumerate(frames): co += [f, fr[n][idx][c]]
            fc.keyframe_points.foreach_set('co', co); fc.update()
act.use_fake_user = True
rig.animation_data.action = None
for pb in rig.pose.bones: pb.matrix_basis.identity()
print('RESULT', {'replaced': replaced, 'actions': len(bpy.data.actions)})
bpy.ops.wm.save_as_mainfile(filepath=out)
