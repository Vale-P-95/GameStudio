"""Build Wren's four quick tools, v2: medieval fantasy craft (I-51: bait, smoke, cucumber, bandage).
Usage: blender -b --factory-startup --python build_quick_tools_v2.py -- <out_dir>

Source: the item sheet assets/art/concept/characters/wren/fantasy/wren_oggetti_fantasy.jpg.
Same conventions as v1 (build_quick_tools.py): each tool is centred on its origin, the
middle of Wren's fist (EquipmentRig's off-hand grip socket); Blender +Y is the tool's
forward; real sizes scaled by READ_SCALE so they read at play distance.
Mesh helpers, painted textures and the material table come from the weapon v2 builder
(assets/art/3d/weapons/scripts/build_weapon_parts_v2.py, its part above the POLE family).
- bait: dried meat and herbs in cheesecloth, twine tied in a cross, a bone and a thyme sprig;
- smoke: a round terracotta pot with incised spiral bands, a waxed cloth plug and a lit fuse;
- cucumber: the kappa's offering on a folded bamboo-leaf tray, a cord and a paper slip;
- bandage: a rolled linen bandage and a corked salve jar with a pressed sage leaf."""
import os, sys, math
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
_W = os.path.join(HERE, '..', '..', 'weapons', 'scripts', 'build_weapon_parts_v2.py')
_SRC = open(_W).read()
exec(compile(_SRC[:_SRC.index('# ================================================================ POLE family')], _W, 'exec'))

PAL.update({
    'linen': ((0.80, 0.76, 0.64), 'bone', 0.95, 0.0, 12.0),
    'meat': ((0.30, 0.07, 0.06), 'leather', 0.60, 0.0, 20.0),
    'herb': ((0.16, 0.24, 0.10), 'speckle', 0.85, 0.0, 30.0),
    'terracotta': ((0.46, 0.18, 0.10), 'speckle', 0.85, 0.0, 14.0),
    'terracotta_dark': ((0.28, 0.10, 0.06), 'speckle', 0.85, 0.0, 14.0),
    'cucumber': ((0.10, 0.24, 0.06), 'speckle', 0.45, 0.0, 20.0),
    'bamboo': ((0.34, 0.42, 0.16), 'wood', 0.70, 0.0, 6.0),
    'redcord': ((0.36, 0.10, 0.06), 'cord', 0.80, 0.0, 14.0),
    'paper': ((0.86, 0.80, 0.66), 'speckle', 0.90, 0.0, 10.0),
    'gold': ((0.80, 0.55, 0.15), 'brass', 0.30, 1.0, 10.0),
    'ember': ((0.95, 0.40, 0.08), 'smooth', 0.50, 0.0, 10.0),
    'jar': ((0.55, 0.42, 0.28), 'smooth', 0.25, 0.0, 10.0),
    'salve': ((0.45, 0.34, 0.18), 'speckle', 0.70, 0.0, 20.0),
})
READ_SCALE = 1.2

def tool(name, layers):
    reset()
    for i, (m, fn) in enumerate(layers):
        b = bmesh.new(); fn(b)
        bmesh.ops.scale(b, vec=(READ_SCALE,) * 3, verts=b.verts)
        obj(f'{name}_{i}_{m}', b, m)
    path = os.path.join(OUT, f'tool_{name}.glb')
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', export_yup=True, export_apply=True)
    tris = sum(len(p.vertices) - 2 for o in bpy.data.objects if o.type == 'MESH' for p in o.data.polygons)
    print('RESULT', name, tris)

def lumpy(bm, c, r, scale, amount, seed):
    t = bmesh.new()
    bmesh.ops.create_icosphere(t, subdivisions=3, radius=r,
                               matrix=Matrix.Translation(c) @ Matrix.Diagonal((*scale, 1)))
    rng = np.random.default_rng(seed)
    for v in t.verts:
        n = v.co - Vector(c)
        if n.length > 0:
            v.co += n.normalized() * float(rng.normal(0, amount))
    merge(bm, t)

# ---------------------------------------------------------------- bait
def bait_cloth(bm):
    lumpy(bm, (0, 0, 0), 0.05, (0.9, 1.35, 0.7), 0.003, 1)
def bait_meat(bm):
    lumpy(bm, (0.0, -0.062, 0.0), 0.022, (1.3, 0.7, 0.9), 0.002, 2)   # meat showing at the open end
def bait_twine(bm):
    for y in (-0.025, 0.03):
        t = bmesh.new(); torus(t, (0, 0, 0), 0.045, 0.0025, 'Y', 16, 5)
        bmesh.ops.scale(t, vec=(0.92, 1, 0.72), verts=t.verts)
        merge(bm, t, Matrix.Translation((0, y, 0)))
    t = bmesh.new(); torus(t, (0, 0, 0), 0.066, 0.0025, 'X', 18, 5)
    bmesh.ops.scale(t, vec=(1, 1, 0.55), verts=t.verts)
    merge(bm, t)
    path_tube(bm, [(0, 0.0, 0.036), (0.012, 0.01, 0.045), (0.022, 0.0, 0.04)], 0.0025, 5)   # the knot
def bait_bone(bm):
    path_tube(bm, [(-0.03, -0.02, 0.04), (0.03, 0.03, 0.042)], 0.0045, 6)
    for p in ((-0.03, -0.02, 0.04), (0.03, 0.03, 0.042)):
        for d in (-0.005, 0.005):
            ball(bm, (p[0] + d, p[1] - d, p[2]), 0.0065, 1)
def bait_herb(bm):
    stem = [(0.0, 0.01, 0.04), (0.02, 0.04, 0.05), (0.035, 0.07, 0.055)]
    path_tube(bm, stem, 0.0015, 4)
    for i in range(9):
        f = i / 8
        p = Vector(stem[0]).lerp(Vector(stem[2]), f)
        for s in (1, -1):
            ball(bm, (p.x + s * 0.005, p.y, p.z + 0.002), 0.0035, 1, (1.4, 0.6, 0.5))
tool('bait', [('linen', bait_cloth), ('meat', bait_meat), ('hemp', bait_twine),
              ('bone', bait_bone), ('herb', bait_herb)])

# ---------------------------------------------------------------- smoke pot
POT = [(0, -0.05), (0.03, -0.05), (0.048, -0.035), (0.056, -0.01), (0.054, 0.015), (0.042, 0.035),
       (0.022, 0.045), (0.019, 0.055), (0.024, 0.062), (0.018, 0.064), (0, 0.064)]
def pot_body(bm):
    lathe(bm, [(r, y) for r, y in POT], 18, Matrix.Rotation(math.radians(90), 4, 'X'))
def pot_bands(bm):
    for y, r in ((-0.012, 0.0565), (0.002, 0.0565), (0.02, 0.051)):
        t = bmesh.new(); torus(t, (0, y, 0), r, 0.0018, 'Y', 24, 4)
        merge(bm, t, Matrix.Rotation(math.radians(90), 4, 'X'))
    pts = []                                            # incised spiral between the bands
    for i in range(49):
        a = 2 * math.pi * i / 48
        pts.append((0.0567 * math.cos(a), 0.0567 * math.sin(a), -0.004 + 0.004 * math.sin(a * 6)))
    path_tube(bm, pts, 0.0014, 4, closed=True)
def pot_plug(bm):
    lathe(bm, [(0, 0.06), (0.019, 0.06), (0.022, 0.07), (0.02, 0.08), (0, 0.082)], 12,
          Matrix.Rotation(math.radians(90), 4, 'X'))
def pot_fuse(bm):
    pts = []
    for i in range(13):
        f = i / 12
        pts.append((0.004 * math.cos(f * 20) + 0.01 * f, 0.004 * math.sin(f * 20), 0.08 + 0.035 * f))
    path_tube(bm, pts, 0.0025, 5)
def pot_ember(bm):
    ball(bm, (0.012, 0.0, 0.117), 0.0045, 1)
tool('smoke', [('terracotta', pot_body), ('terracotta_dark', pot_bands), ('linen', pot_plug),
               ('hemp', pot_fuse), ('ember', pot_ember)])

# ---------------------------------------------------------------- cucumber offering
def cuc_body(bm):
    prof = []
    for i in range(15):
        f = i / 14
        y = -0.10 + 0.20 * f
        r = 0.025 * (1 - (2 * f - 1) ** 6) ** 0.5 + 0.002
        prof.append((r, y))
    prof = [(0, -0.102)] + prof + [(0, 0.102)]
    t = bmesh.new(); lathe(t, prof, 14)
    rng = np.random.default_rng(4)
    for v in t.verts:
        f = (v.co.y + 0.1) / 0.2
        v.co.z += 0.012 * math.sin(math.pi * f)          # a gentle bend
        v.co.x += float(rng.normal(0, 0.0006)); v.co.z += float(rng.normal(0, 0.0006))
    merge(bm, t, Matrix.Translation((0, 0, 0.012)))
def cuc_bumps(bm):
    for i in range(16):
        a = i * 2.4
        f = (i + 0.5) / 16
        y = -0.085 + 0.17 * f
        rr = 0.025 * (1 - (2 * f - 1) ** 6) ** 0.5
        ball(bm, (rr * math.cos(a), y, rr * math.sin(a) + 0.012 + 0.012 * math.sin(math.pi * f)), 0.0028, 1)
    path_tube(bm, [(0, -0.10, 0.012), (0.002, -0.115, 0.014)], 0.003, 5)   # stalk
def cuc_tray(bm):
    for k in range(5):                                  # folded bamboo leaves side by side
        x = -0.03 + 0.015 * k
        plate(bm, [(x - 0.008, -0.12), (x + 0.008, -0.12), (x + 0.009, 0.12), (x - 0.009, 0.12)], 0.003,
              Matrix.Translation((0, 0, -0.016 + 0.004 * abs(k - 2))))
def cuc_tray_ribs(bm):
    for y in (-0.10, 0.10):
        box(bm, (0, y, -0.011), (0.085, 0.006, 0.004), 0.001)
def cuc_cord(bm):
    t = bmesh.new(); torus(t, (0, 0, 0), 0.03, 0.002, 'Y', 16, 4)
    bmesh.ops.scale(t, vec=(1.4, 1, 1.2), verts=t.verts)
    merge(bm, t, Matrix.Translation((0, 0.02, 0.0)))
def cuc_paper(bm):
    plate(bm, [(0.03, 0.0), (0.065, 0.0), (0.065, 0.04), (0.03, 0.04)], 0.001,
          Matrix.Translation((0, 0, -0.008)) @ Matrix.Rotation(math.radians(8), 4, 'Z'))
def cuc_gold(bm):
    path_tube(bm, [(0.038, 0.012, -0.0068), (0.048, 0.022, -0.0068), (0.056, 0.016, -0.0068)], 0.0012, 4)
tool('cucumber', [('cucumber', cuc_body), ('herb', cuc_bumps), ('bamboo', cuc_tray),
                  ('bamboo', cuc_tray_ribs), ('redcord', cuc_cord), ('paper', cuc_paper), ('gold', cuc_gold)])

# ---------------------------------------------------------------- bandage and salve
def band_roll(bm):
    lathe(bm, [(0.011, -0.035), (0.036, -0.035), (0.037, -0.03), (0.037, 0.03), (0.036, 0.035),
               (0.011, 0.035), (0.011, -0.035)], 18, Matrix.Translation((-0.015, 0, 0)) @ Matrix.Rotation(math.radians(90), 4, 'Z'))
    pts = []                                            # loose end hanging down the front
    for i in range(7):
        f = i / 6
        pts.append((-0.015, 0.037 + 0.008 * f, -0.03 * f ** 1.4))
    t = bmesh.new()
    r0 = [t.verts.new(Vector(p) + Vector((-0.033, 0, 0))) for p in pts]
    r1 = [t.verts.new(Vector(p) + Vector((0.033, 0, 0))) for p in pts]
    for i in range(6):
        t.faces.new((r0[i], r1[i], r1[i + 1], r0[i + 1]))
    bmesh.ops.solidify(t, geom=t.faces[:], thickness=0.002)
    merge(bm, t)
def band_string(bm):
    t = bmesh.new(); torus(t, (0, 0, 0), 0.038, 0.0018, 'X', 20, 4)
    merge(bm, t, Matrix.Translation((-0.015, 0, 0)))
def jar_body(bm):
    lathe(bm, [(0, -0.03), (0.02, -0.03), (0.023, -0.024), (0.023, 0.012), (0.019, 0.018), (0.02, 0.022), (0, 0.022)],
          14, Matrix.Translation((0.04, 0.0, 0.0)) @ Matrix.Rotation(math.radians(90), 4, 'X'))
def jar_cap(bm):
    lathe(bm, [(0, 0.019), (0.024, 0.019), (0.026, 0.012), (0.027, 0.008), (0.022, 0.026), (0, 0.029)],
          14, Matrix.Translation((0.04, 0.0, 0.0)) @ Matrix.Rotation(math.radians(90), 4, 'X'))
def jar_tie(bm):
    t = bmesh.new(); torus(t, (0, 0, 0), 0.0215, 0.0015, 'Z', 16, 4)
    merge(bm, t, Matrix.Translation((0.04, 0.0, 0.016)))
def jar_leaf(bm):
    plate(bm, [(0, -0.012), (0.006, -0.004), (0.005, 0.008), (0, 0.013), (-0.005, 0.008), (-0.006, -0.004)], 0.0012,
          Matrix.Translation((0.04, -0.0235, -0.006)) @ Matrix.Rotation(math.radians(90), 4, 'X'))
tool('bandage', [('linen', band_roll), ('hemp', band_string), ('jar', jar_body), ('linen', jar_cap),
                 ('redcord', jar_tie), ('herb', jar_leaf)])
print('DONE')
