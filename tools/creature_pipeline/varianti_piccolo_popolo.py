"""Versioni ricavate senza crediti: dalle quattro basi nuove, altri individui con corporatura, cappello o chioma, zaino e colori diversi.

La forma cambia con spostamenti morbidi dei vertici (UV e triangoli restano gli stessi, il volto non si tocca); i colori cambiano per
materiale, tenendo la luce e il disegno della texture di partenza. Occhi e ali si rifanno dopo sulla nuova forma.

Uso: python varianti_piccolo_popolo.py <versione> corpo.glb uscita.glb                   (forma, per ogni LOD; stampa il rapporto tra le altezze)
     python varianti_piccolo_popolo.py <versione> corpo.glb BC_in.png BC_out.png        (colori)
Versioni: leprecauno_fiera (dal panciuto), leprecauno_cenciaio (dall'anziano), fata_uomo_autunno, fata_tonda_ninfea
"""
import sys

import cv2
import numpy as np

from pieghe import Glb
from texel import Texel, liscio


def finestra(v, a, b, c, d):
    return liscio(v, a, b) * (1 - liscio(v, c, d))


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
    y2 = y2 + 0.34 * np.minimum(y, 0.20)                             # gambe: si allungano sotto il ginocchio, il resto sale
    return np.stack([x2, y2, z2], 1)


def forma_cenciaio(P):
    """Cappuccio più lungo e dritto, gerla bassa e larga, spalle più larghe."""
    x, y, z = P.T.copy()
    gerla = 1 - liscio(z, -0.150, -0.110)
    bassa = np.where(y > 0.47, 0.47 + (y - 0.47) * 0.70, y)
    y2 = y * (1 - gerla) + bassa * gerla
    x2 = x * (1 + 0.16 * gerla * liscio(y, 0.44, 0.52))
    punta = (1 - gerla) * liscio(y, 0.865, 0.93) * (1 - liscio(np.abs(x), 0.13, 0.17))
    y2 = y2 + 0.75 * (y - 0.865).clip(0) * punta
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
    foglia = liscio(y, 0.862, 0.880)
    r = np.hypot(x, z)
    y2 = y - foglia * 1.15 * (r - 0.13).clip(0) ** 1.6 * 2.2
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


def colori(versione, glb, bc_in, bc_out):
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
        baffi = (z > 0.10) & (np.abs(x) < 0.21) & (y > 0.648) & (y < 0.775) & (tinta_b > 0.71)
        ciglia = (z > 0.05) & (np.abs(x) > 0.025) & (np.abs(x) < 0.14) & (y > 0.832) & (y < 0.882) & (tinta_b > 0.655)
        C = tinge(C, morbida(baffi, chiudi=9), [112, 66, 38], contrasto=1.15, resto=0.3)
        C = tinge(C, morbida(ciglia, chiudi=9), [84, 52, 34], resto=0.3)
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
        testa = (y > 0.80) | ((y > 0.735) & (z < 0) & (np.abs(x) < 0.09))
        fronte = (z > 0.045) & (np.abs(x) < 0.075) & (y < 0.857) & (y > 0.76)
        ciglia = fronte & (y > 0.836) & (np.abs(x) > 0.008) & (lm < 82)
        chioma = testa & ~fronte & (tinta_b < 0.60) & (((tinta_g > 0.93) & (lm < 125)) | ((y > 0.88) & (lm < 125)))
        C = tinge(C, morbida(verde & ~testa & ~fronte, chiudi=11), [150, 92, 40], resto=0.45)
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
    else:
        raise SystemExit(f"versione sconosciuta: {versione}")
    im[t.yy, t.xx] = C.clip(0, 255)
    cv2.imwrite(bc_out, t.riempi(im)[..., ::-1].astype(np.uint8))
    print("RESULT colori", versione)


FORME = {"leprecauno_fiera": forma_fiera, "leprecauno_cenciaio": forma_cenciaio, "fata_uomo_autunno": forma_autunno, "fata_tonda_ninfea": forma_ninfea}
if __name__ == "__main__":
    if len(sys.argv) == 5:
        colori(*sys.argv[1:])
        raise SystemExit
    versione, entra, esce = sys.argv[1:4]
    g = Glb(entra)
    H = np.ptp(g.v[:, 1])
    o = np.array([(g.v[:, 0].max() + g.v[:, 0].min()) / 2, g.v[:, 1].min(), (g.v[:, 2].max() + g.v[:, 2].min()) / 2])
    g.v = FORME[versione]((g.v - o) / H) * H + o
    g.v[:, 1] -= g.v[:, 1].min() - o[1]
    prima, dopo = g.distendi()
    print("RESULT rapporto", round(H / np.ptp(g.v[:, 1]), 4), "facce piegate", prima, "->", dopo, "spostati", g.salva(esce))
