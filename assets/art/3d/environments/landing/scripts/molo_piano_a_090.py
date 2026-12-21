"""Molo del Landing: piano di calpestio a 0,9 m e pianta 4 x 2 m, su LOD0, LOD1 e LOD2.

La base Hunyuan, scalata a 4 m di lunghezza, ha il piano a 0,67 m e la larghezza 1,86 m. Si allungano solo i pali sotto
il piano (z < --sotto: z' = z * (--piano - spessore) / --sotto), il piano e cio' che sta sopra (paletti e corda) salgono
rigidi; la larghezza si porta a --larghezza. La texture non cambia (UV intatte).

Uso: blender -b landing_dock_module.blend --python molo_piano_a_090.py -- [--piano 0.9] [--sotto 0.58] [--larghezza 2.0] --save
"""
import bpy, sys, argparse
ap = argparse.ArgumentParser(); ap.add_argument("--obj", default="landing_dock_module")
ap.add_argument("--piano", type=float, default=0.9); ap.add_argument("--sotto", type=float, default=0.58)
ap.add_argument("--top", type=float, default=0.67, help="quota attuale del piano")
ap.add_argument("--larghezza", type=float, default=2.0); ap.add_argument("--save", action="store_true")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
d = a.piano - a.top; k = (a.sotto + d) / a.sotto
res = {}
for n in (a.obj, a.obj + "_LOD1", a.obj + "_LOD2"):
    ob = bpy.data.objects.get(n)
    if not ob: continue
    me = ob.data; xs = [v.co.x for v in me.vertices]; sx = a.larghezza / (max(xs) - min(xs))
    for v in me.vertices:
        v.co.x *= sx
        v.co.z = v.co.z * k if v.co.z < a.sotto else v.co.z + d
    me.update(); res[n] = [round(x, 3) for x in ob.dimensions]
if a.save: bpy.ops.wm.save_mainfile()
print("RESULT", res)
