"""Ḫumbaba: riporta le tinte della base verso il riferimento (rossi meno accesi, pelle bruna, capelli leggibili).

Uso: python humbaba_tinte.py humbaba.glb T_Humbaba_BC.png uscita.png
Lavora solo sul colore della texture, con passaggi morbidi: nessuna proiezione, nessuna ridipintura. Toglie anche lo
stacco che `humbaba_striature.py` lasciava attorno al volto, dove il corpo era stato schiarito e il volto no.
"""
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), *[".."] * 5, "tools", "creature_pipeline")); from texel import Texel


def ramp(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def main():
    img = cv2.imread(sys.argv[2], cv2.IMREAD_COLOR)
    t = Texel(sys.argv[1], img.shape[0])
    P, c = t.P, img[t.yy, t.xx].astype(np.float32)
    # stacco: dentro il riquadro del volto la schiarita del corpo si spegne in 35 cm invece che di colpo
    inside = np.minimum(np.minimum(P[:, 1] - 3.35, P[:, 2] - 0.35), 0.55 - np.abs(P[:, 0]))
    w = ((inside > 0) * (1 - ramp(inside, 0, 0.35)))[:, None]
    c = c * (1 - w) + 255 * (c / 255) ** .86 * w
    out = np.empty_like(c)
    for i in range(0, len(c), 2_000_000):
        lab = cv2.cvtColor(c[i:i + 2_000_000][None] / 255, cv2.COLOR_BGR2LAB)[0]
        L, a, b = lab[:, 0], lab[:, 1], lab[:, 2]
        chroma, hue = np.hypot(a, b), np.degrees(np.arctan2(b, a))
        green = ramp(hue, 84, 102) * ramp(chroma, 8, 16)
        red = (1 - ramp(hue, 36, 60)) * ramp(chroma, 16, 34)
        # pelle: croma verso il bruno del riferimento; i rossi restano, da livido e non da vernice
        k = (0.88 - 0.30 * red) * (1 - green) + 0.90 * green
        dark = (1 - ramp(L, 12, 32)) * (1 - 0.5 * green)  # capelli e barba: un poco più chiari, solchi compresi
        L2 = L + 2.5 * red + dark * (0.30 * L + 0.5)
        lab2 = np.stack([L2, a * k - 1.5 * green, b * k + 0.10 * np.maximum(a, 0) * red], -1).astype(np.float32)
        out[i:i + 2_000_000] = cv2.cvtColor(lab2[None], cv2.COLOR_LAB2BGR)[0] * 255
    full = img.astype(np.float32)
    full[t.yy, t.xx] = out
    cv2.imwrite(sys.argv[3], t.riempi(full).clip(0, 255).astype(np.uint8))


if __name__ == "__main__":
    main()
