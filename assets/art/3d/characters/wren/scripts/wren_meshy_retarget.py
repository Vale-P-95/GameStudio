"""Retarget a Meshy (Higgsfield 3d_rigging) clip onto Wren's DEF-* rig.
The Meshy rig is fitted by Higgsfield on Wren's own mesh in its A-pose rest, so both rests
describe the same body: each target bone takes the source bone's world rotation delta from rest.
Usage: blender -b --python meshy_retarget.py -- <wren.glb> <meshy.glb> <out.blend> NAME [options]
  --range T0 T1   seconds of the source to keep     --loop      find one clean cycle and close it
  --inplace       remove the net horizontal travel  --pin       lock the hips horizontally (code moves Wren)
  --yawfix        face forward at start and end     --mirror    swap left and right
  --reverse       play backwards                    --fingers CLIP  constant finger pose from a Wren clip
Prints RESULT with duration, travel (metres on Wren) and the reference speed for loops."""
import bpy, sys, math, argparse
from mathutils import Matrix, Vector, Quaternion
from bpy_extras import anim_utils
argv = sys.argv[sys.argv.index('--') + 1:]
ap = argparse.ArgumentParser()
for n in ('wren', 'meshy', 'out', 'name'): ap.add_argument(n)
for f in ('loop', 'wholeloop', 'inplace', 'pin', 'yawfix', 'alignmove', 'rm', 'mirror', 'reverse'): ap.add_argument('--' + f, action='store_true')
ap.add_argument('--range', type=float, nargs=2, default=None)
ap.add_argument('--fps', type=int, default=24)
ap.add_argument('--fingers', default='Idle_Loop')
ap.add_argument('--cycles', type=int, default=1)
a = ap.parse_args(argv)
MAP = {'Hips': 'DEF-hips', 'Spine02': 'DEF-spine.001', 'Spine01': 'DEF-spine.002', 'Spine': 'DEF-spine.003',
       'neck': 'DEF-neck', 'Head': 'DEF-head'}
for s, t in (('Left', 'L'), ('Right', 'R')):
    MAP.update({s + 'Shoulder': 'DEF-shoulder.' + t, s + 'Arm': 'DEF-upper_arm.' + t, s + 'ForeArm': 'DEF-forearm.' + t,
                s + 'Hand': 'DEF-hand.' + t, s + 'UpLeg': 'DEF-thigh.' + t, s + 'Leg': 'DEF-shin.' + t,
                s + 'Foot': 'DEF-foot.' + t, s + 'ToeBase': 'DEF-toe.' + t})
def other(n):
    return n.replace('Left', '#').replace('Right', 'Left').replace('#', 'Right')
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=a.wren)
tgt = bpy.data.objects['Rig']
fing_act = bpy.data.actions.get(a.fingers)
keep = set(bpy.data.actions)
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=a.meshy)
src = [o for o in set(bpy.data.objects) - before if o.type == 'ARMATURE'][0]
sact = [x for x in bpy.data.actions if x not in keep][0]
src.animation_data.action = sact
if sact.slots: src.animation_data.action_slot = sact.slots[0]
src_fps = sc.render.fps / sc.render.fps_base
tb = tgt.data.bones
order = [b.name for b in tb]
par = {n: (tb[n].parent.name if tb[n].parent else None) for n in order}
Mt = {n: tb[n].matrix_local.copy() for n in order}
rel_t = {n: (Mt[par[n]].inverted() @ Mt[n]) if par[n] else Mt[n] for n in order}
inv = {v: k for k, v in MAP.items()}
SW = src.matrix_world.copy()
Rs_rest = {s: (SW @ src.data.bones[s].matrix_local).to_3x3().normalized() for s in MAP}
hs_rest = (SW @ src.data.bones['Hips'].matrix_local).translation.copy()
foot_rest_s = (SW @ src.data.bones['LeftFoot'].matrix_local).translation.z
def _leg(M, a_, b_, c_):
    return (M(a_) - M(b_)).length + (M(b_) - M(c_)).length
_t = lambda n: Mt[n].translation
_s = lambda n: (SW @ src.data.bones[n].matrix_local).translation
k = _leg(_t, 'DEF-thigh.L', 'DEF-shin.L', 'DEF-foot.L') / _leg(_s, 'LeftUpLeg', 'LeftLeg', 'LeftFoot')
fing = {}
if fing_act:
    tgt.animation_data_create(); tgt.animation_data.action = fing_act
    tgt.animation_data.action_slot = fing_act.slots[0]
    sc.frame_set(int(fing_act.frame_range[0]))
    for n in order:
        if 'f_' in n or 'thumb' in n: fing[n] = tgt.pose.bones[n].rotation_quaternion.copy()
    tgt.animation_data.action = None
f0s, f1s = sact.frame_range
t0, t1 = (a.range if a.range else (f0s / src_fps, f1s / src_fps))
ts = []; t = t0
if a.wholeloop:
    nfr = max(2, round((t1 - t0) * a.fps)); ts = [t0 + (t1 - t0) * i / nfr for i in range(nfr)]
else:
    while t <= t1 + 1e-6: ts.append(t); t += 1.0 / a.fps
# per frame: D[s] (world rotation delta from rest) and hips offset from rest (Wren metres)
F = []
for t in ts:
    sc.frame_set(int(math.floor(t * src_fps)), subframe=(t * src_fps) % 1.0)
    D = {s: (SW @ src.pose.bones[s].matrix).to_3x3().normalized() @ Rs_rest[s].inverted() for s in MAP}
    h = ((SW @ src.pose.bones['Hips'].matrix).translation - hs_rest) * k
    foot = {s: (SW @ src.pose.bones[s].matrix).translation.copy() for s in ('LeftFoot', 'RightFoot')}
    F.append({'D': D, 'h': h, 'foot': foot})
def sig(fr):
    v = []
    for s in ('LeftUpLeg', 'RightUpLeg', 'LeftLeg', 'RightLeg', 'LeftArm', 'RightArm'):
        q = fr['D'][s].to_quaternion(); v += [q.w, q.x, q.y, q.z]
    return v
def dist(A, B): return sum(abs(x - y) for x, y in zip(sig(A), sig(B)))
if a.loop:
    n = len(F); minP = int(0.35 * a.fps)
    pairs = [(dist(F[i], F[j]), i, j) for i in range(0, max(1, n // 3)) for j in range(i + minP, n)]
    best = min(pairs)[0]
    cands = sorted((j - i, i, j) for d, i, j in pairs if d <= best * 1.5 + 0.02)
    P, i0, _ = cands[0]; P *= a.cycles
    F = F[i0:i0 + P + 1]
    print('LOOP period', P, 'frames, err', round(best, 4))
if a.wholeloop:
    F.append(F[0]); a.loop = True
    _tr = F[-2]['h'] - F[0]['h']
    _tr = _tr * (len(F) - 1) / max(1, len(F) - 2)
H = [fr['h'].copy() for fr in F]
if a.wholeloop:
    H[-1] = H[0] + Vector((_tr.x, _tr.y, 0))
travel = H[-1] - H[0]
dur = (len(F) - 1) / a.fps
if a.yawfix:
    def yaw(D):
        v = D @ Vector((0, -1, 0)); return math.atan2(v.x, -v.y)
    y0 = yaw(F[0]['D']['Hips']); y1 = yaw(F[-1]['D']['Hips'])
    dy = (y1 - y0 + math.pi) % (2 * math.pi) - math.pi
    for i, fr in enumerate(F):
        f = i / max(1, len(F) - 1)
        C = Matrix.Rotation(-(y0 + dy * f), 3, 'Z')
        fr['D'] = {s: C @ D for s, D in fr['D'].items()}
        H[i] = C @ H[i]
    travel = H[-1] - H[0]
    print('YAWFIX start', round(math.degrees(y0)), 'drift', round(math.degrees(dy)))
if a.alignmove and travel.length > 1e-3:
    ang = math.atan2(travel.x, -travel.y)
    C = Matrix.Rotation(-ang, 3, 'Z')
    for i, fr in enumerate(F):
        fr['D'] = {s_: C @ D for s_, D in fr['D'].items()}
        H[i] = C @ H[i]
    travel = H[-1] - H[0]
    print('ALIGN', round(math.degrees(ang)))
RM = [Vector((h.x - H[0].x, h.y - H[0].y, 0)) for h in H]
if a.inplace:
    for i in range(len(H)):
        H[i] = H[i] - Vector((travel.x, travel.y, 0)) * (i / max(1, len(H) - 1))
    cx = sum(h.x for h in H) / len(H); cy = sum(h.y for h in H) / len(H)
    for h in H: h.x -= cx; h.y -= cy
if a.pin:
    for h in H: h.x = 0.0; h.y = 0.0
if a.rm:
    for h in H: h.x = 0.0; h.y = 0.0
if a.mirror:
    Mx = Matrix(((-1, 0, 0), (0, 1, 0), (0, 0, 1)))
    for i, fr in enumerate(F):
        fr['D'] = {s: Mx @ fr['D'][other(s)] @ Mx for s in fr['D']}
        H[i] = Vector((-H[i].x, H[i].y, H[i].z)); RM[i] = Vector((-RM[i].x, RM[i].y, 0))
    travel = Vector((-travel.x, travel.y, travel.z))
if a.reverse:
    F.reverse(); H.reverse(); RM.reverse(); RM = [r - RM[0] for r in RM]; travel = -travel
# reference speed for loops: stance-foot speed (in place) or travel speed
ref = 0.0
if a.loop:
    sp = []
    for side in ('LeftFoot', 'RightFoot'):
        for i in range(1, len(F)):
            p0, p1 = F[i - 1]['foot'][side], F[i]['foot'][side]
            if min(p0.z, p1.z) < foot_rest_s + 0.05:
                sp.append(Vector((p1.x - p0.x, p1.y - p0.y)).length * a.fps * k)
    sp.sort(); st = sp[len(sp) // 2] if sp else 0.0
    ref = max(st, travel.length / dur if dur else 0.0)
for pb in tgt.pose.bones: pb.rotation_mode = 'QUATERNION'
keys = {n: [] for n in order}; prevq = {}
for i, fr in enumerate(F):
    Pt = {}
    for nme in order:
        p = par[nme]
        if nme in inv:
            R = fr['D'][inv[nme]] @ Mt[nme].to_3x3().normalized()
            pos = (Mt[nme].translation + H[i]) if nme == 'DEF-hips' else (Pt[p] @ rel_t[nme].translation)
            M = R.to_4x4(); M.translation = pos
        elif nme == 'root' and a.rm:
            M = Matrix.Translation(RM[i]) @ Mt[nme]
        else:
            base = Pt[p] @ rel_t[nme] if p else Mt[nme]
            M = base @ fing.get(nme, Quaternion()).to_matrix().to_4x4()
        Pt[nme] = M
        B = (rel_t[nme].inverted() @ Pt[p].inverted() @ M) if p else (Mt[nme].inverted() @ M)
        loc, q, _ = B.decompose()
        if nme in prevq and prevq[nme].dot(q) < 0: q.negate()
        prevq[nme] = q; keys[nme].append((loc, q))
nf = len(F)
old = bpy.data.actions.get(a.name)
if old: old.name = a.name + '_old'
act = bpy.data.actions.new(a.name)
slot = act.slots.new(id_type='OBJECT', name='Rig')
cb = anim_utils.action_ensure_channelbag_for_slot(act, slot)
for nme in order:
    for prop, size, idx in (('location', 3, 0), ('rotation_quaternion', 4, 1)):
        for c in range(size):
            fc = cb.fcurves.new(f'pose.bones["{nme}"].{prop}', index=c, group_name=nme)
            fc.keyframe_points.add(nf)
            co = []
            for f, kv in enumerate(keys[nme]): co += [f, kv[idx][c]]
            if a.loop: co[-1] = co[1]
            fc.keyframe_points.foreach_set('co', co)
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
            fc.update()
act.use_fake_user = True
print('RESULT', {'name': a.name, 'frames': nf, 'dur_s': round((nf - 1) / a.fps, 3), 'k': round(k, 3),
                 'travel_m': [round(travel.x, 3), round(travel.y, 3)], 'ref_speed_ms': round(ref, 3)})
bpy.data.libraries.write(a.out, {act}, fake_user=True)
