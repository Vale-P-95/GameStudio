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
ASCIUTTO = round(ALTA_VIVA + .25, 2)  # dove comincia il sentiero che non va mai sotto
CORSA = 6.0
ingombri = []  # (poligono, sotto, sopra(x, z)): per provare i percorsi
case = []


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
    case.append({"nome": nome, "x": cx, "z": cz, "cima": y + alta + tetto, "poligono": Polygon([gira(x0, z0), gira(x1, z0), gira(x1, z1), gira(x0, z1)])})


def rigido(primo, x, z):
    """I pezzi da `primo` in poi seguono la curva tutti insieme, senza deformarsi."""
    for p in A.pezzi[primo:]:
        p["perno"] = (x, z)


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
            px, pz = p["perno"]
            (qx, qz), t = curva(px, pz), gradi_curva(px, pz)
            p["v"] = [(qx + (x - px) * math.cos(t) - (z - pz) * math.sin(t), y, qz + (x - px) * math.sin(t) + (z - pz) * math.cos(t)) for x, y, z in v]
            continue
        n = len(v) // 2
        if max(x for x, _y, _z in v) > 131 and len(p["f"]) == n + 2 and len(p["f"][0]) == n and all(abs(v[i][0] - v[n + i][0]) + abs(v[i][2] - v[n + i][2]) < 1e-6 for i in range(n)):
            giu, su = [], []  # prisma: i lati lunghi si spezzano, cosi' seguono la curva
            for i in range(n):
                j = (i + 1) % n
                m = max(1, math.ceil(math.dist((v[i][0], v[i][2]), (v[j][0], v[j][2])) / 3))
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
    return [(curva(x, z)[0], y, curva(x, z)[1]) for x, y, z in out + [via[-1]]]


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
    pieno("letto alla foce", "roccia", [(112, 8), (112, -26), (131, -26), (131, 8)], FONDO, -1.6)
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
        c = [(x0, -8), (x1, -8), (x1, -4), (x0, -4)]
        A.prisma("ponte del torrente", "piano", c, lambda_min(schiena, c) - .9, schiena, Z)
        ingombri.append((Polygon(c), SALE - .9, schiena, "ponte"))
    for x in (117.6, 124.5):
        blocco("pila del ponte", "muro", x - .8, FONDO, -8.5, x + .8, schiena(x, 0) - .5, -3.5)
    for z in (-8.15, -3.85):
        A.muretto("parapetto del ponte", [(110, z), (123, z), (131, z)], -.15, .15, 0, schiena, Z, .9)


def lambda_min(f, c):
    return min(f(x, z) for x, z in c)


def suoli():
    lungo, alto = box(158, -54.6, 161.6, -42), box(182, -80.2, 185.4, -66)
    chiglia = box(150, -20.6, 156, -16)
    fogna = box(192, -8, 194.4, 4.01)
    terrazza("molo della cittadina", "piano", [(131, -16), (200, -16), (200, 2), (150, 4), (131, 4)], FONDO, MOLO, fogna, box(131, -22, 135, -10))
    terrazza("piazza del mercato", "piano", [(135, -42), (200, -42), (200, -16), (135, -16)], FONDO, MERCATO, chiglia)
    terrazza("terrazza di mezzo", "piano", [(135, -66), (200, -66), (200, -42), (135, -42)], FONDO, MEZZO, lungo)
    terrazza("terrazza alta", "aiuola", [(131, -88), (200, -88), (200, -66), (135, -66), (131, -66)], FONDO, ALTA, alto)
    terrazza("cresta", "aiuola", [(97.6, -109), (110, -113), (126, -109), (141, -114), (160, -110), (181, -115), (205, -111), (214, -101), (214, -88), (131, -88), (131, -80), (119, -80), (119, -74), (97.6, -74)], FONDO, CRESTA, box(150, -94.4, 168, -87.9), box(146.2, -93.2, 150.1, -87.9))
    pieno("rupe di chiusura", "roccia", [(200, -88), (214, -88), (211, -70), (217, -52), (213, -40), (200, -40)], FONDO, 31)
    pieno("rupe di chiusura", "roccia", [(200, -40), (213, -40), (216, -24), (209, -14), (200, -14)], FONDO, 24)
    pieno("rupe di chiusura", "roccia", [(200, -14), (209, -14), (212, 0), (205, 9), (199, 5), (200, 2)], FONDO, 15)
    # la via dei carri: molo, mercato, terrazza di mezzo, lungo il torrente
    pieno("via dei carri, bassa", "piano", [(131, -22), (135, -22), (135, -10), (131, -10)], FONDO, lambda _x, z: MOLO + 2.5 * (-10 - z) / 12)
    pieno("via dei carri", "piano", [(131, -58), (135, -58), (135, -22), (131, -22)], FONDO, lambda _x, z: MERCATO + 7 * (-22 - z) / 36)
    blocco("via dei carri, cima", "piano", 131, FONDO, -66, 135, MEZZO, -58)
    def via(_x, z):
        return MERCATO + 7 * (-22 - z) / 36
    A.muretto("parapetto sul torrente", [(131.25, -23), (131.25, -58)], -.15, .15, 0, via, Z)
    A.muretto("parapetto sul torrente", [(131.25, -58), (131.25, -66)], -.15, .15, 0, MEZZO, Z)
    scala("gradini della piazza", (153, -16), (153, -20.6), 6, MOLO, MERCATO, 2)
    scala("scala lunga", (159.8, -42), (159.8, -54.6), 3.6, MERCATO, MEZZO, 4)
    scala("scala alta", (183.7, -66), (183.7, -80.2), 3.4, MEZZO, ALTA, 10)
    scala("scala del guado", (129.3, -32), (129.3, -20), 2.4, GUADO, 5.58, FONDO)
    blocco("ripiano del guado", "piano", 128.1, FONDO, -20, 131, 5.58, -18)
    scala("gradini del pesce", (160, 10.5), (160, 3.7), 10, -.5, MOLO, FONDO)
    # porta alta: due rampe nella cresta
    scala("rampa della porta", (151.5, -89.5), (164.5, -89.5), 2.8, ALTA, 27.5, 18)
    blocco("ripiano della porta", "piano", 164.5, 18, -94.4, 168, 27.5, -88)
    scala("rampa della porta", (164.5, -92.7), (151.5, -92.7), 2.8, 27.5, CRESTA, 18)
    blocco("ripiano della cresta", "piano", 150, 18, -94.4, 151.5, CRESTA, -91.2)
    blocco("piede della porta", "piano", 146.2, 18, -91.2, 151.5, ALTA, -87.9)
    blocco("piede della porta", "piano", 146.2, 18, -93.2, 150, ALTA, -91.2)
    for x in (149.2, 152.4):
        blocco("porta alta", "muro", x - .5, CRESTA, -98.5, x + .5, CRESTA + 3.6, -97.3)
    A.scatola("porta alta", "muro", 148.7, CRESTA + 3, -98.5, 152.9, CRESTA + 3.9, -97.3, Z)
    A.muretto("muretto della cresta", [(131.3, -88.35), (146, -88.35), (146, -93.4), (150.2, -93.4), (150.2, -91.3)], -.2, .2, 30, CRESTA, Z)
    A.muretto("muretto della cresta", [(168.2, -88.35), (200, -88.35)], -.2, .2, 30, CRESTA, Z)
    for a, b, y in (((135, -41.8), (157.6, -41.8), MEZZO), ((162, -41.8), (200, -41.8), MEZZO), ((135, -66.2), (181.6, -66.2), ALTA), ((185.8, -66.2), (200, -66.2), ALTA), ((135.3, -15.8), (149.7, -15.8), MERCATO), ((156.3, -15.8), (186, -15.8), MERCATO)):
        A.muretto("parapetto", [a, b], -.15, .15, y - 1, y, Z)


def scala_dei_giganti():
    """Colonne di basalto dal torrente alla brughiera: si sale di pietra in pietra. Ritorna il percorso piu' facile."""
    r, caso, colonne = .95, random.Random(7), {}
    dx, dz = r * math.sqrt(3), r * 1.5
    for j in range(23):
        for i in range(8):
            x, z = 107.9 + dx * (i + .5 * (j % 2)), -42.6 - dz * j
            if x > 119.3 or z < -74.6:
                continue
            f = (-42.6 - z) / 31.4
            y = min(CRESTA, SALE + (CRESTA - SALE) * f + caso.uniform(-.55, .55)) if j else SALE + .45
            colonne[i, j] = (x, y, z)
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
            return [colonne[q] for q in via] + [(x, CRESTA, -75.8)], peggio
        for q, (a, b, c) in colonne.items():
            if q not in visti and math.hypot(a - x, c - z) < 1.9:
                su = max(0, b - y)
                heapq.heappush(coda, (max(peggio, su), somma + su + .1, q, via + [q]))
    raise SystemExit("la scala dei giganti non si sale")


def edifici():
    M, K, H, U = MOLO, MERCATO, MEZZO, ALTA
    # molo
    casa("Chandler", 137, -15, 147.5, -7.5, M, 5.4, 1, "x", "intonaco")
    casa("Fish loft", 158.5, -14.8, 168.5, -7.5, M, 5.6, -2, "x", "muro")
    casa("Customs house", 174, -13.5, 185, -4, M, 6.6, 0, "x", "muro", 3)
    buio("porta", 178.6, M, -4.02, 180.2, M + 2.5, -3.9)
    for x0, z0, x1, z1 in ((186, -4.4, 190.6, -4), (193.4, -4.4, 199.6, -4), (185, -4.4, 186, -4), (199.2, -15.6, 199.6, -4)):
        blocco("muro del cortile doganale", "muro", x0, M, z0, x1, M + 2.7, z1)
    for x, z in ((188.5, -12.5), (188.5, -10.2), (196.6, -12.6)):
        blocco("merci sotto sequestro", "legno", x - 1, M, z - .8, x + 1, M + 1.1, z + .8)
    A.trave("bilancia pubblica", "legno", (171.3, M, -2.6), (171.3, M + 3.6, -2.6), .3, Z)
    A.trave("bilancia pubblica", "legno", (168.8, M + 3.5, -2.6), (173.8, M + 3.5, -2.6), .22, Z)
    for x in (169, 173.6):
        A.trave("bilancia pubblica", "corda", (x, M + 3.5, -2.6), (x, M + .6, -2.6), .05, Z)
        A.tronco("piatto della bilancia", "legno", x, -2.6, .7, .7, M + .5, M + .6, Z, 12)
    # fogna dei contrabbandieri, sotto il cortile: bocca sul mare, asciutta solo a bassa marea
    blocco("fondo della fogna", "roccia", 192, FONDO, -8, 194.4, -1.3, 4)
    blocco("volta della fogna", "piano", 192, 1.5, -5.6, 194.4, M, 4)
    for x in (192.9, 193.5):
        A.trave("pioli della fogna", "legno", (x, -1.3, -7.9), (x, M + .9, -7.9), .08, Z)
    # piazza del mercato
    costole()
    for i, (x, z, g) in enumerate([(146.2, -36.5, 0), (146.2, -31.5, 0), (177.6, -36.5, 0), (177.6, -30.5, 0), (160.8, -20.3, 1), (166.6, -20.3, 1), (172.4, -20.3, 1)]):
        banco(x, z, K, g)
    A.tronco("pozzo", "muro", 147, -23.6, 1.15, 1.15, K, K + .85, Z, 14)
    ingombri.append((Point(147, -23.6).buffer(1.15), K, lambda _x, _z: K + .85, "pozzo"))
    casa("Smithy", 137, -33.5, 143.4, -24.5, K, 4.2, 0, "z", "muro")
    buio("bocca della fucina", 143.38, K, -31.5, 143.5, K + 2.8, -27)
    blocco("incudine e mola", "ferro", 144.1, K, -25.4, 144.9, K + .8, -24.6)
    casa("Smokehouse", 184.5, -38.5, 197, -31, K, 5, 2, "x", "legno", 3.2, False)
    casa("Cooperage", 185.5, -27.5, 197, -20, K, 4.4, -2, "x", "intonaco")
    for x, z in ((183, -26), (183, -24.9), (183.9, -25.5)):
        A.tronco("botte", "legno", x, z, .42, .42, K, K + 1.05, Z, 10)
    # terrazza di mezzo
    for n, a, b, h, g in (("House 1", 137, 145.8, 5.2, 1), ("House 2", 147.4, 156.4, 6, -1), ("House 3", 163.4, 172, 5.6, 1.5)):
        casa(n, a, -52.6, b, -44, H, h, g, "z" if n == "House 2" else "x")
    casa("Herbalist", 138, -65.3, 146, -58.6, H, 5, 0, "x", "intonaco")
    casa("House 4", 147.5, -65.3, 156.6, -58.6, H, 6.2, -1, "x")
    casa("House 5", 170.4, -65.3, 180.4, -58.8, H, 5.6, 1, "x")
    casa("Guardhouse", 188, -65.3, 197.5, -59.6, H, 4.8, 0, "x", "muro")
    blocco("lavatoio", "muro", 159.6, H, -64.6, 167.4, H + .75, -61.4)
    A.scatola("acqua del lavatoio", "acqua", 160, H + .5, -64.2, 167, H + .78, -61.8, Z)
    for x in (159.4, 167.6):
        for z in (-64.8, -61.2):
            A.trave("tettoia del lavatoio", "legno", (x, H, z), (x, H + 2.9, z), .22, Z)
    A.scatola("tettoia del lavatoio", "tetto", 158.9, H + 2.9, -65.3, 168.1, H + 3.1, -60.7, Z)
    for x0, z0, x1, z1 in ((178, -55.4, 178.4, -53.6), (178, -51.4, 178.4, -43), (187, -56.6, 199.6, -56.2)):
        blocco("muro del cortile d'armi", "muro", x0, H, z0, x1, H + 1.5, z1)
    for x, z in ((194, -54), (196, -50), (194, -46)):
        A.trave("bersaglio di paglia", "vela", (x, H, z), (x, H + 1.8, z), .45, Z)
        ingombri.append((Point(x, z).buffer(.3), H, lambda _x, _z: H + 1.8, "bersaglio"))
    # terrazza alta
    casa("Tide house", 138.5, -84.5, 147.5, -76, U, 6.4, 0, "z", "muro", 3.4)
    for i in range(7):
        A.trave("canne della marea", "vaso", (132.6 + .75 * i, U - 1, -69.5), (132.6 + .75 * i, U + 2.2 + .55 * i, -69.5), .42, Z)
    casa("House 6", 152.5, -77.6, 161.5, -69.4, U, 4.8, 2, "x")
    casa("House 7", 164.5, -77.6, 173.5, -69.4, U, 5.2, -2, "z")
    casa("House 8", 189.5, -79, 198, -69.6, U, 5, 1, "x")
    for x in (176, 179):
        for z in (-85.5, -77, -71.5):
            A.tronco("melo", "verde", x, z, .5, 1.6, U + 1.6, U + 3.8, Z, 9)
            A.trave("tronco di melo", "legno", (x, U, z), (x, U + 1.8, z), .3, Z)
            ingombri.append((Point(x, z).buffer(.2), U, lambda _x, _z: U + 1.8, "melo"))
    for x, z, y in ((149.2, -22, K), (144.6, -40.3, K), (184.6, -23.4, K), (181.2, -39.4, K), (136.4, -5, M), (157.2, -5.6, M), (172.6, -6, M), (167, -53.4, H), (157.3, -57.6, H), (176.6, -55.8, H), (186.6, -81.5, U), (150.4, -83, U)):
        lume(x, z, y)
    for i, (x, z, g) in enumerate([(142, 6.6, 8), (148.5, 7.6, -6), (172.5, 7.4, 4)]):
        barca(x, z, math.radians(g))


def costole():
    """Il mercato coperto: costole di una bestia di mare antica, piantate in zoccoli di pietra, con tetto di assi e vela."""
    y, z0, z1 = MERCATO, -36.4, -26.2
    primo, prima = len(A.pezzi), []
    m = (z0 + z1) / 2
    for i in range(9):
        x = 151 + 2.6 * i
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
    for x in (155, 160.2, 165.4):
        for z in (-33.4, -29.2):
            blocco("banco di pietra", "piano", x - 1.3, y, z - .5, x + 1.3, y + .9, z + .5)
    rigido(primo, 161.4, -31.3)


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
    "Arrivo dal ponte: saline, molo, piazza": [(106, 1.2, -6), (110, 1.2, -6), (123, 4.7, -6), (131, 3.5, -6), (149, 3.5, -5.6), (153, 3.5, -9), (153, 3.5, -15.9), (153, 6, -20.9), (153, 6, -23.4)],
    "Guado e scala del torrente": [(116, 1.2, -38), (120.3, 1.2, -39.4), (120.3, -1.1, -33), (127, -1.1, -34.8), (129.3, -1.1, -34.8), (129.3, 5.58, -19.7), (133, 5.5, -19.5)],
    "Salita: piazza, scala lunga, scala alta, porta": [(153, 6, -23.4), (148.6, 6, -25.5), (148.6, 6, -39), (159.8, 6, -39.4), (159.8, 13, -55.2), (183.7, 13, -57), (183.7, 21, -80.8), (183.7, 21, -83), (153.8, 21, -85), (148, 21, -87.4), (148, 21, -89.5), (166, 27.5, -89.5), (166, 27.5, -92.7), (150.8, 34, -92.7), (150.8, 34, -99.5)],
    "Cresta: porta alta, brughiera, mulino": [(150.8, 34, -99.5), (130, 34, -97), (104, 34, -86), (99.5, 34, -79.6), (94.5, 34, -79.6), (90, 34, -76)],
    "Via dei carri": [(133, 3.5, -6), (133, 3.5, -9.6), (133, 6, -22), (133, 13, -60), (136, 13, -58.5), (138, 13, -56), (157, 13, -56)],
    "Piazza verso forgia, bottai, affumicatoio": [(145.4, 6, -28.5), (149.6, 6, -25.6), (153, 6, -23.4), (181, 6, -23.6), (181, 6, -34)],
    "Mercato: sotto le costole": [(153, 6, -23.4), (148.9, 6, -26), (148.9, 6, -31.3), (174, 6, -31.3), (174.4, 6, -24), (163, 6, -23.2)],
    "Cortile d'armi": [(174.5, 13, -56.4), (177, 13, -52.5), (180, 13, -52.5), (188, 13, -50)],
    "Fogna dei contrabbandieri": [(193.2, -1.3, 3.6), (193.2, -1.3, -7)],
}


# Con salto e scavalco, e che cosa deve riuscire: tappe come in ampliamento.py
PROVE = {
    "Mercato: scavalca il banco di pietra": [(155, 6, -26.2), (155, 6, -31.4)],
    "Mercato: capriola dal pozzo alla piazza": [(149.6, 6, -23.4), (154, 6, -23.4)],
    "Molo: dai gradini del pesce alla piazza": [(160, 3.5, 2.6), (157, 3.5, -3.6), (153, 3.5, -9), (153, 6, -21.4)],
}
LUOGHI = {  # punto e verso che guarda (dx, dz)
    "Ponte del torrente": ((112, 1.66, -6), (1, 0)), "Guado": ((116, 1.2, -38), (1, .5)), "Molo dei pescatori": ((149, MOLO, -4.6), (1, .1)),
    "Piazza del mercato": ((151.5, MERCATO, -22.6), (.7, -.7)), "Costole": ((152, MERCATO, -31.3), (1, 0)), "Terrazza alta": ((174, ALTA, -85), (-.4, 1)), "Porta alta": ((150.8, CRESTA, -96), (.15, 1)),
}
TOGLIE = [["sentiero a mare", 62, 5.5], ["muretto del ciglio", 96.5, -79.5], ["ferma al parapetto", 96.5, -79.5]]  # pezzi delle altre zone che lasciano il passo


def raccordi():
    """Pezzi che stanno sempre nella scena: il sentiero a mare alzato sopra l'alta viva e il varco fra ciglio e cresta."""
    asse, z = [(77, 2), (66, 4.5), (56, 7.5), (53, 8.1), (48.3, 9)], "raccordi"
    def piano(x, _z):
        return max(.1, min(.1 + (ASCIUTTO - .1) * (x - 48) / 5, ASCIUTTO + (SALE - ASCIUTTO) * max(0, x - 54) / 22, SALE))
    bordo = A.fascia(asse, -1.7, 1.7)
    for k in range(len(asse) - 1):  # un tratto per volta: in un pezzo solo i triangoli lunghi taglierebbero la salita
        A.prisma("sentiero a mare", "roccia", [bordo[k], bordo[k + 1], bordo[-k - 2], bordo[-k - 1]], FONDO, piano, z)
    for a, b in ((-71, -78.2), (-81, -88)):
        A.muretto("muretto del ciglio", [(96.5, a), (96.5, b)], -.25, .25, CRESTA - 1, CRESTA, z)


# Cio' che si vede da molo vecchio, saline e brughiera: le masse. Il resto arriva con la versione intera
LONTANO = ("molo della cittadina", "piazza del mercato", "terrazza", "cresta", "rupe di chiusura", "via dei carri", "ponte del torrente", "pila del ponte", "riva del torrente", "colonna di basalto", "cascata",
           "costola", "tetto del mercato", "porta alta", "muro del cortile", "canne della marea", "letto")


SEMPRE = ("cresta", "rupe di chiusura")  # l'orizzonte: si vede dal porto di oggi, resta disegnato sempre


def lontano(nome):
    return nome.startswith(LONTANO) or any(nome in (c["nome"], c["nome"] + " tetto", c["nome"] + " camino") for c in case)


def scendi(x, z, y):
    """Il piano piu' alto che sta sotto i piedi, con un passo di 40 cm."""
    return max((f(x, z) for p, _b, f, _n in ingombri if p.covers(Point(x, z)) and f(x, z) <= y + .4), default=-99)


def controlla():
    esito = {}
    for n, p in PERCORSI.items():
        y, lungo, guai, stretto = p[0][1], 0, [], 9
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
                vicini = [(q.distance(Point(x, z)), m) for q, sotto, f, m in ingombri if f(*(q.centroid.coords[0])) > y + .45 and sotto < y + 1.8 and (not q.covers(Point(x, z)) or f(x, z) > y + .45) and not callable_salita(m)]
                v = min(vicini, default=(9, ""))
                if v[0] < .4:
                    guai.append(("urta", v[1], round(x, 1), round(z, 1)))
                stretto = min(stretto, v[0])
        if abs(y - p[-1][1]) > .3:
            guai.append(("quota d'arrivo", round(y, 2), p[-1][1]))
        esito[n] = {"metri": round(lungo), "secondi": round(lungo / CORSA), "largo": round(2 * stretto, 1), "guai": guai[:4]}
    return esito


def callable_salita(nome):
    return nome in ("via dei carri", "via dei carri, bassa", "ponte", "scala lunga", "scala alta", "scala del guado", "gradini della piazza", "gradini del pesce", "rampa della porta")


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
    tutte = {"molo": Polygon([(131, -16), (200, -16), (200, 2), (150, 4), (131, 4)]), "mercato": box(135, -42, 200, -16), "mezzo": box(131, -66, 200, -42), "alta": box(131, -88, 200, -66)}
    return {n: round(p.area - sum(p.intersection(c["poligono"]).area for c in case)) for n, p in tutte.items()}


def costruisci():
    torrente()
    suoli()
    via, peggio = scala_dei_giganti()
    edifici()
    return via, peggio


VISTE = {  # occhio, bersaglio, obiettivo, sagoma di 1,75 m
    "alto": ((232, 88, 92), (152, 6, -42), 32, None),
    "mare": ((150, 7, 62), (158, 12, -40), 26, None),
    "ponte": ((104, 4.4, 1.5), (140, 7, -18), 24, (109.3, 1.2, -5.2)),
    "piazza": ((150.2, 8.6, -18.4), (166, 8, -33), 20, (153.6, 6, -23.6)),
    "costole": ((149.3, 8, -31.3), (170, 9.5, -31.3), 20, (153, 6, -31.3)),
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
    esito = controlla() if sys.argv[1:] in ([], ["scrivi"]) else {}
    incurva(miei)
    if not esito:
        A.costruisci()
        {"viste": lambda: viste(sys.argv[2], sys.argv[3:]), "vista_da_lontano": vista_da_lontano, "film": lambda: film(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]))}[sys.argv[1]]()
    else:
        print("scala dei giganti:", len(via), "pietre, passo piu' alto", round(peggio, 2), "m")
        for n, e in esito.items():
            print(n, e)
        print("case", len(case), "strettoie", strettoie(), "superfici", superfici(), sum(superfici().values()))
        print(len(miei), "pezzi")
    if sys.argv[1:] == ["scrivi"]:
        citta = [{**A.esporta(p), **({"lontano": True} if lontano(p["nome"]) else {}), **({"sempre": True} if p["nome"].startswith(SEMPRE) else {})} for p in miei]
        del A.pezzi[:]
        raccordi()
        def dove(p):
            return [round(curva(p[0], p[2])[0], 3), p[1], round(curva(p[0], p[2])[1], 3)]
        dati = {
            "generato_da": "tools/blender/narrows_porto/zone/cittadina.py",
            "toglie": TOGLIE,
            "pezzi": [A.esporta(p) for p in A.pezzi],
            "cittadina": citta,
            "percorsi": {n: {"principale": True, "punti": [[round(c, 3) for c in t] for t in incurva_via(p)], "arrivo": p[-1][1]} for n, p in PERCORSI.items()},
            "prove": {n: [{"punto": dove(t), "salta": False} for t in p] for n, p in PROVE.items()},
            "luoghi": {n: {"punto": dove(p), "gradi": round(math.degrees(math.atan2(-dx, -dz)), 1)} for n, (p, (dx, dz)) in LUOGHI.items()},
            "guado": [[round(c, 3) for c in t] for t in incurva_via(PERCORSI["Guado e scala del torrente"])],
            "scala_dei_giganti": via,
        }
        (A.DATI / "cittadina_grigio.json").write_text(json.dumps(dati, separators=(",", ":"), ensure_ascii=False))
