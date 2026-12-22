"""Bordo scuro continuo sul padiglione delle orecchie della volpe: la base lo aveva a puntini. Uso: volpe_orecchie.py glb in.png out.png"""
import sys, numpy as np, cv2
sys.path.insert(0, __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), *[".."] * 5, "tools", "creature_pipeline")); from texel import Texel
im = cv2.imread(sys.argv[2]).astype(np.float32); t = Texel(sys.argv[1], im.shape[0]); P, N = t.P, t.N; c = im[t.yy, t.xx]; n = c.copy()
st = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1))
zo = np.median(P[(np.abs(np.abs(P[:, 0]) - .06) < .02) & (P[:, 1] > .72) & (P[:, 1] < .74) & (P[:, 2] > .2), 2]); print("z occhi", zo)
for s in (-1, 1):
    x, y, z = P[:, 0] * s, P[:, 1], P[:, 2]; o = (y > .83) & (y < 1.0) & (z > zo - .22) & (x > 0) & (x < .25); I = np.nonzero(o)[0]
    print(s, len(I), x[I].max(), y[I].max(), z[I].min(), z[I].max())
    yb = np.linspace(.83, y[I].max(), 60); k = np.clip(np.digitize(y[I], yb) - 1, 0, 58); xm = np.array([x[I][k == j].max() if (k == j).any() else np.nan for j in range(59)]); g = ~np.isnan(xm)
    xm = np.convolve(np.pad(np.interp(np.arange(59), np.arange(59)[g], xm[g]), 2, "edge"), np.ones(5) / 5, "valid"); d = np.interp(y[I], (yb[1:] + yb[:-1]) / 2, xm) - x[I]
    m = st(.0135, .0075, d) * st(-.15, .1, N[I, 2]) * st(.845, .875, y[I])
    n[I] = c[I] * (1 - m[:, None]) + np.array([26, 24, 34], np.float32) * m[:, None]
im[t.yy, t.xx] = n; cv2.imwrite(sys.argv[3], t.riempi(im).clip(0, 255).astype(np.uint8))
