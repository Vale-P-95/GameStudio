"""PROTOTYPE - NOT FOR PRODUCTION
Numbers behind the pieces: true distance between the carved surface and each level, sides shared by
two charts that do not match (cracks), size of the triangles on a QHD screen.
Usage: python3 prova.py [piece...]"""
import sys

import numpy as np
from scipy.spatial import cKDTree

import scolpisci as sc
from pezzi import house

PIXEL = 8.85e-4  # metres per pixel per metre of distance: 1440 rows, 65 degrees


def samples(p, t, step):
    """Points spread evenly over the triangles."""
    a, b, c = p[t[:, 0]], p[t[:, 1]], p[t[:, 2]]
    area = np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2
    rng = np.random.default_rng(1)
    f = np.repeat(np.arange(len(t)), np.maximum(1, np.ceil(area / step ** 2)).astype(int))
    u, v = rng.random(len(f)), rng.random(len(f))
    m = u + v > 1
    u[m], v[m] = 1 - u[m], 1 - v[m]
    return a[f] + (b - a)[f] * u[:, None] + (c - a)[f] * v[:, None]


def pixels(p, t, d):
    """Triangles seen from the front of their piece at distance d: median area and share under 4 px."""
    n = np.cross(p[t[:, 2]] - p[t[:, 0]], p[t[:, 1]] - p[t[:, 0]]) / 2
    axis = sc.unit(n.sum(0)) if np.linalg.norm(n.sum(0)) > 0.2 * np.linalg.norm(n, axis=1).sum() else np.array([0.0, 0, 1])
    a = n @ axis
    a = a[a > 0] / (PIXEL * d) ** 2
    return a.mean(), np.median(a), (a < 4).mean()


def main(names):
    for name, material, make, opts in house():
        if name.startswith("piatto") or (names and name not in names):
            continue
        mat = sc.Material(material, 2.0 if material.startswith("thatch") else 0.8)
        charts = make(mat)
        out = sc.carve(charts, mat, name=name, **opts)
        cracks = []
        for level, eps in enumerate(sc.LEVELS):
            bad = 0.0
            p, t = out["pos"].astype(float), out["tri"][level]
            weld = np.round(p * 1e5).astype(np.int64)
            e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]])
            have = {(tuple(weld[a]), tuple(weld[b])) for a, b in e}
            for c in charts:
                for side in c.shared:
                    keep = side.edge["imp"] > eps
                    q = np.round(side.edge["S"][keep].astype(np.float32).astype(float) * 1e5).astype(np.int64)
                    for a, b in zip(q[:-1], q[1:]):
                        a, b = tuple(a), tuple(b)
                        if a != b and not ((a, b) in have and (b, a) in have):
                            bad += 1
            cracks.append(int(bad))
        # The surface itself, from a sampling much finer than the levels.
        fine = []
        for c in charts:
            ny, nx = c.shape
            y, x = np.nonzero(c.inside > 2.2)
            pick = np.random.default_rng(0).choice(len(x), min(40000, len(x)), replace=False)
            fine.append(sc.surface(c, mat, np.stack([x[pick], y[pick]], -1) * 0.003 + c.lo, 0.045)[0])
        fine = np.concatenate(fine)
        text = []
        for level, eps in enumerate(sc.LEVELS):
            d = cKDTree(samples(out["pos"].astype(float), out["tri"][level], 0.004)).query(fine, workers=2)[0]
            start = max(1.5, 0.5 * eps / PIXEL) if level == 0 else eps / PIXEL
            mean, median, tiny = pixels(out["pos"].astype(float), out["tri"][level], start)
            text.append(f"  {eps * 1e3:2.0f} mm: distance p50 {np.median(d) * 1e3:4.1f} p99 {np.percentile(d, 99) * 1e3:4.1f} "
                        f"max {d.max() * 1e3:4.1f} mm | from {start:4.1f} m: area mean {mean:5.1f}, median {median:4.1f} px, under 4 px {tiny:.0%}")
        print(f"{name}: unmatched shared runs per level {cracks}\n" + "\n".join(text), flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
