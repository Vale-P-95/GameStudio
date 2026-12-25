"""One sheet of the finished GLB files, seen from the front three quarters.

python3 preview.py sheet.png COLUMNS SPACING ELEVATION AZIMUTH file.glb [file.glb ...]
The colour is texture times vertex colour, as in Godot; the sepia line of the game is imitated
with an inverted hull on the solid surface. A 1.75 m post with bands every 0.25 m gives the scale.
"""

import math
import sys

import bpy
from mathutils import Matrix, Vector

INK = (0.202, 0.102, 0.055, 1.0)


def _tinted(material: bpy.types.Material) -> None:
    """Multiplies the base colour by the vertex colour, which the importer leaves aside."""
    tree = material.node_tree
    shader = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
    base = shader.inputs["Base Color"]
    if not base.links or base.links[0].from_node.type == "MIX":
        return
    source = base.links[0].from_socket
    colour = tree.nodes.new("ShaderNodeVertexColor")
    mix = tree.nodes.new("ShaderNodeMix")
    mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
    mix.inputs[0].default_value = 1.0
    tree.links.new(source, mix.inputs[6])
    tree.links.new(colour.outputs["Color"], mix.inputs[7])
    tree.links.new(mix.outputs[2], base)


def _ink() -> bpy.types.Material:
    ink = bpy.data.materials.new("ink")
    ink.use_backface_culling = True
    tree = ink.node_tree
    tree.nodes.clear()
    out = tree.nodes.new("ShaderNodeOutputMaterial")
    mix = tree.nodes.new("ShaderNodeMixShader")
    side = tree.nodes.new("ShaderNodeNewGeometry")
    line = tree.nodes.new("ShaderNodeEmission")
    line.inputs[0].default_value = INK
    clear = tree.nodes.new("ShaderNodeBsdfTransparent")
    tree.links.new(side.outputs["Backfacing"], mix.inputs[0])
    tree.links.new(clear.outputs[0], mix.inputs[1])
    tree.links.new(line.outputs[0], mix.inputs[2])
    tree.links.new(mix.outputs[0], out.inputs[0])
    return ink


def _place(path: str, at: Vector, ink) -> list:
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    fresh = [o for o in bpy.data.objects if o not in before]
    for thing in [o for o in fresh if o.parent is None]:
        thing.matrix_world = Matrix.Translation(at) @ thing.matrix_world
    for thing in [o for o in fresh if o.type == "MESH"]:
        for slot in thing.material_slots:
            if slot.material:
                _tinted(slot.material)
        hull = thing.copy()
        hull.data = thing.data.copy()
        hull.data.materials.clear()
        hull.data.materials.append(ink)
        for face in hull.data.polygons:
            face.material_index = 0
        bpy.context.scene.collection.objects.link(hull)
        push = hull.modifiers.new("push", "DISPLACE")
        push.strength, push.mid_level = 0.0028, 0.0
        hull.visible_shadow = hull.visible_diffuse = False
    return fresh


def _flat(name: str, colour) -> bpy.types.Material:
    made = bpy.data.materials.new(name)
    made.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*colour, 1)
    made.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 1
    return made


def _post(at: Vector) -> None:
    tones = [_flat("a", (0.75, 0.7, 0.6)), _flat("b", (0.35, 0.2, 0.12))]
    for k in range(4):
        bpy.ops.mesh.primitive_cube_add(size=1, location=at + Vector((0, 0, 0.125 + k * 0.25)))
        cube = bpy.context.object
        cube.scale = (0.03, 0.03, 0.25)
        cube.data.materials.append(tones[k % 2])


def main() -> None:
    out, columns, step, rise, turn = sys.argv[1], *map(float, sys.argv[2:6])
    files = sys.argv[6:]
    columns = int(columns)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    ink = _ink()
    rows = math.ceil(len(files) / columns)
    for k, path in enumerate(files):
        at = Vector((k % columns * step, -(k // columns) * step * 1.15, 0))
        _place(path, at, ink)
    _post(Vector((-step * 0.62, 0, 0)))
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, -0.001))
    bpy.context.object.data.materials.append(_flat("ground", (0.42, 0.36, 0.26)))
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy, sun.data.angle, sun.data.color = 3.6, 0.06, (1.0, 0.92, 0.78)
    sun.rotation_euler = (math.radians(48), 0, math.radians(-38))
    scene.collection.objects.link(sun)
    scene.world = bpy.data.worlds.new("sky")
    sky = scene.world.node_tree.nodes.get("Background")
    if sky is None:
        tree = scene.world.node_tree
        sky = tree.nodes.new("ShaderNodeBackground")
        world_out = tree.nodes.new("ShaderNodeOutputWorld")
        tree.links.new(sky.outputs[0], world_out.inputs[0])
    sky.inputs[0].default_value = (0.62, 0.72, 0.85, 1)
    sky.inputs[1].default_value = 0.75
    lens = bpy.data.objects.new("lens", bpy.data.cameras.new("lens"))
    scene.collection.objects.link(lens)
    scene.camera = lens
    lens.data.type = "ORTHO"
    rise, turn = math.radians(rise), math.radians(turn)
    # GLB +Z comes in as Blender -Y: the camera stands on that side.
    away = Vector((math.sin(turn) * math.cos(rise), -math.cos(turn) * math.cos(rise), math.sin(rise)))
    lens.rotation_euler = away.to_track_quat("Z", "Y").to_euler()
    bpy.context.view_layer.update()
    turned = lens.matrix_world.to_3x3().inverted()
    points = [turned @ (o.matrix_world @ Vector(c)) for o in scene.objects
              if o.type == "MESH" and o.name != "Plane" for c in o.bound_box]
    low = Vector((min(p[i] for p in points) for i in range(3)))
    high = Vector((max(p[i] for p in points) for i in range(3)))
    middle = lens.matrix_world.to_3x3() @ ((low + high) / 2)
    lens.location = middle + away * 40
    lens.data.clip_end = 200
    wide, tall = high.x - low.x + 0.1, high.y - low.y + 0.1
    lens.data.ortho_scale = max(wide, tall)
    size = 1500
    scene.render.resolution_x = int(size * min(1, wide / tall))
    scene.render.resolution_y = int(size * min(1, tall / wide))
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 8
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 2
    scene.cycles.transparent_max_bounces = 16
    scene.render.threads_mode, scene.render.threads = "FIXED", 3
    scene.view_settings.view_transform = "Standard"
    scene.render.filepath = out
    bpy.ops.render.render(write_still=True)


main()
