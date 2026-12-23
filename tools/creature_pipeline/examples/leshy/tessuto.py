"""Trama, cuciture e toppe sulla giacca del leshy, filamenti sulla barba: tutto calcolato dalla posizione 3D di ogni texel, zero crediti.

La base image-to-3D aveva il dorso liscio come plastica. Qui la tela grezza del concept (`leshy_riferimento_higgsfield.jpg`) diventa rilievo e colore, con le
cuciture in vista perché la giacca è al rovescio (scheda in `design/bestiary/schede-dettaglio/cedar-deep.md`). Il volto non si tocca.

Uso: python tessuto.py <pos.npy> <nor.npy> <BC.png> <N.png> <ORM.png> <cartella uscita>
pos e nor: posizione e normale (x, y, z, copertura) di ogni texel, dal bake EMIT di Blender del nodo Geometry (y negativa in avanti).
"""
import sys

import cv2
import numpy as np
from PIL import Image

pos, nor, fbc, fn, form, esce = sys.argv[1:7]
P, Nn = np.load(pos).astype(np.float32), np.load(nor).astype(np.float32)
D = P[..., 3] > 0
bc = np.asarray(Image.open(fbc).convert("RGB")).astype(np.float32)
nm = np.asarray(Image.open(fn).convert("RGB")).astype(np.float32) / 127.5 - 1
male = (1 - np.clip(nm[..., 2:] / 0.45, 0, 1))                          # normali della base che puntano dentro: tornano fuori
nm = nm * (1 - male) + np.dstack([nm[..., :2] * 0.3, np.ones(nm.shape[:2], np.float32)]) * male
nm /= np.linalg.norm(nm, axis=2, keepdims=True).clip(1e-6)
orm = np.asarray(Image.open(form).convert("RGB")).astype(np.float32)
tutto = dict(bc=bc.copy(), orm=orm.copy())
Q, Nn, bc, orm = P[D], Nn[D], bc[D], orm[D]                          # si calcola solo dove c'è superficie
x, a, z = Q[:, 0], -Q[:, 1], Q[:, 2]
nx, na = np.abs(Nn[:, 0]), np.abs(Nn[:, 1])
rng = np.random.default_rng(7)


def griglia(v, fondo=None):
    g = np.zeros(D.shape + v.shape[1:], np.float32) if fondo is None else fondo.copy()
    g[D] = v
    return g


def liscio(v, lo, hi):
    k = np.clip((v - lo) / (hi - lo), 0, 1)
    return k * k * (3 - 2 * k)


TAB = rng.random((512, 512)).astype(np.float32)


def rumore(u, v):
    """Rumore di valore morbido, periodo 512."""
    i, j = np.floor(u).astype(int), np.floor(v).astype(int)
    f, g = u - i, v - j
    f, g = f * f * (3 - 2 * f), g * g * (3 - 2 * g)
    t = lambda p, q: TAB[p % 512, q % 512]
    return (t(i, j) * (1 - f) + t(i + 1, j) * f) * (1 - g) + (t(i, j + 1) * (1 - f) + t(i + 1, j + 1) * f) * g


def tela(u, v, filo):
    """Armatura a tela: altezza 0-1 e tinta per filo. Fili irregolari, qualche ingrossamento."""
    u = u + 0.0016 * (rumore(v * 40, u * 9) - 0.5)
    v = v + 0.0016 * (rumore(u * 40 + 90, v * 9) - 0.5)
    i, j = np.floor(u / filo), np.floor(v / filo)
    fu, fv = u / filo - i - 0.5, v / filo - j - 0.5
    sopra = ((i + j) % 2) == 0
    ordito = np.sqrt(np.clip(1 - (2.05 * fu) ** 2, 0, 1)) * (0.62 + 0.38 * np.cos(np.pi * fv))
    trama = np.sqrt(np.clip(1 - (2.05 * fv) ** 2, 0, 1)) * (0.62 + 0.38 * np.cos(np.pi * fu))
    h = np.where(sopra, ordito, trama)
    ti, tj = TAB[i.astype(int) % 512, 3], TAB[5, j.astype(int) % 512]
    return h, np.where(sopra, ti, tj)


def striscia(d, r):
    return np.clip(1 - (d / r) ** 2, 0, 1)


# --- zone ---
nero = (1 - liscio(bc.max(1), 28, 62)) * liscio(z, 1.30, 1.36) * (1 - liscio(z, 1.76, 1.79))   # superfici nascoste mai colorate dalla base: stoffa in ombra
bc = bc * (1 - nero[:, None]) + np.array([92, 86, 62], np.float32) * nero[:, None]
r_, b_ = bc[..., 0], bc[..., 2]
sat = b_ / np.maximum(r_, 1)
testa = liscio(z, 1.58, 1.64) * liscio(a, -0.10, -0.04) * (1 - liscio(np.abs(x), 0.19, 0.225))
verde = liscio(bc[:, 1] - r_, -12, -5) * (1 - liscio(bc[:, 1], 122, 138)) * liscio(r_ - b_, 12, 22)
testa *= 1 - (1 - liscio(z, 1.755, 1.785)) * (1 - verde)           # sotto il mento, quello che non è muschio è colletto
barba = liscio(z, 1.42, 1.45) * (1 - liscio(z, 1.735, 1.76)) * liscio(a, 0.115, 0.135) * (1 - liscio(np.abs(x), 0.085, 0.11))
barba *= liscio(a, 0.13 + (z - 1.45) * 0.1, 0.15 + (z - 1.45) * 0.1)
mano = liscio(np.abs(x), 0.33, 0.36) * (1 - liscio(z, 1.09, 1.13)) * (1 - liscio(sat, 0.58, 0.66))
mano = np.maximum(mano, liscio(np.abs(x), 0.35, 0.37) * (1 - liscio(z, 0.97, 1.0)))
bottone = liscio(a, 0.1, 0.13) * liscio(r_ - b_, 58, 72) * (np.abs(x) < 0.16)
cinta = liscio(z, 1.255, 1.265) * (1 - liscio(z, 1.315, 1.325)) * (np.abs(x) < 0.26)
giacca = liscio(z, 0.60, 0.63) * (1 - testa) * (1 - barba) * (1 - mano) * (1 - bottone) * (1 - cinta)
gamba = np.hypot(np.abs(x) - 0.17, 0 * a) < 0.2
calzoni = liscio(z, 0.27, 0.30) * (1 - liscio(z, 0.66, 0.70))
calzoni *= liscio(110 - r_, 0, 14)                                   # la fodera chiara della giacca resta giacca
giacca = giacca * (1 - calzoni)
muschio = liscio((bc[..., 1] - b_) - 0.42 * bc[..., 1], 0, 14)       # le chiazze verdi restano come sono
giacca *= 1 - 0.8 * muschio
chioma = liscio(-a, -0.04 - 0.05 * liscio(z, 2.03, 2.08), 0.02 - 0.05 * liscio(z, 2.03, 2.08)) * liscio(z, 1.50, 1.62) * (1 - liscio(np.abs(x), 0.15 + 0.0 * z, 0.21))
# barba e ciocche davanti: solo dove il colore è già muschio, mai sulla pelle chiara né sulla bocca
barba = np.maximum(barba, testa * verde * (1 - liscio(z, 1.795, 1.815) * (np.abs(x + 0.002) < 0.075)) * (1 - liscio(z, 2.0, 2.03)))
M = {}
for k, v in dict(giacca=giacca, calzoni=calzoni, barba=barba, chioma=chioma).items():
    M[k] = cv2.GaussianBlur(griglia(v), (0, 0), 2)[D]

# --- tela: ogni pezzo ha i fili dritti nel suo verso ---
manica = liscio(np.abs(x), 0.235, 0.26) * liscio(z, 0.95, 1.0)
g = np.radians(24) * np.sign(x) * manica                             # le maniche pendono in fuori
xr, zr = x * np.cos(g) + z * np.sin(g), -x * np.sin(g) + z * np.cos(g)
w = liscio(nx - na, -0.12, 0.12)
h = np.zeros_like(x)
tinta = np.zeros_like(x)
for filo, m in ((0.0082, M["giacca"]), (0.0062, M["calzoni"])):
    h1, t1 = tela(xr, zr, filo)
    h2, t2 = tela(a, zr, filo)
    k = m > 0.01
    h[k] += (m * (h1 * (1 - w) + h2 * w))[k]
    tinta[k] += (m * ((t1 * (1 - w) + t2 * w) - 0.5))[k]
tes = np.clip(M["giacca"] + M["calzoni"], 0, 1)
alt = 0.0012 * h                                                    # metri

# --- toppe e cuciture del dorso: la giacca è al rovescio, i punti si vedono ---
filo_c = np.array([104, 74, 44], np.float32)
col = bc.copy()
dorso = liscio(-a, 0.0, 0.05) * M["giacca"]
segno = np.zeros_like(x)
serp = 0.006 * (rumore(z * 14, z * 0 + 3) - 0.5)
sotto = (1 - liscio(z, 1.44, 1.50)) * dorso
bordo = striscia(x - serp, 0.007) * sotto
alt += 0.0026 * bordo
passo = 0.030
fase = (z / passo) % 1 - 0.5
croce = np.minimum(np.abs((x - serp) / 0.018 - 2 * fase), np.abs((x - serp) / 0.018 + 2 * fase))
croce = np.clip(1 - croce / 0.22, 0, 1) * (np.abs(x - serp) < 0.018) * sotto
alt += 0.0022 * np.sqrt(croce)
segno = np.maximum(segno, croce)
for cx, cz, lx, lz, giro, tono in ((-0.115, 1.03, 0.062, 0.075, 9, (0.84, 0.92, 0.84)), (0.13, 1.40, 0.05, 0.043, -13, (1.13, 1.03, 0.90)), (0.10, 0.80, 0.055, 0.05, 6, (0.92, 0.86, 0.78))):
    q = np.radians(giro)
    u, v = (x - cx) * np.cos(q) + (z - cz) * np.sin(q), -(x - cx) * np.sin(q) + (z - cz) * np.cos(q)
    onda = 0.004 * (rumore(u * 60 + 7, v * 60) - 0.5)
    d = np.maximum(np.abs(u) - lx, np.abs(v) - lz) + onda            # negativo dentro
    den = (1 - liscio(d, -0.002, 0.002)) * dorso
    alt += 0.0022 * den
    th, tt = tela(u * 0.8 + v * 0.6, -u * 0.6 + v * 0.8, 0.0105)
    alt += den * 0.0007 * (th - h)
    lato = np.where(np.abs(u) - lx > np.abs(v) - lz, v, u)
    punto = np.clip(1 - np.abs(((lato / 0.017) % 1) - 0.5) / 0.17, 0, 1) * (np.abs(d) < 0.009) * dorso
    alt += 0.0020 * np.sqrt(punto)
    segno = np.maximum(segno, punto)
    ombra = np.clip(1 - np.abs(d - 0.003) / 0.006, 0, 1) * dorso
    col *= 1 - (den[..., None] * (1 - np.array(tono, np.float32))) - 0.22 * ombra[..., None]
    h = h * (1 - den) + th * den

# --- colore della tela: fondo tra i fili più scuro, fili di tinta diversa, macchie larghe, orlo infangato ---
macchia = 0.55 * rumore(x * 9 + 3, z * 9 + a * 5) + 0.3 * rumore(x * 24, z * 24 + a * 14) + 0.15 * rumore(x * 70, z * 70 + a * 40) - 0.5
f = 1 + tes * (0.36 * (h - 0.62) + 0.17 * tinta + 0.26 * macchia)
fango = M["giacca"] * (1 - liscio(z + 0.07 * (macchia), 0.62, 0.86))
f *= 1 - 0.30 * fango
col = col * f[..., None]
col = col * (1 - fango[..., None] * np.array([0, 0.05, 0.13], np.float32))
verdino = tes * np.clip(macchia * 2.2, 0, 1) * liscio(-Nn[..., 2], -1, 0.6)
col = col * (1 - 0.20 * verdino[..., None] * np.array([1, 0.35, 1.3], np.float32))
col = col * (1 - segno[..., None]) + filo_c * (0.75 + 0.4 * rumore(x * 900, z * 900))[..., None] * segno[..., None]

# --- barba: filamenti verticali; chioma: fondo scuro sotto le ciocche in geometria ---
fil = 0.6 * rumore(x * 420 + 3 * rumore(z * 16, x * 20), z * 13) + 0.4 * rumore(x * 900 + 40, z * 22 + 9)
col *= 1 + (M["barba"] * (0.95 * (fil - 0.5)))[..., None]
alt += M["barba"] * 0.0011 * fil
fondo = np.array([62, 62, 34], np.float32) * (0.7 + 0.7 * rumore(x * 300, z * 12 + a * 12))[..., None]
c = (M["chioma"] * 0.92)[..., None]
col = col * (1 - c) + fondo * c
alt = griglia(alt)

# --- rilievo -> normali: pendenza nello spazio UV, con la misura vera del texel ---
dpu = np.linalg.norm(np.gradient(P[..., :3], axis=1), axis=2)
dpv = np.linalg.norm(np.gradient(P[..., :3], axis=0), axis=2)
mis = np.median(np.concatenate([dpu[D][::97], dpv[D][::97]]))
su = np.clip(dpu, 0.5 * mis, 2 * mis)
sv = np.clip(dpv, 0.5 * mis, 2 * mis)
gu, gv = np.gradient(alt, axis=1), np.gradient(alt, axis=0)
dentro = cv2.erode(D.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
gu, gv = np.where(dentro, gu / su, 0).clip(-1.6, 1.6), np.where(dentro, gv / sv, 0).clip(-1.6, 1.6)
n2 = nm.copy()
nz = np.maximum(nm[..., 2], 0.25)
n2[..., 0] = nm[..., 0] - gu * nz
n2[..., 1] = nm[..., 1] + gv * nz                                    # le righe scendono, il verde del formato OpenGL sale
n2 /= np.linalg.norm(n2, axis=2, keepdims=True).clip(1e-6)
orm[..., 0] *= 1 - 0.30 * tes * (1 - h).clip(0, 1)                   # ombra nei fori della tela
ruv = np.clip(tes + M["chioma"] + 0.7 * M["barba"], 0, 1)
orm[..., 1] = np.maximum(orm[..., 1], 138)                           # pelle di betulla umida, non lucida
orm[..., 2] = 0                                                      # niente metallo
orm[..., 1] = orm[..., 1] * (1 - ruv) + np.maximum(orm[..., 1], 228) * ruv
print("texel", round(float(mis) * 1000, 2), "mm; tela", round(float((M["giacca"] > 0.5).sum() / len(x)), 3))
for nome, im in (("BC", col), ("N", (n2 + 1) * 127.5), ("ORM", orm)):
    im = im if nome == "N" else griglia(im, tutto["bc"] if nome == "BC" else tutto["orm"] * [1, 1, 0])
    Image.fromarray(im.round().clip(0, 255).astype(np.uint8)).save(f"{esce}/T_Leshy_{nome}.png", compress_level=1)
