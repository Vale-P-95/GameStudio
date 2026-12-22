"""Manticora: due correzioni alle mappe tecniche del volto (i colori non cambiano).

- rilievo (N): appiattisce la riga orizzontale che la base ha all'altezza degli occhi;
- ORM: occhi lucidi (roughness 0,18) invece che opachi come la pelle, altrimenti sotto la luce le pupille diventano grigie.

Uso: python 03_occhi_lucidi_e_rilievo.py manticora.glb BC.png N.png ORM.png N_out.png ORM_out.png
"""
import sys

import numpy as np
import trimesh
from PIL import Image
from scipy.ndimage import gaussian_filter

Z, OCCHI, RAGGIO = 1.522, ((-.1076, 1.481), (.1076, 1.481)), .034
glb, fbc, fn, form, on, oorm = sys.argv[1:7]
g = max(trimesh.load(glb).geometry.values(), key=lambda m: len(m.faces))
bc, n, orm = (np.asarray(Image.open(f).convert("RGB")).copy() for f in (fbc, fn, form))
H, W = bc.shape[:2]
t3, uv = g.vertices[g.faces], g.visual.uv[g.faces]
front = t3[..., 2].mean(1) > g.bounds[1][2] * .45
sel = front & (t3[..., 1].max(1) > 1.44) & (t3[..., 1].min(1) < 1.53)
occhio = np.zeros((H, W), np.float32)
for t, q in zip(t3[sel], uv[sel]):
    p = np.c_[q[:, 0] * W - .5, (1 - q[:, 1]) * H - .5]
    x0, y0 = np.floor(p.min(0) - 1).astype(int); x1, y1 = np.ceil(p.max(0) + 1).astype(int)
    yy, xx = np.mgrid[max(y0, 0):min(y1, H - 1) + 1, max(x0, 0):min(x1, W - 1) + 1]
    M = np.array([p[1] - p[0], p[2] - p[0]]).T
    if abs(np.linalg.det(M)) < 1e-9:
        continue
    b = np.linalg.solve(M, np.array([xx.ravel() - p[0, 0], yy.ravel() - p[0, 1]]))
    b = np.array([1 - b.sum(0), b[0], b[1]]); k = (b > -.15).all(0)
    P = (b.T @ t)[k]; yy, xx = yy.ravel()[k], xx.ravel()[k]
    f = np.clip((.0045 - np.abs(P[:, 1] - Z)) / .002, 0, 1)[:, None]
    n[yy, xx] = np.round(n[yy, xx] * (1 - f) + np.array([128, 128, 255]) * f)
    c = bc[yy, xx].astype(int)
    for ex, ez in OCCHI:
        m = (np.hypot(P[:, 0] - ex, P[:, 1] - ez) < RAGGIO) & (c[:, 2] >= c[:, 0] - 8)
        occhio[yy[m], xx[m]] = 1
print("texel degli occhi", int(occhio.sum()))
s = np.clip(gaussian_filter(occhio, 2) * 1.3, 0, 1)
orm[..., 1] = np.round(orm[..., 1] * (1 - s) + 46 * s)
Image.fromarray(n).save(on, compress_level=1); Image.fromarray(orm).save(oorm, compress_level=1)
