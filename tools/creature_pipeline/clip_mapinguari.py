"""Le clip del mapinguari: quattro metri di pelo, una bocca verticale con due paia di labbra e una lingua, zoccoli al contrario.

Usa i mattoni di `clip_incontri.py`. In più: `fauci` apre le labbra di lato, `lingua` muove la catena, `galoppo` scrive da zero la carica
sulle nocche (le gambe di Wren qui non servono: è una corsa a quattro appoggi).
Ogni attacco dura quanto il suo file in `src/resources/attacks/`.

Uso: python clip_mapinguari.py <pesi.npz> <wren.npz> <uscita.npz> [clip,clip...]
"""
import sys

import numpy as np
from clip_incontri import LATI, base, braccia_posa, busto, cammina, chiudi, corpo, fremito, mano, piede, scossa, tempi, testa_ferma, tocca
from clip_piccolo_popolo import chiavi, corpo_da, dita, mira_braccio, onda
from movimento import FPS, Moto, Sorgente, X, Y, Z, controlla, frazione, rot

CAR = dict(ritmo=0.58, passo=1.05, suola=0.35, falcata=0.0, alza=1.25, rimbalzo=1.35, basso=0.016, largo=0.0, dondola=5.5, braccia=0.8, ginocchia=10, posa={"upper_arm": (6, 4, 0), "forearm": (14, 0, 6)})  # fmt: skip
RIP = (0.090, 0.080, -0.435)                                         # polso a riposo rispetto alla spalla, in altezze del corpo
G = CAR["ginocchia"]


def fauci(m, gradi, basso=None):
    """Apre la bocca verticale: gradi di ogni labbro verso l'esterno (negativo: i denti si incastrano). `basso`: metà inferiore, se diversa."""
    su = np.broadcast_to(np.asarray(gradi, float), (m.T,))
    giu = su if basso is None else np.broadcast_to(np.asarray(basso, float), (m.T,))
    for lato, s in LATI:
        m.aggiungi_locale(f"lip_up.{lato}", Z, s * su)
        m.aggiungi_locale(f"lip_low.{lato}", Z, s * giu)


def lingua(m, fuori, n=2, ampio=1.0, frusta=0.0):
    """Lingua: `fuori` gradi in avanti per osso, un'onda che corre verso la punta e, se serve, una frustata laterale."""
    for i, o in enumerate(m.c.catena("tongue")):
        k = 0.4 + 0.3 * i
        m.aggiungi_locale(o, X, -np.asarray(fuori, float) * k + 5 * ampio * k * onda(m.T, n, -0.13 * i))
        m.aggiungi_locale(o, Z, 4 * ampio * k * onda(m.T, n, 0.3 - 0.13 * i) + np.asarray(frusta, float) * k)


def occhio(m, dx, su=0.0):
    m.aggiungi_locale("eye.R", Z, np.broadcast_to(np.asarray(dx, float), (m.T,)))
    m.aggiungi_locale("eye.R", X, -np.broadcast_to(np.asarray(su, float), (m.T,)))


def respira(m, n, forza=1.0, fase=0.0):
    f = onda(m.T, n, fase)
    m.aggiungi("chest", X, -1.9 * forza * f, dietro=("neck",))
    for lato, s in LATI:
        m.aggiungi(f"shoulder.{lato}", Y, -s * 2.6 * forza * onda(m.T, n, fase - 0.05))
    m.bacino[:, 2] += 0.0025 * m.c.alt * forza * f


def ritardo(v, n):
    return np.r_[np.repeat(v[0], n), v[: len(v) - n]] if n else v


def attesa(c):
    """Aspetta curvo, sposta il peso da un fianco all'altro; la bocca respira e la lingua assaggia l'aria."""
    m = base(c, 8.0, True)
    q = np.tanh(2.0 * onda(m.T, 1)) / np.tanh(2.0)
    corpo(m, giu=0.018, lato=0.028 * q)
    busto(m, piega=8, inclina=2.8 * q, gira=5 * onda(m.T, 1, -0.05))
    testa_ferma(m, 0.8)
    respira(m, 2, 1.4)
    m.aggiungi("head", Z, 12 * onda(m.T, 1, -0.14) + 4 * onda(m.T, 2, 0.2))
    m.aggiungi("head", X, -4 + 2.5 * onda(m.T, 2, 0.12))
    braccia_posa(m, avanti=9 + 3 * onda(m.T, 2, -0.1), apre=3 + 1.5 * onda(m.T, 2), gomito=12 + 4 * onda(m.T, 2, -0.15))
    dita(m, 8 + 16 * onda(m.T, 2, 0.2).clip(0) ** 2, "R")
    dita(m, 8 + 14 * onda(m.T, 2, 0.6).clip(0) ** 2, "L")
    fauci(m, -2.5 + 3.5 * onda(m.T, 2, 0.08), -2.5 + 3.5 * onda(m.T, 2, -0.02))
    lingua(m, 5 + 6 * onda(m.T, 2, 0.3).clip(0), 2, 0.9)
    occhio(m, 11 * np.tanh(3 * onda(m.T, 1, 0.06)), 0)
    return chiudi(m, True, G)


def passo(c, S, stanco=False):
    """Passo pesante sugli zoccoli rovesciati: il busto oscilla, le mani quasi sfiorano terra."""
    car = dict(CAR)
    if stanco:
        car.update(ritmo=0.44, passo=0.72, alza=0.75, rimbalzo=1.4, basso=0.034, dondola=7.5, braccia=0.45, posa={"upper_arm": (20, -1, 0), "forearm": (8, 0, 2)})
    m = cammina(c, S, car, "Walk_Loop", tronco=0.75, curva=20 if stanco else 11)
    m.aggiungi("head", X, 2.6 * onda(m.T, 2, 0.10) - (0 if stanco else 6))
    if stanco:
        m.aggiungi("neck", X, 9)
    dita(m, 12)
    fauci(m, 5 + 5 * onda(m.T, 2) if stanco else 1 + 3 * onda(m.T, 2))
    lingua(m, 24 + 8 * onda(m.T, 2) if stanco else 7 + 5 * onda(m.T, 2, 0.1), 2, 1.3 if stanco else 0.9)
    return chiudi(m, True, car["ginocchia"], liscia=1.2)


def galoppo(c, T=50):
    """Carica sulle nocche, sul posto: mani a terra, gli zoccoli passano fra le braccia, spinta, un attimo di volo.

    Fase 0: gli zoccoli toccano. Appoggio zoccoli 0,00-0,36; mani 0,46-0,82. In appoggio tutto arretra alla stessa velocità, quindi non scivola."""
    m = base(c, T / FPS, True)
    a = c.alt
    f = np.arange(T) / T
    falcata = 1.02 * a                                               # metri per ciclo
    m.v = falcata / (T / FPS)
    pitch = 50 - 9 * np.cos(2 * np.pi * (f - 0.20))                 # il busto si raccoglie quando gli zoccoli passano avanti
    busto(m, piega=pitch, quote=(0.62, 0.20, 0.18), inclina=3.0 * onda(T, 1, 0.1), gira=5 * onda(T, 1, 0.3))
    m.aggiungi("neck", X, -0.46 * pitch)
    m.aggiungi("head", X, -0.36 * pitch + 5 * onda(T, 1, 0.15))
    m.bacino[:, 2] = c.testa["hips"][2] * (0.95 + 0.05 * np.cos(2 * np.pi * (f - 0.74)))
    m.bacino[:, 1] = c.testa["hips"][1] + 0.075 * a + 0.030 * a * np.cos(2 * np.pi * (f - 0.65))

    def ciclo(dal, dura, centro, alto):
        """Traccia (avanti, su) di un appoggio: retta all'indietro a terra, arco in volo con velocità continua."""
        u = (f - dal) % 1.0
        terra = u < dura
        mezzo = falcata * dura / 2
        y = np.where(terra, centro + mezzo - falcata * u, 0.0)
        w = ((u - dura) / (1 - dura)).clip(0, 1)
        # Hermite: parte e arriva con la velocità del terreno, così il piede non sbatte
        p0, p1, v0 = centro - mezzo, centro + mezzo, -falcata * (1 - dura)
        h = (2 * w**3 - 3 * w**2 + 1) * p0 + (w**3 - 2 * w**2 + w) * v0 + (-2 * w**3 + 3 * w**2) * p1 + (w**3 - w**2) * v0
        return np.where(terra, y, h), np.where(terra, 0.0, alto * np.sin(np.pi * w) ** 1.5), terra

    for lato, s in LATI:
        d = 0.045 * (s > 0)                                          # il lato sinistro arriva un attimo dopo: niente salto a piedi uniti
        av, su, terra = ciclo(d, 0.27, -0.045 * a, 0.065 * a)
        r = c.testa[f"foot.{lato}"]
        m.piedi[lato] = np.stack([np.full(T, r[0] * 1.02), -av - 0.02 * a, r[2] + su], 1)
        m.D[f"foot.{lato}"] = rot(X, 24 * np.sin(np.pi * (((f - d - 0.27) % 1.0) / 0.73).clip(0, 1)) * (~terra))
        m.D[f"toe.{lato}"] = m.D[f"foot.{lato}"].copy()
        m.appoggi[lato] = terra
    for lato, s in LATI:
        d = 0.055 * (s < 0)
        av, su, terra = ciclo(0.46 + d, 0.34, 0.47 * a, 0.11 * a)
        p = np.stack([np.full(T, s * 0.255 * a), -av, 0.215 * a + su], 1)
        mira_braccio(m, lato, p, np.ones(T), [s * 1.0, 0.75, 0.15])
        # nocche: la mano sta quasi dritta sotto il polso, le dita chiuse
        volo = np.sin(np.pi * (((f - 0.46 - d - 0.34) % 1.0) / 0.66).clip(0, 1)) * (~terra)
        tocca(m, f"hand.{lato}", rot(X, 8 + 34 * volo), 0.9)
    dita(m, 78)
    testa_su = 6 * onda(T, 1, 0.4)
    m.aggiungi("head", X, testa_su)
    fauci(m, 9 + 7 * onda(T, 1, 0.05), 12 + 8 * onda(T, 1, -0.05))
    lingua(m, 16 + 14 * onda(T, 1, 0.55), 1, 2.2, 10 * onda(T, 1, 0.2))
    return chiudi(m, True, G, vento=0.4, liscia=1.0)


def balzo(c):
    """Agguato: si acquatta a terra per un secondo e più, solo l'occhio si muove; poi esplode e atterra sui pugni a bocca spalancata."""
    w, a, rec = tempi("mp_ambush_leap")
    T = w + a + rec
    m = base(c, T)
    giu = chiavi(m.T, (0, 0), (0.45, 0.85), (w - 0.32, 0.92), (w - 0.14, 1.12), (w + 0.02, 0.05), (w + 0.16, 0), (T, 0))
    volo = chiavi(m.T, (0, 0), (w - 0.06, 0), (w + 0.18, 1), (w + a * 0.92, 0), (T, 0))
    urto = chiavi(m.T, (0, 0), (w + a * 0.70, 0), (w + a, 1), (w + a + 0.30, 0.86), (w + a + 0.62, 0.5), (T - 0.12, 0), (T, 0))
    corpo(m, avanti=-0.045 * giu + 0.05 * volo + 0.055 * urto, giu=0.015 + 0.125 * giu - 0.175 * volo + 0.135 * urto + scossa(m.T, w + a, 0.008, 5))
    busto(m, piega=40 * giu - 26 * volo + 60 * urto + fremito(m.T, 0.6, w - 0.2, 0.8, 8), quote=(0.34, 0.30, 0.36))
    testa_ferma(m, 0.72)
    m.aggiungi("neck", X, -8 * giu - 12 * volo - 6 * urto)
    m.aggiungi("head", X, -6 * giu + scossa(m.T, w + a, 6, 4, 5))
    m.aggiungi("head", Z, 7 * chiavi(m.T, (0, 0), (0.6, 1), (0.95, -1), (w - 0.2, 0), (T, 0)))
    for lato, s in LATI:
        d = 0.02 * (s > 0)
        mano(m, lato, [(0, *RIP), (0.45, 0.13, 0.13, -0.33), (w - 0.30, 0.14, 0.10, -0.33), (w - 0.13, 0.19, -0.12, -0.30), (w - 0.01 + d, 0.32, 0.03, -0.07), (w + 0.11 + d, 0.25, 0.10, 0.22), (w + 0.22 + d, 0.17, 0.25, 0.26), (w + a + d, 0.045, 0.20, -0.44), (w + a + 0.45, 0.06, 0.19, -0.44), (T - 0.22, *RIP), (T, *RIP)], gomito=[1, -0.15, -0.25], suolo=0.17)
        su = [(0, 0, 0, 0), (w - 0.05, 0, 0, 0), (w + 0.16 + d, 0.012, -0.05, 0.165), (w + a * 0.86 + d, 0.03, 0.07, 0.0), (w + a + 0.62, 0.03, 0.07, 0.0), (w + a + 0.62 + 0.18 + 0.12 * (s > 0), 0.015, 0.03, 0.022), (T - 0.12, 0, 0, 0), (T, 0, 0, 0)]
        piede(m, lato, su, punta=chiavi(m.T, (0, 0), (w - 0.10, 0), (w + 0.12, 26), (w + a * 0.86, 0), (T, 0)))
    dita(m, 14 + 26 * giu - 24 * volo + 52 * urto)
    k = chiavi(m.T, (0, 0), (0.4, -0.25), (w - 0.25, -0.30), (w + 0.12, 1), (w + a, 1.08), (w + a + 0.35, 0.45), (T - 0.1, 0), (T, 0))
    fauci(m, 25 * k + fremito(m.T, w, w + a + 0.2, 1.2, 8), 28 * k)
    lingua(m, 30 * k.clip(0), 3, 1.0 + 1.0 * volo, 22 * urto * np.sin(2 * np.pi * 1.6 * m.t))
    occhio(m, 14 * chiavi(m.T, (0, 0), (0.55, 1), (0.95, -1), (w - 0.25, 0), (T, 0)), -4 * giu)
    return chiudi(m, False, G + 14, liscia=1.0)


def morso(c):
    """Morso verticale: si apre dal naso al ventre, abbraccia la preda e la chiude dentro."""
    w, a, rec = tempi("mp_vertical_bite")
    T = w + a + rec
    m = base(c, T)
    k = chiavi(m.T, (0, 0), (0.10, 0.12), (w - 0.18, 1), (w - 0.10, 1.03), (w + 0.05, 0), (T, 0))
    h = chiavi(m.T, (0, 0), (w - 0.14, 0), (w + 0.08, 1), (w + a, 0.95), (w + a + 0.30, 0.55), (T - 0.10, 0), (T, 0))
    corpo(m, avanti=-0.045 * k + 0.095 * h, giu=0.015 - 0.004 * k + 0.055 * h)
    for osso, q, rit in (("hips", 0.30, 0), ("spine", 0.36, 2), ("chest", 0.34, 4)):
        m.aggiungi(osso, X, q * (-19 * ritardo(k, rit) + 33 * ritardo(h, rit)))
    testa_ferma(m, 0.7)
    m.aggiungi("neck", X, -9 * k + 5 * h)
    m.aggiungi("head", X, -8 * k + 8 * h + scossa(m.T, w + 0.10, 5, 6, 7))
    for lato, s in LATI:
        d = 0.015 * (s > 0)
        mano(m, lato, [(0, *RIP), (w - 0.18, 0.29, 0.04, -0.10), (w - 0.10, 0.30, 0.04, -0.08), (w + 0.09 + d, 0.02, 0.27, -0.20), (w + a, -0.055, 0.235, -0.205), (w + a + 0.18, -0.045, 0.225, -0.22), (T - 0.18, *RIP), (T, *RIP)], gomito=[1, 0.05, -0.25])
    piede(m, "R", [(0, 0, 0, 0), (w - 0.24, 0, 0, 0), (w - 0.10, 0.01, 0.055, 0.032), (w + 0.03, 0.012, 0.11, 0), (w + a + 0.28, 0.012, 0.11, 0), (T - 0.28, 0.005, 0.05, 0.024), (T - 0.08, 0, 0, 0), (T, 0, 0, 0)])
    dita(m, 10 - 22 * k + 50 * h)
    b = chiavi(m.T, (0, 0), (0.08, -0.12), (w - 0.14, 1), (w - 0.01, 1.06), (w + 0.10, -0.30), (w + 0.20, 0.02), (w + 0.31, -0.28), (w + a + 0.25, -0.18), (T - 0.15, 0), (T, 0))   # due colpi di mascelle: morde e rimastica
    fauci(m, 27 * b, 30 * np.r_[np.repeat(b[0], 2), b[:-2]])
    lingua(m, 32 * b.clip(0), 2, 1.0, 14 * k)
    occhio(m, 0, -8 * k)
    return chiudi(m, False, G, liscia=0.9)


def urlo(c):
    """Urlo: afferra le proprie labbra e le strappa di lato, la testa al cielo, il ventre in fuori: l'ombelico resta scoperto."""
    w, a, rec = tempi("mp_howl")
    T = w + a + rec
    m = base(c, T)
    k = chiavi(m.T, (0, 0), (w - 0.30, 1), (w - 0.18, 1), (w + 0.02, 0), (T, 0))
    h = chiavi(m.T, (0, 0), (w - 0.18, 0), (w + 0.10, 1), (w + a, 0.96), (w + a + 0.45, 0.25), (T - 0.12, 0), (T, 0))
    corpo(m, avanti=-0.02 * k + 0.035 * h, giu=0.015 + 0.040 * k + 0.018 * h)
    busto(m, piega=20 * k - 24 * h + fremito(m.T, w, w + a, 1.2, 7), quote=(0.20, 0.36, 0.44))
    testa_ferma(m, 0.6)
    m.aggiungi("neck", X, 9 * k - 13 * h)
    m.aggiungi("head", X, 7 * k - 15 * h + fremito(m.T, w, w + a, 1.6, 8, 1))
    m.aggiungi("head", Z, 8 * h * np.sin(2 * np.pi * 1.1 * (m.t - w)) + fremito(m.T, w, w + a, 2.0, 6, 2))
    b = -0.22 * k + 1.0 * h
    for lato, s in LATI:
        mano(m, lato, [(0, *RIP), (w - 0.30, -0.135, 0.205, -0.17), (w - 0.18, -0.140, 0.205, -0.165), (w + 0.10, -0.045, 0.225, -0.125), (w + a, -0.040, 0.225, -0.12), (w + a + 0.30, 0.10, 0.16, -0.26), (T - 0.15, *RIP), (T, *RIP)], gomito=[1, 0.05, 0.12])
        m.aggiungi(f"forearm.{lato}", X, fremito(m.T, w, w + a, 1.5, 7, 3))
        m.aggiungi(f"shoulder.{lato}", Y, -s * (7 * h))
    dita(m, 8 + 62 * chiavi(m.T, (0, 0), (w - 0.32, 0.1), (w - 0.18, 1), (w + a, 1), (w + a + 0.25, 0.1), (T, 0)))
    fauci(m, 28 * b + fremito(m.T, w, w + a, 2.2, 9), 24 * b + fremito(m.T, w, w + a, 2.4, 9, 4))
    lingua(m, 46 * h, 3, 1.0 + 2.2 * h, 26 * h * np.sin(2 * np.pi * 2.4 * (m.t - w)))
    piede(m, "L", [(0, 0, 0, 0), (w - 0.42, 0, 0, 0), (w - 0.26, 0.02, -0.02, 0.03), (w - 0.10, 0.045, -0.035, 0), (w + a + 0.5, 0.045, -0.035, 0), (T - 0.38, 0.02, -0.015, 0.022), (T - 0.14, 0, 0, 0), (T, 0, 0, 0)])
    occhio(m, 0, -12 * h)
    return chiudi(m, False, G, vento=1.0, liscia=1.0)


def asta(m, chiavi_):
    """Direzione del ramo impugnato (osso `prop`): chiavi (secondi, destra, avanti, su). Il giro su sé stesso è il minimo possibile."""
    k = np.array(chiavi_, float)
    v = np.stack([chiavi(m.T, *zip(k[:, 0], k[:, i])) for i in (1, 2, 3)], 1) * [-1, -1, 1]
    v /= np.linalg.norm(v, axis=1, keepdims=True)
    R, prima = np.eye(3), np.array([0.0, -1.0, 0.0])                 # a riposo l'osso punta in avanti
    fuori = np.empty((m.T, 3, 3))
    for t in range(m.T):
        w = np.cross(prima, v[t])
        K = np.array([[0, -w[2], w[1]], [w[2], 0, -w[0]], [-w[1], w[0], 0]])
        R = (np.eye(3) + K + K @ K / (1 + prima @ v[t])) @ R
        fuori[t], prima = R, v[t]
    m.D["prop"] = fuori


def palma(c):
    """Clava: strappa dal suolo un ramo caduto (0,28 s), lo porta dietro la spalla destra e falcia da destra a sinistra; lo lascia a 0,30 s dalla fine del colpo."""
    w, a, rec = tempi("mp_palm_swing")
    T = w + a + rec
    m = base(c, T)
    g = chiavi(m.T, (0, 0), (0.26, 1), (0.34, 0.95), (w - 0.24, 0), (T, 0))
    k = chiavi(m.T, (0, 0), (0.30, 0.1), (w - 0.20, 1), (w - 0.13, 1.02), (w + 0.03, 0), (T, 0))
    h = chiavi(m.T, (0, 0), (w - 0.15, 0), (w + 0.06, 0.62), (w + 0.26, 1), (w + a + 0.12, 1), (T - 0.15, 0), (T, 0))
    corpo(m, avanti=0.02 * g - 0.04 * k + 0.07 * h, giu=0.015 + 0.075 * g + 0.028 * k + 0.045 * h, lato=-0.03 * g - 0.045 * k + 0.05 * h)
    for osso, q, rit in (("hips", 0.36, 0), ("spine", 0.26, 2), ("chest", 0.38, 4)):
        gg, kk, hh = ritardo(g, rit), ritardo(k, rit), ritardo(h, rit)
        m.aggiungi(osso, Z, q * (-14 * gg - 48 * kk + 60 * hh))
        m.aggiungi(osso, X, q * (34 * gg - 8 * kk + 26 * hh))
        m.aggiungi(osso, Y, q * (-12 * gg))
    testa_ferma(m, 0.85)
    m.aggiungi("head", X, 10 * g - 5 * k + 5 * h)
    mano(m, "R", [(0, *RIP), (0.24, 0.13, 0.13, -0.47), (0.33, 0.13, 0.13, -0.47), (0.46, 0.23, 0.10, -0.30), (w - 0.22, 0.22, -0.06, 0.13), (w - 0.14, 0.21, -0.09, 0.15), (w - 0.02, 0.27, 0.10, 0.02), (w + 0.08, 0.14, 0.25, -0.08), (w + 0.17, -0.05, 0.28, -0.12), (w + 0.28, -0.19, 0.22, -0.13), (w + a, -0.24, 0.14, -0.11), (w + a + 0.22, -0.23, 0.12, -0.16), (T - 0.42, 0.0, 0.17, -0.33), (T - 0.08, *RIP), (T, *RIP)], gomito=[1, -0.35, -0.1], suolo=0.13)
    mano(m, "L", [(0, *RIP), (0.28, 0.17, 0.05, -0.36), (w - 0.18, 0.05, 0.25, -0.05), (w - 0.02, 0.20, 0.18, -0.02), (w + 0.16, 0.30, -0.02, -0.08), (w + a, 0.29, -0.09, -0.16), (w + a + 0.2, 0.26, -0.07, -0.22), (T - 0.12, *RIP), (T, *RIP)], gomito=[1, -0.1, -0.45])
    piede(m, "R", [(0, 0, 0, 0), (w - 0.32, 0, 0, 0), (w - 0.15, 0.01, 0.06, 0.038), (w - 0.01, 0.01, 0.115, 0), (w + a + 0.32, 0.01, 0.115, 0), (T - 0.30, 0, 0.05, 0.026), (T - 0.07, 0, 0, 0), (T, 0, 0, 0)])
    dita(m, 10 + 58 * chiavi(m.T, (0, 0), (0.20, -0.2), (0.32, 1), (w + a + 0.26, 1), (w + a + 0.40, 0), (T, 0)), "R")
    dita(m, 10 + 12 * k, "L")
    asta(m, [(0, 0.2, 0.35, -0.92), (0.33, 0.2, 0.35, -0.92), (0.46, 0.70, 0.35, -0.62), (0.56, 0.92, -0.15, 0.20), (w - 0.22, 0.45, -0.55, 0.70), (w - 0.14, 0.25, -0.75, 0.62), (w - 0.02, 0.95, -0.12, 0.26), (w + 0.08, 0.66, 0.75, -0.04), (w + 0.17, -0.35, 0.93, -0.12), (w + 0.28, -0.95, 0.25, -0.05), (w + a, -0.90, -0.40, 0.08), (w + a + 0.22, -0.80, -0.50, -0.20), (T, -0.80, -0.50, -0.20)])
    b = chiavi(m.T, (0, 0), (0.3, 0.15), (w - 0.2, 0.2), (w + 0.03, 1), (w + a, 0.8), (T - 0.3, 0.05), (T, 0))
    fauci(m, 17 * b, 20 * b)
    lingua(m, 22 * b, 2, 1.2, -24 * k + 30 * h)
    return chiudi(m, False, G, liscia=1.0)


def ruggito(c):
    """Si alza in tutta la sua altezza, si batte il ventre due volte ai lati della bocca, poi la spalanca con le braccia aperte."""
    T = 3.8
    m = base(c, T)
    k = chiavi(m.T, (0, 0), (0.38, 1), (1.20, 0.9), (1.50, 0.1), (T, 0))
    h = chiavi(m.T, (0, 0), (1.26, 0), (1.58, 1), (2.90, 0.95), (T - 0.15, 0), (T, 0))
    b1, b2 = scossa(m.T, 0.60, 1.0, 5, 7), scossa(m.T, 1.02, 1.0, 5, 7)
    corpo(m, giu=0.015 + 0.035 * k - 0.010 * h, avanti=0.02 * k + 0.015 * h)
    busto(m, piega=15 * k - 17 * h + 2.6 * (b1 + b2) + fremito(m.T, 1.6, 2.9, 1.4, 7), gira=9 * chiavi(m.T, (0, 0), (0.44, 0.6), (0.60, -1), (0.88, -0.4), (1.02, 1), (1.35, 0), (T, 0)))
    testa_ferma(m, 0.75)
    m.aggiungi("neck", X, 6 * k - 13 * h)
    m.aggiungi("head", X, 3 * k - 12 * h)
    m.aggiungi("head", Z, 9 * h * np.sin(2 * np.pi * 0.85 * (m.t - 1.6)) + fremito(m.T, 1.6, 2.9, 2.0, 6))
    fine = [(1.52, 0.29, 0.10, 0.02), (1.68, 0.33, 0.06, 0.05), (2.85, 0.32, 0.06, 0.02), (T - 0.30, 0.13, 0.05, -0.41), (T, *RIP)]
    mano(m, "R", [(0, *RIP), (0.38, 0.17, 0.18, -0.10), (0.48, 0.17, 0.19, -0.09), (0.60, -0.075, 0.215, -0.24), (0.72, -0.03, 0.23, -0.23), (1.08, 0.06, 0.22, -0.18), *fine], gomito=[1, 0.0, -0.35])
    mano(m, "L", [(0, *RIP), (0.42, 0.10, 0.18, -0.24), (0.84, 0.17, 0.19, -0.09), (0.90, 0.17, 0.19, -0.09), (1.02, -0.075, 0.215, -0.24), (1.14, -0.03, 0.23, -0.23), *fine], gomito=[1, 0.0, -0.35])
    dita(m, 12 + 40 * k - 22 * h)
    b = -0.15 * k + h
    fauci(m, 27 * b + 3 * (b1 + b2) + fremito(m.T, 1.6, 2.9, 2.2, 8), 29 * b + 4 * (b1 + b2) + fremito(m.T, 1.6, 2.9, 2.2, 8, 3))
    lingua(m, 44 * h, 4, 1.0 + 2.0 * h, 24 * h * np.sin(2 * np.pi * 1.9 * m.t))
    occhio(m, 0, -6 * h)
    return chiudi(m, False, G, vento=0.8, liscia=1.1)


def colpito(c):
    T = 1.4
    m = base(c, T)
    q = chiavi(m.T, (0, 0), (0.11, 1), (0.26, 0.92), (0.75, 0.15), (1.05, -0.05), (T, 0))
    corpo(m, avanti=-0.055 * q, giu=0.015 + 0.032 * chiavi(m.T, (0, 0), (0.24, 1), (0.6, 0.5), (T, 0)), lato=0.02 * q)
    busto(m, piega=-14 * q, gira=17 * q, inclina=5 * q)
    testa_ferma(m, 0.35)
    m.aggiungi("neck", X, chiavi(m.T, (0, 0), (0.09, 9), (0.27, -12), (0.65, 3), (T, 0)))
    m.aggiungi("head", Z, chiavi(m.T, (0, 0), (0.12, 15), (0.42, 6), (0.8, -5), (T, 0)))
    mano(m, "R", [(0, *RIP), (0.16, 0.26, 0.04, -0.26), (0.45, 0.18, 0.15, -0.30), (T - 0.2, *RIP), (T, *RIP)], gomito=[1, -0.4, -0.4])
    mano(m, "L", [(0, *RIP), (0.18, 0.18, 0.18, -0.18), (0.50, 0.06, 0.22, -0.16), (0.78, 0.06, 0.20, -0.22), (T - 0.1, *RIP), (T, *RIP)], gomito=[1, 0, -0.5])
    piede(m, "R", [(0, 0, 0, 0), (0.08, 0, 0, 0), (0.22, 0.01, -0.045, 0.025), (0.34, 0.02, -0.09, 0), (0.85, 0.02, -0.09, 0), (1.05, 0.01, -0.04, 0.022), (1.25, 0, 0, 0), (T, 0, 0, 0)])
    b = chiavi(m.T, (0, 0), (0.08, 1), (0.35, 0.7), (0.8, 0.1), (T, 0))
    fauci(m, 16 * b, 11 * b)
    lingua(m, 26 * b, 1, 1.0, 20 * q)
    occhio(m, 10 * q, 0)
    return chiudi(m, False, G, liscia=1.0)


def ombelico(c):
    """Colpito all'ombelico: si piega in due con le mani sul ventre e barcolla (3,5 s), la bocca serrata, la lingua fuori."""
    T = 3.5
    m = base(c, T)
    q = chiavi(m.T, (0, 0), (0.13, 0.75), (0.32, 1), (2.55, 0.92), (3.25, 0.06), (T, 0))
    t = m.t
    vacilla = np.sin(2 * np.pi * 0.62 * (t - 0.3)) * chiavi(m.T, (0, 0), (0.4, 0), (0.9, 1), (2.4, 0.8), (3.1, 0), (T, 0))
    corpo(m, avanti=-0.075 * q, giu=0.015 + 0.105 * q + 0.008 * vacilla, lato=0.035 * vacilla)
    busto(m, piega=54 * q + 4 * np.sin(2 * np.pi * 1.24 * t) * q, inclina=6 * vacilla, gira=5 * vacilla, quote=(0.30, 0.36, 0.34))
    testa_ferma(m, 0.35)
    m.aggiungi("neck", X, chiavi(m.T, (0, 0), (0.10, 12), (0.30, -10), (0.8, 4), (2.6, 8), (T, 0)))
    m.aggiungi("head", Z, 9 * ritardo(vacilla, 6))
    mano(m, "R", [(0, *RIP), (0.22, -0.05, 0.22, -0.30), (0.36, -0.150, 0.165, -0.335), (2.55, -0.150, 0.165, -0.335), (3.2, *RIP), (T, *RIP)], gomito=[1, 0.0, -0.1])
    mano(m, "L", [(0, *RIP), (0.26, -0.04, 0.23, -0.27), (0.42, -0.145, 0.185, -0.305), (2.60, -0.145, 0.185, -0.305), (3.25, *RIP), (T, *RIP)], gomito=[1, 0.0, -0.1])
    piede(m, "L", [(0, 0, 0, 0), (0.10, 0, 0, 0), (0.24, 0.01, -0.06, 0.03), (0.38, 0.02, -0.11, 0), (1.15, 0.02, -0.11, 0), (1.35, 0.05, -0.12, 0.026), (1.55, 0.07, -0.12, 0), (2.75, 0.07, -0.12, 0), (2.95, 0.03, -0.05, 0.03), (3.2, 0, 0, 0), (T, 0, 0, 0)])
    piede(m, "R", [(0, 0, 0, 0), (0.62, 0, 0, 0), (0.80, 0.02, -0.04, 0.026), (0.98, 0.03, -0.07, 0), (1.85, 0.03, -0.07, 0), (2.05, 0.05, -0.03, 0.024), (2.25, 0.055, 0.0, 0), (3.05, 0.055, 0.0, 0), (3.2, 0.02, 0.0, 0.018), (3.4, 0, 0, 0), (T, 0, 0, 0)])
    dita(m, 10 + 42 * q)
    b = chiavi(m.T, (0, 0), (0.09, 1), (0.30, -0.35), (2.5, -0.30), (T, 0)) + 0.15 * q * np.sin(2 * np.pi * 1.24 * t)
    fauci(m, 20 * b, 15 * b)
    lingua(m, 30 * chiavi(m.T, (0, 0), (0.12, 1), (0.6, 0.7), (2.6, 0.7), (T, 0)), 3, 1.4, 14 * ritardo(vacilla, 10))
    occhio(m, 8 * vacilla, 7 * q)
    return chiudi(m, False, G + 6, liscia=1.1)


def resa(c):
    """Cede: un ginocchio, il pugno a terra, la bocca si richiude piano; dal 45% è già giù e può restarci."""
    T = 5.0
    m = base(c, T)
    q = chiavi(m.T, (0, 0), (0.30, 0.10), (0.62, 0.18), (1.42, 1), (1.60, 1.03), (1.95, 1), (T, 1))
    e = chiavi(m.T, (0, 0), (2.5, 0), (3.6, 1), (T, 1))
    fi = np.sin(2 * np.pi * 0.42 * (m.t - 1.9)) * chiavi(m.T, (0, 0), (1.9, 0), (2.6, 1), (T, 1))
    corpo(m, giu=0.015 + 0.150 * q + scossa(m.T, 1.42, 0.006, 5) - 0.003 * fi, avanti=0.012 * q, lato=0.02 * q)
    busto(m, piega=28 * q + 9 * e - 2.4 * fi, inclina=-5 * q, gira=6 * q, quote=(0.24, 0.36, 0.40))
    testa_ferma(m, 0.55)
    m.aggiungi("neck", X, 7 * chiavi(m.T, (0, 0), (0.4, 1.2), (1.4, 0.4), (1.7, 1), (2.5, 0), (T, 0)) + 13 * e)
    m.aggiungi("head", X, 12 * e - 1.5 * fi)
    piede(m, "R", [(0, 0, 0, 0), (0.34, 0, 0, 0), (0.62, 0, -0.08, 0.03), (0.92, 0, -0.17, 0.022), (T, 0, -0.17, 0.022)], punta=chiavi(m.T, (0, 0), (0.36, 0), (0.95, 30), (T, 30)))
    m.D["toe.R"] = m.D["foot.R"].copy()
    m.appoggi["R"][:] = False
    piede(m, "L", [(0, 0, 0, 0), (0.70, 0, 0, 0), (0.88, 0.01, 0.05, 0.02), (1.08, 0.02, 0.10, 0), (T, 0.02, 0.10, 0)])
    mano(m, "R", [(0, *RIP), (0.55, 0.13, 0.14, -0.36), (1.05, 0.10, 0.20, -0.33), (1.46, 0.06, 0.15, -0.48), (T, 0.06, 0.15, -0.48)], gomito=[1, -0.3, -0.2], suolo=0.15)
    mano(m, "L", [(0, *RIP), (0.6, 0.14, 0.15, -0.33), (1.55, 0.00, 0.22, -0.31), (T, 0.00, 0.22, -0.32)], gomito=[1, 0.1, -0.2])
    dita(m, 12 + 56 * q.clip(0), "R")
    dita(m, 12 + 10 * q.clip(0), "L")
    b = chiavi(m.T, (0, 0), (0.35, 0.8), (0.9, 0.3), (1.46, 1), (2.2, 0.55), (3.6, -0.1), (T, -0.1))
    fauci(m, 14 * b - 1.5 * fi, 14 * b - 2 * fi)
    lingua(m, 8 + 22 * chiavi(m.T, (0, 0), (1.4, 1), (2.4, 0.8), (3.8, 0.35), (T, 0.35)), 2, 0.8)
    occhio(m, 0, 6 * q - 14 * e)
    return chiudi(m, False, G, liscia=1.4)


def stanco(c):
    m = base(c, 6.0, True)
    f = onda(m.T, 2)
    corpo(m, giu=0.040 + 0.005 * f, lato=0.012 * onda(m.T, 1))
    busto(m, piega=24 + 3.5 * f, inclina=2.5 * onda(m.T, 1), quote=(0.25, 0.3, 0.45))
    testa_ferma(m, 0.45)
    m.aggiungi("neck", X, 5 + 3 * onda(m.T, 2, -0.08))
    m.aggiungi("head", Z, 6 * onda(m.T, 1, 0.2))
    for lato, s in LATI:
        m.aggiungi(f"shoulder.{lato}", Y, -s * 3.5 * onda(m.T, 2, -0.05))
    braccia_posa(m, avanti=22 + 2.5 * f, apre=-1, gomito=5)
    dita(m, 12)
    fauci(m, 5 + 5 * f)
    lingua(m, 26 + 8 * f, 2, 1.2)
    occhio(m, 0, 6)
    return chiudi(m, True, G)


def tutte(c, S):
    return {
        "Idle": lambda: attesa(c), "Walk": lambda: passo(c, S), "Run": lambda: galoppo(c), "TiredIdle": lambda: stanco(c), "TiredWalk": lambda: passo(c, S, True),
        "mp_ambush_leap": lambda: balzo(c), "mp_vertical_bite": lambda: morso(c), "mp_howl": lambda: urlo(c), "mp_palm_swing": lambda: palma(c),
        "Attack": lambda: morso(c), "Roar": lambda: ruggito(c), "Hit": lambda: colpito(c), "Stagger": lambda: ombelico(c), "Yield": lambda: resa(c),
    }  # fmt: skip


if __name__ == "__main__":
    pesi, wren, esce = sys.argv[1:4]
    solo = sys.argv[4].split(",") if len(sys.argv) > 4 else None
    corpo_ = corpo_da(pesi)
    dati = {"ossa": np.array(corpo_.nomi)}
    for k, fa in tutte(corpo_, Sorgente(wren)).items():
        if solo and k not in solo:
            continue
        m, ciclo = fa()
        dati[f"D_{k}"] = np.stack([m.D[n] for n in corpo_.nomi], 1).astype(np.float32)
        dati[f"B_{k}"], dati[f"C_{k}"], dati[f"V_{k}"] = m.bacino, ciclo, m.v
        print("RESULT", k, round(m.T / FPS, 2), controlla(m, ciclo), flush=True)
    np.savez_compressed(esce, **dati)
