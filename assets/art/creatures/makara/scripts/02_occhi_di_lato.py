"""Makara: gli occhi stanno ai lati della testa (occhi di scimmia sotto l'arcata, sguardo in avanti e di lato).
face_eyes.py orienta l'iride verso -Y: qui ogni bulbo ruota attorno a Z di --angolo gradi verso l'esterno.

Uso: blender -b makara.blend --python 02_occhi_di_lato.py -- [--angolo 50] --save
"""
import bpy, sys, math, argparse
from mathutils import Matrix
ap = argparse.ArgumentParser(); ap.add_argument("--angolo", type=float, default=50); ap.add_argument("--save", action="store_true")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
for n, s in (("makara_Occhio_R", -1), ("makara_Occhio_L", 1)):
    o = bpy.data.objects[n]; mw = o.matrix_world.copy(); t = mw.translation.copy()
    o.matrix_world = Matrix.Translation(t) @ Matrix.Rotation(math.radians(s * a.angolo), 4, 'Z') @ Matrix.Translation(-t) @ mw
if a.save: bpy.ops.wm.save_mainfile()
print("RESULT", {"angolo": a.angolo})
