"""Homo salvadego: il bordo sotto le sopracciglia liscio, una massa morbida invece dei mozziconi delle punte.

Dopo 05 restavano mozziconi seghettati sotto le sopracciglia. Per ogni occhio, i vertici rivolti in avanti nella fascia
sopra l'occhio (da --da a --a m sopra il centro, entro --rx m di lato) si lisciano (smooth_vert, --passi volte), con un
peso che cala ai bordi della fascia, cosi' la massa si raccorda alla fronte e alla palpebra. LOD0 e LOD1.
Uso: blender -b homo_salvadego.blend --python 07_sopracciglia_lisce.py -- --save
"""
import bpy, bmesh, sys, argparse
ap = argparse.ArgumentParser(); ap.add_argument("--obj", default="homo_salvadego"); ap.add_argument("--occhi", default="0.031,1.939;-0.060,1.937")
ap.add_argument("--da", type=float, default=0.004); ap.add_argument("--a", type=float, default=0.024); ap.add_argument("--rx", type=float, default=0.042)
ap.add_argument("--passi", type=int, default=25); ap.add_argument("--save", action="store_true")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
eyes = [tuple(float(v) for v in e.split(",")) for e in a.occhi.split(";")]; res = {}
for n in (a.obj, a.obj + "_LOD1"):
    ob = bpy.data.objects[n]; bm = bmesh.new(); bm.from_mesh(ob.data)
    sel = [v for v in bm.verts if v.co.y < -0.11 and any(abs(v.co.x - ex) < a.rx and ez + a.da < v.co.z < ez + a.a for ex, ez in eyes)]
    core = [v for v in sel if any(abs(v.co.x - ex) < a.rx * 0.8 and ez + a.da + 0.003 < v.co.z < ez + a.a - 0.004 for ex, ez in eyes)]
    for i in range(a.passi):
        bmesh.ops.smooth_vert(bm, verts=core if i % 2 else sel, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.to_mesh(ob.data); bm.free(); ob.data.update(); res[n] = {"vertici_lisciati": len(sel)}
if a.save: bpy.ops.wm.save_mainfile()
print("RESULT", res)
