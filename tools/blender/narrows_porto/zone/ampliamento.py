"""Le tre zone mancanti del porto in grigio: molo vecchio, saline di levante, ciglio con il mulino (D-087).

    python3 tools/blender/narrows_porto/zone/ampliamento.py            scrive ampliamento_grigio.json
    python3 .../ampliamento.py mare                                   scrive ampliamento_mare.bin e ampliamento_sponde.bin
    python3 .../ampliamento.py viste CARTELLA [molo saline ciglio, o molo:13]     rende le viste (serve bpy)

Scrive file suoi, accanto a quelli delle zone, che non vengono toccati: li unisce narrows_wider.gd. Misure in metri del gioco:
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


def prisma(nome, materiale, punti, y0, y1, zona, **altro):
    """Solido verticale su un contorno (x, z). y1 puo' essere una funzione di (x, z): cima inclinata.

    Senza materiale ferma o regge il corpo e non si vede."""
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(punti, punti[1:] + punti[:1]))
    if area > 0:
        punti = punti[::-1]
    n = len(punti)
    cima = y1 if callable(y1) else (lambda _x, _z: y1)
    vertici = [(x, y0, z) for x, z in punti] + [(x, cima(x, z), z) for x, z in punti]
    facce = [list(range(n))[::-1], list(range(n, 2 * n))]
    facce += [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
    giri = [(b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0]) for a, b, c in zip(punti, punti[1:] + punti[:1], punti[2:] + punti[:2])]
    concavo = min(giri) < -1e-6 and max(giri) > 1e-6
    pezzi.append({"nome": nome, "materiale": materiale, "zona": zona, "v": vertici, "f": facce, "concavo": concavo, **altro})


def muretto(nome, punti, sinistra, destra, y0, piano, zona, alto=1.0):
    """Muretto che non si scavalca: alto un metro, piu' trenta centimetri che fermano il corpo e non si vedono."""
    base = piano if callable(piano) else (lambda _x, _z: piano)
    for a, b in zip(punti, punti[1:]):
        c = fascia([a, b], sinistra, destra)
        prisma(nome, "muro", c, y0, lambda x, q: base(x, q) + alto, zona)
        prisma("ferma al parapetto", None, c, y0, lambda x, q: base(x, q) + max(alto, 1.3), zona)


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
    """Gradini dal punto a (quota y0) al punto b (quota y1), pieni fino a `piede`.

    Li trovano solo i piedi: il corpo va sul piano liscio che ne tocca gli spigoli (esporta.py)."""
    n = max(2, round(abs(y1 - y0) / 0.17))
    if y1 < y0:
        a, b, y0, y1 = b, a, y1, y0
    lungo = math.dist(a, b)
    ux, uz = (b[0] - a[0]) / lungo, (b[1] - a[1]) / lungo
    def dove(t):
        return a[0] + ux * lungo * t, a[1] + uz * lungo * t
    prisma("piano di " + nome, None, fascia([dove(-1 / n), dove(1 - 1 / n)], -largo / 2, largo / 2), piede,
           lambda x, z: y0 + (y1 - y0) * (((x - a[0]) * ux + (z - a[1]) * uz) / lungo + 1 / n), zona)
    prisma("piano di " + nome, None, fascia([dove(1 - 1 / n), b], -largo / 2, largo / 2), piede, y1, zona)
    for i in range(n):
        p, q = ((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in (i / n, (i + 1) / n))
        prisma(nome, materiale, fascia([p, q], -largo / 2, largo / 2), piede, y0 + (y1 - y0) * (i + 1) / n, zona, gradino=True)


# ---------- 1. molo vecchio ----------
# braccio, testa e gancio stanno 12 m piu' al largo di come erano nati: cosi' entra una cocca di 23 m (D-146)
ASSE = [(46.0, 13.0), (46.0, 36.0), (38.0, 50.0), (22.0, 59.0), (7.0, 61.0)]
CIMA = 2.6
# il gancio: la punta sta 16 m a nord del centro della testa, contro l'onda di ponente (D-136)
GANCIO = [(1.5, 58.5), (1.5, 45.3)]
TESTA = (3.0, 61.3)
SEGNALE = (0.2, 46.5)
BITTE_GANCIO = [(2.85, 54.5), (2.85, 49.5)]  # da qui si tira dentro la nave a forza di cavi, girata la punta
ROTTO = [(22 + 16 * t, 59 - 9 * t) for t in (0.42, 0.32)]  # il tratto crollato: 1,8 m, di qua e di la'
CANALE = [(-16.0, 46.0), (-8.0, 37.0), (1.5, 33.5), (12.0, 37.0), (16.0, 47.0)]  # la rotta delle navi attorno alla punta: qui si draga
ACCOSTO = [(14.0, 54.2), (21.0, 53.4)]  # dove la nave sta ferma: con la bassa viva (-1,47) deve restarle sotto acqua (D-141)
# misure che servono anche a molo.py, che ne fa il modello finito
GRADINI = ((46, 8.5), (46, 13), 4.4, 0.1, CIMA)
SCALA_ATTRACCO = ((13.0, 57.35), (5.4, 58.2), 1.3, -1.7, CIMA)  # dal gradino piu' basso, sott'acqua anche con la bassa, al piano
BITTE = [(x, 59 + (22 - x) / 15 * 2 - 1.75) for x in (20.0, 16.0, 12.0, 8.5)]
PARABORDI = [(x, 59 + (22 - x) / 15 * 2 - 2.37) for x in (21.0, 18.0, 14.6)]  # dove accosta la nave, non davanti alla scala
RIPARO = [(36.3, 51.1), (33.4, 52.7)]
BLOCCO = [(42.86, 41.5), (42.46, 42.2)]
PARAPETTO_TESTA = (0.35, 3.65)
GALLEGGIANTI = ((32.0, 48.8), (35.2, 47.0))  # oltre il varco, contro la radice: davanti all'attracco toglievano il posto alla nave
ANELLI = [((30.6, 51.54), (-0.49, -0.87)), ((33.6, 49.89), (-0.49, -0.87))]
LAVORO = (23.3, 59.1)
CARRIOLA = (10.6, 61.2, 0.35)
ARDESIE = [(17.2 + 1.1 * i, 60.0) for i in range(3)]
SALE_SOTTO_TELA = (12.6, 15.0, 60.5, 61.7)


def molo():
    z = "molo"
    scala("gradini del molo", "piano", *GRADINI, -2, z)
    a, b = ROTTO
    for nome, asse in (("molo, radice", ASSE[:3] + [a]), ("molo, braccio", [b] + ASSE[3:])):
        prisma(nome, "piano", fascia(asse, -2.3, 2.3), FONDO, CIMA, z)
        prisma(nome + " parapetto", "muro", fascia(asse, -3.5, -2.3), FONDO, CIMA + 1.35, z)
        prisma(nome + " scogliera", "roccia", fascia(asse, -6.2, -3.5), FONDO, 0.9, z)
    # verso il largo restano i massi, in mezzo il varco e' sott'acqua: chi ci cade torna all'asciutto
    prisma("tratto crollato", "roccia", fascia([a, b], -3.4, -2.3), FONDO, 0.4, z)
    prisma("tratto crollato", "roccia", fascia([a, b], -2.3, 2.0), FONDO, -2.0, z)
    # i massi appesi alle botti, sul lato calmo del varco, seguono il mare: sono nel modello finito (molo.py, old_mole.gd)
    tronco("testa del molo", "piano", *TESTA, 5.2, 4.9, FONDO, CIMA + 0.02, z)
    prisma("parapetto della testa", "muro", [(TESTA[0] + r * math.cos(t), TESTA[1] + r * math.sin(t)) for r, rng in ((4.9, range(0, 11)), (3.8, range(10, -1, -1))) for t in [PARAPETTO_TESTA[0] + 3.3 * i / 10 for i in rng]], CIMA, CIMA + 1.35, z)
    prisma("gancio", "piano", fascia(GANCIO, -2.3, 1.9), FONDO, CIMA, z)
    prisma("gancio parapetto", "muro", fascia(GANCIO, -3.5, -2.3), FONDO, CIMA + 1.35, z)
    prisma("gancio scogliera", "roccia", fascia(GANCIO, -6.2, -3.5), FONDO, 0.9, z)
    for x, zc in BITTE_GANCIO:
        tronco("bitta di pietra", "muro", x, zc, 0.24, 0.3, CIMA, CIMA + 0.6, z, 8)
    # il segnale sta sulla punta, dove si entra: palo con cesto di ferro su un dado di pietra
    sx, sz = SEGNALE
    scatola("dado del segnale", "muro", sx - 0.7, CIMA, sz - 0.7, sx + 0.7, CIMA + 0.9, sz + 0.7, z)
    trave("palo del segnale", "legno", (sx, CIMA + 0.9, sz), (sx, CIMA + 4.6, sz), 0.28, z)
    tronco("cesto del fuoco", "ferro", sx, sz, 0.28, 0.42, CIMA + 4.6, CIMA + 5.15, z, 8)
    for i in range(6):
        trave("piolo del segnale", "legno", (sx - 0.3, CIMA + 1.3 + 0.5 * i, sz), (sx + 0.3, CIMA + 1.3 + 0.5 * i, sz), 0.06, z)
    # masso da scavalcare, a tutta larghezza
    prisma("blocco caduto", "roccia", fascia(BLOCCO, -2.3, 2.3), CIMA, CIMA + 0.9, z)
    # attracco sul lato del porto: bitte, scala nell'acqua, parabordi
    for x, zc in BITTE:
        tronco("bitta di pietra", "muro", x, zc, 0.24, 0.3, CIMA, CIMA + 0.6, z, 8)
    for x, zc in PARABORDI:
        trave("parabordo", "legno", (x, -2.3, zc), (x, CIMA, zc), 0.26, z)
    scala("scala d'attracco", "piano", *SCALA_ATTRACCO, FONDO, z)
    # merci in attesa: ardesia in piedi, sacchi di sale su bancale sotto tela
    for x, zc in ARDESIE:
        scatola("lastre d'ardesia", "tetto", x, CIMA, zc, x + 0.9, CIMA + 0.75, zc + 0.9, z)
    x0, x1, z0, z1 = SALE_SOTTO_TELA
    scatola("sacchi di sale sotto tela", "vela", x0, CIMA, z0, x1, CIMA + 1.0, z1, z)
    # riparo nel parapetto
    c = fascia(RIPARO, -3.9, -1.3)
    prisma("riparo del guardiano", "muro", c, CIMA, CIMA + 2.1, z)
    prisma("riparo del guardiano tetto", "tetto", fascia([(36.6, 50.9), (33.1, 52.9)], -4.1, -1.0), CIMA + 2.1, CIMA + 2.3, z)
    prisma("porta del riparo", "buio", fascia([(35.4, 51.6), (34.4, 52.15)], -1.35, -1.25), CIMA, CIMA + 1.9, z)


# ---------- 2. saline ----------
SALE = 1.2
CORDA = -55.75
MAREA = json.loads((DATI / "harbour_tide.json").read_text())
ALTA_VIVA = round(MAREA["middle"] + MAREA["moon"] + MAREA["sun"], 3)
ASCIUTTO = round(ALTA_VIVA + 0.25, 2)  # il sentiero non va mai sotto
RIVA_SALINE = [(94, -46), (104, -47), (112, -42), (117, -30), (118.5, -14), (114, -2), (106, 6), (94, 9), (84, 8), (76, 2), (76, -9), (84, -14), (94, -24)]
SENTIERO = [(77, 2), (66, 4.5), (56, 7.5), (53, 8.1), (48.3, 9)]
MEZZO_SENTIERO = 2.25  # un carretto e una persona (D-147)
# Le quattro vasche, nell'ordine in cui passa l'acqua: ognuna sta tre centimetri piu' bassa di quella prima, cosi' scende da sola.
# In quella del sale l'acqua resta solo nel pozzetto: il resto e' sale rastrellato.
# x0, z0, x1, z1; pelo dell'acqua; densita' della salamoia (kg/l): il mare e' 1,03, la satura 1,20. Fra due vasche, 3 m di passaggio.
VASCHE = {
    "decantazione": {"lati": (106.7, -19.5, 113.2, -12.0), "pelo": SALE - 0.04, "densita": 1.04},
    "seconda": {"lati": (106.7, -30.5, 113.2, -23.0), "pelo": SALE - 0.07, "densita": 1.09},
    "terza": {"lati": (96.7, -30.5, 103.2, -23.0), "pelo": SALE - 0.10, "densita": 1.15},
    "sale": {"lati": (96.7, -19.5, 103.2, -12.0), "pelo": SALE - 0.24, "densita": 1.20},
}
FONDO_VASCA = SALE - 0.25
CORDOLO, ALTO_CORDOLO = 0.25, 0.12
# il pozzetto della prova: in un angolo di ogni vasca, fondo mezzo metro, con le tre uova legate a un palo. x0, z0, x1, z1 dall'angolo sud-ovest
POZZETTO, FONDO_POZZETTO = (0.35, -1.35, 1.75, -0.35), SALE - 0.62
UOVA = (1.07, 1.13, 1.19)
# le chiuse fra una vasca e l'altra: da dove esce l'acqua a dove entra (x, z), sui fili interni dei cordoli
CHIUSE = [((110.0, -19.5), (110.0, -23.0)), ((106.7, -26.75), (103.2, -26.75)), ((100.0, -23.0), (100.0, -19.5))]
# pozzo di mare: l'alta entra dalla bocca sul mare e la soglia ne trattiene fino a +0,40 quando scende. Da li' si alza col bilanciere
POZZO = (115.5, -17.0, 116.9, -15.2)
SOGLIA, FONDO_POZZO = 0.40, -0.90
BOCCA = (118.3, -16.1)
FORCA, PERNO = (115.9, -12.6), SALE + 2.72
PERTICA = ((116.2, SALE + 4.2, -16.1), (115.75, SALE + 1.2, -10.4))
# la casa del sale, l'aia e le fascine: servono anche a casa_sale.py. Contorni x0, z0, x1, z1; le altezze partono dal piano delle saline
CASA, MURO_CASA, GRONDA_CASA, COLMO_CASA = (82, -8, 90.5, -2), 0.55, 2.75, 5.0
PORTA_CASA = (-6.1, -4.1, 2.35)  # sulla testata di levante: da z a z, alta
CAMINO = (81.5, -5.8, 82.9, -4.2, 7.2)
FOCOLARE = (82.9, -6.2, 86.4, -3.8, 0.55)  # la padella arriva a un metro
FUOCO_CASA = (85.75, 0.06, -5.0)
LUCERNA_CASA = (86.3, 6.6, -5.0)  # da dove esce il vapore della padella
SCOLATOIO = (89.1, -3.35)
AIA = (93.5, -8.5, 106, 3.5)
FASCINE = [(83.2 + 2.1 * i, -11.2, 85.0 + 2.1 * i, -9.9) for i in range(3)]


def quota_sentiero(x, _z=0):
    """Dalla sabbia sale in cinque metri sopra l'alta viva, poi piano fino alle saline."""
    return max(0.1, min(0.1 + (ASCIUTTO - 0.1) * (x - 48) / 5, ASCIUTTO + (SALE - ASCIUTTO) * max(0, x - 54) / 22, SALE))


def pozzetto(vasca):
    x0, _z0, _x1, z1 = vasca["lati"]
    a, b, c, d = POZZETTO
    return x0 + a, z1 + b, x0 + c, z1 + d


def meno(r, buchi):
    """Un rettangolo (x0, z0, x1, z1) meno altri, in rettangoli."""
    fuori = [r]
    for a, b, c, d in buchi:
        nuovi = []
        for x0, z0, x1, z1 in fuori:
            if c <= x0 or a >= x1 or d <= z0 or b >= z1:
                nuovi.append((x0, z0, x1, z1))
                continue
            k0, k1 = max(z0, b), min(z1, d)
            nuovi += [q for q in ((x0, z0, x1, k0), (x0, k1, x1, z1), (x0, k0, max(x0, a), k1), (min(x1, c), k0, x1, k1)) if q[2] - q[0] > 1e-6 and q[3] - q[1] > 1e-6]
        fuori = nuovi
    return fuori


def saline():
    z = "saline"
    vasche = [v["lati"] for v in VASCHE.values()]
    sotto = SALE - 0.7  # fin qui la roccia e' piena; sopra ci sono i vuoti delle vasche
    prisma("piattaforma delle saline", "roccia", RIVA_SALINE, FONDO, sotto, z)
    # il piano e' la piattaforma meno le vasche: un riquadro attorno a loro, e quel che resta ai lati
    q = (94, -30.5, 117, -12)
    for r in meno(q, vasche):
        scatola("piano delle saline", "roccia", r[0], sotto, r[1], r[2], SALE, r[3], z)
    for s in ([(94, -46), (104, -47), (112, -42), (116.79, -30.5), (94, -30.5)], [(117, -30.5), (116.79, -30.5), (117, -30), (118.5, -14), (117.75, -12), (117, -12)],
              [(84.57, -12), (117.75, -12), (114, -2), (106, 6), (94, 9), (84, 8), (76, 2), (76, -9), (84, -14)], [(84, -14), (94, -24), (94, -12), (84.57, -12)]):
        prisma("piano delle saline", "roccia", s, sotto, SALE, z)
    for n, v in VASCHE.items():
        x0, z0, x1, z1 = v["lati"]
        buco = pozzetto(v)
        for r in meno(v["lati"], [buco]):  # il fondo ferma i piedi, l'acqua no
            scatola("fondo della vasca", "sale" if n == "sale" else "piano", r[0], sotto, r[1], r[2], FONDO_VASCA, r[3], z)
        scatola("fondo della vasca", "piano", buco[0], sotto, buco[1], buco[2], FONDO_POZZETTO, buco[3], z)
        k = CORDOLO
        for s in ((x0 - k, z0 - k, x1 + k, z0), (x0 - k, z1, x1 + k, z1 + k), (x0 - k, z0, x0, z1), (x1, z0, x1 + k, z1)):
            scatola("cordolo della vasca", "muro", s[0], SALE - .3, s[1], s[2], SALE + ALTO_CORDOLO, s[3], z)
    for (ax, az), (bx, bz) in CHIUSE:  # la paratoia, sul cordolo da cui l'acqua parte
        lungo = math.dist((ax, az), (bx, bz))
        dx, dz = (bx - ax) / lungo * 0.125, (bz - az) / lungo * 0.125
        px, pz = ax + dx, az + dz
        mx, mz = (0.38, 0.07) if abs(dz) > abs(dx) else (0.07, 0.38)
        scatola("chiusa", "legno", px - mx, SALE, pz - mz, px + mx, SALE + 0.75, pz + mz, z)
    # pozzo di mare con la pertica a bilanciere e il canale di legno
    x0, z0, x1, z1 = POZZO
    for s in ((x0 - .4, z0 - .4, x1 + .4, z0), (x0 - .4, z1, x1 + .4, z1 + .4), (x0 - .4, z0, x0, z1), (x1, z0, x1 + .4, z1)):
        scatola("bocca del pozzo di mare", "muro", s[0], SALE - .3, s[1], s[2], SALE + 0.55, s[3], z)
    scatola("ferma al pozzo", None, x0, SALE, z0, x1, SALE + 1.9, z1, z)  # nel pozzo non si cade
    trave("forca del bilanciere", "legno", (FORCA[0], SALE, FORCA[1]), (FORCA[0], SALE + 2.6, FORCA[1]), 0.24, z)
    trave("pertica del bilanciere", "legno", *PERTICA, 0.15, z)
    tronco("contrappeso", "roccia", 115.75, -10.5, 0.33, 0.33, SALE + 0.8, SALE + 1.4, z, 8)
    trave("corda del secchio", "corda", PERTICA[0], (116.2, SALE + 0.9, -16.1), 0.05, z)
    trave("canale di legno", "legno", (115.1, SALE + 0.5, -16.1), (112.9, SALE + 0.3, -16.1), 0.3, z)
    # aia di lavoro e mucchi di sale a scolare
    scatola("aia del sale", "piano", AIA[0], SALE, AIA[1], AIA[2], SALE + 0.05, AIA[3], z)
    for x in (95.3, 97.9, 100.5):
        tronco("mucchio di sale", "sale", x, -10.6, 0.95, 0.05, SALE, SALE + 1.0, z)
    # casa della salamoia: pentola di ferro, focolare, camino
    x0, z0, x1, z1 = CASA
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
    for a, b, c, d in FASCINE:
        scatola("fascine di ginestrone", "legno", a, SALE, b, c, SALE + 1.25, d, z)
    a, b, c, d, alto = FOCOLARE
    scatola("focolare della salamoia", "muro", a, SALE, b, c, SALE + alto + 0.1, d, z)
    tronco("padella del sale", "ferro", 85.15, FUOCO_CASA[2], 1.05, 1.14, SALE + alto + 0.1, SALE + alto + 0.44, z)
    scatola("scolatoio", "legno", SCOLATOIO[0] - 0.48, SALE, SCOLATOIO[1] - 0.42, SCOLATOIO[0] + 0.48, SALE + 1.4, SCOLATOIO[1] + 0.42, z)
    # sentiero a mare verso la spiaggia
    bordo = fascia(SENTIERO, -MEZZO_SENTIERO, MEZZO_SENTIERO)
    for k in range(len(SENTIERO) - 1):  # un tratto per volta: in un pezzo solo i triangoli lunghi taglierebbero la salita
        prisma("sentiero a mare", "roccia", [bordo[k], bordo[k + 1], bordo[-k - 2], bordo[-k - 1]], FONDO, quota_sentiero, z)
    # la rupe finita e' un guscio: di qua, dove non si arrivava, dietro non c'era niente
    prisma("rupe di levante", "roccia", [(84.2, -52.5), (94, -52.5), (94, -24), (84.2, -14.5)], -1.5, 27.9, z)
    prisma("rupe di levante", "roccia", [(84, -68), (94, -68), (94, -52.5), (84, -52.5)], -1.5, 23.8, z)
    # dal portone della pineta: tre rampe con due ripiani, chiuse da muretti su ogni vuoto
    for s in ((90, -58.4, 90.8, -57.6), (90, -62.4, 90.8, -61.6)):
        scatola("portone delle saline", "muro", s[0], 24, s[1], s[2], 28.6, s[3], z)
    scatola("portone delle saline", "muro", 90, 27.6, -61.6, 90.8, 28.6, -58.4, z)
    prisma("spalla della scala", "roccia", [(94, -68), (100.6, -68), (100.6, -40.6), (94, -40.6)], FONDO, 15.5, z)
    prisma("ripiano del portone", "piano", [(90.8, -62.5), (100.6, -62.5), (100.6, -58), (90.8, -58)], 15, 24, z)
    muretto("muretto del ripiano", [(90.8, -62.35), (100.6, -62.35)], -.15, .15, 15, 24, z)
    muretto("muretto del ripiano", [(100.45, -62.5), (100.45, -58)], -.15, .15, 15, 24, z)
    muretto("muretto del ripiano", [(90.8, -58.15), (97.8, -58.15)], -.15, .15, 15, 24, z)
    scala("scala delle saline, alta", "piano", (99, -58), (99, -44), 2.4, 24, 16.5, 10, z)
    scatola("primo ripiano", "piano", 97.8, 8, -44, 103.4, 16.5, -41.2, z)
    prisma("spalla della scala", "roccia", [(100.6, -61), (103.6, -61), (103.6, -41.2), (100.6, -41.2)], FONDO, 8.6, z)
    scala("scala delle saline, media", "piano", (102.2, -44), (102.2, -58), 2.4, 16.5, 9, 7, z)
    scatola("secondo ripiano", "piano", 101, FONDO, -60.8, 106.9, 9, -58, z)
    scala("scala delle saline, bassa", "piano", (105.6, -58), (105.6, -43.4), 2.4, 9, SALE, FONDO, z)
    alta, media, bassa = (lambda _x, q: 24 - 7.5 * (q + 58) / 14), (lambda _x, q: 9 + 7.5 * (q + 58) / 14), (lambda _x, q: 9 - 7.8 * (q + 58) / 14.6)
    muretto("muretto della scala", [(97.65, -58), (97.65, -44)], -.15, .15, 12, alta, z)
    muretto("muretto della scala", [(100.6, -58), (100.6, -44)], -.4, .4, FONDO, alta, z)
    muretto("muretto della scala", [(103.9, -58), (103.9, -44)], -.5, .5, FONDO, media, z)
    muretto("muretto della scala", [(106.95, -58), (106.95, -43.4)], -.15, .15, FONDO, bassa, z)
    for punti in ([(97.65, -44), (97.65, -41.05), (103.55, -41.05), (103.55, -44)],):
        muretto("muretto del primo ripiano", punti, -.15, .15, 8, 16.5, z)
    muretto("muretto del secondo ripiano", [(100.85, -58), (100.85, -60.95), (107.05, -60.95), (107.05, -58)], -.15, .15, 5, 9, z)
    # uova della salamoia: tre per vasca; quante galleggiano lo dice il sale che c'e' nell'acqua
    for v in VASCHE.values():
        a, b, _c, d = pozzetto(v)
        for i, uovo in enumerate(UOVA):
            y = v["pelo"] - 0.14 if uovo < v["densita"] else FONDO_POZZETTO
            tronco("uovo della salamoia", "intonaco", a + 0.3 + 0.4 * i, (b + d) / 2, 0.07, 0.05, y, y + 0.16, z, 8)


# ---------- 3. ciglio, mulino, brughiera ----------
ALTO = 34.0
MULINO = (53.0, -66.5)
SOSTA = 28.5


def ciglio():
    z = "ciglio"
    # il terreno della brughiera: la rupe finita ha solo l'orlo verso il porto
    prisma("prato della brughiera", "aiuola", [(31, -90), (97.5, -90), (97.5, -68.3), (59.7, -68.3), (59.7, -56.8), (31, -56.8)], -1.5, ALTO - 0.03, z)
    # rampa tagliata nel fianco, aperta verso la pineta
    prisma("sentiero del ciglio", "roccia", [(66, -68.2), (92, -68.2), (92, -65.6), (66, -65.6)], 20, lambda x, _z: 23 + 11 * (x - 66) / 26, z)
    prisma("arrivo del sentiero", "roccia", [(92, -70), (95.5, -70), (95.5, -65.6), (92, -65.6)], 20, ALTO, z)
    muretto("muretto del sentiero", [(67.5, -65.75), (92, -65.75)], -.15, .15, 22, lambda x, _z: 23 + 11 * (x - 66) / 26, z)
    muretto("muretto del sentiero", [(92, -65.75), (95.35, -65.75), (95.35, -70)], -.15, .15, 22, ALTO, z)
    # parete da scalare in due tratti di 5,5 m: un contrafforte, la sosta in cima, poi la rupe
    scatola("sosta della parete", "roccia", 60, 20, -64.5, 62.2, SOSTA, -61.5, z)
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
        for r in (3.2, 5.6):  # vasi che fischiano, legati al braccio: grandi vicino al mozzo, piccoli in punta
            g = 0.34 if r < 4 else 0.22
            c = tuple(mozzo[i] + d[i] * r - e[i] * 0.3 for i in range(3))
            trave("vaso che canta", "vaso", c, tuple(c[i] + u3 * g * 1.3 for i, u3 in enumerate((u[0], 0, u[1]))), g, z)
        pezzi.append({"nome": "tela della pala", "materiale": "vela", "zona": z, "v": q + dietro, "f": [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]]})
    # la coda che gira il cappello verso il vento, con il suo cerchio di paletti
    trave("coda del cappello", "legno", (cx - u[0] * 2.6, ALTO + 9.0, cz - u[1] * 2.6), (cx - u[0] * 6.6, ALTO + 1.0, cz - u[1] * 6.6), 0.26, z)
    for i in range(10):
        t = 2 * math.pi * i / 10
        tronco("paletto d'ancoraggio", "muro", cx + 6.6 * math.cos(t), cz + 6.6 * math.sin(t), 0.16, 0.14, ALTO - .2, ALTO + 0.6, z, 8)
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
    # la corda a nodi di chi lavora al paranco, contro la rupe: e' la scorciatoia verso la locanda
    trave("corda a nodi", "corda", (33.2, ALTO + 2.9, CORDA), (33.2, 23.3, CORDA), 0.05, z)
    for i in range(20):
        trave("nodo della corda", "corda", (33.2, 23.6 + .5 * i, CORDA), (33.2, 23.7 + .5 * i, CORDA), 0.12, z)
    trave("traversa della corda", "legno", (31.9, ALTO + 2.95, CORDA), (34.5, ALTO + 2.95, CORDA), 0.16, z)
    trave("corda del paranco", "corda", (33.2, ALTO + 2.8, -54.6), (33.2, 31.9, -54.6), 0.06, z)
    tronco("sacco al gancio", "vela", 33.2, -54.6, 0.3, 0.3, 31.1, 31.95, z, 10)
    for i in range(3):
        scatola("sacchi di grano", "vela", 36.2 + .9 * i, ALTO, -59.6, 36.95 + .9 * i, ALTO + .5, -58.5, z)
    # muro delle api: nicchie a sud, al riparo dal vento
    scatola("muro delle api", "muro", 66, ALTO, -81.4, 78, ALTO + 2.0, -80.5, z)
    scatola("mensola delle arnie", "muro", 66.5, ALTO, -80.5, 77.5, ALTO + .6, -80.05, z)
    for i in range(6):
        x = 67.3 + 1.9 * i
        scatola("nicchia", "buio", x - .4, ALTO + .6, -80.55, x + .4, ALTO + 1.45, -80.45, z)
        tronco("arnia di paglia", "vela", x, -80.45, 0.3, 0.16, ALTO + .6, ALTO + 1.15, z, 10)
    # muretto su tutto il bordo: aperto al paranco, in cima alla parete e dove arriva la rampa
    for p in ([(33.9, -56.4), (59.6, -56.4), (59.6, -61.4)], [(59.6, -64.6), (59.6, -68.4), (92.2, -68.4)], [(95.35, -70), (96.5, -71), (96.5, -88), (32, -88), (32, -60), (31.2, -56.4), (32.5, -56.4)]):
        muretto("muretto del ciglio", p, -.25, .25, ALTO - 1, ALTO, z)
    for x, q, r in ((84, -78, 1.5), (86.5, -80, 1.1), (62, -84, 1.8), (44, -72, 1.4), (40, -80, 2.0), (74, -86, 1.3)):
        tronco("ginestrone", "verde", x, q, r, r * .55, ALTO - .1, ALTO + r * .9, z, 9)
    scatola("fascine da calare", "legno", 80, ALTO, -75.6, 82.4, ALTO + 1.0, -74.4, z)
    for p in ([(93.5, -69), (90, -73.5), (80, -77), (68, -75), (61, -70)], [(59, -66.5), (61, -70)], [(47.5, -65.5), (40, -62), (34, -60)]):
        prisma("sentiero della brughiera", "sabbia", fascia(p, -.9, .9), ALTO - .2, ALTO + 0.04, z)


PERCORSI = {
    "Saline: dal portone alla spiaggia": [(88, 24, -60), (99, 24, -60), (99, 16.5, -42.6), (102.2, 16.5, -42.6), (102.2, 9, -59.4), (105.6, 9, -59.4), (105.6, 1.2, -42.5), (105, 1.2, -11), (99, 1.25, -3), (92.5, 1.2, 1), (77, 1.2, 2), (66, 1.07, 4.5), (56, .95, 7.5), (53, .92, 8.1), (46, .1, 8), (38, 0, 7)],
    "Casa della salamoia": [(99, 1.25, -3), (93, 1.2, -5.1), (87.3, 1.2, -5.1)],
    "Ciglio: dalla pineta al mulino e al paranco": [(64, 23, -60), (64.6, 23, -66.9), (67, 23.4, -66.9), (93.7, 34, -66.9), (93.7, 34, -71), (90, 34, -73.5), (80, 34, -77), (68, 34, -75), (61, 34, -71.5), (57, 34, -61), (47.5, 34, -61), (36, 34, -60)],
}
# con il tasto del salto, lo scavalco, la presa sulla parete, la corda: si va anche al contrario solo dove ha senso
PROVE = {
    "Molo: dalla spiaggia alla punta": [(38, 0, 7), (46, 0, 7.6), (46, 2.6, 14), (46, 2.6, 36), (43.6, 2.6, 40.2), (40.5, 2.6, 45.6), (38, 2.6, 50), (30.5, 2.6, 54.2), "salta", (24, 2.6, 57.8), (16, 2.6, 59.6), (8.5, 2.6, 60.5), (5, 2.6, 59), (2.3, 2.6, 56), (2.3, 2.6, 48)],
    "Molo: dalla punta alla spiaggia": [(2.3, 2.6, 48), (2.3, 2.6, 56), (5, 2.6, 59), (8.5, 2.6, 60.5), (16, 2.6, 59.6), (24, 2.6, 57.8), "salta", (30.5, 2.6, 54.2), (38, 2.6, 50), (40.5, 2.6, 45.6), (43.6, 2.6, 40.2), (46, 2.6, 36), (46, 2.6, 14), (46, 0, 7.6), (38, 0, 7)],
    "Ciglio: la parete con la sosta": [(64.2, 23, -63), (61.2, SOSTA, -63), (58.6, ALTO, -63)],
}
LUOGHI = {  # punto e verso che guarda (dx, dz)
    "Radice del molo": ((46, CIMA, 15), (0, 1)), "Varco del molo": ((31.3, CIMA, 53.8), (-.87, .49)), "Attracco": ((14, CIMA, 58.9), (.2, -1)), "Testa del molo": ((5, CIMA, 59), (.3, -1)), "Punta del molo": ((2.3, CIMA, 47.5), (.1, -1)),
    "Portone delle saline": ((96, 24, -60), (1, 0.3)), "Primo ripiano delle saline": ((102.2, 16.5, -42.6), (0.1, 1)), "Vasche": ((105, SALE, -32), (0, 1)), "Aia del sale": ((99, SALE + .05, -2), (-1, -.3)), "Casa della salamoia": ((89, SALE, -5.1), (-1, 0)),
    "Piede della parete": ((64.6, 23, -62.4), (-1, 0)), "Brughiera": ((84, ALTO, -75.5), (-1, .2)), "Muro delle api": ((72, ALTO, -78), (0, -1)), "Mulino": ((60.5, ALTO, -71.5), (-.8, .5)), "Paranco": ((35, ALTO, -59.5), (-.3, 1)),
}
DATI_DI_GIOCO = {
    "rotta": [list(p) for p in CANALE],  # il canale dragato; le pose della nave sono in rotta_navi.json (spazio_barche.py)
    # pezzi e barriere delle zone che qui lasciano il passo: nome e un punto (x, z) che sta nell'ingombro
    "toglie": [["fine del mondo a levante", 91, -60], ["portone", 90.4, -58], ["portone", 90.4, -62], ["portone", 90.4, -60], ["portone", 90.4, -60],
               ["fine del mondo a sud", 45.4, 10.2], ["fine del mondo a sud", 46.6, 5.6], ["masso della spiaggia", 45, 12.5], ["masso della spiaggia", 46, 8]],
    "pareti": [{"nome": "Parete del ciglio, sotto", "scatola": [62.2, 23.0, -64.2, 62.34, SOSTA, -61.8]}, {"nome": "Parete del ciglio, sopra", "scatola": [60.0, SOSTA, -64.2, 60.14, ALTO, -61.8]}],
    "scale_a_pioli": [{"nome": "Corda del paranco", "piede": [33.2, 23.0, CORDA], "cima": [33.2, ALTO, CORDA], "verso": [0, 1], "uscita": [33.2, ALTO, -57.3], "corda": True}],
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


def volume(v, f):
    """Con il segno: dice da che parte guardano le facce."""
    return sum(v[a][0] * (v[b][1] * v[c][2] - v[b][2] * v[c][1]) - v[a][1] * (v[b][0] * v[c][2] - v[b][2] * v[c][0]) + v[a][2] * (v[b][0] * v[c][1] - v[b][1] * v[c][0]) for a, b, c in f)


def esporta(p):
    """Un pezzo come lo legge NarrowsPorto: in Godot le facce girano al contrario che in Blender."""
    f = [t for q in p["f"] for t in triangoli(q, p["v"])]
    if volume(p["v"], f) > 0:
        f = [t[::-1] for t in f]
    fuori = {"nome": p["nome"], "zona": p["zona"], "vertici": [round(c, 3) for v in p["v"] for c in v], "facce": [i for t in f for i in t], "concavo": p.get("concavo", False)}
    if p["materiale"]:
        fuori["materiale"] = p["materiale"]
    if p.get("gradino"):
        fuori["gradino"] = True
    return fuori


def dati_saline():
    """Cio' che il gioco deve sapere per muovere acqua e uova (salt_pans.gd). Misure del gioco."""
    vasche = [{"nome": n, "lati": v["lati"], "pelo": v["pelo"], "densita": v["densita"], "pozzetto": pozzetto(v), "fondo": FONDO_POZZETTO} for n, v in VASCHE.items()]
    x0, z0, x1, z1, alto = CAMINO
    casa = {"fuoco": [FUOCO_CASA[0], round(SALE + FUOCO_CASA[1], 3), FUOCO_CASA[2]], "camino": [(x0 + x1) / 2, round(SALE + alto, 3), (z0 + z1) / 2], "lucerna": list(LUCERNA_CASA)}
    return {"generato_da": "tools/blender/narrows_porto/zone/ampliamento.py", "casa": casa, "vasche": vasche, "uova": UOVA, "pozzo": {"lati": POZZO, "soglia": SOGLIA, "fondo": FONDO_POZZO}}


def scrivi():
    percorsi = {n: {"principale": True, "punti": p, "arrivo": p[-1][1]} for n, p in PERCORSI.items()}
    prove = {}
    for n, tappe in PROVE.items():
        prove[n] = [{"punto": t, "salta": i > 0 and tappe[i - 1] == "salta"} for i, t in enumerate(tappe) if t != "salta"]
    luoghi = {n: {"punto": p, "gradi": round(math.degrees(math.atan2(-dx, -dz)), 1)} for n, (p, (dx, dz)) in LUOGHI.items()}
    dati = {"generato_da": "tools/blender/narrows_porto/zone/ampliamento.py", "pezzi": [esporta(p) for p in pezzi], "percorsi": percorsi, "prove": prove, "luoghi": luoghi, **DATI_DI_GIOCO}
    (DATI / "ampliamento_grigio.json").write_text(json.dumps(dati, separators=(",", ":"), ensure_ascii=False))
    (DATI / "saline.json").write_text(json.dumps(dati_saline(), indent="\t", ensure_ascii=False) + "\n")
    for n, p in list(PERCORSI.items()) + [(n, [t for t in q if t != "salta"]) for n, q in PROVE.items()]:
        v = sum(math.dist(a, b) for a, b in zip(p, p[1:]))
        print(f"{n}: {v:.0f} m, {v / 6:.0f} s di corsa")
    print(len(pezzi), "pezzi")


SPIAGGIA = (46.5, 20.0)  # fin dove resta la sabbia di oggi: x massima, z massima. Oltre si scava


PENDIO = 0.2
DRAGATO, MEZZO_CANALE, SPONDA = -4.5, 7.0, 1.0
MEZZO_ACCOSTO = 3.5
ATTRACCO = -5.2  # 3,73 m con la bassa viva: la cocca ne pesca circa 2,3


def mare():
    """Il mare delle zone con il molo in mezzo e l'acqua profonda al posto della sabbia dietro i massi.

    Prima rifa' quello di oggi e controlla che esca uguale: cosi' le differenze vengono solo dal molo."""
    import tempfile

    import numpy as np
    from shapely import contains_xy, distance, points
    from shapely.geometry import LineString, Polygon

    sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1])]
    import zone as Z

    testo = (DATI / "zone_grigio.json").read_text()
    oggi = {n: np.frombuffer((DATI / n).read_bytes(), "<f2") for n in ("zone_mare.bin", "zone_sponde.bin")}
    fondale, muri, principale = Z.M.fondale, Z.M.muri, Z.M.main
    fuori = [Polygon([(x, z) for x, _y, z in p["v"][: len(p["v"]) // 2]]) for p in pezzi
             if p["materiale"] in ("piano", "muro", "roccia") and p["v"][0][1] <= FONDO and max(q[1] for q in p["v"]) > 0]

    def scavato(x, z):
        d = np.hypot(np.maximum(x - SPIAGGIA[0], 0), np.maximum(z - SPIAGGIA[1], 0))
        canale = DRAGATO + np.maximum(distance(points(x, z), LineString(CANALE)) - MEZZO_CANALE, 0) * SPONDA
        accosto = ATTRACCO + np.maximum(distance(points(x, z), LineString(ACCOSTO)) - MEZZO_ACCOSTO, 0) * SPONDA
        return np.minimum(fondale(x, z), np.where(d > 0, np.minimum(np.minimum(np.maximum(-PENDIO * d, FONDO + 0.5), canale), accosto), 99))

    def con_il_molo(pianta, livello, x, z):
        pieno = muri(pianta, livello, x, z)
        for p in fuori:
            pieno |= contains_xy(p, x, z)
        return pieno

    def calcola(cartella, pianta):
        Z.M.main = principale  # zone.mare() cambia le funzioni del modulo: si riparte ogni volta da quelle vere
        Z.DATI = cartella
        (cartella / "zone_grigio.json").write_text(json.dumps(pianta))
        Z.mare(pianta["pezzi"])
        return {n: (cartella / n).read_bytes() for n in oggi}

    pianta = json.loads(testo)
    with tempfile.TemporaryDirectory() as c:
        prima = calcola(Path(c), pianta)
        for n, v in oggi.items():
            print(n, "rifatto, differenza massima:", float(np.abs(np.frombuffer(prima[n], "<f2").astype(float) - v).max()))
        Z.M.fondale, Z.M.muri = scavato, con_il_molo
        togli = {(n, x, z) for n, x, z in DATI_DI_GIOCO["toglie"]}
        pianta["pezzi"] = [p for p in pianta["pezzi"] if not any(p["nome"] == n and _copre(p, x, z) for n, x, z in togli)]
        dopo = calcola(Path(c), pianta)
    dopo["zone_mare.bin"] = _cuci_levante(dopo["zone_mare.bin"], Z.M.LATO)
    for n, dati in dopo.items():
        (DATI / n.replace("zone_", "ampliamento_")).write_bytes(dati)
    a, b = (np.frombuffer(v["zone_mare.bin"], "<f2").reshape(Z.M.LATO, Z.M.LATO, 4) for v in (prima, dopo))
    for nome, x, z in (("attracco", 14, 55), ("fuori dal molo", 14, 70), ("varco, lato calmo", 24, 52), ("spiaggia, riva", 10, 21), ("zattera", -11, 6)):
        q = (int(z + 150), int(x + 150))
        print(f"{nome}: onda {a[q][1]:.2f} -> {b[q][1]:.2f}, fondale {a[q][3]:.2f} -> {b[q][3]:.2f}")


def _cuci_levante(dati, lato):
    """Toglie lo scalino fra le onde che girano le saline da nord e da sud.

    La griglia finisce a x 106 e da li' in poi il mare ripete l'ultima colonna. Dietro la piattaforma il calcolo arriva
    con mezzo minuto di ritardo: fra una riga e la prossima la cresta saltava, e al largo si vedeva un fascio di righe."""
    import numpy as np

    m = np.frombuffer(dati, "<f2").reshape(lato, lato, 4).copy()
    righe = np.arange(150 - 62, 150 + 2)
    for c in range(150 + 96, lato):
        tardi = righe[m[righe, c, 0] > 60]  # secondi: le onde dirette arrivano in 40-45
        if not len(tardi):
            continue
        a, b = tardi[0] - 1, tardi[-1] + 1
        for k in range(3):
            m[a:b + 1, c, k] = np.linspace(m[a, c, k], m[b, c, k], b - a + 1)
    assert np.abs(np.diff(m[righe, -1, 0].astype(float))).max() < 1.0, "scalino nelle onde a levante"
    return m.tobytes()


def _copre(p, x, z):
    """Se il punto sta nell'ingombro del pezzo, visto dall'alto."""
    s = p.get("scatola") or [min(p["vertici"][i::3]) for i in range(3)] + [max(p["vertici"][i::3]) for i in range(3)]
    return s[0] <= x <= s[3] and s[2] <= z <= s[5]


VISTE = {  # occhio, bersaglio, obiettivo (mm), posizione della sagoma di 1,75 m
    "molo": [((-1.2, 5.3, 65.4), (22, 7.5, 2), 20, (1.6, 2.6, 60.2)), ((40, 26, 96), (18, 0, 32), 26, None), ((23.5, 5.0, 57.4), (6, 2.6, 60.6), 22, (18.6, 2.6, 58.9)), ((24.3, 5.0, 58.9), (40, 3.0, 48.6), 24, (27.2, 2.6, 56.6))],
    "saline": [((102.6, 19.0, -43.6), (104, 1, -11), 24, None), ((140, 32, 22), (98, 3, -20), 30, None), ((107.5, 3.4, 5.5), (88, 3.0, -9), 22, (101.5, 1.25, -.5)), ((111.5, 3.3, -6.6), (113, 2.4, -22), 22, (113.8, 1.2, -11.2))],
    "ciglio": [((75.5, 37.4, -79.0), (52, 39.0, -65), 20, (69.3, 34, -75.6)), ((18, 66, -22), (62, 30, -72), 28, None), ((42.5, 36.4, -63.5), (31.5, 33.5, -56), 20, (37.6, 34, -61.2)), ((75.5, 36.4, -72.5), (71, 34.8, -81), 22, (74, 34, -76.3))],
}
TINTE = {"legno": (.33, .2, .1), "roccia": (.3, .29, .27), "muro": (.56, .5, .42), "piano": (.5, .46, .38), "tetto": (.16, .2, .27), "sabbia": (.62, .5, .3), "vela": (.66, .42, .14), "aiuola": (.2, .3, .1),
         "acqua": (.1, .33, .36), "sale": (.9, .9, .88), "ferro": (.05, .05, .05), "corda": (.5, .4, .22), "buio": (.02, .02, .02), "intonaco": (.72, .66, .55), "verde": (.17, .27, .08), "vaso": (.5, .2, .09), "uomo": (.05, .2, .8), "mare": (.05, .2, .24), "erba": (.3, .33, .14)}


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
        if p["materiale"]:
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
    elif sys.argv[1:] == ["mare"]:
        mare()
    else:
        scrivi()
