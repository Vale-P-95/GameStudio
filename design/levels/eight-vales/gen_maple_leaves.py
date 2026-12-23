"""Le fronde dell'acero vermiglio (concept `04-eight-vales-bambu.jpg`): quattro rametti dipinti con foglie palmate a
sette punte, due toni per foglia e bordo seppia sottile, nello stesso schema 2 x 2 degli altri alberi di TreeLibrary.

Uso:  python3 gen_maple_leaves.py        (richiede numpy e Pillow)
Scrive assets/art/3d/environments/trees/textures/tree_maple_leaves.png (2048 x 2048 con trasparenza).
"""
import math
import pathlib

import numpy as np
from PIL import Image, ImageDraw

OUT = pathlib.Path(__file__).resolve().parents[3] / "assets/art/3d/environments/trees/textures/tree_maple_leaves.png"
SIDE, CELL = 4096, 2048                     # si dipinge al doppio e si riduce
SEED = 4808
INK = (88, 38, 30, 255)
STEM = (104, 52, 40, 255)
# dal fondo della chioma alla cima al sole
TONES = [(122, 26, 28), (166, 34, 28), (204, 50, 30), (228, 74, 36), (242, 112, 48), (250, 154, 72)]
# punte: angolo dalla punta centrale e lunghezza; negli incavi la foglia rientra
LOBES = [(0, 1.0), (38, 0.92), (76, 0.72), (118, 0.42)]


def outline(size, bend):
    """Bordo di mezza foglia, dal picciolo alla punta centrale, in coordinate della foglia (y verso la punta)."""
    points = [(0.0, -0.10)]
    for k in range(len(LOBES) - 1, -1, -1):
        angle, reach = LOBES[k]
        a = math.radians(angle + bend * (1 if angle else 0))
        tip = (math.sin(a) * reach, math.cos(a) * reach)
        if k < len(LOBES) - 1:
            low = math.radians((angle + LOBES[k + 1][0]) / 2 + bend)
            points.append((math.sin(low) * 0.36, math.cos(low) * 0.36))
        if angle:
            for off, share in ((9, 0.66), (0, 1.0), (-9, 0.66)):            # la punta si stringe
                b = a + math.radians(off)
                points.append((math.sin(b) * reach * share, math.cos(b) * reach * share))
        else:
            points += [(math.sin(math.radians(9)) * 0.66, 0.66), tip]
    return [(x * size, y * size) for x, y in points]


def leaf(draw, at, turn, size, tone, rng):
    """Una foglia: metà in luce, metà in ombra, nervature e bordo."""
    c, s = math.cos(turn), math.sin(turn)
    squash = rng.uniform(0.72, 1.0)
    place = lambda p: (at[0] + p[0] * squash * c + p[1] * s, at[1] + p[0] * squash * s - p[1] * c)
    half = outline(size, rng.uniform(-5, 6))
    right, left = [place(p) for p in half], [place((-x, y)) for x, y in half]
    k = np.clip(tone, 0, len(TONES) - 1.001)
    base = np.array(TONES[int(k)]) * (1 - k % 1) + np.array(TONES[int(k) + 1]) * (k % 1)
    lit, dim = np.clip(base * 1.08 + 6, 0, 255), base * 0.80
    if rng.random() < 0.5:
        lit, dim = dim, lit
    whole = left + right[::-1]
    draw.polygon(whole, fill=INK)
    draw.line(whole + whole[:1], fill=INK, width=9, joint="curve")
    draw.polygon(left, fill=(*lit.astype(int), 255))
    draw.polygon(right, fill=(*dim.astype(int), 255))
    vein = (*(base * 0.62).astype(int), 255)
    for angle, reach in LOBES[:3]:
        for side in (-1, 1) if angle else (1,):
            a = math.radians(angle) * side
            draw.line([place((0, 0)), place((math.sin(a) * reach * size * 0.8, math.cos(a) * reach * size * 0.8))], fill=vein, width=4)


def spray(rng):
    """Un ventaglio di rametti che parte dal basso al centro; dietro foglie scure, davanti foglie accese."""
    im = Image.new("RGBA", (CELL, CELL), (150, 40, 30, 0))
    draw = ImageDraw.Draw(im)
    foot = np.array([CELL / 2, CELL * 0.965])
    leaves = []
    for k, lean in enumerate(np.linspace(-1.18, 1.18, 11)):
        lean += rng.uniform(-0.07, 0.07)
        reach = CELL * (0.86 - 0.34 * (abs(lean) / 1.18) ** 1.6) * rng.uniform(0.88, 1.0)
        line, spot, way = [tuple(foot)], foot.copy(), lean * 0.75
        steps = 13
        for i in range(steps):
            way += (lean - way) * 0.15 + rng.uniform(-0.05, 0.05) + 0.02 * np.sign(lean)
            spot = spot + np.array([math.sin(way), -math.cos(way)]) * reach / steps
            line.append(tuple(spot))
            if i < 2:
                continue
            for side in (-1, 1):
                if rng.random() < 0.12:
                    continue
                out = way + side * rng.uniform(0.5, 1.25)
                far = rng.uniform(40, 130)
                at = spot + np.array([math.sin(out), -math.cos(out)]) * far
                high = 1 - at[1] / CELL
                leaves.append((high + rng.uniform(-0.3, 0.3), at, out, rng.uniform(96, 146), 0.4 + 3.6 * high + rng.uniform(-0.9, 1.3)))
        leaves.append((2.0, spot, way, 140, 3.4 + rng.uniform(0, 1.4)))
        for i, (a, b) in enumerate(zip(line, line[1:])):
            draw.line([a, b], fill=STEM, width=int(22 - i * 1.3))
    for _, at, turn, size, tone in sorted(leaves, key=lambda q: q[0]):
        edge = size * 1.02
        at = np.clip(at, edge + 8, CELL - edge - 8)
        leaf(draw, at, turn, size, tone, rng)
    return im


def main():
    rng = np.random.default_rng(SEED)
    sheet = Image.new("RGBA", (SIDE, SIDE), (150, 40, 30, 0))
    for k in range(4):
        sheet.paste(spray(rng), (k % 2 * CELL, k // 2 * CELL))
    # sotto le trasparenze resta il rosso delle foglie: nessun alone scuro da lontano
    small = sheet.convert("RGBa").resize((SIDE // 2, SIDE // 2), Image.LANCZOS).convert("RGBA")
    data = np.asarray(small).copy()
    data[data[..., 3] == 0, :3] = (150, 40, 30)
    Image.fromarray(data).save(OUT)
    print("ok:", OUT.name)


if __name__ == "__main__":
    main()
