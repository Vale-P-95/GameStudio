"""Le clip del leshy di Cedar Deep: alto, asciutto, leggero. Non attacca mai: guarda, inganna, accetta il pane, ride senza suono, torna albero.

Il passo parte dal movimento catturato di Wren (`clip_incontri.cammina`): ginocchia alte come tra le felci, busto quasi fermo, nessun rimbalzo. Il resto sono
pose chiave con i piedi fermi. Chioma, barba e felci si muovono da sole anche senza vento (scheda in `design/bestiary/schede-dettaglio/cedar-deep.md`).

Tutte le clip a terra cominciano e finiscono nella posa di `Idle`; `StepAside` finisce spostato di `DI_LATO` metri verso la sua destra.

Uso: python clip_leshy.py <pesi.npz> <wren.npz> <uscita.npz> [clip,clip...]
"""
import sys

import numpy as np
from clip_incontri import LATI, base, busto, cammina, corpo, occhi, testa_ferma, tocca
from clip_piccolo_popolo import chiavi, corpo_da, dita, mira_braccio, onda, punte_a_terra
from clip_selvatico import mondo, punta_mano
from movimento import FPS, Sorgente, X, Y, Z, altezze, anello, capsule_corpo, controlla, frazione, gambe, molle, rot

GINOCCHIA = 9
DI_LATO = 0.86                                                       # metri: quanto si sposta in StepAside
CEPPO = 0.98                                                         # altezza del piano del ceppo dell'offerta
RIPOSO = {"L": (0.175, 0.075, -0.625), "R": (0.165, 0.045, -0.635)}  # polso dalla spalla: fuori, avanti, su


def serie(T, k):
    """Punti (secondi, a, b, c) -> (T, 3)."""
    k = np.array(k, float)
    return np.stack([chiavi(T, *zip(k[:, 0], k[:, i])) for i in (1, 2, 3)], 1)


def braccio(m, lato, k, w=1.0, gomito=(0.75, 0.55, -0.35), gira=None):
    """Polso: punti (secondi, fuori, avanti, su) dalla spalla, che segue il busto. Il gomito è in fuori, dietro, su."""
    s = 1 if lato == "L" else -1
    d = serie(m.T, k) * [s, -1, 1]
    if gira is not None:                                             # punti nel verso del busto che si avvita
        d = np.einsum("tij,tj->ti", rot(Z, gira), d)
    p = m.pos(f"upper_arm.{lato}") + d
    mira_braccio(m, lato, p, np.broadcast_to(np.asarray(w, float), (m.T,)), gomito=[s * gomito[0], gomito[1], gomito[2]])


def mano(m, lato, k, w=1.0, palmo=0.0, gira=None):
    """Verso delle dita: punti (secondi, fuori, avanti, su); palmo: gradi, positivi verso l'alto-fuori."""
    s = 1 if lato == "L" else -1
    d = serie(m.T, k) * [s, -1, 1]
    punta_mano(m, lato, d if gira is None else np.einsum("tij,tj->ti", rot(Z, gira), d), w, -s * np.asarray(palmo, float))


def riposo(m, lato, onda_=0.0):
    """Braccio lungo il fianco, dita lunghe un po' aperte: fuori dalla falda della giacca."""
    a = np.array(RIPOSO[lato])
    T = m.t[-1] + 1
    s = 1 if lato == "L" else -1
    p = m.pos(f"upper_arm.{lato}") + (np.repeat(a[None], m.T, 0) + np.stack([0 * m.t, np.broadcast_to(onda_, (m.T,)), 0 * m.t], 1)) * [s, -1, 1]
    mira_braccio(m, lato, p, np.ones(m.T), gomito=[s * 0.75, 0.55, -0.35])
    mano(m, lato, [(0, 0.10, 0.16, -1), (T, 0.10, 0.16, -1)], 0.8)


def postura(m, giu=0.012, curvo=1.0):
    corpo(m, giu=giu / m.c.alt)
    busto(m, piega=4.0 * curvo)
    m.aggiungi("neck", X, 5 * curvo)


def respira(m, n, forza=1.0, fase=0.0):
    m.aggiungi("chest", X, -1.0 * forza * onda(m.T, n, fase), dietro=("neck",))
    for lato, s in LATI:
        m.aggiungi(f"shoulder.{lato}", Y, -s * 1.3 * forza * onda(m.T, n, fase - 0.05))
    m.bacino[:, 2] += 0.0025 * forza * onda(m.T, n, fase)


def testa(m, gira=0.0, su=0.0, piega=0.0):
    """Gira verso la sua sinistra, alza, piega l'orecchio verso la sua sinistra; il collo ne fa un terzo."""
    for osso, q in (("neck", 0.36), ("head", 0.64)):
        m.aggiungi(osso, Z, q * np.asarray(gira, float))
        m.aggiungi(osso, X, -q * np.asarray(su, float))
        m.aggiungi(osso, Y, q * np.asarray(piega, float))


def fruscio(m, ciclo, n, forza):
    """Vento solo suo: due onde che salgono dalle punte alla testa, sfasate tra destra e sinistra. n: giri interi nel ciclo."""
    t = m.t
    if ciclo:
        f = lambda k, fase: np.sin(2 * np.pi * (t / (m.T / FPS) * k + fase))
    else:
        f = lambda k, fase: np.sin(2 * np.pi * (t * k / 10.0 + fase))
    return lambda k, fase: np.broadcast_to(np.asarray(forza, float), (m.T,)) * (0.65 * f(n, fase) + 0.35 * f(2 * n + 1, 1.7 * fase + 0.3))


def chiudi(m, ciclo, vento=0.0, liscia=1.4, brezza=1.0):
    c = m.c
    if not m.v:
        for lato, _ in LATI:
            m.piedi[lato][:, 2] += (-altezze(m, lato, m.piedi[lato]).min(1)).clip(0)
    gambe(m, GINOCCHIA, ciclo=ciclo)
    m.liscia(liscia, ciclo=ciclo)
    if ciclo and m.v:
        punte_a_terra(m)
    H, P = m.D["head"], m.D["chest"]
    rel = np.swapaxes(P, 1, 2) @ H
    n = max(1, round(m.T / FPS / 4.2))
    o = fruscio(m, ciclo, n, brezza)
    m.guida = {}
    for k, w in enumerate((0.85, 0.6, 0.4)):
        m.guida[f"beard_{k + 1:02d}"] = rot(X, (1.0 + 1.1 * k) * o(1, -0.12 * k)) @ rot(Y, (0.7 + 0.8 * k) * o(1, 0.3 - 0.12 * k)) @ P @ frazione(rel, w)
    for lato, s in LATI:
        fase = 0.0 if s > 0 else 0.37
        for k, w in enumerate((0.7, 0.38, 0.12, 0.0)):
            m.guida[f"mane_{k + 1:02d}.{lato}"] = rot(X, (0.8 + 1.5 * k) * o(1, fase - 0.13 * k)) @ rot(Y, s * (0.8 + 1.4 * k) * o(1, fase + 0.25 - 0.13 * k)) @ P @ frazione(rel, w)
        m.guida[f"fern.{lato}"] = rot(X, 4.5 * o(1, fase + 0.1)) @ rot(Y, 5.0 * o(1, fase + 0.45)) @ m.D[f"shoulder.{lato}"]
    voci = {}
    for k in range(3):
        voci[f"beard_{k + 1:02d}"] = dict(hz=(3.4, 2.7, 2.2)[k], smorza=0.34, eredita=0.45, limite=(6, 10, 16)[k])
    for lato, _ in LATI:
        for k in range(4):
            voci[f"mane_{k + 1:02d}.{lato}"] = dict(hz=(3.2, 2.5, 2.0, 1.7)[k], smorza=0.32, eredita=0.45, limite=(6, 9, 13, 18)[k])
        voci[f"fern.{lato}"] = dict(hz=2.6, smorza=0.16, eredita=0.3, limite=20)
    for k in range(8):
        voci[f"skirt_{k + 1:02d}"] = dict(hz=2.1, smorza=0.42, eredita=0.5, limite=34, urto=0.012)
    voci["tassel"] = dict(hz=1.9, smorza=0.2, eredita=0.4, limite=28)
    molle(m, {q: v for q, v in voci.items() if q in c.nomi}, capsule_corpo(m, {"thigh.L": 0.105, "thigh.R": 0.105, "shin.L": 0.09, "shin.R": 0.09}), ciclo, vento=vento)
    if ciclo:
        anello(m)
    return m, ciclo


def leshy(c, S):
    r = {}

    # attesa, 12 s: quasi immobile; la testa si inclina piano, resta lì a lungo, poi dall'altra parte. Gli occhi arrivano prima della testa.
    m = base(c, 12.0, True)
    T = m.T
    q = onda(T, 1, 0.05)
    corpo(m, lato=0.012 * q / c.alt, avanti=0.006 * onda(T, 2) / c.alt)
    postura(m)
    busto(m, inclina=0.9 * q, gira=1.6 * onda(T, 1, -0.1))
    testa_ferma(m, 0.6)
    respira(m, 3)
    p = chiavi(T, (0, 5), (1.0, 5), (2.7, 17), (6.0, 18), (7.6, -9), (10.2, -10), (12, 5))
    g = chiavi(T, (0, 0), (1.2, 0), (2.9, -8), (6.1, -9), (7.7, 11), (10.3, 12), (12, 0))
    testa(m, g, chiavi(T, (0, 0), (2.7, -3), (6, -3), (7.8, 3), (10.2, 3), (12, 0)), p)
    occhi(m, chiavi(T, (0, 0), (0.75, 0), (0.95, -9), (2.8, 1), (5.7, 1), (5.88, 13), (7.7, 0), (9.9, 0), (10.05, -10), (11.9, 0), (12, 0)), 1.5 * onda(T, 3, 0.2))
    riposo(m, "L", 0.010 * onda(T, 1, 0.1))
    riposo(m, "R", 0.010 * onda(T, 1, 0.45))
    dita(m, 7 + 11 * chiavi(T, (0, 0), (3.6, 0), (4.1, 1), (4.7, 0.1), (5.2, 0.9), (6.0, 0), (12, 0)), "L")
    dita(m, 6 + 9 * chiavi(T, (0, 0), (8.0, 0), (8.6, 1), (9.4, 0), (12, 0)), "R")
    r["Idle"] = chiudi(m, True)

    # visto tra i tronchi: di tre quarti, una mano aperta sulla corteccia che non c'è, la testa inclinata e ferma
    m = base(c, 10.0, True)
    T = m.T
    corpo(m, lato=(0.035 + 0.006 * onda(T, 1)) / c.alt)
    postura(m)
    busto(m, gira=-13 + 1.0 * onda(T, 1, 0.2), inclina=3.0, quote=(0.25, 0.35, 0.40))
    testa_ferma(m, 0.4)
    respira(m, 2, 0.8)
    testa(m, 20 + 2 * onda(T, 1, 0.1), -2, 15 + 6 * onda(T, 1, -0.15))
    occhi(m, 5 + 2 * onda(T, 2, 0.4), 0)
    braccio(m, "L", [(0, 0.30, 0.20, -0.06), (5, 0.305, 0.205, -0.045), (10, 0.30, 0.20, -0.06)], gomito=(0.7, 0.3, -0.8))
    mano(m, "L", [(0, 0.22, 0.25, 1), (10, 0.22, 0.25, 1)], 0.95, -25)
    dita(m, 14 + 10 * np.clip(onda(T, 1, 0.3), 0, 1) ** 2, "L")
    riposo(m, "R", 0.006 * onda(T, 1))
    dita(m, 8, "R")
    r["Watch"] = chiudi(m, True, brezza=1.2)

    # passo: ginocchia alte come tra le felci, busto fermo, il piede si posa di punta
    car = dict(ritmo=0.74, passo=0.92, suola=0.75, falcata=0.0, alza=1.8, rimbalzo=0.45, basso=0.008, largo=0.0, dondola=1.8, braccia=0.55, posa={"upper_arm": (0, -8, 0), "forearm": (12, 0, 0)})
    m = cammina(c, S, car, "Walk_Loop", tronco=0.45, curva=6)
    for lato in "LR":                                                # in volo il ginocchio sale davanti: scavalca le felci
        volo = ~m.appoggi[lato]
        i0 = next(i for i in range(m.T) if volo[i] and not volo[i - 1])
        n = int(volo.sum())
        u = np.zeros(m.T)
        u[(i0 + np.arange(n)) % m.T] = (np.arange(n) + 0.5) / n
        su = np.sin(np.pi * u ** 0.85) ** 2 * volo
        m.piedi[lato] = m.piedi[lato] + np.stack([0 * su, -0.07 * su, 0.15 * su], 1)
        tocca(m, f"foot.{lato}", rot(X, 6 * su))
    m.aggiungi("neck", X, 5)
    testa(m, 0, 0, 5 + 3 * onda(m.T, 1, 0.15))
    dita(m, 12, "LR")
    r["Walk"] = chiudi(m, True, vento=0.5, liscia=1.6)

    # saluto o avvertimento: la mano aperta, palmo in su, lentissima
    m = base(c, 5.6)
    T = m.T
    k = chiavi(T, (0, 0), (0.25, 0), (1.9, 1), (3.7, 1), (5.2, 0), (5.6, 0))
    corpo(m, avanti=0.035 * k / c.alt, lato=-0.012 * k / c.alt)
    postura(m)
    busto(m, piega=5 * k, gira=9 * k, inclina=-1.5 * k)
    testa_ferma(m, 0.65)
    respira(m, 1, 0.8)
    testa(m, -4 * k, -3 * k, 5 + chiavi(T, (0, 0), (0.6, 0), (2.4, 12), (3.8, 13), (5.4, 0), (5.6, 0)))
    occhi(m, 0, chiavi(T, (0, 0), (1.0, 0), (1.2, -12), (2.0, -12), (2.15, 0), (5.6, 0)))
    a = RIPOSO["R"]
    braccio(m, "R", [(0, *a), (0.25, *a), (1.1, 0.14, 0.27, -0.50), (1.9, 0.05, 0.47, -0.30), (2.8, 0.045, 0.485, -0.285), (3.7, 0.05, 0.475, -0.295), (4.5, 0.13, 0.27, -0.50), (5.2, *a), (5.6, *a)], gomito=(0.7, 0.45, -0.7))
    mano(m, "R", [(0, 0.10, 0.16, -1), (0.4, 0.10, 0.16, -1), (1.9, -0.05, 1, 0.03), (3.7, -0.05, 1, 0.03), (4.6, 0.05, 0.6, -0.8), (5.2, 0.10, 0.16, -1), (5.6, 0.10, 0.16, -1)], 0.95, chiavi(T, (0, 0), (0.6, 0), (1.9, 95), (3.7, 95), (4.9, 0), (5.6, 0)))
    dita(m, 6 - 26 * k + 9 * np.exp(-(((m.t - 3.0) / 0.35) ** 2)), "R")
    riposo(m, "L")
    dita(m, 7, "L")
    r["Palm"] = chiudi(m, False)

    # l'inganno: indica una strada, quella sbagliata; gli occhi tornano subito su chi guarda
    m = base(c, 5.4)
    T = m.T
    k = chiavi(T, (0, 0), (0.20, -0.05), (1.35, 1), (3.6, 1.0), (4.9, 0), (5.4, 0))
    corpo(m, lato=0.045 * k / c.alt, avanti=0.01 * k / c.alt)
    postura(m)
    busto(m, gira=24 * k, inclina=3.0 * k, piega=2 * k, quote=(0.28, 0.34, 0.38))
    testa_ferma(m, 0.35)
    respira(m, 1, 0.8)
    testa(m, chiavi(T, (0, 0), (0.15, 0), (0.95, 26), (1.9, 27), (2.75, -20), (3.8, -20), (5.1, 0), (5.4, 0)), 2 * k, 5 + chiavi(T, (0, 0), (1.9, 0), (2.8, 14), (3.8, 14), (5.0, 0), (5.4, 0)))
    occhi(m, chiavi(T, (0, 0), (0.1, 0), (0.26, 14), (1.0, 3), (1.95, 3), (2.10, -20), (2.8, -4), (3.8, -4), (5.0, 0), (5.4, 0)), 0)
    a = RIPOSO["L"]
    braccio(m, "L", [(0, *a), (0.2, *a), (0.75, 0.25, 0.20, -0.38), (1.35, 0.52, 0.40, -0.02), (1.75, 0.50, 0.38, -0.03), (2.6, 0.515, 0.395, -0.015), (3.6, 0.50, 0.38, -0.04), (4.3, 0.27, 0.20, -0.42), (4.95, *a), (5.4, *a)], gomito=(0.35, 0.5, -0.85))
    mano(m, "L", [(0, 0.10, 0.16, -1), (0.3, 0.10, 0.16, -1), (0.9, 0.45, 0.45, -0.6), (1.35, 0.80, 0.60, 0.10), (3.6, 0.80, 0.60, 0.04), (4.4, 0.35, 0.35, -0.8), (4.95, 0.10, 0.16, -1), (5.4, 0.10, 0.16, -1)], 0.95, chiavi(T, (0, 0), (0.4, 0), (1.35, -30), (3.6, -30), (4.8, 0), (5.4, 0)))
    dita(m, chiavi(T, (0, 7), (0.5, 22), (1.35, -30), (2.6, -30), (3.0, -8), (3.4, -29), (4.6, 9), (5.4, 7)), "L")
    riposo(m, "R", -0.02 * k)
    dita(m, 6 + 8 * k, "R")
    r["Mislead"] = chiudi(m, False)

    # il pane e il sale: si china, guarda a lungo, annusa, sfiora la crosta con un dito, resta. Poi si raddrizza.
    m = base(c, 9.0)
    T = m.T
    k = chiavi(T, (0, 0), (0.25, -0.05), (1.7, 1), (6.8, 1), (8.3, 0), (9, 0))
    vicino = chiavi(T, (0, 0), (2.9, 0), (3.7, 1), (4.7, 1), (5.4, 0.25), (6.8, 0.2), (7.6, 0), (9, 0))
    fiuta = sum(np.exp(-(((m.t - a) / 0.10) ** 2)) for a in (3.75, 4.10, 4.42))
    corpo(m, avanti=(0.10 * k + 0.03 * vicino) / c.alt, giu=(0.10 * k + 0.03 * vicino) / c.alt)
    postura(m)
    busto(m, piega=27 * k + 7 * vicino - 1.3 * fiuta, gira=-5 * k, quote=(0.42, 0.28, 0.30))
    testa_ferma(m, 0.42)
    respira(m, 2, 0.8)
    testa(m, chiavi(T, (0, 0), (1.7, 3), (2.9, 4), (3.7, 0), (4.7, 0), (5.5, -6), (6.8, -6), (8.2, 0), (9, 0)), -14 * k - 4 * vicino + 3 * fiuta,
          chiavi(T, (0, 5), (1.0, 5), (2.2, 19), (2.9, 19), (3.8, 0), (4.7, 0), (5.6, -17), (6.8, -18), (8.3, 5), (9, 5)))
    occhi(m, chiavi(T, (0, 0), (2.2, 0), (2.35, -7), (2.8, -7), (2.95, 6), (3.5, 0), (9, 0)), chiavi(T, (0, 0), (0.3, 0), (0.5, -14), (6.9, -12), (7.1, 6), (8.3, 0), (9, 0)))
    a = RIPOSO["R"]
    tocco = chiavi(T, (0, 0), (5.35, 0), (5.75, 1), (6.05, 0.2), (6.35, 1), (6.7, 0), (9, 0))
    # polso nel mondo: sospeso sopra il pane, poi l'indice scende due volte
    sp = m.pos("upper_arm.R")
    alto = np.repeat(mondo([-0.13, 0.44, CEPPO + 0.345])[None], T, 0) + np.stack([0.02 * onda(T, 2) - 0.15 * vicino, 0.04 * vicino, 0.008 * onda(T, 3) - 0.055 * tocco - 0.09 * vicino], 1)
    w = chiavi(T, (0, 0), (0.5, 0), (2.3, 1), (6.8, 1), (8.2, 0), (9, 0))
    giu = sp + np.array(a) * [-1, -1, 1]
    arco = np.sin(np.pi * w)[:, None] * mondo([-0.10, 0.02, 0.0])
    mira_braccio(m, "R", giu * (1 - w[:, None]) + alto * w[:, None] + arco, np.ones(T), gomito=[-0.8, 0.5, 0.1])
    mano(m, "R", [(0, 0.10, 0.16, -1), (0.6, 0.10, 0.16, -1), (2.3, -0.10, 0.75, -0.62), (5.3, -0.10, 0.75, -0.62), (5.8, -0.05, 0.6, -0.8), (6.8, -0.10, 0.75, -0.62), (8.2, 0.10, 0.16, -1), (9, 0.10, 0.16, -1)], 0.95)
    dita(m, 6 + 14 * w * (0.5 + 0.5 * onda(T, 5)) * (1 - tocco) + 6 * tocco, "R")
    # la sinistra si appoggia all'orlo del ceppo
    q = chiavi(T, (0, 0), (0.5, 0), (1.7, 1), (6.9, 1), (8.2, 0), (9, 0))
    giu = m.pos("upper_arm.L") + np.array(RIPOSO["L"]) * [1, -1, 1]
    orlo = mondo([0.30, 0.36, CEPPO + 0.095])
    arco = np.sin(np.pi * q)[:, None] * mondo([0.06, -0.06, 0.05])
    mira_braccio(m, "L", giu * (1 - q[:, None]) + orlo * q[:, None] + arco, np.ones(T), gomito=[0.85, 0.5, 0.0])
    mano(m, "L", [(0, 0.10, 0.16, -1), (0.6, 0.10, 0.16, -1), (1.6, -0.15, 0.95, -0.28), (6.9, -0.15, 0.95, -0.28), (8.2, 0.10, 0.16, -1), (9, 0.10, 0.16, -1)], 0.95)
    dita(m, 7 - 12 * k, "L")
    r["Regard"] = chiudi(m, False)

    # si sposta di lato e lascia vedere il sentiero: due passi leggeri, il braccio accompagna
    m = base(c, 4.4)
    T = m.T
    D = -DI_LATO                                                     # verso la sua destra
    k = chiavi(T, (0, 0), (0.25, 0), (2.35, 1), (4.4, 1))
    va = np.gradient(k) * FPS
    corpo(m, lato=(D * k) / c.alt, giu=(0.02 * np.sin(np.pi * k)) / c.alt, avanti=-0.03 * np.sin(np.pi * k) / c.alt)
    postura(m)
    apre = chiavi(T, (0, 0), (0.7, 0), (1.9, 1), (3.1, 1), (4.1, 0), (4.4, 0))
    busto(m, inclina=6 * va, gira=14 * apre, piega=4 * apre)
    testa_ferma(m, 0.55)
    testa(m, 12 * apre, -3 * apre, 5 + 6 * apre)
    occhi(m, chiavi(T, (0, 0), (1.4, 0), (1.55, 12), (2.9, 12), (3.05, -6), (4.0, 0), (4.4, 0)), 0)

    def passo_di_lato(lato, tempi):
        """tempi: (stacca, posa, di quanto) per ogni passo; ginocchio alto."""
        pos_, alto_ = np.zeros(T), np.zeros(T)
        for t0, t1, d in tempi:
            u = ((m.t - t0) / (t1 - t0)).clip(0, 1)
            e = u * u * u * (u * (6 * u - 15) + 10)
            pos_ += d * e
            alto_ += 0.15 * np.sin(np.pi * u) ** 2 * (1 - 0.25 * u)
            m.appoggi[lato] &= ~((m.t > t0 - 0.02) & (m.t < t1 + 0.02))
        m.piedi[lato] = m.piedi[lato] + np.stack([pos_, 0.02 * np.sin(np.pi * alto_ / 0.15), alto_], 1)
        punta = 14 * (alto_ / 0.15)
        tocca(m, f"foot.{lato}", rot(X, punta))

    passo_di_lato("R", [(0.30, 0.92, 0.50 * D), (1.45, 2.05, 0.50 * D)])
    passo_di_lato("L", [(0.90, 1.50, 0.50 * D), (2.02, 2.62, 0.50 * D)])
    a = RIPOSO["L"]
    braccio(m, "L", [(0, *a), (0.6, *a), (1.2, 0.22, 0.26, -0.42), (1.95, 0.40, 0.42, -0.24), (2.5, 0.47, 0.38, -0.22), (3.1, 0.45, 0.38, -0.25), (3.7, 0.25, 0.20, -0.50), (4.15, *a), (4.4, *a)], gomito=(0.5, 0.5, -0.7))
    mano(m, "L", [(0, 0.10, 0.16, -1), (0.7, 0.10, 0.16, -1), (1.95, 0.45, 0.9, -0.05), (3.1, 0.6, 0.8, -0.05), (3.8, 0.2, 0.4, -0.9), (4.15, 0.10, 0.16, -1), (4.4, 0.10, 0.16, -1)], 0.95, chiavi(T, (0, 0), (0.9, 0), (1.95, 85), (3.1, 85), (4.0, 0), (4.4, 0)))
    dita(m, 7 - 26 * apre, "L")
    riposo(m, "R", 0.03 * np.sin(np.pi * k))
    dita(m, 6, "R")
    r["StepAside"] = chiudi(m, False)

    # ride senza suono, come vento in una siepe: parte dalle spalle, la testa va indietro, la chioma sussulta
    m = base(c, 5.0)
    T = m.T
    k = chiavi(T, (0, 0), (0.35, 0), (1.0, 0.55), (1.7, 1), (3.3, 0.9), (4.4, 0), (5, 0))
    f = 4.3 - 0.35 * m.t                                             # sussulti che rallentano
    fase = 2 * np.pi * np.cumsum(f) / FPS
    s_ = k * (np.sin(fase) + 0.25 * np.sin(2 * fase + 0.6))
    indietro = chiavi(T, (0, 0), (0.3, 0), (0.9, -0.55), (1.9, 1), (2.8, 0.85), (3.4, -0.25), (4.4, 0), (5, 0))
    corpo(m, avanti=(-0.045 * indietro + 0.004 * s_) / c.alt, giu=(0.025 * k + 0.006 * s_) / c.alt)
    postura(m)
    busto(m, piega=-15 * indietro + 2.4 * s_, inclina=2.5 * k * np.sin(2 * np.pi * 0.35 * m.t), quote=(0.22, 0.36, 0.42))
    testa_ferma(m, 0.35)
    testa(m, 6 * k * np.sin(2 * np.pi * 0.4 * m.t + 0.8), 17 * indietro - 2.0 * np.roll(s_, 3), 5 + 7 * k)
    for lato, s in LATI:
        m.aggiungi(f"shoulder.{lato}", Y, -s * (7 * k + 3.2 * s_))
    occhi(m, 0, 8 * indietro.clip(0))
    a, b = RIPOSO["R"], RIPOSO["L"]
    braccio(m, "R", [(0, *a), (0.4, *a), (1.2, -0.05, 0.34, -0.42), (1.6, -0.12, 0.315, -0.43), (3.4, -0.12, 0.315, -0.43), (4.2, 0.10, 0.18, -0.58), (4.7, *a), (5, *a)], gomito=(0.9, 0.35, -0.3))
    mano(m, "R", [(0, 0.10, 0.16, -1), (0.5, 0.10, 0.16, -1), (1.6, -0.95, 0.25, -0.1), (3.4, -0.95, 0.25, -0.1), (4.4, 0.10, 0.16, -1), (5, 0.10, 0.16, -1)], 0.9)
    dita(m, 6 + 18 * k, "R")
    riposo(m, "L", 0.02 * k)
    dita(m, 7 + 10 * k + 5 * s_, "L")
    r["Laugh"] = chiudi(m, False, liscia=1.0, brezza=1 + 2.2 * k)

    def albero(m, corpo_, sin, des, capo):
        """La posa in cui diventa tronco, sempre la stessa: il guscio di corteccia (`examples/leshy/tronco.py`) è costruito su questa. Quattro curve
        0-1 perché la corteccia sale dai piedi: prima si ferma il busto, poi le braccia fanno da rami spezzati, il capo per ultimo."""
        corpo(m, lato=0.02 * corpo_ / c.alt, avanti=-0.01 * corpo_ / c.alt)
        postura(m, curvo=1 - 0.7 * corpo_)
        busto(m, piega=-5 * corpo_, gira=-16 * corpo_, inclina=5 * corpo_, quote=(0.34, 0.33, 0.33))
        testa_ferma(m, 0.35)
        testa(m, -10 * capo, -9 * capo, 5 + 9 * capo)
        occhi(m, 0, -5 * capo)
        for lato, k, fine, dita_ in (("L", sin, (0.36, -0.03, 0.40), (0.35, -0.10, 1.0)), ("R", des, (0.37, 0.10, 0.10), (0.75, 0.25, 0.75))):
            s = 1 if lato == "L" else -1
            m.aggiungi(f"shoulder.{lato}", Y, -s * (15 if lato == "L" else 6) * k)
            a, k3 = np.array(RIPOSO[lato]), k[:, None]
            arco = np.sin(np.pi * k.clip(0, 1))[:, None] * np.array([0.20, 0.12, 0.0])
            p = m.pos(f"upper_arm.{lato}") + (a * (1 - k3) + np.array(fine) * k3 + arco) * [s, -1, 1]
            mira_braccio(m, lato, p, np.ones(m.T), gomito=[s * 0.8, 0.45, -0.5])
            punta_mano(m, lato, (np.array([0.10, 0.16, -1.0]) * (1 - k3) + np.array(dita_) * k3 + arco) * [s, -1, 1], 0.92, -s * 20 * k)
            dita(m, 7 - 20 * k, lato)

    # colpito: la lama trova legno. Un sussulto, e la posa da albero scatta prima che il colpo sia finito
    m = base(c, 1.5)
    T = m.T
    k = chiavi(T, (0, 0), (0.10, 1), (0.30, 0.5), (0.62, 0), (1.5, 0))
    sf = np.exp(-6.0 * m.t) * np.sin(2 * np.pi * 5.0 * (m.t - 0.05).clip(0))
    corpo(m, avanti=(-0.045 * k - 0.012 * sf) / c.alt)
    busto(m, piega=7 * k + 3 * sf, gira=-9 * k)
    albero(m, chiavi(T, (0, 0), (0.05, 0), (0.42, 1.06), (0.60, 1), (1.5, 1)), chiavi(T, (0, 0), (0.05, 0), (0.50, 1.07), (0.70, 1), (1.5, 1)),
           chiavi(T, (0, 0), (0.05, 0), (0.46, 1.07), (0.66, 1), (1.5, 1)), chiavi(T, (0, 0), (0.08, 0), (0.55, 1.05), (0.75, 1), (1.5, 1)))
    r["Part"] = chiudi(m, False, liscia=0.8, brezza=1 + 2 * k)

    # si nasconde: smette di essere un uomo. Si drizza, le braccia salgono da rami, il capo si piega e resta lì; la corteccia intanto sale dai piedi
    m = base(c, 3.2)
    T = m.T
    k = chiavi(T, (0, 0), (0.22, -0.05), (1.15, 1.03), (1.45, 1), (3.2, 1))
    fremito = 0.5 * np.exp(-(((m.t - 1.5) / 0.35) ** 2)) * np.sin(2 * np.pi * 6 * m.t)
    busto(m, gira=fremito)
    albero(m, k, chiavi(T, (0, 0), (0.30, 0), (0.42, -0.03), (1.70, 1.03), (2.0, 1), (3.2, 1)), chiavi(T, (0, 0), (0.18, 0), (0.30, -0.03), (1.45, 1.03), (1.75, 1), (3.2, 1)),
           chiavi(T, (0, 0), (0.7, 0), (1.9, 1.02), (2.2, 1), (3.2, 1)))
    r["Vanish"] = chiudi(m, False, liscia=1.6, brezza=chiavi(T, (0, 1), (0.8, 2.6), (2.2, 0.3), (3.2, 0)))

    # si offre al libro: una mano al petto, il capo basso, poi le due mani aperte
    m = base(c, 6.0)
    T = m.T
    k = chiavi(T, (0, 0), (0.25, 0), (1.5, 1), (2.6, 1), (3.5, 0.15), (4.8, 0.1), (5.6, 0), (6, 0))
    ap = chiavi(T, (0, 0), (2.6, 0), (3.6, 1), (4.7, 1), (5.6, 0), (6, 0))
    corpo(m, avanti=(0.03 * k + 0.02 * ap) / c.alt, giu=0.03 * k / c.alt)
    postura(m)
    busto(m, piega=21 * k + 3 * ap, quote=(0.45, 0.28, 0.27))
    testa_ferma(m, 0.5)
    respira(m, 1, 0.8)
    testa(m, 0, -17 * k + 3 * ap, 5 * (1 - k) + 5 * ap)
    a, b = RIPOSO["R"], RIPOSO["L"]
    braccio(m, "R", [(0, *a), (0.3, *a), (0.9, 0.06, 0.32, -0.42), (1.5, -0.14, 0.24, -0.17), (2.6, -0.14, 0.24, -0.17), (3.1, 0.02, 0.36, -0.28), (3.7, 0.16, 0.40, -0.33), (4.7, 0.17, 0.39, -0.34), (5.55, *a), (6, *a)], gomito=(0.9, 0.2, -0.5))
    mano(m, "R", [(0, 0.10, 0.16, -1), (0.4, 0.10, 0.16, -1), (1.5, -0.9, 0.15, 0.35), (2.6, -0.9, 0.15, 0.35), (3.7, 0.15, 1, 0.05), (4.7, 0.15, 1, 0.05), (5.55, 0.10, 0.16, -1), (6, 0.10, 0.16, -1)], 0.95, 90 * ap)
    braccio(m, "L", [(0, *b), (2.6, *b), (3.7, 0.18, 0.39, -0.34), (4.7, 0.19, 0.38, -0.35), (5.55, *b), (6, *b)], gomito=(0.8, 0.4, -0.6))
    mano(m, "L", [(0, 0.10, 0.16, -1), (2.7, 0.10, 0.16, -1), (3.7, 0.18, 1, 0.05), (4.7, 0.18, 1, 0.05), (5.55, 0.10, 0.16, -1), (6, 0.10, 0.16, -1)], 0.95, 90 * ap)
    dita(m, 7 - 26 * ap, "LR")
    r["Bow"] = chiudi(m, False)
    return r


if __name__ == "__main__":
    pesi, wren, esce = sys.argv[1:4]
    solo = sys.argv[4].split(",") if len(sys.argv) > 4 else None
    corpo_ = corpo_da(pesi)
    corpo_.lato = np.load(pesi)["lato"]
    dati = {"ossa": np.array(corpo_.nomi)}
    for k_, (m_, ciclo_) in leshy(corpo_, Sorgente(wren)).items():
        if solo and k_ not in solo:
            continue
        dati[f"D_{k_}"] = np.stack([m_.D[n] for n in corpo_.nomi], 1).astype(np.float32)
        dati[f"B_{k_}"], dati[f"C_{k_}"], dati[f"V_{k_}"] = m_.bacino, ciclo_, m_.v
        print("RESULT", k_, round(m_.T / FPS, 2), controlla(m_, ciclo_), flush=True)
    np.savez_compressed(esce, **dati)
