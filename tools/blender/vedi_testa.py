"""Rende una testa 3D dalle stesse viste della tavola, con texture e in argilla.

    python tools/blender/vedi_testa.py testa.glb CARTELLA_DI_USCITA [lato_px]

Scrive FRONTE, TREQUARTI, PROFILO, DIETRO e VOLTO (primo piano), ciascuna con suffisso -colore e -argilla.
"""
import math
import sys

import bpy
from mathutils import Vector


def main(glb, uscita, px=900):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=glb)
    sc = bpy.context.scene
    maglie = [o for o in sc.objects if o.type == "MESH"]
    punti = [o.matrix_world @ v.co for o in maglie for v in o.data.vertices]
    basso, alto = (Vector([f(p[k] for p in punti) for k in range(3)]) for f in (min, max))
    centro, taglia = (basso + alto) / 2, alto - basso
    print("triangoli", sum(len(p.vertices) - 2 for o in maglie for p in o.data.polygons), "misure", [round(v, 3) for v in taglia])
    print("immagini", [(i.name, tuple(i.size)) for i in bpy.data.images if i.size[0]])
    c = bpy.data.cameras.new("c")
    c.type = "ORTHO"
    co = bpy.data.objects.new("c", c)
    sc.collection.objects.link(co)
    sc.camera = co
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.17, 0.17, 0.17, 1)
    argilla = bpy.data.materials.new("argilla")
    argilla.use_nodes = True
    argilla.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.5, 0.46, 0.42, 1)
    argilla.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.75
    luci = []
    for energia, ang in ((2.6, 0.35), (0.9, 0.8)):
        s = bpy.data.lights.new("s", "SUN")
        s.energy, s.angle = energia, ang
        so = bpy.data.objects.new("s", s)
        so.rotation_mode = "QUATERNION"
        sc.collection.objects.link(so)
        luci.append(so)
    sc.render.engine = "CYCLES"
    sc.cycles.samples, sc.cycles.use_denoising = 32, True
    sc.view_settings.view_transform = "Standard"
    sc.render.resolution_x = sc.render.resolution_y = px
    viste = {"fronte": (0, 1.05, 0.5), "trequarti": (40, 1.05, 0.5), "profilo": (90, 1.05, 0.5), "dietro": (180, 1.05, 0.5), "volto": (12, 0.42, 0.64)}
    for modo in ("colore", "argilla"):
        bpy.context.view_layer.material_override = argilla if modo == "argilla" else None
        w.node_tree.nodes["Background"].inputs[1].default_value = 0.6 if modo == "argilla" else 2.6
        for nome, (gradi, largo, quota) in viste.items():
            a = math.radians(gradi)
            d = Vector((math.sin(a), -math.cos(a), 0))  # 0 = davanti, che nei glb importati è -y
            x = Vector((math.cos(a), math.sin(a), 0))
            mira = Vector((centro.x, centro.y, basso.z + taglia.z * quota))
            co.location = mira + d * taglia.length * 2
            co.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
            c.ortho_scale = max(taglia) * largo
            for so, v in zip(luci, (-0.7 * x + d + Vector((0, 0, 0.9)), x + 0.5 * d + Vector((0, 0, 0.1)))):
                so.rotation_quaternion = v.to_track_quat("Z", "Y")
            sc.render.filepath = f"{uscita}/{nome}-{modo}.png"
            bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 900)
