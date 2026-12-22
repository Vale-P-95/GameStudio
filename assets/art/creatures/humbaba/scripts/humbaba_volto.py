"""Humbaba: volto pulito. Le schegge di texture (chiare o scure rispetto a cio' che le circonda in 3D) prendono il colore della pelle attorno;
i due riflessi dipinti sulle sopracciglia spariscono; la palpebra attorno all'occhio diventa carne rossa come nel concept.
Uso: humbaba_volto.py glb in.png occhi.json out.png"""
import sys, json, os, numpy as np, cv2; from scipy.spatial import cKDTree
sys.path.insert(0, __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), *[".."] * 5, "tools", "creature_pipeline")); from texel import Texel
im = cv2.imread(sys.argv[2]).astype(np.float32); t = Texel(sys.argv[1], im.shape[0]); P, N = t.P, t.N; c = im[t.yy, t.xx]; st = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1))
I = np.nonzero((P[:, 1] > 3.42) & (P[:, 1] < 4.32) & (np.abs(P[:, 0]) < .46) & (P[:, 2] > .05))[0]; p, n = P[I], N[I]; o = c[I].copy(); print("volto", len(I))
rng = np.random.default_rng(1); X = np.concatenate([p, n * .02], 1)                                   # vicini anche per orientamento: una piega non prende il colore dell'altra
def mediana(col, raggio, k, passo=80000):
    B = rng.permutation(len(I))[:passo]; tr = cKDTree(X[B]); f = np.empty((len(B), 3), np.float32)
    f = np.median(col[B][tr.query(X[B], k, workers=2)[1]], 1); d, j = tr.query(X, 4, workers=2); w = 1 / (d + 1e-4); return (f[j] * w[..., None]).sum(1) / w.sum(1)[:, None]
for giro in range(3):
    m = mediana(o, .02, 60); d = (o - m).mean(1); w = st(13, 28, np.abs(d)) ; print("schegge", (w > .5).sum()); s = cv2.GaussianBlur  # solo cio' che stacca molto
    o = o * (1 - w[:, None]) + m * w[:, None]
for x, z in ((-.121, 4.047), (.121, 4.037)):                                                          # riflessi dipinti sulle sopracciglia
    r = np.hypot((p[:, 0] - x) / .036, (p[:, 1] - z) / .042); an = (r > 1.1) & (r < 1.6) & (n[:, 2] > .3); B = np.nonzero(an)[0]; lum = o[B].mean(1); B = B[(lum > np.quantile(lum, .25)) & (lum < np.quantile(lum, .8))]; B = B[::max(1, len(B) // 20000)]
    J = np.nonzero((r < 1.15) & (p[:, 2] > p[B][:, 2].min() - .05))[0]; dd, k = cKDTree(p[B][:, :2]).query(p[J][:, :2], 400, workers=2); q = o[B][k].mean(1); w = st(1.12, .8, r[J])[:, None]; g = (o[J] - m[J]); o[J] = o[J] * (1 - w) + (q + g * .5) * w
for e in json.load(open(sys.argv[3]))["occhi"]:                                                       # palpebra di carne rossa, sfumata nella pelle
    r = np.hypot((p[:, 0] - e["c"][0]) / e["a"], (p[:, 1] - e["c"][1]) / np.where(p[:, 1] > e["c"][1], e["su"], e["giu"])); l = m.mean(1); w = st(1.75, 1.15, r) * .9 * (p[:, 2] > np.median(p[r < .9][:, 2]) - .09)
    car = np.stack([np.interp(r, [0, 1, 1.25, 1.75], v) for v in ((30, 38, 58, 74), (30, 40, 66, 88), (84, 98, 128, 146))], 1); o = o * (1 - w[:, None]) + (car * (.9 + .1 * np.clip(l / 90, .5, 1.4))[:, None]) * w[:, None]
gr = cv2.GaussianBlur(rng.normal(size=(512, 512)).astype(np.float32), (0, 0), 1.3); gr *= 2.5 / gr.std(); o += gr[t.yy[I] % 512, t.xx[I] % 512][:, None]
im[t.yy[I], t.xx[I]] = o; cv2.imwrite(sys.argv[4], t.riempi(im).clip(0, 255).astype(np.uint8))
