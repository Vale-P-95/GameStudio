"""Homo salvadego, volto in geometria: via le ciocche sottili davanti a occhi, fronte e guance, naso piu' asciutto.

1. Ciocche: nelle fasce ai lati del volto (--x-min < |x| < --volto-x, z tra --volto-z, davanti all'orecchio; fuori
   sopracciglia, naso e baffi, che sono veri strati della faccia) una faccia rivolta in avanti (o di
   lato) dietro cui, entro --strato m, c'e' di nuovo la mesh e' uno strato sottile davanti al viso. Si prendono i pezzi
   connessi di queste facce piu' grandi di --min-facce e si cancellano. I buchi che restano (bordi chiusi di non piu'
   di --max-bordo lati) si chiudono con un riempimento; le facce nuove prendono tutte le UV di un texel del
   bordo (area UV nulla).
   Uno smooth leggero (--smooth passate) sui vertici attorno ai bordi.
2. Naso: nella sfera della punta (--punta x,y,z, raggio --punta-r) la punta si stringe di --stringi in x e z attorno al
   centro e sporge meno in avanti (meno sferica); i vertici del dorso, tra --dorso-z, che stanno dietro la retta dalla radice alla punta, ci si
   avvicinano di --dorso-f (dorso piu' dritto di profilo). Il fronte cambia pochissimo (solo la larghezza della punta).
Su LOD0, LOD1 e LOD2 (stesse coordinate). Con --mostra colora di rosso le facce da cancellare invece di cancellarle.

Uso: blender -b homo_salvadego.blend --python 03_volto_geometria.py -- [--mostra] --save
"""
import bpy, bmesh, sys, argparse
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ap = argparse.ArgumentParser()
ap.add_argument("--obj", default="homo_salvadego"); ap.add_argument("--volto-x", type=float, default=0.13)
ap.add_argument("--volto-z", default="1.86,2.03"); ap.add_argument("--x-min", type=float, default=0.07)
ap.add_argument("--sopracciglia", default="0.10,1.94,1.98"); ap.add_argument("--strato", type=float, default=0.10)
ap.add_argument("--min-facce", type=int, default=3); ap.add_argument("--max-bordo", type=int, default=60)
ap.add_argument("--smooth", type=int, default=3)
ap.add_argument("--punta", default="-0.015,-0.195,1.862"); ap.add_argument("--punta-r", type=float, default=0.035)
ap.add_argument("--stringi", type=float, default=0.85); ap.add_argument("--dorso-z", default="1.875,1.935"); ap.add_argument("--dorso-f", type=float, default=0.6)
ap.add_argument("--mostra", action="store_true"); ap.add_argument("--save", action="store_true")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
z0, z1 = [float(v) for v in a.volto_z.split(",")]; T = Vector([float(v) for v in a.punta.split(",")]); dz0, dz1 = [float(v) for v in a.dorso_z.split(",")]
SX, SZ0, SZ1 = [float(v) for v in a.sopracciglia.split(",")]
res = {}
for n in (a.obj, a.obj + "_LOD1", a.obj + "_LOD2"):
    ob = bpy.data.objects.get(n)
    if not ob: continue
    me = ob.data; bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bm.normal_update()
    bvh = BVHTree.FromBMesh(bm)
    flag = set()
    for f in bm.faces:
        c = f.calc_center_median(); nr = f.normal
        if abs(c.x) > a.volto_x or abs(c.x) < a.x_min or not (z0 < c.z < z1) or c.y > -0.04: continue
        if abs(c.x) < SX and SZ0 < c.z < SZ1: continue                     # sopracciglia: restano
        if nr.y < -0.25: d = Vector((0, 1, 0))
        elif abs(nr.x) > 0.5: d = Vector((-1 if c.x > 0 else 1, 0, 0))
        else: continue
        h = bvh.ray_cast(c + d * 0.002, d, a.strato)
        if h[0] is not None and h[2] != f.index: flag.add(f)
    seen = set(); kill = []
    for f0 in flag:
        if f0 in seen: continue
        st = [f0]; comp = [f0]; seen.add(f0)
        while st:
            f = st.pop()
            for e in f.edges:
                for g in e.link_faces:
                    if g in flag and g not in seen: seen.add(g); st.append(g); comp.append(g)
        if len(comp) >= a.min_facce: kill += comp
    if a.mostra:
        if "Col" in me.attributes:
            col = me.attributes["Col"]
            ids = {v.index for f in kill for v in f.verts}
            for i in ids: col.data[i].color = (1, 0, 0, 1)
        bm.free(); res[n] = len(kill); continue
    uv = bm.loops.layers.uv.active
    bmesh.ops.delete(bm, geom=kill, context='FACES_ONLY')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bnd = [e for e in bm.edges if e.is_boundary]
    # chiude solo i bordi piccoli (i buchi lasciati dalle ciocche), non aperture grandi
    filled = bmesh.ops.holes_fill(bm, edges=bnd, sides=a.max_bordo)["faces"]
    for f in filled:                                        # UV: tutta la faccia su un texel di pelle del bordo
        best = None                                         # (un punto solo: nessun triangolo UV che copra la mappa)
        for l in f.loops:
            for e in l.vert.link_edges:
                for g in e.link_faces:
                    if g not in filled and best is None:
                        best = next(gl[uv].uv.copy() for gl in g.loops if gl.vert == l.vert)
        if best is not None:
            for l in f.loops: l[uv].uv = best
    ring = {v for f in filled for v in f.verts}
    for _ in range(a.smooth):
        ring2 = set(ring)
        for v in ring:
            for e in v.link_edges: ring2.add(e.other_vert(v))
        bmesh.ops.smooth_vert(bm, verts=list(ring2), factor=0.4, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    # naso
    root = Vector((T.x, None or 0, dz1)); 
    yr = min((v.co.y for v in bm.verts if abs(v.co.x - T.x) < 0.01 and abs(v.co.z - dz1) < 0.006), default=T.y)
    for v in bm.verts:
        p = v.co; d = (p - T).length
        if d < a.punta_r:
            w = (1 - d / a.punta_r) ** 2; k = 1 - (1 - a.stringi) * w
            p.x = T.x + (p.x - T.x) * k; p.z = T.z + (p.z - T.z) * k
            cy = T.y + 0.02                                                     # centro un po' dietro la punta
            if p.y < cy: p.y = cy + (p.y - cy) * k                              # punta meno sporgente e meno tonda di profilo
        if dz0 < p.z < dz1 and abs(p.x - T.x) < 0.03 and p.y < -0.12:
            t = (dz1 - p.z) / (dz1 - T.z); yl = yr + (T.y - 0.015 - yr) * t      # retta dalla radice alla punta
            if p.y > yl:
                w = (1 - abs(p.x - T.x) / 0.03) * a.dorso_f; p.y = p.y + (yl - p.y) * w * max(0, min(1, (p.y - yl) / 0.02 + 0.3))
    bm.to_mesh(me); bm.free(); me.update(); res[n] = {"facce_tolte": len(kill), "facce_riempite": len(filled)}
if a.save: bpy.ops.wm.save_mainfile()
print("RESULT", res)
