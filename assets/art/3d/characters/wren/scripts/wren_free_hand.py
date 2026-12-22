"""Free one hand in a retargeted Wren clip: blend the arm chain toward a reference frame.

Some library attacks hold the weapon with both hands (axe, greatsword). Wren holds the
blade in the right hand and keeps the left palm free, so during the window where the
left hand reaches for the grip we slerp the left arm's local rotations toward the pose
they have at a reference frame. Local rotations follow the chest, so the arm stays out
to the side for balance while the torso turns.

Usage:
  blender -b --python wren_free_hand.py -- <in.blend> <out.blend> ACTION \
      --window F0 F1 --ease N --ref F [--side L]
"""
import argparse
import sys

import bpy

argv = sys.argv[sys.argv.index('--') + 1:]
ap = argparse.ArgumentParser()
ap.add_argument('inp')
ap.add_argument('out')
ap.add_argument('action')
ap.add_argument('--window', type=int, nargs=2, required=True)
ap.add_argument('--ease', type=int, default=4)
ap.add_argument('--ref', type=int, required=True)
ap.add_argument('--side', default='L')
a = ap.parse_args(argv)

bpy.ops.wm.open_mainfile(filepath=a.inp)
act = bpy.data.actions[a.action]
cb = act.layers[0].strips[0].channelbag(act.slots[0])
bones = [f'DEF-{n}.{a.side}' for n in ('shoulder', 'upper_arm', 'forearm', 'hand')]


def weight(f):
    f0, f1 = a.window
    if f < f0 - a.ease or f > f1 + a.ease:
        return 0.0
    if f < f0:
        t = (f - (f0 - a.ease)) / a.ease
    elif f > f1:
        t = ((f1 + a.ease) - f) / a.ease
    else:
        return 1.0
    return t * t * (3 - 2 * t)


from mathutils import Quaternion  # noqa: E402

changed = 0
for b in bones:
    path = f'pose.bones["{b}"].rotation_quaternion'
    fcs = [cb.fcurves.find(path, index=i) for i in range(4)]
    if any(fc is None for fc in fcs):
        continue
    ref = Quaternion([fc.evaluate(a.ref) for fc in fcs])
    frames = sorted({round(k.co.x) for k in fcs[0].keyframe_points})
    for fr in frames:
        w = weight(fr)
        if w <= 0:
            continue
        q = Quaternion([fc.evaluate(fr) for fc in fcs])
        if q.dot(ref) < 0:
            q.negate()
        r = q.slerp(ref, w)
        for i, fc in enumerate(fcs):
            for k in fc.keyframe_points:
                if round(k.co.x) == fr:
                    k.co.y = r[i]
                    k.handle_left.y = k.handle_right.y = r[i]
        changed += 1
    for fc in fcs:
        fc.update()

act.use_fake_user = True
bpy.ops.wm.save_as_mainfile(filepath=a.out)
print('RESULT', {'action': a.action, 'keys_changed': changed, 'bones': bones})
