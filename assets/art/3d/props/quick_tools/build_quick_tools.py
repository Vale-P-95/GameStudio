"""Build Wren's four quick tools as small hand-held GLBs (I-51: bait, smoke, cucumber, bandage).
Usage: blender -b --factory-startup --python build_quick_tools.py -- <out_dir>

Each tool is centred on its origin, which sits in the middle of Wren's fist (the off-hand
grip socket of EquipmentRig). Blender +Y is the tool's forward (Godot -Z, the thumb side
of the fist). Sizes are modelled real (a hand is about 9 cm wide), then scaled by READ_SCALE so
they read at play distance. Flat colours (sRGB palette, converted to linear for glTF);
the painted look comes from the game's shaders.
- bait: a parcel of river fish wrapped in dock leaves, tied with twine, a tail poking out;
- smoke: a fist-sized clay pot stuffed with smouldering marsh herbs, a twine fuse on top;
- cucumber: the kappa's offering, slightly curved, bumpy, with its stalk;
- bandage: a roll of boiled linen with a loose end hanging."""
import bpy, bmesh, math, sys, os, random
from mathutils import Vector, Matrix

OUT = sys.argv[-1]
os.makedirs(OUT, exist_ok=True)
PAL = {
    'leaf': ((0.28, 0.40, 0.18), 0.8), 'leaf_dark': ((0.18, 0.28, 0.12), 0.8),
    'fish': ((0.62, 0.64, 0.66), 0.35), 'cord': ((0.78, 0.69, 0.50), 0.9),
    'clay': ((0.66, 0.42, 0.30), 0.9), 'clay_dark': ((0.40, 0.24, 0.16), 0.9),
    'herb': ((0.36, 0.40, 0.22), 0.9), 'ember': ((0.95, 0.45, 0.12), 0.6),
    'cucumber': ((0.20, 0.38, 0.14), 0.55), 'cucumber_light': ((0.55, 0.66, 0.32), 0.6),
    'linen': ((0.90, 0.87, 0.78), 0.95),
}


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def mat(name):
    m = bpy.data.materials.get('M_' + name)
    if m is None:
        col, rough = PAL[name]
        col = tuple(c ** 2.2 for c in col)          # palette is sRGB, glTF wants linear
        m = bpy.data.materials.new('M_' + name)
        m.use_nodes = True
        b = m.node_tree.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value = (*col, 1)
        b.inputs['Roughness'].default_value = rough
        if name == 'ember':
            b.inputs['Emission Color'].default_value = (*col, 1)
            b.inputs['Emission Strength'].default_value = 2.0
    return m


def add(name, bm, material, smooth=True):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    me.materials.append(mat(material))
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def sphere(bm, c, r, scale=(1, 1, 1), seg=14):
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r,
                              matrix=Matrix.Translation(c) @ Matrix.Diagonal((*scale, 1)))


def cyl(bm, c, r0, r1, depth, seg=14, rot=None, caps=True):
    m = Matrix.Translation(c) @ (rot or Matrix.Identity(4))
    bmesh.ops.create_cone(bm, cap_ends=caps, segments=seg, radius1=r0, radius2=r1, depth=depth, matrix=m)


def torus(bm, c, r_major, r_minor, rot, seg=16, ring=6):
    """A band (twine) around an axis, built from small rings."""
    verts = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        row = []
        for j in range(ring):
            b = 2 * math.pi * j / ring
            p = Vector(((r_major + r_minor * math.cos(b)) * math.cos(a),
                        (r_major + r_minor * math.cos(b)) * math.sin(a), r_minor * math.sin(b)))
            row.append(bm.verts.new(rot @ p + c))
        verts.append(row)
    for i in range(seg):
        for j in range(ring):
            bm.faces.new((verts[i][j], verts[(i + 1) % seg][j], verts[(i + 1) % seg][(j + 1) % ring], verts[i][(j + 1) % ring]))


def jitter(bm, amount, seed):
    rnd = random.Random(seed)
    for v in bm.verts:
        v.co += v.normal * rnd.uniform(-amount, amount)


ROT_Y = Matrix.Rotation(math.pi / 2, 4, 'X')        # cylinder axis along Y


READ_SCALE = 1.2   # a touch larger than life so they read at play distance


def export(name):
    for o in bpy.data.objects:
        if o.type == 'MESH':
            o.data.transform(Matrix.Scale(READ_SCALE, 4))
    path = os.path.join(OUT, f'tool_{name}.glb')
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', export_yup=True, export_apply=True)
    tris = sum(len(p.vertices) - 2 for o in bpy.data.objects if o.type == 'MESH' for p in o.data.polygons)
    print('RESULT', name, tris)


def bait():
    reset()
    bm = bmesh.new()
    sphere(bm, Vector((0, 0.01, 0)), 0.06, (0.85, 1.25, 0.7))
    jitter(bm, 0.006, 1)
    add('Leaves', bm, 'leaf')
    bm = bmesh.new()                                # a second, darker leaf folded over
    sphere(bm, Vector((0.01, 0.03, 0.02)), 0.05, (0.8, 1.0, 0.45))
    jitter(bm, 0.004, 2)
    add('LeafFold', bm, 'leaf_dark')
    bm = bmesh.new()
    for y in (-0.025, 0.035):
        torus(bm, Vector((0, y, 0)), 0.046, 0.0035, ROT_Y)
    add('Twine', bm, 'cord')
    bm = bmesh.new()                                # fish tail out of the front
    tail = [bm.verts.new(v) for v in ((0, 0.075, 0), (-0.03, 0.12, 0.004), (0.03, 0.12, -0.004))]
    bm.faces.new(tail)
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.004)
    add('Tail', bm, 'fish', smooth=False)
    export('bait')


def smoke():
    reset()
    bm = bmesh.new()
    sphere(bm, Vector((0, 0, -0.005)), 0.055, (1, 1, 0.9), seg=16)
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, 0.035), plane_no=(0, 0, 1), clear_outer=True)
    add('Pot', bm, 'clay')
    bm = bmesh.new()
    cyl(bm, Vector((0, 0, 0.04)), 0.034, 0.03, 0.012)
    add('Rim', bm, 'clay_dark')
    bm = bmesh.new()
    sphere(bm, Vector((0, 0, 0.05)), 0.03, (1, 1, 0.55))
    jitter(bm, 0.006, 3)
    add('Herbs', bm, 'herb')
    bm = bmesh.new()
    cyl(bm, Vector((0.01, 0.0, 0.075)), 0.004, 0.003, 0.04, seg=6,
        rot=Matrix.Rotation(0.3, 4, 'Y'))
    add('Fuse', bm, 'cord')
    bm = bmesh.new()
    sphere(bm, Vector((0.016, 0.0, 0.096)), 0.006, seg=8)
    add('Ember', bm, 'ember')
    export('smoke')


def cucumber():
    reset()
    bm = bmesh.new()
    cyl(bm, Vector((0, 0, 0)), 0.026, 0.026, 0.2, seg=12, rot=ROT_Y)
    for v in bm.verts:                              # taper the ends, bend it a little
        t = v.co.y / 0.1
        s = 1 - 0.45 * t ** 4
        v.co.x *= s
        v.co.z = v.co.z * s + 0.025 * (1 - t * t) - 0.012
    bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if abs(e.verts[0].co.y - e.verts[1].co.y) > 0.05], cuts=6)
    jitter(bm, 0.002, 4)
    add('Cucumber', bm, 'cucumber')
    bm = bmesh.new()
    for i in range(9):                              # pale bumps
        a = i * 2.4
        y = -0.07 + i * 0.018
        sphere(bm, Vector((0.022 * math.cos(a), y, 0.022 * math.sin(a) + 0.02 * (1 - (y / 0.1) ** 2) - 0.012)), 0.004, seg=6)
    add('Bumps', bm, 'cucumber_light')
    bm = bmesh.new()
    cyl(bm, Vector((0, -0.106, -0.012)), 0.005, 0.003, 0.016, seg=6, rot=ROT_Y)
    add('Stalk', bm, 'leaf_dark')
    export('cucumber')


def bandage():
    reset()
    bm = bmesh.new()
    cyl(bm, Vector((0, 0, 0)), 0.036, 0.036, 0.07, seg=16, rot=Matrix.Rotation(math.pi / 2, 4, 'Y'))
    add('Roll', bm, 'linen')
    bm = bmesh.new()
    cyl(bm, Vector((0, 0, 0)), 0.011, 0.011, 0.072, seg=10, rot=Matrix.Rotation(math.pi / 2, 4, 'Y'))
    add('Core', bm, 'cord')
    bm = bmesh.new()                                # loose end hanging from the roll
    pts = []
    for i in range(7):
        t = i / 6
        pts.append(Vector((0, 0.036 + 0.01 * t, -0.03 * t ** 1.4 - 0.002 * i)))
    row0 = [bm.verts.new(p + Vector((-0.032, 0, 0))) for p in pts]
    row1 = [bm.verts.new(p + Vector((0.032, 0, 0))) for p in pts]
    for i in range(6):
        bm.faces.new((row0[i], row1[i], row1[i + 1], row0[i + 1]))
    for v in row0 + row1:                           # it hangs down the front, then drops
        v.co.y += 0.0
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.002)
    add('LooseEnd', bm, 'linen')
    export('bandage')


bait()
smoke()
cucumber()
bandage()
