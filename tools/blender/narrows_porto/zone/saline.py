"""Le saline finite: la roccia e il sentiero, le quattro vasche, le chiuse, il pozzo di mare col bilanciere, le uova (parte 1); con
`casa_sale.py` la casa del sale, l'aia e le fascine (parte 2). Mancano la scala e la rupe.

    python3 saline.py CARTELLA_GLB        (bpy e meshoptimizer da PyPI; circa 20 secondi)

Scrive saline.glb. Forma e quote vengono da `ampliamento.py`, i cui pezzi grigi restano a fermare Wren: qui c'e' solo quello che si vede.
Tavole approvate (D-132): env_narrows_saline_*_01.jpg, env_narrows_zone_elementi_01.jpg.

Come funziona: l'alta marea entra dalla bocca sul mare nel pozzo, la soglia ne trattiene fino a +0,40; il bilanciere la alza nel canale di
legno; da li' scende da sola di vasca in vasca, sempre piu' salata, attraverso tre chiuse. In ogni vasca un pozzetto tiene tre uova di
terracotta di densita' diversa: quando galleggiano tutte, il sale si raccoglie. Acqua e uova le muove salt_pans.gd.
"""
import json
import math
import os
import sys
from pathlib import Path

os.environ["SENZA_DANNI"] = "1"
import bpy
import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from shapely import contains_xy, distance, points
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union

QUI = Path(__file__).parent
sys.path[:0] = [str(QUI), str(QUI.parent)]
import ampliamento as A  # noqa: E402
import facce_nascoste  # noqa: E402
import molo as M  # noqa: E402
import sfoltisci  # noqa: E402

G, SU, SALE, orti, pv, gr = M.G, M.SU, A.SALE, M.orti, M.pv, M.gr
pv.LATI.update(sale_grosso=1.0, uovo_saline=1.0, quercia_argento=pv.LATI.get("quercia_argento", 1.0))
VASCHE = list(A.VASCHE.values())
TETTO_VICINO, TETTO_LONTANO = 145_000, 16_000  # triangoli di questa parte; tutte le saline: 180 e 12 mila
CROSTA = np.array([1.10, 1.08, 1.02])
GRIGIO = (0.74, 0.67, 0.57)  # il legno che ha preso sole e sale
VISIBILE = -1.9  # sotto la bassa viva (-1,47) la roccia e' una falda sola




def trave(c, a, b, largo, alto=None, colore=GRIGIO, materiale="quercia_argento", **come):
    """Le travi del molo nella quercia argentata del bilanciere."""
    M.trave(c, a, b, largo, alto, colore, materiale, **come)


# ---------------------------------------------------------------- la roccia

def rumore(p, seme, scala):
    return pv.onda(np.c_[p, np.zeros(len(p))] if p.shape[1] == 2 else p, seme, scala)


def contorno():
    """La riva delle saline con il sentiero, in un giro solo, senza il lato contro la rupe."""
    return unary_union([Polygon(A.RIVA_SALINE), Polygon(A.fascia(A.SENTIERO, -A.MEZZO_SENTIERO, A.MEZZO_SENTIERO)).buffer(0.01)])


RUPE = LineString([(94, -46), (94, -24), (84, -14)])  # di qua c'e' la parete, non il mare


def quota(x, z):
    """Il piano calpestabile: le saline piatte, il sentiero come nel grigio."""
    return np.where(x > 77.5, SALE, [A.quota_sentiero(v) for v in x])


def conche(q):
    """Le conche che il mare ha sciolto nella roccia: poco fonde, perche' ci si cammina sopra. Da 0 a 1.

    Stanno a gruppi, di misure diverse: sparse dappertutto, dall'alto sembravano timbri."""
    n = 0.42 * rumore(q, 41, 2.3) + 0.24 * rumore(q, 42, 0.8) + 0.62 * rumore(q, 43, 7.5)
    return np.clip((n - 0.50) / 0.34, 0, 1)


def roccia():
    """Un piano a banchi con le conche, e la riva che scende al mare a gradoni, come la fanno gli strati."""
    forma = contorno()
    giro = np.array(forma.exterior.segmentize(0.42).coords)[:-1]
    if Polygon(giro).exterior.is_ccw:  # cosi' il mare sta a sinistra di chi percorre il giro
        giro = giro[::-1]
    n = len(giro)
    t = np.roll(giro, -2, 0) - np.roll(giro, 2, 0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    fuori = np.c_[-t[:, 1], t[:, 0]]
    sporge = ~contains_xy(forma, *(giro + fuori * 0.3).T)
    assert sporge.mean() > 0.95, sporge.mean()
    mare = distance(points(giro), RUPE) > 0.3
    orlo = giro + fuori * (np.clip(0.16 + 0.22 * rumore(giro, 7, 1.3), 0, 0.5) * mare)[:, None]
    q0 = quota(*giro.T)
    # --- il piano
    buchi = [box(*v["lati"]).buffer(0.10, join_style=2) for v in VASCHE] + [box(*A.POZZO).buffer(0.15, join_style=2)]
    caso = np.random.default_rng(3)
    x0, z0, x1, z1 = forma.bounds
    X, Z = np.meshgrid(np.arange(x0, x1, 0.46), np.arange(z0, z1, 0.46))
    sparsi = np.c_[X.ravel(), Z.ravel()] + caso.uniform(-0.15, 0.15, (X.size, 2))
    dentro = contains_xy(forma.buffer(-0.35), *sparsi.T)
    for b in buchi:
        dentro &= ~contains_xy(b.buffer(0.25), *sparsi.T)
    punti, lati = [*orlo], [(i, (i + 1) % n) for i in range(n)]
    for b in buchi:
        c = np.array(b.exterior.segmentize(0.9).coords)[:-1]
        lati += [(len(punti) + i, len(punti) + (i + 1) % len(c)) for i in range(len(c))]
        punti += [*c]
    punti += [*sparsi[dentro]]
    v, _e, f, *_ = delaunay_2d_cdt([Vector(p) for p in punti], lati, [], 0, 1e-5)
    v, f = np.array([tuple(p) for p in v]), np.array([tuple(q) for q in f if len(q) == 3])
    mezzo = v[f].mean(1)
    tieni = contains_xy(Polygon(orlo), *mezzo.T)
    for b in buchi:
        tieni &= ~contains_xy(b, *mezzo.T)
    f = f[tieni]
    assert np.allclose(v[:n], orlo, atol=1e-4)
    dal_mare = distance(points(v), forma.exterior)
    lontano = np.minimum.reduce([distance(points(v), b) for b in buchi])
    pozza = conche(v) * np.clip(dal_mare / 0.8, 0, 1) * np.clip((lontano - 0.3) / 0.6, 0, 1)
    alto = quota(*v.T) - 0.012 + (0.010 * rumore(v, 5, 1.1) + 0.022 * np.round(2 * rumore(v, 6, 2.8)) / 2) * np.clip(lontano, 0, 1) * np.clip(dal_mare / 0.5, 0, 1) - 0.040 * pozza - 0.05 * np.clip(1 - dal_mare / 0.45, 0, 1)
    sopra = np.c_[v[:, 0], -v[:, 1], alto]
    f = np.where((np.cross(sopra[f[:, 1]] - sopra[f[:, 0]], sopra[f[:, 2]] - sopra[f[:, 0]])[:, 2] < 0)[:, None], f[:, ::-1], f)
    tinta = 0.92 + 0.14 * rumore(v, 11, 2.6) + 0.08 * rumore(v, 12, 0.7)
    col = np.c_[tinta[:, None] * (1.0, 0.985, 0.95), 1 - pozza]
    pezzi = [("sopra", sopra, f, col)]
    # --- la riva: banchi di roccia spessi un palmo o due, ognuno arretra o sporge a blocchi
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(giro, axis=0), axis=1))]
    righe, colori = [sopra[:n]], [col[:n]]
    spessi = [0.34, 0.46, 0.38, 0.52, 0.44, 0.50, 0.46]
    giu, largo = 0.0, np.linalg.norm(orlo - giro, axis=1)
    for i, h in enumerate(spessi):
        blocchi = np.round(2.5 * rumore(np.c_[s, np.full(n, i * 7.3)], 20 + i, 2.2)) / 2.5  # a salti: i giunti ritti della roccia
        passo = np.clip(0.20 + 0.34 * blocchi + 0.08 * rumore(np.c_[s, np.full(n, i * 3.1)], 40 + i, 0.6), -0.04, 0.75)
        prossimo = np.maximum(largo + passo * (0.4 if i == 0 else 1), 0.05) * mare
        ondeggia = 0.07 * rumore(np.c_[s, np.full(n, i)], 60 + i, 3.5)
        giu += h
        z_ = np.maximum(q0 - giu + ondeggia, VISIBILE - 0.05 * i)
        scuro = 1.0 + 0.16 * rumore(np.c_[s, np.full(n, i * 5.0)], 80 + i, 1.0)
        for quanto, chiaro in ((largo + 0.03, 0.62), (prossimo, 1.0)):  # il piede del banco, poi il piano di quello sotto
            p = giro + fuori * quanto[:, None]
            righe.append(np.c_[p[:, 0], -p[:, 1], z_ + (0.0 if chiaro < 1 else -0.03)])
            colori.append(np.c_[(scuro * chiaro)[:, None] * (0.97, 0.95, 0.91), np.ones(n)])
        largo = prossimo
    p = giro + fuori * (largo + 2.2 * mare)[:, None]
    righe.append(np.c_[p[:, 0], -p[:, 1], np.full(n, A.FONDO)])
    colori.append(np.c_[np.full((n, 3), 0.6), np.ones(n)])
    m = len(righe)
    f = [(r * n + i, (r + 1) * n + i, (r + 1) * n + (i + 1) % n, r * n + (i + 1) % n) for r in range(m - 1) for i in range(n) if mare[i] or mare[(i + 1) % n]]
    f = np.array(f)
    p = np.concatenate(righe)
    prova = f[len(f) // 2]
    lato = np.cross(p[prova[1]] - p[prova[0]], p[prova[3]] - p[prova[0]])[:2] @ (fuori[prova[0] % n] * (1, -1))
    pezzi.append(("riva", p, f if lato > 0 else f[:, ::-1], np.concatenate(colori)))
    # --- a zone, perche' ognuna si alleggerisca da sola con la distanza
    zone = {"RocciaNord": lambda x, z: (x > 80) & (z < -21), "RocciaSud": lambda x, z: (x > 80) & (z >= -21), "RocciaSentiero": lambda x, z: x <= 80}
    for nome, chi in zone.items():
        P, F, C, base = [], [], [], 0
        for _t, p, f, c in pezzi:
            q = p[f].mean(1)
            g = f[chi(q[:, 0], -q[:, 1])]
            usati, g = np.unique(g, return_inverse=True)
            g = g.reshape(-1, f.shape[1])
            P.append(p[usati]), C.append(c[usati]), F.extend((g + base).tolist())
            base += len(usati)
        o = orti.maglia(nome, np.concatenate(P), F, "roccia_saline", np.concatenate(C))
        with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o], selected_editable_objects=[o]):
            bpy.ops.object.shade_smooth_by_angle(angle=math.radians(42))


# ---------------------------------------------------------------- vasche e chiuse

def pietra(c, p0, misure, gira=0.0, tondo=0.045, passo=0.30, chiara=0.95, senza=((2, 0),), grosso=0.014):
    """Un concio con l'angolo basso in p0 (x, z, y), lungo x, girato di `gira` nel piano."""
    co, si = math.cos(gira), math.sin(gira)
    base = np.array([(co, si, 0), (-si, co, 0), (0, 0, 1)])
    M.su_granito(c, lambda k: pv.blocco(k, "pietra", misure, lambda p: p @ base + G(*p0), tondo, passo, 0.006, grosso, pv.tinta_pietra(k, chiara), senza=senza, dentro=0.2))


def filare(c, a, b, largo, y0, y1, pezzo=(0.5, 0.95), salta=(), senza=((2, 0),)):
    """Una fila di conci da a a b (x, z), larga `largo` a sinistra di chi va da a a b visto dall'alto (con z in giu')."""
    lungo = math.dist(a, b)
    gira = math.atan2(-(b[1] - a[1]), b[0] - a[0])
    s = 0.0
    while s < lungo - 0.01:
        w = c.a_caso(*pezzo)
        if lungo - s - w < pezzo[0] * 0.7:
            w = lungo - s
        if not any(q0 < s + w / 2 < q1 for q0, q1 in salta):
            x, z = a[0] + math.cos(gira) * (s + 0.006), a[1] - math.sin(gira) * (s + 0.006)
            pietra(c, (x, z, y0), (w - 0.012, largo + c.a_caso(-0.01, 0.045), y1 - y0 + c.a_caso(-0.022, 0.018)), gira, senza=senza)
        s += w


def vasca(i):
    def fai(c):
        v = VASCHE[i]
        x0, z0, x1, z1 = v["lati"]
        k, giu, su = A.CORDOLO, A.FONDO_VASCA - 0.06, SALE + A.ALTO_CORDOLO
        # l'argine: i lati lunghi passano, quelli corti stanno in mezzo
        filare(c, (x0 - k, z0), (x1 + k, z0), k, giu, su)
        filare(c, (x1 + k, z1), (x0 - k, z1), k, giu, su)
        filare(c, (x0, z1), (x0, z0), k, giu, su)
        filare(c, (x1, z0), (x1, z1), k, giu, su)
        a, b, c1, d = A.pozzetto(v)
        fondo_vasca(c, v, (a, b, c1, d), i)
        # il pozzetto: pareti di lastre ritte e l'orlo di quattro pietre
        h0, h1 = A.FONDO_POZZETTO, A.FONDO_VASCA + 0.015
        for p, q in (((a, b), (c1, b)), ((c1, b), (c1, d)), ((c1, d), (a, d)), ((a, d), (a, b))):
            filare(c, q, p, 0.09, h0, h1 + 0.02, (0.5, 0.9))
        c.aggiungi("granito_molo", [G(a, d, h0), G(c1, d, h0), G(c1, b, h0), G(a, b, h0)], [[0, 1, 2, 3]], np.array([[(a, -d), (c1, -d), (c1, -b), (a, -b)]]), (0.62, 0.60, 0.52))
        palo_delle_uova(c, a, b, c1, d)
    return fai


def palo_delle_uova(c, a, b, c1, d):
    """Il paletto sul cordolo dove sono legate le tre corde."""
    x, z = (a + c1) / 2, VASCA_SUD(d)
    orti.legno(c, G(x, z, SALE - 0.05), G(x, z, SALE + 0.62), 0.058, np.array([0.60, 0.52, 0.42]) * 1.15, 0.004, 0.06)
    if not orti.LONTANO:
        orti.lega(c, G(x, z, SALE + 0.43), SU, 0.066, 4, 0.009)
    for s in (-0.11, 0.11):  # due zeppe lo tengono ritto fra i conci
        orti.sasso(c, G(x + s, z, SALE + A.ALTO_CORDOLO - 0.03), (0.13, 0.15, 0.10), c.a_caso(0, 3), 0, "granito_molo", 1.0, 0.25)


def VASCA_SUD(d):
    return d + 0.35 + A.CORDOLO / 2


def onde_rastrello(x, z, centro):
    """Le strisce che lascia il rastrello: archi attorno a chi lo tira. Ritorna quanto e' alto il sale, da 0 a 1."""
    dx, dz = x - centro[0], z - centro[1]
    r = np.hypot(dx, dz) + 0.10 * np.sin(np.arctan2(dz, dx) * 5)
    return (0.5 + 0.5 * np.cos(r / 0.36 * 2 * math.pi)) ** 1.4


def fondo_vasca(c, v, buco, i):
    x0, z0, x1, z1 = v["lati"]
    sale = i == 3
    fitto = (0.9 if orti.LONTANO else 0.10) if sale else (3.0 if orti.LONTANO else 0.5)
    def tacche(a, b, mezzi):
        q = [a, *mezzi, b]
        return np.unique(np.concatenate([np.linspace(p, r, max(1, round((r - p) / fitto)) + 1) for p, r in zip(q[:-1], q[1:])]).round(4))
    xs, zs = tacche(x0 - 0.02, x1 + 0.02, (buco[0], buco[2])), tacche(z0 - 0.02, z1 + 0.02, (buco[1], buco[3]))
    X, Z = np.meshgrid(xs, zs, indexing="ij")
    q = np.c_[X.ravel(), Z.ravel()]
    if sale:
        orlo = np.minimum.reduce([q[:, 0] - x0, x1 - q[:, 0], q[:, 1] - z0, z1 - q[:, 1]])
        pozzo = distance(points(q), box(*buco))
        onda = onde_rastrello(q[:, 0], q[:, 1], (x0 - 1.5, z1 + 2.0))
        h = A.FONDO_VASCA + 0.022 + 0.058 * onda * np.clip(orlo / 0.35, 0.25, 1) * np.clip(pozzo / 0.3, 0, 1) + 0.010 * rumore(q, 31, 0.35) - 0.02 * np.clip(1 - pozzo / 0.2, 0, 1)
        col = (0.80 + 0.20 * onda)[:, None] * np.array([1.0, 0.985, 0.97])
    else:
        h = A.FONDO_VASCA + 0.008 * rumore(q, 31 + i, 0.9)
        base = np.array([(0.62, 0.66, 0.56), (0.66, 0.66, 0.56), (0.86, 0.60, 0.50)][i])
        col = base * (0.90 + 0.22 * rumore(q, 35 + i, 1.2))[:, None]
    n, m = len(xs), len(zs)
    f = np.array([[a * m + b, a * m + b + 1, (a + 1) * m + b + 1, (a + 1) * m + b] for a in range(n - 1) for b in range(m - 1)
                  if not (buco[0] < (xs[a] + xs[a + 1]) / 2 < buco[2] and buco[1] < (zs[b] + zs[b + 1]) / 2 < buco[3])])
    p = np.c_[q[:, 0], -q[:, 1], h]
    c.aggiungi("sale_grosso" if sale else "granito_molo", p, f, p[f][:, :, :2], col)


def chiuse(c):
    """Tre paratoie di legno fra due ritti, e la canaletta coperta che passa sotto i piedi."""
    for (ax, az), (bx, bz) in A.CHIUSE:
        lungo = math.dist((ax, az), (bx, bz))
        d = np.array([bx - ax, bz - az]) / lungo
        l = np.array([-d[1], d[0]])
        q = lambda avanti, lato, y: G(ax + d[0] * avanti + l[0] * lato, az + d[1] * avanti + l[1] * lato, y)
        s = A.CORDOLO / 2
        for lato in (-0.31, 0.31):
            trave(c, q(s, lato, SALE - 0.20), q(s, lato, SALE + 0.58), 0.13, 0.11, GRIGIO, tondo=0.014, storta=0.004)
        for j in range(3):  # la paratoia: tre assi messe di piatto, scorre fra i ritti
            trave(c, q(s, -0.25, SALE - 0.10 + 0.17 * j), q(s, 0.25, SALE - 0.10 + 0.17 * j), 0.035, 0.165, (0.64, 0.57, 0.47), tondo=0.006, storta=0.002)
        trave(c, q(s, 0, SALE + 0.30), q(s, 0, SALE + 0.74), 0.05, 0.05, GRIGIO, tondo=0.01)
        trave(c, q(s, -0.16, SALE + 0.75), q(s, 0.16, SALE + 0.75), 0.045, 0.045, GRIGIO, tondo=0.012)
        # coperchio: lastre a filo del piano, da un cordolo all'altro
        t = A.CORDOLO + 0.04
        while t < lungo - A.CORDOLO - 0.05:
            w = min(c.a_caso(0.42, 0.70), lungo - A.CORDOLO - 0.03 - t)
            if lungo - A.CORDOLO - t - w < 0.25:
                w = lungo - A.CORDOLO - 0.03 - t
            giro = [np.array((ax, az)) + d * u + l * (e * 0.40) for u, e in ((t, -1), (t + w, -1), (t + w, 1), (t, 1))]
            M.lastra(c, Polygon([tuple(g) for g in giro]), SALE + 0.022, 0.10, 0.025)
            t += w
        # dall'altra parte l'acqua esce da una doccia di legno, sopra il pelo della vasca
        for e in (-0.13, 0.13):
            trave(c, q(lungo - 0.30, e, SALE + 0.155), q(lungo + 0.34, e, SALE + 0.135), 0.035, 0.13, GRIGIO, tondo=0.008)
        trave(c, q(lungo - 0.30, 0, SALE + 0.12), q(lungo + 0.36, 0, SALE + 0.10), 0.28, 0.035, GRIGIO, tondo=0.006)


# ---------------------------------------------------------------- pozzo di mare e bilanciere

def pozzo(c):
    x0, z0, x1, z1 = A.POZZO
    for giro, (y0, y1) in enumerate(((SALE - 0.06, SALE + 0.27), (SALE + 0.27, SALE + 0.55))):
        k = 0.40
        if giro:  # gli angoli si incrociano da un corso all'altro
            filare(c, (x0, z1 + k), (x0, z0 - k), k, y0, y1, (0.6, 1.1))
            filare(c, (x1, z0 - k), (x1, z1 + k), k, y0, y1, (0.6, 1.1))
            filare(c, (x0, z0), (x1, z0), k, y0, y1, (0.5, 0.9))
            filare(c, (x1, z1), (x0, z1), k, y0, y1, (0.5, 0.9))
        else:
            filare(c, (x0 - k, z0), (x1 + k, z0), k, y0, y1, (0.6, 1.1))
            filare(c, (x1 + k, z1), (x0 - k, z1), k, y0, y1, (0.6, 1.1))
            filare(c, (x0, z1), (x0, z0), k, y0, y1, (0.5, 0.9))
            filare(c, (x1, z0), (x1, z1), k, y0, y1, (0.5, 0.9))
    conci = dict(pezzo=(0.35, 0.7), corso=(0.28, 0.40), passo=0.5, sporge=0.02)
    centro = ((x0 + x1) / 2, (z0 + z1) / 2)
    for a, b in (((x0, z0), (x1, z0)), ((x1, z0), (x1, z1)), ((x1, z1), (x0, z1)), ((x0, z1), (x0, z0))):
        oltre = tuple(2 * (a[i] + b[i]) / 2 - centro[i] for i in (0, 1))
        M.parete(c, a, b, oltre, A.FONDO_POZZO, SALE, **conci)
    h = A.FONDO_POZZO
    c.aggiungi("granito_molo", [G(x0, z1, h), G(x1, z1, h), G(x1, z0, h), G(x0, z0, h)], [[0, 1, 2, 3]], np.array([[(x0, -z1), (x1, -z1), (x1, -z0), (x0, -z0)]]), (0.4, 0.4, 0.34))
    bocca(c)


def bocca(c):
    """Dove entra il mare: un telaio di granito nella riva, la soglia a +0,40 e la saracinesca alzata."""
    x, z = A.BOCCA
    for lato in (-1, 1):
        for y0, y1 in ((-0.55, 0.05), (0.05, 0.62), (0.62, 1.10)):
            pietra(c, (x - 0.35, z + (0.79 if lato > 0 else -0.37), y0), (1.0 + c.a_caso(-0.05, 0.05), 0.42, y1 - y0 - 0.012), 0, 0.04, 0.34)
    pietra(c, (x - 0.35, z + 0.80, 1.08), (1.02, 1.60, 0.24), 0, 0.05, 0.4)  # l'architrave, a filo del piano
    pietra(c, (x - 0.30, z + 0.38, -0.55), (0.80, 0.76, A.SOGLIA + 0.55), 0, 0.05, 0.3)
    q = np.array([G(x - 0.28, z + 0.38, 0.3), G(x - 0.28, z - 0.38, 0.3), G(x - 0.28, z - 0.38, 1.1), G(x - 0.28, z + 0.38, 1.1)])
    c.aggiungi("granito_molo", q, [[0, 1, 2, 3]], np.array([[(0, 0), (1, 0), (1, 1), (0, 1)]]), (0.03, 0.03, 0.03), False)  # dentro e' buio
    for j in range(2):
        trave(c, G(x + 0.20, z - 0.36, 0.86 + 0.17 * j), G(x + 0.20, z + 0.36, 0.86 + 0.17 * j), 0.05, 0.165, (0.62, 0.56, 0.46), tondo=0.008)


def bilanciere(c):
    """Una leva: il sasso pesa quasi quanto il secchio pieno, cosi' lo si alza con due dita."""
    x, z = A.FORCA
    a, b = (np.array([p[0], -p[2], p[1]]) for p in A.PERTICA)
    perno = a + (b - a) * ((-z - a[1]) / (b[1] - a[1]))
    tinta = np.array([0.66, 0.60, 0.52]) * 1.1
    orti.legno(c, G(x, z, SALE - 0.3), perno + (0.0, 0, -0.16), 0.155, tinta, 0.012, 0.20)
    for s in (-1, 1):  # la forcella: due rami dello stesso tronco
        orti.legno(c, perno + (s * 0.03, 0, -0.62), perno + (s * 0.24, 0, 0.42), 0.082, tinta, 0.006, 0.22)
    M.ferro(c, perno - (0.30, 0, 0), perno + (0.30, 0, 0), 0.034, 0.034)
    orti.legno(c, b + (b - a) * 0.05, a - (b - a) * 0.03, 0.082, tinta * 1.05, 0.016, 0.34)
    for g in range(5):  # i sassi incalzati al piede
        ang = g * 1.256 + 0.3
        orti.sasso(c, G(x + 0.34 * math.cos(ang), z + 0.34 * math.sin(ang), SALE - 0.05), (0.42, 0.34, 0.34), ang, 0.08, "granito_molo", 1.0, 0.3)
    # il contrappeso, stretto da due giri di corda
    peso = G(115.75, -10.5, SALE + 1.02)
    k = pv.Cantiere(5)
    m = np.array([0.66, 0.56, 0.54])
    pv.blocco(k, "pietra", m, lambda p: p - m / 2 + peso, 0.26, 0.14, 0.008, 0.045, np.array([0.92, 0.90, 0.86]))
    for p, f, uv, col, liscio in k.parti["pietra"]:
        c.parti["granito_molo"].append((p, f, uv, col, liscio))
    sopra = a + (b - a) * ((peso[1] - a[1]) / (b[1] - a[1]))
    alto = sopra[2] - peso[2]
    for dx in (-0.10, 0.10):
        t = np.linspace(0, 2 * math.pi, 9 if orti.LONTANO else 25)
        giro = np.stack([np.full(len(t), dx), np.sin(t) * (0.30 - 0.18 * (np.cos(t) > 0.2)), np.where(np.cos(t) > 0, np.cos(t) * (alto + 0.10), np.cos(t) * 0.29)], 1)
        pv.filo(c, giro + peso, 0.019, k=4 if orti.LONTANO else 6)
    # la corda e il secchio, sopra il pozzo
    giu = np.array([a[0], a[1], SALE + 0.98])
    pv.filo(c, np.linspace(a + (0, 0, 0.02), giu, 2 if orti.LONTANO else 7), 0.014, k=4 if orti.LONTANO else 6)
    orti.lega(c, a + (b - a) * 0.004, b - a, 0.068, 5, 0.013)
    orti.lega(c, giu - (0, 0, 0.03), SU, 0.018, 5, 0.010)
    r, h = 0.19, 0.38
    fondo_ = giu - (0, 0, 0.28 + h)
    pv.tornito(c, [(0.001, 0.02), (r * 0.82, 0.02), (r * 0.84, 0.0), (r, h), (r - 0.022, h), (r * 0.80, 0.05), (0.001, 0.05)], lambda p: p + fondo_, "larice_molo", np.array([0.80, 0.70, 0.56]), 8 if orti.LONTANO else 18)
    for q in (0.08, 0.30):
        w = r * (0.84 + 0.16 * q / h)
        pv.tornito(c, [(w, q - 0.018), (w + 0.006, q - 0.016), (w + 0.008, q + 0.016), (w, q + 0.018)], lambda p: p + fondo_, "ferro_forgiato", M.FERRO * 2, 8 if orti.LONTANO else 18)
    for s in (-1, 1):
        pv.filo(c, [giu, fondo_ + (s * r, 0, h - 0.03)], 0.011, k=4 if orti.LONTANO else 6)


def canale(c):
    """Il tronco scavato che porta l'acqua dal pozzo alla prima vasca: pende di venti centimetri."""
    z, x0, x1 = -16.1, 115.35, 112.75
    y = lambda x: SALE + 0.34 + 0.20 * (x - x1) / (x0 - x1)
    for s in (-1, 1):
        trave(c, G(x0, z + s * 0.145, y(x0) + 0.11), G(x1, z + s * 0.145, y(x1) + 0.11), 0.05, 0.22, GRIGIO, tondo=0.012)
    trave(c, G(x0, z, y(x0)), G(x1, z, y(x1)), 0.34, 0.055, GRIGIO, tondo=0.01)
    pietra(c, (113.75, z + 0.22, SALE - 0.04), (0.34, 0.44, 0.40), 0.05, 0.05, 0.25)


# ---------------------------------------------------------------- sale

def mucchi(c):
    """I coni a scolare: l'acqua amara cola via sul piano di roccia."""
    for i, x in enumerate((95.3, 97.9, 100.5)):
        n, m = (10, 4) if orti.LONTANO else (30, 11)
        a, t = np.meshgrid(np.linspace(0, 2 * math.pi, n, endpoint=False), np.linspace(0, 1, m), indexing="ij")
        r = 0.98 * (1 - t) ** 0.94
        alto = 0.98 * t ** 1.08
        p = np.stack([np.cos(a) * r, np.sin(a) * r, alto], -1).reshape(-1, 3)
        p[:, :2] *= (1 + 0.07 * rumore(p * (1, 1, 1.5), 50 + i, 0.45) * (1 - t.ravel()))[:, None]
        p[:, 2] = p[:, 2] * (1 - 0.05 * i) + 0.03 * rumore(p, 53 + i, 0.3) * np.sin(t.ravel() * math.pi)
        p += G(x, -10.6, SALE - 0.012)
        f = np.array([[u * m + w, ((u + 1) % n) * m + w, ((u + 1) % n) * m + w + 1, u * m + w + 1] for u in range(n) for w in range(m - 1)])
        col = (0.86 + 0.14 * np.clip(t.ravel() * 2, 0, 1))[:, None] * np.array([1.0, 0.99, 0.975])
        c.aggiungi("sale_grosso", p, f, p[f][:, :, :2] + p[f][:, :, 2:3], col)


def rastrello(c):
    """La tavola con il manico lungo, appoggiata al cordolo della vasca del sale: chi lavora e' appena andato via."""
    x, z = 103.33, -14.6
    a, b = G(x + 0.50, z, SALE + 0.05), G(x - 1.75, z - 0.35, SALE + 0.18)
    trave(c, a + (0, 0.42, 0.02), a + (0, -0.42, 0.02), 0.03, 0.17, GRIGIO, tondo=0.006)
    orti.legno(c, a + (0, 0, 0.05), b, 0.019, np.array([0.75, 0.66, 0.54]), 0.004, 0.05)


# ---------------------------------------------------------------- cio' che si muove

UOVA = (("UovoBianco", (0.86, 0.84, 0.78)), ("UovoOcra", (0.80, 0.50, 0.17)), ("UovoRosso", (0.42, 0.10, 0.08)))
R_UOVO = 0.120


def uovo(colore):
    def fai(c):
        """Terracotta invetriata, cava: la densita' la dice la sabbia chiusa dentro. Origine al centro."""
        t = np.linspace(0, math.pi, 13)
        prof = np.stack([np.maximum(np.sin(t) * R_UOVO, 0.0005), -np.cos(t) * R_UOVO * 1.06], 1)
        pv.tornito(c, prof, lambda p: p, "uovo_saline", np.array(colore), 22, fibra=False)
        g = np.linspace(-0.25, math.pi + 0.25, 11)
        pv.filo(c, np.stack([np.cos(g) * 0.038, 0 * g, R_UOVO * 1.03 + 0.006 + np.sin(g) * 0.046], 1), 0.013, "uovo_saline", np.array(colore) * 0.95, 7)
    return fai


def cavo(c):
    """Corda lunga un metro lungo z del gioco: chi la regge la gira e la allunga (salt_pans.gd)."""
    t = np.linspace(0, 1, 9)
    pv.filo(c, np.stack([0 * t, -t, -0.10 * 4 * t * (1 - t)], 1), 0.008, colore=(0.80, 0.72, 0.58), k=5)


def acque():
    """I peli d'acqua: uno per vasca, con il sale scritto nel colore (rosso, da 0 a 1) e quanto e' fonda (verde, metri)."""
    for i, v in enumerate(VASCHE):
        x0, z0, x1, z1 = v["lati"] if i < 3 else A.pozzetto(v)
        sale = (v["densita"] - 1.03) / 0.17
        p, f, c = [], [], []
        tratti = [(x0, z0, x1, z1)] if i == 3 else A.meno((x0, z0, x1, z1), [A.pozzetto(v)]) + [A.pozzetto(v)]
        for j, (a, b, d, e) in enumerate(tratti):
            fondo_ = v["pelo"] - (A.FONDO_POZZETTO if j == len(tratti) - 1 else A.FONDO_VASCA)
            f.append(tuple(range(len(p), len(p) + 4)))
            p += [G(a, e, v["pelo"]), G(d, e, v["pelo"]), G(d, b, v["pelo"]), G(a, b, v["pelo"])]
            c += [(sale, fondo_, 0, 1)] * 4
        orti.maglia(f"Acqua{i}", p, f, "salamoia", c)
    x0, z0, x1, z1 = A.POZZO
    orti.maglia("AcquaPozzo", [G(x0, z1), G(x1, z1), G(x1, z0), G(x0, z0)], [(0, 1, 2, 3)], "salamoia", [(0, 1.3, 0, 1)] * 4)


MOSSI = {**{n: uovo(k) for n, k in UOVA}, "Cavo": cavo}
NUOVI = {"granito_molo": "granito_saline"}

LARGHI = {"CasaMuri": 0.014, "CasaCamino": 0.014, "Fascine": 0.009, "CasaTetto": 0.008, "Focolare": 0.008}  # quanto si puo' scostare la maglia sfoltita (m): il pietrame e' ruvido


def errore(nome, punti):
    return np.full(len(punti), 0.003 if nome in MOSSI else LARGHI.get(nome, 0.006), np.float32)


def costruisci():
    import casa_sale  # qui, perche' usa i pezzi di questo file
    SOLO_VICINO = ("Rastrello", *casa_sale.DENTRO)
    roccia()
    acque()
    lavori = {f"Vasca{i}": vasca(i) for i in range(4)} | {"Chiuse": chiuse, "Pozzo": pozzo, "Bilanciere": bilanciere, "Canale": canale, "Mucchi": mucchi, "Rastrello": rastrello} | casa_sale.LAVORI | MOSSI
    far, vicini = {}, {}
    for prefisso in ("", "Lontano_"):
        orti.LONTANO = bool(prefisso)
        if prefisso:
            gr.alla_buona()
            pv.blocco = orti.cassa_da_ritoccare
        for i, (nome, fai) in enumerate(lavori.items()):
            if prefisso and nome in MOSSI or prefisso and nome in SOLO_VICINO:
                continue
            c = pv.Cantiere(8100 + i)
            fai(c)
            M.senza_nulle(c)
            if prefisso:
                c.parti = {m: [(*q[:4], q[4] and len(q[0]) > 20) for q in v] for m, v in c.parti.items()}
            o = c.finisci(prefisso + nome)
            if not prefisso:
                vicini[nome] = o
                far[nome] = float(math.ceil(14 + max(o.dimensions) / 2))
        if not prefisso:
            fermi = [o for n, o in vicini.items() if n not in MOSSI]
            prima = sum(M.triangoli(o) for o in fermi)
            casa = [o for o in fermi if o.name in casa_sale.STANZA]
            resto = [o for o in fermi if o not in casa]
            facce_nascoste.togli(resto, ("sale_grosso",), casa)
            facce_nascoste.togli(casa, ("sale_grosso",), resto, casa_sale.FESSURA)
            print("facce nascoste tolte:", prima, "->", sum(M.triangoli(o) for o in fermi))
    gr.alla_buona(vero=True)
    orti.LONTANO = False
    for o in bpy.data.objects:
        for s in o.material_slots:
            nuovo = NUOVI.get(s.material.name)
            if nuovo and o.name.removeprefix("Lontano_") in casa_sale.MURI:
                nuovo = "muro_saline"
            if nuovo:
                s.material = bpy.data.materials.get(nuovo) or bpy.data.materials.new(nuovo)
    return {n: d for n, d in far.items() if n not in MOSSI and n not in SOLO_VICINO}


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    far = costruisci()
    lontani = sum(M.triangoli(o) for o in bpy.data.objects if o.name.startswith("Lontano_"))
    file = str(Path(sys.argv[1]) / "saline.glb")
    bpy.ops.export_scene.gltf(filepath=file, **orti.FILE)
    conti = sfoltisci.sfoltisci(file, errore, lambda nome, materiale: nome.startswith(("Lontano_", "Acqua")) or materiale == "roccia_saline")
    conti = {n: q for n, q in conti.items() if not n.startswith("Lontano_")}
    vicino = sum(q[1] for q in conti.values())
    print("sfoltiti:", sum(q[0] for q in conti.values()), "->", vicino, {n: q[1] for n, q in conti.items()})
    print("far_from", json.dumps(far))
    print(f"vicino {vicino} su {TETTO_VICINO}, lontano {lontani} su {TETTO_LONTANO}")
    assert vicino <= TETTO_VICINO and lontani <= TETTO_LONTANO
