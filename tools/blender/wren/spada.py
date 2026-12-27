"""Spada a foglia di Wren e fodero, dalla tavola approvata 4-spada.png.

    python tools/blender/wren/spada.py CARTELLA_DI_USCITA [lato_px]

Assi: lama verso +z, filo lungo x, spessore lungo y. L'origine sta sotto la guardia, dove chiude la mano.
I profili sono misurati sulla tavola (95 cm in tutto). Lo spessore no: quello disegnato darebbe una lama
troppo pesante, quindi viene dal peso scelto nel piano, circa 1,2 kg.
Scrive spada.blend e le viste, da mettere accanto alla tavola.
"""
import math
import os
import sys

import bpy  # va prima di bmesh e mathutils, quando bpy e' un modulo python
import bmesh
import numpy as np
from mathutils import Matrix, Vector

K = .95 / 1091  # metri per pixel sulla tavola ridotta a 1900 px
X0 = 690        # colonna dove finisce il manico
# colonna, semilarghezza in pixel
LAMA = [(735, 37.2), (777, 37.2), (787, 35.5), (800, 31.5), (814, 28.6), (833, 26.6), (855, 25.4), (890, 24.8), (940, 24.6), (985, 25.2), (1036, 27.6),
        (1072, 31), (1109, 35), (1146, 38.4), (1183, 42), (1220, 44.7), (1257, 46.2), (1285, 46.2), (1312, 45.2), (1349, 41.7), (1386, 35.8),
        (1423, 27.4), (1460, 16), (1480, 8.4), (1498, .4)]
POMO = [(408, 8.5), (411, 10.5), (434, 30.5), (438, 31), (443, 28.5), (450, 22.5), (457, 18.6), (463, 17.4), (466, 17.4)]
FILO = .0042          # larghezza della fascia affilata
SPESSORE = [(0, .0032), (.09, .0031), (.22, .0025), (.40, .0027), (.70, .0035), (.90, .0026), (1, .0006)]  # mezza costola
# fodero: quota 0-1, semilarghezza, semispessore
FODERO = [(0, .0372, .0098), (.12, .0362, .0094), (.25, .0360, .0090), (.45, .0402, .0090), (.60, .0452, .0092), (.70, .0452, .0090),
          (.80, .0395, .0082), (.90, .0262, .0070), (.955, .0165, .0062)]
F0, FL = .046, .700   # inizio e lunghezza del fodero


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

    def spigolo():
        g = n.new("ShaderNodeNewGeometry")
        return g.outputs["Pointiness"]

    costruisci(dict(b=b, n=n, l=l, nodo=nodo, rampa=rampa, mischia=mischia, rilievo=rilievo, coord=coord, rumore=rumore, spigolo=spigolo))
    return m


def acciaio(g):
    """Ferro antico: venature lunghe che seguono la lama e si vedono con la luce di taglio, filo piu' chiaro."""
    v = g["coord"]((1, 1, .16))
    onde = g["rumore"](v, 34, 6, 1.6, .55)
    linee = g["nodo"]("ShaderNodeTexWave", Scale=.9, Distortion=0)
    c = g["n"].new("ShaderNodeCombineXYZ")
    m = g["nodo"]("ShaderNodeMath", operation="MULTIPLY")
    m.inputs[1].default_value = 9
    g["l"].new(onde, m.inputs[0])
    g["l"].new(m.outputs[0], c.inputs[0])
    g["l"].new(c.outputs[0], linee.inputs["Vector"])
    vene = linee.outputs[1]
    macchie = g["rumore"](g["coord"]((1, 1, .5)), 18, 8, .4)
    fine = g["rumore"](g["coord"]((1, 1, .05)), 420, 4)
    base = g["mischia"](g["rampa"](vene, (0, .0), (1, 1.0)), (.050, .056, .064), (.150, .160, .172))
    base = g["mischia"](g["rampa"](macchie, (.42, 0.0), (.72, .6)), base, (.205, .185, .160))
    filo = g["nodo"]("ShaderNodeAttribute", attribute_name="filo").outputs["Fac"]
    base = g["mischia"](filo, base, (.46, .46, .45))
    g["l"].new(base, g["b"].inputs["Base Color"])
    g["b"].inputs["Metallic"].default_value = 1
    g["l"].new(g["mischia"](filo, g["rampa"](macchie, (.3, .40), (.7, .58)), (.30, .30, .30)), g["b"].inputs["Roughness"])
    g["rilievo"]((vene, .00028), (macchie, .0004), (fine, .00003))


def bronzo(g):
    """Bronzo consumato: chiaro dove si tocca, scuro negli incavi, piccoli fori di fusione."""
    macchie = g["rumore"](g["coord"]((1, 1, 1)), 60, 9, .3)
    fori = g["rumore"](g["coord"]((1, 1, 1)), 420, 3, 0, .5)
    base = g["mischia"](g["rampa"](macchie, (.35, 0.0), (.68, 1.0)), (.185, .100, .046), (.420, .250, .115))
    base = g["mischia"](g["rampa"](g["spigolo"](), (.50, 0.0), (.56, .75)), base, (.66, .44, .24))
    base = g["mischia"](g["rampa"](g["spigolo"](), (.44, .8), (.495, 0.0)), base, (.060, .036, .020))
    buchi = g["rampa"](fori, (.27, 0.0), (.33, 1.0))
    base = g["mischia"](g["rampa"](fori, (.27, .8), (.33, 0.0)), base, (.045, .028, .016))
    g["l"].new(base, g["b"].inputs["Base Color"])
    g["b"].inputs["Metallic"].default_value = 1
    g["l"].new(g["rampa"](macchie, (.3, .48), (.7, .30)), g["b"].inputs["Roughness"])
    g["rilievo"]((macchie, .0006), (buchi, .00025))


def cuoio(scuro, chiaro, graffi):
    def fai(g):
        pieghe = g["rumore"](g["coord"]((1, 1, 1)), 70, 8, .8)
        grana = g["nodo"]("ShaderNodeTexVoronoi", Scale=900.0)
        g["l"].new(g["coord"]((1, 1, 1)), grana.inputs["Vector"])
        lunghe = g["rumore"](g["coord"]((1, 1, .3)), 26, 9, 1.2, .7)
        base = g["mischia"](g["rampa"](pieghe, (.3, 0.0), (.75, 1.0)), scuro, chiaro)
        base = g["mischia"](g["rampa"](lunghe, (.60, 0.0), (.74, .75)), base, graffi)
        base = g["mischia"](g["rampa"](g["spigolo"](), (.505, 0.0), (.57, .6)), base, graffi)
        g["l"].new(base, g["b"].inputs["Base Color"])
        g["l"].new(g["rampa"](pieghe, (.3, .50), (.7, .70)), g["b"].inputs["Roughness"])
        g["b"].inputs["Specular IOR Level"].default_value = .4
        g["rilievo"]((pieghe, .0008), (grana.outputs[0], .00010))
    return fai


def corda(g):
    """Cordino intrecciato: la trama segue la lunghezza del filo, nelle UV."""
    v = g["coord"]((1, 1, 1), "UV")
    t = g["nodo"]("ShaderNodeTexWave", Scale=1.0, bands_direction="DIAGONAL")
    g["l"].new(v, t.inputs["Vector"])
    base = g["mischia"](t.outputs[1], (.030, .012, .007), (.155, .066, .032))
    g["l"].new(base, g["b"].inputs["Base Color"])
    g["b"].inputs["Roughness"].default_value = .7
    g["rilievo"]((t.outputs[1], .0006))


# ---------------------------------------------------------------- forme
def oggetto(nome, vert, facce, mat, liscia=30):
    me = bpy.data.meshes.new(nome)
    me.from_pydata([tuple(v) for v in vert], [], facce)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    o = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(o)
    me.shade_smooth()
    if liscia:
        me.set_sharp_from_angle(angle=math.radians(liscia))
    return o


def tubo(anelli, chiuso=True, tappi=True):
    """Facce che uniscono anelli con lo stesso numero di punti."""
    n = len(anelli[0])
    vert = [p for a in anelli for p in a]
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(anelli) - 1) for j in range(n if chiuso else n - 1)]
    if tappi:
        f += [tuple(range(n))[::-1], tuple(range((len(anelli) - 1) * n, len(anelli) * n))]
    return vert, f


def smusso(o, largo, segmenti=3, angolo=30):
    b = o.modifiers.new("smusso", "BEVEL")
    b.width, b.segments, b.limit_method, b.angle_limit = largo, segmenti, "ANGLE", math.radians(angolo)
    b.harden_normals = True
    o.modifiers.new("normali", "WEIGHTED_NORMAL").keep_sharp = True
    return o


def lama(mat):
    a, b = LAMA[0][0], LAMA[-1][0]
    quote = np.linspace(a, b, 230)
    passi = 16
    anelli, filo = [], []
    for px in quote:
        w = max(interp(px, LAMA) * K, .0004)
        t = interp((px - a) / (b - a), SPESSORE)
        dentro = max(w - FILO, w * .45)
        lati = np.r_[np.linspace(0, dentro, passi), np.linspace(dentro, w, 4)[1:]]
        mezzo = []
        for x in lati:
            s = x / w
            foglia = t * (.50 + .50 * max(1 - x / dentro, 0) ** 1.25) if x <= dentro else t * .50 * (w - x) / (w - dentro) + .00012
            piatto = min(.0031, .0010 + (w - x) * 1.0)  # ricasso piano, bordo smussato e non affilato
            q = liscio((px - 782 - (1 - s) * 34) / 14)
            mezzo.append((x, foglia * q + piatto * (1 - q)))
        giro = [(x, y) for x, y in mezzo] + [(-x, y) for x, y in mezzo[1:]][::-1]
        su = sorted(giro)
        anello = [Vector((x, y, z(px))) for x, y in su] + [Vector((x, -y, z(px))) for x, y in su[::-1]]
        anelli.append(anello)
        q = liscio((px - 790) / 20)
        filo += [q * liscio((abs(p.x) - (w - FILO * 1.0)) / (FILO * .35)) for p in anello]
    v, f = tubo(anelli)
    o = oggetto("lama", v, f, mat, 14)
    at = o.data.attributes.new("filo", "FLOAT", "POINT")
    at.data.foreach_set("value", [float(x) for x in filo])
    return o


def guardia(mat):
    """Due bracci con le punte rivolte alla lama e un rombo al centro, a spigoli."""
    L = 98.5 * K
    # quota 0-1 lungo il braccio: centro (z), semialtezza, semispessore, quota della costola
    forma = [(0, .0215, .0225, .0150, .0165), (.12, .0215, .0180, .0135, .0145), (.30, .0220, .0130, .0112, .0118), (.52, .0232, .0112, .0098, .0100),
             (.75, .0262, .0110, .0092, .0092), (.90, .0296, .0122, .0092, .0090), (.97, .0312, .0126, .0088, .0085), (1, .0318, .0112, .0072, .0068)]
    anelli = []
    for u in np.linspace(-1, 1, 81):
        q = abs(u)
        c, h, s = (interp(q, forma, i) for i in (1, 2, 3))
        r = interp(q, forma, 4)
        # la faccia dell'estremita' segue la curva del braccio
        pend = math.copysign(math.atan2(interp(min(q + .02, 1), forma) - interp(max(q - .02, 0), forma), .04 * L), u) * (1 if q > .02 else 0)
        sez = [(-h, s * .55), (-h * .62, s), (0, max(r, s * 1.02)), (h * .62, s), (h, s * .55), (h, -s * .55), (h * .62, -s), (0, -max(r, s * 1.02)), (-h * .62, -s), (-h, -s * .55)]
        anelli.append([Vector((u * L - a * math.sin(pend), y, c + a * math.cos(pend))) for a, y in sez])
    v, f = tubo(anelli)
    o = oggetto("guardia", v, f, mat, 24)
    return smusso(o, .0013, 3, 22)


def pomo(mat):
    anelli = []
    for px, r in POMO:
        anelli.append([Vector((math.cos(a) * r * K, math.sin(a) * r * K * .66, z(px))) for a in (2 * math.pi * (i + .5) / 8 for i in range(8))])
    v, f = tubo(anelli)
    return smusso(oggetto("pomo", v, f, mat, 20), .0011, 3, 20)


def raggio_manico(px, a):
    w = np.interp(px, [463, 480, 690], [16.2, 16.6, 23.6]) * K
    return Vector((math.cos(a) * w, math.sin(a) * w * .74, 0))


def manico(mat, mat_corda):
    anelli = []
    for px in np.linspace(462, 692, 420):
        giro = []
        for i in range(72):
            a = 2 * math.pi * i / 72
            fase = (z(px) / .0125 + a / (2 * math.pi)) % 1  # striscia di cuoio avvolta: un bordo sale sull'altro
            p = raggio_manico(px, a)
            gonfio = 1 + .040 * (fase ** .5 if fase < .9 else (1 - fase) * 9.5)
            giro.append(Vector((p.x * gonfio, p.y * gonfio, z(px))))
        anelli.append(giro)
    v, f = tubo(anelli)
    pezzi = [oggetto("manico", v, f, mat, 0)]
    # due cordini, uno per verso: davanti si incrociano a V
    for k, verso in enumerate((1, -1)):
        r, giri, n = .00125, 9, 900
        punti = []
        for i in range(n + 1):
            t = i / n
            px = 470 + t * 212
            a = verso * 2 * math.pi * giri * t + math.pi / 2
            p = raggio_manico(px, a)
            alza = 1 + .035 + (r * (.55 + .5 * k)) / p.length
            punti.append(Vector((p.x * alza, p.y * alza, z(px))))
        anelli = []
        for i, p in enumerate(punti):
            t = (punti[min(i + 1, n)] - punti[max(i - 1, 0)]).normalized()
            fuori = Vector((p.x, p.y, 0)).normalized()
            fuori = (fuori - t * fuori.dot(t)).normalized()
            lato = t.cross(fuori)
            anelli.append([p + fuori * math.cos(b) * r * .85 + lato * math.sin(b) * r for b in (2 * math.pi * j / 10 for j in range(10))])
        v, f = tubo(anelli)
        o = oggetto(f"cordino_{k}", v, f, mat_corda, 0)
        lung = sum((punti[i + 1] - punti[i]).length for i in range(n))
        uv = o.data.uv_layers.new(name="UVMap")
        for poli in o.data.polygons:
            for li in poli.loop_indices:
                vi = o.data.loops[li].vertex_index
                i, j = divmod(vi, 10)
                if j == 0 and any(o.data.loops[q].vertex_index % 10 == 9 for q in poli.loop_indices):
                    j = 10
                uv.data[li].uv = (i / n * lung / .0022, j / 10 * 2)
        pezzi.append(o)
    return pezzi


def fodero(cuoio_f, bronzo_m, filo_m, ferro_m):
    def sezione(q, gonfio=0.0, n=64):
        w, s = interp(q, FODERO, 1) + gonfio, interp(q, FODERO, 2) + gonfio
        giro = []
        for i in range(n):
            a = 2 * math.pi * i / n
            ca, sa = math.cos(a), math.sin(a)
            giro.append(Vector((w * math.copysign(abs(ca) ** .86, ca), s * math.copysign(abs(sa) ** .80, sa), F0 + q * FL)))
        return giro
    pezzi = []
    anelli = [sezione(q) for q in np.linspace(.004, .965, 200)]
    # cucitura sul retro: due lembi che si toccano in un solco
    for a in anelli:
        for p in a:
            if p.y < 0:
                d = abs(p.x)
                p.y -= .0011 * math.exp(-((d - .0035) / .0022) ** 2) - .0009 * math.exp(-(d / .0010) ** 2)
    v, f = tubo(anelli)
    pezzi.append(oggetto("fodero", v, f, cuoio_f, 0))
    # bocca e puntale di bronzo
    for nome, tratti in (("bocca", [(-.001, .0012), (-.001, .0030), (.0035, .0034), (.0135, .0032), (.0165, .0024), (.0165, .0006)]),):
        v, f = tubo([sezione(max(q, 0) if q > 0 else 0, g) if q > 0 else [p + Vector((0, 0, -.0012)) for p in sezione(0, g)] for q, g in tratti])
        pezzi.append(smusso(oggetto(nome, v, f, bronzo_m, 30), .0005, 2))
    base = sezione(.955, .0012)
    base = [Vector((p.x, p.y, 0)) for p in base]
    prof = [(.945, 1.10), (.947, 1.16), (.955, 1.16), (.957, 1.06), (.985, .90), (.994, .82), (.999, .60), (1.0, .25)]
    v, f = tubo([[Vector((p.x * s, p.y * s, F0 + q * FL)) for p in base] for q, s in prof])
    pezzi.append(oggetto("puntale", v, f, bronzo_m, 40))
    # punti della cucitura, a coppie ai lati del solco
    vv, ff = [], []

    def punto(p, dirz, lung, r=.00055):
        lato = dirz.cross(Vector((0, 1, 0))).normalized()
        ani = []
        for t in np.linspace(-1, 1, 7):
            alto = (1 - t * t) * .0006
            c = p + dirz * t * lung / 2 + Vector((0, -alto, 0))
            rr = r * (1 - .45 * t * t)
            ani.append([c + lato * math.cos(b) * rr + Vector((0, math.sin(b) * rr, 0)) for b in (2 * math.pi * j / 6 for j in range(6))])
        a, b = tubo(ani)
        o = len(vv)
        vv.extend(a)
        ff.extend(tuple(i + o for i in x) for x in b)

    def dietro(x, q):
        w, s = interp(q, FODERO, 1), interp(q, FODERO, 2)
        c = min(abs(x) / w, 1)
        a = math.acos(c ** (1 / .86))
        return -s * abs(math.sin(a)) ** .80
    for i in range(150):
        q = .022 + i * (.915 / 149)
        for lato in (-1, 1):
            punto(Vector((lato * .0040, dietro(.004, q) - .0010, F0 + q * FL)), Vector((0, 0, 1)), .0033)
    # due passanti con anello, dal lato della cinghia
    for q in (.095, .275):
        zc = F0 + q * FL
        w = interp(q, FODERO, 1)
        giro = [Vector((x, dietro(x, q) - .0016, zc)) for x in np.linspace(.014, -w * .985, 26)]
        giro += [Vector((-w - .0030, -.0030, zc)), Vector((-w - .0062, 0, zc)), Vector((-w - .0030, .0030, zc))]
        ani = []
        for i, p in enumerate(giro):
            t = (giro[min(i + 1, len(giro) - 1)] - giro[max(i - 1, 0)]).normalized()
            nn = Vector((-t.y, t.x, 0))
            nn = nn if nn.y < 0 or p.x < -w else -nn
            ani.append([p + Vector((0, 0, h)) + nn * e for h, e in ((-.0135, -.0010), (-.0135, .0008), (-.0125, .0012), (.0125, .0012), (.0135, .0008), (.0135, -.0010))])
        v, f = tubo(ani)
        pezzi.append(smusso(oggetto("passante", v, f, cuoio_f, 40), .0004, 2))
        for a, b in (((.010, -.010), (-.010, .010)), ((.010, .010), (-.010, -.010)), ((.0105, -.0105), (.0105, .0105)), ((-.0105, -.0105), (-.0105, .0105)),
                     ((.0105, .0105), (-.0105, .0105)), ((.0105, -.0105), (-.0105, -.0105))):
            pa, pb = Vector((a[0], 0, a[1])), Vector((b[0], 0, b[1]))
            nn = max(int((pb - pa).length / .0034), 2)
            for i in range(nn):
                p = pa.lerp(pb, (i + .5) / nn)
                punto(Vector((p.x, dietro(p.x, q) - .0030, zc + p.z)), (pb - pa).normalized(), .0024, .0004)
        bpy.ops.mesh.primitive_torus_add(location=(-w - .0150, 0, zc), rotation=(math.pi / 2, 0, 0), major_radius=.0125, minor_radius=.0014, major_segments=48, minor_segments=12)
        o = bpy.context.object
        o.name = "anello"
        o.data.materials.append(ferro_m)
        o.data.shade_smooth()
        pezzi.append(o)
    pezzi.append(oggetto("cuciture", vv, ff, filo_m, 0))
    return pezzi


def volume(o):
    dg = bpy.context.evaluated_depsgraph_get()
    bm = bmesh.new()
    bm.from_object(o, dg)
    v = abs(bm.calc_volume())
    t = sum(len(f.verts) - 2 for f in bm.faces)
    bm.free()
    return v, t


def costruisci():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    fe, br = materiale("Spada_Acciaio", acciaio), materiale("Spada_Bronzo", bronzo)
    cm = materiale("Spada_Cuoio", cuoio((.022, .011, .008), (.060, .030, .019), (.105, .056, .034)))
    cf = materiale("Fodero_Cuoio", cuoio((.030, .015, .010), (.072, .036, .022), (.150, .078, .045)))
    co = materiale("Spada_Cordino", corda)
    fl = materiale("Fodero_Filo", lambda g: (g["b"].inputs["Base Color"].__setattr__("default_value", (.17, .075, .035, 1)), g["b"].inputs["Roughness"].__setattr__("default_value", .7)))
    an = materiale("Fodero_Ferro", lambda g: (g["b"].inputs["Base Color"].__setattr__("default_value", (.10, .10, .105, 1)), g["b"].inputs["Metallic"].__setattr__("default_value", 1), g["b"].inputs["Roughness"].__setattr__("default_value", .42)))
    spada = [lama(fe), guardia(br), pomo(br), *manico(cm, co)]
    fod = fodero(cf, br, fl, an)
    for nome, pezzi in (("Spada", spada), ("Fodero", fod)):
        e = bpy.data.objects.new(nome, None)
        bpy.context.scene.collection.objects.link(e)
        for o in pezzi:
            o.parent = e
    return spada, fod


def controlla(spada, fod):
    """Peso, triangoli e gioco fra lama e fodero."""
    densita = {"lama": 7850, "guardia": 8700, "pomo": 8700, "manico": 1100, "cordino_0": 1000, "cordino_1": 1000}
    peso, tri = {}, 0
    for o in spada:
        v, t = volume(o)
        peso[o.name] = round(v * densita[o.name], 3)
        tri += t
    print("peso kg", round(sum(peso.values()), 2), peso, "triangoli spada", tri, "fodero", sum(volume(o)[1] for o in fod))
    a, b = LAMA[0][0], LAMA[-1][0]
    gioco = []
    for px in np.linspace(a + 14, b, 200):
        q = (z(px) - F0) / FL
        if q > 0:
            gioco.append(interp(q, FODERO, 1) - interp(px, LAMA) * K)
    print("gioco minimo lama-fodero mm", round(min(gioco) * 1000, 1), "punta della lama a", round((z(b) - F0) / FL, 3), "del fodero")
    print("lunghezza cm", round((z(LAMA[-1][0]) - z(POMO[0][0])) * 100, 1))


def scena(px):
    sc = bpy.context.scene
    sc.world = bpy.data.worlds.new("w")
    sc.world.use_nodes = True
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (.60, .56, .54, 1)
    sc.world.node_tree.nodes["Background"].inputs[1].default_value = .55
    sc.render.engine = "CYCLES"
    sc.cycles.samples, sc.cycles.use_denoising = 48, True
    sc.view_settings.view_transform = "Standard"
    sc.render.resolution_x = px
    c = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
    c.data.type = "ORTHO"
    sc.collection.objects.link(c)
    sc.camera = c
    luci = []
    for energia, largo in ((9, .5), (3, .9)):
        s = bpy.data.objects.new("l", bpy.data.lights.new("l", "AREA"))
        s.data.energy, s.data.size = energia, largo
        sc.collection.objects.link(s)
        luci.append(s)
    return sc, c, luci


def inquadra(sc, c, luci, mira, da, alto, largo, rapporto, file):
    """Camera ortografica: da = direzione verso la camera, alto = su dell'immagine."""
    d, su = Vector(da).normalized(), Vector(alto).normalized()
    x = su.cross(d)
    m = Matrix((x, su, d)).transposed().to_4x4()
    m.translation = Vector(mira) + d * 1.5
    c.matrix_world = m
    c.data.ortho_scale = largo
    sc.render.resolution_y = int(sc.render.resolution_x * rapporto)
    for l, p in zip(luci, (x * -.35 + su * .75 + d * .55, x * .8 - su * .35 + d * .6)):
        l.location = Vector(mira) + p
        l.rotation_mode = "QUATERNION"
        l.rotation_quaternion = p.to_track_quat("Z", "Y")
    sc.render.filepath = file
    bpy.ops.render.render(write_still=True)


def rendi(uscita, px, spada, fod):
    sc, c, luci = scena(px)

    def mostra(s, f):
        for o in spada:
            o.hide_render = not s
        for o in fod:
            o.hide_render = not f
    meta = (z(408) + z(1498)) / 2
    # +z a destra: alto dell'immagine = +x guardando da +y, con x = su × d
    mostra(True, False)
    inquadra(sc, c, luci, (0, 0, meta), (0, 1, 0), (1, 0, 0), 1.0, .21, f"{uscita}/spada-fronte.png")
    inquadra(sc, c, luci, (0, 0, meta), (-1, 0, 0), (0, 1, 0), 1.0, .08, f"{uscita}/spada-taglio.png")
    inquadra(sc, c, luci, (0, 0, .012), (0, 1, 0), (0, 0, 1), .185, .78, f"{uscita}/dettaglio-guardia.png")
    inquadra(sc, c, luci, (0, 0, z(1290)), (0, 1, 0), (0, 0, 1), .10, .8, f"{uscita}/dettaglio-lama.png")
    inquadra(sc, c, luci, (0, 0, z(560)), (0, 1, 0), (1, 0, 0), .075, .8, f"{uscita}/dettaglio-manico.png")
    inquadra(sc, c, luci, (0, 0, z(440)), (0, 1, 0), (1, 0, 0), .09, .8, f"{uscita}/dettaglio-pomo.png")
    mostra(False, True)
    inquadra(sc, c, luci, (0, 0, F0 + FL / 2), (0, -1, 0), (-1, 0, 0), .76, .21, f"{uscita}/fodero-retro.png")
    mostra(True, True)
    inquadra(sc, c, luci, (0, 0, (z(408) + F0 + FL) / 2), (0, 1, 0), (1, 0, 0), 1.03, .21, f"{uscita}/spada-nel-fodero.png")
    mostra(True, False)
    inquadra(sc, c, luci, (0, 0, meta), (-.35, .75, -.35), (1, .1, .15), 1.0, .5, f"{uscita}/spada-trequarti.png")


if __name__ == "__main__":
    uscita = os.path.abspath(sys.argv[1])
    os.makedirs(uscita, exist_ok=True)
    s, f = costruisci()
    controlla(s, f)
    bpy.ops.wm.save_as_mainfile(filepath=f"{uscita}/spada.blend")
    rendi(uscita, int(sys.argv[2]) if len(sys.argv) > 2 else 1400, s, f)
