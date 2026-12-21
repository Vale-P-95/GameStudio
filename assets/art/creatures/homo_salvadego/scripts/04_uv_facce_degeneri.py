"""Facce con UV di area zero (segnalate dal QA): il loro triangolo UV si apre di mezzo texel 4K attorno al baricentro,
cosi' il bake e il glTF hanno tangenti valide. Il colore non cambia (stesso punto della texture).

Uso: blender -b X.blend --python uv_facce_degeneri.py -- --obj cedar_timber_hall --save
"""
import bpy, sys, argparse
from mathutils import Vector
ap = argparse.ArgumentParser(); ap.add_argument("--obj", required=True); ap.add_argument("--save", action="store_true")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
me = bpy.data.objects[a.obj].data; uv = me.uv_layers.active.data; n = 0; e = 0.5 / 4096
for p in me.polygons:
    pts = [uv[i].uv.copy() for i in p.loop_indices]
    area = 0.5 * abs(sum(pts[k].x * pts[(k + 1) % len(pts)].y - pts[(k + 1) % len(pts)].x * pts[k].y for k in range(len(pts))))
    if area < 1e-12:
        c = sum(pts, Vector((0, 0))) / len(pts); n += 1
        for k, i in enumerate(p.loop_indices):
            ang = 6.2832 * k / len(pts); uv[i].uv = c + Vector((e * __import__("math").cos(ang), e * __import__("math").sin(ang)))
if a.save: bpy.ops.wm.save_mainfile()
print("RESULT", {"facce": n})
