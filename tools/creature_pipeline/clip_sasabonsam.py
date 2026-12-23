"""Le clip del Sasabonsam: cacciatore in agguato su un ramo, 600 kg appesi alle braccia, gambe lunghissime che pendono come funi.

Regole della scheda (`design/bestiary/schede-dettaglio/cedar-deep.md`): quiete totale prima del colpo, il ramo si piega e risponde al peso,
le gambe arrivano sempre in ritardo, a terra è impacciato con le mani vicine al suolo.

Come nasce il peso: i voli sono parabole con la gravità vera, il ramo è una molla caricata dall'accelerazione del bacino (`ramo`), gli stinchi
liberi sono pendoli mossi dal ginocchio (`penzola`). Le mani restano ferme sulla corteccia con due ossa e la presa gira attorno al ramo.

Spazio delle clip: x sua sinistra, y negativo in avanti, z in alto. Sul ramo lo zero è la cima della corteccia sotto il bacino; a terra è il
suolo. s_dive, Descend e Fall partono dal ramo e finiscono CADUTA metri più in basso; Climb parte da terra e finisce CADUTA metri più in alto.
Chi le usa sposta il corpo alla fine della clip (`fine` nel file delle schede). L'osso `perch` porta la piega del ramo.

Uso: python clip_sasabonsam.py <pesi.npz> <uscita.npz> [clip,clip...]
"""
import sys

import numpy as np
from clip_piccolo_popolo import chiavi, corpo_da, onda
from movimento import FPS, Moto, X, Y, Z, rot
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.transform import Rotation as Rot

G = 9.81
R = 0.42                                                             # raggio del ramo
CADUTA = 9.55                                                        # dalla cima del ramo al suolo, come in cedar_deep_world.gd
SEDUTO = np.array([0.0, 0.06, 0.40])                                 # bacino quando siede
PRESA = 1.18                                                         # mani sul ramo, metri dal centro
# Il ramo vero (tree_cedar_bough) è storto: dove poggiano le mani il suo asse è spostato avanti o indietro. Metri, misurati sulla mesh.
RAMO_MANO = dict(L=(0.159, 0.451), R=(-0.148, 0.415))                # (scarto dell'asse in y, raggio)
# La presa, misurata sulla pelle: il polso sopra la corteccia e i gradi delle due falangi (dito a, b, c) e delle due del pollice. Le unghie
# toccano il legno senza entrarci.
PRESA_POLSO = 0.06
PRESA_DITA = [[37.0, 32.0, 15.0], [6.0, 6.0, 6.0]]
PRESA_POLLICE = [32.0, -20.0]
LATI = (("L", 1), ("R", -1))
DITA = ("finger_a", "finger_b", "finger_c")


# --- curve ---
def vet(T, *k):
    """Punti (secondi, (a, b, c)) -> (T, 3)."""
    return np.stack([chiavi(T, *[(t, v[i]) for t, v in k]) for i in range(3)], 1)


def tardi(a, s):
    """La stessa curva, s secondi dopo: chi sta in fondo alla catena arriva in ritardo."""
    t = np.arange(len(a)) / FPS
    if a.ndim == 1:
        return np.interp(t - s, t, a)
    return np.stack([np.interp(t - s, t, a[:, i]) for i in range(a.shape[1])], 1)


def tardi_ciclo(a, s):
    n = len(a)
    return np.interp((np.arange(n) - s * FPS) % n, np.arange(n + 1), np.r_[a, a[:1]])


def acc(p, ciclo=False):
    md = "wrap" if ciclo else "nearest"
    p = gaussian_filter1d(p, 1.5, axis=0, mode=md)
    if ciclo:
        q = np.concatenate([p[-2:], p, p[:2]])
        return np.gradient(np.gradient(q, 1 / FPS, axis=0), 1 / FPS, axis=0)[2:-2]
    return np.gradient(np.gradient(p, 1 / FPS, axis=0), 1 / FPS, axis=0)


def ramo(z, preso, hz=1.55, smorza=0.13, cede=0.10, urti=()):
    """Piega del ramo (metri, 0 = carico a riposo): molla con il peso di chi ci sta attaccato, `preso` 0-1. urti: (secondi, metri al secondo)."""
    F = ((1 + acc(z) / G) * preso).clip(0, 3.2)
    F = gaussian_filter1d(F, 2, mode="nearest")
    w, y, v, r, h = 2 * np.pi * hz, 0.0, 0.0, np.empty(len(z)), 1 / FPS / 4
    y = -(np.broadcast_to(preso, (len(z),))[0] - 1) * cede
    for i in range(len(z)):
        r[i] = y
        for t, dv in urti:
            if i == int(t * FPS):
                v += dv
        for _ in range(4):
            v += h * (w * w * (-(F[i] - 1) * cede - y) - 2 * smorza * w * v)
            y += h * v
    return r


def unita(v):
    return v / np.linalg.norm(v, axis=-1, keepdims=True).clip(1e-9)


# --- ossa per direzione ---
def verso(m, nome, d, n, n0):
    """Porta l'osso sulla direzione d; n è la normale del piano dell'arto, n0 la stessa a riposo. I figli seguono."""
    c = m.c
    e1, e3 = c.dir(nome), n0 - (n0 @ c.dir(nome)) * c.dir(nome)
    e3 = e3 / np.linalg.norm(e3)
    A = np.stack([e1, np.cross(e3, e1), e3], 1)
    g1 = unita(d)
    g3 = unita(n - (n * g1).sum(1, keepdims=True) * g1)
    D = np.stack([g1, np.cross(g3, g1), g3], -1) @ A.T
    Q = D @ np.swapaxes(m.D[nome], 1, 2)
    for x in c.sotto(nome):
        m.D[x] = Q @ m.D[x]


def due_ossa(m, a, b, f, meta, polo, tratto=0.995, memoria=False):
    """Direzioni di due ossa che portano la testa di f su meta (T, 3), piegate verso polo."""
    c = m.c
    L1, L2 = np.linalg.norm(c.testa[b] - c.testa[a]), np.linalg.norm(c.testa[f] - c.testa[b])
    da = m.pos(a)
    d = meta - da
    n = np.linalg.norm(d, axis=1, keepdims=True)
    lim = (L1 + L2) * tratto
    n2 = np.where(n > 0.94 * lim, lim - 0.06 * lim * np.exp(-(n - 0.94 * lim) / (0.06 * lim)), n)      # si tende senza lo scatto del ginocchio
    n2 = n2.clip(abs(L1 - L2) * 1.1)
    u = d / n
    p = polo - (polo * u).sum(1, keepdims=True) * u
    for i in range(1, len(p)) if memoria else ():                    # il piano dell'arto ha memoria: quando il polo è ambiguo non salta
        q = p[i - 1] * 0.86 + p[i] * 0.14
        q -= (q @ u[i]) * u[i]
        p[i] = q / max(np.linalg.norm(q), 1e-6)
    p = unita(p)
    k = (L1**2 - L2**2 + n2**2) / (2 * n2)
    h = np.sqrt((L1**2 - k**2).clip(0))
    g = u * k + p * h
    return unita(g), unita(u * n2 - g), np.cross(u, p)


def mano_verso(m, lato, dita, palmo, w=1.0):
    """Orienta la mano: dove vanno le dita e dove guarda il palmo (T, 3)."""
    s = 1 if lato == "L" else -1
    f0, p0 = -Z, -s * X
    A = np.stack([f0, p0, np.cross(f0, p0)], 1)
    f = unita(np.broadcast_to(dita, (m.T, 3)))
    p = np.broadcast_to(palmo, (m.T, 3))
    p = unita(p - (p * f).sum(1, keepdims=True) * f)
    D = np.stack([f, p, np.cross(f, p)], -1) @ A.T
    nome = f"hand.{lato}"
    r = Rot.from_matrix(D @ np.swapaxes(m.D[nome], 1, 2)).as_rotvec()
    for i in range(1, m.T):                                          # oltre mezzo giro si continua dalla stessa parte
        a = np.linalg.norm(r[i])
        if a > 1e-6:
            r[i] = min((r[i] + r[i] / a * 2 * np.pi * j for j in (-1, 0, 1)), key=lambda v: np.linalg.norm(v - r[i - 1]))
    r = r * np.broadcast_to(np.asarray(w, float), (m.T,))[:, None]
    # metà della torsione va all'avambraccio, altrimenti il polso si strizza
    av = f"forearm.{lato}"
    e = (m.D[av] @ m.c.dir(av)[:, None])[..., 0]
    tors = (r * e).sum(1, keepdims=True) * e * 0.5
    Q1, Q = Rot.from_rotvec(tors).as_matrix(), Rot.from_rotvec(r).as_matrix()
    m.D[av] = Q1 @ m.D[av]
    for x in m.c.sotto(nome):
        m.D[x] = Q @ m.D[x]


def chiudi_dita(m, lato, gradi, pollice=None, ventaglio=0.0, seconda=None):
    """Dita che si chiudono verso il palmo; ogni dito arriva un attimo dopo il vicino. gradi: (T,) o (T, 3), uno per dito;
    seconda: gradi dell'ultima falange, se non segue la prima."""
    s = 1 if lato == "L" else -1
    g = np.asarray(gradi, float)
    g = np.broadcast_to(g if g.ndim == 2 else np.broadcast_to(g, (m.T,))[:, None], (m.T, 3))
    g2 = g * 0.85 if seconda is None else np.broadcast_to(np.asarray(seconda, float), (m.T, 3))
    for i, d in enumerate(DITA):
        m.aggiungi_locale(f"{d}1.{lato}", s * Y, tardi(g[:, i], 0.025 * i))
        m.aggiungi_locale(f"{d}2.{lato}", s * Y, tardi(g2[:, i], 0.025 * i))
        m.aggiungi_locale(f"{d}1.{lato}", s * X, (i - 1) * np.asarray(ventaglio, float))
    p = g[:, :1] * [0.49, 0.7] if pollice is None else np.broadcast_to(np.asarray(pollice, float), (m.T, 2))
    m.aggiungi_locale(f"thumb_1.{lato}", s * Y, -p[:, 0])
    m.aggiungi_locale(f"thumb_2.{lato}", s * Y, -p[:, 1])


def uncini(m, lato, apre):
    """Uncini del piede: positivo aperti (in su e in fuori), negativo chiusi verso la pianta."""
    s = 1 if lato == "L" else -1
    g = np.broadcast_to(np.asarray(apre, float), (m.T,))
    m.aggiungi_locale(f"hook_mid.{lato}", X, -g)
    m.aggiungi_locale(f"hook_out.{lato}", unita(np.array([0.82, s * -0.57, 0.0])), -tardi(g, 0.03) * 0.9)
    m.aggiungi_locale(f"hook_out.{lato}", Z, s * tardi(g, 0.03) * 0.35)
    m.aggiungi_locale(f"hook_back.{lato}", X, tardi(g, 0.05) * 0.8)


def testa(m, su_giu, gira=0.0, inclina=0.0, w=1.0):
    """Sguardo assoluto: gradi verso il basso, verso la sua sinistra, orecchio verso la spalla. Il collo fa metà strada."""
    un = np.ones(m.T)
    D = rot(Z, gira * un) @ rot(X, su_giu * un) @ rot(Y, inclina * un)
    for nome, k in (("neck", 0.5), ("head", 1.0)):
        Q = Rot.from_rotvec(Rot.from_matrix(D @ np.swapaxes(m.D[nome], 1, 2)).as_rotvec() * k * w).as_matrix()
        for x in m.c.sotto(nome):
            m.D[x] = Q @ m.D[x]


def tronco(m, bacino, schiena=0.0, petto=0.0, gira=0.0, inclina=0.0):
    """Piega in avanti (gradi) di bacino, schiena e petto; gira e inclina si dividono sui tre."""
    un = np.ones(m.T)
    for nome, p, q in (("hips", bacino, 0.35), ("spine", schiena, 0.3), ("chest", petto, 0.35)):
        m.aggiungi(nome, X, p * un)
        m.aggiungi(nome, Z, gira * un * q)
        m.aggiungi(nome, Y, inclina * un * q)


def spalle(m, su=0.0, avanti=0.0, solo="LR"):
    for lato, s in LATI:
        if lato in solo:
            m.aggiungi(f"shoulder.{lato}", Y, -s * np.broadcast_to(np.asarray(su, float), (m.T,)))
            m.aggiungi(f"shoulder.{lato}", Z, -s * np.broadcast_to(np.asarray(avanti, float), (m.T,)))


# --- braccia ---
POLI = np.array([[-90, 0.75, 0.75, 0.05], [-35, 0.7, 0.55, 0.45], [5, 0.45, 0.2, 0.9], [35, 0.9, -0.25, 0.4], [62, 1.0, -0.3, 0.05], [90, 1.0, -0.35, 0.0]])


def braccio(m, lato, polso, polo=None):
    s = 1 if lato == "L" else -1
    a, b, f = (f"{x}.{lato}" for x in ("upper_arm", "forearm", "hand"))
    c = m.c
    if polo is None:                                                 # gomito scelto dall'altezza della mano: dietro in basso, in alto a metà, fuori in alto
        u = unita(polso - m.pos(a))
        e = gaussian_filter1d(np.degrees(np.arcsin(u[:, 2].clip(-1, 1))), 2, mode="nearest")
        polo = np.stack([np.interp(e, POLI[:, 0], POLI[:, i]) for i in (1, 2, 3)], 1) * [s, 1, 1]
    else:
        polo = np.broadcast_to(np.asarray(polo, float) * [s, 1, 1], (m.T, 3))
    d1, d2, n = due_ossa(m, a, b, f, polso, polo, memoria=not getattr(m, "gira_da_capo", False))
    u0 = unita(c.testa[f] - c.testa[a])
    p0 = c.testa[b] - c.testa[a]
    p0 = unita(p0 - (p0 @ u0) * u0)
    n0 = np.cross(u0, p0)
    verso(m, a, d1, n, n0)
    verso(m, b, d2, n, n0)


def presa_ramo(m, lato, perch, x=PRESA, w=None, libero=None):
    """Mano sulla corteccia. La presa gira attorno al ramo secondo da dove tira il braccio. w (T,): 1 sul ramo, 0 su `libero`:
    dict(polso, dita, palmo, chiude)."""
    s = 1 if lato == "L" else -1
    storto, raggio = RAMO_MANO[lato]
    sp = m.pos(f"upper_arm.{lato}")
    asse = np.stack([np.full(m.T, s * x), np.full(m.T, storto), perch - R], 1)
    d = sp - asse
    fi = np.degrees(np.arctan2(d[:, 1] + 0.35, d[:, 2]))             # 0 spalla sopra, 90 dietro, 180 sotto
    fi = np.where(fi < -90, fi + 360, fi)
    gira = np.interp(fi, [-20, 20, 100, 180, 230], [0, 8, 60, 92, 100])
    gira = gaussian_filter1d(gira, 3, mode="nearest")
    Q = rot(X, -gira)
    polso = asse + (Q @ np.array([0, 0.34, raggio + PRESA_POLSO]))
    dita, palmo = Q @ (-Y + 0.05 * Z), Q @ -Z
    chiude, seconda = (np.tile(g, (m.T, 1)) for g in PRESA_DITA)
    poll = np.tile(PRESA_POLLICE, (m.T, 1))
    if w is not None:
        k = np.asarray(w, float)[:, None]
        polso = libero["polso"] * (1 - k) + polso * k
        dita = unita(np.broadcast_to(libero["dita"], (m.T, 3))) * (1 - k) + dita * k
        palmo = unita(np.broadcast_to(libero["palmo"], (m.T, 3)) * [1, 1, 1]) * (1 - k) + palmo * k
        lib = np.broadcast_to(np.asarray(libero["chiude"], float), (m.T,))[:, None]
        chiude, seconda = lib * (1 - k) + chiude * k, lib * 0.85 * (1 - k) + seconda * k
        poll = lib * [0.42, 0.6] * (1 - k) + poll * k
    braccio(m, lato, polso)
    mano_verso(m, lato, dita, palmo)
    chiudi_dita(m, lato, chiude, poll, seconda=seconda)


# --- gambe ---
def penzola(ginocchio, L, riposo, hz=None, smorza=0.10, ciclo=False, freno=None, limite=(-1.75, 0.35), inizio=None):
    """Stinco libero: pendolo nel piano avanti-dietro mosso dall'accelerazione del ginocchio. Angolo 0 dritto in giù, negativo piede indietro.

    riposo (T,) angolo a muscoli tesi; hz rigidezza dei muscoli (None: solo gravità); freno (T,) smorzamento in più."""
    a = acc(ginocchio, ciclo).clip(-60, 60)
    T = len(a)
    riposo = np.broadcast_to(np.asarray(riposo, float), (T,))
    k = np.broadcast_to(np.asarray(0.0 if hz is None else (2 * np.pi * np.asarray(hz, float)) ** 2, float), (T,))
    fr = np.broadcast_to(np.asarray(smorza if freno is None else smorza + freno, float), (T,))
    th, v, h, r = riposo[0] if inizio is None else inizio, 0.0, 1 / FPS / 4, np.empty(T)
    for giro in range(5 if ciclo else 1):
        for i in range(T):
            r[i] = th
            w = np.sqrt(G / L + k[i])
            for _ in range(4):
                g = (G + a[i, 2]) / L
                rip = -g * np.sin(th) - a[i, 1] / L * -np.cos(th) - k[i] * (th - riposo[i]) + (G / L) * np.sin(riposo[i]) * (k[i] == 0)
                rip -= 260 * max(0, th - limite[1]) - 260 * max(0, limite[0] - th)
                v += h * (rip - 2 * fr[i] * w * v)
                th += h * v
    return gaussian_filter1d(r, 1.5, mode="wrap" if ciclo else "nearest")


def dir_gamba(ang, fuori=0.0, s=1):
    """Direzione nel mondo da angolo (radianti, positivo in avanti) e apertura laterale (gradi)."""
    ang = np.asarray(ang, float)
    f = np.radians(fuori)
    return np.stack([s * np.sin(f) * np.ones_like(ang), -np.sin(ang) * np.cos(f), -np.cos(ang) * np.cos(f)], -1)


def gamba(m, lato, d1, d2, piede, piega=0.0):
    """Coscia e stinco per direzioni; piede in gradi verso il basso rispetto all'orizzonte (0 suola in piano)."""
    lat = (m.D["hips"] @ X[:, None])[..., 0]
    s = 1 if lato == "L" else -1
    lat = unita(lat + 0.25 * np.stack([np.zeros(m.T), s * d1[:, 0] * 2, np.zeros(m.T)], 1))
    verso(m, f"thigh.{lato}", d1, lat, X)
    verso(m, f"shin.{lato}", d2, lat, X)
    e = np.degrees(np.arctan2(lat[:, 1], lat[:, 0]))
    D = rot(Z, e) @ rot(X, np.broadcast_to(np.asarray(piede, float), (m.T,)))
    Q = D @ np.swapaxes(m.D[f"foot.{lato}"], 1, 2)
    for x in m.c.sotto(f"foot.{lato}"):
        m.D[x] = Q @ m.D[x]


def gamba_a(m, lato, caviglia, fuori=0.12):
    """Direzioni delle due ossa che portano la caviglia nel punto dato, ginocchio in avanti."""
    s = 1 if lato == "L" else -1
    av = (m.D["hips"] @ -Y[:, None])[..., 0]
    av = unita(av * [1, 1, 0.3] + [s * fuori * 2, -0.6, 0.12])
    d1, d2, _ = due_ossa(m, f"thigh.{lato}", f"shin.{lato}", f"foot.{lato}", caviglia, av)
    return d1, d2


def mescola(a, b, w):
    w = np.asarray(w, float)[:, None]
    return unita(a * (1 - w) + b * w)


def stinco(m, lato):
    return float(np.linalg.norm(m.c.testa[f"foot.{lato}"] - m.c.testa[f"shin.{lato}"])) * 1.12


# --- posa seduta e legami col ramo ---
def nuovo(c, secondi, ciclo=False):
    m = Moto(c, int(round(secondi * FPS)) + (not ciclo))
    m.gira_da_capo = ciclo
    m.perch = np.zeros(m.T)
    return m


def fuori_dal_ramo(m, lato, gin, th, quota, ciclo):
    """Lo stinco che si piega sotto il ramo resta davanti alla corteccia: si apre quanto basta, mai attraverso il legno."""
    L = np.linalg.norm(m.c.testa[f"foot.{lato}"] - m.c.testa[f"shin.{lato}"])
    asse = np.stack([np.zeros(m.T), (m.perch if isinstance(quota, str) else quota) - R], 1)
    r = th.copy()
    for i in range(m.T):
        for _ in range(90):
            d = np.array([-np.sin(r[i]), -np.cos(r[i])])
            p = gin[i, 1:] + d * np.linspace(0.25, L + 0.22, 7)[:, None]
            tacco = gin[i, 1:] + d * (L + 0.18) + np.array([0.36, 0.12])
            if min(np.linalg.norm(p - asse[i], axis=1).min() - 0.17, np.linalg.norm(tacco - asse[i]) - 0.06) > R:
                break
            r[i] += 0.02
    extra = r - th
    largo = np.maximum(gaussian_filter1d(extra, 5, mode="wrap" if ciclo else "nearest"), 0)
    return th + np.maximum(gaussian_filter1d(np.maximum(extra, largo), 2.5, mode="wrap" if ciclo else "nearest"), 0)


def gambe_pendenti(m, coscia, fuori, ciclo=False, riposo=-0.10, hz=None, smorza=0.12, freno=None, piede=38.0, sfasa=0.0, inizio=None, ramo_c="perch"):
    """Cosce guidate (gradi in avanti dalla verticale), stinchi e piedi che seguono da soli. Torna gli angoli degli stinchi."""
    r = {}
    for i, (lato, s) in enumerate(LATI):
        q = np.broadcast_to(np.asarray(coscia[i] if isinstance(coscia, (tuple, list)) else coscia, float), (m.T,))
        d1 = dir_gamba(np.radians(q), fuori, s)
        L1 = np.linalg.norm(m.c.testa[f"shin.{lato}"] - m.c.testa[f"thigh.{lato}"])
        gin = m.pos(f"thigh.{lato}") + d1 * L1
        th = penzola(gin, stinco(m, lato), np.asarray(riposo, float) + sfasa * s, hz, smorza, ciclo, freno, inizio=None if inizio is None else inizio[i])
        if ramo_c is not None:
            th = fuori_dal_ramo(m, lato, gin, th, ramo_c, ciclo)
        r[lato] = (d1, dir_gamba(th, fuori * 0.35, s), piede - np.degrees(th) * 0.8, th)
    return r


def stampa_gambe(m, g, apre):
    for i, (lato, s) in enumerate(LATI):
        d1, d2, p = g[lato][:3]
        gamba(m, lato, d1, d2, p)
        uncini(m, lato, apre[i] if isinstance(apre, (tuple, list)) else apre)


def finisci(m, ciclo, liscia=1.0):
    m.liscia(liscia, ossa=[n for n in m.c.nomi if n not in ("root", "perch")], ciclo=ciclo)
    m.ciclo = ciclo
    return m


COSCIA = 52.0                                                        # gradi in avanti quando siede
FUORI = 13.0


def seduto(m, dy=0.0, dz=0.0, preso=1.0, urti=(), pieghe=(-14, 24, 22), extra=(0, 0, 0), gira=0.0, inclina=0.0):
    """Bacino sul ramo e schiena curva. dy, dz: spostamento del bacino rispetto alla posa seduta."""
    p = SEDUTO + np.stack([np.zeros(m.T), dy * np.ones(m.T), dz * np.ones(m.T)], 1)
    m.perch = ramo(p[:, 2], np.ones(m.T) * preso, urti=urti)
    m.bacino = p + np.stack([np.zeros(m.T), np.zeros(m.T), m.perch], 1)
    tronco(m, *(a + e for a, e in zip(pieghe, extra)), gira=gira, inclina=inclina)


# ======================== sul ramo ========================
def perch_idle(c):
    """Guardia: 10 s di immobilità. Si muovono solo testa e uncini; il respiro è lento e le gambe pendono appena in ritardo."""
    m = nuovo(c, 10.0, True)
    T = m.T
    r = onda(T, 3, 0.0)
    seduto(m, dy=0.012 * onda(T, 1, 0.1), dz=0.006 * r, extra=(0.4 * r, 0.8 * r, 1.6 * tardi_ciclo(r, 0.1)), inclina=1.2 * onda(T, 1, 0.3))
    m.perch = 0.010 * onda(T, 3, 0.45) + 0.006 * onda(T, 1, 0.2)
    m.bacino[:, 2] = SEDUTO[2] + 0.006 * r + m.perch
    spalle(m, su=1.6 * tardi_ciclo(r, 0.15))
    # sguardo: gira svelto, si ferma, ascolta
    gira = chiavi(T, (0, 0), (1.5, 0), (1.95, 27), (3.6, 29), (4.15, 6), (5.3, 5), (5.85, -31), (7.7, -33), (8.4, 0), (10, 0))
    giu = chiavi(T, (0, 24), (1.5, 24), (1.95, 32), (3.6, 30), (4.15, 16), (5.3, 15), (5.85, 34), (7.7, 36), (8.4, 24), (10, 24))
    tilt = chiavi(T, (0, 0), (2.6, 0), (2.95, 11), (3.6, 11), (4.15, 0), (6.6, 0), (6.95, -9), (7.7, -9), (8.4, 0), (10, 0))
    testa(m, giu + 0.8 * r, gira, tilt)
    for lato, s in LATI:
        presa_ramo(m, lato, m.perch)
    g = gambe_pendenti(m, (COSCIA + 1.2 * onda(T, 2, 0.05), COSCIA - 3 + 1.0 * onda(T, 2, 0.42)), FUORI, ciclo=True, sfasa=0.03, smorza=0.05, hz=0.15)
    a = chiavi(T, (0, 0), (2.9, 0), (3.15, 24), (3.5, -8), (3.9, 0), (7.0, 0), (7.2, 10), (7.45, 0), (10, 0)) + 3 * r
    b = chiavi(T, (0, 0), (0.7, 0), (0.95, 16), (1.4, 0), (6.2, 0), (6.45, 26), (6.9, -10), (7.4, 0), (10, 0)) + 3 * onda(T, 3, 0.4)
    stampa_gambe(m, g, (a, b))
    return finisci(m, True)


AGGUATO = dict(dy=-0.10, dz=0.05, extra=(12, 9, 6), coscia=60.0, giu=40.0, apre=40.0)


def agguato_posa(m, w):
    """Quanto è entrato nell'agguato, 0-1: petto basso, testa ferma sulla preda, uncini aperti."""
    a = AGGUATO
    seduto(m, dy=a["dy"] * w, dz=a["dz"] * w, extra=tuple(e * w for e in a["extra"]))


def ambush(c):
    """Ha visto la preda: le gambe smettono di dondolare, il petto scende tra le braccia, gli uncini si aprono uno a uno. Poi più nulla."""
    m = nuovo(c, 1.8)
    T = m.T
    w = chiavi(T, (0, 0), (0.22, 0), (1.25, 1.03), (1.6, 1), (1.8, 1))
    agguato_posa(m, w)
    spalle(m, su=9 * w)
    testa(m, chiavi(T, (0, 24), (0.10, 24), (0.38, 44), (1.8, AGGUATO["giu"])), 0, chiavi(T, (0, 0), (0.12, 0), (0.4, 7), (0.9, 0), (1.8, 0)))
    for lato, _ in LATI:
        presa_ramo(m, lato, m.perch)
    cos = COSCIA + (AGGUATO["coscia"] - COSCIA) * tardi(w, 0.05)
    g = gambe_pendenti(m, (cos, cos - 3 * (1 - w)), FUORI, hz=0.15 + 0.9 * w, freno=0.7 * w, sfasa=0.03)
    stampa_gambe(m, g, (chiavi(T, (0, 0), (0.55, 0), (1.0, 46), (1.8, AGGUATO["apre"])), chiavi(T, (0, 0), (0.75, 0), (1.25, 46), (1.8, AGGUATO["apre"]))))
    return finisci(m, False)


def ambush_idle(c):
    """La quiete prima del colpo: solo un filo di respiro e la tensione negli uncini."""
    m = nuovo(c, 5.0, True)
    T = m.T
    r = onda(T, 1)
    a = AGGUATO
    seduto(m, dy=a["dy"], dz=a["dz"], extra=(12 + 0.15 * r, 9 + 0.35 * r, 6 + 0.6 * r))
    m.perch[:] = 0
    m.bacino = np.repeat((SEDUTO + [0, a["dy"], a["dz"]])[None], T, 0)
    spalle(m, su=9 + 0.6 * r)
    testa(m, a["giu"] + 0.25 * r, 0.6 * onda(T, 1, 0.3))
    for lato, _ in LATI:
        presa_ramo(m, lato, m.perch)
    g = gambe_pendenti(m, a["coscia"], FUORI, ciclo=True, hz=1.05, freno=0.7)
    s = chiavi(T, (0, 0), (1.7, 0), (1.82, 5), (2.1, 0), (3.6, 0), (3.7, -4), (4.0, 0), (5, 0))
    stampa_gambe(m, g, (a["apre"] + s, a["apre"] - s))
    return finisci(m, True)


def perch_hit(c):
    """Colpo ai piedi: ritira le gambe di scatto, si aggrappa e il ramo trema; le gambe ricadono e dondolano."""
    m = nuovo(c, 1.9)
    T = m.T
    w = chiavi(T, (0, 0), (0.11, 1), (0.42, 0.86), (0.95, 0.12), (1.3, 0), (1.9, 0))
    seduto(m, dy=0.13 * w, dz=0.10 * tardi(w, 0.02), extra=(-7 * w, 15 * tardi(w, 0.03), 17 * tardi(w, 0.05)), urti=((0.05, -1.3), (0.17, 0.8)), gira=9 * tardi(w, 0.04))
    spalle(m, su=20 * tardi(w, 0.02))
    t = tardi(w, 0.05)
    testa(m, 24 + 16 * t - 10 * chiavi(T, (0, 0), (0.05, 1), (0.15, 0), (1.9, 0)), 13 * t, -12 * t)
    for lato, _ in LATI:
        presa_ramo(m, lato, m.perch)
    q = chiavi(T, (0, COSCIA), (0.10, 112), (0.40, 106), (0.80, 58), (1.1, COSCIA - 2), (1.9, COSCIA))
    g = gambe_pendenti(m, (q, tardi(q, 0.045) - 3), FUORI, riposo=chiavi(T, (0, -0.10), (0.1, -0.45), (0.42, -0.40), (0.7, -0.10), (1.9, -0.10)),
                       hz=chiavi(T, (0, 3.2), (0.45, 2.4), (0.65, 0.2), (1.9, 0.15)), freno=chiavi(T, (0, 0.5), (0.5, 0.3), (0.7, 0), (1.9, 0.05)), piede=30)
    a = chiavi(T, (0, 0), (0.08, -34), (0.5, -26), (0.9, 10), (1.3, 0), (1.9, 0))
    stampa_gambe(m, g, (a, tardi(a, 0.04)))
    return finisci(m, False, 0.9)


def scivola(T, k):
    """Bacino da punti (secondi, avanti, alto) rispetto alla cima del ramo."""
    k = np.array(k, float)
    return np.stack([np.zeros(T), -chiavi(T, *zip(k[:, 0], k[:, 1])), chiavi(T, *zip(k[:, 0], k[:, 2]))], 1)


APPESO = -5.10                                                       # bacino con le braccia tese sotto il ramo
PENDE = 1.30                                                         # secondi in cui resta appeso prima di tirarsi su: è il momento di Wren


def dopo(*punti, da=1.18):
    """Chiavi scritte come se risalisse subito: quelle dopo `da` aspettano che abbia finito di pendere."""
    return tuple((t if t <= da else t + PENDE, *v) for t, *v in punti)


def s_grab(c):
    """Presa. 1,1 s di preparazione: si gela, si raccoglie, poi scivola giù e le gambe scendono dritte; gli uncini si chiudono; se stringono il vuoto
    pende dalle braccia, dondola e fruga con i piedi a portata di lama; poi raccoglie le gambe, si strappa su e risale.

    Il colpo è a 1,1 s; il ramo prende tutto il peso nello stesso istante."""
    fine = 3.9 + PENDE
    m = nuovo(c, fine)
    T = m.T
    t0, giu = 0.42, 0.68                                             # si lancia verso il basso spingendo con le braccia
    v0 = (0.50 - APPESO - 0.14 - 0.5 * G * giu**2) / giu
    cad = [(t0 + u, 0.42 + 0.22 * min(u / 0.3, 1) - 0.60 * max(u - 0.3, 0), 0.50 - v0 * u - 0.5 * G * u * u) for u in np.arange(0.0, giu - 0.02, 0.04)]
    # appeso: il peso rimbalza sulle braccia, dondola avanti e indietro e si affloscia un'ultima volta prima dello strappo
    pende = [(1.17, 0.27, APPESO - 0.05), (1.32, 0.10, APPESO + 0.09), (1.56, -0.12, APPESO - 0.02), (1.86, -0.02, APPESO + 0.035), (2.16, 0.17, APPESO + 0.0), (2.42, 0.10, APPESO + 0.01),
             (2.62, -0.02, APPESO - 0.07)]
    m.bacino = scivola(T, [(0, -0.06, 0.40), (0.12, -0.06, 0.40), (0.29, -0.20, 0.56), (0.36, 0.16, 0.60), *cad, (1.10, 0.34, APPESO + 0.14), *pende,
                           *dopo((1.52, 0.05, APPESO + 0.32), (1.72, 0.42, APPESO + 1.15), (2.05, 0.72, -2.2), (2.35, 0.66, -0.55), (2.62, 0.44, 0.42), (2.85, 0.10, 0.56), (3.1, -0.08, 0.43),
                                 (3.4, -0.06, 0.40), (3.9, -0.06, 0.40))])
    att = chiavi(T, (0, 1), (0.40, 1), (0.52, 0.15), (0.98, 0.1), (1.10, 1), (fine, 1))
    m.perch = ramo(m.bacino[:, 2], att, cede=0.115, urti=((1.10, -0.9), (1.36 + PENDE, -0.5)))
    segue = chiavi(T, (0, 1), (0.42, 1), (0.6, 0), (1.05, 0), (1.2, 0.8), (fine, 1))
    m.bacino[:, 2] += m.perch * segue
    onda = chiavi(T, (0, 0), (1.18, 0), (1.52, 1), (2.10, -0.8), (2.55, 0.35), (2.85, 0), (fine, 0))   # il dondolio, uno per tutto il corpo
    bac = chiavi(T, *dopo((0, -14), (0.12, -14), (0.34, 6), (0.52, -4), (0.75, -16), (1.10, -4), (1.35, 4), (1.72, -24), (2.05, -18), (2.35, 10), (2.62, 14), (2.95, -10), (3.4, -14), (3.9, -14)))
    tronco(m, bac + 5 * onda, chiavi(T, *dopo((0, 24), (0.34, 36), (0.6, 14), (1.10, -4), (1.35, 6), (1.72, 26), (2.35, 30), (2.7, 34), (3.2, 24), (3.9, 24))) - 4 * tardi(onda, 0.05),
           tardi(chiavi(T, *dopo((0, 22), (0.34, 32), (0.6, 12), (1.10, -6), (1.35, 4), (1.72, 22), (2.35, 30), (2.7, 32), (3.2, 22), (3.9, 22))), 0.03) - 5 * tardi(onda, 0.09))
    spalle(m, su=chiavi(T, *dopo((0, 0), (0.34, 12), (0.6, 10), (0.9, 34), (1.10, 46), (1.6, 40), (2.2, 22), (2.7, 10), (3.3, 0), (3.9, 0))))
    cerca = chiavi(T, (0, 0), (1.25, 0), (1.62, 1), (1.85, 0.9), (2.22, -0.8), (2.42, -0.7), (2.80, 0), (fine, 0))    # cerca Wren tra i suoi piedi
    testa(m, chiavi(T, *dopo((0, 24), (0.10, 42), (0.40, 46), (0.8, 56), (1.12, 62), (1.3, 50), (1.7, 40), (2.2, 34), (2.7, 30), (3.3, 24), (3.9, 24))), 17 * cerca, -8 * tardi(cerca, 0.06))
    for lato, _ in LATI:
        presa_ramo(m, lato, m.perch)
    # gambe: si raccolgono, si distendono dritte come funi, si chiudono, frugano a vuoto e risalgono
    tesa = chiavi(T, (0, 0), (0.44, 0), (0.80, 1), (1.18, 1), (1.45, 0.72), (2.42, 0.72), (2.72, 0), (fine, 0))
    q = chiavi(T, *dopo((0, COSCIA), (0.12, 58), (0.36, 96), (0.46, 92), (0.80, 8), (1.10, -2), (1.18, 0), (1.22, 2), (1.42, 74), (1.75, 104), (2.2, 98), (2.6, 78), (2.95, 58), (3.4, COSCIA), (3.9, COSCIA)))
    rip = chiavi(T, *dopo((0, -0.10), (0.12, -0.12), (0.36, -1.0), (0.46, -0.9), (0.80, 0.0), (1.18, 0.0), (1.22, -0.05), (1.42, -1.05), (1.8, -1.2), (2.5, -0.8), (2.8, -0.2), (3.9, -0.10)))
    passo = chiavi(T, (0, 0), (1.25, 0), (1.55, 1), (1.95, -0.8), (2.30, 0.6), (2.62, 0), (fine, 0))                    # un piede fruga avanti mentre l'altro torna
    g = gambe_pendenti(m, (q + 12 * passo - 5 * onda, tardi(q, 0.02) - 11 * tardi(passo, 0.05) - 5 * onda), 9.0, riposo=rip,
                       hz=chiavi(T, *dopo((0, 0.8), (0.3, 3.0), (1.3, 3.4), (1.9, 2.6), (2.6, 1.4), (2.95, 0.2), (3.9, 0.15))),
                       freno=chiavi(T, *dopo((0, 0.6), (1.9, 0.5), (2.7, 0.25), (3.0, 0.0), (3.9, 0.06))))
    for i, (lato, s) in enumerate(LATI):                             # nella discesa le gambe sono due funi parallele
        d1, d2, p, th = g[lato]
        fruga = np.radians(13 * tardi(passo, 0.05 * i) * (1 - 2 * i) + 7 * tardi(onda, 0.08))
        dritta = dir_gamba(0.02 + fruga, 4.0, 1) * [s, 1, 1]
        stinco = dir_gamba(0.02 + tardi(fruga, 0.10) * 1.1, 4.0, 1) * [s, 1, 1]
        w = tesa * 0.92
        g[lato] = (mescola(d1, dritta, w), mescola(d2, stinco, w),
                   p * (1 - tesa) + tesa * chiavi(T, (0, 20), (0.95, 20), (1.10, 40), (1.22, 66), (1.55, 44), (1.95, 58), (2.30, 42), (2.62, 56), (fine, 40)), th)
    # uncini: chiusi sul vuoto, si riaprono e stringono ancora due volte
    a = chiavi(T, *dopo((0, 0), (0.10, 0), (0.34, 48), (0.95, 58), (1.09, 62), (1.17, -58)), (1.40, -50), (1.64, 26), (1.78, 30), (1.90, -52), (2.06, -46), (2.28, 14), (2.42, -48),
               *dopo((1.35, -48), (2.4, -44), (2.9, -6), (3.3, 0), (3.9, 0)))
    stampa_gambe(m, g, (a, tardi(a, 0.07)))
    return finisci(m, False, 0.9)


# ======================== tra ramo e terra ========================
CROUCH = dict(giu=0.42, piega=(24, 12, 8))                           # posa a terra: impacciato, mani vicine al suolo


def caviglia_ferma(c, lato, x=0.0, y=0.0, z=0.0):
    s = 1 if lato == "L" else -1
    return c.testa[f"foot.{lato}"] + [s * x, y, z]


def terra_mani(m, k=1.0, dove=(0.22, 0.42, 1.35), sfasa=None):
    """Braccia lunghe davanti al corpo, polsi bassi. dove: (fuori dalla spalla, avanti, quota)."""
    r = {}
    for i, (lato, s) in enumerate(LATI):
        sp = m.pos(f"upper_arm.{lato}")
        r[lato] = np.stack([sp[:, 0] + s * dove[0], sp[:, 1] - dove[1], np.full(m.T, dove[2])], 1)
    return r


def libere(m, polsi, chiude=26.0, dita=None, palmo=None, polo=(0.65, 0.7, 0.1)):
    """Braccia senza presa: polso nel punto dato, dita che cadono in giù, palmo verso il corpo."""
    for lato, s in LATI:
        braccio(m, lato, polsi[lato], polo)
        f = np.array([0.0, -0.35, -1.0]) if dita is None else dita
        p = np.array([-1.0, 0.5, 0.0]) if palmo is None else palmo
        mano_verso(m, lato, np.asarray(f, float) * [s, 1, 1], np.asarray(p, float) * [s, 1, 1], 0.85)
        chiudi_dita(m, lato, chiude)


def atterra(T, t0, z0, dy0, hz, zeta, meta):
    """Dopo l'urto: altezza del bacino come molla smorzata che parte alla velocità di caduta. Torna z (T,)."""
    t = (np.arange(T) / FPS - t0).clip(0)
    w = 2 * np.pi * hz
    wd = w * np.sqrt(1 - zeta**2)
    a = z0 - meta
    b = (dy0 + zeta * w * a) / wd
    return meta + np.exp(-zeta * w * t) * (a * np.cos(wd * t) + b * np.sin(wd * t))


def ground_stance(m, w=1.0):
    p = CROUCH["piega"]
    return tuple(a * w for a in p)


def s_dive(c):
    """Picchiata. 0,6 s: si raccoglie contro il ramo con gli uncini piantati; si lascia cadere a piedi avanti; atterra piegato e batte le mani a terra."""
    c_ = c
    hR = c_.testa["hips"][2]
    m = nuovo(c, 3.6)
    T = m.T
    t = np.arange(T) / FPS
    via, z0, y0, vz, vy = 0.62, 0.78, 0.42, 0.5, 2.35
    zc = hR - 0.05 - CADUTA                                          # quota del bacino quando i piedi toccano
    cade = (vz + np.sqrt(vz**2 + 2 * G * (z0 - zc))) / G
    tocca = via + cade
    prima = scivola(T, [(0, -0.06, 0.40), (0.10, -0.06, 0.40), (0.42, -0.30, 0.66), (0.52, -0.02, 0.70), (via, y0, z0), (via + 0.1, y0 + 0.1 * vy, z0 + 0.1 * vz)])
    u = (t - via).clip(0)
    volo = np.stack([np.zeros(T), -(y0 + vy * np.minimum(u, cade)), z0 + vz * u - 0.5 * G * u * u], 1)
    vimp = vz - G * cade
    fine_y = y0 + vy * cade
    suolo = hR - CROUCH["giu"] - CADUTA
    dopo_z = np.maximum(atterra(T, tocca, zc, vimp, 1.12, 0.62, suolo - 0.75), 1.02 - CADUTA)
    sale = chiavi(T, (0, 0), (tocca + 0.50, 0), (tocca + 1.45, 1), (3.6, 1))
    dopo_z = dopo_z * (1 - sale) + suolo * sale
    dopo_z = np.where(t > tocca, gaussian_filter1d(dopo_z, 1.2, mode="nearest"), dopo_z)
    scorre = 0.55 * (1 - np.exp(-5 * (t - tocca).clip(0)))
    dopo = np.stack([np.zeros(T), -(fine_y + scorre), dopo_z], 1)
    m.bacino = np.where((t < via)[:, None], prima, np.where((t < tocca)[:, None], volo, dopo))
    m.perch = ramo(m.bacino[:, 2], chiavi(T, (0, 1), (via - 0.04, 1), (via + 0.03, 0), (3.6, 0)), cede=0.11, urti=((0.40, -0.5), (via - 0.02, -1.1)))
    m.bacino[:, 2] += m.perch * chiavi(T, (0, 1), (via - 0.05, 1), (via + 0.12, 0), (3.6, 0))
    tk = tocca
    tronco(m, chiavi(T, (0, -14), (0.1, -14), (0.44, 26), (via, 16), (via + 0.45, -16), (tk, -8), (tk + 0.2, 34), (tk + 0.55, 38), (tk + 1.45, 24), (3.6, 24)),
           chiavi(T, (0, 24), (0.44, 34), (via + 0.4, 4), (tk, 10), (tk + 0.24, 32), (tk + 0.55, 30), (tk + 1.45, 12), (3.6, 12)),
           chiavi(T, (0, 22), (0.44, 26), (via + 0.4, 0), (tk, 8), (tk + 0.27, 26), (tk + 0.6, 22), (tk + 1.5, 8), (3.6, 8)))
    spalle(m, su=chiavi(T, (0, 0), (0.42, 16), (via + 0.5, 30), (tk, 26), (tk + 0.25, 10), (tk + 1.4, 0), (3.6, 0)))
    testa(m, chiavi(T, (0, 24), (0.08, 44), (0.5, 48), (via + 0.5, 46), (tk, 34), (tk + 0.2, 24), (tk + 0.45, -4), (tk + 1.4, 6), (3.6, 6)))
    # braccia: spingono dal ramo, restano indietro in aria, battono a terra
    w = chiavi(T, (0, 1), (via - 0.06, 1), (via + 0.12, 0), (3.6, 0))
    pol_t = terra_mani(m)
    for lato, s in LATI:
        sp = m.pos(f"upper_arm.{lato}")
        aria = sp + vet(T, (0, (s * 1.0, 0.7, 0.6)), (via + 0.2, (s * 1.1, 0.6, 0.7)), (via + 0.7, (s * 1.35, 0.35, 1.35 if s > 0 else 1.75)), (tk, (s * 1.45, -0.45, 1.15 if s > 0 else 1.45)), (3.6, (s * 1.45, -0.45, 1.15)))
        terra = np.stack([np.full(T, s * 1.25), -(fine_y + scorre) - 1.35, np.full(T, 0.50 - CADUTA)], 1)
        k = chiavi(T, (0, 0), (tk - 0.03, 0), (tk + 0.22, 1), (3.6, 1))[:, None]
        k2 = chiavi(T, (0, 0), (tk + 0.6, 0), (tk + 1.45, 1), (3.6, 1))[:, None]
        riposo = pol_t[lato] - [0, 0, CADUTA]
        lib = aria * (1 - k) + (terra * (1 - k2) + riposo * k2) * k + 4 * k * (1 - k) * [s * 0.9, -0.9, 0]
        apri = chiavi(T, (0, 0), (tk, 0), (tk + 0.2, 1), (tk + 0.7, 1), (tk + 1.4, 0), (3.6, 0))[:, None]
        dita = np.array([s * 0.1, -0.35, -1.0]) * (1 - apri) + np.array([s * 0.25, -1.0, -0.25]) * apri
        palmo = np.array([-s * 1.0, 0.5, 0.0]) * (1 - apri) + np.array([0, -0.25, -1.0]) * apri
        presa_ramo(m, lato, m.perch, w=w, libero=dict(polso=lib, dita=dita, palmo=palmo, chiude=chiavi(T, (0, 10), (tk, 6), (tk + 0.2, 4), (tk + 1.4, 26), (3.6, 26))))
    # gambe: uncini piantati sul bordo del ramo, poi piedi avanti, poi a terra
    contatto = chiavi(T, (0, 0), (0.10, 0), (0.36, 1), (via - 0.02, 1), (via + 0.16, 0), (3.6, 0))
    ter = chiavi(T, (0, 0), (tk - 0.10, 0), (tk, 1), (3.6, 1))
    q = chiavi(T, (0, COSCIA), (0.10, COSCIA), (0.36, 100), (via, 70), (via + 0.25, 46), (via + 0.6, 62), (via + 0.85, 56), (tk - 0.02, 24), (3.6, 20))
    g = gambe_pendenti(m, (q, tardi(q, 0.03) - 3), 11.0, riposo=chiavi(T, (0, -0.10), (0.36, -1.0), (via + 0.05, -0.7), (via + 0.5, 0.30), (tk, 0.12), (3.6, 0.1)), hz=2.4, freno=0.6)
    for lato, s in LATI:
        d1, d2, p, th = g[lato]
        ram = np.stack([np.full(T, s * 0.52), np.full(T, -0.50), m.perch + 0.18], 1)
        e1, e2 = gamba_a(m, lato, ram, 0.35)
        d1, d2 = mescola(d1, e1, contatto), mescola(d2, e2, contatto)
        p = p * (1 - contatto) + 48 * contatto
        cav = caviglia_ferma(c, lato, 0.10, 0, -CADUTA) - [0, fine_y + 0.55 + 0.44 + (0.12 if lato == "L" else -0.10), 0]
        f1, f2 = gamba_a(m, lato, np.repeat(cav[None], T, 0), 0.3)
        d1, d2 = mescola(d1, f1, ter), mescola(d2, f2, ter)
        g[lato] = (d1, d2, p * (1 - ter) + chiavi(T, (0, 0), (tk - 0.1, 6), (tk + 0.03, -6), (tk + 0.09, 0), (3.6, 0)) * ter, th)
    a = chiavi(T, (0, 0), (0.12, 20), (0.36, -26), (via, -20), (via + 0.2, 45), (tk - 0.02, 40), (tk + 0.07, -6), (tk + 0.4, 0), (3.6, 0))
    stampa_gambe(m, g, a)
    m.fine = (0.0, -(fine_y + 0.55), -CADUTA)
    m.contatto = tk
    return approda(finisci(m, False, 0.8), "Idle")


def descend(c):
    """Scende senza fretta: scivola dal ramo reggendosi con le braccia, resta appeso, le gambe si srotolano, cerca il suolo con gli uncini e si lascia andare."""
    hR = c.testa["hips"][2]
    m = nuovo(c, 5.2)
    T = m.T
    t = np.arange(T) / FPS
    las = 2.85                                                       # lascia la presa
    z_las = APPESO - 0.06
    zc = hR - 0.04 - CADUTA
    cade = np.sqrt(2 * (z_las - zc) / G)
    tk = las + cade
    p = scivola(T, [(0, -0.06, 0.40), (0.15, -0.06, 0.40), (0.55, 0.20, 0.50), (0.90, 0.60, 0.05), (1.25, 0.74, -1.10), (1.60, 0.60, -2.60), (1.95, 0.22, -3.90), (2.20, -0.10, APPESO), (2.50, -0.02, APPESO + 0.03), (las, 0.10, z_las), (5.2, 0.10, z_las)])
    giu = z_las - 0.5 * G * (t - las).clip(0) ** 2
    meta = hR - CROUCH["giu"] - CADUTA
    mol = atterra(T, tk, zc, -G * cade, 1.0, 0.75, meta - 0.35)
    sale = chiavi(T, (0, 0), (tk + 0.35, 0), (tk + 1.2, 1), (5.2, 1))
    p[:, 2] = np.where(t < las, p[:, 2], np.where(t < tk, giu, mol * (1 - sale) + meta * sale))
    p[:, 1] = np.where(t < las, p[:, 1], -0.10 - 0.10 * (1 - np.exp(-4 * (t - las).clip(0))))
    m.bacino = p
    att = chiavi(T, (0, 1), (las - 0.02, 1), (las + 0.05, 0), (5.2, 0))
    m.perch = ramo(p[:, 2], att, cede=0.11)
    m.bacino[:, 2] += m.perch * chiavi(T, (0, 1), (las - 0.02, 1), (las + 0.2, 0), (5.2, 0))
    tronco(m, chiavi(T, (0, -14), (0.55, 8), (0.95, 4), (1.6, -8), (2.2, 6), (2.5, 2), (las, -2), (tk, 2), (tk + 0.35, 30), (tk + 1.2, 24), (5.2, 24)),
           chiavi(T, (0, 24), (0.55, 30), (1.25, 20), (2.2, -2), (las, 0), (tk, 4), (tk + 0.38, 22), (tk + 1.2, 12), (5.2, 12)),
           chiavi(T, (0, 22), (0.55, 28), (1.25, 18), (2.2, -4), (las, -2), (tk, 4), (tk + 0.4, 18), (tk + 1.2, 8), (5.2, 8)), gira=chiavi(T, (0, 0), (0.6, 6), (1.3, -5), (2.2, 3), (las, 0), (5.2, 0)))
    spalle(m, su=chiavi(T, (0, 0), (0.6, 14), (1.25, 16), (1.95, 36), (2.2, 44), (las, 46), (las + 0.3, 24), (tk + 0.6, 0), (5.2, 0)))
    testa(m, chiavi(T, (0, 24), (0.3, 38), (1.2, 46), (2.2, 40), (2.55, 58), (las, 58), (tk + 0.1, 36), (tk + 0.7, 0), (5.2, 6)), chiavi(T, (0, 0), (1.9, 0), (2.3, 14), (2.65, -10), (las, 0), (tk + 0.5, 0), (tk + 0.95, 16), (5.2, 0)))
    w = chiavi(T, (0, 1), (las - 0.03, 1), (las + 0.10, 0), (5.2, 0))
    ter = terra_mani(m)
    for lato, s in LATI:
        su = np.array([s * 1.05, 0.42, -0.95])
        k = chiavi(T, (0, 0), (las, 0), (tk + 0.75, 1), (5.2, 1))[:, None]
        arco = vet(T, (0, (0, 0, 0)), (las, (0, 0, 0)), (las + 0.55, (s * 1.35, -0.7, 0)), (tk + 0.75, (0, 0, 0)), (5.2, (0, 0, 0)))
        lib = su * (1 - k) + (ter[lato] - [0, 0, CADUTA]) * k + arco
        d = np.array([0, 0, 1.0]) * (1 - k) + np.array([0, -0.35, -1.0]) * k + np.array([s * 0.6, -0.5, 0]) * (k * (1 - k) * 4)
        pl = np.array([0, -1.0, 0]) * (1 - k) + np.array([-s * 1.0, 0.5, 0]) * k
        presa_ramo(m, lato, m.perch, w=w, libero=dict(polso=lib, dita=d, palmo=pl, chiude=chiavi(T, (0, 20), (las, 14), (tk + 0.7, 26), (5.2, 26))))
    q = chiavi(T, (0, COSCIA), (0.55, 60), (0.95, 40), (1.5, 14), (2.0, 4), (2.35, 10), (las, 8), (5.2, 8))
    g = gambe_pendenti(m, (q, tardi(q, 0.10) - 3), 10.0, riposo=chiavi(T, (0, -0.10), (1.0, -0.3), (2.3, -0.12), (5.2, -0.12)), hz=chiavi(T, (0, 0.15), (0.6, 0.4), (2.2, 0.35), (las, 1.6), (5.2, 1.6)), freno=chiavi(T, (0, 0.02), (1.9, 0.05), (las, 0.5), (5.2, 0.5)))
    kt = chiavi(T, (0, 0), (tk - 0.16, 0), (tk, 1), (5.2, 1))
    for lato, s in LATI:
        d1, d2, pi, th = g[lato]
        cav = caviglia_ferma(c, lato, 0.10, 0, -CADUTA) - [0, 0.44 + 0.20 + (0.12 if lato == "L" else -0.10), 0]
        f1, f2 = gamba_a(m, lato, np.repeat(cav[None], T, 0), 0.3)
        g[lato] = (mescola(d1, f1, kt), mescola(d2, f2, kt), pi * (1 - kt) + chiavi(T, (0, 30), (tk - 0.05, 20), (tk + 0.08, 0), (5.2, 0)) * kt, th)
    a = chiavi(T, (0, 0), (1.2, -10), (2.2, 0), (2.5, 34), (2.7, 10), (las, 30), (tk, 26), (tk + 0.1, -4), (tk + 0.5, 0), (5.2, 0))
    stampa_gambe(m, g, (a, tardi(a, 0.08)))
    m.fine = (0.0, -0.20, -CADUTA)
    m.contatto = tk
    return approda(finisci(m, False, 0.9), "Idle")


def climb(c):
    """Risale: guarda il ramo, si carica, salta, lo afferra con tutto il peso, dondola e si tira su fino a sedersi."""
    hR = c.testa["hips"][2]
    m = nuovo(c, 5.0)
    T = m.T
    t = np.arange(T) / FPS
    meta = hR - CROUCH["giu"] - CADUTA
    via, pr = 0.88, 1.12                                             # stacco e presa
    zpr = APPESO + 0.10
    zv = hR + 0.12 - CADUTA
    vz = (zpr - zv + 0.5 * G * (pr - via) ** 2) / (pr - via)
    volo = [(via + u, 0.06 + 0.04 * u, zv + vz * u - 0.5 * G * u * u) for u in np.arange(0, pr - via, 0.05)]
    m.bacino = scivola(T, [(0, 0.20, meta), (0.12, 0.20, meta), (0.58, 0.12, meta - 0.85), (0.66, 0.10, meta - 0.80), *volo, (pr, 0.07, zpr), (1.30, 0.02, APPESO - 0.04), (1.55, -0.10, APPESO + 0.06), (1.80, 0.12, APPESO + 0.15),
                           (2.15, 0.55, -3.0), (2.60, 0.78, -1.3), (2.95, 0.72, -0.15), (3.30, 0.46, 0.50), (3.62, 0.08, 0.56), (3.95, -0.08, 0.42), (4.3, -0.06, 0.40), (5.0, -0.06, 0.40)])
    att = chiavi(T, (0, 0), (pr - 0.03, 0), (pr + 0.12, 1), (5.0, 1))
    m.perch = ramo(m.bacino[:, 2], att, cede=0.11, urti=((pr, -1.0),))
    m.bacino[:, 2] += m.perch * chiavi(T, (0, 0), (pr, 0), (pr + 0.25, 1), (5.0, 1))
    tronco(m, chiavi(T, (0, 24), (0.58, 34), (via, -6), (pr, -10), (1.55, 8), (1.9, -14), (2.3, -20), (2.95, 8), (3.35, 14), (3.95, -12), (5.0, -14)),
           chiavi(T, (0, 12), (0.58, 20), (via, -4), (pr, -8), (1.6, 0), (2.3, 18), (2.95, 30), (3.4, 32), (4.1, 24), (5.0, 24)),
           chiavi(T, (0, 8), (0.58, 14), (via, -6), (pr, -10), (1.6, -2), (2.3, 16), (2.95, 30), (3.4, 30), (4.1, 22), (5.0, 22)), gira=chiavi(T, (0, 0), (1.3, 0), (2.2, 7), (2.8, -7), (3.5, 0), (5.0, 0)))
    spalle(m, su=chiavi(T, (0, 0), (0.55, 4), (via, 30), (pr, 48), (1.8, 42), (2.6, 20), (3.4, 14), (4.1, 0), (5.0, 0)))
    testa(m, chiavi(T, (0, 6), (0.25, -38), (via, -44), (pr, -34), (1.5, -6), (2.3, -10), (3.0, 20), (3.7, 30), (4.4, 24), (5.0, 24)))
    w = chiavi(T, (0, 0), (pr - 0.10, 0), (pr + 0.02, 1), (5.0, 1))
    ter = terra_mani(m)
    for lato, s in LATI:
        k = chiavi(T, (0, 0), (0.45, 0), (pr - 0.10, 1), (5.0, 1))[:, None]
        su = np.array([s * PRESA, 0.36, -0.70])
        arco = vet(T, (0, (0, 0, 0)), (0.12, (0, 0, 0)), (0.50, (s * 0.35, 0.75, 0.45)), (0.80, (s * 1.35, -0.6, 0)), (pr - 0.10, (0, 0, 0)), (5.0, (0, 0, 0)))
        lib = (ter[lato] - [0, 0, CADUTA]) * (1 - k) + su * k + arco
        d = np.array([0, -0.35, -1.0]) * (1 - k) + np.array([0, -0.05, 1.0]) * k + np.array([s * 0.5, -0.8, 0]) * (k * (1 - k) * 4)
        pl = np.array([-s * 1.0, 0.5, 0]) * (1 - k) + np.array([0, -1.0, 0.0]) * k + np.array([0, 0, 0.6]) * (k * (1 - k) * 4)
        presa_ramo(m, lato, m.perch, w=w, libero=dict(polso=lib, dita=d, palmo=pl, chiude=chiavi(T, (0, 26), (0.6, 20), (pr - 0.12, 2), (5.0, 2))))
    q = chiavi(T, (0, 20), (pr, 4), (1.45, -8), (1.85, 30), (2.2, 72), (2.7, 92), (3.2, 84), (3.7, 58), (4.2, COSCIA), (5.0, COSCIA))
    g = gambe_pendenti(m, (q, tardi(q, 0.12) - 3), 11.0, riposo=chiavi(T, (0, -0.1), (pr, -0.25), (1.8, -0.5), (2.3, -1.15), (3.1, -1.05), (3.6, -0.15), (5.0, -0.10)), hz=chiavi(T, (0, 1.2), (1.2, 0.6), (2.2, 1.7), (3.1, 1.7), (3.6, 0.15), (5.0, 0.15)), freno=chiavi(T, (0, 0.4), (1.2, 0.1), (2.4, 0.4), (3.5, 0.05), (5.0, 0.08)))
    kt = 1 - chiavi(T, (0, 0), (via - 0.01, 0), (via + 0.16, 1), (5.0, 1))
    for lato, s in LATI:
        d1, d2, pi, th = g[lato]
        cav = caviglia_ferma(c, lato, 0.10, 0, -CADUTA) - [0, 0.44 + 0.20 + (0.12 if lato == "L" else -0.10), 0]
        punta = chiavi(T, (0, 0), (0.70, 0), (via, 34), (5.0, 34))
        cav = np.repeat(cav[None], T, 0) + tallone(c, lato, punta)
        f1, f2 = gamba_a(m, lato, cav, 0.3)
        g[lato] = (mescola(d1, f1, kt), mescola(d2, f2, kt), pi * (1 - kt) + punta * kt, th)
    a = chiavi(T, (0, 0), (0.6, 0), (0.70, 0), (via, 34), (pr, 10), (1.8, 0), (2.6, -16), (3.6, 0), (5.0, 0))
    stampa_gambe(m, g, a)
    m.bacino[:, 2] += CADUTA
    m.fine = (0.0, 0.0, CADUTA)
    m.contatto = pr
    return approda(finisci(m, False, 0.9), "PerchIdle")


def fall(c):
    """Il ramo si spezza: cade sgraziato, batte schiena e gomiti, le gambe sbattono per ultime; un momento per ritrovarle, poi si rialza."""
    hR = c.testa["hips"][2]
    m = nuovo(c, 7.4)
    T = m.T
    t = np.arange(T) / FPS
    zc = 0.62 - CADUTA                                               # bacino steso sulla schiena
    via = 0.16
    cade = np.sqrt(2 * (0.40 - zc) / G)
    tk = via + cade
    q = 0.40 - 0.5 * G * (t - via).clip(0) ** 2
    rimb = 0.30 * np.sin(np.pi * ((t - tk) / 0.36).clip(0, 1))       # rimbalzo pesante
    su1, su2 = tk + 2.0, tk + 3.9                                    # si siede, si alza
    meta = hR - CROUCH["giu"] - CADUTA
    alza = chiavi(T, (0, zc), (su1, zc), (su1 + 0.55, zc + 0.10), (su1 + 1.0, 1.05 - CADUTA), (su1 + 1.35, 1.35 - CADUTA), (su2 + 0.55, meta + 0.04), (su2 + 0.85, meta), (7.4, meta))
    z = np.where(t < tk, q, np.where(t < su1, zc + rimb, alza))
    av = chiavi(T, (0, 0.06 * -1), (via, -0.04), (tk, 0.55), (tk + 0.4, 0.70), (su1, 0.72), (su1 + 0.55, 0.80), (su1 + 1.0, 1.35), (su1 + 1.35, 1.55), (su2 + 0.6, 1.62), (7.4, 1.62))
    m.bacino = np.stack([np.zeros(T), -av, z], 1)
    m.perch = -(0.5 * G * (t - 0.05).clip(0, 1.0) ** 2) * (t < 9)
    m.perch = np.maximum(m.perch, -3.0)
    bac = chiavi(T, (0, -14), (via, -20), (via + 0.5, -52), (tk, -72), (tk + 0.12, -82), (tk + 0.36, -76), (tk + 0.8, -84), (su1, -86), (su1 + 0.55, -52), (su1 + 1.0, 20), (su1 + 1.35, 44), (su2 + 0.6, 26), (7.4, 24))
    f = chiavi(T, (0, 0), (tk, 0), (tk + 0.08, 1), (tk + 0.5, 0.15), (su1, 0), (7.4, 0))
    tronco(m, bac, chiavi(T, (0, 24), (via + 0.4, 0), (tk, -14), (tk + 0.10, -26), (tk + 0.4, -20), (tk + 1.3, -2), (su1, 6), (su1 + 0.5, 32), (su1 + 1.1, 26), (su2 + 0.7, 12), (7.4, 12)),
           chiavi(T, (0, 22), (via + 0.4, -6), (tk, -16), (tk + 0.12, -28), (tk + 0.45, -22), (tk + 1.4, 0), (su1, 8), (su1 + 0.5, 30), (su1 + 1.1, 20), (su2 + 0.7, 8), (7.4, 8)),
           gira=chiavi(T, (0, 0), (via + 0.6, 12), (tk, 4), (tk + 0.5, 0), (tk + 1.2, 8), (su1, -6), (su1 + 0.6, -12), (su1 + 1.3, 6), (7.4, 0)))
    spalle(m, su=chiavi(T, (0, 0), (via + 0.3, 26), (tk, 20), (tk + 0.5, 6), (su1, 4), (7.4, 0)))
    # la testa segue la schiena, col contraccolpo; poi scuote e si raddrizza
    scuote = 14 * np.sin(2 * np.pi * 2.6 * (t - su2 - 0.55)) * chiavi(T, (0, 0), (su2 + 0.5, 0), (su2 + 0.7, 1), (su2 + 1.3, 0), (7.4, 0))
    testa(m, chiavi(T, (0, 24), (via + 0.15, 10), (via + 0.6, -22), (tk, -40), (tk + 0.09, -84), (tk + 0.4, -66), (tk + 1.1, -62), (su1, -42), (su1 + 0.6, -8), (su1 + 1.2, 22), (su2 + 0.6, 20), (7.4, 6)), scuote)
    # braccia: annaspano, poi gomiti a terra, poi spingono
    pt = terra_mani(m)
    for lato, s in LATI:
        fs = 0.12 if lato == "R" else 0.0
        sp = m.pos(f"upper_arm.{lato}")
        g1 = 2 * np.pi * 1.35 * (t + fs)
        aria = sp + np.stack([s * (1.35 + 0.35 * np.sin(g1)), -0.5 + 0.8 * np.cos(g1), 1.15 + 0.55 * np.sin(g1 + 0.8)], 1)
        steso = np.stack([np.full(T, s * 1.75), sp[:, 1] - 0.75, np.full(T, 0.40 - CADUTA)], 1)
        steso += np.stack([np.zeros(T), np.zeros(T), 0.7 * tardi(f, 0.03) * (1 - f)], 1)
        spinge = np.stack([np.full(T, s * 1.25), np.full(T, -0.35 if lato == "L" else -0.55), np.full(T, 0.58 - CADUTA)], 1)
        davanti = np.stack([np.full(T, s * 1.0), np.full(T, -2.75), np.full(T, 0.48 - CADUTA)], 1)
        k = [chiavi(T, (0, 0), (a, 0), (b, 1), (7.4, 1))[:, None] for a, b in ((tk - 0.16, tk + 0.05), (su1 - 0.35 + fs, su1 + 0.10 + fs), (su1 + 0.55 + fs, su1 + 1.0 + fs), (su2 + 0.05, su2 + 0.75))]
        p = aria
        for w_, q_ in zip(k, (steso, spinge, davanti, pt[lato] - [0, 0, CADUTA])):
            p = p * (1 - w_) + q_ * w_
        p = p + 4 * k[0] * (1 - k[0]) * [s * 0.9, 0.2, 0]
        lancia = chiavi(T, (0, 1), (0.06, 1), (0.24, 0), (7.4, 0))
        ap = (k[0] * (1 - k[3]))
        d = np.array([s * 0.15, -0.35, -1.0]) * (1 - ap) + np.array([s * 0.35, -1.0, -0.2]) * ap
        pl = np.array([-s * 1.0, 0.5, 0]) * (1 - ap) + np.array([0, -0.2, -1.0]) * ap
        solleva = (4 * k[2] * (1 - k[2])) * [0, 0, 0.45] + (4 * k[1] * (1 - k[1])) * [0, 0, 0.3]
        presa_ramo(m, lato, m.perch * 0, w=lancia, libero=dict(polso=p + solleva, dita=d, palmo=pl, chiude=chiavi(T, (0, 5), (tk, 12), (su1, 20), (7.4, 26))))
    # gambe
    qa = chiavi(T, (0, COSCIA), (via, 60), (via + 0.45, 96), (tk, 100), (tk + 0.10, 118), (tk + 0.42, 150), (tk + 0.85, 112), (tk + 1.25, 104), (tk + 1.6, 128), (su1, 116), (su1 + 0.5, 100), (7.4, 60))
    qb = chiavi(T, (0, COSCIA - 3), (via, 54), (via + 0.45, 74), (tk, 92), (tk + 0.14, 112), (tk + 0.5, 138), (tk + 0.95, 104), (tk + 1.3, 126), (tk + 1.7, 108), (su1, 112), (su1 + 0.5, 100), (7.4, 60))
    rip = chiavi(T, (0, -0.1), (via + 0.5, 0.5), (tk, 0.9), (tk + 0.4, 1.7), (tk + 0.9, 0.6), (tk + 1.5, 1.0), (su1, 0.5), (su1 + 0.5, 0.2), (7.4, 0))
    g = gambe_pendenti(m, (qa, qb), 14.0, riposo=rip, hz=1.7, freno=0.35, piede=20, ramo_c=None)
    for i, (lato, s) in enumerate(LATI):
        d1, d2, pi, th = g[lato]
        t1 = su1 + 0.18 + 0.32 * i
        kt = chiavi(T, (0, 0), (t1, 0), (t1 + 0.45, 1), (7.4, 1))
        cav = caviglia_ferma(c, lato, 0.10, 0, -CADUTA) - [0, 1.62 + 0.44 + (0.12 if lato == "L" else -0.10), 0]
        f1, f2 = gamba_a(m, lato, np.repeat(cav[None], T, 0), 0.4)
        g[lato] = (mescola(d1, f1, kt), mescola(d2, f2, kt), (pi - 0.35 * np.degrees(th).clip(0)) * (1 - kt), th)
        # niente stinchi sotto terra mentre è steso
        L1 = np.linalg.norm(c.testa[f"shin.{lato}"] - c.testa[f"thigh.{lato}"])
        L2 = np.linalg.norm(c.testa[f"foot.{lato}"] - c.testa[f"shin.{lato}"])
        a1, a2 = g[lato][0].copy(), g[lato][1].copy()
        anca = m.pos(f"thigh.{lato}")
        for a_, da, L, mg in ((a1, anca, L1, 0.24), (a2, None, L2, 0.60)):
            da = anca + a1 * L1 if da is None else da
            minimo = ((mg - CADUTA) - da[:, 2]) / L
            basso = np.where(t > tk - 0.1, np.maximum(a_[:, 2], minimo.clip(-1, 0.98)), a_[:, 2])
            or_ = np.sqrt((1 - basso**2).clip(1e-6)) / np.hypot(a_[:, 0], a_[:, 1]).clip(1e-6)
            a_[:, 0], a_[:, 1], a_[:, 2] = a_[:, 0] * or_, a_[:, 1] * or_, basso
        g[lato] = (a1, a2, g[lato][2], th)
    a = chiavi(T, (0, 0), (via, 30), (tk, 44), (tk + 0.3, 10), (tk + 1.2, 24), (su1 + 0.8, 0), (7.4, 0))
    stampa_gambe(m, g, (a, tardi(a, 0.06)))
    m.fine = (0.0, -1.62, -CADUTA)
    m.contatto = tk
    return approda(finisci(m, False, 1.0), "Idle")


# ======================== a terra ========================
def a_terra(m, x=0.0, y=0.0, giu=0.0, piega=(0, 0, 0), gira=0.0, inclina=0.0, largo=0.10):
    c = m.c
    b = c.testa["hips"] * [1, 0, 1]
    un = np.ones(m.T)
    m.bacino = b + np.stack([x * un, y * un, -(CROUCH["giu"] + giu) * un], 1)
    tronco(m, *(a + p for a, p in zip(CROUCH["piega"], piega)), gira=gira, inclina=inclina)


def piedi_fermi(m, largo=0.10, apre=0.0):
    c = m.c
    for lato, s in LATI:
        cav = caviglia_ferma(c, lato, largo, 0, 0) - [0, 0.44 + (0.12 if lato == "L" else -0.10), 0]
        d1, d2 = gamba_a(m, lato, np.repeat(cav[None], m.T, 0), 0.3)
        gamba(m, lato, d1, d2, 0.0)
        uncini(m, lato, apre)


def approda(m, ciclo, secondi=0.8):
    """Gli ultimi istanti di una clip che cambia posto diventano il primo fotogramma del ciclo che segue: nessuno stacco."""
    dopo = CLIP[ciclo](m.c)
    t = np.arange(m.T) / FPS
    k = ((t - (t[-1] - secondi)) / secondi).clip(0, 1)
    k = k * k * k * (k * (6 * k - 15) + 10)
    for n in m.c.nomi:
        a = Rot.from_matrix(m.D[n])
        m.D[n] = (a * Rot.from_rotvec((a.inv() * Rot.from_matrix(dopo.D[n][0])).as_rotvec() * k[:, None])).as_matrix()
    m.bacino = m.bacino * (1 - k[:, None]) + (dopo.bacino[0] + np.array(m.fine)) * k[:, None]
    m.perch = m.perch * (1 - k) + (dopo.perch[0] if m.fine[2] > 0 else 0) * k
    return m


def idle(c):
    """A terra non è a casa sua: dondola da un piede all'altro, una mano tasta il suolo, la testa cerca i rami."""
    m = nuovo(c, 6.0, True)
    T = m.T
    r, p = onda(T, 2), onda(T, 1, 0.05)
    a_terra(m, x=0.16 * p, y=0.03 * onda(T, 2, 0.2), giu=0.05 * np.abs(p) + 0.03 * r, piega=(1.0 * r, 1.5 * r, 2.2 * tardi_ciclo(r, 0.12)), inclina=-5 * tardi_ciclo(p, 0.1), gira=4 * onda(T, 1, 0.8))
    spalle(m, su=3 + 2.5 * tardi_ciclo(r, 0.15))
    testa(m, chiavi(T, (0, 6), (1.2, 6), (1.6, -20), (2.9, -22), (3.4, 8), (6, 6)), chiavi(T, (0, 0), (1.2, 0), (1.6, 18), (2.9, 20), (3.4, -12), (4.8, -14), (5.4, 0), (6, 0)), 3 * p)
    q = terra_mani(m)
    batte = chiavi(T, (0, 0), (3.7, 0), (4.0, 1), (4.25, 0.72), (4.45, 1), (5.2, 0), (6, 0))
    q["L"] += np.stack([0.05 * onda(T, 1, 0.1), -0.55 * batte, 0.06 * r - 0.80 * batte], 1)
    q["R"] += np.stack([0.05 * onda(T, 1, 0.15), 0.06 * onda(T, 1, 0.4), 0.05 * onda(T, 2, 0.1)], 1)
    libere(m, q, chiude=26 + 6 * onda(T, 2, 0.3))
    piedi_fermi(m, apre=chiavi(T, (0, 0), (2.0, 0), (2.3, 18), (2.7, 0), (6, 0)))
    return finisci(m, True)


def tallone(c, lato, punta):
    """Spostamento della caviglia quando il tallone si alza e il piede ruota sull'avampiede (gradi)."""
    base = c.testa[f"hook_mid.{lato}"] * [1, 1, 0] - c.testa[f"foot.{lato}"]
    return base - (rot(X, punta) @ base)


def cammina(c, durata, passo, alza, giu, piega, mani, stanco=0.0):
    """Falcata lunga con le ginocchia alte; il tronco cade sul piede d'appoggio e le mani sfiorano terra. Velocità scritta in m.v."""
    m = nuovo(c, durata, True)
    T = m.T
    f = np.arange(T) / T
    st = 0.60 + 0.06 * stanco                                        # parte del ciclo in appoggio
    lat = np.cos(2 * np.pi * (f - st / 2))                           # +1 a metà appoggio del sinistro
    bob = -np.cos(4 * np.pi * (f - 0.02))                            # basso al contatto, alto a metà passo
    a_terra(m, x=(0.17 + 0.05 * stanco) * lat, y=0.05 * np.sin(4 * np.pi * f), giu=giu - 0.10 * bob, piega=tuple(p + k * -bob for p, k in zip(piega, (2.0, 2.0, 1.5))),
            gira=9 * np.sin(2 * np.pi * (f - 0.02)), inclina=-(6 + 3 * stanco) * tardi_ciclo(lat, 0.05))
    spalle(m, su=3 - 4 * stanco)
    testa(m, 6 + 22 * stanco + 3 * tardi_ciclo(bob, 0.08) * (1 + stanco), 2 * tardi_ciclo(lat, 0.1), (3 + 4 * stanco) * tardi_ciclo(lat, 0.12))
    pol = terra_mani(m, dove=mani)
    for lato, s in LATI:
        o = np.sin(2 * np.pi * (f - (0.30 if lato == "L" else 0.80) - 0.06))      # braccio opposto alla gamba
        pol[lato] += np.stack([s * 0.05 * o, 0.62 * o * (1 - 0.35 * stanco), 0.16 * np.abs(o)], 1)
    libere(m, pol, chiude=30)
    for lato, s in LATI:
        g = (f + (0 if lato == "L" else 0.5)) % 1.0
        u = ((g - st) / (1 - st)).clip(0, 1)
        y_app = -passo / 2 + passo * g / st                          # in appoggio arretra a velocità costante
        # volo: Hermite con la stessa velocità agli estremi, così il piede non striscia
        v = passo / st * (1 - st)
        h = lambda a, b, va, vb, k: (2 * k**3 - 3 * k**2 + 1) * a + (k**3 - 2 * k**2 + k) * va + (-2 * k**3 + 3 * k**2) * b + (k**3 - k**2) * vb
        y = np.where(g < st, y_app, h(passo / 2, -passo / 2, v, v, u))
        z = np.where(g < st, 0, alza * np.sin(np.pi * u ** 0.8) ** 1.4)
        punta = np.where(g < st, 0, 0.0) + 40 * np.exp(-(((g - st - 0.02 + 0.5) % 1 - 0.5) / 0.07) ** 2) * (1 - 0.4 * stanco) + 16 * np.exp(-(((u - 0.5) / 0.22) ** 2)) * (g >= st) - 10 * np.exp(-(((g - 0.985 + 0.5) % 1 - 0.5) / 0.03) ** 2)
        punta = gaussian_filter1d(punta, 2, mode="wrap")
        # con il tallone alzato la caviglia ruota attorno all'avampiede
        rel = tallone(c, lato, punta)
        cav = caviglia_ferma(c, lato, 0.02 + 0.05 * stanco, 0, 0) - [0, 0.44, 0]
        cav = cav + np.stack([np.zeros(T), y, z], 1) + rel * np.where(g < st, 1, (1 - u) ** 2 + u**6)[:, None]
        d1, d2 = gamba_a(m, lato, cav, 0.25)
        gamba(m, lato, d1, d2, punta)
        uncini(m, lato, 26 * np.sin(np.pi * u) * (1 - 0.6 * stanco) + punta.clip(0) * np.where(g < st, 1, (1 - u) ** 3))
    m.v = passo / (st * durata)
    return finisci(m, True, 1.0)


def walk(c):
    return cammina(c, 1.7, 1.9, 1.20, 0.04, (2, 2, 2), (0.20, 0.50, 1.12))


def tired_walk(c):
    return cammina(c, 2.5, 1.15, 0.30, 0.34, (16, 10, 8), (0.16, 0.42, 0.78), stanco=1.0)


def tired_idle(c):
    """Sfinito: nocche a terra, schiena che sale e scende, un ginocchio che cede e si riprende."""
    m = nuovo(c, 4.8, True)
    T = m.T
    r = onda(T, 3)
    cede = chiavi(T, (0, 0), (2.5, 0), (2.8, 1), (3.5, 0.15), (4.0, 0), (4.8, 0))
    a_terra(m, x=0.07 * onda(T, 1) - 0.12 * cede, giu=0.62 + 0.05 * r + 0.16 * cede, piega=(20 + 2 * r, 14 - 4 * r, 10 - 6 * tardi_ciclo(r, 0.1)), inclina=3 * onda(T, 1, 0.1) + 6 * cede)
    spalle(m, su=-2 + 8 * tardi_ciclo(r, 0.08))
    testa(m, 44 - 7 * tardi_ciclo(r, 0.16) + 9 * cede, 4 * onda(T, 1, 0.6), 7 + 3 * onda(T, 1, 0.2))
    q = {}
    for lato, s in LATI:
        q[lato] = np.repeat(np.array([[s * 1.05, -1.55 if lato == "L" else -1.30, 0.62]]), T, 0)
    libere(m, q, chiude=62, dita=(0.05, 0.10, -1.0), palmo=(-0.35, 1.0, 0.0), polo=(0.8, 0.5, 0.1))
    piedi_fermi(m, largo=0.16, apre=2)
    return finisci(m, True)


def hit(c):
    """Colpito a terra: il busto si gira e indietreggia, le braccia restano indietro, si riprende pestando."""
    m = nuovo(c, 1.15)
    T = m.T
    w = chiavi(T, (0, 0), (0.09, 1), (0.30, 0.8), (0.75, 0.06), (0.95, -0.04), (1.15, 0))
    v = tardi(w, 0.035)
    a_terra(m, x=-0.10 * w, y=0.34 * w, giu=0.24 * v, piega=(-17 * w, -15 * v, -13 * tardi(w, 0.06)), gira=-20 * v, inclina=8 * v)
    spalle(m, su=13 * v)
    h = tardi(w, 0.05)
    testa(m, 6 - 20 * h + 26 * chiavi(T, (0, 0), (0.06, 1), (0.2, 0), (1.15, 0)), -26 * h, 15 * h)
    q = terra_mani(m)
    k = tardi(w, 0.07)
    for lato, s in LATI:
        q[lato] += np.stack([s * 0.45 * k, -0.75 * k, 1.05 * k], 1)
    libere(m, q, chiude=26 - 20 * k)
    piedi_fermi(m, apre=12 * w)
    return finisci(m, False, 0.8)


def yield_(c):
    """Resa: le ginocchia cedono, si accovaccia, posa gli avambracci a terra con i palmi in su, apre gli uncini e abbassa la testa di lato."""
    m = nuovo(c, 4.4)
    T = m.T
    g1 = chiavi(T, (0, 0), (0.15, 0), (0.62, 0.72), (0.85, 0.66), (1.45, 1.0), (4.4, 1))
    r = np.sin(2 * np.pi * np.arange(T) / FPS / 1.9) * chiavi(T, (0, 0), (1.5, 0), (2.2, 1), (3.7, 0.7), (4.4, 0))
    a_terra(m, y=0.20 * g1, giu=1.78 * g1 + 0.02 * r, piega=(9 * g1 + 0.8 * r, 20 * tardi(g1, 0.06) - 1.5 * r, 18 * tardi(g1, 0.1) - 2.5 * r), inclina=5 * chiavi(T, (0, 0), (0.6, 1), (1.4, -0.3), (2.0, 0), (4.4, 0)))
    spalle(m, su=chiavi(T, (0, 0), (0.6, 10), (1.6, -6), (4.4, -8)) + 3 * r)
    testa(m, chiavi(T, (0, 6), (0.35, 20), (0.9, 8), (1.5, 2), (2.0, 10), (2.9, 46), (4.4, 48)) - 1.5 * r, chiavi(T, (0, 0), (2.0, 0), (3.0, 16), (4.4, 17)), chiavi(T, (0, 0), (2.0, 0), (3.0, 14), (4.4, 15)))
    q = terra_mani(m)
    k = {l: chiavi(T, (0, 0), (0.2 + d, 0), (0.85 + d, 1), (4.4, 1))[:, None] for l, d in (("L", 0.0), ("R", 0.14))}
    apre = chiavi(T, (0, 0), (1.55, 0), (2.35, 1), (4.4, 1))[:, None]
    for lato, s in LATI:
        meta = np.array([s * 1.02, -2.05 if lato == "L" else -1.85, 0.0])
        z = 0.42 * (1 - apre) + 0.30 * apre
        meta = np.repeat(meta[None], T, 0) + np.concatenate([np.zeros((T, 2)), z], 1)
        p = q[lato] * (1 - k[lato]) + meta * k[lato] + 4 * k[lato] * (1 - k[lato]) * [s * 0.1, -0.25, 0.12]
        braccio(m, lato, p, (0.9, 0.35, -0.15))
        giu = np.array([0, -0.35, -1.0]) * (1 - k[lato]) + np.array([s * 0.12, -1.0, -0.15]) * k[lato]
        pa = np.array([-s * 1.0, 0.5, 0]) * (1 - k[lato]) + np.array([0, -0.1, -1.0]) * k[lato]
        pa = pa * (1 - apre) + np.array([-s * 0.25, 0.1, 1.0]) * apre + np.array([-s * 1.0, 0, 0]) * (4 * apre * (1 - apre))
        mano_verso(m, lato, giu, pa)
        chiudi_dita(m, lato, chiavi(T, (0, 26), (0.9, 8), (1.6, 10), (2.4, 24), (4.4, 26)))
    piedi_fermi(m, largo=0.26, apre=chiavi(T, (0, 0), (0.6, 8), (1.6, 4), (2.4, 20), (4.4, 20)))
    return finisci(m, False, 1.1)


def s_rake(c):
    """Artigliata. 0,9 s: carica il busto e tira indietro il braccio destro mentre il sinistro cerca appoggio a terra; il corpo gira prima, la mano arriva per ultima.

    Il colpo passa davanti a 0,90 s e finisce oltre il fianco sinistro: lì resta scoperto finché non ritrova l'equilibrio."""
    m = nuovo(c, 2.3)
    T = m.T
    gira = chiavi(T, (0, 0), (0.12, 4), (0.62, -40), (0.74, -42), (0.92, 14), (1.06, 44), (1.20, 47), (1.45, 40), (2.0, 4), (2.3, 0))
    peso = chiavi(T, (0, 0), (0.6, -1), (0.74, -1), (0.96, 0.5), (1.12, 1), (1.45, 0.8), (2.05, 0), (2.3, 0))      # dal piede destro al sinistro
    giu = chiavi(T, (0, 0), (0.30, 0.10), (0.68, -0.05), (0.92, 0.42), (1.10, 0.52), (1.5, 0.36), (2.1, 0), (2.3, 0))
    piega = chiavi(T, (0, 0), (0.6, -8), (0.74, -9), (0.95, 12), (1.12, 16), (1.5, 11), (2.1, 0), (2.3, 0))
    a_terra(m, x=0.26 * peso, y=-0.20 * tardi(peso, 0.02), giu=giu, piega=(piega, tardi(piega, 0.03), tardi(piega, 0.06)), inclina=-7 * tardi(peso, 0.05))
    for nome, q, r in (("hips", 0.30, 0.0), ("spine", 0.30, 0.035), ("chest", 0.40, 0.07)):                              # torsione dal basso in alto
        m.aggiungi(nome, Z, tardi(gira, r) * q)
    spalle(m, su=chiavi(T, (0, 0), (0.62, 26), (0.78, 28), (0.96, 6), (1.5, 0), (2.3, 0)), avanti=chiavi(T, (0, 0), (0.7, -14), (0.96, 18), (1.4, 10), (2.1, 0), (2.3, 0)), solo="R")
    testa(m, chiavi(T, (0, 6), (0.35, 14), (0.75, 16), (1.05, 22), (1.6, 14), (2.3, 6)), 0.22 * tardi(gira, 0.08), chiavi(T, (0, 0), (0.6, -10), (1.05, 9), (1.8, 0), (2.3, 0)))
    q = terra_mani(m)
    # destra: su e indietro, poi un arco basso davanti al corpo
    k = chiavi(T, (0, 0), (0.45, 1), (1.55, 1), (2.15, 0), (2.3, 0))[:, None]
    arco = vet(T, (0, (-1.2, -0.6, 2.0)), (0.40, (-2.1, 0.5, 2.9)), (0.62, (-2.35, 0.75, 4.1)), (0.76, (-2.45, 0.45, 4.35)), (0.83, (-2.30, -1.2, 3.4)), (0.90, (-1.15, -2.75, 1.95)), (0.96, (0.10, -3.05, 1.25)),
               (1.05, (1.45, -2.35, 1.05)), (1.20, (1.95, -1.65, 1.25)), (1.45, (1.60, -1.60, 1.30)), (2.3, (-0.6, -1.6, 1.4)))
    q["R"] = q["R"] * (1 - k) + arco * k
    # sinistra: si pianta a terra e regge la torsione
    w = chiavi(T, (0, 0), (0.42, 1), (1.45, 1), (2.0, 0), (2.3, 0))[:, None]
    q["L"] = q["L"] * (1 - w) + np.array([1.35, -1.75, 0.52]) * w + 4 * w * (1 - w) * [0.15, -0.1, 0.10]
    for lato, s in LATI:
        braccio(m, lato, q[lato], (0.65, 0.7, 0.1) if lato == "L" else None)
        ap = k if lato == "R" else w
        if lato == "R":
            d = unita(vet(T, (0, (0.0, -0.35, -1.0)), (0.22, (-0.8, -0.45, -0.45)), (0.36, (-0.9, -0.2, 0.35)), (0.52, (-0.5, 0.1, 0.9)), (0.78, (-0.5, 0.1, 0.9)), (0.90, (-0.2, -1.0, -0.2)), (1.05, (0.9, -0.55, -0.25)), (1.3, (0.9, -0.1, -0.5)), (2.1, (0.0, -0.35, -1.0)), (2.3, (0.0, -0.35, -1.0))))
            pl = unita(vet(T, (0, (1.0, 0.5, 0.0)), (0.22, (0.75, -0.6, -0.5)), (0.36, (0.5, -0.9, 0.0)), (0.52, (0.45, -0.9, 0.2)), (0.78, (0.5, -0.9, 0.2)), (0.90, (1.0, -0.1, -0.3)), (1.05, (0.4, 0.9, -0.2)), (1.3, (0.3, 0.9, -0.2)), (2.1, (1.0, 0.5, 0.0)), (2.3, (1.0, 0.5, 0.0))))
            chiude = chiavi(T, (0, 26), (0.5, 6), (0.78, 4), (0.92, 24), (1.15, 40), (1.6, 34), (2.3, 26))
        else:
            d = np.array([0, -0.35, -1.0]) * (1 - ap) + np.array([0.3, -1.0, -0.2]) * ap
            pl = np.array([-1.0, 0.5, 0.0]) * (1 - ap) + np.array([0, -0.2, -1.0]) * ap
            chiude = 26 - 20 * w[:, 0]
        mano_verso(m, lato, d, pl, 0.9)
        chiudi_dita(m, lato, chiude, ventaglio=6 * ap[:, 0])
    piedi_fermi(m, largo=0.18, apre=chiavi(T, (0, 0), (0.6, 14), (0.95, -10), (1.5, 0), (2.3, 0)))
    m.contatto = 0.90
    return approda_fermo(finisci(m, False, 0.8))


def s_slam(c):
    """Schianto. Si raccoglie, si alza a tutta altezza con le braccia sopra la testa, poi cade con il peso intero sui pugni e ci resta appoggiato.

    Il colpo arriva a 1,15 s; per più di un secondo ha i pugni a terra e il collo basso."""
    m = nuovo(c, 3.2)
    T = m.T
    tc = 1.15
    giu = chiavi(T, (0, 0), (0.24, 0.34), (0.74, -0.30), (0.92, -0.34), (tc, 0.62), (tc + 0.10, 0.80), (tc + 0.32, 0.66), (2.1, 0.62), (2.8, 0), (3.2, 0))
    piega = chiavi(T, (0, 0), (0.24, 14), (0.74, -24), (0.92, -29), (tc - 0.05, 16), (tc + 0.10, 28), (tc + 0.32, 22), (2.1, 21), (2.8, 0), (3.2, 0))
    r = np.sin(2 * np.pi * (np.arange(T) / FPS - 1.5) / 0.75) * chiavi(T, (0, 0), (1.45, 0), (1.65, 1), (2.1, 0.6), (2.4, 0), (3.2, 0))          # fiato grosso
    a_terra(m, y=chiavi(T, (0, 0), (0.24, 0.10), (0.85, 0.16), (tc, -0.34), (tc + 0.3, -0.36), (2.1, -0.32), (2.8, 0), (3.2, 0)), giu=giu + 0.02 * r, piega=(piega * 0.7 + r, tardi(piega, 0.03) - 1.5 * r, tardi(piega, 0.055) - 2 * r))
    spalle(m, su=chiavi(T, (0, 0), (0.7, 40), (0.95, 44), (tc, 8), (tc + 0.15, 16), (2.1, 14), (2.8, 0), (3.2, 0)) + 2.5 * r)
    testa(m, chiavi(T, (0, 6), (0.24, 20), (0.75, 12), (0.95, 16), (tc, 34), (tc + 0.1, 46), (tc + 0.4, 26), (2.1, 22), (2.8, 6), (3.2, 6)) - 2 * r)
    q = terra_mani(m)
    for lato, s in LATI:
        rt = 0.03 if lato == "R" else 0.0
        k = chiavi(T, (0, 0), (0.30, 1), (2.05 + rt * 3, 1), (2.75 + rt * 3, 0), (3.2, 0))[:, None]
        arco = vet(T, (0, (s * 1.1, -0.9, 1.4)), (0.30, (s * 1.35, -0.75, 1.75)), (0.52 + rt, (s * 1.75, -0.95, 3.9)), (0.74 + rt, (s * 1.10, -0.10, 6.0)), (0.94 + rt, (s * 0.85, 0.30, 6.25)), (1.02 + rt / 2, (s * 0.80, -1.25, 5.7)),
                   (1.09, (s * 0.78, -2.65, 3.3)), (tc, (s * 0.80, -2.85, 0.66)), (tc + 0.10, (s * 0.84, -2.80, 0.62)), (tc + 0.22, (s * 0.84, -2.80, 0.66)), (2.05, (s * 0.84, -2.80, 0.64)), (3.2, (s * 0.95, -1.9, 1.2)))
        q[lato] = q[lato] * (1 - k) + arco * k
        braccio(m, lato, q[lato])
        d = unita(vet(T, (0, (0, -0.35, -1.0)), (0.35, (s * 0.2, -0.3, -0.8)), (0.60, (s * 0.7, -0.4, 0.6)), (0.80, (0, 0.1, 1.0)), (0.96, (0, 0.4, 1.0)), (1.06, (0, -1.0, 0.3)), (tc, (0, -0.55, -1.0)), (2.1, (0, -0.55, -1.0)), (2.8, (0, -0.35, -1.0)), (3.2, (0, -0.35, -1.0))))
        pl = unita(vet(T, (0, (-s, 0.5, 0)), (0.60, (-s, -0.2, 0.2)), (0.96, (-s, 0, 0)), (tc, (-s, 0.2, 0)), (2.1, (-s, 0.2, 0)), (3.2, (-s, 0.5, 0))))
        mano_verso(m, lato, d, pl, 0.9)
        chiudi_dita(m, lato, chiavi(T, (0, 26), (0.45, 20), (0.85, 62), (2.0, 64), (2.7, 26), (3.2, 26)))
    piedi_fermi(m, largo=0.20, apre=chiavi(T, (0, 0), (0.7, -10), (tc, 10), (1.6, 0), (3.2, 0)))
    m.contatto = tc
    return approda_fermo(finisci(m, False, 0.8))


def approda_fermo(m):
    """Come `approda`, per le clip che non cambiano posto."""
    m.fine = (0.0, 0.0, 0.0)
    return approda(parte_da(m, "Idle"), "Idle", 0.5)


def parte_da(m, ciclo, secondi=0.22):
    """I primi istanti partono dal primo fotogramma del ciclo che precede."""
    prima = CLIP[ciclo](m.c)
    k = 1 - (np.arange(m.T) / FPS / secondi).clip(0, 1)
    k = k * k * k * (k * (6 * k - 15) + 10)
    for n in m.c.nomi:
        a = Rot.from_matrix(m.D[n])
        m.D[n] = (a * Rot.from_rotvec((a.inv() * Rot.from_matrix(prima.D[n][0])).as_rotvec() * k[:, None])).as_matrix()
    m.bacino = m.bacino * (1 - k[:, None]) + prima.bacino[0] * k[:, None]
    return m


CLIP = dict(PerchIdle=perch_idle, Ambush=ambush, AmbushIdle=ambush_idle, PerchHit=perch_hit, s_grab=s_grab, s_dive=s_dive, Descend=descend, Climb=climb, Fall=fall,
            Idle=idle, Walk=walk, Hit=hit, s_rake=s_rake, s_slam=s_slam, TiredIdle=tired_idle, TiredWalk=tired_walk, Yield=yield_)


def controlla(m):
    """Scatto massimo (gradi tra fotogrammi, variazione) e chiusura del ciclo."""
    p = {}
    for n in m.c.nomi:
        a = Rot.from_matrix(m.D[n])
        d = (a[:-1].inv() * a[1:]).as_rotvec()
        p[n] = np.degrees(np.linalg.norm(np.diff(d, axis=0), axis=1))
    k = max(p, key=lambda n: p[n].max())
    r = dict(scatto=(k, round(float(p[k].max()), 1), round(float(p[k].argmax() / FPS), 2)))
    if m.ciclo:
        r["chiude"] = round(max(float(np.degrees((Rot.from_matrix(m.D[n][-1]).inv() * Rot.from_matrix(m.D[n][0])).magnitude())) for n in m.c.nomi), 1)
    return r


if __name__ == "__main__":
    c = corpo_da(sys.argv[1])
    scelte = sys.argv[3].split(",") if len(sys.argv) > 3 else list(CLIP)
    uscita = {"ossa": np.array(c.nomi)}
    for nome in scelte:
        m = CLIP[nome](c)
        print(nome, round((m.T - (not m.ciclo)) / FPS, 2), "s", controlla(m), "v", round(m.v, 2), "fine", getattr(m, "fine", None), "contatto", round(getattr(m, "contatto", 0), 2), flush=True)
        uscita[f"D_{nome}"] = np.stack([m.D[n] for n in c.nomi], 1).astype(np.float32)
        uscita[f"B_{nome}"] = m.bacino
        uscita[f"C_{nome}"], uscita[f"V_{nome}"] = m.ciclo, m.v
        uscita[f"P_{nome}_perch"] = c.testa["perch"] + np.stack([np.zeros(m.T), np.zeros(m.T), m.perch], 1)
    np.savez_compressed(sys.argv[2], **uscita)
