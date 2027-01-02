"""I cuori dei muretti: dentro ogni parapetto una lastra di pietra chiude le fessure fra i conci e scende fin sulla roccia.

    python3 cuori.py CARTELLA     (dopo raccordi.py e passaggi.py; CARTELLA come per loro)

I parapetti finiti sono pietre vere accostate: fra una e l'altra, e sotto il primo corso dove la rupe si abbassa, si vedeva il cielo.
Il cuore sta RIENTRA metri dentro la forma grigia, quindi dietro le pietre, e sotto il muro va giu' finche' trova roccia o terra
(al massimo GIU). Dove il muro e' crollato apposta non si mette niente: un pezzo di cuore resta solo se ha pietre davanti.
"""
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
import json

import passaggi
from passaggi import Suoli, metti, normali, onda

DATI = json.loads((passaggi.RADICE / "src/levels/narrows_porto/data/zone_grigio.json").read_text())
MURI = ("parapetto", "parapetto del ripiano", "pilone", "muro accanto alla rimessa")
# muri che poggiano gia' bene a terra: solo il cuore, che si tocca con quello del muro accanto
POSATI = ("porta", "muro scala est", "muro scala ovest", "muro scala a valle", "muro scala a monte", "muro scala della torre", "base della gru", "Rimessa delle barche", "capanna della vedetta")
RIENTRA, MAGLIA = 0.1, 0.4
GIU = 1.3  # (m)
SENZA = 0.8  # quanto scende dove sotto non trova niente (m)
SPORGE = 0.14  # sotto i piloni la roccia viene avanti a reggerli, poi rientra; sotto i parapetti ci pensa fondazioni.py (m)
NOME = "lembo_cuore_"  # "lembo_" non fa ombra: la fanno gia' le pietre davanti


def primo(scena, o, d):
    r = scena.run(np.float32(o), np.float32(d), query="INTERSECT", output=True)
    return np.where(r["primID"] >= 0, r["tfar"], np.inf)


def faccia(a, b, c):
    """Un rettangolo da `a`, lungo `b` e alto `c`, a quadretti; davanti dalla parte di b x c."""
    nb, nc = (max(1, int(np.ceil(np.linalg.norm(x) / MAGLIA))) for x in (b, c))
    t, s = (x.ravel()[:, None] for x in np.meshgrid(np.linspace(0, 1, nb + 1), np.linspace(0, 1, nc + 1), indexing="ij"))
    i, j = (x.ravel() for x in np.meshgrid(np.arange(nb), np.arange(nc), indexing="ij"))
    k = i * (nc + 1) + j
    f = np.r_[np.c_[k, k + nc + 1, k + nc + 2], np.c_[k, k + nc + 2, k + 1]]
    return a + b * t + c * s, f


def cuore(scena, b, posato, sporge):
    b = np.array(b, float)
    da, a = b[:3].copy(), b[3:].copy()
    lungo = 0 if a[0] - da[0] > a[2] - da[2] else 2
    largo = 2 - lungo
    if a[largo] - da[largo] < 2 * RIENTRA + 0.04:
        return None
    da[largo] += RIENTRA
    a[largo] -= RIENTRA
    da[lungo] += -0.03 if posato else 0.03
    a[lungo] -= -0.03 if posato else 0.03
    a[1] -= 0.12
    # quanto scende: fino al suolo che c'e' sotto i due fianchi
    t = np.linspace(da[lungo], a[lungo], max(2, int((a[lungo] - da[lungo]) / 0.3)))
    giu = []
    for lato in (da[largo] - 0.12, a[largo] + 0.12):
        o = np.zeros((len(t), 3))
        o[:, lungo], o[:, largo], o[:, 1] = t, lato, da[1] + 0.25
        q = primo(scena, o, np.tile([0, -1.0, 0], (len(t), 1))) - 0.25
        giu.append(np.where(q < GIU, np.maximum(q, 0) + 0.15, SENZA))
    fondo = da[1] - (0.02 if posato else 1) * np.maximum(*giu)
    V, F, m = [], [], 0
    L, A = np.zeros(3), np.array([0, a[1] - (da[1] - GIU - 0.2), 0])
    L[lungo] = a[lungo] - da[lungo]
    S = np.zeros(3)
    S[largo] = a[largo] - da[largo]
    base = np.array([da[0], da[1] - GIU - 0.2, da[2]])
    for dove, x, y, fuori in ((base, L, A, -S), (base + S, L, A, S), (base, S, A, -L), (base + L, S, A, L), (base + A, L, S, np.array([0, 1.0, 0])), *(() if posato else ((base, L, S, np.array([0, -1.0, 0])),))):
        v, f = faccia(dove, x, y)
        n = np.cross(x, y)
        if n @ fuori < 0:
            f = f[:, ::-1]
        fuori = fuori / np.linalg.norm(fuori)
        v[:, 1] = np.maximum(v[:, 1], np.interp(v[:, lungo], t, fondo))
        # davanti ci sono pietre? si tiene dove ce ne sono almeno attorno; sotto il muro sempre
        coperto = primo(scena, v + fuori * 0.45, np.tile(-fuori, (len(v), 1))) < 0.44
        attorno = np.array([coperto[k].mean() for k in cKDTree(v).query_ball_point(v, 0.4)])
        tieni = (attorno >= 0.5) | ((v[:, 1] < da[1] + 0.45) & (not posato))
        f = f[tieni[f].all(1)]
        p = v[f]
        f = f[np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1) > 1e-5]
        sotto = da[1] - v[:, 1]
        avanti = np.where(sotto > -0.03, sporge * np.clip(1 - sotto / 1.1, 0, 1) * (0.55 + 0.9 * onda(v[:, [lungo, 1]], 0.5, 78)), 0) * (abs(fuori[1]) < 0.5 and not posato)
        v = v + fuori * (avanti - onda(v[:, [lungo, 1]], 0.4, 77) * 0.04)[:, None]
        V.append(v)
        F.append(f + m)
        m += len(v)
    V, F = np.concatenate(V), np.concatenate(F)
    return V, F


def main(cartella):
    s = Suoli(cartella)
    V, N, F, m = [], [], [], 0
    for p in DATI["pezzi"]:
        if p["nome"] in MURI + POSATI and "scatola" in p:
            fatto = cuore(s.scena, p["scatola"], p["nome"] in POSATI, SPORGE if p["nome"] == "pilone" else 0.0)
            if fatto is None or not len(fatto[1]):
                continue
            v, f = fatto
            V.append(v)
            N.append(normali(v, f))
            F.append(f + m)
            m += len(v)
    V, N, F = np.concatenate(V), np.concatenate(N), np.concatenate(F)
    pezzi = []
    dove = np.floor(V[F].mean(1)[:, [0, 2]] / 32).astype(int)
    for r in np.unique(dove, axis=0):
        usati, f = np.unique(F[(dove == r).all(1)], return_inverse=True)
        pezzi.append((f"{NOME}{r[0]}_{r[1]}".replace("-", "m"), "rupe_fondo", V[usati], N[usati], np.tile([0.62, 0.6, 0.56, 1.0], (len(usati), 1)), f.reshape(-1, 3)))
    metti(pezzi, NOME)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
