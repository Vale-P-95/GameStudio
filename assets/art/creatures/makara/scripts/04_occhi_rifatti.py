"""Makara: occhi rifatti, modellati a parte, al centro dell'orbita, e orbita ripulita.

Gli occhi della prima versione erano piccoli e spostati verso l'angolo dell'orbita, mentre l'iride della proiezione
restava dipinta a pezzi sulla pelle dell'orbita: da vicino iride e pupilla sembravano sbriciolate. Qui:
1. ogni occhio e' una sfera nuova (raggio --raggio, schiacciata lungo lo sguardo a --schiaccia) con il centro dietro
   il bulbo modellato dell'orbita (--centri, punti sulla superficie del bulbo) e lo sguardo lungo --sguardo gradi;
2. texture dell'occhio dipinta per direzione: pupilla rotonda nera, iride arancio (--iride) con anello scuro e raggi
   leggeri, riflesso chiaro in alto, sclera calda, palpebra superiore color pelle scura (--palpebra);
3. sulla pelle, entro --orbita m dal centro di ogni occhio, i texel arancio o chiari (iride vecchia, macchia sopra
   l'occhio) si riempiono dai vicini grigi.
Uso: blender -b makara.blend --python 04_occhi_rifatti.py -- --save
"""
import bpy, bmesh, sys, os, argparse, math
import numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _texel3d import texel_positions, hsv, noise3
ap = argparse.ArgumentParser(); ap.add_argument("--obj", default="makara")
ap.add_argument("--centri", default="0.238,-1.634,1.302;-0.239,-1.626,1.300"); ap.add_argument("--sguardo", default="75;-75")
ap.add_argument("--raggio", type=float, default=0.031); ap.add_argument("--schiaccia", type=float, default=0.8)
ap.add_argument("--affiora", type=float, default=0.004, help="quanto la sfera sporge oltre il bulbo modellato")
ap.add_argument("--iride", default="#C98A2E"); ap.add_argument("--palpebra", default="#4A4540")
ap.add_argument("--orbita", type=float, default=0.065); ap.add_argument("--res", type=int, default=1024); ap.add_argument("--save", action="store_true")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
hexc = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32) ** 2.2
cent = [Vector([float(v) for v in c.split(",")]) for c in a.centri.split(";")]; yaw = [math.radians(float(v)) for v in a.sguardo.split(";")]
# 1. sfera dell'occhio (una mesh per i due occhi)
bm = bmesh.new(); bm.loops.layers.uv.new("UVMap"); bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=a.raggio, calc_uvs=True)
for v in bm.verts: v.co.y *= a.schiaccia
me = bpy.data.meshes.new("makara_Occhio"); bm.to_mesh(me); bm.free()
for p in me.polygons: p.use_smooth = True
old = [bpy.data.objects["makara_Occhio_L"], bpy.data.objects["makara_Occhio_R"]]; mat = old[0].data.materials[0]; me.materials.append(mat)
cols = old[0].users_collection
for o in old: bpy.data.objects.remove(o)
for name, c, yw in zip(("makara_Occhio_L", "makara_Occhio_R"), cent, yaw):
    out = Vector((math.sin(yw), -math.cos(yw), 0))                       # sguardo verso fuori
    o = bpy.data.objects.new(name, me)
    for col in cols: col.objects.link(o)
    o.rotation_euler = (0, 0, yw); o.location = c - out * (a.raggio * a.schiaccia - a.affiora)
# 2. texture per direzione locale (lo sguardo e' -Y locale)
N = a.res; tmp = bpy.data.objects.new("_tmp_occhio", me); bpy.context.scene.collection.objects.link(tmp)
pos = texel_positions(tmp, N, N); bpy.data.objects.remove(tmp)
q = pos / np.array([a.raggio, a.raggio * a.schiaccia, a.raggio], np.float32); q /= np.linalg.norm(q, axis=-1, keepdims=True) + 1e-9
th = np.arccos(np.clip(-q[..., 1], -1, 1)); phi = np.arctan2(q[..., 2], q[..., 0])
iris = hexc(a.iride); dark = iris * 0.35; scl = hexc("#E9DCC2"); lid = hexc(a.palpebra)
img = np.tile(scl, (N, N, 1))
ri = 0.86; rp = 0.30
t = np.clip(th / ri, 0, 1)[..., None]
ic = iris * (1.15 - 0.45 * t) * (1 + 0.08 * np.sin(phi * 23)[..., None] * (t > 0.3))   # piu' chiara al centro, raggi
ic = np.where((th > ri - 0.08)[..., None], dark + (ic - dark) * np.clip((ri - th) / 0.08, 0, 1)[..., None], ic)
img = np.where((th < ri)[..., None], ic, img)
img = np.where((th < rp)[..., None], np.array([0.01, 0.008, 0.006], np.float32), img)
hl = np.arccos(np.clip(q @ np.array([-0.35, -0.85, 0.40], np.float32) / np.linalg.norm([-0.35, -0.85, 0.40]), -1, 1))
img = np.where((hl < 0.10)[..., None], np.array([0.95, 0.93, 0.88], np.float32), img)
up = q[..., 2]; lw = np.clip((up - 0.55) / 0.08, 0, 1)[..., None]                       # palpebra superiore
img = img * (1 - lw) + lid * lw
img = np.nan_to_num(img, nan=0.5) ** (1 / 2.2)
im = mat.node_tree.nodes["Image Texture"].image if "Image Texture" in mat.node_tree.nodes else next(n.image for n in mat.node_tree.nodes if n.type == 'TEX_IMAGE')
im.scale(N, N); px = np.ones((N, N, 4), np.float32); px[..., :3] = img
im.pixels.foreach_set(px.ravel()); im.filepath_raw = bpy.path.abspath(im.filepath); im.file_format = 'PNG'; im.save()
# 3. orbita ripulita sulla pelle
ob = bpy.data.objects[a.obj]; bc_im = next(n.image for n in ob.data.materials[0].node_tree.nodes if n.type == 'TEX_IMAGE' and "_BC" in n.image.name)
W, H = bc_im.size; bc = np.array(bc_im.pixels[:], np.float32).reshape(H, W, 4); M = W; k = 1
P = texel_positions(ob, M, M); small = bc[::k, ::k, :3]
# texel delle facce dell'orbita, anche dove le UV si sovrappongono ad altro: si rasterizzano solo quelle facce
bmo = bmesh.new(); bmo.from_mesh(ob.data); mwo = ob.matrix_world
far_f = [f for f in bmo.faces if min((mwo @ f.calc_center_median() - c).length for c in cent) > a.orbita * 1.35]
bmesh.ops.delete(bmo, geom=far_f, context='FACES'); mo = bpy.data.meshes.new("_orb"); bmo.to_mesh(mo); bmo.free()
to = bpy.data.objects.new("_orb", mo); to.matrix_world = mwo; bpy.context.scene.collection.objects.link(to)
Porb = texel_positions(to, M, M); bpy.data.objects.remove(to); bpy.data.meshes.remove(mo)
orb_tex = ~np.isnan(Porb[..., 0])
hue, sat, val = hsv(small); L = small @ np.array([0.2126, 0.7152, 0.0722], np.float32)
near = np.zeros((M, M), bool)
for c in cent: near |= np.linalg.norm(np.nan_to_num(P, nan=9) - np.array(c), axis=-1) < a.orbita
grey = near & (sat < 0.22) & (L < 0.42)
orange = (hue > 0.02) & (hue < 0.16) & (sat > 0.28)
far = np.zeros((M, M), bool)
for c in cent: far |= np.linalg.norm(np.nan_to_num(P, nan=9) - np.array(c), axis=-1) < a.orbita * 1.35
bad = (near & ~grey) | (far & orange)
out = small.copy(); fill = grey.copy(); todo = bad.copy(); fill &= ~bad
for _ in range(200):
    acc = np.zeros_like(out); cnt = np.zeros((M, M), np.float32)
    for ax in (0, 1):
        for s in (-1, 1):
            f = np.roll(fill, s, ax); acc += np.roll(out, s, ax) * f[..., None]; cnt += f
    g = todo & (cnt > 0); out[g] = acc[g] / cnt[g, None]; fill |= g; todo &= ~g
    if not todo.any(): break
# il riempimento dai vicini lascia faccette piatte: sopra ci va la pelle scura della palpebra con una grana leggera
ring = grey & (near)
base = np.median(small[ring], axis=0) * 0.85 if ring.any() else hexc(a.palpebra)
gr = noise3(P, 0.006, 3)[..., None]; gr2 = noise3(P, 0.002, 7)[..., None]
skin = base[None, None, :] * (0.78 + 0.30 * gr + 0.14 * gr2)
out = np.where(bad[..., None], 0.35 * out + 0.65 * skin, out)
done = bad & fill
# resti arancio vicini in UV ma mappati altrove (UV sovrapposte): stessa pelle scura
zone = done.copy()
for _ in range(48):
    zone = zone | np.roll(zone, 1, 0) | np.roll(zone, -1, 0) | np.roll(zone, 1, 1) | np.roll(zone, -1, 1)
extra = (zone | orb_tex) & orange & ~done
out = np.where(extra[..., None], skin, out); done = done | extra
D = np.repeat(np.repeat(done, k, 0), k, 1); O = np.repeat(np.repeat(out, k, 0), k, 1)
bc[D, :3] = O[D]; bc_im.pixels.foreach_set(bc.ravel()); bc_im.filepath_raw = bpy.path.abspath(bc_im.filepath); bc_im.file_format = 'PNG'; bc_im.save()
if a.save: bpy.ops.wm.save_mainfile()
print("RESULT", {"texel_orbita_ripuliti": int(D.sum()), "occhi": [tuple(round(v, 3) for v in bpy.data.objects[n].location) for n in ("makara_Occhio_L", "makara_Occhio_R")]})
