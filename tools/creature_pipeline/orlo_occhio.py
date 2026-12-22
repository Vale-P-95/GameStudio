"""Orlo degli occhi: attorno alla calotta di occhi_calotta.py i resti dell'occhio dipinto sulla base (iride, bianco, schegge) diventano la rima scura della
palpebra, senza toccare il pelo o la pelle. Uso: orlo_occhio.py glb T_BC.png occhi.json out.png ; per occhio: "orlo": [scala ellisse], "nome" colori.palpebra"""
import sys, os, json, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from texel import Texel
glb, tex, cfg, out = sys.argv[1:5]; J = json.load(open(cfg)); im = cv2.imread(tex).astype(np.float32); t = Texel(glb, im.shape[0]); P = t.P; c = im[t.yy, t.xx]; o = c.copy(); st = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1))
L = np.array([int(J["colori"]["palpebra"][k:k + 2], 16) for k in (4, 2, 0)], np.float32) * 1.25
for e in J["occhi"]:
    az = np.radians(e.get("az", 0)); R = np.array([np.cos(az), 0, -np.sin(az)]); D = np.array([np.sin(az), 0, np.cos(az)]); cc = np.array([e["c"][0], e["c"][-1], -e["c"][1] if len(e["c"]) == 3 else 0]); x, z, d = (P - cc) @ R, P[:, 1] - cc[1], P @ D
    g = np.radians(e.get("gira", 0)); x, z = x * np.cos(g) + z * np.sin(g), z * np.cos(g) - x * np.sin(g); k = e.get("orlo", 1.35); q = np.hypot(x / (e["a"] * k), z / (np.where(z > 0, e["su"], e["giu"]) * k)); di = d[q < .6]; ref = np.median(di[di > np.quantile(di, .98) - 2.5 * e["a"]])
    I = np.nonzero((q < 1) & (np.abs(d - ref) < 1.6 * e["a"]))[0]; anello = np.nonzero((q > 1.25) & (q < 1.7) & (np.abs(d - ref) < 1.6 * e["a"]))[0]; pel = np.median(c[anello], 0); v = c[I]; b, gg, r = v.T; f = (pel[1] - pel[0]) / (pel[2] - pel[0] + 1e-3); hue = (gg - b) / (r - b + 1e-3)
    pelo = st(.16, .07, np.abs(hue - f)) * st(.45, .7, (r - b) / (pel[2] - pel[0] + 1e-3)) * st(.42, .62, v.mean(1) / pel.mean()) * st(1.45, 1.25, v.mean(1) / pel.mean()); m = (1 - pelo) * st(1, .82, q[I]); m = np.maximum(m, st(.55, .45, q[I])); o[I] = v * (1 - m[:, None]) + L * m[:, None]; print("ORLO", len(I), "pelo", pel, round(float(m.mean()), 2))
im[t.yy, t.xx] = o; cv2.imwrite(out, t.riempi(im).clip(0, 255).astype(np.uint8))
