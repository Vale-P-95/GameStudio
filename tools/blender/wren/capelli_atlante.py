"""Atlante delle ciocche di Wren: otto tipi di ciocca, dalla tavola dei capelli approvata.

Ogni colonna è una ciocca stesa, radice in alto e punta in basso, fatta di fili veri calcolati in Cycles.
Il colore è solo albedo, senza luce cotta: luce e riflessi li fa il gioco.

    python3 tools/blender/wren/capelli_atlante.py cartella [lato in pixel, 4096]

Scrive wren_capelli_bc.png (colore e trasparenza) e wren_capelli_dati.png
(R = dalla radice alla punta, G = numero casuale del filo, B = profondità nella ciocca).
"""
import math
import os
import sys

import bpy
import numpy as np

# larghezza (in colonne da 1/16), fili, ciuffi in cui si divide, onda, disordine, lunghezza minima dei fili
CIOCCHE = [
    ("sotto_larga", 3, 430, 9, 0.10, 0.12, 0.72),
    ("sotto_mossa", 3, 380, 7, 0.22, 0.16, 0.68),
    ("media_s", 2, 210, 5, 0.26, 0.16, 0.60),
    ("media_z", 2, 200, 5, -0.26, 0.18, 0.58),
    ("lunga_punte", 2, 170, 6, 0.30, 0.26, 0.50),
    ("fine", 1, 60, 3, 0.26, 0.20, 0.56),
    ("rada", 2, 60, 6, 0.34, 0.42, 0.45),
    ("fili_sciolti", 1, 12, 4, 0.50, 0.60, 0.40),
]
PUNTI = 40
RADICE, META, PUNTA = (44, 35, 30), (68, 53, 44), (104, 79, 61)  # sRGB, letti sulla tavola


def lineare(c):
    c = np.asarray(c, float) / 255
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def ciocca(rng, x0, larga, fili, ciuffi, onda, disordine, minimo):
    """Punti (fili, PUNTI, 3) di una ciocca larga `larga`, alta 1, più gli attributi del filo."""
    t = np.linspace(0, 1, PUNTI)[None, :]
    u = np.clip(rng.normal(0, 0.27, fili), -0.60, 0.60)[:, None] * 0.62
    centri = np.sort(rng.uniform(-0.30, 0.30, ciuffi))
    quale = np.abs(u - centri[None, :] + rng.normal(0, 0.05, (fili, ciuffi))).argmin(1)
    centro = centri[quale][:, None]
    arrivo = rng.uniform(0.62, 0.92, ciuffi)[quale][:, None]
    lungo = np.clip(1 - (1 - minimo) * rng.beta(1.3, 2.6, (fili, 1)), 0, 1)
    lungo *= rng.uniform(0.86, 1.0, ciuffi)[quale][:, None]
    # i fili si raccolgono verso il centro del proprio ciuffo andando alla punta
    stringe = arrivo * t ** 1.4
    x = u * (1 - stringe) + centro * stringe
    fase = rng.uniform(-0.5, 0.5, ciuffi)[quale][:, None] + rng.normal(0, 0.10, (fili, 1))
    x += onda * 0.42 * np.sin(2 * math.pi * (0.85 * t + fase * 0.35)) * t
    x += disordine * 0.10 * rng.normal(0, 1, (fili, 1)) * t ** 2.2
    x += 0.012 * np.sin(2 * math.pi * (t * rng.uniform(2, 5, (fili, 1)) + rng.uniform(0, 1, (fili, 1)))) * t
    fondo = rng.uniform(0, 1, (fili, 1))
    z = fondo * 0.02 + 0.004 * np.sin(2 * math.pi * (t * 1.5 + fase))
    # la ciocca resta dentro la sua colonna
    x = np.clip(x, -0.485, 0.485)
    p = np.stack([x0 + larga * (x + 0.5), 0.996 - 0.03 * rng.beta(1, 2, (fili, 1)) - 0.96 * t * lungo, z], -1)
    return p, fondo[:, 0], np.broadcast_to(t, (fili, PUNTI))


def crea():
    rng = np.random.default_rng(20261227)
    punti, fondo, lungo, raggio = [], [], [], []
    x = 0.0
    for nome, col, fili, ciuffi, onda, dis, minimo in CIOCCHE:
        larga = col / 16
        p, f, t = ciocca(rng, x, larga, fili, ciuffi, onda, dis, minimo)
        punti.append(p); fondo.append(f); lungo.append(t)
        r = 0.00068 * rng.uniform(0.6, 1.4, (fili, 1)) * np.clip(1.12 - t ** 2.2, 0.20, 1)
        raggio.append(r)
        print(f"{nome}: u {x:.4f}-{x + larga:.4f}")
        x += larga
    P = np.concatenate(punti); F = np.concatenate(fondo); T = np.concatenate(lungo); R = np.concatenate(raggio)
    n = len(P)
    caso = rng.uniform(0, 1, n)
    dati = bpy.data.hair_curves.new("ciocche")
    dati.add_curves([PUNTI] * n)
    dati.position_data.foreach_set("vector", P.astype(np.float32).ravel())
    ra = dati.attributes.get("radius") or dati.attributes.new("radius", "FLOAT", "POINT")
    ra.data.foreach_set("value", R.astype(np.float32).ravel())
    a, b, c = lineare(RADICE), lineare(META), lineare(PUNTA)
    t = T[..., None]
    col = np.where(t < 0.5, a + (b - a) * (t / 0.5), b + (c - b) * ((t - 0.5) / 0.5))
    # tono: fili vicini alla radice formano ciocchette chiare e scure, poi ogni filo ha il suo
    cella = (P[:, 0, 0] * 16 * 13).astype(int)
    gruppo = np.random.default_rng(7).uniform(0, 1, cella.max() + 1)[cella]
    caso = np.clip(0.55 * gruppo + 0.45 * caso, 0, 1)
    col = col * (0.42 + 1.25 * caso[:, None, None] ** 1.5)
    col = col * (0.40 + 0.60 * F[:, None, None])                # i fili sotto sono più scuri
    for nome, v in (("colore", col), ("dati", np.stack([T, np.broadcast_to(caso[:, None], T.shape),
                                                        np.broadcast_to(F[:, None], T.shape)], -1))):
        at = dati.attributes.new(nome, "FLOAT_VECTOR", "POINT")
        at.data.foreach_set("vector", v.astype(np.float32).ravel())
    ob = bpy.data.objects.new("ciocche", dati)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def materiale(attributo):
    m = bpy.data.materials.new(attributo)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = attributo
    em = nt.nodes.new("ShaderNodeEmission"); out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(at.outputs["Vector"], em.inputs["Color"]); nt.links.new(em.outputs[0], out.inputs[0])
    return m


def main():
    cartella, lato = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 4096
    os.makedirs(cartella, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ob = crea()
    sc = bpy.context.scene
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam)
    cam.data.type = "ORTHO"; cam.data.ortho_scale = 1; cam.location = (0.5, 0.5, 1); sc.camera = cam
    r = sc.render
    r.engine = "CYCLES"; r.resolution_x = r.resolution_y = lato; r.film_transparent = True
    sc.cycles.samples = 12; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 0
    sc.cycles.use_adaptive_sampling = False
    sc.cycles_curves.shape = "RIBBONS"
    r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGBA"
    for attr, nome, vista in (("colore", "bc", "Standard"), ("dati", "dati", "Raw")):
        ob.data.materials.clear(); ob.data.materials.append(materiale(attr))
        sc.view_settings.view_transform = vista
        r.filepath = os.path.join(cartella, f"wren_capelli_{nome}.png")
        bpy.ops.render.render(write_still=True)


main()
