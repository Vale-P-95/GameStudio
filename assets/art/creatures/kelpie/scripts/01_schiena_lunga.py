"""Kelpie: schiena piu' lunga del 20% (canone: cavallo da tiro con la schiena allungata), sulla mesh high prima del decimate.

Trova le gambe anteriori e posteriori (vertici sotto il 25% dell'altezza, divisi a meta' lungo Y; la testa e' verso -Y) e
allunga solo il tronco tra la fine delle anteriori e l'inizio delle posteriori: le gambe, la testa e la coda non si
deformano, il treno posteriore trasla in blocco. Raccordo morbido (smoothstep) per non lasciare spigoli.

Uso (ritocco della pipeline): blender -b high.blend --python 01_schiena_lunga.py -- <out.blend> --obj kelpie_high [--k 0.2]
"""
import bpy, sys, json, argparse
import numpy as np

ap = argparse.ArgumentParser(); ap.add_argument("out", nargs="?"); ap.add_argument("--obj", default="kelpie_high")
ap.add_argument("--k", type=float, default=0.2); ap.add_argument("--save")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
ob = bpy.data.objects[a.obj]; me = ob.data
co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
H = co[:, 2].max() - co[:, 2].min(); leg = co[:, 2] < co[:, 2].min() + 0.25 * H
ly = co[leg, 1]; mid = (ly.min() + ly.max()) / 2
ys = float(np.percentile(ly[ly < mid], 98)); yh = float(np.percentile(ly[ly > mid], 2))
L = yh - ys; y = co[:, 1]; t = np.clip((y - ys) / L, 0, 1); s = t * t * (3 - 2 * t)
# spostamento: 0 davanti alle anteriori, k*L dietro le posteriori, raccordo smoothstep nel tronco
co[:, 1] = y + a.k * L * (0.5 * t + 0.5 * s)
me.vertices.foreach_set("co", co.ravel()); me.update()
info = {"spalla_y": round(ys, 3), "anca_y": round(yh, 3), "tronco_m": round(L, 3), "allungamento_m": round(a.k * L, 3),
        "lunghezza_nuova": round(float(co[:, 1].max() - co[:, 1].min()), 3)}
if a.save or a.out: bpy.ops.wm.save_as_mainfile(filepath=a.save or a.out)
print("RESULT " + json.dumps(info))
