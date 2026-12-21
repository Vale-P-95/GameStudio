"""Build Wren's accessories as GLBs, fitted to the body of char_wren_v01.
v01: build_outfit_v2.py now rebuilds the oilskin hat, fur cap and bark mask (and adds the
medieval outfit pieces); this script still makes the binder's kit.
Usage: blender -b --factory-startup --python build_accessories.py -- <out_dir>

Each accessory is modelled in Wren's body space (Blender: metres, Wren faces -Y,
left is +X) and then moved so its origin is the head of the bone it follows.
The bone's rest rotation is undone in Godot by the Accessory offset (see the
.tres files in src/resources/equipment/). Head measurements used for the fit:
head with hair x +-0.135, y -0.16..0.12, top z 1.70; waist radius ~0.21 at z 0.76."""
import bpy, bmesh, math, sys, os
from mathutils import Vector, Matrix

OUT = sys.argv[-1]
os.makedirs(OUT, exist_ok=True)
BONE = {'head': Vector((0.0, -0.018, 1.42)), 'hips': Vector((0.0, 0.0366, 0.74))}
PAL = {
    'oilskin': ((0.55, 0.43, 0.16), 0.25), 'felt': ((0.30, 0.36, 0.44), 0.9),
    'fur': ((0.86, 0.82, 0.74), 1.0), 'bark_cloth': ((0.50, 0.22, 0.12), 0.9),
    'herb': ((0.32, 0.44, 0.22), 0.8), 'leather': ((0.40, 0.23, 0.12), 0.7),
    'leather_dark': ((0.26, 0.15, 0.08), 0.7), 'linen': ((0.88, 0.84, 0.74), 0.9),
    'clay': ((0.66, 0.42, 0.30), 0.9), 'cord': ((0.78, 0.69, 0.50), 0.9), 'brass': ((0.70, 0.55, 0.25), 0.35),
}

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def mat(name):
    m = bpy.data.materials.get('M_' + name)
    if m is None:
        col, rough = PAL[name]
        m = bpy.data.materials.new('M_' + name); m.use_nodes = True
        b = m.node_tree.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough
        b.inputs['Metallic'].default_value = 0.8 if name == 'brass' else 0.0
    return m

def add(name, bm, material, smooth=True):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if smooth:
        for p in me.polygons: p.use_smooth = True
    me.materials.append(mat(material))
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    return o

def cyl(bm, c, r0, r1, depth, seg=16, rot=None, caps=True):
    m = Matrix.Translation(c) @ (rot or Matrix.Identity(4))
    bmesh.ops.create_cone(bm, cap_ends=caps, segments=seg, radius1=r0, radius2=r1, depth=depth, matrix=m)

def sphere(bm, c, r, scale=(1, 1, 1), seg=12):
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r,
                              matrix=Matrix.Translation(c) @ Matrix.Diagonal((*scale, 1)))

def cut_below(bm, z):
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, z), plane_no=(0, 0, 1), clear_inner=True)

def export(name, bone):
    for o in bpy.data.objects:
        if o.type == 'MESH':
            o.data.transform(Matrix.Translation(-BONE[bone]))
    path = os.path.join(OUT, f'acc_{name}.glb')
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', export_yup=True, export_apply=True)
    tris = sum(len(p.vertices) - 2 for o in bpy.data.objects if o.type == 'MESH' for p in o.data.polygons)
    print('ACC', name, tris)

HEAD_C = Vector((0.0, -0.02, 1.575))

# Water: oilskin sou'wester, brim longer at the back to shed rain off the neck
reset()
bm = bmesh.new(); sphere(bm, HEAD_C + Vector((0, 0, 0.0)), 0.158, (1.0, 1.08, 0.88), 16); cut_below(bm, 1.585)
add('hat_crown', bm, 'oilskin')
bm = bmesh.new(); cyl(bm, Vector((0, 0.0, 1.59)), 0.23, 0.18, 0.012, 20)
for v in bm.verts:   # stretch the brim back, tilt the back down
    if v.co.y > 0:
        v.co.y *= 1.35; v.co.z -= 0.06 * (v.co.y / 0.3)
add('hat_brim', bm, 'oilskin')
bm = bmesh.new(); cyl(bm, Vector((0, -0.02, 1.605)), 0.161, 0.161, 0.018, 16, caps=False)
add('hat_band', bm, 'leather_dark')
export('oilskin_hat', 'head')

# Cold: felted wool cap with a fur rim and ear flaps
reset()
bm = bmesh.new(); sphere(bm, HEAD_C + Vector((0, 0.005, 0.02)), 0.162, (1.0, 1.08, 0.95), 16); cut_below(bm, 1.59)
add('cap_crown', bm, 'felt')
bm = bmesh.new()
bmesh.ops.create_cone(bm, cap_ends=False, segments=18, radius1=0.17, radius2=0.17, depth=0.05,
                      matrix=Matrix.Translation((0, -0.012, 1.598)) @ Matrix.Diagonal((1.0, 1.08, 1.0, 1)))
add('cap_fur', bm, 'fur')
for sx in (-1, 1):
    bm = bmesh.new(); sphere(bm, Vector((0.15 * sx, 0.0, 1.53)), 0.05, (0.35, 0.9, 1.1), 10)
    add(f'cap_flap_{sx}', bm, 'fur')
export('fur_cap', 'head')

# Fever: bark-dyed cloth mask over nose and mouth with a sprig of fever bark herbs
reset()
bm = bmesh.new()
cyl(bm, Vector((0, -0.02, 1.46)), 0.14, 0.13, 0.07, 20, caps=False)
for v in [v for v in bm.verts if v.co.y > -0.07]:   # keep the front of the face only
    bm.verts.remove(v)
add('mask_cloth', bm, 'bark_cloth')
bm = bmesh.new(); cyl(bm, Vector((0, -0.02, 1.485)), 0.141, 0.141, 0.01, 20, caps=False)
add('mask_tie', bm, 'cord')
bm = bmesh.new()
for k in range(3):
    sphere(bm, Vector((0.085 + 0.012 * k, -0.125, 1.475 + 0.012 * k)), 0.016, (0.6, 0.4, 1.3), 8)
add('mask_herbs', bm, 'herb')
export('bark_mask', 'head')

# Binder's kit on the belt, at the back-left: bandage roll, smoke pouch, clay shot pouch, lace coil
reset()
def pouch(c, size, material, flap='leather_dark', yaw=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(c) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Diagonal((*size, 1)))
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.006, segments=1)
    add(f'pouch_{len(bpy.data.objects)}', bm, material)
    bm = bmesh.new()
    top = c + Vector((0, 0, size[2] / 2))
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(top) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Diagonal((size[0] * 1.05, size[1] * 1.08, 0.012, 1)))
    add(f'flap_{len(bpy.data.objects)}', bm, flap)

def ring_pos(angle_deg, r=0.24, z=0.75):
    a = math.radians(angle_deg)   # 0 = Wren's left (+X), 90 = back (+Y), 180 = right
    return Vector((r * math.cos(a), r * math.sin(a) + 0.01, z)), a + math.pi / 2

c, yaw = ring_pos(100); pouch(c, (0.09, 0.05, 0.10), 'leather', yaw=yaw)       # smoke pouch
c, yaw = ring_pos(130); pouch(c, (0.08, 0.05, 0.09), 'leather', yaw=yaw)       # clay shot pouch
bm = bmesh.new(); sphere(bm, c + Vector((0, 0, 0.06)), 0.016, seg=8); add('clay_peek', bm, 'clay')
c, yaw = ring_pos(155)                                                         # bandage roll
bm = bmesh.new(); cyl(bm, c + Vector((0, 0.01, 0.0)), 0.03, 0.03, 0.09, 12, Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(math.radians(90), 4, 'Y'))
add('bandage', bm, 'linen')
bm = bmesh.new(); cyl(bm, c + Vector((0, 0.01, 0.0)), 0.032, 0.032, 0.012, 12, Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(math.radians(90), 4, 'Y'), caps=False)
add('bandage_strap', bm, 'leather_dark')
c, yaw = ring_pos(178, z=0.73)                                                 # coil of laces
bm = bmesh.new()
bmesh.ops.create_cone(bm, cap_ends=False, segments=12, radius1=0.035, radius2=0.035, depth=0.012,
                      matrix=Matrix.Translation(c + Vector((0, 0.012, 0))) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(math.radians(90), 4, 'X'))
add('laces', bm, 'cord')
c, yaw = ring_pos(100, z=0.81)
bm = bmesh.new(); sphere(bm, c + Vector((0.0, 0.0, 0.0)), 0.008, seg=6); add('buckle', bm, 'brass')
export('binders_kit', 'hips')
