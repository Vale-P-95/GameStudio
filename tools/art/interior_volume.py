"""Superfici con volume degli interni: legno piallato, legno sbozzato, pietra scalpellata, intonaco.

Uso: python tools/art/interior_volume.py <cartella interiors> [cartella anteprime]
Scrive interior_volume.png: quattro quadrati da 2048 px uno sotto l'altro (Texture2DArray di Godot), 2 metri per lato,
ripetibili. Canali: R e G pendenza in metri per metro (0,5 = piano, SLOPE = fondo scala), B altezza (1 = sporgente),
A tono che moltiplica la tinta della stanza (0,5 = invariata). La fibra del legno corre lungo x.
Lo shader le posa in metri veri sulla superficie: nelle stanze il disegno dell'atlante era stirato o sfocato.
"""
import os
import sys

import numpy as np
from PIL import Image

N = 2048
METRES = 2.0
PX = METRES / N
SLOPE = 0.8


def spectrum(rng, low, high, stretch=1.0, power=1.0):
    """Rumore ripetibile fra `low` e `high` cicli per tassello, allungato lungo x di `stretch` volte. Media 0, scarto 1."""
    fx = np.fft.rfftfreq(N, 1 / N)[None, :] * stretch
    fy = np.fft.fftfreq(N, 1 / N)[:, None]
    f = np.hypot(fx, fy)
    band = np.exp(-((low / np.maximum(f, 1e-6)) ** 4)) * np.exp(-((f / high) ** 4)) / np.maximum(f, 1.0) ** power
    spec = band * np.exp(2j * np.pi * rng.random(band.shape))
    a = np.fft.irfft2(spec, s=(N, N)).astype(np.float32)
    return (a - a.mean()) / a.std()


def wrap(d):
    return (d + N / 2) % N - N / 2


def scatter(rng, count, size, paint):
    """Chiama paint(x, y, quadrato di indici) su `count` macchie sparse che si ripetono ai bordi."""
    for _ in range(count):
        r = int(size)
        cx, cy = rng.integers(0, N, 2)
        ys = np.arange(cy - r, cy + r) % N
        xs = np.arange(cx - r, cx + r) % N
        y, x = np.mgrid[-r:r, -r:r].astype(np.float32)
        paint(x, y, np.ix_(ys, xs))


def smooth(a, lo, hi):
    t = np.clip((a - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


def wood(seed, rough):
    """Fibra vera: anelli che si aprono attorno ai nodi, legno tardivo in rilievo, pori, spacchi, segni dell'attrezzo."""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:N, 0:N].astype(np.float32)
    line = y.copy()
    knot = np.zeros((N, N), np.float32)
    rings = np.zeros((N, N), np.float32)
    for _ in range(17 if rough else 13):
        x0, y0 = rng.uniform(0, N, 2)
        r = rng.uniform(13, 34) if rough else rng.uniform(9, 26)
        dx, dy = wrap(x - x0), wrap(y - y0)
        dx = dx + dy * rng.uniform(-0.3, 0.3)
        open_ = r * np.exp(-((dx / (r * 5.5)) ** 2)) * np.exp(-np.abs(dy) / (r * 5))
        line -= np.tanh(dy / (r * 0.8)) * open_
        d = np.hypot(dx / 1.45, dy) * (1 + 0.10 * np.sin(np.arctan2(dy, dx) * 3 + x0))
        inside = 1 - smooth(d, r * 0.86, r * 1.05)
        knot = np.maximum(knot, inside)
        rings = np.where(inside > 0.02, 0.5 + 0.5 * np.sin(d / r * 20), rings)
    sway = spectrum(rng, 1, 5, 6) * 14 + spectrum(rng, 3, 14, 9) * 3.2
    phase = (line + sway) / N * 104 + spectrum(rng, 2, 9, 14) * 1.2
    t = phase % 1.0
    late = np.where(t < 0.8, (t / 0.8) ** 2.4, 1 - (t - 0.8) / 0.2)
    late *= 0.55 + 0.45 * smooth(spectrum(rng, 3, 24, 10), -1.0, 1.2)
    fibre = spectrum(rng, 90, 900, 26, 0.4)
    pores = smooth(spectrum(rng, 130, 700, 16, 0.2), 1.35, 2.3)
    checks = np.zeros((N, N), np.float32)
    for _ in range(34 if rough else 13):                                     # spacchi lunghi e sottili che seguono la fibra
        x0, y0 = rng.uniform(0, N, 2)
        length, wide = rng.uniform(90, 420), rng.uniform(1.2, 3.4 if rough else 2.0)
        dx = wrap(x - x0)
        dy = wrap(line + sway - y0)
        taper = np.clip(1 - np.abs(dx) / length, 0, 1) ** 0.6 * wide
        checks = np.maximum(checks, np.clip(1.4 - np.abs(dy) / np.maximum(taper, 1e-3), 0, 1) * (taper > 0.25))
    broad = spectrum(rng, 1, 7, 3)
    streaks = np.tanh(spectrum(rng, 5, 44, 11))
    if rough:
        # Ascia e sega: facce concave larghe un palmo, ciascuna un po' inclinata, con il labbro dove il colpo finisce.
        cells = np.full((N, N), -1e9, np.float32)
        for _ in range(260):
            x0, y0 = rng.uniform(0, N, 2)
            dx, dy = wrap(x - x0), wrap(y - y0)
            cells = np.maximum(cells, -((dx / 120) ** 2 + (dy / 62) ** 2) + rng.uniform(-0.5, 0.5) + dx * rng.uniform(-1, 1) * 3e-3)
        tool = np.clip(cells, -1.6, 0.6) * 1.5
        height = 0.9 * late + 0.40 * fibre + 1.5 * tool - 1.5 * pores - 4.5 * checks + 1.2 * knot
    else:
        plane = np.sin(y / N * 2 * np.pi * 44 + spectrum(rng, 1, 4, 4) * 0.8)
        height = 0.60 * late + 0.20 * fibre + 0.35 * plane + 0.4 * broad - 0.9 * pores - 3.2 * checks + 0.5 * knot
    height_mm = height * (0.75 if rough else 0.55)
    tone = 1.16 - (0.50 if rough else 0.44) * late + 0.07 * fibre + 0.07 * broad + 0.13 * streaks - 0.30 * pores
    tone *= 1 - knot * (0.58 - 0.26 * rings)
    tone *= 1 - 0.68 * np.clip(checks, 0, 1)
    return height_mm, tone


def stone(seed):
    """Faccia di pietra spaccata e ripassata: piani larghi un pugno, colpi di subbia, buchi."""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:N, 0:N].astype(np.float32)
    wx, wy = spectrum(rng, 3, 30) * 9, spectrum(rng, 3, 30) * 9
    first = np.full((N, N), -1e9, np.float32)
    for _ in range(520):
        x0, y0 = rng.uniform(0, N, 2)
        dx, dy = wrap(x + wx - x0), wrap(y + wy - y0)
        gx, gy = rng.normal(0, 0.075, 2)
        first = np.maximum(first, 7.0 - np.hypot(dx, dy) * 0.105 + dx * gx + dy * gy + rng.uniform(-1.4, 1.4))
    facets = np.clip(first, -4, 9)
    strikes = np.zeros((N, N), np.float32)

    def strike(sx, sy, at):
        a = rng.normal(0.8, 0.35)
        u, v = sx * np.cos(a) + sy * np.sin(a), -sx * np.sin(a) + sy * np.cos(a)
        strikes[at] = np.maximum(strikes[at], np.clip(1 - (u / rng.uniform(16, 34)) ** 2, 0, 1) * np.exp(-((v / rng.uniform(2.0, 4.2)) ** 2)))

    scatter(rng, 3400, 36, strike)
    broad = spectrum(rng, 1, 8)
    pits = smooth(spectrum(rng, 40, 300, 1, 0.9), 1.6, 3.0) * smooth(broad, -0.8, 0.9)
    grit = spectrum(rng, 150, 1000, 1, 0.2)
    patch = strikes * smooth(spectrum(rng, 2, 10), -0.6, 0.7)
    height_mm = 0.95 * facets + 0.13 * grit - 1.5 * patch - 1.7 * pits + 0.5 * broad
    mineral = spectrum(rng, 6, 60, 1, 0.8)
    tone = 1.0 + 0.06 * mineral + 0.05 * broad + 0.045 * grit - 0.26 * pits + 0.10 * patch + 0.018 * (facets - facets.mean())
    return height_mm, tone


def plaster(seed):
    """Calce tirata a mano: passate di cazzuola con il bordo, sabbia, cavilli, pagliuzze."""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:N, 0:N].astype(np.float32)
    coat = spectrum(rng, 1, 6) * 1.5

    def pass_(sx, sy, at):
        a = rng.normal(0.5, 0.7)
        u, v = sx * np.cos(a) + sy * np.sin(a), -sx * np.sin(a) + sy * np.cos(a)
        v = v + (u / 170) ** 2 * 26
        mask = smooth(190 - np.abs(u), 0, 60) * smooth(62 - np.abs(v), 0, 16)
        blade = v * rng.normal(0, 0.012) + rng.uniform(-0.35, 0.65) + 0.45 * np.exp(-(((np.abs(v) - 56) / 5.5) ** 2))
        coat[at] = coat[at] * (1 - 0.72 * mask) + (0.42 * coat[at] + blade) * 0.72 * mask

    scatter(rng, 460, 200, pass_)
    drag = spectrum(rng, 60, 500, 9, 0.4) * smooth(spectrum(rng, 2, 9), 0.0, 1.2)
    sand = spectrum(rng, 200, 1000, 1, 0.1)
    # Cavilli: bordi di celle grandi deformate, solo in alcune zone.
    near = np.full((2, N, N), 1e9, np.float32)
    wx, wy = spectrum(rng, 4, 300, 1, 1.4) * 17, spectrum(rng, 4, 300, 1, 1.4) * 17
    for _ in range(46):
        x0, y0 = rng.uniform(0, N, 2)
        d = np.hypot(wrap(x + wx - x0), wrap(y + wy - y0))
        near[1] = np.minimum(near[1], np.maximum(near[0], d))
        near[0] = np.minimum(near[0], d)
    crack = np.clip(1.5 - (near[1] - near[0]) / 1.7, 0, 1) * smooth(spectrum(rng, 1, 5), 0.7, 1.5)
    straw = np.zeros((N, N), np.float32)

    def stalk(sx, sy, at):
        a = rng.uniform(0, np.pi)
        u, v = sx * np.cos(a) + sy * np.sin(a), -sx * np.sin(a) + sy * np.cos(a)
        straw[at] = np.maximum(straw[at], np.clip(1.5 - np.abs(v + (u / 40) ** 2 * 3) / 1.1, 0, 1) * (np.abs(u) < rng.uniform(7, 22)))

    scatter(rng, 260, 26, stalk)
    holes = smooth(spectrum(rng, 90, 330, 1, 0.2), 2.3, 3.2)
    height_mm = 1.5 * coat + 0.10 * drag + 0.075 * sand - 1.9 * crack - 1.4 * holes + 0.35 * straw
    tone = 1.0 + 0.075 * np.tanh(coat) + 0.05 * spectrum(rng, 1, 9) + 0.022 * drag + 0.02 * sand - 0.40 * crack - 0.22 * holes - 0.10 * straw
    return height_mm, tone


def pack(height_mm, tone):
    gx = (np.roll(height_mm, -1, 1) - np.roll(height_mm, 1, 1)) * 1e-3 / (2 * PX)
    gy = (np.roll(height_mm, -1, 0) - np.roll(height_mm, 1, 0)) * 1e-3 / (2 * PX)
    lo, hi = np.percentile(height_mm, (0.5, 99.5))
    chan = [0.5 + 0.5 * gx / SLOPE, 0.5 + 0.5 * gy / SLOPE, (height_mm - lo) / (hi - lo), tone / tone.mean() * 0.5]
    out = np.stack([np.clip(c, 0, 1) for c in chan], -1)
    print("pendenza media %.2f, oltre il fondo scala %.2f%%, rilievo %.1f mm" % (
        np.hypot(gx, gy).mean(), (np.hypot(gx, gy) > SLOPE).mean() * 100, hi - lo))
    return (out * 255 + 0.5).astype(np.uint8)


def main():
    layers = [pack(*wood(3, False)), pack(*wood(8, True)), pack(*stone(5)), pack(*plaster(11))]
    Image.fromarray(np.concatenate(layers), "RGBA").save(os.path.join(sys.argv[1], "interior_volume.png"))
    if len(sys.argv) > 2:
        tints = ((0.62, 0.42, 0.26), (0.52, 0.35, 0.22), (0.62, 0.57, 0.50), (0.86, 0.78, 0.66))
        for name, a, tint in zip(("piallato", "sbozzato", "pietra", "intonaco"), layers, tints):
            f = a.astype(np.float32) / 255
            n = np.stack([-(f[..., 0] - 0.5) * 2 * SLOPE, -(f[..., 1] - 0.5) * 2 * SLOPE, np.ones((N, N))], -1)
            n /= np.linalg.norm(n, axis=-1, keepdims=True)
            lit = np.clip(n @ np.array([-0.62, -0.42, 0.66]), 0, 1)[..., None] / 0.66
            col = np.array(tint) ** 2.2 * (f[..., 3:] * 2) * lit
            Image.fromarray((np.clip(col, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)).save(f"{sys.argv[2]}/{name}.jpg", quality=92)


if __name__ == "__main__":
    main()
