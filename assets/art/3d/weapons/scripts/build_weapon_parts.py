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
    'stone': (0.50, 0.48, 0.44),
}

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def mat(name):
    m = bpy.data.materials.get('M_' + name)
    if m is None:
        m = bpy.data.materials.new('M_' + name)
        m.use_nodes = True
        b = m.node_tree.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value = (*PAL[name], 1.0)
        b.inputs['Roughness'].default_value = 0.45 if name in ('iron', 'edge') else 0.8
        b.inputs['Metallic'].default_value = 0.8 if name in ('iron', 'edge') else 0.0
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

def empty(name, y):
    e = bpy.data.objects.new(name, None)
    e.location = (0, y, 0)
    bpy.context.scene.collection.objects.link(e)
    return e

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
obj_from_bm('haft_ash_pole', bm, 'ash'); empty('HeadSocket', 1.55); empty('BindingSocket', 1.40)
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
empty('HeadSocket', -0.07); empty('BindingSocket', 0.06)
export('haft_leather_strap')

reset()  # a smooth river stone
bm = bmesh.new()
bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.024,
                           matrix=Matrix.Diagonal((1.0, 0.8, 0.7, 1.0)))
obj_from_bm('head_river_stone', bm, 'stone'); export('head_river_stone')

# ---------------- Blade family ----------------
reset()  # short oak handle, gripped near the pommel
bm = bmesh.new(); tube(bm, -0.10, 0.24, 0.018, 0.016, 8); tube(bm, -0.12, -0.10, 0.022, 0.022, 8)
obj_from_bm('haft_oak_handle', bm, 'oak'); empty('HeadSocket', 0.24); empty('BindingSocket', 0.0)
export('haft_oak_handle')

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
