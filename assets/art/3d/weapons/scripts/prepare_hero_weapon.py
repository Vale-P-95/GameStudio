"""Prepara un'arma intera dalla pipeline Higgsfield (Hunyuan 3D v3 + tools/creature_pipeline) per il gioco.

Uso:
  blender -b --python prepare_hero_weapon.py -- <in.glb> <out.glb> --length 2.0 --grip 0.35 [--head-end auto|max|min]

Stessa convenzione delle aste modulari (WeaponVisual): asse lungo su +Y in Godot (+Z in Blender), punto di presa
nell'origine, testa verso l'alto.
1. tiene la sola LOD0 (le LOD della pipeline non servono ad armi tenute in mano a distanza ravvicinata);
2. trova l'asse lungo con le componenti principali dei vertici e lo porta su Z;
3. la testa e' l'estremo con la sezione piu' larga (lama, alette, mazza) salvo --head-end;
4. scala alla lunghezza reale e mette l'origine a --grip della lunghezza dal fondo (0 = fondo, 1 = punta);
5. esporta GLB con texture.
"""
import argparse
import sys

import bpy
from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("src")
ap.add_argument("out")
ap.add_argument("--length", type=float, required=True)
ap.add_argument("--grip", type=float, default=0.3)
ap.add_argument("--head-end", default="auto", choices=["auto", "max", "min"])
args = ap.parse_args(argv)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=args.src)
meshes = [o for o in bpy.data.objects if o.type == "MESH"]
keep = [o for o in meshes if "LOD" not in o.name]
for o in meshes:
    if o not in keep:
        bpy.data.objects.remove(o)
bpy.ops.object.select_all(action="DESELECT")
for o in keep:
    o.select_set(True)
bpy.context.view_layer.objects.active = keep[0]
if len(keep) > 1:
    bpy.ops.object.join()
obj = bpy.context.view_layer.objects.active
obj.parent = None
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
for o in list(bpy.data.objects):
    if o is not obj:
        bpy.data.objects.remove(o)

pts = [v.co.copy() for v in obj.data.vertices]
n = len(pts)
mean = sum(pts, Vector()) / n
cov = [[0.0] * 3 for _ in range(3)]
for p in pts:
    d = p - mean
    for i in range(3):
        for j in range(3):
            cov[i][j] += d[i] * d[j] / n
# iterazione di potenza: autovettore principale
axis = Vector((1.0, 1.0, 1.0)).normalized()
m = Matrix(cov)
for _ in range(60):
    axis = (m @ axis).normalized()
proj = [(p - mean).dot(axis) for p in pts]
lo, hi = min(proj), max(proj)
span = hi - lo


def spread(sel):
    if not sel:
        return 0.0
    c = sum(sel, Vector()) / len(sel)
    return max(((p - c) - axis * (p - c).dot(axis)).length for p in sel)


band = span * 0.12
s_hi = spread([p for p, t in zip(pts, proj) if t > hi - band])
s_lo = spread([p for p, t in zip(pts, proj) if t < lo + band])
head_hi = s_hi >= s_lo if args.head_end == "auto" else args.head_end == "max"
if not head_hi:
    axis = -axis
    lo, hi = -hi, -lo
rot = axis.rotation_difference(Vector((0, 0, 1))).to_matrix().to_4x4()
scale = args.length / span
grip_t = lo + span * args.grip
grip = mean + axis * grip_t
obj.data.transform(Matrix.Scale(scale, 4) @ rot @ Matrix.Translation(-grip))
obj.data.update()
obj.name = "Hero"
print("ASSE", tuple(round(c, 3) for c in axis), "TESTA", "max" if head_hi else "min", "SCALA", round(scale, 3))
bpy.ops.object.select_all(action="SELECT")
bpy.ops.export_scene.gltf(filepath=args.out, export_format="GLB", use_selection=True, export_apply=True)
print("RESULT", args.out)
