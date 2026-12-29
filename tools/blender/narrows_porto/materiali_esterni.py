"""Superfici degli esterni del porto: lastre del selciato, giunte, assi del pontile, ardesie dei tetti e corda.

    python3 -I materiali_esterni.py CARTELLA_SCANSIONI CARTELLA_USCITA [lastra|giunta|assito|ardesia|corda]

Scansioni CC0 di Poly Haven, scaricate da polyhaven.com (NOME_diff.jpg, NOME_nor_gl.jpg, NOME_rough.jpg,
NOME_ao.jpg): rock_face_03 e wood_planks_grey a 4K, gravelly_sand (diff e nor_gl) a 2K, patterned_slate_tiles a 4K (NOME_Diffuse, NOME_nor_gl, NOME_Rough);
da ambientcg.com Rope001 (Rope001_Color.jpg, Rope001_NormalGL.jpg).
Toni presi dalla tavola dei materiali del porto e dalle foto vere di confronto. Zero crediti.
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

sys.path.insert(0, str(Path(__file__).resolve().parent))
import materiali_veri as veri  # noqa: E402
from materiali_veri import LATO, lum, normali, orm, pari, rumore, salva, sfuma, unisci_normali  # noqa: E402


def foto(nome, lato=LATO):
    f = Image.open(f"{veri.DA}/{nome}.jpg").convert("RGB")
    return np.asarray(f if f.width == lato else f.resize((lato, lato), Image.LANCZOS))


def mischia(c, colore, quanto):
    q = quanto[..., None]
    return c * (1 - q) + np.asarray(colore, np.float32) * q


def lastra():
    """Lastre a spacco grigio caldo come nella tavola 6: rilievo morbido, poche vene, senza una direzione che comanda. Ripetizione = 2 m."""
    base = foto("rock_face_03_diff").astype(np.float32) / 255
    g = lum(base)
    # il dettaglio della roccia, staccato dal suo colore di terra: chiaroscuro fine più vene larghe
    fine = g - gaussian_filter(g, 24, mode="wrap")
    largo = gaussian_filter(g, 24, mode="wrap")
    largo -= largo.mean()
    # la roccia ha le vene tutte in diagonale: a chiazze si gira di un quarto, e le vene scure si smorzano
    giro = sfuma(rumore(48, 5, 1.6), 0.38, 0.62)
    fine = fine * (1 - giro) + np.roll(np.rot90(fine), (LATO // 3, LATO // 5), (0, 1)) * giro
    fine = np.where(fine < 0, fine * 0.4, fine * 0.75)
    fine = fine * 0.7 + gaussian_filter(fine, 3, mode="wrap") * 0.3
    tono = 1 + fine * 0.9 + largo * 0.4
    caldo = sfuma(pari(rumore(41, 4, 2.2)) * 0.65 + pari(rumore(42, 22, 1.6)) * 0.35, 0.48, 0.80)
    freddo_c, caldo_c = np.array([0.470, 0.462, 0.450]), np.array([0.515, 0.480, 0.425])
    c = (freddo_c * (1 - caldo[..., None]) + caldo_c * caldo[..., None]).astype(np.float32) * tono[..., None]
    # grana dei minerali: puntini chiari e scuri di 2-3 mm
    grana = gaussian_filter(np.random.default_rng(43).standard_normal((LATO, LATO), np.float32), 0.9, mode="wrap")
    grana /= grana.std()
    c *= 1 + np.clip(grana, -2.5, 2.5)[..., None] * 0.045
    c = mischia(c, (0.72, 0.71, 0.66), sfuma(grana, 2.1, 2.8) * 0.55)
    c = mischia(c, (0.20, 0.19, 0.18), sfuma(-grana, 2.2, 3.0) * 0.55)
    # macchie di bagnato vecchio, licheni chiari a croste piccole
    macchia = sfuma(pari(rumore(44, 9, 1.8)), 0.70, 0.92)
    c *= 1 - 0.16 * macchia[..., None]
    crosta = sfuma(pari(0.55 * pari(rumore(45, 13)) + 0.45 * pari(rumore(46, 150, 1.3))), 0.90, 0.93)
    bordo = sfuma(rumore(47, 500, 1.0), 0.35, 0.65)
    c = mischia(c, (0.67, 0.68, 0.60), crosta * (0.35 + 0.4 * bordo))
    ao = lum(foto("rock_face_03_ao")) / 255
    c *= (0.75 + 0.25 * ao)[..., None]
    c = mischia(c, (0.40, 0.34, 0.25), sfuma(-fine, 0.04, 0.10) * 0.22)  # terra nelle crepe
    salva("lastra_colore", c)
    alto = gaussian_filter(fine * 30 + np.clip(grana, -2, 2) * 0.35 + crosta * 1.2, 0.8, mode="wrap")
    gx, gy = normali(alto, 0.5)
    salva("lastra_normali", unisci_normali(gx, gy, foto("rock_face_03_nor_gl"), 0.35), qualita=94)
    ruvido = 0.55 + 0.45 * lum(foto("rock_face_03_rough")) / 255
    salva("lastra_orm", orm(ao, np.clip(ruvido + 0.08 * crosta - 0.05 * sfuma(grana, 2.1, 2.8), 0, 1)), 2048)


def giunta():
    """Sabbia grossa e pietrisco che riempiono le fughe. Ripetizione = 0,8 m."""
    c = foto("gravelly_sand_diff", 1024).astype(np.float32) / 255
    g = lum(c)[..., None]
    c = (g + (c - g) * 0.2) / g.mean() * 0.44
    c *= np.array([1.05, 1.0, 0.89], np.float32)  # sabbia, come nella tavola 6
    sporco = sfuma(pari(rumore(61, 7, 1.5, 1024)), 0.55, 0.85)  # terra bagnata che resta a chiazze
    c = mischia(c, (0.26, 0.22, 0.16), sporco * 0.35)
    salva("giunta_colore", c)
    salva("giunta_normali", np.asarray(foto("gravelly_sand_nor_gl", 1024), np.float32) / 255, qualita=94)


def _solo_assi(nome, assi=5, margine=0.022):
    """Ritaglia il dentro di ogni asse della scansione e li accosta: vena continua, senza i giunti veri."""
    f = foto(nome).astype(np.float32)
    passo = LATO / assi
    pezzi = [f[:, int(i * passo + margine * LATO):int((i + 1) * passo - margine * LATO)] for i in range(assi)]
    largo = pezzi[0].shape[1]
    sfumo = 48
    uscita = np.zeros((LATO, (largo - sfumo) * assi, 3), np.float32)
    rampa = np.linspace(0, 1, sfumo, dtype=np.float32)[None, :, None]
    for i, p in enumerate(pezzi):
        da = i * (largo - sfumo)
        pos = np.arange(da, da + largo) % uscita.shape[1]
        peso = np.ones((1, largo, 1), np.float32)
        peso[:, :sfumo], peso[:, -sfumo:] = rampa, rampa[:, ::-1]
        uscita[:, pos] += p * peso
    uscita = np.asarray(Image.fromarray(np.clip(uscita + 0.5, 0, 255).astype(np.uint8)).resize((LATO, LATO), Image.LANCZOS))
    # i chiodi della scansione stanno tutti a una quota: quella fascia si copia da mezza ripetizione più in là
    scambio = np.roll(uscita, LATO // 2, 0)
    y = np.arange(LATO, dtype=np.float32) / LATO
    chiodi = np.zeros(LATO, np.float32)
    for quota in _quote_chiodi(uscita):
        lontano = np.minimum(np.abs(y - quota), 1 - np.abs(y - quota))
        chiodi = np.maximum(chiodi, 1 - sfuma(lontano, 0.018, 0.035))
    k = chiodi[:, None, None]
    return uscita * (1 - k) + scambio * k


def _quote_chiodi(a):
    """Le righe con più punti neri: lì stanno le teste dei chiodi."""
    buio = (lum(a) < np.percentile(lum(a), 0.6)).mean(1)
    buio = gaussian_filter(buio, 12, mode="wrap")
    soglia = buio.mean() * 3
    quote, resto = [], buio.copy()
    while len(quote) < 3 and resto.max() > soglia:
        i = int(resto.argmax())
        quote.append(i / LATO)
        resto[np.arange(i - 260, i + 260) % LATO] = 0
    return quote


def assito():
    """Tavole di quercia ingrigite da sale e sole, con spacchi lungo la vena. Ripetizione = 1,6 m."""
    c = _solo_assi("wood_planks_grey_diff") / 255
    g = lum(c)
    medio = gaussian_filter(g, (160, 20), mode="wrap")
    vena = g - medio
    tono = 1 + vena * 2.6 + (medio - medio.mean()) * 0.8
    # l'argento segue la vena: macchie lunghe e sfumate, non chiazze tonde
    chiazze = gaussian_filter(np.random.default_rng(51).standard_normal((LATO, LATO), np.float32), (260, 45), mode="wrap")
    argento = (0.35 + 0.65 * sfuma(chiazze / chiazze.std(), -1.2, 1.4))[..., None]
    c = (np.array([0.43, 0.385, 0.33]) * (1 - argento) + np.array([0.55, 0.535, 0.505]) * argento).astype(np.float32) * tono[..., None]
    # macchie scure d'acqua e di pesce, allungate lungo la vena
    seme = np.random.default_rng(52).standard_normal((LATO, LATO), np.float32)
    lunga = gaussian_filter(seme, (70, 9), mode="wrap")
    lunga /= lunga.std()
    c *= 1 - 0.30 * sfuma(lunga, 1.2, 2.6)[..., None]
    # spacchi: righe sottili lungo la vena, solo qua e là
    filo = gaussian_filter(np.random.default_rng(53).standard_normal((LATO, LATO), np.float32), (90, 1.3), mode="wrap")
    filo /= filo.std()
    dove = sfuma(pari(rumore(54, 30, 1.5)), 0.62, 0.8)
    spacco = sfuma(filo, 1.7, 2.6) * dove
    c = mischia(c, (0.10, 0.085, 0.07), spacco * 0.85)
    salva("assito_colore", c)
    pelo = gaussian_filter(np.random.default_rng(55).standard_normal((LATO, LATO), np.float32), (10, 1.0), mode="wrap")
    pelo /= pelo.std()
    alto = gaussian_filter(vena * 45 - spacco * 7 + pelo * 0.45, 0.7, mode="wrap")
    gx, gy = normali(alto, 0.55)
    piatte = np.zeros((LATO, LATO, 3), np.uint8)
    piatte[:] = (128, 128, 255)
    salva("assito_normali", unisci_normali(gx, gy, piatte, 1.0), qualita=94)
    ruvido = np.clip(0.78 - vena * 0.6 + 0.12 * argento[..., 0] - 0.1 * sfuma(lunga, 1.2, 2.6), 0, 1)
    salva("assito_orm", orm(1 - 0.6 * spacco, ruvido), 2048)


def _mosaico(nome, mappe, lato=LATO, pezzo=384, semi=51):
    """Pezzi presi solo dentro le lastre di una scansione (mai sulle fughe), accostati sfumando: resta lo spacco, spariscono i giunti."""
    foto_ = {m: np.asarray(foto(f"{nome}_{m}"), np.float32) / 255 for m in mappe}
    g = lum(foto_["Diffuse"])
    dentro = gaussian_filter((np.abs(g - np.median(g)) < 0.07).astype(np.float32), 6)
    caso = np.random.default_rng(semi)
    buoni = []
    while len(buoni) < 60:
        y, x = caso.integers(0, lato - pezzo, 2)
        if (dentro[y:y + pezzo:8, x:x + pezzo:8] > 0.9).mean() > 0.97:
            buoni.append((y, x))
    r = np.clip(np.minimum(np.arange(pezzo) + 1, pezzo - np.arange(pezzo)) / (pezzo * 0.35), 0, 1).astype(np.float32)
    peso = np.outer(r, r)[..., None]
    medie = {m: foto_[m][dentro > 0.9].mean(0) for m in mappe}
    somma = {m: np.zeros((lato, lato, 3), np.float32) for m in mappe}
    quadro = np.zeros((lato, lato, 1), np.float32)
    passo = pezzo // 2
    for y in range(0, lato, passo):
        for x in range(0, lato, passo):
            by, bx = buoni[caso.integers(len(buoni))]
            dy, dx = caso.integers(-passo // 4, passo // 4 + 1, 2)
            dove = np.ix_(np.arange(y + dy, y + dy + pezzo) % lato, np.arange(x + dx, x + dx + pezzo) % lato)
            for m in mappe:
                t = foto_[m][by:by + pezzo, bx:bx + pezzo]
                somma[m][dove] += (t - t.mean((0, 1)) + medie[m]) * peso
            quadro[dove] += peso
    return {m: somma[m] / quadro for m in mappe}


def ardesia():
    """Ardesia grigio azzurra a spacco come nella tavola 6: liscia, poco lichene, muschio scuro a chiazze. Ripetizione = 2 m."""
    s = _mosaico("patterned_slate_tiles", ("Diffuse", "nor_gl", "Rough"))
    g = lum(s["Diffuse"])
    fine = g - gaussian_filter(g, 40, mode="wrap")
    fine /= fine.std() * 5  # circa -0,5..0,5
    freddo = sfuma(pari(rumore(52, 7)), 0.25, 0.75)[..., None]
    c = np.array([0.270, 0.290, 0.312], np.float32) * (1 - freddo) + np.array([0.222, 0.262, 0.312], np.float32) * freddo
    c = c * (1 + np.clip(fine, -0.6, 0.6)[..., None] * 0.55)
    strati = pari(rumore(53, 14, 1.7))
    scalini = np.floor(strati * 7) / 7 + sfuma((strati * 7) % 1, 0.0, 0.2) / 7  # lo spacco: pochi gradini larghi
    c *= 1 + (scalini - 0.5)[..., None] * 0.16
    chiaro = sfuma(pari(0.55 * pari(rumore(54, 15)) + 0.45 * pari(rumore(55, 200, 1.3))), 0.93, 0.955)
    ocra = sfuma(pari(0.6 * pari(rumore(56, 11, 1.6)) + 0.4 * pari(rumore(57, 170, 1.3))), 0.962, 0.978)
    muschio = sfuma(pari(0.7 * pari(rumore(58, 5, 1.7)) + 0.3 * pari(rumore(59, 120, 1.3))), 0.86, 0.95)
    for m, colore, quanto in ((chiaro, (0.40, 0.43, 0.41), 0.55), (ocra, (0.46, 0.39, 0.20), 0.6), (muschio, (0.13, 0.17, 0.09), 0.6)):
        c = mischia(c, colore, m * quanto)
    salva("ardesia_colore", c)
    gx, gy = normali(gaussian_filter(scalini * 14 + chiaro * 2 + ocra * 2 + muschio * 4, 1.2, mode="wrap"), 0.30)
    salva("ardesia_normali", unisci_normali(gx, gy, np.clip(gaussian_filter(s["nor_gl"], (2, 2, 0), mode="wrap") * 255, 0, 255).astype(np.uint8), 0.22), qualita=94)
    ruvido = 0.50 + 0.5 * (lum(s["Rough"]) - lum(s["Rough"]).mean()) + 0.3 * np.maximum(muschio, np.maximum(ocra, chiaro))
    salva("ardesia_orm", orm(np.ones_like(g), np.clip(ruvido, 0, 1)), 2048)


def corda():
    """Canapa ritorta per cime e reti, dalla scansione Rope001 (ambientCG, CC0): trefoli, fibre e solchi. Il colore sta nei vertici. Una ripetizione = 12 cm."""
    def intera(nome):  # la scansione è 2:1 e si ripete solo intera: si stringe in un quadrato
        return np.asarray(Image.open(f"{veri.DA}/{nome}.jpg").convert("RGB").resize((1024, 1024), Image.LANCZOS), np.float32) / 255

    c = intera("Rope001_Color")
    g = lum(c)[..., None]
    c = (g + (c - g) * 0.35) * (0.66 / g.mean())
    pelo = rumore(31, 90, 1.0, 1024) - 0.5
    salva("corda_colore", c * (1 + pelo * 0.18)[..., None])
    n = intera("Rope001_NormalGL") * 2 - 1
    z = np.maximum(n[..., 2], 0.2)
    gx, gy = n[..., 0] / z * 1.5, n[..., 1] / z  # stretta di metà in larghezza: le pendenze di lato crescono
    lungo = np.sqrt(gx * gx + gy * gy + 1)
    salva("corda_normali", np.stack([gx / lungo, gy / lungo, 1 / lungo], -1) * 0.5 + 0.5, qualita=94)


if __name__ == "__main__":
    veri.DA, veri.A = sys.argv[1], sys.argv[2]
    for fai in [globals()[n] for n in sys.argv[3:]] or [lastra, giunta, assito, ardesia, corda]:
        fai()
