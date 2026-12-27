"""Le clip di leprecauni e fate: per ogni carattere, il movimento catturato di Wren riadattato e i gesti propri.

`clip(corpo, sorgente, carattere)` restituisce {nome: (Moto, ciclo)}. Le scrive nel modello `blender/clip_scrivi.py`.
Leprecauni: Idle, Walk, Run, Attack, Hit, Yield, Talk, Bow, Point (e al banco Hammer, HammerDown, HammerUp, HammerBow). Fate (in volo): Idle, Walk, Run, Attack, Hit, Yield, Talk, Bow, Point, Dance.
"""
import sys

import numpy as np
from movimento import (
    FPS,
    Corpo,
    Moto,
    Sorgente,
    X,
    Y,
    Z,
    allinea,
    altezze,
    anello,
    capsule_corpo,
    controlla,
    frazione,
    gambe,
    marcia,
    molle,
    pianta,
    riadatta,
    rot,
    suola,
)

DEST, SIN = "R", "L"

# Carattere: come sta e come si muove ogni corpo. Gradi e fattori rispetto a Wren.
CARATTERI = {
    "leprecauno": dict(calzolaio=True, tipo="lep", curva=4, dondola=1.5, apre=9, passo=0.92, ritmo=1.18, alza=1.25, rimbalzo=1.3, largo=0.008, ginocchia=14),
    "leprecauno_panciuto": dict(tipo="lep", curva=-4, dondola=3.4, apre=17, passo=0.86, ritmo=1.16, alza=1.05, rimbalzo=0.9, largo=0.012, ginocchia=20, pancia=True),
    "leprecauno_fiera": dict(mancino=True, tipo="lep", curva=-3, dondola=2.2, apre=15, passo=1.15, ritmo=1.22, alza=1.45, rimbalzo=1.5, largo=0.006, ginocchia=16, pancia=True, spavaldo=True),
    "leprecauno_anziano": dict(tipo="lep", curva=10, dondola=1.7, apre=6, passo=0.70, ritmo=0.86, alza=0.62, rimbalzo=0.6, largo=0.006, ginocchia=16, trema=1.0, bastone=True),
    "leprecauno_cenciaio": dict(mancino=True, tipo="lep", curva=6, dondola=2.6, apre=10, passo=0.80, ritmo=0.94, alza=1.0, rimbalzo=1.0, largo=0.010, ginocchia=18, carico=True),
    "donna_muschio": dict(tipo="lep", curva=9, dondola=1.2, apre=5, passo=0.72, ritmo=1.05, alza=0.8, rimbalzo=0.7, largo=0.005, ginocchia=18, trema=0.4),
    "domovoj": dict(tipo="lep", curva=5, dondola=2.8, apre=15, passo=0.74, ritmo=0.90, alza=0.8, rimbalzo=0.8, largo=0.012, ginocchia=16),
    "klabautermann": dict(mancino=True, tipo="lep", curva=2, dondola=3.0, apre=13, passo=0.90, ritmo=1.02, alza=1.0, rimbalzo=0.9, largo=0.012, ginocchia=15),
    "fate": dict(tipo="fata", battito=10.0, ampio=1.0, grazia=1.0, peso=1.0),
    "fata_uomo": dict(tipo="fata", battito=9.0, ampio=0.95, grazia=0.8, peso=1.1),
    "fata_tonda": dict(tipo="fata", battito=12.0, ampio=1.15, grazia=1.1, peso=1.6),
    "fata_uomo_autunno": dict(mancino=True, tipo="fata", battito=7.5, ampio=1.1, grazia=0.8, peso=1.2),
    "fata_tonda_ninfea": dict(mancino=True, tipo="fata", battito=11.0, ampio=1.1, grazia=1.2, peso=1.4),
}  # fmt: skip


# --- curve ---
def onda(T, n, fase=0.0):
    """n giri interi nella durata: il ciclo si chiude da solo."""
    return np.sin(2 * np.pi * (np.arange(T) / T * n + fase))


def chiavi(T, *k):
    """Curva morbida per punti (secondi, valore): velocità continua, si ferma nei punti ripetuti (interpolazione monotona)."""
    from scipy.interpolate import PchipInterpolator

    t, v = np.array([a for a, _ in k], float), np.array([b for _, b in k], float)
    return PchipInterpolator(t, v, extrapolate=False)(np.clip(np.arange(T) / FPS, t[0], t[-1]))


def sguardo(m, passi, ciclo=True):
    """Occhi: scatti brevi tra punti fissi (secondi, gradi destra-sinistra, gradi su-giù). Seguono la testa per il resto."""
    T = m.T
    a, b = np.zeros(T), np.zeros(T)
    for i in range(T):
        s = [p for p in passi if p[0] <= i / FPS] or [passi[-1] if ciclo else passi[0]]
        a[i], b[i] = s[-1][1], s[-1][2]
    from scipy.ndimage import gaussian_filter1d

    md = "wrap" if ciclo else "nearest"
    a, b = gaussian_filter1d(a, 1.3, mode=md), gaussian_filter1d(b, 1.3, mode=md)
    for lato in "LR":
        n = f"eye.{lato}"
        if n in m.D:
            m.aggiungi_locale(n, Z, a)
            m.aggiungi_locale(n, X, b)


def respiro(m, n, forza=1.0):
    """Petto che si alza, spalle che seguono in ritardo."""
    r = onda(m.T, n)
    m.aggiungi("chest", X, -1.5 * forza * r, dietro=("neck",))
    for lato, s in (("L", 1), ("R", -1)):
        m.aggiungi(f"shoulder.{lato}", Y, -s * 1.8 * forza * onda(m.T, n, -0.06))
    m.bacino[:, 2] += 0.004 * forza * m.c.testa["head"][2] * onda(m.T, n, -0.03)


def dita(m, gradi, lati="LR"):
    for lato in lati:
        s = 1 if lato == "L" else -1
        m.aggiungi_locale(f"fingers.{lato}", asse_dita(m.c, lato), np.asarray(gradi, float) * s)


def asse_dita(c, lato):
    """Asse di chiusura della mano al riposo: le dita si piegano verso il corpo."""
    d = c.dir(f"fingers.{lato}")
    dentro = np.array([-1.0 if lato == "L" else 1.0, 0, 0])
    a = np.cross(d, dentro)
    return a / np.linalg.norm(a) * (1 if lato == "L" else -1)


def mira_braccio(m, lato, mano, w, gomito=None):
    """Porta il polso su `mano` (T, 3) nel mondo, con peso w (T,): due ossa, gomito verso `gomito`."""
    c = m.c
    a, b, p = c.testa[f"upper_arm.{lato}"], c.testa[f"forearm.{lato}"], c.testa[f"hand.{lato}"]
    L1, L2 = np.linalg.norm(b - a), np.linalg.norm(p - b)
    s = 1 if lato == "L" else -1
    g = np.array([s * 0.7, 0.45, -0.75]) if gomito is None else np.asarray(gomito, float)
    sp = m.pos(f"upper_arm.{lato}")
    d = mano - sp
    n = np.linalg.norm(d, axis=1, keepdims=True)
    n2 = n.clip(abs(L1 - L2) * 1.05, (L1 + L2) * 0.985)
    u = d / n
    g = g - (u @ g)[:, None] * u
    g = g / np.linalg.norm(g, axis=1, keepdims=True)
    k = (L1**2 - L2**2 + n2**2) / (2 * n2)
    h = np.sqrt((L1**2 - k**2).clip(0))
    go = sp + u * k + g * h
    fine = sp + u * n2
    for nome, da, aa in ((f"upper_arm.{lato}", sp, go), (f"forearm.{lato}", go, fine)):
        nuovo = allinea(m.D[nome] @ c.dir(nome), aa - da) @ m.D[nome]
        rel = nuovo @ np.swapaxes(m.D[nome], 1, 2)
        Q = frazione(rel, np.asarray(w, float)[:, None])
        for x in c.sotto(nome):
            m.D[x] = Q @ m.D[x]


def gesti_parola(m, car, ampio=1.0):
    """Tre gesti sopra il parlato catturato: porge, allarga le braccia, si avvicina e strofina le dita (oro, o polline).

    Le versioni con `mancino` gesticolano con l'altra mano e in un altro ordine, così due individui vicini non fanno mai la stessa cosa."""
    T, H, a = m.T, m.c.alt, ampio
    d, manc = T / FPS, bool(car.get("mancino"))
    gu, al = (SIN, DEST) if manc else (DEST, SIN)
    s = 1 if gu == "L" else -1
    t1, t2, t3 = (0.60 * d, 0.05 * d, 0.32 * d) if manc else (0.03 * d, 0.32 * d, 0.60 * d)

    def tratto(t0, dur, sale=0.42, scende=0.6):
        return chiavi(T, (-0.01, 0), (t0, 0), (t0 + sale, 1.0), (t0 + dur - scende, 1.0), (t0 + dur, 0), (d + 0.01, 0))

    def battuta(t0, *istanti):
        """Colpetti che scandiscono le parole: giù rapido, ritorno lento."""
        v = np.zeros(T)
        for x in istanti:
            u = m.t - t0 - x
            v += np.where((u > -0.12) & (u < 0.34), np.sin(np.pi * np.where(u < 0, (u + 0.12) / 0.12 * 0.5, 0.5 + u / 0.34 * 0.5)), 0) ** 2
        return v

    w1, w2, w3 = tratto(t1, 0.28 * d), tratto(t2, 0.26 * d, 0.36), tratto(t3, 0.33 * d, 0.5)
    b1, b3 = battuta(t1, 0.62, 1.05), battuta(t3, 0.7)
    # il corpo entra nel gesto prima della mano
    m.aggiungi("chest", Z, -s * 9 * a * np.roll(w1, -5) + s * 7 * a * np.roll(w3, -5), dietro=("neck",))
    m.aggiungi("chest", X, 5 * a * w1 - 5 * a * w2 + 9 * a * np.roll(w3, -4) + 2.5 * b1)
    m.aggiungi("head", X, 6 * b1 - 4 * w2 + 5 * b3 - 4 * w3)
    m.aggiungi("head", Y, s * (6 * w1 - 9 * w2 + 4 * w3) * a)
    m.aggiungi("neck", Z, s * 5 * w3 * a)
    if "canopy" in m.D:                                              # la tenda segue il cappello quando si china
        m.aggiungi("pole", X, 7 * (w1 + w3).clip(0, 1))
    for lato, q in (("L", 1), ("R", -1)):
        m.aggiungi(f"shoulder.{lato}", Y, -q * 7 * a * w2)
    sp = {k: m.pos(f"upper_arm.{k}") for k in "LR"}
    gira = 0.012 * H * np.stack([np.cos(2 * np.pi * 2.4 * m.t), 0 * m.t, np.sin(2 * np.pi * 2.4 * m.t)], 1)
    porge = sp[gu] + np.stack([s * 0.10 * H * np.ones(T), -0.215 * H * np.ones(T), -0.02 * H - 0.035 * H * b1], 1)
    oro = sp[gu] + np.stack([s * 0.075 * H * np.ones(T), -0.20 * H * np.ones(T), -0.02 * H - 0.02 * H * b3], 1) + gira * 0.5
    tot = (w1 + w3).clip(1e-6)[:, None]
    mira_braccio(m, gu, (porge * w1[:, None] + oro * w3[:, None]) / tot, (w1 + w3).clip(0, 1) * a, gomito=[s * 0.8, 0.3, -0.8])
    for lato, q in (("L", 1), ("R", -1)):
        mira_braccio(m, lato, sp[lato] + np.array([q * 0.17, -0.125, -0.03]) * H, w2 * 0.95 * a, gomito=[q * 0.5, 0.4, -0.9])
        m.aggiungi(f"hand.{lato}", Y, -q * 26 * a * np.roll(w2, 4))
    m.aggiungi(f"hand.{al}", X, -8 * w1)
    dita(m, 34 * w3 + 14 * w3 * np.sin(2 * np.pi * 2.4 * m.t) - 10 * w1 - 12 * w2, gu)
    dita(m, -12 * w2, al)


# --- parti molli ---
def voci_molle(c, car):
    """Rigidezza di ogni parte: i pezzi grandi e pesanti sono lenti, le punte leggere veloci."""
    v = {}
    for n in c.nomi:
        b = n.split(".")[0]
        if b == "pack":
            v[n] = dict(hz=2.6, smorza=0.38, eredita=0.35, limite=9, forza=0.8)
        elif b == "belly":
            v[n] = dict(hz=3.1, smorza=0.26, eredita=0.3, limite=13)
        elif b == "ear":
            v[n] = dict(hz=5.0, smorza=0.28, eredita=0.3, limite=16)
        elif b == "hair":
            v[n] = dict(hz=3.4, smorza=0.30, eredita=0.4, limite=22)
        elif b == "hat":
            v[n] = dict(hz=2.8, smorza=0.34, eredita=0.4, limite=9)
        elif b.startswith("moustache"):
            v[n] = dict(hz=4.2 if b.endswith("01") else 3.4, smorza=0.28, eredita=0.35, limite=13)
        elif b.startswith("beard"):
            k = int(b[-2:])
            v[n] = dict(hz=2.3 - 0.12 * k, smorza=0.36, eredita=0.45, limite=30, urto=0.02 * c.alt if k > 1 else 0)
        elif b.startswith("skirt"):
            v[n] = dict(hz=2.4, smorza=0.46, eredita=0.5, limite=48, urto=0.008 * c.alt)
        elif b.startswith("canopy"):
            v[n] = dict(hz=1.7, smorza=0.24, eredita=0.3, limite=11)
        elif b.startswith("coin"):
            v[n] = dict(hz=2.2, smorza=0.16, eredita=0.45, limite=42)
        elif b.startswith("rag"):
            v[n] = dict(hz=1.9, smorza=0.28, eredita=0.35, limite=45)
        elif b == "sack":
            v[n] = dict(hz=2.0, smorza=0.34, eredita=0.3, limite=8)
        elif b == "pole":
            v[n] = dict(hz=3.2, smorza=0.20, eredita=0.3, limite=6)
        elif b == "strawhat":
            v[n] = dict(hz=3.3, smorza=0.32, eredita=0.4, limite=6)
        elif b.startswith("bud"):
            v[n] = dict(hz=2.6, smorza=0.16, eredita=0.25, limite=26)
        elif b == "antler":
            v[n] = dict(hz=5.5, smorza=0.22, eredita=0.3, limite=4)
    return v


def rifinisci(m, car, ciclo, vento=0.0):
    c = m.c
    r = c.alt
    urti = capsule_corpo(m, {"thigh.L": c.r_coscia, "thigh.R": c.r_coscia, "shin.L": c.r_coscia * 0.72, "shin.R": c.r_coscia * 0.72, "chest": 0.10 * r, "spine": 0.10 * r} if car["tipo"] == "lep" else {"thigh.L": c.r_coscia, "thigh.R": c.r_coscia, "shin.L": c.r_coscia * 0.8, "shin.R": c.r_coscia * 0.8})
    molle(m, voci_molle(c, car), urti, ciclo, vento=vento * r)
    if ciclo:
        anello(m)
    return m


# --- al banco da calzolaio ---
# Misure in metri nello spazio del modello (fronte = -Y): le stesse di `tools/blender/cobbler_kit.py` e `cobbler_bench.gd`.
BATTE = np.array([-0.012, -0.285, 0.412])                            # dove cade la bocca del martello: la suola della scarpa sulla forma
POSATO = np.array([-0.165, -0.285, 0.325])                           # dove la bocca tocca il piano quando lo posa
TESTA = np.array([0.0, -0.115, -0.030])                              # centro della bocca rispetto all'impugnatura
PRESA = 28.0                                                         # inclinazione del manico nel pugno, gradi
BATTUTA = 34                                                         # quadri tra due colpi: pari, perché Godot importa a 30 al secondo


def impugnatura(c):
    """Punto della mano destra al riposo in cui passa il manico."""
    a, b = c.testa["hand.R"], c.testa["fingers.R"]
    return a + 0.90 * (b - a) + np.array([0.020, 0.0, 0.0])


def tieni_martello(m, bocca, alza, gira, w=None):
    """La mano destra porta il martello: `bocca` (T, 3) è il punto che batte, `alza` e `gira` i gradi del manico. Il braccio segue."""
    c, T = m.c, m.T
    w = np.ones(T) if w is None else np.asarray(w, float)
    R = rot(Z, np.broadcast_to(gira, T)) @ rot(X, -np.broadcast_to(alza, T))
    mano = R @ rot(X, -PRESA)
    pugno = bocca - R @ TESTA
    polso = pugno - mano @ (impugnatura(c) - c.testa["hand.R"])
    chiusa = np.swapaxes(m.D["hand.R"], 1, 2) @ m.D["fingers.R"]
    mira_braccio(m, DEST, polso, w, gomito=[-0.75, 0.55, -0.25])
    m.D["hand.R"] = frazione(mano @ np.swapaxes(m.D["hand.R"], 1, 2), w[:, None]) @ m.D["hand.R"]
    m.D["fingers.R"] = m.D["hand.R"] @ chiusa


def tieni_scarpa(m, punto, w=None, cede=0.0):
    """La mano sinistra tiene ferma la scarpa di piatto: `punto` (T, 3) è il centro del palmo."""
    c, T = m.c, m.T
    w = np.ones(T) if w is None else np.asarray(w, float)
    mano = rot(Z, np.full(T, -30.0)) @ rot(X, -58.0 + cede * np.ones(T)) @ rot(Z, np.full(T, 38.0))
    a, b = c.testa["hand.L"], c.testa["fingers.L"]
    polso = punto - mano @ (b - a)
    chiusa = np.swapaxes(m.D["hand.L"], 1, 2) @ m.D["fingers.L"]
    mira_braccio(m, SIN, polso, w, gomito=[0.8, 0.5, -0.3])
    m.D["hand.L"] = frazione(mano @ np.swapaxes(m.D["hand.L"], 1, 2), w[:, None]) @ m.D["hand.L"]
    m.D["fingers.L"] = m.D["hand.L"] @ chiusa


def chino(m, w):
    """Busto sul lavoro: si piega dalle anche, la testa guarda la suola."""
    m.aggiungi("hips", X, 5 * w)
    m.aggiungi("spine", X, 5 * w)
    m.aggiungi("chest", X, 8 * w)
    m.aggiungi("neck", X, 5 * w)
    m.aggiungi("head", X, 9 * w)
    m.bacino[:, 1] += 0.012 * m.c.alt * w


def banco(c, S, car):
    """Hammer (ciclo di otto battute: sei colpi, poi controlla la suola), HammerDown (posa il martello), HammerUp (lo riprende) e HammerBow (saluto breve)."""
    r, H = {"HammerBow": inchino(c, S, car, 11, 0.55)}, c.alt          # davanti alla scarpa l'inchino pieno ci finirebbe dentro
    SCARPA = BATTE + np.array([0.058, 0.030, -0.012])
    # --- sei colpi mai uguali, due battute per guardare il lavoro
    T = BATTUTA * 8
    m = fermo(c, S, car, T)
    respiro(m, 2, 0.8)
    d = T / FPS
    b = BATTUTA / FPS
    forza = [0.78, 1.0, 0.70, 0.95, 0.74, 1.12]                      # quanto carica prima di ogni colpo; l'ultimo prima della pausa è il più forte
    alza, su, urto = np.zeros(T), np.zeros(T), np.zeros(T)
    for i in range(T):
        k, u = divmod(i, BATTUTA)
        u /= BATTUTA
        if k >= 5:
            continue
        f = forza[k + 1]
        # rimbalzo, salita che rallenta in cima, caduta che accelera fino al contatto
        sale = np.sin(np.pi / 2 * min(u / 0.60, 1)) ** 1.15 if u < 0.68 else 1 - ((u - 0.68) / 0.32) ** 2.1
        polso = np.sin(np.pi / 2 * min(u / 0.70, 1)) ** 1.5 if u < 0.76 else 1 - ((u - 0.76) / 0.24) ** 1.7       # il polso è in ritardo sul gomito: frusta
        su[i], alza[i] = f * sale, f * polso
    p0, p1 = 5 * BATTUTA, T
    n = p1 - p0
    x = np.arange(n) / FPS
    from scipy.interpolate import PchipInterpolator as Pc

    fine = n / FPS
    c1 = Pc([0, 0.18, 0.48, 1.05, fine - 0.30, fine - 0.19, fine - 0.09, fine], [0, 0.42, 0.62, 0.62, 0.86, 0.84, 0.50, 0.0])
    su[p0:], alza[p0:] = c1(x) * forza[0] / 0.86, Pc([0, 0.22, 0.5, 1.05, fine - 0.26, fine - 0.15, fine - 0.07, fine], [0, 0.3, 0.75, 0.7, 0.85, 0.86, 0.5, 0.0])(x) * forza[0] / 0.86
    for k in range(6):                                               # il contraccolpo sale dal banco: busto e testa molleggiano dopo il contatto
        t = np.arange(T) / FPS - k * b
        t = np.where(t < 0, t + d, t)
        urto += (0.75 + 0.35 * forza[k]) * np.exp(-t / 0.085) * np.sin(2 * np.pi * 5.0 * t) * (t < 0.5)
    pausa = chiavi(T, (0, 0), (5 * b + 0.10, 0), (5 * b + 0.55, 1), (5 * b + 1.02, 1), (d - 0.12, 0), (d, 0))
    alto = chiavi(T, (0, 0), (5 * b + 0.92, 0), (5 * b + 1.12, 1), (d - 0.26, 0.85), (d - 0.02, 0), (d, 0))                     # occhiata a chi gli sta davanti
    chino(m, 0.95 + 0.12 * pausa - 0.35 * alto)
    m.aggiungi("chest", Z, 7 - 5 * su * (1 - pausa) + 4 * pausa, dietro=("neck",))                                             # la spalla destra carica e scende con il colpo
    m.aggiungi("chest", X, -3.6 * su * (1 - pausa) + 2.2 * urto)
    m.aggiungi("shoulder.R", Y, 7 * su)
    m.aggiungi("head", X, 2.6 * urto + 3 * pausa - 14 * alto)
    m.aggiungi("neck", X, -4 * alto)
    m.aggiungi("head", Y, 7 * pausa - 5 * alto + 1.5 * onda(T, 2, 0.15))
    m.aggiungi("head", Z, 5 + 8 * pausa * (1 - alto) - 6 * alto)
    m.bacino[:, 2] -= 0.0035 * H * urto.clip(0)
    sposta_peso(m, chiavi(T, (0, -0.45), (5 * b, -0.35), (5 * b + 0.6, 0.55), (d - 0.45, 0.4), (d, -0.45)))
    gambe(m, car["ginocchia"] * 0.6)
    dita(m, 84, DEST)
    dita(m, 16 + 10 * pausa * np.sin(2 * np.pi * 2.0 * m.t), SIN)
    m.liscia(0.9)
    tieni_martello(m, BATTE + np.stack([-0.070 * su - 0.020 * pausa, -0.016 * su, 0.150 * su - 0.035 * pausa], 1), 60 * alza, 32 - 14 * su)
    carezza = np.stack([-0.030 * pausa, 0.028 * pausa * np.cos(2 * np.pi * (m.t - 5 * b) / 0.62), 0.016 * pausa], 1)          # nella pausa il palmo passa sulla suola
    tieni_scarpa(m, SCARPA + carezza + np.stack([0 * su, 0 * su, -0.0025 * urto.clip(0)], 1), cede=10 * pausa)
    sguardo(m, [(0, -2, -7), (5 * b + 0.35, 2, -9), (5 * b + 0.92, 0, 7), (d - 0.34, -2, -7)])
    r["Hammer"] = (rifinisci(m, car, True), True)

    # --- posa e riprende: stessa strada, tempi diversi
    for nome, T in (("HammerDown", 72), ("HammerUp", 78)):
        giu = nome == "HammerDown"
        m = fermo(c, S, car, T)
        d = T / FPS
        if giu:                                                      # 0,60 s: la bocca tocca il piano e la mano si apre
            k = chiavi(T, (0, 0), (0.10, 0.02), (0.52, 1), (d, 1))
            arco = chiavi(T, (0, 0.55), (0.12, 0.72), (0.34, 0.50), (0.56, 0.0), (d, 0))
            tiene = chiavi(T, (0, 1), (0.66, 1), (1.12, 0), (d, 0))
            piega = chiavi(T, (0, 1), (0.30, 1.0), (0.56, 1.12), (1.10, 0), (d, 0))
            chiude = chiavi(T, (0, 84), (0.60, 84), (0.74, 26), (d, 10))
            volto = chiavi(T, (0, 0), (0.18, 0), (0.50, 1), (d, 1))
        else:                                                        # 0,50 s: la mano è sul manico e si chiude
            k = chiavi(T, (0, 1), (0.62, 1), (1.12, 0), (d, 0))
            arco = chiavi(T, (0, 0), (0.60, 0), (0.80, 0.5), (1.08, 0.74), (d, 0.55))
            tiene = chiavi(T, (0, 0), (0.06, 0), (0.46, 1), (d, 1))
            piega = chiavi(T, (0, 0), (0.10, 0.05), (0.52, 1.12), (0.85, 1), (d, 1))
            chiude = chiavi(T, (0, 10), (0.22, 4), (0.42, 22), (0.58, 84), (d, 84))
            volto = chiavi(T, (0, 1), (0.10, 1), (0.36, 0), (d, 0))
        chino(m, piega)
        m.aggiungi("chest", Z, 7 * piega + 8 * k * tiene, dietro=("neck",))
        m.aggiungi("shoulder.R", Y, 5 * arco)
        m.aggiungi("head", X, -14 * volto * tiene)
        m.aggiungi("head", Z, 5 * (1 - volto) - 12 * k * tiene * (1 - volto))
        m.aggiungi("head", Y, 5 * volto * (1 - tiene))
        sposta_peso(m, -0.45 - 0.4 * k * tiene + 0.9 * (1 - tiene))
        gambe(m, car["ginocchia"] * (1 - 0.4 * piega.clip(0, 1)), ciclo=False)
        dita(m, chiude, DEST)
        dita(m, 14, SIN)
        m.liscia(0.9, ciclo=False)
        bocca = BATTE + (POSATO - BATTE) * k[:, None] + np.stack([-0.02 * arco, 0.01 * arco, 0.075 * arco], 1)
        tieni_martello(m, bocca, 38 * arco + 1.0 * k, 32 - 22 * k, tiene)
        tieni_scarpa(m, np.repeat(SCARPA[None], T, 0), tiene)
        sguardo(m, [(0, -2, -7), (0.22, -10, -8), (0.50, 0, 6)] if giu else [(0, 0, 4), (0.12, -10, -8), (0.80, -2, -7)], False)
        r[nome] = (rifinisci(m, car, False), False)
    return r


# --- leprecauni ---
def stile(m, car, curva=1.0, dondola=1.0, passi=0):
    """Postura di base del corpo, uguale in tutte le clip."""
    g = car["curva"] * curva
    m.aggiungi("spine", X, g * 0.45)
    m.aggiungi("chest", X, g * 0.55)
    m.aggiungi("neck", X, -g * 0.45)
    m.aggiungi("head", X, -g * 0.45)
    for lato, s in (("L", 1), ("R", -1)):
        m.aggiungi(f"upper_arm.{lato}", Y, -s * car["apre"])         # le braccia girano al largo della pancia
        m.aggiungi(f"forearm.{lato}", Y, s * car["apre"] * 0.45)
    if car.get("trema"):
        for k, n in enumerate(("head", "hand.L", "hand.R")):         # tremito leggero, mai a scatti
            q = max(1, round(m.T / FPS * 4.3))
            m.aggiungi(n, X if n == "head" else Z, 0.55 * car["trema"] * (onda(m.T, q, 0.3 * k) + 0.6 * onda(m.T, q + 2, 0.1 + 0.2 * k)))


def dondolio(m, gradi, fase=0.0):
    """Peso che passa da una gamba all'altra: bacino sopra il piede d'appoggio, busto che bilancia, testa ferma."""
    L, R = (m.appoggi[k].astype(float) for k in "LR")
    from scipy.ndimage import gaussian_filter1d

    s = gaussian_filter1d(L - R, m.T * 0.075, mode="wrap")
    s = s / max(np.abs(s).max(), 1e-6)
    m.bacino[:, 0] += s * gradi * 0.0045 * m.c.alt
    m.aggiungi("hips", Y, s * gradi * 0.9)
    m.aggiungi("spine", Y, -s * gradi * 0.35)
    m.aggiungi("chest", Y, -s * gradi * 0.95)
    m.aggiungi("neck", Y, s * gradi * 0.25)
    m.aggiungi("head", Y, s * gradi * 0.35)


def andatura(c, S, car, sorg, corsa=False):
    n = S.durata(sorg)
    T = int(round(n / car["ritmo"] / (1.08 if corsa else 1)))
    m = riadatta(c, S, sorg, T)
    k = car["passo"]
    dz = m.bacino[:, 2] - m.bacino[:, 2].mean()
    m.bacino[:, 2] += dz * (car["rimbalzo"] - 1)
    marcia(m, k if not corsa else 0.25 + 0.75 * k, car["alza"] if not corsa else min(car["alza"], 1.05), car["largo"], soglia=0.14 if corsa else 0.20)
    stile(m, car, 1.0 if not corsa else 1.15)
    dondolio(m, car["dondola"] * (1.0 if not corsa else 0.7))
    if "canopy" in m.D and corsa:                                    # la tenda la tiene in piano lui: il palo compensa il busto piegato
        m.aggiungi("pole", X, -20)
    gambe(m, car["ginocchia"])
    m.liscia(1.0)
    punte_a_terra(m)
    sguardo(m, [(0, 0, 0), (T / FPS * 0.55, 3, 1)])
    dita(m, 14)
    return rifinisci(m, car, True, vento=0.6 if not corsa else 1.4)


def punte_a_terra(m):
    """Dopo la levigatura le scarpe lunghe possono bucare il terreno allo stacco: le dita si piegano quanto basta."""
    from scipy.ndimage import gaussian_filter1d, maximum_filter1d

    for lato in "LR":
        _, a, b = suola(m.c, lato)
        h = altezze(m, lato, m.pos(f"foot.{lato}"))
        su = (np.minimum(h[:, 1], 0) - h[:, 2]).clip(0)              # la punta non scende sotto l'avampiede appoggiato
        g = np.degrees(np.arcsin((su / np.linalg.norm(b - a)).clip(0, 0.8)))
        g = gaussian_filter1d(maximum_filter1d(g, 5, mode="wrap"), 1.6, mode="wrap")      # la piega entra ed esce morbida
        m.aggiungi(f"toe.{lato}", X, -g)


def fermo(c, S, car, T, sorg="Idle_Loop"):
    m = riadatta(c, S, sorg, T, busto=0.8)
    pianta(m, car["largo"] + 0.006 * c.alt)
    m.bacino[:, :2] = c.testa["hips"][:2] + (m.bacino[:, :2] - m.bacino[:, :2].mean(0)) * 0.7
    m.bacino[:, 2] = c.testa["hips"][2] - 0.012 * c.alt + (m.bacino[:, 2] - m.bacino[:, 2].mean()) * 0.7
    stile(m, car)
    return m


def braccia_lungo(m, w=1.0, avanti=6):
    """Braccia in riposo naturale: appena piegate, mai incollate."""
    for lato, s in (("L", 1), ("R", -1)):
        m.aggiungi(f"forearm.{lato}", X, -avanti * w)
        m.aggiungi_locale(f"hand.{lato}", X, 4 * w * onda(m.T, 1, 0.2 * s))


def sposta_peso(m, k, dir_=1.0):
    """Peso su un piede: k (T,) da -1 (destro) a 1 (sinistro)."""
    k = np.asarray(k, float)
    m.bacino[:, 0] += k * 0.022 * m.c.alt * dir_
    m.bacino[:, 2] -= np.abs(k) * 0.004 * m.c.alt
    m.aggiungi("hips", Y, k * 2.6)
    m.aggiungi("spine", Y, -k * 2.0)
    m.aggiungi("chest", Y, -k * 2.6)
    m.aggiungi("neck", Y, k * 0.9)


def inchino(c, S, car, fondo, largo=0.95):
    """Una mano al petto e l'altra al largo; `fondo` sono i gradi del busto."""
    H = c.alt
    T = 150
    m = fermo(c, S, car, T)
    q = chiavi(T, (0, 0), (0.18, -0.12), (0.85, 1), (1.25, 1.03), (1.4, 1), (2.15, -0.05), (2.5, 0))
    m.aggiungi("hips", X, 0.42 * fondo * q)
    m.aggiungi("spine", X, 0.35 * fondo * q)
    m.aggiungi("chest", X, 0.45 * fondo * q)
    m.aggiungi("neck", X, 0.15 * fondo * q)
    m.aggiungi("head", X, (0.1 if "canopy" in m.D else 0.35) * fondo * chiavi(T, (0, 0), (0.3, -0.1), (1.0, 1), (1.5, 1), (2.2, -0.15), (2.5, 0)))
    m.bacino[:, 1] += 0.0016 * fondo * H * q
    m.bacino[:, 2] -= 0.0004 * fondo * H * q.clip(0)
    k = chiavi(T, (0, 0), (0.12, 0), (0.75, 1), (1.5, 1), (2.2, 0), (2.5, 0))
    pet = np.array([0.01, 0, 0]) * H + c.testa["chest"]
    mano = m.pos("chest", [pet[0], -c.fronte(pet[2]) - 0.035 * H, pet[2]])
    mira_braccio(m, DEST, mano, k)
    sp = m.pos("upper_arm.L")
    mira_braccio(m, SIN, sp + np.array([0.20, 0.09, -0.02]) * H, k * largo, gomito=[0.2, 0.5, -0.8])
    gambe(m, car["ginocchia"])
    dita(m, 10 + 6 * k)
    m.liscia(1.5, ciclo=False)
    sguardo(m, [(0, 0, 0), (0.7, 0, -8), (1.6, 0, 0)], False)
    if "canopy" in m.D:                                              # la tenda resta sopra il cappello, non ci si infila
        m.aggiungi("pole", X, 8 * q.clip(0))
    return rifinisci(m, car, False), False


def lep(c, S, car):
    r = {}
    H = c.alt
    # attesa: 6 secondi, il peso passa da un piede all'altro, guarda intorno e si tasta le monete
    T = 360
    m = fermo(c, S, car, T)
    respiro(m, 2)
    sposta_peso(m, chiavi(T, (0, 0.55), (1.6, 0.6), (2.5, -0.5), (4.6, -0.55), (5.6, 0.5), (6, 0.55)))
    g = chiavi(T, (0, 0), (0.7, 0), (1.15, 16), (2.2, 17), (2.75, -13), (3.9, -14), (4.5, 0), (6, 0))
    m.aggiungi("neck", Z, g * 0.4)
    m.aggiungi("head", Z, g * 0.75)
    m.aggiungi("head", X, chiavi(T, (0, 0), (2.5, -2), (3.3, 5), (3.9, 5), (4.6, 0), (6, 0)))
    m.aggiungi("head", Y, chiavi(T, (0, 0), (1.3, 3), (2.2, 3), (3.0, -4), (4.0, -4), (4.7, 0), (6, 0)))
    braccia_lungo(m)
    p = c.testa["spine"] + np.array([-0.10, -0.0, -0.01]) * H        # mano destra alla tasca del panciotto
    fr = c.fronte(p[2]) + 0.035 * H
    w = chiavi(T, (0, 0), (2.7, 0), (3.35, 1), (4.35, 1), (5.1, 0), (6, 0))
    tap = 0.012 * H * np.sin(2 * np.pi * 3.0 * m.t) * chiavi(T, (0, 0), (3.3, 0), (3.45, 1), (4.2, 1), (4.35, 0), (6, 0))
    mira_braccio(m, DEST, np.stack([p[0] + tap, np.full(T, -fr), p[2] + np.abs(tap)], 1), w)
    gambe(m, car["ginocchia"])
    dita(m, 12 + 22 * w, DEST)
    dita(m, 12, SIN)
    m.liscia(1.5)
    sguardo(m, [(0, 0, 0), (0.62, 14, 0), (1.5, 4, 0), (2.45, -15, 0), (3.1, -3, -9), (4.35, 6, 2), (5.2, 0, 0)])
    r["Idle"] = (rifinisci(m, car, True), True)

    r["Walk"] = (andatura(c, S, car, "Walk_Formal_Loop" if car.get("spavaldo") or car.get("bastone") else "Walk_Loop"), True)
    r["Run"] = (andatura(c, S, car, "Jog_Fwd_Loop", True), True)

    # parlare: contratta con le mani, dal movimento catturato, più ampio
    T = int(S.durata("Idle_Talking_Loop") * (1.0 if not car.get("bastone") else 1.25)) * 2
    D = riadatta(c, S, "Idle_Talking_Loop", T // 2)
    m = Moto(c, T)
    for n in c.nomi:
        m.D[n] = np.concatenate([D.D[n], D.D[n]])
    m.bacino = np.concatenate([D.bacino, D.bacino])
    m.piedi, m.scala = {k: np.concatenate([v, v]) for k, v in D.piedi.items()}, D.scala
    pianta(m, car["largo"] + 0.006 * H)
    m.bacino = c.testa["hips"] + (m.bacino - m.bacino.mean(0)) * 0.8 - [0, 0, 0.012 * H]
    stile(m, car)
    respiro(m, 4, 0.7)
    d = T / FPS
    sposta_peso(m, chiavi(T, (0, 0.4), (d * 0.3, 0.5), (d * 0.5, -0.5), (d * 0.8, -0.4), (d, 0.4)))
    m.aggiungi("chest", X, chiavi(T, (0, 0), (d * 0.12, 5), (d * 0.3, 4), (d * 0.42, -3), (d * 0.55, 0), (d * 0.66, 6), (d * 0.85, 2), (d, 0)))
    m.aggiungi("head", Y, chiavi(T, (0, 0), (d * 0.2, 6), (d * 0.35, 5), (d * 0.52, -5), (d * 0.75, -6), (d, 0)))
    gesti_parola(m, car)
    gambe(m, car["ginocchia"])
    dita(m, 8 + 10 * onda(T, 5) * onda(T, 2, 0.1))
    m.liscia(1.2)
    sguardo(m, [(0, 0, 0), (d * 0.2, 5, 1), (d * 0.45, -6, -2), (d * 0.6, 0, 0), (d * 0.85, 4, 3)])
    r["Talk"] = (rifinisci(m, car, True), True)

    r["Bow"] = inchino(c, S, car, 34 if not car.get("carico") else 24)
    # indicare lontano per far voltare la testa a chi lo guarda
    T = 156
    m = fermo(c, S, car, T)
    k = chiavi(T, (0, 0), (0.16, -0.06), (0.52, 1.03), (0.66, 1), (1.75, 1), (2.3, 0), (2.6, 0))
    a = chiavi(T, (0, 0), (0.2, 0.25), (0.6, -1), (1.8, -1), (2.35, 0), (2.6, 0))
    m.aggiungi("hips", Z, 9 * a)
    m.aggiungi("spine", Z, 7 * a)
    m.aggiungi("chest", Z, 12 * a, dietro=("neck",))
    h = chiavi(T, (0, 0), (0.1, 0), (0.42, -1), (0.95, -1), (1.15, 0.45), (1.6, 0.45), (1.8, -0.1), (2.4, 0), (2.6, 0))      # guarda là, poi controlla se ci cascano
    m.aggiungi("neck", Z, 14 * h)
    m.aggiungi("head", Z, 30 * h)
    sposta_peso(m, chiavi(T, (0, 0), (0.25, 0.4), (0.7, -0.9), (1.8, -0.9), (2.4, 0), (2.6, 0)))
    sp = m.pos("upper_arm.R")
    b = 0.012 * H * np.sin(2 * np.pi * 2.6 * m.t) * chiavi(T, (0, 0), (0.7, 0), (0.85, 1), (1.5, 1), (1.7, 0), (2.6, 0))
    mira_braccio(m, DEST, sp + np.stack([np.full(T, -0.24 * H), np.full(T, -0.17 * H), 0.10 * H + b], 1), k, gomito=[-0.2, 0.3, -0.9])
    sf = c.testa["hips"] + np.array([0.13 * H, 0.0, 0.03 * H])
    mira_braccio(m, SIN, np.repeat(sf[None] + [0, -0.02 * H, 0], T, 0), k * 0.7, gomito=[1, 0.35, 0])
    gambe(m, car["ginocchia"])
    dita(m, 10 + 2 * k, DEST)
    dita(m, 14 + 20 * k, SIN)
    m.liscia(1.3, ciclo=False)
    sguardo(m, [(0, 0, 0), (0.28, -20, 4), (0.95, 20, 0), (1.7, 0, 0)], False)
    r["Point"] = (rifinisci(m, car, False), False)

    # attacco: carica all'indietro, manciata di monete in faccia, recupero
    T = 84
    m = fermo(c, S, car, T)
    a = chiavi(T, (0, 0), (0.38, 1), (0.46, 1), (0.60, -1.1), (0.75, -1.0), (1.2, -0.1), (1.4, 0))
    m.aggiungi("hips", Z, -16 * a)
    m.aggiungi("spine", Z, -10 * a)
    m.aggiungi("chest", Z, -18 * a, dietro=("neck",))
    m.aggiungi("spine", X, chiavi(T, (0, 0), (0.4, -9), (0.6, 13), (0.75, 14), (1.2, 2), (1.4, 0)))
    m.aggiungi("neck", Z, 5 * a)
    sposta_peso(m, chiavi(T, (0, 0), (0.38, -1.3), (0.6, 1.4), (0.8, 1.2), (1.4, 0)))
    m.bacino[:, 1] += H * chiavi(T, (0, 0), (0.4, 0.035), (0.6, -0.055), (0.8, -0.05), (1.4, 0))
    m.bacino[:, 2] += H * chiavi(T, (0, 0), (0.36, -0.022), (0.55, -0.008), (0.72, -0.03), (1.4, 0))
    pr = np.array([[0, -0.10, -0.05, -0.20], [0.40, -0.17, 0.17, 0.10], [0.47, -0.16, 0.17, 0.13], [0.56, -0.10, -0.12, 0.12], [0.62, 0.02, -0.23, 0.02], [0.78, 0.09, -0.17, -0.10], [1.15, -0.06, -0.08, -0.19], [1.4, -0.10, -0.05, -0.20]])
    mano = np.stack([chiavi(T, *zip(pr[:, 0], pr[:, j])) for j in (1, 2, 3)], 1) * H
    k = chiavi(T, (0, 0), (0.18, 1), (1.05, 1), (1.4, 0))
    mira_braccio(m, DEST, m.pos("upper_arm.R") + mano, k, gomito=[-0.8, 0.5, -0.3])
    mira_braccio(m, SIN, m.pos("upper_arm.L") + np.stack([np.full(T, 0.12), chiavi(T, (0, -0.05), (0.4, -0.18), (0.62, 0.08), (0.8, 0.06), (1.4, -0.05)), np.full(T, -0.10)], 1) * H, k * 0.85)
    gambe(m, car["ginocchia"], ciclo=False)
    dita(m, chiavi(T, (0, 10), (0.3, 55), (0.52, 55), (0.6, -8), (0.9, 0), (1.4, 10)), DEST)
    dita(m, 14, SIN)
    m.liscia(1.0, ciclo=False)
    sguardo(m, [(0, 0, 0)], False)
    r["Attack"] = (rifinisci(m, car, False), False)

    # colpito: il busto cede, un passo di traverso, si riprende
    T = 66
    m = fermo(c, S, car, T)
    q = chiavi(T, (0, 0), (0.10, 1), (0.22, 0.85), (0.5, 0.25), (0.8, -0.08), (1.1, 0))
    m.aggiungi("hips", X, -9 * q)
    m.aggiungi("spine", X, -11 * q)
    m.aggiungi("chest", X, -13 * q)
    m.aggiungi("neck", X, chiavi(T, (0, 0), (0.07, 12), (0.2, -16), (0.45, -4), (0.8, 3), (1.1, 0)))
    m.aggiungi("chest", Z, 13 * q)
    m.aggiungi("head", Y, 9 * q)
    m.bacino[:, 1] += 0.06 * H * q
    m.bacino[:, 2] -= 0.025 * H * chiavi(T, (0, 0), (0.18, 1), (0.4, 0.8), (1.1, 0))
    for lato, s in (("L", 1), ("R", -1)):
        m.aggiungi(f"upper_arm.{lato}", Y, -s * 34 * chiavi(T, (0, 0), (0.16, 1), (0.35, 0.7), (0.8, 0.05), (1.1, 0)))
        m.aggiungi(f"forearm.{lato}", X, -30 * chiavi(T, (0, 0), (0.2, 1), (0.45, 0.6), (1.1, 0)))
    passo = chiavi(T, (0, 0), (0.08, 0), (0.26, 1), (0.62, 1), (0.88, 0), (1.1, 0))
    su = np.maximum(chiavi(T, (0, 0), (0.08, 0), (0.17, 1), (0.26, 0), (1.1, 0)), 0.8 * chiavi(T, (0, 0), (0.62, 0), (0.75, 1), (0.88, 0), (1.1, 0)))
    m.piedi["R"] = m.piedi["R"] + np.stack([-0.02 * H * passo, 0.11 * H * passo, 0.035 * H * su], 1)
    m.aggiungi_locale("foot.R", X, 14 * su)
    m.D["toe.R"] = m.D["foot.R"].copy()
    m.appoggi["R"] = (su < 0.01) & (np.abs(np.gradient(passo)) < 1e-3)
    gambe(m, car["ginocchia"], ciclo=False)
    dita(m, 8)
    m.liscia(0.9, ciclo=False)
    sguardo(m, [(0, 0, 0), (0.1, 0, 12), (0.5, 0, 0)], False)
    r["Hit"] = (rifinisci(m, car, False), False)

    # resa: si toglie il peso dalle gambe, mani alzate e testa bassa, resta così
    T = 108
    m = fermo(c, S, car, T)
    q = chiavi(T, (0, 0), (0.12, -0.05), (0.75, 1), (0.95, 0.94), (1.2, 1), (1.8, 1))
    m.bacino[:, 2] -= 0.075 * H * q
    m.bacino[:, 1] += 0.035 * H * q
    m.aggiungi("hips", X, 9 * q)
    m.aggiungi("spine", X, 9 * q)
    m.aggiungi("chest", X, 8 * q)
    m.aggiungi("head", X, (6 if "canopy" in m.D else 14) * chiavi(T, (0, 0), (0.5, -0.3), (1.0, 1), (1.8, 1)))
    tr = 0.004 * H * np.sin(2 * np.pi * 5.2 * m.t) * chiavi(T, (0, 0), (0.7, 0), (1.0, 1), (1.8, 0.6))
    for lato, s in (("L", 1), ("R", -1)):
        mira_braccio(m, lato, m.pos(f"upper_arm.{lato}") + np.stack([np.full(T, s * 0.10 * H), np.full(T, -0.11 * H), 0.07 * H + tr * s], 1), q.clip(0, 1), gomito=[s * 0.9, 0.2, -0.6])
    gambe(m, car["ginocchia"] + 6, ciclo=False)
    dita(m, 10 - 14 * q)
    m.liscia(1.4, ciclo=False)
    sguardo(m, [(0, 0, 0), (0.9, 0, 10), (1.3, 0, -4)], False)
    if "canopy" in m.D:
        m.aggiungi("pole", X, 7 * q.clip(0))
    r["Yield"] = (rifinisci(m, car, False), False)
    if car.get("calzolaio"):
        r.update(banco(c, S, car))
    return r


# --- fate ---
def ali(m, car, ciclo=True, ritmo=1.0, ampio=1.0, piano=0.0, raccolte=0.0):
    """Battito vero: le ali alte guidano, le basse seguono di un quarto di giro, e l'ala si gira a ogni inversione.

    ritmo e ampio possono cambiare nel tempo; piano inclina il piano del battito in avanti (volo veloce); raccolte 0-1 le chiude dietro."""
    T = m.T
    rit, amp = np.broadcast_to(np.asarray(ritmo, float), T), np.broadcast_to(np.asarray(ampio, float), T) * car["ampio"]
    rac = np.broadcast_to(np.asarray(raccolte, float), T)
    fase = np.cumsum(car["battito"] * rit) / FPS
    if ciclo:                                                        # numero intero di battiti nel ciclo
        fase = fase * round(fase[-1]) / fase[-1]
    fase = fase - fase[0]
    from scipy.ndimage import gaussian_filter1d

    carico = gaussian_filter1d(amp, 6, mode="wrap" if ciclo else "nearest")
    for nome, rit_, scala_, base in (("wing_high", 0.0, 1.0, 6.0), ("wing_low", -0.22, 0.78, -6.0)):
        for lato, s in (("L", 1), ("R", -1)):
            n = f"{nome}.{lato}"
            if n not in m.D:
                continue
            f = 2 * np.pi * (fase + rit_ + (0.012 if lato == "R" else 0))
            colpo = np.sin(f) + 0.12 * np.sin(2 * f + 0.6)           # discesa un poco più rapida della salita
            su = (base + 38 * scala_ * amp * colpo) * (1 - rac) + rac * 26
            asse = rot(X, piano)[0] @ Y
            m.aggiungi_locale(n, asse, -s * su)
            m.aggiungi_locale(n, Z, s * ((6 + 9 * np.cos(f)) * scala_ * amp * (1 - rac) + rac * 38))      # avanti e indietro: la punta disegna un otto
            m.aggiungi_locale(n, m.c.dir(n), s * 30 * amp * np.cos(f) * (1 - rac))                       # torsione della lamina
    return fase, carico


def volo(m, alto, fase, car, T, n=2, ampio=1.0):
    """Sospensione: il corpo galleggia su curve lente e risponde al battito con un tremito minimo."""
    H = m.c.alt
    a = ampio
    m.bacino[:, 2] += alto + H * a * (0.045 * onda(T, n) + 0.018 * onda(T, n + 1, 0.2)) + 0.0035 * H * np.sin(2 * np.pi * fase - 0.9)
    m.bacino[:, 0] += H * a * (0.040 * onda(T, 1, 0.1) + 0.014 * onda(T, n + 1, 0.35))
    m.bacino[:, 1] += H * a * (0.026 * onda(T, 1, 0.38) + 0.012 * onda(T, n, 0.6))
    roll = -np.gradient(np.r_[m.bacino[-3:, 0], m.bacino[:, 0], m.bacino[:3, 0]])[3:-3] * FPS / H
    m.aggiungi("hips", Y, -np.clip(roll * 26, -14, 14))


def gambe_sospese(m, piega_=(24, 40), ritardo=0.1, n=2, incrocia=0.0, ampio=1.0):
    """Gambe che pendono: una più piegata dell'altra, seguono il corpo in ritardo, punte in giù."""
    T = m.T
    for lato, s, k in (("L", 1, 1.0), ("R", -1, 0.45)):
        o = onda(T, n, -ritardo - (0.12 if lato == "R" else 0))
        m.aggiungi(f"thigh.{lato}", X, -(piega_[0] * k + 5 * ampio * o))
        m.aggiungi(f"thigh.{lato}", Y, -s * (3 - incrocia * 7))
        m.aggiungi(f"shin.{lato}", X, piega_[1] * k + 8 * ampio * onda(T, n, -ritardo - 0.1 - (0.12 if lato == "R" else 0)))
        m.aggiungi(f"foot.{lato}", X, 34 + 6 * ampio * onda(T, n, -ritardo - 0.2))
        m.aggiungi(f"toe.{lato}", X, 10)


def braccia_volo(m, apre=16, avanti=10, n=2, ampio=1.0):
    for lato, s in (("L", 1), ("R", -1)):
        o = onda(m.T, n, -0.14)
        m.aggiungi(f"upper_arm.{lato}", Y, -s * (apre + 5 * ampio * o))
        m.aggiungi(f"upper_arm.{lato}", X, -avanti * 0.5)
        m.aggiungi(f"forearm.{lato}", X, -(avanti + 5 * ampio * onda(m.T, n, -0.22)))
        m.aggiungi(f"forearm.{lato}", Y, s * apre * 0.35)
        m.aggiungi(f"hand.{lato}", Y, -s * (8 + 9 * ampio * onda(m.T, n, -0.32)))
        m.aggiungi_locale(f"hand.{lato}", X, 5 * onda(m.T, n, -0.4))
    dita(m, 6 + 5 * onda(m.T, n, -0.4))


def base_volo(c, S, T, forza=0.5):
    """Il busto parte dal galleggiamento catturato di Wren, così le spalle e il collo non sono mai fermi."""
    m = riadatta(c, S, "Idle_Loop", T, busto=forza)
    for n in ("thigh", "shin", "foot", "toe"):
        for lato in "LR":
            m.D[f"{n}.{lato}"][:] = np.eye(3)
    for n in ("shoulder", "upper_arm", "forearm", "hand", "fingers"):
        for lato in "LR":
            m.D[f"{n}.{lato}"] = frazione(m.D[f"{n}.{lato}"], 0.6)
    m.bacino[:] = c.testa["hips"]
    return m


def fata(c, S, car):
    r = {}
    H, G = c.alt, car["grazia"]
    ALTO = 0.42 * H                                                  # piedi staccati da terra

    def chiudi(m, ciclo, vento=0.0):
        return (rifinisci(m, car, ciclo, vento), ciclo)

    T = 300
    m = base_volo(c, S, T)
    f, _ = ali(m, car)
    volo(m, ALTO, f, car, T)
    gambe_sospese(m, incrocia=0.6 * G)
    braccia_volo(m, 18 * G)
    m.aggiungi("chest", X, -3 + 2.5 * onda(T, 2, -0.1), dietro=("wing_high.L", "wing_high.R", "wing_low.L", "wing_low.R"))
    m.aggiungi("head", X, 3 + 3 * onda(T, 2, -0.2))
    g = chiavi(T, (0, 0), (0.8, 0), (1.2, 17), (2.1, 18), (2.7, -14), (3.7, -15), (4.3, 0), (5, 0))
    m.aggiungi("neck", Z, 0.4 * g)
    m.aggiungi("head", Z, 0.8 * g)
    m.aggiungi("head", Y, 0.35 * g)
    sguardo(m, [(0, 0, 0), (0.75, 14, 0), (1.6, 3, 2), (2.35, -16, 0), (3.2, -4, -4), (4.0, 0, 0)])
    r["Idle"] = chiudi(m, True)

    for nome, T, incl, amp, rit, vento, vel in (("Walk", 120, 20, 1.0, 1.12, 1.2, 0.9), ("Run", 72, 47, 1.18, 1.5, 3.4, 3.0)):
        m = base_volo(c, S, T, 0.3)
        f, _ = ali(m, car, ritmo=rit, ampio=amp, piano=-incl * 0.5)
        volo(m, ALTO, f, car, T, n=1, ampio=0.75 if nome == "Walk" else 0.45)
        gambe_sospese(m, (6, 34) if nome == "Walk" else (-12, 22), n=1, ampio=0.8)
        braccia_volo(m, 12 * G, 6, 1)
        m.aggiungi("hips", X, incl + 3 * onda(T, 1, 0.2))
        m.aggiungi("spine", X, incl * 0.10)
        m.aggiungi("neck", X, -incl * 0.42)
        m.aggiungi("head", X, -incl * 0.50)
        for lato, s in (("L", 1), ("R", -1)):                        # braccia lungo i fianchi, un poco indietro
            m.aggiungi(f"upper_arm.{lato}", X, incl * 0.35)
        m.v = vel * H / 0.35
        sguardo(m, [(0, 0, 0)])
        r[nome] = chiudi(m, True, vento)

    # parlare: mani che accompagnano, dal movimento catturato di Wren
    T = S.durata("Idle_Talking_Loop") * 2
    D = riadatta(c, S, "Idle_Talking_Loop", T // 2)
    m = base_volo(c, S, T)
    for n in ("spine", "chest", "neck", "head", *(f"{a}.{q}" for a in ("shoulder", "upper_arm", "forearm", "hand", "fingers") for q in "LR")):
        m.D[n] = np.concatenate([D.D[n], D.D[n]])
    for n in c.nomi:
        p = c.padre[n]
        if p and n.split(".")[0].split("_0")[0] in ("wing_high", "wing_low", "ear", "eye", "hair", "hat", "bud", "antler"):
            m.D[n] = m.D[p].copy()
    f, _ = ali(m, car)
    volo(m, ALTO, f, car, T, ampio=0.7)
    gambe_sospese(m, incrocia=0.6 * G)
    for lato, s in (("L", 1), ("R", -1)):
        m.aggiungi(f"upper_arm.{lato}", Y, -s * 9)
    gesti_parola(m, car, 0.9)
    m.aggiungi("head", Y, 5 * onda(T, 2, 0.1))
    m.liscia(1.0, [n for n in c.nomi if not n.startswith("wing")])
    d = T / FPS
    sguardo(m, [(0, 0, 0), (d * 0.25, 6, 1), (d * 0.5, -7, 0), (d * 0.7, 0, 0)])
    r["Talk"] = chiudi(m, True)

    # inchino a mezz'aria: scende, gambe incrociate, braccia aperte
    T = 144
    m = base_volo(c, S, T)
    q = chiavi(T, (0, 0), (0.2, -0.12), (0.85, 1), (1.15, 1.04), (1.45, 1), (2.1, -0.04), (2.4, 0))
    f, _ = ali(m, car, False, ritmo=1 - 0.22 * q, ampio=1 + 0.12 * np.abs(np.gradient(q)) * FPS * 0.4)
    volo(m, ALTO, f, car, T, ampio=0.5)
    m.bacino[:, 2] -= 0.10 * H * q
    gambe_sospese(m, incrocia=0.6 * G)
    m.aggiungi("thigh.R", X, 26 * q)
    m.aggiungi("shin.R", X, 34 * q)
    m.aggiungi("thigh.L", X, -14 * q)
    braccia_volo(m, 18 * G)
    m.aggiungi("hips", X, 20 * q)
    m.aggiungi("spine", X, 12 * q)
    m.aggiungi("chest", X, 14 * q)
    m.aggiungi("head", X, 15 * chiavi(T, (0, 0), (0.3, -0.1), (1.0, 1), (1.5, 1), (2.15, -0.1), (2.4, 0)))
    for lato, s in (("L", 1), ("R", -1)):
        m.aggiungi(f"upper_arm.{lato}", Y, -s * 30 * q)
        m.aggiungi(f"upper_arm.{lato}", X, 24 * q)
        m.aggiungi(f"hand.{lato}", Y, -s * 22 * chiavi(T, (0, 0), (0.6, -0.6), (1.1, 1), (1.5, 1), (2.2, 0), (2.4, 0)))
    sguardo(m, [(0, 0, 0), (0.7, 0, -8), (1.6, 0, 0)], False)
    r["Bow"] = chiudi(m, False)

    # indica la traccia di un animale
    T = 150
    m = base_volo(c, S, T)
    f, _ = ali(m, car, False)
    volo(m, ALTO, f, car, T, ampio=0.5)
    gambe_sospese(m, incrocia=0.6 * G)
    braccia_volo(m, 18 * G)
    a = chiavi(T, (0, 0), (0.2, -0.2), (0.65, 1), (1.8, 1), (2.3, 0), (2.5, 0))
    m.aggiungi("hips", Z, -18 * a)
    m.aggiungi("chest", Z, -14 * a, dietro=("neck",))
    h = chiavi(T, (0, 0), (0.12, 0), (0.5, -1), (1.0, -1), (1.2, 0.5), (1.65, 0.5), (1.85, -0.3), (2.5, 0))
    m.aggiungi("neck", Z, 10 * h)
    m.aggiungi("head", Z, 26 * h)
    k = chiavi(T, (0, 0), (0.18, 0.02), (0.55, 1), (1.8, 1), (2.3, 0), (2.5, 0))
    mira_braccio(m, DEST, m.pos("upper_arm.R") + np.array([-0.17, -0.20, 0.03]) * H, k, gomito=[-0.3, 0.3, -0.9])
    dita(m, 4 * k, DEST)
    sguardo(m, [(0, 0, 0), (0.3, -18, 0), (1.05, 18, 0), (1.75, 0, 0)], False)
    r["Point"] = chiudi(m, False)

    # attacco: si raccoglie, scatta in avanti e apre le braccia in una folata
    T = 78
    m = base_volo(c, S, T)
    q = chiavi(T, (0, 0), (0.36, 1), (0.44, 1), (0.58, -1), (0.76, -0.9), (1.15, -0.08), (1.3, 0))
    f, _ = ali(m, car, False, ritmo=chiavi(T, (0, 1), (0.36, 0.8), (0.5, 1.7), (0.8, 1.5), (1.3, 1)), ampio=chiavi(T, (0, 1), (0.36, 0.8), (0.52, 1.35), (0.8, 1.2), (1.3, 1)))
    volo(m, ALTO, f, car, T, ampio=0.3)
    m.bacino[:, 1] += H * chiavi(T, (0, 0), (0.38, 0.16), (0.46, 0.15), (0.62, -0.30), (0.8, -0.28), (1.3, 0))
    m.bacino[:, 2] += H * chiavi(T, (0, 0), (0.38, 0.07), (0.62, -0.05), (0.8, -0.04), (1.3, 0))
    gambe_sospese(m, incrocia=0.3)
    m.aggiungi("hips", X, chiavi(T, (0, 0), (0.38, -14), (0.6, 24), (0.78, 22), (1.3, 0)))
    m.aggiungi("chest", X, chiavi(T, (0, 0), (0.38, 16), (0.6, -8), (0.78, -6), (1.3, 0)))
    m.aggiungi("head", X, chiavi(T, (0, 0), (0.38, 6), (0.6, -16), (0.78, -14), (1.3, 0)))
    for lato in "LR":
        m.aggiungi(f"thigh.{lato}", X, chiavi(T, (0, 0), (0.38, -34), (0.6, 22), (0.78, 20), (1.3, 0)))
        m.aggiungi(f"shin.{lato}", X, chiavi(T, (0, 0), (0.38, 38), (0.6, -14), (0.78, -10), (1.3, 0)))
    braccia_volo(m, 14)
    k = chiavi(T, (0, 0), (0.25, 1), (1.0, 1), (1.3, 0))
    for lato, s in (("L", 1), ("R", -1)):
        p = np.stack([s * chiavi(T, (0, 0.10), (0.38, -0.05), (0.46, -0.05), (0.58, 0.10), (0.66, 0.21), (0.85, 0.20), (1.3, 0.10)), chiavi(T, (0, -0.05), (0.38, -0.13), (0.46, -0.13), (0.58, -0.24), (0.68, -0.14), (0.85, -0.10), (1.3, -0.05)), chiavi(T, (0, -0.18), (0.38, -0.05), (0.58, 0.02), (0.7, 0.04), (0.9, -0.02), (1.3, -0.18))], 1) * H
        mira_braccio(m, lato, m.pos(f"upper_arm.{lato}") + p, k)
    dita(m, chiavi(T, (0, 6), (0.36, 45), (0.46, 45), (0.58, -10), (0.9, -4), (1.3, 6)))
    sguardo(m, [(0, 0, 0)], False)
    r["Attack"] = chiudi(m, False)

    # colpita: sbalzata indietro, si avvita, le ali la riprendono
    T = 78
    m = base_volo(c, S, T)
    q = chiavi(T, (0, 0), (0.12, 1), (0.3, 0.8), (0.65, 0.15), (0.95, -0.08), (1.3, 0))
    f, _ = ali(m, car, False, ritmo=chiavi(T, (0, 1), (0.1, 0.5), (0.35, 1.5), (0.8, 1.35), (1.3, 1)), ampio=chiavi(T, (0, 1), (0.12, 0.45), (0.38, 1.35), (0.8, 1.15), (1.3, 1)))
    volo(m, ALTO, f, car, T, ampio=0.3)
    m.bacino[:, 1] += H * chiavi(T, (0, 0), (0.22, 0.26), (0.45, 0.30), (1.3, 0))
    m.bacino[:, 2] += H * chiavi(T, (0, 0), (0.12, 0.02), (0.4, -0.13), (0.8, 0.02), (1.3, 0))
    m.aggiungi("hips", X, -24 * q)
    m.aggiungi("hips", Z, 24 * chiavi(T, (0, 0), (0.25, 1), (0.6, 0.35), (1.0, -0.08), (1.3, 0)))
    m.aggiungi("hips", Y, 16 * q)
    m.aggiungi("chest", X, 14 * q)
    m.aggiungi("neck", X, chiavi(T, (0, 0), (0.08, 12), (0.25, -10), (0.6, 0), (1.3, 0)))
    gambe_sospese(m, incrocia=0.2)
    for lato, s in (("L", 1), ("R", -1)):
        m.aggiungi(f"thigh.{lato}", X, -34 * chiavi(T, (0, 0), (0.16, 1), (0.4, 0.7), (0.9, 0), (1.3, 0)))
    braccia_volo(m, 16)
    for lato, s in (("L", 1), ("R", -1)):
        m.aggiungi(f"upper_arm.{lato}", X, -46 * chiavi(T, (0, 0), (0.18, 1), (0.4, 0.6), (0.9, 0), (1.3, 0)))
        m.aggiungi(f"upper_arm.{lato}", Y, -s * 26 * chiavi(T, (0, 0), (0.24, 1), (0.6, 0.4), (1.3, 0)))
    sguardo(m, [(0, 0, 0), (0.1, 0, 12), (0.6, 0, 0)], False)
    r["Hit"] = chiudi(m, False)

    # resa: plana a terra, si inginocchia e chiude le ali
    T = 132
    m = base_volo(c, S, T)
    q = chiavi(T, (0, 0), (0.15, -0.03), (1.0, 1), (1.12, 1), (2.2, 1))
    f, _ = ali(m, car, False, ritmo=chiavi(T, (0, 1), (0.7, 1.25), (1.1, 0.6), (1.4, 0.35), (2.2, 0.3)), ampio=chiavi(T, (0, 1), (0.8, 1.2), (1.2, 0.5), (1.5, 0.10), (2.2, 0.06)), raccolte=chiavi(T, (0, 0), (1.0, 0), (1.6, 1), (2.2, 1)))
    volo(m, 0.0, f, car, T, ampio=0.0)
    m.bacino[:, 0] = c.testa["hips"][0]
    m.bacino[:, 1] = c.testa["hips"][1] + 0.02 * H * q
    gamba = c.testa["thigh.L"][2] - c.testa["foot.L"][2]
    m.bacino[:, 2] = c.testa["hips"][2] + ALTO * (1 - q) - 0.42 * gamba * chiavi(T, (0, 0), (0.85, 0), (1.25, 1.06), (1.45, 1), (2.2, 1))
    terra = chiavi(T, (0, 0), (0.55, 0), (1.0, 1), (2.2, 1))
    s1 = m.copia()
    gambe_sospese(m, incrocia=0.4)
    m.piedi = {}
    for lato, s in (("L", 1), ("R", -1)):
        base = c.testa[f"foot.{lato}"] + np.array([s * 0.004, -0.07 if lato == "L" else 0.09, 0]) * H
        sospeso = m.pos(f"foot.{lato}")
        m.piedi[lato] = sospeso * (1 - terra[:, None]) + (base + [0, 0, 0]) * terra[:, None]
        alza = 0 if lato == "L" else 46
        m.D[f"foot.{lato}"] = frazione(m.D[f"foot.{lato}"], (1 - terra)[:, None])
        m.aggiungi(f"foot.{lato}", X, alza * terra)
        m.D[f"toe.{lato}"] = np.repeat(np.eye(3)[None], T, 0) if lato == "R" else m.D[f"foot.{lato}"].copy()
        if lato == "R":                                              # sulla punta: la caviglia si alza
            b, a = c.testa["toe.R"], c.testa["foot.R"]
            m.piedi["R"][:, 2] += terra * ((b - a) @ np.eye(3)[2] - (m.D["foot.R"][-1] @ (b - a))[2])
    del s1
    gambe(m, 6, ciclo=False)
    braccia_volo(m, 14, ampio=0.3)
    m.aggiungi("spine", X, 10 * q)
    m.aggiungi("chest", X, 12 * q)
    m.aggiungi("head", X, 22 * chiavi(T, (0, 0), (0.9, -0.1), (1.6, 1), (2.2, 1)))
    k = chiavi(T, (0, 0), (0.7, 0), (1.4, 1), (2.2, 1))
    for lato, s in (("L", 1), ("R", -1)):
        mano = m.pos("chest", [s * 0.02 * H, -c.fronte(c.testa["chest"][2]) - 0.03 * H, c.testa["chest"][2]])
        mira_braccio(m, lato, mano, k * 0.95, gomito=[s * 0.9, 0.2, -0.6])
    sguardo(m, [(0, 0, 0), (0.8, 0, -8), (1.7, 0, 5)], False)
    r["Yield"] = chiudi(m, False)

    # girotondo: danza catturata, in volo basso, con le braccia aperte verso le compagne
    T = S.durata("Dance_Loop") * 3
    D = riadatta(c, S, "Dance_Loop", T // 3, busto=0.8)
    m = base_volo(c, S, T)
    for n in c.nomi:
        if n in ("hips", "spine", "chest", "neck", "head") or n.split(".")[0] in ("shoulder", "thigh", "shin"):
            m.D[n] = np.concatenate([D.D[n]] * 3)
    for n in c.nomi:
        p = c.padre[n]
        if p and n.split(".")[0] in ("upper_arm", "forearm", "hand", "fingers", "wing_high", "wing_low", "ear", "eye", "hair", "hat", "antler", "foot", "toe") or n.startswith(("bud", "skirt")):
            m.D[n] = m.D[p].copy()
    f, _ = ali(m, car, ampio=1.05)
    b = np.abs(onda(T, 3)) ** 0.8
    m.bacino[:, 2] += 0.16 * H + 0.10 * H * b
    m.bacino[:, 0] += 0.09 * H * onda(T, 1)
    m.aggiungi("hips", Y, 9 * onda(T, 1, -0.05))
    for lato, s in (("L", 1), ("R", -1)):
        m.aggiungi(f"foot.{lato}", X, 26 + 10 * b)
        w = np.ones(T)
        p = np.stack([np.full(T, s * 0.235 * H), -0.05 * H + 0.03 * H * onda(T, 3, 0.1), 0.01 * H + 0.05 * H * onda(T, 3, -0.08) + s * 0.03 * H * onda(T, 1)], 1)
        mira_braccio(m, lato, m.pos(f"upper_arm.{lato}") + p, w, gomito=[s * 0.2, 0.4, -0.9])
    m.aggiungi("head", Y, -8 * onda(T, 1, -0.1))
    m.aggiungi("head", X, -5 + 5 * onda(T, 3, 0.2))
    m.liscia(1.4, [n for n in c.nomi if not n.startswith("wing")])
    sguardo(m, [(0, 6, 0), (T / FPS / 2, -6, 0)])
    r["Dance"] = chiudi(m, True)
    return r


def clip(corpo, S, nome):
    car = CARATTERI[nome]
    return (lep if car["tipo"] == "lep" else fata)(corpo, S, car)


def corpo_da(percorso):
    """Corpo e misure dal file _pesi.npz scritto da `rig_piccolo_popolo.py`."""
    d = np.load(percorso)
    c = Corpo([(str(n), str(p) or None, a, b) for n, p, a, b in zip(d["ossa"], d["padri"], d["teste"], d["code"])])
    V, W, nomi = d["V"], d["W"], [str(n) for n in d["nomi"]]
    c.alt = float(np.ptp(V[:, 2]))
    k = W[:, nomi.index("thigh.L")] > 0.6
    a, u = c.testa["thigh.L"] * [1, -1, 1], c.dir("thigh.L") * [1, -1, 1]
    e = V[k] - a
    c.r_coscia = float(np.percentile(np.linalg.norm(e - (e @ u)[:, None] * u, axis=1), 60))
    busto = W[:, [i for i, n in enumerate(nomi) if n in ("hips", "spine", "chest", "belly")]].sum(1) > 0.6

    def fronte(z):
        """Quanto sporge in avanti il busto alla quota z."""
        m = busto & (np.abs(V[:, 2] - z) < 0.02 * c.alt) & (np.abs(V[:, 0]) < 0.07 * c.alt)
        return float(np.percentile(V[m, 1], 97)) if m.any() else 0.08 * c.alt

    c.fronte = fronte
    return c


if __name__ == "__main__":                                           # <pesi.npz> <wren.npz> <carattere> <uscita.npz>
    pesi, wren, nome, esce = sys.argv[1:5]
    corpo = corpo_da(pesi)
    dati = {"ossa": np.array(corpo.nomi)}
    for k, (m, ciclo) in clip(corpo, Sorgente(wren), nome).items():
        dati[f"D_{k}"] = np.stack([m.D[n] for n in corpo.nomi], 1).astype(np.float32)
        dati[f"B_{k}"], dati[f"C_{k}"], dati[f"V_{k}"] = m.bacino, ciclo, m.v
        print("RESULT", nome, k, m.T, controlla(m, ciclo), flush=True)
    np.savez_compressed(esce, **dati)
