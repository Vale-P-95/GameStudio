# PROTOTYPE - NOT FOR PRODUCTION
"""Tiling thickness maps, 512 px, 8 bit: R handmade paper (long fibres over a cloudy sheet), G linen
(threads never of one thickness, along and across)."""
import sys
import numpy as np
from PIL import Image

SIZE = 512
rng = np.random.default_rng(11)
f = np.fft.fftfreq(SIZE) * SIZE
r = np.hypot(*np.meshgrid(f, f))
cloud = np.fft.ifft2(np.fft.fft2(rng.normal(size=(SIZE, SIZE))) * np.exp(-((r / 9) ** 2)) * (r > 0)).real
cloud /= cloud.std()
paper = np.zeros((SIZE, SIZE))
for _ in range(620):
    p, turn, bend = rng.random(2) * SIZE, rng.random() * np.pi, rng.normal() * 0.006
    weight = rng.uniform(0.3, 1.0)
    for _ in range(int(rng.uniform(60, 260))):
        x, y = p
        i, j = int(x), int(y)
        fx, fy = x - i, y - j
        for dx, dy, w in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)), (0, 1, (1 - fx) * fy), (1, 1, fx * fy)):
            paper[(j + dy) % SIZE, (i + dx) % SIZE] += w * weight
        p = (p + [np.cos(turn), np.sin(turn)]) % SIZE
        turn += bend
paper = np.minimum(paper, 2.0)
both = cloud * 0.35 + (paper - paper.mean()) / paper.std() * 0.65
linen = np.zeros((SIZE, SIZE))
fx, fy = np.meshgrid(f, f)
for thin, long_, share in ((60, 3, 0.65), (150, 6, 0.55), (18, 4, 0.35)):
    for a, b in ((fx, fy), (fy, fx)):
        band = np.exp(-((np.abs(a) / thin) ** 4) - ((b / long_) ** 2)) * (r > 0)
        streak = np.fft.ifft2(np.fft.fft2(rng.normal(size=(SIZE, SIZE))) * band).real
        linen += streak / streak.std() * share
linen /= linen.std()
pair = np.stack([both, linen, np.zeros_like(both)], 2)
Image.fromarray(np.uint8(np.clip(0.5 + pair * 0.16, 0, 1) * 255)).save(sys.argv[1])
