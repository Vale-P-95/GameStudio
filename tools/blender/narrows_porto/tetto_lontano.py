"""Cuoce le ardesie vere in una texture che si ripete, per i tetti visti da lontano.

    python3 tetto_lontano.py

Da oltre venti metri ogni ardesia è di pochi pixel e i suoi bordi tremolano a ogni passo; una texture con le
mipmap no. Le lastre sono quelle di `falda`, le stesse a destra e a sinistra e sopra e sotto il riquadro, così la
ripetizione non ha giunte. Scrive ardesia_lontana_{colore,normali,orm}.webp in assets/art/environments/narrows_porto.
"""

import math
import sys
import tempfile
from pathlib import Path

import bpy
import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from pezzi_veri import RIPETE, Cantiere, blocco  # noqa: E402

ARTE = Path(__file__).resolve().parents[3] / "assets/art/environments/narrows_porto"
LARGO, ALTO = RIPETE
FILE, LATO = 12, 1024
ESPOSTA = ALTO / FILE


def lastre(c):
    """Le file di `falda`, stese in piano: x lungo la gronda, y verso il colmo, z in fuori."""
    for i in range(FILE):
        tagli = np.cumsum(c.caso.uniform(0.26, 0.52, 40))
        tagli = tagli[tagli < LARGO - 0.2]
        inizio = c.a_caso(0, 0.3)
        for a, b in zip(np.r_[0, tagli], np.r_[tagli, LARGO]):
            h, corto, gira, alza = ESPOSTA * 1.9, c.a_caso(-0.012, 0.03), c.a_caso(-0.03, 0.03), c.a_caso(0, 0.010)
            grosso = 0.022 * c.a_caso(0.75, 1.35)
            tinta = np.ones(3) * c.a_caso(0.66, 1.2) * np.array([c.a_caso(0.94, 1.08), 1, c.a_caso(0.92, 1.06)])
            if c.caso.random() < 0.10:
                tinta = tinta * (1.12, 1.03, 0.82)
            stato = c.caso.bit_generator.state
            for giro in (-1, 0, 1):
                for piano in (-1, 0, 1):
                    c.caso.bit_generator.state = stato  # la copia è identica: stessa grana, stessi bordi

                    def porta(p, a=a, giro=giro, piano=piano):
                        y = i * ESPOSTA + corto + p[:, 1] + (p[:, 0] - 0.15) * gira + piano * ALTO
                        return np.stack([inizio + a + giro * LARGO + p[:, 0], y, p[:, 2] + 0.034 * (1 - p[:, 1] / h) + alza], 1)

                    blocco(c, "ardesia", (b - a - 0.006, h, grosso), porta, 0.007, 0.26, 0.003, 0.003, tinta, senza=((2, 0), (1, 1)), dentro=0.15)


def materiale(che):
    """Il materiale che, reso con sola emissione, dà il canale `che`."""
    m = bpy.data.materials["ardesia"]
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    esce, luce = n.new("ShaderNodeOutputMaterial"), n.new("ShaderNodeEmission")
    l.new(luce.outputs[0], esce.inputs[0])
    if che == "ao":
        ao = n.new("ShaderNodeAmbientOcclusion")
        ao.samples, ao.inputs["Distance"].default_value = 16, 0.10
        l.new(ao.outputs["AO"], luce.inputs[0])
        return
    foto = n.new("ShaderNodeTexImage")
    foto.image = bpy.data.images.load(str(ARTE / f"ardesia_{'normali' if che == 'normali' else 'orm' if che == 'ruvido' else 'colore'}.webp"))
    if che != "colore":
        foto.image.colorspace_settings.name = "Non-Color"
    if che == "colore":
        tinta, per = n.new("ShaderNodeVertexColor"), n.new("ShaderNodeVectorMath")
        tinta.layer_name, per.operation = "Color", "MULTIPLY"
        l.new(foto.outputs[0], per.inputs[0]), l.new(tinta.outputs[0], per.inputs[1]), l.new(per.outputs[0], luce.inputs[0])
    elif che == "ruvido":
        l.new(foto.outputs[0], luce.inputs[0])
    else:
        nodo, mezzo = n.new("ShaderNodeNormalMap"), n.new("ShaderNodeVectorMath")
        mezzo.operation = "MULTIPLY_ADD"
        mezzo.inputs[1].default_value = mezzo.inputs[2].default_value = (0.5, 0.5, 0.5)
        l.new(foto.outputs[0], nodo.inputs["Color"]), l.new(nodo.outputs[0], mezzo.inputs[0]), l.new(mezzo.outputs[0], luce.inputs[0])


def scatta(che):
    materiale(che)
    s = bpy.context.scene
    s.render.engine, s.cycles.device, s.cycles.samples, s.cycles.use_denoising = "CYCLES", "CPU", 24, False
    s.render.resolution_x = s.render.resolution_y = LATO
    s.render.pixel_aspect_x, s.render.pixel_aspect_y = 1.0, 1.0
    s.view_settings.view_transform = "Standard" if che == "colore" else "Raw"
    s.render.image_settings.file_format = "PNG"
    s.render.filepath = str(Path(tempfile.gettempdir()) / f"tetto_{che}.png")
    bpy.ops.render.render(write_still=True)
    return np.asarray(Image.open(s.render.filepath).convert("RGB"))


def cuoci():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    c = Cantiere(77)
    lastre(c)
    o = c.finisci("Ardesie")
    o.scale = (1, LARGO / ALTO, 1)  # il riquadro diventa quadrato: la texture torna alle sue misure sul tetto
    mondo = bpy.data.worlds.new("Vuoto")
    bpy.context.scene.world = mondo
    occhio = bpy.data.cameras.new("Occhio")
    occhio.type, occhio.ortho_scale = "ORTHO", LARGO
    vista = bpy.data.objects.new("Occhio", occhio)
    vista.location = (LARGO / 2, LARGO / 2, 5)
    bpy.context.collection.objects.link(vista)
    bpy.context.scene.camera = vista
    colore, normali, ruvido, ao = (scatta(che) for che in ("colore", "normali", "ruvido", "ao"))
    normali = np.where(normali[..., 2:] < 100, np.uint8([128, 128, 255]), normali)  # fra due lastre non c'è niente: niente pendenza
    Image.fromarray(colore).save(ARTE / "ardesia_lontana_colore.webp", quality=92, method=4)
    Image.fromarray(normali).save(ARTE / "ardesia_lontana_normali.webp", quality=92, method=4)
    Image.fromarray(np.stack([ao[..., 0], ruvido[..., 1], np.zeros_like(ao[..., 0])], -1)).save(ARTE / "ardesia_lontana_orm.webp", quality=90, method=4)
    print("colore medio", colore.reshape(-1, 3).mean(0), "ao medio", ao.mean() / 255, "giunta", math.floor(np.abs(colore[:, 0].astype(int) - colore[:, -1]).mean()))


if __name__ == "__main__":
    cuoci()
