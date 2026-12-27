"""Builds the glb files of the village tools and a sheet to look at them.

    python3 build_tools.py [names...] [--sheet file.png [--close] [--turn x,y,z]] [--no-export]

Needs the bpy module of Blender 5.3. The textures (../village_tools_*.png) stay outside the glb.
"""

import json
import math
import struct
import sys
from pathlib import Path

import bpy
import mathutils
import numpy as np
from tools import TOOLS

OUT = Path(__file__).resolve().parents[1]
MATERIAL = "village_tools"
MAPS = ("color", "normal", "orm")


def to_blender(p):
    return (p[0], -p[2], p[1])


def mesh_object(tool, place, material):
    mesh = bpy.data.meshes.new(tool.name)
    mesh.from_pydata([to_blender(p) for p in tool.points], [], tool.faces)
    layer = mesh.uv_layers.new(name="UVMap")
    corners = [uv for face in tool.uvs for uv in face]
    layer.data.foreach_set("uv", np.array(corners, np.float32).ravel())
    paint = mesh.color_attributes.new("Color", "FLOAT_COLOR", "POINT")
    tints = np.ones((len(tool.points), 4), np.float32)
    tints[:, :3] = np.clip(np.array(tool.tints), 0, 1.0 / TINT_SCALE) * TINT_SCALE
    # Tints are thought in sRGB; glTF wants linear vertex colours.
    tints[:, :3] = tints[:, :3] ** 2.2
    paint.data.foreach_set("color", tints.ravel())
    mesh.color_attributes.active_color = paint
    mesh.materials.append(material)
    mesh.shade_smooth()
    thing = bpy.data.objects.new(tool.name, mesh)
    thing.location = to_blender(place)
    if tool.name == "rod_line":  # hangs straight down when the rod leans 40 degrees over the water
        thing.rotation_euler.x = math.radians(-50)
    bpy.context.scene.collection.objects.link(thing)
    # Wide faces win over the bevels: flat faces stay flat, the edges catch the light.
    weighted = thing.modifiers.new("WeightedNormal", "WEIGHTED_NORMAL")
    weighted.keep_sharp, weighted.weight, weighted.mode = False, 90, "FACE_AREA_WITH_ANGLE"
    return thing


# Vertex colours only darken: the lanes are painted light and every tint is scaled by this.
TINT_SCALE = 0.88


def shared_material():
    """Same reading as Godot, for the sheet."""
    m = bpy.data.materials.new(MATERIAL)
    m.use_nodes = True
    nodes, links = m.node_tree.nodes, m.node_tree.links
    shader = nodes["Principled BSDF"]
    images = {}
    for kind in MAPS:
        node = nodes.new("ShaderNodeTexImage")
        node.image = bpy.data.images.load(str(OUT / f"village_tools_{kind}.png"))
        if kind != "color":
            node.image.colorspace_settings.name = "Non-Color"
        images[kind] = node
    vertex = nodes.new("ShaderNodeVertexColor")
    vertex.layer_name = "Color"
    mix = nodes.new("ShaderNodeMix")
    mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0
    links.new(images["color"].outputs["Color"], mix.inputs["A"])
    links.new(vertex.outputs["Color"], mix.inputs["B"])
    links.new(mix.outputs["Result"], shader.inputs["Base Color"])
    bump = nodes.new("ShaderNodeNormalMap")
    links.new(images["normal"].outputs["Color"], bump.inputs["Color"])
    links.new(bump.outputs["Normal"], shader.inputs["Normal"])
    split = nodes.new("ShaderNodeSeparateColor")
    links.new(images["orm"].outputs["Color"], split.inputs["Color"])
    links.new(split.outputs["Green"], shader.inputs["Roughness"])
    links.new(split.outputs["Blue"], shader.inputs["Metallic"])
    return m


def export(name, things, plain):
    folder = OUT / name
    folder.mkdir(exist_ok=True)
    path = folder / f"{name}.glb"
    for thing in things:
        thing.data.materials[0] = plain
        thing.select_set(True)
    bpy.ops.export_scene.gltf(
        filepath=str(path),
        use_selection=True,
        export_format="GLB",
        export_apply=True,
        export_yup=True,
        export_vertex_color="ACTIVE",
        export_all_vertex_colors=False,
        export_animations=False,
        export_tangents=False,
    )
    for thing in things:
        thing.select_set(False)
    link_maps(path)


def link_maps(path):
    """Writes the material by hand; the textures stay outside, as in the other kits."""
    data = path.read_bytes()
    size = struct.unpack("<I", data[12:16])[0]
    j, rest = json.loads(data[20 : 20 + size]), data[20 + size :]
    j["images"] = [
        {"name": f"village_tools_{k}", "mimeType": "image/png", "uri": f"../village_tools_{k}.png"}
        for k in MAPS
    ]
    j["samplers"] = [{"magFilter": 9729, "minFilter": 9987, "wrapS": 10497, "wrapT": 10497}]
    j["textures"] = [{"sampler": 0, "source": k} for k in range(3)]
    j["materials"] = [
        {
            "name": MATERIAL,
            "pbrMetallicRoughness": {
                "baseColorTexture": {"index": 0},
                "metallicRoughnessTexture": {"index": 2},
                "metallicFactor": 1.0,
                "roughnessFactor": 1.0,
            },
            "normalTexture": {"index": 1, "scale": 1.0},
            "occlusionTexture": {"index": 2, "strength": 0.6},
        }
    ]
    for mesh in j["meshes"]:
        for part in mesh["primitives"]:
            part["material"] = 0
    text = json.dumps(j, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    path.write_bytes(
        data[:8]
        + struct.pack("<II", 20 + len(text) + len(rest), len(text))
        + data[16:20]
        + text
        + rest
    )


def check(tool):
    """Every face has an area, and closed parts are turned outwards."""
    p = np.array(tool.points)
    thin = sum(
        np.linalg.norm(
            sum(np.cross(p[f[k]] - p[f[0]], p[f[k + 1]] - p[f[0]]) for k in range(1, len(f) - 1))
        )
        < 1e-12
        for f in tool.faces
    )
    v = [uv[1] for face in tool.uvs for uv in face]
    assert 0 <= min(v) and max(v) <= 1, tool.name
    return thin


def sheet(rows, target, size):
    """Orthographic sheet: `rows` is a list of (objects, x, y, scale, turn)."""
    scene = bpy.context.scene
    pivot = []
    for things, x, z, scale, turn in rows:
        holder = bpy.data.objects.new("holder", None)
        scene.collection.objects.link(holder)
        for thing in things:
            thing.parent = holder
        holder.rotation_euler = turn
        holder.scale = (scale,) * 3
        holder.location = (x, 0, z)
        pivot.append(holder)
    camera = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
    scene.collection.objects.link(camera)
    camera.data.type, camera.data.ortho_scale = "ORTHO", size[2]
    camera.location, camera.rotation_euler = (size[2] / 2, -6, size[3]), (math.pi / 2, 0, 0)
    scene.camera = camera
    for energy, turn, wide in ((3.6, (0.9, -0.25, -0.6), 0.15), (1.1, (1.2, 0.2, 0.9), 0.6)):
        sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
        sun.data.energy, sun.data.angle, sun.rotation_euler = energy, wide, turn
        scene.collection.objects.link(sun)
    world = bpy.data.worlds.new("world")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.62, 0.66, 0.70, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = 0.75
    scene.world = world
    scene.render.engine = "CYCLES"
    scene.cycles.device, scene.cycles.samples, scene.cycles.use_denoising = "CPU", SAMPLES, False
    scene.cycles.max_bounces = 2
    scene.render.threads_mode, scene.render.threads = "FIXED", 3
    scene.render.resolution_x, scene.render.resolution_y = size[:2]
    scene.view_settings.view_transform = "Standard"
    scene.render.filepath = target
    bpy.ops.render.render(write_still=True)


SAMPLES = 10
# Working end of the long tools for the close sheet: height of the middle, metres shown.
FOCUS = {
    "broom": (-0.86, 0.45),
    "rake": (-1.08, 0.5),
    "hoe": (-1.06, 0.3),
    "shovel": (-0.76, 0.5),
    "rod": (0.0, 0.6),
    "adze": (0.36, 0.3),
    "nail_hammer": (0.21, 0.2),
    "scraper": (0.15, 0.34),
    "brush": (0.17, 0.2),
}


def main():
    args = sys.argv[1:]
    target = args[args.index("--sheet") + 1] if "--sheet" in args else None
    names = [a for a in args if a in TOOLS] or list(TOOLS)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    material, plain = shared_material(), bpy.data.materials.new("plain")
    made, total = {}, 0
    for name in names:
        things, count = [], 0
        for shape, place in TOOLS[name]:
            tool = shape()
            thin = check(tool)
            count += tool.triangles()
            things.append(mesh_object(tool, place, material))
            p = np.array(tool.points)
            low, high = p.min(0).round(3).tolist(), p.max(0).round(3).tolist()
            print(
                f"{tool.name:14} {tool.triangles():5} tri  {low} {high}"
                + (f"  thin {thin}" if thin else "")
            )
        total += count
        if "--no-export" not in args:
            export(name, things, plain)
            for thing in things:
                thing.data.materials[0] = material
        made[name] = things
    print("total", total)
    if target:
        rows, columns = [], math.ceil(math.sqrt(len(names) * 1.6))
        lines = math.ceil(len(names) / columns)
        for k, name in enumerate(names):
            corners = np.array(
                [thing.matrix_world @ v.co for thing in made[name][:1] for v in thing.data.vertices]
            )
            turn = (math.radians(-12), math.radians(0), math.radians(-38))
            if name in ("rolling_cloth", "ledger_stamp", "broom", "needle"):
                turn = (math.radians(-6), 0, math.radians(-14))
            if name in ("hand_plane", "mug"):
                turn = (math.radians(22), 0, math.radians(-50))
            if "--turn" in args:
                turn = tuple(
                    math.radians(float(v)) for v in args[args.index("--turn") + 1].split(",")
                )
            corners = corners @ np.array(mathutils.Euler(turn).to_matrix()).T
            x = corners[:, 0]
            tall, wide = np.ptp(corners[:, 2]), np.ptp(x)
            scale = min(0.92 / max(tall, 1e-3), 0.92 / max(wide, 1e-3))
            across, middle = (
                np.ptp(x) / 2 + x.min(),
                np.ptp(corners[:, 2]) / 2 + corners[:, 2].min(),
            )
            if "--close" in args and name in FOCUS:
                across, (middle, window) = 0, FOCUS[name]
                scale = 1 / window
            rows.append(
                (
                    made[name],
                    k % columns + 0.5 - across * scale,
                    lines - 0.5 - k // columns - middle * scale,
                    scale,
                    turn,
                )
            )
        px = min(640, 1900 // columns)
        sheet(rows, target, (columns * px, lines * px, max(columns, lines), lines / 2))


main()
