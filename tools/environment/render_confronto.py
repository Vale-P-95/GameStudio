"""Render di un prop d'ambiente per il confronto col concept: camera ortografica da azimut ed elevazione dati, luce
neutra (Khronos PBR Neutral, sole caldo morbido + cielo uniforme), fondo color carta come le tavole dei props.

Uso: blender -b prop.blend -P tools/environment/render_confronto.py -- --objects a b c --out file.png
     [--az -35] [--el 25] [--res 1200] [--key 1.0] [--world 0.9]
az: 0 = di fronte (camera verso +Y, il prop guarda -Y), negativo = da sinistra del prop vista dall'osservatore.
"""
import bpy, sys, math, argparse
from mathutils import Vector
ap = argparse.ArgumentParser(); ap.add_argument("--objects", nargs="+", required=True); ap.add_argument("--out", required=True)
ap.add_argument("--az", type=float, default=-35); ap.add_argument("--el", type=float, default=25); ap.add_argument("--res", type=int, default=1200)
ap.add_argument("--key", type=float, default=1.0); ap.add_argument("--world", type=float, default=0.9)
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
sc = bpy.context.scene; keep = set(a.objects)
for o in sc.objects:
    if o.type in ('MESH', 'LIGHT', 'CAMERA'): o.hide_render = o.name not in keep
sc.render.engine = 'CYCLES'; sc.cycles.samples = 64; sc.cycles.use_denoising = True
sc.view_settings.view_transform = "Khronos PBR Neutral"; sc.view_settings.look = 'None'
sc.render.resolution_x = sc.render.resolution_y = a.res; sc.render.film_transparent = False
w = bpy.data.worlds.new("Confronto"); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]
bg.inputs[0].default_value = (0.86, 0.80, 0.70, 1); bg.inputs[1].default_value = a.world
L = bpy.data.lights.new("Sole", 'SUN'); L.energy = 3.0 * a.key; L.angle = math.radians(12); L.color = (1.0, 0.96, 0.9)
lo = bpy.data.objects.new("Sole", L); sc.collection.objects.link(lo); lo.rotation_euler = (math.radians(50), 0, math.radians(-40))
pts = [o.matrix_world @ Vector(c) for n in a.objects for o in [bpy.data.objects[n]] for c in o.bound_box]
lo_ = Vector([min(p[i] for p in pts) for i in range(3)]); hi_ = Vector([max(p[i] for p in pts) for i in range(3)])
c = (lo_ + hi_) / 2; r = (hi_ - lo_).length / 2
cd = bpy.data.cameras.new("Cam"); cd.type = 'ORTHO'; cd.ortho_scale = r * 2.05; cd.clip_end = r * 20
cam = bpy.data.objects.new("Cam", cd); sc.collection.objects.link(cam); sc.camera = cam
az, el = math.radians(a.az), math.radians(a.el)
cam.location = c + Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))) * r * 6
cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler()
sc.render.filepath = a.out; bpy.ops.render.render(write_still=True); print("RESULT", a.out)
