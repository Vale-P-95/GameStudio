"""Selciato dei villaggi di Hollow Plains: lastre di misure diverse, fughe di terra e muschio, bordi consumati.

Uso: python3 tools/art/make_paving_texture.py [--size 4096] [--out assets/art/environments/terrain]
Scrive terrain_hp_paving_albedo.png (alpha = altezza) e terrain_hp_paving_normal.png (alpha = ruvidita'), ripetibili
in ogni direzione. Riferimento: assets/art/concept/environments/hollow-plains-insieme-piazza-mercato.jpg.
Richiede numpy, scipy e Pillow. Nessun credito.
"""
import argparse
import pathlib

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.spatial import cKDTree

SEED = 1207
WORK = 2048                     # risoluzione delle distanze; la grana fine si aggiunge a quella finale
BIG, SMALL = 30, 190            # lastre grandi e pietre di riempimento per tessera
JOINED = 0.5                    # quota di pietre fuse con la vicina: sagome allungate e a gomito, mai solo tonde
# tinte della pietra: crema, ocra spenta, grigio caldo, grigio malva, rosata
STONES = np.array([[204, 193, 174], [192, 174, 148], [186, 177, 165], [168, 160, 158], [192, 168, 152]], float)
WEIGHTS = [0.32, 0.18, 0.24, 0.14, 0.12]
EARTH, MOSS, STRAW = np.array([126, 100, 72.0]), np.array([112, 106, 62.0]), np.array([186, 156, 96.0])


def noise(size, cells, rng):
    """Rumore morbido ripetibile, media 0 e deviazione 1."""
    grid = rng.standard_normal((cells, cells))
    at = np.arange(size) * cells / size
    out = map_coordinates(grid, np.meshgrid(at, at, indexing="ij"), order=3, mode="grid-wrap")
    return ((out - out.mean()) / out.std()).astype(np.float32)


def fbm(size, cells, rng, octaves=4):
    total = sum(noise(size, cells * 2 ** i, rng) * 0.5 ** i for i in range(octaves))
    return total / total.std()


def seeds(rng):
    """Centri e peso delle pietre: prima le grandi, poi le piccole negli spazi rimasti."""
    pts, radii = [], []
    for count, low, high in ((BIG, 0.062, 0.088), (SMALL, 0.024, 0.044)):
        placed = tries = 0
        while placed < count and tries < 40000:
            tries += 1
            p, r = rng.random(2), rng.uniform(low, high)
            if pts:
                d = np.abs(np.array(pts) - p)
                d = np.hypot(*np.minimum(d, 1 - d).T)
                if (d < (np.array(radii) + r) * 0.92).any():
                    continue
            pts.append(p)
            radii.append(r)
            placed += 1
    return np.array(pts), np.array(radii)


def stones(rng):
    """Per ogni pixel: indice della pietra e distanza dalla fuga (in frazione di tessera)."""
    pts, radii = seeds(rng)
    shift = [np.array([i, j]) for i in (-1, 0, 1) for j in (-1, 0, 1)]
    ids = np.tile(np.arange(len(pts)), 9)
    tree = cKDTree(np.concatenate([pts + s for s in shift]))
    group = np.arange(len(pts))
    for i in rng.permutation(len(pts)):
        mate = ids[tree.query(pts[i], k=2)[1][1]]
        if rng.random() < JOINED and group[i] == i and group[mate] == mate and not (group == i).sum() > 1:
            group[i] = mate
    bend = [fbm(WORK, 11, rng, 3) * 0.0050 + noise(WORK, 60, rng) * 0.0013 + noise(WORK, 170, rng) * 0.0005 for _ in range(2)]
    at = (np.arange(WORK) + 0.5) / WORK
    yy, xx = np.meshgrid(at, at, indexing="ij")
    where = np.stack([yy + bend[0], xx + bend[1]], -1).reshape(-1, 2)
    dist, near = tree.query(where, k=14, workers=-1)
    score = dist - radii[ids[near]]
    member = group[ids[near]]
    best = np.argmin(score, axis=1)[:, None]
    first, owner = np.take_along_axis(score, best, 1)[:, 0], np.take_along_axis(member, best, 1)[:, 0]
    second = np.where(member == owner[:, None], np.inf, score).min(axis=1)
    return owner.reshape(WORK, WORK), ((second - first) / 2).reshape(WORK, WORK).astype(np.float32), len(pts), radii


def grow(a, size):
    return np.asarray(Image.fromarray(a.astype(np.float32)).resize((size, size), Image.BICUBIC))


def smooth(a, low, high):
    t = np.clip((a - low) / (high - low), 0, 1)
    return t * t * (3 - 2 * t)


def build(size):
    rng = np.random.default_rng(SEED)
    owner, edge, count, radii = stones(rng)
    joint = 0.0046 + 0.0032 * np.clip(fbm(WORK, 6, rng, 3), -1, 2)          # fughe strette e larghe a chiazze
    face = smooth(edge, joint * 0.5, joint * 0.5 + 0.0035)                  # 1 = pietra, 0 = fuga
    dome = smooth(edge, joint * 0.5, joint * 0.5 + 0.017)                   # spigolo consumato
    lift = rng.uniform(-0.12, 0.12, count)[owner]
    tilt = rng.uniform(-1, 1, (count, 2))
    at = np.linspace(0, 1, WORK, endpoint=False)
    slope = np.sin(2 * np.pi * at)[:, None] * tilt[owner, 0] + np.sin(2 * np.pi * at)[None, :] * tilt[owner, 1]
    rough = fbm(WORK, 24, rng, 4)
    height = face * (0.52 + 0.30 * dome + lift + 0.03 * slope + 0.035 * rough) + (1 - face) * (0.20 + 0.04 * rough)
    height = np.clip(gaussian_filter(height, 1.0, mode="wrap"), 0, 1)

    tint = STONES[rng.choice(len(STONES), count, p=WEIGHTS)] + rng.uniform(-13, 13, (count, 1))
    wash = fbm(WORK, 12, rng, 4)                                            # pennellata larga dentro la pietra
    colour = tint[owner] * (1 + 0.055 * wash + 0.035 * rough)[..., None]
    colour *= (0.80 + 0.20 * dome + 0.05 * smooth(edge, joint * 0.5 + 0.002, joint * 0.5 + 0.007) * (1 - dome))[..., None]
    dust = smooth(fbm(WORK, 5, rng, 5), 0.35, 1.7)[..., None] * 0.8         # terra portata sopra le pietre
    colour = colour * (1 - dust) + (EARTH * 1.32) * dust
    moss = smooth(fbm(WORK, 7, rng, 4), -0.5, 0.9)[..., None]
    straw = smooth(fbm(WORK, 40, rng, 3), 1.3, 2.2)[..., None] * 0.7
    gap = (EARTH * (1 - moss) + MOSS * moss) * (1 + 0.14 * rough)[..., None]
    gap = gap * (1 - straw) + STRAW * straw
    colour = colour * face[..., None] + gap * (1 - face[..., None])

    height, face = grow(height, size), grow(face, size)
    grain = noise(size, size // 6, rng) * 0.6 + noise(size, size // 3, rng) * 0.4
    height = np.clip(height + 0.010 * grain, 0, 1)
    rgb = np.empty((size, size, 4), np.uint8)
    for i in range(3):
        rgb[..., i] = np.clip(grow(colour[..., i], size) * (1 + 0.022 * grain), 0, 255)
    rgb[..., 3] = height * 255

    relief = gaussian_filter(height, 1.2 * size / 2048, mode="wrap") * size * 0.011
    dy, dx = ((np.roll(relief, -1, a) - np.roll(relief, 1, a)) / 2 for a in (0, 1))
    length = np.sqrt(dx * dx + dy * dy + 1)
    normal = np.empty((size, size, 4), np.uint8)
    normal[..., 0] = (0.5 - 0.5 * dx / length) * 255                        # OpenGL: verde verso l'alto
    normal[..., 1] = (0.5 + 0.5 * dy / length) * 255
    normal[..., 2] = (0.5 + 0.5 / length) * 255
    normal[..., 3] = np.clip(235 - 26 * face, 0, 255)
    return rgb, normal


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--size", type=int, default=4096)
    args.add_argument("--out", type=pathlib.Path, default=pathlib.Path("assets/art/environments/terrain"))
    args = args.parse_args()
    for name, data in zip(("albedo", "normal"), build(args.size)):
        Image.fromarray(data, "RGBA").save(args.out / f"terrain_hp_paving_{name}.png", compress_level=6)


if __name__ == "__main__":
    main()
