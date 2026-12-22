"""Rilievo del villaggio: parte dal rilievo pulito di Material Maker e ridà grana a pietra e intonaco, che li' sono quasi piatti.
Pietra: ondulazione larga, scheggiature a faccette, fori e grana fine. Intonaco: passate di frattazzo, granelli e buchi.
Uso: python tools/blender/village_kit/relief.py <hp_house_kit_relief.png> <uscita.png>"""
import sys

import numpy as np
from PIL import Image

W = np.random.default_rng(41)
N = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(np.float32)/127.5-1
S = N.shape[0]


def band(h, w, lo, hi, stretch=1.):
    """Rumore con lunghezze d'onda fra lo e hi pixel, deviazione 1; ripetibile ai bordi."""
    fy, fx = np.fft.fftfreq(h)[:, None], np.fft.rfftfreq(w)[None]
    f = np.hypot(fy, fx*stretch)
    m = (f > 1/hi) & (f < 1/lo)
    q = np.fft.irfft2(np.fft.rfft2(W.standard_normal((h, w)))*m/np.maximum(f, 1e-4), (h, w))
    return q/q.std()


def add(y0, y1, x0, x1, height):
    """Somma le pendenze di height (in pixel) a quelle gia' presenti."""
    p = N[y0:y1, x0:x1]
    sx, sy = np.gradient(height, axis=1), np.gradient(height, axis=0)
    z = np.maximum(p[..., 2], .2)
    a, b = p[..., 0]/z-sx, p[..., 1]/z+sy                                                         # verde verso l'alto (OpenGL)
    k = 1/np.sqrt(a*a+b*b+1)
    p[..., 0], p[..., 1], p[..., 2] = a*k, b*k, k


def stone(h, w):
    facets = np.abs(band(h, w, 40, 160)); chips = np.minimum(0, band(h, w, 14, 46)+1.1)
    pits = np.minimum(0, band(h, w, 4, 12)+1.5)
    return 3.2*facets+2.6*chips+1.5*pits+.22*band(h, w, 2.5, 6)


def coat(h, w):
    trowel = band(h, w, 24, 120, 2.2); lumps = np.maximum(0, band(h, w, 5, 14)-1.1); holes = np.minimum(0, band(h, w, 4, 11)+1.7)
    return 1.3*trowel+.8*lumps+1.3*holes+.10*band(h, w, 2.5, 5)


q = S//8
add(2*q, 4*q, 0, S, stone(2*q, S))
add(4*q, 6*q, 0, S//2, coat(2*q, S//2))
Image.fromarray(np.clip((N+1)*127.5+.5, 0, 255).astype(np.uint8)).save(sys.argv[2])
