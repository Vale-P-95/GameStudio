"""Reweight Wren's coat panels and satchel so they follow the pelvis, not the legs.
Usage: blender -b char_wren_v01.blend --python wren_coat_weights.py -- <out.blend>

Auto weights tied the mid-thigh coat panels and the satchel to the thighs, so in a run
they swung out with the legs. Here:
- satchel (left hip, outside the leg tube): mostly hips, a little spine;
- coat panels (outside the trouser tube, between hip and hem): hips blended with the
  thigh. Side and back panels: thigh share from 15% at the top to 50% at the hem.
  Front panels, in front of a leg, follow it more (40% to 80%) so a raised knee
  does not poke through;
- legs, hands and everything else keep their weights.
The changed area is then smoothed a few passes over mesh edges and normalized."""
import bpy, sys
from mathutils.geometry import intersect_point_line

out = sys.argv[-1]
mesh = bpy.data.objects['Wren']
rig = bpy.data.objects['Rig']
mw, aw = mesh.matrix_world, rig.matrix_world
vg = mesh.vertex_groups
gi = {g.name: g.index for g in vg}
HIPS, SPINE = gi['DEF-hips'], gi['DEF-spine.001']
TH = {'L': gi['DEF-thigh.L'], 'R': gi['DEF-thigh.R']}
LEG = {gi[n] for n in gi if any(k in n for k in ('thigh', 'shin', 'foot', 'toe'))}
HAND = {gi[n] for n in gi if any(k in n for k in ('hand', 'forearm', 'f_', 'thumb', 'palm'))}

def axis(name):
    b = rig.data.bones[name]
    return aw @ b.head_local, aw @ b.tail_local

AX = {'L': axis('DEF-thigh.L'), 'R': axis('DEF-thigh.R')}
TROUSER_R = 0.105   # trouser tube radius around the thigh axis (m)
TOP, HEM = 0.80, 0.42

def dist(p, s):
    return (p - intersect_point_line(p, *s)[0]).length

me = mesh.data
weights = [{g.group: g.weight for g in v.groups} for v in me.vertices]
changed = set()
for v in me.vertices:
    w = weights[v.index]
    p = mw @ v.co
    if not (HEM < p.z < 0.88) or sum(w.get(g, 0) for g in HAND) > 0.2:
        continue
    if sum(w.get(g, 0) for g in LEG) < 0.5:
        continue
    dL, dR = dist(p, AX['L']), dist(p, AX['R'])
    if p.x > 0.17 and 0.60 < p.z < 0.88 and dL > 0.17:          # satchel
        weights[v.index] = {HIPS: 0.85, SPINE: 0.15}
        changed.add(v.index)
    elif p.z < TOP and min(dL, dR) > TROUSER_R:                   # coat panel
        t = min(max((TOP - p.z) / (TOP - HEM), 0.0), 1.0)
        side = 'L' if dL < dR else 'R'
        off = p - intersect_point_line(p, *AX[side])[0]
        front = off.y < -0.5 * off.length          # panel in front of the leg (facing -Y)
        th = (0.40 + 0.40 * t) if front else (0.15 + 0.35 * t)
        wl, wr = w.get(TH['L'], 0.0), w.get(TH['R'], 0.0)
        if wl + wr < 1e-4:
            wl, wr = (1.0, 0.0) if p.x > 0 else (0.0, 1.0)
        s = wl + wr
        weights[v.index] = {HIPS: 1.0 - th, TH['L']: th * wl / s, TH['R']: th * wr / s}
        changed.add(v.index)

# smooth over the changed area plus one ring
adj = [[] for _ in me.vertices]
for e in me.edges:
    a, b = e.vertices
    adj[a].append(b); adj[b].append(a)
region = set(changed)
for i in changed:
    region.update(adj[i])
SM = (HIPS, SPINE, TH['L'], TH['R'])
for _ in range(3):
    new = {}
    for i in region:
        acc = {g: weights[i].get(g, 0.0) for g in SM}
        for j in adj[i]:
            for g in SM:
                acc[g] += weights[j].get(g, 0.0)
        n = len(adj[i]) + 1
        w = dict(weights[i])
        for g in SM:
            w[g] = acc[g] / n
        new[i] = w
    for i, w in new.items():
        weights[i] = w

# write back: top 4 influences, normalized
for i in region:
    w = sorted(((g, x) for g, x in weights[i].items() if x > 1e-3), key=lambda t: -t[1])[:4]
    s = sum(x for _, x in w)
    for g in vg:
        g.remove([i])
    for g, x in w:
        vg[g].add([i], x / s, 'REPLACE')

print('RESULT', {'satchel_and_coat': len(changed), 'smoothed': len(region)})
bpy.ops.wm.save_as_mainfile(filepath=out)
