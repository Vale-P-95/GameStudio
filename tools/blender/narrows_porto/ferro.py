"""Il ferro battuto del porto: martellate larghe, ruggine nelle conche e lungo i graffi. Tre mappe che si ripetono.

    python ferro.py [CARTELLA]

Sta su cerchioni, staffe, chiodi e manovella; il colore di ogni pezzo (vertici) moltiplica quello della mappa.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

N = 1024
CARTELLA = Path(__file__).parents[3] / "assets/art/environments/narrows_porto"


def nuvola(caso, largo, stira=(1, 1)):
    """Rumore morbido che si ripete ai bordi, fra 0 e 1: macchie larghe `largo` punti."""
    fx, fy = np.meshgrid(np.fft.rfftfreq(N) * stira[0], np.fft.fftfreq(N) * stira[1])
    f = np.fft.rfft2(caso.standard_normal((N, N))) * np.exp(-((fx**2 + fy**2) * (largo * 2.2) ** 2))
    n = np.fft.irfft2(f, (N, N))
    return np.clip(n / n.std() * 0.2 + 0.5, 0, 1)


def costruisci(cartella):
    caso = np.random.default_rng(7)
    colpi = nuvola(caso, 42)
    macchie = 0.55 * nuvola(caso, 70) + 0.30 * nuvola(caso, 16) + 0.15 * nuvola(caso, 4)
    grana, fine = nuvola(caso, 2.2), nuvola(caso, 1.0)
    ruggine = np.clip((macchie + (0.5 - colpi) * 0.35 - 0.50) / 0.10, 0, 1)
    ruggine *= 0.55 + 0.45 * grana
    alto = colpi * 9.0 + grana * 0.9 + ruggine * (fine * 2.6 + 0.8)
    dx, dy = np.roll(alto, -1, 1) - np.roll(alto, 1, 1), np.roll(alto, -1, 0) - np.roll(alto, 1, 0)
    n = np.stack([-dx * 0.55, dy * 0.55, np.ones((N, N))], 2)
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    r = ruggine[..., None]
    nudo = np.array([1.0, 0.99, 0.98]) * (0.80 + 0.30 * grana[..., None])
    rosso = np.array([1.0, 0.63, 0.40]) * (0.62 + 0.55 * nuvola(caso, 6)[..., None])
    colore = np.clip(nudo * (1 - r) + rosso * r, 0, 1)
    orm = np.stack([np.clip(0.78 + 0.3 * colpi, 0, 1), np.clip(0.42 + 0.16 * grana + 0.40 * ruggine, 0, 1), 0.45 * (1 - 0.92 * ruggine)], 2)
    for nome, m in (("colore", colore), ("normali", n * 0.5 + 0.5), ("orm", orm)):
        Image.fromarray((m * 255 + 0.5).astype(np.uint8)).save(cartella / f"ferro_{nome}.webp", quality=92, method=4)


if __name__ == "__main__":
    costruisci(Path(sys.argv[1]) if len(sys.argv) > 1 else CARTELLA)
