"""I materiali degli orti: pietra a secco con i licheni, terra d'orto concimata, quercia argentata dal mare, stoccafisso.

    python3 -I materiali_orti.py SCANSIONI USCITA

SCANSIONI: rock_08, mossy_rock, farm_soil e brown_mud_02 di Poly Haven a 4K (CC0). Il legno e il pesce nascono da rumori che si
ripetono senza giunta. Ogni materiale ha tre fogli: colore, normali, e occlusione-ruvidezza-metallo.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates

DA, A = Path(sys.argv[1]), Path(sys.argv[2])
LATO = 4096


def leggi(nome, modo="RGB"):
    return np.asarray(Image.open(DA / f"{nome}_4k.jpg").convert(modo), np.float32) / 255


def salva(nome, colore, normali, occlusione, ruvido, qualita=90):
    """`colore` in sRGB, `normali` come xyz fra -1 e 1 (OpenGL)."""
    n = normali / np.linalg.norm(normali, axis=2, keepdims=True) * 0.5 + 0.5
    orm = np.dstack([occlusione, ruvido, np.zeros_like(ruvido)])
    for coda, dati in (("colore", colore), ("normali", n), ("orm", orm)):
        Image.fromarray((np.clip(dati, 0, 1) * 255 + 0.5).astype(np.uint8)).save(A / f"{nome}_{coda}.webp", quality=qualita, method=4)
    print(nome, colore.mean((0, 1)).round(3), flush=True)


def sfuma(t, a, b):
    t = np.clip((t - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def rumore(seme, sx, sy, ripido=1.7, lato=LATO):
    """Rumore senza giunta, media 0 e scarto 1; `sx`, `sy`: macchie per lato nelle due direzioni."""
    fx, fy = np.meshgrid(np.fft.rfftfreq(lato, 1 / lato) / sx, np.fft.fftfreq(lato, 1 / lato) / sy)
    r = np.hypot(fx, fy)
    filtro = np.where(r > 0, np.minimum(np.maximum(r, 1e-6) ** -ripido, 1) * np.minimum(r / 0.35, 1), 0)
    n = np.fft.irfft2(np.fft.rfft2(np.random.default_rng(seme).standard_normal((lato, lato), np.float32)) * filtro, (lato, lato))
    return (n / n.std()).astype(np.float32)


def piega(h, forza):
    """Dal rilievo alle normali, con i bordi che combaciano."""
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * forza
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * forza
    return np.dstack([-gx, gy, np.ones_like(h)])


def pietra():
    """Pietra grigia di campo: gialla di lichene dove prende sole e vento, croste chiare, il resto nudo e consumato."""
    sasso, crosta = leggi("rock_08_diff"), leggi("mossy_rock_diff")
    n0, n1 = leggi("rock_08_nor_gl") * 2 - 1, leggi("mossy_rock_nor_gl") * 2 - 1
    grigio = sasso.mean(2, keepdims=True)
    sasso = (grigio + (sasso - grigio) * 0.55) * (1.02, 1.0, 0.95)
    giallo = sfuma(crosta[..., 0] + crosta[..., 1] - 1.7 * crosta[..., 2], 0.22, 0.50)
    chiaro = sfuma(crosta.mean(2), 0.52, 0.66) * (1 - giallo)
    dove = sfuma(rumore(5, 5, 5), 0.25, 1.1)
    dove2 = sfuma(rumore(6, 7, 7), 0.35, 1.2)
    a, b = giallo * dove, np.clip(chiaro * dove2, 0, 1)
    ocra = np.array([0.68, 0.57, 0.29]) * (0.62 + 0.75 * crosta[..., 1:2])
    bianco = np.array([0.80, 0.81, 0.75]) * (0.55 + 0.65 * crosta.mean(2, keepdims=True))
    c = sasso * (1 - a[..., None]) + ocra * a[..., None]
    c = c * (1 - 0.8 * b[..., None]) + bianco * 0.8 * b[..., None]
    lichene = np.clip(a + b, 0, 1)[..., None]
    n = n0 * (1.3, 1.3, 1) + n1 * (0.9, 0.9, 0) * lichene
    salva("pietra_licheni", c, n, leggi("rock_08_ao", "L"), np.clip(leggi("rock_08_rough", "L") * 0.25 + 0.72, 0, 1))


def terra():
    """Terra d'orto: scura e grumosa, con fili d'alga secca e scaglie di conchiglia."""
    fine, zolle = leggi("farm_soil_diff"), leggi("brown_mud_02_diff")
    q = sfuma(rumore(11, 6, 6), -0.7, 0.7)[..., None]
    lum = fine.mean(2, keepdims=True) * (1 - q) / fine.mean() + zolle.mean(2, keepdims=True) * q / zolle.mean()
    c = np.array([0.235, 0.170, 0.125]) * lum ** 1.25
    n = (leggi("farm_soil_nor_gl") * 2 - 1) * (1 - q) + (leggi("brown_mud_02_nor_gl") * 2 - 1) * q
    n = n * (1.5, 1.5, 1)
    ombra = leggi("farm_soil_ao", "L") * (1 - q[..., 0]) + leggi("brown_mud_02_ao", "L") * q[..., 0]
    ruvido = np.full((LATO, LATO), 0.95, np.float32)
    r = np.random.default_rng(12)
    h = np.zeros((LATO, LATO), np.float32)
    for i in range(620):  # frammenti: due su tre alga, gli altri conchiglia
        alga = i % 3 > 0
        x, y, giro = r.uniform(0, LATO), r.uniform(0, LATO), r.uniform(0, 6.28)
        L, W = (r.uniform(50, 210), r.uniform(5, 13)) if alga else (r.uniform(10, 34), r.uniform(8, 24))
        m = int(L + 6)
        Y, X = np.mgrid[-m:m, -m:m].astype(np.float32)
        u, v = X * np.cos(giro) + Y * np.sin(giro), -X * np.sin(giro) + Y * np.cos(giro)
        v = v + (np.sin(u / L * 4 + i) * L * 0.12 if alga else 0)
        d = np.hypot(u / L, v / (W * (1 + 0.35 * np.sin(u / 9 + i) * alga)))
        cop = np.clip((1 - d) * 5, 0, 1)
        ix, iy = (np.arange(-m, m) + int(x)) % LATO, (np.arange(-m, m) + int(y)) % LATO
        z = np.ix_(iy, ix)
        tinta = np.array([0.23, 0.15, 0.11]) * r.uniform(0.5, 1.2) if alga else np.array([0.82, 0.77, 0.68]) * r.uniform(0.7, 1.05)
        ombre = 1 - 0.45 * np.clip(1.5 - d, 0, 1) * (cop < 1)
        c[z] = c[z] * ombre[..., None] * (1 - cop[..., None]) + tinta * ((0.75 + 0.35 * np.cos(d * 9)) if alga else (1.02 - 0.22 * d + 0.05 * np.cos(d * 22)))[..., None] * cop[..., None]
        h[z] = np.maximum(h[z], cop * (4 if alga else 7) * (1 - 0.5 * d ** 2))
        ruvido[z] = np.where(cop > 0.5, 0.62 if alga else 0.45, ruvido[z])
    n = n * (1 - sfuma(h, 0.5, 2)[..., None] * (0.8, 0.8, 0)) + piega(gaussian_filter(h, 1.5, mode="wrap"), 0.35) * (1, 1, 0)
    salva("terra_orto", c, n, ombra, ruvido)


def quercia():
    """Quercia rimasta anni al vento di mare: argento, vena in rilievo, spacchi lunghi neri, qualche nodo, zone lisciate dalle mani."""
    y, x = np.mgrid[0:LATO, 0:LATO].astype(np.float32)
    r = np.random.default_rng(21)
    sposta, nodi = 26 * rumore(22, 2.2, 1.0), np.zeros((LATO, LATO), np.float32)
    for _ in range(7):  # la vena gira attorno ai nodi
        cx, cy, R = r.uniform(0, LATO), r.uniform(0, LATO), r.uniform(34, 80)
        dx, dy = (x - cx + LATO / 2) % LATO - LATO / 2, (y - cy + LATO / 2) % LATO - LATO / 2
        d = np.hypot(dx, dy / 1.7) / R
        sposta -= np.sign(dx) * R * 0.95 * np.exp(-(d ** 2) / 5) * np.clip(np.abs(dx) / 5, 0, 1)
        nodi = np.maximum(nodi, np.exp(-(d ** 4)))

    def vena(seme, sx, sy):
        return map_coordinates(rumore(seme, sx, sy), [y, x + sposta], order=1, mode="grid-wrap")

    grossa, media, fine = vena(23, 34, 1.4), vena(24, 130, 4), vena(25, 520, 14)
    spacchi = vena(26, 13, 0.75)
    solco = np.exp(-((spacchi / 0.030) ** 2)) * sfuma(vena(27, 5, 1.2), 0.35, 1.0)
    h = 0.55 * grossa + 0.9 * media + 0.5 * fine - 13 * solco - 3 * nodi * np.abs(np.sin(6 * nodi))
    liscio = sfuma(rumore(28, 3, 2), 0.5, 1.4)
    tono = 0.56 + 0.055 * grossa + 0.050 * media + 0.035 * fine
    tono = tono + liscio * 0.06
    caldo = (sfuma(rumore(29, 4, 1.5), 0.1, 1.5) * 0.7 + 0.5 * nodi)[..., None]
    c = tono[..., None] * (np.array([1.0, 0.965, 0.915]) * (1 - caldo) + np.array([1.05, 0.86, 0.68]) * caldo)
    c = c * (1 - 0.86 * solco[..., None]) * (1 - 0.45 * nodi[..., None])
    n = piega(gaussian_filter(h, 0.8, mode="wrap"), 0.30) * np.dstack([1 - 0.5 * liscio, 1 - 0.5 * liscio, np.ones_like(h)])
    salva("quercia_argento", c, n, 1 - 0.8 * solco, 0.86 - 0.22 * liscio)


def pesce():
    """Merluzzo seccato aperto: carne avorio con le fibre a spina, pelle grigia a chiazze. A sinistra la carne, a destra la pelle."""
    lato = 1024
    v, u = np.mgrid[0:lato, 0:lato].astype(np.float32) / lato
    s = (u * 2) % 1  # attraverso il pesce, 0..1 in ciascuna meta'
    carne, m = u < 0.5, np.abs(s - 0.5) * 2
    f1, f2, f3 = (rumore(k, a, b, lato=lato) for k, a, b in ((31, 8, 8), (32, 90, 90), (33, 40, 5)))
    spina = np.sin((v * 46 + m * 7 + 0.25 * f1) * 2 * np.pi)
    dorso = np.exp(-(m / 0.07) ** 2)
    fibre = 0.5 * spina + 0.45 * f3 + 0.3 * f2
    avorio = np.array([0.80, 0.70, 0.52]) * (0.88 + 0.085 * fibre + 0.05 * f1)[..., None]
    avorio = avorio + (np.array([0.50, 0.30, 0.17]) - avorio) * (0.75 * dorso + 0.55 * sfuma(m, 0.80, 1.0) + 0.25 * sfuma(f1, 0.6, 1.6)).clip(0, 1)[..., None]
    pelle = np.array([0.62, 0.56, 0.45]) * (0.82 + 0.10 * f1 + 0.07 * f2)[..., None]
    pelle = pelle * (1 - 0.40 * sfuma(rumore(34, 26, 26, lato=lato), 0.4, 1.2) * (1 - m))[..., None] + np.array([0.20, 0.19, 0.16]) * sfuma(m, 0.6, 1)[..., None]
    c = np.where(carne[..., None], avorio, pelle)
    h = np.where(carne, 1.6 * fibre - 5 * dorso, 0.8 * f2 + 0.6 * f3 + 3 * np.exp(-((m - 0.35) / 0.03) ** 2))
    salva("stoccafisso", c, piega(gaussian_filter(h, 0.7), 0.35), np.clip(1 - 0.4 * dorso, 0, 1), np.where(carne, 0.62, 0.50) + 0.05 * f1)


if __name__ == "__main__":
    for fai in (pietra, terra, quercia, pesce):
        if not sys.argv[3:] or fai.__name__ in sys.argv[3:]:
            fai()
