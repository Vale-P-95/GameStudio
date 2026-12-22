"""Cancella le righe orizzontali sottili (puntini chiari o scuri) che le basi image-to-3D lasciano a certe altezze, nel colore e nelle normali.

Misura quanto cambia ogni fascia di altezza rispetto alle vicine: dove c'è un picco, i texel della riga prendono la media dei texel accanto,
sopra e sotto. Lavora su poco più di due texel, quindi il disegno e il volto restano quelli.

Uso: python righe.py modello.glb BC.png N.png [soglia=1.45]      (riscrive le due immagini)
"""
import sys

import cv2
import numpy as np

from texel import Texel

FASCE = 4000


def quote(t, im, k, soglia):
    grigio = im.mean(2)
    v = np.abs(grigio - cv2.GaussianBlur(grigio, (0, 0), 5))[t.yy, t.xx]
    n = np.bincount(k, minlength=FASCE + 1)
    m = np.bincount(k, v, minlength=FASCE + 1) / np.maximum(n, 1)
    vicine = np.array([np.median(m[max(0, i - 20) : i + 21]) for i in range(FASCE + 1)])
    picco = (m / (vicine + 0.5) > soglia) & (n > 300)
    picco[:80] = picco[-40:] = False                                   # suole e cima: lì le fasce sono piccole e i picchi veri
    return picco


if __name__ == "__main__":
    soglia = float(sys.argv[4]) if len(sys.argv) > 4 else 1.45
    mappe = [cv2.imread(f).astype(np.float32) for f in sys.argv[2:4]]
    t = Texel(sys.argv[1], mappe[0].shape[0])
    b = t.mesh.bounds
    k = (((t.P[:, 1] - b[0, 1]) / (b[1, 1] - b[0, 1])).clip(0, 1) * FASCE).astype(int)
    picco = quote(t, mappe[0], k, soglia) | quote(t, mappe[1], k, soglia)
    largo = np.convolve(picco, np.ones(5), "same") > 0                 # la riga è un po' più spessa del suo picco
    riga = np.zeros(mappe[0].shape[:2], np.float32)
    riga[t.yy, t.xx] = largo[k]
    buono = np.zeros_like(riga)
    buono[t.yy, t.xx] = ~largo[k]
    peso = cv2.GaussianBlur(buono, (0, 0), 3)
    dolce = (cv2.GaussianBlur(riga, (0, 0), 0.8) * (peso > 1e-3))[..., None]
    for f, im in zip(sys.argv[2:4], mappe):
        media = cv2.GaussianBlur(im * buono[..., None], (0, 0), 3) / np.maximum(peso, 1e-3)[..., None]
        cv2.imwrite(f, (im * (1 - dolce) + media * dolce).clip(0, 255).astype(np.uint8))
    print("RESULT righe alle altezze", sorted({round(float(i) / FASCE, 3) for i in np.flatnonzero(picco)}))
