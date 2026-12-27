"""Ground layers of Scrivenhold: two pavings laid stone by stone and three layers brought along.

Regular masonry cannot be sewn from patches (ground_from_plate.py), because every cut would break a
course. Here the bond is laid by rule on a sheet that repeats, and each stone is painted with a stone
face and a colour taken from the swatches of the plate scrivenhold-1-rocce-terreni. No credits.
  cobble     running-bond setts with a border course of long stones (first swatch)
  hp_paving  square flags laid on the diagonal, grey with some blue and red, a few replaced by a knot
             of small setts, one in twelve cracked (second swatch)
  terrace, slate, gravel   the layers of the land, with the tint they had in the game baked in
Files and packing are those of ground_from_plate.py.

Usage: python3 tools/art/scrivenhold_masonry.py <plate.jpg> <out dir> [name ...]
Needs numpy, scipy and Pillow.
"""

import json
import sys
from pathlib import Path

import numpy as np
from ground_from_plate import LUMA, SIZE, bring_along
from PIL import Image
from scipy import ndimage as nd

# Metres of one repeat in the game.
METRES = {"terrace": 6.25, "slate": 6.25, "gravel": 4.0, "cobble": 4.0, "hp_paving": 7.07}
# Terrain3D halves the scale of a layer, so a size of n in ground.json covers 2n metres. The layers
# brought along keep the size they had; the two pavings are written at half their metres.
HALVED = ("cobble", "hp_paving")
# Linear multipliers. Brought along: the albedo tints they had in scrivenhold_world.gd. Pavings: the
# sun and the ground light of the game are warm: without this the slate turns to sand, and with less green the
# grey flags turn pink (measured in the game against the warm grey-cream of the plate).
TINTS = {"terrace": (0.86, 0.84, 0.62), "slate": (1, 1, 1), "gravel": (0.56, 0.62, 0.72),
         "cobble": (0.45, 0.70, 1.18), "hp_paving": (0.42, 0.68, 1.22)}
JOINT = np.array([58, 48, 58], np.float32)
SAND = np.array([120, 94, 74], np.float32)
# Corners of clean stone faces in plate pixels, clockwise.
FLAGS = {
    "blue": [[(1010, 1216), (1112, 1252), (1076, 1326), (984, 1287)],
             [(1226, 1392), (1286, 1418), (1251, 1488), (1189, 1461)],
             [(1000, 1305), (1053, 1334), (1036, 1378), (985, 1347)]],
    "royal": [[(1074, 1356), (1122, 1371), (1104, 1417), (1052, 1398)]],
    "red": [[(908, 1230), (979, 1260), (958, 1318), (889, 1290)],
            [(906, 1421), (967, 1450), (942, 1497), (880, 1473)]],
    "grey": [[(964, 1339), (1011, 1367), (979, 1436), (916, 1407)],
             [(1161, 1344), (1213, 1375), (1184, 1435), (1122, 1402)],
             [(1183, 1287), (1230, 1308), (1205, 1350), (1163, 1330)],
             [(2134, 1266), (2244, 1258), (2256, 1340), (2150, 1346)],
             [(1968, 1318), (2052, 1318), (2060, 1392), (1968, 1395)]],
}
# The sun of the city is warm: the greys lean to the slate violet they have in the plate.
COOL = np.array([0.92, 0.94, 1.07], np.float32)
GREY_LIGHT = 138
BRICK = np.array([0.90, 0.95, 1.12], np.float32)
# The green that keeps the greys from turning pink would turn the blues to teal.
SLATE = np.array([1.0, 0.90, 1.0], np.float32)
# Coloured flags in a sheet of 5 x 5 m: a few accents in a grey floor, never two alike side by side.
ACCENTS = {"royal": 1, "red": 4, "blue": 11}


def field(rng, shape, blur):
    """Noise that repeats, mean 0 and deviation 1."""
    made = nd.gaussian_filter(rng.standard_normal(shape).astype(np.float32), blur, mode="wrap")
    return made / made.std()


class Sheet:
    """A sheet of paving that repeats: colour, height and the depth of the joints."""

    def __init__(self, side, plate, seed):
        self.side, self.plate = side, plate
        self.rng = np.random.default_rng(seed)
        shape = (side, side)
        self.rgb = np.empty((*shape, 3), np.float32)
        dirt = np.clip(0.35 + 0.35 * field(self.rng, shape, 40), 0, 1)[..., None]
        grit = 1 + 0.10 * field(self.rng, shape, 1.5)[..., None]
        self.rgb[:] = (JOINT * (1 - dirt) + SAND * dirt) * grit
        self.height = 0.12 + 0.03 * field(self.rng, shape, 2)
        # Edges wander: slow for the cut, fast for the chips.
        self.wander = 0.65 * field(self.rng, shape, 14) + 0.35 * field(self.rng, shape, 5)

    def face(self, quad, high, wide):
        """The painted stone inside `quad`, stretched to high x wide and turned at random."""
        turn = self.rng.integers(4)
        p = np.roll(np.array(quad, np.float64), turn, 0)
        if self.rng.random() < 0.5:
            p = p[[1, 0, 3, 2]]
        middle = p.mean(0)
        # Clear of the painted joint, and a small stone shows only a part of the big face.
        share = 0.80 * np.clip(min(high, wide) / 260, 0.45, 1)
        p = middle + (p - middle) * share + (p[0] - middle) * self.rng.uniform(-1, 1) * (0.8 - share)
        p = p + (p[1] - p[0]) * self.rng.uniform(-0.5, 0.5) * (0.8 - share)
        v, u = np.mgrid[0:high, 0:wide]
        u, v = (u + 0.5) / wide, (v + 0.5) / high
        at = [((1 - u) * (1 - v) * p[0, i] + u * (1 - v) * p[1, i] + u * v * p[2, i]
               + (1 - u) * v * p[3, i]) for i in (1, 0)]
        near = [max(int(a.min()) - 4, 0) for a in at]
        part = self.plate[near[0]:int(at[0].max()) + 5, near[1]:int(at[1].max()) + 5]
        at = [a - low for a, low in zip(at, near)]
        return np.dstack([nd.map_coordinates(part[..., c], at, order=3, mode="nearest")
                          for c in range(3)])

    def flag(self, kind, high, wide, tone):
        """A face of one of the kinds of FLAGS; no grey stands out as the light one."""
        face = self.face(FLAGS[kind][self.rng.integers(len(FLAGS[kind]))], high, wide)
        if kind == "grey":
            face = face * (GREY_LIGHT / (face @ LUMA).mean()) ** 0.75 * COOL
        elif kind == "red":
            face = face * BRICK
        else:
            face = face * SLATE
        return face * tone

    def stone(self, x, y, wide, high, paint, look):
        """Lays one stone; x, y, wide and high in pixels, over the border too. `paint(h, w)` gives
        its face. `look`: gap, rough, bevel, top, crack."""
        x0, y0 = int(np.floor(x)), int(np.floor(y))
        cols, rows = np.arange(x0, int(x + wide) + 2), np.arange(y0, int(y + high) + 2)
        grid = np.ix_(rows % self.side, cols % self.side)
        face = paint(len(rows), len(cols))
        half = np.array([high, wide]) / 2 - look["gap"]
        dy = np.abs(rows - y - high / 2)[:, None] - half[0]
        dx = np.abs(cols - x - wide / 2)[None] - half[1]
        round_ = look["gap"] * 1.6
        ax, ay = np.maximum(dx + round_, 0), np.maximum(dy + round_, 0)
        inside = -(np.hypot(ax, ay) + np.minimum(np.maximum(dx, dy) + round_, 0) - round_)
        inside = inside + self.wander[grid] * look["rough"]
        if look.get("crack"):
            # A wandering line from side to side, away from the middle.
            slope, off = self.rng.uniform(-0.5, 0.5), self.rng.uniform(-0.25, 0.25) * high
            line = (rows - y - high / 2)[:, None] - slope * (cols - x - wide / 2)[None] - off
            inside = np.minimum(inside, np.abs(line + 5 * self.wander[grid]) - look["crack"])
        cover = np.clip(inside + 0.5, 0, 1)
        bevel = np.clip(inside / look["bevel"], 0, 1)
        bevel = 1 - (1 - bevel) ** 2
        light = face @ LUMA
        grain = np.clip((light - nd.gaussian_filter(light, 12)) / 60, -0.12, 0.12)
        lean = (rows - y - high / 2)[:, None] / high * self.rng.uniform(-0.08, 0.08)
        top = look["top"] + self.rng.uniform(-0.07, 0.07) + lean + grain
        self.height[grid] = np.where(cover > 0, np.maximum(
            self.height[grid], 0.15 + (top - 0.15) * bevel * cover), self.height[grid])
        # Painted edge: an ink line, then the colour comes in.
        ink = np.clip((inside - 0.5) / (look["bevel"] * 0.55), 0, 1)[..., None]
        face = face * (0.62 + 0.38 * ink)
        self.rgb[grid] = self.rgb[grid] * (1 - cover[..., None]) + face * cover[..., None]


def cobble(plate):
    """Setts 13 x 25 cm, long side across the sheet, courses shifted by half; every 4 m a border
    course of three rows of long stones."""
    sheet = Sheet(SIZE, plate, 11)
    rng = sheet.rng
    swatch = plate[1285:1380, 330:760]
    tones = []
    while len(tones) < 260:  # colours of single painted setts, joints left out
        a, b = rng.integers(0, swatch.shape[0] - 9), rng.integers(0, swatch.shape[1] - 7)
        tone = np.median(swatch[a:a + 9, b:b + 7].reshape(-1, 3), 0)
        if tone @ LUMA > 112:
            tones.append(tone)

    middle = np.mean(tones, 0)

    def painted(boost=1.0):
        tone = tones[rng.integers(len(tones))]
        tone = (middle + (tone - middle) * 0.62) * COOL  # one quarry, many shades

        def paint(high, wide):
            face = sheet.face(FLAGS["grey"][rng.integers(3, 5)], high, wide)
            light = face @ LUMA
            strokes = 1 + 1.1 * (light / light.mean() - 1)
            return np.clip(strokes, 0.75, 1.25)[..., None] * tone * boost * rng.uniform(0.86, 1.10)
        return paint

    look = {"gap": 3.4, "rough": 1.7, "bevel": 11, "top": 0.8}
    band = 3 * 42
    columns, courses = 30, 15
    wide, high = SIZE / columns, (SIZE - band) / courses
    for c in range(columns):
        # Half a course of shift; the border course cuts the first and last sett.
        cuts = [0.0] + [high * (k + (0.5 if c % 2 else 1.0)) + rng.uniform(-9, 9)
                        for k in range(courses)] + [SIZE - band]
        cuts = [t for t in cuts if t <= SIZE - band]
        if cuts[-1] - cuts[-2] < 30:
            cuts.pop(-2)
        for a, b in zip(cuts[:-1], cuts[1:]):
            sheet.stone(c * wide, band + a, wide, b - a, painted(), look)
    for row in range(3):
        cuts = np.sort((np.arange(8) + rng.uniform(-0.25, 0.25, 8)) * SIZE / 8)
        for a, b in zip(cuts, np.append(cuts[1:], cuts[0] + SIZE)):
            sheet.stone(a, row * 42, b - a, 42, painted(0.94), {**look, "bevel": 8})
    # Long side across the avenue, where hooves need the joints; the border stones run along it.
    return sheet.rgb.transpose(1, 0, 2), sheet.height.T


def flag_sizes(rng, cells):
    """Covers a sheet of cells x cells with flags of 2x2, 2x1 and 1x1 cells, over the border too."""
    free = np.ones((cells, cells), bool)
    order = rng.permutation(cells * cells)
    for size, tries in (((2, 2), 34), ((2, 1), 16), ((1, 2), 16), ((1, 1), cells ** 2)):
        for spot in order[:tries] if size != (1, 1) else order:
            y, x = divmod(int(spot), cells)
            grid = np.ix_((y + np.arange(size[0])) % cells, (x + np.arange(size[1])) % cells)
            if free[grid].all():
                free[grid] = False
                yield y, x, *size
        order = rng.permutation(cells * cells)


def flags(plate):
    """Flags of 0.5 and 1 m on the diagonal, as in the plate. The sheet laid square measures 5 m;
    turned by 45 degrees it repeats every 5 x sqrt 2."""
    cells, side = 10, 2900
    sheet = Sheet(side, plate, 23)
    rng = sheet.rng
    unit = side / cells
    taken = np.full((cells, cells), "", object)
    laid = list(flag_sizes(rng, cells))
    for kind, wanted in ACCENTS.items():
        for i in rng.permutation(len(laid)):
            y, x, high, wide = laid[i]
            spot = np.ix_(np.arange(y, y + high) % cells, np.arange(x, x + wide) % cells)
            around = taken[np.ix_(np.arange(y - 1, y + high + 1) % cells,
                                  np.arange(x - 1, x + wide + 1) % cells)]
            if wanted and not taken[spot].any() and kind not in around and (
                    kind == "blue" or high * wide < 3):
                taken[spot] = kind
                wanted -= 1
    for y, x, high, wide in laid:
        kind = taken[y, x] or "grey"
        knot = kind == "grey" and high == wide == 1 and rng.random() < 0.12
        tone = rng.uniform(0.88, 1.06)
        if kind == "royal" and high * wide > 1:
            kind = "blue"
        if knot:
            parts = 3
            for a in range(parts):
                for b in range(parts):
                    hue = "blue" if rng.random() < 0.3 else "grey"
                    sheet.stone((x + b / parts) * unit, (y + a / parts) * unit, unit / parts,
                                unit / parts, lambda h, w, k=hue: sheet.flag(k, h, w, tone),
                                {"gap": 6, "rough": 3.5, "bevel": 20, "top": 0.74})
            continue
        sheet.stone(x * unit, y * unit, wide * unit, high * unit,
                    lambda h, w, k=kind: sheet.flag(k, h, w, tone),
                    {"gap": 6, "rough": 3.2, "bevel": 20, "top": 0.8,
                     "crack": 2.6 if rng.random() < 0.09 else 0})
    # Turn by 45 degrees: SIZE pixels hold sqrt 2 sheets.
    step = side * np.sqrt(2) / SIZE
    v, u = np.mgrid[0:SIZE, 0:SIZE] * step / np.sqrt(2)
    at = [(u + v) % side, (v - u) % side]

    def turned(layer):
        soft = nd.gaussian_filter(layer, step * 0.32, mode="wrap")
        return nd.map_coordinates(soft, at, order=1, mode="grid-wrap")

    return np.dstack([turned(sheet.rgb[..., c]) for c in range(3)]), turned(sheet.height)


def finish(rgb, height, metres):
    """Albedo with height, normal with roughness."""
    height = np.clip(height, 0, 1)
    # Light from the upper left, as in the plate: thin on the lit edges, soft on the others.
    slope = nd.gaussian_filter(height, 1.2, mode="wrap")
    lit = (slope - np.roll(slope, (3, 3), (0, 1))) * 1.0
    rgb = rgb * (1 + np.clip(lit * 0.9, -0.16, 0.24))[..., None]
    rgb = rgb * (1 + 0.03 * field(np.random.default_rng(2), height.shape, 90))[..., None]
    rgb = rgb + 0.5 * (rgb - nd.gaussian_filter(rgb, (1.6, 1.6, 0), mode="wrap"))
    soft = nd.gaussian_filter(height, 1.0, mode="wrap")
    # A joint is about 2.5 cm deep.
    bump = 0.030 * SIZE / metres / 2
    dx = (np.roll(soft, -1, 1) - np.roll(soft, 1, 1)) * bump
    dy = (np.roll(soft, -1, 0) - np.roll(soft, 1, 0)) * bump
    normal = np.stack([-dx, dy, np.ones_like(dx)], -1)
    normal /= np.linalg.norm(normal, axis=-1, keepdims=True)
    rough = np.clip(0.95 - 0.20 * height, 0, 1)
    pack = lambda a, b: np.dstack([a, b * 255]).round().clip(0, 255).astype(np.uint8)  # noqa: E731
    return pack(rgb, height), pack((normal * 0.5 + 0.5) * 255, rough)


def tinted(albedo, tint):
    """Multiplies the colour in linear light, as the terrain shader did."""
    rgb = albedo[..., :3].astype(np.float32) / 255
    linear = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4) * tint
    rgb = np.where(linear <= 0.0031308, linear * 12.92, 1.055 * linear ** (1 / 2.4) - 0.055)
    return np.dstack([(rgb * 255).round().clip(0, 255).astype(np.uint8), albedo[..., 3]])


def main():
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    with Image.open(sys.argv[1]) as picture:
        plate = np.asarray(picture.convert("RGB"), np.float32)
    laid = {"cobble": cobble, "hp_paving": flags}
    for name in sys.argv[3:] or METRES:
        if name in laid:
            albedo, normal = finish(*laid[name](plate), METRES[name])
        else:
            albedo, normal = bring_along(name, (1, 1, 1))
        albedo = tinted(albedo, np.array(TINTS[name], np.float32))
        Image.fromarray(albedo).save(out / f"{name}_albedo_height.webp", quality=94, exact=True)
        Image.fromarray(normal).save(out / f"{name}_normal_rough.webp", quality=96, exact=True)
        print(name)
    sizes = {name: size / 2 if name in HALVED else size for name, size in METRES.items()}
    (out / "ground.json").write_text(json.dumps(sizes, indent=2) + "\n")


if __name__ == "__main__":
    main()
