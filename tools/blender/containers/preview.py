"""Contact sheet of container GLBs: closed and open, flat surface colours, Cycles on the CPU.

Usage: python preview.py <sheet.png> <glb...> [--tier iron|copper]
One row per GLB: closed three quarters, open three quarters, open from above."""

import math
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

import kit  # noqa: E402

CELL = 480


def lin(hex_colour):
    c = [int(hex_colour[i : i + 2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x < 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c] + [1]


def shots(path, tier, folder):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    scene = bpy.context.scene
    for m in bpy.data.materials:
        name = m.name[2:].split(".")[0]
        row = kit.surfaces.TABLE.get(name)
        m.use_nodes = True
        bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        for link in list(bsdf.inputs["Base Color"].links):
            m.node_tree.links.remove(link)
        if row:
            bsdf.inputs["Base Color"].default_value = lin(row[2])
            bsdf.inputs["Roughness"].default_value = row[5]
            bsdf.inputs["Metallic"].default_value = row[6]
    meshes = [o for o in scene.objects if o.type == "MESH"]
    for o in meshes:
        o.hide_render = o.name.startswith("Tier_") and o.name != "Tier_%s" % tier
    action_end = max([int(a.frame_range[1]) for a in bpy.data.actions] or [1])

    def bounds():
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        pts = []
        for o in meshes:
            if not o.hide_render:
                e = o.evaluated_get(dg)
                me = e.to_mesh()
                pts += [e.matrix_world @ v.co for v in me.vertices]
        lo = Vector(map(min, zip(*pts)))
        hi = Vector(map(max, zip(*pts)))
        return lo, hi

    world = bpy.data.worlds.new("w")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.8, 0.74, 0.66, 1)
    bg.inputs[1].default_value = 0.75
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy = 3.0
    sun.data.angle = math.radians(12)
    sun.data.color = (1.0, 0.93, 0.8)
    sun.rotation_euler = (math.radians(42), math.radians(-28), 0)
    scene.collection.objects.link(sun)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.type = "ORTHO"
    scene.collection.objects.link(cam)
    scene.camera = cam
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 16
    scene.cycles.use_denoising = True
    scene.render.resolution_x = scene.render.resolution_y = CELL
    scene.view_settings.view_transform = "Standard"
    out = []
    for i, (frame, elevation, azimuth) in enumerate(((0, 28, 32), (action_end, 32, 32), (action_end, 68, 8))):
        scene.frame_set(frame)
        lo, hi = bounds()
        mid = (lo + hi) / 2
        a, e = math.radians(azimuth), math.radians(elevation)
        # The front of the game (+Z) is -Y in Blender.
        way = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
        cam.location = mid + way * 10
        cam.rotation_euler = way.to_track_quat("Z", "Y").to_euler()
        cam.data.ortho_scale = max((hi - lo).length * 1.05, 0.2)
        scene.render.filepath = os.path.join(folder, "%d.png" % i)
        bpy.ops.render.render(write_still=True)
        out.append(Image.open(scene.render.filepath).convert("RGB"))
    return out


def main(args):
    tier = args[args.index("--tier") + 1] if "--tier" in args else ""
    paths = [a for a in args[1:] if a.endswith(".glb")]
    sheet = Image.new("RGB", (CELL * 3, CELL * len(paths)))
    with tempfile.TemporaryDirectory() as folder:
        for row, path in enumerate(paths):
            for col, image in enumerate(shots(path, tier, folder)):
                sheet.paste(image, (CELL * col, CELL * row))
            ImageDraw.Draw(sheet).text((10, CELL * row + 8), os.path.basename(path)[5:-4], fill=(40, 25, 10))
    sheet.save(args[0])


if __name__ == "__main__":
    main(sys.argv[1:])
