"""Crepe in un muro rivolto a -y: linee spezzate in (x, z), dalla nascita alla punta."""

from itertools import pairwise

import numpy as np


def distanza(crepe, x, z):
    """Distanza dalla crepa più vicina, verso (da che lato) e larghezza in quel punto."""
    d = np.full(len(x), 9.0)
    lato = np.ones(len(x))
    largo = np.zeros(len(x))
    via = np.zeros((len(x), 2))  # dalla crepa verso il punto
    q = np.stack([x, z], 1)
    for linea in crepe:
        punti = np.array(linea)
        for k, (a, b) in enumerate(pairwise(punti)):
            t = np.clip((q - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
            v = q - (a + t[:, None] * (b - a))
            dd = np.linalg.norm(v, axis=1)
            meglio = dd < d
            d = np.where(meglio, dd, d)
            croce = (b - a)[0] * v[:, 1] - (b - a)[1] * v[:, 0]
            lato = np.where(meglio, np.sign(croce) + (croce == 0), lato)
            lungo = 1 - (k + t) / (len(punti) - 1)  # si apre dove nasce, si chiude in punta
            largo = np.where(meglio, 0.008 + 0.022 * np.sin(np.pi * (0.15 + 0.8 * (1 - lungo))), largo)
            fianco = np.array((-(b - a)[1], (b - a)[0])) / np.linalg.norm(b - a)
            via = np.where(meglio[:, None], np.where(dd[:, None] > 1e-6, v / (dd[:, None] + 1e-12), fianco), via)
    return d, lato, largo, via


def spacca(crepe, parte, faccia=0.0):
    """Apre la crepa in un pezzo: toglie le facce a cavallo, porta i punti sui due labbri e chiude i fianchi."""
    p, f, u, c, liscio = parte
    d, lato, largo, via = distanza(crepe, p[:, 0], p[:, 2])
    davanti = p[:, 1] < faccia + 0.09
    labbro = largo / 2 + 0.004 * np.sin(p[:, 2] * 23) * np.sin(p[:, 2] * 9 + 1)  # irregolare ma senza denti
    stretti = davanti & (d < labbro)
    p = p.copy()
    p[stretti] += np.c_[via[:, 0], 0 * d, via[:, 1]][stretti] * (labbro - d)[stretti, None]
    a_cavallo = davanti[f].all(1) & (d[f].min(1) < 0.07) & (lato[f].max(1) != lato[f].min(1))
    tolte, f, u = f[a_cavallo], f[~a_cavallo], u[~a_cavallo]
    if not len(tolte):
        return (p, f, u, c, liscio), None
    lati_tolti = {tuple(sorted(e)) for q in tolte for e in zip(q, np.roll(q, -1))}
    orli = [(i, j) for q in f for i, j in zip(q, np.roll(q, -1)) if tuple(sorted((i, j))) in lati_tolti]
    if not orli:
        return (p, f, u, c, liscio), None
    orli = np.array(orli)
    # i punti rimasti sul taglio si portano tutti sul labbro: la linea resta quella della crepa, senza denti di griglia
    taglio = np.unique(orli)
    taglio = taglio[davanti[taglio] & ~stretti[taglio]]
    p[taglio] += np.c_[via[:, 0], 0 * d, via[:, 1]][taglio] * np.clip(labbro - d, -0.035, 0)[taglio, None]
    punti = np.concatenate([p, p + (0, 0.06, 0)])
    fianchi = np.c_[orli[:, 1], orli[:, 0], orli[:, 0] + len(p), orli[:, 1] + len(p)]
    colore = np.concatenate([c * 0.55, c * 0.18])
    return (p, f, u, c, liscio), (punti, fianchi, punti[fianchi][:, :, [1, 2]] / 1.5, colore, False)
