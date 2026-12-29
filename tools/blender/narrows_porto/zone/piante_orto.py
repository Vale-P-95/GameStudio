"""Le quattro piante curative degli orti di The Narrows, una sagoma e un colore ciascuna, leggibili da lontano.

    python3 piante_orto.py CARTELLA_USCITA

Scrive gather_orto_{herbs,tidewort,limpetwort,holly}.glb. Foglie modellate (niente ritagli in trasparenza), colore per vertice
moltiplicato per una texture di venature. La radice sta nell'origine, il cielo in alto (z). La limpetwort nasce da una fessura:
il muro e' dietro (y positivo), in Godot esce verso +Z.
"""
import math
import sys
import tempfile
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

SU = Vector((0, 0, 1))


def venature(lato=1024):
    """Una foglia in chiaro, da moltiplicare per il colore: costa centrale, nervi obliqui, grana. u di traverso, v dalla base alla punta."""
    r = np.random.default_rng(5)
    u, v = np.meshgrid(np.linspace(-1, 1, lato), np.linspace(0, 1, lato))
    grana = np.zeros_like(u)
    for passo, peso in ((64, 0.5), (16, 0.3), (4, 0.2)):
        g = r.random((lato // passo + 2, lato // passo + 2))
        i = np.linspace(0, lato / passo, lato)
        a, f = i.astype(int), i % 1
        riga = g[a] * (1 - f[:, None]) + g[a + 1] * f[:, None]
        grana += peso * (riga[:, a] * (1 - f) + riga[:, a + 1] * f)
    fase = (v - np.abs(u) * 0.55) * 9
    nervi = np.exp(-(((fase % 1) - 0.5) / 0.07) ** 2) * (1 - np.abs(u))
    costa = np.exp(-(u / (0.07 * (1.1 - v))) ** 2)
    c = 0.80 + 0.22 * (grana - 0.5) + 0.13 * nervi + 0.18 * costa - 0.14 * np.abs(u) ** 6
    img = bpy.data.images.new("venature_orto", lato, lato)
    img.pixels = np.dstack([c, c, c, np.ones_like(c)]).clip(0, 1).astype(np.float32).ravel()
    img.filepath_raw = str(Path(tempfile.gettempdir()) / "venature_orto.png")
    img.file_format = "PNG"
    img.save()
    img.pack()
    return img


class Cespo:
    def __init__(self, seme):
        self.r = np.random.default_rng(seme)
        self.punti, self.facce, self.uv, self.col = [], [], [], []

    def griglia(self, P, uv, col):
        """P: (n, m, 3). Aggiunge la striscia di quadrilateri."""
        n, m = P.shape[:2]
        base = len(self.punti)
        self.punti += [tuple(p) for p in P.reshape(-1, 3)]
        self.uv += [tuple(q) for q in uv.reshape(-1, 2)]
        self.col += [tuple(c) for c in col.reshape(-1, 3)]
        for i in range(n - 1):
            for j in range(m - 1):
                a = base + i * m + j
                self.facce.append((a, a + m, a + m + 1, a + 1))

    def foglia(self, p, dire, lungo, largo, colore, punta=None, piega=0.5, conca=0.25, spessore=0.0, spine=0, ruota=0.0, maglia=(11, 5)):
        """Una lamina dalla base `p` verso `dire`, che si piega in giu' di `piega` e si chiude a doccia di `conca`."""
        n, m = maglia
        d = Vector(dire).normalized()
        lato = d.cross(SU)
        lato = Vector((1, 0, 0)) if lato.length < 1e-4 else lato.normalized()
        su = lato.cross(d).normalized()
        if ruota:
            lato, su = lato * math.cos(ruota) + su * math.sin(ruota), su * math.cos(ruota) - lato * math.sin(ruota)
        P, uv, col = np.zeros((n, m, 3)), np.zeros((n, m, 2)), np.zeros((n, m, 3))
        q = Vector(p)
        for i in range(n):
            t = i / (n - 1)
            w = largo * (math.sin(math.pi * min(t * 0.92 + 0.04, 1)) ** 0.8) * (1 - 0.25 * t)
            if i == n - 1:
                w = largo * 0.04
            if spine and i % 2 and i < n - 1:
                w *= 1.75
            for j in range(m):
                s = j / (m - 1) * 2 - 1
                orlo = w * 0.5 * s
                P[i, j] = q + lato * orlo + su * (conca * abs(orlo) + 0.003 * math.sin(t * 17 + s * 3) * abs(s))
                uv[i, j] = (s * 0.5 + 0.5, t)
                c = Vector(colore).lerp(Vector(punta or colore), t ** 1.5) * (0.90 + 0.2 * self.r.random())
                col[i, j] = c
            d = (d - SU * piega / (n - 1) * 2 * t).normalized()
            su = lato.cross(d).normalized()
            q += d * (lungo / (n - 1))
        self.griglia(P, uv, col)
        if spessore:  # la foglia carnosa ha anche il sotto, staccato al centro e unito agli orli
            gonfio = np.sin(np.linspace(0, math.pi, n))[:, None] * np.sin(np.linspace(0, math.pi, m))[None, :]
            self.griglia((P - np.array(su) * (spessore * gonfio)[..., None])[:, ::-1], uv, col * 0.82)

    def stelo(self, punti, raggio, colore, lati=6):
        punti = [Vector(p) for p in punti]
        P = np.zeros((len(punti), lati + 1, 3))
        for i, p in enumerate(punti):
            d = (punti[min(i + 1, len(punti) - 1)] - punti[max(i - 1, 0)]).normalized()
            a = d.orthogonal().normalized()
            b = d.cross(a)
            rr = raggio * (1 - 0.55 * i / max(len(punti) - 1, 1))
            for j in range(lati + 1):
                g = j / lati * math.tau
                P[i, j] = p + (a * math.cos(g) + b * math.sin(g)) * rr
        uv = np.zeros((len(punti), lati + 1, 2)) + (0.3, 0.5)
        self.griglia(P, uv, np.zeros_like(P) + colore)

    def palla(self, c, raggi, colore, giri=8):
        u, v = np.meshgrid(np.linspace(0, math.tau, giri + 1), np.linspace(0.01, math.pi - 0.01, giri), indexing="ij")
        P = np.stack([c[0] + raggi[0] * np.cos(u) * np.sin(v), c[1] + raggi[1] * np.sin(u) * np.sin(v), c[2] + raggi[2] * np.cos(v)], -1)
        grana = 0.82 + 0.36 * self.r.random(P.shape[:2])
        self.griglia(P, np.zeros((*P.shape[:2], 2)) + (0.3, 0.5), np.array(colore) * grana[..., None])

    def caso(self, a, b):
        return float(self.r.uniform(a, b))

    def salva(self, nome, cartella, img):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        me = bpy.data.meshes.new(nome)
        me.from_pydata(self.punti, [], self.facce)
        uv = me.uv_layers.new(name="UVMap")
        col = me.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
        cicli = np.zeros(len(me.loops), int)
        me.loops.foreach_get("vertex_index", cicli)
        uv.data.foreach_set("uv", np.array(self.uv)[cicli].astype(np.float32).ravel())
        rgba = np.c_[np.array(self.col)[cicli], np.ones(len(cicli))]
        col.data.foreach_set("color", rgba.astype(np.float32).ravel())
        for p in me.polygons:
            p.use_smooth = True
        mat = bpy.data.materials.new(f"foglia_{nome}")
        mat.use_nodes = True
        mat.use_backface_culling = False
        nodi, fili = mat.node_tree.nodes, mat.node_tree.links
        bsdf = nodi["Principled BSDF"]
        bsdf.inputs["Roughness"].default_value = 0.62
        tex = nodi.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(img)
        per = nodi.new("ShaderNodeMix")
        per.data_type, per.blend_type = "RGBA", "MULTIPLY"
        per.inputs["Factor"].default_value = 1.0
        vc = nodi.new("ShaderNodeVertexColor")
        vc.layer_name = "Color"
        fili.new(tex.outputs["Color"], per.inputs["A"])
        fili.new(vc.outputs["Color"], per.inputs["B"])
        fili.new(per.outputs["Result"], bsdf.inputs["Base Color"])
        me.materials.append(mat)
        o = bpy.data.objects.new(nome, me)
        bpy.context.collection.objects.link(o)
        bpy.ops.export_scene.gltf(filepath=str(cartella / f"{nome}.glb"), export_format="GLB", export_yup=True, export_vertex_color="ACTIVE", export_tangents=False)
        print(nome, sum(len(p.vertices) - 2 for p in me.polygons), "triangoli")


def verso(a, su):
    return (math.cos(a), math.sin(a), su)


def herbs():
    """Piantaggine da taglio: tre rosette di foglie larghe e verde chiaro, spighe alte color crema."""
    C = Cespo(11)
    for cx, cy, k in ((0, 0, 1.0), (0.17, 0.09, 0.75), (-0.15, 0.11, 0.8)):
        for i in range(14):
            a, t = i * 2.4 + cx * 20, i / 13
            C.foglia((cx, cy, 0.01 + 0.02 * t), verso(a, 0.35 + 1.5 * t), C.caso(0.15, 0.21) * k * (1 - 0.3 * t), 0.085 * k, (0.13, 0.27, 0.055), (0.27, 0.43, 0.09), piega=0.75, conca=0.35)
        for i in range(int(4 * k)):
            a, h = C.caso(0, 6.28), C.caso(0.27, 0.40) * k
            fuori = C.caso(0.02, 0.09)
            cima = Vector((cx + math.cos(a) * fuori, cy + math.sin(a) * fuori, h))
            C.stelo([(cx, cy, 0.02), (cx + math.cos(a) * fuori * 0.35, cy + math.sin(a) * fuori * 0.35, h * 0.55), cima], 0.005, (0.20, 0.30, 0.08))
            for j in range(26):
                z, g = j / 26 * 0.085, j * 2.4
                raggio = 0.011 * (1 - j / 34)
                C.palla(cima + Vector((math.cos(g) * raggio, math.sin(g) * raggio, z)), (0.0065,) * 3, (0.88, 0.80, 0.52), giri=4)
    return C


def tidewort():
    """Foglie carnose color argento, a cespo aperto, e capolini rosso vivo su steli corti."""
    C = Cespo(23)
    for i in range(34):
        a, t = i * 2.4, i / 33
        C.foglia((math.cos(a) * 0.03 * (1 - t), math.sin(a) * 0.03 * (1 - t), 0.02 + 0.09 * t), verso(a, 0.15 + 1.9 * t), C.caso(0.15, 0.23) * (1 - 0.35 * t), 0.065,
                 (0.27, 0.37, 0.40), (0.62, 0.72, 0.74), piega=0.45, conca=0.55, spessore=0.010)
    for i in range(7):
        a, fuori, h = i * 0.9 + C.caso(-0.2, 0.2), C.caso(0.03, 0.15), C.caso(0.24, 0.33)
        cima = Vector((math.cos(a) * fuori, math.sin(a) * fuori, h))
        C.stelo([(0, 0, 0.05), (cima.x * 0.5, cima.y * 0.5, h * 0.7), cima], 0.006, (0.30, 0.20, 0.18))
        for j in range(34):
            g, q = j * 2.4, j / 34
            d = Vector((math.cos(g) * math.sqrt(q) * 0.042, math.sin(g) * math.sqrt(q) * 0.042, 0.022 * (1 - q)))
            C.palla(cima + d, (0.010, 0.010, 0.009), (0.72, 0.035, 0.03), giri=5)
    return C


def limpetwort():
    """Un cuscino piatto aggrappato al muro: rosette di foglioline tonde giallo arancio e stelline gialle, con due ricadute."""
    C = Cespo(37)
    posti = []
    for i in range(80):
        x, z = C.r.normal(0, 0.11), C.r.normal(0, 0.075)
        if (x / 0.25) ** 2 + (z / 0.17) ** 2 < 1:
            posti.append(Vector((x, -0.015 - 0.07 * (1 - (x / 0.25) ** 2 - (z / 0.17) ** 2), z)))
    for ricade in (-0.09, 0.07):
        for j in range(9):
            posti.append(Vector((ricade + C.caso(-0.02, 0.02) + j * 0.004, -0.04 - C.caso(0, 0.02), -0.12 - j * 0.028)))
    for k, p in enumerate(posti):
        caldo = C.caso(0, 1)
        for i in range(7):
            a, t = i * 2.4 + k, i / 6
            d = (math.cos(a), -0.5 - t * 1.3, math.sin(a))
            C.foglia(p, d, 0.040 * (1 - 0.3 * t), 0.028, (0.42, 0.30, 0.01), (0.95, 0.30 + 0.25 * caldo, 0.0), piega=0.1, conca=0.6, spessore=0.004, maglia=(4, 3))
        if k % 6 == 0:
            f = p + Vector((0, -0.045, 0.012))
            for i in range(5):
                a = i * math.tau / 5 + k
                C.foglia(f, (math.cos(a), -0.35, math.sin(a)), 0.022, 0.011, (1.0, 0.72, 0.02), piega=0.0, conca=0.2, maglia=(4, 3))
    return C


def holly():
    """Steli rigidi blu acciaio, foglie spinose a stella e capolini tondi pieni di spine."""
    C = Cespo(51)
    blu, chiaro = (0.075, 0.17, 0.33), (0.30, 0.48, 0.66)
    for i in range(12):
        a = i * 2.4
        C.foglia((0, 0, 0.02), verso(a, C.caso(0.2, 0.8)), C.caso(0.15, 0.21), 0.075, blu, chiaro, piega=0.5, conca=0.3, spine=1)
    for i in range(7):
        a, fuori, h = i * 2.4 + 0.5, 0.03 + 0.022 * i, C.caso(0.34, 0.52) - 0.016 * i
        cima = Vector((math.cos(a) * fuori, math.sin(a) * fuori, h))
        mezzo = cima * 0.5 + Vector((0, 0, h * 0.08))
        C.stelo([(0, 0, 0.01), mezzo, cima], 0.008, (0.11, 0.21, 0.36))
        for j in range(3):
            g = a + j * 2.1
            C.foglia(cima - Vector((0, 0, 0.022)), verso(g, 0.15), C.caso(0.065, 0.09), 0.024, blu, chiaro, piega=0.2, conca=0.1, spine=1)
            C.foglia(mezzo, verso(g + 1, 0.5), 0.08, 0.035, blu, chiaro, piega=0.6, spine=1)
        C.palla(cima + Vector((0, 0, 0.014)), (0.028, 0.028, 0.032), (0.14, 0.14, 0.46))
        for j in range(44):
            z = 1 - 1.6 * (j + 0.5) / 44
            q, g = math.sqrt(max(1 - z * z, 0)), j * 2.39996
            n = Vector((q * math.cos(g), q * math.sin(g), z))
            C.foglia(cima + Vector((0, 0, 0.014)) + n * 0.024, n, 0.024, 0.006, (0.14, 0.20, 0.52), (0.55, 0.68, 0.92), piega=0.0, conca=0.6, maglia=(3, 3))
    return C


if __name__ == "__main__":
    cartella = Path(sys.argv[1]).resolve()
    venature()
    img = str(Path(tempfile.gettempdir()) / "venature_orto.png")
    for nome, fai in (("herbs", herbs), ("tidewort", tidewort), ("limpetwort", limpetwort), ("holly", holly)):
        fai().salva(f"gather_orto_{nome}", cartella, img)
