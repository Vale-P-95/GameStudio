"""Anguana fedele: toglie il "tacco" sotto gli zoccoli.

La base Hunyuan 3.1 ha fatto del tallone dello zoccolo una punta che scende fino a terra, dietro la suola: di lato
sembra una scarpa col tacco a spillo. Nelle viste lo zoccolo di capra poggia sulla punta e il tallone resta alzato
sopra il ciuffo. Lo script alza i vertici della punta (dietro y > -0,09 m, sotto 0,05 m) fino a 0,045-0,05 m, con un
passaggio morbido verso la suola, su LOD0, LOD1 e LOD2 (stessa funzione della posizione, UV invariate).

Uso: blender -b anguana.blend --python 01_zoccoli_senza_tacco.py -- [--obj anguana] [--save]
"""
import bpy, sys, argparse
import numpy as np
ap = argparse.ArgumentParser(); ap.add_argument("--obj", default="anguana"); ap.add_argument("--save", action="store_true")
ap.add_argument("--y0", type=float, default=-0.105, help="inizio del passaggio (verso la punta)")
ap.add_argument("--y1", type=float, default=-0.075, help="fine del passaggio: da qui in dietro il tallone e' alzato")
ap.add_argument("--zmax", type=float, default=0.05)
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
tot = 0
for name in (a.obj, a.obj + "_LOD1", a.obj + "_LOD2"):
    ob = bpy.data.objects.get(name)
    if not ob: continue
    me = ob.data; mw = np.array(ob.matrix_world); inv = np.linalg.inv(mw)
    co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    w = co @ mw[:3, :3].T + mw[:3, 3]
    t = np.clip((w[:, 1] - a.y0) / (a.y1 - a.y0), 0, 1); t = t * t * (3 - 2 * t)
    sel = (np.abs(w[:, 0]) > 0.05) & (w[:, 2] < a.zmax) & (t > 0)
    znew = a.zmax - 0.005 + (w[:, 2] / a.zmax) * 0.005           # schiaccia la punta in una fascia di 5 mm sotto zmax
    w[sel, 2] = w[sel, 2] * (1 - t[sel]) + znew[sel] * t[sel]
    co2 = w @ inv[:3, :3].T + inv[:3, 3]; me.vertices.foreach_set("co", co2.ravel()); me.update()
    tot += int(sel.sum()); print(f"{name}: {int(sel.sum())} vertici alzati")
if a.save: bpy.ops.wm.save_mainfile()
print("RESULT", tot)
