"""Le clip di Kappa e Ḫumbaba: due corpi a due gambe con mandibola, coda o barba, e una clip per ogni attacco.

Passo e corsa partono dal movimento catturato di Wren (`movimento.riadatta`), rallentato e appesantito; attese, colpi, resa e grida sono pose
chiave scritte qui, con piedi fermi a terra, polsi guidati nello spazio e parti molli (pancia, coda, barba, gonna, anelli) calcolate dopo.

Ogni attacco dura quanto il suo file in `src/resources/attacks/`: carica, colpo, recupero. Il colpo arriva alla fine della carica.
Nomi: Idle, Walk, Run, Attack, Hit, Yield, Roar, TiredIdle, TiredWalk e un nome per `AttackData.id`.

Uso: python clip_incontri.py <pesi.npz> <wren.npz> <kappa|humbaba> <uscita.npz> [clip,clip...]
"""
import re
import sys
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter1d
from clip_piccolo_popolo import chiavi, corpo_da, dita, dondolio, mira_braccio, onda, punte_a_terra
from movimento import FPS, Moto, Sorgente, X, Y, Z, altezze, anello, capsule_corpo, controlla, frazione, gambe, marcia, molle, pianta, riadatta, rot

ATTACCHI = Path(__file__).resolve().parents[2] / "src" / "resources" / "attacks"
LATI = (("L", 1), ("R", -1))


def tempi(nome):
    """Carica, colpo e recupero dal file di gioco: le clip non possono restare indietro rispetto al combattimento."""
    t = (ATTACCHI / f"{nome}.tres").read_text(encoding="utf-8")
    return tuple(float(re.search(rf"^{k} = ([\d.]+)", t, re.M).group(1)) for k in ("windup", "active", "recovery"))


# --- mattoni comuni ---
def base(c, secondi, ciclo=False):
    """Posa di riposo a piedi fermi. Un ciclo non ripete il primo fotogramma, un gesto dura fino all'ultimo compreso."""
    m = Moto(c, int(round(secondi * FPS)) + (not ciclo))
    m.piedi = {}
    pianta(m)
    return m


def tocca(m, osso, D, w=1.0):
    """Porta l'osso all'orientamento assoluto D (T, 3, 3) con peso w, trascinando i figli."""
    Q = frazione(D @ np.swapaxes(m.D[osso], 1, 2), np.broadcast_to(np.asarray(w, float), (m.T,))[:, None])
    for x in m.c.sotto(osso):
        m.D[x] = Q @ m.D[x]


def testa_ferma(m, quanto=0.7):
    """La testa resta in piano mentre il busto lavora: segue solo una parte della sua rotazione."""
    b = m.D["chest"].copy()
    tocca(m, "neck", frazione(b, 1 - quanto * 0.55))
    tocca(m, "head", frazione(b, 1 - quanto))


def bocca(m, gradi):
    m.aggiungi_locale("jaw", m.c.lato, np.broadcast_to(np.asarray(gradi, float), (m.T,)))


def occhi(m, dx, su=0.0):
    """Sguardo: gradi verso la sua sinistra e verso l'alto."""
    for lato, _ in LATI:
        m.aggiungi_locale(f"eye.{lato}", Z, np.broadcast_to(np.asarray(dx, float), (m.T,)))
        m.aggiungi_locale(f"eye.{lato}", X, -np.broadcast_to(np.asarray(su, float), (m.T,)))


def mano(m, lato, chiavi_, w=None, gomito=None, suolo=0.10):
    """Polso guidato: chiavi (secondi, fuori, avanti, su) in altezze del corpo rispetto alla spalla a riposo, che segue il busto."""
    s = 1 if lato == "L" else -1
    k = np.array(chiavi_, float)
    p = np.stack([chiavi(m.T, *zip(k[:, 0], k[:, i])) for i in (1, 2, 3)], 1) * m.c.alt * [s, -1, 1]
    if gomito is not None:
        gomito = np.array(gomito, float) * [s, -1, 1]
    p = m.pos(f"upper_arm.{lato}") + p
    p[:, 2] = np.maximum(p[:, 2], suolo * m.c.alt)                   # il palmo si posa, non affonda
    mira_braccio(m, lato, p, np.ones(m.T) if w is None else w, gomito)


def piede(m, lato, chiavi_, punta=None):
    """Sposta un piede: chiavi (secondi, fuori, avanti, su) in altezze del corpo; punta: gradi della suola (positivo: tallone su)."""
    s = 1 if lato == "L" else -1
    k = np.array(chiavi_, float)
    d = np.stack([chiavi(m.T, *zip(k[:, 0], k[:, i])) for i in (1, 2, 3)], 1) * m.c.alt * [s, -1, 1]
    m.piedi[lato] = m.piedi[lato] + d
    if punta is not None:
        tocca(m, f"foot.{lato}", rot(X, punta))
    fermo = (np.abs(d[:, 2]) < 1e-4 * m.c.alt) & (np.linalg.norm(np.gradient(d, axis=0), axis=1) < 1e-4 * m.c.alt)
    m.appoggi[lato] = m.appoggi[lato] & fermo


def corpo(m, avanti=0.0, giu=0.0, lato=0.0):
    m.bacino += np.stack([np.broadcast_to(lato, m.T), -np.broadcast_to(avanti, m.T), -np.broadcast_to(giu, m.T)], 1) * m.c.alt


def busto(m, piega=0.0, gira=0.0, inclina=0.0, quote=(0.4, 0.25, 0.35)):
    """Piega in avanti, gira verso la sua sinistra, inclina verso la sua sinistra: ripartite tra bacino, schiena e petto."""
    for osso, q in zip(("hips", "spine", "chest"), quote):
        if np.any(gira):
            m.aggiungi(osso, Z, np.asarray(gira, float) * q)
        if np.any(piega):
            m.aggiungi(osso, X, np.asarray(piega, float) * q)
        if np.any(inclina):
            m.aggiungi(osso, Y, np.asarray(inclina, float) * q)


def scossa(T, t0, ampiezza, hz=6.0, smorza=5.0):
    """Contraccolpo di un urto a terra: vibrazione che si spegne."""
    t = np.arange(T) / FPS - t0
    return np.where(t > 0, ampiezza * np.exp(-smorza * t.clip(0)) * np.sin(2 * np.pi * hz * t.clip(0)), 0.0)


def fremito(T, dal, al, ampiezza, hz=9.0, seme=0):
    """Tremore di sforzo o di voce: somma di tre onde, entra ed esce morbido."""
    t = np.arange(T) / FPS
    w = chiavi(T, (-0.01, 0), (dal, 0), (dal + 0.18, 1), (al - 0.25, 1), (al, 0), (T / FPS + 0.01, 0))
    f = sum(np.sin(2 * np.pi * hz * k * t + seme + 2.1 * i) * a for i, (k, a) in enumerate(((1, 0.5), (1.37, 0.3), (0.61, 0.35))))
    return ampiezza * w * f


def zoppica(m, gradi):
    """Una gamba fa male: a ogni giro il busto cade verso quel lato e la testa lo segue in ritardo."""
    f = onda(m.T, 1, 0.1)
    m.aggiungi("spine", Y, gradi * 0.5 * f)
    m.aggiungi("chest", X, gradi * 0.6 * onda(m.T, 1, 0.05))
    m.aggiungi("neck", Y, gradi * 0.5 * onda(m.T, 1, 0.0))
    m.aggiungi("neck", X, gradi * onda(m.T, 1, -0.05))


def raccogli(m, dietro, alto):
    """Falcata lunga su gambe corte: il piede in volo non calcia fino all'anca. Metri (inizio, limite) dietro l'anca e sopra il suolo."""

    def limite(x, da, a):
        return np.where(x > da, da + (a - da) * np.tanh((x - da) / (a - da)), x)

    for lato, _ in LATI:
        p, anca = m.piedi[lato], m.c.testa[f"thigh.{lato}"][1]
        suolo = p[:, 2].min()
        p[:, 1] = anca + limite(p[:, 1] - anca, *dietro)
        p[:, 2] = suolo + limite(p[:, 2] - suolo, *alto)
        sotto = (-altezze(m, lato, p).min(1)).clip(0)                # la punta che pende non striscia nel terreno
        p[:, 2] += np.maximum(gaussian_filter1d(sotto, 1.5, mode="wrap"), sotto)


def chiudi(m, ciclo, ginocchia, vento=0.0, liscia=1.2):
    if not m.v:
        for lato, _ in LATI:                                         # la suola inclinata appoggia sull'avampiede, non affonda
            m.piedi[lato][:, 2] += (-altezze(m, lato, m.piedi[lato]).min(1)).clip(0)
    gambe(m, ginocchia, ciclo=ciclo)
    m.liscia(liscia, ciclo=ciclo)
    if ciclo and m.v:
        punte_a_terra(m)
    c = m.c
    r = c.alt
    if "ring_01" in m.D:                                             # gli splendori restano quasi in piano e ondeggiano ognuno per conto suo
        n = max(1, round(m.T / FPS / 4))
        for i in range(7):
            nome = f"ring_{i + 1:02d}"
            g = 1.0 + 0.25 * i
            D = frazione(m.D["hips"], 0.35)
            D = rot(X, 2.6 * onda(m.T, n, 0.14 * i) * g) @ rot(Y, 2.2 * onda(m.T, n, 0.25 + 0.14 * i) * g) @ rot(Z, 14 * onda(m.T, 1, 0.09 * i)) @ D
            m.D[nome] = D
    voci = {}
    for n in c.nomi:
        b = n.split(".")[0]
        k = int(b[-2:]) if b[-2:].isdigit() else 0
        if b == "belly":
            voci[n] = dict(hz=2.9, smorza=0.24, eredita=0.3, limite=11)
        elif b == "hair":
            voci[n] = dict(hz=3.0, smorza=0.26, eredita=0.35, limite=20)
        elif b.startswith("tail"):
            voci[n] = dict(hz=2.7 - 0.22 * k, smorza=0.34, eredita=0.45, limite=26)
        elif b.startswith("beard"):
            voci[n] = dict(hz=1.75 - 0.15 * k, smorza=0.34, eredita=0.45, limite=30, urto=0.01 * r)
        elif b.startswith("skirt"):
            voci[n] = dict(hz=1.7, smorza=0.42, eredita=0.5, limite=50, urto=0.006 * r)
        elif b == "tongue":
            voci[n] = dict(hz=3.5, smorza=0.3, eredita=0.3, limite=14)
    urti = capsule_corpo(m, {"thigh.L": c.r_coscia, "thigh.R": c.r_coscia, "shin.L": c.r_coscia * 0.8, "shin.R": c.r_coscia * 0.8, "chest": 0.10 * r})
    molle(m, voci, urti, ciclo, vento=vento * r)
    coda_a_terra(m, ciclo)
    if ciclo:
        anello(m)
    return m, ciclo


def coda_a_terra(m, ciclo):
    """La coda striscia ma non entra nel terreno: ogni osso si alza quanto basta."""
    c = m.c
    for n in c.catena("tail"):
        v = c.coda[n] - c.testa[n]
        L = np.linalg.norm(v)
        p, d = m.pos(n), m.D[n] @ v
        sotto = np.maximum(c.coda[n][2] * 0.92 - (p[:, 2] + d[:, 2]), 0)
        z0 = np.arcsin((d[:, 2] / L).clip(-1, 1))
        z1 = np.arcsin(((d[:, 2] + sotto) / L).clip(-0.95, 0.95))
        asse = np.cross(d, Z)
        asse /= np.maximum(np.linalg.norm(asse, axis=1, keepdims=True), 1e-9)
        from scipy.spatial.transform import Rotation as Rot

        Q = Rot.from_rotvec(asse * (z1 - z0).clip(0)[:, None]).as_matrix()
        for x in c.sotto(n):
            m.D[x] = Q @ m.D[x]


def coda(m, gradi, fase=0.0, n=1, ampio=1.0):
    """Onda che corre lungo la coda; gradi è la sferzata laterale (serie o numero)."""
    for i, o in enumerate(m.c.catena("tail")):
        m.aggiungi(o, Z, np.asarray(gradi, float) * 0.45 + 5 * ampio * (0.6 + 0.25 * i) * onda(m.T, n, fase - 0.11 * i))


def cammina(c, S, car, sorg, tronco=0.6, corsa=False, curva=0.0):
    """Passo o corsa dal movimento catturato, con il peso e la postura di questo corpo."""
    T = int(round(S.durata(sorg) / car["ritmo"]))
    m = riadatta(c, S, sorg, T, busto=tronco, braccia=1.0)
    dz = m.bacino[:, 2] - m.bacino[:, 2].mean()
    m.bacino[:, 2] = c.testa["hips"][2] - car["basso"] * c.alt + dz * car["rimbalzo"]
    m.bacino[:, 1] = c.testa["hips"][1] + (m.bacino[:, 1] - m.bacino[:, 1].mean()) * 0.6 - car.get("avanti", 0) * c.alt
    for lato in "LR":                                                # piedi grandi: la suola si inclina meno di quella di Wren; passo sotto il bacino
        m.piedi["D" + lato] = frazione(m.piedi["D" + lato], car.get("suola", 1.0))
        m.piedi[lato][:, 1] -= car.get("falcata", 0) * c.alt / max(car["passo"], 1e-6)
    marcia(m, car["passo"], car["alza"], car["largo"] * c.alt, soglia=0.14 if corsa else 0.20)
    # le braccia tengono la posa del corpo e prendono solo l'oscillazione
    for lato, s in LATI:
        for n in ("shoulder", "upper_arm", "forearm", "hand", "fingers"):
            x = f"{n}.{lato}"
            med = m.D[x] @ np.linalg.inv(_media(m.D[x]))
            m.D[x] = frazione(med, car["braccia"]) @ _posa(car, n, s)
    busto(m, piega=curva)
    testa_ferma(m, 0.75)
    dondolio(m, car["dondola"])
    return m


def _media(M):
    from scipy.spatial.transform import Rotation as Rot

    return Rot.from_matrix(M).mean().as_matrix()


def _posa(car, osso, s):
    p = car.get("posa", {}).get(osso, (0, 0, 0))
    return (rot(Z, s * p[2]) @ rot(Y, -s * p[1]) @ rot(X, -p[0]))[0]


def braccia_posa(m, avanti=0.0, apre=0.0, gomito=0.0, dentro=0.0):
    """Braccia dalla posa di riposo: avanti, in fuori, gomito piegato (gradi)."""
    for lato, s in LATI:
        m.aggiungi(f"upper_arm.{lato}", X, -np.asarray(avanti, float))
        m.aggiungi(f"upper_arm.{lato}", Y, -s * np.asarray(apre, float))
        m.aggiungi(f"forearm.{lato}", X, -np.asarray(gomito, float))
        m.aggiungi(f"forearm.{lato}", Z, -s * np.asarray(dentro, float))


# --- Kappa: lottatore di sumo alto un metro, il piatto sulla testa sempre in piano ---
KAPPA = dict(ritmo=1.22, passo=1.20, suola=0.55, falcata=0.02, alza=1.5, rimbalzo=1.5, basso=0.012, largo=0.012, dondola=6.5, braccia=0.8, ginocchia=20, posa={"upper_arm": (22, 6, 0), "forearm": (28, 0, 14)})


def kappa(c, S):
    r = {}
    g = KAPPA["ginocchia"]

    def attesa():
        m = base(c, 6.0, True)
        k = onda(m.T, 1)
        q = np.tanh(2.2 * k) / np.tanh(2.2)                          # si ferma su ogni gamba
        corpo(m, giu=0.030 + 0.010 * onda(m.T, 2, 0.2), lato=0.045 * q)
        busto(m, piega=-3 + 1.6 * onda(m.T, 2), inclina=4.5 * q, gira=3 * onda(m.T, 1, 0.08))
        testa_ferma(m, 0.9)
        m.aggiungi("neck", Z, 5 * onda(m.T, 1, -0.12))
        m.aggiungi("head", Z, 8 * onda(m.T, 1, -0.16) + 3 * onda(m.T, 3, 0.3))
        m.aggiungi("head", X, 2.0 * onda(m.T, 2, 0.1))
        braccia_posa(m, avanti=34 + 5 * onda(m.T, 2, 0.15), apre=16 + 4 * onda(m.T, 2, 0.05), gomito=42 + 6 * onda(m.T, 2, 0.3), dentro=16)
        for lato, s in LATI:
            m.aggiungi_locale(f"hand.{lato}", X, -10 + 7 * onda(m.T, 3, 0.25 * s))
        dita(m, 6 + 10 * onda(m.T, 3, 0.1))
        return m

    m = attesa()
    bocca(m, 1.5 + 1.5 * onda(m.T, 2, 0.05))
    occhi(m, 5 * onda(m.T, 1, 0.1))
    coda(m, 10 * onda(m.T, 1, 0.3), n=2)
    r["Idle"] = chiudi(m, True, g)

    def marcia_kappa(sorg, corsa=False, stanco=False):
        car = dict(KAPPA)
        if corsa:
            # insegue a 4 m/s su gambe di 13 cm: falcata lunga e cadenza alta, altrimenti i piedi pattinano
            car.update(ritmo=1.35, passo=2.3, suola=0.15, alza=0.9, rimbalzo=1.25, dondola=5.0, braccia=1.0, basso=0.015)
        if corsa and stanco:                                         # insegue sfinito: stessa falcata, busto che crolla, braccia a peso morto
            car.update(ritmo=1.25, dondola=9.0, basso=0.03, rimbalzo=1.4, braccia=0.6, posa={"upper_arm": (8, -4, 0), "forearm": (10, 0, 6)})
        elif stanco:
            car.update(ritmo=0.70, passo=0.70, alza=0.62, rimbalzo=1.2, dondola=8.5, basso=0.045, braccia=0.55, posa={"upper_arm": (8, -4, 0), "forearm": (10, 0, 6)})
        m = cammina(c, S, car, sorg, tronco=0.45, corsa=corsa, curva=17 if corsa and stanco else 10 if corsa else 9 if stanco else 0)
        if corsa:
            raccogli(m, dietro=(0.09, 0.14), alto=(0.03, 0.05))
        if stanco:
            m.aggiungi("neck", X, 9 + 3 * onda(m.T, 2, 0.1))
        if corsa and stanco:                                         # zoppica: a ogni giro cede da un lato solo
            zoppica(m, 7.0)
        dita(m, 10)
        bocca(m, 9 + 5 * onda(m.T, 2) if stanco else 3 + 2 * onda(m.T, 2))
        coda(m, 16 * onda(m.T, 1, 0.12), n=1, ampio=1.5 if corsa else 1.0)
        return chiudi(m, True, car["ginocchia"], vento=0.8 if corsa else 0.3, liscia=1.0)

    r["Walk"] = marcia_kappa("Walk_Loop")
    r["Run"] = marcia_kappa("Jog_Fwd_Loop", corsa=True)
    r["TiredWalk"] = marcia_kappa("Walk_Loop", stanco=True)
    r["TiredRun"] = marcia_kappa("Jog_Fwd_Loop", corsa=True, stanco=True)

    m = base(c, 5.0, True)
    f = onda(m.T, 3)
    corpo(m, giu=0.055 + 0.012 * f, avanti=0.01, lato=0.02 * onda(m.T, 1))
    busto(m, piega=13 + 4.0 * f, inclina=3 * onda(m.T, 1, 0.05))
    testa_ferma(m, 0.55)
    m.aggiungi("neck", X, 6 + 3 * onda(m.T, 3, 0.1))
    m.aggiungi("head", Z, 7 * onda(m.T, 1, 0.3))
    braccia_posa(m, avanti=-2 + 4 * f, apre=-10, gomito=8 + 3 * f)
    for lato, s in LATI:
        m.aggiungi(f"shoulder.{lato}", Y, -s * 4 * onda(m.T, 3, 0.05))
    dita(m, 12)
    bocca(m, 11 + 6 * f)
    occhi(m, 0, -8)
    coda(m, 4 * onda(m.T, 1), n=1, ampio=0.5)
    r["TiredIdle"] = chiudi(m, True, g)

    # presa: spalanca le braccia, si butta avanti e chiude
    w, a, rec = tempi("kappa_grab")
    T = w + a + rec
    m = base(c, T)
    k = chiavi(m.T, (0, 0), (0.12, 0.25), (w - 0.18, 1), (w - 0.10, 1), (w + 0.02, 0), (T, 0))      # carica
    h = chiavi(m.T, (0, 0), (w - 0.12, 0), (w + 0.03, 1), (w + a + 0.18, 0.92), (T - 0.12, 0), (T, 0))      # stretta
    corpo(m, avanti=-0.055 * k + 0.17 * h, giu=0.030 + 0.050 * k + 0.045 * h)
    busto(m, piega=-3 - 9 * k + 17 * h + fremito(m.T, w, w + a + 0.35, 1.2), quote=(0.5, 0.2, 0.3))
    testa_ferma(m, 0.8)
    m.aggiungi("neck", X, -5 * k - 6 * h)
    m.aggiungi("head", Y, 7 * chiavi(m.T, (0, 0), (w, 0), (w + 0.2, 1), (w + a, -0.8), (T - 0.4, 0), (T, 0)))
    st = fremito(m.T, w + 0.05, w + a + 0.35, 0.010, 7)
    for lato, s in LATI:
        mano(m, lato, [(0, 0.17, 0.10, -0.10), (0.20, 0.24, 0.04, -0.02), (w - 0.14, 0.31, 0.02, 0.10), (w - 0.06, 0.29, 0.10, 0.09), (w + 0.05, 0.00, 0.30, 0.00), (w + 0.16, -0.07, 0.25, -0.02), (w + a + 0.15, -0.06, 0.25, -0.03), (T - 0.3, 0.14, 0.14, -0.10), (T, 0.17, 0.10, -0.10)], gomito=[1, 0.1, -0.45])
        m.aggiungi(f"hand.{lato}", Z, -s * 30 * h)
        m.aggiungi(f"forearm.{lato}", X, 60 * st)
    piede(m, "R", [(0, 0, 0, 0), (w - 0.20, 0, 0, 0), (w - 0.06, 0.02, 0.10, 0.07), (w + 0.05, 0.03, 0.20, 0), (w + a + 0.30, 0.03, 0.20, 0), (T - 0.22, 0.02, 0.09, 0.045), (T, 0, 0, 0)], punta=chiavi(m.T, (0, 0), (w - 0.22, 0), (w - 0.10, -16), (w + 0.06, 0), (w + a + 0.32, 0), (T - 0.24, 12), (T, 0)))
    dita(m, 8 - 30 * k + 55 * h)
    bocca(m, 5 * k + 17 * chiavi(m.T, (0, 0), (w - 0.1, 0), (w + 0.04, 1), (w + a, 0.5), (T, 0)))
    occhi(m, 0, 4 * k)
    coda(m, 24 * k - 18 * h, n=1)
    r["kappa_grab"] = chiudi(m, False, g, liscia=1.0)

    # spinta a palmi aperti, da lottatore: raccoglie, pesta avanti, stende le braccia
    w, a, rec = tempi("kappa_shove")
    T = w + a + rec
    m = base(c, T)
    k = chiavi(m.T, (0, 0), (w - 0.14, 1), (w - 0.08, 1), (w, 0), (T, 0))
    h = chiavi(m.T, (0, 0), (w - 0.10, 0), (w + 0.01, 1), (w + a, 0.96), (T - 0.12, 0), (T, 0))
    corpo(m, avanti=-0.075 * k + 0.16 * h, giu=0.030 + 0.065 * k + 0.02 * h)
    busto(m, piega=-3 - 7 * k + 15 * h, gira=-7 * k + 9 * h, quote=(0.55, 0.2, 0.25))
    testa_ferma(m, 0.9)
    m.aggiungi("neck", X, -7 * h)
    for lato, s in LATI:
        su = 0.02 if lato == "R" else -0.02
        mano(m, lato, [(0, 0.17, 0.10, -0.10), (w - 0.20, 0.12, 0.04, -0.08 + su), (w - 0.13, 0.12, 0.05, -0.07 + su), (w + 0.03, 0.01, 0.31, 0.02 + su), (w + a, 0.01, 0.315, 0.02 + su), (T - 0.22, 0.14, 0.14, -0.08), (T, 0.17, 0.10, -0.10)], gomito=[0.9, -0.2, -0.6])
        m.aggiungi_locale(f"hand.{lato}", X, -46 * chiavi(m.T, (0, 0), (w - 0.1, 0.8), (w + 0.02, 1), (w + a, 1), (T - 0.1, 0), (T, 0)))
    piede(m, "L", [(0, 0, 0, 0), (w - 0.20, 0, 0, 0), (w - 0.09, 0.01, 0.09, 0.05), (w + 0.02, 0.02, 0.18, 0), (w + a + 0.18, 0.02, 0.18, 0), (T - 0.17, 0.01, 0.08, 0.04), (T, 0, 0, 0)], punta=chiavi(m.T, (0, 0), (w - 0.17, 0), (w - 0.08, -16), (w + 0.02, 0), (w + a + 0.2, 0), (T - 0.18, 12), (T, 0)))
    dita(m, 8 + 18 * k - 26 * h)
    bocca(m, 3 + 19 * chiavi(m.T, (0, 0), (w - 0.06, 0), (w + 0.02, 1), (w + a + 0.1, 0.4), (T, 0)))
    coda(m, -20 * k + 22 * h, n=1)
    r["kappa_shove"] = chiudi(m, False, g, liscia=0.9)

    # trottola di guscio: si chiude, gira tre volte con la coda tesa, esce barcollando
    w, a, rec = tempi("kappa_shell_spin")
    T = w + a + rec
    m = base(c, T)
    k = chiavi(m.T, (0, 0), (0.30, 0.55), (w - 0.12, 1), (w + a + 0.05, 1), (w + a + 0.34, 0), (T, 0))
    # carica al contrario, poi tre giri che accelerano e frenano: velocità continua
    t = m.t
    u = ((t - (w - 0.14)) / (a + 0.42)).clip(0, 1)
    liscia_ = u * u * u * (u * (6 * u - 15) + 10)
    giro = -46 * chiavi(m.T, (0, 0), (w - 0.20, 1), (w - 0.14, 1), (T, 1)) + (1080 + 46) * (0.35 * liscia_ + 0.65 * (u * u * (3 - 2 * u)))
    vert = chiavi(m.T, (0, 0), (w + a + 0.22, 0), (w + a + 0.42, 1), (T - 0.12, 0), (T, 0))      # capogiro
    corpo(m, giu=0.030 + 0.075 * k + 0.012 * vert, lato=0.035 * vert * np.sin(2 * np.pi * 1.6 * t))
    busto(m, piega=-3 + 15 * k, inclina=8 * vert * np.sin(2 * np.pi * 1.6 * t + 0.6), quote=(0.7, 0.1, 0.2))
    m.aggiungi("neck", X, 12 * k)
    m.aggiungi("head", X, 7 * k)
    m.aggiungi("head", Y, 13 * vert * np.sin(2 * np.pi * 1.6 * t - 0.5))
    for lato, s in LATI:
        mano(m, lato, [(0, 0.17, 0.10, -0.10), (0.28, 0.24, 0.12, 0.02), (w - 0.10, 0.02, 0.17, -0.07), (w + a, 0.03, 0.17, -0.07), (w + a + 0.32, 0.26, 0.04, 0.02), (T - 0.25, 0.20, 0.08, -0.07), (T, 0.17, 0.10, -0.10)], gomito=[1, 0.0, -0.5])
    dita(m, 8 + 45 * k)
    bocca(m, 2 + 9 * vert)
    coda(m, 0, n=1, ampio=0.3)
    gambe(m, g, ciclo=False)
    m, _ = chiudi(m, False, g, liscia=1.0)
    G = rot(Z, giro)                                                 # tutto il corpo ruota sul posto, piedi compresi
    for n in c.nomi:
        if n != "root":
            m.D[n] = G @ m.D[n]
    perno = np.array([0, -0.05, 0]) * c.alt
    m.bacino = np.einsum("tij,tj->ti", G, m.bacino - perno) + perno
    for i, n in enumerate(c.catena("tail")):                         # la coda resta indietro e frusta
        q = rot(Z, -np.gradient(giro) * FPS * 0.010 * (1 + 0.3 * i))
        for x in c.sotto(n):
            m.D[x] = q @ m.D[x]
    m.appoggi = {l_: np.zeros(m.T, bool) for l_ in "LR"}
    r["kappa_shell_spin"] = (m, False)

    # colpito: il piatto rischia di versarsi e lo rimette in piano
    m = base(c, 1.1)
    q = chiavi(m.T, (0, 0), (0.08, 1), (0.20, 0.9), (0.55, 0.15), (0.80, -0.08), (1.1, 0))
    corpo(m, avanti=-0.085 * q, giu=0.030 + 0.045 * chiavi(m.T, (0, 0), (0.18, 1), (0.45, 0.6), (1.1, 0)))
    busto(m, piega=-3 - 17 * q, gira=13 * q, inclina=6 * q)
    testa_ferma(m, 0.5)
    m.aggiungi("neck", X, chiavi(m.T, (0, 0), (0.06, 11), (0.20, -12), (0.5, 3), (1.1, 0)))
    m.aggiungi("head", Y, chiavi(m.T, (0, 0), (0.14, 15), (0.36, -10), (0.58, 5), (0.82, -2), (1.1, 0)))
    for lato, s in LATI:
        mano(m, lato, [(0, 0.17, 0.10, -0.10), (0.12, 0.28, 0.06, 0.03), (0.40, 0.17, 0.17, 0.10), (0.62, 0.16, 0.16, 0.09), (0.95, 0.17, 0.11, -0.08), (1.1, 0.17, 0.10, -0.10)], gomito=[1, 0.1, -0.5])
    piede(m, "R", [(0, 0, 0, 0), (0.05, 0, 0, 0), (0.15, 0.01, -0.06, 0.04), (0.25, 0.02, -0.12, 0), (0.66, 0.02, -0.12, 0), (0.80, 0.01, -0.06, 0.04), (0.95, 0, 0, 0), (1.1, 0, 0, 0)])
    dita(m, 4 - 12 * q)
    bocca(m, 21 * chiavi(m.T, (0, 0), (0.06, 1), (0.25, 0.7), (0.6, 0.1), (1.1, 0)))
    occhi(m, 0, 10 * chiavi(m.T, (0, 0), (0.12, 0), (0.3, 1), (0.6, 0.8), (0.9, 0), (1.1, 0)))      # guarda su, verso l'acqua
    coda(m, -26 * q, n=1)
    r["Hit"] = chiudi(m, False, g, liscia=0.9)

    # resa e inchino: si raccoglie, scende, il piatto si vuota; resta chinato con le mani a terra
    T = 3.4
    m = base(c, T)
    q = chiavi(m.T, (0, 0), (0.35, -0.10), (1.25, 1), (1.45, 1.04), (1.75, 1), (T, 1))
    p = q.clip(0)
    corpo(m, giu=0.030 + 0.058 * p + 0.004 * np.sin(2 * np.pi * 0.6 * m.t) * p, avanti=-0.045 * p)
    busto(m, piega=-3 + 37 * q, quote=(0.68, 0.12, 0.20))
    m.aggiungi("neck", X, 9 * chiavi(m.T, (0, 0), (0.4, -0.5), (1.45, 1), (T, 0.95)))
    m.aggiungi("head", X, 15 * chiavi(m.T, (0, 0), (0.4, -0.7), (1.55, 1), (1.9, 0.92), (T, 0.95)))
    for lato, s in LATI:
        mano(m, lato, [(0, 0.17, 0.10, -0.10), (0.35, 0.09, 0.15, -0.05), (0.65, 0.05, 0.16, -0.10), (1.35, 0.07, 0.13, -0.26), (T, 0.07, 0.13, -0.26)], gomito=[1, -0.2, 0.0], suolo=0.165)
        m.aggiungi_locale(f"hand.{lato}", X, -30 * chiavi(m.T, (0, 0), (0.8, 0), (1.35, 1), (T, 1)))
    dita(m, 6 - 8 * p)
    bocca(m, 3 * p)
    occhi(m, 0, -12 * p)
    coda(m, 3 * onda(m.T, 2), n=1, ampio=0.6)
    r["Yield"] = chiudi(m, False, g + 8, liscia=1.6)

    # grido di sfida: alza la gamba di lato come un lottatore, la pesta e grida
    T = 2.6
    m = base(c, T)
    su = chiavi(m.T, (0, 0), (0.18, 0.02), (0.78, 1), (0.92, 1), (1.12, 0), (T, 0))
    h = chiavi(m.T, (0, 0), (1.08, 0), (1.22, 1), (1.95, 0.9), (T - 0.1, 0), (T, 0))
    corpo(m, lato=-0.115 * chiavi(m.T, (0, 0), (0.45, 1), (0.92, 1.05), (1.14, 0.1), (1.4, 0), (T, 0)), giu=0.030 + 0.012 * su + 0.075 * chiavi(m.T, (0, 0), (1.05, 0), (1.17, 1), (1.4, 0.7), (1.95, 0.6), (T, 0)) + scossa(m.T, 1.13, 0.008))
    busto(m, inclina=-15 * su, piega=-3 - 4 * su + 6 * h + fremito(m.T, 1.25, 2.1, 1.0), quote=(0.6, 0.15, 0.25))
    testa_ferma(m, 0.9)
    m.aggiungi("neck", X, -11 * h)
    m.aggiungi("head", Z, fremito(m.T, 1.25, 2.1, 3.0, 6))
    piede(m, "L", [(0, 0, 0, 0), (0.22, 0, 0, 0), (0.80, 0.075, 0.075, 0.135), (0.94, 0.075, 0.085, 0.14), (1.12, 0.05, 0.02, 0), (1.95, 0.05, 0.02, 0), (2.2, 0.02, 0.01, 0.02), (T - 0.1, 0, 0, 0), (T, 0, 0, 0)])
    for lato, s in LATI:
        mano(m, lato, [(0, 0.17, 0.10, -0.10), (0.7, 0.22, 0.12, -0.08), (1.02, 0.24, 0.10, 0.02), (1.20, 0.21, 0.13, -0.13), (1.95, 0.22, 0.13, -0.12), (T, 0.17, 0.10, -0.10)], gomito=[1, 0.0, -0.4])
    dita(m, 8 + 22 * h)
    bocca(m, 2 + 24 * h + fremito(m.T, 1.25, 2.0, 3, 8))
    coda(m, 26 * su - 10 * h, n=1)
    r["Roar"] = chiudi(m, False, g, liscia=1.0)
    r["Attack"] = r["kappa_grab"]
    return r


# --- Ḫumbaba: gigante lento, ogni gesto parte dal bacino e arriva alle mani in ritardo ---
HUMBABA = dict(ritmo=0.60, passo=1.12, suola=0.8, falcata=0.030, alza=0.95, rimbalzo=1.25, basso=0.010, largo=0.0, dondola=4.2, braccia=0.75, ginocchia=9, posa={"upper_arm": (4, 3, 0), "forearm": (12, 0, 4)})


def humbaba(c, S):
    r = {}
    g = HUMBABA["ginocchia"]
    RIP = (0.10, 0.03, -0.345)                                       # mano a riposo rispetto alla spalla

    def respira(m, n, forza=1.0, fase=0.0):
        f = onda(m.T, n, fase)
        m.aggiungi("chest", X, -1.8 * forza * f, dietro=("neck",))
        for lato, s in LATI:
            m.aggiungi(f"shoulder.{lato}", Y, -s * 2.4 * forza * onda(m.T, n, fase - 0.05))
        m.bacino[:, 2] += 0.0025 * c.alt * forza * f

    m = base(c, 8.0, True)
    q = np.tanh(2.0 * onda(m.T, 1)) / np.tanh(2.0)
    corpo(m, giu=0.012, lato=0.030 * q)
    busto(m, piega=3, inclina=2.6 * q, gira=4 * onda(m.T, 1, -0.05))
    testa_ferma(m, 0.8)
    respira(m, 2, 1.3)
    m.aggiungi("neck", Z, 8 * onda(m.T, 1, -0.10))
    m.aggiungi("head", Z, 13 * onda(m.T, 1, -0.14) + 3 * onda(m.T, 2, 0.2))
    m.aggiungi("head", X, 2.5 * onda(m.T, 2, 0.12))
    braccia_posa(m, avanti=5 + 3 * onda(m.T, 2, -0.1), apre=2 + 1.5 * onda(m.T, 2), gomito=10 + 4 * onda(m.T, 2, -0.15))
    dita(m, 10 + 14 * onda(m.T, 2, 0.2).clip(0) ** 2, "R")
    dita(m, 10 + 12 * onda(m.T, 2, 0.6).clip(0) ** 2, "L")
    bocca(m, 2.5 + 2 * onda(m.T, 2, 0.08))
    occhi(m, 7 * onda(m.T, 1, -0.05), 0)
    r["Idle"] = chiudi(m, True, g)

    def marcia_h(sorg, corsa=False, stanco=False):
        car = dict(HUMBABA)
        if corsa:
            car.update(ritmo=0.62, passo=0.84, alza=0.85, rimbalzo=0.95, basso=0.018, dondola=4.5, braccia=0.85, posa={"upper_arm": (0, 8, 0), "forearm": (30, 0, 6)})
        if corsa and stanco:
            car.update(ritmo=0.52, passo=0.58, alza=0.62, rimbalzo=1.1, basso=0.030, dondola=6.5, braccia=0.5, posa={"upper_arm": (14, -2, 0), "forearm": (12, 0, 2)})
        elif stanco:
            car.update(ritmo=0.46, passo=0.74, alza=0.55, rimbalzo=1.3, basso=0.028, dondola=6.0, braccia=0.45, posa={"upper_arm": (14, -2, 0), "forearm": (8, 0, 2)})
        m = cammina(c, S, car, sorg, tronco=0.75, corsa=corsa, curva=18 if corsa and stanco else 11 if corsa else 14 if stanco else 4)
        m.aggiungi("head", X, (2.2 if not corsa else 3.0) * onda(m.T, 2, 0.10))      # la testa accusa ogni passo
        if stanco:
            m.aggiungi("neck", X, 9)
        if corsa and stanco:
            zoppica(m, 5.0)
        dita(m, 26 if corsa else 14)
        bocca(m, 9 + 4 * onda(m.T, 2) if corsa else 10 + 5 * onda(m.T, 2) if stanco else 3 + 2 * onda(m.T, 2))
        return chiudi(m, True, car["ginocchia"], vento=0.5 if corsa else 0.15, liscia=1.2)

    r["Walk"] = marcia_h("Walk_Loop")
    r["Run"] = marcia_h("Jog_Fwd_Loop", corsa=True)
    r["TiredWalk"] = marcia_h("Walk_Loop", stanco=True)
    r["TiredRun"] = marcia_h("Jog_Fwd_Loop", corsa=True, stanco=True)

    m = base(c, 6.0, True)
    f = onda(m.T, 2)
    corpo(m, giu=0.035 + 0.005 * f, lato=0.012 * onda(m.T, 1))
    busto(m, piega=19 + 3.5 * f, inclina=2.5 * onda(m.T, 1), quote=(0.25, 0.3, 0.45))
    testa_ferma(m, 0.45)
    m.aggiungi("neck", X, 5 + 3 * onda(m.T, 2, -0.08))
    m.aggiungi("head", Z, 6 * onda(m.T, 1, 0.2))
    for lato, s in LATI:
        m.aggiungi(f"shoulder.{lato}", Y, -s * 3.5 * onda(m.T, 2, -0.05))
    braccia_posa(m, avanti=17 + 2.5 * f, apre=-1, gomito=5)
    dita(m, 12)
    bocca(m, 12 + 6 * f)
    occhi(m, 0, 6)
    r["TiredIdle"] = chiudi(m, True, g)

    def colpo_braccio(nome, lato, traccia, gomito, passo, piega, gira, altra):
        """Schema dei colpi di braccio: il bacino parte per primo, la mano arriva alla fine della carica."""
        w, a, rec = tempi(nome)
        T = w + a + rec
        s = 1 if lato == "L" else -1
        m = base(c, T)
        k = chiavi(m.T, (0, 0), (0.16, 0.30), (w - 0.24, 1), (w - 0.16, 1), (w, 0), (T, 0))
        h = chiavi(m.T, (0, 0), (w - 0.18, 0), (w, 0.72), (w + a * 0.7, 1), (w + a + 0.15, 0.92), (T - 0.15, 0), (T, 0))
        corpo(m, avanti=-0.035 * k + 0.065 * h, giu=0.012 + 0.020 * k + 0.030 * h, lato=s * (0.040 * k - 0.045 * h))
        # il bacino anticipa il petto di tre fotogrammi, la testa resta sul bersaglio
        for osso, qg, rit in (("hips", 0.34, 0), ("spine", 0.26, 2), ("chest", 0.40, 4)):
            kk = np.r_[np.repeat(k[0], rit), k[: m.T - rit]]
            hh = np.r_[np.repeat(h[0], rit), h[: m.T - rit]]
            m.aggiungi(osso, Z, qg * s * (gira[0] * kk - gira[1] * hh))
            m.aggiungi(osso, X, qg * (piega[0] * kk + piega[1] * hh))
        testa_ferma(m, 0.85)
        m.aggiungi("head", X, -4 * k + 5 * h)
        mano(m, lato, [(0, *RIP)] + [((w + dt) if rif == "w" else (w + a + dt) if rif == "a" else (T + dt), *p) for rif, dt, p in traccia] + [(T, *RIP)], gomito=gomito)
        al = "R" if lato == "L" else "L"
        mano(m, al, [(0, *RIP), (w - 0.2, *altra[0]), (w + 0.05, *altra[1]), (w + a + 0.1, *altra[1]), (T - 0.2, *RIP), (T, *RIP)], gomito=[1, -0.5, -0.6])
        d_ = 0.10 * passo
        piede(m, lato, [(0, 0, 0, 0), (w - 0.30, 0, 0, 0), (w - 0.14, 0.01, d_ * 0.55, 0.035), (w - 0.02, 0.01, d_, 0), (w + a + 0.30, 0.01, d_, 0), (T - 0.28, 0, d_ * 0.45, 0.025), (T - 0.06, 0, 0, 0), (T, 0, 0, 0)], punta=chiavi(m.T, (0, 0), (w - 0.30, 0), (w - 0.18, -12), (w, 0), (w + a + 0.32, 0), (T - 0.32, 14), (T - 0.05, 0), (T, 0)))
        dita(m, 10 + 45 * (k + h).clip(0, 1), lato)
        dita(m, 12 + 14 * h, al)
        bocca(m, 3 + 7 * k + 17 * chiavi(m.T, (0, 0), (w - 0.15, 0), (w + 0.02, 1), (w + a, 0.8), (T - 0.3, 0.05), (T, 0)))
        occhi(m, 0, 3 * k)
        return chiudi(m, False, g, liscia=1.1)

    # pugno a falce, dal fianco destro fin oltre la sinistra
    r["h_fist_sweep"] = colpo_braccio(
        "h_fist_sweep", "R",
        [("w", -0.56, (0.24, -0.08, -0.22)), ("w", -0.29, (0.31, -0.15, -0.02)), ("w", -0.19, (0.34, -0.06, -0.04)), ("w", -0.07, (0.25, 0.21, -0.12)), ("w", 0.02, (0.07, 0.33, -0.17)), ("w", 0.14, (-0.18, 0.28, -0.17)), ("a", 0.0, (-0.29, 0.13, -0.10)), ("a", 0.18, (-0.28, 0.10, -0.12)), ("t", -0.38, (0.04, 0.12, -0.31))],
        [1, -0.5, 0.1], 1.0, (-5, 19), (34, 40), ((0.16, 0.14, -0.27), (0.20, -0.16, -0.26)),
    )  # fmt: skip
    r["Attack"] = r["h_fist_sweep"]
    # rovescio di sinistra: il braccio si carica sulla spalla opposta e si apre
    r["h_backhand"] = colpo_braccio(
        "h_backhand", "L",
        [("w", -0.36, (-0.10, 0.20, -0.16)), ("w", -0.17, (-0.27, 0.15, 0.02)), ("w", -0.10, (-0.26, 0.18, 0.02)), ("w", -0.02, (-0.02, 0.33, -0.08)), ("w", 0.05, (0.17, 0.29, -0.08)), ("w", 0.15, (0.33, 0.06, -0.03)), ("a", 0.0, (0.34, -0.06, -0.04)), ("a", 0.14, (0.32, -0.07, -0.10)), ("t", -0.24, (0.16, 0.02, -0.32))],
        [0.8, 0.2, -0.5], 0.7, (4, 9), (-38, -26), ((0.14, 0.05, -0.33), (0.18, 0.12, -0.28)),
    )  # fmt: skip

    # pestone: ginocchio alto, tutto il peso sull'altra gamba, poi giù
    w, a, rec = tempi("h_stomp")
    T = w + a + rec
    m = base(c, T)
    k = chiavi(m.T, (0, 0), (0.22, 0.08), (w - 0.30, 1), (w - 0.17, 1.02), (w, 0), (T, 0))
    h = chiavi(m.T, (0, 0), (w - 0.10, 0), (w + 0.07, 1), (w + 0.35, 0.80), (w + a + 0.55, 0.62), (T - 0.2, 0), (T, 0))
    corpo(m, lato=0.078 * chiavi(m.T, (0, 0), (0.42, 0.9), (w - 0.17, 1), (w + 0.03, 0.05), (w + 0.4, 0), (T, 0)), avanti=-0.02 * k + 0.05 * h, giu=0.012 - 0.004 * k + 0.085 * h + scossa(m.T, w, 0.007, 5))
    busto(m, piega=-11 * k + 27 * h, inclina=8 * k, gira=-8 * k + 5 * h)
    testa_ferma(m, 0.7)
    m.aggiungi("head", X, scossa(m.T, w + 0.02, 7, 4, 5))
    piede(m, "R", [(0, 0, 0, 0), (0.20, 0, 0, 0), (w - 0.28, 0.00, 0.13, 0.215), (w - 0.15, 0.0, 0.14, 0.225), (w, 0.02, 0.10, 0), (w + a + 0.75, 0.02, 0.10, 0), (T - 0.32, 0.01, 0.05, 0.03), (T - 0.08, 0, 0, 0), (T, 0, 0, 0)], punta=chiavi(m.T, (0, 0), (0.25, 10), (w - 0.25, -14), (w - 0.12, -16), (w, 0), (w + a + 0.75, 0), (T - 0.35, 12), (T - 0.08, 0), (T, 0)))
    for lato, s in LATI:
        mano(m, lato, [(0, *RIP), (w - 0.26, 0.27, 0.10, 0.03), (w - 0.14, 0.27, 0.10, 0.06), (w + 0.04, 0.20, 0.16, -0.27), (w + a + 0.4, 0.16, 0.15, -0.30), (T - 0.15, *RIP), (T, *RIP)], gomito=[1, -0.35, -0.3])
    dita(m, 12 + 45 * (k + h).clip(0, 1))
    bocca(m, 3 + 9 * k + 19 * chiavi(m.T, (0, 0), (w - 0.12, 0), (w + 0.03, 1), (w + a, 0.75), (T - 0.5, 0.2), (T, 0)))
    occhi(m, 0, -9 * (k + h).clip(0, 1))
    r["h_stomp"] = chiudi(m, False, g, liscia=1.0)

    def voce(nome, apre, ginocchio, braccia, testa_su, testa_giu, giro_testa, pulsa=None, trema=1.0, piega=(-15, 20)):
        """Schema delle voci: inspira gonfiando il petto, poi tutto il corpo spinge fuori il fiato per la durata del colpo."""
        w, a, rec = tempi(nome)
        T = w + a + rec
        m = base(c, T)
        k = chiavi(m.T, (0, 0), (w * 0.35, 0.35), (w - 0.22, 1), (w - 0.12, 1.02), (w + 0.04, 0), (T, 0))
        h = chiavi(m.T, (0, 0), (w - 0.14, 0), (w + 0.10, 1), (w + a - 0.05, 0.94), (w + a + 0.45, 0.35), (T - 0.12, 0), (T, 0))
        corpo(m, avanti=-0.045 * k + 0.060 * h, giu=0.012 - 0.008 * k + 0.045 * h)
        busto(m, piega=piega[0] * k + piega[1] * h + fremito(m.T, w, w + a, 0.9 * trema, 7), quote=(0.25, 0.3, 0.45))
        for lato, s in LATI:
            m.aggiungi(f"shoulder.{lato}", Y, -s * (9 * k - 3 * h))
        testa_ferma(m, 0.8)
        m.aggiungi("neck", X, -testa_su * k + 0.45 * testa_giu * h)
        m.aggiungi("head", X, -0.6 * testa_su * k + 0.55 * testa_giu * h + fremito(m.T, w, w + a, 1.3 * trema, 8, 1))
        m.aggiungi("neck", Z, giro_testa(m, w, a, T) * 0.45)
        m.aggiungi("head", Z, giro_testa(m, w, a, T) * 0.55 + fremito(m.T, w, w + a, 1.6 * trema, 6, 2))
        for lato, _ in LATI:
            tr, go = braccia(lato, w, a, T)
            mano(m, lato, [(0, *RIP), *tr, (T, *RIP)], gomito=go)
            m.aggiungi(f"forearm.{lato}", X, fremito(m.T, w, w + a, 1.4 * trema, 7, 3))
        piede(m, "L", [(0, 0, 0, 0), (w - 0.40, 0, 0, 0), (w - 0.20, 0.01, ginocchio * 0.55, 0.03), (w - 0.02, 0.015, ginocchio, 0), (w + a + 0.35, 0.015, ginocchio, 0), (T - 0.35, 0.01, ginocchio * 0.45, 0.022), (T - 0.08, 0, 0, 0), (T, 0, 0, 0)])
        o = chiavi(m.T, (0, 0), (w - 0.12, 0), (w + 0.08, 1), (w + a - 0.08, 0.92), (w + a + 0.30, 0.15), (T, 0))
        o = o * (pulsa(m, w, a) if pulsa else 1)
        bocca(m, 2 + 7 * k + apre * o + fremito(m.T, w, w + a, 1.6 * trema, 9))
        m.aggiungi_locale("tongue", X, 8 * o)
        occhi(m, giro_testa(m, w, a, T) * 0.2, 0)
        return m, w, a, T

    dritto = lambda m, w, a, T: np.zeros(m.T)  # noqa: E731
    # voce del diluvio: braccia tirate indietro, testa lanciata avanti
    m, w, a, T = voce("h_flood_voice", 24, 0.09, lambda l_, w, a, T: ([(w * 0.5, 0.20, 0.00, -0.28), (w - 0.18, 0.27, 0.05, -0.05), (w + 0.10, 0.27, -0.13, -0.18), (w + a, 0.27, -0.12, -0.18), (T - 0.35, 0.14, 0.02, -0.33)], [1, -0.4, -0.2]), 17, 6, dritto, trema=1.5, piega=(-17, 24))
    dita(m, 12 + 34 * chiavi(m.T, (0, 0), (w - 0.2, 0.2), (w + 0.1, 1), (w + a, 0.9), (T, 0)))
    r["h_flood_voice"] = chiudi(m, False, g, vento=1.2, liscia=1.1)

    # parola di fuoco: la destra traccia la linea in avanti, la bocca scandisce tre sillabe
    def sillabe(m, w, a):
        t = (m.t - w) / a
        return 0.45 + 0.55 * np.where((t > 0) & (t < 1), np.abs(np.sin(np.pi * 3 * t.clip(0, 1))) ** 0.7, 0.6)

    def gesto(l_, w, a, T):
        if l_ == "R":
            return [(w * 0.55, 0.18, 0.10, 0.05), (w - 0.16, 0.13, 0.08, 0.20), (w - 0.09, 0.12, 0.12, 0.20), (w + 0.05, 0.05, 0.355, 0.03), (w + a, 0.05, 0.35, 0.02), (w + a + 0.4, 0.10, 0.22, -0.18), (T - 0.2, *RIP)], [1, 0.0, -0.6]
        return [(w - 0.2, 0.10, 0.16, -0.22), (w + 0.08, 0.13, 0.02, -0.20), (w + a, 0.13, 0.02, -0.20), (T - 0.3, *RIP)], [1, -0.7, -0.4]

    m, w, a, T = voce("h_fire_word", 19, 0.07, gesto, 9, 4, lambda m, w, a, T: 0 * m.t, pulsa=sillabe, trema=0.8, piega=(-10, 17))
    kd = chiavi(m.T, (0, 0), (w - 0.1, 0), (w + 0.05, 1), (w + a, 1), (w + a + 0.4, 0), (T, 0))
    m.aggiungi("chest", Z, 10 * kd - 9 * chiavi(m.T, (0, 0), (w - 0.15, 1), (w + 0.03, 0), (T, 0)), dietro=("neck",))
    m.aggiungi_locale("hand.R", X, -42 * kd)
    dita(m, 12 - 24 * kd, "R")
    dita(m, 12 + 45 * kd, "L")
    r["h_fire_word"] = chiudi(m, False, g, vento=0.4, liscia=1.1)

    # soffio di morte: inspiro lunghissimo, poi la nube spazza piano da destra a sinistra
    m, w, a, T = voce("h_death_breath", 17, 0.08, lambda l_, w, a, T: ([(w * 0.5, 0.17, 0.12, -0.20), (w - 0.18, 0.15, 0.16, -0.04), (w + 0.18, 0.18, 0.21, -0.20), (w + a, 0.18, 0.20, -0.21), (T - 0.4, 0.13, 0.08, -0.33)], [1, -0.2, -0.4]), 20, 10, lambda m, w, a, T: chiavi(m.T, (0, 0), (w * 0.6, -8), (w, -24), (w + a * 0.5, 0), (w + a, 24), (T - 0.5, 4), (T, 0)), trema=0.45, piega=(-16, 25))
    dita(m, 10 - 16 * chiavi(m.T, (0, 0), (w, 1), (w + a, 1), (T, 0)))
    r["h_death_breath"] = chiudi(m, False, g, vento=0.3, liscia=1.4)

    # presa delle radici: braccia al cielo, le affonda nel terreno, strappa
    w, a, rec = tempi("h_root_grasp")
    T = w + a + rec
    m = base(c, T)
    k = chiavi(m.T, (0, 0), (0.15, 0.1), (w - 0.30, 1), (w - 0.20, 1.02), (w - 0.02, 0), (T, 0))
    h = chiavi(m.T, (0, 0), (w - 0.18, 0), (w + 0.02, 1), (w + a, 1), (w + a + 0.62, 0.18), (T - 0.1, 0), (T, 0))
    corpo(m, avanti=-0.035 * k - 0.030 * h, giu=0.012 - 0.006 * k + 0.185 * h + scossa(m.T, w + 0.02, 0.006, 5))
    busto(m, piega=-15 * k + 52 * h + fremito(m.T, w + 0.05, w + a + 0.1, 1.2, 7), quote=(0.36, 0.30, 0.34))
    testa_ferma(m, 0.55)
    m.aggiungi("neck", X, -10 * k - 9 * h)
    for lato, s in LATI:
        mano(m, lato, [(0, *RIP), (0.26, 0.20, 0.16, -0.18), (w - 0.28, 0.13, 0.12, 0.30), (w - 0.19, 0.12, 0.13, 0.31), (w - 0.08, 0.08, 0.33, 0.08), (w + 0.02, 0.03, 0.16, -0.325), (w + a, 0.03, 0.16, -0.325), (w + a + 0.32, 0.10, 0.20, -0.22), (T - 0.18, *RIP), (T, *RIP)], gomito=[1, -0.1, -0.1])
    dita(m, 10 - 22 * k + 60 * chiavi(m.T, (0, 0), (w, 0), (w + 0.16, 1), (w + a + 0.35, 1), (T, 0)))
    bocca(m, 3 + 9 * k + 18 * chiavi(m.T, (0, 0), (w - 0.1, 0), (w + 0.04, 1), (w + a + 0.1, 0.8), (T - 0.3, 0.1), (T, 0)))
    occhi(m, 0, 7 * h)
    r["h_root_grasp"] = chiudi(m, False, g + 10, liscia=1.1)

    # ruggito: pugni al petto due volte, poi braccia aperte e testa al cielo
    T = 3.6
    m = base(c, T)
    k = chiavi(m.T, (0, 0), (0.35, 1), (1.15, 0.9), (1.45, 0.15), (T, 0))
    h = chiavi(m.T, (0, 0), (1.22, 0), (1.52, 1), (2.75, 0.95), (T - 0.15, 0), (T, 0))
    corpo(m, giu=0.012 + 0.030 * k + 0.012 * h, avanti=0.02 * k - 0.02 * h)
    b1, b2 = scossa(m.T, 0.56, 1.0, 5, 7), scossa(m.T, 0.98, 1.0, 5, 7)
    busto(m, piega=11 * k - 13 * h + 2.4 * (b1 + b2) + fremito(m.T, 1.5, 2.8, 1.3, 7), gira=8 * chiavi(m.T, (0, 0), (0.42, 0.6), (0.56, -1), (0.84, -0.4), (0.98, 1), (1.3, 0), (T, 0)))
    testa_ferma(m, 0.75)
    m.aggiungi("neck", X, 6 * k - 16 * h)
    m.aggiungi("head", X, 3 * k - 12 * h)
    m.aggiungi("head", Z, 9 * h * np.sin(2 * np.pi * 0.85 * (m.t - 1.5)) + fremito(m.T, 1.5, 2.8, 2.0, 6))
    fine = [(1.46, 0.28, 0.08, 0.06), (1.62, 0.31, 0.05, 0.09), (2.7, 0.30, 0.05, 0.06), (T - 0.3, 0.14, 0.04, -0.33), (T, *RIP)]
    mano(m, "R", [(0, *RIP), (0.36, 0.17, 0.17, -0.02), (0.44, 0.17, 0.18, -0.01), (0.56, -0.09, 0.165, -0.10), (0.68, -0.05, 0.19, -0.09), (1.05, 0.05, 0.20, -0.08), *fine], gomito=[1, 0.0, -0.45])
    mano(m, "L", [(0, *RIP), (0.40, 0.09, 0.15, -0.16), (0.80, 0.17, 0.18, -0.01), (0.86, 0.17, 0.18, -0.01), (0.98, -0.09, 0.165, -0.10), (1.10, -0.05, 0.19, -0.09), *fine], gomito=[1, 0.0, -0.45])
    dita(m, 12 + 44 * k - 14 * h)
    bocca(m, 3 + 8 * k + 24 * h + fremito(m.T, 1.5, 2.8, 2.5, 8))
    r["Roar"] = chiudi(m, False, g, vento=0.8, liscia=1.1)

    # colpito: accusa, un passo indietro
    T = 1.4
    m = base(c, T)
    q = chiavi(m.T, (0, 0), (0.11, 1), (0.26, 0.92), (0.75, 0.15), (1.05, -0.05), (T, 0))
    corpo(m, avanti=-0.055 * q, giu=0.012 + 0.030 * chiavi(m.T, (0, 0), (0.24, 1), (0.6, 0.5), (T, 0)), lato=0.02 * q)
    busto(m, piega=-15 * q, gira=17 * q, inclina=5 * q)
    testa_ferma(m, 0.35)
    m.aggiungi("neck", X, chiavi(m.T, (0, 0), (0.09, 9), (0.27, -12), (0.65, 3), (T, 0)))
    m.aggiungi("head", Z, chiavi(m.T, (0, 0), (0.12, 15), (0.42, 6), (0.8, -5), (T, 0)))
    mano(m, "R", [(0, *RIP), (0.16, 0.26, 0.02, -0.18), (0.45, 0.20, 0.14, -0.20), (T - 0.2, *RIP), (T, *RIP)], gomito=[1, -0.4, -0.4])
    mano(m, "L", [(0, *RIP), (0.18, 0.18, 0.18, -0.12), (0.50, 0.10, 0.20, -0.08), (0.78, 0.10, 0.17, -0.13), (T - 0.1, *RIP), (T, *RIP)], gomito=[1, 0, -0.5])
    piede(m, "R", [(0, 0, 0, 0), (0.08, 0, 0, 0), (0.22, 0.01, -0.045, 0.025), (0.34, 0.02, -0.09, 0), (0.85, 0.02, -0.09, 0), (1.05, 0.01, -0.04, 0.022), (1.25, 0, 0, 0), (T, 0, 0, 0)])
    dita(m, 10 - 8 * q)
    bocca(m, 3 + 17 * chiavi(m.T, (0, 0), (0.08, 1), (0.35, 0.8), (0.8, 0.2), (T, 0)))
    r["Hit"] = chiudi(m, False, g, liscia=1.0)

    # resa: cede un ginocchio, il pugno a terra; dal 45% in poi è già giù (il gioco può fermarsi lì), poi china la testa
    T = 5.0
    m = base(c, T)
    q = chiavi(m.T, (0, 0), (0.30, 0.10), (0.62, 0.18), (1.42, 1), (1.60, 1.03), (1.95, 1), (T, 1))
    e = chiavi(m.T, (0, 0), (2.5, 0), (3.6, 1), (T, 1))
    fi = np.sin(2 * np.pi * 0.42 * (m.t - 1.9)) * chiavi(m.T, (0, 0), (1.9, 0), (2.6, 1), (T, 1))
    corpo(m, giu=0.012 + 0.205 * q + scossa(m.T, 1.42, 0.006, 5) - 0.003 * fi, avanti=0.012 * q, lato=0.02 * q)
    busto(m, piega=24 * q + 9 * e - 2.2 * fi, inclina=-5 * q, gira=6 * q, quote=(0.22, 0.36, 0.42))
    testa_ferma(m, 0.55)
    m.aggiungi("neck", X, 7 * chiavi(m.T, (0, 0), (0.4, 1.2), (1.4, 0.4), (1.7, 1), (2.5, 0), (T, 0)) + 13 * e)
    m.aggiungi("head", X, 12 * e - 1.5 * fi)
    piede(m, "R", [(0, 0, 0, 0), (0.34, 0, 0, 0), (0.62, 0, -0.10, 0.03), (0.92, 0, -0.235, 0.028), (T, 0, -0.235, 0.028)], punta=chiavi(m.T, (0, 0), (0.36, 0), (0.95, 46), (T, 46)))
    m.D["toe.R"] = frazione(m.D["foot.R"], 0.10)
    m.appoggi["R"][:] = False
    piede(m, "L", [(0, 0, 0, 0), (0.70, 0, 0, 0), (0.88, 0.01, 0.05, 0.02), (1.08, 0.02, 0.10, 0), (T, 0.02, 0.10, 0)])
    mano(m, "R", [(0, *RIP), (0.55, 0.15, 0.13, -0.26), (1.05, 0.12, 0.20, -0.24), (1.46, 0.07, 0.13, -0.335), (T, 0.07, 0.13, -0.335)], gomito=[1, -0.4, -0.2])
    mano(m, "L", [(0, *RIP), (0.6, 0.18, 0.14, -0.24), (1.55, 0.04, 0.21, -0.235), (T, 0.04, 0.21, -0.245)], gomito=[1, 0.1, -0.2])
    dita(m, 12 + 46 * q.clip(0), "R")
    dita(m, 12 + 10 * q.clip(0), "L")
    bocca(m, 3 + 13 * chiavi(m.T, (0, 0), (0.35, 0.8), (0.9, 0.3), (1.46, 1), (2.2, 0.55), (3.6, 0.25), (T, 0.25)) - 3 * fi.clip(-1, 0))
    occhi(m, 0, 6 * q - 14 * e)
    r["Yield"] = chiudi(m, False, g, liscia=1.4)
    return r


CREATURE = {"kappa": kappa, "humbaba": humbaba}

if __name__ == "__main__":
    pesi, wren, nome, esce = sys.argv[1:5]
    solo = sys.argv[5].split(",") if len(sys.argv) > 5 else None
    corpo_ = corpo_da(pesi)
    corpo_.lato = np.load(pesi)["lato"]
    dati = {"ossa": np.array(corpo_.nomi)}
    for k, (m, ciclo) in CREATURE[nome](corpo_, Sorgente(wren)).items():
        if solo and k not in solo:
            continue
        dati[f"D_{k}"] = np.stack([m.D[n] for n in corpo_.nomi], 1).astype(np.float32)
        dati[f"B_{k}"], dati[f"C_{k}"], dati[f"V_{k}"] = m.bacino, ciclo, m.v
        print("RESULT", nome, k, round(m.T / FPS, 2), controlla(m, ciclo), flush=True)
    np.savez_compressed(esce, **dati)
