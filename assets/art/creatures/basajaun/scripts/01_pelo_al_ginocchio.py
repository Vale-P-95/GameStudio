"""Basajaun: accorcia il mantello di pelo fino al ginocchio, come dice il canone (la base Higgsfield lo porta quasi ai piedi).

Le gambe sono due cilindri ben separati dal mantello (sezioni orizzontali). Sotto la quota del ginocchio si tolgono le
facce lontane dall'asse delle gambe (mantello e orlo della tunica); il bordo del taglio segue un'onda irregolare, cosi'
sembra una frangia di pelo e non un taglio dritto. Dopo il taglio si tolgono i pezzi rimasti staccati (l'orlo a terra)
e si chiudono i bordi aperti del guscio del mantello. Gambe, piedi e mani restano intatti.

Uso: blender -b basajaun.blend --python 01_pelo_al_ginocchio.py -- [--save basajaun.blend]
Dal 21/12 gira come ritocco della pipeline sulla mesh grezza (touchups nel TOML), prima della riduzione e del bake.
"""
import bpy, bmesh, sys, json, math, argparse
import numpy as np
from mathutils import Vector

ap = argparse.ArgumentParser(); ap.add_argument("out", nargs="?", help="file di uscita, come ritocco della pipeline"); ap.add_argument("--obj", default="basajaun"); ap.add_argument("--save")
ap.add_argument("--knee", type=float, default=0.28, help="quota del ginocchio in frazione dell'altezza")
ap.add_argument("--keep_r", type=float, default=0.37, help="raggio attorno all'asse di ogni gamba che non si tocca (m)")
ap.add_argument("--z_min", type=float, default=0.14, help="sotto questa quota non si taglia (piedi)")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])

ob = bpy.data.objects[a.obj]; me = ob.data; mw = ob.matrix_world; mi = mw.inverted()
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
co = np.array([mw @ v.co for v in bm.verts]); H = co[:, 2].max() - co[:, 2].min(); zk = co[:, 2].min() + a.knee * H

# asse di ogni gamba per fasce di quota: centro dei vertici vicini al centro stimato della gamba
axes = {}
for s in (-1, 1):
    c = np.array([0.38 * s, -0.28])
    for z in np.arange(a.z_min, zk + 0.1, 0.05):
        b = co[(co[:, 2] >= z) & (co[:, 2] < z + 0.05)][:, :2]
        for _ in range(3):
            near = b[np.linalg.norm(b - c, axis=1) < 0.4]
            if len(near): c = near.mean(0)
        axes[(s, round(z, 2))] = c.copy()

def leg_dist(p):
    z = max(a.z_min, min(p[2], zk)); zz = round(a.z_min + 0.05 * math.floor((z - a.z_min) / 0.05), 2)
    return min(np.linalg.norm(p[:2] - axes.get((s, zz), axes[(s, round(a.z_min, 2))])) for s in (-1, 1))

def cut_z(p):                                                   # bordo a frangia: onda irregolare attorno al corpo
    ang = math.atan2(p[1], p[0])
    return zk + 0.06 * math.sin(7 * ang) + 0.04 * math.sin(13 * ang + 1.3)

drop = set()
for v, p in zip(bm.verts, co):
    if a.z_min < p[2] < cut_z(p) and leg_dist(p) > a.keep_r:
        drop.add(v.index)
faces = [f for f in bm.faces if all(v.index in drop for v in f.verts)]
n_del = len(faces)
bmesh.ops.delete(bm, geom=faces, context='FACES_ONLY')
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')

# tiene solo il pezzo piu' grande (toglie l'orlo del mantello rimasto a terra)
bm.verts.ensure_lookup_table(); seen = set(); islands = []
for v in bm.verts:
    if v in seen: continue
    st = [v]; isl = []; seen.add(v)
    while st:
        x = st.pop(); isl.append(x)
        for e in x.link_edges:
            y = e.other_vert(x)
            if y not in seen: seen.add(y); st.append(y)
    islands.append(isl)
islands.sort(key=len, reverse=True)
loose = [v for isl in islands[1:] for v in isl]
bmesh.ops.delete(bm, geom=loose, context='VERTS')

# i bordi che si toccano in un vertice (a farfalla) darebbero tappi non-manifold: si allarga il buco li' finche' sono semplici
for _ in range(6):
    pinch = [v for v in bm.verts if sum(1 for e in v.link_edges if e.is_boundary) > 2]
    if not pinch: break
    bmesh.ops.delete(bm, geom=list({f for v in pinch for f in v.link_faces}), context='FACES_ONLY')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
# chiude i bordi aperti del guscio tagliato
bnd = [e for e in bm.edges if e.is_boundary]
res = bmesh.ops.holes_fill(bm, edges=bnd, sides=0)
fill = set(res["faces"])
tri = bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
fill = {f for f in bm.faces if f.is_valid and (f in fill)} | {f for f in tri["faces"]}
def dedupe():                                                  # facce doppie (stessi vertici): ne resta una
    seen = {}; kill = []
    for f in bm.faces:
        k = frozenset(v.index for v in f.verts)
        if k in seen: kill.append(f if f in fill else seen[k])
        else: seen[k] = f
    bmesh.ops.delete(bm, geom=list(set(kill)), context='FACES_ONLY')
for _ in range(8):                                             # tappi che creano spigoli con piu' di 2 facce: rifatti
    bm.verts.ensure_lookup_table(); dedupe()
    nm = [e for e in bm.edges if len(e.link_faces) > 2]
    if not nm: break
    ring = {v for e in nm for v in e.verts} | {v for e in bm.edges if e.is_boundary for v in e.verts}
    bmesh.ops.delete(bm, geom=list({f for v in ring for f in v.link_faces}), context='FACES_ONLY')   # allarga il buco di un anello
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    for _ in range(6):
        pinch = [v for v in bm.verts if sum(1 for e in v.link_edges if e.is_boundary) > 2]
        if not pinch: break
        bmesh.ops.delete(bm, geom=list({f for v in pinch for f in v.link_faces}), context='FACES_ONLY')
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    r2 = bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
    t2 = bmesh.ops.triangulate(bm, faces=[f for f in r2["faces"] if len(f.verts) > 3])
    fill |= set(r2["faces"]) | set(t2["faces"])
# pulizia finale: pezzetti staccati dai tappi rifatti, poi gli ultimi bordi aperti
def islands_of(bm):
    bm.verts.ensure_lookup_table(); seen = set(); out = []
    for v in bm.verts:
        if v in seen: continue
        st = [v]; isl = []; seen.add(v)
        while st:
            x = st.pop(); isl.append(x)
            for e in x.link_edges:
                y = e.other_vert(x)
                if y not in seen: seen.add(y); st.append(y)
        out.append(isl)
    return sorted(out, key=len, reverse=True)
for _ in range(3):
    isl = islands_of(bm)
    if len(isl) > 1: bmesh.ops.delete(bm, geom=[v for i in isl[1:] for v in i], context='VERTS')
    bnd = [e for e in bm.edges if e.is_boundary]
    if not bnd: break
    r3 = bmesh.ops.holes_fill(bm, edges=bnd, sides=0)
    t3 = bmesh.ops.triangulate(bm, faces=[f for f in r3["faces"] if len(f.verts) > 3])
    new_f = set(r3["faces"]) | set(t3["faces"]); fill |= new_f
    nm = [e for e in bm.edges if len(e.link_faces) > 2]
    if nm: bmesh.ops.delete(bm, geom=list({f for e in nm for f in e.link_faces if f in new_f}), context='FACES_ONLY')
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

def bad_edges():                                               # spigoli dove le due facce girano nello stesso verso
    out = []
    for e in bm.edges:
        if len(e.link_faces) != 2: continue
        f1, f2 = e.link_faces; v0, v1 = e.verts
        d = []
        for f in (f1, f2):
            vs = list(f.verts); i = vs.index(v0)
            d.append(vs[(i + 1) % len(vs)] is v1)
        if d[0] == d[1]: out.append(e)
    return out
for _ in range(6):                                             # i tappi dei bordi possono uscire girati: li si gira uno a uno
    be = bad_edges()
    if not be: break
    flip = {f for e in be for f in e.link_faces if f in fill}
    if not flip: break
    bmesh.ops.reverse_faces(bm, faces=list(flip))
bm.to_mesh(me); bm.free(); me.update()
bm2 = bmesh.new(); bm2.from_mesh(me)
info = {"ginocchio_m": round(float(zk), 2), "facce_tolte": n_del, "pezzi_staccati_tolti": len(islands) - 1,
        "bordi_chiusi": len(res["faces"]), "boundary_edges": sum(1 for e in bm2.edges if e.is_boundary),
        "tris": sum(len(p.vertices) - 2 for p in me.polygons)}
bm2.free()
if a.save or a.out: bpy.ops.wm.save_as_mainfile(filepath=a.save or a.out)
print("RESULT " + json.dumps(info))
