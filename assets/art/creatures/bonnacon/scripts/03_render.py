"""Render EEVEE di presentazione: 3/4, laterale, frontale; sfondo grigio neutro, luce morbida.
Uso: blender -b bonnacon.blend --python 03_render.py -- <outdir>"""
import bpy, sys, math
from mathutils import Vector
out = sys.argv[sys.argv.index("--") + 1]
scn = bpy.context.scene
scn.render.engine = 'BLENDER_EEVEE'
scn.render.resolution_x, scn.render.resolution_y = 1600, 1200
scn.eevee.taa_render_samples = 64
try: scn.eevee.use_raytracing = True
except Exception: pass
scn.view_settings.view_transform = 'AgX'; scn.view_settings.look = 'None'
# rig luci (skill blender-lighting-lookdev): key ampia, fill debole, controluce stretta
LD = bpy.data.collections.get("LD_Lookdev") or bpy.data.collections.new("LD_Lookdev")
if LD.name not in scn.collection.children: scn.collection.children.link(LD)
for o in list(LD.objects): bpy.data.objects.remove(o)
w = bpy.data.worlds.new("W_Grigio"); scn.world = w
w.node_tree.nodes["Background"].inputs[0].default_value = (0.18, 0.18, 0.18, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.35
def area(name, loc, energy, size, color=(1, 1, 1)):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = energy; l.size = size; l.color = color
    o = bpy.data.objects.new(name, l); LD.objects.link(o); o.location = loc
    o.rotation_euler = (Vector((0, -0.2, 1.0)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o
area("Key", (-4.0, -4.0, 5.0), 900, 4.0, (1.0, 0.96, 0.9))
area("Fill", (4.5, -2.5, 2.5), 220, 5.0, (0.9, 0.95, 1.0))
area("Rim", (1.5, 5.0, 4.0), 600, 2.0)
# fondale curvo (cyclorama) che ruota con la camera: niente linea d'orizzonte
prof = [(y, 0.0) for y in (-80, -30, -10, 0, 3)]
R = 4.0
for i in range(1, 9):
    t = i / 8 * math.pi / 2
    prof.append((3 + R * math.sin(t), R * (1 - math.cos(t))))
prof.append((3 + R, 25.0))
verts, faces = [], []
for x in (-80, 80):
    for y, z in prof: verts.append((x, y, z))
n = len(prof)
for i in range(n - 1): faces.append((i, i + 1, n + i + 1, n + i))
me = bpy.data.meshes.new("Pavimento"); me.from_pydata(verts, [], faces)
for p in me.polygons: p.use_smooth = True
fl = bpy.data.objects.new("Pavimento", me); LD.objects.link(fl)
pivot = bpy.data.objects.new("PivotFondale", None); LD.objects.link(pivot); fl.parent = pivot
fm = bpy.data.materials.new("M_Pavimento"); b = fm.node_tree.nodes["Principled BSDF"]
b.inputs["Base Color"].default_value = (0.18, 0.18, 0.18, 1); b.inputs["Roughness"].default_value = 0.9
me.materials.append(fm)
cd = bpy.data.cameras.new("CamRender"); cd.lens = 50
cam = bpy.data.objects.new("CamRender", cd); LD.objects.link(cam); scn.camera = cam
target = Vector((0, -0.15, 1.0))
views = {"bonnacon_34": (-40, 12, 7.2), "bonnacon_laterale": (-90, 4, 7.4), "bonnacon_frontale": (0, 6, 6.4)}
for name, (az, el, d) in views.items():
    a, e = math.radians(az), math.radians(el)
    cam.location = target + Vector((d * math.sin(a) * math.cos(e), -d * math.cos(a) * math.cos(e), d * math.sin(e)))
    cam.rotation_euler = (target - cam.location).to_track_quat('-Z', 'Y').to_euler()
    pivot.rotation_euler = (0, 0, a)
    scn.render.filepath = f"{out}/{name}.png"
    bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_mainfile()
