"""Passo 9 della pipeline creature: render di controllo 3/4 e laterale, clay e colore, con la luce standard.

Uso: blender -b <id>.blend --python review_render.py -- <job.json>
Luce standard dello studio (come i render di confronto del Bonnacon): sole caldo da davanti-sinistra,
controluce fredda, fondo grigio neutro, AgX. Inquadratura automatica dal bounding box, lente 62,5 mm.
Scrive review/<id>_{clay,color}_{34,laterale}.png nella cartella della creatura. Stampa "RESULT {json}".
"""
import bpy, json, math, os, sys
from mathutils import Vector

job = json.load(open(sys.argv[sys.argv.index("--") + 1], encoding="utf-8"))
s = bpy.context.scene
ob = bpy.data.objects[job["id"]]
out_dir = os.path.join(job["out_dir"], "review"); os.makedirs(out_dir, exist_ok=True)
W = job.get("review_width", 1200)
s.render.engine = 'BLENDER_EEVEE'; s.eevee.taa_render_samples = 64
s.render.resolution_x, s.render.resolution_y = W, int(W * 0.75)
s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'None'
s.render.film_transparent = False
w = bpy.data.worlds.new("Grigio"); s.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.55, 0.56, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.7

def light(name, energy, rot, color):
    d = bpy.data.lights.new(name, 'SUN'); d.energy = energy; d.color = color; d.angle = math.radians(5)
    o = bpy.data.objects.new(name, d); s.collection.objects.link(o); o.rotation_euler = [math.radians(a) for a in rot]

light("Sole", 3.5, (50, 0, 130), (1.0, 0.95, 0.88))
light("Rim", 1.5, (60, 0, -60), (0.9, 0.93, 1.0))
clay = bpy.data.materials.new("Clay"); clay.use_nodes = True
clay.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.55, 0.53, 0.5, 1)
clay.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.6

bb = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
lo = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb)))
hi = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
center = (lo + hi) / 2; size = (hi - lo).length
cd = bpy.data.cameras.new("CamReview"); cd.lens = 62.5
cam = bpy.data.objects.new("CamReview", cd); s.collection.objects.link(cam); s.camera = cam
half_fov = math.atan(cd.sensor_width / 2 / cd.lens)
dist = size * 0.62 / math.tan(half_fov)
files = []
for view, az, el in (("34", 56.7, 6.25), ("laterale", 90.0, 3.0)):
    a, e = math.radians(az), math.radians(el)
    cam.location = center + dist * Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    cam.rotation_euler = (center - cam.location).to_track_quat('-Z', 'Y').to_euler()
    for mode in ("clay", "color"):
        s.view_layers[0].material_override = clay if mode == "clay" else None
        s.render.filepath = os.path.join(out_dir, f"{job['id']}_{mode}_{view}.png")
        bpy.ops.render.render(write_still=True)
        files.append(s.render.filepath)
print("RESULT " + json.dumps({"step": "review", "files": files}))
