"""La scaletta accanto al montacarichi: tre rampe a pioli, due ripiani, la nicchia scavata nella roccia, la botola del cortile.

    python3 scaletta.py CARTELLA_GLB

Scrive scaletta.glb e scaletta_terra.glb (il prato della locanda con il buco della botola). Le misure sono quelle dei pezzi grigi di
`revisione.py`, che restano a fermare Wren.

A cosa serve: se il montacarichi e' fermo in alto, chi sta in cantina esce lo stesso. Chi la regge: la prima rampa e' legata alla rupe di
ponente da due puntoni, le altre hanno staffe murate; i ripiani stanno su mensole incastrate nella parete, con le saette sotto. In cima un
giro di pietre tiene fuori la pioggia, e la botola si alza contro il muro del casotto. Umido e sale restano in basso: li' il legno e' piu'
scuro, e tre pioli sono stati cambiati.
"""
import math
import sys
from pathlib import Path

import bpy  # prima di bmesh: e' lui che lo porta con se'
import bmesh
import numpy as np

QUI = Path(__file__).parent
sys.path[:0] = [str(QUI), str(QUI.parent), str(QUI.parent.parent / "narrows_porto_verde")]
import cengia  # noqa: E402
import orti  # noqa: E402
import pezzi_veri as pv  # noqa: E402
import rupe_strati as st  # noqa: E402
from corderia import ARGENTO, BRUNO, CENERE, PECE, RADICE, corda, costruisci, giri, spina, trave  # noqa: E402
from gru_ruota import FERRO, borchia  # noqa: E402
from lanterne import catena, lanterna  # noqa: E402
from orti import FRESCO, sasso  # noqa: E402
from mathutils import Matrix  # noqa: E402
from rupe_strati import frattale, rumore, sfuma  # noqa: E402

X0, X1, Y0, Y1 = 4.9, 8.1, 63.0, 65.4
SECCO, SALA, BASSO, ALTO, CORTILE = 0.5, 0.8, 8.2, 15.6, 23.0
SUD, NORD, FILO = 63.7, 64.75, 6.5  # le due corsie, il piano dei pioli
BUCO = (6.45, 7.75, 63.08, 64.32)
CAMPATA, SPALLA = 0.3, 0.25
VOLTA, PIENO = 8.4, 10.0  # sotto la volta la nicchia e' aperta sulla sala


def umido(p):
    """Piu' vicino al mare, piu' scuro."""
    return (0.70 + 0.30 * sfuma(p[:, 2], SALA + 0.3, 7.0))[:, None]


def scurisci(c, quanto=umido):
    for m, v in c.parti.items():
        if m != "ferro":
            c.parti[m] = [(p, f, uv, np.asarray(col) * quanto(p), l) for p, f, uv, col, l in v]


def rampa(c, y, z0, z1, lato, colore, cambiati=(), legati=()):
    """Due montanti e i pioli passanti. `lato`: da che parte sale chi sale. Dove si mettono i piedi il piolo e' liscio e chiaro."""
    for s in (-1, 1):
        ys, tinta = y + s * (SPALLA + 0.035), colore * c.a_caso(0.92, 1.06)
        giunto = z0 + (z1 - z0) * (0.56 if s < 0 else 0.47)  # nessun ramo dritto e' lungo sette metri: due pezzi a becco, cerchiati
        trave(c, (FILO, ys, z0 + 0.01), (FILO, ys, giunto), 0.052, 0.094, tinta, (1, 0, 0), spacchi=3, storta=0.007)
        trave(c, (FILO, ys, giunto + 0.004), (FILO, ys, z1 - 0.02), 0.052, 0.094, tinta * c.a_caso(0.88, 1.1), (1, 0, 0), spacchi=3, storta=0.007)
        for v in (-1, 1):  # la guancia inchiodata sul giunto
            trave(c, (FILO + v * 0.056, ys, giunto - 0.30), (FILO + v * 0.056, ys, giunto + 0.30), 0.050, 0.020, tinta * 0.85, (1, 0, 0), spacchi=0)
            if not orti.LONTANO:
                for d in (-0.22, -0.08, 0.08, 0.22):
                    borchia(c, (FILO + v * 0.067, ys + 0.008 * (-1) ** round(d * 100), giunto + d), (v, 0, 0), 0.009)
        # la maniglia per chi arriva in cima
        if z1 < CORTILE:
            alta = [(FILO, ys + s * 0.02, z1 - 0.30), (FILO, ys + s * 0.09, z1 - 0.14), (FILO, ys + s * 0.10, z1 + 0.10), (FILO, ys + s * 0.10, z1 + 0.72), (FILO - lato * 0.03, ys + s * 0.10, z1 + 0.84), (FILO - lato * 0.10, ys + s * 0.10, z1 + 0.86)]
            pv.filo(c, alta, 0.0125, "ferro", FERRO * 1.15, 5 if orti.LONTANO else 8)
            borchia(c, (FILO, ys + s * 0.035, z1 - 0.29), (0, s, 0), 0.016)
    for i in range(int((z1 - z0) / CAMPATA)):
        z = z0 + (i + 0.5) * CAMPATA
        nuovo = i in cambiati
        if orti.LONTANO:
            pv.filo(c, [(FILO, y - SPALLA, z), (FILO, y + SPALLA, z)], 0.021, "quercia_argento", colore, 4)
            continue
        a, b, r = y - SPALLA - 0.085, y + SPALLA + 0.085, 0.0205 * c.a_caso(0.95, 1.07)
        t = np.linspace(0, 1, 15)
        passi = np.exp(-(((t - 0.5) / 0.20) ** 2))
        profilo = np.r_[[(0.0, 0.0)], np.stack([r * (1 - 0.13 * passi), t * (b - a)], 1), [(0.0, b - a)]]
        base = FRESCO * 0.95 if nuovo else colore * c.a_caso(0.90, 1.10)
        tinte = base * (1 + (0.0 if nuovo else 0.34) * np.r_[0, passi, 0])[:, None]
        storto = c.a_caso(-0.010, 0.010)
        pv.tornito(c, profilo, lambda p, z=z, k=storto: np.stack([FILO + p[:, 0], a + p[:, 2], z + p[:, 1] + k * (p[:, 2] / 0.5 - 0.7)], 1), "quercia_argento", spicchi=12, tinte=tinte)
        if i in legati:  # un piolo che ballava, fermato con la canapa
            for v in (-1, 1):
                giri(c, (FILO, y + v * (SPALLA - 0.012), z), (0, 1, 0), 0.024, 0.0065, 4, CENERE)


def staffa(c, y, z, muro):
    """Una zanca di ferro dal montante alla parete, murata col piombo."""
    da = y + (SPALLA + 0.06) * np.sign(muro - y)
    pv.blocco(c, "ferro", (0.045, abs(muro - da) + 0.10, 0.012), lambda p: np.stack([FILO - 0.022 + p[:, 0], (da + p[:, 1] if muro > y else da - p[:, 1]), z + p[:, 2]], 1), 0.002, 0.2, 0.0005, 0.001, FERRO)
    pv.blocco(c, "ferro", (0.13, 0.012, 0.085), (FILO - 0.065, da - 0.006, z - 0.036), 0.002, 0.1, 0.0005, 0.001, FERRO * 1.1)
    for v in (-1, 1):
        borchia(c, (FILO + v * 0.045, da - 0.006 * np.sign(muro - y), z + 0.006), (0, -np.sign(muro - y), 0), 0.011)


def prima(c):
    rampa(c, SUD, SALA, BASSO, 1, ARGENTO * 0.88, (3, 17), (9,))
    for s in (-1, 1):  # i puntoni che la tengono alla rupe, e la croce fra loro
        y = SUD + s * 0.33
        trave(c, (X0 - 0.12, y, 4.42), (FILO + 0.02, y, 4.42), 0.085, 0.10, PECE * 1.35, materiale="legno", spacchi=2)
        trave(c, (X0 - 0.08, y, 3.35), (FILO - 0.62, y, 4.37), 0.070, 0.075, PECE * 1.25, materiale="legno", spacchi=1)
        spina(c, (FILO, y + s * 0.045, 4.42), (0, s, 0))
        giri(c, (FILO, y - s * 0.035, 4.42), (1, 0, 0), 0.070, 0.008, 3, CENERE)
    trave(c, (5.55, SUD - 0.36, 4.50), (5.55, SUD + 0.36, 4.50), 0.075, 0.06, PECE * 1.2, materiale="legno", spacchi=0)
    # il piede sta su una pietra, fuori dal bagnato del pavimento
    sasso(c, (FILO + 0.01, SUD, SALA - 0.07), (0.34, 0.78, 0.10), 0.02, 0, "scisto", 0.85, 0.2, 0.4)
    scurisci(c)


def seconda(c):
    rampa(c, NORD, BASSO, ALTO, -1, ARGENTO * 0.98, (11,), (4,))
    for z in (10.62, 13.02):
        staffa(c, NORD, z, Y1 + 0.02)


def terza(c):
    rampa(c, SUD, ALTO, CORTILE, 1, ARGENTO * 1.06, (), (15,))
    for z in (18.02, 20.72):
        staffa(c, SUD, z, Y0 - 0.02)


def ripiano(c, z, muro, orlo, seme_consumo):
    """Un tavolato su tre mensole murate a sbalzo. `muro`: dove nascono, `orlo`: dove finiscono. Le tavole piu' battute sono piu' chiare."""
    verso = np.sign(orlo - muro)
    for y in (Y0 + 0.16, 64.22, Y1 - 0.20):
        trave(c, (muro - verso * 0.15, y, z - 0.115), (orlo - verso * 0.015, y, z - 0.115), 0.11, 0.135, PECE * 1.45, materiale="legno", spacchi=2)
        trave(c, (muro - verso * 0.06, y, z - 1.08), (orlo - verso * 0.42, y, z - 0.17), 0.085, 0.085, PECE * 1.3, materiale="legno", spacchi=1)
        spina(c, (orlo - verso * 0.46, y - 0.058, z - 0.12), (0, -1, 0))
        sasso(c, (muro + verso * 0.02, y, z - 1.24), (0.13, 0.24, 0.15), 0, 0, "scisto", 0.95, 0.15)  # la saetta spinge su una pietra
    a, b = min(muro, orlo), max(muro, orlo)
    x = a
    while x < b - 0.01:  # le tavole corrono da parete a parete
        w = c.a_caso(0.17, 0.25)
        w = b - x if b - x - w < 0.09 else w
        battuta = math.exp(-(((x + w / 2) - (orlo - verso * 0.55)) / 0.42) ** 2)
        tinta = (FRESCO * 0.8 if c.caso.random() < 0.10 else ARGENTO * c.a_caso(0.72, 0.95)) * (1 + 0.22 * battuta)
        giu, corta = c.a_caso(0.0, 0.005), c.a_caso(0.0, 0.05)

        def tavola(p, x=x, giu=giu, corta=corta, w=w):
            y = Y0 + 0.02 + corta + p[:, 1]
            passi = np.exp(-(((y - SUD) / 0.30) ** 2)) + np.exp(-(((y - NORD) / 0.30) ** 2))
            return np.stack([x + 0.004 + p[:, 0], y, z - 0.047 + p[:, 2] - giu - 0.006 * passi * (p[:, 2] > 0.02) + 0.003 * ((p[:, 0] / w - 0.5) * 2) ** 2], 1)

        pv.blocco(c, "quercia_argento", (w - 0.008, Y1 - Y0 - 0.05 - corta, 0.045), tavola, 0.005, 0.5 if orti.LONTANO else 0.12, 0.001, 0.003, tinta, fibra=1, dentro=0.15)
        if not orti.LONTANO:
            for y in (Y0 + 0.16, 64.22, Y1 - 0.20):
                for q in (0.28, 0.72):
                    borchia(c, (x + w * q, y + c.a_caso(-0.015, 0.015), z - 0.004), (0, 0, 1), 0.0075)
        x += w
    # fra una rampa e l'altra un montante: li' non c'e' scala che fermi
    trave(c, (FILO, 64.22, z - 0.18), (FILO, 64.22, z + 1.05), 0.12, 0.13, BRUNO * 1.1, (1, 0, 0), "legno", spacchi=2)
    giri(c, (FILO, 64.22, z + 0.94), (0, 0, 1), 0.075, 0.010, 4, CENERE)


def ripiano_basso(c):
    ripiano(c, BASSO, X0, FILO - 0.05, 0)
    # l'assito verso la sala: di la' ci sono sette metri di vuoto
    for z in (BASSO + 0.30, BASSO + 1.25):
        trave(c, (X0 - 0.05, Y0 - 0.015, z), (FILO - 0.05, Y0 - 0.015, z), 0.06, 0.09, PECE * 1.3, materiale="legno", spacchi=1)
    x = X0 - 0.02
    while x < FILO - 0.08:
        w = min(c.a_caso(0.13, 0.21), FILO - 0.05 - x)
        cima = PIENO - c.a_caso(0.02, 0.07)
        dipinta = c.caso.random() < 0.55  # fasciame di una barca vecchia
        pv.blocco(c, "legno_barca" if dipinta else "quercia_argento", (w - 0.008, 0.026, cima - BASSO + 0.10), (x, Y0 - 0.075, BASSO - 0.10), 0.004, 0.45, 0.001, 0.004, (0.92, 0.95, 0.95) if dipinta else ARGENTO * c.a_caso(0.7, 0.95), fibra=2)
        x += w
    lume(c, 5.5, 64.2, 10.9, 12.2)


def ripiano_alto(c):
    ripiano(c, ALTO, X1, FILO + 0.05, 1)
    lume(c, 7.5, 64.2, 18.2, 19.5)


def lume(c, x, y, z, trave_z):
    """La lanterna che gia' illumina il ripiano, appesa a un travetto fra le due pareti."""
    trave(c, (x, Y0 - 0.10, trave_z), (x, Y1 + 0.10, trave_z), 0.10, 0.12, PECE * 1.3, materiale="legno", spacchi=1)
    prima_di = len(c.parti["corno"])
    lanterna(c, x, y, z + 0.36, 0.4)
    c.parti["corno_acceso"] += c.parti["corno"][prima_di:]
    c.parti["corno"] = c.parti["corno"][:prima_di]
    if orti.LONTANO:
        pv.filo(c, [(x, y, z + 0.40), (x, y, trave_z)], 0.008, "ferro", FERRO, 4)
    else:
        catena(c, x, y, z + 0.40, trave_z - 0.05)


# ---------------------------------------------------------------- la botola

def bocca(c):
    """Il giro di pietre attorno al buco, a filo del prato verso ponente e rialzato dove arriva l'acqua; la ringhiera di pali."""
    x0, x1, y0, y1 = BUCO
    alto, sotto = 0.62, CORTILE - 0.58
    for (cx, cy, mx, my), su in (((x0 - 0.13, (y0 + y1) / 2, 0.26, y1 - y0 + 0.5), 0.015), ((x1 + 0.13, (y0 + y1) / 2, 0.26, y1 - y0 + 0.5), 0.10), (((x0 + x1) / 2, y1 + 0.13, x1 - x0, 0.26), 0.10), (((x0 + x1) / 2, y0 - 0.05, x1 - x0, 0.12), 0.05)):
        lungo_x = mx > my
        lungo, t = max(mx, my), 0.0
        for z0, z1 in ((sotto, CORTILE - 0.27), (CORTILE - 0.265, CORTILE + su)):  # due corsi
            t = -lungo / 2
            while t < lungo / 2 - 0.01:
                w = c.a_caso(0.34, 0.62)
                w = lungo / 2 - t if lungo / 2 - t - w < 0.2 else w
                m = "scisto" if c.caso.random() < 0.6 else "arenaria"
                consumo = 0.014 if su < 0.03 else 0.004
                dove = (cx + t + w / 2, cy) if lungo_x else (cx, cy + t + w / 2)
                misure = (w - 0.008, my, z1 - z0) if lungo_x else (mx, w - 0.008, z1 - z0)

                def pietra(p, dove=dove, misure=misure, z0=z0, h=z1 - z0):
                    y = dove[1] - misure[1] / 2 + p[:, 1]
                    return np.stack([dove[0] - misure[0] / 2 + p[:, 0], y, z0 + p[:, 2] - consumo * (p[:, 2] > h - 0.03) * np.exp(-((y - SUD) / 0.35) ** 2)], 1)

                pv.blocco(c, m, misure, pietra, 0.022, 0.3 if orti.LONTANO else 0.09, 0.003, 0.007, pv.tinta_pietra(c, 0.92), dentro=0.25, muschio=0.25 * c.a_caso(0, 1))
                t += w
    # tre pali e due correnti: da questa parte non si entra
    pali = ((6.50, 64.40), (7.82, 64.40), (7.82, 63.14))
    for x, y in pali:
        orti.legno(c, (x, y, CORTILE - 0.25), (x + c.a_caso(-0.01, 0.01), y, CORTILE + 1.02), 0.045, ARGENTO * c.a_caso(0.85, 1.0), 0.008, 0.10)
    for z in (0.52, 0.93):
        for (xa, ya), (xb, yb) in zip(pali[:-1], pali[1:]):
            orti.legno(c, (xa - 0.08 * (xa < xb), ya, CORTILE + z), (xb, yb - 0.08 * (yb < ya), CORTILE + z + c.a_caso(-0.02, 0.02)), 0.032, ARGENTO * c.a_caso(0.80, 1.0), 0.010, 0.10)
        for x, y in pali:
            giri(c, (x, y, CORTILE + z), (0, 0, 1), 0.050, 0.008, 4, CENERE)


def coperchio(c, posa):
    """Cinque assi su due traverse, due bandelle di ferro, un anello di corda. Locale: x lungo la cerniera, y dalla cerniera, z spessore."""
    lungo, fondo = BUCO[1] - BUCO[0] - 0.03, BUCO[3] - BUCO[2] - 0.04
    tacche = np.linspace(0, lungo, 7) + np.r_[0, c.caso.uniform(-0.02, 0.02, 5), 0]
    for i, (a, b) in enumerate(zip(tacche[:-1], tacche[1:])):
        barca = i in (1, 4)
        pv.blocco(c, "legno_barca" if barca else "quercia_argento", (b - a - 0.006, fondo, 0.038), lambda p, a=a: posa(p + (a, 0, 0)), 0.005, 0.5 if orti.LONTANO else 0.16, 0.001, 0.003, (0.95, 0.97, 1.0) if barca else ARGENTO * c.a_caso(0.78, 1.0), fibra=1, dentro=0.12)
    for y in (0.22, fondo - 0.24):
        pv.blocco(c, "legno", (lungo - 0.12, 0.11, 0.040), lambda p, y=y: posa(p + (0.06, y, -0.040)), 0.006, 0.4, 0.001, 0.003, PECE * 1.4, fibra=0)
    for x in (0.24, lungo - 0.24):
        pv.blocco(c, "ferro", (0.055, fondo - 0.18, 0.007), lambda p, x=x: posa(p + (x - 0.0275, -0.03, 0.037)), 0.002, 0.3, 0.0005, 0.001, FERRO)
        if not orti.LONTANO:
            for y in (0.06, 0.27, 0.55, 0.82):
                g = posa(np.array([(x, y, 0.044), (x, y, 1.044)]))
                borchia(c, g[0], g[1] - g[0], 0.011)
    a = np.linspace(0.2, 2 * math.pi - 0.2, 6 if orti.LONTANO else 16)
    corda(c, posa(np.stack([lungo / 2 + 0.085 * np.sin(a), fondo - 0.13 + 0.03 * np.cos(a), 0.052 + 0.004 * np.cos(a)], 1)), 0.011, CENERE)


def chiusa(c):
    coperchio(c, lambda p: np.stack([BUCO[0] + 0.015 + p[:, 0], BUCO[2] + 0.02 + p[:, 1], CORTILE - 0.030 + p[:, 2]], 1))


def aperta(c):
    """Alzata contro il casotto: il sotto guarda chi sale, un gancio la tiene."""
    pende = math.radians(4)
    co, se = math.cos(pende), math.sin(pende)

    def posa(p):
        y, z = p[:, 2] * co + p[:, 1] * se, p[:, 1] * co - p[:, 2] * se
        return np.stack([BUCO[0] + 0.015 + p[:, 0], Y0 + 0.135 - y, CORTILE + 0.03 + z], 1)

    coperchio(c, posa)
    pv.filo(c, [(7.10, Y0 + 0.02, CORTILE + 1.30), (7.10, Y0 + 0.10, CORTILE + 1.28), (7.10, Y0 + 0.15, CORTILE + 1.20)], 0.007, "ferro", FERRO, 6)


# ---------------------------------------------------------------- la roccia

def nicchia():
    """Le pareti scavate: la roccia si ritira dietro il filo del grigio e non sporge mai. Sotto la volta sono aperte sulla sala."""
    bm = bmesh.new()
    cengia.cubo(bm, X0, X1, Y0, Y1, BASSO - 0.2, CORTILE - 0.6)
    me = cengia.pelle(bm, 0.10)
    p, n = st.leggi(me)
    forma, fuori, _ = st.rilievo(p, n, rumore, frattale)
    lato = sfuma(1 - np.abs(n[:, 1]), 0.2, 0.7)
    colpi = 0.020 * np.abs(np.sin(p[:, 1] * 9.5 + 3.0 * rumore(p, 0.7, 31) + (p[:, 0] + p[:, 2]) * 2.2))  # il piccone ha lavorato a fasce oblique
    spinta = np.clip(0.13 + 0.45 * fuori + 0.18 * forma, 0.02, 0.30) + colpi
    q = p + n * (spinta * lato)[:, None]
    q[:, 1] += np.where(n[:, 1] > 0.5, 0.04 + 0.10 * np.abs(rumore(p, 0.9, 33)), 0) * sfuma(np.maximum(np.abs(p[:, 0] - 7.1) - 0.65, np.abs(-p[:, 2] - 63.7) - 0.62), 0.25, 0.6)
    me.vertices.foreach_set("co", cengia.blender(q).ravel())
    x0, x1, y0, y1 = BUCO

    def via(g):
        x, z, y = g[:, 0], g[:, 1], -g[:, 2]
        sotto = (z < BASSO - 0.1) & (y < 65.0)
        sala = ((z < VOLTA) & (x > X0 + 0.02) & (y < 65.0)) | ((z < PIENO) & (y < Y0 + 0.02))
        cielo = (z > CORTILE - 0.75) & (x > x0) & (x < x1) & (y > y0) & (y < y1)
        return sotto | sala | cielo

    st.togli(me, via)
    for prefisso, quanti in (("", 17000), ("Lontano_", 2200)):
        m = st.riduci(me, quanti)
        p, n = st.leggi(m)
        cengia.colora(m, p, cengia.crepe(p, n), 0.86)
        m.flip_normals()
        m.polygons.foreach_set("use_smooth", [True] * len(m.polygons))
        m.set_sharp_from_angle(angle=math.radians(38))
        if not m.uv_layers:
            m.uv_layers.new(name="UVMap")
        m.materials.clear()
        m.materials.append(bpy.data.materials.get("rupe_interna") or bpy.data.materials.new("rupe_interna"))  # la rupe senza licheni: qui non arriva il sole
        o = bpy.data.objects.new(prefisso + "Nicchia", m)
        bpy.context.scene.collection.objects.link(o)
        print(o.name, len(m.polygons), [round(v, 1) for v in o.dimensions])


# ---------------------------------------------------------------- grotta e pozzo

SALONE = [(3, 52), (18.5, 52), (23, 56), (23, 60), (18, 65), (4.9, 65), (4.9, 58.4), (3, 58.4)]
POZZO = (4.9, 8.1, 59.4, 62.6)
PILASTRI = ((13.2, 56.4, 1.0), (15.5, 61.6, 1.2))


def finisci(me, nome, quanti, lontani, chiaro=0.92):
    for prefisso, n_facce in (("", quanti), ("Lontano_", lontani)):
        m = st.riduci(me, n_facce)
        p, n = st.leggi(m)
        cengia.colora(m, p, cengia.crepe(p, n), chiaro)
        m.polygons.foreach_set("use_smooth", [True] * len(m.polygons))
        m.set_sharp_from_angle(angle=math.radians(38))
        if not m.uv_layers:
            m.uv_layers.new(name="UVMap")
        m.materials.clear()
        m.materials.append(bpy.data.materials.get("rupe_interna") or bpy.data.materials.new("rupe_interna"))
        o = bpy.data.objects.new(prefisso + nome, m)
        bpy.context.scene.collection.objects.link(o)
        print(o.name, len(m.polygons), [round(v, 1) for v in o.dimensions])


def grotta():
    """Pareti, volta e pavimento della cantina sul mare, col pozzo del montacarichi: si scolpisce l'aria e si guarda da dentro."""
    bm = bmesh.new()
    giu, su = ([bm.verts.new((x, y, z)) for x, y in SALONE] for z in (SALA, 8.4))
    bm.faces.new(giu)
    bm.faces.new(su)
    for i in range(len(SALONE)):
        k = (i + 1) % len(SALONE)
        bm.faces.new((giu[i], giu[k], su[k], su[i]))
    for x0, x1, y0, y1, z0, z1 in ((5, 21, 53.5, 63.5, 8, 10), (1, 4.8, 48.6, 52.4, SECCO, 5.2), (4.5, 6.4, 50.4, 52.4, SECCO, 5.2), (3, 9, 54.4, 58.4, -1.1, 2), (0.6, 3.4, 54.4, 58.4, -1.5, 4.6), (*POZZO, 7, 23.3)):
        cengia.cubo(bm, x0, x1, y0, y1, z0, z1)
    me = cengia.pelle(bm, 0.14)
    p, n = st.leggi(me)
    forma, fuori, _ = st.rilievo(p, n, rumore, frattale)
    x, z, y = p[:, 0], p[:, 1], -p[:, 2]
    lato = sfuma(1 - np.abs(n[:, 1]), 0.2, 0.7)
    pozzo = (x > 4.7) & (x < 8.3) & (y > 59.2) & (y < 62.7) & (z > 8.6)
    spinta = np.where(pozzo, 0.02 + np.clip(0.10 + 0.25 * forma, 0, 0.18), np.clip(0.30 + 0.45 * fuori + 0.40 * forma, 0.02, 0.85))
    q = p + n * (spinta * lato)[:, None]  # la roccia si ritira e non sporge mai: chi cammina tocca il grigio
    volta = n[:, 1] > 0.6
    q[:, 1] += np.where(volta, 0.05 + 0.45 * np.abs(rumore(p, 0.45, 35)) + 0.12 * np.abs(rumore(p, 1.6, 36)), 0)
    q[:, 1] += np.where(n[:, 1] < -0.6, 0.012 * rumore(p, 1.4, 37), 0)
    me.vertices.foreach_set("co", cengia.blender(q).ravel())

    def via(g):
        gx, gz, gy = g[:, 0], g[:, 1], -g[:, 2]
        aperto = (gy < 49.3) | (gx < 1.3) | (gz > CORTILE - 0.05)
        return aperto | (gx > X0) & (gx < X1) & (gy > Y0 - 0.1) & (gy < Y1 + 0.5) & (gz > BASSO - 0.2) & (gz < PIENO + 0.6)

    st.togli(me, via)
    me.flip_normals()
    finisci(me, "Grotta", 42000, 4200)
    # vista da fuori: le facce che guardano dentro non fermano il sole, questo corpo si'
    m = st.riduci(me, 3000)
    m.flip_normals()
    m.materials.clear()
    m.materials.append(bpy.data.materials["rupe_interna"])
    bpy.context.scene.collection.objects.link(bpy.data.objects.new("Ombra_Grotta", m))


def pilastri():
    """Due pilastri lasciati da chi ha scavato: larghi in basso e in alto, dove la volta ci si appoggia."""
    bm = bmesh.new()
    for x, y, r in PILASTRI:
        for z0, z1, r0, r1 in ((SALA - 0.1, 5, r * 1.15, r * 0.8), (5, 10.5, r * 0.8, r * 1.5)):
            bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=r0, radius2=r1, depth=z1 - z0, matrix=Matrix.Translation((x, y, (z0 + z1) / 2)))
    me = cengia.pelle(bm, 0.12)
    p, n = st.leggi(me)
    forma, fuori, _ = st.rilievo(p, n, rumore, frattale)
    q = p + n * (1, 0, 1) * np.clip(0.4 * fuori + 0.4 * forma, -0.18, 0.05)[:, None]
    me.vertices.foreach_set("co", cengia.blender(q).ravel())
    finisci(me, "Pilastri", 5000, 700)


def soglie(c):
    """Il gradino della bocca e quelli per risalire dalla barca, intagliati nella stessa roccia e bagnati."""
    for (x0, x1, y0, y1, z0, z1) in [(1.0, 6.4, 51.6, 52.1, SECCO - 0.2, SALA)] + [(7.6, 9.0, 57.2 + 0.4 * i, 58.45, -1.1, -0.45 + 0.4 * i) for i in range(3)]:
        pv.blocco(c, "rupe_interna", (x1 - x0, y1 - y0, z1 - z0 + 0.012), (x0, y0, z0), 0.035, 0.12, 0.003, 0.010, np.array([0.80, 0.78, 0.72]), dentro=0.2)


# ---------------------------------------------------------------- il prato

def terreno():
    """Lo stesso prato della locanda, con il buco: le facce si tagliano lungo i suoi quattro lati, il resto non si tocca."""
    bpy.ops.import_scene.gltf(filepath=str(RADICE / "assets/art/environments/narrows_riva/riva_porto.glb"))
    bpy.context.view_layer.update()
    prato = bpy.data.objects["prato_locanda"]
    m = prato.data
    m.transform(prato.matrix_world)
    prato.parent = None
    prato.matrix_world.identity()
    bm = bmesh.new()
    bm.from_mesh(m)
    x0, x1, y0, y1 = BUCO
    for x0, x1, y0, y1 in ((x0 - 0.03, x1 + 0.03, y0 - 0.02, y1 + 0.03), POZZO):
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        for co, no in (((x0, 0, 0), (1, 0, 0)), ((x1, 0, 0), (1, 0, 0)), ((0, y0, 0), (0, 1, 0)), ((0, y1, 0), (0, 1, 0))):
            vicine = [f for f in bm.faces if abs(f.calc_center_median().x - mx) < 3.2 and abs(f.calc_center_median().y - my) < 3.2]
            geo = list({e for f in vicine for e in (*f.verts, *f.edges)}) + vicine
            bmesh.ops.bisect_plane(bm, geom=geo, plane_co=co, plane_no=no)
        dentro = [f for f in bm.faces if x0 < f.calc_center_median().x < x1 and y0 < f.calc_center_median().y < y1]
        bmesh.ops.delete(bm, geom=dentro, context="FACES")
    bm.to_mesh(m)
    bm.free()
    prato.name = m.name = "prato_cortile"
    for o in list(bpy.data.objects):
        if o != prato:
            bpy.data.objects.remove(o)
    print("prato_cortile", len(m.polygons), "tolte", len(dentro))


if __name__ == "__main__":
    modelli = Path(sys.argv[1])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    pv.LATI.update(corno_acceso=1.0, rupe_interna=2.0)
    lavori = {"Rampa0": prima, "Rampa1": seconda, "Rampa2": terza, "Ripiano0": ripiano_basso, "Ripiano1": ripiano_alto, "Bocca": bocca, "BotolaChiusa": chiusa, "BotolaAperta": aperta, "Soglie": soglie}
    costruisci(lavori, 2900)
    nicchia()
    grotta()
    pilastri()
    bpy.ops.export_scene.gltf(filepath=str(modelli / "scaletta.glb"), **orti.FILE)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    terreno()
    bpy.ops.export_scene.gltf(filepath=str(modelli / "scaletta_terra.glb"), **orti.FILE)
