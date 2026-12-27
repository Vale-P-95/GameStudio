"""Rumore 3D morbido e ripetibile per le fiamme a volume (assets/art/shaders/hearth_flame.gdshader).
Quattro campi indipendenti nei canali RGBA, 32 strati di 32x32 px messi in griglia 8x4: Godot li legge come Texture3D.
Uso: python tools/vfx/make_fire_noise.py <uscita.png>"""
import sys

import numpy as np
from PIL import Image

SIZE, GRID = 32, (8, 4)


def field(rng: np.random.Generator, waves: float) -> np.ndarray:
    """Rumore senza cuciture: solo onde lunghe attorno a `waves` periodi per lato, valori 0..1 distribuiti in modo uniforme."""
    f = np.fft.fftfreq(SIZE)*SIZE
    k = np.sqrt(f[:, None, None]**2+f[None, :, None]**2+f[None, None, :]**2)
    band = np.exp(-((k-waves)/(waves*.45))**2)*(k > 0)
    raw = np.fft.ifftn(np.fft.fftn(rng.standard_normal((SIZE,)*3))*band).real
    raw = (raw-raw.mean())/raw.std()
    return np.clip(.5+raw*.25, 0, 1)


def main() -> None:
    rng = np.random.default_rng(27)
    cube = np.stack([field(rng, w) for w in (2., 2., 4., 4.)], -1)
    rows = [np.concatenate([cube[y*GRID[0]+x] for x in range(GRID[0])], 1) for y in range(GRID[1])]
    Image.fromarray((np.concatenate(rows, 0)*255+.5).astype(np.uint8), "RGBA").save(sys.argv[1])


if __name__ == "__main__":
    main()
