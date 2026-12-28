"""Le piante delle fessure: armeria, finocchio marino, felce marina e muschio, ognuna in tre forme e tre livelli di dettaglio.

    python3 piante_muro.py USCITA.glb

Ogni pianta nasce nell'origine con la parete dietro (y positivo) e il cielo in alto (z): la radice sta nella fessura.
Vertici: rosso = meta' del tono (il file tiene solo 0..1), verde = quanto la muove il vento, blu = eta' (0 fresca, 1 secca), alfa = luce che arriva (0 in fondo al cespo).
"""
import math
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

from foglie_porto import LATO, PEZZI

USCITA = sys.argv[1]
SU = Vector((0, 0, 1))
bpy.ops.wm.read_factory_settings(use_empty=True)
materiale = bpy.data.materials.new("foglie_porto")


class Pianta:
    """Tre livelli insieme: ogni pezzo dice in quali compare e quanto si allarga per coprire quelli tolti."""

    def __init__(self, nome):
        self.nome, self.l = nome, [([], [], [], [], []) for _ in range(3)]

    def vertice(self, k, p, n, uv, c):
        v, _, uvs, cs, ns = self.l[k]
        v.append(tuple(p)); ns.append(tuple(n)); uvs.append(uv); cs.append(c)
        return len(v) - 1

    def foglia(self, k, assi, larga, pezzo, tono, eta, vento, luce, colonne=1, cresta=0.0, piatta=0.0):
        """Striscia lungo `assi` (punto, normale, lato); `vento` e `luce` sono coppie radice, punta."""
        x0, y0, x1, y1 = PEZZI[pezzo]
        m, base = len(assi) - 1, None
        for i, (p, n, l) in enumerate(assi):
            t = i / m
            for j in range(colonne + 1):
                s = j / colonne * 2 - 1
                q = p + l * (larga * 0.5 * s) + n * (larga * cresta * (1 - s * s))
                nn = (n + l * s * (0.25 + cresta) + SU * piatta).normalized()
                a = self.vertice(k, q, nn, ((x0 + (x1 - x0) * (j / colonne)) / LATO, 1 - (y0 + (y1 - y0) * (0.004 + 0.992 * t)) / LATO),
                                 (tono * 0.5, vento[0] + (vento[1] - vento[0]) * t, eta, luce[0] + (luce[1] - luce[0]) * t))
                base = a if base is None else base
        for i in range(m):
            for j in range(colonne):
                a = base + i * (colonne + 1) + j
                self.l[k][1].append((a, a + 1, a + colonne + 2, a + colonne + 1))

    def finisci(self):
        for k, (v, f, uv, c, n) in enumerate(self.l):
            me = bpy.data.meshes.new(f"{self.nome}_l{k}")
            me.from_pydata(v, [], f)
            idx = [l.vertex_index for l in me.loops]
            me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.array(uv, np.float32)[idx].ravel())
            me.color_attributes.new("Color", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.array(c, np.float32).ravel())
            for p in me.polygons:
                p.use_smooth = True
            me.materials.append(materiale)
            me.normals_split_custom_set_from_vertices(n)
            bpy.context.scene.collection.objects.link(bpy.data.objects.new(me.name, me))
        print(self.nome, [sum(len(q) - 2 for q in x[1]) for x in self.l], flush=True)


def curva(p, d, lungo, passi, piega, r, vaga=0.0, davanti=0.004):
    """Asse che parte da p verso d e si piega di `piega` (vettore) lungo la strada; non entra nella parete."""
    p, d, assi = Vector(p), Vector(d).normalized(), []
    lato = d.cross(SU)
    lato = lato.normalized() if lato.length > 0.05 else Vector((1, 0, 0))
    lato.rotate(Matrix.Rotation(r.normal(0, 0.5), 3, d))
    for i in range(passi + 1):
        lato = (lato - d * lato.dot(d)).normalized()
        n = lato.cross(d).normalized()
        assi.append((p.copy(), n, lato.copy()))
        d = (d + (Vector(piega) + Vector(r.normal(0, vaga, 3))) / passi).normalized()
        p = p + d * (lungo / passi)
        p.y = min(p.y, -davanti)
    return assi


def a_caso(r):
    v = Vector(r.normal(0, 1, 3))
    return v.normalized()


def armeria(nome, seme, R, fiori):
    """Cuscino fitto di rosette ad ago e teste di fiori rosa su steli nudi."""
    r, P = np.random.default_rng(seme), Pianta(nome)
    asse = Vector((0, -0.62, 0.78)).normalized()
    quante = int(84 * (R / 0.10) ** 1.6)
    punti = []
    for i in range(quante):
        z = 1 - 1.15 * (i + 0.5) / quante
        a = i * 2.39996 + r.normal(0, 0.25)
        q = math.sqrt(max(1 - z * z, 0))
        n = Vector((q * math.cos(a), q * math.sin(a), z))
        n.rotate(SU.rotation_difference(asse))
        p = Vector((n.x * R * 1.20, n.y * R * 0.92, n.z * R * 0.62)) * r.uniform(0.80, 1.06)
        if p.y < 0.012:
            punti.append((p, n))
    for i in range(0, len(punti), 5):  # il cuore scuro di foglie vecchie: tra una rosetta e l'altra non si vede il muro
        n = punti[i][1]
        c, lato = punti[i][0] * 0.72, n.cross(a_caso(r)).normalized()
        alto, h = n.cross(lato), R * 0.42
        for k in range(3):
            P.foglia(k, [(c - alto * h, n, lato), (c + alto * h, n, lato)], h * 2, "muschio_a", 0.8, 0.6, (0, 0), (0.30, 0.30))
    for i, (p, n) in enumerate(punti):
        eta = 1.0 if r.random() < 0.07 else r.uniform(0, 0.25)
        tono = r.uniform(1.4, 2.0)
        for j in range(16):
            d = (n * r.uniform(0.35, 1.3) + a_caso(r) * 0.85).normalized()
            if d.dot(n) < 0.05:
                d = (d + n * 0.5).normalized()
            l = r.uniform(0.030, 0.052) * (0.8 + 2.0 * R)
            for k in range(3):
                if (k == 1 and j % 2) or (k == 2 and j % 5):
                    continue
                assi = curva(p - n * 0.016, d, l, (3, 2, 1)[k], SU * 0.35, np.random.default_rng(seme * 977 + i * 31 + j), 0.10)
                P.foglia(k, assi, 0.0040 * (1, 1.8, 4.0)[k], "lama", tono * r.uniform(0.85, 1.15), eta, (0.0, 0.05), (0.12, 1.0))
    for i in range(fiori):
        p, n = punti[int(r.integers(max(int(len(punti) * 0.62), 1)))]
        secco = r.random() < 0.18
        l = r.uniform(0.055, 0.125) * (0.7 + 3 * R)
        assi = curva(p, (n * 0.8 + SU * 0.5 + a_caso(r) * 0.35), l, 5, SU * 0.8, r, 0.12)
        for k in range(3):
            tratti = (assi, assi[::2] + assi[-1:], [assi[0], assi[-1]])[k]
            P.foglia(k, tratti, 0.0022 * (1, 1.4, 2.2)[k], "stelo", 1.1, 0.0, (0.05, 1.0), (0.35, 1.0))
            if k == 0:
                P.foglia(k, [(q, s, m) for q, m, s in tratti], 0.0022, "stelo", 1.1, 0.0, (0.05, 1.0), (0.35, 1.0))
        cima = assi[-1][0]
        su = (assi[-1][0] - assi[-2][0]).normalized()
        testa = r.uniform(0.0095, 0.0145) * (0.75 if secco else 1)
        for k, (n_f, largo) in enumerate(((15, 0.0175), (8, 0.0225), (3, 0.0310))):
            for j in range(n_f):
                z = 1 - 1.25 * (j + 0.4) / n_f
                a = j * 2.39996 + i
                q = math.sqrt(max(1 - z * z, 0))
                m = Vector((q * math.cos(a), q * math.sin(a), z)); m.rotate(SU.rotation_difference(su))
                c = cima + su * testa * 0.3 + m * testa * r.uniform(0.72, 1.12)
                m = (m + a_caso(r) * (0.55, 0.40, 0.2)[k]).normalized()  # ogni fiorellino guarda un po' dove vuole
                lato = m.cross(a_caso(r)).normalized(); alto = m.cross(lato)
                h = largo * r.uniform(0.85, 1.1) * (0.72 if secco else 1) / 2
                P.foglia(k, [(c - alto * h, (m - alto * 0.3).normalized(), lato), (c + alto * h, (m + alto * 0.3).normalized(), lato)], h * 2,
                         "fiore_secco" if secco else ("fiore_a", "fiore_b")[j % 2], r.uniform(0.62, 1.20) * (0.72 + 0.33 * z), 0.0, (1.0, 1.0), (0.35 + 0.65 * max(z, 0),) * 2)
    P.finisci()


def finocchio(nome, seme, R, gambi):
    """Foglie carnose che si aprono a tre e ancora a tre, lucide, ricadenti dalla fessura."""
    r, P = np.random.default_rng(seme), Pianta(nome)
    for i in range(gambi):
        a, su = r.uniform(-1.5, 1.5), r.uniform(-0.35, 1.0)
        d = Vector((math.sin(a) * 1.0, -math.cos(a) * 0.9 - 0.25, su)).normalized()
        l = R * r.uniform(0.35, 0.95)
        eta = 0.9 if r.random() < 0.05 else r.uniform(0, 0.18)
        tono = r.uniform(1.25, 1.95)
        gambo = curva((r.normal(0, 0.012), -0.004, r.normal(0, 0.006)), d, l, 5, -SU * 0.55, r, 0.18)
        for k in range(3):
            P.foglia(k, (gambo, gambo[::2] + gambo[-1:], [gambo[0], gambo[-1]])[k], 0.0032 * (1, 1.2, 1.6)[k], "stelo", 1.5, 0, (0, 0.5), (0.10, 0.85), 1, 0.3)
        nodi = [(gambo[3], 0.8), (gambo[-1], 1.0)] if l > 0.09 else [(gambo[-1], 1.0)]
        for (p, n, lato), scala in nodi:
            avanti = n.cross(lato).normalized()
            avanti = avanti if avanti.dot(gambo[-1][0] - gambo[0][0]) > 0 else -avanti
            for b in (-1, 0, 1):
                db = (avanti * (1.0 if b == 0 else 0.55) + lato * b * 0.85 + n * r.normal(0.1, 0.25)).normalized()
                ramo = curva(p, db, R * r.uniform(0.11, 0.19) * scala, 2, SU * 0.25, r, 0.1)
                P.foglia(0, ramo, 0.0028, "stelo", 1.7, 0, (0.5, 0.65), (0.8, 0.95), 1, 0.3)
                q, m, s = ramo[-1]
                av = (ramo[-1][0] - ramo[0][0]).normalized()
                for g in (-1, 0, 1):
                    dg = (av * (1.0 if g == 0 else 0.50) + s * g * 0.88 + m * r.normal(0.12, 0.22)).normalized()
                    lf = R * r.uniform(0.13, 0.22) * scala * (1.12 if g == 0 else 1)
                    seme_f = int(r.integers(1 << 30))
                    for k in range(3):
                        if k == 2 and g != 0:
                            continue
                        assi = curva(q if k < 2 else p, dg if k < 2 else db, lf * (1, 1, 1.5)[k], (4, 2, 1)[k], SU * 0.75 - av * 0.1, np.random.default_rng(seme_f), 0.10)
                        P.foglia(k, assi, lf * 0.165 * (1, 1.15, 2.6)[k], "carnosa", tono * r.uniform(0.85, 1.15), eta, (0.65, 1.0), (0.65, 1.0), (2, 1, 1)[k], (0.45, 0.0, 0.0)[k], 0.2)
    P.finisci()


def felce(nome, seme, R, fronde):
    """Fronde arcuate con foglioline spesse e lucide a coppie sulla costa bruna."""
    r, P = np.random.default_rng(seme), Pianta(nome)
    for i in range(fronde):
        a = -1.45 + 2.9 * (i + r.uniform(0.2, 0.8)) / fronde
        d = Vector((math.sin(a), -r.uniform(0.30, 1.0), 0.55 + 1.25 * math.cos(a) * r.uniform(0.6, 1.0))).normalized()
        l = R * r.uniform(0.6, 1.0)
        passi = 10
        asse = curva((r.normal(0, 0.008), -0.004, 0), d, l, passi, -SU * r.uniform(0.25, 0.8) - Vector((0, 0.3, 0)), r, 0.08)
        eta = 0.95 if r.random() < 0.08 else r.uniform(0, 0.15)
        tono = r.uniform(1.35, 1.95)
        for k in range(3):
            P.foglia(k, (asse, asse[::2], [asse[0], asse[5], asse[-1]])[k], 0.0024 * (1, 1.2, 1.5)[k], "stelo", 0.75, 0, (0, 0.6), (0.2, 0.9), 1, 0.3)
        coppie = max(int(l / 0.0128), 8)
        for j in range(coppie):
            t = 0.16 + 0.82 * j / (coppie - 1)
            u = t * passi
            b = min(int(u), passi - 1)
            p = asse[b][0].lerp(asse[b + 1][0], u - b)
            n, s = asse[b][1], asse[b][2]
            n = n if n.y < 0.3 or n.z > 0 else -n
            av = (asse[b + 1][0] - asse[b][0]).normalized()
            lung = 0.029 * (R / 0.20) ** 0.5 * (min(t / 0.30, 1) ** 0.5) * (1 - max(t - 0.45, 0) / 0.62) ** 0.9 * r.uniform(0.9, 1.1)
            for v in (-1, 1):
                dp = (s * v + av * (0.30 + 0.5 * t) + n * r.normal(0.10, 0.10)).normalized()
                lp = dp.cross(n).normalized()
                m = lp.cross(dp).normalized()
                m = m if m.dot(n) > 0 else -m
                pezzo = "pinna_" + "abc"[int(r.integers(3))]
                for k in range(3):
                    if k == 2 and j % 2:
                        continue
                    passi_f = (3, 1, 1)[k]
                    assi = [(p + dp * lung * q / passi_f - m * lung * 0.16 * (q / passi_f) ** 2 + m * 0.001, (m + dp * 0.35 * q / passi_f).normalized(), lp) for q in range(passi_f + 1)]
                    P.foglia(k, assi, lung * 0.58 * (1, 1, 1.9)[k], pezzo, tono * r.uniform(0.9, 1.1), eta, (0.05 + 0.5 * t, 0.1 + 0.6 * t), (0.45 + 0.4 * t, 0.7 + 0.3 * t), (2, 1, 1)[k], (0.10, 0, 0)[k], 0.15)
    P.finisci()


def muschio(nome, seme, lungo, quanti):
    """Fila di cuscinetti lungo una fuga, con i fili delle capsule in controluce."""
    r, P = np.random.default_rng(seme), Pianta(nome)
    for i in range(quanti):
        c = Vector((r.uniform(-0.5, 0.5) * lungo, 0.004, r.normal(0, 0.008)))
        raggio = r.uniform(0.008, 0.024) * (1 - 0.5 * abs(c.x) / lungo)
        tono, eta = r.uniform(0.9, 1.6), r.uniform(0, 0.35)
        for k, (n_c, largo) in enumerate(((26, 0.95), (9, 1.5), (3, 2.2))):
            for j in range(n_c):
                z = 1 - 1.0 * (j + 0.3) / n_c
                a, q = j * 2.39996 + i, math.sqrt(max(1 - z * z, 0))
                n = Vector((q * math.cos(a), -z, q * math.sin(a)))
                p = c + Vector((n.x * 1.25, n.y * 0.75, n.z * 0.85)) * raggio
                lato = n.cross(a_caso(r)).normalized(); alto = n.cross(lato); h = raggio * largo * 0.5
                if j % 3 == 1:  # uno su tre sta ritto: il profilo e' di ciuffi, non di sasso liscio
                    p, alto = p + n * h * 0.35, (n + alto * 0.35).normalized()
                P.foglia(k, [(p - alto * h, (n - alto * 0.3).normalized(), lato), (p + alto * h, (n + alto * 0.3).normalized(), lato)], h * 2, ("muschio_a", "muschio_b")[j % 2],
                         tono * r.uniform(0.8, 1.2), eta, (0, 0), (0.45 + 0.55 * z,) * 2)
        if r.random() < 0.65:
            for j in range(int(r.integers(8, 20))):
                p = c + Vector((r.normal(0, 0.6), -0.45, r.normal(0, 0.4))) * raggio
                l = r.uniform(0.012, 0.022)
                s_ = int(r.integers(1 << 30))
                for k in range(2):
                    if k and j % 2:
                        continue
                    P.foglia(k, curva(p, (r.normal(0, 0.35), -0.6, 0.75), l, (3, 1)[k], SU * 0.5, np.random.default_rng(s_), 0.1), 0.0030 * (1, 1.6)[k], "seta", r.uniform(0.8, 1.2), 0, (0, 0.35), (0.4, 1.0))
    P.finisci()


for i, (R, fiori) in enumerate(((0.120, 48), (0.170, 84), (0.085, 20))):
    armeria("armeria_" + "abc"[i], 11 + i, R, fiori)
for i, (R, gambi) in enumerate(((0.18, 32), (0.24, 46), (0.13, 18))):
    finocchio("finocchio_" + "abc"[i], 21 + i, R, gambi)
for i, (R, fronde) in enumerate(((0.19, 19), (0.25, 26), (0.13, 12))):
    felce("felce_" + "abc"[i], 31 + i, R, fronde)
for i, (lungo, quanti) in enumerate(((0.26, 30), (0.46, 54), (0.11, 12))):
    muschio("muschio_" + "abc"[i], 41 + i, lungo, quanti)
bpy.ops.export_scene.gltf(filepath=USCITA, export_format="GLB", export_yup=True, export_materials="EXPORT", export_image_format="NONE", export_vertex_color="ACTIVE", export_tangents=False)
