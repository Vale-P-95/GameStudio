"""Pelle a scaglie della testa nuova anche sul tratto vecchio dei colli: srotola il collo della testa in una mappa (angolo, lunghezza) e la stende
sotto il taglio, in continuita', sfumando nel muschio alla base. Uso: orochi_colli.py corpo.glb corpo_BC.png testa.glb testa_BC.png curve.json out.png"""
import sys, json, numpy as np, cv2
sys.path.insert(0, __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), *[".."] * 5, "tools", "creature_pipeline")); from texel import Texel
CG, CT, TG, TT, CJ, OUT = sys.argv[1:7]; K = json.load(open(CJ)); S, T, T0 = K["S"], K["T"], K["T0"]; v3 = lambda p: np.array(p, float); uni = lambda v: v / np.linalg.norm(v)
st = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1)); bl = lambda P: np.c_[P[:, 0], -P[:, 2], P[:, 1]]
im = cv2.imread(TT).astype(np.float32); t = Texel(TG, 2048); P = bl(t.P); c = cv2.resize(im, (2048, 2048), interpolation=cv2.INTER_AREA)[t.yy, t.xx]; AP = np.array(K["AP"]); g = np.gradient(AP, axis=0); AT = g / np.linalg.norm(g, axis=1)[:, None]; AS = np.r_[0, np.cumsum(np.linalg.norm(np.diff(AP, axis=0), axis=1))]
I = np.nonzero(P[:, 1] > -.09)[0]; P, c = P[I], c[I]; k = np.concatenate([((q[:, None] - AP) ** 2).sum(-1).argmin(1) for q in np.array_split(P, 40)]); q = P - AP[k]; D = np.cross([1., 0, 0], AT[k]); D *= np.sign(D[:, 2:3]); th = np.arctan2(q[:, 0], (q * D).sum(1)); tt = AS[k] + (q * AT[k]).sum(1)
W, Hh = 768, 600; tm = .98; a = np.zeros((Hh, W, 3)); n = np.zeros((Hh, W)); ix = ((th % (2 * np.pi)) / (2 * np.pi) * W).astype(int) % W; iy = ((tt - T0) / (tm - T0) * Hh).astype(int); m = (iy >= 0) & (iy < Hh); np.add.at(a, (iy[m], ix[m]), c[m]); np.add.at(n, (iy[m], ix[m]), 1)
M = a / np.maximum(n, 1)[..., None]; M = cv2.inpaint(np.concatenate([M, M, M], 1).astype(np.uint8), (np.concatenate([n, n, n], 1) == 0).astype(np.uint8), 4, cv2.INPAINT_TELEA)[:, W:2 * W].astype(np.float32)
def leggi(th, tt):
    """mappa ripetuta lungo il collo, con le giunte sfumate"""
    f = .10; per = tm - T0 - f; u = (tt - T0) % per; Mw = np.concatenate([M, M[:, :1]], 1)
    def s(u):
        x, y = (th % (2 * np.pi)) / (2 * np.pi) * W, np.clip(u / (tm - T0) * Hh, 0, Hh - 1.001); i, j = x.astype(int) % W, y.astype(int); fx, fy = (x - np.floor(x))[:, None], (y - j)[:, None]
        return (Mw[j, i] * (1 - fx) + Mw[j, i + 1] * fx) * (1 - fy) + (Mw[j + 1, i] * (1 - fx) + Mw[j + 1, i + 1] * fx) * fy
    w = st(0, f, u)[:, None]; return s(u) * w + s(u + per) * (1 - w)
im = cv2.imread(CT).astype(np.float32); t = Texel(CG, im.shape[0]); P = bl(t.P); I = np.nonzero((P[:, 2] > 9.5) & (np.abs(P[:, 0]) < 14) & (P[:, 1] < -5))[0]; P = P[I]; c = im[t.yy[I], t.xx[I]]; best = np.full(len(P), 9e9); nuovo = c.copy(); peso = np.zeros(len(P))
for e in K["colli"]:
    if not e["ax"]: continue
    A = [v3(p) for p in e["ax"]][:e["j"] + 2]; j = e["j"]; J = A[j]; R0 = uni(np.cross(v3(e["f"]), [0, 0, 1.])); l = [np.linalg.norm(A[i + 1] - A[i]) for i in range(j + 1)]
    for i in range(j + 1):
        a, b = A[i], A[i + 1]; d = b - a; tg = uni(d); h = np.clip((P - a) @ d / (d @ d), -.9 if i == 0 else 0, 1); q = P - a - h[:, None] * d; r = np.linalg.norm(q, axis=1); m = (r < best) & (r < 4.4); best[m] = r[m]
        s = (h * l[i] - sum(l[i:j])) if i < j else h * l[i]; R = uni(R0 - tg * (tg @ R0)); D = np.cross(R, tg); th = np.arctan2(q @ R, q @ D); nuovo[m] = leggi(th[m], e["t0"] + np.where(s[m] < 0, s[m] + 1.1, s[m] * (1 - 1.1 / 4.6) + 1.1) / S / e["stretch"]); alt = s + sum(l[:j]); peso[m] = st(-1.2, 1.6, alt[m]) * st(4.4, 2.7, r[m])
b, g, r = c.T; verde = st(4, 22, g - np.maximum(r, b)); peso *= 1 - .9 * verde * st(1, .5, peso); o = c.copy(); o[:] = c * (1 - peso[:, None]) + nuovo * peso[:, None]; im[t.yy[I], t.xx[I]] = o; cv2.imwrite(OUT, t.riempi(im).clip(0, 255).astype(np.uint8)); print("texel", (peso > .5).sum())
