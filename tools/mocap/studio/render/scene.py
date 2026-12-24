"""Blender (bpy module) scene: the character mesh posed by any clip on its skeleton, Workbench."""
from __future__ import annotations

import math

import bpy
import numpy as np
from mathutils import Matrix, Vector

from .camera import basis


class Stage:
    """One character, one posing rig per clip, a checkered floor fixed to the world."""

    def __init__(self, character: str, clips: list[str]):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.scene = bpy.context.scene
        self.scene.render.fps = 30
        new = self._import(character)
        self.rig = next(o for o in new if o.type == "ARMATURE")
        self.meshes = [o for o in new if o.type == "MESH" and o.find_armature()]
        for o in new:
            if o.type == "MESH" and o not in self.meshes:
                o.hide_render = True
        self.rig.animation_data_clear()
        self.sources = []
        for path in clips:
            old = set(bpy.data.actions)
            new = self._import(path)
            for o in new:
                o.hide_render = True
            body = next(o for o in new if o.type == "ARMATURE")
            actions = [a for a in bpy.data.actions if a not in old]
            if not actions:
                raise ValueError(f"{path}: no animation")
            body.animation_data_create()
            for track in list(body.animation_data.nla_tracks):
                body.animation_data.nla_tracks.remove(track)
            body.animation_data.action = actions[0]
            body.animation_data.action_slot = actions[0].slots[0]
            self.sources.append((body, actions[0]))
        self._floor()
        self._setup()

    def _import(self, path):
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=path)
        return [o for o in bpy.data.objects if o not in before]

    def _floor(self, side=60.0, tile=0.25):
        """Checker with 25 cm tiles (darker line every metre), so sliding and travel show."""
        n = 64
        y, x = np.mgrid[0:n, 0:n]
        grey = np.where(((x // 16) + (y // 16)) % 2, 0.85, 0.66).astype(np.float32)
        grey[(x < 1) | (y < 1)] = 0.25
        img = bpy.data.images.new("checker", n, n)
        img.pixels.foreach_set(np.dstack([grey, grey, grey, np.ones_like(grey)]).astype(np.float32).ravel())
        img.pack()
        bpy.ops.mesh.primitive_plane_add(size=side)
        floor = bpy.context.object
        uv = floor.data.uv_layers.active.data
        for loop in uv:
            loop.uv = loop.uv * side / (4 * tile)
        mat = bpy.data.materials.new("floor")
        mat.use_nodes = True
        node = mat.node_tree.nodes.new("ShaderNodeTexImage")
        node.image, node.interpolation = img, "Closest"
        mat.node_tree.links.new(node.outputs["Color"], mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
        mat.node_tree.nodes.active = node
        floor.data.materials.append(mat)

    def _setup(self):
        sc = self.scene
        sc.render.engine = "BLENDER_WORKBENCH"
        shading = sc.display.shading
        shading.light, shading.color_type = "STUDIO", "TEXTURE"
        shading.show_shadows, shading.shadow_intensity = True, 0.35
        sc.display.light_direction = (0.3, -0.4, 0.85)
        sc.display.render_aa = "FXAA"
        sc.view_settings.view_transform = "Standard"
        sc.world = bpy.data.worlds.new("w")
        sc.world.color = (0.55, 0.57, 0.6)
        sc.render.image_settings.file_format = "PNG"
        sc.render.image_settings.compression = 0
        self.cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
        sc.collection.objects.link(self.cam)
        sc.camera = self.cam

    def frames(self, clip: int) -> int:
        """Number of frames of a clip."""
        a, b = self.sources[clip][1].frame_range
        return int(round(b - a)) + 1

    def pose(self, clip: int, frame: int) -> None:
        """Put the character in frame `frame` (clamped) of clip `clip`."""
        body, action = self.sources[clip]
        start = int(round(action.frame_range[0]))
        self.scene.frame_set(start + min(max(frame, 0), self.frames(clip) - 1))
        bpy.context.view_layer.update()
        done = {}
        for bone in self.rig.data.bones:  # parents come first
            parent = bone.parent.name if bone.parent else None
            rest = bone.parent.matrix_local.inverted() @ bone.matrix_local if parent else bone.matrix_local
            if bone.name in body.pose.bones:
                done[bone.name] = body.pose.bones[bone.name].matrix.copy()
            else:
                done[bone.name] = done[parent] @ rest if parent else rest.copy()
            self.rig.pose.bones[bone.name].matrix_basis = rest.inverted() @ (
                done[parent].inverted() @ done[bone.name] if parent else done[bone.name])
        bpy.context.view_layer.update()

    def joint(self, name: str) -> np.ndarray:
        """World position of a bone head in the current pose."""
        return np.array(self.rig.matrix_world @ self.rig.pose.bones[name].head)

    def lowest(self) -> float:
        """Height (m) of the lowest skinned vertex: negative = through the ground."""
        deps = bpy.context.evaluated_depsgraph_get()
        low = math.inf
        for obj in self.meshes:
            ev = obj.evaluated_get(deps)
            co = np.empty(len(ev.data.vertices) * 3, np.float32)
            ev.data.vertices.foreach_get("co", co)
            world = np.array(ev.matrix_world)
            low = min(low, float((co.reshape(-1, 3) @ world[2, :3] + world[2, 3]).min()))
        return low

    def aim(self, position, yaw: float, pitch: float, focal_px: float, size) -> None:
        """Place the camera: focal length in pixels of an image of `size`."""
        right, up, forward = basis(yaw, pitch)
        m = Matrix([[right[i], up[i], -forward[i], position[i]] for i in range(3)] + [[0, 0, 0, 1]])
        self.cam.matrix_world = m
        data = self.cam.data
        data.sensor_fit, data.sensor_width = "HORIZONTAL", 36.0
        data.lens = 36.0 * focal_px / size[0]

    def orbit(self, azimuth: float, target, size, height=2.3, elevation=6.0) -> None:
        """Look at `target` from `azimuth` degrees; the frame is `height` metres tall."""
        a, e = math.radians(azimuth), math.radians(elevation)
        away = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
        distance = 9.0
        position = Vector(target) + away * distance
        self.aim(position, math.atan2(-away.y, -away.x), -e, size[1] * distance / height, size)

    def render(self, path: str, size) -> None:
        """Write one PNG."""
        self.scene.render.resolution_x, self.scene.render.resolution_y = size
        self.scene.render.filepath = path
        bpy.ops.render.render(write_still=True)
