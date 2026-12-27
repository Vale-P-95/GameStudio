"""Spada a foglia di Wren e fodero, dalla tavola approvata 4-spada.png: versione ad alto dettaglio.

    python tools/blender/wren/spada.py CARTELLA_DI_USCITA

Assi: lama verso +z, filo lungo x, spessore lungo y. L'origine sta sotto la guardia.
I profili sono misurati sulla tavola (95 cm in tutto). Gli spessori vengono dal peso scelto, 1,2-1,4 kg:
quelli disegnati nella vista di taglio (lama da 14 mm) peserebbero il doppio.
Ogni pezzo nasce da una funzione con il parametro `fitto`: vero per la versione alta, falso per quella di
gioco, cosi' le due sagome coincidono. La versione di gioco, le mappe e i GLB li fa spada_gioco.py.
"""
import math
import os
import sys

import bpy  # va prima di bmesh e mathutils, quando bpy e' un modulo python
import bmesh
import numpy as np
from mathutils import Matrix, Vector, noise

K = .95 / 1091  # metri per pixel sulla tavola ridotta a 1900 px
X0 = 690        # colonna dove finisce il manico
# colonna, semilarghezza in pixel: tallone piatto, spigolo a 779, vita, foglia, punta
LAMA = [(708, 36), (740, 36.2), (778, 36.4), (780, 36), (793, 32.2), (809, 28.9), (825, 26.8), (841, 25.6), (860, 24.9), (890, 24.7), (940, 24.6), (985, 25.2),
        (1036, 27.6), (1072, 31), (1109, 35), (1146, 38.4), (1183, 42), (1220, 44.7), (1257, 46.1), (1285, 46.2), (1312, 45.2), (1349, 41.7), (1386, 35.8),
        (1423, 27.4), (1460, 16), (1480, 8.6), (1498, .5)]
# colonna, larghezza dello smusso dal filo in pixel: parte dallo spigolo e raggiunge la costola a 860
SMUSSO = [(708, .9), (778, .9), (782, 3.2), (788, 6.5), (795, 9.6), (809, 14.6), (825, 19), (841, 22.4), (860, 24.7), (880, 60), (1498, 60)]
# colonna, mezza costola in metri
COSTOLA = [(708, .0021), (860, .0023), (1000, .0024), (1200, .0024), (1330, .0023), (1420, .0019), (1480, .0011), (1498, .0003)]
FILO = .0042    # larghezza della fascia affilata
POMO = [(407, 6.2), (408, 8.2), (410.5, 9.8), (414, 13.2), (419, 18.2), (425, 24.2), (430, 28.8), (434, 30.8), (438, 29.7), (443, 26.0), (451, 21.2), (459, 18.9), (467, 17.9), (470, 17.5), (471, 16.6), (471.2, 14)]
MANICO = [(465, 13.4), (471, 14.6), (474, 15.8), (480, 16.2), (560, 17.8), (632, 19.3), (672, 20.4), (690, 21.8), (705, 22)]
PIATTO_MANICO = .74   # spessore / larghezza del manico: raggio medio 1,45 cm sotto la mano
GIRI, CORDA = 10, .00155
# fodero: quota 0-1, semilarghezza, semispessore
FODERO = [(0, .0396, .0086), (.12, .0383, .0084), (.27, .0379, .0083), (.42, .0415, .0085), (.55, .0463, .0086), (.62, .0467, .0085),
          (.694, .0439, .0082), (.80, .0352, .0076), (.888, .0236, .0068), (.958, .0140, .0058), (1, .0116, .0054)]
F0, FL = .0465, .700  # inizio e lunghezza del fodero
BOCCA_X, BOCCA_Y = .0408, .0050  # luce della bocca: ci passa anche la foglia
PASSANTI = (.105, .285)


def z(px):
    return (px - X0) * K


def interp(t, tab, col=1):
    """Interpolazione cubica dolce fra i punti misurati."""
    x = np.array([r[0] for r in tab], float)
    y = np.array([r[col] for r in tab], float)
    d = np.diff(y) / np.diff(x)
    m = np.r_[d[0], np.where(d[:-1] * d[1:] > 0, 2 * d[:-1] * d[1:] / np.where(d[:-1] + d[1:] == 0, 1, d[:-1] + d[1:]), 0), d[-1]]
    i = int(np.clip(np.searchsorted(x, t) - 1, 0, len(x) - 2))
    h = x[i + 1] - x[i]
    s = min(max((t - x[i]) / h, 0), 1)
    return (2 * s**3 - 3 * s**2 + 1) * y[i] + (s**3 - 2 * s**2 + s) * h * m[i] + (3 * s**2 - 2 * s**3) * y[i + 1] + (s**3 - s**2) * h * m[i + 1]


def liscio(t):
    t = min(max(t, 0), 1)
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- materiali
def materiale(nome, costruisci):
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n["Principled BSDF"]

    def nodo(tipo, **k):
        x = n.new(tipo)
        for a, v in k.items():
            if a in x.inputs:
                x.inputs[a].default_value = v
            else:
                setattr(x, a, v)
        return x

    def rampa(ingresso, *punti):
        r = n.new("ShaderNodeValToRGB")
        e = r.color_ramp.elements
        while len(e) < len(punti):
            e.new(.5)
        for q, (pos, c) in zip(e, punti):
            q.position = pos
            q.color = (*(c if isinstance(c, tuple) else (c, c, c)), 1)
        l.new(ingresso, r.inputs[0])
        return r.outputs[0]

    def mischia(f, a, c, modo="MIX"):
        x = n.new("ShaderNodeMix")
        x.data_type, x.blend_type = "RGBA", modo
        for s, v in ((x.inputs[0], f), (x.inputs[6], a), (x.inputs[7], c)):
            if isinstance(v, (int, float)):
                s.default_value = v
            elif isinstance(v, tuple):
                s.default_value = (*v, 1)
            else:
                l.new(v, s)
        return x.outputs[2]

    def rilievo(*altezze):
        prima = None
        for alt, dist in altezze:
            x = n.new("ShaderNodeBump")
            x.inputs["Distance"].default_value = dist
            l.new(alt, x.inputs["Height"])
            if prima:
                l.new(prima, x.inputs["Normal"])
            prima = x.outputs[0]
        l.new(prima, b.inputs["Normal"])

    def coord(scala, uscita="Object"):
        c = n.new("ShaderNodeTexCoord")
        g = n.new("ShaderNodeMapping")
        g.inputs["Scale"].default_value = scala
        l.new(c.outputs[uscita], g.inputs[0])
        return g.outputs[0]

    def rumore(v, scala, dettaglio=8, distorsione=0, rug=.6):
        x = nodo("ShaderNodeTexNoise", Scale=scala, Detail=dettaglio, Distortion=distorsione, Roughness=rug)
        l.new(v, x.inputs["Vector"])
        return x.outputs[0]

    def attributo(nome):
        return nodo("ShaderNodeAttribute", attribute_name=nome).outputs["Fac"]

    def conto(op, a, c=0.0, d=0.0):
        x = n.new("ShaderNodeMath")
        x.operation = op
        for s, v in zip(x.inputs, (a, c, d)):
            if isinstance(v, (int, float)):
                s.default_value = v
            else:
                l.new(v, s)
        return x.outputs[0]

    def linee(v, scala, sottile, dettaglio=4, distorsione=.6):
        """Linee sottili: le curve di livello di un rumore. 1 sulla linea."""
        r = rumore(v, scala, dettaglio, distorsione, .5)
        return rampa(conto("ABSOLUTE", conto("SUBTRACT", r, .5)), (0, 1.0), (sottile, 0.0))

    costruisci(dict(b=b, n=n, l=l, nodo=nodo, rampa=rampa, mischia=mischia, rilievo=rilievo, coord=coord, rumore=rumore, attributo=attributo, conto=conto, linee=linee))
    return m


def acciaio(g):
    """Acciaio saldato a strati: fibre finissime che scorrono lungo la foglia e ondeggiano, contrasto basso.
    Il tallone resta quasi liscio; il filo e' molato, chiaro e irregolare."""
    c, n, l = g["conto"], g["n"], g["l"]
    uv = n.new("ShaderNodeSeparateXYZ")
    l.new(g["coord"]((1, 1, 1), "UV"), uv.inputs[0])
    lungo = c("MINIMUM", c("MAXIMUM", c("DIVIDE", c("SUBTRACT", uv.outputs[1], .072), .06), 0.0), 1.0)
    onda = c("SUBTRACT", g["rumore"](g["coord"]((26, 15, 1), "UV"), 1.0, 3, 0, .45), .5)
    onda2 = c("SUBTRACT", g["rumore"](g["coord"]((85, 34, 1), "UV"), 1.0, 3, 0, .5), .5)
    # correnti larghe: le fibre salgono e scendono di traverso, come sulla tavola
    corrente = c("SUBTRACT", g["rumore"](g["coord"]((7, 9, 1), "UV"), 1.0, 2, 0, .4), .5)
    largo = c("ADD", uv.outputs[0], c("ADD", c("MULTIPLY", corrente, .062), c("ADD", c("MULTIPLY", onda, .015), c("MULTIPLY", onda2, .0045))))

    def fibre(fitte, corte, det=4):
        v = n.new("ShaderNodeCombineXYZ")
        l.new(c("MULTIPLY", largo, fitte), v.inputs[0])
        l.new(c("MULTIPLY", uv.outputs[1], corte), v.inputs[1])
        return g["rumore"](v.outputs[0], 1.0, det, 0, .55)
    grosse, medie, fini = fibre(230, 14, 6), fibre(900, 40, 6), fibre(2600, 95, 3)
    creste = c("MULTIPLY", g["rampa"](grosse, (.52, 0.0), (.575, 1.0), (.60, .12)), g["rampa"](medie, (.52, 0.0), (.64, 1.0)))
    creste = c("MULTIPLY", creste, lungo)
    corpo = c("ADD", c("MULTIPLY", grosse, .30), c("ADD", c("MULTIPLY", medie, .38), c("MULTIPLY", fini, .32)))
    macchie = g["rumore"](g["coord"]((1, 1, .6)), 40, 8, .5)
    pelle = g["rumore"](g["coord"]((1, 1, 1)), 240, 7, .3)
    trama = g["mischia"](g["rampa"](corpo, (.38, 0.0), (.62, 1.0)), (.080, .083, .089), (.130, .130, .134))
    liscio_ = g["mischia"](g["rampa"](pelle, (.3, 0.0), (.7, 1.0)), (.058, .060, .065), (.130, .131, .134))
    base = g["mischia"](c("ADD", .72, c("MULTIPLY", lungo, .28)), liscio_, trama)
    base = g["mischia"](c("MULTIPLY", creste, .48), base, (.31, .268, .225))
    base = g["mischia"](g["rampa"](macchie, (.58, 0.0), (.78, .40)), base, (.150, .105, .078))
    dist = c("ADD", g["attributo"]("filo"), c("MULTIPLY", c("SUBTRACT", g["rumore"](g["coord"]((1, 1, .30)), 190, 8), .5), .26))
    filo = g["rampa"](dist, (.24, 1.0), (.33, 0.0))
    molato = g["mischia"](g["rampa"](pelle, (.35, 0.0), (.65, 1.0)), (.21, .207, .205), (.40, .392, .385))
    base = g["mischia"](c("MULTIPLY", filo, .85), base, molato)
    base = g["mischia"](c("MULTIPLY", g["attributo"]("bordo"), .45), base, (.34, .335, .33))
    l.new(base, g["b"].inputs["Base Color"])
    g["b"].inputs["Metallic"].default_value = 1
    l.new(g["mischia"](filo, g["rampa"](corpo, (.35, .50), (.65, .38)), (.33, .33, .33)), g["b"].inputs["Roughness"])
    g["rilievo"]((c("MULTIPLY", grosse, lungo), .00045), (c("MULTIPLY", medie, lungo), .00014), (pelle, .00022), (c("MULTIPLY", fini, lungo), .00005))


def bronzo(g):
    """Bronzo di fusione consumato: patina bruna sulle facce, spigoli netti e lucidi dove si tocca, sporco e buchi accanto agli spigoli."""
    c = g["conto"]
    uno = g["coord"]((1, 1, 1))
    macchie, grana = g["rumore"](uno, 48, 9, .3), g["rumore"](uno, 620, 6, 0, .65)
    velo = g["rumore"](uno, 150, 9, .8, .7)
    fori = g["rumore"](uno, 480, 3, 0, .5)
    bordo = g["attributo"]("bordo")
    accanto = g["rampa"](bordo, (.02, 0.0), (.22, 1.0), (.50, 0.0))     # la fascia sottile a fianco dello spigolo
    dove = c("MAXIMUM", g["rampa"](g["rumore"](uno, 38, 3), (.46, 0.0), (.58, .8)), accanto)
    buchi = c("MULTIPLY", g["rampa"](fori, (.29, 1.0), (.34, 0.0)), dove)
    base = g["mischia"](g["rampa"](macchie, (.35, 0.0), (.68, 1.0)), (.150, .080, .037), (.300, .175, .089))
    base = g["mischia"](g["rampa"](velo, (.40, .55), (.58, 0.0)), base, (.100, .052, .024))
    base = g["mischia"](g["rampa"](grana, (.35, .35), (.58, 0.0)), base, (.105, .055, .026))
    base = g["mischia"](c("MULTIPLY", accanto, g["rampa"](velo, (.45, 0.0), (.62, .50))), base, (.070, .036, .019))
    usura = c("MULTIPLY", g["rampa"](bordo, (.45, 0.0), (.85, 1.0)), g["rampa"](g["rumore"](uno, 90, 6), (.33, .40), (.58, 1.0)))
    base = g["mischia"](c("MULTIPLY", usura, .50), base, (.60, .395, .240))
    base = g["mischia"](c("MULTIPLY", buchi, .9), base, (.030, .018, .010))
    g["l"].new(base, g["b"].inputs["Base Color"])
    g["b"].inputs["Metallic"].default_value = 1
    ruv = c("ADD", g["rampa"](macchie, (.3, .52), (.7, .38)), c("MULTIPLY", c("SUBTRACT", grana, .5), .25))
    g["l"].new(g["mischia"](usura, ruv, (.30, .30, .30)), g["b"].inputs["Roughness"])
    g["rilievo"]((macchie, .0006), (velo, .00018), (g["rampa"](fori, (.27, 0.0), (.34, 1.0)), .00022), (grana, .00010))


def cuoio(scuro, chiaro, graffi, quanti=1.0, verso=.40):
    """verso: sotto 1 le screpolature corrono lungo il pezzo, sopra 1 di traverso."""
    def fai(g):
        c = g["conto"]
        pieghe = g["rumore"](g["coord"]((1, 1, 1)), 48, 8, .8)
        grana = g["nodo"]("ShaderNodeTexVoronoi", Scale=1100.0)
        g["l"].new(g["coord"]((1, 1, 1)), grana.inputs["Vector"])
        # screpolature: linee corte, soprattutto di traverso e solo in certe zone
        crepe = g["linee"](g["coord"]((1, 1, verso)), 130, .010, 10, .7)
        rughe = g["rumore"](g["coord"]((1, 1, max(verso, .8) ** 1.4)), 230, 8, .9, .62)
        dove = g["rampa"](g["rumore"](g["coord"]((1, 1, verso)), 30, 7, 1.0, .65), (.50, 0.0), (.68, 1.0))
        crepe = c("MULTIPLY", crepe, dove)
        liso = g["rampa"](g["rumore"](g["coord"]((1, 1, verso)), 24, 10, 1.2, .74), (.50, 0.0), (.78, .42))
        base = g["mischia"](g["rampa"](pieghe, (.3, 0.0), (.75, 1.0)), scuro, chiaro)
        base = g["mischia"](c("MULTIPLY", liso, quanti), base, tuple(x * .50 for x in graffi))
        base = g["mischia"](g["rampa"](rughe, (.36, .60), (.50, 0.0)), base, tuple(x * .45 for x in scuro))
        base = g["mischia"](c("MULTIPLY", crepe, .45 * quanti), base, tuple(x * .8 for x in graffi))
        orlo = c("MULTIPLY", g["attributo"]("bordo"), g["rampa"](g["rumore"](g["coord"]((1, 1, 1)), 160, 6), (.42, 0.0), (.62, .8)))
        base = g["mischia"](orlo, base, graffi)
        g["l"].new(base, g["b"].inputs["Base Color"])
        g["l"].new(g["rampa"](pieghe, (.3, .34), (.7, .52)), g["b"].inputs["Roughness"])
        g["b"].inputs["Specular IOR Level"].default_value = .5
        g["rilievo"]((pieghe, .0011), (rughe, .00035), (crepe, .00010), (grana.outputs[0], .00008))
    return fai


def corda(g):
    """Cordino intrecciato a spina di pesce, nelle UV: u lungo il filo, v attorno."""
    c, n = g["conto"], g["n"]
    s = n.new("ShaderNodeSeparateXYZ")
    g["l"].new(g["coord"]((1, 1, 1), "UV"), s.inputs[0])
    lato = c("PINGPONG", c("MULTIPLY", s.outputs[1], 2.0), .5)
    punto = c("ABSOLUTE", c("SINE", c("MULTIPLY", c("ADD", s.outputs[0], c("MULTIPLY", lato, 2.6)), math.pi)))
    solco = c("MULTIPLY", g["rampa"](punto, (0, 0.0), (.55, 1.0)), g["rampa"](c("MINIMUM", lato, c("SUBTRACT", .5, lato)), (0, .35), (.10, 1.0)))
    base = g["mischia"](solco, (.012, .0055, .0032), (.120, .053, .027))
    base = g["mischia"](g["rampa"](g["rumore"](g["coord"]((1, 1, 1)), 150, 6), (.42, 0.0), (.66, .75)), base, (.042, .020, .012))
    g["l"].new(base, g["b"].inputs["Base Color"])
    g["b"].inputs["Roughness"].default_value = .44
    g["rilievo"]((solco, .0006))


def tinta(colore, ruvido, metallo=0.0):
    def fai(g):
        r = g["rumore"](g["coord"]((1, 1, 1)), 300, 5)
        g["l"].new(g["mischia"](g["rampa"](r, (.35, 0.0), (.65, 1.0)), tuple(x * .7 for x in colore), colore), g["b"].inputs["Base Color"])
        g["b"].inputs["Metallic"].default_value = metallo
        g["l"].new(g["rampa"](r, (.3, ruvido + .06), (.7, ruvido - .06)), g["b"].inputs["Roughness"])
    return fai


# ---------------------------------------------------------------- forme
def oggetto(nome, vert, facce, mat, attributi=None, uv=None, vivi=()):
    """Mesh liscia; `attributi` per vertice, `uv` per vertice, `vivi` coppie di vertici a spigolo vivo."""
    me = bpy.data.meshes.new(nome)
    me.from_pydata([tuple(v) for v in vert], [], facce)
    me.materials.append(mat)
    o = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(o)
    me.shade_smooth()
    for a in ("filo", "bordo"):
        at = me.attributes.new(a, "FLOAT", "POINT")
        dati = (attributi or {}).get(a)
        at.data.foreach_set("value", np.full(len(vert), 1.0 if a == "filo" else 0.0, "f") if dati is None else np.asarray(dati, "f"))
    if uv is not None:
        strato = me.uv_layers.new(name="UVMap")
        idx = np.empty(len(me.loops), "i")
        me.loops.foreach_get("vertex_index", idx)
        strato.uv.foreach_set("vector", np.asarray(uv, "f")[idx].ravel())
    if vivi:
        coppie = {(min(a, b), max(a, b)) for a, b in vivi}
        sh = me.attributes.new("sharp_edge", "BOOLEAN", "EDGE")
        for e in me.edges:
            if (min(e.vertices), max(e.vertices)) in coppie:
                sh.data[e.index].value = True
    bm = bmesh.new()
    bm.from_mesh(me)
    if bm.calc_volume(signed=True) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    return o


def tubo(anelli, tappi=True):
    """Facce che uniscono anelli con lo stesso numero di punti."""
    n = len(anelli[0])
    vert = [p for a in anelli for p in a]
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(anelli) - 1) for j in range(n)]
    if tappi:
        f += [tuple(range(n))[::-1], tuple(range((len(anelli) - 1) * n, len(anelli) * n))]
    return vert, f


def stondato(poli, r, k):
    """Poligono con gli angoli stondati: k punti per angolo. Rende punti (a, b) e quanto ogni punto e' spigolo."""
    punti, spigolo, n = [], [], len(poli)
    for i in range(n):
        p, a, b = (np.array(poli[q % n], float) for q in (i, i - 1, i + 1))
        da, db = a - p, b - p
        ra, rb = min(r, np.linalg.norm(da) * .45), min(r, np.linalg.norm(db) * .45)
        p0, p1 = p + da / np.linalg.norm(da) * ra, p + db / np.linalg.norm(db) * rb
        for t in np.linspace(0, 1, k):
            punti.append((1 - t) ** 2 * p0 + 2 * t * (1 - t) * p + t * t * p1)
            spigolo.append(math.sin(math.pi * t))
    return punti, spigolo


def mosso(v, scala, quanto, seme=0.0):
    """Irregolarita' di mano: sposta un punto con un rumore dolce."""
    return Vector(v) + noise.noise_vector(Vector(v) * scala + Vector((seme, seme * 1.7, 3.1))) * quanto


def quote_lama(fitto):
    if fitto:
        return np.r_[np.linspace(708, 778, 20), np.linspace(778.6, 870, 80), np.linspace(872, 1440, 260), np.linspace(1442, 1498, 60)]
    return np.r_[708, 745, 778, 780, 783, 788, 795, 803, 812, 824, 838, 852, 866, np.linspace(890, 1420, 38), 1434, 1448, 1460, 1471, 1481, 1490, 1498]


def sezione_lama(px, na, nb, nc):
    """Mezza faccia, dalla costola al filo: (x, y, distanza dal filo). Zone: tallone o costola, smusso, filo."""
    w = interp(px, LAMA) * K
    d = min(interp(px, SMUSSO) * K, w - min(.00025, w * .1))
    t = interp(px, COSTOLA)
    f = min(FILO, d * .45)
    e = .0017 + (.00015 - .0017) * liscio((px - 778) / 5)     # il tallone non e' affilato
    e = min(e, t * .8)
    y1 = max(e, min(.00062, t * .5) * liscio((px - 778) / 5) + e * (1 - liscio((px - 778) / 5)))
    zona = [(x, t) for x in (np.linspace(0, w - d, na + 1) if na < 3 or w - d < .006 else np.r_[0, .0008, .0016, .0030, w - d - .001, w - d])]
    for u in np.linspace(0, 1, nb + 1)[1:]:
        x = w - d + u * (d - f)
        zona.append((x, y1 + (t - y1) * (1 - u) ** 1.6))
    for u in np.linspace(0, 1, nc + 1)[1:]:
        zona.append((w - f + u * f, y1 + (e - y1) * u))
    return [(x, y, w - x) for x, y in zona]


def lama(mat, fitto=True):
    quote = quote_lama(fitto)
    na, nb, nc = (5, 14, 4) if fitto else (1, 2, 1)
    m = na + nb + nc
    anelli, filo, uv, bordo = [], [], [], []
    for px in quote:
        s = sezione_lama(px, na, nb, nc)
        w = s[-1][0]
        su = [(-x, y, q) for x, y, q in s[:0:-1]] + s
        giro = [(x, y, q) for x, y, q in su] + [(x, -y, q) for x, y, q in su[::-1]]
        anelli.append([Vector((x, y, z(px))) for x, y, _ in giro])
        q = liscio((px - 779) / 8)
        filo += [min(g / .01, 1) if q > .5 else 1 for _, _, g in giro]
        uv += [((x / w * .034) + (.5 if y < 0 else 0), z(px)) for x, y, _ in giro]
        bordo += [max((1 - q) * (abs(x) > w - .0005), q * .8 * math.exp(-(x / .0009) ** 2)) for x, _, _ in giro]
    v, f = tubo(anelli)
    vivi = []
    if fitto:   # costola, linea dello smusso, linea del filo
        lungo, n = 4 * m + 2, len(quote)
        col = [m - na, m + na, nc, 2 * m - nc]
        col += [4 * m + 1 - c for c in col] + [0, 2 * m, 2 * m + 1, 4 * m + 1]
        vivi = [(i * lungo + c, (i + 1) * lungo + c) for i in range(n - 1) for c in col]
    return oggetto("lama", v, f, mat, {"filo": filo, "bordo": bordo}, uv, vivi)


# quota 0-1 lungo il braccio: centro (z), semialtezza, semispessore, quota della faccia piatta sull'altezza
GUARDIA = [(0, .0215, .0232, .0178, .90), (.10, .0211, .0196, .0164, .82), (.22, .0207, .0150, .0148, .71), (.40, .0208, .0120, .0132, .64), (.60, .0220, .0112, .0123, .66),
           (.80, .0248, .0114, .0121, .72), (.92, .0276, .0119, .0121, .77), (1, .0294, .0118, .0119, .78)]
G_L = 98.5 * K


def sezione_guardia(u, k):
    q = max(math.sqrt(u * u + .012 ** 2) - .012, 0)
    c, h, s, fp = (interp(q, GUARDIA, i) for i in (1, 2, 3, 4))
    # la testa del braccio si chiude tonda
    fine = max((q - .925) / .075, 0)
    chiudi = math.sqrt(max(1 - fine ** 2.6 * .97, 0)) if fine else 1
    h, s = h * (chiudi * .62 + .38), s * (chiudi * .72 + .28)
    pend = math.copysign(math.atan2(interp(min(q + .02, 1), GUARDIA) - interp(max(q - .02, 0), GUARDIA), .04 * G_L), u) * liscio(q / .3)
    poli = [(-h, s * .52), (-h * fp, s), (h * fp, s), (h, s * .52), (h, -s * .52), (h * fp, -s), (-h * fp, -s), (-h, -s * .52)]
    p, sp = stondato(poli, .0022, k)
    bordo = [max(a, math.exp(-(q / .005) ** 2) * (abs(y) > s * .8), min(fine * 1.2, 1) * .45) for a, (_, y) in zip(sp, p)]
    return [Vector((u * G_L - a * math.sin(pend), y, c + a * math.cos(pend))) for a, y in p], bordo


def guardia(mat, fitto=True):
    lato = np.linspace(0, 1, 110) if fitto else np.array([0, .03, .10, .20, .32, .46, .60, .74, .84, .90, .94, .97, .988, 1])
    us = np.r_[-lato[:0:-1], lato]
    anelli, bordo = [], []
    for u in us:
        a, b = sezione_guardia(u, 7 if fitto else 2)
        anelli.append([mosso(p, 70, .00035, 1) for p in a] if fitto else a)
        bordo += b
    v, f = tubo(anelli)
    return oggetto("guardia", v, f, mat, {"bordo": bordo})


def pomo(mat, fitto=True):
    """Otto lati: dietro la cresta le facce si uniscono su uno spigolo centrale, davanti c'e' una faccia piana."""
    if fitto:
        quote = np.r_[np.linspace(407, 415, 24), np.linspace(415.4, 471.2, 130)]
    else:
        quote = np.array([407, 408, 410.5, 414, 422, 428, 431, 433, 435, 437, 440, 444, 448, 454, 461, 470, 471.2])
    anelli, bordo = [], []
    for px in quote:
        r = interp(px, POMO) * K
        a, b = r, r * (.58 + .21 * liscio((px - 443) / 24))
        kx, ky = .62, .42 + .54 * liscio((px - 430) / 14)
        poli = [(a, 0), (a * kx, b * ky), (0, b), (-a * kx, b * ky), (-a, 0), (-a * kx, -b * ky), (0, -b), (a * kx, -b * ky)]
        p, sp = stondato(poli, .0030, 6 if fitto else 2)
        mx, my = max(q[0] for q in p), max(q[1] for q in p)
        p = [(x * a / mx, y * b / my) for x, y in p]   # lo stondo non mangia la sagoma
        cresta = math.exp(-((px - 434) / 2.2) ** 2) * .9
        anelli.append([mosso((x, y, z(px)), 70, .00035, 5) if fitto else Vector((x, y, z(px))) for x, y in p])
        # lo spigolo centrale davanti svanisce dove la faccia e' piana
        ora = liscio((px - 432) / 10)
        svan = [1 - ora if i // (6 if fitto else 2) in (2, 6) else (ora if i // (6 if fitto else 2) % 2 else 1) for i in range(len(p))]
        bordo += [max(s * q * .8, cresta, .8 * (px > 469), .6 * math.exp(-((px - 410) / 1.5) ** 2)) for s, q in zip(sp, svan)]
    v, f = tubo(anelli)
    return oggetto("pomo", v, f, mat, {"bordo": bordo})


def raggio_manico(px, a):
    w = interp(px, MANICO) * K
    return Vector((math.cos(a) * w, math.sin(a) * w * PIATTO_MANICO, 0))


def manico(mat, fitto=True):
    """Striscia di cuoio avvolta: ogni giro sale su quello prima, con pieghe di traverso."""
    quote, lati = (np.linspace(465, 705, 560), 96) if fitto else (np.linspace(465, 705, 25), 20)
    anelli, bordo = [], []
    passo = 218 * K / GIRI
    for px in quote:
        giro = []
        for i in range(lati):
            a = 2 * math.pi * i / lati
            p = raggio_manico(px, a)
            if fitto:
                obl = z(px) / passo + a / (2 * math.pi) + .06 * noise.noise(Vector((math.cos(a), math.sin(a), z(px) * 40)))
                fase = obl % 1
                rialzo = .00075 * (fase ** .6 if fase < .93 else (1 - fase) / .07)
                pieghe = noise.noise(Vector((math.cos(a) * .9, math.sin(a) * .9, obl * 7))) * .00045 + noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, obl * 17))) * .00022
                giro_z = ((px - 476) / 206) * GIRI
                vicino = min(abs((giro_z - v * a / (2 * math.pi) + .5) % 1 - .5) for v in (1, -1)) * 206 * K / GIRI
                gonfio = .00125 * (1 - math.exp(-(vicino / .0030) ** 2)) * liscio((px - 472) / 6) * liscio((688 - px) / 6)
                alza = 1 + (rialzo * .7 + pieghe * 2.6 + gonfio) / p.length
                bordo.append(math.exp(-((fase - .92) / .05) ** 2))
            else:
                alza = 1 + .00115 * liscio((px - 468) / 10) / p.length
            giro.append(Vector((p.x * alza, p.y * alza, z(px))))
        anelli.append(giro)
    v, f = tubo(anelli)
    return oggetto("manico", v, f, mat, {"bordo": bordo or None})


def filo_avvolto(k, t, tipo):
    """Centro e raggio di un cordino al parametro t (0-1). Tipo: croce (due versi) o fascia ai capi."""
    if tipo == "croce":
        px = 476 + t * 206
        a = (1, -1)[k] * 2 * math.pi * GIRI * t       # gli incroci cadono sui fianchi: davanti si legge uno zig-zag
        r, su = CORDA, .0008 * math.cos(a) ** 8 * (1 if k else -.35) - .0035 * (1 - liscio(min(t, 1 - t) / .010))
    else:
        px = (471.6, 680.5)[k] + t * (5.6, 9.5)[k]
        a = 2 * math.pi * (2, 3)[k] * t + 1.0
        r, su = .0014, -.0030 * (1 - liscio(min(t, 1 - t) / .06))   # i capi si infilano sotto il cuoio
    p = raggio_manico(px, a)
    alza = 1 + (.00055 + r * .08 + su) / p.length
    return Vector((p.x * alza, p.y * alza, z(px))), r


def cordino(nome, k, tipo, mat, fitto=True):
    giri = GIRI if tipo == "croce" else (2, 3)[k]
    n = giri * (120 if fitto else 30)
    sez = 14 if fitto else 4
    punti = [filo_avvolto(k, i / n, tipo) for i in range(n + 1)]
    anelli, uv, lungo = [], [], 0
    for i, (p, r) in enumerate(punti):
        a, b = punti[max(i - 1, 0)][0], punti[min(i + 1, n)][0]
        t = (b - a).normalized()
        lungo += (p - punti[i - 1][0]).length if i else 0
        fuori = Vector((p.x / PIATTO_MANICO ** 0, p.y / PIATTO_MANICO ** 2, 0)).normalized()
        fuori = (fuori - t * fuori.dot(t)).normalized()
        lato = t.cross(fuori)
        # la versione di gioco e' un nastro aperto: il lato contro il cuoio non si vede
        angoli = [2 * math.pi * j / sez for j in range(sez)] if fitto else [math.radians(g) for g in (-118, -42, 42, 118)]
        anelli.append([p + fuori * math.cos(b) * r * .80 * (1 if fitto else 1.03) + lato * math.sin(b) * r * (1 if fitto else 1.03) for b in angoli])
        uv += [(lungo / .0021, b / (2 * math.pi)) for b in angoli]
    if not fitto:
        return anelli
    # un vertice in piu' per chiudere le UV attorno al filo
    v = [p for a in anelli for p in a + [a[0]]]
    uv = [q for i in range(n + 1) for q in uv[i * sez:(i + 1) * sez] + [(uv[i * sez][0], 1.0)]]
    s = sez + 1
    f = [(i * s + j, i * s + j + 1, (i + 1) * s + j + 1, (i + 1) * s + j) for i in range(n) for j in range(sez)]
    return oggetto(nome, v, f, mat, None, uv)


CORDE = (("cordino_0", 0, "croce"), ("cordino_1", 1, "croce"), ("fascia_pomo", 0, "fascia"), ("fascia_guardia", 1, "fascia"))


# ---------------------------------------------------------------- fodero
def ovale(w, s, n, ex=.86, ey=.80):
    """Ovale appiattito; il primo punto sta sul bordo +x, quello a n/4 davanti (+y)."""
    giro = []
    for i in range(n):
        a = 2 * math.pi * i / n
        ca, sa = math.cos(a), math.sin(a)
        giro.append((w * math.copysign(abs(ca) ** ex, ca), s * math.copysign(abs(sa) ** ey, sa)))
    return giro


def sezione_fodero(q, n, gonfio=0.0):
    return [Vector((x, y, F0 + q * FL)) for x, y in ovale(interp(q, FODERO, 1) + gonfio, interp(q, FODERO, 2) + gonfio, n)]


def dietro(x, q):
    """Quota y della faccia posteriore del fodero."""
    c = min(abs(x) / interp(q, FODERO, 1), 1)
    return -interp(q, FODERO, 2) * abs(math.sin(math.acos(c ** (1 / .86)))) ** .80


def corpo_fodero(mat, fitto=True):
    qs = np.linspace(.004, .966, 340) if fitto else np.linspace(.004, .966, 33)
    n = 256 if fitto else 36
    anelli, bordo = [], []
    for q in qs:
        a = sezione_fodero(q, n)
        if fitto:
            for i, p in enumerate(a):
                pieghe = noise.noise(Vector((p.x * 26 + p.z * 30, p.y * 40, p.z * 34))) * .0009 + noise.noise(Vector((p.x * 90 + p.z * 60, p.y * 90, p.z * 95))) * .00022
                pieghe *= .4 + 1.3 * math.exp(-((q - .10) / .12) ** 2)
                p.y += .0009 * math.exp(-abs(p.x) / .010) * (p.y > 0)
                verso = Vector((p.x * .05, p.y, 0)).normalized()
                p += verso * pieghe
                b = 0.0
                if p.y < 0:   # cucitura sul retro: due lembi che si toccano in un solco
                    d = abs(p.x + .0003 * noise.noise(Vector((0, 0, p.z * 160))))
                    p.y -= .0010 * math.exp(-((d - .0036) / .0024) ** 2) - .0010 * math.exp(-(d / .0007) ** 2)
                    b = math.exp(-((d - .0011) / .0007) ** 2) * .9
                bordo.append(max(b, .55 * math.exp(-(p.x / .0040) ** 2) * (p.y > 0), .45 * (abs(p.x) / interp(q, FODERO, 1)) ** 14))
        anelli.append(a)
    v, f = tubo(anelli)
    return oggetto("fodero", v, f, mat, {"bordo": bordo or None})


def gola(mat, fitto=True):
    """Collo di cuoio che esce dalla bocca e arriva a filo della guardia, dritto: il suo centro entra nella guardia cava."""
    n, anelli, bordo = 128 if fitto else 28, [], []
    for t in ((0, .2, .4, .6, .8, .93, 1) if fitto else (0, 1)):
        giro = []
        for x, y in ovale(.0352, .0068, n, .9, .7):
            alto = .0332   # il centro della guardia, cavo, la copre
            giro.append(Vector((x, y, F0 + .004 + t * (alto - F0 - .004))))
            bordo.append(float(t > .9) * .5)
        anelli.append(giro)
    for sx, giu in ((.955, 0), (.95, .02)):
        anelli.append([Vector((p.x * sx, p.y * .74, p.z + giu)) for p in anelli[-1 if not giu else -1]])
        bordo += [0.0] * n
    v, f = tubo(anelli)
    return oggetto("gola", v, f, mat, {"bordo": bordo})


def bocca(mat, fitto=True):
    """Collare di bronzo: fuori una fascia, dentro la luce da cui passa la foglia."""
    n = 160 if fitto else 36
    ex, ey, gx, gy = interp(0, FODERO, 1), interp(0, FODERO, 2), .0045, .0034
    prof = [(.0168, -.2, 0), (.0165, .85, .6), (.0157, 1.0, 1), (.0145, 1.04, .5), (.0085, 1.04, 0), (.0020, 1.04, .5), (.0006, 1.0, 1), (0, .82, .6)]
    if fitto:
        fini = []
        for a, b in zip(prof, prof[1:]):
            fini += [tuple(np.array(a) + (np.array(b) - np.array(a)) * t) for t in np.linspace(0, 1, 5)[:-1]]
        prof = fini + [prof[-1]]
    anelli, bordo = [], []
    for quota, g, b in prof:
        a = [Vector((x, y, F0 + quota)) for x, y in ovale(ex + gx * g, ey + gy * g, n)]
        anelli.append([mosso(p, 80, .0003, 9) for p in a] if fitto else a)
        bordo += [b] * n
    for quota, dx in ((.0006, 0), (.016, .0005)):
        anelli.append([Vector((x, y, F0 + quota)) for x, y in ovale(BOCCA_X - dx, BOCCA_Y, n)])
        bordo += [.6 if quota < .001 else 0.0] * n
    v, f = tubo(anelli)
    return oggetto("bocca", v, f, mat, {"bordo": bordo})


def puntale(mat, fitto=True):
    n = 128 if fitto else 28
    prof = [(.952, .2, 0), (.952, 1.0, .8), (.9535, 1.35, 1), (.957, 1.35, .3), (.975, 1.15, 0), (.992, 1.0, .1), (.9965, .8, .8), (.9995, .1, .8), (1.0, -1.6, .2)]
    if fitto:
        fini = []
        for a, b in zip(prof, prof[1:]):
            fini += [tuple(np.array(a) + (np.array(b) - np.array(a)) * t) for t in np.linspace(0, 1, 7)[:-1]]
        prof = fini + [prof[-1]]
    anelli, bordo = [], []
    for q, g, b in prof:
        a = sezione_fodero(q, n, .0011 * g)
        anelli.append([mosso(p, 90, .0003, 13) for p in a] if fitto else a)
        bordo += [b] * n
    v, f = tubo(anelli)
    return oggetto("puntale", v, f, mat, {"bordo": bordo})


def passante(k, mat, fitto=True):
    """Fascia di cuoio cucita sul retro, che gira attorno all'anello."""
    q = PASSANTI[k]
    zc, w = F0 + q * FL, interp(q, FODERO, 1)
    sp = .0011
    giro = [Vector((x, dietro(x, q) - sp, zc)) for x in np.linspace(.0145, -w * .93, 34 if fitto else 7)]
    y0 = giro[-1].y
    giro += [Vector((-w - .0045, max(y0, -.0045), zc))]
    giro += [Vector((-w - .0065 - .0040 * math.sin(a), -.0040 * math.cos(a), zc)) for a in np.linspace(.1, math.pi - .1, 14 if fitto else 4)]
    giro += [Vector((-w + .0030, .0036, zc))]
    L = .0135
    sez = [(-L, 0), (-L, sp), (L, sp), (L, -sp), (-L, -sp)][1:]
    anelli, bordo = [], []
    for i, p in enumerate(giro):
        t = (giro[min(i + 1, len(giro) - 1)] - giro[max(i - 1, 0)]).normalized()
        nn = Vector((t.y, -t.x, 0)) if True else None
        p2, sp2 = stondato(sez, .0008, 5 if fitto else 2) if fitto else ([np.array(s) for s in sez], [0] * 4)
        anelli.append([p + Vector((0, 0, h)) + nn * e for h, e in p2])
        bordo += [s * .9 if i else .9 for s in sp2]
    v, f = tubo(anelli)
    return oggetto(f"passante_{k}", v, f, mat, {"bordo": bordo})


def anello(k, mat, fitto=True):
    q = PASSANTI[k]
    R, r = .0142, .0014
    n, m = (72, 16) if fitto else (24, 6)
    centro = Vector((-interp(q, FODERO, 1) - .0068, 0, F0 + q * FL))
    anelli = [[centro + Vector((math.cos(a) * (R + r * math.cos(b)), r * math.sin(b), math.sin(a) * (R + r * math.cos(b)))) for b in (2 * math.pi * j / m for j in range(m))]
              for a in (2 * math.pi * i / n for i in range(n + 1))]
    v, f = tubo(anelli, False)
    return oggetto(f"anello_{k}", v, f, mat)


def cuciture(mat):
    """Punti di filo: due file ai lati del solco e il riquadro a croce sui passanti. Solo nella versione alta."""
    vv, ff = [], []

    def punto(p, dirz, lung, r=.00058):
        lato = dirz.cross(Vector((0, 1, 0))).normalized()
        ani = []
        for t in np.linspace(-1, 1, 9):
            c = p + dirz * t * lung / 2 + Vector((0, -(1 - t * t) * .0005, 0))
            rr = r * (1 - .5 * t ** 4)
            ani.append([c + lato * math.cos(b) * rr + Vector((0, math.sin(b) * rr, 0)) for b in (2 * math.pi * j / 8 for j in range(8))])
        a, b = tubo(ani)
        o = len(vv)
        vv.extend(a)
        ff.extend(tuple(i + o for i in x) for x in b)
    n = 112
    for i in range(n):
        q = .030 + i * (.915 / n)
        for lato in (-1, 1):
            storto = noise.noise(Vector((i * 7.3, lato * 3.1, .4)))
            x = lato * .0042 + storto * .0003
            punto(Vector((x, dietro(x, q) - .0009, F0 + q * FL + storto * .0004)), Vector((storto * .10, 0, 1)).normalized(), .0040)
    for q in PASSANTI:
        zc = F0 + q * FL
        for a, b in (((.0110, -.0105), (-.0100, .0105)), ((.0110, .0105), (-.0100, -.0105)), ((.0110, -.0105), (.0110, .0105)), ((-.0100, -.0105), (-.0100, .0105)),
                     ((.0110, .0105), (-.0100, .0105)), ((.0110, -.0105), (-.0100, -.0105))):
            pa, pb = Vector((a[0], 0, a[1])), Vector((b[0], 0, b[1]))
            nn = max(round((pb - pa).length / .0036), 2)
            for i in range(nn):
                p = pa.lerp(pb, (i + .5) / nn)
                punto(Vector((p.x, dietro(p.x, q) - .0022, zc + p.z)), (pb - pa).normalized(), .0026, .00052)
    return oggetto("cuciture", vv, ff, mat)


# ---------------------------------------------------------------- insieme e misure
def materiali():
    return {
        "acciaio": materiale("Spada_Acciaio", acciaio), "bronzo": materiale("Spada_Bronzo", bronzo),
        "manico": materiale("Spada_Cuoio", cuoio((.014, .0075, .0046), (.044, .0225, .0130), (.225, .100, .046), 1.0, 2.6)),
        "fodero": materiale("Fodero_Cuoio", cuoio((.024, .0130, .0080), (.070, .0385, .0225), (.225, .112, .056))),
        "corda": materiale("Spada_Cordino", corda), "filo": materiale("Fodero_Filo", tinta((.34, .175, .090), .65)),
        "ferro": materiale("Fodero_Ferro", tinta((.13, .13, .135), .40, 1.0)),
    }


def costruisci():
    """Versione alta. Rende i pezzi della spada e del fodero, per nome."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    m = materiali()
    spada = [lama(m["acciaio"]), guardia(m["bronzo"]), pomo(m["bronzo"]), manico(m["manico"])]
    spada += [cordino(nome, k, tipo, m["corda"]) for nome, k, tipo in CORDE]
    fod = [corpo_fodero(m["fodero"]), gola(m["fodero"]), bocca(m["bronzo"]), puntale(m["bronzo"]), cuciture(m["filo"])]
    for k in (0, 1):
        fod += [passante(k, m["fodero"]), anello(k, m["ferro"])]
    return {o.name: o for o in spada}, {o.name: o for o in fod}


def misura(o):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    v, a = abs(bm.calc_volume()), sum(f.calc_area() for f in bm.faces)
    bm.free()
    return v, a


PARETE = .0019   # guardia e pomo: getto cavo, parete di 1,9 mm


def controlla(spada):
    """Peso, gioco fra lama e fodero, presa. Rende un dizionario."""
    peso = {"lama": misura(spada["lama"])[0] * 7850}
    for n in ("guardia", "pomo"):
        v, a = misura(spada[n])
        peso[n] = min(a * PARETE, v) * 8700
    codolo = .205 * .016 * .0045            # acciaio dentro il manico
    peso["codolo"] = codolo * 7850
    peso["manico"] = (misura(spada["manico"])[0] - codolo) * 650   # legno e cuoio
    peso["cordini"] = .012
    largo, spesso, foglia = [], [], []
    for px in np.linspace(730, 1498, 300):
        q = (z(px) - F0) / FL
        if q > .02:
            w = interp(px, LAMA) * K
            largo.append(interp(q, FODERO, 1) - .0022 - w)
            spesso.append(interp(q, FODERO, 2) - .0022 - interp(px, COSTOLA))
        foglia.append(interp(px, LAMA) * K)
    w = interp(X0 - .05 / K, MANICO) * K
    r = {"peso_kg": round(sum(peso.values()), 2), "pesi": {k: round(v, 3) for k, v in peso.items()},
         "lunghezza_cm": round((z(LAMA[-1][0]) - z(POMO[0][0])) * 100, 1), "manico_cm": round((X0 - .001 / K - 471) * K * 100, 1),
         "raggio_presa_cm": round(w * math.sqrt(PIATTO_MANICO) * 100, 2),
         "gioco_largo_mm": round(min(largo) * 1000, 1), "gioco_spesso_mm": round(min(spesso) * 1000, 1),
         "gioco_foglia_nella_bocca_mm": round((BOCCA_X - max(foglia)) * 1000, 1)}
    print(r)
    return r


if __name__ == "__main__":
    uscita = os.path.abspath(sys.argv[1])
    os.makedirs(uscita, exist_ok=True)
    s, f = costruisci()
    controlla(s)
    print({n: len(o.data.polygons) for n, o in {**s, **f}.items()})
    bpy.ops.wm.save_as_mainfile(filepath=f"{uscita}/spada.blend")
