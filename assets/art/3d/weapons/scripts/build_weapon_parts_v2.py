"""Build Wren's modular weapon parts, v2: medieval fantasy craft.
Usage: blender -b --factory-startup --python build_weapon_parts_v2.py -- <out_dir>

Source: the weapon sheet assets/art/concept/characters/wren/fantasy/wren_armi_fantasy.jpg
(village smiths and bookbinders: forged iron, oiled ash and oak, worn leather, bone,
brass, waxed linen). Same file names, sockets and grip origins as v1
(build_weapon_parts.py), so WeaponVisual and the clips need no change:
- metres; Blender +Y is the weapon's forward axis (Godot -Z after the Y-up export);
- a Haft's origin is where the hand grips it; it carries HeadSocket, BindingSocket
  and GraftSocket1..3;
- a Head and a Binding start at their own origin and grow along +Y.
v2 adds real silhouettes (bevelled blades with fullers, langets, rivets, spiral
leather wraps, guards, pommels, forged chain links) and small tileable painted
textures made here with numpy (wood grain along the weapon, hammered iron,
brushed steel, mottled leather, twisted cord), packed into each GLB.
Grafts are not rebuilt here: v1 still makes them."""
import bpy, bmesh, math, sys, os, zlib
import numpy as np
from mathutils import Vector, Matrix

OUT = sys.argv[-1]
os.makedirs(OUT, exist_ok=True)
TEX = 256

# ---------------------------------------------------------------- textures
def _pnoise(rng, sx, sy, size=TEX):
    """Tileable noise: white noise low-passed in frequency. sx/sy = feature size
    in pixels across u and along v (large sy = streaks along the weapon)."""
    w = rng.standard_normal((size, size))
    fy = np.fft.fftfreq(size)[:, None]; fx = np.fft.fftfreq(size)[None, :]
    g = np.exp(-((fx * sx) ** 2 + (fy * sy) ** 2) * 8.0)
    n = np.real(np.fft.ifft2(np.fft.fft2(w) * g))
    n -= n.mean(); n /= (n.std() + 1e-9)
    return n

def _uv_grid(size=TEX):
    v, u = np.mgrid[0:size, 0:size] / size
    return u, v

def make_texture(kind, base, seed):
    rng = np.random.default_rng(seed)
    base = np.array(base, dtype=np.float64)
    u, v = _uv_grid()
    if kind == 'wood':
        grain = _pnoise(rng, 1.5, 40) * 0.6 + _pnoise(rng, 6, 60) * 0.4
        rings = np.sin(u * 2 * math.pi * 6 + _pnoise(rng, 20, 30) * 1.5)
        shade = 1.0 + 0.10 * grain + 0.06 * rings + 0.05 * _pnoise(rng, 30, 30)
        knots = np.clip(_pnoise(rng, 18, 18) - 2.2, 0, None)
        shade -= knots * 0.35
    elif kind == 'iron':
        dents = _pnoise(rng, 14, 14)
        shade = 1.0 + 0.12 * dents + 0.05 * _pnoise(rng, 3, 3)
        shade -= np.clip(_pnoise(rng, 24, 24) - 1.4, 0, None) * 0.25   # dark scale patches
    elif kind == 'steel':
        shade = 1.0 + 0.06 * _pnoise(rng, 1, 50) + 0.05 * _pnoise(rng, 10, 10)
        shade += 0.05 * np.sin(u * 2 * math.pi * 3 + _pnoise(rng, 8, 40) * 2.5)  # pattern weld
    elif kind == 'leather':
        shade = 1.0 + 0.10 * _pnoise(rng, 16, 16) + 0.05 * _pnoise(rng, 2, 2)
        shade -= np.clip(_pnoise(rng, 30, 30) - 1.0, 0, None) * 0.12          # worn darker
    elif kind == 'cord':
        tw = np.sin((u * 8 + v * 16) * 2 * math.pi)
        shade = 1.0 + 0.12 * tw + 0.05 * _pnoise(rng, 2, 2)
    elif kind == 'brass':
        shade = 1.0 + 0.08 * _pnoise(rng, 12, 12) + 0.04 * _pnoise(rng, 2, 2)
    elif kind == 'bone':
        shade = 1.0 + 0.06 * _pnoise(rng, 2, 30) + 0.04 * _pnoise(rng, 14, 14)
    elif kind == 'feather':
        shade = 1.0 + 0.10 * np.sin(u * 2 * math.pi * 24) * 0.5 + 0.06 * _pnoise(rng, 1, 40)
    elif kind == 'speckle':
        shade = 1.0 + 0.07 * _pnoise(rng, 8, 8) - (rng.random((TEX, TEX)) > 0.985) * 0.18
    else:  # smooth
        shade = 1.0 + 0.04 * _pnoise(rng, 16, 16)
    rgb = np.clip(base[None, None, :] * shade[..., None], 0, 1)
    img = bpy.data.images.new(f'T_{kind}_{seed}', TEX, TEX, alpha=False)
    px = np.concatenate([rgb, np.ones((TEX, TEX, 1))], axis=2).astype(np.float32)
    img.pixels.foreach_set(px.ravel())
    img.pack()
    return img

# name: (linear colour, texture kind, roughness, metallic, texel tiles per metre)
PAL = {
    'ash': ((0.42, 0.29, 0.17), 'wood', 0.75, 0.0, 3.0),
    'oak': ((0.33, 0.20, 0.10), 'wood', 0.78, 0.0, 3.0),
    'linden': ((0.62, 0.46, 0.27), 'wood', 0.75, 0.0, 3.0),
    'iron': ((0.19, 0.19, 0.20), 'iron', 0.45, 0.85, 6.0),
    'edge': ((0.52, 0.53, 0.55), 'steel', 0.30, 0.95, 4.0),
    'brass': ((0.62, 0.42, 0.14), 'brass', 0.35, 0.90, 8.0),
    'leather': ((0.26, 0.13, 0.06), 'leather', 0.70, 0.0, 6.0),
    'oxblood': ((0.28, 0.06, 0.05), 'leather', 0.65, 0.0, 6.0),
    'cord': ((0.66, 0.56, 0.36), 'cord', 0.85, 0.0, 10.0),
    'hemp': ((0.50, 0.40, 0.24), 'cord', 0.90, 0.0, 8.0),
    'sinew': ((0.58, 0.45, 0.30), 'cord', 0.60, 0.0, 10.0),
    'bone': ((0.78, 0.71, 0.55), 'bone', 0.55, 0.0, 6.0),
    'horn': ((0.22, 0.15, 0.10), 'bone', 0.40, 0.0, 6.0),
    'stone': ((0.36, 0.34, 0.31), 'speckle', 0.85, 0.0, 20.0),
    'clay': ((0.52, 0.27, 0.16), 'speckle', 0.85, 0.0, 20.0),
    'pitch': ((0.04, 0.035, 0.03), 'smooth', 0.25, 0.0, 6.0),
    'resin': ((0.55, 0.26, 0.05), 'smooth', 0.20, 0.0, 6.0),
    'reed': ((0.58, 0.49, 0.26), 'wood', 0.70, 0.0, 4.0),
    'feather': ((0.80, 0.78, 0.74), 'feather', 0.80, 0.0, 12.0),
    'silk': ((0.36, 0.22, 0.12), 'cord', 0.60, 0.0, 14.0),
    'bark': ((0.22, 0.15, 0.09), 'leather', 0.95, 0.0, 6.0),
}
_TEX_CACHE = {}

def mat(name):
    m = bpy.data.materials.get('M_' + name)
    if m is not None:
        return m
    col, kind, rough, metal, _ = PAL[name]
    m = bpy.data.materials.new('M_' + name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    img = _TEX_CACHE.get(name)
    if img is None or img.name not in bpy.data.images:
        img = make_texture(kind, col, zlib.crc32(name.encode()) % 1000)
        _TEX_CACHE[name] = img
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = img
    nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    return m

# ---------------------------------------------------------------- mesh helpers
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _TEX_CACHE.clear()

def merge(dst, src, matrix=None):
    if matrix is not None:
        bmesh.ops.transform(src, matrix=matrix, verts=src.verts)
    me = bpy.data.meshes.new('tmp'); src.to_mesh(me); src.free()
    dst.from_mesh(me); bpy.data.meshes.remove(me)

def _uv_project(me, tiles):
    uvl = me.uv_layers.new(name='UVMap')
    for poly in me.polygons:
        n = poly.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            if ax == 1:
                uv = (co.x, co.z)
            elif ax == 0:
                uv = (co.z, co.y)
            else:
                uv = (co.x, co.y)
            uvl.data[li].uv = (uv[0] * tiles, uv[1] * tiles)

def obj(name, bm, material, smooth_angle=40):
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    me.materials.append(mat(material))
    _uv_project(me, PAL[material][4])
    for p in me.polygons:
        p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(smooth_angle))
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o

def tube(bm, y0, y1, r0, r1, seg=12, cap=True):
    """Cylinder along +Y from y0 to y1 (radius r0 -> r1)."""
    m = Matrix.Translation((0, (y0 + y1) / 2, 0)) @ Matrix.Rotation(math.radians(-90), 4, 'X')
    bmesh.ops.create_cone(bm, cap_ends=cap, segments=seg, radius1=r0, radius2=r1,
                          depth=y1 - y0, matrix=m)

def lathe(bm, profile, seg=12, matrix=None):
    """Revolve a list of (radius, y) around Y. Ends with radius 0 close the shape."""
    t = bmesh.new()
    rings_ = []
    for r, y in profile:
        ring = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            ring.append(t.verts.new((r * math.cos(a), y, r * math.sin(a))))
        rings_.append(ring)
    for a, b in zip(rings_[:-1], rings_[1:]):
        for i in range(seg):
            j = (i + 1) % seg
            try:
                t.faces.new((a[i], a[j], b[j], b[i]))
            except ValueError:
                pass
    for ring, flip in ((rings_[0], True), (rings_[-1], False)):
        try:
            f = t.faces.new(ring[::-1] if flip else ring)
        except ValueError:
            pass
    bmesh.ops.remove_doubles(t, verts=t.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(t, faces=t.faces)
    merge(bm, t, matrix)

def box(bm, c, s, bevel=0.0, matrix=None):
    t = bmesh.new()
    bmesh.ops.create_cube(t, size=1.0, matrix=Matrix.Translation(c) @ Matrix.Diagonal((*s, 1)))
    if bevel > 0:
        bmesh.ops.bevel(t, geom=list(t.edges), offset=bevel, segments=1, affect='EDGES', profile=0.5)
    merge(bm, t, matrix)

def ball(bm, c, r, sub=2, scale=(1, 1, 1)):
    t = bmesh.new()
    bmesh.ops.create_icosphere(t, subdivisions=sub, radius=r,
                               matrix=Matrix.Translation(c) @ Matrix.Diagonal((*scale, 1)))
    merge(bm, t)

def rivet(bm, c, r=0.005, normal=(0, 0, 1)):
    t = bmesh.new()
    bmesh.ops.create_uvsphere(t, u_segments=6, v_segments=3, radius=r,
                              matrix=Matrix.Diagonal((1, 1, 0.6, 1)))
    q = Vector((0, 0, 1)).rotation_difference(Vector(normal))
    merge(bm, t, Matrix.Translation(c) @ q.to_matrix().to_4x4())

def path_tube(bm, pts, r, seg=6, closed=False):
    """Sweep a circle of radius r along a 3D polyline."""
    t = bmesh.new()
    pts = [Vector(p) for p in pts]
    n = len(pts)
    rings_ = []
    for i, p in enumerate(pts):
        a = pts[i - 1] if i > 0 else (pts[-1] if closed else p)
        b = pts[i + 1] if i < n - 1 else (pts[0] if closed else p)
        d = (b - a).normalized()
        up = Vector((0, 1, 0)) if abs(d.y) < 0.9 else Vector((1, 0, 0))
        x = d.cross(up).normalized(); y = d.cross(x).normalized()
        ring = [t.verts.new(p + (x * math.cos(2 * math.pi * k / seg) + y * math.sin(2 * math.pi * k / seg)) * r)
                for k in range(seg)]
        rings_.append(ring)
    pairs = list(zip(rings_[:-1], rings_[1:]))
    if closed:
        pairs.append((rings_[-1], rings_[0]))
    for a, b in pairs:
        for k in range(seg):
            j = (k + 1) % seg
            t.faces.new((a[k], a[j], b[j], b[k]))
    if not closed:
        t.faces.new(rings_[0][::-1]); t.faces.new(rings_[-1])
    bmesh.ops.recalc_face_normals(t, faces=t.faces)
    merge(bm, t)

def helix(bm, y0, y1, r, turns, thick, seg=5, flat=1.0):
    """A strap or cord wound around the Y axis (leather wraps, cord bindings)."""
    steps = max(8, int(turns * 14))
    pts = []
    for i in range(steps + 1):
        f = i / steps
        a = 2 * math.pi * turns * f
        pts.append((r * math.cos(a), y0 + (y1 - y0) * f, r * math.sin(a)))
    path_tube(bm, pts, thick, seg)

def torus(bm, c, R, r, axis='Y', seg=12, rseg=6):
    t = bmesh.new()
    for i in range(seg):
        a = 2 * math.pi * i / seg
        for k in range(rseg):
            b = 2 * math.pi * k / rseg
            t.verts.new(((R + r * math.cos(b)) * math.cos(a), r * math.sin(b), (R + r * math.cos(b)) * math.sin(a)))
    t.verts.ensure_lookup_table()
    for i in range(seg):
        for k in range(rseg):
            i2, k2 = (i + 1) % seg, (k + 1) % rseg
            t.faces.new((t.verts[i * rseg + k], t.verts[i2 * rseg + k], t.verts[i2 * rseg + k2], t.verts[i * rseg + k2]))
    bmesh.ops.recalc_face_normals(t, faces=t.faces)
    rot = {'Y': Matrix.Identity(4), 'X': Matrix.Rotation(math.radians(90), 4, 'Z'),
           'Z': Matrix.Rotation(math.radians(90), 4, 'X')}[axis]
    merge(bm, t, Matrix.Translation(c) @ rot)

def blade(bm, pts, thick, bevel_w=0.012, fuller=None, matrix=None):
    """Bevelled blade from a 2D outline in the XY plane: the outline is the sharp
    edge (z = 0), an inset flat sits at +/- thick/2. fuller: (y0, y1, width) groove."""
    t = bmesh.new()
    vs = [t.verts.new((x, y, 0.0)) for x, y in pts]
    f = t.faces.new(vs)
    res = bmesh.ops.inset_region(t, faces=[f], thickness=bevel_w, depth=thick / 2)
    bmesh.ops.mirror(t, geom=list(t.verts) + list(t.edges) + list(t.faces), axis='Z', merge_dist=1e-6)
    bmesh.ops.recalc_face_normals(t, faces=t.faces)
    merge(bm, t, matrix)
    if fuller:
        y0, y1, w = fuller
        for s in (1, -1):
            box(bm, (0, (y0 + y1) / 2, s * thick * 0.42), (w, y1 - y0, thick * 0.25))

def plate(bm, pts, thick, matrix=None):
    t = bmesh.new()
    vs = [t.verts.new((x, y, -thick / 2)) for x, y in pts]
    f = t.faces.new(vs)
    ext = bmesh.ops.extrude_face_region(t, geom=[f])
    for v in [e for e in ext['geom'] if isinstance(e, bmesh.types.BMVert)]:
        v.co.z += thick
    bmesh.ops.recalc_face_normals(t, faces=t.faces)
    merge(bm, t, matrix)

def empty(name, y, x=0.0, z=0.0):
    e = bpy.data.objects.new(name, None)
    e.location = (x, y, z)
    bpy.context.scene.collection.objects.link(e)

def sockets(head_y, bind_y, r=0.03):
    empty('HeadSocket', head_y); empty('BindingSocket', bind_y)
    for i in range(3):
        a = math.radians(90 + 120 * i)
        empty(f'GraftSocket{i + 1}', bind_y - 0.04, r * math.cos(a), r * math.sin(a))

def export(name):
    path = os.path.join(OUT, f'wpn_{name}.glb')
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', export_yup=True,
                              export_apply=True, export_materials='EXPORT',
                              export_image_format='AUTO')
    tris = sum(len(p.vertices) - 2 for o in bpy.data.objects if o.type == 'MESH'
               for p in o.data.polygons)
    print('PART', name, tris)

def part(name, layers, head_y=None, bind_y=None, r=0.03):
    """layers: list of (material, fn(bm)); one object per material."""
    reset()
    for i, (m, fn) in enumerate(layers):
        bm = bmesh.new(); fn(bm); obj(f'{name}_{i}_{m}', bm, m)
    if head_y is not None:
        sockets(head_y, bind_y, r)
    export(name)

def socket_collar(bm, y0, y1, r):
    """Forged socket for a polearm head: a tapering tube with two raised rings."""
    lathe(bm, [(0, y0), (r + 0.002, y0), (r + 0.004, y0 + 0.006), (r + 0.002, y0 + 0.012),
               (r * 0.92, y1 - 0.012), (r * 0.92 + 0.003, y1 - 0.006), (r * 0.85, y1), (0, y1)], 12)

# ================================================================ POLE family
def ash_pole_wood(bm):
    lathe(bm, [(0, -0.735), (0.024, -0.735), (0.025, 0.0), (0.022, 1.0), (0.020, 1.56), (0, 1.56)], 12)
def ash_pole_leather(bm):
    helix(bm, -0.16, 0.22, 0.0255, 7, 0.004, 5)          # main grip
    helix(bm, 0.58, 0.82, 0.0245, 4.5, 0.004, 5)          # front hand band
def ash_pole_iron(bm):
    for s in (1, -1):                                     # riveted langets down the shaft
        box(bm, (0, 1.42, s * 0.0215), (0.012, 0.26, 0.003), 0.001)
        for y in (1.32, 1.42, 1.52):
            rivet(bm, (0, y, s * 0.0235), 0.0035, (0, 0, s))
def ash_pole_brass(bm):
    lathe(bm, [(0, -0.75), (0.022, -0.75), (0.027, -0.74), (0.027, -0.70), (0.025, -0.69), (0, -0.69)], 12)
part('haft_ash_pole', [('ash', ash_pole_wood), ('leather', ash_pole_leather),
                       ('iron', ash_pole_iron), ('brass', ash_pole_brass)], 1.55, 1.40, 0.03)

def iron_cap(bm):
    socket_collar(bm, 0.0, 0.11, 0.026)
    ball(bm, (0, 0.125, 0), 0.02, 2, (1, 0.8, 1))
    lathe(bm, [(0, 0.13), (0.013, 0.14), (0.011, 0.20), (0.006, 0.27), (0, 0.31)], 4)  # square spike
part('head_iron_cap', [('iron', iron_cap)])

BILLHOOK = [(0.020, 0.10), (0.034, 0.14), (0.040, 0.24), (0.036, 0.33), (0.020, 0.40),
            (-0.012, 0.445), (-0.050, 0.44), (-0.078, 0.415), (-0.062, 0.405), (-0.040, 0.40),
            (-0.022, 0.37), (-0.020, 0.30), (-0.024, 0.24), (-0.062, 0.22), (-0.040, 0.19),
            (-0.022, 0.16), (-0.018, 0.10)]
def billhook_iron(bm):
    socket_collar(bm, 0.0, 0.11, 0.026)
def billhook_edge(bm):
    big = [(x * 1.45, 0.10 + (y - 0.10) * 1.45) for x, y in BILLHOOK]   # sheet: a big, readable hook
    blade(bm, big, 0.012, 0.014, fuller=(0.17, 0.44, 0.008))
part('head_billhook', [('iron', billhook_iron), ('edge', billhook_edge)])

def pitchfork(bm):
    socket_collar(bm, 0.0, 0.09, 0.024)
    pts = [(-0.09 + 0.18 * i / 10, 0.10 + 0.015 * math.sin(math.pi * i / 10)) for i in range(11)]
    path_tube(bm, [(x, y, 0) for x, y in pts], 0.009, 8)
    for x in (-0.085, 0.0, 0.085):
        tine = [(x * (1 + 0.15 * f), 0.10 + 0.30 * f + (0.015 if x == 0 else 0.0), 0.02 * f * f) for f in
                [i / 8 for i in range(9)]]
        t = bmesh.new()
        lathe(t, [(0.0075, 0.0), (0.006, 0.15), (0.004, 0.26), (0, 0.31)], 6)
        merge(bm, t, Matrix.Translation((x, 0.10, 0)) @ Matrix.Rotation(math.radians(-6 * (x / 0.085)), 4, 'Z'))
    for x in (-0.05, 0.05):
        rivet(bm, (x, 0.11, 0.01), 0.004)
part('head_pitchfork', [('iron', pitchfork)])

# ================================================================ BLADE family
def crossguard(bm, y, half, r=0.008):
    """Iron crossguard with curled ends, set across X at height y."""
    pts = []
    for i in range(13):
        f = -1 + 2 * i / 12
        pts.append((f * half, y, 0))
    curl = []
    for s in (-1, 1):
        for k in range(6):
            a = math.radians(30 * k)
            curl.append((s * (half + 0.012 * math.sin(a)), y + 0.012 * (1 - math.cos(a)), 0))
    path_tube(bm, pts, r, 8)
    path_tube(bm, [p for p in curl if p[0] < 0], r * 0.85, 6)
    path_tube(bm, [p for p in curl if p[0] > 0], r * 0.85, 6)
    box(bm, (0, y, 0), (0.028, 0.02, 0.022), 0.003)

FALCHION = [(-0.022, 0.03), (0.024, 0.03), (0.032, 0.18), (0.040, 0.36), (0.044, 0.50),
            (0.030, 0.585), (-0.004, 0.62), (-0.010, 0.56), (-0.018, 0.40), (-0.022, 0.20)]
def falchion_edge(bm):
    blade(bm, FALCHION, 0.010, 0.014, fuller=(0.06, 0.40, 0.008))
def falchion_iron(bm):
    crossguard(bm, 0.018, 0.075)
part('head_reed_knife', [('edge', falchion_edge), ('iron', falchion_iron)])

def sickle_edge(bm):
    outer, inner = [], []
    for i in range(13):
        a = math.radians(-5 + i * 17)
        outer.append((0.17 - 0.17 * math.cos(a), 0.17 * math.sin(a) + 0.045))
        inner.append((0.17 - 0.13 * math.cos(a) - 0.025, 0.13 * math.sin(a) + 0.055))
    blade(bm, outer + inner[::-1], 0.008, 0.008)
def sickle_iron(bm):
    lathe(bm, [(0, 0), (0.019, 0), (0.021, 0.008), (0.019, 0.016), (0.016, 0.05), (0, 0.05)], 10)
part('head_sickle', [('edge', sickle_edge), ('iron', sickle_iron)])

SERPENT = [(-0.025, 0.03), (0.026, 0.03)]
for i in range(1, 9):
    y = 0.03 + i * 0.065
    w = 0.028 - i * 0.0018
    SERPENT.append((w + 0.012 * math.sin(i * 1.6), y))
SERPENT.append((0.0, 0.64))
SERPENT += [(-(0.028 - i * 0.0018) + 0.012 * math.sin(i * 1.6), 0.03 + i * 0.065) for i in range(8, 0, -1)]
def serpent_edge(bm):
    blade(bm, SERPENT, 0.010, 0.012, fuller=(0.06, 0.45, 0.007))
def serpent_iron(bm):
    crossguard(bm, 0.018, 0.085)
part('head_serpent_blade', [('edge', serpent_edge), ('iron', serpent_iron)])

def short_oak_wood(bm):
    lathe(bm, [(0, -0.105), (0.017, -0.105), (0.019, 0.0), (0.017, 0.10), (0.018, 0.24), (0, 0.24)], 10)
def short_oak_leather(bm):
    helix(bm, -0.09, 0.09, 0.0185, 9, 0.0035, 5)
def short_oak_iron(bm):
    t = bmesh.new()                                       # disc pommel
    lathe(t, [(0, -0.16), (0.012, -0.16), (0.03, -0.15), (0.032, -0.135), (0.03, -0.12),
              (0.012, -0.11), (0, -0.11)], 14)
    merge(bm, t, Matrix.Translation((0, -0.135, 0)) @ Matrix.Rotation(math.radians(90), 4, 'X') @ Matrix.Translation((0, 0.135, 0)))
def short_oak_brass(bm):
    box(bm, (0, -0.135, 0.0075), (0.022, 0.016, 0.003), 0.001)   # the open-book emblem
    box(bm, (0, -0.135, -0.0075), (0.022, 0.016, 0.003), 0.001)
part('haft_short_oak', [('oak', short_oak_wood), ('oxblood', short_oak_leather),
                        ('iron', short_oak_iron), ('brass', short_oak_brass)], 0.24, 0.0, 0.022)

def bone_grip_bone(bm):
    lathe(bm, [(0, -0.12), (0.012, -0.125), (0.022, -0.11), (0.02, -0.09), (0.016, -0.08),
               (0.018, 0.0), (0.016, 0.11), (0.017, 0.12), (0, 0.12)], 10)
def bone_grip_cord(bm):
    for y in (-0.05, 0.0, 0.05):
        helix(bm, y - 0.012, y + 0.012, 0.0182, 3, 0.0025, 4)
def bone_grip_silk(bm):
    for k in range(7):                                    # tassel from the pommel
        a = 2 * math.pi * k / 7
        path_tube(bm, [(0, -0.125, 0), (0.006 * math.cos(a), -0.15, 0.006 * math.sin(a)),
                       (0.01 * math.cos(a), -0.185, 0.01 * math.sin(a))], 0.0022, 4)
def bone_grip_brass(bm):
    lathe(bm, [(0, 0.105), (0.018, 0.105), (0.026, 0.112), (0.026, 0.118), (0.018, 0.122), (0, 0.122)], 12)
part('haft_bone_grip', [('bone', bone_grip_bone), ('cord', bone_grip_cord),
                        ('silk', bone_grip_silk), ('brass', bone_grip_brass)], 0.12, 0.0, 0.02)

# ================================================================ TWIN family
def awl_edge(bm):
    lathe(bm, [(0, 0.012), (0.007, 0.012), (0.006, 0.08), (0.0045, 0.16), (0.002, 0.21), (0, 0.235)], 4)
def awl_brass(bm):
    box(bm, (0, 0.006, 0), (0.05, 0.012, 0.016), 0.003)
    ball(bm, (0.027, 0.006, 0), 0.007, 1); ball(bm, (-0.027, 0.006, 0), 0.007, 1)
part('head_binder_awl', [('edge', awl_edge), ('brass', awl_brass)])

LEAF = [(-0.014, 0.015), (0.014, 0.015), (0.024, 0.08), (0.026, 0.14), (0.015, 0.20), (0.0, 0.24),
        (-0.012, 0.20), (-0.020, 0.14), (-0.020, 0.09), (-0.011, 0.075), (-0.019, 0.055)]
def cutter_edge(bm):
    blade(bm, LEAF, 0.008, 0.009, fuller=(0.04, 0.16, 0.004))
def cutter_brass(bm):
    box(bm, (0, 0.007, 0), (0.05, 0.014, 0.016), 0.003)
    ball(bm, (0.027, 0.007, 0), 0.007, 1); ball(bm, (-0.027, 0.007, 0), 0.007, 1)
part('head_needle_cutter', [('edge', cutter_edge), ('brass', cutter_brass)])

# ================================================================ MAUL family
def mallet_oak(bm):
    box(bm, (0, 0.075, 0), (0.22, 0.11, 0.11), 0.012)
def mallet_iron(bm):
    for sx in (-1, 1):
        box(bm, (sx * 0.112, 0.075, 0), (0.006, 0.118, 0.118), 0.002)        # striking plates
        for sy, sz in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
            box(bm, (sx * 0.095, 0.075 + sy * 0.052, sz * 0.052), (0.03, 0.012, 0.012), 0.002)
            rivet(bm, (sx * 0.095, 0.075 + sy * 0.059, sz * 0.045), 0.004, (0, sy, 0))
    for x in (-0.045, 0.045):                                                  # bands
        box(bm, (x, 0.075, 0), (0.014, 0.116, 0.116), 0.002)
    lathe(bm, [(0, 0.0), (0.03, 0.0), (0.028, 0.02), (0, 0.02)], 10)          # eye ring
part('head_binder_mallet', [('oak', mallet_oak), ('iron', mallet_iron)])

def pestle_pitch(bm):
    lathe(bm, [(0, 0.0), (0.03, 0.0), (0.04, 0.06), (0.055, 0.16), (0.062, 0.24), (0.058, 0.27), (0, 0.285)], 12)
def pestle_iron(bm):
    for y, r in ((0.05, 0.039), (0.15, 0.056), (0.245, 0.063)):
        lathe(bm, [(0, y - 0.008), (r, y - 0.008), (r + 0.004, y), (r, y + 0.008), (0, y + 0.008)], 12)
    for k in range(8):
        a = 2 * math.pi * k / 8
        for y, r in ((0.20, 0.06),):
            rivet(bm, (r * math.cos(a), y, r * math.sin(a)), 0.007, (math.cos(a), 0, math.sin(a)))
part('head_paper_pestle', [('pitch', pestle_pitch), ('iron', pestle_iron)])

def oak_pole_wood(bm):
    lathe(bm, [(0, -0.54), (0.026, -0.54), (0.029, 0.0), (0.026, 1.0), (0.024, 1.26), (0, 1.26)], 12)
def oak_pole_leather(bm):
    helix(bm, -0.15, 0.20, 0.0295, 7, 0.004, 5)
    helix(bm, 0.55, 0.75, 0.0275, 4, 0.004, 5)
def oak_pole_iron(bm):
    lathe(bm, [(0, -0.53), (0.027, -0.53), (0.03, -0.52), (0.026, -0.48), (0.012, -0.47),
               (0.008, -0.55), (0, -0.62)], 8)            # butt spike
    for y in (1.05, 1.20):
        lathe(bm, [(0, y - 0.01), (0.025, y - 0.01), (0.028, y), (0.025, y + 0.01), (0, y + 0.01)], 12)
part('haft_oak_pole', [('oak', oak_pole_wood), ('leather', oak_pole_leather),
                       ('iron', oak_pole_iron)], 1.25, 1.10, 0.03)

def reed_bundle_reed(bm):
    for k in range(7):
        a = math.radians(360 / 7 * k)
        t = bmesh.new(); tube(t, -0.6, 1.3, 0.0085, 0.0078, 6)
        merge(bm, t, Matrix.Translation((0.014 * math.cos(a), 0, 0.014 * math.sin(a))))
        for y in (-0.05, 0.45, 0.95):                     # reed nodes
            t = bmesh.new(); tube(t, y - 0.004, y + 0.004, 0.0095, 0.0095, 6)
            merge(bm, t, Matrix.Translation((0.014 * math.cos(a), 0, 0.014 * math.sin(a))))
def reed_bundle_hemp(bm):
    for y in (-0.32, 0.25, 0.75, 1.15):
        helix(bm, y, y + 0.04, 0.025, 4, 0.0028, 4)
    helix(bm, -0.14, 0.18, 0.025, 10, 0.003, 4)
part('haft_reed_bundle', [('reed', reed_bundle_reed), ('hemp', reed_bundle_hemp)], 1.3, 1.18, 0.03)

# ================================================================ FLAIL family
def thresher_oak(bm):
    lathe(bm, [(0, 0.02), (0.022, 0.02), (0.03, 0.06), (0.034, 0.30), (0.03, 0.34), (0, 0.345)], 12)
def thresher_iron(bm):
    torus(bm, (0, 0.012, 0), 0.012, 0.004, 'Z', 10, 5)   # eye for the chain
    for y in (0.05, 0.19, 0.33):
        lathe(bm, [(0, y - 0.01), (0.032, y - 0.01), (0.036, y), (0.032, y + 0.01), (0, y + 0.01)], 12)
    for y in (0.12, 0.26):
        for k in range(6):
            a = 2 * math.pi * k / 6 + (0.5 if y > 0.2 else 0)
            t = bmesh.new()
            lathe(t, [(0, 0), (0.008, 0), (0.0, 0.016)], 4)
            q = Vector((0, 1, 0)).rotation_difference(Vector((math.cos(a), 0, math.sin(a))))
            merge(bm, t, Matrix.Translation((0.033 * math.cos(a), y, 0.033 * math.sin(a))) @ q.to_matrix().to_4x4())
part('head_threshing_bar', [('oak', thresher_oak), ('iron', thresher_iron)])

def weight_iron(bm):
    torus(bm, (0, 0.012, 0), 0.011, 0.004, 'Z', 10, 5)
    ball(bm, (0, 0.07, 0), 0.048, 2)
    lathe(bm, [(0, 0.065), (0.05, 0.065), (0.052, 0.07), (0.05, 0.075), (0, 0.075)], 14)
def weight_edge(bm):
    for d in [(1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, 1, 0), (0.7, 0.7, 0), (-0.7, 0.7, 0),
              (0, 0.7, 0.7), (0, 0.7, -0.7), (0.6, -0.5, 0.6), (-0.6, -0.5, -0.6)]:
        v = Vector(d).normalized()
        t = bmesh.new(); lathe(t, [(0, 0), (0.012, 0), (0.0, 0.035)], 4)
        q = Vector((0, 1, 0)).rotation_difference(v)
        merge(bm, t, Matrix.Translation(Vector((0, 0.07, 0)) + v * 0.044) @ q.to_matrix().to_4x4())
part('head_chain_weight', [('iron', weight_iron), ('edge', weight_edge)])

def chain_links(bm, y0, y1):
    n = max(2, int((y1 - y0) / 0.034))
    for i in range(n):
        y = y0 + (i + 0.5) * (y1 - y0) / n
        t = bmesh.new()
        torus(t, (0, 0, 0), 0.012, 0.0035, 'Z', 10, 5)
        bmesh.ops.scale(t, vec=(0.75, 1.5, 1), verts=t.verts)
        merge(bm, t, Matrix.Translation((0, y, 0)) @ Matrix.Rotation(math.radians(90 if i % 2 else 0), 4, 'Y'))
def chain_oak(bm):
    lathe(bm, [(0, -0.11), (0.021, -0.11), (0.019, 0.0), (0.017, 0.30), (0.019, 0.34), (0, 0.345)], 10)
def chain_iron(bm):
    for y in (-0.10, 0.10, 0.22, 0.33):
        lathe(bm, [(0, y - 0.008), (0.02, y - 0.008), (0.023, y), (0.02, y + 0.008), (0, y + 0.008)], 10)
    lathe(bm, [(0, 0.335), (0.02, 0.335), (0.012, 0.36), (0, 0.365)], 10)
    chain_links(bm, 0.365, 0.60)
def chain_leather(bm):
    helix(bm, -0.08, 0.08, 0.0195, 6, 0.0035, 5)
part('haft_iron_chain', [('oak', chain_oak), ('iron', chain_iron), ('leather', chain_leather)], 0.60, 0.33, 0.022)

def rope_ash(bm):
    lathe(bm, [(0, -0.11), (0.021, -0.11), (0.019, 0.0), (0.017, 0.30), (0, 0.30)], 10)
def rope_hemp(bm):
    pts = []
    for i in range(5 * 24 + 1):                           # a coil of rope tied on the grip
        a = 2 * math.pi * i / 24
        pts.append((0.06 * math.cos(a) + 0.0, 0.05 + 0.006 * i / 24, 0.06 * math.sin(a)))
    path_tube(bm, pts, 0.0055, 6)
    helix(bm, -0.09, 0.09, 0.019, 10, 0.003, 4)
def rope_iron(bm):
    torus(bm, (0, 0.30, 0), 0.018, 0.004, 'Y', 12, 5)
part('haft_hemp_rope', [('ash', rope_ash), ('hemp', rope_hemp), ('iron', rope_iron)], 0.30, 0.25, 0.022)

# ================================================================ HOOK family
def harpoon_iron(bm):
    socket_collar(bm, 0.0, 0.06, 0.017)
    lathe(bm, [(0, 0.06), (0.009, 0.06), (0.007, 0.16), (0.012, 0.19), (0.004, 0.27), (0, 0.29)], 6)
    for s in (1, -1):
        plate(bm, [(0, 0.17), (s * 0.034, 0.13), (s * 0.03, 0.14), (s * 0.008, 0.20)], 0.006)
    hook = [(0, 0.09, 0)]
    for k in range(7):
        a = math.radians(k * 30)
        hook.append((0.035 * math.sin(a) + 0.0, 0.09 + 0.035 * (1 - math.cos(a)) - 0.035 + 0.035, 0))
    hook = [(0, 0.08, 0), (0.025, 0.085, 0), (0.045, 0.105, 0), (0.05, 0.13, 0), (0.04, 0.15, 0), (0.028, 0.145, 0)]
    path_tube(bm, hook, 0.005, 6)
    torus(bm, (0.0, 0.03, 0.0), 0.022, 0.004, 'Y', 12, 5)
part('head_harpoon', [('iron', harpoon_iron)])

def grapnel_iron(bm):
    lathe(bm, [(0, 0.0), (0.014, 0.0), (0.012, 0.15), (0.016, 0.16), (0, 0.17)], 8)
    torus(bm, (0, -0.012, 0), 0.014, 0.004, 'Z', 10, 5)
    for k in range(4):
        a = math.radians(90 * k + 45)
        c, s = math.cos(a), math.sin(a)
        prong = []
        for i in range(11):                               # claw: out, over and back down
            th = math.pi - (math.pi + math.pi / 3) * i / 10
            rr = 0.045 + 0.045 * math.cos(th)
            y = 0.16 + 0.05 * math.sin(th)
            prong.append((rr * c, y, rr * s))
        path_tube(bm, prong, 0.006, 6)
        t = bmesh.new(); lathe(t, [(0, 0), (0.007, 0), (0, 0.025)], 5)
        last = Vector(prong[-1]); prev = Vector(prong[-2])
        q = Vector((0, 1, 0)).rotation_difference((last - prev).normalized())
        merge(bm, t, Matrix.Translation(last) @ q.to_matrix().to_4x4())
part('head_grapnel', [('iron', grapnel_iron)])

# ================================================================ SLING family
def sling_leather(bm):
    pts = [(0, -0.07, 0.012), (0.035, -0.07, 0.0), (0.0, -0.07, -0.012), (-0.035, -0.07, 0.0)]
    t = bmesh.new()                                       # diamond pouch, slightly cupped
    vs = [t.verts.new(p) for p in [(0, -0.115, 0), (0.035, -0.07, 0.008), (0, -0.025, 0), (-0.035, -0.07, 0.008)]]
    c = t.verts.new((0, -0.07, -0.012))
    for a, b in zip(vs, vs[1:] + vs[:1]):
        t.faces.new((a, b, c))
    ext = bmesh.ops.extrude_face_region(t, geom=list(t.faces))
    for v in [e for e in ext['geom'] if isinstance(e, bmesh.types.BMVert)]:
        v.co.z += 0.004
    bmesh.ops.recalc_face_normals(t, faces=t.faces)
    merge(bm, t)
def sling_cord(bm):
    for side in (1, -1):                                  # two braided cords looped up
        for strand in (0, 1):
            pts = []
            for i in range(31):
                f = i / 30
                a = math.pi * f
                x = side * (0.035 + 0.035 * math.sin(a))
                y = -0.07 + 0.14 * (1 - math.cos(a)) / 2 + (0.0 if side > 0 else 0.0)
                tw = 2 * math.pi * 6 * f + strand * math.pi
                pts.append((x + 0.002 * math.cos(tw), y, 0.002 * math.sin(tw)))
            path_tube(bm, pts, 0.0022, 4)
    torus(bm, (0, 0.07, 0), 0.012, 0.003, 'Z', 10, 4)     # finger loop
part('haft_leather_strap', [('leather', sling_leather), ('cord', sling_cord)], -0.07, 0.06, 0.075)

def stones(bm):
    for (x, y, z, r, sx) in ((0, 0, 0, 0.022, 1.1), (0.032, 0.004, 0.01, 0.017, 1.3), (-0.026, -0.002, 0.018, 0.015, 0.9)):
        ball(bm, (x, y, z), r, 2, (sx, 0.8, 0.75))
part('head_river_stone', [('stone', stones)])

def clay_shot(bm):
    for x, z in ((0, 0), (0.03, 0.01), (-0.02, 0.025), (0.008, 0.032)):
        ball(bm, (x, 0, z), 0.015, 2)
        torus(bm, (x, 0.0, z + 0.013), 0.006, 0.0015, 'Z', 8, 4)   # stamped spiral ring
part('head_clay_shot', [('clay', clay_shot)])

def fork_ash(bm):
    lathe(bm, [(0, -0.11), (0.015, -0.11), (0.014, 0.05), (0, 0.06)], 8)
    for sx in (-1, 1):
        t = bmesh.new(); lathe(t, [(0, 0), (0.012, 0), (0.010, 0.11), (0.012, 0.115), (0, 0.12)], 8)
        merge(bm, t, Matrix.Translation((0, 0.045, 0)) @ Matrix.Rotation(math.radians(-24 * sx), 4, 'Z'))
def fork_leather(bm):
    helix(bm, -0.09, 0.03, 0.0155, 6, 0.003, 4)
    ball(bm, (0, 0.17, 0.0), 0.02, 2, (1.5, 0.6, 0.5))
def fork_cord(bm):
    for sx in (-1, 1):
        x = sx * 0.047
        path_tube(bm, [(x, 0.145, 0), (sx * 0.015, 0.17, 0)], 0.002, 4)
part('haft_forked_stick', [('ash', fork_ash), ('leather', fork_leather), ('cord', fork_cord)], 0.16, 0.0, 0.02)

# ================================================================ CROSSBOW family
def bolt(name, barbed):
    def shaft(bm):
        tube(bm, -0.30, 0.0, 0.005, 0.005, 6)
    def tip(bm):
        lathe(bm, [(0, -0.01), (0.006, -0.01), (0.007, 0.0), (0.009, 0.012), (0.0, 0.05)], 4)
        if barbed:
            for s in (1, -1):
                plate(bm, [(0, 0.005), (s * 0.02, -0.018), (s * 0.016, -0.012), (s * 0.004, 0.02)], 0.003)
    def fletch(bm):
        for a in (0, 120, 240):
            plate(bm, [(0, -0.285), (0.016, -0.29), (0.014, -0.25), (0.0, -0.22)], 0.0015,
                  Matrix.Rotation(math.radians(a), 4, 'Y'))
    def binding(bm):
        tube(bm, -0.295, -0.285, 0.0058, 0.0058, 6); tube(bm, -0.225, -0.215, 0.0058, 0.0058, 6)
    part(name, [('ash', shaft), ('iron', tip), ('feather', fletch), ('sinew', binding)])
bolt('head_hunting_bolt', False)
bolt('head_barbed_bolt', True)

def stock(name, wood, length, span, carved):
    def body(bm):
        prof = [(-0.02, -0.06), (-0.015, 0.0), (-0.012, length * 0.85), (-0.012, length * 0.92)]
        pts = [(-0.07, -0.08), (-0.07, -0.13), (-0.03, -0.14), (-0.02, -0.04), (-0.012, 0.02),
               (-0.012, length * 0.92), (0.022, length * 0.92), (0.022, -0.02), (0.012, -0.11), (-0.035, -0.10)]
        t = bmesh.new()
        vs = [t.verts.new((0, y, z)) for z, y in [(p[0], p[1]) for p in pts]]
        f = t.faces.new(vs)
        ext = bmesh.ops.extrude_face_region(t, geom=[f])
        for v in [e for e in ext['geom'] if isinstance(e, bmesh.types.BMVert)]:
            v.co.x += 0.036
        bmesh.ops.translate(t, vec=(-0.018, 0, 0), verts=t.verts)
        bmesh.ops.bevel(t, geom=list(t.edges), offset=0.004, segments=1, affect='EDGES', profile=0.5)
        bmesh.ops.recalc_face_normals(t, faces=t.faces)
        merge(bm, t)
        if carved:                                        # raised knotwork ridges on both sides
            for sx in (-1, 1):
                pts2 = []
                for i in range(25):
                    f2 = i / 24
                    pts2.append((sx * 0.0195, 0.03 + f2 * length * 0.5, 0.005 + 0.008 * math.sin(f2 * math.pi * 6)))
                path_tube(bm, pts2, 0.0022, 4)
                pts3 = [(p[0], p[1], 0.01 - (p[2] - 0.005)) for p in pts2]
                path_tube(bm, pts3, 0.0022, 4)
    def prod(bm):
        for sx in (-1, 1):
            pts = []
            for i in range(9):
                f = i / 8
                pts.append((sx * span * f, length * 0.86 - 0.05 * f * f + 0.01 * math.sin(f * math.pi), 0.012))
            path_tube(bm, pts, 0.009 - 0.004 * 0, 6)
    def irons(bm):
        for sx in (-1, 1):
            t = bmesh.new(); tube(t, -0.012, 0.012, 0.011, 0.01, 8)
            merge(bm, t, Matrix.Translation((sx * span, length * 0.86 - 0.05, 0.012)) @ Matrix.Rotation(math.radians(90), 4, 'Z'))
        stir = [(-0.03, length * 0.92, 0.0), (-0.035, length * 0.92 + 0.06, 0.0), (0.0, length * 0.92 + 0.08, 0.0),
                (0.035, length * 0.92 + 0.06, 0.0), (0.03, length * 0.92, 0.0)]
        path_tube(bm, stir, 0.005, 6)
        path_tube(bm, [(0, -0.01, -0.02), (0, -0.06, -0.04), (0, -0.10, -0.035)], 0.0045, 5)   # trigger lever
        lathe(bm, [(0, length * 0.86 - 0.02), (0.02, length * 0.86 - 0.02), (0.02, length * 0.86 + 0.02), (0, length * 0.86 + 0.02)], 8,
              Matrix.Translation((0, 0, 0.012)) @ Matrix.Translation((0, 0, 0)))
    def string(bm):
        path_tube(bm, [(-span, length * 0.86 - 0.05, 0.012), (0, length * 0.35, 0.022), (span, length * 0.86 - 0.05, 0.012)], 0.0018, 4)
    part(name, [(wood, body), ('horn', prod), ('iron', irons), ('sinew', string)],
         length * 0.55, length * 0.75, 0.03)
stock('haft_hunting_stock', 'oak', 0.62, 0.30, False)
stock('haft_light_stock', 'linden', 0.52, 0.24, True)

# ================================================================ BINDINGS
part('binding_waxed_cord', [('cord', lambda bm: helix(bm, 0.0, 0.10, 0.023, 9, 0.0035, 5))])
part('binding_leather_wrap', [('leather', lambda bm: helix(bm, -0.09, 0.05, 0.0185, 6, 0.0045, 5))])
def glue_rope_resin(bm):
    lathe(bm, [(0, 0), (0.024, 0), (0.027, 0.01), (0.027, 0.07), (0.024, 0.08), (0, 0.08)], 12)
part('binding_glue_rope', [('hemp', lambda bm: helix(bm, 0.005, 0.075, 0.0275, 5, 0.004, 5)),
                           ('resin', glue_rope_resin)])
def iron_bands(bm):
    for y in (0.015, 0.06, 0.105):
        lathe(bm, [(0, y - 0.009), (0.024, y - 0.009), (0.027, y), (0.024, y + 0.009), (0, y + 0.009)], 12)
        rivet(bm, (0, y, 0.027), 0.004, (0, 0, 1))
part('binding_iron_bands', [('iron', iron_bands)])
part('binding_tarred_hemp', [('pitch', lambda bm: helix(bm, 0.0, 0.10, 0.024, 8, 0.0045, 5))])
def sinew(bm):
    helix(bm, 0.0, 0.09, 0.0225, 10, 0.0028, 4)
    helix(bm, 0.0, 0.09, 0.0225, -10, 0.0024, 4)
part('binding_sinew_twist', [('sinew', sinew)])
print('DONE')
