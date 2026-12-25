# PROTOTYPE - NOT FOR PRODUCTION
"""Reads the painted leaf atlas and writes which way every single leaf is turned.

The painting already says it: each leaf is two flat halves folded along its midrib, with a sepia
line around. Every half becomes one facet. Output, 1024 px, one per species:
  R, G  tilt of the facet in the plane of the card, along +U and +V (128 = flat)
  B     a number between 0 and 1 owned by the leaf, spread evenly by painted area
Mipmaps average the tilts to flat, so the relief fades with distance by itself.
Usage: python3 leaf_relief.py oak alder     Needs numpy, scipy, pillow.
"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

FOLD = 0.42    # tangent of the angle between a half and the plane of its leaf
LEAN = 0.55    # largest tangent of the lean of a whole leaf
CELL = 1024    # side of one spray in the 2048 atlas, for the outward direction


def facets(rgb, alpha):
    """Labels of the flat painted areas: neighbours with the same colour, small crumbs dropped."""
    solid = alpha > 0.5
    smooth = ndi.median_filter(rgb, size=(3, 3, 1))
    edge = np.zeros(solid.shape)
    for axis in (0, 1):
        edge = np.maximum(edge, np.abs(np.diff(smooth, axis=axis, append=0)).max(-1))
    labels, count = ndi.label(solid & (edge < 0.012))
    size = np.bincount(labels.ravel())
    keep = size > 150
    keep[0] = False
    return np.where(keep[labels], labels, 0)


def main(name):
    image = np.asarray(Image.open(f"tmp_assets/tree_{name}_leaves.png").convert("RGBA")) / 255.0
    rgb, alpha = image[..., :3], image[..., 3]
    labels = facets(rgb, alpha)
    ids = np.unique(labels)[1:]
    index = np.zeros(labels.max() + 1, int)
    index[ids] = np.arange(1, len(ids) + 1)
    labels = index[labels]
    n = len(ids)
    at = np.array(ndi.center_of_mass(labels > 0, labels, range(1, n + 1)))[:, ::-1]  # x, y
    area = ndi.sum(labels > 0, labels, range(1, n + 1))
    # The bark-brown lines of twigs are facets too, but they carry no leaf.
    colour = np.stack([ndi.mean(rgb[..., c], labels, range(1, n + 1)) for c in range(3)], 1)
    leaf = colour[:, 1] > colour[:, 0] * 0.8

    # The other half of a leaf: the facet with the longest border a few pixels away and the
    # closest hue (the painter shades one half darker, the hue stays).
    border = {}
    for dx, dy in ((6, 0), (0, 6), (4, 4), (4, -4)):
        a = labels[max(0, -dy):labels.shape[0] - max(0, dy), :labels.shape[1] - dx]
        b = labels[max(0, dy):, dx:] if dy >= 0 else labels[:dy, dx:]
        m = min(len(a), len(b))
        a, b = a[:m], b[:m]
        hit = (a != b) & (a > 0) & (b > 0)
        pair = np.sort(np.stack([a[hit], b[hit]], 1), 1)
        for (i, j), c in zip(*np.unique(pair, axis=0, return_counts=True)):
            border[(i - 1, j - 1)] = border.get((i - 1, j - 1), 0) + c
    hue = colour / colour.sum(1, keepdims=True)
    best = {}
    for (i, j), c in border.items():
        near = c / np.sqrt(min(area[i], area[j])) * np.exp(-np.abs(hue[i] - hue[j]).max() * 30)
        for p, q in ((i, j), (j, i)):
            if near > best.get(p, (0.35, -1))[0]:
                best[p] = (near, q)
    leaf_of = np.arange(n)
    for i, (_, j) in best.items():
        if best.get(j, (0, -1))[1] == i:
            leaf_of[max(i, j)] = min(i, j)
    pairs = int((leaf_of != np.arange(n)).sum())

    rng = np.random.default_rng(7)
    lean = rng.uniform(-1, 1, (n, 2))
    lean /= np.maximum(1, np.linalg.norm(lean, axis=1, keepdims=True))
    tilt = np.zeros((n, 2))
    for i in range(n):
        tilt[i] = lean[leaf_of[i]] * LEAN
        j = best.get(i, (0, -1))[1]
        if j >= 0 and leaf_of[i] == leaf_of[j]:
            away = at[i] - at[j]
            tilt[i] += away / max(np.linalg.norm(away), 1) * FOLD
    tilt[~leaf] = 0
    tilt = np.clip(tilt, -1, 1)
    # Even spread of the numbers over the painted area, so that "number < share of sun" lights
    # exactly that share of the leaves.
    order = rng.permutation(np.unique(leaf_of))
    total = np.bincount(leaf_of, area, n)
    level = np.zeros(n)
    level[order] = (np.cumsum(total[order]) - total[order] * 0.5) / total.sum()

    # Fill the lines and the empty part with the nearest facet: no seams in the first mipmaps.
    where = ndi.distance_transform_edt(labels == 0, return_distances=False, return_indices=True)
    full = labels[tuple(where)] - 1
    out = np.zeros(full.shape + (3,))
    out[..., :2] = tilt[full] * 0.5 + 0.5
    out[..., 2] = level[leaf_of][full]
    # Each facet keeps its own value: nearest sampling, no blend of two numbers.
    small = out[::2, ::2]
    Image.fromarray(np.round(small * 255).astype(np.uint8)).save(f"fields/leaf_relief_{name}.png", optimize=True)
    print(f"{name}: {n} facets, {pairs} leaves of two halves, mean tilt {np.linalg.norm(tilt, axis=1).mean():.2f}")


for who in sys.argv[1:] or ["oak", "alder"]:
    main(who)
