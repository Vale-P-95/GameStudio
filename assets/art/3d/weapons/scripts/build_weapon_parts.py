"""Build Wren's modular weapon parts as small GLBs, one per WeaponPart.
Usage: blender -b --factory-startup --python build_weapon_parts.py -- <out_dir>

Conventions (read by src/gameplay/player/equipment/weapon_visual.gd):
- metres; Blender +Y is the weapon's forward axis (Godot -Z after the Y-up export);
- a Haft's origin is where the hand grips it; it carries two empties,
  HeadSocket (where the Head starts) and BindingSocket (where the Binding sits);
- a Head and a Binding start at their own origin and grow along +Y.
Style: low poly, flat colours from the art direction palette (warm wood, leather,
dark iron), no textures, so each part is a few hundred triangles at most."""
import bpy, bmesh, math, sys, os
from mathutils import Vector, Matrix

OUT = sys.argv[-1]
os.makedirs(OUT, exist_ok=True)
PAL = {
    'ash': (0.58, 0.43, 0.27), 'oak': (0.42, 0.29, 0.17), 'iron': (0.30, 0.31, 0.33),
    'edge': (0.62, 0.63, 0.64), 'cord': (0.78, 0.69, 0.50), 'leather': (0.40, 0.23, 0.12),
    'stone': (0.50, 0.48, 0.44), 'pitch': (0.08, 0.07, 0.06), 'bone': (0.86, 0.81, 0.68),
    'copper': (0.72, 0.42, 0.24), 'reed': (0.70, 0.62, 0.38), 'clay': (0.66, 0.42, 0.30),
    'hemp': (0.62, 0.53, 0.36), 'wax': (0.85, 0.66, 0.25), 'feather': (0.82, 0.84, 0.86),
    'resin': (0.70, 0.40, 0.10), 'ink': (0.05, 0.06, 0.10), 'linden': (0.74, 0.62, 0.44),
    'sinew': (0.72, 0.60, 0.46), 'scale': (0.32, 0.42, 0.30),
}
GLOSSY = ('iron', 'edge', 'pitch', 'wax', 'resin', 'copper', 'scale')

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def mat(name):
    m = bpy.data.materials.get('M_' + name)
    if m is None:
        m = bpy.data.materials.new('M_' + name)
        m.use_nodes = True
        b = m.node_tree.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value = (*PAL[name], 1.0)
        # impermeabile parts (pitch, wax, resin) read as glossy; metals are metallic
        b.inputs['Roughness'].default_value = 0.3 if name in GLOSSY else 0.8
        b.inputs['Metallic'].default_value = 0.8 if name in ('iron', 'edge', 'copper') else 0.0
    return m

def obj_from_bm(name, bm, material):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    me.materials.append(mat(material))
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o

def tube(bm, y0, y1, r0, r1, seg=8):
    """Cylinder along +Y from y0 to y1 (radius r0 -> r1)."""
    m = Matrix.Translation((0, (y0 + y1) / 2, 0)) @ Matrix.Rotation(math.radians(-90), 4, 'X')
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r0, radius2=r1,
                          depth=y1 - y0, matrix=m)

def rings(bm, y0, length, r, n, thick):
    for i in range(n):
        y = y0 + (i + 0.5) * length / n
        m = Matrix.Translation((0, y, 0)) @ Matrix.Rotation(math.radians(90), 4, 'X')
        bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=r + thick,
                              radius2=r + thick, depth=length / n * 0.8, matrix=m)

def plate(bm, pts, thick):
    """Extrude a 2D outline (x, y) into a plate thick along Z."""
    vs = [bm.verts.new((x, y, -thick / 2)) for x, y in pts]
    f = bm.faces.new(vs)
    ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [e for e in ext['geom'] if isinstance(e, bmesh.types.BMVert)]:
        v.co.z += thick
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

def empty(name, y, x=0.0, z=0.0):
    e = bpy.data.objects.new(name, None)
    e.location = (x, y, z)
    bpy.context.scene.collection.objects.link(e)
    return e

def sockets(head_y, bind_y, r=0.03):
    """Haft markers: HeadSocket, BindingSocket and three GraftSockets around
    the binding (grafts are tied on there, 120 degrees apart)."""
    empty('HeadSocket', head_y); empty('BindingSocket', bind_y)
    for i in range(3):
        a = math.radians(90 + 120 * i)
        empty(f'GraftSocket{i + 1}', bind_y - 0.04, r * math.cos(a), r * math.sin(a))

def export(name):
    path = os.path.join(OUT, f'wpn_{name}.glb')
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', export_yup=True,
                              export_apply=True, export_materials='EXPORT')
    tris = sum(len(p.vertices) - 2 for o in bpy.data.objects if o.type == 'MESH'
               for p in o.data.polygons)
    print('PART', name, tris)

# ---------------- Pole family ----------------
reset()  # punt pole haft: 2.3 m of ash, gripped 0.75 m from the butt
bm = bmesh.new(); tube(bm, -0.75, 1.55, 0.024, 0.019, 8)
obj_from_bm('haft_ash_pole', bm, 'ash'); sockets(1.55, 1.40)
export('haft_ash_pole')

reset()  # iron ferrule cap with a blunt point
bm = bmesh.new(); tube(bm, 0.0, 0.12, 0.026, 0.024, 8); tube(bm, 0.12, 0.19, 0.024, 0.006, 8)
obj_from_bm('head_iron_cap', bm, 'iron'); export('head_iron_cap')

reset()  # woodcutter's billhook: socket tube plus a hooked blade
bm = bmesh.new(); tube(bm, 0.0, 0.10, 0.026, 0.024, 8)
obj_from_bm('head_billhook_socket', bm, 'iron')
bm = bmesh.new()
pts = [(0.0, 0.08), (0.03, 0.08), (0.05, 0.20), (0.045, 0.30), (0.02, 0.37), (-0.03, 0.40),
       (-0.08, 0.38), (-0.10, 0.33), (-0.07, 0.34), (-0.035, 0.33), (-0.01, 0.28), (-0.015, 0.15)]
plate(bm, pts, 0.008)
obj_from_bm('head_billhook_blade', bm, 'edge'); export('head_billhook')

reset()  # waxed cord wrapped five times
bm = bmesh.new(); rings(bm, 0.0, 0.10, 0.022, 5, 0.006)
obj_from_bm('binding_waxed_cord', bm, 'cord'); export('binding_waxed_cord')

# ---------------- Sling family ----------------
reset()  # leather sling coiled for the belt: a flat loop, pouch at the bottom
bm = bmesh.new()
m = Matrix.Rotation(math.radians(90), 4, 'Y')
bmesh.ops.create_cone(bm, cap_ends=False, segments=12, radius1=0.07, radius2=0.07, depth=0.012, matrix=m)
obj_from_bm('haft_leather_strap', bm, 'leather')
bm = bmesh.new()
bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=4, radius=0.035,
                          matrix=Matrix.Translation((0, -0.07, 0)) @ Matrix.Diagonal((0.5, 1.0, 1.0, 1.0)))
obj_from_bm('haft_leather_pouch', bm, 'leather')
sockets(-0.07, 0.06, 0.075)
export('haft_leather_strap')

reset()  # a smooth river stone
bm = bmesh.new()
bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.024,
                           matrix=Matrix.Diagonal((1.0, 0.8, 0.7, 1.0)))
obj_from_bm('head_river_stone', bm, 'stone'); export('head_river_stone')

# ---------------- Blade family ----------------
reset()  # short oak handle, gripped near the pommel
bm = bmesh.new(); tube(bm, -0.10, 0.24, 0.018, 0.016, 8); tube(bm, -0.12, -0.10, 0.022, 0.022, 8)
obj_from_bm('haft_short_oak', bm, 'oak'); sockets(0.24, 0.0, 0.022)
export('haft_short_oak')

reset()  # sickle: a crescent blade on a short tang
bm = bmesh.new()
outer, inner = [], []
for i in range(9):
    a = math.radians(-10 + i * 25)
    outer.append((0.16 - 0.16 * math.cos(a), 0.16 * math.sin(a) + 0.02))
    inner.append((0.16 - 0.12 * math.cos(a) - 0.02, 0.12 * math.sin(a) + 0.03))
plate(bm, outer + inner[::-1], 0.006)
obj_from_bm('head_sickle', bm, 'edge')
bm = bmesh.new(); tube(bm, 0.0, 0.03, 0.017, 0.017, 6)
obj_from_bm('head_sickle_ferrule', bm, 'iron'); export('head_sickle')

reset()  # leather wrap over the grip
bm = bmesh.new(); rings(bm, -0.09, 0.14, 0.017, 6, 0.004)
obj_from_bm('binding_leather_wrap', bm, 'leather'); export('binding_leather_wrap')

# ---------------- Catalog, second batch (design/mechanics/data/armi-oggetti.json) ----
def box(bm, cx, cy, cz, sx, sy, sz):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((cx, cy, cz)) @ Matrix.Diagonal((sx, sy, sz, 1)))

def ball(bm, cx, cy, cz, r, sub=1, sx=1.0, sy=1.0, sz=1.0):
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r,
        matrix=Matrix.Translation((cx, cy, cz)) @ Matrix.Diagonal((sx, sy, sz, 1)))

def chain(bm, y0, y1, r=0.014):
    """Alternating flat links along +Y."""
    n = max(2, int((y1 - y0) / 0.045))
    for i in range(n):
        y = y0 + (i + 0.5) * (y1 - y0) / n
        rot = Matrix.Rotation(math.radians(90 if i % 2 else 0), 4, 'Y') @ Matrix.Rotation(math.radians(90), 4, 'X')
        bmesh.ops.create_cone(bm, cap_ends=False, segments=6, radius1=r, radius2=r, depth=0.006,
                              matrix=Matrix.Translation((0, y, 0)) @ rot)

def part(name, builders):
    """builders: list of (material, fn(bm)). One object per material."""
    reset()
    for i, (m, fn) in enumerate(builders):
        bm = bmesh.new(); fn(bm); obj_from_bm(f'{name}_{i}', bm, m)

def finish(name, head_y=None, bind_y=None, r=0.03):
    if head_y is not None:
        sockets(head_y, bind_y, r)
    export(name)

# Heads -----------------------------------------------------------------
# pitchfork: socket, crossbar and three tines
reset()
bm = bmesh.new(); tube(bm, 0, 0.08, 0.024, 0.022, 8); box(bm, 0, 0.09, 0, 0.17, 0.02, 0.016)
for x in (-0.075, 0.0, 0.075):
    t = bmesh.new(); tube(t, 0.10, 0.36, 0.0065, 0.002, 5)
    bmesh.ops.translate(t, vec=(x, 0, 0), verts=t.verts)
    me = bpy.data.meshes.new('tmp'); t.to_mesh(me); t.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)
obj_from_bm('head_pitchfork', bm, 'iron'); finish('head_pitchfork')

def blade_head(name, pts, thick, ferrule_r=0.017, mat_blade='edge'):
    reset()
    bm = bmesh.new(); plate(bm, pts, thick); obj_from_bm(name + '_blade', bm, mat_blade)
    bm = bmesh.new(); tube(bm, 0.0, 0.03, ferrule_r, ferrule_r, 6); obj_from_bm(name + '_ferrule', bm, 'iron')
    finish(name)

blade_head('head_reed_knife', [(-0.02, 0.02), (0.025, 0.02), (0.03, 0.30), (0.0, 0.38), (-0.02, 0.33)], 0.006)
blade_head('head_serpent_blade', [(-0.025, 0.02), (0.028, 0.02), (0.035, 0.20), (0.02, 0.36), (0.04, 0.46),
                                  (0.0, 0.56), (-0.03, 0.44), (-0.015, 0.30), (-0.035, 0.16)], 0.009)

reset()  # twin: binder's awl, a short spike
bm = bmesh.new(); tube(bm, 0.0, 0.02, 0.014, 0.014, 6); tube(bm, 0.02, 0.15, 0.006, 0.001, 6)
obj_from_bm('head_binder_awl', bm, 'iron'); finish('head_binder_awl')

reset()  # twin: needle and wire cutter, a long needle with a notch
bm = bmesh.new(); tube(bm, 0.0, 0.02, 0.014, 0.014, 6); tube(bm, 0.02, 0.18, 0.004, 0.0008, 5)
box(bm, 0.008, 0.05, 0, 0.012, 0.03, 0.004)
obj_from_bm('head_needle_cutter', bm, 'edge'); finish('head_needle_cutter')

def cross_head(name, r, length, mat_name, extra=None):
    """A drum set across the haft (maul and pestle heads)."""
    reset()
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=r, radius2=r, depth=length,
                          matrix=Matrix.Translation((0, r, 0)) @ Matrix.Rotation(math.radians(90), 4, 'Y'))
    obj_from_bm(name, bm, mat_name)
    if extra:
        bm = bmesh.new(); extra(bm); obj_from_bm(name + '_b', bm, 'iron')
    finish(name)

cross_head('head_binder_mallet', 0.055, 0.17, 'oak',
           lambda bm: [bmesh.ops.create_cone(bm, cap_ends=False, segments=10, radius1=0.057, radius2=0.057,
               depth=0.012, matrix=Matrix.Translation((x, 0.055, 0)) @ Matrix.Rotation(math.radians(90), 4, 'Y'))
               for x in (-0.07, 0.07)])
reset()  # paper-mill pestle: a pitch-sealed club end along the haft
bm = bmesh.new(); tube(bm, 0.0, 0.22, 0.03, 0.06, 10); tube(bm, 0.22, 0.25, 0.06, 0.045, 10)
obj_from_bm('head_paper_pestle', bm, 'pitch'); finish('head_paper_pestle')

reset()  # threshing bar: a short wooden swingle
bm = bmesh.new(); tube(bm, 0.0, 0.32, 0.026, 0.03, 8)
obj_from_bm('head_threshing_bar', bm, 'oak'); finish('head_threshing_bar')

reset()  # weight with spikes
bm = bmesh.new(); ball(bm, 0, 0.05, 0, 0.045, 1)
obj_from_bm('head_chain_weight', bm, 'iron')
bm = bmesh.new()
for d in [(1,0,0),(-1,0,0),(0,0,1),(0,0,-1),(0,1,0)]:
    v = Vector(d); q = Vector((0, 1, 0)).rotation_difference(v)
    bmesh.ops.create_cone(bm, cap_ends=True, segments=4, radius1=0.012, radius2=0.0, depth=0.04,
        matrix=Matrix.Translation(Vector((0, 0.05, 0)) + v * 0.055) @ q.to_matrix().to_4x4() @ Matrix.Rotation(math.radians(-90), 4, 'X'))
obj_from_bm('head_chain_weight_spikes', bm, 'edge'); finish('head_chain_weight')

reset()  # harpoon: barbed point
bm = bmesh.new(); tube(bm, 0.0, 0.05, 0.016, 0.014, 6); tube(bm, 0.05, 0.22, 0.008, 0.001, 6)
plate(bm, [(0.0, 0.10), (0.03, 0.08), (0.008, 0.13)], 0.004)
plate(bm, [(0.0, 0.10), (-0.03, 0.08), (-0.008, 0.13)], 0.004)
obj_from_bm('head_harpoon', bm, 'iron'); finish('head_harpoon')

reset()  # grapnel: four curved prongs
bm = bmesh.new(); tube(bm, 0.0, 0.14, 0.014, 0.012, 6)
for k in range(4):
    a = math.radians(90 * k)
    pts = [(0.0, 0.10), (0.06, 0.08), (0.09, 0.12), (0.075, 0.13), (0.05, 0.10), (0.0, 0.12)]
    t = bmesh.new(); plate(t, pts, 0.01)
    bmesh.ops.rotate(t, verts=t.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(a, 3, 'Y'))
    me = bpy.data.meshes.new('tmp'); t.to_mesh(me); t.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)
obj_from_bm('head_grapnel', bm, 'iron'); finish('head_grapnel')

reset()  # clay shot: three small balls
bm = bmesh.new()
for x, z in ((0, 0), (0.03, 0.01), (-0.02, 0.025)):
    ball(bm, x, 0, z, 0.016, 1)
obj_from_bm('head_clay_shot', bm, 'clay'); finish('head_clay_shot')

def bolt(name, barbed):
    reset()
    bm = bmesh.new(); tube(bm, -0.30, 0.0, 0.005, 0.005, 5)
    obj_from_bm(name + '_shaft', bm, 'ash')
    bm = bmesh.new(); tube(bm, 0.0, 0.05, 0.009, 0.0, 4)
    if barbed:
        plate(bm, [(0.0, 0.0), (0.02, -0.02), (0.004, 0.02)], 0.003)
        plate(bm, [(0.0, 0.0), (-0.02, -0.02), (-0.004, 0.02)], 0.003)
    obj_from_bm(name + '_tip', bm, 'iron')
    bm = bmesh.new()
    for a in (0, 120, 240):
        t = bmesh.new(); plate(t, [(0, -0.29), (0.018, -0.30), (0.0, -0.24)], 0.002)
        bmesh.ops.rotate(t, verts=t.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(a), 3, 'Y'))
        me = bpy.data.meshes.new('tmp'); t.to_mesh(me); t.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)
    obj_from_bm(name + '_fletch', bm, 'feather')
    finish(name)

bolt('head_hunting_bolt', False)
bolt('head_barbed_bolt', True)

# Hafts -----------------------------------------------------------------
reset()  # oak pole: shorter and thicker than the ash punt pole
bm = bmesh.new(); tube(bm, -0.55, 1.25, 0.028, 0.024, 8)
obj_from_bm('haft_oak_pole', bm, 'oak'); finish('haft_oak_pole', 1.25, 1.10)

reset()  # bundle of reeds lashed together
bm = bmesh.new()
for k in range(5):
    a = math.radians(72 * k)
    t = bmesh.new(); tube(t, -0.6, 1.3, 0.009, 0.008, 5)
    bmesh.ops.translate(t, vec=(0.012 * math.cos(a), 0, 0.012 * math.sin(a)), verts=t.verts)
    me = bpy.data.meshes.new('tmp'); t.to_mesh(me); t.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)
obj_from_bm('haft_reed_bundle', bm, 'reed')
bm = bmesh.new(); [rings(bm, y, 0.03, 0.022, 2, 0.003) for y in (-0.3, 0.3, 0.9)]
obj_from_bm('haft_reed_bundle_ties', bm, 'hemp'); finish('haft_reed_bundle', 1.3, 1.18)

reset()  # ox-bone grip
bm = bmesh.new(); tube(bm, -0.09, 0.12, 0.017, 0.015, 7); ball(bm, 0, -0.10, 0, 0.022, 1, 1, 0.7, 1)
obj_from_bm('haft_bone_grip', bm, 'bone'); finish('haft_bone_grip', 0.12, 0.0, 0.02)

reset()  # flail chain: wooden grip, then iron links to the head
bm = bmesh.new(); tube(bm, -0.10, 0.36, 0.019, 0.017, 8)
obj_from_bm('haft_iron_chain_grip', bm, 'oak')
bm = bmesh.new(); chain(bm, 0.36, 0.60); obj_from_bm('haft_iron_chain', bm, 'iron')
finish('haft_iron_chain', 0.60, 0.33, 0.022)

reset()  # hemp rope: short grip with a coil of rope
bm = bmesh.new(); tube(bm, -0.10, 0.30, 0.019, 0.017, 8)
obj_from_bm('haft_hemp_rope_grip', bm, 'ash')
bm = bmesh.new()
bmesh.ops.create_cone(bm, cap_ends=False, segments=12, radius1=0.06, radius2=0.06, depth=0.03,
                      matrix=Matrix.Translation((0, 0.0, 0.0)) @ Matrix.Rotation(math.radians(90), 4, 'X'))
obj_from_bm('haft_hemp_rope', bm, 'hemp'); finish('haft_hemp_rope', 0.30, 0.25, 0.022)

reset()  # forked stick sling: a Y of wood, pouch between the arms
bm = bmesh.new(); tube(bm, -0.10, 0.05, 0.014, 0.013, 6)
for sx in (-1, 1):
    t = bmesh.new(); tube(t, 0.0, 0.10, 0.011, 0.010, 6)
    bmesh.ops.rotate(t, verts=t.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(-25 * sx), 3, 'Z'))
    bmesh.ops.translate(t, vec=(0, 0.05, 0), verts=t.verts)
    me = bpy.data.meshes.new('tmp'); t.to_mesh(me); t.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)
obj_from_bm('haft_forked_stick', bm, 'ash')
bm = bmesh.new(); ball(bm, 0, 0.16, 0, 0.02, 1, 1.4, 0.6, 0.6); obj_from_bm('haft_forked_stick_pouch', bm, 'leather')
finish('haft_forked_stick', 0.16, 0.0, 0.02)

def stock(name, wood, length, prod_span):
    reset()
    bm = bmesh.new(); box(bm, 0, length * 0.35, -0.02, 0.04, length, 0.05)
    box(bm, 0, -0.03, -0.06, 0.03, 0.05, 0.07)   # grip below the trigger
    obj_from_bm(name, bm, wood)
    bm = bmesh.new()   # prod (the bow) across the front
    for sx in (-1, 1):
        t = bmesh.new(); tube(t, 0.0, prod_span, 0.008, 0.005, 5)
        bmesh.ops.rotate(t, verts=t.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(-80 * sx), 3, 'Z'))
        bmesh.ops.translate(t, vec=(0, length * 0.80, 0), verts=t.verts)
        me = bpy.data.meshes.new('tmp'); t.to_mesh(me); t.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)
    obj_from_bm(name + '_prod', bm, 'iron' if wood == 'oak' else 'ash')
    finish(name, length * 0.55, length * 0.75, 0.03)

stock('haft_hunting_stock', 'oak', 0.62, 0.30)
stock('haft_light_stock', 'linden', 0.52, 0.24)

# Bindings --------------------------------------------------------------
reset()
bm = bmesh.new(); rings(bm, 0.0, 0.08, 0.023, 3, 0.007); obj_from_bm('binding_glue_rope', bm, 'hemp')
bm = bmesh.new(); tube(bm, 0.0, 0.08, 0.026, 0.026, 8); obj_from_bm('binding_glue_rope_glue', bm, 'resin')
finish('binding_glue_rope')
reset()
bm = bmesh.new(); rings(bm, 0.0, 0.12, 0.023, 3, 0.005); obj_from_bm('binding_iron_bands', bm, 'iron')
finish('binding_iron_bands')
reset()
bm = bmesh.new(); rings(bm, 0.0, 0.10, 0.023, 5, 0.006); obj_from_bm('binding_tarred_hemp', bm, 'pitch')
finish('binding_tarred_hemp')
reset()
bm = bmesh.new(); rings(bm, 0.0, 0.09, 0.022, 6, 0.004); obj_from_bm('binding_sinew_twist', bm, 'sinew')
finish('binding_sinew_twist')

# Grafts (tied on at a GraftSocket; small, readable from a few metres) ----
def graft(name, m, fn):
    reset(); bm = bmesh.new(); fn(bm); obj_from_bm(name, bm, m); export(name)

def spike(bm, length, r):
    bmesh.ops.create_cone(bm, cap_ends=True, segments=5, radius1=r, radius2=0.0, depth=length,
        matrix=Matrix.Translation((0, 0, length / 2)))

graft('graft_hodag_spine', 'bone', lambda bm: spike(bm, 0.07, 0.008))
graft('graft_kappa_gift', 'clay', lambda bm: bmesh.ops.create_cone(bm, cap_ends=True, segments=8,
      radius1=0.012, radius2=0.018, depth=0.02, matrix=Matrix.Translation((0, 0, 0.012))))
graft('graft_tarantasio_scale', 'scale', lambda bm: plate(bm, [(0, 0), (0.02, 0.015), (0.0, 0.04), (-0.02, 0.015)], 0.004))
graft('graft_lead_weight', 'stone', lambda bm: tube(bm, -0.015, 0.015, 0.012, 0.012, 6))
graft('graft_heron_feather', 'feather', lambda bm: plate(bm, [(0, 0), (0.008, 0.03), (0.0, 0.09), (-0.008, 0.03)], 0.002))
graft('graft_beeswax', 'wax', lambda bm: ball(bm, 0, 0, 0.008, 0.012, 1, 1.2, 1.0, 0.7))
graft('graft_pitch', 'pitch', lambda bm: ball(bm, 0, 0, 0.006, 0.011, 1, 1.4, 1.0, 0.6))
graft('graft_pike_tooth', 'bone', lambda bm: spike(bm, 0.03, 0.005))
graft('graft_cedar_resin', 'resin', lambda bm: ball(bm, 0, 0, 0.008, 0.009, 1, 1.0, 1.0, 1.3))
graft('graft_copper_wire', 'copper', lambda bm: rings(bm, -0.02, 0.04, 0.026, 4, 0.002))
graft('graft_ox_horn', 'bone', lambda bm: bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.01,
      radius2=0.002, depth=0.06, matrix=Matrix.Translation((0.0, 0.0, 0.03)) @ Matrix.Rotation(math.radians(15), 4, 'Y')))
# Warden traces are still undefined in design: one shared ink-stained token for now
for t in ('cedar', 'plains', 'vales', 'narrows', 'floe'):
    graft(f'graft_{t}_trace', 'ink', lambda bm: plate(bm, [(0, 0), (0.015, 0.01), (0.01, 0.035), (-0.012, 0.03), (-0.015, 0.008)], 0.003))
