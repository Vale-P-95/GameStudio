"""La cittadina di levante in grigio (D-142). Progetto: design/levels/narrows/cittadina-levante.md

    python3 tools/blender/narrows_porto/zone/cittadina.py                   controlla percorsi e misure
    python3 .../cittadina.py scrivi                                 in piu' scrive cittadina_grigio.json, letto da narrows_town.gd
    python3 .../cittadina.py viste CARTELLA [pianta alto ...]               rende le viste (serve bpy)
    python3 .../cittadina.py vista_da_lontano                               da quali luoghi del porto si vede (serve bpy)
    python3 .../cittadina.py film CARTELLA INIZIO FINE                      fotogrammi del giro (serve bpy)

Usa i mattoni di ampliamento.py e ne eredita le coordinate: x est, y in alto, z sud; 0 = sabbia con la bassa marea.
"""
import json
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ampliamento as A
from shapely.geometry import Point, Polygon, box

Z = "cittadina"
FONDO = A.FONDO
MOLO, MERCATO, MEZZO, ALTA, CRESTA, SALE = 3.5, 6.0, 13.0, 21.0, 34.0, A.SALE
MAREA = json.loads((A.DATI / "harbour_tide.json").read_text())  # l'unico posto dove e' scritta la marea
BASSA, ALTA_VIVA = MAREA["middle"] - MAREA["moon"], MAREA["middle"] + MAREA["moon"] + MAREA["sun"]  # bassa media e alta viva
GUADO = round(BASSA + .12, 2)  # un palmo d'acqua sotto i piedi solo nelle basse piu' alte
CORSA = 6.0
MOLO_BORDO = [(131, -10), (137, -10), (137, -8), (200, -8), (200, 11.5), (150, 14), (131, 14)]
# Larghezze libere (D-147), fra muri, banchi e parapetti, in metri. Un corpo occupa 0,6, chi si ferma a un banco 0,8,
# un carretto 1,8 con le ruote. Valgono per tutti i passi: fonti e conti in cittadina-levante.md, "Larghezze".
LARGHEZZE = {
    "piazza": 12.0,  # un duello al centro (capriola 4 m per parte, telecamera dietro) e gente attorno
    "via": 5.5,  # due carretti che si incrociano, o un carretto e due persone per parte
    "corsia": 5.0,  # fra i banchi: clienti fermi da tutte e due le parti e due file che passano
    "scala": 4.5,  # fra i livelli: tre persone affiancate
    "porta": 4.0,  # un carretto e una persona
    "vicolo": 2.0,  # pochi, per contrasto: due persone che si sfiorano
    "bottega": 4.0,  # pavimento libero dove si lavora: chi lavora, un aiutante, un cliente e la telecamera
}
# Dogana, fogna e grotta (passo 3). Il vuoto sta sotto il cortile e sotto la piazza: dal mare, galleria, sala dello scolo, grotta.
FOGNA = -1.3  # fondo: si passa finche' il mare sta sotto -0,1
ASCIUTTA = round(ALTA_VIVA + .15, 2)  # banchina della grotta: nemmeno l'alta viva la copre
NASCOSTO = 3.38  # ripiano dei contrabbandieri: dalla zattera ci si arriva solo con l'alta. Saltando e appendendosi Wren sale di 3,4 m: con il mare di oggi gliene servono 3,58
GALLERIA = Polygon([(192.4, 1.7), (196.8, 1.7), (196.8, 9.6), (198.2, 11.6), (198.2, 14.5), (190, 14.5), (190, 12), (192.4, 9.6)])  # si svasa verso il mare
SALA = box(187.5, -8.6, 199, 1.8)
GROTTA = Polygon([(186.2, -8.5), (184.4, -12.5), (185.6, -18), (190, -20.4), (195.5, -19.6), (199, -15.5), (199, -8.5)])
POZZO = box(194.4, -8, 198.9, -1.9)  # lo scolo del cortile: da' luce alla grotta e ci scende la scala
SCAFO = (190.9, -13.9, 4.2, 3.4)  # zattera dei contrabbandieri: centro x e z, misure
# Passo 4. Il guado si chiude con 1,2 m d'acqua sul fondo: il cesto sale un po' prima, cosi' chi lo vede alto non parte
CHIUSO = round(GUADO + 1.2, 2)
AVVISO = round(CHIUSO - .25, 2)
BERSAGLI = [(197.2, -53.4), (197.4, -50.4), (197.4, -48.4)]  # uno da solo per i colpi dritti, due vicini per la spada a giro
CERCHIO = (187.6, -49.6, 5.0)  # sabbia del cortile d'armi: centro x e z, raggio
VARCO = (140.3, -96, 4.6)  # porta alta: x del muro, z del centro, larghezza fra i pilastri
MURO_ALTO = 4.2  # Wren sale di 3,4 m con salto e appiglio: il muro della porta non si scavalca
SEGNO = 2.9  # sulla tavola della marea, altezza sopra il pavimento che vale zero: un metro di mare e' un metro di tavola
ALBERO, CIMA = (134.9, -73.6), 11.0  # albero del cesto: x e z, e quanto sale il cesto sopra la terrazza
ingombri = []  # (poligono, sotto, sopra(x, z)): per provare i percorsi
case = []
rigidi = []  # (poligono, perno x, perno z, giro): chi ci sta dentro segue l'edificio e non la curva
schermi = []  # sagome che nascondono (passo 2): un conto della cittadina, separato da quello del porto
SCHERMI_MAX = 2000  # triangoli


def pieno(nome, mat, punti, y0, y1, **k):
    A.prisma(nome, mat, list(punti), y0, y1, Z, **k)
    ingombri.append((Polygon(punti), y0, y1 if callable(y1) else (lambda _x, _z, y=y1: y), nome))


def blocco(nome, mat, x0, y0, z0, x1, y1, z1):
    pieno(nome, mat, [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], y0, y1)


def scala(nome, a, b, largo, y0, y1, piede):
    prima = len(A.pezzi)
    A.scala(nome, "piano", a, b, largo, y0, y1, piede, Z)
    for p in A.pezzi[prima:]:
        if p.get("gradino"):
            n = len(p["v"]) // 2
            y = p["v"][n][1]
            ingombri.append((Polygon([(v[0], v[2]) for v in p["v"][:n]]), piede, lambda _x, _z, y=y: y, nome))


def terrazza(nome, mat, contorno, y0, y1, *tagli):
    p = Polygon(contorno)
    for t in tagli:
        p = p.difference(t)
    for q in getattr(p, "geoms", [p]):
        pieno(nome, mat, list(q.exterior.coords)[:-1], y0, y1)


def soffitto(nome, mat, contorno, y0, y1, *buchi):
    """Solaio sopra un vuoto: chi cammina sotto non ci urta (vedi `controlla`). Con un buco in mezzo si taglia in strisce."""
    p, (x0, z0, x1, z1) = contorno, contorno.bounds
    for b in buchi:
        bx0, bz0, bx1, bz1 = b.bounds
        for striscia in (box(x0, z0, bx0, z1), box(bx1, z0, x1, z1), box(bx0, z0, bx1, bz0), box(bx0, bz1, bx1, z1)):
            q = contorno.intersection(striscia)
            if q.area > .01:
                pieno(nome, mat, list(q.exterior.coords)[:-1], y0, y1)
        return
    pieno(nome, mat, list(p.exterior.coords)[:-1], y0, y1)


def casa(nome, x0, z0, x1, z1, y, alta, gradi=0, colmo="x", materiale="intonaco", tetto=2.6, camino=True):
    """Casa a due falde. `colmo` dice lungo quale asse corre; l'ardesia sporge di 35 cm."""
    cx, cz, t = (x0 + x1) / 2, (z0 + z1) / 2, math.radians(gradi)
    # lati a mezzi metri, altezze a venti centimetri: cosi' muri, angoli e falde si fanno con pochi pezzi ripetuti
    mx, mz = round((x1 - x0) * 2) / 4, round((z1 - z0) * 2) / 4
    x0, x1, z0, z1, alta = cx - mx, cx + mx, cz - mz, cz + mz, round(alta * 5) / 5
    def gira(x, z):
        return cx + (x - cx) * math.cos(t) - (z - cz) * math.sin(t), cz + (x - cx) * math.sin(t) + (z - cz) * math.cos(t)
    primo = len(A.pezzi)
    pieno(nome, materiale, [gira(x0, z0), gira(x1, z0), gira(x1, z1), gira(x0, z1)], y - .5, y + alta)
    s = .35
    if colmo == "x":
        base, cima = [(x0 - s, z0 - s), (x1 + s, z0 - s), (x1 + s, z1 + s), (x0 - s, z1 + s)], [(x0 - s, cz), (x1 + s, cz)]
        facce = [[0, 1, 5, 4], [2, 3, 4, 5], [1, 2, 5], [3, 0, 4], [3, 2, 1, 0]]
    else:
        base, cima = [(x0 - s, z0 - s), (x1 + s, z0 - s), (x1 + s, z1 + s), (x0 - s, z1 + s)], [(cx, z0 - s), (cx, z1 + s)]
        facce = [[1, 2, 5, 4], [3, 0, 4, 5], [0, 1, 4], [2, 3, 5], [3, 2, 1, 0]]
    v = [(gira(*p)[0], y + alta, gira(*p)[1]) for p in base] + [(gira(*p)[0], y + alta + tetto, gira(*p)[1]) for p in cima]
    A.pezzi.append({"nome": nome + " tetto", "materiale": "tetto", "zona": Z, "v": v, "f": facce})
    if camino:
        a, b = gira(x0 + 1.1, cz + .9)
        blocco(nome + " camino", "muro", a - .45, y + alta, b - .45, a + .45, y + alta + tetto + 1.1, b + .45)
    rigido(primo, cx, cz)
    i = .25  # piu' piccolo del muro: uno schermo largo quanto il muro cancella anche cio' che si vede
    schermo([gira(x0 + i, z0 + i), gira(x1 - i, z0 + i), gira(x1 - i, z1 - i), gira(x0 + i, z1 - i)], y - .4, y + alta - .1, (cx, cz))
    case.append({"nome": nome, "x": cx, "z": cz, "cima": y + alta + tetto, "poligono": Polygon([gira(x0, z0), gira(x1, z0), gira(x1, z1), gira(x0, z1)])})


def rigido(primo, x, z, giro=None):
    """I pezzi da `primo` in poi seguono la curva tutti insieme, senza deformarsi. `giro` in radianti, se non e' quello della curva."""
    for p in A.pezzi[primo:]:
        p["perno"] = (x, z, gradi_curva(x, z) if giro is None else giro)


def schermo(punti, y0, y1, perno=None):
    tenuti = list(A.pezzi)
    A.prisma("schermo", None, punti, y0, y1, Z, **({"perno": (*perno, gradi_curva(*perno))} if perno else {"passo": 6}))
    schermi.append(A.pezzi.pop())
    assert len(tenuti) == len(A.pezzi)


def falda(nome, mat, a, b, c, d, spesso=.18):
    """Lastra di tetto: a-b lungo la gronda, c-d lungo il colmo, punti (x, y, z) del lato di sotto."""
    v = [a, b, c, d] + [(x, y + spesso, z) for x, y, z in (a, b, c, d)]
    A.pezzi.append({"nome": nome, "materiale": mat, "zona": Z, "v": v, "f": [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]]})


def bottega(nome, x0, z0, x1, z1, y, alta, lati, materiale, colmo, tetto=2.6, giro=None, arredo=None):
    """Bottega in cui si entra: muri di mezzo metro, tetto vuoto sotto. `lati` dice, per n s e w, i varchi (da, a, altezza) oppure
    ("pali", [dove...]) se il lato e' aperto. `arredo` aggiunge cio' che si muove con lei."""
    primo, s = len(A.pezzi), .5
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    for lato in "nsew":
        lungo_x = lato in "ns"
        da, a = (x0, x1) if lungo_x else (z0 + s, z1 - s)
        fisso = {"n": z0, "s": z1 - s, "w": x0, "e": x1 - s}[lato]
        def muro(p, q, sotto, sopra):
            blocco(nome, materiale, *((p, sotto, fisso, q, sopra, fisso + s) if lungo_x else (fisso, sotto, p, fisso + s, sopra, q)))
        varchi = lati.get(lato, [])
        if varchi and varchi[0] == "pali":
            m = fisso + s / 2
            muro(da, da + .5, y - .5, y + alta)  # agli angoli un pilastro pieno: regge il tetto e ferma la telecamera
            muro(a - .5, a, y - .5, y + alta)
            for k in varchi[1]:
                blocco(nome + " palo", "legno", *((k - .15, y, m - .15, k + .15, y + alta, m + .15) if lungo_x else (m - .15, y, k - .15, m + .15, y + alta, k + .15)))
            A.trave(nome + " architrave", "legno", *(((x0, y + alta - .2, m), (x1, y + alta - .2, m)) if lungo_x else ((m, y + alta - .2, z0), (m, y + alta - .2, z1))), .3, Z, .4)
            continue
        for p, q, h in varchi:
            muro(da, p, y - .5, y + alta)
            muro(p, q, y + h, y + alta)
            da = q
        muro(da, a, y - .5, y + alta)
    g, t, u = .4, y + alta, y + alta + tetto  # gronda, e la falda scende di quanto sporge
    if colmo == "z":
        k = tetto * g / (cx - x0)
        for e, v in ((x0 - g, 1), (x1 + g, -1)):
            falda(nome + " tetto", "tetto", (e, t - k, z0 - g), (e, t - k, z1 + g), (cx, u, z1 + g), (cx, u, z0 - g))
        timpani = [[(x0, t, q), (x1, t, q), (cx, u, q)] for q in (z0 + .1, z1 - .4)]
        oltre = (0, 0, .3)
    else:
        k = tetto * g / (cz - z0)
        for e in (z0 - g, z1 + g):
            falda(nome + " tetto", "tetto", (x0 - g, t - k, e), (x1 + g, t - k, e), (x1 + g, u, cz), (x0 - g, u, cz))
        timpani = [[(q, t, z0), (q, t, z1), (q, u, cz)] for q in (x0 + .1, x1 - .4)]
        oltre = (.3, 0, 0)
    for v in timpani:
        A.pezzi.append({"nome": nome, "materiale": materiale, "zona": Z, "v": v + [tuple(c + o for c, o in zip(p, oltre)) for p in v], "f": [[0, 1, 2], [5, 4, 3], [0, 3, 4, 1], [1, 4, 5, 2], [2, 5, 3, 0]]})
    if arredo:
        arredo()
    rigido(primo, cx, cz, giro)
    rigidi.append((box(x0, z0, x1, z1).buffer(1, join_style=2), cx, cz, gradi_curva(cx, cz) if giro is None else giro))
    case.append({"nome": nome, "x": cx, "z": cz, "cima": u, "poligono": box(x0, z0, x1, z1)})


def piega(x, z):
    """Dove finisce un punto del disegno: dentro una bottega la segue, altrove segue la curva."""
    for p, px, pz, t in rigidi:
        if p.covers(Point(x, z)):
            qx, qz = curva(px, pz)
            return qx + (x - px) * math.cos(t) - (z - pz) * math.sin(t), qz + (x - px) * math.sin(t) + (z - pz) * math.cos(t)
    return curva(x, z)


def giro_di(x, z):
    return next((t for p, _x, _z, t in rigidi if p.covers(Point(x, z))), None) or gradi_curva(x, z)


def curva(x, z):
    """Nel disegno le strade sono dritte: qui la baia e i muri si incurvano. Ferma a ponente (torrente) e sulla cresta."""
    if x <= 131:
        return x, z
    k = max(0, min(1, (z + 112) / 30)) if z < -82 else 1
    u = min(1, (x - 131) / 69)
    dz = -(4.2 + 1.3 * math.sin(z / 17)) * math.sin(math.pi * u) * k
    dx = 2.6 * math.sin((z + 50) / 15) * min(1, (x - 131) / 24) * k
    return x + dx, z + dz


def gradi_curva(x, z):
    a, b = curva(x - .5, z), curva(x + .5, z)
    return math.atan2(b[1] - a[1], b[0] - a[0])


def incurva(pezzi):
    for p in pezzi:
        v = p["v"]
        if "perno" in p:
            px, pz, t = p["perno"]
            qx, qz = curva(px, pz)
            p["v"] = [(qx + (x - px) * math.cos(t) - (z - pz) * math.sin(t), y, qz + (x - px) * math.sin(t) + (z - pz) * math.cos(t)) for x, y, z in v]
            continue
        n = len(v) // 2
        if max(x for x, _y, _z in v) > 131 and len(p["f"]) == n + 2 and len(p["f"][0]) == n and all(abs(v[i][0] - v[n + i][0]) + abs(v[i][2] - v[n + i][2]) < 1e-6 for i in range(n)):
            giu, su = [], []  # prisma: i lati lunghi si spezzano, cosi' seguono la curva
            for i in range(n):
                j = (i + 1) % n
                m = max(1, math.ceil(math.dist((v[i][0], v[i][2]), (v[j][0], v[j][2])) / p.get("passo", 3)))
                for q in range(m):
                    giu.append(tuple(v[i][c] + (v[j][c] - v[i][c]) * q / m for c in range(3)))
                    su.append(tuple(v[n + i][c] + (v[n + j][c] - v[n + i][c]) * q / m for c in range(3)))
            n = len(giu)
            v = giu + su
            p["f"] = [list(range(n))[::-1], list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
            p["concavo"] = p.get("concavo", False) or n > 4
        p["v"] = [(*curva(x, z)[:1], y, curva(x, z)[1]) for x, y, z in v]


def incurva_via(via):
    out = []
    for a, b in zip(via, via[1:]):
        m = max(1, math.ceil(math.dist(a, b) / 3))
        out += [tuple(a[c] + (b[c] - a[c]) * q / m for c in range(3)) for q in range(m)]
    return [(piega(x, z)[0], y, piega(x, z)[1]) for x, y, z in out + [via[-1]]]


def buio(nome, x0, y0, z0, x1, y1, z1):
    """Porta o finestra, solo da vedere."""
    A.scatola(nome, "buio", x0, y0, z0, x1, y1, z1, Z)


def lume(x, z, y):
    """Vaso d'acqua di mare con l'alga: di giorno verde spento, di notte fa luce se lo si muove."""
    A.trave("palo del lume", "legno", (x, y, z), (x, y + 2.9, z), .14, Z)
    A.tronco("vaso d'alga", "alga", x, z, .17, .2, y + 2.9, y + 3.35, Z, 8)
    ingombri.append((Point(x, z).buffer(.1), y, lambda _x, _z, y=y: y + 3, "lume"))


def torrente():
    # letto: mare alla foce, gradino del guado, poi acqua dolce fino alla cascata
    pieno("letto alla foce", "roccia", [(112, 16), (112, -26), (131, -26), (131, 16)], FONDO, -1.6)
    blocco("guado", "roccia", 117, FONDO, -34, 131, GUADO, -26)
    for i, (x, z) in enumerate([(121.1, -29.4), (123, -30.4), (124.9, -29.5), (126.8, -30.5)]):
        A.tronco("pietra del guado", "piano", x, z, .62, .58, GUADO - .2, GUADO + .45, Z, 7)
        ingombri.append((Point(x, z).buffer(.58), GUADO - .2, lambda _x, _z: GUADO + .45, "pietra del guado"))
    blocco("guado, a monte", "roccia", 121.6, FONDO, -36, 131, GUADO, -34)
    blocco("letto del torrente", "roccia", 121.6, FONDO, -60, 131, .9, -36)
    blocco("riva del torrente, sopra", "roccia", 119, FONDO, -60, 121.6, SALE, -38.5)
    scala("gradini del guado", (120.3, -33.9), (120.3, -38.5), 2.6, GUADO, SALE, FONDO)
    blocco("letto sotto la cascata", "roccia", 119, FONDO, -80, 133, 1.6, -60)
    A.scatola("acqua del torrente", "acqua", 121.6, .9, -60, 131, 1.15, -36, Z)
    A.scatola("vasca della cascata", "acqua", 119, 1.6, -78, 131, 2.0, -60, Z)
    A.prisma("cascata", "acqua", [(123.5, -80.1), (126.5, -80.1), (126.5, -79.3), (123.5, -79.3)], 1.6, CRESTA + .1, Z)
    # riva di ponente, dalle saline alla scala dei giganti
    pieno("riva del torrente", "roccia", [(112, -42), (117, -30), (118.4, -14), (119, -14), (119, -46), (107, -46), (107, -43)], FONDO, SALE)
    # ponte a schiena: sale sopra l'alta marea
    def schiena(x, _z):
        return SALE + (4.7 - SALE) * (x - 110) / 13 if x < 123 else 4.7 - (4.7 - MOLO) * (x - 123) / 8
    for x0, x1 in ((110, 123), (123, 131)):
        c = [(x0, -9), (x1, -9), (x1, -3), (x0, -3)]
        A.prisma("ponte del torrente", "piano", c, lambda_min(schiena, c) - .9, schiena, Z)
        ingombri.append((Polygon(c), SALE - .9, schiena, "ponte"))
    for x in (117.6, 124.5):
        blocco("pila del ponte", "muro", x - .8, FONDO, -9.5, x + .8, schiena(x, 0) - .5, -2.5)
    for z in (-9.15, -2.85):
        A.muretto("parapetto del ponte", [(110, z), (123, z), (131, z)], -.15, .15, 0, schiena, Z, .9)


def lambda_min(f, c):
    return min(f(x, z) for x, z in c)


def suoli():
    # le larghezze vengono da LARGHEZZE: via dei carri 6, gradini della piazza 8, scale fra i livelli 5, porta 4
    lungo, alto = box(157.5, -54.6, 162.5, -42), box(181.2, -80.2, 186.2, -66)
    chiglia = box(151.5, -12.6, 159.5, -8)
    vuoto = GALLERIA.union(SALA).union(GROTTA)
    terrazza("molo della cittadina", "piano", MOLO_BORDO, FONDO, MOLO, vuoto)
    terrazza("piazza del mercato", "piano", [(137, -42), (200, -42), (200, -8), (137, -8)], FONDO, MERCATO, chiglia, vuoto)
    terrazza("terrazza di mezzo", "piano", [(137, -66), (200, -66), (200, -42), (137, -42)], FONDO, MEZZO, lungo)
    terrazza("terrazza alta", "aiuola", [(131, -88), (200, -88), (200, -66), (137, -66), (131, -66)], FONDO, ALTA, alto)
    terrazza("cresta", "aiuola", [(97.6, -109), (110, -113), (126, -109), (141, -114), (160, -110), (181, -115), (205, -111), (214, -101), (214, -88), (131, -88), (131, -80), (119, -80), (119, -74), (97.6, -74)], FONDO, CRESTA, box(147.5, -98.8, 170, -87.9), box(146, -93.4, 147.6, -87.9))
    pieno("rupe di chiusura", "roccia", [(200, -88), (214, -88), (211, -70), (217, -52), (213, -40), (200, -40)], FONDO, 31)
    pieno("rupe di chiusura", "roccia", [(200, -40), (213, -40), (216, -24), (209, -14), (200, -14)], FONDO, 24)
    pieno("rupe di chiusura", "roccia", [(200, -14), (209, -14), (213, 6), (206, 18), (199, 14.5), (200, 11.5)], FONDO, 15)
    # la via dei carri: molo, mercato (con quattro metri in piano per voltare), terrazza di mezzo, lungo il torrente
    def via(_x, z):
        return MERCATO + 7 * max(0, -26 - z) / 32
    def bassa(_x, z):
        return MOLO + 2.5 * (-10 - z) / 12
    pieno("via dei carri, bassa", "piano", [(131, -22), (137, -22), (137, -10), (131, -10)], FONDO, bassa)
    blocco("via dei carri, svolta", "piano", 131, FONDO, -26, 137, MERCATO, -22)
    pieno("via dei carri", "piano", [(131, -58), (137, -58), (137, -26), (131, -26)], FONDO, via)
    blocco("via dei carri, cima", "piano", 131, FONDO, -66, 137, MEZZO, -58)
    A.muretto("parapetto sul torrente", [(131.25, -23), (131.25, -26), (131.25, -58)], -.15, .15, 0, via, Z)
    A.muretto("parapetto sul torrente", [(131.25, -58), (131.25, -66)], -.15, .15, 0, MEZZO, Z)
    A.muretto("parapetto della via", [(136.85, -28.5), (136.85, -42)], -.15, .15, 0, via, Z)
    A.muretto("parapetto della via", [(137.15, -42), (137.15, -53.5)], -.15, .15, MERCATO, MEZZO, Z)
    A.muretto("parapetto della via", [(137.15, -19.5), (137.15, -7.8)], -.15, .15, MOLO, MERCATO, Z)
    scala("gradini della piazza", (155.5, -8), (155.5, -12.6), 8, MOLO, MERCATO, 2)
    scala("scala lunga", (160, -42), (160, -54.6), 5, MERCATO, MEZZO, 4)
    scala("scala alta", (183.7, -66), (183.7, -80.2), 5, MEZZO, ALTA, 10)
    scala("scala del guado", (129.3, -32), (129.3, -20), 3, GUADO, 5.58, FONDO)
    blocco("ripiano del guado", "piano", 127.8, FONDO, -20, 131, 5.58, -18)
    scala("gradini del pesce", (160, 21.76), (160, 13.6), 10, FOGNA, MOLO, FONDO)  # fino al piede del molo, che la bassa scopre
    # porta alta: due rampe nella cresta, larghe 5,2 nel disegno: qui la curva stringe di un quinto e ne restano 4,2
    scala("rampa della porta", (151.5, -90.6), (164.5, -90.6), 5.2, ALTA, 27.5, 18)
    blocco("ripiano della porta", "piano", 164.5, 18, -98.8, 170, 27.5, -88)
    scala("rampa della porta", (164.5, -96), (151.5, -96), 5.2, 27.5, CRESTA, 18)
    blocco("ripiano della cresta", "piano", 147.5, 18, -98.8, 151.5, CRESTA, -93.4)
    blocco("piede della porta", "piano", 146, 18, -93.4, 151.5, ALTA, -87.9)
    A.muretto("muretto della cresta", [(131.3, -88.35), (145.8, -88.35), (145.8, -93.6), (151.3, -93.6)], -.2, .2, 30, CRESTA, Z)
    A.muretto("muretto della cresta", [(170.2, -88.35), (200, -88.35)], -.2, .2, 30, CRESTA, Z)
    for a, b, y in (((137.3, -41.8), (157.3, -41.8), MEZZO), ((162.7, -41.8), (200, -41.8), MEZZO), ((137.2, -66.2), (181, -66.2), ALTA), ((186.4, -66.2), (200, -66.2), ALTA), ((131.3, -66.2), (137.2, -66.2), ALTA), ((137.3, -7.8), (151.3, -7.8), MERCATO), ((159.7, -7.8), (190.2, -7.8), MERCATO), ((193.1, -7.8), (199.8, -7.8), MERCATO)):
        A.muretto("parapetto", [a, b], -.15, .15, y - 1, y, Z)


SEME, RIPIANI, ripiani = 43, [(115.5, -53), (110.5, -64)], []  # due soste: una guarda il guado e il mare, l'altra la cascata


def scala_dei_giganti():
    """Colonne di basalto dal torrente alla brughiera: si sale di pietra in pietra. Ritorna il percorso piu' facile."""
    r, caso, colonne = .95, random.Random(SEME), {}
    dx, dz = r * math.sqrt(3), r * 1.5
    for j in range(23):
        for i in range(8):
            x, z = 107.9 + dx * (i + .5 * (j % 2)), -42.6 - dz * j
            if x > 119.3 or z < -74.6:
                continue
            f = (-42.6 - z) / 31.4
            y = min(CRESTA, SALE + (CRESTA - SALE) * f + caso.uniform(-.55, .55)) if j else SALE + .45
            colonne[i, j] = (x, y, z)
    for cx, cz in RIPIANI:  # colonne rotte alla stessa altezza: ci si ferma, ci si gira, la telecamera respira
        k0 = min(colonne, key=lambda k: math.hypot(colonne[k][0] - cx, colonne[k][2] - cz))
        y0 = colonne[k0][1]
        for k, (x, _y, z) in list(colonne.items()):
            if math.hypot(x - colonne[k0][0], z - colonne[k0][2]) < 1.9:
                colonne[k] = (x, y0, z)
        ripiani.append((colonne[k0][0], y0, colonne[k0][2]))
    for x, y, z in colonne.values():
            pieno("colonna di basalto", "basalto", [(x + r * .97 * math.sin(k * math.pi / 3), z + r * .97 * math.cos(k * math.pi / 3)) for k in range(6)], FONDO, y)
    # il percorso con il passo piu' alto il piu' basso possibile (Wren: 1,2 scavalca, fino a 2,2 si appende)
    import heapq
    coda = [(0, 0, k, [k]) for k in colonne if k[1] == 0]
    visti = set()
    while coda:
        peggio, somma, k, via = heapq.heappop(coda)
        if k in visti:
            continue
        visti.add(k)
        x, y, z = colonne[k]
        if y > CRESTA - 1.1:
            passi = [colonne[q] for q in via] + [(x, CRESTA, -75.8)]
            return passi, max(b[1] - a[1] for a, b in zip(passi, passi[1:]))
        for q, (a, b, c) in colonne.items():
            if q not in visti and math.hypot(a - x, c - z) < 1.9:
                su = max(0, b - y)
                # un passo fra 10 e 50 cm non e' ne' un gradino ne' un appiglio: si evita finche' si puo'
                heapq.heappush(coda, (max(peggio, su, 1.3), somma + su + .1 + (2 if .1 < su < .5 else 0), q, via + [q]))
    raise SystemExit("la scala dei giganti non si sale")


def edifici():
    M, K, H, U = MOLO, MERCATO, MEZZO, ALTA
    # molo
    casa("Chandler", 141, -7, 151, 0, M, 5.4, 1, "x", "intonaco")
    casa("Fish loft", 160.5, -7, 170.5, 0, M, 5.6, -2, "x", "muro")
    dogana(M)
    fogna()
    # piazza del mercato
    costole()
    for i, (x, z, g) in enumerate([(141, -9.6, 1), (146.5, -9.6, 1), (163.5, -9.6, 1), (168.5, -9.6, 1), (173.5, -9.6, 1), (178.5, -9.6, 1), (184.5, -14.5, 0)]):
        banco(x, z, K, g)
    A.tronco("pozzo", "muro", 146, -17.5, 1.15, 1.15, K, K + .85, Z, 14)
    ingombri.append((Point(146, -17.5).buffer(1.15), K, lambda _x, _z: K + .85, "pozzo"))
    forgia(K)
    affumicatoio(K)
    bottai(K)
    # terrazza di mezzo
    for n, a, b, h, g in (("House 1", 138.5, 147, 5.2, 1), ("House 2", 149.4, 156.4, 6, -1), ("House 3", 164, 172.5, 5.6, 1.5)):
        casa(n, a, -51.5, b, -44, H, h, g, "z" if n == "House 2" else "x")
    erborista(H)
    casa("House 4", 148, -65.3, 156.6, -58.6, H, 6.2, -1, "x")
    casa("House 5", 170.4, -65.3, 180.4, -58.8, H, 5.6, 1, "x")
    casa("Guardhouse", 188, -65.3, 197.5, -59.6, H, 4.8, 0, "x", "muro")
    lavatoio(H)
    cortile_d_armi(H)
    # terrazza alta
    casa_della_marea(U)
    casa("House 6", 152.5, -77.6, 161.5, -69.4, U, 4.8, 2, "x")
    casa("House 7", 164.5, -77.6, 173.5, -69.4, U, 5.2, -2, "z")
    casa("House 8", 189.5, -79, 198, -69.6, U, 5, 1, "x")
    porta_alta(CRESTA)
    for x in (176, 179):
        for z in (-85.5, -77, -71.5):
            A.tronco("melo", "verde", x, z, .5, 1.6, U + 1.6, U + 3.8, Z, 9)
            A.trave("tronco di melo", "legno", (x, U, z), (x, U + 1.8, z), .3, Z)
            ingombri.append((Point(x, z).buffer(.2), U, lambda _x, _z: U + 1.8, "melo"))
    for x, z, y in ((150, -9, K), (145.5, -41, K), (186.5, -27.6, K), (179.5, -41.3, K), (140.2, .8, M), (159.9, .8, M), (173.5, 1.5, M), (167, -52.3, H), (156.3, -58.1, H), (175, -58.3, H), (186.6, -81.5, U), (150.4, -83, U)):
        lume(x, z, y)
    for i, (x, z, g) in enumerate([(142, 16.6, 8), (149.5, 17.2, -6), (172.5, 20.4, 4)]):
        barca(x, z, math.radians(g))


def forgia(y):
    """Aperta sulla piazza, di pietra. Il carbone scende dalla via dei carri per uno scivolo; focolare alto con cappa, mantice,
    incudine a un passo e mezzo, acqua accanto al fuoco, mola alla luce: li' si affila la spada."""
    def arredo():
        blocco("focolare", "muro", 139.1, y, -35.6, 140.7, y + .85, -32.9)
        blocco("brace", "vaso", 139.5, y + .85, -34.9, 140.4, y + .93, -33.7)
        blocco("cappa del focolare", "muro", 139.1, y + 2.1, -35.6, 140.5, y + 3.8, -32.9)
        blocco("Smithy camino", "muro", 139.3, y + 3.8, -34.8, 140.4, y + 7.9, -33.7)
        blocco("mantice", "legno", 139.3, y, -37.7, 140.4, y + 1.3, -35.8)
        A.trave("leva del mantice", "legno", (140, y + 1.9, -37.6), (141.5, y + 1.7, -35.3), .1, Z)
        A.tronco("ceppo", "legno", 142.3, -34.2, .34, .3, y, y + .55, Z, 8)
        blocco("incudine", "ferro", 142, y + .55, -34.33, 142.7, y + .85, -34.07)
        ingombri.append((Point(142.3, -34.2).buffer(.34), y, lambda _x, _z: y + .85, "incudine"))
        blocco("tino della tempra", "legno", 139.3, y, -32.5, 140.1, y + .8, -31.1)
        blocco("carbonaia", "muro", 136.9, y, -30.6, 138.6, y + 2.4, -28.4)
        blocco("bocca del carbone", "buio", 139.08, y + .1, -30.3, 139.14, y + 1.2, -28.9)
        blocco("carbone", "ferro", 139.1, y, -30.4, 140.2, y + .5, -28.7)
        falda("scivolo del carbone", "legno", (136.6, y + 2.75, -30), (136.6, y + 2.75, -29), (138.5, y + 2.3, -29), (138.5, y + 2.3, -30), .08)
        blocco("banco del fabbro", "legno", 141, y, -28.6, 144.2, y + .9, -27.9)
        blocco("telaio della mola", "legno", 145, y, -30.3, 145.6, y + .6, -29.1)
        v = [(145.15 + dx, y + .8 + .45 * math.sin(k * math.pi / 5), -29.7 + .45 * math.cos(k * math.pi / 5)) for dx in (0, .3) for k in range(10)]
        A.pezzi.append({"nome": "mola", "materiale": "piano", "zona": Z, "v": v, "f": [list(range(10)), list(range(10, 20))[::-1]] + [[k, 10 + k, 10 + (k + 1) % 10, (k + 1) % 10] for k in range(10)]})
    t = -math.atan2(curva(137, -28)[0] - curva(137, -38)[0], 10)  # accostata al muro della via, non alla piazza
    bottega("Smithy", 138.6, -38.6, 146.4, -27.4, y, 3.8, {"e": ("pali", [-33])}, "muro", "z", 2.6, t, arredo)
    for x, z in ((140.6, -40.9), (143, -40.9)):  # ancore finite, in attesa di una barca
        primo = len(A.pezzi)
        A.trave("ancora", "ferro", (x, y + .1, z), (x, y + 2.1, z - .5), .14, Z)
        A.trave("ancora", "legno", (x - .8, y + 1.9, z - .45), (x + .8, y + 1.9, z - .45), .2, Z)
        for q in (-1, 1):
            A.trave("ancora", "ferro", (x, y + .15, z), (x + q * .75, y + .65, z), .14, Z)
        rigido(primo, x, z)
        ingombri.append((box(x - .8, z - .6, x + .8, z + .1), y, lambda _x, _z: y + 2, "ancora"))


def affumicatoio(y):
    """Tre tappe in fila: sotto la tettoia il pesce si apre, si sala e sta in salamoia; nella camera pende sopra i fuochi bassi,
    la corsia resta libera; il fumo esce dal colmo e dalla porta di dietro, e il vento da sud-ovest lo chiude nel vicolo."""
    def arredo():
        for z in (-38.7, -35.25 - 2.2, -35.25 + 2.2, -31.8):
            A.trave("palo della tettoia", "legno", (184.3, y, z), (184.3, y + 2.95, z), .2, Z)
            ingombri.append((Point(184.3, z).buffer(.14), y, lambda _x, _z: y + 2.9, "palo della tettoia"))
        falda("tettoia del pesce", "tetto", (183.8, y + 2.85, -39.2), (183.8, y + 2.85, -31.3), (188, y + 4.1, -31.3), (188, y + 4.1, -39.2), .14)
        blocco("cassone del sale", "legno", 185, y, -38.9, 187.4, y + 1, -37.9)
        A.scatola("sale", "vela", 185.1, y + 1, -38.8, 187.3, y + 1.08, -38, Z)
        for x in (186, 187.25):
            A.tronco("tino della salamoia", "legno", x, -32.3, .55, .6, y, y + .85, Z, 10)
            ingombri.append((Point(x, -32.3).buffer(.6), y, lambda _x, _z: y + .85, "tino"))
        blocco("tavolo per aprire il pesce", "legno", 184.55, y, -32.85, 185.25, y + .9, -32)
        for z in (-38.4, -33.1):
            blocco("fossa del fuoco", "muro", 189.3, y, z, 195.2, y + .5, z + 1)
            A.scatola("brace", "vaso", 189.5, y + .5, z + .2, 195, y + .55, z + .8, Z)
            for h in (2.7, 4):
                for q in (.15, .85):
                    A.trave("stanga", "legno", (188.5, y + h + .5, z + q), (196, y + h + .5, z + q), .09, Z)
                for k in range(6):
                    A.scatola("aringhe", "osso", 189.3 + k, y + h, z + .1, 189.9 + k, y + h + .42, z + .9, Z)
        blocco("sfiato del colmo", "buio", 190, y + 8.2, -35.75, 194.5, y + 9.1, -34.75)
        A.scatola("cappello dello sfiato", "tetto", 189.7, y + 9.1, -36.1, 194.8, y + 9.25, -34.4, Z)
    bottega("Smokehouse", 188, -39, 196, -31.5, y, 5.4, {"w": [(-36.45, -34.05, 2.5)], "e": [(-36.45, -34.05, 2.5)]}, "legno", "x", 3.2, None, arredo)
    fumo(y)


def fumo(y):
    """Solo da vedere: dove va il fumo con il vento da sud-ovest. Alto dal colmo, basso nel vicolo sotto il muro."""
    for x, h, z, r in ((193.6, 10, -36.4, .8), (195, 11.6, -38.4, 1.3), (197, 13.4, -41.2, 1.9), (199.5, 15.6, -44.8, 2.6)):
        A.tronco("fumo", "fumo", x, z, r, r * .8, y + h, y + h + r * 1.5, Z, 9)
    for x, z, r in ((198.3, -35.6, .9), (198.4, -38.4, 1.1), (197, -40.6, 1.1), (194, -40.7, 1), (191, -40.6, .9)):
        A.tronco("fumo", "fumo", x, z, r, r * .6, y + .3, y + 2.3, Z, 9)


def bottai(y):
    """Aperta a mezzogiorno sul cortile delle doghe. Il braciere sta dentro, sotto lo sfiato, e brucia i trucioli; il resto va ai fuochi dell'affumicatoio."""
    def arredo():
        blocco("banco delle doghe", "legno", 188.3, y, -26.9, 191.8, y + .85, -26.3)
        A.trave("pialla lunga", "legno", (192.6, y + .35, -26.4), (194.6, y + .8, -26.4), .28, Z)
        A.tronco("braciere", "ferro", 195.4, -25.4, .2, .24, y, y + .5, Z, 8)
        A.tronco("botte sul braciere", "legno", 195.4, -25.4, .36, .3, y + .12, y + .95, Z, 10)
        ingombri.append((Point(195.4, -25.4).buffer(.36), y, lambda _x, _z: y + .95, "braciere"))
        blocco("sfiato dei bottai", "buio", 194.4, y + 6, -24.45, 196.2, y + 6.9, -23.45)
        for x in (189.6, 193.2):
            blocco("cavalletto a pedale", "legno", x - .8, y, -22.6, x + .8, y + .55, -22.25)
    bottega("Cooperage", 187, -27.4, 197.5, -20.5, y, 4, {"s": ("pali", [192.5]), "w": [(-26.2, -23.8, 2.6)]}, "intonaco", "x", 2.6, None, arredo)
    for z in (-18, -15.6, -13.2):  # doghe a stagionare: pile incrociate, l'aria ci passa
        primo = len(A.pezzi)
        for k in range(7):
            for q in (-.5, .5):
                a, b = ((197.9 - .65, y + .15 + .3 * k, z + q), (197.9 + .65, y + .15 + .3 * k, z + q)) if k % 2 else ((197.9 + q, y + .15 + .3 * k, z - .65), (197.9 + q, y + .15 + .3 * k, z + .65))
                A.trave("catasta di doghe", "legno", a, b, .28, Z, .22)
        rigido(primo, 197.9, z)
        ingombri.append((box(197.2, z - .7, 198.6, z + .7), y, lambda _x, _z: y + 2.2, "catasta di doghe"))
    primo = len(A.pezzi)
    blocco("doghe pronte", "legno", 187.6, y, -17.5, 190, y + .95, -16.7)
    rigido(primo, 188.8, -17.1)
    primo = len(A.pezzi)
    for i in range(5):
        for j in range(2):
            A.tronco("barile d'aringhe", "legno", 187.6 + .62 * i, -10.4 + .62 * j, .28, .28, y, y + .8, Z, 8)
            if i < 4:
                A.tronco("barile d'aringhe", "legno", 187.9 + .62 * i, -10.4 + .62 * j, .28, .28, y + .8, y + 1.6, Z, 8)
    rigido(primo, 188.8, -10.1)
    ingombri.append((box(187.3, -10.7, 190.4, -9.5), y, lambda _x, _z: y + 1.6, "barili"))
    primo = len(A.pezzi)
    blocco("legna per i fuochi", "legno", 198.6, y, -25.6, 200.2, y + 1.7, -20.6)
    rigido(primo, 199.4, -23.1)


def erborista(y):
    """Casa chiusa con il banco alla finestra; portico all'ombra per seccare le erbe, aiuole al sole, acqua pulita dal canale alto."""
    casa("Herbalist", 139.7, -65.3, 146.2, -59.3, y, 5, 0, "x", "intonaco")
    cx, cz, primo = 142.95, -62.3, len(A.pezzi)
    rigidi.append((box(141, -60, 146.8, -58), cx, cz, gradi_curva(cx, cz)))
    blocco("banco dell'erborista", "legno", 141.2, y, -59.3, 144, y + 1, -58.75)
    buio("finestra del banco", 141.3, y + 1.05, -59.3, 143.9, y + 2.2, -59.24)
    falda("tenda dell'erborista", "vela", (140.9, y + 2.5, -57.9), (144.3, y + 2.5, -57.9), (144.3, y + 3, -59.3), (140.9, y + 3, -59.3), .08)
    blocco("scaffale dei lumi", "legno", 144.5, y, -59.3, 146.1, y + .9, -58.85)
    for k in range(3):  # lumi d'alga da prendere in prestito: l'alga vive in acqua di mare, la cura lei
        A.tronco("vaso d'alga", "alga", 144.8 + .55 * k, -59.07, .09, .11, y + .9, y + 1.18, Z, 8)
    for z in (-65, -62.3, -59.6):
        A.trave("palo del portico", "legno", (137.8, y, z), (137.8, y + 2.6, z), .18, Z)
        ingombri.append((Point(137.8, z).buffer(.13), y, lambda _x, _z: y + 2.6, "palo del portico"))
    falda("portico delle erbe", "tetto", (137.4, y + 2.5, -65.3), (137.4, y + 2.5, -59.3), (139.8, y + 3.5, -59.3), (139.8, y + 3.5, -65.3), .14)
    for x in (138.3, 139.1):
        A.trave("stanga delle erbe", "legno", (x, y + 2.55, -65.2), (x, y + 2.55, -59.5), .07, Z)
        for k in range(7):
            A.scatola("mazzi d'erbe", "verde", x - .13, y + 2.05, -65 + .8 * k, x + .13, y + 2.5, -64.7 + .8 * k, Z)
    rigido(primo, cx, cz)
    for x0, z0, x1, z1 in ((131.6, -63.6, 132.9, -60.2), (133.3, -65.7, 135.6, -64.5)):
        blocco("sponda dell'aiuola", "muro", x0, y, z0, x1, y + .5, z1)
        A.scatola("aiuola delle erbe", "verde", x0 + .15, y + .5, z0 + .15, x1 - .15, y + .78, z1 - .15, Z)
    blocco("cisterna", "muro", 131.5, y, -65.8, 132.9, y + .9, -64.4)
    A.scatola("acqua della cisterna", "acqua", 131.7, y + .8, -65.6, 132.7, y + .92, -64.6, Z)
    A.scatola("filo d'acqua", "acqua", 132.1, y + .9, -65.95, 132.24, ALTA + .3, -65.8, Z)


def lavatoio(y):
    """L'acqua della cascata corre in un canale di pietra sul bordo della terrazza alta e cade qui: conca, risciacquo, lavaggio, abbeveratoio.
    Ogni vasca e' piu' bassa di quella prima, cosi' l'acqua sporca non torna indietro; il resto va in strada e poi nel torrente."""
    u = ALTA
    A.trave("canale di legno sulla rupe", "legno", (126.2, u + .75, -79.35), (131.7, u + .3, -79.35), .6, Z, .3)
    A.trave("acqua del canale", "acqua", (126.2, u + .92, -79.35), (131.7, u + .47, -79.35), .36, Z, .04)
    for x0, z0, x1, z1 in ((131.5, -79.7, 132.1, -67.1), (131.5, -67.1, 168.8, -66.5)):
        blocco("canale dell'acqua", "muro", x0, u - .3, z0, x1, u + .3, z1)
        A.scatola("acqua del canale", "acqua", x0 + .14, u + .25, z0 + .14, x1 - .14, u + .33, z1 - .14, Z)
    primo, cx, cz = len(A.pezzi), 163.2, -62.6
    blocco("bocca del canale", "muro", 168.05, u - .1, -66.9, 168.75, u + .3, -65.6)
    A.scatola("acqua che cade", "acqua", 168.2, y + 1.1, -65.62, 168.6, u + .34, -65.5, Z)
    for nome, x0, z0, x1, z1, h in (("conca", 167.7, -66, 169.1, -64.4, 1.2), ("vasca del risciacquo", 163.6, -65.5, 167.6, -62.4, .9), ("vasca del lavaggio", 159.5, -65.5, 163.5, -62.4, .75), ("abbeveratoio", 157.6, -65.2, 159.3, -63.6, .6)):
        blocco(nome, "muro", x0, y, z0, x1, y + h, z1)
        A.scatola("acqua, " + nome, "acqua", x0 + .25, y + h - .1, z0 + .25, x1 - .25, y + h + .03, z1 - .25, Z)
    for x in (159.2, 163.55, 167.9):
        A.trave("palo del lavatoio", "legno", (x, y, -60.9), (x, y + 3.3, -60.9), .22, Z)
        A.trave("trave del lavatoio", "legno", (x, y + 3.25, -60.5), (x, y + 4.45, -65.9), .2, Z)
        ingombri.append((Point(x, -60.9).buffer(.16), y, lambda _x, _z: y + 3.3, "palo del lavatoio"))
    falda("tettoia del lavatoio", "tetto", (158.8, y + 3.3, -60.4), (167.5, y + 3.3, -60.4), (167.5, y + 4.55, -66), (158.8, y + 4.55, -66), .14)
    rigido(primo, cx, cz)
    rigidi.append((box(157.5, -66, 169.2, -60), cx, cz, gradi_curva(cx, cz)))
    lume(169.7, -64.2, y)  # il getto lo muove: resta acceso anche senza vento
    for x0, z0, x1, z1 in ((157.3, -63.7, 157.6, -57), (131.4, -57.3, 157.6, -57)):
        A.scatola("scolo in strada", "acqua", x0, y - .2, z0, x1, y + .03, z1, Z)
    A.scatola("scolo nel torrente", "acqua", 130.75, 1, -57.3, 130.95, y + .1, -57, Z)


def dogana(y):
    """Chi sbarca pesa e paga. Sala del pubblico, banco, registri e cassa dietro; la porta di levante da' sul cortile, dove resta la merce non pagata."""
    def arredo():
        blocco("banco della dogana", "legno", 175.6, y, -3.5, 181.6, y + 1.05, -2.9)
        blocco("scaffale dei registri", "legno", 175.6, y, -6, 181.5, y + 2.4, -5.5)
        blocco("cassa dei dazi", "ferro", 175.1, y, -4.9, 176.1, y + .8, -3.7)
        blocco("scrivania del doganiere", "legno", 178.2, y, -4.7, 179.8, y + .8, -4)
        blocco("panca di chi aspetta", "legno", 175.1, y, -1.6, 175.6, y + .45, 1.2)
        A.trave("stadera", "ferro", (177.2, y + 2.6, -2.1), (179, y + 2.6, -2.1), .08, Z)
        A.trave("stadera", "corda", (178, y + 6.4, -2.1), (178, y + 2.6, -2.1), .04, Z)
        A.tronco("piatto della stadera", "ferro", 177.2, -2.1, .3, .3, y + 1.3, y + 1.35, Z, 10)
        A.trave("stadera", "corda", (177.2, y + 2.6, -2.1), (177.2, y + 1.35, -2.1), .03, Z)
    bottega("Customs house", 174.5, -6.5, 185.5, 2.5, y, 6.4, {"s": [(178.6, 181.2, 2.8)], "e": [(-4.6, -2, 2.5)]}, "muro", "x", 3, None, arredo)
    # il vicolo dietro e' chiuso: dal molo al cortile si passa solo dal cancello, dalla casa, dal mercato o dal mare
    blocco("muro del cortile doganale", "muro", 174.5, y, -8, 175, y + 3.6, -6.2)
    blocco("muro del cortile doganale", "muro", 184.6, y, -8, 185.1, y + 3.6, -6.2)
    for x0, z0, x1, z1 in ((185.2, 2.1, 187.6, 2.6), (191.9, 2.1, 199.8, 2.6), (199.2, -8, 199.8, 2.6)):
        blocco("muro del cortile doganale", "muro", x0, y, z0, x1, y + 3.6, z1)
    for x, q in ((187.6, -1), (191.9, 1)):  # le due ante, aperte verso l'interno contro il muro
        blocco("anta del cancello doganale", "legno", min(x, x + q * .15), y, .1, max(x, x + q * .15), y + 2.6, 2.1)
    for x0, z0, x1, z1, h in ((190.4, -8, 192, -6.6, 1.1), (193.4, .5, 195.2, 1.9, 2.2), (195.8, .9, 199, 1.9, 1.1), (186, -7.9, 187.6, -6.5, 2.2)):
        primo = len(A.pezzi)
        blocco("merci sotto sequestro", "legno", x0, y, z0, x1, y + h, z1)
        rigido(primo, (x0 + x1) / 2, (z0 + z1) / 2)
    for i in range(3):
        A.tronco("barile sequestrato", "legno", 186.1, -1.6 + .7 * i, .3, .3, y, y + .85, Z, 8)
        ingombri.append((Point(186.1, -1.6 + .7 * i).buffer(.3), y, lambda _x, _z: y + .85, "barile sequestrato"))
    # bilancia pubblica, sul molo: un giogo di 5 metri, due piatti e i pesi di pietra
    A.trave("bilancia pubblica", "legno", (171.3, y, 5), (171.3, y + 3.6, 5), .3, Z)
    ingombri.append((Point(171.3, 5).buffer(.2), y, lambda _x, _z: y + 3.6, "bilancia"))
    A.trave("bilancia pubblica", "legno", (168.8, y + 3.5, 5), (173.8, y + 3.5, 5), .22, Z)
    for x in (169, 173.6):
        A.trave("bilancia pubblica", "corda", (x, y + 3.5, 5), (x, y + .6, 5), .05, Z)
        A.tronco("piatto della bilancia", "legno", x, 5, .7, .7, y + .5, y + .6, Z, 12)
    for k in range(3):
        blocco("pesi di pietra", "piano", 172.2 + .55 * k, y, 6, 172.6 + .55 * k, y + .3 + .1 * k, 6.4)


def fogna():
    """Lo scolo del cortile e la grotta sotto il mercato. Con la bassa si entra dal mare; con l'alta la bocca e' chiusa, la banchina resta
    asciutta e la zattera, salita con il mare, arriva al ripiano nascosto. Dalla scala dello scolo si esce sempre: nessuno resta intrappolato."""
    vuoto = GALLERIA.union(SALA).union(GROTTA)
    pieno("fondo della fogna", "roccia", list(vuoto.exterior.coords)[:-1], FONDO, FOGNA)
    # piede del molo: la roccia su cui poggia, dai gradini del pesce alla bocca. Con l'alta sta sotto un metro e settanta
    pieno("piede del molo", "roccia", [(153.5, 21.7), (165.02, 21.7), (165.02, 12.4), (198.6, 10.8), (199.2, 14.8), (190, 16.4), (180, 17.3), (172, 17.6), (168.6, 20), (167.4, 25), (154, 25)], FONDO, FOGNA)
    soffitto("volta della galleria", "piano", GALLERIA.intersection(box(180, 1.8, 200, 11.8)), 2.2, MOLO)
    soffitto("volta dello scolo", "piano", box(187.5, -8, 199, 1.8), 3.25, MOLO, POZZO)
    blocco("muro fra scolo e grotta", "muro", 187.5, 3.25, -8.6, 195.2, MERCATO, -8)
    blocco("muro fra scolo e grotta", "muro", 195.2, 5.3, -8.6, 199, MERCATO, -8)  # sopra la banchina un arco alto: la luce del cortile entra nella grotta
    g = GROTTA.union(box(187.5, -8.6, 199, -8.5)).difference(box(180, -8.6, 200, 0))
    soffitto("volta della grotta", "roccia", g, 5.85, MERCATO)  # sopra il ripiano servono quasi 2,5 m: con 2 la telecamera finiva addosso a Wren
    for x, z in ((189, -3.4),):
        A.tronco("pilastro dello scolo", "muro", x, z, .4, .4, FOGNA, 3.25, Z, 8)
        ingombri.append((Point(x, z).buffer(.4), FOGNA, lambda _x, _z: 3.25, "pilastro dello scolo"))
    # inferriata della bocca: meta' dei ferri l'ha mangiata il mare, e li' si passa
    for k in range(5):
        A.trave("inferriata", "ferro", (192.7 + .32 * k, FOGNA, 9.3), (192.7 + .32 * k, 2.2, 9.3), .07, Z)
    ingombri.append((box(192.4, 9.2, 194.05, 9.4), FOGNA, lambda _x, _z: 2.2, "inferriata"))
    # banchina asciutta, lungo levante, con un pontile corto verso la zattera
    scala("gradini della banchina", (191.2, -10.3), (195.2, -10.3), 3, FOGNA, ASCIUTTA, FONDO)
    pieno("banchina della grotta", "piano", [(195.2, -2.9), (199, -2.9), (199, -15.5), (195.5, -19.6), (193.6, -19.94), (193.6, -17), (195.2, -15.4)], FONDO, ASCIUTTA)
    blocco("pontile della grotta", "piano", 194.3, FONDO, -15, 195.25, ASCIUTTA, -12.8)
    # ripiano nascosto, a ponente: la roba che nessuno deve vedere
    pieno("ripiano nascosto", "roccia", [(184.45, -12.3), (188.6, -12.3), (188.6, -17), (185.4, -17)], FONDO, NASCOSTO)
    for x, z, h in ((186, -13, .6), (186.1, -15.8, .8)):
        blocco("cassa dei contrabbandieri", "legno", x - .5, NASCOSTO, z - .4, x + .5, NASCOSTO + h, z + .4)
    for x0, z0, x1, z1, h in ((197.6, -14.4, 198.8, -12.6, 1.1), (196.2, -18.1, 197.1, -17.2, .9)):
        blocco("merce di contrabbando", "legno", x0, ASCIUTTA, z0, x1, ASCIUTTA + h, z1)
    # la riga delle alghe dice fin dove arriva l'alta: si legge anche all'asciutto
    for (x0, z0), (x1, z1) in (((192.45, 2), (192.45, 9.5)), ((196.75, 2), (196.75, 9.5)), ((187.55, -8.4), (187.55, 1.7)), ((184.5, -12.5), (186.2, -8.6)), ((185.6, -17.9), (189.9, -20.3)), ((190.1, -20.3), (193.5, -19.9))):
        A.trave("riga delle alghe", "verde", (x0, ALTA_VIVA - .25, z0), (x1, ALTA_VIVA - .25, z1), .12, Z, .5)
    for x, z in ((198.4, -16), (194.2, -18.6)):  # il mare che entra muove l'alga: qui sotto il lume segue la marea
        lume(x, z, ASCIUTTA)
    # dal cortile si scende per una scala dritta: con i pioli, in un pozzo cosi' basso, la telecamera finiva addosso a Wren
    scala("scala dello scolo", (197.7, -6.5), (197.7, -1.9), 2.3, ASCIUTTA, MOLO, FOGNA)
    for k in range(6):
        A.trave("grata dello scolo", "ferro", (193, MOLO + .05, -7.3 + .6 * k), (194.3, MOLO + .05, -7.3 + .6 * k), .06, Z)


def cortile_d_armi(y):
    """Dove si allenano le guardie della dogana: devono fermare chi non paga, a terra e a bordo. Cerchio di sabbia per i duelli, bersagli di
    paglia lungo la rupe, una murata finta per provare l'abbordaggio, tettoia con le armi di legno e l'acqua. L'angolo di ponente e' aperto
    sulla strada: chi passa guarda, e chi va alla scala alta non deve girarci attorno."""
    blocco("muro del cortile d'armi", "muro", 178, y, -51, 178.4, y + 1.5, -43)
    for x0, x1 in ((186, 189.2), (193.8, 199.6)):  # in mezzo il varco davanti al corpo di guardia
        blocco("muro del cortile d'armi", "muro", x0, y, -56.6, x1, y + 1.5, -56.2)
    x, z, r = CERCHIO
    A.prisma("sabbia del cerchio", "sabbia", [(x + r * math.cos(math.pi * k / 12), z + r * math.sin(math.pi * k / 12)) for k in range(24)], y - .1, y + .03, Z)
    # tettoia contro il muro di ponente, aperta verso il cerchio
    for q in (-50.6, -43.6):
        A.trave("palo della tettoia d'armi", "legno", (180.7, y, q), (180.7, y + 2.7, q), .2, Z)
        ingombri.append((Point(180.7, q).buffer(.14), y, lambda _x, _z: y + 2.7, "palo della tettoia d'armi"))
    falda("tettoia d'armi", "tetto", (181.1, y + 2.6, -51), (181.1, y + 2.6, -43.2), (178, y + 3.5, -43.2), (178, y + 3.5, -51), .14)
    blocco("rastrelliera", "legno", 178.4, y + .5, -48.6, 178.7, y + .65, -45.6)
    for k in range(6):  # spade e scudi di legno: pesano il doppio di quelli veri, come nei trattati
        A.trave("spada di legno", "legno", (178.85, y, -48.3 + .5 * k), (178.62, y + 1.25, -48.3 + .5 * k), .07, Z)
    blocco("panca delle guardie", "legno", 178.4, y, -50.6, 178.9, y + .45, -48.9)
    A.tronco("botte d'acqua", "legno", 179, -44.4, .4, .4, y, y + .95, Z, 10)
    ingombri.append((Point(179, -44.4).buffer(.4), y, lambda _x, _z: y + .95, "botte d'acqua"))
    # murata finta: la cassa si scavalca, il ponte si prende con salto e appiglio
    blocco("cassa d'abbordaggio", "legno", 193.3, y, -45.4, 194.7, y + 1.05, -43)
    blocco("murata d'abbordaggio", "legno", 194.7, y, -46.6, 199.6, y + 2.9, -42.2)
    A.trave("albero finto", "legno", (198.6, y + 2.9, -44.4), (198.6, y + 6.4, -44.4), .26, Z)
    ingombri.append((Point(198.6, -44.4).buffer(.2), y, lambda _x, _z: y + 6.4, "albero finto"))


def casa_della_marea(y):
    """Chi la abita dice a barche, salinai e carrettieri quando il guado e' aperto. Un pozzo scende nella grotta che da' fiato alle canne:
    il galleggiante sale con il mare e la sua fune porta un segno lungo una tavola. Da fuori lo stesso avviso lo da' un cesto sull'albero."""
    gx, gz = 143, -82.6
    def arredo():
        A.scatola("assito della marea", "legno", 138.5, y - .1, -84, 147.5, y + .03, -76.5, Z)
        for x0, z0, x1, z1 in ((gx - 1, gz - 1, gx + 1, gz - .75), (gx - 1, gz + .75, gx + 1, gz + 1), (gx - 1, gz - .75, gx - .75, gz + .75), (gx + .75, gz - .75, gx + 1, gz + .75)):
            blocco("pozzo della marea", "muro", x0, y, z0, x1, y + .9, z1)
        buio("fondo del pozzo", gx - .75, y + .04, gz - .75, gx + .75, y + .08, gz + .75)
        blocco("tavola della marea", "legno", gx - .55, y + .9, gz - 1.1, gx + .55, y + 4.6, gz - .95)
        A.trave("carrucola del pozzo", "legno", (gx - .3, y + 4.5, gz - 1.1), (gx - .3, y + 4.5, gz + .1), .14, Z)
        for quota, mat, largo in ((BASSA, "buio", .35), (FOGNA + 1.2, "ferro", .5), (CHIUSO, "vela", .9), (MAREA["middle"] + MAREA["moon"], "buio", .35), (ALTA_VIVA, "buio", .35)):
            q = y + SEGNO + quota
            A.scatola("tacca della marea", mat, gx - largo / 2, q - .03, gz - .95, gx + largo / 2, q + .03, gz - .9, Z)
        blocco("tavolo delle maree", "legno", 139.1, y, -83.6, 140.2, y + .8, -81.4)
        blocco("cassettiera dei registri", "legno", 145.3, y, -84, 146.9, y + 1.3, -83.4)
        blocco("camino della marea", "muro", 142, y, -77, 144, y + 1.6, -76.5)
        blocco("camino della marea", "muro", 142.4, y + 1.6, -77, 143.6, y + 10.4, -76.5)
        blocco("letto del custode", "legno", 139.1, y, -78.6, 141.2, y + .5, -76.6)
    bottega("Tide house", 138.5, -84.5, 147.5, -76, y, 6.4, {"e": [(-81.3, -79, 2.5)], "w": [(-81.3, -79, 2.5)]}, "muro", "z", 3.4, None, arredo)
    # canne della marea: l'aria spinta dal mare esce qui, sul bordo che guarda il guado
    blocco("cassa d'aria delle canne", "muro", 132.5, y, -70, 137.4, y + .7, -69)
    for i in range(7):
        A.trave("canne della marea", "vaso", (132.8 + .72 * i, y + .7, -69.5), (132.8 + .72 * i, y + 2.6 + .55 * i, -69.5), .42, Z)
    x, z = ALBERO
    A.trave("albero del segnale", "legno", (x, y, z), (x, y + CIMA + .8, z), .3, Z)
    A.trave("albero del segnale, braccio", "legno", (x - 1.3, y + CIMA + .6, z), (x + .3, y + CIMA + .6, z), .18, Z)
    blocco("piede dell'albero", "muro", x - .5, y, z - .5, x + .5, y + .5, z + .5)


def porta_alta(y):
    """Via asciutta verso mulino e locanda. Il muro chiude la cresta fin sul vuoto, quindi la prima volta si passa solo da dentro; chi arriva
    dalla brughiera e la trova sbarrata scende dalla scala dei giganti. Dentro, una corte da cui si vede tutta la cittadina fino al mare."""
    x, zc, largo = VARCO
    a, b, s, alto = zc - largo / 2, zc + largo / 2, .35, y + MURO_ALTO
    for x0, z0, x1, z1 in ((x - s, -105.8, x + s, a), (x - s, b, x + s, -87.3), (x - s, -105.8, 158.4, -105.1), (157.7, -105.8, 158.4, -99.2), (157.7, -99.9, 171.4, -99.2), (170.7, -99.9, 171.4, -87.3)):
        blocco("muro della porta alta", "muro", x0, y - 1, z0, x1, alto, z1)
    lastrico = [(x - 2.4, a), (x + s, a), (x + s, -105.1), (151.5, -105.1), (151.5, -98.8), (147.5, -98.8), (147.5, -93.8), (145.6, -93.8), (145.6, -88.6), (x + s, -88.6), (x + s, b), (x - 2.4, b)]
    A.prisma("lastrico della corte", "piano", lastrico, y - .1, y + .03, Z)  # un pezzo solo: fra pezzi accostati la curva apre una fessura
    primo = len(A.pezzi)
    for z0, z1 in ((a - 1.1, a), (b, b + 1.1)):
        blocco("porta alta", "muro", x - .7, y - .5, z0, x + .7, y + 5, z1)
    A.scatola("porta alta", "muro", x - .7, y + 3.9, a, x + .7, y + 5, b, Z)
    rigido(primo, x, zc, 0)
    casa("Gatehouse", 152, -104.7, 157.2, -100.2, y, 3, 0, "x", "muro", 1.9)
    blocco("panca della porta", "legno", 147.4, y, -105.1, 150.4, y + .45, -104.6)
    A.tronco("braciere della porta", "ferro", 141.8, -104.3, .38, .3, y, y + .8, Z, 8)
    ingombri.append((Point(141.8, -104.3).buffer(.38), y, lambda _x, _z: y + .8, "braciere"))
    A.muretto("muretto della cresta", [(151.6, -99), (157.7, -99)], -.2, .2, 30, y, Z)
    lume(141.6, -99.8, y)


def schermi_dei_livelli():
    """I terrapieni nascondono le case dei livelli sotto: piu' piccoli del vero di quaranta centimetri."""
    for x0, z0, x1, z1, y in ((137.4, -41.6, 151.1, -8.4, MERCATO), (159.9, -41.6, 183.8, -8.4, MERCATO), (183.8, -41.6, 199.6, -21, MERCATO), (137.4, -65.6, 157.1, -42.4, MEZZO), (162.9, -65.6, 199.6, -42.4, MEZZO), (131.4, -87.6, 180.8, -66.4, ALTA), (186.6, -87.6, 199.6, -66.4, ALTA)):
        schermo([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], 0, y - .4)


def costole():
    """Il mercato coperto: costole di una bestia di mare antica, piantate in zoccoli di pietra, con tetto di assi e vela."""
    y, z0, z1 = MERCATO, -36.9, -23.9
    primo, prima = len(A.pezzi), []
    m = (z0 + z1) / 2
    for i in range(9):
        x = 153 + 2.9 * i
        alto = 8.6 - .28 * (i - 3.4) ** 2 * .55
        passi = [(x, y + alto * math.sin(t), m + (z1 - z0) / 2 * math.copysign(abs(math.cos(t)) ** .75, math.cos(t))) for t in [math.pi * k / 12 for k in range(13)]]
        for a, b in zip(passi, passi[1:]):
            A.trave("costola", "osso", a, b, .46, Z, .34)
        for z in (z0, z1):
            blocco("zoccolo della costola", "muro", x - .5, y, z - .5, x + .5, y + .8, z + .5)
        if i:
            tetto = [k for k in range(3, 10)]
            for a, b in zip(tetto, tetto[1:]):
                p, q = passi[a], passi[b]
                o, n = prima[a], prima[b]
                v = [(o[0], o[1] + .3, o[2]), (p[0], p[1] + .3, p[2]), (q[0], q[1] + .3, q[2]), (n[0], n[1] + .3, n[2])]
                v += [(c[0], c[1] + .12, c[2]) for c in v]
                A.pezzi.append({"nome": "tetto del mercato", "materiale": "vela" if i in (3, 6) else "tetto", "zona": Z, "v": v, "f": [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]]})
        prima = passi
    for x in (157.35, 163.15, 168.95):
        for z in (-34, -26.8):
            blocco("banco di pietra", "piano", x - 1.3, y, z - .5, x + 1.3, y + .9, z + .5)
    rigido(primo, 164.6, -30.4)


def banco(x, z, y, lungo_x):
    primo = len(A.pezzi)
    a, b = (1.5, .55) if lungo_x else (.55, 1.5)
    blocco("banco del mercato", "legno", x - a, y, z - b, x + a, y + .9, z + b)
    for sx in (-1, 1):
        for sz in (-1, 1):
            A.trave("palo del banco", "legno", (x + sx * a, y, z + sz * b), (x + sx * a, y + 2.4, z + sz * b), .1, Z)
    A.scatola("tenda del banco", "vela", x - a - .4, y + 2.4, z - b - .4, x + a + .4, y + 2.5, z + b + .4, Z)
    rigido(primo, x, z)


def barca(x, z, g):
    def gira(a, b):
        return x + a * math.cos(g) - b * math.sin(g), z + a * math.sin(g) + b * math.cos(g)
    c = [gira(a, b) for a, b in ((-3, -.8), (1.6, -.95), (3.3, 0), (1.6, .95), (-3, .8))]
    A.prisma("barca a remi", "legno", c, -.5, .55, Z)


PERCORSI = {
    "Arrivo dal ponte: saline, molo, piazza": [(106, 1.2, -6), (110, 1.2, -6), (123, 4.7, -6), (131, 3.5, -6), (135, 3.5, -4.5), (139.5, 3.5, 4), (152, 3.5, 5), (155.5, 3.5, 1), (155.5, 3.5, -7.9), (155.5, 6, -12.9), (155.5, 6, -17)],
    "Guado e scala del torrente": [(116, 1.2, -38), (120.3, 1.2, -39.4), (120.3, -1.1, -33), (127, -1.1, -34.8), (129.3, -1.1, -34.8), (129.3, 5.58, -19.7), (134, 5.5, -19.5)],
    "Salita: piazza, scala lunga, scala alta, porta": [(155.5, 6, -17), (149.2, 6, -22), (149.2, 6, -38.6), (160, 6, -39.4), (160, 13, -55.2), (183.7, 13, -57), (183.7, 21, -80.8), (183.7, 21, -83), (153.8, 21, -84.5), (148.8, 21, -87), (148.8, 21, -90.6), (167.2, 27.5, -90.6), (167.2, 27.5, -96), (149.8, 34, -96), (145.6, 34, -96)],
    "Cresta: porta alta, brughiera, mulino": [(145.6, 34, -96), (140.3, 34, -96), (134, 34, -96), (104, 34, -86), (99.5, 34, -79.6), (94.5, 34, -79.6), (90, 34, -76)],
    "Via dei carri": [(134, 3.5, -4), (134, 3.5, -9.6), (134, 6, -22), (134, 6, -26), (134, 13, -60), (137, 13, -57.5), (140, 13, -55), (157, 13, -55)],
    "Piazza verso forgia, bottai, affumicatoio": [(148.4, 6, -32), (149.2, 6, -24), (155.5, 6, -17), (181.5, 6, -18), (181, 6, -34)],
    "Mercato: sotto le costole": [(155.5, 6, -17), (149.6, 6, -23), (149.6, 6, -30.4), (179.4, 6, -30.4), (179.4, 6, -18), (166, 6, -16)],
    "Giro del carretto": [(123, 4.7, -6), (131, 3.5, -6), (134, 3.5, -9.6), (134, 6, -22), (135, 6, -23.6), (141, 6, -22.6), (155.5, 6, -17), (180, 6, -17)],
    "Cortile d'armi": [(174.5, 13, -56.4), (180.5, 13, -54), (184, 13, -49.6), (187.6, 13, -45), (191.2, 13, -49), (195, 13, -49.4), (191.5, 13, -54), (191.5, 13, -58.1), (184, 13, -58.1), (174.5, 13, -56.4)],
    "Casa della marea": [(157, 21, -83), (150.4, 21, -80.6), (147, 21, -80.1), (141, 21, -79.8), (138.6, 21, -80.1), (135.4, 21, -79.6), (135.6, 21, -76), (137, 21, -72.4), (143, 21, -72.4), (150, 21, -73.4), (150, 21, -80.6), (157, 21, -83)],
    "Giro della terrazza alta": [(157, 21, -83), (150, 21, -80), (150, 21, -70.5), (151.6, 21, -68), (163, 21, -68), (174.6, 21, -68), (177.5, 21, -70), (177.5, 21, -81), (170, 21, -83), (157, 21, -83)],
    "Porta alta: dalla rampa alla brughiera": [(167.2, 27.5, -96), (149.8, 34, -96), (145.6, 34, -96), (140.3, 34, -96), (132, 34, -96)],
    "Corte della porta e belvedere": [(145.6, 34, -96), (146, 34, -101.6), (150.4, 34, -102.4), (145, 34, -99), (143.4, 34, -95), (143.4, 34, -89.6)],
    "Giro delle botteghe": [(155.5, 6, -17), (149.6, 6, -24), (149.6, 6, -31.4), (144, 6, -31.6), (144, 6, -36.2), (149.4, 6, -36.8), (150, 6, -39.6), (178.5, 6, -39.2), (184.6, 6, -35.25), (188.2, 6, -35.25), (196.3, 6, -35.25), (198.4, 6, -35), (198.4, 6, -29.7), (185, 6, -29.5), (183.6, 6, -25), (187.2, 6, -25), (191.4, 6, -24.6), (194.6, 6, -23.6), (195.2, 6, -19), (194.6, 6, -12.8), (192, 6, -13.6), (191.8, 6, -19), (184, 6, -19.4), (181.5, 6, -17)],
    "Vicolo del fumo": [(181.4, 6, -34), (182, 6, -40.4), (190, 6, -40.5), (198.2, 6, -40.3), (198.3, 6, -36), (198.4, 6, -29.7)],
    "Erborista e lavatoio": [(160, 6, -39.4), (160, 13, -55.2), (157, 13, -56.4), (145, 13, -56.6), (138, 13, -57.4), (134.6, 13, -59.4), (134.6, 13, -63), (135.4, 13, -59), (142.6, 13, -56.9), (156, 13, -56), (163.5, 13, -58.6), (168.4, 13, -59.2), (171, 13, -57), (174.5, 13, -56.4)],
    "Dogana: casa, cortile, cancello": [(168, 3.5, 7.6), (179.9, 3.5, 6), (179.9, 3.5, 3), (179.9, 3.5, -.6), (182.8, 3.5, -1.2), (183.4, 3.5, -3.2), (188.6, 3.5, -3.4), (191.8, 3.5, -3), (193, 3.5, -.8), (197.6, 3.5, -.7), (193, 3.5, -.8), (190, 3.5, -.6), (189.8, 3.5, 2.4), (189.6, 3.5, 6.4), (178, 3.5, 7.6)],
    "Fogna dei contrabbandieri": [(160, 3.5, 10), (160, 3.5, 13.4), (160, FOGNA, 23.2), (166.9, FOGNA, 22.6), (168.8, FOGNA, 16), (180, FOGNA, 14.8), (191, FOGNA, 13.8), (194.9, FOGNA, 12.4), (195.4, FOGNA, 9.3), (194.4, FOGNA, 2), (193.6, FOGNA, -5), (190.2, FOGNA, -8.6), (190.3, FOGNA, -10.3), (195.6, ASCIUTTA, -10.3), (197.2, ASCIUTTA, -8.8), (197.7, ASCIUTTA, -6.9), (197.7, MOLO, -1.4), (193, MOLO, -.7), (189.8, 3.5, 0), (189.8, 3.5, 2.4), (189.6, 3.5, 6.4)],
    "Grotta sotto il mercato": [(197.7, MOLO, -1.2), (197.7, ASCIUTTA, -6.9), (197, ASCIUTTA, -8.6), (196.4, ASCIUTTA, -13.7), (195.2, ASCIUTTA, -13.9), (196.4, ASCIUTTA, -13.2), (196.4, ASCIUTTA, -10.3), (190.3, FOGNA, -10.3), (189.8, FOGNA, -8.8), (190.9, FOGNA, -6), (193.2, FOGNA, 0)],
}


# Con salto e scavalco, e che cosa deve riuscire: tappe come in ampliamento.py; "salta" se ci si arriva con un salto dal bordo
PROVE = {
    "Mercato: scavalca il banco di pietra": [(157.35, 6, -24), (157.35, 6, -29.4)],
    "Mercato: capriola dal pozzo alla piazza": [(149, 6, -17.5), (154, 6, -17.5)],
    "Bottai: scavalca le doghe pronte": [(188.8, 6, -13), (188.8, 6, -19.3)],
    "Dogana: dal mercato giu' nel cortile": [(192.4, 6, -11.4), (192.3, 3.5, -5.4)],
    "Dogana: dal cortile su al mercato": [(191.2, 3.5, -4), (191.2, 6, -9)],
    "Grotta: dal pontile al ripiano nascosto": [(197.2, ASCIUTTA, -13.9), (190.9, round(MAREA["middle"] + MAREA["moon"] + .1, 2), -13.9, "salta"), (187.4, NASCOSTO, -13.9)],
    "Cortile d'armi: l'abbordaggio": [(190.6, 13, -44.2), (194, 14.05, -44.2), (196.4, 15.9, -44.2)],
    "Molo: dai gradini del pesce alla piazza": [(160, 3.5, 12.4), (157.5, 3.5, 5), (155.5, 3.5, -1), (155.5, 6, -13.6)],
}
LUOGHI = {  # punto e verso che guarda (dx, dz)
    "Ponte del torrente": ((112, 1.66, -6), (1, 0)), "Guado": ((116, 1.2, -38), (1, .5)), "Molo dei pescatori": ((149, MOLO, 4.6), (1, .1)),
    "Piazza del mercato": ((151.5, MERCATO, -16), (.7, -.7)), "Forgia": ((147.6, MERCATO, -30.6), (-1, -.35)), "Affumicatoio": ((181.6, MERCATO, -33.6), (1, -.15)), "Bottai": ((191.5, MERCATO, -14), (.1, -1)),
    "Erborista": ((138.6, MEZZO, -56.4), (.35, -1)), "Lavatoio": ((160.4, MEZZO, -57.2), (.5, -1)), "Costole": ((154.4, MERCATO, -30.4), (1, 0)), "Dogana": ((180, MOLO, 7.2), (0, -1)), "Cortile della dogana": ((189.8, MOLO, -.4), (.5, -1)), "Bocca della fogna": ((188.5, FOGNA, 14.4), (1, -.3)), "Grotta": ((196.6, ASCIUTTA, -9.4), (-.9, -.6)), "Scala dei giganti": ((113.5, SALE, -40.4), (0, -1)), "Terrazza alta": ((174, ALTA, -85), (-.4, 1)), "Cortile d'armi": ((181.6, MEZZO, -54.2), (1, .6)), "Casa della marea": ((145.9, ALTA, -79.6), (-1, -.9)), "Canne della marea": ((136, ALTA, -77.4), (-.35, 1)), "Porta alta": ((143.4, CRESTA, -91), (.12, 1)), "Porta alta, da fuori": ((134, CRESTA, -96), (1, 0)),
}
# Dove si misura la larghezza: nome, regola, punto e direzione di chi cammina. La verifica anche il gioco
MISURE = [
    ("ponte", "via", (120, 3.9, -6), (1, 0)), ("sbocco del ponte", "via", (136, MOLO, 3), (0, 1)), ("molo davanti alle botteghe", "piazza", (146, MOLO, 6), (1, 0)), ("molo davanti alla dogana", "via", (180, MOLO, 7), (1, 0)),
    ("gradini della piazza", "via", (155.5, MOLO, -4), (0, 1)), ("via dei carri, bassa", "via", (134, 4.8, -16), (0, 1)), ("via dei carri, alta", "via", (134, 9.5, -42), (0, 1)),
    ("piazza, in largo", "piazza", (162, MERCATO, -17), (1, 0)), ("piazza, in lungo", "piazza", (165, MERCATO, -17), (0, 1)), ("corsia delle costole", "corsia", (163.15, MERCATO, -30.4), (1, 0)), ("fra forgia e costole", "via", (149.2, MERCATO, -32), (0, 1)),
    ("fra costole e affumicatoio", "via", (180, MERCATO, -34), (0, 1)), ("scala lunga", "scala", (160, 9.5, -48), (0, 1)), ("strada di mezzo", "via", (152, MEZZO, -55), (1, 0)), ("scala alta", "scala", (183.7, 17, -73), (0, 1)),
    ("strada alta", "via", (157, ALTA, -83), (1, 0)), ("rampa della porta", "porta", (158, 24.3, -90.6), (1, 0)), ("porta alta", "porta", (140.3, CRESTA, -96), (1, 0)), ("corte della porta", "piazza", (144, CRESTA, -97), (1, 0)), ("belvedere della porta", "corsia", (143.4, CRESTA, -90.6), (0, 1)),
    ("cerchio d'armi, in lungo", "piazza", (187.6, MEZZO, -49.6), (0, 1)), ("cerchio d'armi, in largo", "piazza", (187.6, MEZZO, -49.6), (1, 0)), ("entrata del cortile d'armi", "via", (182, MEZZO, -53.5), (.8, .6)), ("varco del corpo di guardia", "porta", (191.5, MEZZO, -56.4), (0, 1)),
    ("strada davanti al corpo di guardia", "vicolo", (194, MEZZO, -58.1), (1, 0)), ("casa della marea, stanza", "bottega", (143.2, ALTA, -79.4), (1, 0)), ("canne della marea", "bottega", (135.4, ALTA, -76.4), (0, 1)), ("fra casa della marea e case", "bottega", (150, ALTA, -73), (0, 1)), ("dietro le case alte", "vicolo", (157, ALTA, -68), (1, 0)), ("frutteto", "vicolo", (177.5, ALTA, -79), (0, 1)), ("scala del guado", "vicolo", (129.3, 2.2, -26), (0, 1)),
    ("vicolo fra le case", "vicolo", (148.2, MEZZO, -47), (0, 1)), ("vicolo dei bottai", "vicolo", (191, MERCATO, -29.8), (1, 0)), ("forgia, fra fuoco e piazza", "bottega", (144, MERCATO, -33.6), (1, 0)), ("davanti alla forgia", "via", (149.4, MERCATO, -37.4), (0, 1)),
    ("affumicatoio, corsia fra i fuochi", "vicolo", (192.2, MERCATO, -35.25), (1, 0)), ("vicolo del fumo", "vicolo", (191, MERCATO, -40.5), (1, 0)), ("sotto la rupe", "vicolo", (198.2, MERCATO, -37.5), (0, 1)),
    ("bottega dei bottai", "bottega", (191.4, MERCATO, -24.2), (1, 0)), ("cortile dei bottai", "via", (193.5, MERCATO, -15.6), (0, 1)), ("davanti all'erborista", "via", (142.6, MEZZO, -56), (1, 0)), ("orto dell'erborista", "vicolo", (134.6, MEZZO, -62.5), (0, 1)),
    ("cancello della dogana", "porta", (189.75, MOLO, 1.2), (0, 1)), ("cortile della dogana", "via", (190, MOLO, -1.2), (0, 1)), ("dogana, sala del pubblico", "bottega", (182, MOLO, -.4), (1, 0)), ("dogana, dietro le merci", "vicolo", (196, MOLO, -.7), (1, 0)),
    ("piede del molo", "vicolo", (182, FOGNA, 14.6), (1, 0)), ("galleria della fogna", "porta", (194.6, FOGNA, 6), (0, 1)), ("inferriata della bocca", "vicolo", (195.4, FOGNA, 9.3), (0, 1)), ("sala dello scolo", "via", (193, FOGNA, -1), (0, 1)), ("grotta, fondo", "via", (190, FOGNA, -9.2), (0, 1)), ("banchina della grotta", "vicolo", (197, ASCIUTTA, -9), (0, 1)), ("gradini della banchina", "vicolo", (193.2, 0, -10.3), (1, 0)),
    ("scala dello scolo", "vicolo", (197.7, 2.2, -4.2), (0, 1)), ("davanti al lavatoio", "via", (165.5, MEZZO, -58), (1, 0)),
]
# Sagome di gente e un carretto, solo per la scala nei video (town_tour.gd, folk=1): mai nel gioco.
# Chi sta fermo ha un punto e dove guarda; chi cammina va e torna fra due punti o piu'
SAGOME = {
    "fermi": [
        ((141.4, 6, -11.3), (0, 1)), ((146, 6, -11.2), (.1, 1)), ((147.2, 6, -11.5), (-.2, 1)), ((163, 6, -11.2), (0, 1)), ((164.1, 6, -11.3), (-.1, 1)), ((168.7, 6, -11.2), (0, 1)), ((173, 6, -11.3), (.1, 1)), ((174.2, 6, -12), (-.3, 1)), ((178.8, 6, -11.2), (0, 1)),
        ((141, 6, -8.6), (0, -1)), ((146.5, 6, -8.6), (0, -1)), ((163.5, 6, -8.6), (0, -1)), ((168.5, 6, -8.6), (0, -1)), ((173.5, 6, -8.6), (0, -1)), ((178.5, 6, -8.6), (0, -1)),
        ((157, 6, -32.9), (0, -1)), ((158.2, 6, -32.8), (-.2, -1)), ((163.4, 6, -32.9), (0, -1)), ((169.4, 6, -32.8), (.1, -1)), ((156.9, 6, -28), (0, 1)), ((162.6, 6, -28), (0, 1)), ((163.9, 6, -27.9), (-.2, 1)), ((168.8, 6, -28), (0, 1)),
        ((157.3, 6, -35), (0, 1)), ((163.2, 6, -35), (0, 1)), ((169, 6, -35), (0, 1)), ((163.2, 6, -25.7), (0, -1)), ((169, 6, -25.7), (0, -1)),
        # botteghe (passo 2): fabbro, garzone e cliente; chi sala, chi guarda i fuochi; due bottai e chi compra; erborista; lavandaie
        ((143.1, 6, -33.6), (-1, -.5)), ((141.2, 6, -36.8), (-1, .2)), ((147.4, 6, -34.6), (-1, .1)), ((146.5, 6, -29.4), (-1, 0)), ((186.2, 6, -37.3), (0, -1)), ((186.5, 6, -33.4), (0, 1)), ((194.4, 6, -36.9), (0, -1)),
        ((190, 6, -25.8), (0, -1)), ((189.6, 6, -21.9), (0, -1)), ((195.4, 6, -24.5), (0, -1)), ((196.3, 6, -15.6), (1, 0)), ((191, 6, -9.9), (-1, 0)), ((142.4, 13, -58.1), (0, -1)), ((143.5, 13, -58), (-.2, -1)), ((136.3, 13, -63.4), (1, -.2)), ((133.6, 13, -61.4), (-1, 0)),
        ((160.6, 13, -61.8), (0, -1)), ((162.2, 13, -61.9), (.1, -1)), ((164.6, 13, -61.8), (0, -1)), ((166.4, 13, -61.9), (-.1, -1)), ((166.9, 13, -58), (1, .2)), ((168, 13, -57.8), (-1, -.2)),
        ((171.2, 6, -20.4), (1, .3)), ((172.3, 6, -20), (-1, -.3)), ((147.6, 6, -18.6), (-1, .6)), ((147, 6, -33.4), (-1, 0)),
        ((144, 3.5, 1.6), (0, -1)), ((147, 3.5, 11.6), (0, 1)), ((148.1, 3.5, 11.9), (-.3, 1)), ((168, 3.5, 7.4), (.6, -1)), ((166.9, 3.5, 7), (1, -.6)), ((163, 3.5, 1.4), (0, -1)), ((172.8, 3.5, 5.6), (-1, -.3)), ((170.4, 3.5, 6.4), (.5, -1)),
        # passo 4: due in guardia nel cerchio, una al bersaglio, due sotto la tettoia, una di ronda; il custode al pozzo; due alla porta
        ((186.2, 13, -49.8), (1, 0)), ((189.2, 13, -49.5), (-1, 0)), ((196, 13, -53.4), (1, 0)), ((179.6, 13, -46.8), (-1, 0)), ((179.3, 13, -49.8), (1, 0)), ((143.4, 21, -80.9), (0, -1)), ((147.6, 34, -103.9), (0, 1)), ((142, 34, -92.4), (.2, 1)),
        # dogana (passo 3): doganiere al banco, chi paga, chi aspetta; una guardia nel cortile e una al cancello
        ((177.6, 3.5, -4), (0, 1)), ((178, 3.5, -2.1), (0, -1)), ((176.4, 3.5, -1), (1, -.5)), ((187.4, 3.5, -5.2), (1, .4)), ((192.6, 3.5, 3.6), (-.3, 1)),
    ],
    "vanno": [
        [(112, 1.8, -4.4), (123, 4.7, -4.3), (131, 3.5, -4.3), (136, 3.5, -2)], [(135, 3.5, -7.6), (123, 4.7, -7.8), (112, 1.8, -7.8)], [(138, 3.5, 7.6), (170, 3.5, 9)], [(168, 3.5, 3.4), (142, 3.5, 6.6)],
        [(153.2, 3.5, 1), (153.2, 3.5, -7.9), (153.2, 6, -12.9), (152.6, 6, -20)], [(158, 6, -18), (158, 6, -12.9), (158, 3.5, -7.9), (158, 3.5, 2)],
        [(154.6, 6, -31.6), (176.6, 6, -31.6)], [(176, 6, -29.4), (155, 6, -29.4)], [(151, 6, -14.2), (182, 6, -14)], [(180.8, 6, -19.6), (159, 6, -19.4)], [(147.9, 6, -25), (147.9, 6, -39)], [(181.8, 6, -37), (181.8, 6, -16.5)],
        [(184, 6, -21), (186, 6, -18.8), (196, 6, -19.2), (195.4, 6, -11)], [(182.6, 6, -29.9), (197, 6, -30)], [(138, 13, -55.6), (157, 13, -55.4), (176, 13, -57.4)], [(174, 13, -58), (160, 13, -58), (139.6, 13, -56.2)],
        [(132.6, 4, -12), (132.6, 6, -22), (132.6, 6, -26), (132.6, 12.5, -56)],
    ],
    "carretto": [(135.3, 3.5, -2), (135.3, 3.5, -9.9), (135.3, 6, -22), (136.6, 6, -23.4), (145, 6, -21.9), (178, 6, -21.9)],
}
TOGLIE = [["muretto del ciglio", 96.5, -79.5], ["ferma al parapetto", 96.5, -79.5]]  # pezzi delle altre zone che lasciano il passo


def raccordi():
    """Pezzi che stanno sempre nella scena: il varco fra ciglio e cresta."""
    for a, b in ((-71, -78.2), (-81, -88)):
        A.muretto("muretto del ciglio", [(96.5, a), (96.5, b)], -.25, .25, CRESTA - 1, CRESTA, "raccordi")


# Cio' che si vede da molo vecchio, saline e brughiera: le masse. Il resto arriva con la versione intera
LONTANO = ("molo della cittadina", "piazza del mercato", "terrazza", "cresta", "rupe di chiusura", "via dei carri", "ponte del torrente", "pila del ponte", "riva del torrente", "colonna di basalto", "cascata",
           "costola", "tetto del mercato", "canale di legno", "acqua che cade", "porta alta", "muro della porta", "muro del cortile", "canne della marea", "cassa d'aria", "albero del segnale", "letto", "volta", "fondo della fogna", "piede del molo", "muro fra scolo")


SEMPRE = ("cresta", "rupe di chiusura")  # l'orizzonte: si vede dal porto di oggi, resta disegnato sempre


def lontano(nome):
    return nome.startswith(LONTANO) or any(nome in (c["nome"], c["nome"] + " tetto", c["nome"] + " camino") for c in case)


def sotto(p, x, z):
    a, b, c, d = p.bounds
    return a <= x <= c and b <= z <= d and p.covers(Point(x, z))


def scendi(x, z, y):
    """Il piano piu' alto che sta sotto i piedi, con un passo di 40 cm."""
    return max((f(x, z) for p, _b, f, _n in ingombri if sotto(p, x, z) and f(x, z) <= y + .4), default=-99)


def controlla():
    esito = {}
    for n, p in PERCORSI.items():
        y, lungo, guai, stretto = p[0][1], 0, [], (9, "")
        for a, b in zip(p, p[1:]):
            d = math.dist((a[0], a[2]), (b[0], b[2]))
            lungo += math.dist(a, b)
            for k in range(int(d / .25) + 1):
                t = k * .25 / d if d else 0
                x, z = a[0] + (b[0] - a[0]) * t, a[2] + (b[2] - a[2]) * t
                if x < 110 and n.startswith("Arrivo") or n.startswith("Cresta") and x < 98.5:
                    continue  # terreno di ampliamento.py
                giu = scendi(x, z, y)
                if giu < y - .6:
                    guai.append(("vuoto", round(x, 1), round(z, 1), round(y - giu, 1)))
                y = giu if giu > y - .6 else y
                vicini = [(q.distance(Point(x, z)), m) for q, base, f, m in ingombri if f(*(q.centroid.coords[0])) > y + .45 and base < y + 1.8 and (not q.covers(Point(x, z)) or f(x, z) > y + .45) and not callable_salita(m)]
                v = min(vicini, default=(9, ""))
                if v[0] < .4:
                    guai.append(("urta", v[1], round(x, 1), round(z, 1)))
                stretto = min(stretto, (v[0], v[1], round(x, 1), round(z, 1)))
        if abs(y - p[-1][1]) > .3:
            guai.append(("quota d'arrivo", round(y, 2), p[-1][1]))
        esito[n] = {"metri": round(lungo), "secondi": round(lungo / CORSA), "largo": round(2 * stretto[0], 1), "dove": stretto[1:], "guai": guai[:4]}
    return esito


def larghezze():
    """Larghezza libera in ogni punto di MISURE: a destra e a sinistra finche' un corpo passa, cioe' fino a un muro, un banco o un vuoto."""
    out = []
    for nome, regola, (x, y, z), (dx, dz) in MISURE:
        y, lati = scendi(x, z, y + .3), []
        for ux, uz in ((-dz, dx), (dz, -dx)):
            d, suolo = 0, y
            while d < 20:
                px, pz = x + ux * (d + .05), z + uz * (d + .05)
                giu = scendi(px, pz, suolo)
                if giu < suolo - .6 or any(sotto(p, px, pz) and b < suolo + 1.8 and f(px, pz) > suolo + .45 for p, b, f, _n in ingombri):
                    break
                d, suolo = d + .05, giu
            lati.append(math.dist(piega(x, z), piega(x + ux * d, z + uz * d)))  # nel gioco la curva stringe o allarga
        out.append({"nome": nome, "regola": regola, "minimo": LARGHEZZE[regola], "largo": round(sum(lati), 1)})
    return out


def callable_salita(nome):
    return nome in ("via dei carri, svolta", "via dei carri", "via dei carri, bassa", "ponte", "scala lunga", "scala alta", "scala dello scolo", "gradini della banchina", "scala del guado", "gradini della piazza", "gradini del pesce", "rampa della porta")


def strettoie():
    """Passaggi fra le case sotto 1,2 m."""
    out = []
    for i, a in enumerate(case):
        for b in case[i + 1:]:
            d = a["poligono"].distance(b["poligono"])
            if d < 1.2:
                out.append((a["nome"], b["nome"], round(d, 2)))
    return out


def superfici():
    tutte = {"molo": Polygon(MOLO_BORDO), "mercato": box(137, -42, 200, -8), "mezzo": box(131, -66, 200, -42), "alta": box(131, -88, 200, -66)}
    return {n: round(p.area - sum(p.intersection(c["poligono"]).area for c in case)) for n, p in tutte.items()}


def costruisci():
    torrente()
    suoli()
    via, peggio = scala_dei_giganti()
    edifici()
    schermi_dei_livelli()
    return via, peggio


VISTE = {  # occhio, bersaglio, obiettivo, sagoma di 1,75 m
    "alto": ((232, 88, 92), (152, 6, -42), 32, None),
    "mare": ((150, 7, 62), (158, 12, -40), 26, None),
    "ponte": ((104, 4.4, 1.5), (140, 7, -18), 24, (109.3, 1.2, -5.2)),
    "piazza": ((150.2, 8.6, -12), (168, 8, -29), 20, (153.6, 6, -17)),
    "costole": ((150.3, 8, -30.4), (172, 9.5, -30.4), 20, (154.5, 6, -30.4)),
    "mezzo": ((149, 16.2, -58.6), (186, 12.5, -61), 19, (154.5, 13, -60.4)),
    "giganti": ((127, 9, -31), (112, 15, -62), 20, (113.2, 1.2, -41)),
    "dogana": ((184, 13, 22), (187, 3, -14), 24, None),
    "cresta": ((152, 41, -104), (150, 8, -30), 20, (147, 34, -99.5)),
}
TINTE = {"basalto": (.13, .14, .16), "osso": (.8, .74, .6), "alga": (.16, .55, .42), "muro": (.56, .5, .42)}


def scena(alta_marea=None):
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    mat = {}
    for n, c in {**A.TINTE, **TINTE}.items():
        m = bpy.data.materials.new(n)
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*c, 1)
        b.inputs["Roughness"].default_value = .2 if n in ("mare", "acqua") else .9
        mat[n] = m

    def corpo(nome, v, f, m):
        me = bpy.data.meshes.new(nome)
        me.from_pydata([(x, -z, y) for x, y, z in v], [], f)
        me.materials.append(mat[m])
        o = bpy.data.objects.new(nome, me)
        s.collection.objects.link(o)
        return o

    togli = A.DATI_DI_GIOCO["toglie"]
    for p in json.load(open(A.DATI / "zone_grigio.json"))["pezzi"]:
        m = p.get("materiale")
        if m not in mat or any(p["nome"] == n and A._copre(p, x, z) for n, x, z in togli):
            continue
        if "scatola" in p:
            a = p["scatola"]
            v = [(x, y, z) for y in (a[1], a[4]) for x, z in ((a[0], a[2]), (a[3], a[2]), (a[3], a[5]), (a[0], a[5]))]
            f = [[0, 1, 2, 3], [7, 6, 5, 4]] + [[i, 4 + i, 4 + (i + 1) % 4, (i + 1) % 4] for i in range(4)]
        else:
            c, q = p["vertici"], p["facce"]
            v = [tuple(c[i:i + 3]) for i in range(0, len(c), 3)]
            f = [q[i:i + 3] for i in range(0, len(q), 3)]
        if p["nome"] == "spiaggia":
            v = [(min(x, 50), y, min(z, 17)) for x, y, z in v]
        if p["nome"].startswith(("rupe est alta", "rupe dietro")) and max(c[1] for c in v) > 33:
            m = "erba"
        corpo(p["nome"], v, f, m)
    for p in A.pezzi:
        if p["materiale"]:
            f = [list(t) for q in p["f"] for t in A.triangoli(q, p["v"])] if p.get("concavo") else p["f"]
            v = [(x + .04, y, z) for x, y, z in p["v"]] if p["nome"] == "rupe di levante" else p["v"]  # coincide con la rupe finita: si vedrebbe nera
            corpo(p["nome"], v, f, p["materiale"])
    y = -.3 if alta_marea is None else alta_marea
    corpo("mare", [(-900, y, -900), (900, y, -900), (900, y, 900), (-900, y, 900)], [[3, 2, 1, 0]], "mare")
    w = bpy.data.worlds.new("cielo")
    s.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (.62, .76, .92, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = .75
    l = bpy.data.lights.new("sole", "SUN")
    l.energy, l.angle = 3.2, .02
    o = bpy.data.objects.new("sole", l)
    o.rotation_euler = (math.radians(44), 0, math.radians(-38))
    s.collection.objects.link(o)
    s.render.engine = "CYCLES"
    s.cycles.samples, s.cycles.use_denoising, s.cycles.max_bounces = 16, False, 2
    s.view_settings.view_transform = "Standard"
    s.render.resolution_x, s.render.resolution_y = 1280, 720
    cam = bpy.data.cameras.new("c")
    cam.clip_end = 3000
    c = bpy.data.objects.new("c", cam)
    s.collection.objects.link(c)
    s.camera = c
    return bpy, s, corpo, c


def sagoma(corpo, x, y, z):
    v = [(x + dx, y + h, z + dz) for h in (0, 1.75) for dx, dz in ((-.2, -.2), (.2, -.2), (.2, .2), (-.2, .2))]
    return corpo("uomo", v, [[0, 1, 2, 3], [7, 6, 5, 4]] + [[k, 4 + k, 4 + (k + 1) % 4, (k + 1) % 4] for k in range(4)], "uomo")


def punta(c, occhio, verso, mm):
    from mathutils import Vector
    a, b = (Vector((p[0], -p[2], p[1])) for p in (occhio, verso))
    c.data.lens = mm
    c.location, c.rotation_euler = a, (b - a).to_track_quat("-Z", "Y").to_euler()


PIANTA = (-62, -118, 216, 68)  # x0, z0, x1, z1 della pianta dall'alto


def viste(cartella, quali):
    bpy, s, corpo, c = scena()
    for q in quali or ["pianta", *VISTE]:
        s.render.filepath = f"{cartella}/{q}.png"
        if q == "pianta":
            x0, z0, x1, z1 = PIANTA
            c.data.type, c.data.ortho_scale = "ORTHO", x1 - x0
            c.location, c.rotation_euler = ((x0 + x1) / 2, -(z0 + z1) / 2, 400), (0, 0, 0)
            s.render.resolution_x, s.render.resolution_y = (x1 - x0) * 10, (z1 - z0) * 10
            bpy.ops.render.render(write_still=True)
            c.data.type = "PERSP"
            s.render.resolution_x, s.render.resolution_y = 1280, 720
            continue
        occhio, verso, mm, uomo = VISTE[q]
        punta(c, occhio, verso, mm)
        figura = sagoma(corpo, *uomo) if uomo else None
        bpy.ops.render.render(write_still=True)
        if figura:
            bpy.data.objects.remove(figura)


def vista_da_lontano():
    """Da ogni luogo del porto: quante case della cittadina hanno la cima in vista, a occhi e a telecamera."""
    bpy, s, _corpo, _c = scena()
    from mathutils import Vector
    grafo = bpy.context.evaluated_depsgraph_get()
    luoghi = {n: d["punto"] for n, d in json.load(open(A.DATI / "zone_grigio.json"))["luoghi"].items() if "punto" in d}
    luoghi.update({n: p for n, (p, _d) in A.LUOGHI.items()})
    fuori = {}
    for n, (x, y, z) in luoghi.items():
        o = Vector((x, -z, y + 2.4))
        visti = []
        for k in case:
            tx, tz = curva(k["x"], k["z"])
            t = Vector((tx, -tz, k["cima"] + .15))
            d = t - o
            colpito, dove, *_ = s.ray_cast(grafo, o, d.normalized(), distance=d.length - .6)
            if not colpito:
                visti.append(k["nome"])
        fuori[n] = visti
    for n, v in fuori.items():
        print(f"{n}: {len(v)} su {len(case)}", ", ".join(v[:4]))


def film(cartella, da, a):
    """Giro a piedi, telecamera dietro la sagoma: saline, ponte, molo, piazza, scale, porta alta. Poi dall'alto."""
    bpy, s, corpo, c = scena()
    s.render.resolution_x, s.render.resolution_y = 768, 432
    s.cycles.samples, s.cycles.max_bounces = 5, 1
    s.render.threads_mode, s.render.threads = "FIXED", 2
    s.render.use_persistent_data = True  # un corpo solo, tenuto in memoria: i fotogrammi vanno molto piu' veloci
    corpi = [o for o in s.collection.objects if o.type == "MESH"]
    with bpy.context.temp_override(active_object=corpi[0], selected_editable_objects=corpi):
        bpy.ops.object.join()
    figura = sagoma(corpo, 0, 0, 0)
    via = incurva_via(PERCORSI["Arrivo dal ponte: saline, molo, piazza"][:-1] + PERCORSI["Salita: piazza, scala lunga, scala alta, porta"])
    tappe = [0]
    for p, q in zip(via, via[1:]):
        tappe.append(tappe[-1] + math.dist(p, q))
    def dove(m):
        m = max(0, min(tappe[-1], m))
        for i in range(len(via) - 1):
            if m <= tappe[i + 1]:
                t = (m - tappe[i]) / max(1e-6, tappe[i + 1] - tappe[i])
                return [via[i][k] + (via[i + 1][k] - via[i][k]) * t for k in range(3)]
        return list(via[-1])
    def liscio(m, r):
        q = [dove(m + r * k / 4) for k in range(-4, 5)]
        return [sum(p[k] for p in q) / 9 for k in range(3)]
    for n in range(da, a):
        m = n * 9.0 / 15  # 15 fotogrammi al secondo, 9 m/s: una volta e mezza la corsa: una volta e mezza la corsa
        if m > tappe[-1] + 9:
            break
        p, dietro, avanti = liscio(m, .6), liscio(m - 4.6, 1.6), liscio(m + 6, 3)
        figura.location = (p[0], -p[2], p[1])
        punta(c, (dietro[0], max(dietro[1], p[1]) + 2.3, dietro[2]), (avanti[0], avanti[1] + 1.9, avanti[2]), 19)
        s.render.filepath = f"{cartella}/{n:04d}.png"
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    via, peggio = costruisci()
    miei = list(A.pezzi)
    esito, misure = (controlla(), larghezze()) if sys.argv[1:] in ([], ["scrivi"]) else ({}, [])
    incurva(miei)
    incurva(schermi)
    if not esito:
        A.costruisci()
        {"viste": lambda: viste(sys.argv[2], sys.argv[3:]), "vista_da_lontano": vista_da_lontano, "film": lambda: film(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]))}[sys.argv[1]]()
    else:
        print("scala dei giganti:", len(via), "pietre, passo piu' alto", round(peggio, 2), "m")
        for n, e in esito.items():
            print(n, e)
        print("case", len(case), "strettoie", strettoie(), "superfici", superfici(), sum(superfici().values()))
        print(len(miei), "pezzi")
        for m in misure:
            print("STRETTO" if m["largo"] < m["minimo"] else "ok", m)
        if any(m["largo"] < m["minimo"] for m in misure):
            raise SystemExit("qualche passaggio e' piu' stretto della regola")
    if sys.argv[1:] == ["scrivi"]:
        nascosti = [A.esporta(p) for p in schermi]
        quanti = sum(len(p["facce"]) for p in nascosti) // 3
        print("schermi", len(nascosti), "triangoli", quanti)
        if quanti > SCHERMI_MAX:
            raise SystemExit("schermi della cittadina oltre il tetto")
        citta = [{**A.esporta(p), **({"lontano": True} if lontano(p["nome"]) else {}), **({"sempre": True} if p["nome"].startswith(SEMPRE) else {})} for p in miei]
        del A.pezzi[:]
        raccordi()
        def dove(p):
            return [round(piega(p[0], p[2])[0], 3), p[1], round(piega(p[0], p[2])[1], 3)]
        for titolo, tappe in (("Scala dei giganti: su", via), ("Scala dei giganti: giu'", via[::-1])):
            PROVE[titolo] = tappe
        largo, (qx, qz) = VARCO[2], curva(*VARCO[:2])
        dati = {
            "generato_da": "tools/blender/narrows_porto/zone/cittadina.py",
            "toglie": TOGLIE,
            "pezzi": [A.esporta(p) for p in A.pezzi],
            "cittadina": citta,
            "schermi": [{c: p[c] for c in ("vertici", "facce")} for p in nascosti],
            "percorsi": {n: {"principale": True, "punti": [[round(c, 3) for c in t] for t in incurva_via(p)], "arrivo": p[-1][1]} for n, p in PERCORSI.items()},
            "prove": {n: [{"punto": dove(t), "salta": len(t) > 3} for t in p] for n, p in PROVE.items()},
            "luoghi": {n: {"punto": dove(p), "gradi": round(math.degrees(math.atan2(-dx, -dz)), 1)} for n, (p, (dx, dz)) in LUOGHI.items()},
            "guado": [[round(c, 3) for c in t] for t in incurva_via(PERCORSI["Guado e scala del torrente"])],
            "scala_dei_giganti": via,
            "zattere": [{"punto": dove((SCAFO[0], FOGNA, SCAFO[1])), "misure": SCAFO[2:], "gradi": round(-math.degrees(gradi_curva(*SCAFO[:2])), 1)}],
            "bersagli": [dove((x, MEZZO, z)) for x, z in BERSAGLI],
            "porta_alta": {"nome": "Porta alta", "scatola": [round(c, 3) for c in (qx - .12, CRESTA, qz - largo / 2, qx + .12, CRESTA + 3.9, qz + largo / 2)], "apre": [2.4, 0.0], "stanga": 1.0,
                           "ante_aperte": [[round(c, 3) for c in (qx + .72, CRESTA, qz + q, qx + .88, CRESTA + 3.7, qz + q + largo / 2 - .1)] for q in (-largo + .05, largo / 2 + .05)]},
            "segni_della_marea": {"indice": [*dove((143 - .3, 0, -82.6 - .82))[::2], ALTA + SEGNO], "cesto": [dove((ALBERO[0] - 1.1, ALTA + q, ALBERO[1])) for q in (.9, CIMA)], "avviso": AVVISO},
            "larghezze": [{"nome": n, "minimo": LARGHEZZE[q], "punto": dove(p), "gradi": round(math.degrees(math.atan2(dz, dx) + giro_di(p[0], p[2])), 1)} for n, q, p, (dx, dz) in MISURE],
        }
        sagome = {"fermi": [[*dove(p), round(math.degrees(math.atan2(-dx, -dz)), 1)] for p, (dx, dz) in SAGOME["fermi"]], "vanno": [[dove(p) for p in v] for v in SAGOME["vanno"]], "carretto": [dove(p) for p in SAGOME["carretto"]]}
        (A.DATI / "cittadina_sagome.json").write_text(json.dumps(sagome, separators=(",", ":"), ensure_ascii=False))
        (A.DATI / "cittadina_grigio.json").write_text(json.dumps(dati, separators=(",", ":"), ensure_ascii=False))
