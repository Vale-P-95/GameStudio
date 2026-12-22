"""Basajaun: rametti di abete con gli aghi, modellati, nei punti in cui li ha la tavola (la base aveva fatto solo i legnetti).

Ogni rametto e' un asse con germogli laterali a coppie e aghi piatti a rombo. Le posizioni (attacco e punta) sono lette dalle
viste della tavola, in pixel; il rametto si adagia sul pelo seguendo il piano della superficie sotto di lui.
LOD0 completo, LOD1 un ago si' e uno no, LOD2 pochi aghi grandi. Oggetti: basajaun_Rametti, basajaun_LOD1_Rametti, basajaun_LOD2_Rametti.

Uso: blender -b basajaun.blend --python 14_rametti_di_abete.py -- textures/T_Basajaun_Rametti.png basajaun.blend
"""
import math, os, random, sys
import bpy, bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
tex, save = sys.argv[-2:]; PXM, TOP = 209.0, 68.0                       # pixel per metro e riga della testa nella tavola
FRONTE = [((235, 200), (165, 200)), ((285, 190), (212, 165)), ((262, 255), (238, 335)), ((170, 285), (108, 330)), ((150, 345), (90, 395)),
          ((222, 350), (198, 440)), ((245, 470), (205, 560)), ((205, 500), (175, 585)), ((425, 195), (498, 165)), ((465, 205), (538, 212)),
          ((447, 250), (455, 335)), ((535, 295), (597, 330)), ((555, 345), (608, 392)), ((455, 465), (492, 550)), ((485, 535), (515, 620)),
          ((230, 590), (212, 670)), ((460, 610), (480, 690))]
RETRO = [((1180, 212), (1125, 205)), ((1240, 215), (1205, 292)), ((1400, 215), (1472, 218)), ((1420, 240), (1448, 315)), ((1240, 420), (1205, 525)),
         ((1212, 560), (1185, 645)), ((1375, 540), (1390, 632)), ((1435, 455), (1447, 548)), ((1160, 300), (1105, 350)), ((1480, 300), (1530, 350)),
         ((1330, 560), (1318, 640)), ((1170, 470), (1150, 550)), ((1470, 590), (1490, 660))]
FIANCO = [((850, 215), (895, 185)), ((848, 325), (892, 400)), ((945, 455), (950, 545)), ((912, 535), (945, 632)), ((890, 225), (935, 290)), ((960, 330), (975, 410))]
VISTE = [("fronte", FRONTE, 350, Vector((1, 0, 0)), Vector((0, 1, 0))), ("retro", RETRO, 1318, Vector((-1, 0, 0)), Vector((0, -1, 0))),
         ("fianco +X", FIANCO, 850, Vector((0, 1, 0)), Vector((-1, 0, 0))), ("fianco -X", FIANCO, 850, Vector((0, 1, 0)), Vector((1, 0, 0)))]
ob = bpy.data.objects['basajaun']; mw = ob.matrix_world; P = [mw @ v.co for v in ob.data.vertices]
bv = BVHTree.FromPolygons(P, [p.vertices[:] for p in ob.data.polygons]); H = max(p.z for p in P)
Q = np.array(P); q = Q[(Q[:, 2] > .3 * H)]; yc = (q[:, 1].min() + q[:, 1].max()) / 2
for o in list(bpy.data.objects):
    if o.name.endswith('_Rametti'): bpy.data.objects.remove(o)

# texture: quattro strisce (legno, ago scuro, ago medio, ago chiaro), dalla base (v=0) alla punta (v=1)
N = 256; img = np.zeros((N, N, 4), np.float32); img[..., 3] = 1; h = lambda s: np.array([int(s[i:i + 2], 16) / 255 for i in (0, 2, 4)])
v = np.linspace(0, 1, N)[:, None, None]; rng = np.random.default_rng(3)
for k, (a, b) in enumerate((("5E4430", "8A6A48"), ("3B4218", "5C6428"), ("454D1E", "6B732F"), ("525A28", "80873C"))):
    img[:, k * 64:(k + 1) * 64, :3] = h(a) * (1 - v) + h(b) * v
img[..., :3] *= 1 + .05 * rng.standard_normal((N, N, 1)); img[:, 95::64, :3] *= .85; img = np.clip(img, 0, 1)
im = bpy.data.images.new('T_Basajaun_Rametti', N, N); im.pixels.foreach_set(img.astype(np.float32).ravel()); im.filepath_raw = os.path.abspath(tex); im.file_format = 'PNG'; im.save(); im.pack()
m = bpy.data.materials.get('M_Basajaun_Rametti') or bpy.data.materials.new('M_Basajaun_Rametti'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
bs, ou, ti = nt.nodes.new('ShaderNodeBsdfPrincipled'), nt.nodes.new('ShaderNodeOutputMaterial'), nt.nodes.new('ShaderNodeTexImage'); ti.image = im
nt.links.new(ti.outputs[0], bs.inputs['Base Color']); nt.links.new(bs.outputs[0], ou.inputs[0]); bs.inputs['Roughness'].default_value = .85; m.use_backface_culling = False


def rametto(bm, uv, a, b, dx, dv, centro, lod, seme):
    """a, b: attacco e punta in metri nel piano della vista (orizzontale, quota)."""
    rnd = random.Random(seme); a, b = np.array(a), np.array(b); L = np.linalg.norm(b - a); t = (b - a) / L; n = np.array([-t[1], t[0]])
    # piano della superficie sotto il rametto, dai raggi della vista
    pt, pr = [], []
    for i in np.linspace(0, 1, 9):
        for j in (-.25, -.1, 0, .1, .25):
            w = a + t * L * i + n * L * j; o = centro + dx * w[0] + Vector((0, 0, w[1])) - dv * 6; r = bv.ray_cast(o, dv)
            if r[0]: pt.append((1, i, j)); pr.append(r[3])
    if len(pr) < 20: return 0
    A, d = np.array(pt), np.array(pr); ok = np.ones(len(d), bool)
    for _ in range(5): c = np.linalg.lstsq(A[ok], d[ok], rcond=None)[0]; e = d - A @ c; ok = np.abs(e) < max(.06, 1.5 * np.std(e[ok]))
    alza = np.percentile((A @ c - d)[ok], 70) + .012
    def punto(i, j, su=0.0):                                               # i lungo l'asse (0-1), j di lato (in unita' di L)
        w = a + t * L * i + n * L * j; dd = c[0] + c[1] * i + c[2] * j - alza - su + .05 * max(.2 - i, 0) / .2 - .10 * L * i * i * .6
        return centro + dx * w[0] + Vector((0, 0, w[1])) + dv * (dd - 6)
    f0 = len(bm.faces)
    def faccia(vs, us):
        f = bm.faces.new([bm.verts.new(x) for x in vs]); f.smooth = True
        for l, k in zip(f.loops, us): l[uv].uv = k
    curva = rnd.uniform(-.12, .12)
    def asse(i): return curva * i * (1 - i) * 2
    def ramo(p, q, r0, r1):                                                # legnetto a tre lati
        z = (q - p).normalized(); u = z.cross(dv).normalized(); w = z.cross(u); K = [(math.cos(k * 2.0944), math.sin(k * 2.0944)) for k in range(3)]
        A_ = [p + (u * x + w * y) * r0 for x, y in K]; B_ = [q + (u * x + w * y) * r1 for x, y in K]
        for k in range(3): faccia((A_[k], A_[(k + 1) % 3], B_[(k + 1) % 3], B_[k]), ((.02, .1), (.22, .1), (.22, .9), (.02, .9)))
    def ago(i, j, ang, lung, largh):                                       # rombo piatto, piegato un poco in fuori
        k = rnd.choice((1, 1, 2, 2, 2, 3)); u0, u1 = k * .25 + .03, k * .25 + .22; ca, sa = math.cos(ang), math.sin(ang)
        g = lambda x, y, su: punto(i + (x * ca - y * sa), j + (x * sa + y * ca), su)
        s = rnd.uniform(0, .010); z0 = rnd.uniform(0, .006); faccia((g(0, 0, z0), g(lung * .45, -largh, z0 + s), g(lung, 0, z0 + s * 1.8 + .004), g(lung * .45, largh, z0 + s + .001)), ((.5 * (u0 + u1), .02), (u0, .5), (.5 * (u0 + u1), .98), (u1, .5)))
    G = 6; X = [i / G for i in range(G + 1)]
    for p, q in zip(X, X[1:]): ramo(punto(p, asse(p), .004), punto(q, asse(q), .004), .0075 * (1.15 - p), .0075 * (1.15 - q))
    coppie = {0: 8, 1: 7, 2: 6}[lod]; passo = {0: 1, 1: 2, 2: 3}[lod]
    for k in range(coppie):
        i0 = .16 + .74 * k / (coppie - 1)
        for lato in (1, -1):
            i1 = i0 + rnd.uniform(-.02, .02); ang = lato * math.radians(rnd.uniform(38, 50)); ll = (.30 * (1 - i0) ** .7 + .07) * rnd.uniform(.85, 1.1)
            ca, sa = math.cos(ang), math.sin(ang); j0 = asse(i1)
            if lod < 2: ramo(punto(i1, j0, .004), punto(i1 + ll * ca, j0 + ll * sa, .006), .0035, .0015)
            na = max(int(ll / .030), 3)
            for z in range(0, na, passo):
                x = ll * (z + .6) / na; lg = (.066 - .022 * z / na) * rnd.uniform(.85, 1.15) * (1 + .25 * (passo - 1)); la = .0125 * (1 + .55 * (passo - 1))
                for s in (1, -1): ago(i1 + x * ca, j0 + x * sa, ang + s * math.radians(rnd.uniform(32, 46)), lg, la)
            ago(i1 + ll * ca, j0 + ll * sa, ang, .062, .012)
    for z in range(0, 14, passo):                                          # aghi sull'asse e punta
        x = .2 + .8 * z / 14
        for s in (1, -1): ago(x, asse(x), s * math.radians(rnd.uniform(30, 45)), .06, .0125 * (1 + .5 * (passo - 1)))
    ago(1, 0, 0, .08, .010); return len(bm.faces) - f0


for lod, nome in ((0, 'basajaun_Rametti'), (1, 'basajaun_LOD1_Rametti'), (2, 'basajaun_LOD2_Rametti')):
    bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap'); n = 0
    for iv, (vista, R, x0, dx, dv) in enumerate(VISTE):
        ce = Vector((0, 0, 0)) if iv < 2 else Vector((0, yc, 0))
        for ir, (a, b) in enumerate(R):
            f = rametto(bm, uv, *[((x - x0) / PXM, H - (y - TOP) / PXM) for x, y in (a, b)], dx, dv, ce, lod, 100 * iv + ir); n += f > 0
            if not f and lod == 0: print("saltato", vista, ir)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    me = bpy.data.meshes.new(nome); bm.to_mesh(me); bm.free(); me.materials.append(m); o = bpy.data.objects.new(nome, me); ob.users_collection[0].objects.link(o)
    print("RESULT", nome, "rametti", n, "tris", len(me.polygons))
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(save))
