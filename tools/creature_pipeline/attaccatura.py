"""Attaccatura dei capelli pulita: pelle e ciocche si separano con la geometria, poi ogni parte prende solo il suo colore.

Uso: python attaccatura.py modello.glb BC.png volto.json uscita.png
volto.json: {"volto": [x, y, rx, ry], "sotto": y minima, "salva": [[x, y, rx, ry], ...]}  (metri, glTF: y in alto, z davanti)
`volto` è un ovale sicuramente di pelle; `salva` sono le zone da non toccare (occhi, sopracciglia, labbra).

`sopra` è l'altezza oltre la quale ci sono solo capelli.

Sulla mesh si risolve un'equazione del calore fra semi di pelle e semi di capelli, con le pieghe concave quasi isolanti:
il confine cade nella piega fra ciocca e fronte e non segue le macchie della texture.
"""
import json
import os
import sys

import cv2
import numpy as np
import trimesh
from scipy.sparse import coo_matrix, diags
from scipy.sparse.linalg import spsolve
from scipy.spatial import cKDTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from texel import Texel


def ramp(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def skin_mask(t, img, cfg):
    """Quanto ogni texel è pelle (1) o capelli (0), deciso dalle pieghe della mesh; e la profondità minima del volto."""
    P, c = t.P, img[t.yy, t.xx]
    fx, fy, rx, ry = cfg["volto"]
    low = cfg["sotto"]
    m = t.mesh
    v, inv = np.unique(np.asarray(m.vertices).round(5), axis=0, return_inverse=True)
    g = trimesh.Trimesh(v, inv.ravel()[m.faces], process=False)
    # colore di ogni vertice: mediana dei texel vicini
    head = np.nonzero(P[:, 1] > low - .02)[0]
    s = head[:: max(1, len(head) // 600000)]
    col = np.median(c[s][cKDTree(P[s]).query(v, 9, workers=4)[1]], axis=1)
    lum, warm = col.mean(1), col[:, 2] - col[:, 0]
    use = v[:, 1] > low
    oval = np.hypot((v[:, 0] - fx) / rx, (v[:, 1] - fy) / ry)
    front = v[:, 2] > np.quantile(v[use & (oval < 1), 2], .5) - .05
    skin = use & front & (oval < 1)
    hair = use & (lum < 62) & ((oval > 1.8) | (v[:, 1] > cfg["sopra"]) | ~front)
    neck = use & (lum > 105) & (warm > 25) & (v[:, 1] < fy - ry)
    e = g.edges_unique
    d = v[e[:, 1]] - v[e[:, 0]]
    ln = np.linalg.norm(d, axis=1) + 1e-9
    dn = g.vertex_normals[e[:, 1]] - g.vertex_normals[e[:, 0]]
    conc = np.degrees(np.maximum(0, -(dn * d).sum(1) / ln))
    w = np.exp(-(conc / 3.5) ** 2) + 1e-4
    n = len(v)
    W = coo_matrix((np.r_[w, w], (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (n, n)).tocsr()
    seed = np.where(skin | neck, 1.0, 0.0)
    fixed = skin | neck | hair
    # il colore della base dà solo una spinta leggera dove la geometria non decide
    pull = 2e-3
    guess = ramp(lum, 60, 100)
    A = diags(np.asarray(W.sum(1)).ravel() + fixed * 1e4 + pull) - W
    h = spsolve(A.tocsc(), fixed * 1e4 * seed + pull * guess)
    print("vertici", int(use.sum()), "pelle", int((h[use] > .5).sum()))
    # valore per texel dalle coordinate baricentriche della sua faccia
    tri = g.triangles[t.F]
    bar = trimesh.triangles.points_to_barycentric(tri.astype(np.float64), P.astype(np.float64)).clip(-.2, 1.2)
    f = np.nan_to_num((h[g.faces[t.F]] * bar).sum(1), nan=.5)
    is_skin = ramp(f, .42, .58)
    return is_skin, v[skin, 2].min()


def main():
    img = cv2.imread(sys.argv[2]).astype(np.float32)
    with open(sys.argv[3]) as fh:
        cfg = json.load(fh)
    t = Texel(sys.argv[1], img.shape[0])
    P, c = t.P, img[t.yy, t.xx]
    _, fy, _, ry = cfg["volto"]
    low = cfg["sotto"]
    is_skin, depth = skin_mask(t, img, cfg)
    I = np.nonzero((P[:, 1] > low) & (P[:, 1] < fy + 3 * ry))[0]
    p, q, k = P[I], c[I], is_skin[I]
    ql = q.mean(1)
    keep = np.zeros(len(I))
    for x, y, a, b in cfg["salva"]:
        keep = np.maximum(keep, ramp(np.hypot((p[:, 0] - x) / a, (p[:, 1] - y) / b), 1.15, .95) * (p[:, 2] > depth - .02))
    rng = np.random.default_rng(0)

    def fill(good, k_near):
        pool = np.nonzero(good)[0]
        pool = pool[rng.permutation(len(pool))[:120000]]
        dist, j = cKDTree(p[pool]).query(p, k_near, workers=4)
        ww = 1 / (dist + .002)
        return (q[pool][j] * ww[..., None]).sum(1) / ww.sum(1)[:, None]

    skin_ok = (k > .98) & (ql > 112) & (q[:, 2] - q[:, 0] > 18) & (keep < .01)
    hair_ok = (k < .02) & (ql < 62)
    wrong_skin = k * (1 - ramp(ql, 98, 122)) * (1 - keep)      # scuro sulla pelle
    near = fill(hair_ok, 24)
    off = np.linalg.norm(q - near, axis=1) * (ql > near.mean(1) - 4)
    wrong_hair = (1 - k) * np.maximum(ramp(ql, 58, 80), ramp(off, 26, 46) * ramp(q[:, 2] - q[:, 0], 14, 24))  # pelle sulle ciocche
    wrong_hair *= (1 - ramp(q[:, 1] - np.maximum(q[:, 0], q[:, 2]), 4, 14))  # le ciocche verdi d'alga restano
    out = q * (1 - wrong_skin[:, None]) + fill(skin_ok, 64) * wrong_skin[:, None]
    dark = near * (.9 + .2 * np.clip(ql / 120, 0, 1))[:, None]
    out = out * (1 - wrong_hair[:, None]) + dark * wrong_hair[:, None]
    print("pelle ripulita", int((wrong_skin > .5).sum()), "ciocche ripulite", int((wrong_hair > .5).sum()))
    img[t.yy[I], t.xx[I]] = out
    if len(sys.argv) > 5:  # maschera di controllo
        dbg = img.copy()
        dbg[t.yy, t.xx] = np.stack([255 * (1 - is_skin), 80 + 0 * is_skin, 255 * is_skin], 1)
        cv2.imwrite(sys.argv[5], t.riempi(dbg).clip(0, 255).astype(np.uint8))
    cv2.imwrite(sys.argv[4], t.riempi(img).clip(0, 255).astype(np.uint8))


if __name__ == "__main__":
    main()
