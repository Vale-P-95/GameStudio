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
}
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
    fogna = box(192, -1.5, 194.4, 14.01)
    terrazza("molo della cittadina", "piano", MOLO_BORDO, FONDO, MOLO, fogna)
    terrazza("piazza del mercato", "piano", [(137, -42), (200, -42), (200, -8), (137, -8)], FONDO, MERCATO, chiglia)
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
    scala("gradini del pesce", (160, 20.4), (160, 13.6), 10, -.5, MOLO, FONDO)
    # porta alta: due rampe nella cresta, larghe 5,2 nel disegno: qui la curva stringe di un quinto e ne restano 4,2
    scala("rampa della porta", (151.5, -90.6), (164.5, -90.6), 5.2, ALTA, 27.5, 18)
    blocco("ripiano della porta", "piano", 164.5, 18, -98.8, 170, 27.5, -88)
    scala("rampa della porta", (164.5, -96), (151.5, -96), 5.2, 27.5, CRESTA, 18)
    blocco("ripiano della cresta", "piano", 147.5, 18, -98.8, 151.5, CRESTA, -93.4)
    blocco("piede della porta", "piano", 146, 18, -93.4, 151.5, ALTA, -87.9)
    for x in (147.2, 152.4):
        blocco("porta alta", "muro", x - .5, CRESTA, -103, x + .5, CRESTA + 3.9, -101.8)
    A.scatola("porta alta", "muro", 146.7, CRESTA + 3.3, -103, 152.9, CRESTA + 4.3, -101.8, Z)
    A.muretto("muretto della cresta", [(131.3, -88.35), (145.8, -88.35), (145.8, -93.6), (151.3, -93.6)], -.2, .2, 30, CRESTA, Z)
    A.muretto("muretto della cresta", [(170.2, -88.35), (200, -88.35)], -.2, .2, 30, CRESTA, Z)
    for a, b, y in (((137.3, -41.8), (157.3, -41.8), MEZZO), ((162.7, -41.8), (200, -41.8), MEZZO), ((137.2, -66.2), (181, -66.2), ALTA), ((186.4, -66.2), (200, -66.2), ALTA), ((137.3, -7.8), (151.3, -7.8), MERCATO), ((159.7, -7.8), (187, -7.8), MERCATO)):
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
    casa("Chandler", 141, -7, 151, 0, M, 5.4, 1, "x", "intonaco")
    casa("Fish loft", 160.5, -7, 170.5, 0, M, 5.6, -2, "x", "muro")
    casa("Customs house", 174.5, -6.5, 185.5, 2.5, M, 6.6, 0, "x", "muro", 3)
    buio("porta", 179.1, M, 2.48, 180.7, M + 2.5, 2.6)
    for x0, z0, x1, z1 in ((186, 2.1, 190.6, 2.5), (193.4, 2.1, 199.6, 2.5), (185.5, 2.1, 186, 2.5), (199.2, -7.6, 199.6, 2.5)):
        blocco("muro del cortile doganale", "muro", x0, M, z0, x1, M + 2.7, z1)
    for x, z in ((188.5, -6), (188.5, -3.7), (196.6, -6.1)):
        blocco("merci sotto sequestro", "legno", x - 1, M, z - .8, x + 1, M + 1.1, z + .8)
    A.trave("bilancia pubblica", "legno", (171.3, M, 5), (171.3, M + 3.6, 5), .3, Z)
    A.trave("bilancia pubblica", "legno", (168.8, M + 3.5, 5), (173.8, M + 3.5, 5), .22, Z)
    for x in (169, 173.6):
        A.trave("bilancia pubblica", "corda", (x, M + 3.5, 5), (x, M + .6, 5), .05, Z)
        A.tronco("piatto della bilancia", "legno", x, 5, .7, .7, M + .5, M + .6, Z, 12)
    # fogna dei contrabbandieri, sotto il cortile: bocca sul mare, asciutta solo a bassa marea
    blocco("fondo della fogna", "roccia", 192, FONDO, -1.5, 194.4, -1.3, 14)
    blocco("volta della fogna", "piano", 192, 1.5, .9, 194.4, M, 12)
    for x in (192.9, 193.5):
        A.trave("pioli della fogna", "legno", (x, -1.3, -1.4), (x, M + .9, -1.4), .08, Z)
    # piazza del mercato
    costole()
    for i, (x, z, g) in enumerate([(141, -9.6, 1), (146.5, -9.6, 1), (163.5, -9.6, 1), (168.5, -9.6, 1), (173.5, -9.6, 1), (178.5, -9.6, 1), (184.5, -14.5, 0)]):
        banco(x, z, K, g)
    A.tronco("pozzo", "muro", 146, -17.5, 1.15, 1.15, K, K + .85, Z, 14)
    ingombri.append((Point(146, -17.5).buffer(1.15), K, lambda _x, _z: K + .85, "pozzo"))
    casa("Smithy", 139, -37, 145.5, -28, K, 4.2, 0, "z", "muro")
    buio("bocca della fucina", 145.48, K, -35, 145.6, K + 2.8, -30.5)
    blocco("incudine e mola", "ferro", 144, K, -27.6, 144.8, K + .8, -26.8)
    casa("Smokehouse", 184.5, -38.5, 197, -31, K, 5, 2, "x", "legno", 3.2, False)
    casa("Cooperage", 185.5, -27.5, 197, -20, K, 4.4, -2, "x", "intonaco")
    for x, z in ((183, -26), (183, -24.9), (183.9, -25.5)):
        A.tronco("botte", "legno", x, z, .42, .42, K, K + 1.05, Z, 10)
    # terrazza di mezzo
    for n, a, b, h, g in (("House 1", 138.5, 147, 5.2, 1), ("House 2", 149.4, 156.4, 6, -1), ("House 3", 164, 172.5, 5.6, 1.5)):
        casa(n, a, -51.5, b, -44, H, h, g, "z" if n == "House 2" else "x")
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
    for x, z, y in ((150, -9, K), (145.5, -41, K), (184.9, -29.2, K), (183, -40.6, K), (140.2, .8, M), (159.9, .8, M), (173.5, 1.5, M), (167, -52.3, H), (157.3, -57.6, H), (175, -58.3, H), (186.6, -81.5, U), (150.4, -83, U)):
        lume(x, z, y)
    for i, (x, z, g) in enumerate([(142, 16.6, 8), (149.5, 17.2, -6), (172.5, 17, 4)]):
        barca(x, z, math.radians(g))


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
    "Salita: piazza, scala lunga, scala alta, porta": [(155.5, 6, -17), (149.2, 6, -22), (149.2, 6, -38.6), (160, 6, -39.4), (160, 13, -55.2), (183.7, 13, -57), (183.7, 21, -80.8), (183.7, 21, -83), (153.8, 21, -84.5), (148.8, 21, -87), (148.8, 21, -90.6), (167.2, 27.5, -90.6), (167.2, 27.5, -96), (149.8, 34, -96), (149.8, 34, -104.8)],
    "Cresta: porta alta, brughiera, mulino": [(149.8, 34, -104.8), (143, 34, -104.4), (130, 34, -98), (104, 34, -86), (99.5, 34, -79.6), (94.5, 34, -79.6), (90, 34, -76)],
    "Via dei carri": [(134, 3.5, -4), (134, 3.5, -9.6), (134, 6, -22), (134, 6, -26), (134, 13, -60), (137, 13, -57.5), (140, 13, -55), (157, 13, -55)],
    "Piazza verso forgia, bottai, affumicatoio": [(147.6, 6, -32), (149.2, 6, -24), (155.5, 6, -17), (181.5, 6, -18), (181, 6, -34)],
    "Mercato: sotto le costole": [(155.5, 6, -17), (149.6, 6, -23), (149.6, 6, -30.4), (179.4, 6, -30.4), (179.4, 6, -18), (166, 6, -16)],
    "Giro del carretto": [(123, 4.7, -6), (131, 3.5, -6), (134, 3.5, -9.6), (134, 6, -22), (135, 6, -23.6), (141, 6, -22.6), (155.5, 6, -17), (180, 6, -17)],
    "Cortile d'armi": [(174.5, 13, -56.4), (177, 13, -52.5), (180, 13, -52.5), (188, 13, -50)],
    "Fogna dei contrabbandieri": [(193.2, -1.3, 13.6), (193.2, -1.3, -.5)],
}


# Con salto e scavalco, e che cosa deve riuscire: tappe come in ampliamento.py
PROVE = {
    "Mercato: scavalca il banco di pietra": [(157.35, 6, -24), (157.35, 6, -29.4)],
    "Mercato: capriola dal pozzo alla piazza": [(149, 6, -17.5), (154, 6, -17.5)],
    "Molo: dai gradini del pesce alla piazza": [(160, 3.5, 12.4), (157.5, 3.5, 5), (155.5, 3.5, -1), (155.5, 6, -13.6)],
}
LUOGHI = {  # punto e verso che guarda (dx, dz)
    "Ponte del torrente": ((112, 1.66, -6), (1, 0)), "Guado": ((116, 1.2, -38), (1, .5)), "Molo dei pescatori": ((149, MOLO, 4.6), (1, .1)),
    "Piazza del mercato": ((151.5, MERCATO, -16), (.7, -.7)), "Costole": ((154.4, MERCATO, -30.4), (1, 0)), "Terrazza alta": ((174, ALTA, -85), (-.4, 1)), "Porta alta": ((149.8, CRESTA, -100.2), (.15, 1)),
}
# Dove si misura la larghezza: nome, regola, punto e direzione di chi cammina. La verifica anche il gioco
MISURE = [
    ("ponte", "via", (120, 3.9, -6), (1, 0)), ("sbocco del ponte", "via", (136, MOLO, 3), (0, 1)), ("molo davanti alle botteghe", "piazza", (146, MOLO, 6), (1, 0)), ("molo davanti alla dogana", "via", (180, MOLO, 7), (1, 0)),
    ("gradini della piazza", "via", (155.5, MOLO, -4), (0, 1)), ("via dei carri, bassa", "via", (134, 4.8, -16), (0, 1)), ("via dei carri, alta", "via", (134, 9.5, -42), (0, 1)),
    ("piazza, in largo", "piazza", (162, MERCATO, -17), (1, 0)), ("piazza, in lungo", "piazza", (165, MERCATO, -17), (0, 1)), ("corsia delle costole", "corsia", (163.15, MERCATO, -30.4), (1, 0)), ("fra forgia e costole", "via", (149.2, MERCATO, -32), (0, 1)),
    ("fra costole e affumicatoio", "via", (180, MERCATO, -34), (0, 1)), ("scala lunga", "scala", (160, 9.5, -48), (0, 1)), ("strada di mezzo", "via", (152, MEZZO, -55), (1, 0)), ("scala alta", "scala", (183.7, 17, -73), (0, 1)),
    ("strada alta", "via", (157, ALTA, -83), (1, 0)), ("rampa della porta", "porta", (158, 24.3, -90.6), (1, 0)), ("porta alta", "porta", (149.8, CRESTA, -102.4), (0, 1)), ("scala del guado", "vicolo", (129.3, 2.2, -26), (0, 1)),
    ("vicolo fra le case", "vicolo", (148.2, MEZZO, -47), (0, 1)), ("vicolo dei bottai", "vicolo", (191, MERCATO, -29.3), (1, 0)),
]
# Sagome di gente e un carretto, solo per la scala nei video (town_tour.gd, folk=1): mai nel gioco.
# Chi sta fermo ha un punto e dove guarda; chi cammina va e torna fra due punti o piu'
SAGOME = {
    "fermi": [
        ((141.4, 6, -11.3), (0, 1)), ((146, 6, -11.2), (.1, 1)), ((147.2, 6, -11.5), (-.2, 1)), ((163, 6, -11.2), (0, 1)), ((164.1, 6, -11.3), (-.1, 1)), ((168.7, 6, -11.2), (0, 1)), ((173, 6, -11.3), (.1, 1)), ((174.2, 6, -12), (-.3, 1)), ((178.8, 6, -11.2), (0, 1)),
        ((141, 6, -8.6), (0, -1)), ((146.5, 6, -8.6), (0, -1)), ((163.5, 6, -8.6), (0, -1)), ((168.5, 6, -8.6), (0, -1)), ((173.5, 6, -8.6), (0, -1)), ((178.5, 6, -8.6), (0, -1)),
        ((157, 6, -32.9), (0, -1)), ((158.2, 6, -32.8), (-.2, -1)), ((163.4, 6, -32.9), (0, -1)), ((169.4, 6, -32.8), (.1, -1)), ((156.9, 6, -28), (0, 1)), ((162.6, 6, -28), (0, 1)), ((163.9, 6, -27.9), (-.2, 1)), ((168.8, 6, -28), (0, 1)),
        ((157.3, 6, -35), (0, 1)), ((163.2, 6, -35), (0, 1)), ((169, 6, -35), (0, 1)), ((163.2, 6, -25.7), (0, -1)), ((169, 6, -25.7), (0, -1)),
        ((171.2, 6, -20.4), (1, .3)), ((172.3, 6, -20), (-1, -.3)), ((147.6, 6, -18.6), (-1, .6)), ((147, 6, -33.4), (-1, 0)),
        ((144, 3.5, 1.6), (0, -1)), ((147, 3.5, 11.6), (0, 1)), ((148.1, 3.5, 11.9), (-.3, 1)), ((168, 3.5, 7.4), (.6, -1)), ((166.9, 3.5, 7), (1, -.6)), ((163, 3.5, 1.4), (0, -1)), ((179.8, 3.5, 3.8), (0, -1)),
    ],
    "vanno": [
        [(112, 1.8, -4.4), (123, 4.7, -4.3), (131, 3.5, -4.3), (136, 3.5, -2)], [(135, 3.5, -7.6), (123, 4.7, -7.8), (112, 1.8, -7.8)], [(138, 3.5, 7.6), (170, 3.5, 9)], [(168, 3.5, 3.4), (142, 3.5, 6.6)],
        [(153.2, 3.5, 1), (153.2, 3.5, -7.9), (153.2, 6, -12.9), (152.6, 6, -20)], [(158, 6, -18), (158, 6, -12.9), (158, 3.5, -7.9), (158, 3.5, 2)],
        [(154.6, 6, -31.6), (176.6, 6, -31.6)], [(176, 6, -29.4), (155, 6, -29.4)], [(151, 6, -14.2), (182, 6, -14)], [(180.8, 6, -19.6), (159, 6, -19.4)], [(147.9, 6, -25), (147.9, 6, -39)], [(181.8, 6, -37), (181.8, 6, -16.5)],
        [(132.6, 4, -12), (132.6, 6, -22), (132.6, 6, -26), (132.6, 12.5, -56)],
    ],
    "carretto": [(135.3, 3.5, -2), (135.3, 3.5, -9.9), (135.3, 6, -22), (136.6, 6, -23.4), (145, 6, -21.9), (178, 6, -21.9)],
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
            lati.append(math.dist(curva(x, z), curva(x + ux * d, z + uz * d)))  # nel gioco la curva stringe o allarga
        out.append({"nome": nome, "regola": regola, "minimo": LARGHEZZE[regola], "largo": round(sum(lati), 1)})
    return out


def callable_salita(nome):
    return nome in ("via dei carri, svolta", "via dei carri", "via dei carri, bassa", "ponte", "scala lunga", "scala alta", "scala del guado", "gradini della piazza", "gradini del pesce", "rampa della porta")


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
            "larghezze": [{"nome": n, "minimo": LARGHEZZE[q], "punto": dove(p), "gradi": round(math.degrees(math.atan2(dz, dx) + gradi_curva(p[0], p[2])), 1)} for n, q, p, (dx, dz) in MISURE],
        }
        sagome = {"fermi": [[*dove(p), round(math.degrees(math.atan2(-dx, -dz)), 1)] for p, (dx, dz) in SAGOME["fermi"]], "vanno": [[dove(p) for p in v] for v in SAGOME["vanno"]], "carretto": [dove(p) for p in SAGOME["carretto"]]}
        (A.DATI / "cittadina_sagome.json").write_text(json.dumps(sagome, separators=(",", ":"), ensure_ascii=False))
        (A.DATI / "cittadina_grigio.json").write_text(json.dumps(dati, separators=(",", ":"), ensure_ascii=False))
