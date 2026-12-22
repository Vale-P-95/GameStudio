"""Bastone da passeggio del leprecauno anziano: ramo di prugnolo storto, costruito in Blender senza crediti.

Un tubo lungo una curva, con nodi e spine mozze nel raggio, pomo di radice, impugnatura fasciata di cuoio e puntale d'ottone.
Colore, ruvidità, metallo e rilievo sono dipinti sulla stessa mappa del tubo. Origine al centro dell'impugnatura, asse Z in alto.

Uso: blender -b --python-exit-code 1 --python 03_bastone.py -- uscita.glb [anelli=150] [lati=20] [lato_texture=2048]
"""
import os
import sys

import bpy
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter

arg = sys.argv[sys.argv.index("--") + 1:]
OUT = arg[0]
ANELLI, LATI, TX = (int(a) for a in (arg[1:4] + ["150", "20", "2048"][len(arg) - 1:]))
ALTO = 0.66                                                          # metri
caso = np.random.default_rng(5)

# asse: storto, con la testa piegata in avanti
nodi_z = np.array([0, .12, .27, .42, .55, .66, .75, .85, .93, 1.0])
asse_x = np.array([0, .010, -.012, .010, .020, .004, -.006, .004, .010, .004]) * 1.1
asse_y = np.array([0, .004, .012, -.004, -.012, .002, .006, 0, -.018, -.036]) * 1.1
fx, fy = CubicSpline(nodi_z, asse_x), CubicSpline(nodi_z, asse_y)
# raggio lungo il bastone (metri): puntale, fusto, fascia, pomo
raggio = CubicSpline([0, .05, .3, .6, .68, .80, .88, .93, .97, 1.0], [.0075, .0078, .0092, .0105, .0112, .0112, .0125, .0205, .0235, .0225])
NODI = [(.13, 1.0, .0045), (.21, 4.1, .0050), (.31, 2.4, .0055), (.38, 5.6, .0050), (.47, .4, .0055), (.55, 3.3, .0050), (.61, 1.9, .0040), (.905, 5.2, .0045), (.945, 2.2, .0050), (.95, .2, .0040)]
FASCIA, PUNTALE = (.69, .86), .055


def passo(v, a, b):
    k = np.clip((v - a) / (b - a), 0, 1)
    return k * k * (3 - 2 * k)


def fuori(u, th):
    """Raggio e maschere in un punto della superficie (u lungo l'asse 0-1, th angolo)."""
    r = raggio(u)
    nodo = np.zeros_like(u)
    for zu, zt, alto in NODI:
        d = np.abs((th - zt + np.pi) % (2 * np.pi) - np.pi)
        g = np.exp(-(((u - zu) * ALTO / .0065) ** 2 + (d / .42) ** 2))
        r = r + alto * g
        nodo = np.maximum(nodo, g)
    fascia = passo(u, FASCIA[0], FASCIA[0] + .004) * (1 - passo(u, FASCIA[1] - .004, FASCIA[1]))
    giri = (u - FASCIA[0]) / (FASCIA[1] - FASCIA[0]) * 9 + th / (2 * np.pi)
    bordo = np.abs(giri % 1 - .5) * 2                                # 1 sul bordo tra due giri di cuoio
    r = r + fascia * (.0016 - .0011 * passo(bordo, .72, 1))
    punta = 1 - passo(u, PUNTALE, PUNTALE + .003)
    r = r * (1 - punta) + (.0098 - .0022 * (1 - u / .006).clip(0) ** 2) * punta
    r = r * np.sqrt((1 - ((u - .962) / .0385).clip(0, 1) ** 2).clip(.0004))  # pomo tondo in cima
    return r, nodo, fascia, bordo, punta


u = np.linspace(0, 1, ANELLI - 8)
u = u - .010 * np.sin(2 * np.pi * u)                                  # anelli più fitti ai due capi
u = np.sort(np.concatenate([u, [.0015, .004, .008, .985, .992, .9965, .9985, .9995]]))
th = np.linspace(0, 2 * np.pi, LATI + 1)
U, T = np.meshgrid(u, th, indexing="ij")
R, *_ = fuori(U, T)
V = np.stack([fx(U) * ALTO / .66 + R * np.cos(T), fy(U) + R * np.sin(T), U * ALTO], -1)
centro = np.array([fx(.775), fy(.775), .775 * ALTO])
V -= centro
vs = V[:, :-1].reshape(-1, 3).tolist()
giu, su = len(vs), len(vs) + 1
vs += [(np.array([fx(0), fy(0), 0]) - centro).tolist(), (np.array([fx(1), fy(1), ALTO * 1.0005]) - centro).tolist()]
fs, uv = [], []
for i in range(ANELLI - 1):
    for j in range(LATI):
        k = (j + 1) % LATI
        fs.append((i * LATI + j, i * LATI + k, (i + 1) * LATI + k, (i + 1) * LATI + j))
        uv += [(j / LATI, u[i]), ((j + 1) / LATI, u[i]), ((j + 1) / LATI, u[i + 1]), (j / LATI, u[i + 1])]
for j in range(LATI):
    k = (j + 1) % LATI
    fs += [(giu, k, j), (su, (ANELLI - 1) * LATI + j, (ANELLI - 1) * LATI + k)]
    uv += [((j + .5) / LATI, .001), ((j + 1) / LATI, .003), (j / LATI, .003), ((j + .5) / LATI, .999), (j / LATI, .997), ((j + 1) / LATI, .997)]

bpy.ops.wm.read_factory_settings(use_empty=True)
me = bpy.data.meshes.new("leprecauno_anziano_bastone")
me.from_pydata(vs, [], fs)
strato = me.uv_layers.new(name="UVMap")
strato.data.foreach_set("uv", np.array(uv, np.float32).ravel())
me.polygons.foreach_set("use_smooth", [True] * len(fs))

# --- texture: larga TX/4 attorno, alta TX lungo il bastone ---
h, w = TX, TX // 4
uu, tt = np.meshgrid((np.arange(h) + .5) / h, (np.arange(w) + .5) / w * 2 * np.pi, indexing="ij")
_, nodo, fascia, bordo, punta = fuori(uu, tt)


def rumore(su_, giro):
    n = gaussian_filter(caso.normal(size=(h, w)), (su_ * TX / 2048, giro * TX / 2048), mode=("nearest", "wrap"))
    return n / n.std()


fibra, macchia, fine = rumore(70, 2.2), rumore(60, 40), rumore(3, 1.2)
hexa = lambda s: np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)]) / 255  # noqa: E731
legno = hexa("4E382A") * (1 + .16 * fibra + .10 * macchia + .04 * fine)[..., None]
solco = passo(-fibra, .9, 1.7)[..., None]
legno = legno * (1 - .45 * solco)
taglio = passo(nodo, .62, .80)[..., None]                             # spina mozzata: legno chiaro con l'orlo scuro
orlo = (passo(nodo, .40, .60) * (1 - passo(nodo, .62, .72)))[..., None]
legno = legno * (1 - taglio) + hexa("A8804E") * (1 + .06 * fine[..., None]) * taglio
legno = legno * (1 - .5 * orlo)
cuoio = hexa("6E3F28") * (1 + .07 * macchia + .05 * fine)[..., None] * (1 - .62 * passo(bordo, .78, .97))[..., None]
ottone = hexa("B98A3A") * (1 + .05 * fine + .05 * macchia)[..., None]
f, p = fascia[..., None], punta[..., None]
col = (legno * (1 - f) + cuoio * f) * (1 - p) + ottone * p
for z in (FASCIA[0], FASCIA[1], PUNTALE + .002):                      # filo scuro ai bordi, come il contorno dei modelli
    col *= (1 - .55 * np.exp(-((uu - z) / .0016) ** 2))[..., None]
alto = .35 * fibra * (1 - fascia) * (1 - punta) + 1.2 * nodo - 2.2 * passo(bordo, .72, 1) * fascia + .15 * fine
dy, dx = np.gradient(gaussian_filter(alto, 1.2 * TX / 2048, mode=("nearest", "wrap")))
n = np.stack([-dx * 2.2, -dy * 2.2, np.ones_like(dx)], -1)
n = n / np.linalg.norm(n, axis=-1, keepdims=True) * .5 + .5
ruvido = .86 * (1 - fascia) + .62 * fascia
ruvido = ruvido * (1 - punta) + .42 * punta
orm = np.stack([np.ones_like(ruvido), ruvido, punta * .9], -1)

mat = bpy.data.materials.new("M_LeprecaunoAnziano_Bastone")
mat.use_nodes = True
nt = mat.node_tree
b = nt.nodes["Principled BSDF"]


def immagine(nome, a, dati):
    im = bpy.data.images.new(nome, w, h)
    im.colorspace_settings.name = "Non-Color" if dati else "sRGB"
    im.pixels.foreach_set(np.dstack([a.clip(0, 1), np.ones((h, w))]).astype(np.float32).ravel())
    im.pack()
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = im
    return t.outputs["Color"]


nt.links.new(immagine("T_LeprecaunoAnziano_Bastone_BC", col, False), b.inputs["Base Color"])
s = nt.nodes.new("ShaderNodeSeparateColor")
nt.links.new(immagine("T_LeprecaunoAnziano_Bastone_ORM", orm, True), s.inputs[0])
nt.links.new(s.outputs["Green"], b.inputs["Roughness"])
nt.links.new(s.outputs["Blue"], b.inputs["Metallic"])
m = nt.nodes.new("ShaderNodeNormalMap")
nt.links.new(immagine("T_LeprecaunoAnziano_Bastone_N", n, True), m.inputs["Color"])
nt.links.new(m.outputs["Normal"], b.inputs["Normal"])
me.materials.append(mat)
o = bpy.data.objects.new(me.name, me)
bpy.context.scene.collection.objects.link(o)
bpy.ops.export_scene.gltf(filepath=os.path.abspath(OUT), export_format="GLB", export_yup=True, export_tangents=True)
print("RESULT triangoli", sum(len(q) - 2 for q in fs), "alto", ALTO)
