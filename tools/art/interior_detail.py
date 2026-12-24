"""Superfici di dettaglio degli interni: cinque materiali in due immagini a strati (Texture2DArray di Godot).

Uso: python tools/art/interior_detail.py <cartella surfaces> <atlante hp_village_kit_albedo.png> <cartella interiors>
Parte dai materiali condivisi di assets/art/environments/materials/surfaces e li porta a 1024 px per strato.
Strati: 0 vimini, 1 taglio di tronco, 2 ferro battuto, 3 lino, 4 intonaco. I primi due sostituiscono la cella
dell'atlante e ne tengono il colore medio, cosi' le tinte delle stanze restano quelle; gli altri tre sono
variazioni attorno al grigio medio (GREY) che moltiplicano la tinta.
"""
import os
import sys

import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
N = 1024
GREY = 0.40


def lin(a):
    a = a.astype(np.float32) / 255
    return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)


def srgb(a):
    a = np.clip(a, 0, 1)
    return (np.where(a <= 0.0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - 0.055) * 255 + 0.5).astype(np.uint8)


def load(src, name, kind):
    im = Image.open(f"{src}/surface_{name}_{kind}.png").convert("RGB")
    return np.asarray(im.resize((N, N), Image.LANCZOS))


def noise(rng, cells, n=N):
    """Rumore morbido che si ripete ai bordi."""
    g = rng.random((cells, cells)).astype(np.float32)
    g = np.pad(g, 2, mode="wrap")
    k = n // cells
    im = Image.fromarray(g).resize(((cells + 4) * k, (cells + 4) * k), Image.BICUBIC)
    return np.asarray(im)[2 * k : 2 * k + n, 2 * k : 2 * k + n]


def end_grain(mean):
    """Taglio di tronco: anelli irregolari, raggi, spacchi dal midollo, segni di sega e bordo di corteccia."""
    rng = np.random.default_rng(12)
    y, x = np.mgrid[0:N, 0:N].astype(np.float32) / N * 2 - 1
    x, y = x + 0.05, y - 0.03
    ang = np.arctan2(y, x)
    wob = sum(a * np.sin(k * ang + p) for k, a, p in ((2, 0.035, 0.4), (3, 0.03, 2.1), (5, 0.012, 1.0), (9, 0.006, 0.2)))
    r = np.hypot(x, y) * (1 + wob) + (noise(rng, 8) - 0.5) * 0.03 + (noise(rng, 32) - 0.5) * 0.008
    edges = np.cumsum(rng.uniform(0.022, 0.058, 60))
    i = np.clip(np.searchsorted(edges, r), 1, 59)
    t = (r - edges[i - 1]) / (edges[i] - edges[i - 1])
    late = np.clip((t - 0.45) / 0.5, 0, 1) ** 2.2 * np.where(t > 0.97, 0.3, 1)
    late *= rng.uniform(0.55, 1.0, 61)[i]
    v = 1.0 - 0.62 * late
    v *= 1 + 0.10 * (noise(rng, 128) - 0.5) + 0.16 * (noise(rng, 16) - 0.5)
    rays = np.sin(ang * 150 + noise(rng, 16) * 6)
    v *= 1 + 0.035 * np.clip(rays, 0, 1) * np.clip(r * 2, 0, 1)
    heart = np.clip(1 - r / 0.42, 0, 1) ** 0.6
    saw = np.sin((x * 0.35 + y) * 190 + noise(rng, 8) * 5)
    v *= 1 + 0.025 * saw
    crack = np.zeros_like(r)
    for a0, l, w in ((0.7, 0.86, 0.016), (3.2, 0.46, 0.010), (4.75, 0.30, 0.009)):
        a = np.angle(np.exp(1j * (ang - a0 - 0.10 * np.sin(r * 11 + a0) - 0.03 * np.sin(r * 41))))
        width = w * np.clip(1 - r / l, 0, 1) ** 0.6 + 1e-6
        crack = np.maximum(crack, np.clip(1.4 - np.abs(a) * np.maximum(r, 0.05) / width, 0, 1) * (r < l))
    crack = np.maximum(crack, np.clip(1.3 - r / 0.018, 0, 1))
    v *= 1 - 0.72 * crack
    col = np.stack([v * (1 - 0.05 * heart), v * (0.74 - 0.13 * heart), v * (0.46 - 0.16 * heart)], -1)
    col *= mean / col.reshape(-1, 3).mean(0)
    height = 1 - 0.25 * late - 0.9 * crack + 0.05 * saw
    gx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * 2.2
    gy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * 2.2
    n = np.stack([-gx, gy, np.ones_like(gx)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return col, ((n * 0.5 + 0.5) * 255 + 0.5).astype(np.uint8)


def main(src, atlas, out):
    at = lin(np.asarray(Image.open(atlas).convert("RGB")))
    k = at.shape[0] / 4096
    cell = lambda x, y, w, h: at[int(y * k) : int((y + h) * k), int(x * k) : int((x + w) * k)].reshape(-1, 3).mean(0)
    col, nor = [], []
    a = lin(load(src, "hp_wicker", "albedo"))
    col.append(a * cell(3584, 3072, 512, 512) / a.reshape(-1, 3).mean(0))
    nor.append(load(src, "hp_wicker", "normal"))
    a, n = end_grain(cell(2048 + 90, 3072 + 90, 332, 332))
    col.append(a)
    nor.append(n)
    for name, hue, depth in (
        ("iron_worn", 0.35, 1.0),
        ("hp_linen", 0.25, 1.2),
        ("hp_plaster", 0.45, 1.7),
    ):
        a = lin(load(src, name, "albedo"))
        a = a / a.reshape(-1, 3).mean(0)
        a = np.maximum(1 + (a - 1) * depth, 0.05)
        grey = a.mean(-1, keepdims=True)
        col.append((grey + (a - grey) * hue) * GREY)
        nor.append(load(src, name, "normal"))
    col, nor = [srgb(c) for c in col], nor
    for name, layers in (("albedo", col), ("normal", nor)):
        Image.fromarray(np.concatenate(layers, 0)).save(f"{out}/interior_detail_{name}.png")
        print(name, len(layers), os.path.getsize(f"{out}/interior_detail_{name}.png") // 1024, "KB")


if __name__ == "__main__":
    main(*sys.argv[1:4])
