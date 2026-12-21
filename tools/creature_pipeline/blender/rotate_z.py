"""Ritocco generico della pipeline: ruota la mesh high attorno a Z (gradi, antiorario visto dall'alto), per basi che
non guardano esattamente verso -Y (prep.py corregge solo a passi di 90 gradi). Origine e piedi restano dove sono.

Uso (ritocco): blender -b high.blend --python rotate_z.py -- <out.blend> --obj <id>_high --deg 36
L'angolo si misura con project_views.py --calib-only sulla vista di fronte (azimut trovato, col segno cambiato).
"""
import bpy, sys, json, argparse, math
from mathutils import Matrix
ap = argparse.ArgumentParser(); ap.add_argument("out", nargs="?"); ap.add_argument("--obj"); ap.add_argument("--deg", type=float)
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
ob = bpy.data.objects[a.obj]; ob.data.transform(Matrix.Rotation(math.radians(a.deg), 4, 'Z')); ob.data.update()
if a.out: bpy.ops.wm.save_as_mainfile(filepath=a.out)
print("RESULT " + json.dumps({"ruotato_gradi": a.deg}))
