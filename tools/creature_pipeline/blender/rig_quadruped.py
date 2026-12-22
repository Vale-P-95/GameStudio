"""Scheletro da gioco per una creatura a quattro zampe, adattato alla sua mesh.

Lo scheletro segue i punti di riferimento di un file toml (sezione [rig]) e li porta dentro il volume:
ogni giunto della schiena, del collo e della coda va al centro della sezione della mesh in quel punto,
ogni giunto delle zampe al centro della sezione della zampa a quell'altezza. Poi la mesh viene legata
con `bind_mesh.run` della skill blender-character-rigging (calore delle ossa, ripiego sul proxy voxel).

Le coordinate del toml sono frazioni del riquadro della mesh: y da 0 (punta del muso, lato -Y) a 1
(fondo, lato +Y), z da 0 (terra) a 1 (punto più alto). La creatura deve guardare verso -Y.

Uso:
  blender -b -P rig_quadruped.py -- --glb in.glb --config creatura.toml --out rigged.blend [--glb-out rigged.glb]

Ossa (nomi per Godot): root, hips, spine_01..N, chest, neck_01..N, head, tail_01..N e per ogni zampa
<arto>_upper/<arto>_lower/<arto>_foot/<arto>_toe con suffisso .L o .R (front e hind).
"""
import json
import os
import sys
import tomllib

import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
RIG_SKILL = os.path.normpath(os.path.join(HERE, "..", "..", "..", ".claude", "skills",
                                          "blender-character-rigging", "scripts"))
sys.path.insert(0, RIG_SKILL)


def load_mesh(glb):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=glb)
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    if not meshes:
        raise RuntimeError("nessuna mesh nel file")
    # il corpo è la mesh più grande; le altre sono gli occhi modellati a parte
    meshes.sort(key=lambda o: len(o.data.vertices), reverse=True)
    ob, eyes = meshes[0], meshes[1:]
    bpy.context.view_layer.update()
    verts = np.array([ob.matrix_world @ v.co for v in ob.data.vertices])
    return ob, eyes, verts


def bind_rigid(arm, ob, bone="head"):
    """Lega una mesh rigida (un occhio) a un solo osso, con peso pieno."""
    mw = ob.matrix_world.copy()
    ob.parent = arm
    ob.matrix_world = mw
    ob.vertex_groups.clear()
    ob.vertex_groups.new(name=bone).add(range(len(ob.data.vertices)), 1.0, "REPLACE")
    ob.modifiers.new("Armature", "ARMATURE").object = arm


class Frame:
    """Converte frazioni del riquadro in metri."""

    def __init__(self, verts):
        self.lo = verts.min(0)
        self.hi = verts.max(0)
        self.size = self.hi - self.lo

    def y(self, f):
        return self.lo[1] + f * self.size[1]

    def z(self, f):
        return self.lo[2] + f * self.size[2]


def section_center(verts, y, z_lo, z_hi, half=0.03, x_lo=None, x_hi=None, y_half=None):
    """Centro della sezione della mesh vicino a y, tra due quote. None se la fetta è vuota."""
    yh = y_half if y_half is not None else half
    m = (np.abs(verts[:, 1] - y) < yh) & (verts[:, 2] >= z_lo) & (verts[:, 2] <= z_hi)
    if x_lo is not None:
        m &= verts[:, 0] >= x_lo
    if x_hi is not None:
        m &= verts[:, 0] <= x_hi
    s = verts[m]
    if len(s) < 8:
        return None
    lo, hi = np.percentile(s, 5, axis=0), np.percentile(s, 95, axis=0)
    return (lo + hi) / 2


def leg_point(verts, side, y_hint, z, r, x_hint):
    """Centro della zampa all'altezza z, cercato entro r dal punto (x_hint, y_hint) dal lato x indicato."""
    band = 0.025 + 0.01 * (z > 0.2)
    m = ((np.abs(verts[:, 2] - z) < band) & (verts[:, 0] * side > 0.01)
         & (np.hypot(verts[:, 0] - x_hint, verts[:, 1] - y_hint) < r))
    s = verts[m]
    if len(s) < 8:
        return None
    # la zampa è il gruppo più denso: tieni i punti entro r/1.5 dal mediano
    med = np.median(s, axis=0)
    s = s[np.linalg.norm(s[:, :2] - med[:2], axis=1) < r / 1.5]
    if len(s) < 8:
        return None
    lo, hi = np.percentile(s, 5, axis=0), np.percentile(s, 95, axis=0)
    c = (lo + hi) / 2
    c[2] = z
    return c


def chain_points(verts, fr, pts, body_z_lo):
    """Punti (y,z) in frazioni portati al centro della sezione del corpo (x al centro, z centrato)."""
    out = []
    for y, z in pts:
        yy, zz = fr.y(y), fr.z(z)
        c = section_center(verts, yy, max(body_z_lo, zz - 0.25 * fr.size[2]), zz + 0.25 * fr.size[2],
                           half=0.02 * fr.size[1], x_lo=-0.6 * fr.size[0], x_hi=0.6 * fr.size[0])
        if c is None:
            out.append(Vector((0.0, yy, zz)))
        else:
            # x al centro della sezione, z tra il valore dato e il centro della sezione
            out.append(Vector((0.0, yy, zz)))
    return out


def build(cfg, ob, verts):
    fr = Frame(verts)
    rig = cfg["rig"]
    H = fr.size[2]
    body_z_lo = fr.z(rig.get("belly_z", 0.45))

    # 1. schiena dal bacino al petto, collo, testa, coda
    spine = chain_points(verts, fr, rig["spine"], body_z_lo)
    neck = chain_points(verts, fr, rig["neck"], body_z_lo)
    head_tip = Vector((0.0, fr.y(rig["head_tip"][0]), fr.z(rig["head_tip"][1])))
    tail = [Vector((0.0, fr.y(y), fr.z(z))) for y, z in rig["tail"]]

    arm_data = bpy.data.armatures.new("Rig")
    arm = bpy.data.objects.new("Rig", arm_data)
    bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm_data.edit_bones

    def bone(name, head, tail_, parent=None, connect=False, deform=True):
        b = eb.new(name)
        b.head, b.tail = head, tail_
        # rollio uguale per tutte le ossa: asse X locale lungo +X del mondo, così una rotazione
        # positiva attorno a X porta sempre la punta dell'osso verso il basso o all'indietro
        z_axis = Vector((1, 0, 0)).cross((tail_ - head).normalized())
        if z_axis.length > 1e-4:
            b.align_roll(z_axis)
        b.use_deform = deform
        if parent is not None:
            b.parent = parent
            b.use_connect = connect
        return b

    hips_pt = spine[0]
    root = bone("root", Vector((0, 0, 0)), Vector((0, -0.25 * H, 0)), deform=False)
    # hips punta all'indietro, verso la coda; la schiena va dal bacino al petto
    hips = bone("hips", hips_pt, hips_pt + (tail[0] - hips_pt) * 0.6 if tail else hips_pt + Vector((0, 0.1, 0)),
                root)
    prev = hips
    spine_bones = []
    for i in range(len(spine) - 1):
        name = "chest" if i == len(spine) - 2 else f"spine_{i + 1:02d}"
        b = bone(name, spine[i], spine[i + 1], prev if i else hips, connect=False)
        if i == 0:
            b.parent = hips
        spine_bones.append(b)
        prev = b
    chest = prev
    neck_pts = [spine[-1]] + neck
    for i in range(len(neck_pts) - 1):
        prev = bone(f"neck_{i + 1:02d}", neck_pts[i], neck_pts[i + 1], prev, connect=(i > 0))
    head = bone("head", neck_pts[-1], head_tip, prev, connect=True)
    if "jaw" in rig:
        j0, j1 = rig["jaw"]
        bone("jaw", Vector((0, fr.y(j0[0]), fr.z(j0[1]))), Vector((0, fr.y(j1[0]), fr.z(j1[1]))), head)
    tprev = hips
    tail_pts = [hips_pt + (tail[0] - hips_pt) * 0.6] + tail if tail else []
    for i in range(len(tail_pts) - 1):
        tprev = bone(f"tail_{i + 1:02d}", tail_pts[i], tail_pts[i + 1], tprev, connect=(i > 0))

    # 2. zampe: altezze dei giunti come frazioni dell'altezza, centri trovati nella mesh
    report = {"legs": {}}
    for limb in ("front", "hind"):
        L = rig[limb]
        y_hint = fr.y(L["y"])
        r = L.get("radius", 0.12) * fr.size[1]
        found = {}
        for side in (1, -1):
            # dal basso verso l'alto: ogni giunto cerca la zampa attorno al giunto sotto di lui,
            # così le ciocche della criniera o la pancia non spostano la catena
            pts = []
            hint_x, hint_y = side * fr.size[0] * 0.25, y_hint
            for zf in reversed(L["joints"]):
                z = fr.z(zf)
                rr = r if not pts else r * L.get("track", 0.6)
                p = leg_point(verts, side, hint_y, z, rr, hint_x)
                if p is None:
                    p = np.array([hint_x, hint_y, z])
                hint_x, hint_y = float(p[0]), float(p[1])
                pts.append(Vector((float(p[0]), float(p[1]), float(p[2]))))
            pts.reverse()
            found[side] = pts
        if rig.get("symmetric", True):
            # scheletro simmetrico (le animazioni si specchiano): media delle due zampe
            avg = [Vector(((abs(a.x) + abs(b.x)) / 2, (a.y + b.y) / 2, (a.z + b.z) / 2))
                   for a, b in zip(found[1], found[-1])]
            found = {1: avg, -1: [Vector((-v.x, v.y, v.z)) for v in avg]}
        for side, sfx in ((1, ".L"), (-1, ".R")):
            pts = [v.copy() for v in found[side]]
            # il primo giunto (spalla o anca) sta dentro il corpo: x verso il centro
            pts[0].x *= L.get("top_x", 0.6)
            # punta: davanti alla base del piede, a terra
            toe = pts[-1].copy()
            toe.y -= L.get("toe_len", 0.04) * fr.size[1]
            toe.z = fr.z(0.005)
            parent = chest if limb == "front" else hips
            names = ["upper", "lower", "foot", "toe"]
            pr = parent
            for k in range(len(pts) - 1):
                pr = bone(f"{limb}_{names[k]}{sfx}", pts[k], pts[k + 1], pr, connect=(k > 0))
            bone(f"{limb}_{names[len(pts) - 1]}{sfx}", pts[-1], toe, pr, connect=True)
            report["legs"][limb + sfx] = [[round(c, 3) for c in p] for p in pts]
    bpy.ops.object.mode_set(mode="OBJECT")
    return arm, report


def fill_unweighted(ob, arm):
    """I vertici rimasti senza pesi (ciocche staccate, pezzi isolati) prendono quelli del vicino pesato."""
    from mathutils.kdtree import KDTree
    deform = {g.index for g in ob.vertex_groups if g.name in {b.name for b in arm.data.bones if b.use_deform}}
    vs = ob.data.vertices
    weighted = [v.index for v in vs if any(g.group in deform and g.weight > 1e-4 for g in v.groups)]
    empty = [v.index for v in vs if v.index not in set(weighted)]
    if not empty:
        return 0
    kd = KDTree(len(weighted))
    for i in weighted:
        kd.insert(vs[i].co, i)
    kd.balance()
    for i in empty:
        _, j, _ = kd.find(vs[i].co)
        for g in vs[j].groups:
            if g.group in deform:
                ob.vertex_groups[g.group].add([i], g.weight, "REPLACE")
    return len(empty)


def limit_influences(ob, limit):
    """Al massimo `limit` ossa per vertice (Godot ne usa 4), pesi rinormalizzati."""
    changed = 0
    groups = ob.vertex_groups
    for v in ob.data.vertices:
        ws = sorted(((g.weight, g.group) for g in v.groups if g.weight > 0), reverse=True)
        if len(ws) <= limit and abs(sum(w for w, _ in ws) - 1.0) < 1e-3:
            continue
        keep, drop = ws[:limit], ws[limit:]
        tot = sum(w for w, _ in keep) or 1.0
        for _, gi in drop:
            groups[gi].remove([v.index])
        for w, gi in keep:
            groups[gi].add([v.index], w / tot, "REPLACE")
        changed += 1
    return changed


def welded_copy(ob):
    """Copia del corpo con i vertici doppi delle cuciture UV uniti: il calore delle ossa vede una superficie sola."""
    import bmesh
    tmp = ob.copy()
    tmp.data = ob.data.copy()
    tmp.name = ob.name + "_saldato"
    bpy.context.collection.objects.link(tmp)
    bm = bmesh.new()
    bm.from_mesh(tmp.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bm.to_mesh(tmp.data)
    bm.free()
    return tmp


def copy_weights(src, dst, arm):
    """Pesi da `src` a `dst` per posizione: le due facce di una cucitura ricevono gli stessi, quindi la pelle non si strappa."""
    from mathutils.kdtree import KDTree
    kd = KDTree(len(src.data.vertices))
    for v in src.data.vertices:
        kd.insert(v.co, v.index)
    kd.balance()
    dst.vertex_groups.clear()
    groups = [dst.vertex_groups.new(name=g.name) for g in src.vertex_groups]
    for v in dst.data.vertices:
        for g in src.data.vertices[kd.find(v.co)[1]].groups:
            groups[g.group].add([v.index], g.weight, "REPLACE")
    if not any(m.type == "ARMATURE" for m in dst.modifiers):
        dst.modifiers.new("Armature", "ARMATURE").object = arm
    mw = dst.matrix_world.copy()
    dst.parent = arm
    dst.matrix_world = mw


def bind(arm, ob, method):
    import bind_mesh
    import rig_check
    tmp = welded_copy(ob)
    res = bind_mesh.run(armature=arm.name, meshes=[tmp.name], method=method, limit=4)
    res["filled_from_neighbour"] = fill_unweighted(tmp, arm)
    copy_weights(tmp, ob, arm)
    bpy.data.objects.remove(tmp)
    rig_check.run(armature=arm.name, meshes=[ob.name], profile="game", fix=True, limit=4)
    res["limited"] = limit_influences(ob, 4)
    res["check"] = rig_check.run(armature=arm.name, meshes=[ob.name], profile="game")
    return res


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--glb", required=True)
    p.add_argument("--config", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--glb-out")
    p.add_argument("--method", default="auto", choices=["auto", "proxy", "envelope"])
    p.add_argument("--no-bind", action="store_true")
    a = p.parse_args(argv)
    with open(a.config, "rb") as fh:
        cfg = tomllib.load(fh)
    ob, eyes, verts = load_mesh(a.glb)
    arm, report = build(cfg, ob, verts)
    if not a.no_bind:
        report["bind"] = bind(arm, ob, a.method)
        for eye in eyes:
            bind_rigid(arm, eye)
        report["eyes"] = [e.name for e in eyes]
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.out))
    if a.glb_out:
        bpy.ops.export_scene.gltf(filepath=a.glb_out, export_format="GLB", export_skins=True,
                                  export_animations=False)
    report["bones"] = {b.name: [list(b.head_local), list(b.tail_local)] for b in arm.data.bones}
    print("RIG_REPORT " + json.dumps(report, default=str))


if __name__ == "__main__":
    main()
