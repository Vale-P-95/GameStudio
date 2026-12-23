"""Versione leggera di un modello con scheletro, per i piccoli che si vedono in gruppo e da qualche metro.

Riduce i triangoli del corpo tenendo pesi, UV e giunti; occhi, ali e accessori sottili restano interi. Le texture scendono alla misura chiesta.
Le clip passano identiche.

Uso: python rig_leggero.py -- ingresso_rigged.glb uscita.glb [triangoli 24000] [lato texture 2048]
"""
import os
import sys
import tempfile

import bpy

arg = sys.argv[sys.argv.index("--") + 1 :]
tetto = int(arg[2]) if len(arg) > 2 else 24000
lato = int(arg[3]) if len(arg) > 3 else 2048
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.render.fps = 60
bpy.ops.import_scene.gltf(filepath=os.path.abspath(arg[0]))
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
arm.data.pose_position = "REST"
prima = dopo = 0
for o in [x for x in bpy.data.objects if x.type == "MESH"]:
    n = len(o.data.polygons)
    prima += n
    if n > tetto:
        bpy.context.view_layer.objects.active = o
        # le cuciture UV dividono i vertici: si saldano, altrimenti la riduzione apre fessure
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.mesh.remove_doubles(threshold=1e-6, use_sharp_edge_from_normals=False)
        bpy.ops.object.mode_set(mode="OBJECT")
        mod = o.modifiers.new("Riduci", "DECIMATE")
        mod.ratio = tetto / n
        mod.use_collapse_triangulate = True
        while o.modifiers[0] != mod:
            bpy.ops.object.modifier_move_up(modifier=mod.name)
        bpy.ops.object.modifier_apply(modifier=mod.name)
        if "custom_normal" in o.data.attributes:
            o.data.attributes.remove(o.data.attributes["custom_normal"])
        for p in o.data.polygons:
            p.use_smooth = True
    dopo += len(o.data.polygons)
arm.data.pose_position = "POSE"
for im in list(bpy.data.images):
    if max(im.size) > lato:
        k = lato / max(im.size)
        opaca = im.file_format == "JPEG"
        im.scale(int(im.size[0] * k), int(im.size[1] * k))
        if not opaca:
            im.pack()
            continue
        # una JPEG ridotta e impacchettata tornerebbe PNG, tre volte più pesante
        via = os.path.join(tempfile.mkdtemp(), im.name + ".jpg")
        im.filepath_raw = via
        im.save(quality=92)
        nome, spazio = im.name, im.colorspace_settings.name
        im.name = nome + "_4K"
        piccola = bpy.data.images.load(via)
        piccola.name, piccola.colorspace_settings.name = nome, spazio
        im.user_remap(piccola)
for x in list(bpy.data.objects):                                     # l'importatore aggiunge la forma delle ossa
    if x.type == "MESH" and x.parent is None and not x.vertex_groups:
        bpy.data.objects.remove(x)
bpy.ops.export_scene.gltf(
    filepath=os.path.abspath(arg[1]), export_format="GLB", export_yup=True, export_skins=True, export_animations=True, export_animation_mode="ACTIONS",
    export_force_sampling=False, export_optimize_animation_size=True, export_image_format="AUTO", export_influence_nb=4,
)  # fmt: skip
print("RESULT", {"triangoli": (prima, dopo), "clip": [a.name for a in bpy.data.actions], "MB": round(os.path.getsize(arg[1]) / 1e6, 1)})
