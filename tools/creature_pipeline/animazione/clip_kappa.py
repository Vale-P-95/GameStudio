"""Le clip del Kappa: piccolo lottatore di sumo con il guscio, il becco e il piatto d'acqua (design/bestiary, guida-animazioni.md).

Tutto il movimento è scritto qui (passo e corsa compresi, senza clip catturate); i mattoni (pose, braccia, gambe, parti molli) vengono da
`clip_incontri.py` e `movimento.py`. Le durate dei colpi vengono da `src/resources/attacks/kappa_*.tres`: cambiando un tempo si rigenera.
`Hit` parte e finisce nella posa di riposo dello scheletro, perché il gioco lo può sovrapporre al busto.

Uso (servono numpy e scipy; `kappa_r_pesi.npz` sta nei sorgenti della creatura):
    python clip_kappa.py kappa_r_pesi.npz kappa_clip.npz [clip,clip...]
    python applica_clip.py --glb kappa_rigged.glb --npz kappa_r_pesi.npz --pose kappa_clip.npz --out nuovo.glb
Stampa per ogni clip scivolamento e quota dei piedi in appoggio, scatto massimo e le velocità da scrivere in `kappa.tscn`.
"""
import sys
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.transform import Rotation

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import clip_incontri  # noqa: E402
from clip_incontri import (LATI, base, bocca, busto, chiudi, coda, corpo, mano, occhi, piede, scossa, tempi, testa_ferma)  # noqa: E402
from clip_piccolo_popolo import chiavi, corpo_da, dita, mira_braccio, onda  # noqa: E402
from movimento import FPS, Moto, X, Y, Z, altezze, controlla, gambe, rot  # noqa: E402

SCALA = 0.647                       # scala del modello in kappa.tscn
PASSO_M_S = 0.343                   # metri al secondo in gioco a cui i piedi di ogni andatura stanno fermi
CORSA_M_S = 2.2
SFINITO_QUOTA = 0.33                # TiredWalk, come quota di PASSO_M_S
CORSA_SFINITA_M_S = 1.8
clip_incontri.anello = lambda m: m  # i cicli qui sono già periodici: la sfumatura di chiusura farebbe scivolare i piedi
GINOCCHIA = 22
STANCE = (0.17, 0.10, -0.10)        # polso a riposo di lotta: fuori, avanti, su (altezze del corpo, dalla spalla)


def fremito(T, dal, al, ampiezza, hz=9.0):
    """Tremore di sforzo o di voce: due onde che entrano ed escono morbide, anche in finestre brevi."""
    t = np.arange(T) / FPS
    w = np.sin(np.pi * ((t - dal) / (al - dal)).clip(0, 1)) ** 2
    return ampiezza * w * (0.65 * np.sin(2 * np.pi * hz * t) + 0.35 * np.sin(2 * np.pi * hz * 1.37 * t + 2.1))


def k_(m, *p):
    """Curva per punti (secondi, valore) lunga quanto la clip."""
    return chiavi(m.T, *p)


def posa_mani(m, chiavi_, gomito=(0.6, 0.5, -0.6), suolo=0.10):
    """Le due mani sulle stesse chiavi (specchiate)."""
    for lato, _ in LATI:
        mano(m, lato, chiavi_, gomito=list(gomito), suolo=suolo)


def polso(m, angoli, lato, s):
    """Mano rispetto all'avambraccio: su/giù (negativo: palmo in avanti) e rotazione verso dentro."""
    su, dentro = angoli
    m.aggiungi_locale(f"hand.{lato}", X, np.broadcast_to(su, m.T))
    m.aggiungi(f"hand.{lato}", Z, -s * np.broadcast_to(dentro, m.T))


def guscio(m, pieghe, rolla=0.0):
    """Il guscio pesa: si muove con un suo ritardo sulla schiena."""
    m.aggiungi("shell", X, np.broadcast_to(pieghe, m.T))
    if np.any(rolla):
        m.aggiungi("shell", Y, np.broadcast_to(rolla, m.T))


def guarda(m, punti):
    """Occhi e testa verso punti fissi: l'occhio scatta per primo, la testa lo segue. punti: (secondi, a sinistra, in alto, inclinata)."""
    t = [p[0] for p in punti]
    serie = [k_(m, *zip(t, [p[i] for p in punti])) for i in (1, 2, 3)]
    md = "wrap"
    lenta = [gaussian_filter1d(np.roll(x, 7), 5, mode=md) for x in serie]
    m.aggiungi("neck", Z, lenta[0] * 0.45)
    m.aggiungi("head", Z, lenta[0] * 0.55)
    m.aggiungi("head", X, -lenta[1])
    m.aggiungi("head", Y, lenta[2])
    occhi(m, (serie[0] - lenta[0]) * 0.8, (serie[1] - lenta[1]) * 0.7)


def fine(m, ciclo, ginocchia, **k):
    """Parti molli e levigatura, poi le gambe di nuovo: la levigatura non deve spostare i piedi dal loro posto."""
    chiudi(m, ciclo, ginocchia, **k)
    gambe(m, ginocchia, ciclo=ciclo)
    return m, ciclo


# --- attese -------------------------------------------------------------------------------------------------------------
def attesa(c):
    """Il lottatore che aspetta: respira, sposta il peso, si sistema un piede, si guarda intorno, batte il becco, sente l'acqua nel piatto."""
    T = 8.0
    m = base(c, T, True)
    t = m.t
    fiato = np.sin(2 * np.pi * t / 2.0)
    peso = gaussian_filter1d(k_(m, (0, 0), (0.5, 0), (1.3, 1), (2.6, 1), (3.5, -1), (5.3, -1), (6.1, 0.15), (7.1, 0.3), (8, 0)), 9, mode="wrap")
    corpo(m, giu=0.033 - 0.008 * fiato + 0.010 * np.abs(peso), lato=0.052 * peso, avanti=0.006 * np.sin(2 * np.pi * t / 4.0))
    busto(m, piega=-3 - 2.6 * fiato, inclina=-5.5 * peso, gira=4 * np.sin(2 * np.pi * t / 8.0 + 0.7), quote=(0.3, 0.3, 0.4))
    m.aggiungi("hips", Y, 7.0 * peso)
    testa_ferma(m, 0.9)
    m.aggiungi("belly", X, 3.5 * np.sin(2 * np.pi * t / 2.0 - 0.5))
    guscio(m, -2.2 * np.sin(2 * np.pi * t / 2.0 - 0.7), 2.0 * gaussian_filter1d(np.roll(peso, 8), 4, mode="wrap"))
    for lato, s in LATI:
        m.aggiungi(f"shoulder.{lato}", Y, -s * 3.0 * np.sin(2 * np.pi * t / 2.0 - 0.3))
    # il piede destro si riassesta mentre il peso è a sinistra
    piede(m, "R", [(0, 0, 0, 0), (1.55, 0, 0, 0), (1.77, 0.022, 0.028, 0.038), (1.98, 0.030, 0.035, 0), (6.35, 0.030, 0.035, 0), (6.58, 0.015, 0.015, 0.035), (6.8, 0, 0, 0), (8, 0, 0, 0)],
          punta=k_(m, (0, 0), (1.55, 0), (1.70, 24), (1.86, -8), (1.98, 0), (6.35, 0), (6.5, 24), (6.68, -8), (6.8, 0), (8, 0)))
    # sguardo: davanti, a sinistra, di scatto a destra, in alto verso il bordo del piatto, di nuovo davanti
    guarda(m, [(0, 0, 0, 0), (0.55, 0, 0, 0), (0.75, 24, 2, -5), (1.75, 26, 0, -7), (2.0, 0, 0, 0), (2.75, 0, -5, 0), (2.95, -26, 0, 9), (3.9, -22, 3, 11), (4.2, 0, 0, 0),
               (4.7, 0, 4, -10), (5.5, 0, 3, 10), (6.1, 0, 0, -3), (6.5, 8, -6, 0), (7.3, 6, -4, 0), (8, 0, 0, 0)])
    # mani: aperte davanti, si chiudono e riaprono; a 4,6-6 s si allargano a bilanciare il piatto
    bil = k_(m, (0, 0), (4.35, 0), (4.9, 1), (5.6, 1), (6.2, 0), (8, 0))
    for lato, s in LATI:
        f = np.sin(2 * np.pi * t / 2.0 - 0.6 + 0.15 * s)
        p = np.stack([s * (0.17 + 0.012 * f + 0.075 * bil + 0.008 * s * peso), -(0.11 + 0.012 * np.sin(2 * np.pi * t / 4 + s) - 0.02 * bil), -0.095 + 0.014 * f + 0.07 * bil], 1) * c.alt
        mira_braccio(m, lato, m.pos(f"upper_arm.{lato}") + p, np.ones(m.T), [s * 0.75, 0.45, -0.55])
        polso(m, (-12 + 7 * np.sin(2 * np.pi * t / 2.0 - 1.2 + s) - 14 * bil, 8), lato, s)
    stringe = k_(m, (0, 0), (3.95, 0), (4.1, 1), (4.3, -0.3), (4.45, 1), (4.7, 0), (6.9, 0), (7.15, 1), (7.55, 0), (8, 0))
    dita(m, 8 + 7 * fiato + 36 * stringe)
    # becco: respiro, poi due schiocchi secchi
    bocca(m, 2.0 + 1.6 * fiato.clip(0) + k_(m, (0, 0), (2.08, 0), (2.17, 15), (2.27, 0), (2.36, 11), (2.46, 0), (6.75, 0), (6.95, 19), (7.35, 17), (7.55, 0), (8, 0)))
    m.aggiungi("tongue", X, -k_(m, (0, 0), (6.9, 0), (7.1, 12), (7.4, 0), (8, 0)))
    coda(m, 11 * np.sin(2 * np.pi * t / 4.0) + 6 * np.roll(peso, 12), n=2)
    return fine(m, True, GINOCCHIA, liscia=1.0)


def attesa_sfinita(c):
    """Piegato in due, ansima col becco aperto; la testa crolla e si rialza per non versare l'acqua."""
    m = base(c, 5.0, True)
    t = m.t
    f = np.sin(2 * np.pi * t / 1.25)
    dondola = np.sin(2 * np.pi * t / 5.0)
    crolla = k_(m, (0, 0), (1.4, 0.1), (2.4, 1), (2.75, 1.05), (3.05, -0.25), (3.5, 0.05), (5, 0))
    corpo(m, giu=0.070 + 0.012 * f + 0.015 * crolla, avanti=0.012, lato=0.030 * dondola)
    busto(m, piega=14 + 5.0 * f + 5 * crolla, inclina=-4 * dondola)
    testa_ferma(m, 0.55)
    m.aggiungi("neck", X, 5 + 3 * np.sin(2 * np.pi * t / 1.25 - 0.8) + 8 * crolla)
    m.aggiungi("head", X, 5 * crolla)
    m.aggiungi("head", Z, 7 * np.sin(2 * np.pi * t / 5.0 + 1.9))
    m.aggiungi("head", Y, fremito(m.T, 2.95, 3.7, 7, 3.5))
    guscio(m, -4 * np.sin(2 * np.pi * t / 1.25 - 0.8), 2.5 * dondola)
    m.aggiungi("belly", X, 5 * np.sin(2 * np.pi * t / 1.25 - 0.5))
    for lato, s in LATI:
        p = np.stack([s * (0.135 - 0.006 * f), -0.115 - 0 * t, -0.205 - 0.014 * f], 1) * c.alt
        mira_braccio(m, lato, m.pos(f"upper_arm.{lato}") + p, np.ones(m.T), [s * 1, 0.1, -0.1])
        m.aggiungi(f"shoulder.{lato}", Y, -s * 6 * np.sin(2 * np.pi * t / 1.25 - 0.3))
        polso(m, (-8, 16), lato, s)
    dita(m, 20 + 6 * f)
    bocca(m, 12 + 8 * f)
    m.aggiungi("tongue", X, -5 - 4 * np.sin(2 * np.pi * t / 1.25 - 0.9))
    occhi(m, 0, -9 - 8 * crolla)
    coda(m, 5 * dondola, n=1, ampio=0.5)
    return fine(m, True, GINOCCHIA, liscia=1.0)


# --- andature -----------------------------------------------------------------------------------------------------------
def andatura(c, velocita, periodo, appoggio, alza, largo=0.012, ritorno=1.0, centro=0.0, tallone=30.0, fasi=(0.0, 0.5)):
    """Piedi di un passo sul posto: in appoggio arretrano a `velocita` (unità del modello al secondo) con la suola piatta, in volo tornano alti.

    appoggio: quota del ciclo a terra, una per piede o una sola; ritorno: quanto della velocità di appoggio resta allo stacco e all'atterraggio."""
    T = int(round(periodo * FPS))
    P = T / FPS
    m = Moto(c, T)
    m.piedi, m.appoggi = {}, {}
    quote = np.broadcast_to(np.asarray(appoggio, float), (2,))
    fase = np.arange(T) / T
    for (lato, s), beta, f0 in zip(LATI, quote, fasi):
        r = c.testa[f"foot.{lato}"]
        u = (fase + f0) % 1.0
        davanti, dietro = centro - velocita * P * beta / 2, centro + velocita * P * beta / 2
        w = ((u - beta) / (1 - beta)).clip(0, 1)
        v1 = velocita * P * (1 - beta) * ritorno
        h00, h10, h01, h11 = 2 * w**3 - 3 * w**2 + 1, w**3 - 2 * w**2 + w, -2 * w**3 + 3 * w**2, w**3 - w**2
        volo = dietro * h00 + v1 * h10 + davanti * h01 + v1 * h11
        giu = u < beta
        y = np.where(giu, davanti + velocita * P * u, volo)
        z = np.where(giu, 0.0, alza * np.sin(np.pi * w**0.85).clip(0) ** 1.4)
        x = s * (largo + np.where(giu, 0.0, 0.015 * np.sin(np.pi * w)))
        m.piedi[lato] = r + np.stack([x, y, z], 1)
        punta = np.where(giu, 0.0, tallone * np.sin(np.pi * (w / 0.6).clip(0, 1)) ** 2 - 0.45 * tallone * np.sin(np.pi * ((w - 0.55) / 0.45).clip(0, 1)) ** 2)
        m.D[f"foot.{lato}"] = rot(X, punta)
        m.D[f"toe.{lato}"] = rot(X, punta)
        sotto = (-altezze(m, lato, m.piedi[lato]).min(1)).clip(0)
        m.piedi[lato][:, 2] += np.where(giu, 0.0, sotto)
        m.appoggi[lato] = giu
    m.a_terra, m.v = True, velocita
    return m, fase


def passo(c, v, periodo, appoggio, alza, piega, basso, rimbalzo, rolla, braccio, stanco=0.0, corsa=False, zoppa=0.0, **piedi):
    """Camminata o corsa ondeggiante: bacino basso a metà appoggio, peso sul piede a terra, guscio in ritardo, braccia opposte ai piedi."""
    m, f = andatura(c, v, periodo, appoggio, alza, **piedi)
    beta = float(np.mean(np.broadcast_to(appoggio, (2,))))
    mezzo = 2 * np.pi * (f - beta / 2)                               # 0: il sinistro è a metà appoggio (il destro a pi)
    gira = 2 * np.pi * f
    giu = basso + (rimbalzo if corsa else -rimbalzo) * np.cos(2 * mezzo)
    sin = np.cos(mezzo)                                              # +1 peso a sinistra, -1 a destra
    if zoppa:
        giu = giu + zoppa * gaussian_filter1d(np.cos(mezzo).clip(0) ** 2, 2, mode="wrap")
    corpo(m, giu=giu, lato=(0.022 if corsa else 0.045) * sin, avanti=0.01)
    busto(m, piega=piega + (3.5 if corsa else 2.0) * np.cos(2 * mezzo - 1.0), gira=(9 if corsa else 7) * np.cos(gira + 0.3),
          inclina=-rolla * 0.55 * sin - zoppa * 160 * np.cos(mezzo).clip(0), quote=(0.35, 0.25, 0.4))
    m.aggiungi("hips", Y, rolla * sin)
    testa_ferma(m, 0.86)
    m.aggiungi("neck", X, -0.45 * piega + 9 * stanco + 2.5 * np.cos(2 * mezzo - 1.6))
    m.aggiungi("head", Y, (1.5 + 3 * stanco) * np.cos(mezzo - 0.9))
    m.aggiungi("head", X, (2.0 if corsa else 1.2) * np.cos(2 * mezzo - 2.2) + 4 * stanco)
    guscio(m, (4.5 if corsa else 2.5) * np.cos(2 * mezzo - 1.7), 3.5 * np.cos(mezzo - 1.0))
    m.aggiungi("belly", X, (5 if corsa else 2.5) * np.cos(2 * mezzo - 1.3))
    avanti_, apre, alto, ampio = braccio
    for lato, s in LATI:
        o = -s * np.cos(gira - 2 * np.pi * beta / 2 - 0.25)          # braccio sinistro avanti quando è avanti il piede destro
        p = np.stack([s * (apre + 0.015 * np.abs(o) - 0.012 * s * sin), -(avanti_ + ampio * o), alto + 0.35 * ampio * o.clip(0) + (0.012 if corsa else 0.006) * np.cos(2 * mezzo - 2.0)], 1) * c.alt
        mira_braccio(m, lato, m.pos(f"upper_arm.{lato}") + p, np.ones(m.T), [s * 0.3, 0.75, -0.6])
        polso(m, (-6 - 14 * o.clip(0) + 16 * stanco, 10), lato, s)
    dita(m, 14 + 18 * stanco)
    bocca(m, (11 + 7 * np.cos(2 * mezzo)) if stanco else (5 + 4 * np.cos(2 * mezzo - 0.5) if corsa else 2.5 + 1.5 * np.cos(2 * mezzo)))
    occhi(m, 0, -5 * stanco)
    coda(m, 17 * np.cos(gira - 0.6), n=1, ampio=1.4 if corsa else 1.0)
    return fine(m, True, GINOCCHIA if corsa else GINOCCHIA + 4, vento=0.8 if corsa else 0.2, liscia=0.01)


def andature(c):
    u = 1.0 / SCALA
    return {
        "Walk": passo(c, PASSO_M_S * u, 0.80, 0.64, 0.062, piega=2, basso=0.030, rimbalzo=0.010, rolla=6.5, braccio=(0.10, 0.17, -0.11, 0.055), tallone=28),
        "Run": passo(c, CORSA_M_S * u, 0.40, 0.25, 0.105, piega=14, basso=0.042, rimbalzo=0.022, rolla=5.0, braccio=(0.08, 0.20, -0.055, 0.12),
                     corsa=True, ritorno=0.22, tallone=48, centro=0.015),
        "TiredWalk": passo(c, PASSO_M_S * SFINITO_QUOTA * u, 1.45, (0.74, 0.70), 0.030, piega=13, basso=0.055, rimbalzo=0.006, rolla=8.0,
                           braccio=(0.07, 0.13, -0.20, 0.018), stanco=1.0, tallone=14),
        "TiredRun": passo(c, CORSA_SFINITA_M_S * u, 0.54, (0.245, 0.21), 0.045, piega=20, basso=0.050, rimbalzo=0.018, rolla=6.0,
                          braccio=(0.05, 0.16, -0.17, 0.055), stanco=1.0, corsa=True, zoppa=0.020, ritorno=0.06, tallone=22, centro=0.0),
    }


# --- colpi --------------------------------------------------------------------------------------------------------------
def presa(c):
    """Si apre come un granchio, trema un attimo, scatta, chiude e strattona di lato, poi molla e ritrova i piedi."""
    w, a, rec = tempi("kappa_grab")
    T = w + a + rec
    m = base(c, T)
    car = k_(m, (0, 0), (0.10, 0.12), (w - 0.20, 1), (w - 0.11, 1.08), (w, 0), (T, 0))
    col = k_(m, (0, 0), (w - 0.11, 0), (w, 1), (w + 0.07, 1.14), (w + 0.16, 0.95), (w + a, 0.9), (w + a + 0.25, 0.55), (T - 0.12, 0), (T, 0))
    strappo = k_(m, (0, 0), (w + 0.04, 0), (w + 0.17, 1), (w + a + 0.02, -1), (w + a + 0.20, -0.35), (T - 0.25, 0), (T, 0))
    st = fremito(m.T, w - 0.36, w + 0.10, 1.4, 11)
    corpo(m, avanti=-0.075 * car + 0.150 * col, giu=0.030 + 0.075 * car + 0.030 * col - 0.012 * strappo, lato=0.035 * strappo)
    busto(m, piega=-3 - 15 * car + 27 * col + 0.8 * st, gira=15 * strappo, inclina=7 * strappo, quote=(0.45, 0.2, 0.35))
    testa_ferma(m, 0.75)
    m.aggiungi("neck", X, 5 * car - 16 * col)
    m.aggiungi("head", X, 6 * car - 7 * col)
    m.aggiungi("head", Y, -9 * strappo)
    guscio(m, k_(m, (0, 0), (w - 0.14, -8), (w + 0.04, -6), (w + 0.13, 11), (w + 0.28, -5), (w + 0.45, 2), (T, 0)), -5 * np.roll(strappo, 5))
    posa = [(0, *STANCE), (0.20, 0.24, 0.02, -0.02), (w - 0.18, 0.31, -0.01, 0.15), (w - 0.09, 0.32, 0.01, 0.16), (w - 0.01, 0.12, 0.27, 0.02), (w + 0.06, -0.005, 0.31, 0.01),
            (w + 0.14, 0.01, 0.27, 0.0), (w + a, 0.0, 0.25, 0.01), (w + a + 0.22, 0.10, 0.20, -0.07), (T - 0.3, 0.19, 0.12, -0.11), (T, *STANCE)]
    posa_mani(m, posa, gomito=(0.55, 0.55, -0.6))
    for lato, s in LATI:
        polso(m, (k_(m, (0, 0), (w - 0.14, -30), (w + 0.04, 14), (w + a, 8), (T - 0.2, 0), (T, 0)), 34 * col - 18 * car), lato, s)
        m.aggiungi(f"shoulder.{lato}", Y, -s * (9 * car - 5 * col))
    piede(m, "R", [(0, 0, 0, 0), (w - 0.18, 0, 0, 0), (w - 0.07, 0.02, 0.10, 0.075), (w + 0.02, 0.035, 0.19, 0), (w + a + 0.34, 0.035, 0.19, 0), (T - 0.26, 0.02, 0.09, 0.055), (T - 0.08, 0, 0, 0), (T, 0, 0, 0)],
          punta=k_(m, (0, 0), (w - 0.18, 0), (w - 0.09, -18), (w + 0.02, 0), (w + a + 0.34, 0), (T - 0.28, 18), (T - 0.08, 0), (T, 0)))
    piede(m, "L", [(0, 0, 0, 0), (0.06, 0, 0, 0), (0.18, 0.02, -0.01, 0.035), (0.30, 0.04, -0.02, 0), (T - 0.30, 0.04, -0.02, 0), (T - 0.18, 0.02, -0.01, 0.03), (T - 0.05, 0, 0, 0), (T, 0, 0, 0)])
    dita(m, 8 - 42 * car + 62 * col + 6 * st)
    bocca(m, k_(m, (0, 0), (0.15, 3), (w - 0.20, 9), (w - 0.09, 24), (w - 0.01, 27), (w + 0.06, 1), (w + 0.18, 2), (w + 0.26, 17), (w + a + 0.05, 12), (w + a + 0.25, 1), (T - 0.3, 6), (T, 0)))
    occhi(m, 0, 6 * car - 5 * col)
    coda(m, 28 * car - 24 * col + 14 * np.roll(strappo, 6), n=1)
    return fine(m, False, GINOCCHIA, liscia=0.8)


def spinta(c):
    """La carica bassa del sumo: si raccoglie sui talloni con i palmi al petto, poi esplode in su e in avanti a braccia tese."""
    w, a, rec = tempi("kappa_shove")
    T = w + a + rec
    m = base(c, T)
    car = k_(m, (0, 0), (w - 0.17, 1), (w - 0.12, 1.1), (w + 0.01, 0), (T, 0))
    col = k_(m, (0, 0), (w - 0.12, 0), (w + 0.015, 1), (w + 0.07, 1.12), (w + a, 0.98), (w + a + 0.15, 0.6), (T - 0.08, 0), (T, 0))
    corpo(m, avanti=-0.085 * car + 0.165 * col, giu=0.030 + 0.085 * car - 0.008 * col)
    busto(m, piega=-3 + 14 * car + 13 * col, gira=-4 * car + 4 * col, quote=(0.5, 0.2, 0.3))
    testa_ferma(m, 0.9)
    m.aggiungi("neck", X, -8 * car - 9 * col)
    m.aggiungi("head", X, k_(m, (0, 0), (w - 0.1, 6), (w, -4), (w + 0.09, 10), (w + 0.28, -3), (T, 0)))
    guscio(m, k_(m, (0, 0), (w - 0.12, 7), (w, -7), (w + 0.09, 10), (w + 0.24, -4), (w + 0.4, 2), (T, 0)))
    posa = [(0, *STANCE), (w - 0.21, 0.11, 0.04, -0.10), (w - 0.13, 0.105, 0.03, -0.09), (w + 0.01, 0.045, 0.30, 0.055), (w + 0.05, 0.035, 0.33, 0.065), (w + a, 0.04, 0.31, 0.05), (T - 0.30, 0.16, 0.16, -0.06), (T, *STANCE)]
    posa_mani(m, posa, gomito=(1, -0.1, -0.55))
    for lato, s in LATI:
        polso(m, (k_(m, (0, 0), (w - 0.13, -52), (w, -62), (w + a, -58), (T - 0.2, -10), (T, 0)), -8 * col + 12 * car), lato, s)
        m.aggiungi(f"shoulder.{lato}", Y, -s * (-7 * car + 4 * col))
        m.aggiungi(f"shoulder.{lato}", Z, -s * (-6 * car + 10 * col))
    piede(m, "L", [(0, 0, 0, 0), (w - 0.21, 0, 0, 0), (w - 0.10, 0.015, 0.10, 0.065), (w, 0.03, 0.20, 0), (w + a + 0.16, 0.03, 0.20, 0), (T - 0.20, 0.015, 0.09, 0.05), (T - 0.05, 0, 0, 0), (T, 0, 0, 0)],
          punta=k_(m, (0, 0), (w - 0.21, 0), (w - 0.11, -18), (w, 0), (w + a + 0.16, 0), (T - 0.21, 16), (T - 0.05, 0), (T, 0)))
    dita(m, 8 + 12 * car - 34 * col)
    bocca(m, k_(m, (0, 0), (w - 0.14, 1), (w - 0.05, 6), (w + 0.02, 27), (w + a + 0.04, 20), (w + a + 0.2, 2), (T, 0)))
    occhi(m, 0, 4 * car)
    coda(m, -24 * car + 26 * col, n=1)
    return fine(m, False, GINOCCHIA, liscia=0.7)


def trottola(c):
    """Si carica all'indietro, salta chiudendosi nel guscio, gira tre volte oscillando come una trottola, atterra e barcolla col capogiro."""
    w, a, rec = tempi("kappa_shell_spin")
    T = w + a + rec
    m = base(c, T)
    t = m.t
    fine = w + a + 0.10
    chiuso = k_(m, (0, 0), (0.28, 0.45), (w - 0.14, 1), (fine, 1), (fine + 0.30, 0), (T, 0))
    carica = k_(m, (0, 0), (w - 0.18, 1), (w - 0.11, 1.05), (w + 0.05, 0), (T, 0))
    salto = k_(m, (0, 0), (w - 0.12, 0), (w + 0.04, 1), (w + 0.20, 0.45), (w + a - 0.12, 0.45), (fine, 0), (T, 0))
    atterra = k_(m, (0, 0), (fine - 0.08, 0), (fine + 0.05, 1), (fine + 0.28, 0), (T, 0))
    vert = k_(m, (0, 0), (fine, 0), (fine + 0.18, 1), (T - 0.45, 0.45), (T - 0.08, 0), (T, 0))
    onda_v = np.sin(2 * np.pi * 1.7 * (t - fine))
    corpo(m, giu=0.030 + 0.070 * chiuso + 0.030 * carica + 0.055 * atterra + 0.012 * vert - 0.075 * salto, lato=0.045 * vert * onda_v)
    busto(m, piega=-3 + 14 * chiuso + 7 * carica + 6 * atterra, inclina=-9 * vert * np.sin(2 * np.pi * 1.7 * (t - fine) + 0.5), quote=(0.7, 0.1, 0.2))
    m.aggiungi("neck", X, 14 * chiuso)
    m.aggiungi("head", X, 8 * chiuso)
    m.aggiungi("head", Y, 14 * vert * np.sin(2 * np.pi * 1.7 * (t - fine) - 0.7) + fremito(m.T, T - 0.55, T - 0.1, 11, 6))
    m.aggiungi("head", Z, 10 * vert * np.cos(2 * np.pi * 1.7 * (t - fine)))
    guscio(m, 7 * carica - 5 * salto + 9 * atterra)
    posa = [(0, *STANCE), (0.26, 0.24, 0.14, 0.02), (0.45, 0.17, 0.19, -0.05), (w - 0.08, 0.16, 0.18, -0.08), (w + 0.04, 0.17, 0.19, -0.07), (w + a, 0.18, 0.18, -0.07), (fine + 0.22, 0.30, 0.05, 0.04), (T - 0.5, 0.26, 0.09, -0.04), (T, *STANCE)]
    posa_mani(m, posa, gomito=(0.8, 0.25, -0.55))
    dita(m, 8 + 45 * chiuso - 20 * vert)
    bocca(m, k_(m, (0, 0), (w - 0.25, 2), (w - 0.05, 20), (w + 0.2, 6), (w + a, 6), (fine + 0.2, 14), (T - 0.5, 9), (T, 0)))
    occhi(m, 16 * vert * np.sin(2 * np.pi * 2.6 * (t - fine)), 9 * vert * np.cos(2 * np.pi * 2.6 * (t - fine)))
    coda(m, 0, n=1, ampio=0.3)
    # i piedi si staccano nel salto e lì restano raccolti; dopo l'atterraggio due passi malfermi
    for lato, s in LATI:
        m.piedi[lato] = m.piedi[lato] + np.stack([-s * 0.02 * salto, 0 * t, 0.075 * salto], 1) * c.alt
    piede(m, "R", [(0, 0, 0, 0), (fine + 0.22, 0, 0, 0), (fine + 0.34, 0.035, -0.02, 0.05), (fine + 0.46, 0.06, -0.04, 0), (T - 0.34, 0.06, -0.04, 0), (T - 0.22, 0.03, -0.02, 0.04), (T - 0.1, 0, 0, 0), (T, 0, 0, 0)])
    piede(m, "L", [(0, 0, 0, 0), (fine + 0.45, 0, 0, 0), (fine + 0.57, 0.02, 0.05, 0.045), (fine + 0.69, 0.035, 0.08, 0), (T - 0.17, 0.035, 0.08, 0), (T - 0.09, 0.015, 0.035, 0.03), (T - 0.015, 0, 0, 0), (T, 0, 0, 0)])
    m.appoggi = {l_: m.appoggi[l_] & (salto < 0.01) for l_ in "LR"}
    gambe(m, GINOCCHIA, ciclo=False)
    m.liscia(0.8, ciclo=False)
    # tre giri: carica al contrario, poi velocità continua che accelera e frena
    u = ((t - (w - 0.14)) / (a + 0.28)).clip(0, 1)
    s5 = u * u * u * (u * (6 * u - 15) + 10)
    giro = -55 * k_(m, (0, 0), (w - 0.20, 1), (w - 0.14, 1), (T, 1)) + (1080 + 55) * (0.4 * s5 + 0.6 * u * u * (3 - 2 * u))
    G = rot(Z, giro)
    pendio = 9 * k_(m, (0, 0), (w - 0.05, 0), (w + 0.2, 1), (w + a - 0.2, 1), (fine, 0), (T, 0))
    fase = 2 * np.pi * 2.1 * t
    B = Rotation.from_rotvec(np.radians(np.stack([np.cos(fase) * pendio, np.sin(fase) * pendio, 0 * t], 1))).as_matrix() @ G
    for n in c.nomi:
        if n != "root":
            m.D[n] = B @ m.D[n]
    perno = np.array([0, -0.05, 0]) * c.alt
    m.bacino = np.einsum("tij,tj->ti", B, m.bacino - perno) + perno
    m.bacino[:, 2] += 0.030 * pendio / 9
    vel = np.gradient(giro) * FPS
    for i, n in enumerate(c.catena("tail")):                         # la coda resta indietro e frusta
        q = rot(Z, -gaussian_filter1d(vel, 3 + i, mode="nearest") * 0.012 * (1 + 0.28 * i))
        for x in c.sotto(n):
            m.D[x] = q @ m.D[x]
    m.appoggi = {l_: np.zeros(m.T, bool) for l_ in "LR"}
    return m, False


def colpito(c):
    """Il colpo lo piega all'indietro, il piatto traballa, lui lo rimette in piano, scuote la testa e risponde col becco."""
    T = 1.1
    m = base(c, T)
    q = k_(m, (0, 0), (0.07, 1), (0.16, 0.9), (0.40, 0.25), (0.62, -0.20), (0.85, 0.05), (T, 0))
    corpo(m, avanti=-0.085 * q, giu=0.030 + 0.055 * k_(m, (0, 0), (0.16, 1), (0.45, 0.55), (T, 0)))
    busto(m, piega=-20 * q, gira=15 * q, inclina=7 * q)
    testa_ferma(m, 0.45)
    m.aggiungi("neck", X, k_(m, (0, 0), (0.06, 13), (0.19, -14), (0.42, 6), (0.65, -2), (T, 0)))
    m.aggiungi("head", X, k_(m, (0, 0), (0.05, -12), (0.17, 14), (0.36, -7), (0.55, 2), (T, 0)))
    m.aggiungi("head", Y, k_(m, (0, 0), (0.13, 18), (0.30, -13), (0.46, 7), (0.60, -3), (0.75, 0), (T, 0)))
    m.aggiungi("head", Z, fremito(m.T, 0.55, 0.98, 12, 5))
    guscio(m, k_(m, (0, 0), (0.09, -10), (0.22, 9), (0.40, -5), (0.6, 2), (T, 0)))
    for lato, s in LATI:
        mano(m, lato, [(0, *STANCE), (0.11, 0.29, 0.03, 0.06), (0.22, 0.30, 0.06, 0.02), (0.42, 0.15, 0.18, 0.11), (0.64, 0.15, 0.17, 0.09), (0.93, 0.18, 0.11, -0.09), (T, *STANCE)], gomito=[0.6, 0.55, -0.6])
        polso(m, (k_(m, (0, 0), (0.12, -25), (0.45, -15), (T, 0)), 0), lato, s)
    piede(m, "R", [(0, 0, 0, 0), (0.04, 0, 0, 0), (0.13, 0.012, -0.065, 0.048), (0.23, 0.025, -0.13, 0), (0.64, 0.025, -0.13, 0), (0.79, 0.012, -0.065, 0.045), (0.95, 0, 0, 0), (T, 0, 0, 0)])
    dita(m, 8 - 30 * q.clip(0) + 30 * k_(m, (0, 0), (0.45, 0), (0.65, 1), (1.0, 0), (T, 0)))
    bocca(m, k_(m, (0, 0), (0.06, 21), (0.25, 13), (0.50, 2), (0.66, 0), (0.78, 16), (0.88, 0), (T, 0)))
    occhi(m, 0, 11 * k_(m, (0, 0), (0.12, -0.6), (0.3, 1), (0.6, 0.8), (0.9, 0), (T, 0)))
    coda(m, -28 * q, n=1)
    m, ciclo = fine(m, False, GINOCCHIA, liscia=0.8)
    # primo e ultimo fotogramma: la posa di riposo dello scheletro, esatta
    w = k_(m, (0, 0), (0.09, 1), (0.82, 1), (T, 0))[:, None]
    for n in c.nomi:
        m.D[n] = Rotation.from_rotvec(Rotation.from_matrix(m.D[n]).as_rotvec() * w).as_matrix()
    m.bacino = c.testa["hips"] + (m.bacino - c.testa["hips"]) * w
    return m, ciclo


def inchino(c):
    """Si ricompone dritto, mani lungo i fianchi, e si inchina a fondo, come vuole la creanza: l'acqua se ne va e con lei la forza."""
    T = 3.4
    m = base(c, T)
    su = k_(m, (0, 0), (0.45, 1), (0.75, 1), (1.25, 0), (T, 0))
    q = k_(m, (0, 0), (0.70, 0), (0.90, 0.04), (1.75, 1), (1.95, 1.06), (2.25, 1.0), (T, 1.02))
    molle_ = k_(m, (0, 0), (2.1, 0), (3.0, 1), (T, 1))
    corpo(m, giu=0.030 - 0.022 * su + 0.048 * q.clip(0) + 0.038 * molle_, avanti=-0.055 * q.clip(0), lato=fremito(m.T, 2.3, T, 0.004, 4))
    busto(m, piega=-3 - 7 * su + 37 * q + 3 * molle_, quote=(0.66, 0.14, 0.20))
    m.aggiungi("neck", X, -4 * su + 10 * k_(m, (0, 0), (0.75, 0), (1.95, 1), (T, 1)) + 3 * molle_)
    m.aggiungi("head", X, -5 * su + 12 * k_(m, (0, 0), (0.80, 0), (2.05, 1), (2.35, 0.9), (T, 1)) + 2 * molle_)
    m.aggiungi("head", Y, fremito(m.T, 2.35, T, 2.0, 5))
    guscio(m, k_(m, (0, 0), (1.3, -4), (1.9, 7), (2.3, -2), (T, 3)))
    for lato, s in LATI:
        mano(m, lato, [(0, *STANCE), (0.45, 0.135, 0.02, -0.215), (0.75, 0.13, 0.02, -0.22), (1.75, 0.075, 0.11, -0.25), (2.3, 0.075, 0.11, -0.26), (T, 0.085, 0.11, -0.27)], gomito=[1, 0.1, 0.0], suolo=0.15)
        polso(m, (k_(m, (0, 0), (0.45, 8), (1.0, 5), (1.8, -24), (T, -18)), 6 + 10 * q), lato, s)
    dita(m, 8 - 10 * su + 4 * molle_)
    bocca(m, k_(m, (0, 0), (0.45, 0), (0.95, 0), (1.9, 2), (2.3, 9), (2.7, 4), (T, 7)))
    occhi(m, 0, -14 * q.clip(0) * (1 - 0.3 * molle_))
    coda(m, 3 * onda(m.T, 2), n=1, ampio=0.6)
    return fine(m, False, GINOCCHIA + 8, liscia=1.2)


def pestone(c):
    """Shiko: si allarga, alza alta una gamba e la pesta, poi l'altra, affonda e grida con il becco spalancato."""
    T = 2.6
    m = base(c, T)
    su_l = k_(m, (0, 0), (0.22, 0), (0.60, 1), (0.74, 1.05), (0.90, 0), (T, 0))
    su_r = k_(m, (0, 0), (1.08, 0), (1.38, 0.8), (1.46, 0.82), (1.60, 0), (T, 0))
    urto1 = k_(m, (0, 0), (0.86, 0), (0.94, 1), (1.14, 0.25), (T, 0))
    urto2 = k_(m, (0, 0), (1.56, 0), (1.64, 1), (2.15, 0.75), (2.45, 0.1), (T, 0))
    grido = k_(m, (0, 0), (1.60, 0), (1.74, 1), (2.20, 0.9), (2.46, 0), (T, 0))
    lato = k_(m, (0, 0), (0.22, 0.6), (0.55, -1), (0.76, -1.05), (0.95, 0), (1.32, 0.9), (1.46, 0.95), (1.66, 0), (T, 0))
    corpo(m, lato=0.105 * lato, giu=0.030 + 0.045 * k_(m, (0, 0), (0.22, 1), (0.45, 0), (T, 0)) + 0.085 * urto1 + 0.095 * urto2 + scossa(m.T, 0.90, 0.012) + scossa(m.T, 1.60, 0.012))
    busto(m, inclina=-19 * su_l + 15 * su_r, piega=-3 + 6 * urto1 - 6 * urto2 + 12 * grido + fremito(m.T, 1.7, 2.3, 1.2), quote=(0.6, 0.15, 0.25))
    testa_ferma(m, 0.88)
    m.aggiungi("neck", X, 5 * urto1 - 14 * grido)
    m.aggiungi("head", X, -6 * grido + scossa(m.T, 0.90, 9) + scossa(m.T, 1.60, 7))
    m.aggiungi("head", Z, fremito(m.T, 1.72, 2.3, 4.5, 6))
    guscio(m, scossa(m.T, 0.91, 11, 5, 6) + scossa(m.T, 1.61, 11, 5, 6))
    m.aggiungi("belly", X, scossa(m.T, 0.90, 10, 4.5, 5) + scossa(m.T, 1.60, 10, 4.5, 5))
    piede(m, "L", [(0, 0, 0, 0), (0.24, 0, 0, 0), (0.60, 0.14, 0.035, 0.215), (0.74, 0.15, 0.04, 0.235), (0.90, 0.07, 0.015, 0), (2.25, 0.07, 0.015, 0), (2.38, 0.035, 0.008, 0.035), (2.52, 0, 0, 0), (T, 0, 0, 0)],
          punta=k_(m, (0, 0), (0.24, 0), (0.5, 22), (0.74, 8), (0.86, -14), (0.91, 0), (T, 0)))
    piede(m, "R", [(0, 0, 0, 0), (1.10, 0, 0, 0), (1.38, 0.125, 0.035, 0.17), (1.46, 0.135, 0.035, 0.18), (1.60, 0.07, 0.015, 0), (2.08, 0.07, 0.015, 0), (2.22, 0.035, 0.008, 0.035), (2.37, 0, 0, 0), (T, 0, 0, 0)],
          punta=k_(m, (0, 0), (1.10, 0), (1.3, 22), (1.46, 8), (1.56, -14), (1.61, 0), (T, 0)))
    posa = [(0, *STANCE), (0.22, 0.20, 0.13, -0.12), (0.60, 0.29, 0.07, 0.04), (0.78, 0.30, 0.07, 0.05), (0.94, 0.20, 0.13, -0.19), (1.16, 0.22, 0.12, -0.14), (1.42, 0.29, 0.07, 0.03), (1.64, 0.20, 0.13, -0.18),
            (1.78, 0.33, 0.09, 0.075), (2.18, 0.32, 0.09, 0.06), (2.45, 0.19, 0.11, -0.09), (T, *STANCE)]
    posa_mani(m, posa, gomito=(0.55, 0.55, -0.6))
    for lato_, s in LATI:
        polso(m, (-30 * grido + 12 * urto1, 0), lato_, s)
        m.aggiungi(f"shoulder.{lato_}", Y, -s * (10 * grido - 4 * urto1))
    dita(m, 8 + 20 * urto1 - 30 * grido)
    bocca(m, k_(m, (0, 0), (0.55, 7), (0.92, 14), (1.1, 3), (1.5, 6), (1.64, 8), (1.75, 30), (2.2, 27), (2.45, 2), (T, 0)) + fremito(m.T, 1.75, 2.25, 2.5, 8))
    m.aggiungi("tongue", X, -10 * grido + fremito(m.T, 1.75, 2.25, 5, 9))
    occhi(m, 0, -6 * urto1 + 4 * grido)
    coda(m, 26 * su_l - 26 * su_r - 10 * grido, n=1)
    return fine(m, False, GINOCCHIA + 12, liscia=0.8)


def clips(c, solo=None):
    fatte = {"Idle": attesa, "TiredIdle": attesa_sfinita, "kappa_grab": presa, "kappa_shove": spinta, "kappa_shell_spin": trottola, "Hit": colpito, "Yield": inchino, "Roar": pestone}
    r = {n: f(c) for n, f in fatte.items() if not solo or n in solo}
    r.update({n: v for n, v in andature(c).items() if not solo or n in solo})
    if "kappa_grab" in r:
        r["Attack"] = r["kappa_grab"]
    return r


def misura(c, m, ciclo):
    """Piedi in appoggio: scivolamento e quota della suola (mm nel modello); scatto locale massimo fra due fotogrammi (gradi)."""
    gamba = sum(np.linalg.norm(c.testa[a] - c.testa[b]) for a, b in (("thigh.L", "shin.L"), ("shin.L", "foot.L")))
    scivola, quota = 0.0, 0.0
    for lato in "LR":
        a = m.appoggi[lato]
        p = m.pos(f"foot.{lato}")
        h = altezze(m, lato, p).min(1)
        if a.any() and m.v:
            d = p[:, 1] - np.r_[p[-1, 1], p[:-1, 1]] - m.v / FPS
            tutti = a & np.r_[a[-1], a[:-1]]
            scivola = max(scivola, float(np.abs(d[tutti]).max()) * FPS)
        if a.any():
            quota = max(quota, float(np.abs(h[a]).max()))
    peggio = ("", 0.0)
    for n in c.nomi:
        padre = c.padre[n]
        L = Rotation.from_matrix(np.swapaxes(m.D[padre], 1, 2) @ m.D[n] if padre else m.D[n])
        passi = (L[:-1].inv() * L[1:]).magnitude()
        if ciclo:
            passi = np.r_[passi, (L[-1].inv() * L[0]).magnitude()]
        g = float(np.degrees(passi.max()))
        if g > peggio[1]:
            peggio = (n, g)
    return f"scivola {1000 * scivola * SCALA:.1f} mm/s  appoggio {100 * quota / gamba:.2f}% della gamba  scatto {peggio[1]:.1f} gradi ({peggio[0]})"


if __name__ == "__main__":
    pesi, esce = sys.argv[1:3]
    solo = sys.argv[3].split(",") if len(sys.argv) > 3 else None
    corpo_ = corpo_da(pesi)
    corpo_.lato = np.load(pesi)["lato"]
    dati = {"ossa": np.array(corpo_.nomi)}
    for nome, (m, ciclo) in clips(corpo_, solo).items():
        dati[f"D_{nome}"] = np.stack([m.D[n] for n in corpo_.nomi], 1).astype(np.float32)
        dati[f"B_{nome}"], dati[f"C_{nome}"], dati[f"V_{nome}"] = m.bacino, ciclo, m.v
        print(f"{nome:17s} {m.T / FPS:5.2f} s  {misura(corpo_, m, ciclo)}  {controlla(m, ciclo).get('sotto_terra_mm', 0)} mm sotto terra", flush=True)
    np.savez_compressed(esce, **dati)
    print(f"kappa.tscn: walk_speed {PASSO_M_S}  run_speed {CORSA_M_S}  tired_stride {SFINITO_QUOTA}  tired_run_speed {CORSA_SFINITA_M_S}")
