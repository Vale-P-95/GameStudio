"""Builds the marsh bird that flushes before the Warden (I-122) and exports it.

Run: python tools/blender/marsh_bird.py <out.glb> [preview.png]  (needs bpy 5.3).
The bird faces +Y (Godot -Z). Wings are two hinged parts each: Wing_L > Tip_L.
"""

import math
import sys

import bpy
from mathutils import Vector

OUT = sys.argv[-2] if sys.argv[-1].endswith(".png") else sys.argv[-1]
PREVIEW = sys.argv[-1] if sys.argv[-1].endswith(".png") else ""

SLATE = (0.16, 0.19, 0.24, 1.0)
DARK = (0.035, 0.035, 0.06, 1.0)
CREAM = (0.62, 0.57, 0.46, 1.0)
AMBER = (0.55, 0.30, 0.04, 1.0)


def painted(name, verts, faces, colour_of, parent=None, smooth_levels=0):
    """A mesh object with per-corner colours from colour_of(position)."""
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([Vector(v) for v in verts], [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    if smooth_levels:
        mod = obj.modifiers.new("smooth", "SUBSURF")
        mod.levels = mod.render_levels = smooth_levels
        bpy.context.view_layer.objects.active = obj
        obj.select_set(True)
        bpy.ops.object.modifier_apply(modifier=mod.name)
        obj.select_set(False)
    mesh = obj.data
    for poly in mesh.polygons:
        poly.use_smooth = True
    layer = mesh.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
    for poly in mesh.polygons:
        for loop in poly.loop_indices:
            layer.data[loop].color = colour_of(mesh.vertices[mesh.loops[loop].vertex_index].co)
    mesh.materials.append(MATERIAL)
    if parent:
        obj.parent = parent
    return obj


def loft(rings, sides=10):
    """Tube through rings of (y, z, half width, half height)."""
    verts, faces = [], []
    for y, z, w, h in rings:
        for k in range(sides):
            a = math.tau * k / sides
            verts.append((math.cos(a) * w, y, z + math.sin(a) * h))
    for r in range(len(rings) - 1):
        for k in range(sides):
            a, b = r * sides + k, r * sides + (k + 1) % sides
            faces.append((a, b, b + sides, a + sides))
    faces.append(tuple(range(sides))[::-1])
    faces.append(tuple(range((len(rings) - 1) * sides, len(rings) * sides)))
    return verts, faces


def plate(outline, thickness):
    """A thin solid from an outline of (x, y, z); the leading edge is thicker."""
    n = len(outline)
    top = [(x, y, z + thickness * (0.5 + max(y, 0.0) * 6.0)) for x, y, z in outline]
    bottom = [(x, y, z - thickness * 0.5) for x, y, z in outline]
    faces = [tuple(range(n)), tuple(range(n, 2 * n))[::-1]]
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, i + n, j + n, j))
    return top + bottom, faces


def feather(root, direction, length, width, z, parent, colour):
    """One pointed flight feather from root along direction (xy)."""
    d = Vector((direction[0], direction[1], 0)).normalized()
    side = Vector((-d.y, d.x, 0))
    r = Vector((root[0], root[1], z))
    points = [
        r - side * width * 0.5,
        r + d * length * 0.55 - side * width * 0.55,
        r + d * length,
        r + d * length * 0.6 + side * width * 0.4,
        r + side * width * 0.5,
    ]
    verts, faces = plate([tuple(p) for p in points], 0.004)
    return painted("Feather", verts, faces, lambda _co: colour, parent)


def joined(target, parts):
    """Merges parts into target, keeping target's name and origin."""
    bpy.ops.object.select_all(action="DESELECT")
    for part in parts:
        part.parent = None
        part.matrix_world = target.matrix_world.copy() @ part.matrix_basis
        part.select_set(True)
    target.select_set(True)
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.join()
    return target


def wing(side, label):
    """Arm with secondaries, then the hand with fingered primaries."""
    shoulder = Vector((side * 0.055, 0.03, 0.03))
    wrist = Vector((side * 0.30, 0.055, 0.0))
    arm_outline = [
        (0.0, 0.055, 0.0),
        (side * 0.12, 0.085, 0.01),
        (wrist.x, wrist.y + 0.035, 0.012),
        (wrist.x, wrist.y - 0.06, 0.0),
        (side * 0.16, -0.085, 0.0),
        (0.0, -0.08, 0.0),
    ]
    verts, faces = plate(arm_outline if side > 0 else arm_outline[::-1], 0.012)
    arm = painted("Wing_" + label, verts, faces, lambda co: SLATE if co.y > -0.02 else CREAM)
    secondaries = [
        feather((side * (0.03 + i * 0.04), -0.045), (side * 0.12, -1), 0.11, 0.05,
                -0.004 - i * 0.0005, None, DARK)
        for i in range(7)
    ]
    coverts = [
        feather((side * (0.02 + i * 0.033), 0.028 - (i % 2) * 0.012), (side * 0.2, -1), 0.085,
                0.042, 0.017 + i * 0.0003, None, SLATE)
        for i in range(9)
    ]
    joined(arm, secondaries + coverts)
    arm.location = shoulder

    hand_outline = [
        (-side * 0.01, 0.035, 0.008),
        (side * 0.14, 0.035, 0.006),
        (side * 0.22, 0.0, 0.004),
        (side * 0.10, -0.055, 0.0),
        (-side * 0.01, -0.06, 0.0),
    ]
    verts, faces = plate(hand_outline if side > 0 else hand_outline[::-1], 0.008)
    hand = painted("Tip_" + label, verts, faces, lambda _co: DARK)
    primaries = []
    for i in range(6):
        angle = math.radians(8 + i * 17)
        primaries.append(
            feather((side * (0.17 - i * 0.022), 0.012 - i * 0.012),
                    (side * math.cos(angle), -math.sin(angle)), 0.20 - i * 0.014, 0.034,
                    -i * 0.001, None, DARK)
        )
    joined(hand, primaries)
    hand.parent = arm
    hand.location = Vector((wrist.x, wrist.y - 0.01, wrist.z))


def body():
    rings = [
        (-0.24, 0.0, 0.008, 0.006),
        (-0.17, -0.005, 0.040, 0.030),
        (-0.06, -0.012, 0.072, 0.066),
        (0.04, -0.006, 0.075, 0.068),
        (0.12, 0.012, 0.050, 0.048),
        (0.18, 0.040, 0.026, 0.028),
        (0.235, 0.068, 0.022, 0.022),
        (0.285, 0.082, 0.034, 0.032),
        (0.325, 0.080, 0.022, 0.022),
    ]
    verts, faces = loft(rings)

    def colour(co):
        if co.y > 0.25 and co.z > 0.098:
            return DARK
        return CREAM if co.z < -0.02 + max(co.y - 0.1, 0) * 0.45 else SLATE

    trunk = painted("Body", verts, faces, colour, smooth_levels=2)
    beak = loft([(0.31, 0.078, 0.014, 0.012), (0.37, 0.072, 0.007, 0.006),
                 (0.45, 0.064, 0.001, 0.001)], 6)
    parts = [painted("Beak", *beak, lambda _co: AMBER)]
    for side in (-1, 1):
        eye = loft([(0.296, 0.09, 0.001, 0.001), (0.303, 0.09, 0.007, 0.007),
                    (0.31, 0.09, 0.001, 0.001)], 8)
        moved = [(x + side * 0.029, y, z) for x, y, z in eye[0]]
        parts.append(painted("Eye", moved, eye[1], lambda _co: DARK, smooth_levels=1))
        leg = loft([(-0.10, -0.035, 0.008, 0.008), (-0.25, -0.052, 0.005, 0.005),
                    (-0.40, -0.066, 0.004, 0.004)], 6)
        moved = [(x + side * 0.02, y, z) for x, y, z in leg[0]]
        parts.append(painted("Leg", moved, leg[1], lambda _co: AMBER))
        for toe in (-1, 0, 1):
            parts.append(feather((side * 0.02 + toe * 0.004, -0.40), (toe * 0.35, -1), 0.06,
                                 0.008, -0.066, None, AMBER))
    for i in range(-3, 4):
        parts.append(feather((i * 0.009, -0.19), (i * 0.16, -1), 0.14 - abs(i) * 0.008, 0.034,
                             -abs(i) * 0.002, None, SLATE if i % 2 else DARK))
    joined(trunk, parts)


bpy.ops.wm.read_factory_settings(use_empty=True)
MATERIAL = bpy.data.materials.new("Plumage")
MATERIAL.use_nodes = True
nodes = MATERIAL.node_tree.nodes
attribute = nodes.new("ShaderNodeVertexColor")
attribute.layer_name = "Col"
MATERIAL.node_tree.links.new(attribute.outputs["Color"], nodes["Principled BSDF"].inputs["Base Color"])
nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.7

body()
wing(1.0, "R")
wing(-1.0, "L")
bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB", export_yup=True, export_apply=True)

if PREVIEW:
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 24
    scene.render.resolution_x, scene.render.resolution_y = 900, 600
    world = bpy.data.worlds.new("w")
    scene.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.65, 0.68, 0.72, 1)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.location = (1.1, 0.75, 0.85)
    cam.rotation_euler = (-cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 55
    scene.collection.objects.link(cam)
    scene.camera = cam
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy = 3.0
    sun.rotation_euler = (0.6, 0.4, 0.3)
    scene.collection.objects.link(sun)
    scene.render.filepath = PREVIEW
    bpy.ops.render.render(write_still=True)
