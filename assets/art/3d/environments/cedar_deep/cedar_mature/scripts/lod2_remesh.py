"""Cedro maturo v2: LOD2 dal LOD0 con Remesh voxel e Decimate, perche' il Decimate collapse della pipeline si ferma
a ~5.200 triangoli (la chioma a lobi ha tante piccole maniglie che il collapse non chiude).
Una copia del LOD0 passa per Remesh voxel (--voxel m), Decimate collapse fino a --tris, si tolgono le isole sotto
12 facce; le UV del LOD0 si riportano con Data Transfer, cosi' la texture resta la stessa. Poi il punto piu' basso va a z = 0.
Uso: blender -b cedar_mature.blend --python lod2_remesh.py -- [--tris 1800] [--voxel 0.18] --save
"""
import bpy, bmesh, sys, argparse
ap = argparse.ArgumentParser(); ap.add_argument("--obj", default="cedar_mature"); ap.add_argument("--tris", type=int, default=1800)
ap.add_argument("--voxel", type=float, default=0.18); ap.add_argument("--save", action="store_true")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
sc = bpy.context.scene; src = bpy.data.objects[a.obj]; dst = bpy.data.objects[a.obj + "_LOD2"]
def tris(me): me.calc_loop_triangles(); return len(me.loop_triangles)
tmp = bpy.data.objects.new("_tmp", src.data.copy()); sc.collection.objects.link(tmp); tmp.matrix_world = src.matrix_world
rm = tmp.modifiers.new("rm", 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = a.voxel; rm.use_smooth_shade = True
dec = tmp.modifiers.new("dec", 'DECIMATE'); dec.decimate_type = 'COLLAPSE'; dec.use_collapse_triangulate = True
dg = bpy.context.evaluated_depsgraph_get(); dg.update(); full = tris(tmp.evaluated_get(dg).data); r = a.tris / full
for _ in range(20):
    dec.ratio = r; dg.update(); n = tris(tmp.evaluated_get(dg).data)
    if n <= a.tris: break
    r *= 0.92
me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg)); bpy.data.objects.remove(tmp)
bm = bmesh.new(); bm.from_mesh(me); seen = set(); kill = []
for f0 in bm.faces:
    if f0 in seen: continue
    comp = [f0]; seen.add(f0); st = [f0]
    while st:
        f = st.pop()
        for e in f.edges:
            for g in e.link_faces:
                if g not in seen: seen.add(g); st.append(g); comp.append(g)
    if len(comp) < 12: kill += comp
bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(me); bm.free()
if not me.uv_layers: me.uv_layers.new(name=src.data.uv_layers.active.name)
me.materials.clear(); [me.materials.append(m) for m in src.data.materials]
dst.data = me; dst.matrix_world = src.matrix_world
dt = dst.modifiers.new("uv", 'DATA_TRANSFER'); dt.object = src; dt.use_loop_data = True; dt.data_types_loops = {'UV'}
dt.loop_mapping = 'POLYINTERP_NEAREST'
with bpy.context.temp_override(object=dst, active_object=dst): bpy.ops.object.modifier_apply(modifier=dt.name)
z0 = min(v.co.z for v in me.vertices)
for v in me.vertices: v.co.z -= z0
if a.save: bpy.ops.wm.save_mainfile()
print("RESULT", {"tris": tris(dst.data), "da_remesh": full, "ratio": round(r, 4), "z0": round(z0, 3)})
