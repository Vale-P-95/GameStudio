"""Orochi: ciuffi di muschio ed erba attorno alla base di ogni collo, cosi' le scaglie escono dal prato e non da un taglio netto. I fili usano una zona
di muschio della texture del corpo. Uso: blender -b orochi.blend --python orochi_ciuffi.py -- curve.json T_Orochi_BC.png"""
import bpy, bmesh, sys, json, math, numpy as np
from mathutils import Vector; from mathutils.bvhtree import BVHTree
CJ, BC = sys.argv[-2:]; K = json.load(open(CJ))["colli"]; im = bpy.data.images.load(BC); px = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(px); L = im.size[0]; px = px.reshape(L, L, -1)[::8, ::8]; bpy.data.images.remove(im)
# zone piene di muschio: verde netto, nessun bordo di isola
g = (px[..., 1] > px[..., 2] * 1.7) & (px[..., 1] > .25) & (px[..., 1] > px[..., 0] * .85); n = 7; I = np.cumsum(np.cumsum(np.pad(g, ((1, 0), (1, 0))).astype(int), 0), 1); q = I[n:, n:] - I[:-n, n:] - I[n:, :-n] + I[:-n, :-n]; ys, xs = np.nonzero(q == n * n); uv0 = np.c_[xs, ys] * 8 / L; lato = n * 8 / L; print("zone di muschio", len(uv0))
for lod, passo in (("", 1), ("_LOD1", 2), ("_LOD2", 4)):
    o = bpy.data.objects[f"orochi{lod}"]; bm = bmesh.new(); bm.from_mesh(o.data); [bm.faces.remove(f) for f in list(bm.faces) if f.material_index == 99]; tree = BVHTree.FromBMesh(bm); U = bm.loops.layers.uv.active; rng = np.random.default_rng(11); tot = 0
    for e in K:
        A, B = np.array(e["intero"][0]), np.array(e["intero"][-1]); C = np.array(e["intero"])
        for c in range(170):
            th, dr, h, wd, lean, z = rng.uniform(0, 2 * math.pi), rng.uniform(-.25, .6), rng.uniform(.45, 1.35), rng.uniform(.10, .22), rng.uniform(.1, .55), rng.integers(len(uv0))
            if c % passo: continue
            h *= 1.15 - .6 * max(dr, 0); u = np.array([math.cos(th), math.sin(th), 0]); hit = None
            for k in range(0, len(C) // 2, 2):                                          # quota dove l'asse del collo esce dal corpo
                p = C[k] + u * (2.35 + dr); r = tree.ray_cast(Vector(p + [0, 0, 6]), Vector((0, 0, -1)), 14)
                if r[0] and (hit is None or abs(r[0].z - C[k][2]) < diff): hit, diff = r, abs(r[0].z - C[k][2])
            if hit is None or diff > 3 or hit[1].z < .1: continue
            b = np.array(hit[0]) - [0, 0, .12]; side = np.array([-u[1], u[0], 0]); side = side * math.cos(z) + u * math.sin(z) * .4; side /= np.linalg.norm(side); prev = None; o0 = uv0[z]
            for s in range(4):
                t = s / 3; m = b + np.array([0, 0, 1]) * h * t + u * lean * h * t * t; w = wd * (1 - t) ** .7 * (1 + .5 * t); a = [bm.verts.new(m - side * w), bm.verts.new(m + side * w)] if s < 3 else [bm.verts.new(m)]
                if prev:
                    f = bm.faces.new((prev[0], prev[1], a[1], a[0]) if s < 3 else (prev[0], prev[1], a[0])); f.smooth = True; f.material_index = 0
                    vs = [(0, (s - 1) / 3), (1, (s - 1) / 3), (1, t), (0, t)] if s < 3 else [(0, (s - 1) / 3), (1, (s - 1) / 3), (.5, 1)]
                    for l, (x, y) in zip(f.loops, vs): l[U].uv = (o0[0] + lato * (.1 + .3 * x), o0[1] + lato * (.1 + .8 * y))
                prev = a
            tot += 1
    # ogni filo ha due facce, davanti e dietro: il materiale del gioco non e' bifacciale
    nuove = [f for f in bm.faces if len(f.verts) and f.index == -1]; d = bmesh.ops.duplicate(bm, geom=nuove + list({v for f in nuove for v in f.verts})); bmesh.ops.reverse_faces(bm, faces=[g for g in d["geom"] if isinstance(g, bmesh.types.BMFace)])
    bm.normal_update(); bm.to_mesh(o.data); bm.free(); o.data.update(); print("CIUFFI", lod, tot, len(o.data.polygons))
bpy.ops.wm.save_mainfile()
