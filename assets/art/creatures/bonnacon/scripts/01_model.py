"""Bonnacon - modello stilizzato (Blender 5.3, metri, fronte verso -Y).
Uso: blender --background --python 01_model.py -- <out.blend>
Le misure sono a occhio dal concept 2 (pittorico) e 1 (low-poly); tutto cio' che
i concept non mostrano (retro, pancia) e' inferito.
"""
import bpy, bmesh, math, random, sys
from mathutils import Vector, Quaternion, Matrix
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "//bonnacon.blend"
random.seed(7)

bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
scn.unit_settings.system = 'METRIC'
scn.unit_settings.scale_length = 1.0

def link(obj, coll=None):
    (coll or scn.collection).objects.link(obj)
    return obj

def coll(name):
    c = bpy.data.collections.new(name); scn.collection.children.link(c); return c

C_MESH = coll("Bonnacon")

def apply_all(obj):
    dg = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(ev)
    new = bpy.data.objects.new(obj.name, me)
    new.matrix_world = obj.matrix_world.copy()
    for c in obj.users_collection:
        c.objects.link(new)
    old_name = obj.name
    bpy.data.objects.remove(obj)
    new.name = old_name
    return new

# ---------------------------------------------------------------- corpo (metaball)
mb = bpy.data.metaballs.new("MB_Corpo")
mb.resolution = 0.04
mb.render_resolution = 0.04
mb.threshold = 0.6
mbo = link(bpy.data.objects.new("Corpo", mb), C_MESH)

def ell(co, size, rot=None, r=1.0, stiff=2.0):
    e = mb.elements.new(type='ELLIPSOID')
    e.co = co; e.radius = r; e.stiffness = stiff
    e.size_x, e.size_y, e.size_z = size
    if rot: e.rotation = rot
    return e

def cap(a, b, r, stiff=2.0):
    a, b = Vector(a), Vector(b)
    e = mb.elements.new(type='CAPSULE')
    d = b - a
    e.co = (a + b) / 2
    e.radius = r
    e.size_x = d.length / 2
    e.rotation = Vector((1, 0, 0)).rotation_difference(d.normalized())
    e.stiffness = stiff
    return e

pitch = lambda deg: Quaternion((1, 0, 0), math.radians(deg))
# tronco: spalle massicce, gobba al garrese, barile, groppa
K = 1.32   # compensa il ritiro della superficie dei metaball (soglia 0.6)
def E(co, size, rot=None): return ell(co, tuple(K * v for v in size), rot)
E((0, -0.55, 1.20), (0.58, 0.62, 0.62))        # petto/spalle
E((0, -0.50, 1.46), (0.45, 0.55, 0.38))        # gobba al garrese
E((0, 0.15, 1.18), (0.55, 0.80, 0.56))         # barile
E((0, 0.85, 1.22), (0.50, 0.45, 0.48))         # groppa
E((0, -0.05, 0.92), (0.44, 0.72, 0.32))        # ventre
# collo e testa
E((0, -1.05, 1.34), (0.42, 0.42, 0.46), pitch(-20))
E((0, -1.48, 1.18), (0.36, 0.36, 0.34), pitch(35))   # cranio
E((0, -1.72, 0.96), (0.28, 0.21, 0.23), pitch(20))   # muso
# zampe (anteriori dritte, posteriori con garretto)
for sx in (-1, 1):
    x = 0.36 * sx
    cap((x, -0.60, 1.05), (x, -0.60, 0.58), 0.30)
    cap((x, -0.60, 0.62), (x, -0.62, 0.17), 0.20)
    cap((x, 0.82, 1.05), (x, 1.00, 0.58), 0.31)
    cap((x, 1.00, 0.62), (x, 0.96, 0.17), 0.20)
# la coda e' un tubo a parte (vedi sotto): nei metaball veniva assorbita dalla groppa

body = apply_all(mbo)
rm = body.modifiers.new("Remesh", 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = 0.03
sm = body.modifiers.new("Smooth", 'SMOOTH'); sm.factor = 0.6; sm.iterations = 6
body = apply_all(body)

# orecchie (unite al corpo dopo il decimate)
def ear(sx):
    me = bpy.data.meshes.new("Orecchio")
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=1.0)
    bmesh.ops.scale(bm, vec=(0.15, 0.05, 0.075), verts=bm.verts)
    bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(-25 * sx), 3, 'Y') @ Matrix.Rotation(math.radians(20 * sx), 3, 'Z'), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(0.40 * sx, -1.38, 1.32), verts=bm.verts)
    bm.to_mesh(me); bm.free()
    return link(bpy.data.objects.new("Orecchio", me), C_MESH)

dec = body.modifiers.new("Decimate", 'DECIMATE')
tris_now = sum(len(p.vertices) - 2 for p in body.data.polygons)
dec.ratio = min(1.0, 7000 / max(1, tris_now))
body = apply_all(body)
def bvh_of(obj):
    bm = bmesh.new(); bm.from_mesh(obj.data); bm.transform(obj.matrix_world)
    t = BVHTree.FromBMesh(bm); bm.free(); return t
bvh = bvh_of(body)
ears = [ear(-1), ear(1)]
for e in ears:
    e.select_set(True)
bpy.context.view_layer.objects.active = body
body.select_set(True)
bpy.ops.object.join()
body = bpy.context.view_layer.objects.active
for p in body.data.polygons: p.use_smooth = True

# BVH per proiettare criniera/occhi sulla superficie


# ---------------------------------------------------------------- curve helper
def tube(name, pts, radii, depth, res_u=3, bev_res=1, collection=C_MESH, caps=True):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
    cu.bevel_depth = depth; cu.bevel_resolution = bev_res; cu.resolution_u = res_u
    cu.use_fill_caps = caps
    sp = cu.splines.new('NURBS'); sp.points.add(len(pts) - 1)
    for p, co, r in zip(sp.points, pts, radii):
        p.co = (*co, 1.0); p.radius = r
    sp.use_endpoint_u = True; sp.order_u = min(4, len(pts))
    return link(bpy.data.objects.new(name, cu), collection)

def join(objs, name):
    objs = [apply_all(o) for o in objs]
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; o.name = name; o.data.name = name
    for p in o.data.polygons: p.use_smooth = True
    return o

# ---------------------------------------------------------------- corna a spirale
horns = []
for sx in (-1, 1):
    root = Vector((0.20 * sx, -1.42, 1.50))
    c = Vector((0.42 * sx, -1.32, 1.52))
    pts = [root, Vector((0.30 * sx, -1.44, 1.58))]
    n = 9
    for i in range(n):
        t = i / (n - 1)
        th = math.radians(-60 + 300 * t)        # davanti-alto -> dietro -> giu' -> avanti (verso l'orecchio)
        rho = 0.20 * (1 - 0.45 * t)
        pts.append(Vector((c.x + 0.10 * sx * t, c.y + rho * math.sin(th), c.z + rho * math.cos(th))))
    radii = [1.0, 0.95] + [0.9 * (1 - 0.85 * (i / (n - 1))) for i in range(n)]
    horns.append(tube("Corno", pts, radii, 0.09, res_u=4, bev_res=2))
corna = join(horns, "Corna")

# ---------------------------------------------------------------- zoccoli
hooves = []
for sx in (-1, 1):
    for y in (-0.62, 0.96):
        me = bpy.data.meshes.new("Zoccolo"); bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=0.18, radius2=0.14, depth=0.15)
        bmesh.ops.translate(bm, vec=(0.36 * sx, y, 0.075), verts=bm.verts)
        bm.to_mesh(me); bm.free()
        hooves.append(link(bpy.data.objects.new("Zoccolo", me), C_MESH))
zoccoli = join(hooves, "Zoccoli")

# ---------------------------------------------------------------- occhi
eyes = []
for sx in (-1, 1):
    hit = bvh.ray_cast(Vector((0.8 * sx, -1.62, 1.24)), Vector((-sx, 0, 0)))
    loc = hit[0] if hit[0] else Vector((0.22 * sx, -1.66, 1.2))
    me = bpy.data.meshes.new("Occhio"); bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=0.042)
    bmesh.ops.translate(bm, vec=loc - Vector((0.012 * sx, 0, 0)), verts=bm.verts)
    bm.to_mesh(me); bm.free()
    eyes.append(link(bpy.data.objects.new("Occhio", me), C_MESH))
occhi = join(eyes, "Occhi")

# ---------------------------------------------------------------- criniera a ciocche
def surf(p):
    loc, nor, _, _ = bvh.find_nearest(p)
    return loc, nor

locks = []
def drape(root, nor, length, sx, r, back=0.10):
    pts = [root - nor * 0.03]
    p = root + nor * 0.10 + Vector((0, 0.02, 0.05))
    pts.append(p)
    n_seg = 3
    for i in range(n_seg):
        guess = pts[-1] + Vector((0.04 * sx, back / n_seg, -length / n_seg))
        loc, nn = surf(guess)
        lift = 0.09 * (1 - (i + 1) / (n_seg + 1)) + 0.03
        pts.append(loc + nn * lift)
    locks.append(tube("Ciocca", pts, [1.0, 1.0, 0.8, 0.5, 0.06], r, res_u=2, bev_res=0, caps=False))
crest = [(-1.42, 1.55), (-1.2, 1.65), (-0.95, 1.75), (-0.7, 1.85), (-0.45, 1.9), (-0.2, 1.85)]
def crest_at(u):
    f = u * (len(crest) - 1); i = min(int(f), len(crest) - 2); t = f - i
    return crest[i][0] * (1 - t) + crest[i + 1][0] * t, crest[i][1] * (1 - t) + crest[i + 1][1] * t
for k in range(175):
    u = random.random()
    y, z = crest_at(u)
    a = math.radians(random.uniform(-110, 110))
    root, nor = surf(Vector((0.9 * math.sin(a), y, z - 0.45 + 0.45 * math.cos(a))))
    if root.y < -1.30 or root.z < 0.95:
        continue
    sx = 1 if root.x >= 0 else -1
    length = random.uniform(0.75, 1.25) * (1.15 - 0.4 * u)
    drape(root, nor, length, sx, random.uniform(0.09, 0.13))
# ciuffo sulla fronte, tra le corna
for k in range(12):
    x = random.uniform(-0.17, 0.17)
    root, nor = surf(Vector((x, -1.45, 1.80)))
    p1 = root + nor * 0.08 + Vector((0, -0.05, 0.03))
    p2 = p1 + Vector((x * 0.5, -0.13, -0.12))
    loc, nn = surf(p2 + Vector((x * 0.3, -0.05, -0.18)))
    locks.append(tube("Ciocca", [root - nor * 0.02, p1, p2, loc + nn * 0.04], [1.0, 0.85, 0.5, 0.05], random.uniform(0.05, 0.07), res_u=2))
# fiocco della coda: attaccato all'estremita' reale della coda
# coda corta e grossa: tubo rastremato unito al corpo
TAIL = [Vector((0, 1.05, 1.42)), Vector((0, 1.30, 1.38)), Vector((0, 1.46, 1.20)), Vector((0, 1.52, 1.00))]
coda = tube("Coda", TAIL, [1.0, 0.9, 0.75, 0.65], 0.12, res_u=3, bev_res=1)
tail_tip = TAIL[-1]
for k in range(9):
    a = 2 * math.pi * k / 9
    off = Vector((0.06 * math.cos(a), 0.06 * math.sin(a), 0))
    p0 = tail_tip + off + Vector((0, -0.02, 0.10))
    p1 = p0 + Vector((off.x, 0.04 + off.y, -0.18))
    p2 = p1 + Vector((off.x * 0.5, 0.03, -0.20))
    locks.append(tube("Ciocca", [p0, p1, p2], [1.0, 0.6, 0.05], 0.06, res_u=2))
criniera = join(locks, "Criniera")
coda = apply_all(coda)
bpy.ops.object.select_all(action='DESELECT'); coda.select_set(True); body.select_set(True)
bpy.context.view_layer.objects.active = body; bpy.ops.object.join(); body = bpy.context.view_layer.objects.active
for p in body.data.polygons: p.use_smooth = True

# ---------------------------------------------------------------- scala: garrese a 1,8 m
def max_z_near_withers(obj):
    zs = [(obj.matrix_world @ v.co).z for v in obj.data.vertices if -0.8 < (obj.matrix_world @ v.co).y < -0.2 and abs(v.co.x) < 0.15]
    return max(zs)
h = max_z_near_withers(body)
s = 1.8 / h
for o in (body, corna, zoccoli, occhi, criniera):
    o.data.transform(Matrix.Scale(s, 4))
print("SCALE", s, "garrese prima", h)

# ---------------------------------------------------------------- maschere vertex color (corpo)
from mathutils import noise
def smooth(e0, e1, x):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0))); return t * t * (3 - 2 * t)
attr = body.data.color_attributes.new("Maschera", 'FLOAT_COLOR', 'POINT')
for i, v in enumerate(body.data.vertices):
    p = v.co
    n = noise.noise(p * 3.0) * 0.18
    char = smooth(0.25 * s, 0.65 * s, p.y + n)            # posteriore annerito
    char = max(char, smooth(0.7 * s, 0.9 * s, p.y) * smooth(0.6 * s, 0.2 * s, p.z))
    muzzle = smooth(-1.80 * s, -1.98 * s, p.y)
    attr.data[i].color = (char, muzzle, 0.0, 1.0)
body.data.color_attributes.active_color = attr

# ---------------------------------------------------------------- UV
for o in (body, corna, zoccoli, criniera):
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.01)
    bpy.ops.object.mode_set(mode='OBJECT')

tot = 0
for o in C_MESH.objects:
    t = sum(len(p.vertices) - 2 for p in o.data.polygons); tot += t
    print("TRIS", o.name, t)
print("TRIS_TOTALE", tot)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
