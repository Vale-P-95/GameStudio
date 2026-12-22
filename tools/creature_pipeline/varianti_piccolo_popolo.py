"""Versioni ricavate senza crediti: dalle quattro basi nuove, altri individui con corporatura, cappello o chioma, zaino e colori diversi.

La forma cambia con spostamenti morbidi dei vertici (UV e triangoli restano gli stessi); anche il volto
cambia: naso, mento, guance, sopracciglia e forza delle rughe; i colori cambiano per
materiale, tenendo la luce e il disegno della texture di partenza. Occhi e ali si rifanno dopo sulla nuova forma.

Uso: python varianti_piccolo_popolo.py <versione> corpo.glb uscita.glb                   (forma, per ogni LOD; stampa il rapporto tra le altezze)
     python varianti_piccolo_popolo.py <versione> corpo.glb BC_in.png BC_out.png N_in.png N_out.png        (colori e rughe)
Versioni: leprecauno_fiera (dal panciuto), leprecauno_cenciaio (dall'anziano), fata_uomo_autunno, fata_tonda_ninfea
"""
import io
import json
import sys

import cv2
import numpy as np
from pieghe import Glb
from PIL import Image
from texel import Texel, liscio


def finestra(v, a, b, c, d):
    return liscio(v, a, b) * (1 - liscio(v, c, d))


# --- volti: quote e profondità nelle stesse unità delle forme, sulla base prima di deformarla ---
def intorno(P, c, r):
    """Peso morbido attorno a un punto (e al suo simmetrico), con raggi diversi per asse."""
    d = (np.stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]], 1) - c) / r
    return np.exp(-(d**2).sum(1))


def spinge(P, c, r, passo):
    """Sposta la zona attorno a c: passo[0] è verso l'esterno, uguale sui due lati."""
    w = intorno(P, c, r)
    return P + np.stack([np.sign(P[:, 0]) * passo[0] * w * liscio(np.abs(P[:, 0]), 0, 0.01), passo[1] * w, passo[2] * w], 1)


def scala(P, c, w, s):
    return P + (P - c) * (np.array(s) - 1) * w[:, None]


def volto_fiera(P):
    """Naso lungo che scende, guance scavate, mento in fuori, sopracciglia alzate."""
    P = scala(P, [0, 0.765, 0.20], intorno(P, [0, 0.765, 0.22], [0.055, 0.045, 0.06]), [0.70, 1.0, 1.0])
    P = spinge(P, [0, 0.755, 0.25], [0.045, 0.035, 0.05], [0, -0.016, 0.034])
    P = spinge(P, [0.13, 0.765, 0.12], [0.05, 0.05, 0.07], [-0.020, 0, -0.006])
    P = spinge(P, [0, 0.665, 0.20], [0.055, 0.035, 0.05], [0, -0.008, 0.024])
    return spinge(P, [0.085, 0.850, 0.175], [0.035, 0.013, 0.04], [0.004, 0.009, 0.012])


def volto_cenciaio(P):
    """Naso corto e largo, guance piene, sopracciglia alte: più giovane dell'anziano."""
    x, y, z = P.T
    w = finestra(y, 0.672, 0.70, 0.735, 0.822) * (1 - liscio(np.abs(x), 0.026, 0.052)) * liscio(z, 0.205, 0.222)
    P = scala(P, [0, 0.735, 0.212], w, [1.45, 0.86, 0.52])
    P = spinge(P, [0, 0.715, 0.25], [0.035, 0.022, 0.03], [0, 0.010, 0.0])
    P = spinge(P, [0.062, 0.752, 0.195], [0.025, 0.024, 0.03], [0.008, 0.002, 0.010])
    return spinge(P, [0.045, 0.832, 0.235], [0.035, 0.016, 0.03], [0.002, 0.011, -0.004])


def volto_autunno(P):
    """Naso corto, mascella larga, orecchie aperte, sopracciglia ad arco."""
    x, y, z = P.T
    w = finestra(y, 0.763, 0.775, 0.805, 0.840) * (1 - liscio(np.abs(x), 0.018, 0.034)) * liscio(z, 0.082, 0.095)
    P = scala(P, [0, 0.785, 0.088], w, [1.12, 0.92, 0.60])
    P = spinge(P, [0, 0.777, 0.11], [0.018, 0.012, 0.02], [0, 0.005, 0.0])
    P = scala(P, [0, 0.76, 0.05], finestra(y, 0.728, 0.746, 0.775, 0.802) * liscio(z, -0.03, 0.02), [1.17, 1.0, 1.0])
    x, y, z = P.T.copy()
    fuori = (np.abs(x) - 0.070).clip(0) * finestra(y, 0.79, 0.81, 0.875, 0.90) * (y < 0.90)
    P = np.stack([x + np.sign(x) * 0.42 * fuori, y - 0.55 * fuori, z], 1)
    return spinge(P, [0.042, 0.849, 0.09], [0.016, 0.010, 0.03], [0.002, 0.008, 0.002])


def volto_ninfea(P):
    """Naso piccolo e all'insù, viso più stretto, mento a punta."""
    P = scala(P, [0, 0.780, 0.126], intorno(P, [0, 0.780, 0.15], [0.060, 0.050, 0.07]), [0.92, 0.92, 0.92])
    P = spinge(P, [0, 0.780, 0.15], [0.034, 0.030, 0.05], [0, 0.005, 0.004])
    y, z = P[:, 1], P[:, 2]
    P = scala(P, [0, 0.73, 0.06], finestra(y, 0.680, 0.705, 0.755, 0.795) * liscio(z, -0.02, 0.04), [0.84, 1.0, 1.0])
    return spinge(P, [0, 0.700, 0.13], [0.035, 0.020, 0.03], [0, -0.006, 0.012])


def piega(P, quota, gradi, sfuma=0.12, z0=0.0):
    """Inclina la parte sopra `quota` in avanti (gradi positivi) o indietro, con la curva distribuita lungo la schiena."""
    a = np.radians(gradi) * liscio(P[:, 1], quota - sfuma, quota + sfuma)
    dy, dz = P[:, 1] - quota, P[:, 2] - z0
    return np.stack([P[:, 0], quota + dy * np.cos(a) - dz * np.sin(a), z0 + dy * np.sin(a) + dz * np.cos(a)], 1)


# --- sagome: parti del corpo riconosciute dal colore della texture, K = colore per vertice, media = matrice dei vicini ---
def morbido(m, media, giri=4):
    w = m.astype(float)
    for _ in range(giri):
        w = 0.5 * w + 0.5 * (media @ w)
    return w


def sagoma_fiera(P, K, media):
    """I baffi della base si ritirano verso il viso: quelli a manubrio sono ciocche modellate sopra (`accessori_piccolo_popolo.py`)."""
    x, y, z = P.T.copy()
    baffi = (z > 0.09) & (np.abs(x) < 0.215) & (y > 0.650) & (y < 0.778) & (K[:, 2] / (K[:, 0] + 1) > 0.70)
    w = morbido(baffi, media)
    fuori = ((np.abs(x) - 0.075) / 0.11).clip(0, 1.2)
    P = np.stack([x - np.sign(x) * 0.055 * fuori * w, y, z - 0.010 * w], 1)
    return P


def sagoma_cenciaio(P, K, media):
    """Treccia corta, barba larga, cappuccio basso (sopra ci va il cappello di paglia)."""
    x, y, z = P.T.copy()
    chiaro = (K.max(1) - K.min(1) < 40) & (K.mean(1) > 70) & (K[:, 2] <= K[:, 0] + 1)
    moneta = (K[:, 0] > 120) & (K[:, 2] < 0.6 * K[:, 0]) & (np.abs(x) < 0.045) & (z > 0.13) & (y < 0.42) & (y > 0.26)
    treccia = ((chiaro & (z > 0.115)) | moneta) & (np.abs(x) < 0.075) & (y > 0.22) & (y < 0.60)
    w = morbido(treccia, media, 5)
    alto = np.array([0.0, 0.600, np.median(z[treccia & (y > 0.55)])])
    corta = alto + (P - alto) * np.array([0.85, 0.50, 0.75])
    P = P * (1 - w[:, None]) + corta * w[:, None]
    barba = morbido(chiaro & (z > 0.10) & (np.abs(x) < 0.12) & (y > 0.56) & (y < 0.70), media, 6)
    P[:, 0] *= 1 + 0.32 * barba * finestra(y, 0.55, 0.60, 0.66, 0.72)
    P[:, 2] += 0.012 * barba
    return P


def sagoma_autunno(P, K, media):
    """Tunica lunga fino al ginocchio."""
    x, y, z = P.T.copy()
    foglia = (K[:, 1] > 0.955 * K[:, 0]) & (K[:, 2] < 0.80 * K[:, 0]) & (y > 0.33) & (y < 0.55) & (np.abs(x) < 0.15)
    w = morbido(foglia, media, 5)
    giu = (0.500 - y).clip(0)
    svasa = 1 + 1.2 * giu * w
    return np.stack([x * svasa, y - 0.95 * giu * w, z * svasa], 1)


def naso_tondo(P, media):
    """Naso a bottone: la superficie del viso intorno fa da base, sopra una punta tonda e due ali morbide, senza buchi né spigoli."""
    x, y, z = P.T
    d = np.hypot(x / 0.032, (y - 0.779) / 0.026)
    davanti = z > 0.085
    base = lambda a, b: np.stack([np.ones_like(a), a**2, b, b**2, b**3], 1)                              # simmetrica in x
    anello = davanti & (d > 1.05) & (d < 1.5) & (y > 0.755)
    piano = base(x, y - 0.78) @ np.linalg.lstsq(base(x[anello], y[anello] - 0.78), z[anello], rcond=None)[0]
    goccia = lambda cx, cy, rx, ry, h: h * np.exp(-((((np.abs(x) - cx) / rx) ** 2 + ((y - cy) / ry) ** 2) ** 1.25))
    punta, ali = goccia(0, 0.7790, 0.0175, 0.0155, 0.0300), goccia(0.0165, 0.7745, 0.0085, 0.0080, 0.0120)
    ponte = 0.010 * np.exp(-((x / 0.011) ** 2)) * finestra(y, 0.776, 0.786, 0.796, 0.812)
    nuovo = piano + (punta**3 + ali**3 + ponte**3) ** (1 / 3)
    w = (1 - liscio(d, 0.85, 1.25)) * davanti
    P = np.stack([x, y, z + (nuovo - z) * w], 1)
    w = morbido(davanti & (d < 1.2), media, 3)[:, None]
    for _ in range(4):
        P = P + 0.5 * w * (media @ P - P)
    return P


def sagoma_ninfea(P, K, media):
    """Vestito lungo a campana stretta e riccioli che scendono sulle spalle."""
    x, y, z = P.T.copy()
    petalo = (K[:, 2] < 0.55 * K[:, 0]) & (K[:, 1] < 0.88 * K[:, 0]) & (K[:, 0] > 90) & (y > 0.12) & (y < 0.50)
    foglia = (K[:, 1] > K[:, 0]) & (K[:, 2] < 0.70 * K[:, 0]) & (y > 0.12) & (y < 0.40) & (K.mean(1) < 110)
    w = morbido(petalo | foglia, media, 6)
    giu = (0.44 - y).clip(0)
    P = np.stack([x * (1 - 0.10 * w), y - 0.42 * giu * w, z * (1 - 0.06 * w)], 1)
    # cappello: tutta la foglia (riconosciuta dal colore, non dalla quota) ricade in una curva sola, senza pieghe
    cappello = ((K[:, 1] > K[:, 2] + 38) & (y > 0.80)) | (y > 0.90)
    c = morbido(cappello, media, 14)
    r = np.hypot(x, z)
    P[:, 1] -= c * 1.05 * (r - 0.04).clip(0) ** 2
    return naso_tondo(P, media)


# --- forme: P = (x, altezza, z davanti) in altezze della creatura, origine tra i piedi ---
def forma_fiera(P):
    """Cilindro alto al posto della cupola bassa; pancia più piccola, gambe più lunghe."""
    x, y, z = P.T.copy()
    cima = P[y > 0.955]
    ax, az = np.median(cima[:, 0]), np.median(cima[:, 2])
    r = np.hypot(x - ax, z - az)
    su = (1 - liscio(r, 0.165, 0.200)) * liscio(y, 0.875, 0.915)
    sopra = (y - 0.875).clip(0)
    y2 = y + 1.15 * sopra * su
    apre = 1 + 0.16 * su * (sopra / 0.125)
    x2, z2 = ax + (x - ax) * apre, az + (z - az) * apre
    busto = finestra(y, 0.20, 0.32, 0.52, 0.63)
    x2 = x2 - np.sign(x) * 0.17 * np.minimum(np.abs(x), 0.17) * busto
    z2 = z2 - 0.20 * z.clip(0) * busto
    y2 = y2 + 0.52 * np.minimum(y, 0.20)                             # gambe: si allungano sotto il ginocchio, il resto sale
    return np.stack([x2, y2, z2], 1)


def forma_cenciaio(P):
    """Cappuccio basso, gerla bassa e larga, spalle più larghe."""
    x, y, z = P.T.copy()
    gerla = 1 - liscio(z, -0.150, -0.110)
    roba = liscio(np.abs(x), 0.070, 0.095) * liscio(y, 0.72, 0.80) * (1 - liscio(z, -0.030, -0.005))      # le scarpe che spuntano dalla gerla
    gerla = np.maximum(gerla, roba)
    bassa = np.where(y > 0.47, 0.47 + (y - 0.47) * 0.70, y)
    bassa = bassa - 0.7 * (bassa - 0.78).clip(0) * roba
    y2 = y * (1 - gerla) + bassa * gerla
    x2 = x * (1 + 0.16 * gerla * liscio(y, 0.44, 0.52))
    punta = (1 - gerla) * liscio(y, 0.865, 0.93) * (1 - liscio(np.abs(x), 0.13, 0.17))
    y2 = y2 - 0.78 * (y - 0.880).clip(0) * punta
    spalle = finestra(y, 0.42, 0.56, 0.60, 0.70) * (1 - gerla)
    x2 = x2 * (1 + 0.10 * spalle)
    y2 = y2 + 0.22 * np.minimum(y, 0.24)
    return np.stack([x2, y2, z], 1)


def forma_autunno(P):
    """Chioma bassa e larga, corpo un poco più robusto."""
    x, y, z = P.T.copy()
    alto = liscio(y, 0.875, 0.93)
    y2 = y - 0.42 * (y - 0.885).clip(0) * alto
    largo = 1 + 0.42 * liscio(y, 0.88, 0.97)
    x2, z2 = x * largo, z + (z + 0.02) * 0.12 * alto
    busto = finestra(y, 0.36, 0.46, 0.66, 0.72)
    x2 = x2 * (1 + 0.09 * busto)
    z2 = z2 * (1 + 0.10 * busto)
    return np.stack([x2, y2, z2], 1)


def forma_ninfea(P):
    """Foglia che ricade ai bordi, gonna più lunga e meno gonfia."""
    x, y, z = P.T.copy()
    y2 = y
    gonna = finestra(y, 0.10, 0.24, 0.40, 0.52)
    x2 = x - np.sign(x) * 0.15 * np.minimum(np.abs(x), 0.22) * gonna
    z2 = z * (1 - 0.13 * gonna)
    y2 = y2 + 0.40 * np.minimum(y, 0.16)
    return np.stack([x2, y2, z2], 1)


# --- colori ---
MONETE = (0.579, 0.5337, 0.4893, 0.435, 0.3853)                        # altezze dei bottoni sul panciotto


def tinge(C, peso, colore, contrasto=1.0, resto=0.25):
    """Porta un materiale su `colore` tenendo chiari, scuri e una parte delle sue variazioni di tinta."""
    m = peso > 0.5
    if m.sum() < 100:
        raise SystemExit("materiale non trovato: controlla la maschera")
    med = np.median(C[m], 0)
    luce = (C.mean(1, keepdims=True) / med.mean()) ** contrasto
    propria = (C - med * (C.mean(1, keepdims=True) / med.mean())) * resto
    return C * (1 - peso[:, None]) + (np.array(colore, float) * luce + propria) * peso[:, None]


def colori(versione, glb, bc_in, bc_out, n_in, n_out):
    im = cv2.imread(bc_in)[..., ::-1].astype(np.float32)
    t = Texel(glb, im.shape[0])
    b = t.mesh.bounds
    H = b[1, 1] - b[0, 1]
    x, y, z = ((t.P - [(b[0, 0] + b[1, 0]) / 2, b[0, 1], (b[0, 2] + b[1, 2]) / 2]) / H).T
    C = im[t.yy, t.xx]
    R, G, B = C.T
    luce = C.mean(1)

    def morbida(m, r=2.0, chiudi=5):
        q = np.zeros(im.shape[:2], np.float32)
        q[t.yy, t.xx] = m
        q = cv2.morphologyEx(cv2.morphologyEx(q, cv2.MORPH_CLOSE, np.ones((chiudi,) * 2)), cv2.MORPH_OPEN, np.ones((3, 3)))
        return cv2.GaussianBlur(q, (0, 0), r)[t.yy, t.xx]

    media = cv2.GaussianBlur(t.riempi(im.copy()), (0, 0), 3)[t.yy, t.xx]     # tinta letta su pochi texel intorno: maschere senza macchie
    tinta_g, tinta_b = media[:, 1] / (media[:, 0] + 1), media[:, 2] / (media[:, 0] + 1)
    if versione == "leprecauno_fiera":
        moneta = np.min([np.hypot(x / 1.12, y - q) for q in MONETE], 0) < 0.0262
        panno = (tinta_b < 0.33) & (tinta_g > 0.45) & (tinta_g < 0.78) & (media[:, 0] > 40) & (y > 0.34) & (y < 0.72) & (z > -0.10) & ~((moneta) & (z > 0.10)) & (np.abs(x) < 0.21)
        orlo = (tinta_b < 0.40) & (tinta_g > 0.55) & (media[:, 0] > 95) & (np.abs(x) > 0.10) & (np.abs(x) < 0.23) & (y > 0.54) & (y < 0.75) & (z > -0.06) & (z < 0.16)
        panno = panno | orlo
        C = tinge(C, morbida(panno, chiudi=13), [92, 50, 68], resto=0.12)
        C = tinge(C, morbida((y > 0.80) & (luce < 118) & (np.abs(R - G) < 60) & ((y > 0.86) | (z < 0.0) | (np.abs(x) > 0.16)) & (R < 135)), [70, 52, 62], resto=0.5)
        calze = (y < 0.178) & (tinta_b < np.where(y > 0.145, 0.29, 0.40)) & (media[:, 0] > 60) & (tinta_g > 0.5) & ~((x < 0) & (y < 0.105) & (z > 0.05))     # non la fibbia
        C = tinge(C, morbida(calze, chiudi=9), [92, 104, 112])
        baffi = (z > 0.10) & (np.abs(x) < 0.21) & (y > 0.648) & (y < 0.775) & ((tinta_b > 0.71) | ((tinta_b > 0.62) & (y > 0.672) & (media[:, 0] - media[:, 2] < 30)))
        arco = np.interp(np.abs(x), [0.026, 0.035, 0.050, 0.068, 0.082, 0.098], [0.8385, 0.8405, 0.8450, 0.8475, 0.8425, 0.8300])
        meta = np.interp(np.abs(x), [0.026, 0.040, 0.070, 0.098], [0.0050, 0.0085, 0.0080, 0.0030])
        ciglia = (z > 0.05) & (np.abs(x) > 0.026) & (np.abs(x) < 0.098) & (np.abs(y - arco) < meta)
        C = tinge(C, morbida(baffi, chiudi=15), [112, 66, 38], contrasto=1.15, resto=0.1)
        C = tinge(C, morbida(ciglia, chiudi=15), [100, 55, 28], contrasto=1.1, resto=0.1)
    elif versione == "leprecauno_cenciaio":
        gonna = (np.abs(x) < 0.115) & (y > 0.20) & (y < 0.47) & (z < 0.13)
        manto = media[:, 2] > media[:, 0] - np.where(gonna, 1, 9)
        C = tinge(C, morbida(manto & (media.mean(1) > 24), chiudi=11), [112, 66, 46], resto=0.25)
        chiaro = media.max(1) - media.min(1) < 34
        pelo = (z > -0.02) & (np.abs(x) < 0.13) & (y > 0.24) & (y < 0.86) & chiaro & (media.mean(1) > 78) & ~manto
        C = tinge(C, morbida(pelo, chiudi=11), [122, 88, 62], resto=0.3)
    elif versione == "fata_uomo_autunno":
        lm = media.mean(1)
        busto = (np.abs(x) < np.where(y > 0.62, 0.215, 0.175)) & (y > 0.34) & ~((np.abs(x) < 0.04) & (y > 0.70) & (z > 0))     # senza pelle: la pelle in ombra è verdastra
        verde = (tinta_b < 0.76) & (lm < 125) & ((tinta_g > 0.97) | ((lm < 78) & (tinta_g > 0.90) & busto))
        ardesia = busto & (y > 0.60) & (lm < 95) & (tinta_b >= 0.74) & (media[:, 2] < media[:, 1] + 8)
        verde |= ardesia | (busto & (tinta_g > 0.975) & (tinta_b < 0.84))
        testa = (y > 0.80) | ((y > 0.735) & (z < 0) & (np.abs(x) < 0.09))
        fronte = (z > 0.045) & (np.abs(x) < 0.056) & (y < 0.857) & (y > 0.76)
        ciglia = fronte & (y > 0.836) & (np.abs(x) > 0.008) & (lm < 82)
        chioma = testa & ~fronte & (tinta_b < 0.60) & (((tinta_g > 0.93) & (lm < 125)) | ((y > 0.88) & (lm < 125)))
        C = tinge(C, morbida(verde & ~testa & ~fronte, chiudi=19), [150, 92, 40], resto=0.45)
        C = tinge(C, morbida(chioma, chiudi=11), [128, 58, 30], resto=0.45)
        C = tinge(C, morbida(ciglia, chiudi=9), [84, 42, 26], resto=0.3)
        C = tinge(C, morbida((B > G + 8) & (y < 0.80), chiudi=7), [214, 196, 150], contrasto=0.9)
    elif versione == "fata_tonda_ninfea":
        petalo = (tinta_b < 0.50) & (tinta_g > 0.45) & (tinta_g < 0.86) & (R > 90) & (y < 0.735)
        w = morbida(petalo, chiudi=7)
        base = np.array([228.0, 206, 200])
        fondo = np.array([206.0, 120, 132])
        caldo = liscio(-tinta_g, -0.70, -0.52)[:, None]              # la radice arancio dei petali diventa rosa
        m = np.median(luce[w > 0.5])
        C = C * (1 - w[:, None]) + (base * (1 - caldo) + fondo * caldo) * (luce[:, None] / m).clip(0, 1.12) ** 0.8 * w[:, None]
        C = tinge(C, morbida((y > 0.855) & (G > B + 20), chiudi=9), [118, 82, 66], resto=0.55)
        naso = intorno(np.stack([x, y, z], 1), [0, 0.779, 0.15], [0.048, 0.030, 0.09])      # narici chiuse e punta rosata, senza macchie scure
        pelle = np.median(C[(naso > 0.5) & (luce > np.median(luce[naso > 0.5]))], 0)
        scuro = (naso * 2.5).clip(0, 1) * (1 - liscio(luce, 0.62 * pelle.mean(), 0.92 * pelle.mean()))
        C = C * (1 - scuro[:, None]) + pelle * 0.86 * scuro[:, None]
    else:
        raise SystemExit(f"versione sconosciuta: {versione}")
    im[t.yy, t.xx] = C.clip(0, 255)
    cv2.imwrite(bc_out, t.riempi(im)[..., ::-1].astype(np.uint8))
    # rughe: la forza del rilievo sul volto cambia con l'età
    forza, basso, alto, dietro = RUGHE[versione]
    n = cv2.imread(n_in).astype(np.float32)
    k = 1 + (forza - 1) * finestra(y, basso, basso + 0.015, alto - 0.015, alto) * liscio(z, dietro, dietro + 0.03)
    if versione == "fata_tonda_ninfea":                                # il rilievo delle vecchie narici sparisce
        k = k * (1 - intorno(np.stack([x, y, z], 1), [0, 0.777, 0.15], [0.042, 0.028, 0.09]))
    v = n[t.yy, t.xx] / 127.5 - 1
    v[:, 0] = v[:, 0].clip(0.15)                                       # texel senza direzione: sul modello diventano puntini neri
    v[:, 1:] *= k[:, None]
    n[t.yy, t.xx] = (v / np.linalg.norm(v, axis=1, keepdims=True).clip(1e-6) + 1) * 127.5
    cv2.imwrite(n_out, n.clip(0, 255).astype(np.uint8))
    print("RESULT colori", versione)


RUGHE = {                                                              # forza, quota bassa e alta, profondità da cui comincia il volto
    "leprecauno_fiera": (1.45, 0.69, 0.875, 0.08),
    "leprecauno_cenciaio": (0.50, 0.69, 0.875, 0.15),
    "fata_uomo_autunno": (0.80, 0.73, 0.865, 0.03),
    "fata_tonda_ninfea": (0.45, 0.68, 0.865, 0.03),
}
VOLTI = {"leprecauno_fiera": volto_fiera, "leprecauno_cenciaio": volto_cenciaio, "fata_uomo_autunno": volto_autunno, "fata_tonda_ninfea": volto_ninfea}
SAGOME = {"leprecauno_fiera": sagoma_fiera, "leprecauno_cenciaio": sagoma_cenciaio, "fata_uomo_autunno": sagoma_autunno, "fata_tonda_ninfea": sagoma_ninfea}
POSTURE = {"leprecauno_fiera": (0.36, -7), "leprecauno_cenciaio": (0.40, 11), "fata_uomo_autunno": (0.50, -4), "fata_tonda_ninfea": (0.40, 0)}
SEGNI = {"leprecauno_fiera": {"naso": (0, 0.728, 0.215), "baffo": (0.10, 0.700, 0.17), "guancia": (0.165, 0.705, 0.11)}}
FORME = {"leprecauno_fiera": forma_fiera, "leprecauno_cenciaio": forma_cenciaio, "fata_uomo_autunno": forma_autunno, "fata_tonda_ninfea": forma_ninfea}


def colore_vertici(g):
    """Colore della texture di base letto alle UV, medio per vertice saldato."""
    m = g.j["materials"][g.prim["material"]]["pbrMetallicRoughness"]["baseColorTexture"]["index"]
    v = g.j["bufferViews"][g.j["images"][g.j["textures"][m]["source"]]["bufferView"]]
    inizio = v.get("byteOffset", 0)
    im = np.asarray(Image.open(io.BytesIO(bytes(g.bin[inizio : inizio + v["byteLength"]]))).convert("RGB").resize((1024, 1024), Image.BOX))
    i = (np.asarray(g.uv) * 1024).astype(int).clip(0, 1023)
    somma = np.zeros((len(g.v), 3))
    np.add.at(somma, g.di, im[i[:, 1], i[:, 0]].astype(float))
    return somma / np.bincount(g.di, minlength=len(g.v))[:, None]


if __name__ == "__main__":
    if len(sys.argv) == 7:
        colori(*sys.argv[1:])
        raise SystemExit
    versione, entra, esce = sys.argv[1:4]
    g = Glb(entra)
    H = np.ptp(g.v[:, 1])
    o = np.array([(g.v[:, 0].max() + g.v[:, 0].min()) / 2, g.v[:, 1].min(), (g.v[:, 2].max() + g.v[:, 2].min()) / 2])
    P = SAGOME[versione]((g.v - o) / H, colore_vertici(g), g.media)
    prima = (g.v - o) / H
    P = piega(FORME[versione](VOLTI[versione](P)), *POSTURE[versione])
    segni = {}
    for nome, c in SEGNI.get(versione, {}).items():                  # punti del volto riportati sulla forma nuova
        d = np.linalg.norm(prima - c, axis=1)
        w = np.exp(-((d / (d.min() + 0.01)) ** 2))
        segni[nome] = (np.array(c) + (w[:, None] * (P - prima)).sum(0) / w.sum()).tolist()
    g.v = P * H + o
    scarto = g.v[:, 1].min() - o[1]
    g.v[:, 1] -= scarto
    with open(esce + ".json", "w", encoding="utf-8") as f:
        json.dump({"origine": [o[0], o[1] - scarto, o[2]], "H": H, "segni": segni}, f)              # riferimento per gli accessori
    prima, dopo = g.distendi()
    print("RESULT rapporto", round(H / np.ptp(g.v[:, 1]), 4), "facce piegate", prima, "->", dopo, "spostati", g.salva(esce))
