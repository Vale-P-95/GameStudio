"""La nave spezzata sulla secca, in grigio: poppa con stiva, ponte e cassero, prua con l'argano.

Lo chiama zone.py. Una cocca da carico: fasciame a semicerchio, dritto di poppa in piedi, un albero,
cassero coperto a poppa. Le misure vere di confronto sono in docs/ricerche/relitti-e-cocche/.
Coordinate della nave: u da poppa a prua, w verso il porto, z in alto dal mare. Le misure sono quelle
di una nave di 23 m: p, q e alto le portano in scala alla lunghezza voluta, sopra il piano degli scogli.
Cio' che si misura su Wren (parapetti, casse, macine) resta della sua taglia: vedi vero().
"""
import math
import os

LUNGA = float(os.environ.get("NAVE", 28.75))  # NAVE=23 rifa' la nave piu' piccola
SCALA = LUNGA / 23.0
MEZZA = 3.3  # mezza larghezza a mezza nave: 8,25 m su 28,75 (piu' 1,4 di sbalzo), rapporto 3,6 come il Mayflower II (3,5)
STIVA = 0.75
CASSERO = 2.35  # dal ponte al tetto della cabina
SCOGLI = 0.5  # il piano su cui e' posata, uguale a SECCA in zone.py
POPPA, GRADI_POPPA = (-44.0, 21.5), -80.0
PRUA, GRADI_PRUA = (-35.4, -0.4), -55.0
# larghezza dello scafo a ogni quota, in parti della mezza nave
SEZIONE = [(-0.6, 0.50), (0.45, 0.68), (1.6, 0.86), (2.9, 0.97), (4.2, 1.0), (5.4, 0.97), (8.5, 0.9)]
# quanto lo scafo si stringe a poppa, a ogni quota: in basso corre verso il dritto, in alto rientra
RIENTRO = [(0.0, 0.68), (0.75, 0.70), (2.9, 0.78), (4.4, 0.82), (5.4, 0.81), (7.8, 0.75)]
SPECCHIO = -6.55  # lo specchio piatto, sotto
SBALZO = 1.1  # di quanto la cabina sporge sopra il timone
PORTA = (0.27, 1.32)  # la porta segata nello specchio
FINESTRE = (5.5, 6.5)  # davanzale e architrave delle finestre di poppa
BOCCAPORTO = (-6.1, -4.3, -1.75, -0.65)  # lunga verso poppa: chi scende guarda la prua e la telecamera la segue da qui
# il tetto crollato della cabina: u0, u1 e il lato verso il ponente; dall'altro arriva alla murata
PARETE = -2.6  # la faccia interna della parete della cabina, dove finisce il tetto
RAMPA = CASSERO - 1.35  # dove finiscono le tavole cadute: da li' al tetto restano 1,7 m, da scalare
CROLLO = (-5.5, -2.9, 0.1)
CARICO = (3.5, 5.3, -0.55, 1.0)  # il boccaporto del carico, con la mastra alta: u0, u1, w0, w1
CAVIGLIERA = (0.72, 0.0, 1.25)  # dietro l'albero: u, w0, w1
BOMPRESSO = ((3.75, 0.30, 2.98), (11.3, 0.30, 6.34))  # dal calcio fra le bitte alla rottura
MACINE = ((0.75, -1.7, 3), (1.9, -1.55, 5), (3.05, -1.5, 4), (4.2, -1.55, 2), (5.3, -1.75, 1))  # u, w, quante una sull'altra
TAVOLO, ARMADIO = (-6.55, -0.10), (-5.15, -2.22)  # u, w: davanti alla panca; contro il fianco di ponente, oltre la botola
PAGLIERICCIO = (-6.51, -1.49)  # per terra, di fianco al tavolo
PUNTALI = ((-2.4, 0.0), (2.8, -0.84))  # il secondo contro le macine: in mezzo stringeva la telecamera
TRONCONI, SALTO = 0.0, 0.0  # distanza fra i due pezzi e lunghezza dei salti, scritte da _massi_alti


def vero(metri):
    """Una misura vera, nelle unita' della nave."""
    return metri / SCALA


def alto(z):
    return SCOGLI + (z - SCOGLI) * SCALA


def telaio(centro, gradi):
    c, s = math.cos(math.radians(gradi)), math.sin(math.radians(gradi))

    def f(u, w, z=0.0):
        u, w = u * SCALA, w * SCALA
        return centro[0] + u * c - w * s, centro[1] + u * s + w * c, alto(z)
    return f


p, q = telaio(POPPA, GRADI_POPPA), telaio(PRUA, GRADI_PRUA)


def ponte(u, w):
    return 4.3 - 0.10 * u + 0.05 * w


def ponte_di_prua(u, _w=0.0):
    return 2.05 + 0.17 * u


SPERONE = [(6.1, 0.80, 2.96), (7.3, 0.55, 3.12), (8.75, 0.25, 3.85)]  # u, mezza larghezza, quota del graticcio


def _a_quota(z):
    for (z0, k0), (z1, k1) in zip(SEZIONE, SEZIONE[1:]):
        if z <= z1:
            return k0 + (k1 - k0) * max(0.0, (z - z0) / (z1 - z0))
    return SEZIONE[-1][1]


def largo(u, z):
    """Mezza larghezza della poppa."""
    return MEZZA * _a_quota(z) * (lambda a: a + (1 - a) * min(1.0, max(0.0, (u + 6.5) / 5.5)))(_rientro(z))


def _rientro(z):
    for (z0, a0), (z1, a1) in zip(RIENTRO, RIENTRO[1:]):
        if z <= z1:
            return a0 + (a1 - a0) * max(0.0, (z - z0) / (z1 - z0))
    return RIENTRO[-1][1]


def fuori_poppa(z):
    """Il piano delle finestre: sporge sul timone e pende appena all'indietro."""
    return SPECCHIO - SBALZO - 0.10 * (z - 5.1)


def largo_prua(u, z):
    return MEZZA * _a_quota(z + 0.9) * math.sqrt(max(0.0, 1.0 - ((u + 4.5) / 10.6) ** 2.4))


def _fasciame(k, f, mezza, u0, u1, lato, sotto, sopra, nome="fasciame"):
    """Un tratto di fianco fra due ordinate, a corsi che seguono la curva."""
    quote = [z for z, _ in SEZIONE if sotto < z < sopra(u0) and z < sopra(u1)]
    basso = [(u0, sotto), (u1, sotto)]
    for alto in [[(u0, z), (u1, z)] for z in quote] + [[(u0, sopra(u0)), (u1, sopra(u1))]]:
        if min(a[1] - b[1] for a, b in zip(alto, basso)) > 0.03:
            k.solido(nome, [f(u, lato * (mezza(u, z) - d), z) for u, z in basso + alto for d in (0.0, 0.2)], "legno")
        basso = alto


def _tavolato(k, f, u0, u1, w0, w1, sopra, spesso, nome, m="legno"):
    """w0 e w1 sono funzioni di u."""
    k.solido(nome, [f(u, w(u), sopra(u, w(u)) - d) for u in (u0, u1) for w in (w0, w1) for d in (0.0, spesso)], m)


def _poppa(k):
    ordinate = [-6.5, -6.1, -5.5, -4.3, -2.4, -0.6, 1.2, 2.8, 4.4, 5.6, 6.5]
    for u0, u1 in zip(ordinate, ordinate[1:]):
        for lato in (-1, 1):
            coperto, varco = u1 <= -2.4, lato < 0 and u0 == 1.2
            rotto = u0 >= 4.4
            _fasciame(k, p, largo, u0, u1, lato, -0.6, lambda u: ponte(u, lato * 3.5) + (CASSERO if coperto else -0.02 if varco else vero(0.9) if not rotto else vero(0.9) - 1.3 * (u - 4.4)))
        bordi = [(lambda u: -largo(u, 4.2) + 0.1, lambda u: largo(u, 4.2) - 0.1)]
        if BOCCAPORTO[0] <= u0 and u1 <= BOCCAPORTO[1]:
            bordi = [(bordi[0][0], lambda u: BOCCAPORTO[2]), (lambda u: BOCCAPORTO[3], bordi[0][1])]
        for a, b in bordi:
            _tavolato(k, p, u0, u1, a, b, ponte, 0.22, "ponte di poppa")
        _tavolato(k, p, u0, u1, lambda u: -largo(u, 0.5) + 0.1, lambda u: largo(u, 0.5) - 0.1, lambda u, w: STIVA, 1.3, "pagliolo della stiva")
        if u1 <= -2.4:
            for a, b in ((u0, min(u1, CROLLO[0])), (max(u0, CROLLO[0]), min(u1, CROLLO[1])), (max(u0, CROLLO[1]), min(u1, PARETE))):
                if a < b:
                    crolla = a >= CROLLO[0] and b <= CROLLO[1]
                    _tavolato(k, p, a, b, lambda u: -largo(u, 7.0) - 0.05, lambda u: CROLLO[2] if crolla else largo(u, 7.0) + 0.05, lambda u, w: ponte(u, w) + CASSERO, 0.2, "tetto del cassero")
            for lato in (-1, 1):
                _fasciame(k, p, largo, u0, u1, lato, ponte(u0, 0) + CASSERO + 0.1, lambda u: ponte(u, 0) + CASSERO + vero(0.95), "parapetto del cassero")
        for lato in (-1, 1):  # le ordinate, in vista da dentro e nude dove la nave si e' rotta
            for (z0, _), (z1, _) in zip(SEZIONE[1:4], SEZIONE[2:5]):
                k.cilindro("ordinata", p(u1, lato * (largo(u1, z0) - 0.3), z0), p(u1, lato * (largo(u1, z1) - 0.3), z1), 0.13, 0.13, "legno", 6)
    # il bagliato sotto il ponte
    for u in ordinate[1:-1]:
        if u not in (-4.3, -5.5):
            _tavolato(k, p, u - 0.12, u + 0.12, lambda _: -largo(u, 4.0) + 0.15, lambda _: largo(u, 4.0) - 0.15, lambda a, w: ponte(a, w) - 0.2, 0.22, "baglio")
    # lo specchio piatto, con la porta segata a destra del timone
    tetto = ponte(-6.5, 0) + CASSERO
    quote = [-0.6, 0.45, 1.6, 2.9, 4.4]
    for lato in (-1, 1):
        for z0, z1 in zip(quote, quote[1:]):
            aperto = lato > 0 and 0.45 <= z0 < 2.9
            for dentro, fuori in (((0.0, PORTA[0]), (PORTA[1], None)) if aperto else ((0.0, None),)):
                k.solido("specchio di poppa", [p(SPECCHIO + d, lato * (fuori or largo(-6.5, z)) if b else lato * dentro, z) for z in (z0, z1) for b in (0, 1) for d in (0.0, 0.22)], "legno")
    # lo sbalzo: la volta sotto, la parete delle finestre, i due fianchi, il pavimento e la panca sotto i vetri
    giu, cima = fuori_poppa(4.95), tetto + 0.85
    a, b = largo(-6.5, 4.4), largo(-6.5, 5.1)
    k.solido("specchio di poppa", [p(u, s * w, z) for s in (-1, 1) for u, w, z in ((-6.5, a, 4.35), (-6.5, b, 4.95), (giu, b, 4.95), (giu, b, 4.8))], "legno")
    for z0, z1 in ((4.95, 6.5), (6.5, cima)):
        k.solido("specchio di poppa", [p(fuori_poppa(z) + d, s * largo(-6.5, z), z) for s in (-1, 1) for z in (z0, z1) for d in (0.0, 0.2)], "legno")
        for s in (-1, 1):
            k.solido("specchio di poppa", [p(u, s * (largo(-6.5, z) - d), z) for z in (z0, z1) for u in (fuori_poppa(z), -6.45) for d in (0.0, 0.2)], "legno")
    _tavolato(k, p, giu + 0.1, -6.45, lambda u: -b + 0.1, lambda u: b - 0.1, ponte, 0.15, "ponte di poppa")
    _tavolato(k, p, fuori_poppa(7.3) + 0.1, -6.45, lambda u: -largo(-6.5, 7.3), lambda u: largo(-6.5, 7.3), lambda u, w: ponte(u, w) + CASSERO, 0.2, "tetto del cassero")
    k.solido("panca di poppa", [p(u, s * (b - 0.25), ponte(-7.3, 0) + h) for s in (-1, 1) for u in (giu + 0.2, giu + 0.68) for h in (-0.1, vero(0.48))], "legno")
    k.solido("dritto di poppa", [p(u, w, z) for u in (-6.95, -6.5) for w in (-0.2, 0.2) for z in (-0.8, 4.5)], "legno")
    k.solido("timone", [p(-6.95 - d * 0.94, -d * 0.34 + w, z) for d in (0.0, 0.95) for w in (-0.1, 0.1) for z in (-0.3, 2.6)], "legno")
    _tavolato(k, p, -8.9, -6.4, lambda u: PORTA[0], lambda u: PORTA[1], lambda u, w: STIVA if u > -7 else 0.45, 0.4, "soglia della porta segata")
    for lato in (-1, 1):  # le mensole delle sartie
        k.solido("mensola delle sartie", [p(u, lato * (largo(u, 4.1) + d), ponte(u, lato * 3.3) - 0.03 - h) for u in (-1.3, 1.1) for d in (-0.05, 0.5) for h in (0.0, 0.1)], "legno")
    # la parete del cassero con la porta: un solo pezzo fino al parapetto, e il tetto le si ferma contro. Se dentro ci fosse un piano, il
    # raggio che cerca l'appiglio partirebbe da dentro il muro e lo troverebbe: dal ponte si salirebbe sul tetto, oltre la porta chiusa
    fuori, sopra = largo(-2.4, 5), largo(-2.4, 7)
    for a, b, c, d, basso in ((-fuori, -0.62, -sopra, -0.62, 0.0), (0.62, fuori, 0.62, sopra, 0.0), (-0.62, 0.62, -0.62, 0.62, 2.1)):
        k.solido("parete del cassero", [p(u, w, ponte(u, w) + h) for u in (PARETE, -2.35) for w, h in ((a, basso), (b, basso), (c, CASSERO + vero(0.95)), (d, CASSERO + vero(0.95)))], "legno")
    k.solido("ferma al parapetto", [p(u, w, ponte(u, w) + CASSERO + vero(h)) for u in (PARETE, -2.35) for w in (-sopra, sopra) for h in (0.95, 1.5)], None)
    # le tavole del tetto cadute dentro: una rampa fino a un passo dal tetto, da scalare
    k.solido("tetto crollato", [p(u, w, ponte(u, w) + h - d) for u, h in ((-3.3, 0.02), (-5.45, RAMPA)) for w in (1.3, 2.3) for d in (0.0, 0.16)], "legno")
    # le tavole spezzate che pendono dal bordo: senza, in cima alla rampa lei scavalca e finisce sulla cuccetta, sotto il tetto
    k.solido("bordo rotto del tetto", [p(u, w, ponte(u, w) + h) for u in (-5.58, -5.48) for w in (1.3, 2.3) for h in (RAMPA - 0.1, CASSERO - 0.05)], "legno")
    # ponte crollato: la rampa
    fondo = 6.45 + (ponte(6.45, 2.2) - SCOGLI) / 0.75
    _tavolato(k, p, 6.45, fondo, lambda u: 1.5, lambda u: 3.2, lambda u, w: ponte(6.45, w) - 0.75 * (u - 6.45), 0.22, "tavole crollate")
    # albero spezzato, con il pennone, e la sua cima caduta davanti alla porta (cancello)
    k.cilindro("albero spezzato", p(0.6, 0.0, 0.2), p(3.2, 2.4, 15.5), 0.34, 0.24, "legno")
    # il boccaporto del carico ha la mastra alta un palmo e mezzo; dietro l'albero le cime si danno volta alla cavigliera
    u0, u1, w0, w1 = CARICO
    k.solido("boccaporto di carico", [p(u, w, ponte(u, w) + h) for u in (u0 - 0.07, u1 + 0.07) for w in (w0 - 0.07, w1 + 0.07) for h in (-0.05, vero(0.30))], "legno")
    u, w0, w1 = CAVIGLIERA
    k.solido("cavigliera", [p(u + a, w, ponte(u, w) + h) for a in (-0.2, 0.1) for w in (w0 - 0.1, w1 + 0.1) for h in (-0.05, vero(1.15))], "legno")
    k.cilindro("pennone", p(1.6, -4.2, 11.6), p(4.0, 6.0, 13.4), 0.14, 0.1, "legno")
    # carico: macine da mulino, il peso che ha spezzato la nave; nasse di chi pesca qui
    fondo = alto(STIVA)
    for u, w, n in MACINE:
        x, y, _ = p(u, w)
        for i in range(n):
            k.cilindro("macina", (x + 0.05 * i, y, fondo + 0.3 * i), (x + 0.05 * i, y, fondo + 0.3 * i + 0.28), 0.62, 0.62, "muro", 12)
    for u, z in ((-2.0, 0), (-1.3, 0), (-0.6, 0), (-1.65, 1), (-0.95, 1)):
        k.solido("nassa", [p(u + vero(a), 1.95 + vero(b), STIVA + vero(0.5 * z + h)) for a in (-0.35, 0.35) for b in (-0.3, 0.3) for h in (0.0, 0.48)], "legno")
    # la zavorra contro i fianchi, bassa abbastanza da salirci; le botti stese, la paratia a listelli, due puntali, il banco di chi aggiusta le nasse
    for lato, u0, u1, largo_, alto_ in ((-1, -3.6, 5.7, 0.9, 0.28), (1, 0.8, 5.4, 0.58, 0.24)):
        for a, b in zip((u0, (u0 + u1) / 2), ((u0 + u1) / 2, u1)):
            k.solido("zavorra", [p(u, lato * (largo(u, STIVA) - 0.2 - d), STIVA + h) for u in (a, b) for d, h in ((0.0, -0.1), (largo_, -0.1), (0.0, alto_), (largo_ * 0.45, alto_ * 0.62))], "sabbia")
    k.solido("botti della nave", [p(u, w, STIVA + vero(h)) for u in (-3.64, -1.2) for w, h in ((-0.98, 0.0), (-0.98, 0.62), (-1.9, 0.0), (-1.9, 1.30), (-1.28, 1.30))], "legno")
    k.solido("botti della nave", [p(u, w, STIVA + vero(h)) for u in (1.38, 3.0) for w in (1.54, 2.1) for h in (0.0, 0.78)], "legno")
    for u, w in ((-5.30, 1.52), (-2.62, 1.72)):
        k.cilindro("botte dei pescatori", p(u, w, STIVA), p(u, w, STIVA + vero(0.8)), 0.31, 0.31, "legno", 8)
    k.solido("paratia a listelli", [p(u, w, z) for u in (-0.79, -0.60) for w, z in ((-0.92, STIVA), (-0.92, 4.0), (-2.2, STIVA), (-3.0, 2.4), (-3.0, 4.0))], "legno")
    for u, w in PUNTALI:
        k.solido("puntale", [p(u + a, w + b, z) for a in (-0.08, 0.08) for b in (-0.08, 0.08) for z in (STIVA, ponte(u, 0) - 0.3)], "legno")
    k.solido("banco delle nasse", [p(-4.02 + vero(a), 1.60 + vero(b), STIVA + vero(h)) for a in (-0.85, 0.85) for b in (-0.33, 0.33) for h in (0.0, 0.87)], "legno")
    k.solido("sacchi di sale", [p(-5.72 + vero(a), -0.93 + vero(b), STIVA + vero(h)) for a in (-0.42, 0.42) for b in (-0.24, 0.24) for h in (0.0, 0.55)], "sabbia")
    # puntelli verso il mare aperto
    for u in (-5.0, -2.6, -0.4):
        k.cilindro("puntello", p(u, -largo(u, 3.4) + 0.05, 3.4), p(u - 0.4, -6.4, 0.3), 0.17, 0.2, "legno", 6)
    # nella cabina: la cassa, scivolata in avanti fin sotto il cielo aperto, e la cuccetta che sporge dal tetto caduto
    k.solido("cassa del capitano", [p(-5.0 + vero(a), 0.7 + vero(b), ponte(-5.0, 0.7) + vero(h)) for a in (-0.55, 0.55) for b in (-0.3, 0.3) for h in (-0.05, 0.6)], "sabbia")
    k.solido("cuccetta", [p(-6.37 + vero(a), 1.65 + vero(b), ponte(-6.37, 1.65) + vero(h)) for a in (-0.85, 0.85) for b in (-0.45, 0.45) for h in (-0.05, 0.5)], "legno")
    # il focolare della nave: mattoni su un letto di terra, contro la parete, lontano dalle assi del passaggio
    k.solido("focolare", [p(-3.1 + vero(a), -2.3 + vero(b), ponte(-3.1, -2.3) + vero(h)) for a in (-0.6, 0.6) for b in (-0.65, 0.65) for h in (-0.1, 0.45)], "muro")
    for nome, (u, w), a1, b1, h1 in (("tavolo del capitano", TAVOLO, 0.34, 0.78, 0.76), ("credenza", ARMADIO, 0.58, 0.24, 1.46)):
        k.solido(nome, [p(u + vero(a), w + vero(b), ponte(u, w) + vero(h)) for a in (-a1, a1) for b in (-b1, b1) for h in (-0.05, h1)], "legno")
    u, w = PAGLIERICCIO
    k.solido("pagliericcio", [p(u + vero(a), w + vero(b), ponte(u, w) + vero(h)) for a in (-0.31, 0.31) for b in (-1.02, 1.02) for h in (-0.05, 0.17)], "legno")
    # una macina rotolata fuori dalla spaccatura: segna il campo e fa da riparo
    x, y, z = p(9.4, -4.2, SCOGLI)
    k.cilindro("macina", (x - 0.12, y, z + 0.52), (x + 0.12, y + 0.12, z + 0.62), 0.62, 0.62, "muro", 12)
    # quel che resta della vela: due strisce sul pennone, troppo in alto per chi l'ha recuperata
    for t0, t1, giu in ((0.02, 0.14, 2.6), (0.8, 0.97, 1.7)):
        capi = [[a + (b - a) * t for a, b in zip((1.6, -4.2, 11.6), (4.0, 6.0, 13.4))] for t in (t0, t1)]
        k.solido("vela strappata", [p(u + a, w, z - h) for u, w, z in capi for a in (0.0, 0.05) for h in (0.0, giu)], "sabbia")
    # la salita sugli scogli di ponente fino al varco nella murata
    for u, w, r, z1 in ((3.6, -5.3, 1.0, 1.75), (2.0, -4.45, 1.05, 3.2)):
        x, y, cima = p(u, w, z1)
        r *= SCALA
        k.solido("scoglio di salita", [(x + r * s * math.cos(t), y + r * s * math.sin(t), z) for z, s in ((-0.5, 1.35), (cima, 1.0))
                                       for t in (math.pi * 2 * (i + 0.3 * (i % 2)) / 8 for i in range(8))], "roccia")


def _prua(k):
    ordinate = [-4.5, -3.0, -1.5, 0.0, 1.5, 3.0, 4.4, 5.6]
    for u0, u1 in zip(ordinate, ordinate[1:]):
        for lato in (-1, 1):
            _fasciame(k, q, largo_prua, u0, u1, lato, -0.6, lambda u: ponte_di_prua(u) + (vero(0.75) if u0 > -4 else 0.0))
        _tavolato(k, q, u0, u1, lambda u: -largo_prua(u, 2) + 0.08, lambda u: largo_prua(u, 2) - 0.08, ponte_di_prua, 0.22, "ponte di prua")
    k.cilindro("dritto di prua", q(5.3, 0, -0.6), q(6.5, 0, 3.6), 0.24, 0.22, "legno")
    # lo sperone: il tagliamare fa da ostacolo in basso, sopra c'e' il pavimento a graticcio fra le ringhiere
    k.solido("tagliamare", [q(u, w, z) for u, z in ((5.75, 0.95), (6.2, 2.6), (7.6, 1.95), (7.6, 2.95), (9.4, 3.7), (9.4, 4.2)) for w in (-0.15, 0.15)], "legno")
    for (u0, w0, z0), (u1, w1, z1) in zip(SPERONE, SPERONE[1:]):
        k.solido("pavimento dello sperone", [q(u, s * w, z - d) for u, w, z in ((u0, w0, z0), (u1, w1, z1)) for s in (-1, 1) for d in (0.0, 0.14)], "legno")
        for s in (-1, 1):
            k.solido("ringhiera dello sperone", [q(u, s * (w + d), z + h) for u, w, z in ((u0, w0, z0), (u1, w1, z1)) for d in (0.0, 0.12) for h in (-0.1, 0.50)], "legno")
    k.cilindro("polena", q(9.3, 0, 3.9), q(9.75, 0, 5.1), 0.36, 0.36, "legno")
    k.cilindro("bompresso", q(*BOMPRESSO[0]), q(*BOMPRESSO[1]), 0.29, 0.22, "legno")
    for s in (-1, 1):
        k.solido("bitte del bompresso", [q(3.65 + a, 0.30 + s * 0.42 + b, ponte_di_prua(3.65) + h) for a in (-0.12, 0.12) for b in (-0.12, 0.12) for h in (-0.1, vero(1.2))], "legno")
    k.cilindro("ancora", q(4.5, 4.03, 0.75), q(4.5, 4.03, 2.9), 0.28, 0.2, "legno", 6)
    _tavolato(k, q, -6.6, -4.3, lambda u: 1.9, lambda u: 3.2, lambda u, w: 0.45 + (ponte_di_prua(-4.4) - 0.45) * min(1.0, (u + 6.6) / 2.2), 0.2, "asse di salita")
    # argano a due ritti, con la fune che passa dall'albero e solleva la cima caduta
    z = ponte_di_prua(1.6)
    for w in (-1.2, 1.2):
        k.solido("ritto dell'argano", [q(1.6 + a, w + b, z + h) for a in (-0.19, 0.19) for b in (-0.16, 0.16) for h in (-0.1, vero(1.47))], "legno")
    k.cilindro("argano", q(1.6, -1.2, z + vero(0.86)), q(1.6, 1.2, z + vero(0.86)), 0.37, 0.37, "legno", 8)
    bozzello = p(2.15, 1.43, 9.4)
    k.cilindro("fune dell'argano", q(1.6, 0.2, z + vero(1.25)), bozzello, 0.045, 0.045, "legno", 5)
    k.cilindro("fune dell'argano", bozzello, p(-1.75, -0.4, ponte(-1.75, 0) + 2.9), 0.045, 0.045, "legno", 5)


def _massi_alti(k):
    """Due scogli fra i tronconi: la strada alta, da ponte a ponte, con salti sotto i 2,5 m."""
    a, b = p(6.5, -2.0), q(-4.5, -1.6)
    lungo = math.hypot(b[0] - a[0], b[1] - a[1])
    r = 1.15
    vuoto = (lungo - 4 * r) / 3
    centri = []
    for i, cima in ((0, alto(3.05)), (1, alto(2.35))):
        t = (vuoto * (i + 1) + r * (2 * i + 1)) / lungo
        x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        k.solido("scoglio fra i tronconi", [(x + r * s * math.cos(c), y + r * s * math.sin(c), z) for z, s in ((-0.5, 1.35), (cima, 1.0))
                                            for c in (math.pi * 2 * (j + 0.25 * (j % 2)) / 9 for j in range(9))], "roccia")
        centri.append((x, y, cima))
    global TRONCONI, SALTO
    TRONCONI, SALTO = lungo, vuoto
    print("nave di %.0f m: tronconi a %.1f m, salti di %.2f m" % (LUNGA, lungo, vuoto))
    return centri


def costruisci(k):
    """k e' zone.py: usa i suoi solidi. Restituisce cancelli, scale a pioli e strade per le prove."""
    _poppa(k)
    _prua(k)
    centri = _massi_alti(k)
    gira = GRADI_POPPA + 90.0

    def cancello(nome, u, w, z, mu, mw, h, apre, **altro):
        # scatola girata con la nave: centro, misure lungo (w, z, u), gradi
        return dict(nome=nome, centro=k.punto(*p(u, w, z)), misure=[mw * SCALA, h * SCALA, mu * SCALA], gradi=gira, apre=k.punto(*apre), **altro)

    def pioli(u, w, sotto, sopra, **altro):
        # si sale guardando la prua: chi scende arriva dalla porta, e la telecamera ha la cabina e la stiva dietro
        n = p(1, 0)
        return dict(piede=k.punto(*p(u, w, sotto)), cima=k.punto(*p(u, w, sopra)), verso=[(POPPA[0] - n[0]) / SCALA, -(POPPA[1] - n[1]) / SCALA],
                    uscita=k.punto(*p(u + 0.6, w, sopra)), **altro)

    b0, b1, b2, b3 = BOCCAPORTO
    um, wm = (b0 + b1) / 2, (b2 + b3) / 2
    zb = ponte(um, wm)
    cancelli = [
        cancello("Cima dell'albero caduta", -1.75, -0.4, ponte(-1.75, -0.4) + 1.45, 0.7, 3.4, 3.0, q(0.6, 0, ponte_di_prua(0.6) + vero(1.0)),
                 modello=dict(nodo="Relitto", chiuso="CimaCaduta", aperto="CimaAlzata")),
        cancello("Grata del boccaporto", um, wm, zb - 0.1, b1 - b0, b3 - b2, 0.1, p(b1 + 0.35, wm + 0.5, zb + vero(1.3)), grata=True,
                 modello=dict(nodo="RelittoDentro", chiuso="GrataChiusa", aperto="GrataAperta")),
    ]
    scale = [pioli(b1 - 0.05, wm, STIVA, ponte(b1, wm), nome="scala della stiva", dopo="Grata del boccaporto")]
    alta = [p(3.0, -1.4, ponte(3, -1.4)), p(6.35, -2.0, ponte(6.35, -2.0)), *centri, q(-4.0, -1.6, ponte_di_prua(-4)), q(0.4, 0, ponte_di_prua(0.4))]
    giro = [p(-9.6, 0.8), p(-6.0, 0.8), p(-3.4, 0.9), p(0.4, 1.3), p(6.8, 0.0), p(9.0, 0.85), p(12.0, 1.9), p(11.7, 2.35), p(4.6, 2.2), p(2.7, 1.9), p(2.6, -0.6), p(3.0, -1.5), *alta[1:], q(-4.0, -1.6), *centri[::-1],
            p(5.6, -2.0), p(3.0, -1.6), p(-1.1, 0.0), p(-3.4, 0.0), p(-4.8, 0.2), p(-3.6, -0.3), p(-3.65, wm), p(-4.9, wm), p(-6.0, 0.8), p(-9.6, 0.8)]
    scogli = [p(5.2, -7.1, 0.5), p(3.6, -5.3, 1.75), p(2.0, -4.45, 3.2), p(2.0, -2.4, ponte(2.0, -2.4))]
    tetto = [p(-3.0, 1.1, ponte(-3.0, 1.1)), p(-3.1, 1.8, ponte(-3.1, 1.8)), p(-5.1, 1.8, ponte(-5.1, 1.8) + 0.84), p(-6.0, 1.7, ponte(-6.0, 1.7) + CASSERO), p(-4.2, -1.4, ponte(-4.2, -1.4) + CASSERO)]
    porta = [k.punto(*p(u, 0.0, ponte(u, 0))) for u in (-1.1, -3.4)]
    # fra gli arredi, da un capo all'altro: lo cammina la prova automatica guardando anche la telecamera
    dentro = dict(stiva=[p(u, w, STIVA) for u, w in ((-6.3, 0.6), (-5.0, 0.3), (-4.0, 0.8), (-2.4, 0.9), (-0.9, 0.8), (-0.7, -0.3), (1.6, -0.45), (2.0, 0.6), (3.4, 0.6), (5.6, 0.0), (3.4, -0.3), (0.9, -0.4), (-0.3, -0.4), (-1.6, -0.4), (-3.6, -0.4), (-5.0, -0.4))],
                  cabina=[p(u, w, ponte(u, w)) for u, w in ((-3.3, 0.0), (-4.4, -0.1), (-5.7, -0.05), (-5.85, 0.8), (-6.5, 0.9), (-5.85, 0.8), (-5.7, -0.05), (-4.2, -0.1), (-3.5, -0.9), (-3.3, -1.45), (-3.3, 0.3), (-3.2, 1.1))])
    return cancelli, scale, [k.punto(*c) for c in alta], porta, [k.punto(*c) for c in giro], [k.punto(*c) for c in scogli], [k.punto(*c) for c in tetto], {n: [k.punto(*c) for c in v] for n, v in dentro.items()}
