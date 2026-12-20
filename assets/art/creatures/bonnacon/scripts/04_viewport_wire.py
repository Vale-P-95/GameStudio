"""Vista 'da viewport' (Workbench solido + wireframe) usata al posto dello screenshot
del viewport quando la GUI non e' raggiungibile. Non salva il .blend.
Uso: blender -b bonnacon.blend --python 04_viewport_wire.py -- <out.png>"""
import bpy, sys, math
from mathutils import Vector
out = sys.argv[sys.argv.index("--") + 1]
scn = bpy.context.scene
scn.render.engine = 'BLENDER_WORKBENCH'
scn.render.resolution_x, scn.render.resolution_y = 1600, 1200
sh = scn.display.shading
sh.light = 'STUDIO'; sh.color_type = 'OBJECT'; sh.show_cavity = True; sh.cavity_type = 'BOTH'
sh.background_type = 'VIEWPORT'; sh.background_color = (0.24, 0.24, 0.24)
scn.world.color = (0.24, 0.24, 0.24) if scn.world else None
LD = bpy.data.collections.get("LD_Lookdev")
if LD: LD.hide_render = True
cols = {"Corpo": (0.45, 0.24, 0.10), "Criniera": (0.85, 0.68, 0.35), "Corna": (0.30, 0.20, 0.12),
        "Zoccoli": (0.10, 0.08, 0.07), "Occhi": (0.02, 0.02, 0.02)}
for name, c in cols.items():
    ob = bpy.data.objects[name]; ob.color = (*c, 1)
    for md in ob.modifiers: md.show_render = False
    w = ob.copy(); w.data = ob.data; w.name = name + "_wire"
    for md in list(w.modifiers): w.modifiers.remove(md)
    wm = w.modifiers.new("Wire", 'WIREFRAME'); wm.thickness = 0.004; wm.use_replace = True; wm.use_even_offset = True
    w.color = (0.05, 0.05, 0.05, 1)
    scn.collection.objects.link(w)
cd = bpy.data.cameras.new("CamVP"); cd.lens = 50
cam = bpy.data.objects.new("CamVP", cd); scn.collection.objects.link(cam); scn.camera = cam
t = Vector((0, -0.15, 1.0)); a, e, d = math.radians(-40), math.radians(14), 7.0
cam.location = t + Vector((d * math.sin(a) * math.cos(e), -d * math.cos(a) * math.cos(e), d * math.sin(e)))
cam.rotation_euler = (t - cam.location).to_track_quat('-Z', 'Y').to_euler()
scn.render.filepath = out
bpy.ops.render.render(write_still=True)
