"""Volpe: colori della tavola. Mantello rosso mattone, bianchi crema senza chiazze grigie, ori piu' chiari, ciocche di petto e code piu' leggibili.
Gli spostamenti (L*a*b*) sono la differenza misurata tra la tavola e il render in stile C. Uso: volpe_colori.py glb in.png out.png"""
import sys, os, numpy as np, cv2
sys.path.insert(0, __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), *[".."] * 5, "tools", "creature_pipeline")); from texel import Texel
im = cv2.imread(sys.argv[2]); t = Texel(sys.argv[1], im.shape[0]); P = t.P; st = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1))
im = t.riempi(im.astype(np.float32)).clip(0, 255).astype(np.float32); Z = cv2.cvtColor(im / 255, cv2.COLOR_BGR2LAB); med = cv2.GaussianBlur(Z[..., 0], (0, 0), 14); larga = cv2.GaussianBlur(Z[..., 0], (0, 0), 70)
L, A, B = (Z[..., k][t.yy, t.xx] for k in range(3)); M, G = med[t.yy, t.xx], larga[t.yy, t.xx]; C = np.hypot(A, B); occhio = np.min([np.hypot(P[:, 0] - s * .061, P[:, 1] - .7313) for s in (-1, 1)], 0) < .030
perla = np.hypot(P[:, 0], P[:, 1] - .474) < .03
r = st(12, 19, A) * st(20, 28, C); w = st(50, 62, M) * st(24, 15, C) * ~perla; oro = st(20, 27, B) * st(14, 10, A) * st(40, 50, L) * ~occhio * (1 - w)
L2 = L + 2 * r + 5 * oro + w * (.55 * np.clip(84 - M, -4, 30)); A2 = A + 1.5 * r - w * .5 * np.clip(A - 3, 0, 9); B2 = B - 4.5 * r + w * .75 * (9 - B)
cr = (w * 1.0 + r * .7 + oro * .7) * (L - M); L2 += np.clip(cr, -11, 8)                                 # contrasto delle ciocche
q = np.stack([L2.clip(0, 97), A2, B2], -1)[None].astype(np.float32); o = cv2.cvtColor(q, cv2.COLOR_LAB2BGR)[0] * 255; im[t.yy, t.xx] = o; cv2.imwrite(sys.argv[3], t.riempi(im).clip(0, 255).astype(np.uint8)); print("ruggine", r.mean().round(2), "bianco", w.mean().round(2), "oro", oro.mean().round(2))
