"""Basajaun: dopo la suddivisione attorno agli occhi toglie i triangoli senza area. Uso: blender -b basajaun.blend -P 13_pulisci_mesh.py"""
import bpy, bmesh
o = bpy.data.objects['basajaun']; b = bmesh.new(); b.from_mesh(o.data)
for _ in range(3):
    d = [f for f in b.faces if f.calc_area() < 1e-9]; print("DEG", len(d), [tuple(round(c, 3) for c in f.calc_center_median()) for f in d][:6])
    if not d: break
    e = {min(f.edges, key=lambda x: x.calc_length()) for f in d if min(q.calc_length() for q in f.edges) < 2e-4}
    if e: bmesh.ops.collapse(b, edges=list(e), uvs=True)
    d = [f for f in b.faces if f.calc_area() < 1e-9]; bmesh.ops.dissolve_degenerate(b, dist=2e-5, edges=list({q for f in d for q in f.edges}))
    bmesh.ops.triangulate(b, faces=[f for f in b.faces if len(f.verts) > 3])
for _ in range(4):   # triangoli piatti con un vertice sul lato lungo: si gira il lato lungo
    d = [f for f in b.faces if f.calc_area() < 1e-8]; print("PIATTI", len(d))
    if not d: break
    bmesh.ops.rotate_edges(b, edges=[max(d[0].edges, key=lambda x: x.calc_length())], use_ccw=False) if len(d) == 1 else [bmesh.ops.rotate_edges(b, edges=[e], use_ccw=False) for e in {max(f.edges, key=lambda x: x.calc_length()) for f in d}]
b.to_mesh(o.data); b.free(); bpy.ops.wm.save_mainfile()
