"""Low poly per Decimate (collasso) senza la proiezione Shrinkwrap di auto_retopo.

Uso: blender -b in.blend --python 12_decimate_low.py -- <oggetto_sorgente>:<triangoli>[,...] <out.blend>
Perche': su questi high poly (criniera a strati, pelo spostato) lo Shrinkwrap PROJECT in entrambe le direzioni
di auto_retopo (skill blender-retopology-uv) faceva saltare i vertici su altre superfici: 35% di spigoli con
facce opposte e UV spezzate in migliaia di isole. Il collasso da solo resta gia' sulla superficie.
Ogni copia si chiama <sorgente>_low e conserva UV e attributi della sorgente.
"""
import bpy, bmesh, sys
a = sys.argv[sys.argv.index("--") + 1:]; JOBS, OUT = a[0].split(","), a[1]
for job in JOBS:
    name, tris = job.split(":"); tris = int(tris)
    src = bpy.data.objects[name]
    low = src.copy(); low.data = src.data.copy(); low.name = name + "_low"; low.data.name = low.name
    src.users_collection[0].objects.link(low)
    for m in list(low.modifiers): low.modifiers.remove(m)
    before = sum(len(p.vertices) - 2 for p in low.data.polygons)
    d = low.modifiers.new("Decimate", "DECIMATE"); d.decimate_type = "COLLAPSE"; d.ratio = min(1.0, tris / before)
    d.use_collapse_triangulate = True
    bpy.context.view_layer.objects.active = low
    for o in bpy.context.view_layer.objects: o.select_set(o == low)
    bpy.ops.object.modifier_apply(modifier=d.name)
    bm = bmesh.new(); bm.from_mesh(low.data)
    bad = sum(1 for e in bm.edges if len(e.link_faces) == 2 and e.link_faces[0].normal.dot(e.link_faces[1].normal) < 0)
    print("LOW", low.name, before, "->", len(low.data.polygons), "spigoli con facce opposte", bad, "su", len(bm.edges))
    bm.free(); src.hide_set(True); src.hide_render = True
bpy.ops.wm.save_as_mainfile(filepath=OUT)
