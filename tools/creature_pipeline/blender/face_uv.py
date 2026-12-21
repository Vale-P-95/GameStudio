"""Passata volto, parte 1: nuovo layout UV con piu' texel sulla testa, pronto per rifare il bake dalla mesh high.

Sulla mesh finale (stessa geometria) crea un layout UV nuovo: testa e resto proiettati a parte (smart project), le isole
della testa ingrandite in modo da avere `--density` volte i texel per metro quadro del corpo, poi tutto impacchettato
insieme. Toglie il vecchio layout e il LOD1 (va rifatto dopo il bake) e aggiunge la mesh high (da --high) per il bake.

Uso: blender -b <id>.blend --python face_uv.py -- <id> [--high <id>_high.blend] [--high-obj NOME]
     [--head-frac 0.2] [--head-axis z|y] [--density 3.5] [--res 2048] --save out.blend
--head-axis z: la testa e' la fascia piu' alta (bipedi); y: la parte piu' avanti, verso -Y (quadrupedi a muso basso).
"""
import bpy, bmesh, sys, json, math, argparse
import numpy as np

ap = argparse.ArgumentParser(); ap.add_argument("id"); ap.add_argument("--high"); ap.add_argument("--high-obj")
ap.add_argument("--head-frac", type=float, default=0.2); ap.add_argument("--head-axis", default="z", choices=["z", "y"])
ap.add_argument("--density", type=float, default=3.5); ap.add_argument("--res", type=int, default=2048)
ap.add_argument("--margin-px", type=int, default=8); ap.add_argument("--save", required=True)
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])

ob = bpy.data.objects[a.id]; me = ob.data; mw = ob.matrix_world
for o in list(bpy.data.objects):
    if o.name.startswith(a.id + "_LOD"): bpy.data.objects.remove(o)
bpy.context.view_layer.objects.active = ob
for o in bpy.context.view_layer.objects: o.select_set(o == ob)

co = np.array([mw @ v.co for v in me.vertices])
fc = np.array([sum((co[v] for v in p.vertices), np.zeros(3)) / len(p.vertices) for p in me.polygons])
if a.head_axis == "z":
    z1 = co[:, 2].max(); head = fc[:, 2] > z1 - a.head_frac * (z1 - co[:, 2].min())
else:
    y0 = co[:, 1].min(); head = fc[:, 1] < y0 + a.head_frac * (co[:, 1].max() - y0)

old = [l.name for l in me.uv_layers]
uvl = me.uv_layers.new(name="UVVolto"); me.uv_layers.active = uvl
for n in old: me.uv_layers.remove(me.uv_layers[n])
me.uv_layers.active = me.uv_layers["UVVolto"]; me.uv_layers["UVVolto"].active_render = True

def project(mask):
    for p, m in zip(me.polygons, mask): p.select = bool(m)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE')
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.0, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode='OBJECT')
project(head); project(~head)

# ingrandisce le isole della testa: densita' di texel = density volte quella del corpo
luv = np.zeros((len(me.loops), 2)); me.uv_layers.active.data.foreach_get("uv", luv.ravel())
def uv_area(mask):
    s = 0.0
    for p, m in zip(me.polygons, mask):
        if not m: continue
        li = list(p.loop_indices); P = luv[li]
        s += 0.5 * abs(np.dot(P[:, 0], np.roll(P[:, 1], 1)) - np.dot(P[:, 1], np.roll(P[:, 0], 1)))
    return s
area3d = np.array([p.area for p in me.polygons]) * mw.determinant() ** (2 / 3)
dh = uv_area(head) / area3d[head].sum(); db = uv_area(~head) / area3d[~head].sum()
k = math.sqrt(a.density * db / dh)
hl = np.array([li for p, m in zip(me.polygons, head) if m for li in p.loop_indices])
c = luv[hl].mean(0); luv[hl] = c + (luv[hl] - c) * k
me.uv_layers.active.data.foreach_set("uv", luv.ravel())

for p in me.polygons: p.select = True
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.uv.select_all(action='SELECT')
bpy.ops.uv.pack_islands(rotate=True, margin=a.margin_px / a.res)
bpy.ops.object.mode_set(mode='OBJECT')
luv = np.zeros((len(me.loops), 2)); me.uv_layers.active.data.foreach_get("uv", luv.ravel())
dens = (uv_area(head) / area3d[head].sum()) / (uv_area(~head) / area3d[~head].sum())

# mesh high per il bake (nella pipeline e' gia' nel file)
if a.high:
  with bpy.data.libraries.load(a.high) as (src, dst):
    dst.objects = [n for n in src.objects if n == (a.high_obj or a.id + "_high")] or src.objects[:1]
  for o in dst.objects:
    bpy.context.scene.collection.objects.link(o); o.name = a.id + "_high"
bpy.ops.wm.save_as_mainfile(filepath=a.save)
print("RESULT " + json.dumps({"head_faces": int(head.sum()), "scala_testa": round(k, 3), "densita_testa_su_corpo": round(float(dens), 2),
                              "uv_tolti": old}))
