"""La nave spezzata sulla secca, in grigio: poppa con stiva, ponte e cassero, prua con l'argano.

Lo chiama zone.py. Una cocca da carico: fasciame a semicerchio, dritto di poppa in piedi, un albero,
cassero coperto a poppa. Le misure vere di confronto sono in docs/ricerche/relitti-e-cocche/.
Coordinate della nave: u da poppa a prua, w verso il porto, z in alto come nella pianta. Le misure in
u e w sono quelle di una nave di 23 m: LUNGA le porta alla lunghezza voluta, le altezze non cambiano.
"""
import math
import os

LUNGA = float(os.environ.get("NAVE", 23))  # NAVE=28 prova la nave piu' lunga
SCALA = LUNGA / 23.0
MEZZA = 3.6  # mezza larghezza a mezza nave
STIVA = 0.75
CASSERO = 2.7  # dal ponte al tetto della cabina
POPPA, GRADI_POPPA = ((-44.0, 20.0) if LUNGA < 25 else (-44.2, 20.6)), -80.0
PRUA, GRADI_PRUA = ((-36.6, 1.9) if LUNGA < 25 else (-35.6, 0.0)), -55.0
# larghezza dello scafo a ogni quota, in parti della mezza nave
SEZIONE = [(-0.6, 0.50), (0.45, 0.68), (1.6, 0.86), (2.9, 0.97), (4.2, 1.0), (5.4, 0.97), (8.5, 0.9)]
BOCCAPORTO = (-5.5, -4.3, -1.75, -0.65)


def telaio(centro, gradi):
    c, s = math.cos(math.radians(gradi)), math.sin(math.radians(gradi))

    def f(u, w, z=0.0):
        u, w = u * SCALA, w * SCALA
        return centro[0] + u * c - w * s, centro[1] + u * s + w * c, z
    return f


p, q = telaio(POPPA, GRADI_POPPA), telaio(PRUA, GRADI_PRUA)


def ponte(u, w):
    return 4.3 - 0.10 * u * SCALA + 0.05 * w * SCALA


def ponte_di_prua(u, _w=0.0):
    return 2.05 + 0.17 * u * SCALA


def _a_quota(z):
    for (z0, k0), (z1, k1) in zip(SEZIONE, SEZIONE[1:]):
        if z <= z1:
            return k0 + (k1 - k0) * max(0.0, (z - z0) / (z1 - z0))
    return SEZIONE[-1][1]


def largo(u, z):
    """Mezza larghezza della poppa."""
    return MEZZA * _a_quota(z) * min(1.0, 0.80 + 0.2 * (u + 6.5) / 5.5)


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
    ordinate = [-6.5, -5.5, -4.3, -2.4, -0.6, 1.2, 2.8, 4.4, 5.6, 6.5]
    for u0, u1 in zip(ordinate, ordinate[1:]):
        for lato in (-1, 1):
            coperto, varco = u1 <= -2.4, lato < 0 and u0 == 1.2
            rotto = u0 >= 4.4
            _fasciame(k, p, largo, u0, u1, lato, -0.6, lambda u: ponte(u, lato * 3.5) + (CASSERO if coperto else -0.02 if varco else 0.9 if not rotto else 0.9 - 1.3 * (u - 4.4)))
        bordi = [(lambda u: -largo(u, 4.2) + 0.1, lambda u: largo(u, 4.2) - 0.1)]
        if BOCCAPORTO[0] <= u0 and u1 <= BOCCAPORTO[1]:
            bordi = [(bordi[0][0], lambda u: BOCCAPORTO[2]), (lambda u: BOCCAPORTO[3], bordi[0][1])]
        for a, b in bordi:
            _tavolato(k, p, u0, u1, a, b, ponte, 0.22, "ponte di poppa")
        _tavolato(k, p, u0, u1, lambda u: -largo(u, 0.5) + 0.1, lambda u: largo(u, 0.5) - 0.1, lambda u, w: STIVA, 1.3, "pagliolo della stiva")
        if u1 <= -2.4:
            _tavolato(k, p, u0, u1, lambda u: -largo(u, 7.0) - 0.05, lambda u: largo(u, 7.0) + 0.05, lambda u, w: ponte(u, w) + CASSERO, 0.2, "tetto del cassero")
            for lato in (-1, 1):
                _fasciame(k, p, largo, u0, u1, lato, ponte(u0, 0) + CASSERO + 0.1, lambda u: ponte(u, 0) + CASSERO + 0.95, "parapetto del cassero")
        for lato in (-1, 1):  # le ordinate, in vista da dentro e nude dove la nave si e' rotta
            for (z0, _), (z1, _) in zip(SEZIONE[1:4], SEZIONE[2:5]):
                k.cilindro("ordinata", p(u1, lato * (largo(u1, z0) - 0.3), z0), p(u1, lato * (largo(u1, z1) - 0.3), z1), 0.13, 0.13, "legno", 6)
    # il bagliato sotto il ponte
    for u in ordinate[1:-1]:
        if u not in (-4.3, -5.5):
            _tavolato(k, p, u - 0.12, u + 0.12, lambda _: -largo(u, 4.0) + 0.15, lambda _: largo(u, 4.0) - 0.15, lambda a, w: ponte(a, w) - 0.2, 0.22, "baglio")
    # lo specchio: due guance che si chiudono sul dritto di poppa; a destra la porta segata e, sopra, la finestra
    tetto = ponte(-6.5, 0) + CASSERO
    quote = [-0.6, 0.45, 1.6, 2.9, 4.2, 5.5, 6.25, tetto + 0.9]
    for lato in (-1, 1):
        for z0, z1 in zip(quote, quote[1:]):
            if lato > 0 and z0 == 5.5:
                continue
            dentro = 1.65 if lato > 0 and 0.45 <= z0 < 2.9 else 0.0
            punti = []
            for z in (z0, z1):
                fuori = largo(-6.5, z)
                for w in (dentro, fuori):
                    u = -6.5 - 0.75 * (1.0 - (w / fuori) ** 2)
                    punti += [p(u, lato * w, z), p(u + 0.22, lato * w, z)]
            k.solido("specchio di poppa", punti, "legno")
    k.solido("dritto di poppa", [p(u, w, z) for u in (-7.6, -7.1) for w in (-0.2, 0.2) for z in (-0.8, tetto + 1.1)], "legno")
    _tavolato(k, p, -8.9, -6.4, lambda u: 0.25, lambda u: 1.65, lambda u, w: STIVA if u > -7 else 0.45, 0.4, "soglia della porta segata")
    # la parete del cassero con la porta
    for a, b, basso in ((-largo(-2.4, 5), -0.62, 0.0), (0.62, largo(-2.4, 5), 0.0), (-0.62, 0.62, 2.1)):
        k.solido("parete del cassero", [p(u, w, ponte(u, w) + h) for u in (-2.5, -2.35) for w in (a, b) for h in (basso, CASSERO - 0.1)], "legno")
    for a, b in ((-largo(-2.4, 7), 1.55), (2.45, largo(-2.4, 7))):
        k.solido("parapetto del cassero", [p(u, w, ponte(u, w) + CASSERO + h) for u in (-2.55, -2.4) for w in (a, b) for h in (0.0, 0.95)], "legno")
    # ponte crollato: la rampa
    fondo = 6.5 + (ponte(6.5, 2.2) - 0.5) / 0.75 / SCALA
    _tavolato(k, p, 6.45, fondo, lambda u: 1.5, lambda u: 3.2, lambda u, w: ponte(6.45, w) - 0.75 * (u - 6.45) * SCALA, 0.22, "tavole crollate")
    # albero spezzato, con il pennone, e la sua cima caduta davanti alla porta (cancello)
    k.cilindro("albero spezzato", p(0.6, 0.0, 0.2), p(3.2, 2.4, 15.5), 0.36, 0.24, "legno")
    k.cilindro("pennone", p(1.6, -4.2, 11.6), p(4.0, 6.0, 13.4), 0.14, 0.1, "legno")
    # carico: macine da mulino, il peso che ha spezzato la nave; nasse di chi pesca qui
    for u, w, n in ((1.9, -1.55, 4), (3.35, -1.5, 3), (4.7, -1.7, 1)):
        x, y, _ = p(u, w)
        for i in range(n):
            k.cilindro("macina", (x + 0.05 * i, y, STIVA + 0.3 * i), (x + 0.05 * i, y, STIVA + 0.3 * i + 0.28), 0.62, 0.62, "muro", 12)
    for u, z in ((-2.0, 0), (-1.15, 0), (-1.55, 1)):
        k.solido("nassa", [p(u + a, 1.95 + b, STIVA + 0.5 * z + h) for a in (-0.35, 0.35) for b in (-0.3, 0.3) for h in (0.0, 0.48)], "legno")
    # puntelli verso il mare aperto
    for u in (-5.0, -2.6, -0.4):
        k.cilindro("puntello", p(u, -largo(u, 3.4) + 0.05, 3.4), p(u - 0.4, -6.4, 0.3), 0.17, 0.2, "legno", 6)
    # nella cabina: la cassa sotto la finestra, la cuccetta
    k.solido("cassa del capitano", [p(-6.0 + a, 1.3 + b, ponte(-6, 1.3) + h) for a in (-0.3, 0.3) for b in (-0.55, 0.55) for h in (-0.05, 0.6)], "sabbia")
    k.solido("cuccetta", [p(-4.6 + a, 2.2 + b, ponte(-4.6, 2.2) + h) for a in (-1.0, 1.0) for b in (-0.45, 0.45) for h in (-0.05, 0.5)], "legno")
    # la salita sugli scogli di ponente fino al varco nella murata
    for u, w, r, alto in ((3.6, -5.6, 1.0, 1.75), (2.0, -4.75, 1.05, 3.2)):
        x, y, _ = p(u, w)
        k.solido("scoglio di salita", [(x + r * s * math.cos(t), y + r * s * math.sin(t), z) for z, s in ((-0.5, 1.35), (alto, 1.0))
                                       for t in (math.pi * 2 * (i + 0.3 * (i % 2)) / 8 for i in range(8))], "roccia")


def _prua(k):
    ordinate = [-4.5, -3.0, -1.5, 0.0, 1.5, 3.0, 4.4, 5.6]
    for u0, u1 in zip(ordinate, ordinate[1:]):
        for lato in (-1, 1):
            _fasciame(k, q, largo_prua, u0, u1, lato, -0.6, lambda u: ponte_di_prua(u) + (0.75 if u0 > -4 else 0.0))
        _tavolato(k, q, u0, u1, lambda u: -largo_prua(u, 2) + 0.08, lambda u: largo_prua(u, 2) - 0.08, ponte_di_prua, 0.22, "ponte di prua")
    k.cilindro("dritto di prua", q(5.3, 0, -0.6), q(6.5, 0, 3.6), 0.24, 0.22, "legno")
    k.cilindro("dritto di prua", q(6.5, 0, 3.5), q(6.9, 0, 5.6), 0.22, 0.18, "legno")
    k.cilindro("testa intagliata", q(6.9, -0.18, 5.8), q(6.9, 0.18, 5.8), 0.5, 0.5, "legno", 10)
    _tavolato(k, q, -6.6, -4.3, lambda u: 0.9, lambda u: 2.3, lambda u, w: 0.45 + (ponte_di_prua(-4.4) - 0.45) * min(1.0, (u + 6.6) / 2.2), 0.2, "asse di salita")
    # argano a due ritti, con la fune che passa dall'albero e solleva la cima caduta
    z = ponte_di_prua(1.6)
    for w in (-1.2, 1.2):
        k.solido("ritto dell'argano", [q(1.6 + a, w + b, z + h) for a in (-0.15, 0.15) for b in (-0.12, 0.12) for h in (-0.1, 1.1)], "legno")
    k.cilindro("argano", q(1.6, -1.4, z + 0.8), q(1.6, 1.4, z + 0.8), 0.24, 0.24, "legno", 8)
    bozzello = p(2.15, 1.43, 9.4)
    k.cilindro("fune dell'argano", q(1.6, 0.2, z + 1.0), bozzello, 0.045, 0.045, "legno", 5)
    k.cilindro("fune dell'argano", bozzello, p(-1.75, -0.4, ponte(-1.75, 0) + 2.3), 0.045, 0.045, "legno", 5)


def _massi_alti(k):
    """Due scogli fra i tronconi: la strada alta, da ponte a ponte, con salti sotto i 2,5 m."""
    a, b = p(6.5, -2.0), q(-4.5, -1.6)
    lungo = math.hypot(b[0] - a[0], b[1] - a[1])
    r = 0.95
    vuoto = (lungo - 4 * r) / 3
    centri = []
    for i, alto in ((0, 3.0), (1, 2.3)):
        t = (vuoto * (i + 1) + r * (2 * i + 1)) / lungo
        x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        k.solido("scoglio fra i tronconi", [(x + r * s * math.cos(c), y + r * s * math.sin(c), z) for z, s in ((-0.5, 1.35), (alto, 1.0))
                                            for c in (math.pi * 2 * (j + 0.25 * (j % 2)) / 9 for j in range(9))], "roccia")
        centri.append((x, y, alto))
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
        x, y, _ = p(u, w)
        return dict(nome=nome, centro=k.punto(x, y, z), misure=[mw * SCALA, h, mu * SCALA], gradi=gira, apre=k.punto(*apre), **altro)

    def pioli(u, w, sotto, sopra, **altro):
        n = p(1, 0)
        return dict(piede=k.punto(*p(u, w)[:2], sotto), cima=k.punto(*p(u, w)[:2], sopra), verso=[(n[0] - POPPA[0]) / SCALA, -(n[1] - POPPA[1]) / SCALA],
                    uscita=k.punto(*p(u - 0.75, w)[:2], sopra), **altro)

    b0, b1, b2, b3 = BOCCAPORTO
    um, wm = (b0 + b1) / 2, (b2 + b3) / 2
    zb = ponte(um, wm)
    cancelli = [
        cancello("Cima dell'albero caduta", -1.75, -0.4, ponte(-1.75, -0.4) + 0.75, 0.7, 3.4, 1.4, q(0.6, 0, ponte_di_prua(0.6) + 1.0)),
        cancello("Grata del boccaporto", um, wm, zb - 0.1, b1 - b0, b3 - b2, 0.12, p(um, wm + 0.6, zb + 1.3), grata=True),
    ]
    scale = [
        pioli(b0 + 0.05, wm, STIVA, ponte(b0, wm), dopo="Grata del boccaporto"),
        pioli(-2.3, 2.0, ponte(-2.3, 2.0), ponte(-2.4, 2.0) + CASSERO),
    ]
    alta = [p(3.0, -1.4, ponte(3, -1.4)), p(6.35, -2.0, ponte(6.35, -2.0)), *centri, q(-4.0, -1.6, ponte_di_prua(-4)), q(0.4, 0, ponte_di_prua(0.4))]
    giro = [p(-9.6, 0.95), p(-6.0, 0.95), p(-3.4, 0.9), p(0.4, 1.3), p(6.8, 0.0), p(9.0, 0.85), p(12.0, 1.9), p(11.7, 2.35), p(4.6, 2.2), p(3.0, -0.6), *alta[1:], q(-4.0, -1.6), *centri[::-1],
            p(5.6, -2.0), p(3.0, -1.6), p(-1.1, 0.0), p(-3.4, 0.0), p(-4.9, 0.1), p(b0 - 0.75, wm + 0.1), p(-3.2, wm), p(-3.4, 0.9), p(-6.0, 0.95), p(-9.6, 0.95)]
    scogli = [p(5.2, -7.4, 0.5), p(3.6, -5.6, 1.75), p(2.0, -4.75, 3.2), p(2.0, -2.4, ponte(2.0, -2.4))]
    porta = [k.punto(*p(u, 0.0, ponte(u, 0))) for u in (-1.1, -3.4)]
    return cancelli, scale, [k.punto(*c) for c in alta], porta, [k.punto(*c) for c in giro], [k.punto(*c) for c in scogli]
