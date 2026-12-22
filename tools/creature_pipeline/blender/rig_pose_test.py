"""Pose di prova di uno scheletro da quattro zampe: render affiancati per vedere se la mesh si rompe.

Ogni posa ruota alcune ossa (gradi, assi locali dell'osso: X piega avanti/indietro, Z di lato,
Y torce). Il risultato è una tavola JPEG con una riga per posa e due inquadrature (fianco e tre quarti).

Uso:
  blender -b rigged.blend -P rig_pose_test.py -- --out tavola.jpg [--samples 24] [--size 520]
"""
import json
import math
import os
import sys

import bpy
from mathutils import Euler, Vector

POSES = {
    "riposo": {},
    "passo": {"front_upper.L": (-30, 0, 0), "front_lower.L": (15, 0, 0), "front_foot.L": (45, 0, 0),
              "front_upper.R": (15, 0, 0), "hind_upper.L": (-15, 0, 0),
              "hind_upper.R": (25, 0, 0), "hind_lower.R": (-20, 0, 0), "hind_foot.R": (30, 0, 0),
              "tail_01": (0, 0, 10)},
    "testa bassa": {"neck_01": (40, 0, 0), "neck_02": (20, 0, 0), "head": (15, 0, 0)},
    "impennata": {"hips": (-30, 0, 0), "front_upper.L": (-40, 0, 0), "front_lower.L": (70, 0, 0),
                  "front_foot.L": (40, 0, 0), "front_upper.R": (-30, 0, 0), "front_lower.R": (60, 0, 0),
                  "front_foot.R": (50, 0, 0), "hind_upper.L": (25, 0, 0), "hind_upper.R": (25, 0, 0),
                  "neck_01": (-15, 0, 0), "tail_01": (-20, 0, 0)},
    "curva e coda": {"spine_01": (0, 0, 8), "spine_02": (0, 0, 10), "chest": (0, 0, 10),
                     "neck_01": (0, 0, 25), "neck_02": (0, 0, 15), "head": (0, 0, 10),
                     "tail_01": (0, 0, -35), "tail_02": (0, 0, -25), "tail_03": (0, 0, -20)},
}


def setup_scene(size, samples):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.render.resolution_x = size
    sc.render.resolution_y = int(size * 0.75)
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "Standard"
    world = bpy.data.worlds.new("W") if sc.world is None else sc.world
    sc.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = (0.85, 0.84, 0.80, 1)
    bg.inputs[1].default_value = 0.9
    sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
    sun.data.energy = 3.0
    sun.rotation_euler = Euler((math.radians(50), 0, math.radians(35)))
    sc.collection.objects.link(sun)
    return sc


def frame_camera(sc, mesh, direction):
    bb = [mesh.matrix_world @ Vector(c) for c in mesh.bound_box]
    lo = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb)))
    hi = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
    center = (lo + hi) / 2
    radius = (hi - lo).length / 2
    cam = sc.camera
    if cam is None:
        cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
        sc.collection.objects.link(cam)
        sc.camera = cam
    cam.data.lens = 50
    d = Vector(direction).normalized()
    cam.location = center + d * radius * 3.0
    cam.rotation_euler = (center - cam.location).to_track_quat("-Z", "Y").to_euler()
    return cam


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--samples", type=int, default=24)
    p.add_argument("--size", type=int, default=520)
    p.add_argument("--poses", nargs="*", default=None)
    p.add_argument("--pose-file", help="JSON {posa: {osso: [x, y, z]}} al posto delle pose da quattro zampe")
    p.add_argument("--views", default="fianco,tre quarti")
    a = p.parse_args(argv)
    poses = POSES
    if a.pose_file:
        with open(a.pose_file) as fh:
            poses = json.load(fh)
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    mesh = next(o for o in bpy.data.objects if o.type == "MESH")
    sc = setup_scene(a.size, a.samples)
    tmp = os.path.splitext(a.out)[0] + "_frames"
    os.makedirs(tmp, exist_ok=True)
    all_views = {"fianco": (1, 0.05, 0.15), "tre quarti": (0.8, -0.9, 0.45), "fronte": (0.05, -1, 0.3),
                 "alto": (0.02, 0.3, 1)}
    views = {k: all_views[k] for k in a.views.split(",")}
    frames = []
    for name, rot in poses.items():
        if a.poses and name not in a.poses:
            continue
        for pb in arm.pose.bones:
            pb.rotation_mode = "XYZ"
            pb.rotation_euler = (0, 0, 0)
        for bn, (x, y, z) in rot.items():
            if bn in arm.pose.bones:
                arm.pose.bones[bn].rotation_euler = (math.radians(x), math.radians(y), math.radians(z))
        bpy.context.view_layer.update()
        row = []
        for vname, d in views.items():
            frame_camera(sc, mesh, d)
            path = os.path.join(tmp, f"{name.replace(' ', '_')}_{vname.replace(' ', '_')}.png")
            sc.render.filepath = path
            bpy.ops.render.render(write_still=True)
            row.append(path)
        frames.append((name, row))
    from PIL import Image, ImageDraw
    w, h = a.size, int(a.size * 0.75)
    sheet = Image.new("RGB", (w * len(views), h * len(frames)), "white")
    for r, (name, row) in enumerate(frames):
        for c, path in enumerate(row):
            sheet.paste(Image.open(path).convert("RGB"), (c * w, r * h))
        ImageDraw.Draw(sheet).text((8, r * h + 6), name, fill=(20, 20, 20))
    sheet.save(a.out, quality=88)
    print("POSE_SHEET", a.out)


if __name__ == "__main__":
    main()
