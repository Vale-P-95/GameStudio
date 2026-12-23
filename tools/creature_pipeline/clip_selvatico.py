"""Le clip dell'uomo selvatico di Stillmere: 160 kg, quasi sempre fermo, con il peso sulla clava. Parla, insegna, spaventa; non ferisce mai.

Il passo parte dal movimento catturato di Wren (`clip_incontri.cammina`), rallentato e appesantito. Il resto sono pose chiave con i piedi fermi, la
punta della clava piantata nel mondo (il braccio la segue mentre il corpo si muove) e barba, capelli ed erbe calcolati dopo, in blocco.

Le clip a terra cominciano e finiscono nella posa di `Idle`, clava piantata. Con la clava in spalla cammina: `ClubUp` e `ClubDown` fanno il passaggio.

Uso: python clip_selvatico.py <pesi.npz> <wren.npz> <uscita.npz> [clip,clip...]
"""
import sys

import numpy as np
from clip_incontri import LATI, base, busto, cammina, corpo, occhi, piede, scossa, testa_ferma, tocca
from clip_piccolo_popolo import chiavi, corpo_da, dita, mira_braccio, onda, punte_a_terra
from movimento import FPS, Sorgente, X, Y, Z, allinea, altezze, anello, capsule_corpo, controlla, frazione, gambe, molle, rot

GINOCCHIA = 12
PUNTA = (-0.56, 0.30)                                                # dove sta piantata la clava: sua sinistra, avanti (metri)
MANICO = np.array([0.06, -0.22, 1.0])                                # inclinazione della clava piantata, dalla punta al manico (sinistra, avanti, su)
SPALLA = (-0.05, 0.20, -0.10)                                        # polso rispetto alla spalla con la clava in spalla
SPALLA_DIR = (0.03, -0.62, 0.80)
SEDUTA = 0.50                                                        # altezza del ceppo o del sasso su cui siede


def mondo(v):
    """Da (sinistra, avanti, su) agli assi del mondo di Blender."""
    return np.asarray(v, float) * [1, -1, 1]


def curva(T, *k):
    """Punti (secondi, sinistra, avanti, su) -> (T, 3) nel mondo."""
    k = np.array(k, float)
    return mondo(np.stack([chiavi(T, *zip(k[:, 0], k[:, i])) for i in (1, 2, 3)], 1))


def unita(v):
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


class Clava:
    def __init__(self, c, pesi):
        d = np.load(pesi)
        nomi = [str(n) for n in d["nomi"]]
        v = d["V"][d["W"][:, nomi.index("club")] > 0.9] * [1, -1, 1]
        giu = v[v[:, 2] < v[:, 2].min() + 0.02]
        self.punta = giu.mean(0) * [1, 1, 0] + [0, 0, v[:, 2].min()]
        self.polso = c.testa["hand.R"]
        self.lunga = float(np.linalg.norm(self.punta - self.polso))
        self.dir = (self.punta - self.polso) / self.lunga

    def orienta(self, m, dove, w=1.0):
        """Gira la mano perché la clava guardi verso `dove` (T, 3), senza torcere il polso più del necessario."""
        f = m.D["forearm.R"]
        dove = np.broadcast_to(unita(np.asarray(dove, float)), (m.T, 3))
        tocca(m, "hand.R", allinea(f @ self.dir, dove) @ f, w)

    def piantata(self, m, punta=None, manico=None, w=1.0):
        """La punta resta nel punto del mondo, il braccio si adatta al corpo."""
        p = np.broadcast_to(mondo([*PUNTA, 0.0]) if punta is None else punta, (m.T, 3))
        su = np.broadcast_to(unita(mondo(MANICO) if manico is None else manico), (m.T, 3))
        w = np.broadcast_to(np.asarray(w, float), (m.T,))
        mira_braccio(m, "R", p + su * self.lunga, w, gomito=[-0.8, 0.6, -0.3])
        self.orienta(m, -su, w)

    def tenuta(self, m, polso, dove, w=1.0, gomito=(-0.7, 0.5, -0.8)):
        """Polso e direzione liberi: (T, 3) nel mondo."""
        w = np.broadcast_to(np.asarray(w, float), (m.T,))
        mira_braccio(m, "R", polso, w, gomito=list(gomito))
        self.orienta(m, dove, w)


def punta_mano(m, lato, dove, w=1.0, palmo=0.0):
    """Mano libera: verso delle dita nel mondo; palmo: gradi attorno a quell'asse."""
    f = m.D[f"forearm.{lato}"]
    d = m.c.dir(f"hand.{lato}")
    dove = np.broadcast_to(unita(np.asarray(dove, float)), (m.T, 3))
    D = allinea(f @ d, dove) @ f
    from scipy.spatial.transform import Rotation as Rot

    g = np.radians(np.broadcast_to(np.asarray(palmo, float), (m.T,)))
    tocca(m, f"hand.{lato}", Rot.from_rotvec(dove * g[:, None]).as_matrix() @ D, w)


def braccio_sinistro(m, chiavi_, w=None, gomito=(0.8, 0.35, -0.7)):
    """Polso sinistro: punti (secondi, sinistra, avanti, su) dalla spalla, che segue il busto."""
    p = m.pos("upper_arm.L") + curva(m.T, *chiavi_)
    mira_braccio(m, "L", p, np.ones(m.T) if w is None else w, gomito=list(gomito))


def respira(m, n, forza=1.0, fase=0.0):
    f = onda(m.T, n, fase)
    m.aggiungi("chest", X, -1.7 * forza * f, dietro=("neck",))
    for lato, s in LATI:
        m.aggiungi(f"shoulder.{lato}", Y, -s * 2.2 * forza * onda(m.T, n, fase - 0.05))
    m.bacino[:, 2] += 0.004 * forza * f


def voce(m, gradi):
    """Il mento si muove sotto la barba: baffi fermi, barba che scende."""
    m.mento = np.broadcast_to(np.asarray(gradi, float), (m.T,))


def sillabe(m, tratti, seme=0.0):
    """Parlato: gruppi di sillabe irregolari dentro i tratti (dal, al)."""
    t = m.t
    s = np.zeros(m.T)
    for a, b in tratti:
        w = chiavi(m.T, (-0.01, 0), (a, 0), (a + 0.12, 1), (b - 0.18, 1), (b, 0), (m.T / FPS + 0.01, 0))
        f = np.sin(2 * np.pi * 3.3 * t + seme) * 0.5 + np.sin(2 * np.pi * 5.1 * t + 1.7 * seme) * 0.35 + np.sin(2 * np.pi * 1.3 * t + seme) * 0.3
        s += w * (0.45 + 0.75 * f).clip(0)
    return s


def in_piedi(m, giu=0.02):
    corpo(m, giu=giu / m.c.alt)
    m.aggiungi("neck", X, 5)
    m.aggiungi("head", X, 2)


def sinistro_fermo(m, w=1.0):
    """Braccio libero in riposo: appena piegato, stacca dal pelo del fianco."""
    m.aggiungi("upper_arm.L", Y, -4 * np.asarray(w, float))
    m.aggiungi("forearm.L", X, -10 * np.asarray(w, float))
    dita(m, 10, "L")


def chiudi(m, ciclo, vento=0.0, liscia=1.2, siede=False):
    c = m.c
    if not m.v:
        for lato, _ in LATI:
            m.piedi[lato][:, 2] += (-altezze(m, lato, m.piedi[lato]).min(1)).clip(0)
    gambe(m, 24 if siede else GINOCCHIA, ciclo=ciclo)
    m.liscia(liscia, ciclo=ciclo)
    if ciclo and m.v:
        punte_a_terra(m)
    # barba e capelli sono un blocco solo con il petto: in alto seguono la testa, in basso il busto e il peso
    testa, petto, schiena = m.D["head"], m.D["chest"], m.D["spine"]
    rel = np.swapaxes(petto, 1, 2) @ testa
    m.guida = {}
    mento = getattr(m, "mento", np.zeros(m.T))
    for pre, segue in (("beard", (0.80, 0.45, 0.18, 0.04, 0, 0)), ("hair", (0.70, 0.30, 0.08, 0, 0, 0))):
        for k, w in enumerate(segue):
            g = petto @ frazione(rel, w) if k < 4 else frazione(schiena, 0.75 if k == 4 else 0.45)
            if pre == "beard" and k < 3:
                g = g @ rot(X, mento * (1.0, 0.5, 0.2)[k])
            m.guida[f"{pre}_{k + 1:02d}"] = g
    voci = {}
    for k in range(6):
        voci[f"beard_{k + 1:02d}"] = dict(hz=(4.2, 3.4, 2.8, 2.4, 1.9, 1.6)[k], smorza=0.34, eredita=0.45, limite=(4, 5, 6, 8, 14, 22)[k])
        voci[f"hair_{k + 1:02d}"] = dict(hz=(4.0, 3.2, 2.7, 2.3, 1.8, 1.5)[k], smorza=0.34, eredita=0.45, limite=(3, 4, 5, 7, 14, 22)[k])
    for lato, _ in LATI:
        voci[f"herb.{lato}"] = dict(hz=2.3, smorza=0.22, eredita=0.4, limite=16)
    r = {"thigh.L": 0.12, "thigh.R": 0.12} if siede else {}
    molle(m, {n: v for n, v in voci.items() if n in c.nomi}, capsule_corpo(m, r), ciclo, vento=vento)
    if ciclo:
        anello(m)
    return m, ciclo


def selvatico(c, S, clava):
    r = {}

    # attesa, 10 s: peso sulla clava, guarda il bosco a sinistra e a destra, si liscia la barba
    m = base(c, 10.0, True)
    T = m.T
    q = np.tanh(1.8 * onda(T, 1, 0.08)) / np.tanh(1.8)
    corpo(m, lato=(-0.030 + 0.022 * q) / c.alt, avanti=0.012 / c.alt)
    in_piedi(m)
    busto(m, piega=3 + 1.2 * onda(T, 1, 0.3), inclina=-2.2 + 2.0 * q, gira=3 * onda(T, 1, -0.05))
    testa_ferma(m, 0.75)
    respira(m, 3, 1.2)
    g = chiavi(T, (0, 0), (0.8, 0), (2.0, 24), (3.9, 26), (5.1, 4), (6.9, 2), (7.9, -20), (9.0, -21), (10, 0))
    m.aggiungi("neck", Z, 0.4 * g)
    m.aggiungi("head", Z, 0.6 * g)
    liscia_ = chiavi(T, (0, 0), (4.0, 0), (4.9, 1), (6.6, 1), (7.5, 0), (10, 0))
    m.aggiungi("head", X, 7 * liscia_ - 3 * chiavi(T, (0, 0), (2.0, 0), (2.6, 1), (3.6, 1), (4.2, 0), (10, 0)))
    m.aggiungi("head", Y, -3 * chiavi(T, (0, 0), (2.2, 1), (3.8, 1), (5, 0), (10, 0)))
    sinistro_fermo(m)
    z = chiavi(T, (0, -0.20), (4.7, -0.20), (6.5, -0.50), (7.4, -0.55), (10, -0.20))
    p = m.pos("upper_arm.L") + mondo([[-0.22, 0.47, v] for v in z])
    mira_braccio(m, "L", p, liscia_, gomito=[0.9, 0.2, -0.5])
    punta_mano(m, "L", mondo([-0.85, -0.05, 0.25]), liscia_, 20)
    dita(m, 26 * liscia_, "L")
    clava.piantata(m)
    r["Idle"] = chiudi(m, True)

    # studia chi ha davanti: testa bassa, peso sul bastone, mano aperta
    m = base(c, 6.0, True)
    T = m.T
    f = onda(T, 2)
    corpo(m, avanti=(0.060 + 0.008 * onda(T, 1)) / c.alt, giu=0.02 / c.alt, lato=(-0.045 + 0.01 * onda(T, 1, 0.2)) / c.alt)
    in_piedi(m)
    busto(m, piega=13 + 1.2 * f, inclina=-3.5 + 1.2 * onda(T, 1, 0.1), gira=5)
    testa_ferma(m, 0.6)
    respira(m, 2, 1.0)
    m.aggiungi("neck", X, 7)
    m.aggiungi("head", X, 3 + 1.5 * onda(T, 1, 0.4))
    m.aggiungi("head", Y, chiavi(T, (0, 5), (1.4, 6), (2.3, -6), (4.4, -7), (5.3, 4), (6, 5)))
    m.aggiungi("head", Z, chiavi(T, (0, -3), (1.6, -4), (2.5, 3), (4.4, 4), (5.5, -2.5), (6, -3)))
    braccio_sinistro(m, [(0, 0.12, 0.20, -0.42), (1.5, 0.13, 0.215, -0.41), (3, 0.13, 0.19, -0.43), (4.6, 0.115, 0.205, -0.42), (6, 0.12, 0.20, -0.42)])
    punta_mano(m, "L", mondo([0.05, 0.95, -0.12]), 0.9, -35)
    dita(m, 6 + 8 * onda(T, 2, 0.3).clip(0) ** 2, "L")
    clava.piantata(m)
    r["Study"] = chiudi(m, True)

    # si china e annusa: capelli, colletto, mani; poi si raddrizza con un verdetto
    m = base(c, 5.0)
    T = m.T
    q = chiavi(T, (0, 0), (0.25, -0.06), (1.25, 1), (3.3, 1.02), (3.6, 0.95), (4.6, 0), (5, 0))
    fiuta = sum(np.exp(-(((m.t - a) / 0.085) ** 2)) for a in (1.42, 1.72, 2.34, 2.62, 3.12))
    corpo(m, avanti=0.17 * q / c.alt, giu=(0.02 + 0.07 * q) / c.alt, lato=-0.03 / c.alt)
    in_piedi(m, 0)
    busto(m, piega=3 + 33 * q - 1.6 * fiuta, inclina=-2 * q, gira=5 * chiavi(T, (0, 0), (1.2, 1), (2.0, 1), (2.3, -0.8), (3.2, -0.8), (4.3, 0), (5, 0)), quote=(0.40, 0.28, 0.32))
    testa_ferma(m, 0.62)
    m.aggiungi("neck", X, 6 * q)
    m.aggiungi("head", X, -5 * fiuta + 9 * chiavi(T, (0, 0), (2.0, 0), (2.35, 1), (3.2, 1.2), (3.7, 0), (5, 0)) - 6 * chiavi(T, (0, 0), (3.7, 0), (4.3, 1), (5, 0)))
    m.aggiungi("head", Z, chiavi(T, (0, 0), (0.9, 0), (1.3, 13), (1.95, 14), (2.35, -12), (3.2, -13), (3.8, 0), (5, 0)))
    m.aggiungi("head", Y, chiavi(T, (0, 0), (1.3, 9), (1.95, 9), (2.35, -9), (3.2, -9), (3.8, 0), (5, 0)))
    piede(m, "L", [(0, 0, 0, 0), (0.45, 0, 0, 0), (0.75, 0.005, 0.045, 0.03), (1.05, 0.005, 0.085, 0), (3.55, 0.005, 0.085, 0), (3.85, 0, 0.04, 0.025), (4.2, 0, 0, 0), (5, 0, 0, 0)],
          punta=chiavi(T, (0, 0), (0.45, 0), (0.62, 10), (0.98, -7), (1.1, 0), (3.5, 0), (3.75, -6), (4.1, 5), (4.25, 0), (5, 0)))
    sinistro_fermo(m)
    m.aggiungi("upper_arm.L", X, 14 * q)
    m.aggiungi("forearm.L", X, -16 * q)
    clava.piantata(m)
    r["Sniff"] = chiudi(m, False)

    # parla, 8 s: la mano sinistra fa i gesti, la clava resta piantata
    m = base(c, 8.0, True)
    T = m.T
    frasi = ((0.25, 1.9), (2.5, 4.3), (4.95, 7.0))
    s = sillabe(m, frasi, 0.6)
    corpo(m, lato=(-0.02 + 0.018 * onda(T, 1, 0.1)) / c.alt, avanti=0.02 / c.alt)
    in_piedi(m)
    a = chiavi(T, (0, 0), (0.15, 0), (0.7, 1), (1.7, 1), (2.3, 0), (8, 0))
    b = chiavi(T, (0, 0), (2.3, 0), (2.95, 1), (4.0, 1), (4.7, 0), (8, 0))
    d = chiavi(T, (0, 0), (4.8, 0), (5.45, 1), (6.7, 1), (7.5, 0), (8, 0))
    batte = sum(np.exp(-(((m.t - x) / 0.13) ** 2)) for x in (1.05, 1.5, 3.3, 3.75, 5.8, 6.25))
    busto(m, piega=5 + 2 * a + 4 * d + 1.4 * batte, gira=-5 * a + 7 * b - 2 * d, inclina=-2 + 2 * b)
    testa_ferma(m, 0.6)
    respira(m, 2, 0.8, 0.1)
    m.aggiungi("head", X, 4 * batte - 5 * b + 3 * d)
    m.aggiungi("head", Z, 7 * a - 10 * b + 3 * d)
    m.aggiungi("head", Y, 4 * a - 5 * b)
    voce(m, 3.6 * s)
    rip = (0.17, 0.10, -0.55)
    braccio_sinistro(m, [(0, *rip), (0.7, 0.10, 0.37, -0.26), (1.05, 0.10, 0.39, -0.31), (1.27, 0.10, 0.38, -0.27), (1.5, 0.11, 0.40, -0.32), (1.75, 0.11, 0.37, -0.29), (2.35, 0.17, 0.18, -0.48),
                         (2.95, 0.36, 0.24, -0.17), (3.3, 0.38, 0.24, -0.21), (3.52, 0.37, 0.25, -0.17), (3.75, 0.39, 0.25, -0.22), (4.05, 0.36, 0.24, -0.24), (4.75, 0.18, 0.15, -0.50),
                         (5.45, -0.12, 0.38, -0.27), (6.7, -0.11, 0.39, -0.28), (7.45, 0.12, 0.17, -0.50), (8, *rip)])
    punta_mano(m, "L", curva(T, (0, 0.05, 0.3, -1), (0.7, -0.15, 1, 0.05), (1.7, -0.1, 1, -0.05), (2.4, 0.3, 0.7, -0.6), (2.95, 0.7, 0.6, 0.25), (4.05, 0.7, 0.6, 0.1), (4.8, 0.1, 0.5, -0.8), (5.45, -0.9, 0.2, 0.2), (6.7, -0.9, 0.2, 0.15), (7.5, 0, 0.4, -0.9), (8, 0.05, 0.3, -1)),
               0.9, chiavi(T, (0, 0), (0.7, -45), (1.7, -45), (2.95, -60), (4.05, -60), (4.8, 0), (8, 0)))
    dita(m, 12 - 6 * a - 8 * b + 26 * d, "L")
    clava.piantata(m)
    r["Talk"] = chiudi(m, True)

    # insegna: si piega e indica la traccia a terra, poi l'acqua lontana, poi un colpo sordo di clava ("Go on. Try the deer.")
    m = base(c, 8.0)
    T = m.T
    low = chiavi(T, (0, 0), (0.2, -0.05), (1.1, 1), (2.7, 1), (3.5, 0), (8, 0))
    far = chiavi(T, (0, 0), (2.9, 0), (3.9, 1), (5.3, 1), (6.1, 0), (8, 0))
    alza = chiavi(T, (0, 0), (5.7, 0), (6.18, 1), (6.27, 1), (6.42, 0), (8, 0))
    urto = 6.42
    colpo = scossa(T, urto, 1.0, 5.0, 6.0)
    corpo(m, avanti=(0.09 * low + 0.02 * far) / c.alt, giu=(0.02 + 0.16 * low - 0.01 * alza + 0.010 * colpo) / c.alt, lato=(-0.02 - 0.02 * low) / c.alt)
    in_piedi(m, 0)
    busto(m, piega=3 + 31 * low - 3 * far - 4 * alza + 5 * chiavi(T, (0, 0), (6.3, 0), (6.45, 1), (7.2, 0), (8, 0)), gira=10 * low + 16 * far, inclina=2 * low, quote=(0.34, 0.31, 0.35))
    testa_ferma(m, 0.55)
    m.aggiungi("head", X, 13 * low - 5 * far + 4 * scossa(T, urto + 0.02, 1, 4, 6))
    sguardo_ = chiavi(T, (0, 0), (1.5, 0), (1.9, -20), (2.4, -20), (2.8, 0), (3.6, 14), (4.4, 15), (4.8, -22), (5.4, -22), (5.9, 0), (8, 0))
    m.aggiungi("neck", Z, 0.35 * sguardo_)
    m.aggiungi("head", Z, 0.65 * sguardo_)
    voce(m, 3.4 * sillabe(m, ((0.5, 1.6), (2.0, 2.9), (3.3, 5.1), (6.7, 7.5)), 2.2))
    braccio_sinistro(m, [(0, *rip), (0.4, 0.18, 0.12, -0.50), (1.15, 0.09, 0.46, -0.44), (1.7, 0.07, 0.47, -0.45), (2.1, 0.13, 0.46, -0.44), (2.6, 0.09, 0.47, -0.44), (3.2, 0.24, 0.32, -0.22), (3.95, 0.33, 0.49, 0.04),
                         (4.6, 0.36, 0.47, 0.05), (5.3, 0.33, 0.48, 0.04), (6.1, 0.20, 0.16, -0.48), (6.8, *rip), (8, *rip)], gomito=(0.9, 0.2, -0.5))
    punta_mano(m, "L", curva(T, (0, 0.05, 0.3, -1), (1.15, 0, 0.55, -0.85), (2.6, 0, 0.55, -0.85), (3.95, 0.5, 0.85, 0.08), (5.3, 0.5, 0.85, 0.08), (6.2, 0.1, 0.4, -0.9), (8, 0.05, 0.3, -1)), 0.95)
    dita(m, 12 - 4 * (low.clip(0) + far), "L")
    su = mondo([*PUNTA, 0]) + np.stack([0 * alza, -0.03 * alza, 0.24 * alza], 1)
    clava.piantata(m, su)
    r["Teach"] = chiudi(m, False, liscia=1.0)

    # clava piantata -> spalla, e ritorno
    def passaggio(sale):
        m = base(c, 1.7)
        T = m.T
        k = chiavi(T, (0, 0), (0.10, 0), (1.30, 1), (1.7, 1))
        if not sale:
            k = k[::-1]
        slancio = chiavi(T, (0, 0), (0.30, -0.6), (0.75, 1), (1.25, 0.1), (1.7, 0)) if sale else chiavi(T, (0, 0), (0.45, 0.6), (0.95, 1), (1.42, -0.7), (1.7, 0))
        corpo(m, lato=(-0.02 * (1 - k) + 0.030 * k) / c.alt, giu=(0.02 + 0.018 * slancio) / c.alt)
        in_piedi(m, 0)
        busto(m, piega=3 + 3 * slancio - 2 * k, inclina=-1.5 * (1 - k) + 4.5 * k, gira=-9 * slancio)
        testa_ferma(m, 0.8)
        sinistro_fermo(m)
        m.aggiungi("upper_arm.L", X, -9 * slancio)
        a_terra = mondo([*PUNTA, 0]) + unita(mondo(MANICO)) * clava.lunga
        sp = m.pos("upper_arm.R")
        u = chiavi(T, (0, 0), (0.12, 0), (1.45, 1), (1.7, 1)) if sale else chiavi(T, (0, 1), (0.10, 1), (1.50, 0), (1.7, 0))
        nodi = np.array([0, 0.22, 0.48, 0.74, 1.0])
        from scipy.interpolate import PchipInterpolator as Pc

        # la clava gira di lato, mai verso chi gli sta davanti
        rel = np.array([[0, 0, 0], [-0.28, 0.26, -0.42], [-0.29, 0.31, -0.18], [-0.17, 0.30, -0.04], SPALLA])
        quota = Pc(nodi, rel, axis=0)(u)
        w0 = (1 - u / 0.22).clip(0, 1)[:, None]
        w0 = w0 * w0 * (3 - 2 * w0)
        polso = (sp + mondo(quota)) * (1 - w0) + a_terra * w0
        dove = Pc(nodi, unita(np.array([-MANICO, [-0.62, 0.42, -0.66], [-0.86, 0.42, 0.28], [-0.45, 0.20, 0.87], SPALLA_DIR])), axis=0)(u)
        clava.tenuta(m, polso, mondo(dove))
        return chiudi(m, False, liscia=1.4)

    r["ClubUp"] = passaggio(True)
    r["ClubDown"] = passaggio(False)

    def in_spalla(m, molla=0.0):
        sp = m.pos("upper_arm.R")
        Cp = frazione(m.D["chest"], 0.8)
        su = np.stack([np.zeros(m.T), np.zeros(m.T), np.broadcast_to(molla, (m.T,))], 1)
        clava.tenuta(m, sp + (Cp @ mondo(SPALLA)) + 0.4 * su, (Cp @ unita(mondo(SPALLA_DIR))) + 2.0 * su)

    # passo da montanaro, clava in spalla: lungo e piatto, il corpo pende dall'altra parte
    car = dict(ritmo=0.80, passo=0.98, suola=0.75, falcata=0.0, alza=0.85, rimbalzo=1.0, basso=0.010, largo=0.004, dondola=3.4, braccia=0.75, posa={"upper_arm": (2, 5, 0), "forearm": (14, 0, 4)})
    m = cammina(c, S, car, "Walk_Loop", tronco=0.8, curva=5)
    busto(m, inclina=4.0)
    m.aggiungi("neck", X, 4)
    m.aggiungi("head", X, 1.6 * onda(m.T, 2, 0.10))
    m.aggiungi("head", Y, -3)
    dita(m, 14, "L")
    in_spalla(m, 0.010 * onda(m.T, 2, 0.22))
    r["Walk"] = chiudi(m, True, vento=0.3)

    # attesa con la clava in spalla: breve, tra un passo e l'altro
    m = base(c, 5.0, True)
    corpo(m, lato=(0.030 + 0.012 * onda(m.T, 1)) / c.alt)
    in_piedi(m)
    busto(m, piega=1, inclina=4.5 + 1.0 * onda(m.T, 1), gira=2 * onda(m.T, 1, 0.2))
    testa_ferma(m, 0.8)
    respira(m, 2, 1.1)
    m.aggiungi("head", Z, 9 * onda(m.T, 1, -0.1))
    sinistro_fermo(m)
    in_spalla(m, 0.004 * onda(m.T, 2, -0.08))
    r["CarryIdle"] = chiudi(m, True)

    # spavento: colpo a terra (le foglie cadono), poi si allarga e urla. Non tocca nessuno.
    m = base(c, 5.6)
    T = m.T
    urto = 1.02
    su = chiavi(T, (0, 0), (0.12, 0.05), (0.70, 1), (0.77, 1), (urto, 0), (5.6, 0))
    giu = chiavi(T, (0, 0), (0.77, 0), (urto + 0.02, 1), (1.28, 0.9), (1.75, 0), (5.6, 0))
    urla = chiavi(T, (0, 0), (1.35, 0), (1.95, 1), (3.35, 1), (4.3, 0), (5.6, 0))
    fiato = chiavi(T, (0, 0), (1.05, 0), (1.50, 1), (1.80, 0), (5.6, 0))
    trema = np.sin(2 * np.pi * 8.5 * m.t) * 0.6 + np.sin(2 * np.pi * 11.3 * m.t + 1) * 0.4
    colpo = scossa(T, urto, 1.0, 5.0, 6.0)
    corpo(m, avanti=(-0.03 * su + 0.07 * giu - 0.03 * fiato + 0.06 * urla) / c.alt, giu=(0.02 - 0.02 * su + 0.15 * giu + 0.012 * colpo + 0.055 * urla) / c.alt, lato=(-0.02 + 0.02 * urla) / c.alt)
    in_piedi(m, 0)
    busto(m, piega=3 - 15 * su + 30 * giu - 13 * fiato + 14 * urla + 0.5 * trema * urla, gira=-9 * su + 5 * giu, inclina=-2 + 2 * urla, quote=(0.30, 0.32, 0.38))
    testa_ferma(m, 0.6)
    m.aggiungi("head", X, -4 * fiato - 11 * urla + 4 * scossa(T, urto + 0.02, 1, 4, 6) + 0.9 * trema * urla)
    m.aggiungi("neck", X, 9 * urla)
    m.aggiungi("head", Z, 5 * np.sin(2 * np.pi * 1.1 * (m.t - 1.9)) * urla)
    voce(m, 13 * urla + 1.2 * trema * urla + 4 * fiato)
    for lato, s in LATI:
        m.aggiungi(f"shoulder.{lato}", Y, -s * (10 * su + 9 * fiato + 11 * urla))
    piede(m, "L", [(0, 0, 0, 0), (1.45, 0, 0, 0), (1.68, 0.03, 0.05, 0.045), (1.90, 0.055, 0.095, 0), (4.25, 0.055, 0.095, 0), (4.55, 0.025, 0.045, 0.028), (4.95, 0, 0, 0), (5.6, 0, 0, 0)],
          punta=chiavi(T, (0, 0), (1.45, 0), (1.6, 9), (1.84, -8), (1.95, 0), (4.2, 0), (4.4, -6), (4.8, 6), (5.0, 0), (5.6, 0)))
    m.appoggi["L"] &= ~((m.t > 1.4) & (m.t < 1.95))
    for lato, s, q in (("L", 1, urla), ("R", -1, (su + urla).clip(0, 1))):  # prima si apre la spalla: il braccio non passa mai dal suo opposto
        m.aggiungi(f"upper_arm.{lato}", Y, -s * 85 * q)
    braccio_sinistro(m, [(0, *rip), (0.65, 0.34, 0.12, -0.30), (0.98, 0.22, 0.24, -0.46), (1.4, 0.24, 0.20, -0.40), (1.95, 0.55, 0.20, 0.10), (2.6, 0.56, 0.21, 0.13), (3.35, 0.55, 0.20, 0.10), (4.3, 0.24, 0.14, -0.46), (4.9, *rip), (5.6, *rip)],
                     gomito=(0.25, 0.75, -0.6))
    punta_mano(m, "L", curva(T, (0, 0.05, 0.3, -1), (0.98, 0.3, 0.5, -0.8), (1.95, 0.6, 0.4, 0.7), (3.35, 0.6, 0.4, 0.7), (4.4, 0.1, 0.4, -0.9), (5.6, 0.05, 0.3, -1)), 0.85, chiavi(T, (0, 0), (1.4, 0), (1.95, 40), (3.35, 40), (4.4, 0), (5.6, 0)))
    dita(m, 12 + 20 * giu - 14 * urla + 24 * urla * (0.5 + 0.5 * np.sin(2 * np.pi * 0.7 * m.t)) * 0.5, "L")
    # la clava: su, giù di piombo, poi alzata di lato mentre urla, e di nuovo piantata
    terra = mondo([*PUNTA, 0])
    p0 = terra + unita(mondo(MANICO)) * clava.lunga
    sp = m.pos("upper_arm.R")
    alto = sp + curva(T, (0, -0.24, 0.30, -0.35), (0.70, -0.20, 0.26, 0.20), (0.77, -0.20, 0.26, 0.20), (1.2, -0.3, 0.34, -0.3), (1.95, -0.42, 0.24, 0.14), (3.35, -0.42, 0.24, 0.14), (4.2, -0.30, 0.36, -0.26), (5.6, -0.24, 0.30, -0.35))
    w = chiavi(T, (0, 0), (0.12, 0), (0.55, 1), (0.77, 1), (urto, 0), (1.35, 0), (1.80, 1), (3.40, 1), (4.45, 0), (5.6, 0))
    polso = p0 * (1 - w[:, None]) + alto * w[:, None]
    polso = polso + np.stack([0 * urla, 0 * urla, 0.008 * trema * urla], 1)
    dove = curva(T, (0, *(-MANICO)), (0.12, *(-MANICO)), (0.45, -0.2, 0.75, -0.55), (0.72, -0.15, 0.25, 0.92), (0.77, -0.15, 0.25, 0.92), (0.91, -0.15, 0.98, 0.0), (urto, *(-MANICO)), (1.35, *(-MANICO)), (1.62, -0.55, 0.7, -0.35), (1.95, -0.55, 0.25, 0.85), (3.35, -0.55, 0.25, 0.85),
                 (3.9, -0.45, 0.8, 0.15), (4.45, *(-MANICO)), (5.6, *(-MANICO)))
    clava.tenuta(m, polso, dove, gomito=(-0.8, 0.2, -0.6))
    r["Scare"] = chiudi(m, False, liscia=0.9)

    # colpito: si fa grande, non barcolla
    m = base(c, 1.8)
    T = m.T
    k = chiavi(T, (0, 0), (0.09, 1), (0.30, 0.55), (0.62, 0.1), (1.8, 0))
    g = chiavi(T, (0, 0), (0.15, 0), (0.60, 1), (1.15, 1), (1.75, 0), (1.8, 0))
    corpo(m, avanti=(-0.03 * k + 0.02 * g) / c.alt, giu=(0.02 + 0.01 * k - 0.012 * g) / c.alt, lato=-0.02 / c.alt)
    in_piedi(m, 0)
    busto(m, piega=3 + 7 * k - 5 * g, gira=8 * k)
    testa_ferma(m, 0.7)
    for lato, s in LATI:
        m.aggiungi(f"shoulder.{lato}", Y, -s * (3 * k + 9 * g))
    m.aggiungi("head", X, 5 * k + 9 * g)
    sinistro_fermo(m)
    m.aggiungi("upper_arm.L", Y, -13 * g)
    dita(m, 40 * g, "L")
    clava.piantata(m)
    r["Hit"] = chiudi(m, False, liscia=0.8)

    # consegna: posa il peso della clava a terra davanti a sé, le due mani sul manico, e china la testa
    m = base(c, 5.0)
    T = m.T
    q = chiavi(T, (0, 0), (0.25, 0), (1.45, 1), (5, 1))
    e = chiavi(T, (0, 0), (1.6, 0), (2.7, 1), (5, 1))
    fi = np.sin(2 * np.pi * 0.28 * (m.t - 1.6)) * chiavi(T, (0, 0), (1.6, 0), (2.6, 1), (5, 1))
    corpo(m, avanti=0.03 * q / c.alt, giu=(0.02 + 0.03 * e - 0.004 * fi) / c.alt, lato=-0.02 * (1 - q) / c.alt)
    in_piedi(m, 0)
    busto(m, piega=3 + 5 * q + 9 * e - 1.4 * fi, inclina=-2 * (1 - q))
    testa_ferma(m, 0.5)
    m.aggiungi("neck", X, 9 * e)
    m.aggiungi("head", X, 12 * e)
    salto = np.sin(np.pi * chiavi(T, (0, 0), (0.30, 0), (1.30, 1), (5, 1)))
    a, b = mondo([*PUNTA, 0]), mondo([-0.02, 0.62, 0])
    k = chiavi(T, (0, 0), (0.30, 0), (1.30, 1), (5, 1))[:, None]
    punta = a * (1 - k) + b * k + np.stack([0 * salto, 0 * salto, 0.13 * salto], 1)
    man = unita(mondo(MANICO)) * (1 - k) + unita(mondo([-0.10, -0.18, 1.0])) * k
    clava.piantata(m, punta, man)
    sinistro_fermo(m, 1 - q)
    polso = m.pos("hand.R") + mondo([0.13, 0.03, 0.05])
    mira_braccio(m, "L", polso, chiavi(T, (0, 0), (0.7, 0), (1.6, 1), (5, 1)), gomito=[0.9, 0.2, -0.5])
    w = chiavi(T, (0, 0), (0.7, 0), (1.6, 1), (5, 1))
    punta_mano(m, "L", mondo([-0.75, 0.45, -0.35]), w)
    dita(m, 10 + 30 * w, "L")
    r["Yield"] = chiudi(m, False, liscia=1.4)

    # seduto, clava sulle ginocchia
    def siedi(m, q, alza=0.0):
        """q (T,): 0 in piedi, 1 seduto."""
        q = np.asarray(q, float)
        z = c.testa["hips"][2] - (SEDUTA + 0.15)
        corpo(m, giu=(0.02 + (z - 0.02) * q) / c.alt, avanti=(-0.17 * q) / c.alt)
        piega = 3 + 34 * np.sin(np.pi * q.clip(0, 1)) ** 1.2 + 9 * q
        busto(m, piega=piega, quote=(0.42, 0.28, 0.30))
        testa_ferma(m, 0.75)

    def in_grembo(m, w):
        """Avambraccio sulla coscia destra, clava di traverso, la sinistra sopra."""
        p = m.pos("hips") + mondo([-0.30, 0.42, 0.13])
        clava.tenuta(m, p, mondo([0.97, 0.10, 0.06]), w, gomito=(-0.9, 0.3, -0.3))
        ap = m.pos("hand.R") + m.D["hand.R"] @ clava.dir * 0.56 + mondo([0.07, -0.10, 0.09])
        mira_braccio(m, "L", ap, np.broadcast_to(np.asarray(w, float), (m.T,)), gomito=[0.9, 0.3, -0.4])
        punta_mano(m, "L", mondo([-0.35, 0.85, -0.25]), w)

    m = base(c, 8.0, True)
    T = m.T
    m.piedi["L"] += mondo([0.02, 0.17, 0])
    m.piedi["R"] += mondo([-0.02, 0.13, 0])
    siedi(m, np.ones(T))
    corpo(m, lato=0.006 * onda(T, 1) / c.alt)
    busto(m, piega=1.5 * onda(T, 1, 0.2), gira=3 * onda(T, 1), quote=(0, 0.5, 0.5))
    respira(m, 2, 1.1)
    m.bacino[:, 2] -= 0.004 * 1.1 * onda(T, 2)
    m.aggiungi("neck", X, 4)
    g = chiavi(T, (0, 0), (1.0, 0), (2.0, 17), (3.6, 18), (4.6, -4), (5.4, -4), (6.1, -13), (7.0, -13), (8, 0))
    m.aggiungi("neck", Z, 0.4 * g)
    m.aggiungi("head", Z, 0.6 * g)
    m.aggiungi("head", X, 6 * chiavi(T, (0, 0), (4.2, 0), (4.9, 1), (5.6, 1), (6.2, 0), (8, 0)))
    in_grembo(m, 1.0)
    dita(m, 34 + 10 * onda(T, 4, 0.3).clip(0) * chiavi(T, (0, 0), (4.3, 0), (4.8, 1), (5.8, 1), (6.3, 0), (8, 0)), "L")
    r["SitIdle"] = chiudi(m, True, siede=True)

    m = base(c, 3.0)
    T = m.T
    q = chiavi(T, (0, 1), (0.30, 1), (1.75, 0), (3, 0))
    # si china in avanti, spinge, si raddrizza; prima un piede e poi l'altro tornano sotto
    piede(m, "L", [(0, 0.02 / c.alt, 0.17 / c.alt, 0), (1.75, 0.02 / c.alt, 0.17 / c.alt, 0), (2.05, 0.01 / c.alt, 0.08 / c.alt, 0.03), (2.35, 0, 0, 0), (3, 0, 0, 0)])
    piede(m, "R", [(0, 0.02 / c.alt, 0.13 / c.alt, 0), (2.15, 0.02 / c.alt, 0.13 / c.alt, 0), (2.45, 0.01 / c.alt, 0.06 / c.alt, 0.025), (2.75, 0, 0, 0), (3, 0, 0, 0)])
    siedi(m, q)
    corpo(m, avanti=(0.13 * np.sin(np.pi * q.clip(0, 1)) + 0.10 * chiavi(T, (0, 0), (1.2, 0), (1.75, 1), (2.2, 0.5), (2.6, 0), (3, 0))) / c.alt, lato=-0.02 * (1 - q) / c.alt)
    m.aggiungi("neck", X, 5 - q)
    m.aggiungi("head", X, 2 * (1 - q))
    sinistro_fermo(m, 1 - q)
    in_grembo(m, chiavi(T, (0, 1), (0.35, 1), (1.2, 0), (3, 0)))
    sp = m.pos("upper_arm.R")
    w = chiavi(T, (0, 0), (0.35, 0), (1.05, 1), (3, 1))
    fine_ = mondo([*PUNTA, 0]) + unita(mondo(MANICO)) * clava.lunga
    k = chiavi(T, (0, 0), (1.0, 0), (1.9, 1), (3, 1))[:, None]
    polso = (sp + mondo([-0.16, 0.36, -0.30])) * (1 - k) + fine_ * k
    dove = curva(T, (0, 0.97, 0.10, 0.06), (0.35, 0.97, 0.10, 0.06), (0.8, 0.45, 0.9, 0.0), (1.25, -0.05, 0.9, -0.35), (1.9, *(-MANICO)), (3, *(-MANICO)))
    partenza = m.pos("hips") + mondo([-0.30, 0.42, 0.13])
    polso = partenza * (1 - w[:, None]) + polso * w[:, None]
    clava.tenuta(m, polso, dove, gomito=(-0.9, 0.3, -0.35))
    r["StandUp"] = chiudi(m, False, liscia=1.4, siede=True)
    return r


if __name__ == "__main__":
    pesi, wren, esce = sys.argv[1:4]
    solo = sys.argv[4].split(",") if len(sys.argv) > 4 else None
    corpo_ = corpo_da(pesi)
    corpo_.lato = np.load(pesi)["lato"]
    dati = {"ossa": np.array(corpo_.nomi)}
    for k_, (m_, ciclo_) in selvatico(corpo_, Sorgente(wren), Clava(corpo_, pesi)).items():
        if solo and k_ not in solo:
            continue
        dati[f"D_{k_}"] = np.stack([m_.D[n] for n in corpo_.nomi], 1).astype(np.float32)
        dati[f"B_{k_}"], dati[f"C_{k_}"], dati[f"V_{k_}"] = m_.bacino, ciclo_, m_.v
        print("RESULT", k_, round(m_.T / FPS, 2), controlla(m_, ciclo_), flush=True)
    np.savez_compressed(esce, **dati)
