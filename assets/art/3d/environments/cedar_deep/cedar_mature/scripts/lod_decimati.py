"""Cedro maturo: LOD1 e LOD2 rifatti dal LOD0, perche' quelli della pipeline erano rimasti a 1288 triangoli.

La chioma della base ha genere ~110 (534 vertici, 1500 facce, tante piccole maniglie tra le lamelle): il Decimate
collapse non puo' chiudere le maniglie e si ferma a 1288 a qualunque rapporto. Qui una copia del LOD0 passa per un
Remesh voxel (--voxel1 / --voxel2 m), poi Decimate collapse fino a --lod1 / --lod2 triangoli; le UV del LOD0 si
riportano con Data Transfer (UV della faccia piu' vicina, interpolate) e la texture resta la stessa.
Il LOD2 (200 triangoli) cosi' si sfaldava: e' invece una sagoma a palchi di coni (raggi misurati sul LOD0 a fasce di
altezza) piu' il tronco, con le UV riportate dal LOD0 nello stesso modo. Nel LOD1 si tolgono le isole sotto 12 facce e si aggiunge
lo stesso tronco del LOD2: il remesh perdeva il fusto sottile e la chioma restava sospesa a 0,5 m.
Uso: blender -b cedar_mature.blend --python lod_decimati.py -- --save
"""
import bpy, sys, argparse
ap = argparse.ArgumentParser(); ap.add_argument("--obj", default="cedar_mature"); ap.add_argument("--lod1", type=int, default=600)
ap.add_argument("--lod2", type=int, default=200); ap.add_argument("--voxel1", type=float, default=0.12)
ap.add_argument("--voxel2", type=float, default=0.25); ap.add_argument("--save", action="store_true")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
sc = bpy.context.scene; src = bpy.data.objects[a.obj]; res = {}
def tris(me): me.calc_loop_triangles(); return len(me.loop_triangles)
import bmesh, math
from mathutils import Vector
def coni(budget, solo_tronco=False):
    vs = [src.matrix_world @ v.co for v in src.data.vertices]; z0 = min(v.z for v in vs); z1 = max(v.z for v in vs); H = z1 - z0
    def rad(za, zb):
        rr = sorted(math.hypot(v.x, v.y) for v in vs if za <= v.z < zb); return rr[int(len(rr) * 0.9)] if rr else 0.1
    bm = bmesh.new(); seg = 16; tiers = [(0.18, 0.50), (0.42, 0.75), (0.66, 1.0)]
    for fa, fb in ([] if solo_tronco else tiers):
        za = z0 + fa * H; zb = z0 + fb * H; r = rad(za, za + 0.12 * H)
        ring = [bm.verts.new((r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), za)) for i in range(seg)]
        tip = bm.verts.new((0, 0, zb))
        for i in range(seg): bm.faces.new((ring[i], ring[(i + 1) % seg], tip))
        bm.faces.new(list(reversed(ring)))
    rt = rad(z0, z0 + 0.05 * H) * 0.5; rt = min(max(rt, 0.15), 0.35); n = 6
    lo = [bm.verts.new((rt * math.cos(2 * math.pi * i / n), rt * math.sin(2 * math.pi * i / n), z0)) for i in range(n)]
    hi = [bm.verts.new((rt * 0.7 * math.cos(2 * math.pi * i / n), rt * 0.7 * math.sin(2 * math.pi * i / n), z0 + 0.25 * H)) for i in range(n)]
    for i in range(n): bm.faces.new((lo[i], lo[(i + 1) % n], hi[(i + 1) % n], hi[i]))
    bmesh.ops.triangulate(bm, faces=bm.faces[:]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(a.obj + "_LOD2_coni"); bm.to_mesh(me); bm.free(); return me
def via_isole(me, nmin=12):
    bm = bmesh.new(); bm.from_mesh(me); seen = set(); kill = []
    for f0 in bm.faces:
        if f0 in seen: continue
        comp = [f0]; seen.add(f0); st = [f0]
        while st:
            f = st.pop()
            for e in f.edges:
                for g in e.link_faces:
                    if g not in seen: seen.add(g); st.append(g); comp.append(g)
        if len(comp) < nmin: kill += comp
    bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(me); bm.free()
for suf, budget, vox in (("_LOD1", a.lod1, a.voxel1), ("_LOD2", a.lod2, a.voxel2)):
    dst = bpy.data.objects[a.obj + suf]
    if suf == "_LOD2":
        me = coni(budget); full = 0; r = 0
    else:
        me = None
    tmp = bpy.data.objects.new("_tmp" + suf, src.data.copy()); sc.collection.objects.link(tmp); tmp.matrix_world = src.matrix_world
    rm = tmp.modifiers.new("rm", 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = vox; rm.use_smooth_shade = True
    dec = tmp.modifiers.new("dec", 'DECIMATE'); dec.decimate_type = 'COLLAPSE'; dec.use_collapse_triangulate = True
    dg = bpy.context.evaluated_depsgraph_get(); dec.ratio = 1.0; dg.update()
    full = tris(tmp.evaluated_get(dg).data); r = budget / max(full, 1)
    for _ in range(15):
        dec.ratio = r; dg.update(); n = tris(tmp.evaluated_get(dg).data)
        if n <= budget: break
        r *= 0.9
    if me is None:
        me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg)); via_isole(me)
        bm = bmesh.new(); bm.from_mesh(me); bm.from_mesh(coni(0, solo_tronco=True)); bm.to_mesh(me); bm.free()
    bpy.data.objects.remove(tmp)
    if not me.uv_layers: me.uv_layers.new(name=src.data.uv_layers.active.name)
    dst.matrix_world = src.matrix_world if suf == "_LOD1" else dst.matrix_world
    me.materials.clear(); [me.materials.append(m) for m in src.data.materials]
    dst.data = me
    dt = dst.modifiers.new("uv", 'DATA_TRANSFER'); dt.object = src; dt.use_loop_data = True; dt.data_types_loops = {'UV'}
    dt.loop_mapping = 'POLYINTERP_NEAREST'
    bpy.context.view_layer.objects.active = dst
    with bpy.context.temp_override(object=dst, active_object=dst): bpy.ops.object.modifier_apply(modifier=dt.name)
    res[dst.name] = {"tris": tris(dst.data), "da_remesh": full, "ratio": round(r, 3)}
if a.save: bpy.ops.wm.save_mainfile()
print("RESULT", res)
