"""Volto libero come nel concept (scritto per il Basajaun, qui per le punte delle sopracciglia e le ciocche sulle guance).

Raggi dal davanti della testa (lungo --yaw, e a +-20 e +-40 gradi attorno a Z) su una griglia di --passo m nel riquadro del viso. Lungo ogni
raggio le intersezioni si appaiano entrata/uscita: la coppia spessa almeno --testa m e' la testa (naso compreso, che e'
pieno); ogni coppia sottile che sta davanti alla testa entro --davanti m e' una ciocca o un ricciolo sopra il viso.
Le facce colpite su quelle coppie (mai quelle della pelle colpita come testa) si tolgono, e con esse i pezzi di
ciocca rimasti staccati (isole sotto --isola facce con il centro nel riquadro): i capelli ripartono sopra la fronte e ai lati del viso. I bordi si chiudono (lati <= 60, UV su un texel del
bordo). Poi, nella texture, i texel delle ciocche rimaste attorno al viso dipinti color pelle (dove la base Hunyuan ha
capelli) prendono il colore della base. LOD0 e LOD1; il LOD2 si vede solo da lontano e resta com'e'.

Uso: blender -b basajaun.blend --python 08_volto_libero.py -- --box=umin,umax,zmin,zmax --yaw 35 (u = coordinata laterale della testa) --base T_BC_bake.png
     --bc textures/T_Basajaun_BC.png [--save]
"""
import bpy, bmesh, sys, os, argparse, math
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
ap = argparse.ArgumentParser(); ap.add_argument("--obj", default="basajaun"); ap.add_argument("--box", required=True)
ap.add_argument("--passo", type=float, default=0.006); ap.add_argument("--testa", type=float, default=0.15)
ap.add_argument("--davanti", type=float, default=0.30); ap.add_argument("--isola", type=int, default=300)
ap.add_argument("--pitch", type=float, default=0.0, help="gradi: raggi inclinati verso l'alto (dal basso) se positivo")
ap.add_argument("--yaw", type=float, default=0.0, help="gradi: la testa guarda -Y ruotata di tanto attorno a Z")
ap.add_argument("--base"); ap.add_argument("--bc"); ap.add_argument("--save", action="store_true"); ap.add_argument("--solo-maschera")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
x0, x1, z0, z1 = [float(v) for v in a.box.split(",")]

def hits_along(bvh, o, d, maxd=3.0):
    out = []; p = o.copy(); run = 0.0
    while run < maxd:
        loc, nrm, fi, dist = bvh.ray_cast(p, d, maxd - run)
        if loc is None: break
        run += dist + 1e-4; out.append((run, fi, nrm.dot(d) < 0)); p = loc + d * 1e-4
    return out

def mark(ob):
    me = ob.data; bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bm.normal_update()
    bvh = BVHTree.FromBMesh(bm); flag = set(); headf = set()
    R = Vector((math.cos(math.radians(a.yaw)), math.sin(math.radians(a.yaw)), 0))   # asse laterale della testa
    for ang in [math.radians(a.yaw + g) for g in (0, 20, -20, 40, -40)]:
        d = Matrix.Rotation(ang, 3, 'Z') @ Matrix.Rotation(math.radians(a.pitch), 3, 'X') @ Vector((0, 1, 0))
        for z in np.arange(z0, z1, a.passo):
            for x in np.arange(x0, x1, a.passo):
                o = R * x + Vector((0, 0, z)) - d * 2.0; hs = hits_along(bvh, o, d)
                pairs = []; i = 0                                 # (entrata, uscita, facce)
                while i < len(hs):
                    if hs[i][2]:
                        j = i + 1
                        while j < len(hs) and hs[j][2]: j += 1
                        if j < len(hs): pairs.append((hs[j - 1][0], hs[j][0], [h[1] for h in hs[i:j + 1]], [h[1] for h in hs[i:j - 1]])); i = j + 1; continue
                    i += 1
                head = next((p for p in pairs if p[1] - p[0] >= a.testa), None)
                if head is None: continue
                headf.add(head[2][len(head[3])])
                flag.update(head[3])                # ciocche che entrano nella pelle: entrate prima di quella della testa
                for p in pairs:
                    if p is head: break
                    if head[0] - p[1] < a.davanti: flag.update(p[2])
    fl = {bm.faces[i] for i in flag}; head = {bm.faces[i] for i in headf}
    fl -= head                                                             # la pelle colpita come testa non si tocca mai
    return bm, fl

def cut(ob, bm, kill):
    me = ob.data; uv = bm.loops.layers.uv.active
    bmesh.ops.delete(bm, geom=list(kill), context='FACES_ONLY')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    filled = bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=60)["faces"]
    bmesh.ops.recalc_face_normals(bm, faces=filled); fs = set(filled)
    bmesh.ops.delete(bm, geom=[e for e in bm.edges if not e.link_faces], context='EDGES')
    eps = 0.5 / 4096
    for f in filled:
        best = None
        for l in f.loops:
            for e in l.vert.link_edges:
                for g in e.link_faces:
                    if g not in fs and best is None: best = next(gl[uv].uv.copy() for gl in g.loops if gl.vert == l.vert)
        if best is not None:
            k = len(f.loops)
            for i, l in enumerate(f.loops): l[uv].uv = best + Vector((eps * math.cos(6.2832 * i / k), eps * math.sin(6.2832 * i / k)))
    bmesh.ops.triangulate(bm, faces=[f for f in filled if f.is_valid and len(f.verts) > 4])
    # pezzi di ciocca rimasti staccati davanti al viso: isole piccole con il centro nel riquadro
    seen = set(); isl = []
    for f0 in bm.faces:
        if f0 in seen: continue
        comp = [f0]; seen.add(f0); st = [f0]
        while st:
            f = st.pop()
            for e in f.edges:
                for g in e.link_faces:
                    if g not in seen: seen.add(g); st.append(g); comp.append(g)
        if len(comp) < 20: isl += comp; continue                           # briciole staccate ovunque
        if len(comp) < a.isola:
            c = sum((f.calc_center_median() for f in comp), Vector()) / len(comp); cu = c.dot(RR)
            if x0 - 0.05 < cu < x1 + 0.05 and z0 - 0.05 < c.z < z1 + 0.05 and c.y < 0: isl += comp
    bmesh.ops.delete(bm, geom=isl, context='FACES_ONLY')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    fs = {f for f in filled if f.is_valid}
    for _ in range(8):                                                     # spigoli orientati doppi o con 3+ facce: via i tappi, poi il resto
        bm.verts.index_update(); dirs = {}
        for f in bm.faces:
            for l in f.loops: dirs.setdefault((l.vert.index, l.link_loop_next.vert.index), []).append(f)
        bad = {f for fl_ in dirs.values() if len(fl_) > 1 for f in fl_} | {f for e in bm.edges if len(e.link_faces) > 2 for f in e.link_faces}
        if not bad: break
        bad = {f for f in bad if f in fs} or bad
        bmesh.ops.delete(bm, geom=list(bad), context='FACES_ONLY'); fs = {f for f in fs if f.is_valid}
    bmesh.ops.delete(bm, geom=[e for e in bm.edges if not e.link_faces], context='EDGES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    seen = set(); tiny = []                                                # briciole lasciate dalla pulizia
    for f0 in bm.faces:
        if f0 in seen: continue
        comp = [f0]; seen.add(f0); st = [f0]
        while st:
            f = st.pop()
            for e in f.edges:
                for g in e.link_faces:
                    if g not in seen: seen.add(g); st.append(g); comp.append(g)
        if len(comp) < 60: tiny += comp
    bmesh.ops.delete(bm, geom=tiny, context='FACES_ONLY')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.to_mesh(me); me.update(); return len(filled), len(isl)

res = {}
RR = Vector((math.cos(math.radians(a.yaw)), math.sin(math.radians(a.yaw)), 0))
for n in (a.obj, a.obj + "_LOD1"):
    ob = bpy.data.objects[n]; bm, kill = mark(ob)
    if a.solo_maschera:
        res[n] = {"facce_da_togliere": len(kill)}
        if n == a.obj:
            ob.data.attributes.new("da_togliere", 'BOOLEAN', 'FACE')
            att = ob.data.attributes["da_togliere"]; ks = {f.index for f in kill}
            for i in range(len(ob.data.polygons)): att.data[i].value = i in ks
            bpy.ops.wm.save_as_mainfile(filepath=a.solo_maschera, copy=True)
        bm.free(); continue
    nf, ni = cut(ob, bm, kill); bm.free(); res[n] = {"facce_tolte": len(kill), "facce_riempite": nf, "isole_tolte": ni}

if a.bc and a.base and not a.solo_maschera:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _texel3d import texel_positions
    def load(p):
        im = bpy.data.images.load(bpy.path.abspath(p), check_existing=False); W, H = im.size
        return im, np.array(im.pixels[:], np.float32).reshape(H, W, 4)
    _, base = load(a.base); im, bc = load(a.bc); H, W = bc.shape[:2]; N = 1024; k = W // N
    ob = bpy.data.objects[a.obj]; pos = texel_positions(ob, N, N)
    m = 0.12
    inbox = (pos[..., 0] > x0 - m) & (pos[..., 0] < x1 + m) & (pos[..., 2] > z0 - m) & (pos[..., 2] < z1 + m)
    small = lambda img: img[::k, ::k, :3]
    b, c = small(base), small(bc)
    lum = lambda q: q @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    # pelle nella BC (chiara, calda) dove la base dice capelli (piu' scura di almeno 0.12)
    warm = (c[..., 0] - c[..., 2]) > 0.12
    msk = inbox & warm & (lum(c) - lum(b) > 0.12) & ~np.isnan(pos[..., 0])
    M = np.repeat(np.repeat(msk, k, 0), k, 1)
    bc[M, :3] = base[M, :3]; im.pixels.foreach_set(bc.ravel()); im.filepath_raw = bpy.path.abspath(a.bc); im.file_format = 'PNG'; im.save()
    res["texel_ricolorati"] = int(M.sum())
if a.save: bpy.ops.wm.save_mainfile()
print("RESULT", res)
