"""La cengia sotto le terrazze: roccia, masso caduto, varco, scala dalla banchina, muro della terrazza, scala di corda.

    python3 cengia.py USCITA.glb PIANTE.tres

A che cosa serve: e' la strada bassa per la Cantina del mare. Con l'acqua calma ci si lega una barca, per questo ha gli
anelli e le cime; quando il mare si e' preso un pezzo di roccia e' rimasto il varco da saltare. Il masso viene dalla
nicchia che si vede sopra di lui. Chi lavora alle reti cala la scala di corda dalla terrazza per non fare il giro.
La roccia e' quella della rupe (`narrows_porto_verde/rupe_strati.py`), nello stesso posto del mondo: gli strati continuano.
Le misure vengono da zone_grigio.json: dove Wren mette i piedi la forma segue il grigio entro tre centimetri.
"""
import json
import math
import sys
from pathlib import Path

import bpy  # prima di bmesh: e' lui che lo porta con se'
import bmesh
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

QUI = Path(__file__).parent
sys.path[:0] = [str(QUI.parent), str(QUI.parent.parent / "narrows_porto_verde")]
import gru_ruota as gr  # noqa: E402
import pezzi_veri as pv  # noqa: E402
import riva  # noqa: E402
import rupe_strati as st  # noqa: E402
from gru_ruota import FERRO, QUERCIA, borchia  # noqa: E402
from pezzi_veri import Cantiere, tinta_pietra  # noqa: E402
from rupe_strati import frattale, rumore, sfuma  # noqa: E402

CANAPA = gr.CANAPA * 0.78  # qui ci arriva l'onda: piu' scura di quella della gru
DATI = json.loads((QUI.parents[3] / "src/levels/narrows_porto/data/zone_grigio.json").read_text())
CENGIA, BANCHINA, TERRAZZA, PEDATA, GRADINI = 0.5, 3.5, 10.5, 0.28, 17
MURO = 5.0  # la faccia del muro della terrazza verso il mare
SUD = 17.6  # e quella verso la banchina
SCALA_Y, CAMPATA = 28.0, 0.3  # la scala di corda, e quanto distano i pioli
SX0, SX1, SY = 1.5, 4.2, 14.48  # la scala dalla banchina: fianchi e piede
LONTANO = -5.0  # sotto, l'acqua non fa piu' vedere niente
VARCO = (35.8, 37.6)
# fin dove arriva la roccia viva sul muro della terrazza: (y, quota) a ovest, (x, quota) a sud
OVEST = np.array([(17.0, 2.9), (19.0, 3.6), (20.6, 4.9), (22.2, 5.7), (23.8, 5.2), (25.4, 3.7), (26.7, 1.5), (29.2, 1.3), (30.2, 3.0), (31.6, 5.2), (33.6, 7.2)])
FIANCO = np.array([(4.0, 3.0), (6.5, 2.2), (9.0, 1.3), (12.0, 0.8), (24.5, 0.6)])
ANELLI = ((19.2, 1.75), (31.0, 1.75))  # dove si legano le barche: (y, quota)
DOCCIONI = (19.8, 24.4, 31.2)


def godot(p):
    p = np.asarray(p, float)
    return np.stack([p[..., 0], p[..., 2], -p[..., 1]], -1)


def blender(p):
    p = np.asarray(p, float)
    return np.stack([p[..., 0], -p[..., 2], p[..., 1]], -1)


def cubo(bm, x0, x1, y0, y1, z0, z1, gira=None):
    m = Matrix.Translation(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    bmesh.ops.create_cube(bm, size=1, matrix=m @ (gira or Matrix()) @ Matrix.Diagonal((x1 - x0, y1 - y0, z1 - z0, 1)))


def grigi(bm, *nomi):
    for p in DATI["pezzi"]:
        if p["nome"] in nomi:
            vv = [bm.verts.new(q) for q in blender(np.array(p["vertici"]).reshape(-1, 3))]
            for f in np.array(p["facce"]).reshape(-1, 3):
                try:
                    bm.faces.new([vv[i] for i in f])
                except ValueError:
                    pass


def pelle(bm, passo):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("t")
    bm.to_mesh(me)
    bm.free()
    return st.rimaglia(me, passo)


def colora(me, p, fessura, chiaro=1.0):
    tono = np.clip(0.80 + 0.20 * frattale(p, 0.22, 51, 3), 0.5, 1.0) * (1 - 0.42 * fessura) * chiaro
    caldo = 0.5 + 0.5 * rumore(p, 0.13, 61)
    c = np.c_[tono, tono * (0.95 + 0.03 * caldo), tono * (0.88 + 0.08 * caldo), np.ones(len(p))]
    me.color_attributes.new("Color", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.clip(c, 0, 1).astype(np.float32).ravel())


def tratti(me, nome, passo, quanti, lontani, far):
    """Due versioni, da vicino e da lontano, divise negli stessi tratti lunghi `passo` metri lungo la riva."""
    for prefisso, n in (("", quanti), ("Lontano_", lontani)):
        m = st.riduci(me, n)
        p, nn = st.leggi(m)
        colora(m, p, crepe(p, nn) if nome != "Masso" else crepe(gira_masso(p), nn), 1.0 if nome != "Masso" else 1.08)
        z = np.array([sum(p[v][2] for v in q.vertices) / len(q.vertices) for q in m.polygons])
        for k in range(int(math.floor(-52 / passo)), 1):
            tieni = np.floor(z / passo) == k
            if not tieni.any():
                continue
            t = m.copy()
            st.togli(t, lambda c, k=k: np.floor(c[:, 2] / passo) != k)
            pezzo = st.spezza(t, "x", 1000.0)[0] if False else t
            pezzo.polygons.foreach_set("use_smooth", [True] * len(pezzo.polygons))
            pezzo.set_sharp_from_angle(angle=math.radians(38))
            if not pezzo.uv_layers:
                pezzo.uv_layers.new(name="UVMap")
            pezzo.materials.clear()
            pezzo.materials.append(bpy.data.materials.get("rupe") or bpy.data.materials.new("rupe"))
            titolo = f"{nome}{-k}"
            o = bpy.data.objects.new(prefisso + titolo, pezzo)
            bpy.context.scene.collection.objects.link(o)
            far[titolo] = float(math.ceil(20 + max(o.dimensions) / 2))


def crepe(p, n):
    """Le fessure anche sui piani, dove gli strati affiorano di taglio."""
    piano = n[:, 1] > 0.5
    lato = st.rilievo(p, n, rumore, frattale)[2]
    a = st.rilievo(p, np.tile((1.0, 0, 0), (len(p), 1)), rumore, frattale)[2]
    b = st.rilievo(p, np.tile((0, 0, 1.0), (len(p), 1)), rumore, frattale)[2]
    return np.where(piano, np.maximum(a, b) * 0.8, lato)


# ---------------------------------------------------------------- la roccia

def alta_ovest(y):
    return np.interp(y, *OVEST.T)


def roccia(far):
    bm = bmesh.new()
    grigi(bm, "Cengia", "cordolo")
    for n in range(1, GRADINI):  # sotto la scala della banchina
        cubo(bm, SX0 - 0.10, SX1 + 0.10, SY - n * PEDATA - 0.02, SY - (n - 1) * PEDATA, -9.5, CENGIA + (n * (BANCHINA - CENGIA) / GRADINI) - 0.13)
    passo = 0.4
    for y in np.arange(SUD, 33.4, passo):
        cubo(bm, MURO, MURO + 1.2, y, y + passo + 0.01, -9.5, float(alta_ovest(y + passo / 2)))
    for x in np.arange(MURO, 24.0, passo):
        cubo(bm, x, x + passo + 0.01, SUD, SUD + 1.0, -9.5, float(np.interp(x + passo / 2, *FIANCO.T)))
    me = pelle(bm, 0.085)
    st.togli(me, lambda c: c[:, 1] < LONTANO)
    st.togli(me, lambda c: (c[:, 0] > MURO + 0.75) & (c[:, 2] < -SUD - 0.5))
    p, n = st.leggi(me)
    y, z = -p[:, 2], p[:, 1]
    forma, fuori, _ = st.rilievo(p, n, rumore, frattale)
    lato = sfuma(1 - np.abs(n[:, 1]), 0.35, 0.8)
    piatta = n * (1, 0, 1)
    piatta /= np.maximum(np.linalg.norm(piatta, axis=1), 0.2)[:, None]
    spinta = 0.6 * fuori + 0.35 * forma
    del_muro = (p[:, 0] > MURO - 0.12) & (z > CENGIA + 0.1) & (y > SUD - 0.12)
    # la cengia: al filo dove si cammina, libera sott'acqua
    giu = sfuma(-z, -0.35, 1.4)
    orlo = np.clip(spinta, -0.10 - 0.55 * giu, 0.05 + 0.50 * giu)
    # il muro: la roccia sporge sotto le pietre, ma non dietro la scala di corda e non addosso a chi passa
    libero = sfuma(np.abs(y - SCALA_Y), 0.55, 1.3)
    tetto = 0.24 + 0.26 * sfuma(z, 2.4, 3.4)
    muro = np.clip(0.14 + 0.8 * spinta, 0.05, tetto) * libero
    muro -= nicchia(p) * (n[:, 0] < -0.3)
    for ry, rz in ANELLI:  # una faccia piana dove si inchioda la piastra
        qui = 1 - sfuma(np.maximum(np.abs(y - ry), np.abs(z - rz)), 0.17, 0.30)
        muro = muro * (1 - qui) + 0.16 * qui
    quanto = np.where(del_muro, muro, orlo) * lato
    q = p + piatta * quanto[:, None]
    # i piani: strati che affiorano, orlo consumato, mai sopra il filo dei piedi
    piano = sfuma(n[:, 1], 0.4, 0.8)
    spiana = np.where((z > CENGIA - 0.1) & (z < CENGIA + 0.05), 1.0, 0.0) * piano
    vena = crepe(p, np.tile((0, 1.0, 0), (len(p), 1)))
    q[:, 1] -= spiana * (0.004 + 0.012 * np.abs(rumore(p, 0.9, 5)) + 0.030 * vena)
    cima = del_muro & (n[:, 1] > 0.4)
    q[:, 1] += np.where(cima, 0.30 * rumore(p, 0.6, 17) + 0.12 * rumore(p, 2.1, 18), 0)
    me.vertices.foreach_set("co", blender(q).ravel())
    print("roccia", len(me.polygons), flush=True)
    tratti(me, "Roccia", 9.0, 84000, 13000, far)
    return BVHTree.FromPolygons([v.co[:] for v in me.vertices], [q.vertices[:] for q in me.polygons])


def spacca(bm, caso, x0, x1, y0, y1, z0, z1, gira):
    """Un blocco con gli spigoli saltati lungo piani a caso: in cima resta piano per le mani e i piedi."""
    b = bmesh.new()
    cubo(b, x0, x1, y0, y1, z0, z1, gira)
    centro = Vector(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    for sx in (-1, 1):
        for sy in (-1, 1):
            verso = Vector((sx * caso.uniform(0.3, 1.0), sy * caso.uniform(0.5, 1.0), caso.uniform(-0.1, 0.7))).normalized()
            angolo = centro + Vector((sx * (x1 - x0) / 2, sy * (y1 - y0) / 2, (z1 - z0) / 2))
            geo = b.verts[:] + b.edges[:] + b.faces[:]
            taglio = bmesh.ops.bisect_plane(b, geom=geo, plane_co=angolo - verso * caso.uniform(0.10, 0.22), plane_no=verso, clear_outer=True)
            bmesh.ops.contextual_create(b, geom=[e for e in taglio["geom_cut"] if isinstance(e, bmesh.types.BMEdge)])
    me = bpy.data.meshes.new("t")
    b.to_mesh(me)
    b.free()
    bm.from_mesh(me)


GIRO_MASSO = np.array(Matrix.Rotation(math.radians(24), 3, "X") @ Matrix.Rotation(math.radians(-13), 3, "Z"))


def gira_masso(p):
    """Un masso caduto ha gli strati storti rispetto alla rupe."""
    return (np.asarray(p) - (3, 1, -22)) @ GIRO_MASSO + (3, 5.2, -22)


def nicchia(p):
    """Il vuoto da cui e' caduto il masso: finisce sui piani degli strati e sulle fratture, non con un bordo tondo."""
    y, quota = -p[:, 2], p[:, 1] + st.PENDENZA[0] * MURO + st.PENDENZA[1] * p[:, 2]
    banco, _ = st._strato(quota, st.BANCHI)
    a, b = st._sorte(banco, banco * 3 + 1), st._sorte(banco, banco * 5 + 2)
    alto = quota - (3.72 + st.PENDENZA[0] * MURO - st.PENDENZA[1] * 22.1)
    dentro = sfuma(y - (20.25 + 0.75 * a + 0.35 * alto), 0, 0.10) * sfuma(23.95 - 0.8 * b + 0.25 * alto - y, 0, 0.10)
    dentro *= sfuma(alto + 0.62 + 0.10 * rumore(p, 0.8, 6), 0, 0.09) * sfuma(0.66 + 0.12 * rumore(p, 0.7, 8) - alto, 0, 0.09)
    return dentro * (0.42 + 0.30 * a)


def masso(far):
    caso = np.random.default_rng(22)
    bm = bmesh.new()
    tagli = (0.98, 2.35, 3.62, 5.05)
    for i, (a, b) in enumerate(zip(tagli[:-1], tagli[1:])):
        giro = Matrix.Rotation(math.radians((-4, 3, -2)[i]), 4, "Z") @ Matrix.Rotation(math.radians((1.0, -0.6, 0.8)[i]), 4, "Y")
        spacca(bm, caso, a + 0.02, b - 0.02, 21.62 + (0.04, 0, -0.03)[i], 22.48 + (0, 0.05, 0.02)[i], 0.30, (1.37, 1.41, 1.42)[i], giro)
    for _ in range(26):  # le schegge ai suoi piedi, sotto la caviglia
        x, y = caso.uniform(1.2, 4.9), 22.05 + caso.choice((-1, 1)) * caso.uniform(0.50, 0.85)
        r = caso.uniform(0.05, 0.13)
        cubo(bm, x - r, x + r, y - r * 0.8, y + r * 0.8, CENGIA - 0.06, CENGIA + r * 0.75, Matrix.Rotation(caso.uniform(0, 3), 4, "Z") @ Matrix.Rotation(caso.uniform(-0.4, 0.4), 4, "X"))
    me = pelle(bm, 0.04)
    p, n = st.leggi(me)
    _, fuori, fessura = st.rilievo(gira_masso(p), n @ GIRO_MASSO, rumore, frattale)
    alto = p[:, 1] > CENGIA + 0.18
    forza = np.where(alto, np.clip(0.55 * fuori, -0.13, 0.06), 0.0) - 0.02 * frattale(p, 2.5, 7, 3) * alto
    forza = np.where(n[:, 1] > 0.6, np.clip(forza * 0.5, -0.05, 0.015), forza)
    q = p + n * forza[:, None]
    me.vertices.foreach_set("co", blender(q).ravel())
    tratti(me, "Masso", 100.0, 15000, 2600, far)


# ---------------------------------------------------------------- le pietre

def tempo(c):
    """Acqua e sale sui muri: strisce scure sotto i doccioni e la copertina, fascia bagnata in basso."""
    for i, (p, f, uv, col, liscio) in enumerate(c.parti["pietra"]):
        g = godot(p)
        t = np.ones(len(p))
        if len(f) > 2:  # pietre della stessa cava: meno salti di tinta da una all'altra
            col = np.array(col) * (0.80 / max(float(np.mean(col)), 0.2)) ** 0.6
        for y in DOCCIONI:
            largo = 0.24 + 0.05 * (9.6 - p[:, 2])
            t -= 0.55 * np.exp(-((p[:, 1] - y + 0.05 * rumore(g, 0.8, 4)) / largo) ** 2) * (p[:, 2] < 9.6) * (p[:, 0] < MURO + 0.3) * sfuma(p[:, 2], 1.0, 9.0)
        cola = np.clip(rumore(g * (1, 0.12, 1), 1.3, 9) + 0.15, 0, 1)
        t -= 0.45 * cola * sfuma(p[:, 2], 6.0, 10.4) * (p[:, 2] < TERRAZZA)
        t *= 0.92 + 0.12 * rumore(g, 0.35, 12)
        bagnato = sfuma(p[:, 2], 0.2, 1.5)[:, None]
        c.parti["pietra"][i] = (p, f, uv, np.array(col) * np.clip(t, 0.35, 1.1)[:, None] * (riva.marea(-1) * (1 - bagnato) + bagnato), liscio)


MURATURA = dict(pezzo=(0.34, 1.35), corso=(0.24, 0.58), sporge=0.02, tondo=0.036, passo=0.34, sporco=0, chiara=0.86, storto=0.016, spesso=0.16)


def muro_ovest(c):
    z0 = 0.4
    fondo = lambda s: np.maximum(alta_ovest(33.0 - np.asarray(s, float)) - 0.55 - z0, 0)
    pv.muro(c, 33.0 - SUD, TERRAZZA - z0, riva.verso("o", MURO, SUD, 33.0, z0), fondo=fondo, muschio=lambda z: 0.05 + 0.2 * math.exp(-z / 1.5), **MURATURA)
    for y in DOCCIONI:  # scolano la terrazza lontano dal muro
        pv.blocco(c, "pietra", (0.62, 0.30, 0.10), (MURO - 0.36, y - 0.15, 9.60), 0.02, 0.12, 0.003, 0.006, tinta_pietra(c, 0.8), dentro=0.3)
        for s in (-1, 1):
            pv.blocco(c, "pietra", (0.60, 0.085, 0.11), (MURO - 0.35, y + s * 0.107 - 0.0425, 9.69), 0.02, 0.12, 0.003, 0.005, tinta_pietra(c, 0.8), dentro=0.3)
        pv.blocco(c, "pietra", (0.10, 0.52, 0.20), (MURO - 0.045, y - 0.26, 9.80), 0.02, 0.2, 0.003, 0.006, tinta_pietra(c, 0.9), dentro=0.3)
    tempo(c)


def muro_sud(c):
    z0 = 0.2
    fondo = lambda s: np.maximum(np.interp(MURO + np.asarray(s, float), *FIANCO.T) - 0.5 - z0, 0)
    pv.muro(c, 24.0 - MURO, TERRAZZA - z0, riva.verso("s", MURO, SUD, 0, z0), fondo=fondo, **{**MURATURA, "passo": 0.5, "pezzo": (0.5, 1.1)})
    tempo(c)


def terrazza(c):
    """Le lastre dove si stendono le reti: consumate in mezzo, verdi lungo i parapetti e ai piedi delle case."""
    ciuffo, pv.cuscino = pv.cuscino, lambda *_, **__: None
    def lati(x, y):
        return min(x - 5.4, y - 18.0, abs(y - 25.6) if x > 8 else 9, 33.0 - y)
    for x0, x1, y0, y1 in ((5.38, 23.98, 17.98, 25.62), (5.38, 8.02, 25.62, 33.0), (12.98, 13.62, 25.62, 32.6)):
        pv.lastricato(c, x0, x1, y0, y1, TERRAZZA + 0.004, riga=(0.45, 0.85), pezzo=(0.55, 1.35), spesso=0.12, chiara=0.90, passo=0.45,
                      muschio=lambda x, y: 0.42 * math.exp(-max(lati(x, y), 0) / 0.45), sporco=lambda x, y: 0.80 + 0.20 * min(max(lati(x, y), 0) / 1.2, 1))
    pv.cuscino = ciuffo


def fronte_nord(c):
    """La faccia della banchina verso la cengia, dal fondo al filo del piano."""
    z0 = -2.4
    posa = lambda p: np.stack([26.5 - p[:, 0], 10.0 + riva.FUORI - p[:, 1] * 0.7, z0 + p[:, 2]], 1)
    pv.muro(c, 26.5, BANCHINA - 0.02 - z0, posa, tono=lambda z: riva.marea(z + z0), muschio=lambda z: riva.alga(z + z0), **{**MURATURA, "chiara": 0.95, "passo": 0.5, "pezzo": (0.5, 1.2)})


def scala(c):
    alzata = (BANCHINA - CENGIA) / GRADINI
    giunte, mezzo = [], (SX0 + SX1) / 2
    for n in range(1, GRADINI + 1):
        cima, y1 = CENGIA + n * alzata, SY - (n - 1) * PEDATA
        for _ in range(40):
            tagli = np.sort(c.caso.uniform(SX0 + 0.5, SX1 - 0.5, 1 if c.caso.random() < 0.45 else 2))
            if np.diff(np.r_[SX0, tagli, SX1]).min() > 0.5 and all(abs(a - b) > 0.15 for a in tagli for b in giunte):
                break
        giunte = list(tagli)
        fondo = PEDATA + 0.10 if n < GRADINI else 0.46  # l'ultima e' la soglia, dentro il varco del parapetto
        y0 = y1 - fondo
        for a, b in zip(np.r_[SX0 - 0.03, tagli], np.r_[tagli, SX1 + 0.03]):
            def usa(p, a=a, y0=y0, cima=cima):
                x = a + 0.005 + p[:, 0]
                su = p[:, 2] > alzata * 0.5
                return np.stack([x, y0 + p[:, 1] + 0.012, cima - alzata - 0.03 + p[:, 2] - su * 0.014 * np.exp(-((x - mezzo) / 0.6) ** 2)], 1)
            pv.blocco(c, "pietra", (b - a - 0.010, fondo, alzata + 0.034), usa, 0.026, 0.20, 0.003, 0.007, tinta_pietra(c, 1.0) * riva.marea(cima + 0.1) * c.a_caso(0.92, 1.06),
                      dentro=0.34, senza=((2, 0),), muschio=riva.alga(cima) * c.a_caso(0.2, 1) * 0.8)


def parapetti():
    """I due parapetti che oggi chiudono il passaggio, con il loro varco."""
    return {"ParapettoScala0": (0.0, SX0, 9.6, 10.0, BANCHINA, BANCHINA + 1), "ParapettoScala1": (SX1, 9.5, 9.6, 10.0, BANCHINA, BANCHINA + 1),
            "ParapettoCorda0": (5.0, 5.4, 18.0, 27.3, TERRAZZA, TERRAZZA + 1), "ParapettoCorda1": (5.0, 5.4, 28.7, 33.0, TERRAZZA, TERRAZZA + 1)}


# ---------------------------------------------------------------- corde e ferri

def cima(c, punti, raggio, colore=CANAPA, n=6):
    pv.filo(c, np.asarray(punti, float), raggio, "corda", colore, n)


def nodo(c, dove, asse, raggio, filo, giri=3, colore=CANAPA):
    """Spire strette attorno a un legno o a un'altra corda, lungo `asse`."""
    asse = Vector(asse).normalized()
    u = asse.orthogonal().normalized()
    v = asse.cross(u)
    t = np.linspace(0, giri, giri * 10 + 1)
    p = [np.array(dove) + np.array(asse) * (k - giri / 2) * filo * 2.0 + (np.array(u) * math.cos(k * 2 * math.pi) + np.array(v) * math.sin(k * 2 * math.pi)) * raggio for k in t]
    cima(c, p, filo, colore, 5)


def scala_di_corda(c):
    """Due cime e trentatre pioli di quercia, appesa a una trave murata nella soglia."""
    x, spalla = MURO - 0.085, 0.25
    pv.trave(c, (MURO + 0.12, SCALA_Y - 0.86, TERRAZZA - 0.085), (MURO + 0.12, SCALA_Y + 0.86, TERRAZZA - 0.085), 0.20, 0.20, QUERCIA, passo=0.3, tondo=0.03)
    for s in (-0.62, 0.62):  # staffe di ferro che la tengono
        pv.blocco(c, "ferro", (0.235, 0.055, 0.012), (MURO + 0.0, SCALA_Y + s - 0.0275, TERRAZZA + 0.014), 0.004, 0.3, 0.0005, 0.001, FERRO)
        borchia(c, (MURO + 0.06, SCALA_Y + s, TERRAZZA + 0.027), (0, 0, 1), 0.014)
        borchia(c, (MURO + 0.18, SCALA_Y + s, TERRAZZA + 0.027), (0, 0, 1), 0.014)
    onda = lambda z, s: 0.012 * math.sin(z * 1.7 + s) + 0.006 * math.sin(z * 4.1 + 2 * s)
    for s in (-1, 1):
        y = SCALA_Y + s * spalla
        giri = [(MURO + 0.12 + 0.125 * math.cos(a), y + 0.012 * k, TERRAZZA - 0.085 + 0.125 * math.sin(a)) for k, a in enumerate(np.linspace(0, 5 * math.pi, 34))]
        giu = [(x, y + onda(z, s), z) for z in np.linspace(TERRAZZA - 0.16, CENGIA + 0.10, 70)]
        coda = [(x - 0.02, y + s * 0.03, CENGIA + 0.05), (x - 0.10, y + s * 0.09, CENGIA + 0.025), (x - 0.22, y + s * 0.10, CENGIA + 0.02)]
        cima(c, giri[:-4] + giu + coda, 0.021)
        nodo(c, (x, y + onda(9.9, s), 9.95), (0, 0, 1), 0.026, 0.010, 5)
    for i in range(int((TERRAZZA - CENGIA) / CAMPATA)):
        z = CENGIA + (i + 0.5) * CAMPATA
        a, b = SCALA_Y - spalla + onda(z, -1), SCALA_Y + spalla + onda(z, 1)
        storto = c.a_caso(-0.008, 0.008)
        colore = QUERCIA * c.a_caso(0.85, 1.12)
        punti = [(0.0, 0.0), (0.020, 0.0), (0.025, 0.02), (0.025, b - a + 0.10), (0.020, b - a + 0.12), (0.0, b - a + 0.12)]
        pv.tornito(c, punti, lambda p, a=a, z=z, k=storto: np.stack([x + p[:, 0], a - 0.06 + p[:, 2], z + p[:, 1] + k * (p[:, 2] - 0.3)], 1), colore=colore, spicchi=10)
        for y in (a, b):
            nodo(c, (x, y, z), (0, 1, 0), 0.030, 0.008, 3)


def ormeggio(c, albero, y, z):
    """Un anello su una piastra inchiodata nella roccia, e la cima di scorta sul suo piolo."""
    def tocca(yy, zz):
        dove, normale, _, _ = albero.ray_cast(Vector((1.0, yy, zz)), Vector((1, 0, 0)))
        return dove.x
    x = min(tocca(y + a, z + b) for a in (-0.10, 0, 0.10) for b in (-0.10, 0, 0.10))
    pv.blocco(c, "ferro", (0.016, 0.19, 0.19), (x - 0.016, y - 0.095, z - 0.095), 0.004, 0.1, 0.001, 0.002, FERRO)
    for a in (-0.068, 0.068):
        for b in (-0.068, 0.068):
            borchia(c, (x - 0.018, y + a, z + b), (-1, 0, 0), 0.012)
    pv.anello(c, np.zeros(3), 0.030, 0.012, lambda p: np.stack([x - 0.030 + p[:, 0], y + p[:, 1], z + 0.03 + p[:, 2]], 1), "ferro", FERRO, 14, 6)
    pv.anello(c, np.zeros(3), 0.105, 0.014, lambda p: np.stack([x - 0.050 + p[:, 1] - 0.10 * (p[:, 2] - 0.105) * 0.2, y + p[:, 0], z - 0.075 + p[:, 2]], 1), "ferro", FERRO * 1.1, 26, 7)
    yy, zz = y + 0.55, z + 0.42
    xx = min(tocca(yy + a, zz + b) for a in (-0.16, 0, 0.16) for b in (-0.5, -0.25, 0)) - 0.02
    pv.trave(c, (xx + 0.30, yy, zz - 0.03), (xx - 0.17, yy, zz + 0.05), 0.05, 0.05, QUERCIA, passo=0.2, tondo=0.012)
    punti = []
    for k, a in enumerate(np.linspace(0, 2 * math.pi * 7, 7 * 22)):  # sette spire lunghe, ognuna un po' diversa
        g = k / 22
        r = 0.125 + 0.012 * math.sin(g * 2.3)
        lungo = 0.30 + 0.022 * math.sin(g * 1.7)
        punti.append((xx - 0.035 - 0.014 * g + 0.004 * math.sin(a * 2), yy + r * math.sin(a), zz + 0.03 + lungo * (math.cos(a) - 1)))
    cima(c, punti, 0.0125)
    nodo(c, (xx - 0.085, yy, zz - 0.10), (0, 0, 1), 0.075, 0.0125, 4)


def piante(albero, dove):
    """Festuca ed erica dove la roccia fa un gradino sotto le pietre, sopra gli spruzzi. Scrive una lista di posa."""
    caso, che, posti = np.random.default_rng(41), [], []
    for _ in range(4000):
        y, x = caso.uniform(17.8, 32.8), caso.uniform(4.35, 4.97)
        p, n, _, _ = albero.ray_cast(Vector((x, y, min(float(alta_ovest(y)) + 1.0, 7.5))), Vector((0, 0, -1)))
        if p is None or p.z < 1.9 or n.z < 0.72 or abs(y - SCALA_Y) < 0.9 or any((p - q).length < 0.22 for q in posti):
            continue
        posti.append(p)
        che.append((("erica_c" if caso.random() < 0.18 else "festuca_" + "abc"[int(caso.integers(3))]), caso.uniform(0, 6.28), caso.uniform(0.65, 1.1)))
        if len(che) == 60:
            break
    righe = []
    for (_, g, k), p in zip(che, posti):
        m = Matrix.Rotation(g, 3, "Y") * k
        righe.append("Transform3D(" + ", ".join(f"{m[r][c]:.4f}" for r in range(3) for c in range(3)) + f", {p.x:.3f}, {p.z - 0.03:.3f}, {-p.y:.3f})")
    Path(dove).write_text('[gd_resource type="Resource" script_class="ShorePlanting" format=3]\n\n'
                          '[ext_resource type="Script" path="res://src/levels/narrows_porto/riva/shore_planting.gd" id="1_planting"]\n\n[resource]\n'
                          'script = ExtResource("1_planting")\nkinds = PackedStringArray(' + ", ".join(f'"{a}"' for a, _, _ in che) + ")\n"
                          "places = Array[Transform3D]([" + ", ".join(righe) + "])\n")
    print("piante", len(che))


def attrezzi(c, albero):
    scala_di_corda(c)
    for y, z in ANELLI:
        ormeggio(c, albero, y, z)


def costruisci():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    far = {}
    albero = roccia(far)
    piante(albero, sys.argv[2])
    masso(far)
    lavori = {"MuroOvest": muro_ovest, "MuroSud": muro_sud, "FronteNord": fronte_nord, "Terrazza": terrazza, "ScalaCengia": scala, "Attrezzi": lambda c: attrezzi(c, albero)}
    lavori.update({n: (lambda c, q=q: riva.parapetto(c, *q)) for n, q in parapetti().items()})
    for prefisso in ("", "Lontano_"):
        if prefisso:
            gr.alla_buona()
        for i, (nome, fai) in enumerate(lavori.items()):
            c = Cantiere(500 + i)
            fai(c)
            o = c.finisci(prefisso + nome)
            if not prefisso:
                far[nome] = float(math.ceil(20 + max(o.dimensions) / 2))
    gr.alla_buona(vero=True)
    conti = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.context.scene.objects}
    print(conti)
    print("vicino", sum(v for k, v in conti.items() if not k.startswith("Lontano")), "lontano", sum(v for k, v in conti.items() if k.startswith("Lontano")))
    print("far_from", json.dumps(far))


if __name__ == "__main__":
    costruisci()
    bpy.ops.export_scene.gltf(filepath=sys.argv[1], export_format="GLB", export_yup=True, export_vertex_color="ACTIVE",
                              export_all_vertex_colors=False, export_tangents=False, export_materials="EXPORT")
