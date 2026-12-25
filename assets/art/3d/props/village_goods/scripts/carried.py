"""What the villagers carry: before the belly, on the right shoulder, hanging from the hand."""

import math

import numpy as np

from shapes import TAU, Solid, curve, loop

PINE, OAK, OLD, DARK = "#F2D3A4", "#C99B6B", "#B39878", "#8A6A4C"
TWINE = "#E6D2A8"


def _crate(s: Solid, wide, deep, tall, slats, colour=PINE):
    """Low slatted box of boards nailed on four corner posts, longer boards as handles."""
    w, d = wide / 2, deep / 2
    for z in np.linspace(-d + 0.045, d - 0.045, 4):
        s.board((-w + 0.012, 0.012, z), (w - 0.012, 0.012, z), deep / 4 - 0.012, 0.014, colour=colour, rings=0)
    for x in (-1, 1):
        for z in (-1, 1):
            s.board((x * (w - 0.026), 0.012, z * (d - 0.026)), (x * (w - 0.026), tall + 0.012, z * (d - 0.026)),
                    0.032, 0.032, "board", up=(0, 0, 1), colour=OAK, rings=0)
    step = (tall - 0.012) / slats
    for k in range(slats):
        y = 0.020 + step * (k + 0.5)
        for z in (-1, 1):
            s.board((-w - 0.004, y, z * (d - 0.004)), (w + 0.004, y, z * (d - 0.004)), step - 0.012, 0.013,
                    up=(0, 0, z), colour=colour, rings=1)
        for x in (-1, 1):
            s.board((x * (w - 0.004), y, -d + 0.008), (x * (w - 0.004), y, d - 0.008), step - 0.012, 0.013,
                    up=(x, 0, 0), colour=colour, rings=0)
    if s.near(0):  # nail heads
        for x in (-1, 1):
            for z in (-1, 1):
                for k in range(slats):
                    y = 0.020 + step * (k + 0.5)
                    s.blob((x * (w - 0.026), y, z * (d + 0.004)), (0.011, 0.011, 0.007), "iron", sides=4, rows=3)


def _leaves(s: Solid, at, count, length, colour, width=0.02, lean=0.6, heading=None):
    """Tuft of strap leaves from one point, arching outwards."""
    for k in range(s.n(count, 2)):
        a = (TAU * k / count + s.rng.uniform(-0.5, 0.5)) if heading is None else heading + s.rng.uniform(-0.6, 0.6)
        far = length * s.rng.uniform(0.75, 1.15)
        out = np.array([math.cos(a), 0, math.sin(a)])
        side = np.array([-math.sin(a), 0, math.cos(a)])
        rows = []
        for t, w in ((0, 0.25), (0.55, 1.0), (1.0, 0.12)):
            rise = far * (t * (1 - lean * t * 0.9))
            middle = np.array(at) + out * far * lean * t ** 1.3 + np.array([0, rise, 0])
            rows.append([middle - side * width * w / 2, middle - np.array([0, width * 0.22 * w, 0]),
                         middle + side * width * w / 2])
        s.sheet(rows, 0.003, "plain", colour, (0.3, 0.3), [[1, 0.75, 1]] * 3)


def crate_fish(s: Solid):
    _crate(s, 0.46, 0.30, 0.105, 2)
    for k in range(s.n(7, 3)):  # wet fern under the fish
        x, z = (-1) ** k * s.rng.uniform(0.15, 0.18), (k / 6 - 0.5) * 0.19
        _leaves(s, (x, 0.055, z), 2, 0.07, "#7F9A4E", 0.024, 0.9, heading=0 if x < 0 else math.pi)
    s.slab(0.40, 0.045, 0.25, "straw", "straw", "#A9A57A")
    layers = ((0.070, 4, 1), (0.094, 4, -1), (0.120, 3, 1))
    for y, count, way in layers:
        for k in range(count):
            z = (k - (count - 1) / 2) * 0.052 + s.rng.uniform(-0.006, 0.006)
            turn = way * (1 if k % 3 else -1)
            with s.at(s.rng.uniform(-0.025, 0.025), y + s.rng.uniform(-0.004, 0.006), z,
                      yaw=(0 if turn > 0 else 180) + s.rng.uniform(-11, 11), roll=s.rng.uniform(-3, 3)):
                with s.at(pitch=s.rng.choice((-1, 1)) * s.rng.uniform(48, 74)):
                    s.fish(s.rng.uniform(0.29, 0.345), int(s.rng.random() < 0.18), s.rng.uniform(-0.4, 0.4), 1.15)


def _turnip(s: Solid, at, size, roll):
    with s.at(*at, yaw=s.rng.uniform(0, 360), roll=roll):
        profile = [(0, -0.95), (0.05, -0.78), (0.20, -0.52), (0.44, -0.24), (0.52, 0.04), (0.42, 0.28), (0.14, 0.40), (0, 0.40)]
        tints = ["#EFE3C6", "#EFE3C6", "#F4E9D0", "#F6ECD6", "#E6B9C0", "#A9567E", "#8E4570", "#7E8A4A"]
        s.lathe([(r * size, y * size) for r, y in profile], "plain", 9, "#FFFFFF", 1, wobble=0.10, tints=tints)
        _leaves(s, (0, size * 0.36, 0), 2 + (size > 0.105), size * 1.25, "#8FAE52", size * 0.32, 0.7)


def _carrot(s: Solid, at, length, yaw, pitch):
    with s.at(*at, yaw=yaw, pitch=pitch):
        path = curve([(0, 0, 0), (0.004, 0.003, length * 0.5), (0, 0, length)], 5)
        s.tube(path, [0.021, 0.022, 0.016, 0.009, 0.002], "plain", 7, "#F08A35", 0.4, "plain", wobble=0.10)
        with s.at(z=0.0, pitch=-100):
            _leaves(s, (0, 0, 0), 2, 0.085, "#7FA046", 0.026, 0.5)


def crate_roots(s: Solid):
    _crate(s, 0.44, 0.30, 0.15, 2, "#DDB98A")
    s.slab(0.39, 0.075, 0.25, "straw", "straw", "#8C7450")
    for x, y, z, size, roll in ((-0.135, 0.125, -0.06, 0.105, 60), (-0.13, 0.13, 0.055, 0.115, -70),
                                (-0.04, 0.125, -0.075, 0.10, 95), (-0.03, 0.135, 0.02, 0.11, 35),
                                (-0.085, 0.185, 0.0, 0.10, -40)):
        _turnip(s, (x, y, z), size, roll)
    for x, y, z, length, yaw, pitch in (
            (0.055, 0.105, -0.10, 0.19, 8, 0), (0.095, 0.108, -0.09, 0.20, -6, 0), (0.135, 0.105, -0.10, 0.18, 4, 0),
            (0.17, 0.108, -0.095, 0.19, -3, 0), (0.075, 0.138, -0.11, 0.20, -7, 0), (0.115, 0.140, -0.10, 0.19, 9, 0),
            (0.155, 0.138, -0.105, 0.20, 2, 0), (0.098, 0.168, -0.10, 0.20, 13, 2), (0.138, 0.168, -0.11, 0.18, -10, 2)):
        _carrot(s, (x, y, z), length, yaw, pitch)


def _basket(s: Solid, wide, deep, tall, foot=0.8, colour="#F4D6A8", rim=0.013, sides=24, around=3, floor=0.35):
    """Woven wall with a thick plaited rim; the inside is hollow down to `floor` of the height."""
    w, d = wide / 2, deep / 2
    k = d / w
    bottom = floor * tall
    profile = [(0, 0), (w * foot, 0), (w * (foot * 0.5 + 0.47), tall * 0.35), (w * 0.985, tall * 0.72),
               (w, tall), (w - 0.014, tall), (w * 0.93, bottom), (0, bottom)]
    s.lathe(profile, "wicker", sides, colour, around, deep=k, flutes=0.012)
    ring = loop((0, tall, 0), w - 0.004, d - 0.004, s.n(24, 10))
    s.tube(ring, rim, "rope", 7, "#C98F5C", 0.45, None)  # plaited rim
    s.tube(loop((0, 0.010, 0), w * foot + 0.004, d * foot + 0.004, s.n(16, 8)), 0.010, "wicker", 5, "#C99A66", 0.35, None)


def _side_handles(s: Solid, wide, tall):
    for x in (-1, 1):
        path = curve([(x * (wide / 2 - 0.012), tall - 0.03, -0.065), (x * (wide / 2 + 0.012), tall + 0.035, -0.045),
                      (x * (wide / 2 + 0.018), tall + 0.05, 0), (x * (wide / 2 + 0.012), tall + 0.035, 0.045),
                      (x * (wide / 2 - 0.012), tall - 0.03, 0.065)], s.n(9, 4))
        s.tube(path, 0.011, "rope", 6, "#D9A870", 0.4, None)


def _folded(s: Solid, at, size, colour, yaw=0.0, roll=0.0, layers=3):
    """Cloth folded in layers: rounded at the fold, open and uneven at the front."""
    wide, tall, deep = size
    with s.at(*at, yaw=yaw, roll=roll):
        t = tall / layers
        for k in range(layers):
            y, off = t * (k + 0.5), s.rng.uniform(-0.008, 0.008)
            path = [(x * wide / 2, y + s.rng.uniform(-0.003, 0.003), off) for x in np.linspace(-1, 1, s.n(4, 2))]
            s.tube(path, deep / 2, "linen", 10, colour, 0.8, "linen", flat=t / deep * 1.12, wobble=0.06,
                   section=lambda a: 1 / max(abs(math.cos(a)), abs(math.sin(a)) * 0.97, 0.75) ** 0.75)


def basket_laundry(s: Solid):
    _basket(s, 0.46, 0.33, 0.19, 0.78, floor=0.45)
    _side_handles(s, 0.46, 0.19)
    _folded(s, (-0.095, 0.115, -0.01), (0.17, 0.10, 0.20), "#F2E9D6", 6, 3, 3)
    _folded(s, (0.095, 0.115, -0.02), (0.17, 0.085, 0.19), "#8FAABF", -5, -4, 3)
    _folded(s, (-0.045, 0.212, -0.02), (0.21, 0.060, 0.17), "#C4694E", 14, 2, 2)
    m, k = s.n(12, 6), s.n(9, 5)  # the last shirt hangs over the front rim
    rows = []
    for i in range(m):
        t = i / (m - 1)
        line = np.array([(0.03, 0.282, -0.09), (0.05, 0.286, 0.02), (0.05, 0.250, 0.135), (0.05, 0.195, 0.186), (0.055, 0.10, 0.197)])
        c = curve(line, m)[i]
        rows.append([c + np.array([(j / (k - 1) - 0.5) * (0.22 + 0.03 * t),
                                   0.010 * math.sin(j * 1.9 + 2 * t) * (0.4 + t) - 0.05 * (abs(j / (k - 1) - 0.5) * 2) ** 3 * (1 - t),
                                   0.012 * math.sin(j * 2.3) * t]) for j in range(k)])
    s.sheet(rows, 0.008, "linen", "#EAD9A6", (0.4, 0.6))


def _loaf(s: Solid, at, length, thick, yaw, roll=0.0):
    with s.at(*at, yaw=yaw, roll=roll):
        x = np.linspace(-0.5, 0.5, s.n(8, 4))
        path = np.stack([x * length, 0.010 * (1 - (2 * x) ** 2), 0 * x], 1)
        s.tube(path, thick * np.sqrt(np.clip(1.06 - (2 * x) ** 2, 0.12, 1)), "bread", 9, "#FFFFFF", length * 1.02,
               "round", flat=0.8, wobble=0.10)


def basket_bread(s: Solid):
    _basket(s, 0.44, 0.33, 0.13, 0.76, "#EFC78F", floor=0.4)
    _side_handles(s, 0.44, 0.13)
    m, k = s.n(27, 11), 4  # linen all around the rim
    rows = []
    for a in np.linspace(0, TAU, m):
        wave = 0.008 * math.sin(a * 7) + 0.006 * math.sin(a * 4 + 1)
        rows.append([(math.cos(a) * 0.22 * q, y + wave * g, math.sin(a) * 0.165 * q)
                     for q, y, g in ((0.62, 0.075, 0), (0.93, 0.125, 0.3), (1.05, 0.150, 0.6), (1.10, 0.105 + 0.015 * math.sin(a * 5), 1.6))])
    s.sheet(rows, 0.006, "linen", "#F3E8D0", (0.3, 0.9))
    _loaf(s, (-0.06, 0.125, -0.055), 0.29, 0.050, 12)
    _loaf(s, (0.05, 0.125, 0.055), 0.30, 0.050, 8)
    _loaf(s, (0.02, 0.185, -0.01), 0.31, 0.048, -16, 4)
    for x, y, z, size in ((-0.125, 0.135, 0.07, 0.125), (0.135, 0.135, -0.065, 0.12), (-0.125, 0.185, -0.01, 0.11)):
        s.blob((x, y, z), (size, size * 0.66, size), "bread", "#FFFFFF", 11, 6, 0.10, roll=s.rng.uniform(-12, 12))


def _billet(s: Solid, start, end, radius, spin, split=True):
    """Firewood: a quarter of a log, bark outside and pale split faces, or a whole branch."""
    if not split:
        s.tube(curve([start, (np.array(start) + end) / 2 + [0, s.rng.uniform(-0.006, 0.006), 0], end], 3), radius, "bark",
               8, "#E8D2BC", 0.8, "ring_b", wobble=0.12)
        return
    start, end = np.array(start, float), np.array(end, float)
    arc = [math.radians(q) for q in np.linspace(-52, 52, 4 if s.near(0) else 3)]
    outline = [(0.0, -0.45)] + [(math.sin(a) * 0.95, math.cos(a) * 0.95 - 0.45) for a in arc]
    c, d = math.cos(spin), math.sin(spin)
    along = (end - start) / np.linalg.norm(end - start)
    side = np.cross((0, 1, 0), along)
    over = np.cross(along, side)
    rows = []
    for t in (0, 1) if s.level == 2 else (0, 0.5, 1):
        q = start + (end - start) * t
        g = radius * 1.35 * s.rng.uniform(0.92, 1.06)
        rows.append([q + side * (a * c - b * d) * g + over * (a * d + b * c) * g for a, b in outline])
    rows = np.array(rows)
    count = len(outline)
    window = s._row("wood")
    tone, bark = s.shade("#EFCB97"), s.shade("#E2CBB4")
    ts = np.linspace(0.05, 0.6, len(rows))
    faces, uvs, cols, verts = [], [], [], []
    for j in range(count):  # each long face has its own corners: two of wood, the rest of bark
        i = (j + 1) % count
        wood = j == 0 or i == 0
        for r in range(len(rows) - 1):
            b = len(verts)
            verts += [rows[r][j], rows[r][i], rows[r + 1][i], rows[r + 1][j]]
            cols += [tone if wood else bark] * 4
            faces.append([b, b + 1, b + 2, b + 3])
            v = (0.1, 0.9) if wood else ((j - 1) / 8 + 0.2, j / 8 + 0.2)
            cell, w = ("wood", window) if wood else ("bark", (0, 0, 1, 1))
            uvs.append([s._uv(cell, w, ts[r], v[0]), s._uv(cell, w, ts[r], v[1]),
                        s._uv(cell, w, ts[r + 1], v[1]), s._uv(cell, w, ts[r + 1], v[0])])
    for r, order in ((0, -1), (-1, 1)):
        b = len(verts)
        verts += list(rows[r])
        cols += [s.shade("#FFFFFF")] * count
        faces.append([b + q for q in range(count)][::order])
        uvs.append([s._uv("ring_a", (0, 0, 1, 1), 0.5 + a * 0.42, 0.5 - (q + 0.45) * 0.42) for a, q in outline][::order])
    s.part(verts, faces, uvs, cols)


def firewood_armful(s: Solid):
    rows = ((0.045, (-0.105, -0.035, 0.035, 0.105)), (0.108, (-0.115, -0.04, 0.035, 0.11)), (0.168, (-0.07, 0.0, 0.075)), (0.222, (-0.03, 0.045)))
    k = 0
    for y, places in rows:
        for z in places:
            half = 0.225 + s.rng.uniform(-0.022, 0.02)
            shift, tilt = s.rng.uniform(-0.02, 0.02), s.rng.uniform(-0.012, 0.012)
            _billet(s, (-half + shift, y + tilt / 2, z - tilt), (half + shift, y - tilt / 2, z + tilt),
                    s.rng.uniform(0.036, 0.040), s.rng.uniform(0, TAU), k % 4 != 1)
            k += 1
    for x in (-0.105, 0.10):
        path = curve([(x, 0.006, -0.10), (x, 0.03, -0.155), (x, 0.11, -0.160), (x, 0.20, -0.112), (x, 0.262, -0.03),
                      (x, 0.262, 0.045), (x, 0.205, 0.118), (x, 0.11, 0.158), (x, 0.03, 0.150), (x, 0.004, 0.10), (x, 0.0, 0), (x, 0.006, -0.10)], s.n(26, 12))
        s.rope(path, 0.0085)
        if s.near(0):
            for way in (-1, 1):
                s.rope(curve([(x, 0.268, 0.01), (x + way * 0.03, 0.285, 0.03), (x + way * 0.05, 0.262, 0.055)], 5), 0.007)
            s.blob((x, 0.270, 0.01), (0.034, 0.026, 0.034), "rope", TWINE, 6, 4)


def _cross_tie(s: Solid, wide, tall, deep, y=0.0, radius=0.004, bow=True):
    """String around a flat bundle, both ways, with a bow on top."""
    e = 0.004
    w, d, t = wide / 2 + e, deep / 2 + e, y + tall + e
    s.rope([(-w, y - e, 0), (-w, t, 0), (w, t, 0), (w, y - e, 0), (-w, y - e, 0)], radius)
    s.rope([(0, y - e, -d), (0, t, -d), (0, t, d), (0, y - e, d), (0, y - e, -d)], radius)
    if bow and s.near(1):
        for way in (-1, 1):
            s.rope(curve([(0, t, 0), (way * 0.035, t + 0.014, 0.018), (way * 0.045, t + 0.006, -0.008), (0, t + 0.002, 0)], s.n(7, 4)), radius)
            s.rope(curve([(0, t, 0), (way * 0.018, t + 0.008, 0.03), (way * 0.03, t, 0.055)], 4), radius)


def paper_stack(s: Solid):
    y = 0.0
    for k, (tall, tone) in enumerate(((0.066, "#F4E6C4"), (0.060, "#EAD5A8"), (0.068, "#F7ECD2"))):
        with s.at(s.rng.uniform(-0.008, 0.008), y, s.rng.uniform(-0.006, 0.006), yaw=(4, -5, 3)[k]):
            parts = 3 if s.near(1) else 1  # quires that do not quite line up
            for q in range(parts):
                with s.at(s.rng.uniform(-0.004, 0.004), tall * q / parts, s.rng.uniform(-0.004, 0.004), yaw=s.rng.uniform(-1, 1)):
                    s.slab(0.37, tall / parts, 0.27, "pages", "linen", tone, worn=0.002)
            _cross_tie(s, 0.374, tall, 0.274, 0, 0.0038, k == 2)
        y += tall + 0.006
    rows = []  # a loose sheet slipping out on top, its corner curled
    for i in range(s.n(5, 3)):
        a = i / (s.n(5, 3) - 1)
        rows.append([((b - 0.5) * 0.30, 0.008 + 0.05 * max(0, a + b - 1.35) ** 1.5, (a - 0.5) * 0.21) for b in np.linspace(0, 1, 5)])
    with s.at(0.035, y - 0.006, 0.02, yaw=-13):
        s.sheet(rows, 0.0025, "linen", "#FFF6DF", (0.4, 0.3))


def _book(s: Solid, wide, tall, deep, colour, y, yaw, shift=(0, 0)):
    """Spine at the back (-Z side is hidden): boards, pages set back, rounded spine with bands."""
    with s.at(shift[0], y, shift[1], yaw=yaw):
        t = 0.008
        s.slab(wide, t, deep, "leather", "cover", colour, worn=0.003)
        with s.at(0, tall - t):
            s.slab(wide, t, deep, "leather", "cover", colour, worn=0.003)
        with s.at(0, t, -0.004):
            s.slab(wide - 0.016, tall - 2 * t, deep - 0.012, "pages", "pages", "#F6E8C8", worn=0.001)
        path = [(x * wide / 2, tall / 2, deep / 2 - 0.004) for x in np.linspace(-1, 1, 2)]
        s.tube(path, tall / 2, "leather", 10, colour, 0.5, "leather", flat=1.0)
        if s.near(1):
            for x in (-0.33, -0.11, 0.11, 0.33):
                s.tube([(x * wide - 0.005, tall / 2, deep / 2 - 0.003), (x * wide + 0.005, tall / 2, deep / 2 - 0.003)],
                       tall / 2 + 0.003, "leather", 10, "#D9A64A", 0.5, "leather")


def book_stack(s: Solid):
    y = 0.0
    for wide, tall, deep, colour, yaw in ((0.38, 0.062, 0.27, "#8A3B2C", 0), (0.36, 0.045, 0.26, "#4F6B4A", -4),
                                          (0.34, 0.055, 0.25, "#A8743A", 5), (0.35, 0.040, 0.24, "#3F5673", -2), (0.29, 0.050, 0.21, "#6E3550", 8)):
        _book(s, wide, tall, deep, colour, y, yaw, (s.rng.uniform(-0.008, 0.008), s.rng.uniform(-0.006, 0.006)))
        y += tall
    # The strap goes round the whole pile.
    for x in (-0.085, 0.085):
        path = curve([(x, -0.004, -0.10), (x, 0.0, -0.140), (x, 0.13, -0.139), (x, 0.235, -0.112), (x, y + 0.004, -0.06),
                      (x, y + 0.004, 0.07), (x, 0.235, 0.135), (x, 0.13, 0.160), (x, 0.0, 0.166), (x, -0.004, 0.12), (x, -0.004, -0.10)], s.n(24, 12))
        s.tube(path, 0.0085, "leather", 5, "#B07A48", 0.5, None, flat=0.45)


def _rough_block(s: Solid, wide, tall, deep, cell, colour, chip=0.012, cuts=4, window=None, tints=None):
    """Block standing on y=0 with chipped edges and faces that are not quite flat."""
    from mathutils import Vector, noise

    k = max(2, round(cuts * s.detail) + 1)
    ring = [(-1 + 2 * j / k, -1) for j in range(k)] + [(1, -1 + 2 * j / k) for j in range(k)]
    ring += [(1 - 2 * j / k, 1) for j in range(k)] + [(-1, 1 - 2 * j / k) for j in range(k)]
    seed = s.rng.uniform(0, 99)
    levels = [0, *np.linspace(0.06, 0.94, k), 1]
    rows = []
    for t in levels:
        inset = chip if t in (0, 1) else 0
        row = []
        for x, z in ring:
            corner = abs(x) > 0.99 and abs(z) > 0.99
            q = Vector((x * 1.7, t * 3 + seed, z * 1.7))
            cut = inset * (1 + 1.4 * noise.noise(q * 2)) + (chip * (1.1 + noise.noise(q * 1.5)) if corner else 0)
            cut += chip * 0.35 * noise.noise(q)
            px, pz = x * wide / 2, z * deep / 2
            row.append((px - math.copysign(cut, x) * (abs(x) > 0.99), t * tall + chip * 0.4 * noise.noise(q * 1.3) * (t > 0),
                        pz - math.copysign(cut, z) * (abs(z) > 0.99)))
        rows.append(row)
    for t, spot in ((1, -1), (0, 0)):  # close the two faces with a middle point
        middle = [(0, t * tall, 0)] * len(ring)
        rows.insert(len(rows) if t else 0, middle)
    count = len(ring)
    us = [1.0, *[1 - 0.12 - 0.76 * t for t in levels], 0.0]
    vs = [j * 2 / count for j in range(count + 1)]
    s._across(np.array(rows), cell, us, vs, s.shade(colour) if tints is None else tints(rows))


def ice_block(s: Solid):
    m, k = s.n(9, 5), s.n(11, 6)  # wet sacking under it, its edges turned up
    rows = []
    for i in range(m):
        z = (i / (m - 1) - 0.5) * 2
        line = []
        for j in range(k):
            x = (j / (k - 1) - 0.5) * 2
            rise = 0.075 * max(max(0, (abs(z) - 0.72) / 0.28), max(0, (abs(x) - 0.76) / 0.24))
            line.append((min(1, abs(x) / 0.80) * math.copysign(0.205, x) + 0.004 * math.sin(i * 2.1),
                         0.004 + rise * (1 + 0.10 * math.sin(i * 0.9 + j * 1.1)),
                         min(1, abs(z) / 0.78) * math.copysign(0.142, z) + 0.004 * math.sin(j * 1.9)))
        rows.append(line)
    s.sheet(rows, 0.010, "sack", "#C9A46A", (0.7, 0.6))
    with s.at(0, 0.010):
        _rough_block(s, 0.385, 0.235, 0.262, "ice", "#F4FBFF", 0.022, 4)
    for x in (-0.09, 0.095):
        s.rope([(x, -0.004, -0.15), (x, 0.11, -0.153), (x, 0.247, -0.128), (x, 0.252, 0.0), (x, 0.247, 0.128), (x, 0.11, 0.153), (x, -0.004, 0.15), (x, -0.006, 0), (x, -0.004, -0.15)], 0.0085)
    if s.near(0):  # straw caught on the ice
        for _ in range(9):
            x, z, a = s.rng.uniform(-0.15, 0.15), s.rng.uniform(-0.09, 0.09), s.rng.uniform(0, TAU)
            s.tube([(x, 0.249, z), (x + 0.05 * math.cos(a), 0.252, z + 0.05 * math.sin(a))], 0.002, "straw", 3, "#F2D27E", 0.3, None)


def clay_jar(s: Solid):
    profile = [(0, 0), (0.085, 0), (0.095, 0.012), (0.135, 0.075), (0.172, 0.165), (0.180, 0.225), (0.168, 0.285), (0.125, 0.335),
               (0.086, 0.358), (0.078, 0.378), (0.092, 0.402), (0.088, 0.412), (0.070, 0.405), (0, 0.400)]
    tints = ["#D9C2AE"] * 3 + ["#EBD6C2", "#FFF2E4", "#FFFFFF", "#FFFFFF", "#F6E6D8", "#EAD6C6", "#EAD6C6", "#FFFFFF", "#FFFFFF", "#C9B4A4", "#8A7466"]
    s.lathe(profile, "clay", 24, "#FFE9D6", 2, wobble=0.02, tints=tints)
    for y, r in ((0.262, 0.1755), (0.279, 0.171)):  # two painted lines, slightly raised
        s.tube(loop((0, y, 0), r, r, s.n(22, 8)), 0.0045, "plain", 4, "#F1DFC0", 0.5, None)
    for x in (-1, 1):
        s.tube(curve([(x * 0.084, 0.372, 0), (x * 0.155, 0.382, 0), (x * 0.193, 0.335, 0), (x * 0.176, 0.262, 0)], s.n(9, 4)),
               [0.016, 0.014, 0.014, 0.018], "clay", 7, "#F0D8C6", 0.6, None, flat=0.75)
    m, k = s.n(18, 8), 5  # waxed cloth tied over the mouth
    rows = []
    for a in np.linspace(0, TAU, m):
        frill = 0.010 * math.sin(a * 9)
        rows.append([(math.cos(a) * r, y, math.sin(a) * r) for r, y in
                     ((0.004, 0.425), (0.062, 0.423), (0.097, 0.408), (0.086, 0.380), (0.122 + frill, 0.352 + 0.5 * frill))])
    s.sheet(rows, 0.005, "linen", "#EBD9B0", (0.4, 0.9))
    s.rope(loop((0, 0.381, 0), 0.093, 0.093, s.n(16, 7)), 0.006)
    if s.near(1):
        s.rope(curve([(0.03, 0.381, 0.092), (0.045, 0.350, 0.128), (0.04, 0.300, 0.158)], 5), 0.0055)
        s.rope(curve([(0.02, 0.381, 0.093), (0.005, 0.355, 0.125), (0.0, 0.325, 0.152)], 5), 0.0055)


def _wheel_cheese(s: Solid, radius, tall, colour, gap=0.0):
    """Wheel with a bulging rind; `gap`: turns cut away, whose two faces show the paste."""
    count = s.n(20, 9)
    if not gap:
        profile = [(0, 0), (radius * 0.90, 0), (radius * 0.975, tall * 0.13), (radius, tall * 0.5), (radius * 0.975, tall * 0.87), (radius * 0.90, tall), (0, tall)]
        s.lathe(profile, "cheese", 20, colour, 3, wobble=0.015)
        return
    angles = np.linspace(gap / 2 * TAU, TAU * (1 - gap / 2), count)
    ring = [(0.0, 0.0)] + [(math.cos(a), math.sin(a)) for a in angles]
    rows = [[(x * radius * q, y * tall, z * radius * q) for x, z in ring]
            for q, y in ((0.90, 0), (0.98, 0.13), (1.0, 0.5), (0.98, 0.87), (0.90, 1))]
    rind = s.shade(colour)
    vs = [0.0] + [0.05 + 0.9 * abs(1 - 2 * ((k * 3 / count) % 1)) for k in range(count)] + [0.0]
    s.grid(rows, "cheese", [0.1, 0.25, 0.5, 0.75, 0.9], type(vs)(vs), rind, window=(0, 0, 1, 1), caps=("cheese", "cheese"))
    for a in (angles[0], angles[-1]):  # paste, just proud of the cut
        out = np.array([math.cos(a), 0, math.sin(a)])
        side = np.array([-math.sin(a), 0, math.cos(a)]) * (-0.0015 if a == angles[0] else 0.0015)
        rows = [[out * radius * q + side + [0, tall * y, 0] for q in np.linspace(0.02, 0.965, 3)] for y in (0.05, 0.95)]
        s.sheet(rows, 0.002, "plain", "#FFE9A6", (0.4, 0.3))
        if s.near(0):
            for q, y, r in ((0.3, 0.6, 0.010), (0.55, 0.35, 0.013), (0.75, 0.65, 0.009)):
                p = out * radius * q + side * 1.6 + [0, tall * y, 0]
                s.blob(p, (r, r, r), "plain", "#D9B45E", 5, 4)


def cheese_wheels(s: Solid):
    for z in (-0.095, 0.0, 0.095):
        s.board((-0.215, 0.028, z), (0.215, 0.028, z), 0.088, 0.018, colour=PINE, rings=2)
    for x in (-0.13, 0.13):
        s.board((x, 0.010, -0.14), (x, 0.010, 0.14), 0.045, 0.020, "board", colour=OAK, rings=1)
    with s.at(0, 0.037):
        _wheel_cheese(s, 0.165, 0.085, "#FFF0C8")
    with s.at(-0.012, 0.122, 0.006):
        _wheel_cheese(s, 0.145, 0.075, "#F2C98C")
    with s.at(0.012, 0.197, 0.0, yaw=-62):
        _wheel_cheese(s, 0.115, 0.075, "#FFE8A8", 0.17)
    if s.near(0):  # cloth between the wheels
        rows = []
        for a in np.linspace(0, TAU, 25):
            f = 0.008 * math.sin(a * 6)
            rows.append([(math.cos(a) * r, y, math.sin(a) * r) for r, y in ((0.05, 0.1235), (0.152, 0.1235), (0.172 + f * 0.5, 0.116), (0.177 + f * 0.6, 0.092 + f))])
        with s.at(-0.006, 0, 0.003):
            s.sheet(rows, 0.003, "linen", "#F6EEDC", (0.4, 0.9))


def _dumpling(s: Solid, at, size):
    with s.at(*at, yaw=s.rng.uniform(0, 360), roll=s.rng.uniform(-5, 5)):
        r = size / 2
        profile = [(0, 0), (r * 0.80, 0), (r, r * 0.45), (r * 0.90, r * 0.90), (r * 0.52, r * 1.17), (r * 0.20, r * 1.20), (r * 0.16, r * 1.32), (0, r * 1.28)]
        tints = ["#C99B5E", "#D9AE72", "#F6DFB4", "#FCEFD2", "#F3DDB2", "#CFA568", "#EBCB92", "#EBCB92"]
        s.lathe(profile, "plain", 12, "#FFFFFF", 1, tints=tints, flutes=0.055, wobble=0.04, spread=0.03)


def tray_dumplings(s: Solid):
    for z in (-0.105, 0.0, 0.105):
        s.board((-0.215, 0.020, z), (0.215, 0.020, z), 0.100, 0.014, colour="#E8C493", rings=2)
    for z in (-1, 1):
        s.board((-0.222, 0.035, z * 0.160), (0.222, 0.035, z * 0.160), 0.050, 0.014, up=(0, 0, z), colour=OAK, rings=2)
    for x in (-1, 1):
        s.board((x * 0.222, 0.035, -0.165), (x * 0.222, 0.035, 0.165), 0.050, 0.014, up=(x, 0, 0), colour=OAK, rings=2)
        s.tube(curve([(x * 0.229, 0.045, -0.06), (x * 0.252, 0.060, -0.035), (x * 0.256, 0.062, 0), (x * 0.252, 0.060, 0.035), (x * 0.229, 0.045, 0.06)], s.n(7, 4)),
               0.010, "rope", 6, "#E0BE86", 0.4, None)
        s.board((x * 0.13, 0.006, -0.155), (x * 0.13, 0.006, 0.155), 0.030, 0.012, colour=OAK, rings=1)
    m, k = s.n(7, 4), s.n(9, 4)
    rows = [[((j / (k - 1) - 0.5) * 0.41, 0.031 + 0.004 * math.sin(i * 2 + j * 1.7), (i / (m - 1) - 0.5) * 0.295) for j in range(k)] for i in range(m)]
    s.sheet(rows, 0.004, "linen", "#C9D2C0", (0.7, 0.5))
    for i in range(3):
        for j in range(4):
            _dumpling(s, (-0.150 + j * 0.100 + s.rng.uniform(-0.005, 0.005), 0.034, -0.092 + i * 0.092 + s.rng.uniform(-0.005, 0.005)), 0.084 * s.rng.uniform(0.95, 1.05))


# --- on the right shoulder: long axis Z, the shoulder under the origin

def sack_grain(s: Solid):
    count = s.n(16, 8)
    line = curve([(0, -0.02, 0.44), (0, 0.055, 0.34), (0, 0.098, 0.17), (0, 0.105, 0), (0, 0.092, -0.17), (0, 0.035, -0.33), (0, -0.045, -0.405)], count)
    wide = np.interp(np.linspace(0, 1, count), [0, 0.07, 0.14, 0.32, 0.5, 0.68, 0.88, 0.97, 1], [0.040, 0.070, 0.098, 0.125, 0.108, 0.125, 0.115, 0.088, 0.050])
    s.tube(line, wide, "sack", 14, "#D9B67C", 1.1, "sack", flat=0.86, wobble=0.16, up=(0, 1, 0))
    # Tied neck and gathered mouth at the front.
    s.rope(loop((0, -0.026, 0.446), 0.046, 0.042, s.n(12, 6), "z"), 0.010)
    s.rope(loop((0, -0.020, 0.438), 0.050, 0.046, s.n(12, 6), "z"), 0.010)
    rows = []
    for a in np.linspace(0, TAU, s.n(15, 7)):
        f = 0.012 * math.sin(a * 6)
        rows.append([(math.cos(a) * r, y + math.sin(a) * r, z) for r, y, z in ((0.036, -0.022, 0.44), (0.056 + f * 0.6, -0.042, 0.480), (0.088 + f, -0.060, 0.525))])
    s.sheet(rows, 0.006, "sack", "#D9B67C", (0.2, 0.6))
    # Seam along the side and a patch sewn with big stitches.
    if s.near(1):
        patch = []
        for i in range(4):
            a = math.radians(28 + i * 17)
            patch.append([(math.cos(a) * 0.131, 0.102 + math.sin(a) * 0.112 - 0.25 * z * z, z) for z in np.linspace(-0.02, 0.12, 4)])
        s.sheet(patch, 0.006, "linen", "#A8663F", (0.3, 0.3))


def plank_pair(s: Solid):
    s.board((-0.004, 0.022, -0.90), (0.006, 0.022, 0.89), 0.215, 0.036, colour="#F0CD9A", rings=5, metres=1.9)
    s.board((0.010, 0.062, -0.86), (-0.012, 0.062, 0.91), 0.200, 0.036, colour="#DFB17A", rings=5, metres=1.9)
    for z in (-0.52, 0.50):
        for step in (-0.012, 0.012) if s.near(1) else (0,):
            e, q = 0.113, z + step
            s.rope([(-e, 0.0, q), (-e, 0.080, q), (-e + 0.008, 0.087, q), (e - 0.008, 0.087, q + 0.01), (e, 0.080, q + 0.01), (e, 0.0, q + 0.01), (e - 0.01, -0.004, q), (-e + 0.01, -0.004, q), (-e, 0.0, q)], 0.0075)
        s.rope(curve([(0.02, 0.092, z), (0.055, 0.098, z + 0.05), (0.075, 0.088, z + 0.10)], 5), 0.0065)
        s.blob((0.01, 0.092, z), (0.036, 0.024, 0.042), "rope", TWINE, 6, 4)


def net_roll(s: Solid):
    count = s.n(13, 7)
    line = curve([(0, 0.03, -0.52), (0, 0.082, -0.30), (0, 0.098, 0), (0, 0.082, 0.30), (0, 0.025, 0.52)], count)
    radius = np.interp(np.linspace(0, 1, count), [0, 0.12, 0.3, 0.5, 0.7, 0.88, 1], [0.060, 0.094, 0.088, 0.104, 0.088, 0.094, 0.055])
    s.tube(line, radius, "sack", 12, "#5F7F78", 0.9, "sack", wobble=0.22)
    strands = 5 if s.near(0) else 3
    for way in (-1, 1) if s.near(1) else ():
        for k in range(strands):
            path = []
            steps = s.n(17, 9)
            for t in np.linspace(0.02, 0.98, steps):
                c = np.array([np.interp(t, np.linspace(0, 1, count), line[:, q]) for q in range(3)])
                r = np.interp(t, np.linspace(0, 1, count), radius) * 1.065
                a = TAU * (k / strands + way * t * 1.25)
                path.append(c + [math.cos(a) * r, math.sin(a) * r, 0])
            s.tube(path, 0.0055, "rope", 3, "#E6F0D8", 0.4, None)
    for z, y, r in ((-0.27, 0.085, 0.093), (0.02, 0.098, 0.106), (0.28, 0.084, 0.093)):
        s.rope(loop((0, y, z), r, r, s.n(16, 7), "z"), 0.010)
    for k in range(s.n(8, 3)):  # cork floats along the edge line
        z = -0.40 + k * 0.80 / max(1, s.n(8, 3) - 1)
        a = 0.9 + 0.5 * math.sin(k * 1.7)
        y = 0.095 - 0.22 * z * z
        with s.at(math.cos(a) * 0.105, y + math.sin(a) * 0.100, z, roll=math.degrees(a)):
            s.tube([(0, 0, -0.024), (0, 0, 0.024)], 0.021, "plain", 7, "#D6A878", 0.4, "plain", wobble=0.12)
    s.rope(curve([(0.10, 0.10, 0.28), (0.12, 0.03, 0.33), (0.10, -0.06, 0.36), (0.075, -0.12, 0.35)], s.n(8, 4)), 0.0075)


def _hide(s: Solid, at, radius, length, colour, turns=2.1, fur=True, inside="#D9B08A"):
    """Hide rolled on itself, the hair outside; the last edge stays a little open."""
    steps, rings = s.n(24, 11), s.n(6, 3)
    skins = []
    for face in ((0, "fur" if fur else "hide", colour),):
        rows = []
        for i in range(steps):
            t = i / (steps - 1)
            a = -0.6 - TAU * turns * (1 - t)
            r = radius * (0.34 + 0.66 * t) + (0.012 if i == steps - 1 else 0)
            rows.append([(at[0] + math.cos(a) * r, at[1] + math.sin(a) * r * 0.94,
                          at[2] + z * length / 2 * (1 + 0.05 * math.sin(a * 0.7 + 1)) + 0.010 * math.sin(a * 2.3))
                         for z in np.linspace(-1, 1, rings)])
        skins.append((rows, face))
    for rows, (_, cell, tone) in skins:
        shade = [[0.62 + 0.38 * min(1, i / (steps - 1) * 1.7)] * rings for i in range(steps)]
        s.sheet(rows, 0.011, cell, tone, (0.55, 0.9), shade)


def hide_roll(s: Solid):
    _hide(s, (-0.052, 0.062, 0.02), 0.060, 0.84, "#B98A5E")
    _hide(s, (0.060, 0.056, -0.03), 0.054, 0.78, "#8C6A50")
    _hide(s, (0.004, 0.148, 0.0), 0.062, 0.80, "#D8C2A0")
    for z in (-0.21, 0.20):
        path = curve([(-0.06, -0.004, z), (-0.118, 0.045, z), (-0.095, 0.130, z), (-0.045, 0.206, z), (0.01, 0.220, z), (0.062, 0.196, z), (0.112, 0.095, z), (0.108, 0.030, z), (0.055, -0.003, z), (-0.06, -0.004, z)], s.n(20, 10))
        s.tube(path, 0.010, "leather", 5, "#9A6238", 0.5, None, flat=0.6)
        if s.near(1):
            s.tube(curve([(0.0, 0.222, z), (0.035, 0.232, z + 0.03), (0.07, 0.205, z + 0.055)], 4), 0.008, "leather", 4, "#9A6238", 0.5, None, flat=0.5)
            s.blob((0, 0.223, z), (0.032, 0.022, 0.032), "leather", "#8A5630", 6, 4)


def reed_bundle(s: Solid):
    spots = []
    for ring, count in ((0.0, 1), (0.036, 6), (0.070, 11), (0.098, 15)):
        for k in range(count):
            spots.append((ring, TAU * (k + 0.5 * (ring > 0.05)) / count))
    if s.level:
        spots = spots[7:] if s.level == 1 else spots[18:]
    for k, (r, a) in enumerate(spots):
        x, y = math.cos(a) * r, 0.105 + math.sin(a) * r * 0.95
        back, front = -0.80 + s.rng.uniform(-0.05, 0.03), 0.62 + s.rng.uniform(-0.06, 0.06)
        spread = 1 + s.rng.uniform(0.10, 0.30)
        tone = s.rng.choice(("#E3C67C", "#D6B96C", "#C3BA74", "#EBD492"))
        path = [(x * 1.08, 0.105 + (y - 0.105) * 1.08, back), (x * 0.94, 0.105 + (y - 0.105) * 0.94, -0.1), (x * spread, 0.105 + (y - 0.105) * spread, front)]
        s.tube(path, [0.0105, 0.0095, 0.006], "plain", 5 if s.level == 0 else 4, tone, 1.6, "plain")
        if k % 3 == 0 and r > 0.03:  # plumes
            tip = np.array(path[-1])
            out = np.array([x * 1.2, (y - 0.105) * 1.2 - 0.03, 0.27])
            s.tube([tip, tip + out * 0.35, tip + out * 0.75, tip + out], [0.007, 0.026, 0.021, 0.004], "fur", 6, "#E6C79C", 0.4, None)
    for z, r in ((-0.55, 0.115), (-0.08, 0.110), (0.36, 0.118)):
        for step in (-0.010, 0.010) if s.near(0) else (0,):
            s.rope(loop((0, 0.105, z + step), r, r * 0.95, s.n(18, 8), "z", 0.004), 0.0085)


def log_short(s: Solid):
    from mathutils import Vector, noise

    line = curve([(0.006, 0.108, -0.55), (-0.006, 0.112, -0.2), (0.006, 0.106, 0.2), (0.0, 0.112, 0.55)], s.n(9, 4))
    s.tube(line, [0.104, 0.100, 0.103, 0.098, 0.108], "bark", 18, "#F2E2D2", 1.1, ("ring_a", "ring_b"), wobble=0.10,
           section=lambda a: 1 + 0.035 * math.sin(a * 5) + 0.02 * math.sin(a * 9 + 1))
    for z, a, size in ((-0.22, 0.4, 0.028), (0.26, 2.2, 0.024), (0.05, -0.5, 0.020)):  # trimmed branches
        out = np.array([math.cos(a), math.sin(a), 0.35])
        root = np.array([0, 0.11, z]) + out * 0.085
        s.tube([root, root + out * 0.022, root + out * 0.040], [size * 1.35, size, size * 0.95], "bark", 9, "#E2CFBE", 0.6, "ring_b")
    if s.near(1):  # where the bark came off: pale wood just proud of it
        rows = []
        for i in range(5):
            a = math.radians(75 + i * 13)
            rows.append([(math.cos(a) * 0.106, 0.110 + math.sin(a) * 0.106, z + 0.02 * math.sin(i * 2)) for z in np.linspace(-0.05 - 0.02 * (i % 2), 0.16 + 0.025 * (i % 3), 4)])
        s.sheet(rows, 0.004, "wood", "#F2CE98", (0.5, 0.12))
    for q in range(s.n(3, 1)):  # moss
        a, z = 1.2 + q * 0.5, -0.38 + q * 0.33
        s.blob((math.cos(a) * 0.098, 0.110 + math.sin(a) * 0.098, z), (0.075, 0.014, 0.13), "fur", "#7C7F48", 8, 4, 0.4, yaw=0, roll=math.degrees(a) - 90)


# --- hanging from the right hand

def eel_trap(s: Solid):
    """Long basket trap: open funnel mouth at the top, narrow plugged tail at the bottom."""
    shape = ((0.0, 0.030), (0.05, 0.052), (0.16, 0.088), (0.28, 0.100), (0.38, 0.088), (0.46, 0.082), (0.52, 0.112))
    radius = lambda y: float(np.interp(y, [q[0] for q in shape], [q[1] for q in shape]))
    ribs = s.n(16, 8)
    for k in range(ribs):
        a = TAU * k / ribs
        s.tube([(math.cos(a) * r, y, math.sin(a) * r) for y, r in shape], 0.0050, "wicker", 4, "#EBC48C", 0.6, None)
    bands = ((0.035, 0.085), (0.20, 0.235), (0.33, 0.365), (0.455, 0.515))
    for low, high in bands:
        a, b = radius(low), radius(high)
        s.lathe([(a - 0.002, low), (a + 0.007, low), (b + 0.007, high), (b - 0.002, high), (a - 0.002, low)], "wicker", 16, "#F6D8A8", 2, flutes=0.03)
    for y in (0.13, 0.285, 0.41) if s.near(0) else ():
        s.tube(loop((0, y, 0), radius(y) + 0.004, radius(y) + 0.004, 16), 0.0055, "wicker", 4, "#C99560", 0.4, None)
    s.tube(loop((0, 0.52, 0), 0.114, 0.114, s.n(18, 8)), 0.010, "wicker", 6, "#D9A870", 0.4, None)
    for k in range(s.n(10, 5)):  # the funnel that lets them in and not out
        a = TAU * k / s.n(10, 5)
        s.tube([(math.cos(a) * 0.108, 0.515, math.sin(a) * 0.108), (math.cos(a) * 0.055, 0.40, math.sin(a) * 0.055), (math.cos(a) * 0.022, 0.29, math.sin(a) * 0.022)], 0.0042, "wicker", 3, "#D8AE74", 0.6, None)
    s.tube([(0, -0.002, 0), (0, 0.055, 0)], [0.026, 0.031], "wood", 8, "#C08A54", 0.4, "ring_a")
    handle = curve([(-0.112, 0.505, 0), (-0.085, 0.61, 0), (0, 0.66, 0), (0.085, 0.61, 0), (0.112, 0.505, 0)], s.n(13, 6))
    s.rope(handle, 0.0095, sides=6)
    for x in (-1, 1):
        s.blob((x * 0.113, 0.515, 0), (0.034, 0.040, 0.034), "rope", TWINE, 6, 4)


def lantern_unlit(s: Solid):
    s.lathe([(0, 0), (0.078, 0), (0.082, 0.008), (0.076, 0.020), (0.062, 0.026), (0, 0.026)], "iron", 16, "#FFFFFF", 2)
    for k in range(4):
        a = TAU * (k + 0.5) / 4
        x, z = math.cos(a) * 0.064, math.sin(a) * 0.064
        s.tube([(x, 0.020, z), (x, 0.195, z)], 0.0052, "iron", 5, "#FFFFFF", 0.4, None)
    for y in (0.075, 0.140):
        s.tube(loop((0, y, 0), 0.0665, 0.0665, s.n(16, 8)), 0.0032, "iron", 4, "#FFFFFF", 0.4, None)
    s.lathe([(0, 0.190), (0.080, 0.190), (0.086, 0.196), (0.060, 0.222), (0.034, 0.240), (0.030, 0.262), (0.036, 0.266), (0.022, 0.280), (0, 0.284)], "iron", 16, "#FFFFFF", 2)
    # Cold candle: wax that ran and hardened, black wick.
    s.lathe([(0, 0.026), (0.034, 0.026), (0.026, 0.036), (0.022, 0.060), (0.0205, 0.112), (0.018, 0.116), (0.010, 0.108), (0, 0.108)], "plain", 10, "#F6E7C2", 1, wobble=0.12)
    s.tube([(0, 0.106, 0), (0.001, 0.118, 0), (0.005, 0.127, 0.002)], [0.0022, 0.002, 0.0015], "plain", 4, "#2B1D14", 0.2, "round")
    for k in range(3 if s.near(0) else 0):
        a = k * 2.2 + 0.4
        s.tube([(math.cos(a) * 0.0215, 0.108, math.sin(a) * 0.0215), (math.cos(a) * 0.024, 0.085 - k * 0.012, math.sin(a) * 0.024)], [0.003, 0.0048], "plain", 5, "#FBEFD2", 0.2, "round")
    s.tube(curve([(-0.030, 0.266, 0), (-0.052, 0.310, 0), (-0.036, 0.352, 0), (0, 0.366, 0), (0.036, 0.352, 0), (0.052, 0.310, 0), (0.030, 0.266, 0)], s.n(17, 7)), 0.0042, "iron", 5, "#FFFFFF", 0.4, None)
    s.tube([(-0.026, 0.363, 0), (0, 0.366, 0), (0.026, 0.363, 0)], [0.0095, 0.011, 0.0095], "wood", 8, "#8A6244", 0.3, "ring_a")


def basket_small(s: Solid):
    _basket(s, 0.27, 0.22, 0.135, 0.72, "#F0CE9C", rim=0.010, sides=20, around=2, floor=0.62)
    handle = curve([(-0.128, 0.075, 0), (-0.132, 0.20, 0), (-0.085, 0.315, 0), (0, 0.350, 0), (0.085, 0.315, 0), (0.132, 0.20, 0), (0.128, 0.075, 0)], s.n(19, 8))
    s.tube(handle, 0.0095, "wicker", 6, "#D9A870", 0.4, None, flat=0.8)
    s.tube(handle[len(handle) // 2 - max(1, s.n(3, 1)):len(handle) // 2 + max(1, s.n(3, 1)) + 1], 0.0125, "rope", 7, TWINE, 0.4, "rope")
    for _ in range(s.n(16, 5)):  # nest of straw
        a, r = s.rng.uniform(0, TAU), s.rng.uniform(0.03, 0.09)
        c = np.array([math.cos(a) * r, 0.092, math.sin(a) * r * 0.8])
        d = s.rng.uniform(0, TAU)
        way = np.array([math.cos(d), s.rng.uniform(0.0, 0.35), math.sin(d)]) * 0.045
        s.tube([c - way, c + way * 0.2 + [0, 0.008, 0], c + way], 0.0028, "straw", 3, "#F0CF7C", 0.4, None)
    for x, y, z in ((-0.062, 0.112, -0.022), (-0.012, 0.112, -0.048), (0.050, 0.112, -0.030), (-0.040, 0.112, 0.036), (0.018, 0.113, 0.030), (0.072, 0.111, 0.024), (0.004, 0.142, -0.008)):
        s.blob((x, y, z), (0.044, 0.044, 0.058), "plain", s.rng.choice(("#F2DCC0", "#E3B690", "#F7ECDA", "#D8A47C")), 8, 6, 0.02, pitch=s.rng.uniform(-25, 25), roll=s.rng.uniform(-20, 20))


# name: (recipe, way to hold, [half width between the hands, their height over the origin])
CARRIED = {
    "crate_fish": (crate_fish, "belly", (0.20, 0.03)), "crate_roots": (crate_roots, "belly", (0.19, 0.04)),
    "basket_laundry": (basket_laundry, "belly", (0.18, 0.04)), "basket_bread": (basket_bread, "belly", (0.17, 0.03)),
    "firewood_armful": (firewood_armful, "belly", (0.17, 0.02)), "paper_stack": (paper_stack, "belly", (0.16, 0.02)),
    "book_stack": (book_stack, "belly", (0.16, 0.02)), "ice_block": (ice_block, "belly", (0.17, 0.02)),
    "clay_jar": (clay_jar, "belly", (0.13, 0.08)), "cheese_wheels": (cheese_wheels, "belly", (0.19, 0.02)),
    "tray_dumplings": (tray_dumplings, "belly", (0.20, 0.02)),
    "sack_grain": (sack_grain, "shoulder", (0.0, 0.20)), "plank_pair": (plank_pair, "shoulder", (0.0, 0.09)),
    "net_roll": (net_roll, "shoulder", (0.0, 0.19)), "hide_roll": (hide_roll, "shoulder", (0.0, 0.22)),
    "reed_bundle": (reed_bundle, "shoulder", (0.0, 0.21)), "log_short": (log_short, "shoulder", (0.0, 0.21)),
    "eel_trap": (eel_trap, "side", (0.0, 0.66)), "lantern_unlit": (lantern_unlit, "side", (0.0, 0.366)),
    "basket_small": (basket_small, "side", (0.0, 0.35)),
}
