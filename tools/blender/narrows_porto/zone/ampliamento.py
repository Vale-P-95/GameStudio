"""Le tre zone mancanti del porto in grigio: molo vecchio, saline di levante, ciglio con il mulino (D-087).

    python3 tools/blender/narrows_porto/zone/ampliamento.py            scrive ampliamento_grigio.json
    python3 .../ampliamento.py viste CARTELLA [molo saline ciglio, o molo:13]     rende le viste (serve bpy)

Scrive un file suo, accanto a zone_grigio.json, che non viene toccato. Misure in metri del gioco:
x est, y in alto, z sud; 0 = sabbia con la bassa marea.
"""
import json
import math
import sys
from pathlib import Path

RADICE = Path(__file__).resolve().parents[4]
DATI = RADICE / "src/levels/narrows_porto/data"
FONDO = -6.0
pezzi = []


def prisma(nome, materiale, punti, y0, y1, zona):
    """Solido verticale su un contorno (x, z). y1 puo' essere una funzione di (x, z): cima inclinata."""
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(punti, punti[1:] + punti[:1]))
    if area > 0:
        punti = punti[::-1]
    n = len(punti)
    cima = y1 if callable(y1) else (lambda _x, _z: y1)
    vertici = [(x, y0, z) for x, z in punti] + [(x, cima(x, z), z) for x, z in punti]
    facce = [list(range(n))[::-1], list(range(n, 2 * n))]
    facce += [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
    pezzi.append({"nome": nome, "materiale": materiale, "zona": zona, "v": vertici, "f": facce})


def scatola(nome, materiale, x0, y0, z0, x1, y1, z1, zona):
    prisma(nome, materiale, [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], y0, y1, zona)


def trave(nome, materiale, a, b, lato, zona, alto=None):
    """Trave quadra fra due punti."""
    d = [q - p for p, q in zip(a, b)]
    lung = math.sqrt(sum(c * c for c in d))
    d = [c / lung for c in d]
    su = (0, 1, 0) if abs(d[1]) < 0.95 else (1, 0, 0)
    u = [d[1] * su[2] - d[2] * su[1], d[2] * su[0] - d[0] * su[2], d[0] * su[1] - d[1] * su[0]]
    k = math.sqrt(sum(c * c for c in u))
    u = [c / k for c in u]
    w = [u[1] * d[2] - u[2] * d[1], u[2] * d[0] - u[0] * d[2], u[0] * d[1] - u[1] * d[0]]
    h, g = lato / 2, (alto or lato) / 2
    v = [tuple(p[i] + su_ * h * u[i] + sw * g * w[i] for i in range(3)) for p in (a, b) for su_, sw in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    f = [[0, 1, 2, 3], [7, 6, 5, 4]] + [[i, 4 + i, 4 + (i + 1) % 4, (i + 1) % 4] for i in range(4)]
    pezzi.append({"nome": nome, "materiale": materiale, "zona": zona, "v": v, "f": f})


def tronco(nome, materiale, cx, cz, r0, r1, y0, y1, zona, n=16):
    v = [(cx + r * math.cos(2 * math.pi * i / n), y, cz + r * math.sin(2 * math.pi * i / n)) for r, y in ((r0, y0), (r1, y1)) for i in range(n)]
    f = [list(range(n)), list(range(n, 2 * n))[::-1]] + [[i, n + i, n + (i + 1) % n, (i + 1) % n] for i in range(n)]
    pezzi.append({"nome": nome, "materiale": materiale, "zona": zona, "v": v, "f": f})


def fascia(punti, sinistra, destra):
    """Contorno di una striscia lungo una spezzata, da `sinistra` a `destra` metri dall'asse."""
    def lato(s):
        out = []
        for i, p in enumerate(punti):
            a, b = punti[max(i - 1, 0)], punti[min(i + 1, len(punti) - 1)]
            dx, dz = b[0] - a[0], b[1] - a[1]
            k = math.hypot(dx, dz)
            out.append((p[0] - dz / k * s, p[1] + dx / k * s))
        return out
    return lato(sinistra) + lato(destra)[::-1]


def scala(nome, materiale, a, b, largo, y0, y1, piede, zona):
    """Gradini dal punto a (quota y0) al punto b (quota y1), pieni fino a `piede`."""
    n = max(2, round(abs(y1 - y0) / 0.17))
    for i in range(n):
        p, q = ((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in (i / n, (i + 1) / n))
        y = y0 + (y1 - y0) * ((i + 1) / n if y1 > y0 else i / n)
        prisma(nome, materiale, fascia([p, q], -largo / 2, largo / 2), piede, y, zona)


# ---------- 1. molo vecchio ----------
ASSE = [(46.0, 13.0), (46.0, 24.0), (38.0, 38.0), (22.0, 47.0), (7.0, 49.0)]
CIMA = 2.6


def molo():
    z = "molo"
    scala("gradini del molo", "piano", (46, 8.5), (46, 13), 4.4, 0.1, CIMA, -2, z)
    a = (22 + (38 - 22) * 0.42, 47 - 9 * 0.42)  # il tratto crollato: 1,8 m
    b = (22 + (38 - 22) * 0.32, 47 - 9 * 0.32)
    for nome, asse in (("molo, radice", ASSE[:3] + [a]), ("molo, braccio", [b] + ASSE[3:])):
        prisma(nome, "piano", fascia(asse, -2.3, 2.3), FONDO, CIMA, z)
        prisma(nome + " parapetto", "muro", fascia(asse, -3.5, -2.3), FONDO, CIMA + 1.35, z)
        prisma(nome + " scogliera", "roccia", fascia(asse, -6.2, -3.5), FONDO, 0.9, z)
    prisma("tratto crollato", "roccia", fascia([a, b], -3.2, 2.0), FONDO, 0.4, z)
    tronco("testa del molo", "piano", 3.0, 49.3, 5.2, 4.9, FONDO, CIMA + 0.02, z)
    prisma("parapetto della testa", "muro", [(3 + r * math.cos(t), 49.3 + r * math.sin(t)) for r, rng in ((4.9, range(0, 11)), (3.8, range(10, -1, -1))) for t in [0.35 + 2.6 * i / 10 for i in rng]], CIMA, CIMA + 1.35, z)
    # il segnale: palo con cesto di ferro su un dado di pietra
    scatola("dado del segnale", "muro", 2.1, CIMA, 49.2, 3.5, CIMA + 0.9, 50.6, z)
    trave("palo del segnale", "legno", (2.8, CIMA + 0.9, 49.9), (2.8, CIMA + 4.6, 49.9), 0.28, z)
    tronco("cesto del fuoco", "ferro", 2.8, 49.9, 0.28, 0.42, CIMA + 4.6, CIMA + 5.15, z, 8)
    for i in range(6):
        trave("piolo del segnale", "legno", (2.5, CIMA + 1.3 + 0.5 * i, 49.9), (3.1, CIMA + 1.3 + 0.5 * i, 49.9), 0.06, z)
    # masso da scavalcare, a tutta larghezza
    prisma("blocco caduto", "roccia", fascia([(43.0, 29.2), (42.4, 30.3)], -2.3, 2.3), CIMA, CIMA + 0.9, z)
    # attracco sul lato del porto: bitte, scala nell'acqua, parabordi
    for x in (20.0, 16.0, 12.0, 8.5):
        zc = 47 + (22 - x) / 15 * 2 - 1.75
        tronco("bitta di pietra", "muro", x, zc, 0.24, 0.3, CIMA, CIMA + 0.6, z, 8)
        trave("parabordo", "legno", (x - 1.0, -1.2, zc - 0.62), (x - 1.0, CIMA, zc - 0.62), 0.26, z)
    scala("scala d'attracco", "piano", (10.9, 45.6), (5.4, 46.2), 1.3, -0.5, CIMA, FONDO, z)
    # merci in attesa: ardesia in piedi, sacchi di sale su bancale sotto tela
    for i in range(3):
        scatola("lastre d'ardesia", "tetto", 17.2 + 1.1 * i, CIMA, 48.0, 18.1 + 1.1 * i, CIMA + 0.75, 48.9, z)
    scatola("sacchi di sale sotto tela", "vela", 12.6, CIMA, 48.5, 15.0, CIMA + 1.0, 49.7, z)
    # riparo nel parapetto
    c = fascia([(36.3, 39.1), (33.4, 40.7)], -3.9, -1.3)
    prisma("riparo del guardiano", "muro", c, CIMA, CIMA + 2.1, z)
    prisma("riparo del guardiano tetto", "tetto", fascia([(36.6, 38.9), (33.1, 40.9)], -4.1, -1.0), CIMA + 2.1, CIMA + 2.3, z)
    prisma("porta del riparo", "buio", fascia([(35.4, 39.6), (34.4, 40.15)], -1.35, -1.25), CIMA, CIMA + 1.9, z)


# ---------- 2. saline ----------
SALE = 1.2


def saline():
    z = "saline"
    riva = [(94, -46), (104, -47), (112, -42), (117, -30), (118.5, -14), (114, -2), (106, 6), (94, 9), (84, 8), (76, 2), (76, -9), (84, -14), (94, -24)]
    vasche = {"vasca di decantazione": (106, -20, 113, -12.5), "vasca seconda": (106, -30, 113, -22), "vasca terza": (97, -30, 104, -22), "vasca del sale": (97, -20, 104, -12.5)}
    prisma("piattaforma delle saline", "roccia", riva, FONDO, SALE - 0.3, z)
    # il piano e' la piattaforma meno le vasche: strisce attorno
    strisce = [[(94, -46), (104, -47), (112, -42), (117, -30), (94, -30)], [(94, -30), (97, -30), (97, -12.5), (94, -12.5)], [(104, -30), (106, -30), (106, -12.5), (104, -12.5)],
               [(113, -30), (117, -30), (118.5, -14), (118, -12.5), (113, -12.5)], [(97, -22), (104, -22), (104, -20), (97, -20)], [(106, -22), (113, -22), (113, -20), (106, -20)],
               [(86, -12.5), (118, -12.5), (114, -2), (106, 6), (94, 9), (84, 8), (76, 2), (76, -9), (84, -14)], [(84, -14), (86, -12.5), (94, -12.5), (94, -24)]]
    for s in strisce:
        prisma("piano delle saline", "roccia", s, SALE - 0.3, SALE, z)
    for n, (x0, z0, x1, z1) in vasche.items():
        scatola(n, "sale" if n == "vasca del sale" else "acqua", x0, SALE - 0.3, z0, x1, SALE - 0.12, z1, z)
        for s in ((x0 - .25, z0 - .25, x1 + .25, z0), (x0 - .25, z1, x1 + .25, z1 + .25), (x0 - .25, z0, x0, z1), (x1, z0, x1 + .25, z1)):
            scatola("cordolo della vasca", "muro", s[0], SALE - .3, s[1], s[2], SALE + 0.12, s[3], z)
    # pozzo di mare con la pertica a bilanciere e il canale di legno
    for s in ((115.1, -17.4, 117.3, -17), (115.1, -15.2, 117.3, -14.8), (115.1, -17, 115.5, -15.2), (116.9, -17, 117.3, -15.2)):
        scatola("bocca del pozzo di mare", "muro", s[0], SALE - .3, s[1], s[2], SALE + 0.55, s[3], z)
    scatola("acqua del pozzo", "acqua", 115.5, SALE - .3, -17, 116.9, SALE + 0.05, -15.2, z)
    trave("forca del bilanciere", "legno", (115.9, SALE, -12.6), (115.9, SALE + 2.6, -12.6), 0.24, z)
    trave("pertica del bilanciere", "legno", (116.2, SALE + 4.2, -16.1), (115.75, SALE + 1.2, -10.4), 0.15, z)
    tronco("contrappeso", "roccia", 115.75, -10.5, 0.33, 0.33, SALE + 0.8, SALE + 1.4, z, 8)
    trave("corda del secchio", "corda", (116.2, SALE + 4.2, -16.1), (116.2, SALE + 0.9, -16.1), 0.05, z)
    trave("canale di legno", "legno", (115.1, SALE + 0.5, -16.1), (112.6, SALE + 0.3, -16.1), 0.3, z)
    # aia di lavoro e mucchi di sale a scolare
    scatola("aia del sale", "piano", 93.5, SALE, -8.5, 106, SALE + 0.05, 3.5, z)
    for x in (95.3, 97.9, 100.5):
        tronco("mucchio di sale", "sale", x, -10.6, 0.95, 0.05, SALE, SALE + 1.0, z)
    # casa della salamoia: pentola di ferro, focolare, camino
    x0, z0, x1, z1 = 82, -8, 90.5, -2
    for s in ((x0, z0, x1, z0 + .55), (x0, z1 - .55, x1, z1), (x0, z0 + .55, x0 + .55, z1 - .55), (x1 - .55, z0 + .55, x1, -6.1), (x1 - .55, -4.1, x1, z1 - .55)):
        scatola("casa della salamoia", "muro", s[0], SALE, s[1], s[2], SALE + 2.9, s[3], z)
    scatola("casa della salamoia", "muro", x1 - .55, SALE + 2.35, -6.1, x1, SALE + 2.9, -4.1, z)
    m = (z0 + z1) / 2
    for a, b in ((z0 - .4, m), (z1 + .4, m)):
        v = [(x0 - .3, SALE + 2.75, a), (x1 + .3, SALE + 2.75, a), (x1 + .3, SALE + 5.0, b), (x0 - .3, SALE + 5.0, b)]
        v += [(x, y + 0.16, q) for x, y, q in v]
        pezzi.append({"nome": "casa della salamoia tetto", "materiale": "tetto", "zona": z, "v": v, "f": [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]]})
    for x in (x0 + 0.05, x1 - 0.48):
        pezzi.append({"nome": "timpano", "materiale": "muro", "zona": z, "v": [(x + d, y, q) for d in (0, .45) for y, q in ((SALE + 2.9, z0), (SALE + 2.9, z1), (SALE + 5.0, m))], "f": [[0, 1, 2], [5, 4, 3], [0, 3, 4, 1], [1, 4, 5, 2], [2, 5, 3, 0]]})
    scatola("camino", "muro", x0 - .5, SALE, m - .8, x0 + .9, SALE + 7.2, m + .8, z)
    for i in range(3):
        scatola("fascine di ginestrone", "legno", 83.2 + 2.1 * i, SALE, -11.2, 85.0 + 2.1 * i, SALE + 1.25, -9.9, z)
    # sentiero a mare verso la spiaggia
    prisma("sentiero a mare", "roccia", fascia([(77, 2), (66, 4.5), (56, 7.5), (48.3, 9)], -1.7, 1.7), FONDO, lambda x, _z: 0.1 + 1.1 * max(0, min(1, (x - 48) / 28)), z)
    # dal portone della pineta: tre rampe con due ripiani
    prisma("spalla della scala", "roccia", [(94, -68), (100.6, -68), (100.6, -40.6), (94, -40.6)], FONDO, 15.5, z)
    prisma("ripiano del portone", "piano", [(90.8, -62.5), (100.6, -62.5), (100.6, -58), (90.8, -58)], 15, 24, z)
    scala("scala delle saline, alta", "piano", (99, -58), (99, -44), 2.4, 24, 16.5, 10, z)
    scatola("primo ripiano", "piano", 97.8, 8, -44, 103.4, 16.5, -41.2, z)
    prisma("spalla della scala", "roccia", [(100.6, -61), (103.6, -61), (103.6, -41.2), (100.6, -41.2)], FONDO, 8.6, z)
    scala("scala delle saline, media", "piano", (102.2, -44), (102.2, -58), 2.4, 16.5, 9, 7, z)
    scatola("secondo ripiano", "piano", 101, FONDO, -60.8, 106.9, 9, -58, z)
    scala("scala delle saline, bassa", "piano", (105.6, -58), (105.6, -43.4), 2.4, 9, SALE, FONDO, z)
    for s in ((100.2, 16.5, -58, 100.5, None, -44),):
        prisma("muretto della scala", "muro", [(s[0], s[2]), (s[3], s[2]), (s[3], s[5]), (s[0], s[5])], 12, lambda _x, q: 24.9 - 7.5 * (q + 58) / 14, z)
    prisma("muretto della scala", "muro", [(103.4, -58), (103.7, -58), (103.7, -44), (103.4, -44)], 6, lambda _x, q: 9.9 + 7.5 * (q + 58) / 14, z)
    prisma("muretto della scala", "muro", [(106.8, -58), (107.1, -58), (107.1, -43.4), (106.8, -43.4)], FONDO, lambda _x, q: 9.9 - 7.8 * (q + 58) / 14.6, z)
    scatola("muretto del ripiano", "muro", 100.3, 24, -62.5, 100.6, 24.9, -58, z)


# ---------- 3. ciglio, mulino, brughiera ----------
ALTO = 34.0
MULINO = (53.0, -66.5)


def ciglio():
    z = "ciglio"
    # rampa tagliata nel fianco, aperta verso la pineta
    prisma("sentiero del ciglio", "roccia", [(66, -68.2), (92, -68.2), (92, -65.6), (66, -65.6)], 20, lambda x, _z: 24 + 10 * (x - 66) / 26, z)
    prisma("arrivo del sentiero", "roccia", [(92, -70), (95.5, -70), (95.5, -65.6), (92, -65.6)], 20, ALTO, z)
    prisma("muretto del sentiero", "muro", [(70, -65.9), (95.5, -65.9), (95.5, -65.6), (70, -65.6)], 22, lambda x, _z: 24.8 + 10 * min(1, (x - 66) / 26), z)
    # parete da scalare con la sosta a meta'
    scatola("sosta della parete", "roccia", 60, 26, -64.5, 62.2, 28.9, -61.5, z)
    for i in range(10):
        q = -62.5 - 0.5 * (i % 2)
        if i != 5:
            scatola("appiglio del ciglio", "muro", 59.9, 23.8 + i * 1.0, q - .35, 60.28, 23.95 + i * 1.0, q + .35, z)
    cx, cz = MULINO
    tronco("basamento del mulino", "piano", cx, cz, 5.0, 4.9, ALTO - .5, ALTO + 0.35, z, 24)
    tronco("torre del mulino", "intonaco", cx, cz, 3.3, 2.55, ALTO + 0.35, ALTO + 8.6, z, 24)
    tronco("cappello del mulino", "tetto", cx, cz, 2.95, 0.25, ALTO + 8.6, ALTO + 11.6, z, 24)
    u = (-math.sin(math.radians(35)), math.cos(math.radians(35)))  # le pale guardano a sud-ovest, da dove viene il vento
    w = (-u[1], u[0])
    mozzo = (cx + u[0] * 3.9, ALTO + 9.5, cz + u[1] * 3.9)
    trave("albero delle pale", "legno", (cx, ALTO + 9.3, cz), mozzo, 0.42, z)
    for k in range(4):
        t = math.radians(28 + 90 * k)
        d = (w[0] * math.cos(t), math.sin(t), w[1] * math.cos(t))
        e = (-w[0] * math.sin(t), math.cos(t), -w[1] * math.sin(t))
        punta = tuple(mozzo[i] + d[i] * 6.0 for i in range(3))
        trave("braccio della pala", "legno", mozzo, punta, 0.2, z)
        q = [tuple(mozzo[i] + d[i] * r + e[i] * s for i in range(3)) for r, s in ((1.3, 0.1), (5.9, 0.1), (5.9, 1.6), (1.3, 1.6))]
        dietro = [(p[0] - u[0] * .05, p[1], p[2] - u[1] * .05) for p in q]
        pezzi.append({"nome": "tela della pala", "materiale": "vela", "zona": z, "v": q + dietro, "f": [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]]})
    # la coda che gira il cappello verso il vento, con il suo cerchio di paletti
    trave("coda del cappello", "legno", (cx - u[0] * 2.6, ALTO + 9.0, cz - u[1] * 2.6), (cx - u[0] * 6.6, ALTO + 1.0, cz - u[1] * 6.6), 0.26, z)
    for i in range(10):
        t = 2 * math.pi * i / 10
        tronco("paletto d'ancoraggio", "muro", cx + 7.4 * math.cos(t), cz + 7.4 * math.sin(t), 0.16, 0.14, ALTO - .2, ALTO + 0.6, z, 8)
    a = math.radians(-55)
    px, pz = cx + 3.25 * math.cos(-a), cz + 3.25 * math.sin(-a)
    scatola("porta del mulino", "buio", px - .55, ALTO + .35, pz - .25, px + .55, ALTO + 2.5, pz + .3, z)
    # paranco dei sacchi sopra la strada della locanda
    for x in (32.0, 34.4):
        trave("montante del paranco", "legno", (x, ALTO, -58.2), (x, ALTO + 3.0, -58.2), 0.28, z)
        trave("braccio del paranco", "legno", (x, ALTO + 2.9, -60.5), (x, ALTO + 2.9, -54.4), 0.26, z)
        trave("saetta del paranco", "legno", (x, ALTO + 1.0, -58.2), (x, ALTO + 2.8, -56.3), 0.18, z)
    trave("traversa del paranco", "legno", (31.7, ALTO + 2.9, -54.6), (34.7, ALTO + 2.9, -54.6), 0.24, z)
    trave("verricello", "legno", (31.8, ALTO + 1.0, -58.6), (34.6, ALTO + 1.0, -58.6), 0.42, z)
    trave("corda del paranco", "corda", (33.2, ALTO + 2.8, -54.6), (33.2, 24.9, -54.6), 0.06, z)
    tronco("sacco al gancio", "vela", 33.2, -54.6, 0.3, 0.3, 24.1, 24.95, z, 10)
    for i in range(3):
        scatola("sacchi di grano", "vela", 36.2 + .9 * i, ALTO, -59.6, 36.95 + .9 * i, ALTO + .5, -58.5, z)
    # muro delle api: nicchie a sud, al riparo dal vento
    scatola("muro delle api", "muro", 66, ALTO, -81.4, 78, ALTO + 2.0, -80.5, z)
    for i in range(6):
        x = 67.3 + 1.9 * i
        scatola("nicchia", "buio", x - .4, ALTO + .6, -80.55, x + .4, ALTO + 1.45, -80.45, z)
        tronco("arnia di paglia", "vela", x, -80.45, 0.3, 0.16, ALTO + .6, ALTO + 1.15, z, 10)
    for n, p in (("muretto del ciglio", [(36.5, -57.0), (58.5, -57.0)]), ("muretto del ciglio, pineta", [(61, -69.2), (90, -69.2)])):
        prisma(n, "muro", fascia(p, -.3, .3), ALTO, ALTO + 0.75, z)
    for x, q, r in ((84, -78, 1.5), (86.5, -80, 1.1), (62, -84, 1.8), (44, -72, 1.4), (40, -80, 2.0), (74, -86, 1.3)):
        tronco("ginestrone", "verde", x, q, r, r * .55, ALTO - .1, ALTO + r * .9, z, 9)
    scatola("fascine da calare", "legno", 80, ALTO, -75.6, 82.4, ALTO + 1.0, -74.4, z)
    for p in ([(93.5, -69), (90, -73.5), (80, -77), (68, -75), (61, -70)], [(59, -66.5), (61, -70)], [(47.5, -65.5), (40, -62), (34, -60)]):
        prisma("sentiero della brughiera", "sabbia", fascia(p, -.9, .9), ALTO - .2, ALTO + 0.04, z)


PERCORSI = {
    "Molo: dalla spiaggia alla testa": [(38, 0, 7), (46, 0, 8.5), (46, 2.6, 13), (46, 2.6, 24), (38, 2.6, 38), (22, 2.6, 47), (4, 2.6, 48)],
    "Saline: dal portone alla spiaggia": [(88, 24, -60), (99, 24, -60), (99, 24, -58), (99, 16.5, -44), (102.2, 16.5, -42.6), (102.2, 16.5, -44), (102.2, 9, -58), (105.6, 9, -59.4), (105.6, 9, -58), (105.6, 1.2, -43.4), (105, 1.2, -11), (99, 1.2, -3), (92.5, 1.2, 1), (77, 1.2, 2), (66, .8, 4.5), (56, .4, 7.5), (46, 0, 8.5), (38, 0, 7)],
    "Ciglio: dalla pineta al mulino e alla locanda": [(64, 23, -60), (66, 24, -67), (92, 34, -67), (90, 34, -73.5), (80, 34, -77), (68, 34, -75), (61, 34, -70), (58, 34, -65), (47.5, 34, -65.5), (34, 34, -60), (33.2, 23.5, -54.6)],
}


def costruisci():
    molo()
    saline()
    ciglio()


def triangoli(faccia, v):
    """Triangola una faccia anche concava, tagliando un orecchio alla volta sul piano orizzontale."""
    if len(faccia) < 5:
        return [(faccia[0], faccia[k], faccia[k + 1]) for k in range(1, len(faccia) - 1)]
    def lato(a, b, c):
        return (v[b][0] - v[a][0]) * (v[c][2] - v[a][2]) - (v[b][2] - v[a][2]) * (v[c][0] - v[a][0])
    f, fuori = list(faccia), []
    verso = 1 if sum(v[a][0] * v[b][2] - v[b][0] * v[a][2] for a, b in zip(f, f[1:] + f[:1])) > 0 else -1
    while len(f) > 3:
        for i in range(len(f)):
            a, b, c = f[i - 1], f[i], f[(i + 1) % len(f)]
            if lato(a, b, c) * verso <= 1e-9:
                continue
            if not any(min(lato(a, b, p) * verso, lato(b, c, p) * verso, lato(c, a, p) * verso) > 1e-9 for p in f if p not in (a, b, c)):
                fuori.append((a, b, c))
                f.pop(i)
                break
        else:
            f.pop(next((i for i in range(len(f)) if abs(lato(f[i - 1], f[i], f[(i + 1) % len(f)])) <= 1e-9), 0))
    return fuori + [tuple(f)]


def scrivi():
    lung = {n: round(sum(math.dist(a, b) for a, b in zip(p, p[1:])), 1) for n, p in PERCORSI.items()}
    fuori = [{"nome": p["nome"], "materiale": p["materiale"], "zona": p["zona"], "vertici": [round(c, 3) for v in p["v"] for c in v],
              "facce": [i for f in p["f"] for t in triangoli(f, p["v"]) for i in t]} for p in pezzi]
    json.dump({"generato_da": "tools/blender/narrows_porto/zone/ampliamento.py", "pezzi": fuori, "percorsi": PERCORSI, "lunghezze": lung}, open(DATI / "ampliamento_grigio.json", "w"), separators=(",", ":"))
    for n, v in lung.items():
        print(f"{n}: {v} m, {v / 6:.0f} s di corsa")


VISTE = {  # occhio, bersaglio, obiettivo (mm), posizione della sagoma di 1,75 m
    "molo": [((-1.2, 5.3, 53.4), (22, 7.5, 2), 20, (1.6, 2.6, 48.2)), ((40, 26, 84), (18, 0, 20), 26, None), ((23.5, 5.0, 45.4), (6, 2.6, 48.6), 22, (18.6, 2.6, 46.9)), ((24.3, 5.0, 46.9), (40, 3.0, 36.6), 24, (27.2, 2.6, 44.6))],
    "saline": [((102.6, 19.0, -43.6), (104, 1, -11), 24, None), ((140, 32, 22), (98, 3, -20), 30, None), ((107.5, 3.4, 5.5), (88, 3.0, -9), 22, (101.5, 1.25, -.5)), ((111.5, 3.3, -6.6), (113, 2.4, -22), 22, (113.8, 1.2, -11.2))],
    "ciglio": [((75.5, 37.4, -79.0), (52, 39.0, -65), 20, (69.3, 34, -75.6)), ((18, 66, -22), (62, 30, -72), 28, None), ((42.5, 36.4, -63.5), (31.5, 33.5, -56), 20, (37.6, 34, -61.2)), ((75.5, 36.4, -72.5), (71, 34.8, -81), 22, (74, 34, -76.3))],
}
TINTE = {"legno": (.33, .2, .1), "roccia": (.3, .29, .27), "muro": (.56, .5, .42), "piano": (.5, .46, .38), "tetto": (.16, .2, .27), "sabbia": (.62, .5, .3), "vela": (.66, .42, .14), "aiuola": (.2, .3, .1),
         "acqua": (.1, .33, .36), "sale": (.9, .9, .88), "ferro": (.05, .05, .05), "corda": (.5, .4, .22), "buio": (.02, .02, .02), "intonaco": (.72, .66, .55), "verde": (.17, .27, .08), "uomo": (.05, .2, .8), "mare": (.05, .2, .24), "erba": (.3, .33, .14)}


def viste(cartella, quali):
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    mat = {}
    for n, c in TINTE.items():
        m = bpy.data.materials.new(n)
        m.use_nodes = True
        m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*c, 1)
        m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.15 if n in ("mare", "acqua") else 0.9
        mat[n] = m

    def corpo(nome, v, f, m):
        me = bpy.data.meshes.new(nome)
        me.from_pydata([(x, -z, y) for x, y, z in v], [], f)
        me.materials.append(mat[m])
        o = bpy.data.objects.new(nome, me)
        s.collection.objects.link(o)
        return o

    for p in json.load(open(DATI / "zone_grigio.json"))["pezzi"]:
        m = p.get("materiale")
        if m not in mat or p["nome"].startswith("masso della spiaggia") and (p["scatola"][0] if "scatola" in p else min(p["vertici"][0::3])) > 33:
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
    for p in pezzi:
        corpo(p["nome"], p["v"], p["f"], p["materiale"])
    corpo("mare", [(-900, -.3, -900), (900, -.3, -900), (900, -.3, 900), (-900, -.3, 900)], [[3, 2, 1, 0]], "mare")
    w = bpy.data.worlds.new("cielo")
    s.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (.62, .76, .92, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.75
    l = bpy.data.lights.new("sole", "SUN")
    l.energy, l.angle = 3.2, 0.02
    o = bpy.data.objects.new("sole", l)
    o.rotation_euler = (math.radians(48), 0, math.radians(-38))
    s.collection.objects.link(o)
    s.render.engine = "CYCLES"
    s.cycles.samples, s.cycles.use_denoising = 12, False
    s.cycles.max_bounces = 2
    s.view_settings.view_transform = "Standard"
    s.render.resolution_x, s.render.resolution_y = 1280, 720
    from mathutils import Vector
    for q in quali:
        q, _, soli = q.partition(":")
        for i, (occhio, verso, mm, uomo) in enumerate(VISTE[q]):
            if soli and str(i + 1) not in soli:
                continue
            cam = bpy.data.cameras.new("c")
            cam.lens, cam.clip_end = mm, 3000
            c = bpy.data.objects.new("c", cam)
            s.collection.objects.link(c)
            a, b = (Vector((p[0], -p[2], p[1])) for p in (occhio, verso))
            c.location, c.rotation_euler = a, (b - a).to_track_quat("-Z", "Y").to_euler()
            s.camera = c
            figura = None
            if uomo:
                x, y, z = uomo
                v = [(x + dx, y + h, z + dz) for h in (0, 1.75) for dx, dz in ((-.2, -.2), (.2, -.2), (.2, .2), (-.2, .2))]
                figura = corpo("uomo", v, [[0, 1, 2, 3], [7, 6, 5, 4]] + [[k, 4 + k, 4 + (k + 1) % 4, (k + 1) % 4] for k in range(4)], "uomo")
            s.render.filepath = f"{cartella}/{q}_{i + 1}.png"
            bpy.ops.render.render(write_still=True)
            if figura:
                bpy.data.objects.remove(figura)


if __name__ == "__main__":
    costruisci()
    if len(sys.argv) > 2 and sys.argv[1] == "viste":
        viste(sys.argv[2], sys.argv[3:] or list(VISTE))
    else:
        scrivi()
