"""Porta a z = 0 il punto piu' basso di ogni LOD, cosi' l'origine resta alla base del tronco.

I LOD decimati perdono la punta delle radici e restano sospesi (ontano: LOD2 a 0,37 m). --modo stira tiene la cima
ferma e stira in z solo la parte sotto --fino (frazione dell'altezza), cioe' il fusto; --modo trasla abbassa tutto.
Uso: blender -b x.blend --python appoggia_a_terra.py -- --objects a b c [--modo stira|trasla] [--fino 0.3] --save
"""
import bpy, sys, argparse
ap = argparse.ArgumentParser(); ap.add_argument("--objects", nargs="+", required=True)
ap.add_argument("--modo", default="stira", choices=["stira", "trasla"]); ap.add_argument("--fino", type=float, default=0.3)
ap.add_argument("--save", action="store_true")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:]); res = {}
for n in a.objects:
    me = bpy.data.objects[n].data; z0 = min(v.co.z for v in me.vertices); z1 = max(v.co.z for v in me.vertices)
    if a.modo == "trasla":
        for v in me.vertices: v.co.z -= z0
    else:
        zc = z0 + a.fino * (z1 - z0)
        for v in me.vertices:
            if v.co.z < zc: v.co.z = zc * (v.co.z - z0) / (zc - z0)
    me.update(); res[n] = round(z0, 3)
if a.save: bpy.ops.wm.save_mainfile()
print("RESULT z0 prima:", res)
