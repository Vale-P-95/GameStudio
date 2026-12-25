# PROTOTYPE - NOT FOR PRODUCTION
"""Writes blue_noise.png (64x64, void-and-cluster, seed fixed). Run: python3 -I blue_noise.py OUT"""

import sys

import numpy as np
from PIL import Image

N = 64
rng = np.random.default_rng(7)
d = np.minimum(np.arange(N), N - np.arange(N))
kernel = np.exp(-(d[:, None] ** 2 + d[None, :] ** 2) / (2 * 1.9**2))


def splat(y, x):
    return np.roll(np.roll(kernel, y, 0), x, 1)


ones = np.zeros(N * N, bool)
ones[rng.choice(N * N, N * N // 10, replace=False)] = True
field = sum(splat(*divmod(i, N)) for i in np.flatnonzero(ones))


def move(i, on):
    global field
    ones[i] = on
    field = field + splat(*divmod(i, N)) * (1 if on else -1)


while True:
    tight = int(np.argmax(np.where(ones, field.ravel(), -1e9)))
    move(tight, False)
    void = int(np.argmin(np.where(ones, 1e9, field.ravel())))
    move(void, True)
    if void == tight:
        break
rank = np.zeros(N * N, int)
start, start_field, count = ones.copy(), field.copy(), int(ones.sum())
for r in range(count - 1, -1, -1):
    i = int(np.argmax(np.where(ones, field.ravel(), -1e9)))
    move(i, False)
    rank[i] = r
ones, field = start, start_field
for r in range(count, N * N):
    i = int(np.argmin(np.where(ones, 1e9, field.ravel())))
    move(i, True)
    rank[i] = r
Image.fromarray((rank.reshape(N, N) * 256 // (N * N)).astype(np.uint8), "L").save(sys.argv[1])
