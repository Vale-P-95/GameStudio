"""Anguana: incarnato e capelli verso la tavola. Solo variazioni di tono larghe e sfumate: i tratti restano quelli della base.

Uso: python anguana_tinte.py anguana.glb BC.png uscita.png   (dopo `attaccatura.py`)
Pelle più luminosa e calda, rossore leggero su guance e naso, occhiaie grigie attenuate, capelli castani leggibili.
"""
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), *[".."] * 5, "tools", "creature_pipeline")); from texel import Texel


def ramp(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def bump(p, x, y, rx, ry):
    return np.exp(-((p[:, 0] - x) / rx) ** 2 - ((p[:, 1] - y) / ry) ** 2)


def main():
    img = cv2.imread(sys.argv[2]).astype(np.float32)
    t = Texel(sys.argv[1], img.shape[0])
    I = np.nonzero((t.P[:, 1] > .55) & (np.linalg.norm(t.P[:, [0, 2]], axis=1) < .6))[0]
    p, c = t.P[I], img[t.yy[I], t.xx[I]]
    lab = cv2.cvtColor(c[None] / 255, cv2.COLOR_BGR2LAB)[0]
    L, a, b = lab.T.copy()
    head = ramp(p[:, 1], 1.36, 1.41)
    green = ramp(b - 2.2 * a, 6, 14)
    skin = ramp(L, 42, 56) * ramp(a, 3, 8) * head * (1 - green)
    front = ramp(p[:, 2], np.quantile(p[head > .9, 2], .55), np.quantile(p[head > .9, 2], .75))
    face = skin * front
    bags = sum(bump(p, s * .036, 1.5035, .021, .0065) for s in (-1, 1)) * face
    L += 5.0 * skin + 5.5 * bags
    a += 1.0 * skin + face * (6.0 * sum(bump(p, s * .043, 1.483, .017, .013) for s in (-1, 1)) + 5.0 * bump(p, 0, 1.486, .010, .013))
    b += 2.5 * skin + 2.0 * bags
    # capelli: scuri e poco saturi, fuori da pelle, alghe e veste
    hair = (1 - ramp(L, 34, 46)) * (1 - green) * (1 - skin) * ramp(L, 3, 8)
    brow = front * np.max([ramp(np.hypot((p[:, 0] - s * .032) / .034, (p[:, 1] - y) / h), 1.25, .9)
                           for s in (-1, 1) for y, h in ((1.519, .015), (1.5405, .008))], axis=0)  # occhi e sopracciglia
    hair *= 1 - brow
    L += hair * (.24 * L + 3.0)
    a += hair * 0.8
    b += hair * 2.2
    out = cv2.cvtColor(np.stack([L, a, b], -1).astype(np.float32)[None], cv2.COLOR_LAB2BGR)[0] * 255
    img[t.yy[I], t.xx[I]] = out
    cv2.imwrite(sys.argv[3], t.riempi(img).clip(0, 255).astype(np.uint8))


if __name__ == "__main__":
    main()
