"""Build Wren's outfit accessories, v2: medieval fantasy travelling gear.
Usage: blender -b --factory-startup --python build_outfit_v2.py -- <out_dir>

Source: the outfit sheet assets/art/concept/characters/wren/fantasy/wren_outfit_fantasy.jpg
(four layered coats: bound coat, Fever, Water, Cold). Each accessory is modelled in
Wren's body space (Blender metres, Wren faces -Y, left is +X), then moved so its origin
is the head of the bone it follows; the Accessory .tres offset undoes the bone's rest
rotation (OFFSETS printed at the end, computed from char_wren_v01.glb). Body fit from
the mesh: neck and scarf radius ~0.12 at z 1.29-1.41, chest front y -0.16 at z 1.25,
waist radius ~0.21 at z 0.76, forearm 0.32,0,1.07 -> 0.385,-0.058,0.875 (wrist r 0.04).
Mantles stop above the elbows and follow the chest bone; the capelet, cape and shawl
are skinned to radial CLOTH-* chains that Godot swings with SpringBoneSimulator3D
(src/gameplay/player/equipment/cloth_rig.gd), pushed off the arms by capsules.
Mesh helpers and painted textures come from the weapon v2 builder."""
import os, sys, math, json, struct
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
_W = os.path.normpath(os.path.join(HERE, '..', '..', '..', 'weapons', 'scripts', 'build_weapon_parts_v2.py'))
_SRC = open(_W).read()
exec(compile(_SRC[:_SRC.index('# ================================================================ POLE family')], _W, 'exec'))
GLB = os.path.normpath(os.path.join(HERE, '..', 'char_wren_v01.glb'))

PAL.update({
    'bark_leather': ((0.30, 0.12, 0.05), 'leather', 0.75, 0.0, 8.0),
    'bark_dark': ((0.16, 0.08, 0.04), 'leather', 0.85, 0.0, 8.0),
    'linen': ((0.78, 0.72, 0.58), 'bone', 0.95, 0.0, 10.0),
    'oilskin': ((0.36, 0.30, 0.08), 'smooth', 0.30, 0.0, 6.0),
    'oilskin_dark': ((0.22, 0.19, 0.06), 'smooth', 0.30, 0.0, 6.0),
    'reed': ((0.50, 0.44, 0.22), 'wood', 0.70, 0.0, 6.0),
    'felt': ((0.20, 0.26, 0.33), 'leather', 0.95, 0.0, 6.0),
    'fur': ((0.55, 0.47, 0.36), 'feather', 1.0, 0.0, 14.0),
    'wool': ((0.40, 0.44, 0.48), 'cord', 0.95, 0.0, 10.0),
    'herb': ((0.20, 0.28, 0.12), 'speckle', 0.85, 0.0, 30.0),
    'glow': ((0.95, 0.62, 0.22), 'smooth', 0.40, 0.0, 10.0),
})
BONES = {'head': ('DEF-head', Vector((0.0, -0.0181, 1.42))),
         'chest': ('DEF-spine.003', Vector((0.0, -0.0176, 1.12))),
         'hips': ('DEF-hips', Vector((0.0, 0.0366, 0.74))),
         'forearm.L': ('DEF-forearm.L', Vector((0.32, 0.0016, 1.07))),
         'forearm.R': ('DEF-forearm.R', Vector((-0.32, 0.0057, 1.07)))}
MADE = []

CLOTH_CHAINS = 8

def _ring_at(rings_, z):
    """Interpolated (rx, ry, cy) of a mantle at height z."""
    for (z0, rx0, ry0, cy0), (z1, rx1, ry1, cy1) in zip(rings_[:-1], rings_[1:]):
        if z1 <= z <= z0:
            f = (z0 - z) / (z0 - z1)
            return rx0 + (rx1 - rx0) * f, ry0 + (ry1 - ry0) * f, cy0 + (cy1 - cy0) * f
    z0, rx, ry, cy = rings_[-1] if z < rings_[-1][0] else rings_[0]
    return rx, ry, cy

def cloth_rig(rings_, origin):
    """Skin every mesh to CLOTH_CHAINS radial chains of two bones (CLOTH-<k>.1 shoulder to
    mid, CLOTH-<k>.2 mid to hem) under CLOTH-root, so Godot's SpringBoneSimulator3D can
    swing the hem and push it off the arms. Weights blend between the two nearest chains
    around the body and from root (collar) to hem along the height."""
    z_top, z_bot = rings_[1][0], rings_[-1][0] - 0.01
    z_mid = (z_top + z_bot) / 2
    arm = bpy.data.armatures.new('Cloth')
    ao = bpy.data.objects.new('ClothRig', arm)
    bpy.context.scene.collection.objects.link(ao)
    bpy.context.view_layer.objects.active = ao
    bpy.ops.object.mode_set(mode='EDIT')
    root = arm.edit_bones.new('CLOTH-root')
    root.head = (0, 0, 0); root.tail = (0, 0, 0.08)
    def rp(z, ang, out=0.0):
        rx, ry, cy = _ring_at(rings_, z)
        return Vector(((rx + out) * math.cos(ang), cy + (ry + out) * math.sin(ang), z)) - origin
    for k in range(CLOTH_CHAINS):
        ang = 2 * math.pi * k / CLOTH_CHAINS
        b1 = arm.edit_bones.new(f'CLOTH-{k}.1'); b1.head = rp(z_top, ang); b1.tail = rp(z_mid, ang)
        b1.parent = root
        b2 = arm.edit_bones.new(f'CLOTH-{k}.2'); b2.head = rp(z_mid, ang); b2.tail = rp(z_bot, ang)
        b2.parent = b1; b2.use_connect = True
    bpy.ops.object.mode_set(mode='OBJECT')
    for o in [o for o in bpy.data.objects if o.type == 'MESH']:
        groups = {n: o.vertex_groups.new(name=n) for n in ['CLOTH-root'] +
                  [f'CLOTH-{k}.{j}' for k in range(CLOTH_CHAINS) for j in (1, 2)]}
        for v in o.data.vertices:
            p_ = v.co + origin
            rx, ry, cy = _ring_at(rings_, p_.z)
            ang = math.atan2((p_.y - cy) / ry, p_.x / rx) % (2 * math.pi)
            f = ang / (2 * math.pi) * CLOTH_CHAINS
            k0 = int(f) % CLOTH_CHAINS; k1 = (k0 + 1) % CLOTH_CHAINS; fr = f - int(f)
            s = (z_top - p_.z) / (z_top - z_bot)
            w_root = max(0.0, min(1.0, 1.0 - s * 2.5))
            w2 = max(0.0, min(1.0, (s - 0.4) / 0.6))
            w1 = max(0.0, 1.0 - w_root - w2)
            groups['CLOTH-root'].add([v.index], w_root, 'REPLACE')
            for kk, wk in ((k0, 1 - fr), (k1, fr)):
                if w1 * wk > 0: groups[f'CLOTH-{kk}.1'].add([v.index], w1 * wk, 'ADD')
                if w2 * wk > 0: groups[f'CLOTH-{kk}.2'].add([v.index], w2 * wk, 'ADD')
        o.parent = ao
        mod = o.modifiers.new('Armature', 'ARMATURE'); mod.object = ao

def acc(name, bone, layers, cloth=None):
    reset()
    o_ = BONES[bone][1]
    for i, (m, fn) in enumerate(layers):
        b = bmesh.new(); fn(b)
        bmesh.ops.translate(b, vec=-o_, verts=b.verts)
        obj(f'{name}_{i}_{m}', b, m)
    if cloth:
        cloth_rig(cloth, o_)
    path = os.path.join(OUT, f'acc_{name}.glb')
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', export_yup=True,
                              export_apply=not cloth, export_skins=True)
    tris = sum(len(p.vertices) - 2 for o in bpy.data.objects if o.type == 'MESH' for p in o.data.polygons)
    print('ACC', name, BONES[bone][0], tris, 'cloth' if cloth else '')
    MADE.append((name, BONES[bone][0]))

def shell(bm, rings_, seg=24, thick=0.006, closed_front=True):
    """Surface through elliptical rings [(z, rx, ry, cy)], solidified outward."""
    t = bmesh.new()
    rr = []
    for z, rx, ry, cy in rings_:
        rr.append([t.verts.new((rx * math.cos(2 * math.pi * k / seg), cy + ry * math.sin(2 * math.pi * k / seg), z))
                   for k in range(seg)])
    for a, b in zip(rr[:-1], rr[1:]):
        for k in range(seg):
            j = (k + 1) % seg
            t.faces.new((a[k], a[j], b[j], b[k]))
    bmesh.ops.recalc_face_normals(t, faces=t.faces)
    bmesh.ops.solidify(t, geom=t.faces[:], thickness=thick)
    merge(bm, t)

def ring_point(z, rx, ry, cy, ang):
    return Vector((rx * math.cos(ang), cy + ry * math.sin(ang), z))

def along(a, b, t):
    return Vector(a).lerp(Vector(b), t)

def sleeve_tube(bm, a, b, t0, t1, r0, r1, seg=14, thick=0.004):
    """A cuff around the segment a->b between t0 and t1 (forearm bracers)."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    q = Vector((0, 1, 0)).rotation_difference(d)
    L = (b - a).length
    t = bmesh.new()
    lathe(t, [(r0, 0.0), (r0 + thick, 0.0), (r1 + thick, (t1 - t0) * L), (r1, (t1 - t0) * L), (r0, 0.0)], seg)
    merge(bm, t, Matrix.Translation(a.lerp(b, t0)) @ q.to_matrix().to_4x4())

# ================================================================ bound coat (default)
WAIST = (0.80, 0.215, 0.19, 0.01)
def belt_leather(bm):
    z, rx, ry, cy = WAIST
    shell(bm, [(z - 0.028, rx, ry, cy), (z + 0.028, rx + 0.004, ry + 0.004, cy)], 32, 0.008)
    for ang in (-1.05, -2.1):                           # small pouches front-left and front-right
        p = ring_point(z - 0.06, rx + 0.03, ry + 0.03, cy, ang)
        box(bm, p, (0.07, 0.035, 0.075), 0.008, Matrix.Translation(p) @ Matrix.Rotation(ang + math.pi / 2, 4, 'Z') @ Matrix.Translation(-p))
def belt_dark(bm):
    z, rx, ry, cy = WAIST
    for ang in (-1.05, -2.1):
        p = ring_point(z - 0.022, rx + 0.032, ry + 0.032, cy, ang)
        box(bm, p, (0.075, 0.04, 0.014), 0.003, Matrix.Translation(p) @ Matrix.Rotation(ang + math.pi / 2, 4, 'Z') @ Matrix.Translation(-p))
def belt_brass(bm):
    z, rx, ry, cy = WAIST
    p = ring_point(z, rx + 0.01, ry + 0.01, cy, -math.pi / 2)
    t = bmesh.new(); torus(t, (0, 0, 0), 0.026, 0.004, 'Z', 16, 5)
    bmesh.ops.scale(t, vec=(1.0, 1.0, 1.3), verts=t.verts)
    merge(bm, t, Matrix.Translation(p) @ Matrix.Rotation(math.radians(90), 4, 'X'))
    for ang in (-1.05, -2.1):
        q = ring_point(z - 0.05, rx + 0.052, ry + 0.052, cy, ang)
        ball(bm, q, 0.006, 1)
    # quill case caps (left hip) and ink-horn collar (right hip)
    qc = ring_point(z - 0.09, rx + 0.03, ry + 0.03, cy, -0.35)
    for dz in (-0.07, 0.07):
        t = bmesh.new(); tube(t, -0.008, 0.008, 0.016, 0.016, 10)
        merge(bm, t, Matrix.Translation(qc + Vector((0, 0, dz))) @ Matrix.Rotation(math.radians(90), 4, 'X') @ Matrix.Rotation(math.radians(12), 4, 'Z'))
    ih = ring_point(z - 0.08, rx + 0.035, ry + 0.035, cy, -2.75)
    t = bmesh.new(); tube(t, -0.006, 0.006, 0.02, 0.02, 10)
    merge(bm, t, Matrix.Translation(ih + Vector((0, 0, 0.03))) @ Matrix.Rotation(math.radians(90), 4, 'X'))
def belt_wood(bm):
    z, rx, ry, cy = WAIST
    qc = ring_point(z - 0.09, rx + 0.03, ry + 0.03, cy, -0.35)
    t = bmesh.new(); tube(t, -0.07, 0.07, 0.014, 0.014, 10)
    merge(bm, t, Matrix.Translation(qc) @ Matrix.Rotation(math.radians(90), 4, 'X') @ Matrix.Rotation(math.radians(12), 4, 'Z'))
def belt_horn(bm):
    z, rx, ry, cy = WAIST
    ih = ring_point(z - 0.08, rx + 0.035, ry + 0.035, cy, -2.75)
    pts = [ih + Vector((0, 0, 0.03)), ih + Vector((0.005, 0, -0.02)), ih + Vector((0.02, -0.005, -0.06)), ih + Vector((0.04, -0.01, -0.08))]
    for i in range(3):
        a, b = pts[i], pts[i + 1]
        d = (b - a); q = Vector((0, 1, 0)).rotation_difference(d.normalized())
        t = bmesh.new(); tube(t, 0, d.length, 0.019 - 0.006 * i, 0.013 - 0.006 * i, 10)
        merge(bm, t, Matrix.Translation(a) @ q.to_matrix().to_4x4())
acc('scribe_belt', 'hips', [('leather', belt_leather), ('bark_dark', belt_dark), ('brass', belt_brass),
                            ('oak', belt_wood), ('horn', belt_horn)])

FORE = {'L': ((0.32, 0.0016, 1.07), (0.385, -0.0579, 0.875)), 'R': ((-0.32, 0.0057, 1.07), (-0.385, -0.0577, 0.875))}
def bracer(side, mat_main='leather'):
    a, b = FORE[side]
    def main(bm):
        sleeve_tube(bm, a, b, 0.30, 0.95, 0.050, 0.041, 16, 0.004)
    def straps(bm):
        for t_ in (0.40, 0.88):
            r_ = 0.054 - 0.010 * (t_ - 0.30) / 0.65
            sleeve_tube(bm, a, b, t_ - 0.02, t_ + 0.02, r_, r_ - 0.001, 16, 0.003)
    def lace(bm):
        A, B = Vector(a), Vector(b)
        d = (B - A).normalized()
        side_v = d.cross(Vector((0, 0, 1))).normalized()
        if side_v.y > 0:
            side_v = -side_v                            # the lacing faces forward (-Y)
        pts = []
        for i in range(9):
            t_ = 0.48 + 0.34 * i / 8
            r = 0.0545 - 0.010 * (t_ - 0.30) / 0.65
            up = d.cross(side_v).normalized()
            pts.append(A.lerp(B, t_) + side_v * r + up * (0.012 if i % 2 else -0.012))
        path_tube(bm, pts, 0.0018, 4)
    return [(mat_main, main), ('bark_dark', straps), ('cord', lace)]
acc('bracer_l', 'forearm.L', bracer('L'))
acc('bracer_r', 'forearm.R', bracer('R'))

# ================================================================ Fever coat
MANTLE = [(1.405, 0.125, 0.115, -0.01), (1.36, 0.17, 0.15, -0.012), (1.30, 0.225, 0.185, -0.015),
          (1.24, 0.26, 0.205, -0.015), (1.19, 0.275, 0.215, -0.015)]
def capelet_base(bm):
    shell(bm, MANTLE, 28, 0.006)
    t = bmesh.new(); torus(t, (0, 0, 0), 0.10, 0.04, 'Z', 16, 8)   # folded hood at the nape
    bmesh.ops.scale(t, vec=(1.0, 0.55, 0.9), verts=t.verts)
    merge(bm, t, Matrix.Translation((0, 0.12, 1.40)) @ Matrix.Rotation(math.radians(20), 4, 'X'))
def capelet_scales(bm):
    rows = [(1.34, 0.17, 0.15, 16), (1.29, 0.215, 0.18, 20), (1.24, 0.25, 0.20, 22), (1.195, 0.268, 0.21, 24)]
    for ri, (z, rx, ry, n) in enumerate(rows):
        for k in range(n):
            ang = 2 * math.pi * (k + 0.5 * (ri % 2)) / n
            p = ring_point(z, rx + 0.008, ry + 0.008, -0.015, ang)
            nrm = Vector((math.cos(ang) / rx, math.sin(ang) / ry, 0.35)).normalized()
            w = 2 * math.pi * min(rx, ry) / n * 0.75
            t = bmesh.new()
            pts = [(-w, 0.0), (w, 0.0), (w * 0.8, -0.045), (0, -0.06), (-w * 0.8, -0.045)]
            vs = [t.verts.new((x, 0, y)) for x, y in pts]
            t.faces.new(vs)
            bmesh.ops.solidify(t, geom=t.faces[:], thickness=0.004)
            tang = Vector((-math.sin(ang), math.cos(ang), 0)).normalized()
            down = nrm.cross(tang).normalized()
            M = Matrix((tang, nrm, -down)).transposed().to_4x4()
            merge(bm, t, Matrix.Translation(p + Vector((0, 0, 0.02))) @ M)
def capelet_cord(bm):
    path_tube(bm, [ring_point(1.39, 0.135, 0.125, -0.01, a) for a in [math.radians(200 + 10 * i) for i in range(15)]], 0.004, 5)
    ball(bm, ring_point(1.385, 0.14, 0.13, -0.01, math.radians(270)), 0.01, 1)
acc('scale_capelet', 'chest', [('bark_leather', capelet_base), ('bark_dark', capelet_scales), ('cord', capelet_cord)], MANTLE)

HEAD_C = Vector((0.0, -0.02, 1.575))
def mask_cloth(bm):
    t = bmesh.new()
    rings_ = []
    for z in (1.43, 1.46, 1.49, 1.52):
        ring = []
        for k in range(13):
            ang = math.radians(-160 + 140 * k / 12)    # front half of the face
            bulge = 1.0 + 0.10 * math.cos(math.radians(-90) - ang) * (1 - abs(z - 1.475) * 12)
            ring.append(t.verts.new((0.122 * bulge * math.cos(ang), -0.02 + 0.13 * bulge * math.sin(ang), z)))
        rings_.append(ring)
    for a, b in zip(rings_[:-1], rings_[1:]):
        for k in range(12):
            t.faces.new((a[k], a[k + 1], b[k + 1], b[k]))
    bmesh.ops.recalc_face_normals(t, faces=t.faces)
    bmesh.ops.solidify(t, geom=t.faces[:], thickness=0.004)
    merge(bm, t)
def mask_bark(bm):
    for k, (ang, z) in enumerate(((-100, 1.47), (-80, 1.475), (-118, 1.462), (-62, 1.462))):
        p = Vector((0.137 * math.cos(math.radians(ang)), -0.02 + 0.147 * math.sin(math.radians(ang)), z))
        q = Vector((0, 1, 0)).rotation_difference(Vector((math.cos(math.radians(ang)), math.sin(math.radians(ang)), 0)))
        plate(bm, [(-0.012, -0.03), (0.012, -0.028), (0.010, 0.03), (-0.011, 0.028)], 0.004,
              Matrix.Translation(p) @ q.to_matrix().to_4x4() @ Matrix.Rotation(math.radians(90), 4, 'X'))
def mask_ties(bm):
    for z in (1.445, 1.505):
        path_tube(bm, [Vector((0.135 * math.cos(math.radians(a)), -0.02 + 0.135 * math.sin(math.radians(a)), z))
                       for a in range(-170, 171, 20)], 0.0028, 5)
def mask_herb(bm):
    for k in range(4):
        ball(bm, (0.105 + 0.008 * k, -0.11 + 0.006 * k, 1.50 + 0.012 * k), 0.012, 1, (0.6, 0.4, 1.4))
acc('bark_mask', 'head', [('linen', mask_cloth), ('bark_leather', mask_bark), ('leather', mask_ties), ('herb', mask_herb)])

# ================================================================ Water coat
CAPE = [(1.405, 0.125, 0.115, -0.01), (1.35, 0.19, 0.165, -0.012), (1.28, 0.25, 0.205, -0.015),
        (1.21, 0.29, 0.23, -0.015), (1.16, 0.305, 0.24, -0.015)]
def cape_main(bm):
    shell(bm, CAPE, 32, 0.006)
def cape_collar(bm):
    shell(bm, [(1.40, 0.128, 0.118, -0.01), (1.45, 0.13, 0.12, -0.012)], 24, 0.006)
    for z in (1.415, 1.385):                            # two toggles at the throat
        p = ring_point(z, 0.13, 0.125, -0.01, math.radians(270)) + Vector((0, -0.005, 0))
        t = bmesh.new(); tube(t, -0.012, 0.012, 0.004, 0.004, 6)
        merge(bm, t, Matrix.Translation(p) @ Matrix.Rotation(math.radians(90), 4, 'Z'))
acc('oilskin_cape', 'chest', [('oilskin', cape_main), ('oilskin_dark', cape_collar)], CAPE)

def hat_brim(bm):
    t = bmesh.new()
    lathe(t, [(0.155, 0.0), (0.30, -0.05), (0.31, -0.056), (0.30, -0.062), (0.155, -0.008)], 32)
    merge(bm, t, Matrix.Translation((0, -0.02, 1.60)) @ Matrix.Rotation(math.radians(90), 4, 'X'))
acc('oilskin_hat', 'head', [('oilskin', lambda bm: lathe(bm, [(0, 0.13), (0.05, 0.125), (0.11, 0.09), (0.15, 0.045), (0.163, 0.0), (0, 0.0)], 24,
                                                                Matrix.Translation((0, -0.02, 1.60)) @ Matrix.Rotation(math.radians(90), 4, 'X'))),
                            ('oilskin', hat_brim),
                            ('leather', lambda bm: lathe(bm, [(0, 0.0), (0.166, 0.0), (0.162, 0.028), (0, 0.028)], 24,
                                                         Matrix.Translation((0, -0.02, 1.60)) @ Matrix.Rotation(math.radians(90), 4, 'X')))])

def reed_guard(side):
    a, b = FORE[side]
    A, B = Vector(a), Vector(b)
    d = (B - A).normalized()
    q = Vector((0, 1, 0)).rotation_difference(d)
    L = (B - A).length
    def reeds(bm):
        for k in range(14):
            ang = 2 * math.pi * k / 14
            r = 0.047
            t = bmesh.new(); tube(t, 0.0, 0.45 * L, 0.0055, 0.005, 6)
            merge(bm, t, Matrix.Translation(A.lerp(B, 0.5)) @ q.to_matrix().to_4x4() @ Matrix.Translation((r * math.cos(ang), 0, r * math.sin(ang))))
    def ties(bm):
        for t_ in (0.55, 0.72, 0.88):
            sleeve_tube(bm, a, b, t_ - 0.015, t_ + 0.015, 0.053, 0.052, 16, 0.003)
    return [('reed', reeds), ('hemp', ties)]
acc('reed_guard_l', 'forearm.L', reed_guard('L'))
acc('reed_guard_r', 'forearm.R', reed_guard('R'))

def rope_coil(bm):
    z, rx, ry, cy = WAIST
    p = ring_point(z - 0.11, rx + 0.05, ry + 0.05, cy, -0.25)
    pts = []
    for i in range(4 * 20 + 1):
        a = 2 * math.pi * i / 20
        pts.append(p + Vector((0.0, 0.055 * math.cos(a), 0.07 * math.sin(a))) + Vector((0.004 * i / 20, 0, 0)))
    path_tube(bm, pts, 0.0055, 6)
def net_float(bm):
    z, rx, ry, cy = WAIST
    p = ring_point(z - 0.16, rx + 0.04, ry + 0.04, cy, 0.45)
    for i in range(7):                                  # a small net bag hanging at the left hip
        a = 2 * math.pi * i / 7
        path_tube(bm, [p + Vector((0.035 * math.cos(a), 0.035 * math.sin(a), 0.05)), p + Vector((0.03 * math.cos(a), 0.03 * math.sin(a), -0.02)),
                       p + Vector((0, 0, -0.05))], 0.0015, 4)
    for dz in (0.03, 0.0, -0.03):
        rr = 0.034 - abs(dz) * 0.2
        path_tube(bm, [p + Vector((rr * math.cos(2 * math.pi * k / 12), rr * math.sin(2 * math.pi * k / 12), dz)) for k in range(12)], 0.0015, 4, closed=True)
def float_cork(bm):
    z, rx, ry, cy = WAIST
    p = ring_point(z - 0.16, rx + 0.04, ry + 0.04, cy, 0.45)
    ball(bm, p + Vector((0, 0, -0.005)), 0.022, 2, (1, 1, 0.8))
acc('rope_coil', 'hips', [('hemp', rope_coil), ('cord', net_float), ('bark_leather', float_cork)])

# ================================================================ Cold coat
def cap_crown(bm):
    lathe(bm, [(0, 0.15), (0.06, 0.145), (0.11, 0.11), (0.142, 0.06), (0.15, 0.0), (0, 0.0)], 24,
          Matrix.Translation((0, -0.015, 1.60)) @ Matrix.Rotation(math.radians(90), 4, 'X'))
    ball(bm, (0, -0.015, 1.758), 0.02, 2)               # knob on top
def cap_fur(bm):
    t = bmesh.new(); torus(t, (0, 0, 0), 0.152, 0.02, 'Y', 28, 8)
    bmesh.ops.scale(t, vec=(1.0, 1.0, 1.08), verts=t.verts)
    merge(bm, t, Matrix.Translation((0, -0.015, 1.605)) @ Matrix.Rotation(math.radians(90), 4, 'X'))
    for sx in (-1, 1):
        ball(bm, (0.14 * sx, -0.005, 1.53), 0.05, 2, (0.38, 0.95, 1.25))
acc('fur_cap', 'head', [('felt', cap_crown), ('fur', cap_fur)])

SHAWL = [(1.43, 0.135, 0.125, -0.01), (1.38, 0.165, 0.15, -0.012), (1.31, 0.215, 0.18, -0.015),
         (1.25, 0.225, 0.19, -0.02), (1.20, 0.215, 0.185, -0.03)]
def shawl_wool(bm):
    shell(bm, SHAWL, 28, 0.012)
    for k in range(14):                                 # fringe along the hem, front and sides
        ang = math.radians(200 + 140 * k / 13)
        p = ring_point(1.20, 0.22, 0.19, -0.03, ang)
        path_tube(bm, [p, p + Vector((0, 0, -0.035))], 0.0025, 4)
def shawl_fur(bm):
    t = bmesh.new(); torus(t, (0, 0, 0), 0.13, 0.024, 'Y', 24, 8)
    bmesh.ops.scale(t, vec=(1.0, 0.93, 1.0), verts=t.verts)
    merge(bm, t, Matrix.Translation((0, -0.012, 1.41)) @ Matrix.Rotation(math.radians(90), 4, 'X'))
acc('wool_shawl', 'chest', [('wool', shawl_wool), ('fur', shawl_fur)], SHAWL)

def lantern_iron(bm):
    z, rx, ry, cy = WAIST
    p = ring_point(z - 0.12, rx + 0.06, ry + 0.06, cy, 0.15)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(bm, p + Vector((sx * 0.027, sy * 0.027, 0)), (0.007, 0.007, 0.10), 0.001)
    box(bm, p + Vector((0, 0, 0.055)), (0.065, 0.065, 0.012), 0.003)
    box(bm, p + Vector((0, 0, -0.055)), (0.065, 0.065, 0.012), 0.003)
    lathe(bm, [(0, 0.0), (0.022, 0.0), (0.0, 0.03)], 4, Matrix.Translation(p + Vector((0, 0, 0.06))) @ Matrix.Rotation(math.radians(90), 4, 'X'))
    t = bmesh.new(); torus(t, (0, 0, 0), 0.014, 0.0028, 'X', 10, 4)
    merge(bm, t, Matrix.Translation(p + Vector((0, 0, 0.105))))
    path_tube(bm, [p + Vector((0, 0, 0.12)), ring_point(z - 0.01, rx + 0.02, ry + 0.02, cy, 0.15)], 0.003, 4)
def lantern_glow(bm):
    z, rx, ry, cy = WAIST
    p = ring_point(z - 0.12, rx + 0.06, ry + 0.06, cy, 0.15)
    box(bm, p, (0.05, 0.05, 0.095), 0.002)
acc('horn_lantern', 'hips', [('iron', lantern_iron), ('glow', lantern_glow)])

# ---------------------------------------------------------------- offsets for the .tres files
def _gltf_offsets():
    b = open(GLB, 'rb').read()
    g = json.loads(b[20:20 + struct.unpack('<I', b[12:16])[0]])
    nodes = g['nodes']; parent = {}
    for i, n in enumerate(nodes):
        for c in n.get('children', []):
            parent[c] = i
    def local(i):
        n = nodes[i]
        x, y, z, w = n.get('rotation', [0, 0, 0, 1])
        R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                      [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                      [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
        return R
    def glob(i):
        return local(i) if i not in parent else glob(parent[i]) @ local(i)
    return {n.get('name'): glob(i) for i, n in enumerate(nodes)}
G = _gltf_offsets()
for name, bone in MADE:
    R = G[bone]
    vals = ', '.join(f'{v:.5f}'.rstrip('0').rstrip('.') if abs(v) > 1e-9 else '0' for v in R.T.flatten())
    print(f'OFFSET acc_{name} {bone} Transform3D({vals}, 0, 0, 0)')
print('DONE')
