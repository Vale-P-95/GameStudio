"""Pelle pulita attorno agli occhi: dentro un'ellisse attorno a ogni occhio il colore della texture diventa quello, sfumato, della pelle sull'anello
esterno, con la piega e la rima della palpebra appena piu' scure. Toglie sbavature e gradini del bake; non aggiunge disegni.
Uso: python palpebre.py modello.glb T_BC.png occhi.json uscita.png  (stesso occhi.json di occhi_calotta.py; per occhio, facoltativi
"pelle": [rx, su, giu, rx verso il naso (facoltativo)] in metri = ellisse da pulire, "piega": 0-1, "luce" e "toll" = chiarezza della pelle buona e tolleranza (0-255), "linea": [colore, spessore sopra, spessore sotto])"""
import sys, json, os, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from texel import Texel
glb, tex, cfg, out = sys.argv[1:5]; im = cv2.imread(tex).astype(np.float32); t = Texel(glb, im.shape[0]); P, N = t.P, t.N; c = im[t.yy, t.xx]; nuovo = c.copy()
st = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1))
for e in json.load(open(cfg))["occhi"]:
    az = np.radians(e.get("az", 0)); R = np.array([np.cos(az), 0, -np.sin(az)]); D = np.array([np.sin(az), 0, np.cos(az)]); cc = np.array([e["c"][0], e["c"][-1], -e["c"][1] if len(e["c"]) == 3 else 0])
    x, z, d = (P - cc) @ R, P[:, 1] - cc[1], P @ D; g = np.radians(e.get("gira", 0)); x, z = x * np.cos(g) + z * np.sin(g), z * np.cos(g) - x * np.sin(g)
    pe = e.get("pelle", [e["a"] * 1.45, e["su"] * 2.3, e["giu"] * 1.8]); su, giu = pe[1:3]; rx = np.where(x * np.sign(cc[0]) > 0, pe[0], pe[3] if len(pe) > 3 else pe[0]); rz = np.where(z > 0, su, giu); q = np.hypot(x / rx, z / rz)
    I = np.nonzero((q < 1.5) & (N @ D > -.2))[0]; di = d[I[q[I] < .6]]; ref = np.median(di[di > np.quantile(di, .98) - 2.5 * e["a"]]);      # solo il volto, non cio' che sta dietro
    I = I[np.abs(d[I] - ref) < e.get("spess", e["a"] * 1.6)]
    qi, xi, zi, ci = q[I], x[I], z[I], c[I]; an = np.arctan2(zi / rz[I], xi / rx[I]); lum = ci.mean(1)
    an_r = (qi > 1.0) & (qi < 1.35); med = e.get("luce", np.median(lum[an_r])); buono = an_r & (np.abs(lum - med) < e.get("toll", 30)); K = 24; b = ((an + np.pi) / (2 * np.pi) * K).astype(int) % K
    tab = np.array([np.median(ci[buono & (b == k)], 0) if (buono & (b == k)).sum() > 60 else [np.nan] * 3 for k in range(K)]); ok = ~np.isnan(tab[:, 0]); kk = np.arange(K)
    tab = np.stack([np.interp(kk, kk[ok], tab[ok, j], period=K) for j in range(3)], 1); m0 = tab.mean(0)
    for _ in range(3): tab = (np.roll(tab, 1, 0) + 2 * tab + np.roll(tab, -1, 0)) / 4
    f = (an + np.pi) / (2 * np.pi) * K - .5; i0 = np.floor(f).astype(int); w = (f - i0)[:, None]; col = tab[i0 % K] * (1 - w) + tab[(i0 + 1) % K] * w; r = st(0, 1, qi)[:, None]; col = m0 * (1 - r) + col * r
    a, s_, g_ = e["a"], e["su"], e["giu"]; bo = np.sqrt((xi / (a * 1.08)) ** 2 + (zi / np.where(zi > 0, s_ * 1.1, g_ * 1.1)) ** 2); k = e.get("piega", 1)
    om = np.where(zi > 0, .30, .12) * np.exp(-np.abs(bo - 1) / .10) + np.where(zi > 0, .16, 0) * np.exp(-((bo - 1.55) / .10) ** 2) * st(1.1, .7, np.abs(xi) / a)
    grana = cv2.GaussianBlur(np.random.default_rng(3).normal(size=(256, 256)).astype(np.float32), (0, 0), 1.2); grana *= 2.2 / grana.std(); col = col * (1 - k * om[:, None] * np.array([1.15, 1.05, .8])) + grana[t.yy[I] % 256, t.xx[I] % 256][:, None]
    if "linea" in e:                                              # rima scura attorno al taglio, larga sopra e sottile sotto
        L = np.array([int(e["linea"][0][k:k + 2], 16) for k in (4, 2, 0)], np.float32); su_ = st(-.12 * s_, .12 * s_, zi); la = (e["linea"][2] + (e["linea"][1] - e["linea"][2]) * su_) * (.25 + .75 * st(1.2, .55, np.abs(xi) / a)); dd = (bo - 1) * np.where(zi > 0, s_, g_) * 1.1
        w = (st(la * 1.25, la * .75, dd) * (e.get("forza_giu", e.get("forza", .95)) * (1 - su_) + e.get("forza", .95) * su_))[:, None]; col = col * (1 - w) + L * w
    m = st(1.12, .86, qi)[:, None]; nuovo[I] = ci * (1 - m) + col * m; print("PELLE", len(I), "luce", round(float(med), 1), "settori", ok.sum())
im[t.yy, t.xx] = nuovo; cv2.imwrite(out, t.riempi(im).clip(0, 255).astype(np.uint8))
