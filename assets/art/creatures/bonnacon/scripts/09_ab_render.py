"""Render di confronto A/B: stessa camera, stessa luce, fondo grigio come il riferimento.

Uso: blender -b <file.blend> --python 09_ab_render.py -- <prefissi_oggetti> <clay|color> <prefisso_out> [larghezza]
<prefissi_oggetti>: elenco separato da virgole; si renderizzano solo le mesh il cui nome inizia con uno di essi.
Viste: "34" = camera calibrata sul riferimento (calib.py: az 56,7°, el 6,25°, 62,5 mm, IoU 0,89 con il GLB grezzo);
"laterale" = lato sinistro, stessa lente.
"""
import bpy, sys, math
from mathutils import Vector
argv = sys.argv[sys.argv.index("--") + 1:]
PREF, MODE, OUT = argv[0].split(","), argv[1], argv[2]
WIDTH = int(argv[3]) if len(argv) > 3 else 1600
s = bpy.context.scene
for o in s.objects:
    if o.type == 'MESH': o.hide_render = not any(o.name.startswith(p) for p in PREF)
    if o.type in ('LIGHT', 'CAMERA'): o.hide_render = True
s.render.engine = 'BLENDER_EEVEE'; s.eevee.taa_render_samples = 64
s.render.resolution_x, s.render.resolution_y = WIDTH, int(WIDTH * 1760 / 2352)
s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'None'
s.render.use_freestyle = False; s.render.film_transparent = False
w = bpy.data.worlds.new("Grigio"); s.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.55, 0.56, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.7
def light(name, kind, energy, rot, color=(1, 1, 1)):
    d = bpy.data.lights.new(name, kind); d.energy = energy; d.color = color; d.angle = math.radians(5)
    o = bpy.data.objects.new(name, d); s.collection.objects.link(o); o.rotation_euler = [math.radians(a) for a in rot]
light("Sole", 'SUN', 3.5, (50, 0, 130), color=(1.0, 0.95, 0.88))      # chiave dall'alto, da davanti a sinistra
light("Rim", 'SUN', 1.5, (60, 0, -60), color=(0.9, 0.93, 1.0))
if MODE == "clay":
    clay = bpy.data.materials.new("Clay"); clay.use_nodes = True
    clay.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.55, 0.53, 0.5, 1)
    clay.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.6
    s.view_layers[0].material_override = clay
cd = bpy.data.cameras.new("CamAB"); cd.lens = 62.5
cam = bpy.data.objects.new("CamAB", cd); s.collection.objects.link(cam); s.camera = cam
T34 = Vector((-0.205, -0.2, 0.904))
for name in ("34", "laterale"):
    if name == "34":
        a, e, d = math.radians(56.688), math.radians(6.25), 5.425
        cam.location = T34 + Vector((d * math.sin(a) * math.cos(e), -d * math.cos(a) * math.cos(e), d * math.sin(e)))
        cam.rotation_euler = (T34 - cam.location).to_track_quat('-Z', 'Y').to_euler()
        cam.rotation_euler.rotate_axis('Z', math.radians(0.562))
    else:
        t = Vector((0, 0.0, 0.92)); cam.location = t + Vector((6.2, 0, 0.3))
        cam.rotation_euler = (t - cam.location).to_track_quat('-Z', 'Y').to_euler()
    s.render.filepath = f"{OUT}_{MODE}_{name}.png"
    bpy.ops.render.render(write_still=True)
