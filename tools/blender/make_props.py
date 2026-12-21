"""Builds the three base scatter props (cedar, reed tuft, boulder) as low-poly glb files.

Usage: python tools/blender/make_props.py <out_dir>      (needs the `bpy` pip wheel)
Colours are vertex colours from design/art/stillmere-bibbia-visiva.md and art-direction.md;
each prop is white-tinted so the MultiMesh instance colour can still vary it. Unit: 1 = 1 m.
"""
import math
import sys

import bpy
import bmesh


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def hexc(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)) + (1.0,)


def new_mesh(name):
    mesh = bpy.data.meshes.new(name)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj, mesh


def paint(mesh, bm, color_of):
    layer = bm.loops.layers.color.new("Col")
    for face in bm.faces:
        for loop in face.loops:
            loop[layer] = color_of(loop.vert.co, face)
    bm.to_mesh(mesh)
    bm.free()


def cone(bm, base_y, radius, height, sides, droop=0.0):
    ring = [bm.verts.new((math.cos(math.tau * i / sides) * radius,
                          math.sin(math.tau * i / sides) * radius, base_y - droop))
            for i in range(sides)]
    tip = bm.verts.new((0, 0, base_y + height))
    for i in range(sides):
        bm.faces.new((ring[i], ring[(i + 1) % sides], tip))
    mid = bm.verts.new((0, 0, base_y - droop))
    for i in range(sides):
        bm.faces.new((ring[(i + 1) % sides], ring[i], mid))


def make_cedar():
    obj, mesh = new_mesh("prop_cedar")
    bm = bmesh.new()
    # Trunk: 6-sided, flared base. Height 1.0 unit = 40 m in game, so scaled in the engine.
    sides = 6
    rings = [(0.0, 1.5), (0.1, 1.1), (1.0, 0.8)]
    verts = [[bm.verts.new((math.cos(math.tau * i / sides) * r, math.sin(math.tau * i / sides) * r, z * 18.0))
              for i in range(sides)] for z, r in rings]
    for a, b in zip(verts, verts[1:]):
        for i in range(sides):
            bm.faces.new((a[i], a[(i + 1) % sides], b[(i + 1) % sides], b[i]))
    # Crown: four stacked drooping cones, narrower upwards.
    for k, (y, r, h) in enumerate([(18.0, 5.5, 10.0), (24.0, 4.5, 9.0), (30.0, 3.4, 8.0), (36.0, 2.2, 6.0)]):
        cone(bm, y, r, h, 8, droop=1.2)
    bm.normal_update()
    bark, dark, light = hexc("#7A3E2A"), hexc("#1F3A2E"), hexc("#27453A")

    def color_of(co, face):
        if co.z < 15.0 and max(abs(v.co.z) for v in face.verts) < 19.0 and abs(co.x) + abs(co.y) < 4.0 and co.z <= 18.0:
            return bark
        return light if (int(co.z) % 2 == 0) else dark

    paint(mesh, bm, color_of)
    return obj


def make_reed():
    obj, mesh = new_mesh("prop_reed")
    bm = bmesh.new()
    blades = 9
    for i in range(blades):
        a = math.tau * i / blades
        lean = 0.25 + 0.15 * (i % 3)
        h = 1.2 + 0.1 * (i % 5)
        dx, dy = math.cos(a), math.sin(a)
        w = 0.05
        px, py = -dy * w, dx * w
        b0 = bm.verts.new((dx * 0.05 - px, dy * 0.05 - py, 0))
        b1 = bm.verts.new((dx * 0.05 + px, dy * 0.05 + py, 0))
        m0 = bm.verts.new((dx * (0.05 + lean * 0.4) - px * 0.7, dy * (0.05 + lean * 0.4) - py * 0.7, h * 0.6))
        m1 = bm.verts.new((dx * (0.05 + lean * 0.4) + px * 0.7, dy * (0.05 + lean * 0.4) + py * 0.7, h * 0.6))
        tip = bm.verts.new((dx * (0.05 + lean), dy * (0.05 + lean), h * 0.95))
        bm.faces.new((b0, b1, m1, m0))
        bm.faces.new((m0, m1, tip))
    base, tipc = hexc("#6F8A4A"), hexc("#A9B56B")
    paint(mesh, bm, lambda co, f: tuple(base[j] + (tipc[j] - base[j]) * min(co.z / 1.2, 1.0) for j in range(4)))
    return obj


def make_rock():
    obj, mesh = new_mesh("prop_rock")
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
    import random
    rng = random.Random(7)
    for v in bm.verts:
        v.co.x *= 1.15
        v.co.z *= 0.65
        v.co *= 0.85 + rng.random() * 0.3
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, 0.35))
    stone, moss = hexc("#9A978C"), hexc("#7A8A4F")
    paint(mesh, bm, lambda co, f: moss if co.z > 0.7 else stone)
    return obj


def make_tree():
    """Living wood tree: straight trunk and three rounded crown masses (bibbia visiva, sez. 5)."""
    obj, mesh = new_mesh("prop_tree")
    bm = bmesh.new()
    sides = 6
    rings = [(0.0, 0.5), (4.0, 0.35)]
    verts = [[bm.verts.new((math.cos(math.tau * i / sides) * r, math.sin(math.tau * i / sides) * r, z))
              for i in range(sides)] for z, r in rings]
    for i in range(sides):
        bm.faces.new((verts[0][i], verts[0][(i + 1) % sides], verts[1][(i + 1) % sides], verts[1][i]))
    for (x, y, z, r) in [(0.0, 0.0, 6.5, 2.6), (1.4, 0.6, 8.4, 2.0), (-1.2, -0.8, 9.6, 1.8)]:
        ret = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r)
        bmesh.ops.translate(bm, verts=ret["verts"], vec=(x, y, z))
    bark, crown, shade = hexc("#5A4A38"), hexc("#5F7B47"), hexc("#4F6B3F")
    paint(mesh, bm, lambda co, f: bark if co.z < 4.1 and abs(co.x) < 0.6 and abs(co.y) < 0.6 else (crown if co.z > 8.0 else shade))
    return obj


def make_stump():
    """Cut stump: pale cut top (#C9A06A) on dark bark (#5A4A38)."""
    obj, mesh = new_mesh("prop_stump")
    bm = bmesh.new()
    sides = 8
    rings = [(0.0, 0.95), (0.15, 0.8), (0.8, 0.7)]
    verts = [[bm.verts.new((math.cos(math.tau * i / sides) * r, math.sin(math.tau * i / sides) * r, z))
              for i in range(sides)] for z, r in rings]
    for a, b in zip(verts, verts[1:]):
        for i in range(sides):
            bm.faces.new((a[i], a[(i + 1) % sides], b[(i + 1) % sides], b[i]))
    bm.faces.new(list(reversed(verts[-1])))
    bark, cut = hexc("#5A4A38"), hexc("#C9A06A")
    paint(mesh, bm, lambda co, f: cut if f.normal.z > 0.9 else bark)
    return obj


def export(obj, path):
    for o in bpy.data.objects:
        o.select_set(o is obj)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True,
                              export_attributes=True, export_yup=True)
    print(path, len(obj.data.polygons), "faces", sum(len(p.vertices) - 2 for p in obj.data.polygons), "tris")


if __name__ == "__main__":
    out = sys.argv[-1]
    for fn, name in ((make_cedar, "prop_cedar"), (make_reed, "prop_reed"), (make_rock, "prop_rock"),
                     (make_tree, "prop_tree"), (make_stump, "prop_stump")):
        reset()
        export(fn(), f"{out}/{name}.glb")
