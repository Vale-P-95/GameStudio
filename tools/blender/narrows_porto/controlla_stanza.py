"""Controlla una stanza prima di cuocerne la luce: facce al rovescio, oggetti staccati da tutto e superfici stirate.

Uso:
    python controlla_stanza.py rimessa_interno

Dal mezzo della stanza partono raggi in tutte le direzioni: quello che si incontra per primo deve mostrare il dritto,
perché nel gioco il rovescio non si disegna e al suo posto si vede fuori.

Due pezzi si toccano se le loro superfici stanno a meno di 12 mm. Un gruppo che non tocca il resto è un oggetto
sospeso: della sua distanza si stampa anche il vicino, perché un ceppo a 16 mm dalla pietra è solo appoggiato.
Le UV sono metri veri divisi per il lato della texture: in ogni quadretto si misura quanti pixel cadono in un metro
nelle due direzioni, e se una è più di una volta e mezza l'altra la superficie è stirata.
"""

import importlib
import sys
from collections import Counter, defaultdict

import bpy  # noqa: F401  mathutils esiste solo dopo bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pezzi_interni import raddrizza
from pezzi_veri import Cantiere

TOCCA, PASSO, PIXEL = 0.012, 0.05, 2048


def raccogli(stanza):
    """[(nome del gruppo, materiale, punti, facce, uv)] di tutta la stanza."""
    pezzi = []
    for i, (gruppo, fatti) in enumerate(stanza.PARTI.items()):
        c = Cantiere(700 + i)
        for j, fai in enumerate(fatti):
            prima = {m: len(v) for m, v in c.parti.items()}
            fai(c)
            for m, v in c.parti.items():
                pezzi += [(f"{gruppo}/{j}", m, np.asarray(x[0], float), np.asarray(x[1]), x[2]) for x in v[prima.get(m, 0):]]
    return pezzi


def lungo_gli_spigoli(p, f, caso, quanti=500):
    """Punti ogni 5 cm sugli spigoli: bastano a trovare chi tocca chi."""
    e = np.concatenate([f[:, [a, (a + 1) % f.shape[1]]] for a in range(f.shape[1])])
    e = np.unique(np.sort(e, 1), axis=0)
    a, b = p[e[:, 0]], p[e[:, 1]]
    lunghi = np.linalg.norm(b - a, axis=1)
    punti = [p]
    for s in range(1, min(60, int(lunghi.max() / PASSO) + 1)):
        w = lunghi > s * PASSO
        punti.append(a[w] + (b[w] - a[w]) * (s * PASSO / lunghi[w])[:, None])
    punti = np.concatenate(punti)
    return punti[caso.choice(len(punti), quanti, replace=False)] if len(punti) > quanti else punti


def rovesci(stanza, pezzi, raggi=20000):
    c = Cantiere(1)
    c.parti = defaultdict(list)
    for _, m, p, f, uv in pezzi:
        c.parti[m].append((p, f, uv, None, None))
    raddrizza(c)
    punti, facce, di = [], [], []
    for m, parti in c.parti.items():
        for p, f, *_ in parti:
            facce += [tuple(int(h) + len(punti) for h in q) for q in f]
            punti += [Vector(q) for q in p]
            di += [m] * len(f)
    albero = BVHTree.FromPolygons(punti, facce)
    (x0, y0, z0), (x1, y1, _) = stanza.DENTRO
    occhio = Vector(((x0 + x1) / 2, (y0 + y1) / 2, z0 + 1.6))
    male, caso = Counter(), np.random.default_rng(1)
    for d in caso.normal(size=(raggi, 3)):
        dove, normale, faccia, _ = albero.ray_cast(occhio, Vector(d).normalized())
        if dove is not None and normale.dot(Vector(d)) > 0:
            male[di[faccia], tuple(np.round(normale))] += 1
    print(f"facce al rovescio viste dal mezzo della stanza: {100 * sum(male.values()) / raggi:.1f}%", male.most_common(4))


def staccati(pezzi):
    punti, facce, di = [], [], []
    for k, (_, _, p, f, _) in enumerate(pezzi):
        facce += [tuple(int(h) + len(punti) for h in q) for q in f]
        punti += [Vector(q) for q in p]
        di += [k] * len(f)
    albero = BVHTree.FromPolygons(punti, facce)
    padre = list(range(len(pezzi)))

    def capo(a):
        while padre[a] != a:
            padre[a] = padre[padre[a]]
            a = padre[a]
        return a

    caso = np.random.default_rng(1)
    for k, (_, _, p, f, _) in enumerate(pezzi):
        for x in lungo_gli_spigoli(p, f, caso):
            for colpo in albero.find_nearest_range(Vector(x), TOCCA):
                padre[capo(di[colpo[2]])] = capo(k)
    gruppi = defaultdict(list)
    for k in range(len(pezzi)):
        gruppi[capo(k)].append(k)
    gruppi = sorted(gruppi.values(), key=len, reverse=True)
    print(f"pezzi {len(pezzi)}, collegati fra loro {len(gruppi[0])}")
    for q in gruppi[1:]:
        p = np.concatenate([pezzi[k][2] for k in q])
        if len(q) < 3 or np.ptp(p, axis=0).max() < 0.05:  # conci e trucioli stanno nella malta o per terra
            continue
        mio, vicino = set(q), (9.0, None)
        for raggio in (0.035, 0.1, 0.4):
            for x in p[caso.choice(len(p), min(600, len(p)), replace=False)]:
                for colpo in albero.find_nearest_range(Vector(x), raggio):
                    if di[colpo[2]] not in mio and colpo[3] < vicino[0]:
                        vicino = (colpo[3], pezzi[di[colpo[2]]][:2])
            if vicino[0] < raggio:
                break
        nomi = Counter(pezzi[k][:2] for k in q).most_common(2)
        print(f"  staccato di {vicino[0] * 1000:.0f} mm da {vicino[1]}: {nomi} {p.min(0).round(2)} {p.max(0).round(2)}")


def stirate(pezzi):
    misure = defaultdict(list)
    for _, materiale, p, f, uv in pezzi:
        if f.shape[1] != 4:
            continue
        a, b = p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]]
        area, base = np.linalg.norm(np.cross(a, b), axis=1) / 2, np.linalg.norm(a, axis=1)
        ok = (area > 1e-7) & (base > 1e-6)
        if not ok.any():
            continue
        a, b, area, base, u = a[ok], b[ok], area[ok], base[ok], uv[ok]
        lati = np.stack([np.stack([base, base * 0], 1), np.stack([(a * b).sum(1) / base, 2 * area / base], 1)], 1)
        s = np.linalg.svd(np.linalg.solve(lati, np.stack([u[:, 1] - u[:, 0], u[:, 2] - u[:, 0]], 1)), compute_uv=False)
        misure[materiale].append(np.c_[area, s])
    for materiale, v in sorted(misure.items()):
        v = np.concatenate(v)
        v = v[np.argsort(v[:, 2])]
        meta = v[np.searchsorted(np.cumsum(v[:, 0]), v[:, 0].sum() / 2), 2] * PIXEL
        male = v[v[:, 1] > 1.5 * v[:, 2], 0].sum()
        print(f"  {materiale:10s} {v[:, 0].sum():6.1f} m2, {meta:6.0f} px al metro con una texture da {PIXEL}, stirata al {100 * male / v[:, 0].sum():.0f}%")


if __name__ == "__main__":
    modulo = importlib.import_module(sys.argv[1])
    tutti = raccogli(modulo)
    rovesci(modulo, tutti)
    staccati(tutti)
    stirate(tutti)
