"""Il foglio di foglie, fiori e muschio per le piante dei muri: colore con ritaglio, rilievo con trasparenza nel blu.

    python3 foglie_porto.py CARTELLA_USCITA

Disegnato guardando foto vere, senza usarne i pixel. Ogni pezzo parte dall'alto (radice) e finisce in basso (punta).
"""
import sys

import numpy as np
from PIL import Image
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter

LATO = 2048
PEZZI = {  # x0, y0, x1, y1
    "fiore_a": (0, 0, 512, 512), "fiore_b": (512, 0, 1024, 512), "fiore_secco": (1024, 0, 1536, 512),
    "lama": (1536, 0, 1600, 1024), "carnosa": (1600, 0, 1728, 1024), "stelo": (1728, 0, 1792, 1024),
    "pinna_a": (0, 512, 256, 896), "pinna_b": (256, 512, 512, 896), "pinna_c": (512, 512, 768, 896),
    "muschio_a": (768, 512, 1152, 896), "muschio_b": (1152, 512, 1536, 896), "seta": (1792, 0, 1856, 1024),
}


def rumore(seme, scala, ripido=1.6):
    """Rumore continuo ai bordi, fra 0 e 1: `scala` macchie per lato."""
    f = np.fft.fftfreq(LATO, 1 / LATO)
    r = np.hypot(*np.meshgrid(f, f))
    filtro = np.where(r > 0, np.minimum((np.maximum(r, 1e-6) / scala) ** -ripido, 1.0) * np.minimum(r / (scala * 0.35), 1), 0)
    n = np.fft.ifft2(np.fft.fft2(np.random.default_rng(seme).standard_normal((LATO, LATO))) * filtro).real
    return np.clip(0.5 + n / n.std() * 0.2, 0, 1).astype(np.float32)


def sfuma(t, a, b):
    t = np.clip((t - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


class Foglio:
    def __init__(self):
        self.colore, self.alfa = np.zeros((LATO, LATO, 3), np.float32), np.zeros((LATO, LATO), np.float32)
        self.quota, self.passa = np.zeros((LATO, LATO), np.float32), np.zeros((LATO, LATO), np.float32)
        self.fine, self.medio = rumore(3, 300), rumore(4, 60)

    def metti(self, box, fuori, c, h, passa):
        """`fuori`: distanza dal bordo in pixel, negativa dentro."""
        z = np.s_[box[1]:box[3], box[0]:box[2]]
        cop = np.clip(0.5 - fuori, 0, 1)
        q = cop[..., None]
        ombra = 1 - 0.45 * np.clip(1 - fuori / 10, 0, 1) * (cop < 1)
        self.colore[z] = self.colore[z] * ombra[..., None] * (1 - q) + c * q
        self.quota[z] = np.where(cop > 0.5, h + self.quota[z] * 0.3, self.quota[z])
        self.passa[z] = self.passa[z] * (1 - cop) + passa * cop
        self.alfa[z] = np.maximum(self.alfa[z], cop)

    def salva(self, dove):
        pieno, c = (self.alfa > 0.5).astype(np.float32), self.colore.copy()
        for passo in (3, 12, 40):  # il colore sborda oltre il ritaglio: da lontano niente orli neri
            s = gaussian_filter(pieno, passo)[..., None]
            vicino = np.stack([gaussian_filter(c[..., k] * pieno, passo) for k in range(3)], -1) / np.maximum(s, 1e-4)
            vuoto = (pieno < 0.5) & (s[..., 0] > 0.004)
            c[vuoto] = vicino[vuoto]
            pieno = np.maximum(pieno, vuoto)
        q = gaussian_filter(self.quota, 1.2)
        gx, gy = np.gradient(q, axis=1), np.gradient(q, axis=0)
        n = np.stack([-gx * 0.45, gy * 0.45, np.ones_like(q)], -1)
        n = n / np.linalg.norm(n, axis=2, keepdims=True) * 0.5 + 0.5
        for nome, dati in (("foglie_porto_colore", np.dstack([np.clip(c, 0, 1) ** (1 / 2.2), self.alfa])), ("foglie_porto_normali", np.dstack([n[..., :2], self.passa]))):
            Image.fromarray((np.clip(dati, 0, 1) * 255 + 0.5).astype(np.uint8)).save(f"{dove}/{nome}.webp", quality=93, method=4, exact=True)


def griglia(box):
    y, x = np.mgrid[0:box[3] - box[1], 0:box[2] - box[0]].astype(np.float32)
    return x, y


def lama(F, box, profilo, colore, solco, passa, striature=0.25):
    """Foglia stretta: `profilo` larghezza relativa lungo t, `solco` positivo = scanalata, negativo = costola in rilievo."""
    x, y = griglia(box)
    z = np.s_[box[1]:box[3], box[0]:box[2]]
    meta, alto = (box[2] - box[0]) / 2, box[3] - box[1]
    t = y / alto
    r = PchipInterpolator(*profilo)(t) * (meta - 4)
    s = np.clip(np.abs(x - meta) / np.maximum(r, 0.5), 0, 1.5)
    fuori = np.maximum(np.abs(x - meta) - r, y - alto + 5)
    fili = gaussian_filter(np.random.default_rng(int(box[0])).standard_normal(x.shape).astype(np.float32), (40, 1.2))
    fili /= fili.std() * 3
    c0, c1, punta = colore
    c = np.array(c0) * (1 - t[..., None]) + np.array(c1) * t[..., None]
    c = c + (np.array(punta) - c) * sfuma(t, 0.90, 1.0)[..., None]
    c = c * (0.85 + 0.25 * F.medio[z] + striature * fili + 0.18 * np.exp(-(s / 0.16) ** 2))[..., None]
    h = 7 * np.sqrt(np.clip(1 - s ** 3, 0, 1)) * (1 if solco < 0 else 0.7) - solco * np.exp(-(s / 0.20) ** 2) + 1.5 * fili
    F.metti(box, fuori, c, h, passa)


def fiore(F, box, seme, secco):
    """Fiorellino di armeria visto da sopra: cinque petali a cuneo, venature piu' scure, centro chiaro."""
    x, y = griglia(box)
    z = np.s_[box[1]:box[3], box[0]:box[2]]
    r = np.random.default_rng(seme)
    m = (box[2] - box[0]) / 2
    for strato in range(2 if secco else 1):
        for k in range(5):
            a = k * 1.2566 + r.normal(0, 0.07) + strato * 0.6
            ux, uy = np.cos(a), np.sin(a)
            u, v = ((x - m) * ux + (y - m) * uy) / m, (-(x - m) * uy + (y - m) * ux) / m
            lungo, largo = r.uniform(0.86, 0.95) * (0.8 if secco else 1), r.uniform(0.33, 0.40) * (0.65 if secco else 1)
            w = largo * np.sin(np.clip(u / lungo, 0, 1) ** 0.85 * 2.35) ** 0.8
            tacca = 0.05 * np.exp(-(v / 0.07) ** 2)  # punta appena smarginata
            fuori = np.maximum(np.abs(v) - w, np.maximum(u - lungo + tacca + 0.7 * (v / max(largo, 0.1)) ** 4 * 0.12, -u)) * m
            vene = np.exp(-(np.abs(((v / np.maximum(w, 0.02)) * 3.2 + 0.5) % 1 - 0.5) / 0.10) ** 2) * sfuma(u, 0.05, 0.3) * (1 - sfuma(u, 0.5, 0.9))
            if secco:
                c = np.array([0.36, 0.20, 0.105]) * (0.6 + 0.7 * F.medio[z] + 0.3 * u)[..., None]
            else:
                c = np.array([0.60, 0.15, 0.37]) * (1 - 0.38 * vene + 0.16 * sfuma(u, 0.4, 0.95) + 0.14 * (F.medio[z] - 0.5))[..., None]
                c = c + (np.array([0.66, 0.42, 0.52]) - c) * (1 - sfuma(u, 0.06, 0.26))[..., None]
            F.metti(box, fuori, c, 16 * u - 9 * (v / largo) ** 2 - 3 * vene, 0.9)
    d = np.hypot(x - m, y - m)
    F.metti(box, d - m * (0.20 if secco else 0.075), np.broadcast_to(np.array([0.24, 0.14, 0.06] if secco else [0.52, 0.44, 0.16]), x.shape + (3,)) * (0.6 + 0.8 * F.fine[z])[..., None], 14 + 8 * F.fine[z], 0.3)


def pinna(F, box, seme):
    """Fogliolina di felce marina: base storta, punta tonda, orlo a dentini, nervature oblique."""
    x, y = griglia(box)
    z = np.s_[box[1]:box[3], box[0]:box[2]]
    r = np.random.default_rng(seme)
    meta, alto = (box[2] - box[0]) / 2, box[3] - box[1]
    t, v = y / alto, (x - meta) / (meta - 8)
    v = v - 0.10 * np.sin(t * 2.4)
    w = PchipInterpolator([0, 0.06, 0.18, 0.45, 0.75, 0.92, 1.0], [0.10, 0.45, 0.86, 0.90, 0.74, 0.46, 0.05])(t)
    w = w * (1 + np.where(v > 0, 0.10, -0.08) * (1 - sfuma(t, 0.15, 0.6)))  # un lato della base ha l'orecchietta
    denti = 0.055 * np.abs(np.sin(t * 24 + r.uniform(0, 6))) * sfuma(t, 0.1, 0.3)
    fuori = np.maximum(np.abs(v) - w + denti, t - 0.985) * meta
    vene = np.exp(-((((t * 7.5 - np.abs(v) * 1.5) % 1) - 0.5) / 0.09) ** 2) * sfuma(np.abs(v), 0.02, 0.15)
    costa = np.exp(-(v / 0.045) ** 2) * (1 - t)
    c = np.array([0.066, 0.160, 0.010]) * (0.78 + 0.35 * F.medio[z] + 0.10 * F.fine[z] + 0.30 * vene + 0.5 * costa)[..., None]
    c = c + np.array([0.05, 0.05, 0.0]) * sfuma(np.abs(v) / np.maximum(w, 0.05), 0.8, 1.0)[..., None] * 0.35
    F.metti(box, fuori, c, 10 * (1 - np.abs(v) ** 2.5) - 5 * vene - 6 * costa + 3 * F.medio[z], 0.75)


def muschio(F, box, seme):
    """Ciuffo di muschio: tante stelline di foglioline a punta, dalle scure sotto alle chiare sopra."""
    x, y = griglia(box)
    r = np.random.default_rng(seme)
    m = (box[2] - box[0]) / 2
    for i in range(150):
        k = i / 150
        a, d = r.uniform(0, 6.28), m * 0.80 * (r.random() ** 0.55) * (1 - 0.35 * k)
        cx, cy, L = m + np.cos(a) * d, m + np.sin(a) * d, m * r.uniform(0.13, 0.22)
        x0, x1, y0, y1 = max(int(cx - L - 2), 0), int(cx + L + 2), max(int(cy - L - 2), 0), int(cy + L + 2)
        z = np.s_[y0:y1, x0:x1]
        dx, dy = x[z] - cx, y[z] - cy
        n, giro = 6, r.uniform(0, 6)
        ang = (np.arctan2(dy, dx) + giro) % (6.2832 / n) - 3.1416 / n
        rr = np.hypot(dx, dy)
        u, v = rr * np.cos(ang) / L, rr * np.sin(ang) / L
        fuori = (np.abs(v) - 0.17 * np.clip(1 - u, 0, 1) ** 0.6) * L
        fuori = np.where(u > 1, 9, fuori)
        c = (np.array([0.018, 0.030, 0.007]) * (1 - k) + np.array([0.082, 0.105, 0.018]) * k) * r.uniform(0.75, 1.25)
        largo, alto = fuori.shape[1], fuori.shape[0]
        b = (box[0] + x0, box[1] + y0, box[0] + x0 + largo, box[1] + y0 + alto)
        F.metti(b, fuori, np.broadcast_to(c, fuori.shape + (3,)) * (0.7 + 0.5 * np.clip(u, 0, 1))[..., None], 8 * k + 5 * (1 - u), 0.6)


if __name__ == "__main__":
    F = Foglio()
    fiore(F, PEZZI["fiore_a"], 1, False)
    fiore(F, PEZZI["fiore_b"], 2, False)
    fiore(F, PEZZI["fiore_secco"], 3, True)
    lama(F, PEZZI["lama"], ([0, 0.1, 0.7, 0.92, 1], [0.6, 0.85, 0.95, 0.55, 0.05]), ([0.060, 0.085, 0.030], [0.055, 0.110, 0.038], [0.16, 0.10, 0.05]), 4, 0.5)
    lama(F, PEZZI["carnosa"], ([0, 0.15, 0.55, 0.85, 0.96, 1], [0.34, 0.66, 0.96, 0.84, 0.52, 0.10]), ([0.050, 0.130, 0.010], [0.040, 0.118, 0.010], [0.15, 0.19, 0.02]), 5, 0.35, 0.10)
    lama(F, PEZZI["stelo"], ([0, 1], [0.9, 0.7]), ([0.070, 0.050, 0.022], [0.075, 0.100, 0.035], [0.075, 0.10, 0.035]), -2, 0.2)
    lama(F, PEZZI["seta"], ([0, 0.62, 0.70, 0.80, 0.90, 1], [0.16, 0.14, 0.55, 0.80, 0.50, 0.05]), ([0.13, 0.11, 0.02], [0.17, 0.10, 0.025], [0.14, 0.05, 0.02]), -3, 0.5)
    for i, k in enumerate("abc"):
        pinna(F, PEZZI["pinna_" + k], 20 + i)
    for i, k in enumerate("ab"):
        muschio(F, PEZZI["muschio_" + k], 30 + i)
    F.salva(sys.argv[1])
