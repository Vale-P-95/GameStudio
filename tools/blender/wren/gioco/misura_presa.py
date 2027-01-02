"""Misura polsi, avambracci e pelle del pollice lungo una mossa intera.

python misura_presa.py <wren_intero.glb> <cartella con le pose .json di tools/godot/sword_grip.gd>

Per ogni scena stampa il valore peggiore fra tutti i fotogrammi e quando capita. Angoli in gradi dal riposo."""
import glob, json, os, re, sys
import numpy as np
from scipy.spatial.transform import Rotation as Ro

import presa


def polare(a):
    u, _, v = np.linalg.svd(a)
    return u @ v


def polso(p, r, lato):
    """(ulnare +, flessione +, rotazione dell'avambraccio) dalla posa di riposo r"""
    f, h = "DEF-forearm" + lato, "DEF-hand" + lato
    rel = polare((np.linalg.inv(r[f]) @ r[h])[:3, :3]).T @ polare((np.linalg.inv(p[f]) @ p[h])[:3, :3])
    q = Ro.from_matrix(rel).as_quat()
    giro = (2 * np.arctan2(q[1], q[3]) + np.pi) % (2 * np.pi) - np.pi
    resto = (Ro.from_matrix(rel) * Ro.from_rotvec([0, -giro, 0])).as_rotvec()
    s = 1 if lato == ".L" else -1
    return np.degrees([resto[0], s * resto[2], s * giro])


def main(corpo, cartella):
    mani = {}
    for lato, nome in ((".R", "wren_mano_dx"), (".L", "wren_mano_sx")):
        m = presa.Mano(corpo, nome)
        r = {n: np.linalg.inv(m.B[i]) for i, n in enumerate(m.ossa)}
        R = m.posa(r)
        t = m.i.reshape(-1, 3)
        e = np.unique(np.sort(np.vstack([t[:, a] for a in ([0, 1], [1, 2], [2, 0])]), 1), axis=0)
        z = m.P[:, [i for i, n in enumerate(m.ossa) if n.startswith("DEF-thumb")]].sum(1)
        l = np.linalg.norm(R[e[:, 0]] - R[e[:, 1]], axis=1)
        k = (l > 1e-4) & (z[e].min(1) > 0.5)
        mani[lato] = m, r, e[k], l[k]
    scene = {}
    for f in sorted(glob.glob(os.path.join(cartella, "*.json"))):
        n, t = re.match(r"(.+)_(\d+)\.json", os.path.basename(f)).groups()
        p = {a: np.array(b) for a, b in json.load(open(f)).items() if isinstance(b, list)}
        for lato, (m, r, e, l) in mani.items():
            X = m.posa(p)
            s = np.linalg.norm(X[e[:, 0]] - X[e[:, 1]], axis=1) / l
            u, fl, g = polso(p, r, lato)
            scene.setdefault((n, lato), []).append((int(t), np.hypot(u, fl), u, fl, g, np.percentile(s, 99), s.max()))
    for (n, lato), v in scene.items():
        v = np.array(sorted(v))
        i, j = v[:, 1].argmax(), v[:, 5].argmax()
        print("%-8s %s %3d pose | polso %3.0f a %3d/60 (ulnare %4.0f..%3.0f, flessione %4.0f..%3.0f) avambraccio %4.0f..%4.0f | pelle del pollice p99 x%.2f, massimo x%.2f a %d/60"
              % (n, "dx" if lato == ".R" else "sx", len(v), v[i, 1], v[i, 0], v[:, 2].min(), v[:, 2].max(), v[:, 3].min(),
                 v[:, 3].max(), v[:, 4].min(), v[:, 4].max(), v[j, 5], v[:, 6].max(), v[j, 0]))


if __name__ == "__main__":
    main(*sys.argv[1:3])
