"""Angolo campione dei bordi vissuti: muro con copertina, spigolo di casa, scala e bordo della banchina.

    python3 campione.py FUORI [--pezzi cartella con pezzi_veri.py e le texture] [--campioni 96]

Fa tre versioni identiche nella disposizione (`oggi`, `schegge`, `fitte`), le misura e le rende.
Serve `bpy` 5.3. I pezzi sono quelli del porto (PR 889): finché non sono su main si passano con --pezzi.
"""

import argparse
import json
import math
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

QUI = Path(__file__).resolve().parent
RADICE = QUI.parents[2]

ap = argparse.ArgumentParser()
ap.add_argument("fuori")
ap.add_argument("--pezzi")
ap.add_argument("--campioni", type=int, default=96)
arg = ap.parse_args()
PEZZI = Path(arg.pezzi) if arg.pezzi else RADICE / "tools/blender/narrows_porto"
TEXTURE = Path(arg.pezzi) if arg.pezzi else RADICE / "assets/art/environments/narrows_porto"
FUORI = Path(arg.fuori)
FUORI.mkdir(parents=True, exist_ok=True)
sys.path[:0] = [str(QUI), str(PEZZI)]

import pezzi_veri as P  # noqa: E402
from rompi import consuma_gradino, scheggia  # noqa: E402

BLOCCO = P.blocco
MODO = "oggi"
ZONA = "muro"
CASO = None

# spigoli in vista di una pietra di muro (faccia a y = 0): i quattro attorno alla faccia
FACCIA = [(0, (0, 0)), (0, (0, 1)), (2, (0, 0)), (2, (1, 0))]


def motivo(zona, w):
    """Quanto e dove si rompe una pietra: il danno c'è solo dove qualcosa lo provoca."""
    x, y, z = w
    if zona == "spigolo":  # carri, botti e carichi urtano fra il ginocchio e il petto
        return 1.0 if 0.25 < z < 1.35 else 0.35 if z < 2.0 else 0.1
    if zona == "banchina":  # barche, cime e casse sul ciglio
        return 1.0
    if zona == "gradino":
        return 0.6
    if zona == "selciato":
        return 0.45 if y < -1.6 else 0.12
    return 0.35 if z < 0.6 else 0.14 if z < 1.6 else 0.04  # muro: quasi intatto in alto


def blocco(can, materiale, misure, posa, tondo=0.02, passo=0.16, *altri, **kw):
    if MODO != "oggi" and materiale in ("pietra", "lastra") and ZONA != "liscio":
        porta = posa if callable(posa) else (lambda p, o=np.asarray(posa, float): p + o)
        m = np.asarray(misure, float)
        w = porta(m[None] / 2)[0]
        forza = motivo(ZONA, w)
        spigoli = {"muro": FACCIA, "selciato": [(0, (0, 1)), (0, (1, 1)), (1, (1, 0)), (1, (1, 1))],
                   "gradino": [(0, (0, 1))], "banchina": [(0, (0, 1)), (1, (1, 0)), (1, (1, 1)), (2, (0, 0))]}.get(ZONA)
        seme = int(abs(w @ (7919.0, 104729.0, 1299709.0))) % (1 << 32)
        caso = np.random.default_rng(seme)
        rompe = caso.random() < min(1.0, forza * 1.5)
        if rompe:
            if MODO == "fitte":
                passo = min(passo, 0.055)
            prima = porta
            fonda = 0.095 if ZONA in ("spigolo", "banchina") else 0.065
            davanti = {"muro": ((1, 0), (2, 0)), "spigolo": ((1, 0), (0, 0)), "banchina": ((1, 0), (2, 0)),
                       "gradino": ((1, 0), (2, 0)), "selciato": ((2, 0), (1, 0))}[ZONA]
            entrato = []

            def posa(p, prima=prima, m=m):
                q = scheggia(p, m, np.random.default_rng(seme + 1), forza, spigoli, fonda, davanti=davanti)
                entrato.append(np.linalg.norm(q - p, axis=1))
                return prima(q)

            aggiungi = can.aggiungi

            def scurisci(mat, punti, facce, uv, colore, liscio=True):
                # la rottura tiene lo sporco: un filo più scura si legge anche da lontano
                ombra = 1 - 0.22 * np.clip(entrato[-1] / 0.03, 0, 1)
                aggiungi(mat, punti, facce, uv, np.asarray(colore) * ombra[:, None], liscio)

            can.aggiungi = scurisci
            try:
                BLOCCO(can, materiale, misure, posa, tondo, passo, *altri, **kw)
            finally:
                can.aggiungi = aggiungi
            return
    BLOCCO(can, materiale, misure, posa, tondo, passo, *altri, **kw)


P.blocco = blocco


def scena():
    global ZONA
    can = P.Cantiere(7)
    # selciato e bordo della banchina
    ZONA = "selciato"
    P.lastricato(can, 0.0, 6.0, -1.95, 0.62, 0.0)
    ZONA = "banchina"
    x = 0.0
    while x < 5.99:
        w = min(can.a_caso(0.55, 0.95), 6.0 - x)
        P.blocco(can, "pietra", (w - 0.012, 0.42, 0.22), (x, -2.37, -0.18), 0.035, 0.14, 0.006, 0.012, P.tinta_pietra(can, 0.95), dentro=0.3)
        x += w
    ZONA = "muro"
    P.muro(can, 6.0, 0.9, lambda p: p + (0, -2.3, -1.08), sporco=0.2)
    # muro di fondo con copertina
    P.muro(can, 3.15, 2.0, lambda p: p + (0, 0.45, 0))
    ZONA = "muro"
    x = -0.05
    while x < 2.99:
        w = min(can.a_caso(0.45, 0.75), 3.0 - x)
        P.blocco(can, "pietra", (w - 0.012, 0.32, 0.13), (x, 0.38, 2.0), 0.03, 0.14, 0.006, 0.012, P.tinta_pietra(can, 1.02), dentro=0.25)
        x += w
    # casa che sporge: fronte, fianco e conci d'angolo alternati
    P.muro(can, 1.15, 2.72, lambda p: p + (3.25, -0.25, 0))
    P.muro(can, 0.70, 2.72, lambda p: np.stack([3.0 + p[:, 1], 0.45 - p[:, 0], p[:, 2]], 1))
    ZONA = "spigolo"
    z, i = 0.0, 0
    while z < 2.7:
        h = can.a_caso(0.25, 0.34)
        a, b = (0.52, 0.30) if i % 2 == 0 else (0.30, 0.50)
        P.blocco(can, "pietra", (a, b, h - 0.012), (2.975, -0.285, z), 0.028, 0.14, 0.005, 0.01, P.tinta_pietra(can, 1.05), dentro=0.3)
        z, i = z + h, i + 1
    # scala
    for n in range(6):
        x = 4.55
        y0, z0 = -1.45 + n * 0.30, n * 0.17
        while x < 5.89:
            w = min(can.a_caso(0.5, 0.8), 5.9 - x)
            if 5.9 - x - w < 0.3:
                w = 5.9 - x
            ZONA = "gradino"
            misure = (w - 0.01, 0.36, 0.17)

            def posa(p, x=x, y0=y0, z0=z0, misure=misure):
                if MODO != "oggi":
                    p = consuma_gradino(p, misure, 5.22, x)
                return p + (x, y0, z0)

            P.blocco(can, "pietra", misure, posa, 0.025, 0.1, 0.004, 0.008, P.tinta_pietra(can, 0.98), dentro=0.25)
            x += w
        ZONA = "liscio"
        if n:
            P.blocco(can, "pietra", (1.33, 0.3, z0), (4.56, y0 + 0.06, 0.0), 0.02, 0.5, 0.003, 0.004, (0.55, 0.52, 0.47))
    ZONA = "muro"
    P.muro(can, 1.6, 2.0, lambda p: p + (4.4, 0.55, 0))
    return can.finisci("campione")


def materiale(nome):
    m = bpy.data.materials[nome]
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    bsdf = n["Principled BSDF"]

    def tex(tipo, colore=False):
        t = n.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(str(TEXTURE / f"{nome}_{tipo}.webp"), check_existing=True)
        t.image.colorspace_settings.name = "sRGB" if colore else "Non-Color"
        return t

    tinta = n.new("ShaderNodeAttribute")
    tinta.attribute_name = "Color"
    per = n.new("ShaderNodeMixRGB")
    per.blend_type, per.inputs[0].default_value = "MULTIPLY", 1.0
    l.new(tex("colore", True).outputs[0], per.inputs[1])
    l.new(tinta.outputs["Color"], per.inputs[2])
    l.new(per.outputs[0], bsdf.inputs["Base Color"])
    sep = n.new("ShaderNodeSeparateColor")
    l.new(tex("orm").outputs[0], sep.inputs[0])
    l.new(sep.outputs[1], bsdf.inputs["Roughness"])
    nm = n.new("ShaderNodeNormalMap")
    l.new(tex("normali").outputs[0], nm.inputs["Color"])
    l.new(nm.outputs[0], bsdf.inputs["Normal"])


def luci():
    s = bpy.context.scene
    sole = bpy.data.lights.new("sole", "SUN")
    sole.energy, sole.color, sole.angle = 4.2, (1.0, 0.90, 0.76), math.radians(1.5)
    o = bpy.data.objects.new("sole", sole)
    o.rotation_euler = (math.radians(52), 0, math.radians(-48))
    s.collection.objects.link(o)
    mondo = bpy.data.worlds.new("cielo")
    mondo.use_nodes = True
    sf = mondo.node_tree.nodes["Background"]
    sf.inputs[0].default_value, sf.inputs[1].default_value = (0.42, 0.55, 0.75, 1), 0.75
    s.world = mondo
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    s.collection.objects.link(cam)
    s.camera = cam
    s.render.engine = "CYCLES"
    s.cycles.samples, s.cycles.use_denoising = arg.campioni, True
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = "AgX - Medium High Contrast"
    s.render.image_settings.file_format = "PNG"
    return cam


VISTE = {"insieme": ((0.2, -6.4, 2.6), (3.2, -0.4, 0.75), 35, (1600, 1000)),
         "spigolo": ((1.45, -2.45, 1.35), (3.15, -0.2, 0.75), 45, (900, 900)),
         "scala": ((3.75, -2.75, 1.55), (5.15, -0.75, 0.35), 45, (900, 900))}

misure = {}
for MODO in ("oggi", "schegge", "fitte"):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    t = time.time()
    o = scena()
    fatto = time.time() - t
    o.data.calc_loop_triangles()
    misure[MODO] = {"triangoli": len(o.data.loop_triangles), "vertici": len(o.data.vertices), "secondi": round(fatto, 2)}
    for m in o.data.materials:
        materiale(m.name)
    cam = luci()
    for nome, (da, a, focale, (lx, ly)) in VISTE.items():
        cam.location, cam.data.lens = da, focale
        cam.rotation_euler = (Vector(a) - Vector(da)).to_track_quat("-Z", "Y").to_euler()
        s = bpy.context.scene
        s.render.resolution_x, s.render.resolution_y = lx, ly
        s.render.filepath = str(FUORI / f"{MODO}_{nome}.png")
        bpy.ops.render.render(write_still=True)
    print(MODO, misure[MODO], flush=True)
(FUORI / "misure.json").write_text(json.dumps(misure, indent=1))
