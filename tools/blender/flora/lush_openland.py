"""Finer leaves and fuller crowns for the flora of the Hollow Plains and of the Eight Vales.

Painters: leaves with a gradient from root to tip, a lit half, a cool shaded half, a pale rim and
fine veins, in place of the two flat tones of atlas.py. `like(old, new)` keeps the mean colour of
the piece it replaces, so a repainted region never changes the look of a land from far away.
"""

import math

import numpy as np
from PIL import Image, ImageDraw

from atlas import INK, lerp, own_tone, rgb  # noqa: F401
from make_tree import UP, unit

LIGHT = (255, 246, 200)
COOL = (38, 46, 78)


# --- painters ------------------------------------------------------------------------------

def _mean(image):
    a = np.asarray(image, float)
    w = a[..., 3:] / 255.0
    return (a[..., :3] * w).sum((0, 1)) / max(1.0, w.sum())


def like(old, new, hue=True):
    """A painter that paints `new` and brings its mean colour to the one of `old`; without `hue`
    only its brightness, for a piece where leaves and flowers share the picture."""
    def paint(piece, rng):
        clear = piece.image.copy()
        old(piece, np.random.default_rng(5))
        goal = _mean(piece.image)
        piece.image = clear
        piece.draw = ImageDraw.Draw(clear)
        new(piece, rng)
        a = np.asarray(piece.image, float).copy()
        for _ in range(3):  # clipped whites need a second look
            gain = np.clip(goal / np.maximum(1.0, _mean(a)), 0.6, 1.7)
            gain = gain if hue else gain * 0 + goal.mean() / max(1.0, _mean(a).mean())
            a[..., :3] = np.clip(a[..., :3] * gain, 0, 255)
        piece.image = Image.fromarray(a.astype(np.uint8), "RGBA")
        piece.draw = ImageDraw.Draw(piece.image)
    return paint


def veil(piece, colour, amount, shape):
    """Darkens what is already painted inside `shape`, softly: the shade under the next leaf."""
    mask = Image.new("L", piece.image.size, 0)
    ImageDraw.Draw(mask).polygon([piece.at(*p) for p in shape], fill=int(255 * amount))
    tone = Image.new("RGB", piece.image.size, colour)
    alpha = piece.image.getchannel("A")
    piece.image.paste(Image.composite(tone, piece.image.convert("RGB"), mask), (0, 0))
    piece.image.putalpha(alpha)
    piece.draw = ImageDraw.Draw(piece.image)


def leaf(piece, root, angle, length, wide, colour, curl=0.0, peak=0.42, rows=12, edge=1.5, veins=4, shade=0.30,
         warm=None):
    """A pointed leaf in units of the piece width, like atlas.blade but modelled by light."""
    ux, uy = math.cos(angle), math.sin(angle)
    aspect = piece.w / piece.h
    power = math.log(0.5) / math.log(peak)

    def place(t, x):
        half = math.sin(math.pi * t ** power) ** 0.75 * wide * length * 0.5 if 0 < t < 1 else 0.0
        bow = curl * t * t * length
        px = ux * t * length - uy * (bow + x * half)
        py = uy * t * length + ux * (bow + x * half)
        return (root[0] + px, root[1] + py * aspect)

    # The half that looks up at the light is the bright one.
    lit = 1 if ux >= 0 else -1
    tip = warm or lerp(colour, LIGHT, 0.42)
    for i in range(rows):
        a, b = i / rows, (i + 1) / rows
        along = lerp(lerp(colour, COOL, 0.26), colour, min(1.0, a * 2.4))
        along = lerp(along, tip, max(0.0, a - 0.45) * 0.8)
        for x0, x1, tone in ((0, 0.62, lerp(along, LIGHT, 0.10)), (0.62, 1.0, lerp(along, LIGHT, 0.32)),
                             (0, -0.55, lerp(along, COOL, shade)), (-0.55, -1.0, lerp(along, COOL, shade * 0.55))):
            piece.shape([place(a, x0 * lit), place(a, x1 * lit), place(b, x1 * lit), place(b, x0 * lit)], tone)
    if veins:
        rib = lerp(colour, LIGHT, 0.55)
        for k in range(veins):
            t = 0.16 + 0.60 * k / veins
            for side in (-1, 1):
                piece.line([place(t, 0), place(t + 0.09, side * 0.42), place(t + 0.15, side * 0.80)],
                           lerp(colour, rib if side == lit else COOL, 0.42), 0.8)
        piece.line([place(t, 0) for t in np.linspace(0, 0.9, 9)], rib, 1.3)
    if edge:
        rim = [place(t, 1) for t in np.linspace(0, 1, 15)] + [place(t, -1) for t in np.linspace(1, 0, 15)]
        piece.line(rim, lerp(colour, INK, 0.60), edge)


def fan(piece, root, angle, size, colour, shade, rng, squash=1.0, shadow=True):
    """A ginkgo leaf: a stalk and a pleated fan of two lobes with a wavy rim. `squash` under 1 turns
    it away from the eye."""
    aspect = piece.w / piece.h
    c, s = math.cos(angle), math.sin(angle)

    def place(turn, r):
        x, y = math.cos(turn) * r, math.sin(turn) * r * squash
        return (root[0] + c * (x + size * 0.24) - s * y, root[1] + (s * (x + size * 0.24) + c * y) * aspect)

    spread = rng.uniform(1.05, 1.28)
    deep, wave = rng.uniform(0.18, 0.36), rng.uniform(0, 6)
    count = 30
    turns = np.linspace(-spread, spread, count + 1)
    reach = [size * (0.76 - 0.10 * (abs(a) / spread) ** 3 + 0.022 * math.sin(a * 17 + wave))
             * (1 - deep * math.exp(-((a / 0.085) ** 2))) for a in turns]
    heart = place(0, 0)
    if shadow:
        veil(piece, lerp(shade, COOL, 0.4), 0.45,
             [(x + 0.010, y - 0.022) for x, y in [heart] + [place(a, r * 1.04) for a, r in zip(turns, reach)]])
    piece.line([root, heart], lerp(colour, INK, 0.45), 3.4)
    rings = (0.0, 0.26, 0.52, 0.76, 0.93, 1.0)
    # The lobe that looks down is cool, the other takes the sun.
    under = 1 if math.cos(angle) < 0 else -1
    for i in range(count):
        a, b = turns[i], turns[i + 1]
        lobe = 0.24 if (a + b) * under > 0 else 0.0
        pleat = 0.10 if i % 2 else 0.0
        for k in range(5):
            r = rings[k]
            tone = lerp(lerp(colour, shade, 0.62), colour, min(1.0, 0.15 + r * 1.35))
            tone = lerp(tone, LIGHT, (0.04, 0.05, 0.10, 0.20, 0.42)[k])
            tone = lerp(tone, shade, lobe + pleat)
            piece.shape([place(a, reach[i] * r), place(b, reach[i + 1] * r), place(b, reach[i + 1] * rings[k + 1]),
                         place(a, reach[i] * rings[k + 1])], tone)
    for i in range(3, count - 1, 4):
        piece.line([heart, place(turns[i], reach[i] * 0.90)], lerp(colour, LIGHT, 0.40), 0.8)
    piece.line([heart] + [place(a, r) for a, r in zip(turns, reach)] + [heart], lerp(colour, INK, 0.55), 1.7)


def fan_cluster(piece, rng, colours, shade):
    """A spur of ginkgo leaves: a shaded ring behind, larger lit fans in front, some seen aslant."""
    piece.line([(0.5, 0.0), (0.49, 0.16), (0.51, 0.34)], rgb("#4E5560"), 7)
    rows = [(8, 0.41, 0.235, 1.30, 0.34), (6, 0.31, 0.27, 1.10, 0.18), (5, 0.18, 0.285, 1.05, 0.05), (3, 0.03, 0.26, 0.8, 0.0)]
    for count, reach, size, open_, dark in rows:
        order = rng.permutation(count)
        for k in order:
            side = k / (count - 1) - 0.5
            angle = math.pi / 2 - side * 2 * open_ + rng.uniform(-0.16, 0.16)
            root = (0.5 + math.cos(angle) * reach * 0.66, 0.18 + math.sin(angle) * reach * 1.20)
            colour = lerp(colours[rng.integers(0, len(colours))], shade, dark)
            piece.line([(0.5, 0.17), root], rgb("#59604C"), 2.6)
            fan(piece, root, angle + rng.uniform(-0.2, 0.2), size * rng.uniform(0.86, 1.08), colour, shade, rng,
                squash=rng.uniform(0.62, 1.0))


def pea(piece, x, y, r, colour, deep, light, turn):
    """One flower of the wisteria: a pale standard over two darker wings."""
    aspect = piece.w / piece.h
    c, s = math.cos(turn), math.sin(turn)

    def oval(dx, dy, rx, ry, n=10):
        pts = []
        for i in range(n):
            a = math.tau * i / n
            u, v = dx + math.cos(a) * rx, dy + math.sin(a) * ry
            pts.append((x + (u * c - v * s) * r, y + (u * s + v * c) * r * aspect))
        return pts

    ink = lerp(deep, (26, 14, 60), 0.55)
    piece.shape(oval(0, 0.15, 1.0, 0.85), colour, ink, 0.9)
    piece.shape(oval(0, 0.42, 0.66, 0.42), lerp(colour, light, 0.75))
    piece.shape(oval(-0.34, -0.38, 0.46, 0.60), lerp(colour, deep, 0.55), ink, 0.7)
    piece.shape(oval(0.34, -0.38, 0.46, 0.60), lerp(colour, deep, 0.25), ink, 0.7)
    piece.shape(oval(0.0, 0.02, 0.14, 0.18, 6), lerp(light, (255, 236, 150), 0.6))


def raceme(piece, rng, deep, mid, light):
    """A hanging tail of pea flowers in whorls round its stalk: shaded ones behind and below, open
    pale ones on the lit side, closed buds at the point."""
    sway = rng.uniform(-0.05, 0.05)
    piece.line([(0.5, 1.0), (0.5 + sway, 0.5), (0.5, 0.02)], rgb("#5E6A3C"), 2.4)
    whorls = 25
    for layer, dark in ((0, 0.55), (1, 0.18), (2, 0.0)):
        for k in range(whorls):
            t = (k + 0.33 * layer) / whorls
            y = 0.965 - 0.94 * t
            half = 0.365 * (1 - t) ** 0.50 * (0.86 + 0.14 * math.sin(k * 2.1)) + 0.03
            spots = {0: (-0.95, -0.35, 0.35, 0.95), 1: (-0.70, 0.05, 0.72), 2: (-0.30, 0.34)}[layer]
            for u in spots:
                x = 0.5 + sway * math.sin(math.pi * t) + (u + rng.uniform(-0.16, 0.16)) * half
                r = 0.108 * (1 - 0.62 * t) * rng.uniform(0.82, 1.12)
                # Light from the upper left, a cool body to the right.
                glow = float(np.clip(0.55 - 0.42 * u + rng.uniform(-0.25, 0.2), 0, 1))
                colour = lerp(lerp(deep, mid, min(1.0, glow * 1.7)), light, max(0.0, glow - 0.55) * 1.1)
                colour = lerp(colour, lerp(deep, COOL, 0.3), dark)
                if t > 0.80:
                    piece.disc(x, y, r * 0.62, lerp(colour, deep, 0.35), lerp(deep, (26, 14, 60), 0.5))
                else:
                    pea(piece, x, y + rng.uniform(-0.008, 0.008), r, colour, deep, light, rng.uniform(-0.5, 0.5))


def pinnate(piece, rng, colour):
    """A drooping compound leaf: many slim leaflets, no two alike."""
    piece.line([(0.5, 0.0), (0.49, 0.45), (0.5, 0.86)], rgb("#5C6A34"), 3)
    for i in range(7):
        y = 0.13 + 0.112 * i
        for side in (-1, 1):
            leaf(piece, (0.5, y), math.pi / 2 - side * rng.uniform(0.85, 1.12), (0.44 - 0.030 * i) * rng.uniform(0.9, 1.06),
                 0.30, lerp(colour, (176, 190, 84), rng.uniform(0, 0.25)), curl=-side * rng.uniform(0.02, 0.2), edge=1.5)
    leaf(piece, (0.5, 0.80), math.pi / 2 + 0.1, 0.20, 0.36, colour)


def juniper(piece, rng):
    """A tuft of juniper: a few plump upright shoots, furred with overlapping short needles that
    are nearly black inside and pale at the points."""
    dark, mid, light = rgb("#173C3C"), rgb("#33715C"), rgb("#86B884")
    shoots = [(-0.90, 0.56, 0), (0.92, 0.54, 0), (-0.62, 0.74, 0), (0.60, 0.70, 0), (0.18, 0.95, 0), (-0.30, 0.90, 1),
              (0.36, 0.80, 1), (-0.72, 0.46, 1), (0.74, 0.44, 1), (0.0, 0.70, 2), (-0.40, 0.56, 2), (0.42, 0.52, 2),
              (-1.25, 0.34, 1), (1.25, 0.34, 1)]
    for turn, reach, near in shoots:
        a = math.pi / 2 + turn * rng.uniform(0.82, 0.98)
        tint = rng.uniform(-0.12, 0.12)
        pts = []
        for t in np.linspace(0, 1, 12):
            # Every shoot turns up to the light at its end.
            pts.append((0.5 + math.cos(a) * reach * 0.74 * t * (1.25 - 0.36 * t), 0.02 + reach * (math.sin(a) * t * 0.80 + 0.14 * t * t)))
        piece.line(pts[:8], rgb("#5A4636"), 4.5)
        count = int(50 * reach + 22)
        for k in range(count):
            # Painted from the tip down would hide the points: go up from the root.
            t = 0.10 + 0.90 * (k + rng.uniform(0, 0.8)) / count
            i = min(10, int(t * 11))
            x, y = pts[i][0] + (pts[i + 1][0] - pts[i][0]) * (t * 11 % 1), pts[i][1] + (pts[i + 1][1] - pts[i][1]) * (t * 11 % 1)
            head = math.atan2((pts[i + 1][1] - pts[i][1]) * piece.h, (pts[i + 1][0] - pts[i][0]) * piece.w)
            side = 1 if k % 2 else -1
            turn_ = rng.uniform(0.15, 0.95) * (1.1 - 0.6 * t)
            glow = float(np.clip(0.12 + 0.60 * t + 0.14 * near + tint - 0.10 * side * math.sin(head) + rng.uniform(-0.16, 0.16), 0, 1))
            colour = lerp(dark, mid, min(1.0, glow * 1.8)) if glow < 0.56 else lerp(mid, light, (glow - 0.56) * 1.9)
            leaf(piece, (x, y), head - side * turn_, rng.uniform(0.10, 0.155) * (1.12 - 0.35 * t), 0.36, colour, rows=4,
                 curl=side * 0.25, edge=0.7, veins=0, peak=0.35)


def floret(piece, x, y, size, turn, colour, deep, light, tilt=1.0):
    """Four round petals that overlap, each with its own light, and a small eye."""
    for p in range(4):
        a = turn + p * math.pi / 2
        # A petal that looks up is paler than one that looks down.
        tone = lerp(colour, light, 0.28 + 0.28 * math.sin(a)) if math.sin(a) > -0.3 else lerp(colour, deep, 0.30)
        pts = [(x, y)]
        for d, m in ((-0.80, 0.62), (-0.62, 0.92), (-0.30, 1.06), (0.0, 1.0), (0.30, 1.06), (0.62, 0.92), (0.80, 0.62)):
            pts.append((x + math.cos(a + d) * size * m, y + math.sin(a + d) * size * m * tilt))
        piece.shape(pts, tone, lerp(deep, COOL, 0.35), 1.1)
        inner = [(x + (px - x) * 0.55, y + (py - y) * 0.55) for px, py in pts]
        piece.shape(inner, lerp(tone, deep, 0.22))
        piece.line([(x, y), (x + math.cos(a) * size * 0.72, y + math.sin(a) * size * 0.72 * tilt)], lerp(tone, light, 0.4), 0.7)
    piece.disc(x, y, size * 0.15, lerp(light, (250, 240, 170), 0.6), lerp(deep, COOL, 0.3))


def florets(piece, rng, deep, mid, light):
    """The head of a hydrangea laid flat: whole flowers over a dark bed, lit from above, with an
    uneven edge of single flowers."""
    spots = []
    for i in range(96):
        a, r = i * 2.39996, 0.425 * math.sqrt((i + 0.5) / 96)
        spots.append((0.5 + math.cos(a) * r + rng.uniform(-0.010, 0.010), 0.5 + math.sin(a) * r + rng.uniform(-0.010, 0.010)))
    piece.disc(0.5, 0.5, 0.425, lerp(deep, COOL, 0.45))
    for k in rng.permutation(len(spots)):
        x, y = spots[k]
        high = float(np.clip(0.52 + (y - 0.5) * 1.05 - (x - 0.5) * 0.35 + rng.uniform(-0.22, 0.22), 0, 1))
        colour = lerp(deep, mid, high * 2) if high < 0.5 else lerp(mid, light, (high - 0.5) * 1.7)
        floret(piece, x, y, rng.uniform(0.052, 0.064), rng.uniform(0, math.pi / 2), colour, deep, light)


def tuft(piece, rng, deep, light):
    """A few flowers of a hydrangea head, for the outline of the ball."""
    for x, y in ((0.30, 0.30), (0.72, 0.32), (0.27, 0.70), (0.70, 0.72), (0.50, 0.50)):
        floret(piece, x, y, rng.uniform(0.20, 0.235), rng.uniform(0, math.pi / 2), lerp(deep, light, rng.uniform(0.3, 0.9)),
               deep, light)


def toothed(piece, colour, vein):
    """A broad toothed leaf: quilted between its veins, a lit half and a cool one."""
    def half(t):
        return 0.47 * math.sin(math.pi * min(1.0, t * 0.93 + 0.035)) ** 0.7 * (1.0 - 0.25 * t ** 3) if t < 1 else 0.0

    n = 44
    for i in range(n):
        a, b = i / n, (i + 1) / n
        for side in (-1, 1):
            for x0, x1, k in ((0, 0.35, 0), (0.35, 0.70, 1), (0.70, 1.0, 2)):
                base = lerp(colour, COOL, 0.30 - 0.06 * k) if side > 0 else lerp(colour, (222, 240, 150), 0.06 + 0.11 * k)
                # The veins climb outwards: the cloth of the leaf swells between them.
                quilt = 0.5 + 0.5 * math.cos((a - (x0 + x1) * 0.13) * math.tau * 8)
                tone = lerp(lerp(base, COOL, 0.16 * quilt), LIGHT, 0.12 * a)
                piece.shape([(0.5 + side * x0 * half(a), 0.05 + 0.93 * a), (0.5 + side * x1 * half(a), 0.05 + 0.93 * a),
                             (0.5 + side * x1 * half(b), 0.05 + 0.93 * b), (0.5 + side * x0 * half(b), 0.05 + 0.93 * b)], tone)
    for i in range(8):
        t = 0.07 + 0.105 * i
        for side in (-1, 1):
            end = min(0.985, t + 0.20)
            knee = (0.5 + side * half(t + 0.08) * 0.45, 0.05 + 0.93 * (t + 0.065))
            tip = (0.5 + side * half(end) * 0.90, 0.05 + 0.93 * end)
            piece.line([(0.5, 0.05 + 0.93 * t), knee, tip], lerp(vein, colour, 0.25), 1.6)
    piece.line([(0.5, 0.0), (0.5, 0.94)], vein, 3.6)
    for side in (-1, 1):
        rim = []
        for i in range(n + 1):
            t = i / n
            rim.append((0.5 + side * half(t) * (1.045 if i % 3 == 0 else 0.985), 0.05 + 0.93 * t - (0.008 if i % 3 == 0 else 0)))
        for i in range(0, n - 2, 3):  # teeth stand out of the edge
            piece.shape([rim[i], rim[i + 1], rim[i + 3], (0.5 + side * half((i + 2) / n) * 0.9, rim[i + 2][1])],
                        lerp(colour, COOL, 0.2) if side > 0 else lerp(colour, (222, 240, 150), 0.3))
        piece.line(rim, lerp(colour, INK, 0.58), 1.9)


def plume(piece, rng, deep, light):
    """A silky plume: hairs combed along a bowed spine, dense and dark at the heart."""
    ts = np.linspace(0, 1, 40)
    spine = [(0.30 + 0.45 * t ** 2.2, 0.97 * t - 0.08 * t ** 4) for t in ts]
    piece.line(spine, lerp(deep, INK, 0.25), 3.2)
    for layer, (count, long, tone) in enumerate([(120, 1.0, 0.0), (130, 0.90, 0.40), (100, 0.60, 0.80)]):
        for k in range(count):
            t = 0.20 + 0.78 * (k + rng.random()) / count
            i = min(38, int(t * 39))
            x, y = spine[i]
            ax, ay = spine[i + 1][0] - x, spine[i + 1][1] - y
            size = math.hypot(ax, ay)
            ax, ay = ax / size, ay / size
            side = 1 if k % 2 else -1
            length = 0.30 * long * math.sin(math.pi * min(1.0, (t - 0.16) / 0.86)) ** 0.55 * rng.uniform(0.45, 1.25)
            wide = rng.uniform(0.15, 0.75) if side > 0 else rng.uniform(0.12, 0.60)
            pts = []
            for s in np.linspace(0, 1, 6):
                # Hairs leave sideways, then the wind lays them along the spine.
                out = side * wide * length * (s ** 0.75) * 0.9
                pts.append((min(0.99, max(0.01, x + ax * length * s * 0.8 + ay * out + 0.05 * s * s * t)),
                            min(0.99, y + ay * length * s * 0.8 - ax * out - 0.07 * s * s * t)))
            piece.line(pts, lerp(deep, light, float(np.clip(tone + rng.uniform(-0.2, 0.25), 0, 1))), rng.uniform(1.6, 2.6))


def coin(piece, x, y, r, turn, colour, shade, squash):
    """A round poplar leaf with a short point: a lit rim, a cool half and a few veins."""
    aspect = piece.w / piece.h
    c, s = math.cos(turn), math.sin(turn)

    def place(a, k):
        point = 1 + 0.16 * math.exp(-((math.atan2(math.sin(a), math.cos(a)) / 0.35) ** 2))
        u, v = math.cos(a) * r * k * point, math.sin(a) * r * k * squash
        return (x + u * c - v * s, y + (u * s + v * c) * aspect)

    ring = [math.tau * i / 18 for i in range(18)]
    piece.shape([place(a, 1) for a in ring], lerp(colour, LIGHT, 0.36))
    piece.shape([place(a, 0.84) for a in ring], colour)
    # The lower half falls into shade, whichever way the leaf is turned.
    low = [place(a, 0.90) for a in ring if math.sin(a + turn) < 0.15]
    if len(low) > 2:
        piece.shape(sorted(low, key=lambda p: math.atan2(p[1] - y, p[0] - x) % math.tau), lerp(colour, shade, 0.34))
    piece.line([place(math.pi, 1.25), place(0, 0.85)], lerp(colour, LIGHT, 0.5), 0.9)
    for a in (0.8, -0.8, 1.7, -1.7):
        piece.line([place(math.pi, 0.25), place(a, 0.72)], lerp(colour, shade, 0.40), 0.6)
    piece.line([place(a, 1) for a in ring] + [place(0, 1)], lerp(colour, INK, 0.58), 1.1)


def coin_spray(piece, rng, colours, twig, shade):
    """A streaming spray of round leaves in three clumps along its twig: a dark layer behind, the
    big lit leaves in front, single coins at the end."""
    aspect = piece.w / piece.h
    spine = [(0.5 + 0.07 * math.sin(t * 4.2), 0.01 + 0.93 * t) for t in np.linspace(0, 1, 24)]
    piece.line(spine, twig, 3.4)
    clumps = [(0.20, 0.40, 1.0), (0.47, 0.37, 1.0), (0.74, 0.29, 0.88), (0.90, 0.13, 0.7)]
    for layer, (count, dark) in enumerate(((54, 0.46), (46, 0.14), (26, -0.12))):
        for k in range(count):
            at, wide, big = clumps[(0, 1, 2, 0, 1, 2, 1, 3)[k % 8]]
            a, d = rng.uniform(0, math.tau), math.sqrt(rng.random()) * (1.0, 0.92, 0.72)[layer]
            x0, y0 = spine[int(at * 23)]
            r = rng.uniform(0.058, 0.086) * big * (0.95, 1.0, 1.08)[layer]
            x = min(1 - r * 1.2, max(r * 1.2, x0 + math.cos(a) * d * wide))
            y = min(1 - r * 1.2 * aspect, max(r * 1.2 * aspect, y0 + math.sin(a) * d * wide * 0.80 * aspect + 0.012 * layer))
            colour = lerp(colours[rng.integers(0, len(colours))], shade, max(0.0, dark))
            # Leaves low in their clump are darker.
            colour = lerp(colour, shade, 0.20 * max(0.0, -math.sin(a) * d))
            colour = lerp(colour, LIGHT, max(0.0, -dark) + 0.10 * max(0.0, math.sin(a) * d))
            if layer == 0 and k % 3 == 0:
                piece.line([(x0, y0 - 0.05), (x, y)], twig, 1.4)
            coin(piece, x, y, r, rng.uniform(-0.6, 3.7), colour, shade, rng.uniform(0.62, 1.0))


def almond_sprig(piece, rng):
    """A twig of slim leaves that spring from it in whorls, with buds and three open flowers."""
    aspect = piece.w / piece.h
    twig = rgb("#77604E")
    spine = [(0.5 + 0.05 * math.sin(t * 6), 0.01 + 0.80 * t) for t in np.linspace(0, 1, 16)]
    greens = [rgb("#6E7F4C"), rgb("#87986A"), rgb("#A3AE8C"), rgb("#5F7044")]
    for layer, count, dark in ((0, 20, 0.34), (1, 20, 0.0)):
        for k in range(count):
            t = (k + rng.uniform(0, 0.7)) / count
            x, y = spine[min(15, int(t * 15))]
            side = 1 if k % 2 else -1
            angle = math.pi / 2 - side * rng.uniform(0.25, 1.35) * (1 - 0.40 * t)
            leaf(piece, (x, y), angle, rng.uniform(0.28, 0.43) * (1 - 0.2 * t), 0.25,
                 lerp(greens[rng.integers(0, 4)], COOL, dark), curl=rng.uniform(-0.16, 0.16), edge=1.3, veins=3)
        piece.line(spine, twig, 4.0)
    for k, (t, dx) in enumerate(((0.25, 0.20), (0.42, -0.21), (0.58, 0.10), (0.72, -0.12), (0.88, 0.12), (0.99, -0.02), (0.12, -0.17), (0.34, -0.03))):
        x, y = spine[min(15, int(t * 15))]
        piece.line([(x, y), (x + dx, y + 0.05)], twig, 1.6)
        x, y = x + dx, y + 0.05
        if k in (3, 5, 6):  # buds
            leaf(piece, (x, y), math.pi / 2 - dx * 3, 0.13, 0.62, rgb("#E9AFBA"), rows=5, veins=0, edge=1.3)
            continue
        r = rng.uniform(0.105, 0.132)
        for j in range(5):
            a = math.tau * j / 5 + k
            pts = [(x, y)]
            for d, m in ((-0.62, 0.72), (-0.34, 1.0), (0.0, 0.94), (0.34, 1.0), (0.62, 0.72)):
                pts.append((x + math.cos(a + d) * r * m, y + math.sin(a + d) * r * m * aspect))
            piece.shape(pts, lerp(rgb("#FDF3F0"), rgb("#E3C3CC"), 0.45 * max(0.0, -math.sin(a))), rgb("#A07872"), 1.1)
            piece.line([(x, y), (x + math.cos(a) * r * 0.6, y + math.sin(a) * r * 0.6 * aspect)], rgb("#EDB4C0"), 2.2)
        piece.disc(x, y, r * 0.22, rgb("#C8647C"))


def small_sprig(piece, rng, colours, twig):
    """Rounded glossy leaves on a short twig (persimmon)."""
    piece.line([(0.5, 0.0), (0.51, 0.35), (0.49, 0.62)], twig, 3.6)
    for k, (y, turn, size) in enumerate([(0.12, 1.15, 0.40), (0.18, -1.10, 0.44), (0.32, 0.85, 0.44), (0.38, -0.80, 0.42),
                                         (0.50, 0.42, 0.42), (0.52, -0.38, 0.40), (0.58, 0.02, 0.40)]):
        leaf(piece, (0.5, y), math.pi / 2 - turn, size, 0.56, colours[k % len(colours)], curl=rng.uniform(-0.15, 0.15),
             peak=0.52, edge=1.9, veins=4)


def thorn_spray(piece, rng, greens, shade, twig):
    """A flat cushion of thorn leaves: a crooked twig that forks low, a dark heart, small round
    leaves in lumps that catch the light on their upper side, spines that stand out of the edge."""
    aspect = piece.w / piece.h
    arms = []
    for turn, reach in ((1.28, 0.47), (-1.28, 0.47), (0.80, 0.42), (-0.80, 0.42), (0.28, 0.36), (-0.30, 0.37)):
        a = math.pi / 2 - turn
        pts = [(0.5, 0.0)]
        for t in (0.35, 0.7, 1.0):
            pts.append((0.5 + math.cos(a) * reach * t + rng.uniform(-0.015, 0.015),
                        (0.10 * t + math.sin(a) * reach * t) * aspect * 0.94 + rng.uniform(-0.02, 0.02)))
        piece.line(pts, twig, 2.6)
        arms.append(pts)
    for pts in arms:
        for k in (1, 2, 3):
            x, y = pts[k]
            a = rng.uniform(0.2, math.pi - 0.2)
            piece.line([(x, y), (x + math.cos(a) * 0.07, y + math.sin(a) * 0.07 * aspect)], lerp(twig, INK, 0.25), 1.6)
    lumps = [(x, y, r) for pts in arms for (x, y), r in ((pts[1], 0.075), (pts[2], 0.085), (pts[3], 0.062))]
    for layer, (count, dark) in enumerate(((10, 0.62), (9, 0.26), (6, 0.0))):
        for x0, y0, wide in lumps:
            for _ in range(count):
                a, d = rng.uniform(0, math.tau), math.sqrt(rng.random()) * wide * (1.0, 0.95, 0.75)[layer]
                x, y = x0 + math.cos(a) * d, y0 + (math.sin(a) * d + 0.012 * layer) * aspect
                size = rng.uniform(0.050, 0.070)
                turn = rng.uniform(-0.3, math.pi + 0.3)
                if not (0.02 < x < 0.98 and 0.03 < y < 0.97):
                    continue
                colour = lerp(greens[rng.integers(0, len(greens))], shade, max(0.0, dark + 0.22 * max(0.0, -math.sin(a))))
                colour = own_tone(colour, (x, y), 1.2)
                leaf(piece, (x - math.cos(turn) * size * 0.5, max(0.01, y - math.sin(turn) * size * 0.5 * aspect)), turn, size, 0.66,
                     colour, rows=4, veins=0, edge=0.6, peak=0.55, shade=0.24)


def thorn_twig(piece, rng, colour):
    """A bare crooked twig with long spines."""
    pts = [(0.5 + 0.10 * math.sin(t * 9.0 + 0.6) * (1 - t * 0.4), 0.98 * t) for t in np.linspace(0, 1, 14)]
    aspect = piece.w / piece.h
    for k in range(1, 13):
        x, y = pts[k]
        side = 1 if k % 2 else -1
        long = rng.uniform(0.28, 0.42) * (1 - 0.4 * k / 13)
        tip = (x + side * long, y + long * 0.75 * aspect)
        piece.shape([(x, y - 0.018), tip, (x, y + 0.018)], lerp(colour, LIGHT, 0.12 if side < 0 else 0.0), lerp(colour, INK, 0.6), 0.7)
    for i in range(13):
        w = 6.0 * (1 - 0.75 * i / 13)
        piece.line(pts[i : i + 2], lerp(colour, INK, 0.45), w)
        piece.line([(x - 0.02, y) for x, y in pts[i : i + 2]], lerp(colour, LIGHT, 0.22), w * 0.45)


# --- geometry ------------------------------------------------------------------------------

def area(plant):
    """Surface of the leaf cards in square metres."""
    v = np.asarray(plant.leaves.v)
    total = 0.0
    for f in plant.leaves.f:
        for i in range(1, len(f) - 1):
            total += 0.5 * np.linalg.norm(np.cross(v[f[i]] - v[f[0]], v[f[i + 1]] - v[f[0]]))
    return total


def along(path, t):
    """Point and direction of the polyline `path` at the share `t`."""
    path = np.asarray(path)
    k = min(max(t, 0.0), 0.9999) * (len(path) - 1)
    i = int(k)
    return path[i] + (path[i + 1] - path[i]) * (k - i), unit(path[i + 1] - path[i])


def sideways(rng, grow, lean=0.5):
    """The width axis of a card that grows along `grow`: flat to the sky, tilted by chance."""
    return unit(np.cross(UP, grow) + UP * rng.uniform(-lean, lean) + rng.normal(0, 0.15, 3))


def cool(tone):
    """A random tone among those that storybook_leaves.gdshader keeps cool: it warms some sprays by
    fract(tone * 7), which turns blue and violet petals grey and pink."""
    return (math.floor(tone * 6.999) + 0.72 + 0.24 * (tone * 31 % 1.0)) / 7.0


def trimmed(plant, piece, path, width, side, tone, outline, share=0.6, normal=UP, openness=None):
    """A card cut to what is painted on it: `outline` lists (v, u from, u to) from the root of the
    picture up. The same leaves for a third to two thirds less empty surface to draw."""
    path = np.asarray(path)
    knots = np.linspace(0, 1, len(path))
    points, normals, uvs = [], [], []
    for v, left, right in outline:
        at = np.array([np.interp(v, knots, path[:, i]) for i in range(3)])
        way = unit(np.array([np.interp(min(1, v + 0.05), knots, path[:, i]) - np.interp(max(0, v - 0.05), knots, path[:, i])
                             for i in range(3)]))
        across = unit(side - way * np.dot(side, way))
        face = np.cross(across, way)
        face = face if np.dot(face, normal) >= 0 else -face
        points.append([at + across * width * (u - 0.5) for u in (left, right)])
        normals.append([unit(face * 0.6 + UP * 0.6 + across * (u - 0.5) * 0.3) for u in (left, right)])
        uvs.append([(left, v), (right, v)])
    plant.grid(piece, points, normals, uvs, tone, share, openness)


def upright(grow):
    """The width axis that stands a card up, so that from the side it shows its whole face."""
    return unit(UP - grow * grow[2] + np.array([1e-3, 0, 0]))


def spike(mesh, root, way, length, radius, colour, metres=0.8):
    """A spine of the wood itself: three faces on the bark mesh. `colour` is the vertex colour of
    the limb it grows from, so that it sways with it."""
    way = unit(way)
    a = unit(np.cross(way, UP if abs(way[2]) < 0.9 else np.array([1.0, 0, 0])))
    b = np.cross(way, a)
    ring = [a * math.cos(k * math.tau / 3) + b * math.sin(k * math.tau / 3) for k in range(3)]
    verts, normals, uvs, faces = [], [], [], []
    for k in range(3):
        p, q = ring[k], ring[(k + 1) % 3]
        verts += [root + p * radius, root + q * radius, root + way * length]
        normals += [unit(p), unit(q), unit(p + q)]
        uvs += [(0.1 * k, 0.2), (0.1 * k + radius * 1.7 / metres, 0.2), (0.1 * k + radius / metres, 0.2 + length / (2 * metres))]
        faces.append((3 * k, 3 * k + 1, 3 * k + 2))
    mesh.add(verts, normals, uvs, [colour] * 9, faces)


def curve_through(points, count):
    """Catmull-Rom through `points`: `count` + 1 points of a smooth limb."""
    p = np.asarray(points, float)
    p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for s in np.linspace(0, len(p) - 3, count + 1):
        i = min(int(s), len(p) - 4)
        t = s - i
        a, b, c, d = p[i : i + 4]
        out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out)
