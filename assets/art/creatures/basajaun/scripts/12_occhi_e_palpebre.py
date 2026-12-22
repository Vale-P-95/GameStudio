"""Basajaun: occhi separati dentro le orbite modellate dalla base (stessi per i tre LOD).
Il fondo dell'orbita arretra dietro il bulbo; le palpebre della base coprono il bulbo, quindi il taglio dell'occhio e' il suo.
Uso: blender -b basajaun.blend --python 12_occhi_e_palpebre.py -- textures/T_Basajaun_Occhi.png basajaun.blend"""
import bpy, bmesh, sys, math, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
tex, save = sys.argv[-2:]
C = [(-0.0895, 3.1790), (0.0740, 3.1790)]; A, B = 0.034, 0.0125; R = 0.046; IRIS = 0.0135; ARR = 0.035
for o in list(bpy.data.objects):
    if '_Occhio_' in o.name: bpy.data.objects.remove(o)
ob = bpy.data.objects['basajaun']; mw = ob.matrix_world
def bvh(o): b = bmesh.new(); b.from_mesh(o.data); b.transform(o.matrix_world); return BVHTree.FromBMesh(b), b
t, _b = bvh(ob); front = []; O = Vector((0, 1, 0))
def prof(u):
    "contorno della palpebra: angolo -> (dx, dz); sopra piu' bombata, angoli stretti"
    c, q = math.cos(u), math.sin(u); return A * c, (B * 1.05 if q > 0 else B * 0.80) * math.copysign(abs(q) ** 1.15, q)
def dentro(dx, dz, k=1.0):
    if abs(dx) >= A * k: return False
    q = math.sqrt(1 - (dx / (A * k)) ** 2) ** 1.15; return -B * .80 * k * q < dz < B * 1.05 * k * q
def liscia(y, n=6):
    for _ in range(n): y = (np.roll(y, 1) + 2 * y + np.roll(y, -1)) / 4
    return y
U = np.linspace(0, 2 * math.pi, 64, endpoint=False); bordi = []
for cx, cz in C:
    ys = [h.y for a in np.linspace(-.8, .8, 9) for b in np.linspace(-.7, .7, 5) for h in [t.ray_cast(Vector((cx + a * A, -10, cz + b * B)), O)[0]] if h]
    front.append(np.percentile(ys, 40)); print("ORBITA", cx, np.percentile(ys, [0, 25, 50, 75, 100]).round(4))
    e = np.array([t.ray_cast(Vector((cx + prof(u)[0] * 1.08, -10, cz + prof(u)[1] * 1.15)), O)[0].y for u in U])
    med = np.array([np.median(np.take(e, range(i - 4, i + 5), mode='wrap')) for i in range(64)]); bordi.append(liscia(med))
# LOD0: triangoli piu' fitti attorno alle orbite, cosi' il taglio non e' a denti
b0 = bmesh.new(); b0.from_mesh(ob.data); inv = mw.inverted()
for _ in range(2):
    ed = set()
    for f in b0.faces:
        w = mw @ f.calc_center_median()
        if any(((w.x - cx) / (A * 1.35)) ** 2 + ((w.z - cz) / (B * 1.9)) ** 2 < 1 and abs(w.y - y) < .03 for (cx, cz), y in zip(C, front)): ed.update(f.edges)
    ed = [e for e in ed if e.calc_length() > .003]; bmesh.ops.subdivide_edges(b0, edges=ed, cuts=1, use_grid_fill=True)
bmesh.ops.triangulate(b0, faces=[f for f in b0.faces if len(f.verts) > 3]); b0.to_mesh(ob.data); b0.free(); print("LOD0", len(ob.data.polygons))
for o in [bpy.data.objects[n] for n in ('basajaun', 'basajaun_LOD1', 'basajaun_LOD2')]:
    n = 0; inv = o.matrix_world.inverted()
    for v in o.data.vertices:
        w = o.matrix_world @ v.co
        for (cx, cz), y in zip(C, front):
            if dentro(w.x - cx, w.z - cz) and abs(w.y - y) < 0.022: w.y += ARR; v.co = inv @ w; n += 1; break
    o.data.update(); print("ARRETRATI", o.name, n)
# texture: sfera vista di fronte, u/v = posizione / (2R)
N = 1024; yy, xx = np.mgrid[0:N, 0:N]; X = (xx + .5 - N / 2) / (N / 2) * R; Z = (yy + .5 - N / 2) / (N / 2) * R; r = np.hypot(X, Z)
h = lambda s: np.array([int(s[i:i + 2], 16) / 255 for i in (0, 2, 4)])
st = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
img = np.ones((N, N, 3)) * h('E2D2BC'); img *= (1 - .28 * st(.002, .014, Z))[..., None]                     # ombra della palpebra
img = img * (1 - .25 * st(.018, .034, np.abs(X))[..., None] * (1 - h('E09A86')))
ang = np.arctan2(Z, X); fib = .5 + .5 * np.sin(ang * 46 + 3 * np.sin(ang * 7)); q = r / IRIS
iris = h('5A3520') * (1.05 + .35 * st(.2, -1, Z / IRIS) + .16 * fib * st(.35, .8, q))[..., None]; iris *= (1 - .55 * st(.8, 1, q))[..., None]
k = st(IRIS + .0004, IRIS - .0004, r)[..., None]; img = img * (1 - k) + iris * k
k = st(.0064, .0056, r)[..., None]; img = img * (1 - k) + h('140C09') * k
k = st(.0029, .0022, np.hypot(X - .0045, Z - .0042))[..., None]; img = img * (1 - k) + h('FFF6E8') * k
k = .45 * st(.0017, .0010, np.hypot(X + .0050, Z + .0048))[..., None]; img = img * (1 - k) + h('FFF6E8') * k
img[:110, :110] = h('A8705C'); img[-110:, :110] = h('8A5746')      # angoli liberi: pelle delle palpebre (sotto, sopra)
im = bpy.data.images.get('T_Basajaun_Occhi')
if im: bpy.data.images.remove(im)
im = bpy.data.images.new('T_Basajaun_Occhi', N, N); im.pixels.foreach_set(np.dstack([np.clip(img, 0, 1), np.ones((N, N))]).astype(np.float32).ravel()); im.filepath_raw = tex; im.file_format = 'PNG'; im.save(); im.pack()
m = bpy.data.materials.get('M_Basajaun_Occhi') or bpy.data.materials.new('M_Basajaun_Occhi'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
p = nt.nodes.new('ShaderNodeBsdfPrincipled'); o_ = nt.nodes.new('ShaderNodeOutputMaterial'); x = nt.nodes.new('ShaderNodeTexImage'); x.image = im
nt.links.new(x.outputs[0], p.inputs['Base Color']); nt.links.new(p.outputs[0], o_.inputs[0]); p.inputs['Roughness'].default_value = .25
m2 = m.copy() if 'M_Basajaun_Palpebre' not in bpy.data.materials else bpy.data.materials['M_Basajaun_Palpebre']; m2.name = 'M_Basajaun_Palpebre'   # pelle opaca: lucida come il bulbo rifletterebbe il cielo
q_ = next(n for n in m2.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); q_.inputs['Roughness'].default_value = .85; q_.inputs['Specular IOR Level'].default_value = .2
for (cx, cz), y, s, yb in zip(C, front, 'RL', bordi):
    b = bmesh.new(); bmesh.ops.create_uvsphere(b, u_segments=64, v_segments=48, radius=R); uv = b.loops.layers.uv.new('UVMap')
    bmesh.ops.delete(b, geom=[v for v in b.verts if v.co.y > .012 or ((v.co.x / (A * 1.12)) ** 2 + ((v.co.z + .002) / (B * 1.35)) ** 2 > 1)], context='VERTS')
    for f in b.faces:
        f.smooth = True
        for l in f.loops: l[uv].uv = (.5 + l.vert.co.x / (2 * R), .5 + l.vert.co.z / (2 * R))
    # palpebre: cordone chiuso lungo il taglio dell'occhio, sopra piu' spesso
    cy = y - .003 + R; ring = []; K = 10
    P = []
    for u, q in zip(U, yb):
        dx, dz = prof(u); sy = cy - math.sqrt(max(R * R - dx * dx - (dz - .002) ** 2, 0)); P.append((dx, min(sy, q + .001), dz - .002))
    yy_ = liscia(np.array([p[1] for p in P]), 4); P = [Vector((p[0], q - cy, p[2])) for p, q in zip(P, yy_)]
    for i, u in enumerate(U):
        T = (P[(i + 1) % 64] - P[i - 1]).normalized(); N1 = T.cross(O).normalized(); N2 = T.cross(N1)
        rr = .0030 + .0022 * max(math.sin(u), 0) ** .5; ring.append([b.verts.new(P[i] + (N1 * math.cos(j * 2 * math.pi / K) + N2 * math.sin(j * 2 * math.pi / K)) * rr) for j in range(K)])
    for i, u in enumerate(U):
        for j in range(K):
            f = b.faces.new((ring[i][j], ring[(i + 1) % 64][j], ring[(i + 1) % 64][(j + 1) % K], ring[i][(j + 1) % K])); f.smooth = True; f.material_index = 1
            for l, (p, q) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))): l[uv].uv = (.02 + .06 * p / 64, (.93 if math.sin(u + .05) > 0 else .02) + .05 * q / K)
    bmesh.ops.delete(b, geom=[e for e in b.edges if not e.link_faces], context='EDGES'); bmesh.ops.recalc_face_normals(b, faces=b.faces)
    me = bpy.data.meshes.new(f'basajaun_Occhio_{s}'); b.to_mesh(me); b.free(); me.materials.append(m); me.materials.append(m2)
    e = bpy.data.objects.new(me.name, me); e.location = (cx, y - .003 + R, cz + .002); ob.users_collection[0].objects.link(e)
bpy.ops.wm.save_as_mainfile(filepath=save)
