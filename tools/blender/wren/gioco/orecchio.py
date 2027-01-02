"""Il retro delle orecchie nel foglio del volto era un mosaico di schegge (proiezione di viste che li' non vedono nulla): si stende la pelle che c'e' attorno.

python orecchio.py <volto_colore.png> <uscita.png>"""
import sys
import cv2
import numpy as np

RETRO = (((3569, 382), (124, 109)), ((3573, 1961), (112, 102)))  # centro e raggi, in pixel del foglio da 4096

im = cv2.imread(sys.argv[1]).astype(np.float32)
for (cx, cy), (rx, ry) in RETRO:
    m = 60
    x0, y0 = cx - rx - m, cy - ry - m
    x1, y1 = min(cx + rx + m, im.shape[1]), cy + ry + m
    p = im[y0:y1, x0:x1]
    Y, X = np.mgrid[y0:y1, x0:x1]
    r = np.hypot((X - cx) / rx, (Y - cy) / ry)
    chiaro = p.mean(2)
    buono = ((chiaro > 85) & (chiaro < 150)).astype(np.float32)[..., None]  # ne' fessure nere ne' riflessi
    s = 34
    liscio = cv2.GaussianBlur(p * buono, (0, 0), s) / np.maximum(cv2.GaussianBlur(buono, (0, 0), s), 1e-3)[..., None]
    grana = np.random.default_rng(7).normal(0, 1, p.shape[:2]).astype(np.float32)
    liscio += (cv2.GaussianBlur(grana, (0, 0), 1.2) * 5 + cv2.GaussianBlur(grana, (0, 0), 7) * 25)[..., None]
    k = np.clip((1.08 - r) / 0.16, 0, 1)[..., None]
    k = k * k * (3 - 2 * k)
    im[y0:y1, x0:x1] = p * (1 - k) + liscio * k
cv2.imwrite(sys.argv[2], im.clip(0, 255).round().astype(np.uint8))
