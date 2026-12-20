"""Passo 6 della pipeline creature: file di consegna con la sola low poly e il suo materiale PBR.

Uso: blender -b <baked.blend> --python finalize.py -- <job.json>
Toglie la high poly e i materiali di lavoro, rende relativi i percorsi delle texture e salva <id>.blend.
Stampa "RESULT {json}".
"""
import bpy, json, sys

job = json.load(open(sys.argv[sys.argv.index("--") + 1], encoding="utf-8"))
low = bpy.data.objects[job["id"]]
for o in list(bpy.data.objects):
    if o != low:
        bpy.data.objects.remove(o)
low.hide_set(False); low.hide_render = False
mats = [s.material.name for s in low.material_slots if s.material]
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=job["final_blend"])
bpy.ops.file.make_paths_relative()
bpy.ops.wm.save_mainfile()
print("RESULT " + json.dumps({"step": "finalize", "materials": mats,
                              "images": sorted(im.filepath for im in bpy.data.images if im.filepath),
                              "tris": len(low.data.polygons)}))
