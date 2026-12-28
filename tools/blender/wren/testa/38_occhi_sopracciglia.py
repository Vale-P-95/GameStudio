"""38_occhi_sopracciglia.py: contorno occhi e sopracciglia come nella tavola del volto.

Uso: 38_occhi_sopracciglia.py personaggio.blend T_colore.png f_normale.png uscita_colore.png uscita_normale.png peli.npz

Il viso si guarda di fronte su un piano a 25 pixel per millimetro: lì si tolgono i segni lasciati dal generatore
(ciglia dipinte, doppie pieghe, sopracciglia a blocco), si ridisegna e si riporta il risultato nella UV.
Le stesse curve dei peli finiscono in peli.npz, da cui 39_peli_sguardo.py ricava le strisce modellate.
"""

import sys
from pathlib import Path

import bpy
import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from zona_texel import Viso

PX = 25  # pixel per millimetro
X0, X1, Z0, Z1 = -64.0, 64.0, -24.0, 34.0  # finestra in mm attorno alle pupille
QUOTA = 1.592
MM = 110 / 1300  # la tavola è stata misurata su un ritaglio di 1300 pixel largo 110 mm
CENTRO = (650, 250)
# sopracciglia della tavola: dalla coda alla radice per il lato -X, dalla radice alla coda per il lato +X
SOPRA = {
    -1: [(52, 118), (66, 92), (100, 54), (150, 37), (210, 31), (300, 33), (400, 45), (480, 50), (530, 56), (562, 80)],
    1: [(735, 92), (760, 62), (800, 46), (880, 38), (960, 26), (1040, 16), (1110, 19), (1170, 41), (1215, 78), (1236, 112)],
}
SOTTO = {
    -1: [(52, 140), (70, 131), (110, 122), (180, 128), (260, 131), (340, 138), (420, 150), (480, 160), (530, 176), (562, 168)],
    1: [(735, 164), (790, 174), (830, 165), (900, 150), (980, 138), (1060, 126), (1130, 116), (1190, 113), (1218, 122), (1236, 134)],
}
PELO, PELO_CHIARO = np.array([30, 24, 21], np.float32), np.array([112, 84, 62], np.float32)
rng = np.random.default_rng(38)
passo = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
sfoca = lambda a, mm: cv2.GaussianBlur(a, (0, 0), mm * PX)
mm = lambda p: ((np.array(p, float) - CENTRO) * [MM, -MM]).T

blend, f_colore, f_normale, esce_colore, esce_normale, esce_peli = sys.argv[1:7]
viso = Viso(blend)
P = (viso.co - [0, 0, QUOTA]) * 1000
W, H = int((X1 - X0) * PX), int((Z1 - Z0) * PX)
colore = cv2.imread(f_colore)[..., ::-1].astype(np.float32)
normale = cv2.imread(f_normale)[..., ::-1].astype(np.float32) / 127.5 - 1
N = colore.shape[0]

# orli delle palpebre: dalle radici delle ciglia (135 sopra e 75 sotto per occhio, nove vertici l'una)
cig = bpy.data.objects["wren_ciglia"].data
R = np.array([v.co for v in cig.shape_keys.key_blocks[0].data]).reshape(-1, 9, 3)[:, :2].mean(1)
R = (R - [0, 0, QUOTA]) * 1000
orli = {}
for g in np.split(np.arange(len(R)), np.cumsum([135, 75, 135])):
    q = R[g][np.argsort(R[g][:, 0])]
    lato = int(np.sign(q[:, 0].mean()))
    orli[lato, "sopra" if len(g) == 135 else "sotto"] = q
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
Xp, Zp = X0 + (xx + 0.5) / PX, Z1 - (yy + 0.5) / PX

# dal piano alla UV: triangoli disegnati dal più lontano al più vicino
c = P[viso.tri]
n = np.cross(c[:, 1] - c[:, 0], c[:, 2] - c[:, 0])
visto = (n[:, 1] < 0) & (c[..., 0].max(1) > X0) & (c[..., 0].min(1) < X1) & (c[..., 2].max(1) > Z0) & (c[..., 2].min(1) < Z1)
visto &= c[..., 1].mean(1) < -40
ordine = np.where(visto)[0][np.argsort(-c[visto][..., 1].mean(1))]
UV, FONDO = np.full((H, W, 2), np.nan, np.float32), np.full((H, W), np.nan, np.float32)
for t in ordine:
    a = np.stack([(c[t][:, 0] - X0) * PX - 0.5, (Z1 - c[t][:, 2]) * PX - 0.5], 1)
    x0, y0 = np.maximum(np.floor(a.min(0)).astype(int), 0)
    x1, y1 = np.minimum(np.ceil(a.max(0)).astype(int) + 1, [W, H])
    d = np.stack([a[1] - a[0], a[2] - a[0]], 1)
    if x1 <= x0 or y1 <= y0 or abs(np.linalg.det(d)) < 1e-6:
        continue
    gx, gy = np.meshgrid(np.arange(x0, x1), np.arange(y0, y1))
    w = np.linalg.solve(d, np.stack([gx.ravel() - a[0, 0], gy.ravel() - a[0, 1]]))
    b = np.stack([1 - w.sum(0), w[0], w[1]], 1)
    ok = (b > -0.01).all(1)
    i, j = gy.ravel()[ok], gx.ravel()[ok]
    UV[i, j] = b[ok] @ viso.uv[viso.loop[t]]
    FONDO[i, j] = b[ok] @ c[t][:, 1]
piano = cv2.remap(colore, UV[..., 0] * N - 0.5, (1 - UV[..., 1]) * N - 0.5, cv2.INTER_LINEAR)
buco = np.isnan(FONDO)
piano[buco] = 0


def riempi(img, valido):
    """Colore morbido dai soli punti validi, allargando la sfocatura dove mancano."""
    f = 5
    p, v = cv2.resize(img * valido[..., None], None, fx=1 / f, fy=1 / f, interpolation=cv2.INTER_AREA), None
    v = cv2.resize(valido.astype(np.float32), None, fx=1 / f, fy=1 / f, interpolation=cv2.INTER_AREA)
    out, peso = np.zeros_like(p), np.zeros_like(v)
    for s in (1.2, 2.5, 5, 10, 20):
        k = s * PX / f
        a, b = cv2.GaussianBlur(p, (0, 0), k), cv2.GaussianBlur(v, (0, 0), k)
        q = (1 - peso) * passo(b / 0.25)
        out += a / np.maximum(b, 1e-4)[..., None] * q[..., None]
        peso += q
    return cv2.resize(out / np.maximum(peso, 1e-4)[..., None], (W, H), interpolation=cv2.INTER_CUBIC)


def dist_orlo(lato, quale):
    """Distanza in mm dall'orlo, positiva dal lato della pelle, e posizione da 0 (naso) a 1 (tempia)."""
    q = orli[lato, quale]
    q = q[:, [0, 2]]
    xs = np.linspace(q[0, 0], q[-1, 0], 160)
    zs = np.convolve(np.pad(np.interp(xs, q[:, 0], q[:, 1]), 8, "edge"), np.ones(17) / 17, "valid")
    tela = np.full((H, W), 255, np.uint8)
    pts = np.stack([(xs - X0) * PX, (Z1 - zs) * PX], 1).round().astype(np.int32)
    cv2.polylines(tela, [pts], False, 0, 1)
    d = cv2.distanceTransform(tela, cv2.DIST_L2, 5) / PX
    su = Zp > np.interp(Xp, xs, zs)
    segno = np.where(su == (quale == "sopra"), 1, -1)
    t = np.clip((Xp - xs[0]) / (xs[-1] - xs[0]), 0, 1)
    return d * segno, t if lato > 0 else 1 - t, (xs, zs)


# 1. maschera da ripulire: sopracciglia vecchie e zona fra sopracciglio e guancia alta
via = np.zeros((H, W), np.float32)
zona = {}
for s in (1, -1):
    a, b = mm(SOPRA[s]), mm(SOTTO[s])
    dentro = lambda x, lo, hi: passo((x - lo) / 1.5 + 0.5) * passo((hi - x) / 1.5 + 0.5)
    alto, basso = np.interp(Xp, a[0], a[1]), np.interp(Xp, b[0], b[1])
    via = np.maximum(via, dentro(Zp, basso - 2.5, alto + 6.5) * dentro(Xp, min(a[0]) - 11, max(a[0]) + 11))
    ds, ts, cs = dist_orlo(s, "sopra")
    dg, tg, cg = dist_orlo(s, "sotto")
    zona[s] = (ds, ts, cs, dg, tg, cg)
    cx, cz = cs[0].mean(), cs[1].mean()
    r = np.hypot((Xp - cx + s * 0.8) / 26, np.where(Zp > cz, (Zp - cz) / 13, (Zp - cz) / 17))
    via = np.maximum(via, passo((1.0 - r) / 0.14))
via[buco] = 0
via = sfoca(via, 0.3)

# 2. pelle sotto: tono largo dai punti chiari, più la grana vera presa dalla guancia
lum = piano.mean(-1)
pulito = ~buco & (via < 0.05) & (lum > 95) & (lum > sfoca(lum, 2.0) * 0.93)
base = riempi(piano, pulito)
occhiaia = ~buco & (lum > np.maximum(100, sfoca(lum, 1.5) * 0.97))
vicino = riempi(piano, occhiaia)  # tiene il tono vero attorno all'occhio, senza i segni
solo_occhi = np.zeros((H, W), np.float32)
for s in (1, -1):
    ds, ts, cs = zona[s][:3]
    solo_occhi = np.maximum(solo_occhi, passo((9 - np.hypot(Xp - cs[0].mean(), (Zp - cs[1].mean()) * 1.6) * 0.5) / 3))
solo_occhi = sfoca(solo_occhi, 1.0)[..., None]
base = base * (1 - 0.6 * solo_occhi) + vicino * 0.6 * solo_occhi
g = rng.normal(size=(H, W)).astype(np.float32)
grana = sfoca(g, 0.07) - sfoca(g, 0.2)
grana /= grana.std()
larga = sfoca(g, 1.2)
larga /= larga.std()
pelle = base * (1 + 0.016 * grana + 0.012 * larga)[..., None]
quota = -0.018 * np.maximum(grana, 0)  # rilievo in mm, per la mappa delle normali

# il contorno occhi della tavola tende al malva sotto e verso il naso; lentiggini rade come sul resto del viso
for s in (1, -1):
    cs = zona[s][2]
    m = np.exp(-(((Xp * s - (cs[0] * s).min() - 5) / 10) ** 2) - ((Zp - cs[1].mean() + 8) / 5.5) ** 2)
    pelle *= 1 - m[..., None] * np.array([0.07, 0.15, 0.10], np.float32)
macchie = np.zeros((H * 2, W * 2), np.uint8)
for _ in range(150):
    x, z, a = rng.uniform(X0, X1), rng.uniform(Z0, Z1), np.clip(rng.lognormal(-1.55, 0.45), 0.1, 0.5)
    d = zona[1 if x > 0 else -1][0], zona[1 if x > 0 else -1][3]
    iy, ix = int((Z1 - z) * PX), int((x - X0) * PX)
    if abs(d[0][min(iy, H - 1), min(ix, W - 1)]) < 3 or abs(d[1][min(iy, H - 1), min(ix, W - 1)]) < 2:
        continue
    cv2.ellipse(macchie, (ix * 2, iy * 2), (int(a * PX * 2), int(a * PX * rng.uniform(1.0, 1.7))), rng.uniform(0, 180), 0, 360, int(rng.uniform(60, 190)), -1, cv2.LINE_AA)
macchie = sfoca(cv2.resize(macchie, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255, 0.07)[..., None]
pelle *= 1 - macchie * np.array([0.36, 0.52, 0.58], np.float32)

# 3. palpebre: piega unica, orlo scuro, linea umida, occhiaia, caruncola
for s in (1, -1):
    ds, ts, (xs, zs), dg, tg, (xg, zg) = zona[s]
    # piega: nasce vicina all'angolo interno, sale a 2,6 mm e scende verso la tempia
    alt = np.interp(ts, [0, 0.12, 0.35, 0.65, 0.9, 1], [1.3, 2.1, 2.7, 2.5, 1.9, 1.5])
    lungo = passo((Xp * s - (xs * s).min() + 2.5) / 3) * passo(((xs * s).max() + 5 - Xp * s) / 4)
    piega = np.exp(-(((ds - alt) / 0.36) ** 2)) * lungo * (ds > 0)
    sopra_piega = np.exp(-np.maximum(ds - alt, 0) / 1.5) * (ds > alt) * lungo
    pelle *= 1 - piega[..., None] * np.array([0.36, 0.45, 0.47], np.float32)
    pelle *= 1 - sopra_piega[..., None] * np.array([0.16, 0.22, 0.23], np.float32)
    quota += -0.42 * np.exp(-(((ds - alt) / 0.42) ** 2)) * lungo * (ds > 0) + 0.16 * sopra_piega
    # incavo verso il naso, più scuro come nella tavola
    inc = np.exp(-(((Xp * s - (xs * s).min() - 2) / 7) ** 2) - ((Zp - zs.max() - 2.5) / 4.0) ** 2)
    pelle *= 1 - inc[..., None] * np.array([0.13, 0.18, 0.18], np.float32)
    # orlo di sopra: base scura delle ciglia
    orlo = np.exp(-((np.maximum(ds, 0) / 0.62) ** 2)) * (ds > -3) * passo((ts + 0.02) / 0.1)
    fuori = passo(((xs * s).max() + 3.0 - Xp * s) / 3) * (Xp * s > (xs * s).min() - 1)
    pelle = pelle * (1 - 0.80 * (orlo * fuori)[..., None]) + np.array([44, 31, 27], np.float32) * 0.80 * (orlo * fuori)[..., None]
    # palpebra di sotto: orlo rosato, poi ombra leggera e borsa sottile
    sotto = (dg > -2) & (dg < 14)
    largo = passo((Xp * s - (xg * s).min() + 2) / 3) * passo(((xg * s).max() + 3 - Xp * s) / 4)
    um = np.exp(-(((dg - 0.15) / 0.40) ** 2)) * largo * sotto
    pelle = pelle * (1 - 0.6 * um[..., None]) + np.array([176, 118, 104], np.float32) * 0.6 * um[..., None]
    om = np.exp(-(((dg - 1.1) / 0.75) ** 2)) * largo * sotto
    pelle *= 1 - om[..., None] * np.array([0.13, 0.20, 0.19], np.float32)
    prof = np.interp(tg, [0, 0.4, 1], [3.6, 5.6, 4.4])
    borsa = np.exp(-(((dg - prof) / 0.75) ** 2)) * largo * sotto * passo((1.05 - tg) / 0.35)
    pelle *= 1 - borsa[..., None] * np.array([0.09, 0.14, 0.13], np.float32)
    quota += -0.14 * borsa
    # angolo interno: caruncola rosata chiusa fra due linee scure
    xc, zc = (xs * s).min(), 0.5 * (zs[np.argmin(xs * s)] + zg[np.argmin(xg * s)])
    u, v = xc - Xp * s, Zp - zc + 0.12 * (xc - Xp * s)
    forma = 1.25 * (1 - np.clip(u / 4.2, 0, 1)) ** 0.8
    dentro_c = passo((forma - np.abs(v)) / 0.35 + 0.3) * passo((u + 1.6) / 0.6) * (u < 4.4)
    bordo = np.exp(-(((np.abs(v) - forma - 0.12) / 0.26) ** 2)) * passo((u + 1.6) / 0.6) * passo((5.0 - u) / 1.2)
    pelle = pelle * (1 - 0.85 * dentro_c[..., None]) + np.array([188, 118, 104], np.float32) * 0.85 * dentro_c[..., None]
    pelle *= 1 - bordo[..., None] * np.array([0.42, 0.55, 0.55], np.float32) * np.where(v > 0, 1, 0.7)[..., None]
    quota += -0.15 * bordo

# 4. sopracciglia pelo per pelo
curve = []
strato = np.zeros((H, W), np.float32)
tinte = np.zeros((H, W, 3), np.float32)
ombra = np.zeros((H, W), np.float32)
for s in (1, -1):
    a, b = mm(SOPRA[s]), mm(SOTTO[s])
    ix = np.argsort(a[0] * s)
    a, b = a[:, ix], b[:, ix]
    lo, hi = (a[0] * s).min(), (a[0] * s).max()
    tt = lambda x: (x * s - lo) / (hi - lo)
    fa, fb = (lambda x: np.interp(x * s, a[0] * s, a[1])), (lambda x: np.interp(x * s, b[0] * s, b[1]))
    dens = np.interp(np.clip(tt(Xp), 0, 1), [0, 0.05, 0.16, 0.7, 0.9, 1], [0.05, 0.25, 0.75, 0.95, 0.7, 0.3])
    ombra = np.maximum(ombra, passo((Zp - fb(Xp)) / 1.6) * passo((fa(Xp) - Zp) / 2.6) * dens * (tt(Xp) > 0) * (tt(Xp) < 1))
    for _ in range(2600):
        t = rng.uniform(0, 1) ** 0.92
        x = s * (lo + t * (hi - lo) + rng.normal(0, 0.5))
        v = rng.beta(1.25, 1.75) + rng.normal(0, 0.05) - 0.03
        if rng.uniform() > np.interp(t, [0, 0.08, 0.2, 0.75, 1], [0.22, 0.50, 0.95, 0.85, 0.32]):
            continue
        z = fb(x) + v * (fa(x) - fb(x))
        asse = np.arctan2((fa(x + s) + fb(x + s) - fa(x - s) - fb(x - s)) / 2, 2)
        giro = np.radians(np.interp(t, [0, 0.07, 0.18, 0.4, 0.75, 1], [66, 54, 34, 16, 7, 2]))
        ang = asse + giro + np.radians((0.55 - v) * np.interp(t, [0, 0.2, 1], [4, 26, 20])) + rng.normal(0, 0.10)
        lung = np.interp(t, [0, 0.15, 0.6, 1], [5.2, 6.8, 6.4, 4.0]) * rng.uniform(0.6, 1.12)
        q, k = [(x, z)], 6
        for _ in range(k - 1):
            x, z = x + s * np.cos(ang) * lung / (k - 1), z + np.sin(ang) * lung / (k - 1)
            ang -= np.radians(np.interp(t, [0, 0.3, 1], [3.5, 3.0, 4.0]))  # la punta ricade verso la tempia
            q.append((x, z))
        q = np.array(q)
        forza = rng.uniform(0.35, 0.90)
        chiaro = rng.uniform(0, 1) ** 2.6  # pochi peli castani sopra molti scuri
        curve.append((s, t, v, forza, q))
        for i in range(k - 1):
            tela = np.stack([(q[i : i + 2, 0] - X0) * PX, (Z1 - q[i : i + 2, 1]) * PX], 1)
            x0, y0 = np.floor(tela.min(0) - 4).astype(int)
            x1, y1 = np.ceil(tela.max(0) + 4).astype(int)
            pezzo = np.zeros((y1 - y0, x1 - x0), np.uint8)
            cv2.line(pezzo, *[tuple(int(round(w * 16)) for w in p - [x0, y0]) for p in tela], 255, 3 if i < 2 else 2 if i < 4 else 1, cv2.LINE_AA, 4)
            al = pezzo.astype(np.float32) / 255 * forza * (1 - 0.10 * i)
            strato[y0:y1, x0:x1] = 1 - (1 - strato[y0:y1, x0:x1]) * (1 - al)
            tinte[y0:y1, x0:x1] = tinte[y0:y1, x0:x1] * (1 - al[..., None]) + (PELO * (1 - chiaro) + PELO_CHIARO * chiaro) * al[..., None]
ombra = sfoca(ombra, 0.55)[..., None]
pelle *= 1 - ombra * np.array([0.48, 0.55, 0.57], np.float32)
strato = np.clip(strato, 0, 1)[..., None]
nuovo = pelle * (1 - strato) + tinte
M = np.maximum(via[..., None], strato)
quota += 0.05 * strato[..., 0]
nuovo = np.clip(piano * (1 - M) + nuovo * M, 0, 255)
quota *= M[..., 0]
gy, gx = np.gradient(sfoca(quota, 0.05) * PX)

# 5. ritorno nella UV
qui, p = viso.texel(np.where(visto)[0], N)
u, w = (p[:, 0] * 1000 - X0) * PX - 0.5, (Z1 - (p[:, 2] - QUOTA) * 1000) * PX - 0.5
pren = lambda im: cv2.remap(im.astype(np.float32), u.astype(np.float32)[None], w.astype(np.float32)[None], cv2.INTER_LINEAR, borderValue=0)[0] if len(u) < 32000 else np.concatenate(
    [cv2.remap(im.astype(np.float32), u[i : i + 30000].astype(np.float32)[None], w[i : i + 30000].astype(np.float32)[None], cv2.INTER_LINEAR, borderValue=0)[0] for i in range(0, len(u), 30000)]
)
fondo = np.nan_to_num(FONDO, nan=1e3)
davanti = p[:, 1] * 1000 < pren(fondo) + 1.2
peso = pren(M[..., 0]) * davanti
peso = np.where((qui >= 0).all(1) & (qui < N).all(1), peso, 0)
sel = peso > 0.003
i, j, k = qui[sel, 0], qui[sel, 1], peso[sel, None]
colore[i, j] = colore[i, j] * (1 - k) + pren(nuovo)[sel] * k
# la pendenza del piano diventa pendenza della normale lungo gli assi della UV, stimati sui texel vicini
ax = np.full((N, N, 2), np.nan, np.float32)
ax[qui[sel, 0], qui[sel, 1]] = p[sel][:, [0, 2]] * 1000
dxu, dzu = [np.nan_to_num(ax[i, np.minimum(j + 1, N - 1), q] - ax[i, np.maximum(j - 1, 0), q]) for q in (0, 1)]
dxv, dzv = [np.nan_to_num(ax[np.minimum(i + 1, N - 1), j, q] - ax[np.maximum(i - 1, 0), j, q]) for q in (0, 1)]
sx, sz = pren(gx)[sel], -pren(gy)[sel]
du, dv = sx * dxu + sz * dzu, sx * dxv + sz * dzv
lu, lv = np.maximum(np.hypot(dxu, dzu), 1e-3), np.maximum(np.hypot(dxv, dzv), 1e-3)
nn = normale[i, j]
nn[:, :2] *= 1 - 0.75 * k  # le vecchie pieghe dipinte erano anche nella mappa delle normali
nn[:, 0] -= np.clip(du / lu, -1.2, 1.2) * nn[:, 2]
nn[:, 1] += np.clip(dv / lv, -1.2, 1.2) * nn[:, 2]
normale[i, j] = nn / np.linalg.norm(nn, axis=1)[:, None]
salva = lambda f, a: cv2.imwrite(f, np.clip(a, 0, 255).round().astype(np.uint8)[..., ::-1], [cv2.IMWRITE_PNG_COMPRESSION, 1])
salva(esce_colore, colore)
salva(esce_normale, (normale + 1) * 127.5)
np.savez(esce_peli, lato=[q[0] for q in curve], t=[q[1] for q in curve], v=[q[2] for q in curve], forza=[q[3] for q in curve], q=np.array([q[4] for q in curve]))
print("texel cambiati", int(sel.sum()), "peli", len(curve))
salva(str(Path(esce_peli).with_suffix(".png")), nuovo)
