"""I materiali di corderia e vedetta: scisto rugginoso, arenaria mangiata dal sale, legno di barca smaltato, tela dei sacchi, corno di bue.

    python3 -I materiali_corderia.py SCANSIONI USCITA [quali]

SCANSIONI: tiger_rock, rock_2, wood_peeling_paint_weathered e rough_linen di Poly Haven a 4K (CC0). Il corno nasce da rumori.
Accanto alle pietre grigie, all'ardesia e alla quercia argentata del porto servivano un bruno, un miele e un colore dipinto.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from materiali_orti import leggi, piega, rumore, salva, sfuma  # noqa: E402


def quadra(nome, modo="RGB"):
    """Il lino e' stato fotografato di poco fuori misura: 4105 righe invece di 4096."""
    return np.asarray(Image.open(Path(sys.argv[1]) / f"{nome}_4k.jpg").convert(modo).resize((4096, 4096), Image.LANCZOS), np.float32) / 255


def grigia(c, quanto):
    """Toglie un po' di colore: `quanto` da 0 (com'e') a 1 (grigio)."""
    return c + (c.mean(2, keepdims=True) - c) * quanto


def scisto():
    """Scisto della punta: bruno, con la ruggine del suo ferro a macchie e il sale che lo sbianca."""
    c = grigia(leggi("tiger_rock_diff"), 0.50)
    c = np.clip(c / c.mean((0, 1)) * (0.445, 0.395, 0.345), 0, 1)
    ferro = sfuma(rumore(41, 3, 9), 0.5, 1.7)[..., None]  # le colature seguono gli strati
    c = c * (1 - ferro * (0.02, 0.20, 0.38))
    sale = (sfuma(rumore(42, 5, 5), 0.6, 1.8) * sfuma(rumore(43, 60, 60), -0.3, 0.9))[..., None]
    c = c + (np.array([0.66, 0.63, 0.57]) - c) * 0.45 * sale
    n = (leggi("tiger_rock_nor_gl") * 2 - 1) * (1.4, 1.4, 1)
    salva("scisto", c, n, leggi("tiger_rock_ao", "L"), np.clip(leggi("tiger_rock_rough", "L") * 0.4 + 0.55, 0, 1))


def arenaria():
    """Arenaria color miele: tenera, il vento salato l'ha bucata; nera di alghe secche nei buchi."""
    c = grigia(leggi("rock_2_diff"), 0.22)
    c = np.clip(c / c.mean((0, 1)) * (0.62, 0.515, 0.40), 0, 1)
    ocra = sfuma(rumore(51, 4, 4), 0.3, 1.6)[..., None]
    c = c * (1 + ocra * (0.05, -0.05, -0.17))
    n = (leggi("rock_2_nor_gl") * 2 - 1) * (1.25, 1.25, 1)
    salva("arenaria", c, n, leggi("rock_2_ao", "L"), np.clip(leggi("rock_2_rough", "L") * 0.3 + 0.62, 0, 1))


def legno_barca():
    """Legni di barca al secondo uso: la vernice verde mare si scaglia e sotto il legno e' gia' grigio. La vena corre in verticale."""
    c = np.rot90(leggi("wood_peeling_paint_weathered_diff"))
    n = np.rot90(leggi("wood_peeling_paint_weathered_nor_gl") * 2 - 1)
    n = np.dstack([-n[..., 1], n[..., 0], n[..., 2]])  # girata l'immagine, girano anche le direzioni
    nudo = sfuma(c[..., 0] - c[..., 2], -0.02, 0.12)
    legno = grigia(c, 0.62) * (1.12, 1.06, 0.98)
    lum = c.mean(2, keepdims=True) / c[nudo < 0.2].mean()
    stinta = sfuma(rumore(61, 5, 2), -1.4, 1.0)[..., None]
    vernice = np.array([0.215, 0.325, 0.305]) * (0.45 + 0.55 * lum) * (1 - stinta) + np.array([0.36, 0.445, 0.405]) * (0.55 + 0.45 * lum) * stinta
    d = nudo[..., None]
    c = vernice * (1 - d) + legno * d
    salva_a(2048, "legno_barca", c, n * (1.3, 1.3, 1), np.rot90(leggi("wood_peeling_paint_weathered_ao", "L")), 0.62 + 0.26 * nudo)


def tela_sacco():
    """Tela da vela ocra passata d'olio e di terra: trama fitta, pieghe schiarite, aloni."""
    lino = grigia(quadra("rough_linen_diff"), 1.0)
    lino = lino / lino.mean()
    a, b, f = rumore(71, 4, 4), rumore(72, 14, 14), rumore(73, 3, 40)
    c = np.array([0.600, 0.485, 0.325]) * (1 + (lino - 1) * 1.8) * (1 + 0.07 * a + 0.045 * b + 0.03 * f)[..., None]
    alone = np.exp(-((a - 0.9) / 0.10) ** 2)[..., None]  # l'acqua asciugando lascia l'orlo
    c = c * (1 - 0.13 * alone) * (1 - 0.20 * sfuma(b + 0.5 * a, 1.3, 2.6))[..., None]
    n = (quadra("rough_linen_nor_gl") * 2 - 1) * (1.7, 1.7, 1)
    salva_a(2048, "tela_sacco", c, n, np.ones(a.shape, np.float32), 0.90 - 0.10 * sfuma(a, 0.2, 1.4))


def corno_bue():
    """Corno di bue: avorio alla bocca, bruno verso la punta, striato per il lungo. u gira attorno, v va dalla bocca alla punta."""
    lato = 1024
    v = np.linspace(0, 1, lato, dtype=np.float32)[:, None]
    strie, nubi = rumore(81, 60, 2, lato=lato), rumore(82, 4, 2, lato=lato)
    t = sfuma(v + 0.10 * nubi, 0.25, 0.95)[..., None]
    c = np.array([0.74, 0.63, 0.45]) * (1 - t) + np.array([0.16, 0.11, 0.075]) * t
    c = c * (1 + 0.10 * strie + 0.08 * nubi)[..., None]
    anelli = np.sin(v * 95 + nubi * 1.5) * (1 - sfuma(v, 0.2, 0.6))  # vicino alla bocca cresceva a cerchi
    salva("corno_bue", c, piega(1.2 * strie + 1.6 * anelli, 0.22), np.ones((lato, lato), np.float32), 0.34 + 0.09 * np.clip(strie, -1, 2))


def salva_a(lato, nome, colore, normali, occlusione, ruvido):
    def stringi(x):
        k = x.shape[0] // lato
        x = np.asarray(x, np.float32)
        return x.reshape(lato, k, lato, k, *x.shape[2:]).mean((1, 3))
    salva(nome, stringi(colore), stringi(normali), stringi(occlusione), stringi(ruvido))


if __name__ == "__main__":
    for fai in (scisto, arenaria, legno_barca, tela_sacco, corno_bue):
        if not sys.argv[3:] or fai.__name__ in sys.argv[3:]:
            fai()
