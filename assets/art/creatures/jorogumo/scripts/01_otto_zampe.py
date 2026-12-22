"""Jorōgumo: la base ha dieci zampe, una coppia di troppo. Toglie la seconda coppia da davanti e chiude i due fori all'anca.

Uso: blender -b --python-exit-code 1 --python 01_otto_zampe.py -- jorogumo_base.glb jorogumo.glb
"""
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector

IN, OUT = sys.argv[sys.argv.index("--") + 1:][:2]
# unità della base, assi di Blender (-Y davanti): punto del taglio sull'asse della zampa, all'anca, e unghia da eliminare
TAGLIO, ASSE, UNGHIA = Vector((.118, -.079, .127)), Vector((.50, -.34, .80)), Vector((.342, -.309, .009))
RAGGIO = .060                                                       # il piano taglia solo attorno alla zampa

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.abspath(IN))
o = max((x for x in bpy.data.objects if x.type == "MESH"), key=lambda x: len(x.data.polygons))
o.data.transform(o.matrix_world)
o.matrix_world.identity()
bm = bmesh.new()
bm.from_mesh(o.data)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
uv = bm.loops.layers.uv.active
for s in (1, -1):
    q, u = Vector((s * TAGLIO.x, *TAGLIO.yz)), Vector((s * UNGHIA.x, *UNGHIA.yz))
    n = Vector((s * ASSE.x, *ASSE.yz)).normalized()
    vicine = [f for f in bm.faces if (f.calc_center_median() - q).length < RAGGIO]
    geom = list({x for f in vicine for x in (*f.verts, *f.edges)}) + vicine
    r = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=q, plane_no=n, dist=1e-7)
    taglio = [e for e in r["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
    # le zampe vicine toccate dal piano restano intere: si stacca solo l'anello attorno al punto del taglio
    anelli, resto = [], set(taglio)
    while resto:
        gruppo, pila = set(), [resto.pop()]
        while pila:
            e = pila.pop()
            gruppo.add(e)
            for x in {x for v in e.verts for x in v.link_edges} & resto:
                resto.discard(x)
                pila.append(x)
        anelli.append(gruppo)
    centro = lambda a: sum((v.co for e in a for v in e.verts), Vector()) / (2 * len(a))
    taglio = min((a for a in anelli if len(a) > 30), key=lambda a: (centro(a) - q).length)
    print("RESULT anelli", [(len(a), round((centro(a) - q).length, 3)) for a in anelli if len(a) > 30])
    bmesh.ops.split_edges(bm, edges=list(taglio))
    bm.verts.ensure_lookup_table()
    seme = min(bm.verts, key=lambda v: (v.co - u).length)
    visti, pila = {seme}, [seme]
    while pila:
        for e in pila.pop().link_edges:
            for v in e.verts:
                if v not in visti:
                    visti.add(v)
                    pila.append(v)
    print("RESULT zampa", s, "vertici tolti", len(visti), "di", len(bm.verts))
    assert len(visti) < len(bm.verts) * .15, "il taglio non ha staccato la zampa"
    bmesh.ops.delete(bm, geom=list(visti), context="VERTS")
    bordo = [e for e in bm.edges if e.is_boundary and all((v.co - q).length < RAGGIO * 1.3 for v in e.verts)]
    # tinta del tappo: un punto della pelle appena sotto il taglio
    pelle = min((f for f in bm.faces), key=lambda f: (f.calc_center_median() - (q - n * .012 - Vector((0, 0, .02)))).length)
    tinta = pelle.loops[0][uv].uv.copy()
    facce = bmesh.ops.contextual_create(bm, geom=bordo)["faces"]
    assert len(facce) == 1, "anello non chiuso"
    corona = []
    for passo in (.006, .006, .006):                                # anelli concentrici, poi un ventaglio al centro
        corona += bmesh.ops.inset_region(bm, faces=facce, thickness=passo, use_even_offset=False)["faces"]
    facce = corona + bmesh.ops.poke(bm, faces=facce)["faces"]
    for f in facce:
        f.smooth = True
        for l in f.loops:
            l[uv].uv = tinta
    # il moncone rientra: resta solo il primo segmento dell'anca, tondo, come quelli delle altre zampe
    interni = {v for f in facce for v in f.verts}
    c = sum((v.co for v in interni), Vector()) / len(interni)
    rmax = max((v.co - c).length for v in interni)
    zona, pila = set(interni), list(interni)
    while pila:
        for e in pila.pop().link_edges:
            for v in e.verts:
                if v not in zona and -.045 < (v.co - q).dot(n) and (v.co - q).length < .075:
                    zona.add(v)
                    pila.append(v)
    for v in zona:
        h = (v.co - q).dot(n) + .045
        lato = (v.co - q - n * (v.co - q).dot(n)).length / rmax
        v.co -= n * max(0, h - .012) * .80
        if v in interni:
            v.co += n * .012 * max(0, 1 - lato ** 2)
    for _ in range(12):
        bmesh.ops.smooth_vert(bm, verts=list(zona), factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bm.to_mesh(o.data)
bm.free()
bpy.ops.object.select_all(action="DESELECT")
o.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.abspath(OUT), use_selection=True, export_yup=True)
print("RESULT", OUT, len(o.data.polygons))
