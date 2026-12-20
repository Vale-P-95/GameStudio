"""Anteprima clay (Workbench) da 3 viste. blender -b file.blend --python 90_preview.py -- <outdir> [engine]"""
import bpy, sys, math
from mathutils import Vector
argv = sys.argv[sys.argv.index("--") + 1:]
out = argv[0]; engine = argv[1] if len(argv) > 1 else 'BLENDER_WORKBENCH'
scn = bpy.context.scene
scn.render.engine = engine
scn.render.resolution_x, scn.render.resolution_y = 1200, 900
if engine == 'BLENDER_WORKBENCH':
    scn.display.shading.light = 'STUDIO'; scn.display.shading.color_type = 'MATERIAL' if len(argv) > 2 else 'SINGLE'
    scn.display.shading.single_color = (0.75, 0.62, 0.5)
    scn.display.shading.show_cavity = True
cam_data = bpy.data.cameras.new("CamPrev"); cam_data.lens = 50
cam = bpy.data.objects.new("CamPrev", cam_data); scn.collection.objects.link(cam); scn.camera = cam
target = Vector((0, -0.2, 1.0))
views = {"34": (-40, 12, 7.5), "lato": (-90, 5, 7.5), "fronte": (0, 5, 7.0)}
for name, (az, el, d) in views.items():
    a, e = math.radians(az), math.radians(el)
    cam.location = target + Vector((d * math.sin(a) * math.cos(e) * -1 if False else d * math.sin(a) * math.cos(e), -d * math.cos(a) * math.cos(e), d * math.sin(e)))
    cam.rotation_euler = (target - cam.location).to_track_quat('-Z', 'Y').to_euler()
    scn.render.filepath = f"{out}/{name}.png"
    bpy.ops.render.render(write_still=True)
