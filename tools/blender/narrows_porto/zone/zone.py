"""Porto di The Narrows piu' le tre zone nuove, in grigio: cantina del mare, cava con pineta, secca.

    python3 tools/blender/narrows_porto/zone/zone.py

Parte dal porto grigio gia' esportato (porto_grigio.json, di pianta.py ed esporta.py), che non tocca,
vi apre i passaggi, aggiunge le zone e scrive accanto zone_grigio.json e zone_mare.bin. Da rilanciare
quando cambia porto_grigio.json. Con `maree` rifa' solo le onde della secca e della piena. Non serve Blender: bastano numpy, scipy e shapely.
Misure in metri come in pianta.py: x est, y verso la rupe, z in alto, 0 = sabbia con la bassa marea.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage
from scipy.spatial import ConvexHull
from shapely import contains_xy, constrained_delaunay_triangles
from shapely.geometry import Polygon, box

QUI = Path(__file__).resolve()
sys.path.insert(0, str(QUI.parents[1]))
import mare as M  # noqa: E402
import relitto as R  # noqa: E402
import revisione as V  # noqa: E402

DATI = QUI.parents[4] / "src/levels/narrows_porto/data"
BANCHINA, LOCANDA, FONDO = 3.5, 23.0, -9.5
GRADONE, CAVA, PINETA = 19.0, 14.0, 24.0
CENGIA, SALA, SECCA = 0.5, 0.8, 0.5
PEDATA = 0.28
FERMA = 1.3  # come PARAPETTO_FERMA in esporta.py

# la secca, dalla base della scala fino all'attracco della zattera
SCOGLIO = [(-52, 44), (-56, 26), (-55.5, 10), (-49, -4), (-37, -12.5), (-26, -11), (-25, -3), (-27, 6), (-31, 18), (-35, 41.5)]
# lo scivolo dei blocchi, dal fondo della cava al piazzale della rimessa
SCIVOLO_ALTO, SCIVOLO_BASSO, SCIVOLO_LARGO = (55.0, 28.0), (41.6, 9.24), 4.4

pezzi, percorsi, luoghi, nave = [], {}, {}, []


def punto(x, y, z):
    """Dalle misure della pianta (z in alto) a Godot (y in alto)."""
    return [round(float(x), 3), round(float(z), 3), round(float(-y), 3)]


def scatola(nome, x0, x1, y0, y1, z0, z1, m):
    p = dict(nome=nome, scatola=punto(x0, y1, z0) + punto(x1, y0, z1))
    if m:
        p["materiale"] = m
    pezzi.append(p)
    return p


def solido(nome, punti, m, **altro):
    """Pezzo convesso che contiene i punti, con le facce in senso orario viste da fuori."""
    v = np.array([punto(*p) for p in punti])
    h = ConvexHull(v)
    dentro = v[h.vertices].mean(0)
    facce = []
    for a, b, c in h.simplices:
        n = np.cross(v[b] - v[a], v[c] - v[a])
        facce += [a, c, b] if n @ (v[a] - dentro) > 0 else [a, b, c]
    p = dict(nome=nome, vertici=[float(c) for q in v for c in q], facce=[int(i) for i in facce], concavo=False, **altro)
    if m:
        p["materiale"] = m
    pezzi.append(p)
    return p


def prisma(nome, pianta, z0, z1, m):
    """Terreno con pianta qualsiasi, anche bucata, a pezzi convessi."""
    for g in getattr(pianta, "geoms", [pianta]):
        for t in constrained_delaunay_triangles(g).geoms:
            if t.area > 0.02:
                solido(nome, [(x, y, z) for x, y in t.exterior.coords[:3] for z in (z0, z1)], m)


def cilindro(nome, a, b, ra, rb, m, n=8):
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    u = np.cross(d, (0, 0, 1) if abs(d[2]) < 0.9 else (1, 0, 0))
    u /= np.linalg.norm(u)
    w = np.cross(d, u)
    solido(nome, [p + r * (math.cos(t) * u + math.sin(t) * w) for p, r in ((a, ra), (b, rb))
                  for t in (2 * math.pi * (i + 0.5) / n for i in range(n))], m)


def masso(nome, x, y, z, r, alto, seme):
    """Roccia tonda e storta, sempre uguale a se stessa."""
    g = np.random.default_rng(seme)
    q = g.normal(size=(26, 3))
    q /= np.linalg.norm(q, axis=1)[:, None]
    solido(nome, q * (r, r * g.uniform(0.75, 1.0), alto) * g.uniform(0.85, 1.0, (26, 1)) + (x, y, z), "roccia")


def taglia(nomi, x0, x1, y0, y1, z0, z1):
    """Toglie una scatola dalle scatole con quei nomi."""
    a = punto(x0, y1, z0) + punto(x1, y0, z1)
    nuovi = []
    for p in pezzi:
        s = p.get("scatola")
        if p["nome"] not in nomi or s is None or any(s[i] >= a[i + 3] or s[i + 3] <= a[i] for i in range(3)):
            nuovi.append(p)
            continue
        s = list(s)
        for i in range(3):
            if s[i] < a[i]:
                nuovi.append({**p, "scatola": s[:i + 3] + [a[i]] + s[i + 4:]})
                s[i] = a[i]
            if s[i + 3] > a[i + 3]:
                nuovi.append({**p, "scatola": s[:i] + [a[i + 3]] + s[i + 1:]})
                s[i + 3] = a[i + 3]
    pezzi[:] = nuovi


def scala(nome, x, y, z, ux, uy, largo, alzate, alto, base, m="roccia"):
    """Sale da (x, y, z) verso (ux, uy). I piedi trovano i gradini, il corpo il piano che li tocca."""
    lx, ly, lungo = -uy * largo / 2, ux * largo / 2, (alzate - 1) * PEDATA
    for i in range(alzate):
        a, b, h = i * PEDATA, (i + 1) * PEDATA if i < alzate - 1 else i * PEDATA + 0.02, z + alto * (i + 1) / alzate
        solido(nome, [(x + ux * s + k * lx, y + uy * s + k * ly, q) for s in (a, b) for k in (-1, 1) for q in (base, h)], m, gradino=True)
    solido("piano di " + nome, [(x + ux * s + k * lx, y + uy * s + k * ly, q) for k in (-1, 1)
                               for s, q in ((-PEDATA, z), (lungo, z + alto), (lungo, base), (-PEDATA, base))], None)
    return x + ux * lungo, y + uy * lungo, z + alto


def parapetto(x0, x1, y0, y1, z, alto=1.0):
    scatola("parapetto", x0, x1, y0, y1, z, z + alto, "muro")
    scatola("ferma al parapetto", x0, x1, y0, y1, z + alto, z + FERMA, None)


def percorso(nome, quota, punti, arrivo):
    """quota: da dove parte; il corpo trova da solo le altre."""
    percorsi[nome] = dict(principale=True, punti=[punto(*p, quota) for p in punti], arrivo=arrivo)


def luogo(nome, x, y, z, dx, dy):
    luoghi[nome] = dict(punto=punto(x, y, z), gradi=round(math.degrees(math.atan2(-dx, dy)), 1))


def cantina():
    """Cengia sotto le terrazze, grotta di mare sotto la locanda, pozzo del montacarichi."""
    taglia(("parapetto", "ferma al parapetto"), 1.5, 4.2, 9.5, 10.1, 3, 6)
    scala("Scala della cengia", 2.85, 10 + 16 * PEDATA, CENGIA, 0, -1, 2.7, 17, BANCHINA - CENGIA, FONDO, "piano")
    orlo = [(1.3, 14.2), (0.9, 19), (1.5, 24), (0.1, 28.5), (0.2, 33), (1.4, 37), (1.0, 43), (0.6, 49.1), (5, 49.1), (5, 14.2)]
    prisma("Cengia", Polygon(orlo), FONDO, CENGIA, "roccia")
    for i, (a, b) in enumerate(zip(orlo[:7], orlo[1:8])):
        for k in range(3):
            t = (k + 0.5) / 3
            masso("cordolo", a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, CENGIA - 0.1, 0.45, 0.35, i * 9 + k)
    rupe = ("Piano della locanda",)
    taglia(rupe, 1, 4.8, 49, 52, CENGIA, 5.2)  # la bocca, rivolta alla banchina
    taglia(rupe, 4.8, 6.4, 50.4, 52, CENGIA, 5.2)  # svasata, per girare di corsa
    taglia(rupe, 1, 23, 52, 65, SALA, 8.4)
    taglia(rupe, 5, 21, 53.5, 63.5, 8.4, 10)
    taglia(rupe, 1, 3, 52, 65, SALA, 8.4)
    taglia(rupe, 3, 9, 54.4, 58.4, -1.1, SALA)  # la vasca delle barche
    taglia(rupe, 1, 3, 54.4, 58.4, -1.5, SALA)
    taglia(rupe, 4.9, 8.1, 59.4, 62.6, SALA, LOCANDA)  # il pozzo
    # la locanda sta su un pieno che scende fino al mare: senza questo taglio mezza cantina era chiusa da un muro
    taglia(("Locanda pavimento",), 1, 23, 52, 65, SALA, 8.4)
    taglia(("Locanda pavimento",), 5, 21, 53.5, 63.5, 8.4, 10)
    # quello che resta attorno alla cantina e' roccia, non pavimento: ha un nome suo, e la grotta finita ne prende il posto
    for p in [q for q in pezzi if q["nome"] == "Locanda pavimento"]:
        x0, z0, y0, x1, z1, y1 = p["scatola"]
        if z1 < LOCANDA - 0.5:
            p["nome"] = "roccia della cantina"
        elif z0 >= 8 or x0 >= 23:  # il soffitto, e la spalla dietro la parete di levante
            pezzi.append({**p, "nome": "roccia della cantina", "scatola": [x0, z0, y0, x1, LOCANDA - 0.5, y1]})
            p["scatola"] = [x0, LOCANDA - 0.5, y0, x1, z1, y1]
    for a, b, c, d, z0 in ((1, 3, 52, 54.4, SALA), (1, 3, 58.4, 65, SALA), (1, 3, 54.4, 58.4, 4.6), (3, 4.9, 58.4, 65, SALA)):
        scatola("parete della cantina", a, b, c, d, z0, 8.4, "roccia")
    solido("parete della cantina", [(x, y, z) for x, y in ((23, 52), (18.5, 52), (23, 56)) for z in (SALA, 8.4)], "roccia")
    solido("parete della cantina", [(x, y, z) for x, y in ((23, 65), (18, 65), (23, 60)) for z in (SALA, 8.4)], "roccia")
    for x, y, r in ((13.2, 56.4, 1.0), (15.5, 61.6, 1.2)):  # reggono la volta
        cilindro("pilastro della cantina", (x, y, SALA), (x, y, 5), r * 1.15, r * 0.8, "roccia")
        cilindro("pilastro della cantina", (x, y, 5), (x, y, 10), r * 0.8, r * 1.5, "roccia")
    scatola("gradino della bocca", 1, 6.4, 51.6, 52.1, CENGIA, SALA, "roccia")
    for x, y in ((10.5, 64), (12, 64), (18.4, 63.6), (19.8, 57.2), (19.8, 58.6)):  # sale e botti della locanda
        cilindro("botti della cantina", (x, y, SALA), (x, y, SALA + 1.05), 0.5, 0.5, "legno", 10)
    # la barca che porta la merce, le bitte che la tengono, i gradini per risalire dall'acqua
    solido("barca della cantina", [(x, y, z) for x, y, z in ((3.6, 56.2, 0.55), (4.6, 55.6, -0.45), (4.6, 56.8, -0.45), (4.6, 55.3, 0.4), (4.6, 57.1, 0.4),
                                                              (7.6, 55.6, -0.45), (7.6, 56.8, -0.45), (8.0, 55.4, 0.45), (8.0, 57.0, 0.45))], "legno")
    for x, y in ((9.5, 54.9), (9.5, 57.7)):
        cilindro("bitta della cantina", (x, y, SALA), (x, y, SALA + 0.6), 0.14, 0.14, "legno", 8)
    for i in range(3):
        scatola("gradini della vasca", 7.6 + 0.0, 9.0, 57.2 + 0.4 * i, 58.4, -1.1, -0.45 + 0.4 * i, "piano")
    for y in (63.74, 64.26):
        scatola("travi sotto le botti", 9.95, 12.55, y - 0.08, y + 0.08, SALA, SALA + 0.12, "legno")
    # quello che ci si tiene, sollevato dal bagnato: il modello e' in cantina.py. La corsia bocca, vasca, montacarichi resta larga 2 m
    for nome, x0, x1, y0, y1, h in (("sale della cantina", 15.0, 17.2, 52.3, 53.4, 0.62), ("casse della cantina", 13.15, 15.05, 63.68, 64.44, 1.05),
                                    ("banco della cantina", 12.9, 14.6, 58.75, 59.5, 0.9), ("scaffale della cantina", 22.2, 22.9, 56.7, 59.4, 2.0),
                                    ("remi della cantina", 10.9, 13.5, 52.1, 52.66, 1.7)):
        scatola(nome, x0, x1, y0, y1, SALA, SALA + h, "legno")
    # il casotto in cortile, aperto verso la pergola
    for a, b, c, d in ((4.5, 4.9, 59.4, 63.0), (8.1, 8.5, 59.4, 63.0), (4.5, 8.5, 62.6, 63.0)):
        scatola("casotto del pozzo", a, b, c, d, LOCANDA, 27.0, "muro")
    scatola("casotto del pozzo tetto", 4.2, 8.8, 59.0, 63.3, 27.0, 27.2, "tetto")
    percorso("Alla cengia", BANCHINA, [(4.5, 7.6), (2.85, 8.4), (2.85, 14.9), (2.9, 30), (2.9, 48)], CENGIA)
    percorso("Nella cantina", CENGIA, [(2.9, 48), (3.2, 51), (4.6, 53.1), (10.6, 53.6), (11, 59), (9, 61)], SALA)
    percorso("Dal pozzo alla locanda", LOCANDA, [(6.5, 58.6), (6.5, 55.5), (10.2, 53.2), (18, 53)], LOCANDA)
    luogo("Cengia", 2.9, 16.5, CENGIA, 0, 1)
    luogo("Bocca della cantina", 2.9, 47, CENGIA, 0, 1)
    luogo("Cantina del mare", 11, 54, SALA, 0.1, 1)
    luogo("Pozzo della locanda", 6.5, 57.6, LOCANDA, 0, 1)


def _bordi_dello_scivolo(alto, basso, lato):
    """A mare un muretto di scarti e il pendio; a monte il fronte tagliato a gradoni, con la piazzola di chi aspetta."""
    (ax, ay), (bx, by), (lx, ly) = alto, basso, lato

    def su(t, k, z):
        return (bx + (ax - bx) * t + k * lx, by + (ay - by) * t + k * ly, z)

    def quota(t):
        return BANCHINA + (CAVA - BANCHINA) * t

    tratti = 7
    for i in range(tratti):
        a, b = i / tratti, (i + 1) / tratti
        for nome, h, m in (("muretto degli scarti", 1.0 + 0.22 * (i % 3), "muro"), ("limite dello scivolo", 5.0, None)):
            solido(nome, [su(t, k, q) for t in (a, b) for k in (-1.0, -1.3) for q in (0.0, quota(t) + h)], m)
    solido("pendio degli scarti", [su(0, -1.3, BANCHINA - 0.2), su(1, -1.3, CAVA - 0.2), (43.4, 2, 1.6), (60, 2, 2.2), (60, 12, 6.0), (60, 26.4, 12.5)]
           + [(x, y, -1.5) for x, y in (su(0, -1.3, 0)[:2], su(1, -1.3, 0)[:2], (43.4, 2), (60, 2), (60, 12), (60, 26.4))], "roccia")
    solido("pendio degli scarti", [(x, y, z) for x, y, q in ((60, 12, 6), (70, 15.33, 7.5), (70, 26.4, 12.5), (60, 26.4, 12.5)) for z in (-1.5, q)], "roccia")
    scatola("muretto del piazzale", 40, 43.4, 2, 4.4, -1.5, BANCHINA, "roccia")
    parapetto(40, 43.4, 4.0, 4.4, BANCHINA)
    # il ciglio basso della cava: da qui si butta lo scarto e si vede il mare
    scatola("ciglio degli scarti", 57, 70, 26.4, 27, -1.5, CAVA + 1.1, "roccia")
    scatola("limite della cava", 57, 70, 26.4, 26.6, CAVA, CAVA + 5, None)
    # fronte: (inizio, fine, sporgenza, altezza sullo scivolo)
    for a, b, k, h in ((0.0, 0.2, 1.0, 3.0), (0.2, 0.36, 1.35, 5.2), (0.36, 0.5, 1.75, 0.0), (0.5, 0.72, 1.15, 6.4), (0.72, 0.86, 1.5, 3.4), (0.86, 1.0, 1.0, 2.6)):
        if h:
            solido("fronte tagliato", [su(t, w, q) for t in (a, b) for w in (k, 2.62) for q in (-1.5, min(quota(t) + h, GRADONE))], "roccia")
            if k > 1.0:
                solido("cengia del fronte", [su(t, w, q) for t in (a, b) for w in (1.0, k) for q in (-1.5, quota(t) + 0.45)], "piano")
        else:  # la piazzola dove si aspetta che il blocco passi
            solido("piazzola", [su(t, w, q) for t in (a, b) for w in (1.0, k) for q in (-1.5, quota((a + b) / 2))], "piano")
            solido("fronte tagliato", [su(t, w, q) for t in (a, b) for w in (k, 2.62) for q in (-1.5, quota(t) + 4.4)], "roccia")
    # l'argano che frena i blocchi, in asse con lo scivolo
    ux, uy = (ax - bx) / math.hypot(ax - bx, ay - by), (ay - by) / math.hypot(ax - bx, ay - by)
    cx, cy = ax + ux * 6.6, ay + uy * 6.6
    cilindro("tamburo dell'argano", (cx + uy * 1.0, cy - ux * 1.0, CAVA + 0.75), (cx - uy * 1.0, cy + ux * 1.0, CAVA + 0.75), 0.42, 0.42, "legno", 10)
    for k in (-1.05, 1.05):
        scatola("cavalletto dell'argano", cx + uy * k - 0.15, cx + uy * k + 0.15, cy - ux * k - 0.4, cy - ux * k + 0.4, CAVA, CAVA + 1.15, "legno")


def cava():
    """Strada, rampe, gradone, fondo della cava, scivolo dei blocchi e pineta fino al portone."""
    pezzi[:] = [p for p in pezzi if p["nome"] != "Fine dell'uscita a piedi"]
    (ax, ay), (bx, by) = SCIVOLO_ALTO, SCIVOLO_BASSO
    lungo = math.hypot(ax - bx, ay - by)
    ux, uy = (ax - bx) / lungo, (ay - by) / lungo
    lx, ly = -uy * SCIVOLO_LARGO / 2, ux * SCIVOLO_LARGO / 2
    canale = Polygon([(bx + lx, by + ly), (bx - lx, by - ly), (ax + ux * 3 - lx, ay + uy * 3 - ly), (ax + ux * 3 + lx, ay + uy * 3 + ly)])
    arrivo = Polygon([(40, 4.4), (bx - lx, 4.4), (bx - lx, by - ly), (bx + lx, by + ly), (40, 10)])
    scavo = canale.union(arrivo).buffer(0.01)
    fondo = box(54, 27, 81.5, 46)
    # verso il mare la rupe e' gia' stata cavata: resta il pendio degli scarti, piu' basso dello scivolo
    aperto = Polygon([(bx - lx, by - ly), (ax - lx, ay - ly), (57, 27), (70, 27), (70, 15.33), (60, 12), (60, 2), (40, 2), (40, 4.4), (bx - lx, 4.4)])
    # verso monte il fronte di cava sale a gradoni irregolari
    fronte = Polygon([(bx + lx, by + ly), (ax + lx, ay + ly), (ax + lx * 2.6, ay + ly * 2.6), (bx + lx * 2.6, by + ly * 2.6)]).buffer(0.01)
    vuoto = scavo.union(aperto).union(fronte)
    # le rupi di levante si rifanno con lo scavo dentro
    pezzi[:] = [p for p in pezzi if not (p["nome"] in ("rupe est bassa", "rupe est media") and p["scatola"][3] == 60 and p["scatola"][1] < 0)]
    prisma("rupe est bassa", box(40, 2, 60, 18.2).difference(vuoto), -1.5, 13, "roccia")
    prisma("rupe est media", box(39, 18.2, 60, 18.75).difference(vuoto), -1.5, GRADONE, "roccia")
    prisma("rupe est media", box(30, 18.75, 60, 52.46).difference(vuoto).difference(fondo), -1.5, GRADONE, "roccia")
    prisma("rupe della cava", Polygon([(60, 12), (84, 20), (84, 52.46), (60, 52.46)]).difference(fondo).difference(vuoto), -1.5, GRADONE, "roccia")
    prisma("rupe della cava", Polygon([(60, 2), (70, 4), (84, 14), (84, 20), (60, 12)]).difference(scavo), -9, 9, "roccia")
    prisma("rupe della cava", Polygon([(84, 14), (94, 24), (94, 52.46), (84, 52.46)]), -9, 28, "roccia")
    prisma("fondo della cava", fondo.difference(canale), -1.5, CAVA, "piano")
    prisma("piazzale dello scivolo", arrivo, -1.5, BANCHINA, "piano")
    solido("scivolo dei blocchi", [(x + k * lx, y + k * ly, q) for x, y, z in ((bx, by, BANCHINA), (ax, ay, CAVA), (ax + ux * 3, ay + uy * 3, CAVA))
                                  for k in (-1, 1) for q in (-1.5, z)], "piano")
    _bordi_dello_scivolo((ax, ay), (bx, by), (lx, ly))
    # strada e rampe
    scatola("Strada della cava", 48, 66, 52.46, 56, -1.5, LOCANDA, "roccia")
    parapetto(48, 60, 52.46, 52.86, LOCANDA)
    scatola("Testa della rampa", 60, 64, 48.8, 52.46, -1.5, LOCANDA, "roccia")
    parapetto(60, 64, 48.8, 49.1, LOCANDA)
    parapetto(60, 60.4, 49.1, 52.46, LOCANDA)
    solido("Rampa alta", [(x, y, z) for y in (48.8, 52.46) for x, z in ((64, LOCANDA), (79.5, GRADONE), (79.5, 10), (64, 10))], "piano")
    solido("Rampa bassa", [(x, y, z) for x in (77.5, 81.5) for y, z in ((46, GRADONE), (29.5, CAVA), (29.5, 10), (46, 10))], "piano")
    # blocchi che fanno da riparo, verso lo scivolo quelli pronti
    for x0, x1, y0, y1, h in ((60.5, 62.9, 29, 30.5, 1.5), (58.6, 60.4, 34.6, 36.4, 1.0), (66, 68.6, 38, 40, 2.2), (68.6, 70.4, 38.2, 39.6, 1.1),
                              (71.5, 73.5, 31, 32.6, 1.5), (62.5, 64.5, 42.8, 46, 2.5), (64.5, 66.5, 44, 46, 1.25)):
        scatola("blocco di ardesia", x0, x1, y0, y1, CAVA, CAVA + h, "piano")
    for y in (28.3, 30.1):
        scatola("lastre pronte", 74.5, 76.5, y, y + 1.2, CAVA, CAVA + 0.9, "tetto")
    for x in (54.4, 58.2):
        for y in (41.6, 45.4):
            scatola("tettoia dei cavatori", x, x + 0.25, y, y + 0.25, CAVA, 16.6, "legno")
    scatola("tettoia dei cavatori", 54, 58.8, 41.2, 46, 16.6, 16.8, "tetto")
    scatola("banco dei cavatori", 54.8, 57.4, 44.6, 45.4, CAVA, CAVA + 0.85, "legno")
    # pineta
    solido("Salita alla pineta", [(x, y, z) for y in (52.46, 68) for x, z in ((66, LOCANDA), (70, PINETA), (70, 10), (66, 10))], "roccia")
    scatola("Pineta", 60, 66, 56, 68, -1.5, LOCANDA, "roccia")
    scatola("Pineta", 70, 94, 52.46, 68, -1.5, PINETA, "roccia")
    parapetto(66, 70, 52.46, 52.8, LOCANDA + 0.5)
    parapetto(70, 90, 52.46, 52.8, PINETA)
    scatola("rupe est alta", 60, 98, 68, 90, -1.5, 34, "roccia")
    for x0, x1, y0, y1, a in ((90, 94, 52.46, 57.6, 29), (90, 94, 62.4, 68, 32)):
        scatola("rupe del portone", x0, x1, y0, y1, PINETA, a, "roccia")
    for y0, y1, z0, z1, m in ((57.6, 58.4, PINETA, 28.6, "muro"), (61.6, 62.4, PINETA, 28.6, "muro"), (58.4, 61.6, 27.6, 28.6, "muro"), (58.4, 61.6, PINETA, 27.6, "legno")):
        scatola("portone", 90, 90.8, y0, y1, z0, z1, m)
    scatola("fine del mondo a levante", 90.8, 91.3, 57, 63, PINETA, 34, None)
    for i, (x, y) in enumerate(((66, 65), (71, 63), (74.5, 66.2), (78, 63.2), (82, 66), (86, 64), (80, 56), (75, 55.2), (86.5, 56), (69.5, 66.5))):
        z = LOCANDA if x < 67 else PINETA
        cilindro("tronco", (x, y, z - 0.6), (x + 0.3, y, z + 6 + i % 3), 0.28, 0.16, "legno")
        cilindro("chioma", (x + 0.3, y, z + 4.6 + i % 3), (x + 0.3, y, z + 8 + i % 3), 2.4, 0.5, "tetto", 9)
    cilindro("forno della pece", (73, 59.2 + 3.0, PINETA), (73, 62.2, PINETA + 1.7), 1.0, 0.6, "muro")
    percorso("Alla cava", LOCANDA, [(46, 54.2), (61.8, 54.2), (62, 51), (64, 50.8), (79.5, 50.6), (80, 47), (79.5, 46.2), (79.5, 28.8)], CAVA)
    percorso("Sul fondo della cava", CAVA, [(79.5, 28.8), (74, 34.5), (64, 34.8), (57, 30.4)], CAVA)
    percorso("Giu' per lo scivolo", CAVA, [(57, 30.4), (bx, by), (42, 7.4)], BANCHINA)
    percorso("Dallo scivolo alla banchina", BANCHINA, [(42, 7.4), (39.2, 9.4), (35.4, 9.4), (33.5, 7.6)], BANCHINA)  # dietro la barca in secco
    percorso("Alla pineta", LOCANDA, [(61.8, 54.2), (70, 58), (78, 60), (88.6, 60)], PINETA)
    luogo("Strada della cava", 50, 54.4, LOCANDA, 1, 0)
    luogo("Testa della cava", 62, 50.6, LOCANDA, 0.5, -1)
    luogo("Fondo della cava", 74, 34.5, CAVA, -1, 0)
    luogo("Testa dello scivolo", 57.4, 31, CAVA, -0.58, -0.81)
    luogo("Pineta", 72, 59.4, PINETA, 1, 0)


def relitto():
    """Discesa dal promontorio, secca, nave spezzata, attracchi della zattera."""
    corsa, alzate = 43 * PEDATA, 44
    salto = (LOCANDA - SECCA) / 3
    z1, z2 = LOCANDA - salto, LOCANDA - 2 * salto
    est, ovest = -36.0, -36.0 - corsa
    scatola("Testa della discesa", est, -28, 47.2, 50.6, FONDO, LOCANDA, "roccia")
    parapetto(est, -29.5, 47.2, 47.5, LOCANDA)
    prisma("contrafforte", Polygon([(ovest - 3, 49.7), (est, 49.7), (est, 50.6), (-30, 50.6), (-32, 55), (-45, 54)]), FONDO, 22.4, "roccia")
    scala("Discesa alta", ovest, 48.5, z1, 1, 0, 2.4, alzate, salto, FONDO)
    scala("Discesa media", est, 45.6, z2, -1, 0, 2.4, alzate, salto, FONDO)
    scala("Discesa bassa", ovest, 42.7, SECCA, 1, 0, 2.4, alzate, salto, FONDO)
    scatola("Ripiano di ponente", ovest - 2.8, ovest - PEDATA + 0.3, 44.4, 49.7, FONDO, z1, "roccia")
    scatola("Ripiano di levante", est + PEDATA - 0.3, est + 2.8, 41.5, 46.8, FONDO, z2, "roccia")
    for x0, x1, y0, y1, z in ((ovest - 2.8, ovest - 2.5, 44.4, 49.7, z1), (ovest - 2.5, ovest, 44.1, 44.4, z1), (est + 2.5, est + 2.8, 41.5, 46.8, z2),
                              (est, est + 2.5, 41.2, 41.5, z2)):
        parapetto(x0, x1, y0, y1, z)
    # muri fra una rampa e l'altra, a tratti che scendono con i gradini
    for y, alto, verso in ((47.05, LOCANDA, 1), (44.15, z1, -1), (41.25, z2, 1)):
        for i in range(8):
            s0, s1 = corsa * i / 8, corsa * (i + 1) / 8
            q = alto - salto * i / 8
            a, b = (est - s1, est - s0) if verso > 0 else (ovest + s0, ovest + s1)
            scatola("muro della discesa", a, b, y - 0.25, y + 0.25, FONDO, q + 1.0, "muro")
    prisma("Secca", Polygon(SCOGLIO), FONDO, SECCA, "roccia")
    for i, (x, y, r, a) in enumerate(((-56, 30, 2.6, 4.5), (-58, 19, 2.2, 3.4), (-58, 8, 2.8, 5.0), (-54, -4, 2.2, 3.6), (-46, -10, 2.6, 4.2), (-38, -15, 2.0, 3.0),
                                      (-53.5, 34, 1.6, 2.6), (-34.5, 26, 1.4, 1.6), (-49, 3.5, 1.3, 1.5), (-31, -11, 0.9, 1.2))):
        masso("scoglio", x, y, 0, r, a, 100 + i)
    nave.extend(R.costruisci(sys.modules[__name__]))  # le sue misure stanno in relitto.py
    p, q = R.p, R.q
    # la fune della zattera, da palo a palo
    for x, y in ((-24.4, -4.3), (-2.0, -4.3)):
        cilindro("palo della fune", (x, y, -2), (x, y, 1.7), 0.16, 0.14, "legno", 8)
    # attracchi
    scatola("pontile della secca", -27.5, -24.0, -7.3, -4.7, FONDO, SECCA, "legno")
    scatola("pontile della spiaggia", -9.4, -1.6, -7.0, -5.0, -0.05, 0.25, "legno")
    for x in (-9.0, -5.5, -2.4):
        for y in (-7.0, -5.0):
            scatola("palo del pontile", x - 0.12, x + 0.12, y - 0.12, y + 0.12, -3, 0.9, "legno")
    percorso("Al promontorio", LOCANDA, [(2, 52), (-14, 52), (-26, 49.2), (-34, 48.9)], LOCANDA)
    percorso("Giu' alla secca", LOCANDA, [(-34, 48.5), (ovest - 1.4, 48.5), (ovest - 1.4, 45.6), (est + 1.4, 45.6), (est + 1.4, 42.7), (ovest - 1.4, 42.7), (-49, 38)], SECCA)
    stiva = [p(-9.4, 0.95)[:2], p(-6.0, 0.95)[:2], p(-3.4, 0.6)[:2], p(0.4, 1.1)[:2], p(6.8, 0.0)[:2]]
    percorso("Attraverso la stiva", SECCA, [(-49, 38), (-47.4, 34.5), *stiva, p(9.0, 0.6)[:2], p(11.7, 2.4)[:2], (-34.2, 10.6), (-30.4, 5.6), (-28.3, 0), (-26.8, -2.0), (-27.3, -4.4), (-26, -6)], SECCA)  # gira al largo dell'ancora appesa
    percorso("Dalla spaccatura al ponte", SECCA, [p(11.7, 2.35)[:2], p(4.6, 2.2)[:2], p(1.4, 2.4)[:2], p(-0.8, 1.6)[:2]], p(0, 0, R.ponte(-0.8, 1.6))[2])
    percorso("All'argano di prua", SECCA, [q(-7.4, 2.55)[:2], q(-4.0, 2.55)[:2], q(0.6, 0)[:2]], q(0, 0, R.ponte_di_prua(0.6))[2])
    percorso("Dal pontile alla spiaggia", 0.25, [(-8, -6), (-3, -6), (3, -5), (20, -5)], 0.0)
    luogo("Testa della discesa", -33, 48.9, LOCANDA, -1, -0.3)
    luogo("Secca", -49, 37.5, SECCA, 0.3, -1)
    luogo("Relitto", *p(-10.5, 0.95)[:2], SECCA, 0.1, -1)
    luogo("Ponte del relitto", *p(3.4, 1.8)[:2], p(0, 0, R.ponte(3.4, 1.8))[2], -0.17, 0.98)
    luogo("Cabina del relitto", *p(-3.6, 0.2)[:2], p(0, 0, R.ponte(-3.6, 0.2))[2], -0.17, 0.98)
    luogo("Argano di prua", *q(0.4, 0)[:2], q(0, 0, R.ponte_di_prua(0.4))[2], 0.57, -0.82)
    luogo("Zattera, secca", -30, -6, SECCA, 1, 0)
    luogo("Zattera, spiaggia", -4, -6, 0.25, -1, 0)
    return z1, z2


def confini():
    """Massi in fondo alla spiaggia, sud e levante."""
    riga = [(-12, -17.5), (-8, -18.5), (-3.5, -18), (1.5, -19), (6.5, -18.4), (11.5, -19.2), (16.5, -18.5), (21.5, -19.3), (26.5, -18.6),
            (31.5, -19), (36.5, -18), (41, -16), (44.5, -12.5), (46.3, -8), (47, -3.3), (46.8, 1)]
    for i, (x, y) in enumerate(riga):
        masso("masso della spiaggia", x, y, 0.2, 3.1 + 0.5 * (i % 3), 2.4 + 0.7 * ((i * 2) % 3), 200 + i)
    for a, b in zip(riga, riga[1:]):
        solido("fine del mondo a sud", [(x, y + d, z) for x, y in (a, b) for d in (-0.2, 0.2) for z in (-3, 6)], None)


def mare(pianta):
    """Il mare di mare.py con la secca, la cengia e il contrafforte."""
    x, z = M.griglia()
    y = -z
    dentro = [Polygon(SCOGLIO), box(-52, 41, -28, 54), box(0.5, 14, 6, 50)]
    fondo = M.fondale(x, z)
    scoglio = contains_xy(dentro[0], x, y)
    lontano = ndimage.distance_transform_edt(~scoglio)
    fondo = np.maximum(fondo, -1.0 - 0.02 * lontano ** 2 - 0.12 * lontano)
    vero = M.muri

    def muri(_pezzi, livello, x, z):
        """Le caselle piene su qualunque griglia: quella delle onde o quella fine delle sponde."""
        pieno = vero(pianta, livello, x, z)
        for d in dentro:
            pieno |= contains_xy(d, x, -z)
        for p in pianta:
            if p["nome"] in ("scoglio", "masso della spiaggia"):
                v = np.array(p["vertici"]).reshape(-1, 3)
                c = v.mean(0)
                pieno |= np.hypot(x - c[0], z - c[2]) < np.ptp(v[:, 0]) * 0.45
        return pieno

    M.fondale, M.muri = (lambda *_: fondo), muri
    M.DATI = CARTELLA_MARE
    fatto = M.main()
    scava_l_approdo()
    return fatto


APPRODO = (-13.5, -9.0, 4.0, 8.0, -0.85)  # x0, x1, z0, z1, quota: dove si ferma la zattera alla spiaggia


def scava_l_approdo():
    """La sabbia tolta davanti al pontile: le botti della zattera scendono a -0,68 e li' il fondale naturale era a -0,35.

    Tocca solo la quota del fondale: una fossa di quattro metri non cambia il cammino delle onde lunghe."""
    file = DATI / "zone_mare.bin"
    dati = np.frombuffer(file.read_bytes(), "<f2").reshape(M.LATO, M.LATO, 4).copy()
    x, z = M.griglia()
    x0, x1, z0, z1, quota = APPRODO
    fuori = np.hypot(np.maximum(np.maximum(x0 - x, x - x1), 0), np.maximum(np.maximum(z0 - z, z - z1), 0))
    dati[..., 3] = np.minimum(dati[..., 3], quota + 0.5 * fuori)
    file.write_bytes(dati.tobytes())


def maree():
    """Le onde alle altezze estreme della marea, accanto a quelle di oggi: zone_mare_bassa_viva.bin e zone_mare_alta_viva.bin.

    Con piu' acqua le onde corrono piu' svelte e si rompono piu' vicino a riva: la mappa di un livello non vale per un
    altro. Il gioco le mescola quando il mare sta in mezzo (HarbourSea). Prima rifa' quella di oggi e controlla che esca
    uguale. Le sponde restano quelle di oggi."""
    global DATI
    import tempfile

    vera, principale, fondale, muri = DATI, M.main, M.fondale, M.muri
    marea = json.loads((vera / "harbour_tide.json").read_text())
    ampia = marea["moon"] + marea["sun"]
    fatte = {}
    try:
        for nome, livello in (("", marea["today"]), ("_bassa_viva", marea["middle"] - ampia), ("_alta_viva", marea["middle"] + ampia)):
            M.main, M.fondale, M.muri = principale, fondale, muri
            pianta = json.loads((vera / "zone_grigio.json").read_text())
            pianta["mare"] = livello
            with tempfile.TemporaryDirectory() as c:
                DATI = Path(c)
                (DATI / "zone_grigio.json").write_text(json.dumps(pianta))
                mare(pianta["pezzi"])
                fatte[nome] = (DATI / "zone_mare.bin").read_bytes()
    finally:
        DATI = vera
    if fatte.pop("") != (DATI / "zone_mare.bin").read_bytes():
        raise SystemExit("la mappa di oggi non esce uguale a zone_mare.bin: niente scritto")
    for nome, dati in fatte.items():
        (DATI / f"zone_mare{nome}.bin").write_bytes(dati)


class CARTELLA_MARE:
    """mare.py legge e scrive nella sua cartella con nomi fissi: qui il mare delle zone ha il suo."""


class _Dati:
    def __truediv__(self, nome):
        return DATI / {"porto_grigio.json": "zone_grigio.json", "porto_mare.bin": "zone_mare.bin", "porto_sponde.bin": "zone_sponde.bin"}[nome]


CARTELLA_MARE = _Dati()


def main():
    base = json.loads((DATI / "porto_grigio.json").read_text())
    pezzi.extend(base["pezzi"])
    cantina()
    cava()
    relitto()
    confini()
    V.costruisci(sys.modules[__name__])
    percorsi_tutti = {n: p for n, p in base["percorsi"].items()} | percorsi
    dati = dict(
        generato_da="tools/blender/narrows_porto/zone/zone.py", mare=base["mare"], pezzi=pezzi, percorsi=percorsi_tutti, luoghi=base["luoghi"] | luoghi,
        # dove sta da ferma, dove arriva, lato, da che parte si libera e da che parti si sale (x, z)
        # lanterne della cantina, al muro (cantina.py e scaletta.py): portano dalla bocca al montacarichi
        lumi=[punto(6.03, 51.3, 3.4), punto(13.2, 57.75, 3.6), punto(8.9, 64.64, 3.4), punto(18.9, 63.51, 3.4)] + [punto(5.25, 64.2, 10.9), punto(7.74, 64.2, 18.2)],  # le ultime due nella scaletta
        trasporti=[
            dict(nome="Montacarichi", da=punto(6.5, 61, SALA + 0.03), a=punto(6.5, 61, LOCANDA + 0.02), chiama_da=[3.2, 0.0], chiama_a=[0.0, 3.0]),
            dict(nome="Zattera", da=punto(-22.4, -6, 0.3), a=punto(-10.95, -6, 0.3), chiama_da=[-3.0, 0.0], chiama_a=[3.2, 0.0]),
        ],
        # sbarra e lato da cui si apre (x, z)
        cancelli=[dict(nome="Cancello dello scivolo", scatola=punto(40.0, 10.0, BANCHINA) + punto(40.25, 4.0, BANCHINA + 2.6), apre=[2.2, 0.0],
                       # le ante aperte fermano anche loro: la larga lungo il parapetto, la stretta al muro (pontile_cancello_panca.py)
                       modello=dict(nodo="Cancello", chiuso="AnteChiuse", aperto="AnteAperte"),
                       ante_aperte=[punto(40.28, 4.86, BANCHINA) + punto(43.5, 4.66, BANCHINA + 2.5), punto(38.45, 9.95, BANCHINA) + punto(39.98, 9.60, BANCHINA + 2.5)])] + nave[0] + V.botole,
        scale_a_pioli=nave[1] + V.scale + base["scale_a_pioli"], pareti=V.pareti, argini=V.argini, prove=V.prove, strada_alta=nave[2], porta_della_cabina=nave[3], giro_del_relitto=nave[4], salita_dagli_scogli=nave[5], salita_al_tetto=nave[6], giro_degli_interni=nave[7],
    )
    (DATI / "zone_grigio.json").write_text(json.dumps(dati, ensure_ascii=False).replace('{"nome"', '\n{"nome"') + "\n")
    print(len(base["pezzi"]), "pezzi del porto,", len(pezzi), "in tutto")
    mare(pezzi)
    print("ora le onde della secca e della piena: zone.py maree")


if __name__ == "__main__":
    maree() if "maree" in sys.argv[1:] else main()
