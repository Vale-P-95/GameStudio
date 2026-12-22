"""Builds the bell on the Archive road (I-156): something harmless to aim a sling at.

Run: python tools/blender/road_bell.py <materials_dir> <out_dir>  (needs bpy 5.3, Pillow, numpy).
<materials_dir> is assets/art/environments/materials/painted. Metres, Z up; the arm points
to +X. The "Bell" node turns around its hook, so the game can swing it.
"""

import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector
from PIL import Image, ImageFilter

SOURCE, OUT = sys.argv[-2], sys.argv[-1]
HOOK = Vector((0.78, 0.0, 2.56))
SIZE = 2048
random.seed(7)


# --- Textures ----------------------------------------------------------------


def load(name):
    return Image.open(os.path.join(SOURCE, f"surface_{name}_muse.png")).convert("RGB")


def normal_from(img, strength):
    """Tangent-space normal map from the painted light and dark."""
    tone = np.asarray(img.convert("L").filter(ImageFilter.GaussianBlur(1.5)), np.float32) / 255
    dx = (np.roll(tone, -1, 1) - np.roll(tone, 1, 1)) * strength
    dy = (np.roll(tone, -1, 0) - np.roll(tone, 1, 0)) * strength
    n = np.dstack([-dx, dy, np.ones_like(tone)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    return Image.fromarray(((n * 0.5 + 0.5) * 255).astype(np.uint8))


def bronze(img):
    """Hammered metal turned to warm bronze, verdigris in the hollows."""
    tone = np.asarray(img.convert("L"), np.float32) / 255
    tone = np.clip((tone - 0.35) / 0.4, 0, 1)
    dark, warm, bright = np.array([58, 38, 24]), np.array([150, 98, 48]), np.array([226, 178, 100])
    t = tone[..., None]
    col = np.where(t < 0.5, dark + (warm - dark) * t * 2, warm + (bright - warm) * (t * 2 - 1))
    rng = np.random.default_rng(3)
    patch = np.zeros_like(tone)
    for cells, weight in ((8, 0.5), (24, 0.3), (64, 0.2)):
        noise = Image.fromarray((rng.random((cells, cells)) * 255).astype(np.uint8))
        tiled = Image.fromarray(np.tile(np.asarray(noise), (3, 3)))
        big = tiled.resize((SIZE * 3, SIZE * 3), Image.BICUBIC)
        crop = big.crop((SIZE, SIZE, SIZE * 2, SIZE * 2))
        patch += np.asarray(crop, np.float32) / 255 * weight
    green = np.clip((patch - 0.53) * 7, 0, 1) * np.clip(1.25 - tone, 0, 1)
    col = col + (np.array([92, 142, 118]) - col) * (green * 0.75)[..., None]
    return Image.fromarray(np.clip(col, 0, 255).astype(np.uint8)), green


def weathered(img):
    """Old wood of the marsh: greyer and a little darker than the village timber."""
    rgb = np.asarray(img, np.float32)
    grey = rgb.mean(axis=2, keepdims=True) * np.array([1.0, 0.97, 0.9])
    return Image.fromarray(np.clip((rgb * 0.5 + grey * 0.5) * 1.02, 0, 255).astype(np.uint8))


def rope():
    """Twisted hemp: slanted strands, tileable both ways."""
    y, x = np.mgrid[0:512, 0:512] / 512.0
    strand = 0.5 + 0.5 * np.cos((x * 4 + y * 4) * math.tau)
    fibre = 0.5 + 0.5 * np.cos((x * 4 + y * 60) * math.tau)
    light = np.clip(strand**0.6 * 0.85 + fibre * 0.15, 0, 1)[..., None]
    col = np.array([84, 62, 38]) + (np.array([204, 172, 120]) - np.array([84, 62, 38])) * light
    return Image.fromarray(col.astype(np.uint8))


def material(name, img, strength, rough, metal=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    tree = mat.node_tree
    bsdf = tree.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    for kind, picture in (("BC", img), ("N", normal_from(img, strength))):
        path = os.path.join("/tmp", f"T_RoadBell_{name}_{kind}.jpg")
        picture.save(path, quality=90)
        node = tree.nodes.new("ShaderNodeTexImage")
        node.image = bpy.data.images.load(path)
        if kind == "BC":
            tree.links.new(node.outputs["Color"], bsdf.inputs["Base Color"])
        else:
            node.image.colorspace_settings.name = "Non-Color"
            bump = tree.nodes.new("ShaderNodeNormalMap")
            tree.links.new(node.outputs["Color"], bump.inputs["Color"])
            tree.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


# --- Shapes ------------------------------------------------------------------


def obj_from(name, verts, faces, uvs, mat, smooth):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([tuple(v) for v in verts], [], faces)
    layer = mesh.uv_layers.new(name="UVMap")
    for poly, corner_uvs in zip(mesh.polygons, uvs):
        poly.use_smooth = smooth
        for loop, uv in zip(poly.loop_indices, corner_uvs):
            layer.data[loop].uv = uv
    mesh.materials.append(mat)
    mesh.validate()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def beam(name, start, end, width, depth, mat, rough=0.006, taper=1.0, steps=10, roll=0.0):
    """A hewn beam: chamfered, a little uneven, each face one timber of the picture."""
    start, end = Vector(start), Vector(end)
    axis = (end - start).normalized()
    side = axis.cross(Vector((0, 1, 0)))
    side = side.normalized() if side.length > 0.1 else Vector((1, 0, 0))
    side = Matrix.Rotation(roll, 3, axis) @ side
    up = axis.cross(side).normalized()
    length = (end - start).length
    c = 0.16
    shape = [(-1, -1 + c), (-1 + c, -1), (1 - c, -1), (1, -1 + c)]
    shape += [(1, 1 - c), (1 - c, 1), (-1 + c, 1), (-1, 1 - c)]
    verts, faces, uvs = [], [], []
    # The picture does not repeat along the grain, so no beam goes past its end.
    span = min((end - start).length / 1.6, 0.96)
    first = random.uniform(0.02, 0.98 - span)
    for s in range(steps + 1):
        t = s / steps
        grow = 1 + (taper - 1) * t
        if s in (0, steps):
            grow *= 0.94
        for px, py in shape:
            nudge = 1 + random.uniform(-rough, rough) * 8
            off = side * px * width / 2 * grow * nudge + up * py * depth / 2 * grow * nudge
            verts.append(start + axis * length * t + off)
    for s in range(steps):
        for k in range(8):
            a, b = s * 8 + k, s * 8 + (k + 1) % 8
            faces.append((a, b, b + 8, a + 8))
            # Wide faces (odd k) take a whole timber; chamfers take its lit rim.
            row = (k // 2) % 4 * 0.25
            lo, hi = (row + 0.02, row + 0.225) if k % 2 else (row + 0.20, row + 0.23)
            u0 = first + s / steps * span
            u1 = first + (s + 1) / steps * span
            uvs.append([(u0, lo), (u0, hi), (u1, hi), (u1, lo)])
    for base, order in ((0, range(7, -1, -1)), (steps * 8, range(8))):
        faces.append(tuple(base + k for k in order))
        uvs.append([(0.3 + shape[k][0] * 0.04, 0.12 + shape[k][1] * 0.09) for k in order])
    return obj_from(name, verts, faces, uvs, mat, False)


def lathe(name, profile, mat, sides=48, repeat=2.0, dent=0.0):
    """Turns (radius, z) points around Z."""
    verts, faces, uvs = [], [], []
    lengths = [0.0]
    for (r0, z0), (r1, z1) in zip(profile, profile[1:]):
        lengths.append(lengths[-1] + math.hypot(r1 - r0, z1 - z0))
    for r, z in profile:
        for k in range(sides):
            a = math.tau * k / sides
            rr = r * (1 + dent * math.sin(a * 3 + z * 9) + dent * 0.6 * math.sin(a * 5 - z * 14))
            verts.append((math.cos(a) * rr, math.sin(a) * rr, z))
    for i in range(len(profile) - 1):
        for k in range(sides):
            a, b = i * sides + k, i * sides + (k + 1) % sides
            faces.append((a, b, b + sides, a + sides))
            u0, u1 = k / sides * repeat, (k + 1) / sides * repeat
            v0, v1 = lengths[i] / 0.8, lengths[i + 1] / 0.8
            uvs.append([(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
    return obj_from(name, verts, faces, uvs, mat, True)


def tube(name, path, radius, mat, sides=12, scale=8.0, closed=False):
    """A round cord or bar along `path`."""
    pts = [Vector(p) for p in path]
    n = len(pts)
    verts, faces, uvs = [], [], []
    ref = Vector((0.13, 0.31, 0.94)).normalized()
    run = [0.0]
    for i in range(1, n + 1):
        run.append(run[-1] + (pts[i % n] - pts[i - 1]).length)
    for i, p in enumerate(pts):
        ahead = pts[(i + 1) % n] if closed or i + 1 < n else p
        behind = pts[i - 1] if closed or i > 0 else p
        axis = (ahead - behind).normalized()
        side = axis.cross(ref).normalized()
        up = axis.cross(side)
        for k in range(sides):
            a = math.tau * k / sides
            verts.append(p + side * math.cos(a) * radius + up * math.sin(a) * radius)
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        for k in range(sides):
            m = (k + 1) % sides
            faces.append((i * sides + k, j * sides + k, j * sides + m, i * sides + m))
            u0, u1 = run[i] * scale, run[i + 1] * scale
            uvs.append([(u0, k / sides), (u1, k / sides), (u1, (k + 1) / sides)])
            uvs[-1].append((u0, (k + 1) / sides))
    if not closed:
        for i, order in ((0, range(sides)), (n - 1, range(sides - 1, -1, -1))):
            faces.append(tuple(i * sides + k for k in order))
            uvs.append([(0.1 + 0.02 * math.cos(k), 0.1 + 0.02 * math.sin(k)) for k in order])
    return obj_from(name, verts, faces, uvs, mat, True)


def lashing(name, centre, along, half_a, half_b, turns, radius, mat):
    """Rope wound round a square beam running along `along` ('x' or 'z')."""
    path = []
    per = 24
    for i in range(turns * per + 1):
        a = math.tau * i / per
        ca, sa = math.cos(a), math.sin(a)
        # A rounded square hugs the timber.
        k = (abs(ca) ** 5 + abs(sa) ** 5) ** (-1 / 5)
        step = (i / per - turns / 2) * radius * 1.95
        flat = (ca * k * (half_a + radius * 0.7), sa * k * (half_b + radius * 0.7))
        if along == "z":
            path.append(Vector(centre) + Vector((flat[0], flat[1], step)))
        else:
            path.append(Vector(centre) + Vector((step, flat[0], flat[1])))
    return tube(name, path, radius, mat, sides=8)


def join(objects, name):
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.object.join()
    objects[0].name = objects[0].data.name = name
    return objects[0]


def build():
    sides, small, steps = 48, 12, 10
    post = [beam("p", (0, 0, -0.5), (0.05, 0, 2.95), 0.2, 0.2, WOOD, taper=0.9, steps=steps)]
    post.append(beam("a", (-0.34, 0, 2.7), (1.12, 0, 2.76), 0.13, 0.13, WOOD, steps=steps))
    post.append(beam("b", (0.07, 0, 1.98), (0.62, 0, 2.66), 0.1, 0.09, WOOD, steps=steps))
    # A little plank roof keeps the rain off the bell.
    for sign in (-1, 1):
        for k in range(3):
            y0, z0 = sign * (0.02 + k * 0.1), 3.1 - k * 0.065
            x0, x1 = 0.24 + random.uniform(-0.03, 0.03), 1.3 + random.uniform(-0.04, 0.04)
            plank = beam("r", (x0, 0, 0), (x1, 0, 0), 0.026, 0.16, WOOD, steps=max(steps // 3, 1))
            plank.matrix_world = Matrix.Translation((0, y0 + sign * 0.05, z0)) @ Matrix.Rotation(
                -sign * 0.62, 4, "X"
            )
            post.append(plank)
    for x in (0.42, 1.06):
        post.append(beam("k", (x, 0, 2.72), (x, 0, 3.1), 0.07, 0.07, WOOD, steps=1))
    # Two stakes hold the foot.
    for x, y, lean in ((0.17, 0.1, 0.1), (-0.12, -0.15, -0.09)):
        foot, head = (x + lean, y * 1.3, -0.3), (x * 0.75, y * 0.95, 0.42)
        post.append(beam("s", foot, head, 0.08, 0.08, WOOD, taper=0.85, steps=max(steps // 3, 1)))
    post.append(lashing("l1", (0.05, 0, 2.72), "z", 0.1, 0.1, 5, 0.014, ROPE))
    post.append(lashing("l2", (0.60, 0, 2.735), "x", 0.066, 0.07, 4, 0.012, ROPE))
    post.append(lashing("l3", (0.01, 0, 0.3), "z", 0.14, 0.17, 3, 0.013, ROPE))
    # Iron strap and eye the bell hangs from.
    ring = [(HOOK.x, math.cos(a) * 0.09, 2.722 + math.sin(a) * 0.11) for a in ARC]
    post.append(tube("i1", ring, 0.012, IRON, small, 3.0, True))
    eye = [(HOOK.x, math.cos(a) * 0.035, HOOK.z + 0.034 + math.sin(a) * 0.045) for a in ARC]
    post.append(tube("i2", eye, 0.011, IRON, small, 3.0, True))

    # The bell, in its own space: the hook is the origin.
    outer = [(0.0, -0.09), (0.06, -0.092), (0.105, -0.105), (0.135, -0.135), (0.148, -0.175)]
    outer += [(0.153, -0.185), (0.163, -0.19), (0.163, -0.2), (0.155, -0.206), (0.16, -0.26)]
    outer += [(0.172, -0.33), (0.19, -0.4), (0.197, -0.41), (0.207, -0.416), (0.21, -0.428)]
    outer += [(0.205, -0.436), (0.222, -0.475), (0.25, -0.515), (0.272, -0.535), (0.274, -0.55)]
    outer += [(0.262, -0.558), (0.238, -0.55), (0.2, -0.49), (0.165, -0.38), (0.145, -0.25)]
    outer += [(0.125, -0.15), (0.0, -0.125)]
    bell = [lathe("bell", outer[::-1], BRONZE, sides, dent=0.004)]
    crown = [(math.cos(a) * 0.045, 0, -0.045 + math.sin(a) * 0.05) for a in ARC]
    bell.append(tube("c", crown, 0.014, BRONZE, small, 3.0, True))
    clap = [(0.0, -0.6), (0.022, -0.596), (0.036, -0.575), (0.038, -0.555), (0.024, -0.525)]
    clap += [(0.011, -0.5), (0.009, -0.14)]
    bell.append(lathe("k", clap, IRON, small * 2, 1.0))
    cord = [(0.0, 0, -0.59), (0.004, 0.002, -0.68), (-0.003, 0.004, -0.78), (0.004, 0, -0.9)]
    bell.append(tube("t", cord, 0.009, ROPE, small))
    knot = [(0.0, -0.955), (0.016, -0.95), (0.02, -0.92), (0.014, -0.895), (0.0, -0.888)]
    bell.append(lathe("n", knot, ROPE, small, 1.0))
    frame, chime = join(post, "Post"), join(bell, "Bell")
    chime.location = HOOK
    return frame, chime


def export(objects, name):
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objects:
        obj.select_set(True)
    bpy.ops.export_scene.gltf(
        filepath=os.path.join(OUT, name + ".glb"),
        use_selection=True,
        export_image_format="JPEG",
        export_image_quality=88,
        export_yup=True,
    )
    tris = sum(len(p.vertices) - 2 for o in objects for p in o.data.polygons)
    print(name, "tris", tris)


bpy.ops.wm.read_factory_settings(use_empty=True)
os.makedirs(OUT, exist_ok=True)
ARC = [math.tau * i / 20 for i in range(20)]
WOOD = material("Wood", weathered(load("hp_timber")), 5.0, 0.88)
metal_picture, _ = bronze(load("hp_iron"))
BRONZE = material("Bronze", metal_picture, 4.0, 0.42, 0.55)
IRON = material("Iron", load("iron"), 4.0, 0.6, 0.5)
ROPE = material("Rope", rope(), 4.0, 0.95)
export(build(), "road_bell")
bpy.ops.wm.save_as_mainfile(filepath="/tmp/road_bell.blend")
