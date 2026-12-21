"""Render ortografici della creatura con la stessa inquadratura delle viste di split_views.py, per il confronto col
concept (color_check.py e tavola affiancata).

Inquadratura: per ogni vista la bounding box della mesh proiettata, centrata in un quadrato con margine --margin per
lato (lo stesso di split_views). Vista colore Khronos PBR Neutral (lascia la base color com'e'), luce bassa di contrasto:
mondo uniforme e una chiave calda leggera dall'alto a sinistra, perche' la texture proiettata ha gia' il chiaroscuro.

Uso: blender -b <id>.blend -P render_views.py -- --object <id> --out cartella [--extra obj2 obj3] [--res 1024]
     [--views front,left,back,right] [--world 1.0] [--key 1.2] [--margin 0.04] [--fondo 0.82]
Scrive <out>/<vista>.png. Gli oggetti <id>_LOD* vengono nascosti; --extra aggiunge oggetti (hair card, occhi).
"""
import bpy, sys, os, math, argparse
from mathutils import Vector

ap = argparse.ArgumentParser(); ap.add_argument("--object", required=True); ap.add_argument("--out", required=True)
ap.add_argument("--extra", nargs="*", default=[]); ap.add_argument("--res", type=int, default=1024)
ap.add_argument("--views", default="front,left,back,right"); ap.add_argument("--world", type=float, default=1.0)
ap.add_argument("--key", type=float, default=1.2); ap.add_argument("--margin", type=float, default=0.04)
ap.add_argument("--fondo", type=float, default=0.82, help="grigio del fondo (come le viste Seedream)")
ap.add_argument("--elev", type=float, default=0.0, help="elevazione della camera sopra l'orizzonte, come le viste")
ap.add_argument("--view-transform", default="Khronos PBR Neutral")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
scn = bpy.context.scene; ob = bpy.data.objects[a.object]
keep = {a.object, *a.extra}
for o in scn.objects:
    if o.type == 'MESH': o.hide_render = o.name not in keep and not o.name.startswith(a.object + "_Occhio")
    if o.type in ('LIGHT', 'CAMERA'): bpy.data.objects.remove(o)
DIRS = {"front": 0, "left": 90, "back": 180, "right": -90}                 # azimut della camera (0 = a -Y)
w = bpy.data.worlds.new("Neutro"); scn.world = w; w.use_nodes = True
bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (1, 1, 1, 1); bg.inputs[1].default_value = a.world
sd = bpy.data.lights.new("Chiave", 'SUN'); sd.energy = a.key; sd.color = (1.0, 0.95, 0.88); sd.angle = math.radians(25)
sun = bpy.data.objects.new("Chiave", sd); scn.collection.objects.link(sun)
scn.render.engine = 'BLENDER_EEVEE'; scn.eevee.taa_render_samples = 32
scn.view_settings.view_transform = a.view_transform; scn.view_settings.look = 'None'
scn.render.resolution_x = scn.render.resolution_y = a.res; scn.render.film_transparent = True
cd = bpy.data.cameras.new("CamVista"); cd.type = 'ORTHO'; cam = bpy.data.objects.new("CamVista", cd)
scn.collection.objects.link(cam); scn.camera = cam
pts = [o.matrix_world @ Vector(c) for o in scn.objects if o.type == 'MESH' and not o.hide_render for c in o.bound_box]
me = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); vs = [ob.matrix_world @ v.co for v in me.vertices]
os.makedirs(a.out, exist_ok=True)
for name in a.views.split(","):
    az = math.radians(DIRS[name]); r = Vector((math.cos(az), math.sin(az), 0)); f = Vector((math.sin(az), -math.cos(az), 0))
    el = math.radians(a.elev); dv = (-f * math.cos(el) + Vector((0, 0, -math.sin(el)))).normalized()   # verso di vista
    u = r.cross(dv).normalized()                                       # alto dell'immagine (Z se elev = 0)
    xs = [p.dot(r) for p in vs]; zs = [p.dot(u) for p in vs]
    cx, cz = (min(xs) + max(xs)) / 2, (min(zs) + max(zs)) / 2; side = max(max(xs) - min(xs), max(zs) - min(zs))
    cd.ortho_scale = side / (1 - 2 * a.margin)
    c = r * cx + u * cz; cam.location = c - dv * 20
    cam.rotation_euler = dv.to_track_quat('-Z', 'Y').to_euler(); cd.clip_end = 60
    # chiave dall'alto a sinistra della camera
    kd = (-r * 0.6 + Vector((0, 0, 1.0)) + f * 0.8).normalized(); sun.rotation_euler = (-kd).to_track_quat('-Z', 'Y').to_euler()
    scn.render.filepath = os.path.join(a.out, name + ".png"); bpy.ops.render.render(write_still=True)
    # fondo grigio come le viste
    im = bpy.data.images.load(scn.render.filepath); import numpy as np
    p = np.array(im.pixels[:], np.float32).reshape(-1, 4); al = p[:, 3:4]
    p[:, :3] = p[:, :3] * al + a.fondo * (1 - al); p[:, 3] = 1; im.pixels.foreach_set(p.ravel()); im.save(); bpy.data.images.remove(im)
print("RESULT ok")
