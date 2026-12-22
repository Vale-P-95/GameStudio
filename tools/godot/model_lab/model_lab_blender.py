"""The Blender half of the check: same model, camera and neutral light as model_lab.gd.

  blender -b --python model_lab_blender.py -- <job.json>
"""

import json
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

job = json.load(open(sys.argv[sys.argv.index("--") + 1]))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=job["file"])
scene = bpy.context.scene
for obj in list(scene.objects):
    if obj.type == "ARMATURE":
        obj.data.pose_position = "REST"
    elif obj.name.startswith("Icosphere"):  # bone shape that the importer adds
        bpy.data.objects.remove(obj)

scene.render.engine = "CYCLES"
scene.cycles.samples = 32
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 0  # the game has no bounced light here
scene.view_settings.view_transform = "Standard"
scene.render.film_transparent = True
scene.render.resolution_x = scene.render.resolution_y = job["pixels"]

world = bpy.data.worlds.new("world")
scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.45
lamp = bpy.data.lights.new("sun", "SUN")
lamp.energy, lamp.angle = 2.0, 0.02
sun = bpy.data.objects.new("sun", lamp)
lens = bpy.data.cameras.new("camera")
lens.type, lens.ortho_scale = "ORTHO", job["size"]
lens.clip_start, lens.clip_end = 0.01, job["size"] * 12
camera = bpy.data.objects.new("camera", lens)
for obj in (sun, camera):
    scene.collection.objects.link(obj)
scene.camera = camera

x, y, z = job["focus"]
focus = np.array([x, -z, y])  # glTF axes to Blender axes
for yaw in job["yaws"]:
    a = np.radians(yaw)
    right, up = np.array([np.cos(a), np.sin(a), 0]), np.array([0.0, 0, 1])
    back = np.cross(right, up)
    pose = np.eye(4)
    pose[:3, 0], pose[:3, 1], pose[:3, 2] = right, up, back
    pose[:3, 3] = focus + back * job["size"] * 5
    camera.matrix_world = Matrix(pose)
    ray = Vector(-(back + up * 0.7 - right * 0.5))
    sun.rotation_euler = ray.to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = f"{job['out']}/blender_neutral_{int(yaw)}.png"
    bpy.ops.render.render(write_still=True)
