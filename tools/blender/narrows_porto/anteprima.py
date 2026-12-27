"""Anteprima veloce di un pezzo finito, in Cycles, con i materiali veri del porto. Solo per controllare: niente Godot.

    python3 anteprima.py MODELLO.glb USCITA.jpg "x,y,z:x,y,z:gradi" ["altra vista" ...]

Punti nelle assi di Blender (z in alto). Le viste vanno in un'unica tavola, quattro alla volta.
"""

import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from PIL import Image

CARTELLA = Path(__file__).resolve().parents[3] / "assets/art/environments/narrows_porto"
LARGO, ALTO, CAMPIONI = 720, 405, 12


def vesti(m):
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    esce, corpo, tinta = n.new("ShaderNodeOutputMaterial"), n.new("ShaderNodeBsdfPrincipled"), n.new("ShaderNodeVertexColor")
    tinta.layer_name = "Color"
    corpo.inputs["Roughness"].default_value = 0.85
    l.new(corpo.outputs[0], esce.inputs[0])
    nome = m.name.split(".")[0]
    foto = CARTELLA / f"{nome}_colore.webp"
    if not foto.exists():
        l.new(tinta.outputs[0], corpo.inputs["Base Color"])
        return
    colore, mescola = n.new("ShaderNodeTexImage"), n.new("ShaderNodeMix")
    colore.image = bpy.data.images.load(str(foto), check_existing=True)
    mescola.data_type, mescola.blend_type = "RGBA", "MULTIPLY"
    mescola.inputs[0].default_value = 1.0
    l.new(colore.outputs[0], mescola.inputs[6])
    l.new(tinta.outputs[0], mescola.inputs[7])
    l.new(mescola.outputs[2], corpo.inputs["Base Color"])
    rilievo, normali = n.new("ShaderNodeTexImage"), n.new("ShaderNodeNormalMap")
    rilievo.image = bpy.data.images.load(str(CARTELLA / f"{nome}_normali.webp"), check_existing=True)
    rilievo.image.colorspace_settings.name = "Non-Color"
    l.new(rilievo.outputs[0], normali.inputs[1])
    l.new(normali.outputs[0], corpo.inputs["Normal"])


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=sys.argv[1])
for o in list(bpy.data.objects):
    if o.name.startswith("Ombra"):
        bpy.data.objects.remove(o)
for m in bpy.data.materials:
    vesti(m)
s = bpy.context.scene
s.render.engine = "CYCLES"
s.cycles.samples, s.cycles.use_denoising, s.cycles.max_bounces = CAMPIONI, True, 3
s.render.resolution_x, s.render.resolution_y = LARGO, ALTO
s.view_settings.view_transform = "AgX"
s.render.image_settings.file_format = "PNG"
sole = bpy.data.objects.new("Sole", bpy.data.lights.new("Sole", "SUN"))
sole.data.energy, sole.data.angle = 4.0, 0.01
sole.rotation_euler = Vector((0.2, 0.65, -0.73)).to_track_quat("-Z", "Y").to_euler()
s.collection.objects.link(sole)
s.world = bpy.data.worlds.new("Cielo")
s.world.use_nodes = True
s.world.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.68, 0.9, 1)
s.world.node_tree.nodes["Background"].inputs[1].default_value = 0.8
occhio = bpy.data.objects.new("Occhio", bpy.data.cameras.new("Occhio"))
s.collection.objects.link(occhio)
s.camera = occhio
viste = sys.argv[3:]
tavola = Image.new("RGB", (LARGO * min(2, len(viste)), ALTO * math.ceil(len(viste) / 2)))
for i, vista in enumerate(viste):
    da, a, gradi = vista.split(":")
    da, a = (Vector([float(v) for v in q.split(",")]) for q in (da, a))
    occhio.location, occhio.rotation_euler = da, (a - da).to_track_quat("-Z", "Y").to_euler()
    occhio.data.angle = math.radians(float(gradi))
    s.render.filepath = f"/tmp/anteprima_{Path(sys.argv[2]).stem}_{i}.png"
    bpy.ops.render.render(write_still=True)
    tavola.paste(Image.open(s.render.filepath).convert("RGB"), (i % 2 * LARGO, i // 2 * ALTO))
tavola.save(sys.argv[2], quality=90)
