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
    "filo": (0, 1024, 48, 2048), "spiga": (48, 1024, 256, 2048), "ginestrone_a": (256, 1024, 640, 1664), "ginestrone_b": (640, 1024, 1024, 1664),
    "fiore_ginestrone": (256, 1664, 640, 2048), "erica_a": (1024, 1024, 1280, 1792), "erica_b": (1280, 1024, 1536, 1792),
    "petalo": (1024, 1792, 1216, 2048),
    "aghi_a": (1536, 1024, 2048, 1536), "aghi_b": (1536, 1536, 2048, 2048),
    # fiori del 2/1/2027, nei due spazi rimasti liberi
    "silene_petalo": (1862, 4, 1950, 196), "silene_calice": (1956, 4, 2044, 196), "silene_foglia": (1862, 202, 1950, 458), "vulneraria_foglia": (1956, 202, 2044, 458),
    "vulneraria_fiore": (1862, 464, 1950, 656), "raggio": (1956, 464, 2044, 656), "jasione_fili": (1862, 662, 1950, 854), "ombelico_campana": (1956, 662, 2044, 854),
    "disco": (1862, 860, 1950, 1020), "camomilla_foglia": (1956, 860, 2044, 1020),
    "ombelico_foglia": (1220, 1798, 1320, 1918), "testa_silene": (1326, 1798, 1426, 1918), "testa_camomilla": (1432, 1798, 1532, 1918),
    "testa_vulneraria": (1220, 1924, 1320, 2044), "testa_jasione": (1326, 1924, 1426, 2044), "ombelico_spiga": (1432, 1924, 1532, 2044),
    "aghi_lontani": (664, 1672, 984, 2040),  # staccato dai vicini: nelle copie ridotte il petalo rosa ci finiva dentro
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
    w = PchipInterpolator([0, 0.06, 0.18, 0.45, 0.75, 0.92, 1.0], [0.10, 0.34, 0.74, 0.90, 0.78, 0.50, 0.08])(t)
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


def spina(F, box, p0, p1, r0, r1, c0, c1, h, passa=0.6):
    """Bastoncino che si assottiglia da p0 a p1 (pixel dentro il riquadro): ago, spina, rametto o petalo."""
    p0, p1, m = np.array(p0, float), np.array(p1, float), max(r0, r1) + 3
    a = np.clip(np.floor(np.minimum(p0, p1) - m), 0, None).astype(int)
    b = np.minimum(np.ceil(np.maximum(p0, p1) + m), (box[2] - box[0], box[3] - box[1])).astype(int)
    if (b - a).min() < 2:
        return
    q = (box[0] + a[0], box[1] + a[1], box[0] + b[0], box[1] + b[1])
    x, y = griglia(q)
    x, y, d = x + a[0] - p0[0], y + a[1] - p0[1], p1 - p0
    lungo = max(np.hypot(*d), 1e-3)
    t = np.clip((x * d[0] + y * d[1]) / lungo ** 2, 0, 1)
    dist, r = np.hypot(x - d[0] * t, y - d[1] * t), r0 + (r1 - r0) * t
    s = np.clip(dist / np.maximum(r, 0.5), 0, 1)
    c = (np.array(c0) * (1 - t[..., None]) + np.array(c1) * t[..., None]) * (1.12 - 0.38 * s ** 2)[..., None]
    F.metti(q, dist - r, c, h + 4 * np.sqrt(1 - s ** 2), passa)


def ginestrone(F, box, seme):
    """Rametto di ginestrone: fusto verde e spine rigide a tre a tre, fitte, verde azzurro con la punta gialla."""
    r = np.random.default_rng(seme)
    m, H = (box[2] - box[0]) / 2, box[3] - box[1]
    piega = r.normal(0, 26)
    asse = lambda t: np.array([m + piega * np.sin(t * 2.2), 6 + (H - 90) * t])
    spina(F, box, asse(0), asse(0.5), 6, 5, (0.070, 0.055, 0.025), (0.050, 0.070, 0.022), 2)
    spina(F, box, asse(0.5), asse(1), 5, 3, (0.050, 0.070, 0.022), (0.060, 0.105, 0.030), 2)
    for i in range(130):
        t = (i / 130) ** 0.9
        p, lato = asse(t), (-1, 1, 0.3, -0.4)[i % 4]
        ang = lato * r.uniform(0.55, 1.15)
        L = r.uniform(50, 118) * (1 - 0.45 * t) * (1 if abs(lato) == 1 else 0.8)
        tono = r.uniform(0.6, 1.3) * (0.7 + 0.5 * i / 130)
        q = p + np.array([np.sin(ang), np.cos(ang)]) * L
        spina(F, box, p, q, 4.2, 1.1, np.array([0.048, 0.088, 0.018]) * tono, np.array([0.135, 0.165, 0.038]) * tono, 4 + i * 0.02)
        for k in range(3):
            u = r.uniform(0.25, 0.75)
            a2 = ang + r.choice((-1, 1)) * r.uniform(0.5, 0.95)
            b0 = p + (q - p) * u
            spina(F, box, b0, b0 + np.array([np.sin(a2), np.cos(a2)]) * L * r.uniform(0.22, 0.42), 2.7, 0.9, np.array([0.054, 0.096, 0.020]) * tono, np.array([0.155, 0.170, 0.042]) * tono, 5 + i * 0.02)


def fiore_ginestrone(F, box):
    """Fiore di ginestrone di fronte: vessillo tondo diviso in cima, due ali strette, carena; giallo oro."""
    r = np.random.default_rng(9)
    m = (box[2] - box[0]) / 2
    oro, fondo, chiaro = np.array([0.80, 0.37, 0.004]), np.array([0.60, 0.22, 0.003]), np.array([0.84, 0.45, 0.008])
    spina(F, box, (m, 8), (m, m * 0.5), 26, 40, (0.10, 0.09, 0.02), (0.30, 0.22, 0.03), 1)
    for lato in (-1, 1):
        for k in range(7):
            a = lato * (0.10 + 0.16 * k)
            spina(F, box, (m, m * 0.55), (m + np.sin(a) * m * 0.92, m * 0.55 + np.cos(a) * m * 1.12), 14, 44 - 3 * k, fondo, chiaro * r.uniform(0.9, 1.05), 2 + k * 0.3, 0.8)
    for lato in (-1, 1):
        spina(F, box, (m, m * 0.50), (m + lato * m * 0.42, m * 1.05), 16, 36, oro * 0.8, oro * 1.05, 7, 0.8)
    spina(F, box, (m, m * 0.45), (m, m * 1.0), 20, 30, oro * 0.72, oro * 0.95, 10, 0.7)


def erica(F, box, seme):
    """Spiga di erica: foglioline ad ago sul fusto e campanelle viola a grappolo nella meta' alta."""
    r = np.random.default_rng(seme)
    m, H = (box[2] - box[0]) / 2, box[3] - box[1]
    spina(F, box, (m, 4), (m, H - 60), 5, 3, (0.085, 0.050, 0.028), (0.075, 0.060, 0.030), 1)
    for i in range(150):
        t = i / 150
        a = r.choice((-1, 1)) * r.uniform(0.35, 1.25)
        p = np.array([m + r.normal(0, 3), 8 + (H - 80) * t])
        tono = r.uniform(0.55, 1.3)
        spina(F, box, p, p + np.array([np.sin(a), np.cos(a)]) * r.uniform(24, 48), 3.0, 1.2, np.array([0.030, 0.048, 0.016]) * tono, np.array([0.062, 0.090, 0.026]) * tono, 2)
    for i in range(48):
        t = i / 48
        p = np.array([m + r.normal(0, 6), H * 0.40 + (H * 0.545) * t])
        a = r.uniform(-1.9, 1.9)
        L = r.uniform(30, 46) * (1 - 0.35 * t)
        q = p + np.array([np.sin(a), 0.25 * np.cos(a) - 0.10]) * r.uniform(20, 56) * (1 - 0.55 * t)
        tono = r.uniform(0.65, 1.25)
        g = q + np.array([np.sin(a) * 0.45, -0.75]) * L
        viola, orlo = np.array([0.27, 0.085, 0.19]) * tono, np.array([0.40, 0.19, 0.32]) * tono
        spina(F, box, p, q, 1.6, 1.4, (0.16, 0.05, 0.08), (0.16, 0.05, 0.08), 3)
        spina(F, box, q, g, 9.5 * (1 - 0.3 * t), 11.5 * (1 - 0.3 * t), viola, viola * 1.15, 5 + i * 0.05, 0.75)
        spina(F, box, g, g + np.array([0, -4]), 9 * (1 - 0.3 * t), 6, orlo, orlo, 6 + i * 0.05, 0.75)


def aghi(F, box, seme):
    """Getto di pino marittimo: aghi lunghi e rigidi a coppie, dal rametto verso la punta."""
    r = np.random.default_rng(seme)
    m, H = (box[2] - box[0]) / 2, box[3] - box[1]
    spina(F, box, (m, 2), (m, H * 0.50), 7, 5, (0.085, 0.060, 0.035), (0.130, 0.095, 0.045), 1, 0.1)
    for i in range(84):
        k = i / 84
        p = np.array([m + r.normal(0, 3), 6 + H * 0.48 * (0.10 + 0.90 * k)])
        a = (r.integers(-5, 6) * 0.27) * (1.05 - 0.45 * k) + r.normal(0, 0.045)  # a mazzetti, con aria in mezzo: da lontano resta una stella di aghi
        L = H * r.uniform(0.34, 0.50)
        q = p + np.array([np.sin(a), np.cos(a)]) * L
        q = np.clip(q, 6, (2 * m - 6, H - 6))
        tono = r.uniform(0.55, 1.15) * (0.65 + 0.55 * k)
        for c in (-1, 1):
            spina(F, box, p, q + np.array([np.cos(a), -np.sin(a)]) * c * r.uniform(4, 11), 2.5, 1.6, np.array([0.052, 0.092, 0.016]) * tono, np.array([0.115, 0.165, 0.032]) * tono, 2 + 4 * k, 0.45)


def aghi_lontani(F, box):
    """Lo stesso getto visto da oltre dieci metri: pochi raggi larghi e staccati, che restano una stella anche nelle copie ridotte."""
    r = np.random.default_rng(72)
    m, H = (box[2] - box[0]) / 2, box[3] - box[1]
    spina(F, box, (m, 2), (m, H * 0.45), 8, 6, (0.085, 0.060, 0.035), (0.130, 0.095, 0.045), 1, 0.1)
    for a in np.linspace(-1.75, 1.75, 17):
        a = a + r.normal(0, 0.04)
        p = np.array([m, H * (0.40 - 0.10 * abs(a))])
        q = np.clip(p + np.array([np.sin(a), np.cos(a)]) * H * r.uniform(0.42, 0.56), 5, (2 * m - 5, H - 5))
        tono = r.uniform(0.65, 1.15)
        spina(F, box, p, q, 6.5, 2.4, np.array([0.055, 0.095, 0.018]) * tono, np.array([0.115, 0.165, 0.032]) * tono, 3, 0.45)


def spiga(F, box):
    """Culmo di festuca con la pannocchia: rametti corti e spighette color paglia rossiccia."""
    r = np.random.default_rng(12)
    m, H = (box[2] - box[0]) / 2, box[3] - box[1]
    spina(F, box, (m, 0), (m, H - 60), 3.4, 1.8, (0.10, 0.115, 0.045), (0.30, 0.20, 0.10), 1)
    for i in range(46):
        t = i / 46
        y = H * 0.56 + (H * 0.40) * t
        a, L = r.choice((-1, 1)) * r.uniform(0.25, 0.75), r.uniform(20, 95) * (1 - 0.75 * t)
        q = np.array([m + np.sin(a) * L, y + np.cos(a) * L * 0.8])
        spina(F, box, (m, y), q, 1.4, 1.2, (0.28, 0.19, 0.09), (0.28, 0.19, 0.09), 1)
        c = np.array([0.36, 0.225, 0.125]) * r.uniform(0.7, 1.25)
        spina(F, box, q, q + np.array([np.sin(a) * 0.4, 1]) * min(r.uniform(24, 40), H - 6 - q[1]), 5.0, 1.4, c * 0.8, c * 1.15, 3)


def pieno(F, box, colore, h, passa):
    """Pezzo senza ritaglio: la pelle di calici, campanelle e bottoni, che hanno gia' la loro forma."""
    F.metti(box, np.full(h.shape, -9, np.float32), colore, h, passa)


def fiori_2027(F):
    """Silene marina, vulneraria, camomilla di mare, jasione, ombelico di Venere: da vicino a petali, da lontano a teste intere."""
    def uv(nome):
        b = PEZZI[nome]
        x, y = griglia(b)
        return b, x, y, x / (b[2] - b[0]) * 2 - 1, y / (b[3] - b[1]), F.medio[b[1]:b[3], b[0]:b[2]], F.fine[b[1]:b[3], b[0]:b[2]]

    bianco = np.array([0.76, 0.77, 0.74])
    b, x, y, u, t, m, f = uv("silene_petalo")  # diviso in due lobi fino a un terzo
    w = PchipInterpolator([0, 0.10, 0.35, 0.70, 0.90, 1], [0.12, 0.20, 0.52, 0.94, 0.86, 0.50])(t)
    tacca = 0.13 * sfuma(t, 0.46, 1.0)
    fuori = np.maximum(np.maximum(np.abs(u) - w, np.where(t > 0.46, tacca - np.abs(u), -9)) * 44, y - 187 + 20 * (np.abs(u) - 0.45) ** 2)
    vene = np.exp(-((((u / np.maximum(w, 0.05)) * 3.5) % 1 - 0.5) / 0.12) ** 2) * sfuma(t, 0.1, 0.4)
    c = bianco * (1 - 0.10 * vene + 0.10 * (m - 0.5))[..., None]
    c = c + (np.array([0.42, 0.50, 0.22]) - c) * (1 - sfuma(t, 0.04, 0.26))[..., None]
    F.metti(b, fuori, c, 8 * (1 - np.abs(u)) - 2 * vene, 0.85)

    b, x, y, u, t, m, f = uv("silene_calice")  # gonfio, rosa polvere, con una rete di vene scure
    rete = np.exp(-(((u * 2.5 + 0.22 * np.sin(t * 19)) % 1 - 0.5) / 0.085) ** 2) + 0.55 * np.exp(-(((t * 6 + 0.25 * np.sin(u * 15.7)) % 1 - 0.5) / 0.07) ** 2) * sfuma(t, 0.2, 0.5)
    c = np.array([0.33, 0.33, 0.20]) * (1 - sfuma(t, 0.1, 0.6)[..., None]) + np.array([0.44, 0.25, 0.25]) * sfuma(t, 0.1, 0.6)[..., None]
    c = (c + (np.array([0.24, 0.075, 0.095]) - c) * np.clip(rete, 0, 1)[..., None] * 0.62) * (0.9 + 0.2 * m)[..., None]
    pieno(F, b, c, 4 * np.clip(rete, 0, 1), 0.55)

    grigia = ([0.085, 0.125, 0.070], [0.098, 0.140, 0.080], [0.13, 0.10, 0.075])
    lama(F, PEZZI["silene_foglia"], ([0, 0.12, 0.45, 0.72, 0.93, 1], [0.24, 0.46, 0.88, 0.80, 0.28, 0.04]), grigia, 4, 0.35, 0.06)
    lama(F, PEZZI["vulneraria_foglia"], ([0, 0.10, 0.45, 0.80, 0.95, 1], [0.16, 0.40, 0.80, 0.74, 0.34, 0.05]), ([0.070, 0.112, 0.040], [0.080, 0.130, 0.045], [0.13, 0.13, 0.05]), 4, 0.40, 0.12)

    b, x, y, u, t, m, f = uv("vulneraria_fiore")  # calice lanoso, poi il fiore giallo con la punta arrossata
    w = PchipInterpolator([0, 0.08, 0.24, 0.38, 0.48, 0.76, 0.94, 1], [0.20, 0.48, 0.66, 0.54, 0.50, 0.70, 0.42, 0.12])(t)
    peli = gaussian_filter(np.random.default_rng(81).standard_normal(x.shape).astype(np.float32), (7, 0.7))
    peli /= peli.std()
    lana = 1 - sfuma(t + 0.02 * peli, 0.30, 0.42)
    fuori = np.maximum(np.abs(u) - w - 0.07 * peli * lana, t - 0.985) * 44
    giallo = np.array([0.66, 0.47, 0.060]) * (1 - 0.30 * np.exp(-(u / 0.10) ** 2))[..., None]
    giallo = giallo + (np.array([0.30, 0.085, 0.035]) - giallo) * (sfuma(t, 0.68, 0.95) * 0.80)[..., None]
    c = giallo * (1 - lana[..., None]) + np.array([0.46, 0.42, 0.30]) * (0.86 + 0.16 * peli)[..., None] * lana[..., None]
    F.metti(b, fuori, c, 9 * np.sqrt(np.clip(1 - (u / np.maximum(w, 0.05)) ** 2, 0, 1)) + peli * lana, 0.55)

    b, x, y, u, t, m, f = uv("raggio")  # linguetta bianca con due solchi e tre dentini
    w = PchipInterpolator([0, 0.12, 0.5, 0.86, 0.97, 1], [0.34, 0.58, 0.84, 0.78, 0.52, 0.30])(t)
    solchi = np.exp(-((np.abs(u) - 0.27) / 0.07) ** 2)
    fuori = np.maximum((np.abs(u) - w) * 44, y - 186 + 5 * solchi)
    c = bianco * (1.02 - 0.15 * solchi + 0.08 * (m - 0.5))[..., None]
    c = c + (np.array([0.58, 0.58, 0.30]) - c) * (1 - sfuma(t, 0.0, 0.16))[..., None]
    F.metti(b, fuori, c, 6 * (1 - u * u) - 4 * solchi, 0.85)

    b = PEZZI["jasione_fili"]  # fiorellini azzurri tagliati in nastri, con lo stilo piu' chiaro che sporge
    r = np.random.default_rng(83)
    for i in range(9):
        p = np.array([44 + r.normal(0, 4), 3 + 60 * (i / 9)])
        q = np.array([44 + (i * 4 % 9 - 4) * 8.5 + r.normal(0, 2), r.uniform(128, 184)])
        k = r.uniform(0.75, 1.25)
        spina(F, b, p, q, 3.6, 5.2 if i % 3 else 2.6, np.array([0.17, 0.18, 0.46]) * k, np.array([0.31, 0.34, 0.72]) * k, 2 + i, 0.8)
        if i % 3 == 0:
            spina(F, b, q, q + (q - p) / np.hypot(*(q - p)) * 4, 4.4, 3.5, (0.40, 0.28, 0.55), (0.42, 0.30, 0.58), 12, 0.6)

    b, x, y, u, t, m, f = uv("ombelico_campana")  # cinque coste, verde paglia, orlo piu' chiaro
    coste = np.abs(((u * 2.5) % 1) - 0.5) * 2
    c = np.array([0.33, 0.36, 0.12]) * (1 - t[..., None]) + np.array([0.56, 0.54, 0.29]) * t[..., None]
    c = (c + np.array([0.07, -0.02, -0.02]) * sfuma(t, 0.75, 1)[..., None]) * (0.74 + 0.30 * coste + 0.12 * (m - 0.5))[..., None]
    pieno(F, b, c, 5 * coste, 0.6)

    b, x, y, u, t, m, f = uv("disco")  # bottone a spirale di fiorellini gialli
    bolle = np.maximum(np.sin(u * 22 + t * 30), 0) * np.maximum(np.sin(u * 22 - t * 38), 0)
    c = (np.array([0.50, 0.26, 0.010]) + np.array([0.30, 0.22, 0.012]) * bolle[..., None]) * (0.8 + 0.3 * m + 0.15 * t)[..., None]
    pieno(F, b, c, 7 * bolle, 0.3)

    b = PEZZI["camomilla_foglia"]  # fili a coppie, ognuno a sua volta diviso
    verde = lambda k: (np.array([0.050, 0.098, 0.020]) * k, np.array([0.082, 0.145, 0.032]) * k)
    spina(F, b, (44, 1), (44, 150), 3.0, 2.0, *verde(0.9), 2)
    for i in range(9):
        y0, s = 22 + i * 14, (-1, 1)[i % 2]
        L = 46 * np.sin(np.clip((i + 2) / 10.5, 0, 1) * np.pi) ** 0.6
        q = np.array([44 + s * L * 0.84, min(y0 + L * 0.62, 156)])
        spina(F, b, (44, y0), q, 2.5, 1.6, *verde(r.uniform(0.8, 1.2)), 3)
        for g in (0.45, 0.72):
            p = np.array([44, y0]) + (q - np.array([44, y0])) * g
            for v in (-0.5, 0.75):
                spina(F, b, p, np.clip(p + np.array([s * np.cos(0.64 + v), np.sin(0.64 + v)]) * L * 0.36, 3, (85, 157)), 2.1, 1.4, *verde(r.uniform(0.85, 1.25)), 3)

    b, x, y, u, t, m, f = uv("ombelico_foglia")  # scudo tondo: conca al centro, nervature a raggi, orlo a onde
    v = t * 2 - 1
    d, a = np.hypot(u, v), np.arctan2(v, u)
    raggi = np.exp(-((((a / 6.2832 * 11) % 1) - 0.5) / 0.07) ** 2) * sfuma(d, 0.10, 0.3) * (1 - sfuma(d, 0.6, 0.9))
    fuori = (d - 0.93 + 0.035 * np.cos(a * 11)) * 50
    c = np.array([0.090, 0.175, 0.040]) * (0.86 + 0.30 * m + 0.30 * raggi + 0.10 * sfuma(d, 0.6, 0.95))[..., None]
    c = c + (np.array([0.30, 0.34, 0.14]) - c) * (1 - sfuma(d, 0.04, 0.17))[..., None]
    F.metti(b, fuori, c, 12 * sfuma(d, 0.0, 0.7) + 2 * raggi, 0.45)

    # teste intere per la media e la lunga distanza: stessi colori dei petali
    def petali(nome, quanti, larghi, dentro, tinta, tacca=0.0, lungo=0.93):
        b, x, y, u, t, m, f = uv(nome)
        v = t * 2 - 1
        for i in range(quanti):
            a = i * 6.2832 / quanti + r.normal(0, 0.05)
            p, q = u * np.cos(a) + v * np.sin(a), -u * np.sin(a) + v * np.cos(a)
            w = larghi * np.sin(np.clip(p / lungo, 0, 1) ** 0.8 * 2.5) ** 0.7
            fuori = np.maximum(np.maximum(np.abs(q) - w, np.maximum(p - lungo, dentro - p)), np.where((p > 0.5) & (tacca > 0), tacca * np.clip((p - 0.5) * 2, 0, 1) - np.abs(q), -9)) * 50
            F.metti(b, fuori, tinta * r.uniform(0.88, 1.03) * (0.90 + 0.12 * p)[..., None], 6 * (1 - np.abs(q)), 0.85)
        return b, np.hypot(u, v), m

    b, d, m = petali("testa_silene", 5, 0.42, 0.02, bianco, 0.11)
    F.metti(b, (d - 0.15) * 50, np.broadcast_to(np.array([0.36, 0.40, 0.16]), d.shape + (3,)), 2 + 0 * d, 0.5)
    b, d, m = petali("testa_camomilla", 14, 0.16, 0.05, bianco)
    F.metti(b, (d - 0.33) * 50, np.array([0.66, 0.37, 0.014]) * (0.75 + 0.5 * m)[..., None], 14 * (1 - d), 0.3)
    for nome, tinte, quanti in (("testa_vulneraria", (([0.47, 0.42, 0.28], [0.57, 0.40, 0.080]), ([0.44, 0.37, 0.24], [0.34, 0.12, 0.050])), 46),
                                ("testa_jasione", (([0.17, 0.18, 0.46], [0.31, 0.34, 0.72]), ([0.20, 0.17, 0.47], [0.40, 0.33, 0.66])), 70)):
        b = PEZZI[nome]
        for i in range(quanti):
            a, k = i * 2.39996, r.uniform(0.8, 1.2)
            e = np.array([np.cos(a), np.sin(a) * 1.18])
            fine = 47 * (1 - 0.72 * i / quanti) * r.uniform(0.88, 1.0)
            c0, c1 = tinte[int(r.random() < 0.4)]
            spina(F, b, np.array([50, 60]) + e * fine * 0.25, np.array([50, 60]) + e * fine, 4.0, 5.5 if nome[6] == "v" else 2.7, np.array(c0) * k, np.array(c1) * k, 2 + i * 0.1, 0.7)
    b = PEZZI["ombelico_spiga"]
    spina(F, b, (50, 0), (50, 116), 5, 3, (0.16, 0.16, 0.06), (0.24, 0.24, 0.09), 1)
    for i in range(54):  # fiori pendenti: dal gambo in fuori e in giu' (la radice sta in alto nel foglio)
        y0, s, L = 26 + i * 1.66, r.uniform(-1, 1), 27 * (1.05 - 0.55 * i / 54)
        k = r.uniform(0.75, 1.15)
        p = np.array([50 + s * L * 0.75, y0])
        q = p + np.array([s * L * 0.55, -L * 0.52])
        spina(F, b, p, (np.clip(q[0], 6, 94), max(q[1], 6)), 4.2, 5.4, np.array([0.33, 0.36, 0.12]) * k, np.array([0.56, 0.54, 0.29]) * k, 3 + i * 0.05, 0.6)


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
    lama(F, PEZZI["filo"], ([0, 0.1, 0.6, 0.9, 1], [0.8, 0.9, 0.75, 0.4, 0.08]), ([0.075, 0.090, 0.036], [0.085, 0.125, 0.045], [0.26, 0.19, 0.09]), 3, 0.4)
    spiga(F, PEZZI["spiga"])
    ginestrone(F, PEZZI["ginestrone_a"], 50)
    ginestrone(F, PEZZI["ginestrone_b"], 51)
    fiore_ginestrone(F, PEZZI["fiore_ginestrone"])
    erica(F, PEZZI["erica_a"], 60)
    erica(F, PEZZI["erica_b"], 61)
    aghi(F, PEZZI["aghi_a"], 70)
    aghi(F, PEZZI["aghi_b"], 71)
    aghi_lontani(F, PEZZI["aghi_lontani"])
    lama(F, PEZZI["petalo"], ([0, 0.12, 0.45, 0.78, 0.94, 1], [0.16, 0.34, 0.80, 0.98, 0.72, 0.40]), ([0.72, 0.42, 0.48], [0.66, 0.13, 0.31], [0.74, 0.24, 0.40]), 3, 0.05, 0.9)
    fiori_2027(F)
    F.salva(sys.argv[1])
