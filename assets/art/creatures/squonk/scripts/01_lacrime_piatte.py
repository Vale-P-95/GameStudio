"""Squonk: le lacrime restano solo dipinte (canone). La base Higgsfield ha anche gocce in rilievo attaccate a guance e mento.

Trova i vertici della testa il cui colore (texture base alle loro UV) e' quello delle lacrime: chiaro, poco saturo,
freddo. Ogni gruppo di vertici collegati e' una goccia: li si appiattisce sulla pelle intorno con molte passate di
smoothing laplaciano, tenendo fermo l'anello di bordo. Le UV non cambiano, quindi la lacrima dipinta resta al suo posto.

Uso: blender -b squonk.blend --python 01_lacrime_piatte.py -- [--save squonk.blend] [--sat 0.16] [--val 0.62]
"""
import bpy, bmesh, sys, json, argparse, colorsys
import numpy as np

ap = argparse.ArgumentParser(); ap.add_argument("--obj", default="squonk"); ap.add_argument("--save")
ap.add_argument("--sat", type=float, default=0.16); ap.add_argument("--val", type=float, default=0.62)
ap.add_argument("--iters", type=int, default=150); ap.add_argument("--rings", type=int, default=2)
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
ob = bpy.data.objects[a.obj]; me = ob.data; mw = ob.matrix_world
img = next(n.image for n in ob.active_material.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image and "_BC" in n.image.name)
W, H = img.size; px = np.array(img.pixels[:], np.float32).reshape(H, W, 4)
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); uvl = bm.loops.layers.uv.active
co = np.array([mw @ v.co for v in bm.verts]); lo, hi = co.min(0), co.max(0)
head = co[:, 1] < lo[1] + 0.4 * (hi[1] - lo[1])
tear = np.zeros(len(co), bool)
for v in bm.verts:
    if not head[v.index] or not v.link_loops: continue
    u, w = v.link_loops[0][uvl].uv
    r, g, b = px[min(int(w * H), H - 1), min(int(u * W), W - 1), :3]
    h, s, val = colorsys.rgb_to_hsv(r, g, b)
    tear[v.index] = s < a.sat and val > a.val and b >= r * 0.92
# gruppi collegati, allargati di un anello
sel = {v for v in bm.verts if tear[v.index]}
work = set(sel)
for _ in range(a.rings):                                       # allarga di qualche anello: la goccia e' piu' larga del colore
    work |= {e.other_vert(v) for v in work for e in v.link_edges}
groups, seen = [], set()
for v in work:
    if v in seen: continue
    st, g = [v], []
    seen.add(v)
    while st:
        x = st.pop(); g.append(x)
        for e in x.link_edges:
            y = e.other_vert(x)
            if y in work and y not in seen: seen.add(y); st.append(y)
    groups.append(g)
moved = 0
for g in groups:
    gs = set(g); inner = [v for v in g if all(e.other_vert(v) in gs for e in v.link_edges)]
    for _ in range(a.iters):
        new = {v: sum((e.other_vert(v).co for e in v.link_edges), v.co * 0) / len(v.link_edges) for v in inner}
        for v, c in new.items(): v.co = c
    moved += len(inner)
bm.to_mesh(me); bm.free(); me.update()
if a.save: bpy.ops.wm.save_as_mainfile(filepath=a.save)
print("RESULT " + json.dumps({"vertici_lacrima": int(tear.sum()), "gocce": len(groups), "vertici_appiattiti": moved}))
