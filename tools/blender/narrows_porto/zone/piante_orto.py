"""Le quattro piante curative degli orti di The Narrows: due esemplari diversi per ciascuna, con la loro zolla.

    python3 piante_orto.py CARTELLA_USCITA [mano]

Scrive gather_orto_{herbs,tidewort,limpetwort,holly}_{a,b}.glb, i mazzetti che Wren coglie (gather_orto_*_mano.glb, i soli con
`mano`) e il foglio di venature (tono e rilievi) che GatherPoint stende
su tutte. Disegnate guardando piante vere (piantaggine, cavolo marino, borracina, eringio marittimo) senza usarne i pixel:
foglie con nervature, spessore, orli mossi e rovinati, foglie vecchie in basso. La radice sta nell'origine, il cielo in alto (z).
La limpetwort nasce da una fessura: il muro e' dietro (y positivo), in Godot esce verso +Z.
"""
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from PIL import Image

SU = Vector((0, 0, 1))
CAVOLO, ERINGIO, PIANTAGGINE, GRANA = range(4)  # le quattro colonne del foglio


def foglio(cartella, lato=4096):
    """Il foglio di foglia in quattro colonne (u di traverso, v dalla base alla punta): tono e rilievi, uno solo per tutte le
    piante. La grana e' chiara, da moltiplicare per il colore."""
    r = np.random.default_rng(5)
    w = lato // 4
    u, v = np.meshgrid(np.linspace(-1, 1, w, dtype=np.float32), np.linspace(0, 1, lato, dtype=np.float32))

    def rumore(passo, seme):
        g = np.random.default_rng(seme).random((lato // passo + 2, w // passo + 2)).astype(np.float32)
        i, j = np.linspace(0, lato / passo, lato), np.linspace(0, w / passo, w)
        a, b, f, h = i.astype(int), j.astype(int), (i % 1).astype(np.float32)[:, None], (j % 1).astype(np.float32)
        return (g[a][:, b] * (1 - h) + g[a][:, b + 1] * h) * (1 - f) + (g[a + 1][:, b] * (1 - h) + g[a + 1][:, b + 1] * h) * f

    tono, rilievo = [], []
    for k in range(4):
        grana = 0.5 * rumore(192, 10 + k) + 0.3 * rumore(48, 20 + k) + 0.2 * rumore(10, 30 + k)
        storto = 0.10 * (rumore(320, 40 + k) - 0.5)
        costa = np.exp(-(((u + storto * 0.4) / (0.055 * (1.15 - v))) ** 2))
        nervi = np.zeros_like(u)
        if k in (CAVOLO, ERINGIO):
            for passo, largo, forza in ((5.5, 0.055, 1.0), (17, 0.10, 0.45)):
                fase = (v - np.abs(u) * 0.50 + storto) * passo
                nervi = np.maximum(nervi, forza * np.exp(-((((fase % 1) - 0.5) / largo) ** 2)) * (1 - 0.6 * np.abs(u)))
        elif k == PIANTAGGINE:
            for x in (-0.62, -0.32, 0.32, 0.62):
                nervi = np.maximum(nervi, np.exp(-(((u - x * np.sin(math.pi * (v * 0.86 + 0.08)) + storto * 0.3) / 0.03) ** 2)))
        vene = np.clip(np.maximum(costa, nervi * 0.85), 0, 1)
        if k == GRANA:
            c = 0.84 + 0.32 * (grana - 0.5)
            h = grana * 6
        else:
            c = 0.64 + 0.36 * (grana - 0.5) + (0.40 if k == PIANTAGGINE else 0.46) * vene
            if k == ERINGIO:  # l'orlo chiaro
                c = c + 0.28 * np.clip((np.abs(u) - 0.82) / 0.12, 0, 1)
            c = c * (1 - 0.35 * np.clip((rumore(80, 50 + k) - 0.78) * 7, 0, 1))
            h = vene * 14 + grana * 6
        tono.append(np.clip(c, 0, 1).astype(np.float32))
        rilievo.append(h.astype(np.float32))
    c, h = np.concatenate(tono, 1), np.concatenate(rilievo, 1)
    c = np.clip(c + 0.03 * (r.random(c.shape).astype(np.float32) - 0.5), 0, 1)
    dy, dx = np.gradient(h)
    n = np.dstack([-dx * 0.9, -dy * 0.9, np.ones_like(h)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    Image.fromarray((c[::-1] * 255).astype(np.uint8)).convert("RGB").save(cartella / "venature_orto.png")
    Image.fromarray(((n * 0.5 + 0.5)[::-1] * 255).astype(np.uint8)).save(cartella / "venature_orto_normali.png")


class Cespo:
    def __init__(self, seme):
        self.r = np.random.default_rng(seme)
        self.punti, self.facce, self.uv, self.col = [], [], [], []

    def caso(self, a, b):
        return float(self.r.uniform(a, b))

    def tinta(self, colore, quanto=0.14):
        """Il colore di un pezzo: un poco piu' chiaro o scuro, piu' caldo o freddo degli altri."""
        caldo = self.caso(-1, 1) * colore[1] * quanto * 0.25
        return Vector(colore) * self.caso(1 - quanto, 1 + quanto) + Vector((caldo, 0, -caldo))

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

    def foglia(self, p, dire, lungo, largo, colore, tipo=CAVOLO, piega=0.5, conca=0.2, onda=0.0, denti=0.0, spessore=0.0,
               picciolo=0.12, vecchia=0.0, rotta=0.0, maglia=(17, 9)):
        """Una lamina dalla base `p` verso `dire`: si piega di `piega`, si chiude a doccia di `conca`, ha l'orlo mosso di `onda` e
        i denti di `denti`; `vecchia` la ingiallisce, `rotta` e' la probabilita' di un morso e brucia l'orlo qua e la'."""
        n, m = maglia
        d = Vector(dire).normalized()
        lato = d.cross(SU)
        lato = Vector((1, 0, 0)) if lato.length < 1e-4 else lato.normalized()
        su = lato.cross(d).normalized()
        giro = self.caso(-0.25, 0.25)
        lato, su = lato * math.cos(giro) + su * math.sin(giro), su * math.cos(giro) - lato * math.sin(giro)
        P, uv, col = np.zeros((n, m, 3)), np.zeros((n, m, 2)), np.zeros((n, m, 3))
        q, fase, storta = Vector(p), self.caso(0, 6.28), self.caso(-0.25, 0.25)
        base = self.tinta(colore)
        if vecchia:
            base = base.lerp(Vector((0.17, 0.125, 0.038)), vecchia * self.caso(0.4, 0.85))
        morso = (self.caso(0.45, 0.85), float(self.r.choice((-1.0, 1.0)))) if self.r.random() < rotta else None
        for i in range(n):
            t = i / (n - 1)
            corpo = max(0.0, (t - picciolo) / (1 - picciolo))
            w = largo * (math.sin(math.pi * min(corpo * 0.90 + 0.06, 1)) ** 0.75) if corpo > 0 else 0.0
            w = max(w, largo * 0.09) if i < n - 1 else largo * 0.03
            for j in range(m):
                s = j / (m - 1) * 2 - 1
                dente = denti and 0 < i < n - 1 and abs(s) > 0.7 and i % 3 == 1
                k = w * (1 + denti) if dente else w
                if morso and abs(t - morso[0]) < 0.09 and s * morso[1] > 0.6:
                    k *= 0.55
                alza = conca * abs(k * 0.5 * s) + onda * largo * abs(s) ** 2.2 * math.sin(t * 12 + fase + s)
                alza += 0.012 * largo * math.sin(t * 41 + s * 7) + (denti * largo * 0.18 if dente else 0.0)
                P[i, j] = q + lato * (k * 0.5 * s) + su * alza
                uv[i, j] = ((tipo + 0.5 + s * 0.48) / 4, t)
                c = base.lerp(base * 1.35, t * 0.5)
                secco = math.sin(t * 23 + fase * 2) * math.sin(t * 9 + s * 4 + fase)
                if rotta and abs(s) > 0.72 and secco > 0.55 - 0.4 * vecchia:
                    c = c.lerp(Vector((0.16, 0.085, 0.022)), min(1.0, (secco - 0.1) * 1.3))
                col[i, j] = c * (0.55 + 0.45 * min(1.0, t * 3.2))  # ombra dove le foglie si stringono
            d = (d - SU * piega / (n - 1) * 2 * t + lato * storta / (n - 1)).normalized()
            lato = (lato - d * lato.dot(d)).normalized()
            su = lato.cross(d).normalized()
            q += d * (lungo / (n - 1))
        self.griglia(P, uv, col)
        if spessore:  # il sotto, staccato al centro e unito agli orli, piu' pallido
            gonfio = np.sin(np.linspace(0, math.pi, n))[:, None] * (0.3 + 0.7 * np.sin(np.linspace(0, math.pi, m)))[None, :]
            gonfio[:, (0, -1)] = 0
            sotto = P - np.array(su) * (spessore * gonfio)[..., None]
            self.griglia(sotto[:, ::-1], uv[:, ::-1], col[:, ::-1] * 0.78 + 0.012)

    def stelo(self, punti, raggio, colore, lati=6, fine=0.45):
        punti = [Vector(p) for p in punti]
        P, uv = np.zeros((len(punti), lati + 1, 3)), np.zeros((len(punti), lati + 1, 2))
        col = np.zeros_like(P) + colore
        for i, p in enumerate(punti):
            f = i / max(len(punti) - 1, 1)
            d = (punti[min(i + 1, len(punti) - 1)] - punti[max(i - 1, 0)]).normalized()
            a = d.orthogonal().normalized()
            b = d.cross(a)
            rr = raggio * (1 - (1 - fine) * f)
            for j in range(lati + 1):
                g = j / lati * math.tau
                P[i, j] = p + (a * math.cos(g) + b * math.sin(g)) * rr
                uv[i, j] = ((GRANA + 0.1 + 0.8 * j / lati) / 4, f)
            col[i] *= 0.6 + 0.4 * min(1.0, f * 2.5)
        self.griglia(P, uv, col)

    def arco(self, a, b, alza, passi=7, vaga=0.01):
        """I punti di un gambo da `a` a `b`, inarcato e un poco storto."""
        a, b = Vector(a), Vector(b)
        punti = []
        for i in range(passi + 1):
            scarto = Vector((self.caso(-vaga, vaga), self.caso(-vaga, vaga), 0)) if 0 < i < passi else Vector()
            punti.append(a.lerp(b, i / passi) + SU * alza * math.sin(math.pi * i / passi) + scarto)
        return punti

    def chicco(self, c, asse, lungo, grosso, colore, giri=(5, 6), punta=None):
        """Un ellissoide lungo `asse`: foglioline grasse, fiori in boccio, sassi."""
        asse = Vector(asse).normalized()
        a = asse.orthogonal().normalized()
        b = asse.cross(a)
        n, m = giri
        P, uv, col = np.zeros((n, m + 1, 3)), np.zeros((n, m + 1, 2)), np.zeros((n, m + 1, 3))
        base = self.tinta(colore, 0.18)
        cima = Vector(punta) if punta else base * 1.3
        for i in range(n):
            t = i / (n - 1)
            f = math.sin(math.pi * (0.04 + 0.92 * t))
            for j in range(m + 1):
                g = j / m * math.tau
                P[i, j] = Vector(c) + asse * (lungo * (t - 0.5)) + (a * math.cos(g) + b * math.sin(g)) * grosso * f
                uv[i, j] = ((GRANA + 0.1 + 0.8 * j / m) / 4, t * 0.2 + 0.3)
                col[i, j] = base.lerp(cima, max(0.0, t - 0.35) * 1.5)
        self.griglia(P, uv, col)

    def zolla(self, raggio, erba=0):
        """La terra smossa al piede, scura verso il centro, con sassolini, foglie cadute e fili d'erba: la pianta non sembra appoggiata."""
        n, m = 9, 49
        P, uv, col = np.zeros((n, m, 3)), np.zeros((n, m, 2)), np.zeros((n, m, 3))
        fase = self.caso(0, 6.28)
        for i in range(n):
            t = i / (n - 1)
            for j in range(m):
                g = (j % (m - 1)) / (m - 1) * math.tau
                orlo = 0.82 * raggio * t * (1 + 0.22 * math.sin(3 * g + fase) + 0.12 * math.sin(7 * g) + (0.14 * math.sin(17 * g + fase) + 0.09 * math.sin(29 * g)) * t)
                P[i, j] = (orlo * math.cos(g), orlo * math.sin(g), 0.028 * (1 - t**2) - 0.006 * t + 0.006 * math.sin(g * 13 + t * 23) * math.sin(g * 7 - t * 11) * (i > 0))
                uv[i, j] = ((GRANA + 0.1 + 0.8 * j / (m - 1)) / 4, t)
                col[i, j] = Vector((0.018, 0.012, 0.007)).lerp(Vector((0.062, 0.040, 0.022)), t**1.5) * self.caso(0.6, 1.4)
        self.griglia(P[:, ::-1], uv, col[:, ::-1])
        for _ in range(110):  # le zolle di terra smossa
            a, d = self.caso(0, 6.28), raggio * math.sqrt(self.caso(0, 1))
            self.chicco((d * math.cos(a), d * math.sin(a), 0.028 * (1 - min(1.0, d / raggio) ** 2)), (math.cos(a * 5), math.sin(a * 3), self.caso(-0.3, 0.3)),
                        self.caso(0.012, 0.028), self.caso(0.004, 0.010), (0.040, 0.025, 0.013), (3, 4))
        for _ in range(12):
            a, d = self.caso(0, 6.28), raggio * self.caso(0.3, 1.1)
            self.chicco((d * math.cos(a), d * math.sin(a), 0.012), (math.cos(a * 3), math.sin(a * 3), 0.2), self.caso(0.014, 0.032), self.caso(0.005, 0.010), (0.11, 0.095, 0.075), (4, 5))
        for _ in range(6):
            a, d = self.caso(0, 6.28), raggio * self.caso(0.4, 0.9)
            self.foglia((d * math.cos(a), d * math.sin(a), 0.03), (math.cos(a + 1.3), math.sin(a + 1.3), 0.05), self.caso(0.04, 0.07), 0.026, (0.22, 0.12, 0.030),
                        piega=0.15, conca=0.5, onda=0.2, vecchia=0.6, rotta=1.0, maglia=(7, 5))
        for _ in range(erba):
            a, d = self.caso(0, 6.28), raggio * self.caso(0.65, 1.05)
            for _ in range(6):
                piede = (d * math.cos(a) + self.caso(-0.01, 0.01), d * math.sin(a) + self.caso(-0.01, 0.01), 0)
                self.foglia(piede, (self.caso(-0.5, 0.5), self.caso(-0.5, 0.5), 1), self.caso(0.05, 0.11), 0.007, (0.13, 0.17, 0.045), PIANTAGGINE,
                            piega=0.7, conca=0.5, picciolo=0.0, vecchia=self.caso(0, 0.9), maglia=(6, 3))

    def salva(self, nome, cartella):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        me = bpy.data.meshes.new(nome)
        me.from_pydata(self.punti, [], self.facce)
        cicli = np.zeros(len(me.loops), int)
        me.loops.foreach_get("vertex_index", cicli)
        me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.array(self.uv)[cicli].astype(np.float32).ravel())
        rgba = np.c_[np.clip(np.array(self.col)[cicli], 0, 1), np.ones(len(cicli))]
        me.color_attributes.new("Color", "FLOAT_COLOR", "CORNER").data.foreach_set("color", rgba.astype(np.float32).ravel())
        for p in me.polygons:
            p.use_smooth = True
        # il foglio di venature lo mette GatherPoint: uno per tutte le piante, non uno dentro ogni modello
        mat = bpy.data.materials.new("foglia_orto")
        mat.use_nodes = True
        mat.use_backface_culling = False
        mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.72
        me.materials.append(mat)
        o = bpy.data.objects.new(nome, me)
        bpy.context.collection.objects.link(o)
        bpy.ops.export_scene.gltf(filepath=str(cartella / f"{nome}.glb"), export_format="GLB", export_yup=True, export_vertex_color="ACTIVE", export_tangents=True)
        print(nome, sum(len(p.vertices) - 2 for p in me.polygons), "triangoli")


def verso(a, su):
    return (math.cos(a), math.sin(a), su)


def herbs(seme):
    """Piantaggine da taglio: rosette schiacciate di foglie a coste, spighe su steli nudi, ognuna alta a modo suo."""
    C = Cespo(seme)
    C.zolla(0.24, erba=9)
    rosette = [(0, 0, 1.0)] + [(C.caso(0.11, 0.17) * s, C.caso(-0.10, 0.12), C.caso(0.55, 0.8)) for s in (1, -1)[: 2 - (seme > 100)]]
    for cx, cy, k in rosette:
        giro = C.caso(0, 6.28)
        for i in range(13):
            a, t = giro + i * 2.4 + C.caso(-0.2, 0.2), i / 12
            C.foglia((cx, cy, 0.025 + 0.02 * t), verso(a, 0.15 + 1.3 * t**1.5), C.caso(0.13, 0.21) * k * (1 - 0.3 * t), C.caso(0.060, 0.085) * k, (0.095, 0.175, 0.058),
                     PIANTAGGINE, piega=0.55 - 0.3 * t, conca=C.caso(0.2, 0.6), onda=0.06, picciolo=0.22, vecchia=(0.9 if i < 3 else 0.0), rotta=0.6, spessore=0.002)
        for _ in range(int(C.caso(2, 5) * k + 0.5)):
            a, h, fuori = C.caso(0, 6.28), C.caso(0.16, 0.38) * (0.6 + 0.4 * k), C.caso(0.01, 0.11)
            cima = Vector((cx + math.cos(a) * fuori, cy + math.sin(a) * fuori, h))
            gambo = C.arco((cx, cy, 0.02), cima, C.caso(0.01, 0.04))
            spiga(C, gambo)
    return C


def spiga(C, gambo):
    """La spiga della piantaggine in cima al suo stelo nudo."""
    C.stelo(gambo, 0.004, (0.13, 0.17, 0.065))
    cima, su = gambo[-1], (gambo[-1] - gambo[-2]).normalized()
    alta, secca = C.caso(0.045, 0.085), C.r.random() < 0.25
    C.stelo([cima, cima + su * alta], 0.006, (0.20, 0.15, 0.08), fine=0.3)
    for j in range(70):
        z, g = j / 70, j * 2.39996
        raggio = 0.0085 * (1 - 0.55 * z)
        fuori_ = Vector((math.cos(g), math.sin(g), 0))
        colore = (0.24, 0.15, 0.07) if secca or z < 0.2 else (0.52, 0.42, 0.30)
        C.chicco(cima + su * (z * alta) + fuori_ * raggio, fuori_ + su * 0.6, 0.007, 0.0028, colore, (3, 4))
        if not secca and 0.3 < z < 0.6 and j % 4 == 0:  # gli stami che sporgono
            piede = cima + su * (z * alta) + fuori_ * raggio
            C.stelo([piede, piede + su * 0.006 + fuori_ * 0.011], 0.0006, (0.55, 0.42, 0.50), lati=3)


def tidewort(seme):
    """Cavolo di marea: foglie larghe, grasse e increspate, grigio verde con le coste pallide, a cespo aperto; mazzi di
    fiorellini rosso cupo su steli ramificati, di lato."""
    C = Cespo(seme)
    C.zolla(0.24)
    quante = 18 if seme < 100 else 23
    giro = C.caso(0, 6.28)
    for i in range(quante):
        a, t = giro + i * 2.4 + C.caso(-0.2, 0.2), i / (quante - 1)
        vecchia = 0.9 if i < 3 else 0.0
        verde = Vector((0.115, 0.195, 0.150)).lerp(Vector((0.180, 0.260, 0.220)), t)
        C.foglia((math.cos(a) * 0.035 * (1 - t), math.sin(a) * 0.035 * (1 - t), 0.035 + 0.09 * t), verso(a, -0.02 + 2.0 * t**1.6 + C.caso(-0.1, 0.15) + (0.1 if vecchia else 0.25)),
                 C.caso(0.16, 0.26) * (1 - 0.45 * t), C.caso(0.105, 0.155) * (1 - 0.35 * t), verde, CAVOLO,
                 piega=0.55 - 0.4 * t, conca=C.caso(0.3, 0.7), onda=C.caso(0.08, 0.13), denti=0.0, spessore=0.007, picciolo=0.16, vecchia=vecchia, rotta=0.55, maglia=(21, 11))
    for i in range(3 if seme < 100 else 5):
        a, fuori, h = giro + i * 1.9 + C.caso(-0.4, 0.4), C.caso(0.05, 0.13), C.caso(0.19, 0.32)
        cima = Vector((math.cos(a) * fuori, math.sin(a) * fuori, h))
        gambo = C.arco((0, 0, 0.05), cima, C.caso(0.02, 0.06))
        fiori_di_cavolo(C, gambo)
    return C


def fiori_di_cavolo(C, gambo):
    """Il fusto del cavolo di marea con il suo mazzo di fiorellini rosso cupo."""
    cima = gambo[-1]
    C.stelo(gambo, 0.0065, (0.15, 0.17, 0.11))
    for _ in range(5):
        punta = cima + Vector((C.caso(-0.045, 0.045), C.caso(-0.045, 0.045), C.caso(-0.004, 0.038)))
        C.stelo(C.arco(gambo[-3], punta, 0.008, 4, 0.004), 0.0022, (0.17, 0.16, 0.09), lati=4)
        for f in range(9):
            c = punta + Vector((C.caso(-0.017, 0.017), C.caso(-0.017, 0.017), C.caso(-0.006, 0.010)))
            if f < 6:
                g0 = C.caso(0, 6.28)
                for k in range(4):
                    g = g0 + k * math.tau / 4
                    C.foglia(c, (math.cos(g), math.sin(g), 0.45), 0.0105, 0.0085, (0.30, 0.030, 0.035), GRANA, piega=0.5, conca=0.4, picciolo=0.0, maglia=(4, 3))
                C.chicco(c + Vector((0, 0, 0.003)), SU, 0.004, 0.0022, (0.45, 0.27, 0.03), (3, 4))
            else:
                C.chicco(c, SU, 0.008, 0.0036, (0.17, 0.028, 0.040), (4, 4))


def limpetwort(seme):
    """Cuscino di borracina nella fessura: muschio scuro, centinaia di foglioline grasse verde oliva, alcune arrossate, stelline
    giallo caldo sopra e due o tre rametti che ricadono."""
    C = Cespo(seme)
    rx, rz = (0.25, 0.12) if seme < 100 else (0.19, 0.16)

    def fronte(x, z):
        return -0.012 - 0.075 * max(0.0, 1 - (x / rx) ** 2 - (z / rz) ** 2) ** 0.6

    for _ in range(240):  # il muschio e le radici dentro la fessura
        x, z = np.clip(C.r.normal(0, rx * 0.45), -rx * 0.8, rx * 0.8), np.clip(C.r.normal(0, rz * 0.25), -rz * 0.4, rz * 0.4)
        C.chicco((x, C.caso(-0.02, 0.012), z), (C.caso(-1, 1), C.caso(-0.3, 0.3), C.caso(-1, 1)), C.caso(0.02, 0.045), C.caso(0.010, 0.020), (0.055, 0.075, 0.018), (3, 5))
    rami = []
    for _ in range(230):
        x, z = C.r.normal(0, rx * 0.48), C.r.normal(0, rz * 0.45)
        if (x / rx) ** 2 + (z / rz) ** 2 < 1.05:
            rami.append((Vector((x, fronte(x, z) * C.caso(0.7, 1.05), z)), Vector((x / rx * 0.7, -1, z / rz * 0.7 + 0.25))))
    for _ in range(2 if seme < 100 else 3):
        x, z = C.caso(-rx * 0.7, rx * 0.7), -rz * 0.5
        punti = [Vector((x, -0.03, z))]
        for _ in range(int(C.caso(5, 11))):
            x, z = x + C.caso(-0.014, 0.014), z - C.caso(0.018, 0.028)
            punti.append(Vector((x, -C.caso(0.015, 0.05), z)))
            for _ in range(2):
                rami.append((punti[-1] + Vector((C.caso(-0.012, 0.012), -0.006, C.caso(-0.008, 0.008))), Vector((C.caso(-0.6, 0.6), -1, C.caso(-0.5, 0.5)))))
        C.stelo(punti, 0.0028, (0.12, 0.065, 0.030), lati=4)
    for i, (p, asse) in enumerate(rami):
        asse = asse.normalized()
        a = asse.orthogonal().normalized()
        b = asse.cross(a)
        rametto_grasso(C, p, asse, i, C.r.random() > 0.72)
        if i % 4 == 0 and p.z > -rz * 0.55:
            f = p + asse * 0.026 + Vector((0, 0, 0.004))
            C.stelo([p + asse * 0.006, f], 0.0014, (0.16, 0.14, 0.03), lati=3)
            for fiore in range(1 + int(C.r.random() < 0.4)):
                f2 = f + a * (fiore * 0.015)
                for q in range(5):
                    g = q * math.tau / 5 + i
                    C.foglia(f2, asse * 0.35 + a * math.cos(g) + b * math.sin(g), 0.0125, 0.0062, (0.74, 0.47, 0.015), GRANA, piega=0.0, conca=0.3, picciolo=0.0, maglia=(5, 3))
                C.chicco(f2 + asse * 0.003, asse, 0.005, 0.003, (0.55, 0.28, 0.01), (3, 4))
    return C


def holly(seme):
    """Eringio del porto: foglie coriacee grigio verdi con coste e orli pallidi e spine, fusti rigidi ramificati, e solo le teste
    blu acciaio, ognuna col suo collare di brattee appuntite."""
    C = Cespo(seme)
    C.zolla(0.21, erba=5)
    verde, spina = (0.125, 0.180, 0.130), (0.20, 0.25, 0.21)
    giro = C.caso(0, 6.28)
    for i in range(11 if seme < 100 else 13):
        a = giro + i * 2.4 + C.caso(-0.2, 0.2)
        C.foglia((0, 0, 0.03), verso(a, C.caso(0.15, 0.85)), C.caso(0.13, 0.22), C.caso(0.085, 0.125), verde, ERINGIO, piega=C.caso(0.35, 0.7), conca=0.45, onda=0.20,
                 denti=0.55, spessore=0.004, picciolo=0.25, vecchia=(0.85 if i < 3 else 0.0), rotta=0.5)
    for i in range(6 if seme < 100 else 4):
        a, fuori = giro + i * 2.4 + 0.5, C.caso(0.02, 0.15)
        h = C.caso(0.24, 0.50) if seme < 100 else C.caso(0.20, 0.36)
        cima = Vector((math.cos(a) * fuori, math.sin(a) * fuori, h))
        gambo = C.arco((0, 0, 0.02), cima, C.caso(0.0, 0.04), 8, 0.012)
        C.stelo(gambo, 0.0075, (0.14, 0.19, 0.16))
        for nodo in (3, 5):
            for j in range(2):
                g = a + j * 3.1 + nodo
                C.foglia(gambo[nodo], verso(g, C.caso(0.2, 0.7)), C.caso(0.05, 0.09), 0.050, verde, ERINGIO, piega=0.4, conca=0.5, denti=0.8, onda=0.2, spessore=0.002,
                         picciolo=0.0, maglia=(11, 7))
        teste = [cima]
        if h > 0.30:
            lato = cima + Vector((C.caso(-0.07, 0.07), C.caso(-0.07, 0.07), C.caso(-0.07, -0.02)))
            C.stelo(C.arco(gambo[5], lato, 0.02, 5, 0.005), 0.004, (0.14, 0.19, 0.18))
            teste.append(lato)
        for k, t in enumerate(teste):
            testa_spinosa(C, t, C.caso(0.85, 1.15) * (1 - 0.25 * k), spina)
    return C


def testa_spinosa(C, t, grande, spina):
    """La testa blu acciaio dell'eringio con il suo collare di brattee."""
    for j in range(8):
        g = j * math.tau / 8 + C.caso(-0.2, 0.2)
        C.foglia(t - SU * 0.014 * grande, verso(g, C.caso(-0.05, 0.3)), C.caso(0.045, 0.065) * grande, 0.014, spina, ERINGIO, piega=0.1, conca=0.7, denti=0.9,
                 picciolo=0.0, maglia=(8, 5))
    C.chicco(t, SU, 0.036 * grande, 0.0175 * grande, (0.075, 0.100, 0.175), (7, 10))
    for j in range(90):
        z = 1 - 1.7 * (j + 0.5) / 90
        q, g = math.sqrt(max(1 - z * z, 0)), j * 2.39996
        n = Vector((q * math.cos(g), q * math.sin(g), z))
        C.chicco(t + Vector((n.x * 0.0185, n.y * 0.0185, n.z * 0.018)) * grande, n, 0.0085, 0.0028, (0.070, 0.115, 0.245), (3, 4), punta=(0.26, 0.34, 0.52))


def rametto_grasso(C, p, asse, giro, rosso):
    """Otto foglioline grasse attorno alla punta di un rametto di borracina."""
    asse = asse.normalized()
    a = asse.orthogonal().normalized()
    b = asse.cross(a)
    for k in range(8):
        g, t = k * 2.4 + giro, k / 7
        d = (asse * (0.25 + t) + (a * math.cos(g) + b * math.sin(g)) * (1.05 - 0.8 * t)).normalized()
        C.chicco(p + d * 0.008, d, C.caso(0.013, 0.019), 0.0058, (0.125, 0.165, 0.028), (4, 4), punta=(0.30, 0.085, 0.022) if rosso else (0.36, 0.34, 0.045))


# I mazzetti: cio' che la mano coglie, a grandezza vera e senza la terra. I gambi si stringono nell'origine, dove chiudono le
# dita. Sono foglie giovani, del colore che le stesse piante hanno al centro del cespo.


def herbs_mano(seme):
    C = Cespo(seme)
    for i in range(7):
        a, t = i * 2.4 + C.caso(-0.2, 0.2), i / 6
        C.foglia((0, 0, -0.03), verso(a, 1.3 + 1.2 * t), C.caso(0.16, 0.21), C.caso(0.050, 0.066), (0.13, 0.235, 0.078), PIANTAGGINE, piega=0.35, conca=0.4,
                 onda=0.06, picciolo=0.30, rotta=0.3, spessore=0.002)
    for i in range(3):
        a = i * 2.1 + 0.6
        spiga(C, C.arco((0, 0, -0.03), (math.cos(a) * 0.05, math.sin(a) * 0.05, C.caso(0.15, 0.20)), 0.01))
    return C


def tidewort_mano(seme):
    C = Cespo(seme)
    for i in range(6):
        a, t = i * 2.4 + C.caso(-0.2, 0.2), i / 5
        C.foglia((0, 0, -0.03), verso(a, 1.0 + 1.3 * t), C.caso(0.15, 0.20), C.caso(0.085, 0.110), (0.205, 0.300, 0.245), CAVOLO, piega=0.45 - 0.2 * t, conca=C.caso(0.3, 0.6),
                 onda=C.caso(0.08, 0.13), spessore=0.005, picciolo=0.28, rotta=0.3, maglia=(21, 11))
    for i in range(2):
        a = i * 2.6 + 1.0
        fiori_di_cavolo(C, C.arco((0, 0, -0.03), (math.cos(a) * 0.04, math.sin(a) * 0.04, 0.17 + 0.03 * i), 0.01))
    return C


def limpetwort_mano(seme):
    C = Cespo(seme)
    for i in range(7):
        a = i * 2.4
        gambo = C.arco((0, 0, -0.03), (math.cos(a) * C.caso(0.02, 0.06), math.sin(a) * C.caso(0.02, 0.06), C.caso(0.06, 0.12)), 0.006, 6, 0.004)
        C.stelo(gambo, 0.0028, (0.14, 0.085, 0.040), lati=5)
        for j, p in enumerate(gambo[2:]):
            su = (gambo[-1] - gambo[-2]).normalized()
            for lato in (0.0, 3.1):
                g = a + j * 1.7 + lato
                rametto_grasso(C, p, su + Vector((math.cos(g), math.sin(g), 0)) * 0.9, i + j, C.r.random() > 0.72)
        rametto_grasso(C, gambo[-1], su, i, False)
        for q in range(5):
            g = q * math.tau / 5 + i
            C.foglia(gambo[-1] + su * 0.018, verso(g, 0.35), 0.0125, 0.0062, (0.74, 0.47, 0.015), GRANA, piega=0.0, conca=0.3, picciolo=0.0, maglia=(5, 3))
    return C


def holly_mano(seme):
    C = Cespo(seme)
    verde, spina = (0.185, 0.265, 0.195), (0.25, 0.31, 0.26)
    for i in range(3):
        a = i * 2.2 + C.caso(-0.2, 0.2)
        gambo = C.arco((0, 0, -0.03), (math.cos(a) * 0.055, math.sin(a) * 0.055, 0.15 + 0.03 * i), 0.008, 8, 0.004)
        C.stelo(gambo, 0.0055, (0.17, 0.23, 0.19))
        for nodo in (3, 5, 6):
            for j in range(3):
                C.foglia(gambo[nodo], verso(a + j * 2.1 + nodo, C.caso(0.3, 0.8)), C.caso(0.065, 0.095), 0.052, verde, ERINGIO, piega=0.35, conca=0.5, denti=0.7, onda=0.2,
                         spessore=0.002, picciolo=0.0, maglia=(11, 7))
        testa_spinosa(C, gambo[-1], C.caso(0.95, 1.1), spina)
    for i in range(3):
        C.foglia((0, 0, -0.02), verso(i * 2.1 + 1.0, 1.0), C.caso(0.13, 0.16), 0.085, verde, ERINGIO, piega=0.4, conca=0.45, onda=0.20, denti=0.55, spessore=0.004, picciolo=0.3,
                 rotta=0.3)
    return C



if __name__ == "__main__":
    cartella = Path(sys.argv[1]).resolve()
    for nome, fai, seme in (("herbs", herbs_mano, 11), ("tidewort", tidewort_mano, 23), ("limpetwort", limpetwort_mano, 37), ("holly", holly_mano, 51)):
        fai(seme).salva(f"gather_orto_{nome}_mano", cartella)
    if "mano" in sys.argv[2:]:
        sys.exit()
    foglio(cartella)
    for nome, fai, seme in (("herbs", herbs, 11), ("tidewort", tidewort, 23), ("limpetwort", limpetwort, 37), ("holly", holly, 51)):
        for k, lettera in enumerate("ab"):
            fai(seme + k * 100).salva(f"gather_orto_{nome}_{lettera}", cartella)
