"""Materiali verosimili del porto, da scansioni libere CC0 di Poly Haven. Zero crediti.

    python3 -I materiali_veri.py CARTELLA_SCANSIONI CARTELLA_USCITA

Servono, scaricate da polyhaven.com: rock_08 e red_plaster_weathered a 4K, rough_wood a 2K
(NOME_Diffuse.jpg, NOME_nor_gl.jpg, NOME_Rough.jpg, NOME_AO.jpg).
Per ogni materiale scrive colore, normali (verso OpenGL) e orm (occlusione, ruvidità, metallo).
Tutte le mappe si ripetono senza giunte: il rumore nasce in frequenza e le celle girano sul bordo.
"""

import sys

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, zoom
from scipy.spatial import cKDTree

LATO = 4096
Image.MAX_IMAGE_PIXELS = None


def rumore(seme, scala, ripido=1.8, lato=LATO):
    """Rumore frattale che si ripete, fra 0 e 1. `scala`: quante macchie grandi per lato."""
    caso = np.random.default_rng(seme)
    f = np.fft.rfft2(caso.standard_normal((lato, lato), dtype=np.float32))
    k = np.hypot(np.fft.fftfreq(lato)[:, None] * lato, np.fft.rfftfreq(lato)[None] * lato)
    f *= 1.0 / (1.0 + (k / scala) ** ripido)
    f[0, 0] = 0
    n = np.fft.irfft2(f, s=(lato, lato)).astype(np.float32)
    return np.clip(0.5 + n / (n.std() * 5.0), 0, 1)


def pari(n):
    """Rende il rumore uniforme fra 0 e 1, così una soglia vale come percentuale di superficie."""
    campione = np.sort(n[::16, ::16].ravel())
    return np.interp(n, campione, np.linspace(0, 1, campione.size)).astype(np.float32)


def schegge(seme, quante, valore, storto=0.0):
    """Il valore del rumore preso al centro di celle irregolari: dà bordi spezzati, da scaglia."""
    caso = np.random.default_rng(seme)
    centri = caso.random((quante, 2)).astype(np.float32) * LATO
    riga, colonna = np.mgrid[0:LATO, 0:LATO].astype(np.float32)
    if storto:
        riga += (rumore(seme + 1, 40) - 0.5) * storto
        colonna += (rumore(seme + 2, 40) - 0.5) * storto
    punti = np.stack([riga.ravel() % LATO, colonna.ravel() % LATO], 1)
    chi = cKDTree(centri, boxsize=LATO).query(punti, workers=-1)[1]
    i = centri.astype(int) % LATO
    return valore[i[:, 0], i[:, 1]][chi].reshape(LATO, LATO)


def sfuma(n, a, b):
    t = np.clip((n - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def normali(altezza, forza):
    """Normali (verso OpenGL) da un'altezza in pixel."""
    gx = (np.roll(altezza, 1, 1) - np.roll(altezza, -1, 1)) * 0.5 * forza
    gy = (np.roll(altezza, -1, 0) - np.roll(altezza, 1, 0)) * 0.5 * forza
    return gx, gy


def unisci_normali(gx, gy, foto, quanto):
    n = np.asarray(foto, np.float32) / 127.5 - 1
    z = np.maximum(n[..., 2], 0.2)
    x, y = gx + n[..., 0] / z * quanto, gy + n[..., 1] / z * quanto
    lungo = np.sqrt(x * x + y * y + 1)
    return np.stack([x / lungo, y / lungo, 1 / lungo], -1) * 0.5 + 0.5


def apri(nome, volte=1, lato=LATO):
    foto = Image.open(f"{DA}/{nome}.jpg").convert("RGB")
    if volte > 1:
        foto = foto.resize((lato // volte, lato // volte), Image.LANCZOS)
        return np.tile(np.asarray(foto), (volte, volte, 1))
    return np.asarray(foto if foto.width == lato else foto.resize((lato, lato), Image.LANCZOS))


def salva(nome, dati, lato=None, qualita=90):
    foto = Image.fromarray((np.clip(dati, 0, 1) * 255 + 0.5).astype(np.uint8))
    if lato and lato != foto.width:
        foto = foto.resize((lato, lato), Image.LANCZOS)
    foto.save(f"{A}/{nome}.webp", quality=qualita, method=4)
    print(nome, foto.size)


def orm(ao, ruvido):
    return np.stack([ao, ruvido, np.zeros_like(ao)], -1)


def lum(foto):
    return (foto[..., 0] * 0.3 + foto[..., 1] * 0.59 + foto[..., 2] * 0.11).astype(np.float32)


def pietra():
    """Pietra da taglio beige e grigia. Una ripetizione = 1,5 m."""
    c = apri("rock_08_Diffuse").astype(np.float32) / 255
    g = lum(c)[..., None]
    c = g + (c - g) * 0.62
    c = np.clip((c - c.mean((0, 1), dtype=np.float64)) * 1.18 + np.array([0.585, 0.55, 0.502]), 0, 1)
    licheni = sfuma(pari(rumore(5, 14)) * 0.7 + pari(rumore(6, 160, 1.4)) * 0.3, 0.83, 0.87)[..., None]
    c = c * (1 - licheni * 0.55) + np.array([0.71, 0.70, 0.62]) * licheni * 0.55
    salva("pietra_colore", c)
    salva("pietra_normali", np.asarray(apri("rock_08_nor_gl"), np.float32) / 255, qualita=94)
    salva("pietra_orm", orm(lum(apri("rock_08_AO")) / 255, 0.35 + 0.6 * lum(apri("rock_08_Rough")) / 255), 2048)


def intonaco():
    """Calce rosa a scaglie sopra una mano chiara, con qualche buco fino al fondo. Ripetizione = 4 m."""
    base = pari(rumore(11, 7, 1.9))
    medio = pari(rumore(15, 26, 1.5))
    misto = 0.62 * base + 0.38 * medio
    a = pari(0.14 * misto + 0.44 * schegge(12, 3000, misto, 50) + 0.34 * schegge(13, 15000, misto, 30) + 0.08 * medio)
    fine = rumore(16, 300, 1.2)
    rosa = sfuma(a, 0.415, 0.421)
    fondo = 1 - sfuma(a, 0.045, 0.052)
    # spessore vero per il parallasse: 1 la mano rosa, 0,45 la mano chiara, 0 il muro; bordo un po' sbrecciato
    spessore = gaussian_filter(rosa * 0.55 + (1 - fondo) * 0.45 + (fine - 0.5) * 0.10, 1.5, mode="wrap")
    alto = rosa * 11 - fondo * 10 + gaussian_filter(fine, 1.2, mode="wrap") * 3
    alto = gaussian_filter(alto, 0.8, mode="wrap")
    gx, gy = normali(alto, 0.34)

    c = apri("red_plaster_weathered_Diffuse", 2).astype(np.float32) / 255
    c = (c - c.mean((0, 1), dtype=np.float64)) * 1.0 + np.array([0.715, 0.515, 0.435])
    largo = (pari(rumore(17, 5)) - 0.5)[..., None]
    c = c * (1 + largo * 0.16)
    slavato = sfuma(pari(rumore(18, 18, 1.6)), 0.55, 0.95)[..., None] * 0.35
    c = c * (1 - slavato) + np.array([0.77, 0.63, 0.55]) * slavato
    g = (lum(apri("rock_08_Diffuse", 2)) / 255)[..., None]
    chiaro = np.array([0.765, 0.715, 0.635]) * (1 + (g - g.mean(dtype=np.float64)) * 0.9) * (1 + largo * 0.1)
    sotto = np.array([0.50, 0.44, 0.37]) * (1 + (g - g.mean(dtype=np.float64)) * 1.5)
    r, f = rosa[..., None], fondo[..., None]
    c = (chiaro * (1 - f) + sotto * f) * (1 - r) + c * r
    # ombra e sporco raccolti sotto il bordo delle scaglie, taglio chiaro sul bordo
    ombra = np.clip(gaussian_filter(rosa, 9, mode="wrap") - rosa, 0, 1)
    taglio = np.clip(rosa - gaussian_filter(rosa, 3, mode="wrap"), 0, 1)
    c = c * (1 - 0.55 * ombra[..., None]) + 0.12 * taglio[..., None]
    # la luce viene dall'alto: sotto ogni scaglia che sporge resta una riga d'ombra
    riga = np.clip(gaussian_filter(np.roll(rosa, 11, 0), 2.5, mode="wrap") - rosa, 0, 1)
    c = c * (1 - 0.42 * riga[..., None])
    salva("intonaco_altezza", spessore, 2048)
    salva("intonaco_colore", c)
    salva("intonaco_normali", unisci_normali(gx, gy, apri("red_plaster_weathered_nor_gl", 2), 0.8), qualita=94)
    salva("intonaco_orm", orm(1 - 0.7 * ombra, 0.93 - 0.12 * rosa + 0.05 * (fine - 0.5)), 2048)


def ardesia():
    """Ardesia grigio-azzurra a strati, con lichene ocra e muschio. Una ripetizione = 2 m."""
    a = pari(rumore(21, 10, 1.7))
    strati = np.floor(a * 16) / 16 + sfuma((a * 16) % 1, 0.0, 0.12) / 16
    g = lum(apri("rock_08_Diffuse")) / 255
    g = g - g.mean(dtype=np.float64)
    freddo = pari(rumore(22, 6))[..., None]
    c = np.array([0.205, 0.222, 0.25]) * (1 - freddo) + np.array([0.265, 0.258, 0.255]) * freddo
    c = c * (1 + g[..., None] * 1.5 + (strati - 0.5)[..., None] * 0.28)
    macchie = pari(0.6 * pari(rumore(23, 12, 1.6)) + 0.4 * pari(rumore(24, 170, 1.3)))
    ocra = sfuma(macchie, 0.915, 0.945)
    grigio = sfuma(pari(0.55 * pari(rumore(25, 16)) + 0.45 * pari(rumore(26, 220, 1.3))), 0.88, 0.92)
    for m, colore, quanto in ((grigio, (0.44, 0.46, 0.42), 0.5), (ocra, (0.55, 0.43, 0.19), 0.75)):
        m = (m * quanto)[..., None]
        c = c * (1 - m) + np.array(colore) * (1 + g[..., None]) * m
    gx, gy = normali(gaussian_filter(strati * 60 + ocra * 5 + grigio * 3, 1.0, mode="wrap"), 0.30)
    salva("ardesia_colore", c)
    salva("ardesia_normali", unisci_normali(gx, gy, apri("rock_08_nor_gl"), 0.55), qualita=94)
    salva("ardesia_orm", orm(np.ones_like(a), 0.62 + 0.28 * np.maximum(ocra, grigio) + 0.1 * (a - 0.5)), 2048)


def legno():
    """Legno vecchio, neutro: il colore di ogni pezzo sta nei vertici. Una ripetizione = 0,7 m."""
    c = apri("rough_wood_Diffuse", lato=2048).astype(np.float32) / 255
    g = lum(c)[..., None]
    c = (g + (c - g) * 0.8) * (0.62 / g.mean(dtype=np.float64))
    salva("legno_colore", c)
    salva("legno_normali", np.asarray(apri("rough_wood_nor_gl", lato=2048), np.float32) / 255, qualita=94)
    salva("legno_orm", orm(lum(apri("rough_wood_AO", lato=2048)) / 255, lum(apri("rough_wood_Rough", lato=2048)) / 255))


def corda():
    """Fibra ritorta per cime, rete e vimini; il colore sta nei vertici. Una ripetizione = 12 cm."""
    lato = 512
    v, u = np.mgrid[0:lato, 0:lato].astype(np.float32) / lato
    fase = (u * 4 + v * 6 + 0.02 * np.sin(v * 37.7)) % 1
    capo = np.sqrt(np.clip(1 - (2 * fase - 1) ** 2, 0, 1))
    pelo = rumore(31, 60, 1.0, lato) - 0.5
    fibra = np.sin((u * 40 + v * 18) * 2 * np.pi + pelo * 5) * 0.5 + 0.5
    alto = capo * 14 + fibra * 1.5 + pelo * 3
    gx, gy = normali(gaussian_filter(alto, 1, mode="wrap"), 0.8)
    lungo = np.sqrt(gx * gx + gy * gy + 1)
    chiaro = (0.42 + 0.50 * capo) * (0.88 + 0.16 * fibra) * (1 + pelo * 0.35)
    salva("corda_colore", chiaro[..., None] * np.array([1.0, 0.97, 0.92]))
    salva("corda_normali", np.stack([gx / lungo, gy / lungo, 1 / lungo], -1) * 0.5 + 0.5, qualita=94)


def vimini():
    """L'intreccio di `cesta` steso in piano, per le ceste da lontano: 8 stecche per 8 file, ripetibile."""
    lato = 256
    v, u = np.mgrid[0:lato, 0:lato].astype(np.float32) / lato * 8
    v = v[::-1]
    fila = np.floor(v)
    t = (v - fila - 0.5) / 0.52
    tondo = np.sqrt(np.clip(1 - t * t, 0, 1))
    passa = np.cos(np.pi * (u + fila))  # il filo passa davanti a una stecca e dietro alla successiva
    stecca = np.sqrt(np.clip(1 - ((u - np.floor(u) - 0.5) / 0.14) ** 2, 0, 1)) * (passa < 0) * 0.55
    alto = np.maximum(tondo * (0.62 + 0.38 * passa), stecca)
    gx, gy = normali(gaussian_filter(alto, 1.2, mode="wrap") * lato / 8 * 0.30, 1.0)
    lungo = np.sqrt(gx * gx + gy * gy + 1)
    tinte = np.array([0.94, 1.06, 0.86, 1.10, 0.98, 0.84, 1.03, 0.92])[fila.astype(int) % 8]
    pelo = 1 + 0.10 * np.sin(u * 2 * np.pi * 3 + t * 9 + fila * 2)
    chiaro = (0.42 + 0.38 * np.clip(alto, 0, 1) ** 0.8) * tinte * pelo
    salva("vimini_colore", chiaro[..., None] * np.array([1.0, 0.97, 0.92]))
    salva("vimini_normali", np.stack([gx / lungo, gy / lungo, 1 / lungo], -1) * 0.5 + 0.5, qualita=94)


if __name__ == "__main__":
    DA, A = sys.argv[1], sys.argv[2]
    for fai in [globals()[n] for n in sys.argv[3:]] or [pietra, intonaco, ardesia, legno, corda, vimini]:
        fai()
