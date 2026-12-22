"""Taotie: unisce il volto (base da tre viste) e la crosta di oggetti divorati (base dalla vista di retro).

La prima base ha il volto fedele ma il dietro spoglio: se ne tiene la parte davanti e il bordo entra nella crosta.
La crosta nasce inclinata, come vista dall'alto: si raddrizza e si gira verso il retro.

Uso: blender -b --python-exit-code 1 --python 01_volto_e_crosta.py -- taotie_base.glb taotie_crosta_base.glb taotie.glb
"""
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

VOLTO, CROSTA, OUT = sys.argv[sys.argv.index("--") + 1:][:3]
INCLINA = 46                                                        # gradi
SCALA = Vector((.82, .74, .84))
CENTRO = Vector((0, .105, .425))                                    # unità della base del volto, -Y davanti
TAGLIO = .09                                                        # oltre questa y il volto lascia il posto alla crosta
PIEGA, AFFONDA = .10, .015                                          # tratto in cui il bordo scende e quanto entra

bpy.ops.wm.read_factory_settings(use_empty=True)


def carica(f):
    prima = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(f))
    o = max((x for x in set(bpy.data.objects) - prima if x.type == "MESH"), key=lambda x: len(x.data.polygons))
    o.data.transform(o.matrix_world)
    o.parent = None
    o.matrix_world.identity()
    return o


volto, crosta = carica(VOLTO), carica(CROSTA)
v = [x.co for x in crosta.data.vertices]
# centro della palla: la costola di bronzo sta sul piano x = 0, quindi si misura lì
c = Vector((.0, (min(p.y for p in v) + max(p.y for p in v)) / 2, (min(p.z for p in v) + max(p.z for p in v)) / 2))
m = (Matrix.Translation(CENTRO) @ Matrix.Diagonal((*SCALA, 1)) @ Matrix.Rotation(math.pi, 4, "Z")
     @ Matrix.Rotation(math.radians(INCLINA), 4, "X") @ Matrix.Translation(-c))
crosta.data.transform(m)
bm = bmesh.new()
bm.from_mesh(volto.data)
# taglio netto; poi il bordo si piega e si infila sotto la crosta, così non resta un labbro sporgente
bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, TAGLIO, 0), plane_no=(0, 1, 0), clear_outer=True)
albero = BVHTree.FromPolygons([x.co for x in crosta.data.vertices], [p.vertices[:] for p in crosta.data.polygons])
mossi = 0
for x in bm.verts:
    q = (x.co.y - (TAGLIO - PIEGA)) / PIEGA
    if q <= 0:
        continue
    radiale = Vector((x.co.x - CENTRO.x, 0, x.co.z - CENTRO.z))
    lungo = radiale.length
    radiale.normalize()
    h = albero.ray_cast(Vector((CENTRO.x, x.co.y, CENTRO.z)) + radiale * .8, -radiale)[0]
    if h is None:
        continue
    meta = (h - Vector((CENTRO.x, x.co.y, CENTRO.z))).length - AFFONDA
    if lungo > meta:
        q = q * q * (3 - 2 * q)
        x.co -= radiale * (lungo - meta) * q
        mossi += 1
print("bordo piegato:", mossi, "vertici")
bm.to_mesh(volto.data)
bm.free()
# la parte spoglia della crosta, dentro il volto, si appiattisce: non deve affacciarsi dalla bocca o dalla fessura
for x in crosta.data.vertices:
    if x.co.y < .06:
        x.co.y = .06 - .13 * math.tanh((.06 - x.co.y) / .13)
bpy.ops.object.select_all(action="DESELECT")
crosta.select_set(True)
volto.select_set(True)
bpy.context.view_layer.objects.active = volto
bpy.ops.object.join()
volto.name = "taotie"
z = min(p.co.z for p in volto.data.vertices)
volto.data.transform(Matrix.Translation((0, 0, -z)))
bpy.ops.export_scene.gltf(filepath=os.path.abspath(OUT), use_selection=True, export_yup=True)
print("RESULT", OUT, len(volto.data.polygons), [round(d, 3) for d in volto.dimensions])
