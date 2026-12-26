"""Prova: cerca i pezzi staccati che non toccano niente in un modello montato.

Uso:  python3 pezzi_sospesi.py modello.glb [altro.glb ...]   (serve il modulo bpy di Blender)
Un pezzo è un gruppo di facce collegate. È "sospeso" se nessun suo vertice sta a meno di GAP metri da un
altro pezzo, nessuna sua faccia ne attraversa un altro, e non arriva a terra. Scrive solo a schermo.
"""
import sys

import bpy  # prima di bmesh: e bpy che lo rende importabile
import bmesh
from mathutils.bvhtree import BVHTree

GAP = 0.03
GROUND = 0.15


def pieces(obj):
    mesh = bmesh.new()
    mesh.from_mesh(obj.data)
    mesh.transform(obj.matrix_world)
    bmesh.ops.remove_doubles(mesh, verts=mesh.verts, dist=0.0005)
    mesh.verts.index_update()
    seen = set()
    for start in mesh.verts:
        if start.index in seen:
            continue
        seen.add(start.index)
        stack, verts, faces = [start], [], set()
        while stack:
            v = stack.pop()
            verts.append(v)
            faces.update(v.link_faces)
            for e in v.link_edges:
                other = e.other_vert(v)
                if other.index not in seen:
                    seen.add(other.index)
                    stack.append(other)
        if faces:
            index = {v: i for i, v in enumerate(verts)}
            yield [v.co.copy() for v in verts], [[index[v] for v in f.verts] for f in faces]
    mesh.free()


def check(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    parts = [p for o in bpy.context.scene.objects if o.type == "MESH" for p in pieces(o)]
    trees = [BVHTree.FromPolygons(v, f) for v, f in parts]
    boxes = [([min(p[i] for p in v) - GAP for i in range(3)], [max(p[i] for p in v) + GAP for i in range(3)]) for v, _ in parts]
    found = []
    for i, (verts, _faces) in enumerate(parts):
        low, high = boxes[i]
        if low[2] + GAP < GROUND:  # il terreno del gioco è a quota 0: sotto la soglia poggia
            continue
        near = [j for j in range(len(parts)) if j != i and all(low[k] <= boxes[j][1][k] and high[k] >= boxes[j][0][k] for k in range(3))]
        touches = any(trees[i].overlap(trees[j]) for j in near)
        touches = touches or any(trees[j].find_nearest(p, GAP)[0] is not None for j in near for p in verts)
        touches = touches or any(trees[i].find_nearest(p, GAP)[0] is not None for j in near for p in parts[j][0])
        if not touches:
            size = [high[k] - low[k] - 2 * GAP for k in range(3)]
            centre = [(high[k] + low[k]) / 2 for k in range(3)]
            found.append((max(size), size, centre))
    found.sort(reverse=True)
    return len(parts), found


if __name__ == "__main__":
    for path in sys.argv[1:]:
        total, found = check(path)
        big = [f for f in found if f[0] >= 0.1]
        print("RES", path.split("/")[-1], "pezzi", total, "sospesi", len(found), "di almeno 10 cm", len(big))
        for _, size, centre in big[:4]:
            print("RES    misura %s a %s" % ([round(s, 2) for s in size], [round(c, 2) for c in centre]))
