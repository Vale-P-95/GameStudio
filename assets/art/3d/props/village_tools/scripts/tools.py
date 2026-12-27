"""The village tools, one function each. Origin = middle of the right fist."""

import math

import numpy as np
from shapes import Tool, curve, ellipse, gripped, plane, slab, unit

X, Y, Z = np.eye(3)
INK = (0.16, 0.13, 0.13)


def blade(tool, rows, thick, edge=0.0007, bevel=0.3, lane="iron", caps=("flat", "flat"), tint=1.0):
    """Forged blade: `rows` are (back point, edge point, thickness factor); faces look along X.

    The ground bevel next to the edge is bright steel, the rest keeps the black of the forge."""
    loops = []
    for back, front, f in rows:
        back, front = np.asarray(back, float), np.asarray(front, float)
        t = thick * f / 2
        soft = min(0.0015, t * 0.6)
        run = unit(front - back)
        mid = front + (back - front) * bevel
        loops.append(
            [
                back + X * (t - soft),
                back + run * soft + X * t,
                mid + X * t * 0.9,
                front + X * edge / 2,
                front - X * edge / 2,
                mid - X * t * 0.9,
                back + run * soft - X * t,
                back - X * (t - soft),
            ]
        )
    return tool.loft(loops, lane, tint, caps, lambda i, j: "steel" if 2 <= j <= 4 else None)


def broom():
    t = Tool("broom", seed=3)
    t.handle(
        0.30, -0.80, 0.0135, "ash_b", bend=0.012, steps=11, tint=gripped(1.0, 0, 0.10, 0.26, -0.42)
    )
    # Loop of cord to hang it on the wall.
    t.coil(0.262, 0.276, 2, 0.0135, 0.0135, 0.0026, "cord", t.axis)
    loop = [
        (0.013, 0.268, 0),
        (0.030, 0.290, 0.004),
        (0.030, 0.330, 0.006),
        (0.006, 0.352, 0.004),
        (-0.020, 0.332, 0),
        (-0.024, 0.292, -0.003),
        (-0.013, 0.268, 0),
    ]
    t.string(curve(loop, 2), 0.0022, "cord")
    # The bundle: a tight neck, then a wide, flat fan.
    ys = [-0.665, -0.69, -0.725, -0.765, -0.81, -0.87, -0.93, -0.975]
    wx = [0.017, 0.027, 0.036, 0.045, 0.072, 0.108, 0.128, 0.120]
    wz = [0.017, 0.026, 0.031, 0.034, 0.037, 0.034, 0.025, 0.012]
    loops = []
    for y, a, b in zip(ys, wx, wz):
        ring = ellipse(a, b, 14)
        ring *= 1 + np.array([[t.rng.uniform(-0.05, 0.05)] for _ in ring])
        loops.append(plane(ring, t.axis(y) * [0, 1, 0], X, Z))
    t.loft(loops, "straw", lambda p, i, j: 0.62 + 0.22 * min(i, 4) / 4)
    wide = lambda y: np.interp(-y, [-v for v in ys], wx)
    deep = lambda y: np.interp(-y, [-v for v in ys], wz)
    t.coil(-0.700, -0.738, 5, wide, deep, 0.0038, "rope", sides=12)
    # Two rows of stitching hold the fan flat.
    t.coil(-0.806, -0.815, 1.6, wide, deep, 0.0030, "cord", sides=14)
    t.coil(-0.858, -0.868, 1.6, wide, deep, 0.0030, "cord", sides=14)
    for k in range(46):
        a = (k + t.rng.uniform(-0.3, 0.3)) / 46 * 2 * math.pi
        s, c = math.sin(a), math.cos(a)
        end = -1.05 + abs(t.rng.gauss(0, 0.017)) + 0.018 * c * c
        # The side that always sweeps the same way is worn shorter.
        end += 0.030 * max(c, 0) ** 3
        side = c * 0.8 + math.copysign(abs(c) ** 1.4, c) * 0.2
        path = [
            (side * 0.082, -0.835, s * 0.032),
            (side * 0.128, -0.93, s * 0.030),
            (side * 0.158 + t.rng.uniform(-0.007, 0.007), end, s * 0.030 + 0.012),
        ]
        r = t.rng.uniform(0.0042, 0.0070)
        tone = t.rng.uniform(0.78, 1.12)
        t.tube(
            path,
            [r, r * 1.05, r * 0.30],
            "straw",
            4,
            lambda p, i, j, k=tone: k * (0.86, 1.0, 0.92)[i],
            (None, "flat"),
            squash=0.55,
        )
    return t


def rake():
    t = Tool("rake", seed=5)
    t.handle(
        0.45, -1.135, 0.0145, "ash_a", bend=0.014, steps=12, tint=gripped(1.0, 0, 0.10, 0.26, 0.36)
    )
    beam = []
    for x in np.linspace(-0.275, 0.275, 9):
        f = 1 - 0.28 * abs(x / 0.275) ** 2.5
        beam.append(plane(slab(0.030 * f, 0.040 * f, 0.006, 3), (x, -1.15 + 0.10 * x * x, 0), Z, Y))
    t.loft(beam, "ash_b", 0.92, ("ash", "ash"))
    for k in range(9):
        x = -0.24 + k * 0.06
        y = -1.15 + 0.10 * x * x
        # One tooth broke short, two are newer than the others.
        long = 0.040 if k == 6 else 0.082 + t.rng.uniform(-0.004, 0.004)
        lane, tone = ("ash_a", 1.08) if k in (2, 7) else ("ash_grey", 0.88)
        lean = t.rng.uniform(-0.004, 0.004)
        path = [
            (x, y, -0.024),
            (x, y, 0.012),
            (x + lean, y - 0.004, 0.012 + long * 0.55),
            (x + lean * 2, y - 0.010, 0.012 + long),
        ]
        t.tube(
            path,
            [0.0062, 0.0068, 0.0058, 0.0045 if k == 6 else 0.0024],
            lane,
            6,
            tone,
            ("ash", "ash"),
        )
    # Split braces from the handle to the beam.
    for s in (-1, 1):
        start = t.axis(-0.93) + X * s * 0.012
        path = curve([start, (s * 0.075, -1.045, 0.003), (s * 0.150, -1.148, 0.0)], 3)
        t.tube(path, 0.0078, "ash_b", 7, 0.95, ("ash", "ash"), 0.03)
    t.coil(-0.915, -0.955, 5, 0.021, 0.017, 0.0034, "rope", t.axis, sides=9)
    # Crossed lashing on the joint.
    for s in (-1, 1):
        axis = (unit([1, 0, -0.0]) * 1.0, unit([0, 1, 0]), Z)
        lean = math.radians(38) * s
        up = np.array([math.sin(lean), math.cos(lean), 0])
        t.coil(
            -0.004,
            0.004,
            1.5,
            0.026,
            0.024,
            0.0033,
            "rope",
            lambda q, u=up: np.array([0, -1.143, 0]) + u * q,
            sides=10,
            basis=(np.cross(up, Z), up, axis[2]),
        )
    return t


def hoe():
    t = Tool("hoe", seed=7)
    t.handle(
        0.35,
        -1.095,
        0.0150,
        "ash_grey",
        bend=-0.012,
        steps=11,
        tint=gripped(1.05, 0, 0.10, 0.30, -0.42),
        profile=lambda k: 0.95 + 0.18 * k**3,
    )
    # Forged eye around the handle, then the neck that turns into the blade.
    rings = [
        (-1.040, 0.0205),
        (-1.046, 0.0235),
        (-1.070, 0.0245),
        (-1.094, 0.0230),
        (-1.100, 0.020),
    ]
    t.loft(
        [
            plane(ellipse(r, r * 1.04, 10), t.axis(max(y, -1.095)) * [1, 0, 1] + Y * y, X, Z)
            for y, r in rings
        ],
        "iron",
        1.0,
    )
    rows = [
        (0.012, -1.066, 0.026, 0.0110),
        (0.036, -1.066, 0.032, 0.0090),
        (0.052, -1.068, 0.078, 0.0062),
        (0.068, -1.071, 0.116, 0.0050),
        (0.105, -1.078, 0.132, 0.0045),
        (0.150, -1.089, 0.146, 0.0038),
        (0.180, -1.0985, 0.152, 0.0012),
    ]
    loops = []
    for i, (z, y, w, h) in enumerate(rows):
        up = unit([0, 1, 0.24])
        shape = slab(w, h, h * 0.42, 2)
        if i > 1:  # a shallow dish, and an edge worn round by the stones
            shape[:, 1] += (shape[:, 0] / w) ** 2 * 0.012
        q = plane(shape, (0, y, z), X, up)
        if i == len(rows) - 1:
            q[:, 2] -= (shape[:, 0] / w * 2) ** 4 * 0.012 + 0.004 * np.sin(shape[:, 0] * 60)
        loops.append(q)
    t.loft(loops, "iron", 1.05, ("flat", "steel"), lambda i, j: "steel" if i >= 5 else None)
    for s in (-1, 1):
        t.rivet((s * 0.0245, -1.07, 0.004), X * s, 0.0055, 0.003)
    # Iron wedge and a strip of leather that stop the head from slipping.
    t.coil(-1.022, -1.036, 2, 0.0165, 0.0165, 0.0042, "leather", t.axis)
    t.loft(
        [plane(slab(0.004, 0.018, 0.001), (0, y, 0), X, Z) for y in (-1.09, -1.108)], "rust", 1.1
    )
    return t


def shovel():
    t = Tool("shovel", seed=11)
    t.handle(
        0.235,
        -0.655,
        0.0150,
        "ash_a",
        bend=0.012,
        steps=10,
        tint=gripped(0.98, 0, 0.10, 0.24, -0.45),
    )
    # T grip, worn thin where the palm leans.
    grip = [
        (-0.062, 0.243, 0),
        (-0.035, 0.250, 0),
        (0, 0.252, 0),
        (0.035, 0.250, 0),
        (0.062, 0.243, 0),
    ]
    t.tube(
        grip,
        [0.0155, 0.0150, 0.0175, 0.0150, 0.0155],
        "dark_b",
        10,
        0.95,
        ("dark", "dark"),
        0.03,
        0.004,
    )
    t.coil(0.198, 0.226, 4, 0.0155, 0.0155, 0.0032, "rope", t.axis)
    # Blade: pressed socket, square shoulders, rounded and worn point, hollow towards the front.
    # (y in the middle, width, hollow, thickness, how much the sides stay behind the middle)
    rows = [
        (-0.640, 0.044, 0.018, 0.016, 0),
        (-0.655, 0.090, 0.018, 0.007, 0),
        (-0.664, 0.200, 0.014, 0.004, 0),
        (-0.676, 0.236, 0.016, 0.0034, 0),
        (-0.73, 0.241, 0.020, 0.0032, 0.004),
        (-0.80, 0.240, 0.020, 0.0030, 0.020),
        (-0.862, 0.237, 0.017, 0.0028, 0.045),
        (-0.912, 0.230, 0.012, 0.0024, 0.070),
        (-0.938, 0.218, 0.007, 0.0016, 0.082),
        (-0.950, 0.206, 0.005, 0.0008, 0.086),
    ]
    loops, m = [], 9
    for i, (y, w, dish, thick, late) in enumerate(rows):
        front, back = [], []
        for k in range(m):
            s = math.sin((k / (m - 1) - 0.5) * math.pi)
            z = (
                0.010
                + dish * (s * s - 0.45)
                + (0.006 * math.exp(-((s * 4) ** 2)) if y > -0.85 else 0)
            )
            z += 0.030 * ((-0.655 - y) / 0.3) ** 2
            # Stones have eaten the edge, more on the right.
            yy = (
                y
                + late * abs(s) ** 2.4
                + (0.003 * math.sin(s * 9) + 0.004 * max(0, s) if i > 7 else 0)
            )
            f = 1 - 0.6 * abs(s) ** 6
            front.append((s * w / 2, yy, z + thick * f / 2))
            back.append((s * w / 2 * 0.995, yy, z - thick * f / 2))
        loops.append(front + back[::-1])
    t.loft(loops, "iron", 1.08, ("flat", "steel"), lambda i, j: "steel" if i >= 7 else None)
    # Two straps riveted along the handle.
    for s, end in ((1, -0.50), (-1, -0.53)):
        ys = [-0.672, -0.655, -0.60, end + 0.012, end]
        out = [0.020, 0.0195, 0.0175, 0.0170, 0.0155]
        loops = [
            plane(slab(w, 0.0036, 0.0011), t.axis(y) * [1, 0, 1] + Y * y + Z * s * o, X, Z)
            for y, o, w in zip(ys, out, (0.034, 0.030, 0.024, 0.020, 0.010))
        ]
        t.loft(loops, "iron", 1.12)
        for y in (-0.625, end + 0.030):
            t.rivet(t.axis(y) * [1, 0, 1] + Y * y + Z * s * 0.0195, Z * s, 0.0050, 0.003)
    t.coil(-0.485, -0.470, 2, 0.0155, 0.0155, 0.0030, "cord", t.axis)
    return t


def scales(t, y0, y1, w, d, lane, tint, swell):
    """Wooden handle of a blade, deeper (Z) than thick (X), with a belly for the fingers."""
    loops = []
    for k in np.linspace(0, 1, 9):
        soft = min(1.0, 0.62 + 3.2 * min(k, 1 - k) + 0.05)
        f = soft * (1 + swell(k))
        z = -0.0022 * math.sin(k * math.pi)
        loops.append(
            plane(slab(w * soft, d * f, w * soft * 0.36, 3), (0, y0 + (y1 - y0) * k, z), X, Z)
        )
    return t.loft(loops, lane, tint, ("dark", "dark"))


def knife():
    t = Tool("knife", 4096, seed=13)
    scales(
        t,
        -0.063,
        0.052,
        0.020,
        0.026,
        "dark_a",
        gripped(1.25, 0, 0.03, 0.14),
        lambda k: 0.10 * math.cos(k * 2 * math.pi) + 0.16 * (1 - k) ** 6,
    )
    # Bolster, then a blade thinned by years of sharpening.
    t.loft(
        [
            plane(slab(w, d, 0.004, 3), (0, y, 0), X, Z)
            for y, w, d in (
                (0.049, 0.0195, 0.0245),
                (0.052, 0.0215, 0.0265),
                (0.060, 0.020, 0.025),
                (0.063, 0.012, 0.021),
            )
        ],
        "iron",
        1.35,
    )
    rows = [
        ((0, 0.062, -0.010), (0, 0.0625, 0.010), 1),
        ((0, 0.067, -0.0115), (0, 0.0655, 0.0265), 1),
        ((0, 0.088, -0.0120), (0, 0.086, 0.0262), 0.95),
        ((0, 0.108, -0.0118), (0, 0.106, 0.0238), 0.9),
        ((0, 0.128, -0.0112), (0, 0.126, 0.0205), 0.8),
        ((0, 0.146, -0.0100), (0, 0.145, 0.0140), 0.7),
        ((0, 0.160, -0.0085), (0, 0.160, 0.0045), 0.5),
        ((0, 0.1695, -0.0070), (0, 0.170, -0.0050), 0.3),
    ]
    blade(t, rows, 0.0036, bevel=0.26, tint=1.15)
    for y in (-0.040, 0.020):
        for s in (-1, 1):
            t.rivet((s * 0.0100, y, -0.001), X * s, 0.0032, 0.0014, "steel", 1.0)
    t.coil(0.030, 0.046, 6, 0.0104, 0.0132, 0.0014, "rope", tint=0.92, sides=10)
    return t


def cleaver():
    t = Tool("cleaver", 4096, seed=17)
    scales(
        t,
        -0.070,
        0.050,
        0.023,
        0.030,
        "ash_b",
        gripped(0.92, 0, 0.035, 0.26),
        lambda k: 0.08 * math.cos(k * 2 * math.pi) + 0.22 * (1 - k) ** 5,
    )
    t.coil(0.036, 0.050, 4, 0.0112, 0.0140, 0.0018, "cord", sides=10)
    t.loft(
        [
            plane(slab(w, d, 0.003, 2), (0, y, z), X, Z)
            for y, w, d, z in (
                (0.047, 0.011, 0.018, 0),
                (0.060, 0.010, 0.017, 0),
                (0.068, 0.006, 0.030, 0.004),
            )
        ],
        "iron",
        1.2,
    )
    # Heavy blade 0.09 deep, with the nicks of the chopping block along the edge.
    rows = [
        ((0, 0.0615, -0.010), (0, 0.0625, 0.052), 0.9),
        ((0, 0.064, -0.016), (0, 0.0635, 0.0705), 1),
    ]
    for k, nick in enumerate((0, 0.0016, 0, 0.0004, 0.0022, 0.0002, 0)):
        y = 0.076 + k * 0.0118
        rows.append(((0, y, -0.018 + 0.0003 * k), (0, y + 0.0005, 0.0725 - nick), 1))
    rows += [
        ((0, 0.1565, -0.0150), (0, 0.1565, 0.0710), 0.9),
        ((0, 0.160, -0.009), (0, 0.160, 0.066), 0.55),
    ]
    blade(t, rows, 0.0062, 0.0008, 0.24, tint=1.05)
    # Eyelet for the hook on the wall.
    for s in (-1, 1):
        t.rivet((s * 0.0028, 0.144, -0.003), X * s, 0.0062, 0.0014, "steel", 0.95, 8)
        t.rivet((s * 0.0040, 0.144, -0.003), X * s, 0.0036, 0.0006, "iron", 0.30, 8)
        for y in (-0.045, 0.012):
            t.rivet((s * 0.0113, y, 0), X * s, 0.0036, 0.0016, "iron", 1.3)
    return t


def nail_hammer():
    t = Tool("nail_hammer", 3072, seed=19)
    t.handle(
        -0.105,
        0.252,
        0.0142,
        "ash_a",
        bend=0.004,
        steps=11,
        squash=1.25,
        tint=gripped(1.0, 0, 0.055, 0.30),
        profile=lambda k: 1.12 - 0.42 * math.exp(-(((k - 0.62) / 0.16) ** 2)) - 0.10 * k,
    )
    at = np.array([0, 0.240, 0])
    # From the claw side to the face: cheeks, neck, mushroomed face.
    body = [
        (-0.022, 0.018, 0.020, 0.003),
        (-0.017, 0.027, 0.029, 0.005),
        (0.017, 0.028, 0.030, 0.005),
        (0.024, 0.021, 0.022, 0.006),
        (0.036, 0.020, 0.021, 0.006),
        (0.042, 0.027, 0.027, 0.007),
        (0.055, 0.029, 0.029, 0.008),
        (0.0585, 0.024, 0.024, 0.007),
    ]
    t.loft(
        [plane(slab(w, h, b, 3), at + Z * z, X, Y) for z, w, h, b in body],
        "iron",
        1.15,
        ("flat", "steel"),
        lambda i, j: "steel" if i >= 6 else None,
    )
    for s in (-1, 1):  # split claw, bent down
        path = [
            (0.0050, 0.241, -0.018),
            (0.0062, 0.243, -0.034),
            (0.0078, 0.238, -0.052),
            (0.0092, 0.226, -0.068),
            (0.0100, 0.214, -0.076),
        ]
        size = [
            (0.0100, 0.019),
            (0.0105, 0.015),
            (0.0098, 0.010),
            (0.0080, 0.0055),
            (0.0060, 0.0016),
        ]
        loops = []
        for i, (p, (w, h)) in enumerate(zip(path, size)):
            go = unit(np.subtract(path[min(i + 1, 4)], path[max(i - 1, 0)]))
            up = unit(np.cross(go, X))
            loops.append(plane(slab(w, h, min(w, h) * 0.32), np.array(p) * [s, 1, 1], X, up))
        t.loft(loops, "iron", 1.15, ("flat", "flat"), lambda i, j: "steel" if i == 3 else None)
        # Side straps, nailed: a repair for a handle that split.
        ys = (0.226, 0.200, 0.165, 0.158)
        t.loft(
            [
                plane(slab(0.0026, w, 0.0008), t.axis(y) * [1, 0, 1] + Y * y + X * s * o, X, Z)
                for y, o, w in zip(
                    ys, (0.0125, 0.0108, 0.0106, 0.0100), (0.016, 0.014, 0.013, 0.007)
                )
            ],
            "rust",
            1.1,
        )
        for y in (0.206, 0.172):
            t.rivet(t.axis(y) * [1, 0, 1] + Y * y + X * s * 0.0120, X * s, 0.0036, 0.0020)
    t.loft(
        [plane(slab(0.0035, 0.018, 0.001), (0, y, 0), X, Z) for y in (0.246, 0.2555)], "iron", 1.3
    )
    t.coil(0.128, 0.150, 6, 0.0108, 0.0132, 0.0018, "cord", t.axis)
    return t


def mallet():
    t = Tool("mallet", 2048, seed=23)
    t.handle(
        -0.115,
        0.290,
        0.0155,
        "ash_b",
        bend=0.003,
        steps=9,
        squash=1.1,
        tint=gripped(1.0, 0, 0.06, 0.28),
        profile=lambda k: 1.06 - 0.18 * math.sin(k * math.pi),
    )
    at = np.array([0, 0.22, 0])
    rows = [
        (-0.0750, 0.0425),
        (-0.0715, 0.0475),
        (-0.062, 0.0490),
        (-0.040, 0.0480),
        (0, 0.0500),
        (0.040, 0.0478),
        (0.062, 0.0492),
        (0.0700, 0.0470),
        (0.0750, 0.0405),
    ]
    loops = []
    for i, (z, r) in enumerate(rows):
        shape = ellipse(r, None, 14)
        # Flattened and chipped where it strikes.
        beat = 0.05 if i in (0, 1, 7, 8) else 0.018
        shape *= 1 + np.array([[t.rng.uniform(-beat, beat * 0.4)] for _ in shape])
        loops.append(plane(shape, at + Z * z, X, Y))
    t.loft(loops, "dark_b", lambda p, i, j: 1.18 if i in (0, 8) else 0.95, ("ash", "ash"))
    for z in (-0.052, 0.050):  # hoops of flat iron, with their nail
        ring = [
            (z - 0.0070, 0.0480),
            (z - 0.0065, 0.0512),
            (z + 0.0065, 0.0514),
            (z + 0.0070, 0.0480),
        ]
        t.loft(
            [plane(ellipse(r, None, 16), at + Z * q, X, Y) for q, r in ring],
            "rust",
            1.12,
            (None, None),
        )
        t.rivet(at + np.array([0.040, 0.0315, z]), (0.78, 0.62, 0), 0.0050, 0.0026)
        t.rivet(at + np.array([-0.0505, 0.006, z]), (-1, 0.1, 0), 0.0050, 0.0026)
    t.loft(
        [plane(slab(0.006, 0.026, 0.0015), (0, y, 0), X, Z) for y in (0.280, 0.2975)],
        "dark_a",
        1.2,
        ("dark", "dark"),
    )
    return t


def chisel():
    t = Tool("chisel", 4096, seed=29)
    wood = [
        (-0.046, 0.0105),
        (-0.038, 0.0125),
        (-0.018, 0.0150),
        (0.006, 0.0160),
        (0.030, 0.0148),
        (0.050, 0.0130),
        (0.062, 0.0145),
    ]
    t.tube(
        [(0, y, 0) for y, _ in wood],
        [r for _, r in wood],
        "dark_b",
        14,
        gripped(1.05, 0, 0.03, 0.15),
        ("dark", "dark"),
        0.025,
    )
    # Top hoop, mushroomed by the mallet, and split wood spilling over it.
    t.loft(
        [
            plane(ellipse(r, None, 16), (0, y, 0), X, Z)
            for y, r in ((0.050, 0.0135), (0.0505, 0.0160), (0.0605, 0.0166), (0.061, 0.0140))
        ],
        "iron",
        1.35,
        (None, None),
    )
    head = [(0.060, 0.0140), (0.0665, 0.0172), (0.0715, 0.0160), (0.0735, 0.0110)]
    t.loft(
        [
            plane(
                ellipse(r, None, 14) * [[1 + t.rng.uniform(-0.08, 0.10)] for _ in range(14)],
                (0, y, 0),
                X,
                Z,
            )
            for y, r in head
        ],
        "ash_b",
        0.95,
        (None, "ash"),
    )
    t.loft(
        [
            plane(ellipse(r, None, 14), (0, y, 0), X, Z)
            for y, r in ((-0.036, 0.0130), (-0.037, 0.0143), (-0.052, 0.0122), (-0.055, 0.0085))
        ],
        "iron",
        1.3,
    )
    rows = [
        (-0.052, 0.0110, 0.0100),
        (-0.066, 0.0100, 0.0080),
        (-0.078, 0.0200, 0.0062),
        (-0.086, 0.0235, 0.0055),
        (-0.118, 0.0240, 0.0050),
    ]
    loops = [plane(slab(w, h, h * 0.25), (0, y, 0), X, Z) for y, w, h in rows]
    t.coil(-0.0335, -0.0235, 4, 0.0135, 0.0135, 0.0015, "cord", sides=10)
    # The bevel is ground on the back, so the front face is flat down to the edge.
    loops.append(plane(slab(0.0240, 0.0009, 0.0003), (0, -0.1400, 0.0021), X, Z))
    t.loft(loops, "iron", 1.15, ("flat", "steel"), lambda i, j: "steel" if i == 4 else None)
    return t


def hand_plane():
    t = Tool("hand_plane", 3072, seed=31)
    # Body along Z, boat shaped, the sole flat at -0.045.
    rows = [
        (-0.120, 0.044, 0.022),
        (-0.114, 0.050, 0.027),
        (-0.070, 0.058, 0.031),
        (0.0, 0.062, 0.032),
        (0.060, 0.061, 0.034),
        (0.108, 0.053, 0.036),
        (0.118, 0.046, 0.033),
        (0.121, 0.040, 0.027),
    ]
    t.loft(
        [plane(slab(w, h, 0.005, 3), (0, -0.045 + h / 2, z), X, Y) for z, w, h in rows],
        "dark_b",
        lambda p, i, j: 1.0 + (0.18 if i in (0, 7) else 0) - 0.12 * (p[1] < -0.04),
        ("dark", "dark"),
    )
    # Handle in the fist, leaning a little forward.
    grip = curve(
        [
            (0, -0.022, -0.012),
            (0, -0.004, -0.003),
            (0, 0.018, 0.001),
            (0, 0.042, -0.003),
            (0, 0.058, -0.013),
        ],
        2,
    )
    t.tube(
        grip,
        [0.0200, 0.0162, 0.0145, 0.0142, 0.0148, 0.0142, 0.0138, 0.0142, 0.0120],
        "dark_a",
        10,
        gripped(1.35, 0.01, 0.03, 0.18),
        ("dark", "dark"),
        0.02,
        0.003,
        1.35,
    )
    # Front horn, polished by the left hand.
    horn = curve([(0, -0.016, 0.092), (0, 0.004, 0.090), (0, 0.024, 0.096), (0, 0.040, 0.110)], 2)
    t.tube(
        horn,
        [0.0150, 0.0118, 0.0110, 0.0118, 0.0122, 0.0108, 0.0078],
        "ash_b",
        9,
        0.86,
        ("ash", "ash"),
        0.02,
        0.002,
    )
    # Iron and wedge come out of the throat, leaning back.
    lean = unit([0, 0.82, -0.40])
    face = np.cross(lean, X)
    foot = np.array([0, -0.030, 0.062])
    t.loft(
        [plane(slab(0.037, 0.0042, 0.001), foot + lean * s, X, face) for s in (0, 0.066, 0.068)],
        "iron",
        1.3,
        ("flat", "steel"),
        lambda i, j: "steel" if i == 1 else None,
    )
    t.loft(
        [
            plane(slab(w, h, h * 0.3), foot - face * 0.0065 * 0 + lean * s + face * o, X, face)
            for s, w, h, o in (
                (0, 0.033, 0.010, 0.0065),
                (0.040, 0.031, 0.0085, 0.0062),
                (0.054, 0.024, 0.0070, 0.0055),
            )
        ],
        "ash_a",
        0.95,
        ("ash", "ash"),
    )
    t.loft(
        [plane(slab(0.043, 0.020, 0.002), (0, y, 0.066), X, Z) for y in (-0.0125, -0.0095)],
        "iron",
        0.42,
    )
    t.tube([(-0.0325, -0.022, 0.078), (0.0325, -0.022, 0.078)], 0.0042, "iron", 8, 1.3)
    # Cracked corner held by a plate with four nails.
    t.loft(
        [plane(slab(0.0022, 0.018, 0.0007), (0.0300, -0.030, z), X, Y) for z in (-0.080, -0.030)],
        "rust",
        1.15,
    )
    for y, z in ((-0.025, -0.073), (-0.035, -0.073), (-0.025, -0.037), (-0.035, -0.037)):
        t.rivet((0.0309, y, z), X, 0.0024, 0.0015)
    return t


def brush():
    t = Tool("brush", 3072, seed=37)
    t.handle(
        -0.115,
        0.115,
        0.0130,
        "ash_a",
        bend=0.002,
        steps=9,
        tint=gripped(1.02, 0, 0.05, 0.22),
        profile=lambda k: 0.92 + 0.28 * math.exp(-(((k - 0.12) / 0.12) ** 2)) + 0.35 * k**6,
    )
    t.coil(-0.098, -0.090, 2, 0.0165, 0.0165, 0.0018, "cord", t.axis)
    block = [
        (0.098, 0.040, 0.026),
        (0.108, 0.088, 0.034),
        (0.116, 0.112, 0.040),
        (0.142, 0.116, 0.042),
        (0.148, 0.110, 0.038),
    ]
    t.loft([plane(slab(w, d, 0.008, 3), (0, y, 0), X, Z) for y, w, d in block], "ash_b", 0.95)
    # Band of leather nailed over the roots of the bristles.
    t.loft(
        [
            plane(slab(w, d, 0.008, 3), (0, y, 0), X, Z)
            for y, w, d in (
                (0.126, 0.113, 0.040),
                (0.127, 0.1205, 0.0465),
                (0.149, 0.1205, 0.0465),
                (0.151, 0.112, 0.039),
            )
        ],
        "leather",
        1.15,
        (None, None),
    )
    for x in (-0.045, -0.015, 0.015, 0.045):
        for s in (-1, 1):
            t.rivet((x, 0.138 + t.rng.uniform(-0.002, 0.002), s * 0.0232), Z * s, 0.0034, 0.0018)
    # Old lime: the bristles are whiter and stuck together at the ends.
    core = [
        (0.144, 0.108, 0.036),
        (0.170, 0.110, 0.040),
        (0.200, 0.112, 0.036),
        (0.222, 0.104, 0.022),
    ]
    t.loft(
        [plane(slab(w, d, d * 0.42, 3), (0, y, 0), X, Z) for y, w, d in core],
        "bristle",
        lambda p, i, j: (0.42, 0.62, 0.85, 1.0)[i],
        (None, "flat"),
    )
    for row, z in enumerate((-0.0175, -0.006, 0.006, 0.0175)):
        for k in range(11):
            x = -0.051 + k * 0.0102 + t.rng.uniform(-0.002, 0.002)
            end = 0.240 - abs(t.rng.gauss(0, 0.009)) - 0.008 * abs(x / 0.05) ** 2
            path = [
                (x, 0.150, z),
                (x * 1.06, 0.195, z * 1.15 + 0.002),
                (x * 1.10 + t.rng.uniform(-0.003, 0.003), end, z * 0.8 + 0.006),
            ]
            tone = t.rng.uniform(0.86, 1.05)
            t.tube(
                path,
                [0.0056, 0.0062, 0.0034],
                "bristle",
                4,
                lambda p, i, j, g=tone: g * (0.52, 0.90, 1.12)[i],
                (None, "flat"),
                squash=0.7,
            )
    return t


def pestle():
    t = Tool("pestle", 3072, seed=41)
    rows = [
        (0.078, 0.0100),
        (0.076, 0.0150),
        (0.068, 0.0182),
        (0.058, 0.0175),
        (0.050, 0.0140),
        (0.030, 0.0142),
        (0.0, 0.0150),
        (-0.035, 0.0150),
        (-0.070, 0.0175),
        (-0.105, 0.0225),
        (-0.135, 0.0268),
        (-0.152, 0.0272),
        (-0.163, 0.0225),
        (-0.169, 0.0130),
        (-0.170, 0.0050),
    ]

    def tint(p, i, j):
        base = gripped(1.0, 0, 0.045, 0.24)(p, i, j)
        herbs = max(0.0, min(1.0, (-0.128 - p[1] + 0.008 * math.sin(j * 2.3)) / 0.025))
        return base * (1 - herbs) + np.array([0.62, 0.66, 0.42]) * herbs

    t.tube(
        [(0.0012 * math.sin(y * 30), y, 0) for y, _ in rows],
        [r for _, r in rows],
        "ash_a",
        14,
        tint,
        ("ash", "ash"),
        0.018,
    )
    # Turned grooves darkened by use, and a thong to hang it.
    for y, r in ((0.0465, 0.0150), (0.0400, 0.0147)):
        t.loft(
            [
                plane(ellipse(q, None, 14), (0, y + d, 0), X, Z)
                for d, q in ((-0.0018, r - 0.001), (0, r + 0.0006), (0.0018, r - 0.001))
            ],
            "dark_a",
            0.8,
            (None, None),
        )
    t.coil(0.050, 0.0545, 2, 0.0145, 0.0145, 0.0018, "leather", sides=10, tint=1.2)
    tail = [
        (0.015, 0.052, 0.004),
        (0.024, 0.048, 0.008),
        (0.026, 0.030, 0.010),
        (0.022, 0.012, 0.013),
    ]
    t.tube(curve(tail, 2), 0.0018, "leather", 5, 1.2)
    # A crack closed with two iron staples.
    for y in (-0.092, -0.116):
        r = 0.0205 if y > -0.1 else 0.0246
        path = [
            plane([[r * math.cos(a), r * math.sin(a)]], (0, y, 0), X, Z)[0]
            for a in (0.95, 1.2, 1.5, 1.75)
        ]
        t.tube(path, 0.0019, "iron", 5, 1.35)
    return t


def rolling_cloth():
    t = Tool("rolling_cloth", 2048, seed=43)
    n = 44
    folds = [t.rng.uniform(-0.12, 0.12) for _ in range(n)]

    def ring(y, r, deep, flat, wave=0.0, spin=0.0, drift=(0, 0)):
        points = []
        for k in range(n):
            a = 2 * math.pi * k / n
            pleat = (
                0.8 * math.sin(a * 5 + 1.9 * math.sin(a + 0.7) + spin)
                + 0.45 * math.sin(a * 9 + 1 - spin)
                + 0.12 * math.sin(a * 13)
            )
            rr = r * (1 + deep * pleat * (1 + folds[k])) * (1 + 0.22 * wave * math.cos(a - 0.4))
            # One corner of the cloth hangs low, another is caught up in the fist.
            drop = wave * (
                -0.030 * max(0, math.cos(a - 0.5)) ** 2
                + 0.028 * max(0, math.cos(a - 2.9)) ** 2
                - 0.016 * max(0, math.cos(a - 4.4)) ** 4
                + 0.005 * pleat
            )
            points.append(
                (rr * math.cos(a) + drift[0], y + drop, rr * math.sin(a) * flat + drift[1])
            )
        return np.array(points)

    outer = [
        ring(0.050, 0.012, 0.42, 0.8, 0.30, 1.1, (-0.014, 0.010)),
        ring(0.047, 0.026, 0.42, 0.75, 0.35, 0.9, (-0.010, 0.008)),
        ring(0.034, 0.024, 0.30, 0.85, 0.1, 0.5, (-0.004, 0.003)),
        ring(0.014, 0.0172, 0.16, 1.0, 0, 0.2),
        ring(-0.018, 0.0172, 0.18, 1.0, 0, 0),
        ring(-0.038, 0.021, 0.30, 0.95, 0.1, -0.2, (0.001, 0)),
        ring(-0.060, 0.026, 0.33, 0.85, 0.35, -0.5, (0.004, 0.001)),
        ring(-0.085, 0.033, 0.36, 0.78, 0.75, -0.8, (0.007, 0.003)),
        ring(-0.106, 0.038, 0.38, 0.74, 1.0, -1.0, (0.009, 0.004)),
    ]
    inner = [
        ring(-0.104, 0.034, 0.38, 0.70, 1.0, -1.0, (0.009, 0.004)),
        ring(-0.070, 0.016, 0.3, 0.7, 0.3, -0.5, (0.003, 0.001)),
    ]
    stain = np.array([0.80, 0.70, 0.58])

    def tint(p, i, j):
        a = 2 * math.pi * j / n
        crest = math.sin(a * 5 + 1.9 * math.sin(a + 0.7) - 0.12 * i + 0.4)
        dirt = max(0.0, math.sin(p[0] * 70 + 1) * math.sin(p[1] * 55 + 2)) if i > 4 else 0.25
        return (0.94 + 0.14 * crest) * (0.45 if i > 9 else 1) * (1 - dirt * (1 - stain))

    t.loft(outer + inner, "linen", tint, ("flat", "flat"))
    return t


def quill():
    t = Tool("quill", 6144, seed=47)
    spine = curve(
        [
            (0, -0.100, 0.0),
            (0, -0.04, 0.0015),
            (0, 0.02, 0.0005),
            (0, 0.09, -0.005),
            (0, 0.160, -0.020),
        ],
        4,
    )
    m = len(spine)

    def shaft(p, i, j):
        return np.array(INK) if p[1] < -0.082 else np.array([1.05, 1.0, 0.90])

    radii = [0.0004, 0.0016, 0.0021] + [
        0.0024 - 0.0017 * max(0, k - 4) / (m - 5) for k in range(m - 3)
    ]
    t.tube(spine, radii, "horn", 7, shaft)
    # Vanes: two thin sheets with a real thickness, wide on one side, with three splits.
    ys = [p[1] for p in spine]
    for s, widest in ((1, 0.0185), (-1, 0.0110)):
        cuts = (0.052, 0.098, 0.128) if s > 0 else (0.075, 0.115)
        edges = [0.012, *cuts, 0.158]
        for a, b in zip(edges, edges[1:]):
            loops = []
            for y in np.linspace(a + 0.0006, b, 5):
                k = (y - 0.012) / 0.146
                wide = widest * min(1, 0.30 + 2.6 * k) * (1 - max(0, (k - 0.55) / 0.45) ** 2 * 0.86)
                wide *= 0.86 if abs(y - b) < 1e-6 else 1.0
                z = np.interp(y, ys, [p[2] for p in spine])
                rise = wide * 0.75  # the barbs lean towards the tip
                near, far = np.array([0, y, z]), np.array([0, min(y + rise, 0.166), z - wide * 0.0])
                far = far + X * s * wide + Z * wide * (0.22 if s > 0 else 0.30)
                mid = (near + far) / 2 + Z * wide * 0.10
                h = Z * 0.00055
                loops.append([near + h, mid + h, far + h * 0.4, far - h * 0.4, mid - h, near - h])
            tone = t.rng.uniform(0.95, 1.05)
            t.loft(
                loops,
                "feather",
                lambda p, i, j, g=tone: g
                * np.array([1, 0.97, 0.93])
                * (1 - 0.45 * max(0, (p[1] - 0.115) / 0.05)),
            )
    # Loose down near the fingers.
    for k in range(7):
        s, y = (1, -1)[k % 2], 0.006 + 0.0025 * k
        path = [
            (0, y, 0.0005),
            (s * 0.006, y + 0.001, 0.004 - 0.001 * k),
            (s * 0.011, y - 0.003, 0.005 - 0.0015 * k),
        ]
        t.tube(path, [0.0012, 0.0011, 0.0003], "bristle", 4, 1.05, (None, "flat"))
    t.coil(
        -0.014,
        0.004,
        7,
        0.0023,
        0.0023,
        0.0011,
        "cord",
        sides=8,
        centre=lambda y: np.array([0, y, np.interp(y, ys, [p[2] for p in spine])]),
    )
    return t


def ledger_stamp():
    t = Tool("ledger_stamp", 4096, seed=53)
    rows = [
        (-0.040, 0.0190),
        (-0.036, 0.0200),
        (-0.031, 0.0170),
        (-0.025, 0.0105),
        (-0.012, 0.0095),
        (0.004, 0.0115),
        (0.018, 0.0165),
        (0.032, 0.0195),
        (0.043, 0.0185),
        (0.051, 0.0125),
        (0.054, 0.0050),
    ]
    t.tube(
        [(0, y, 0) for y, _ in rows],
        [r for _, r in rows],
        "dark_b",
        14,
        gripped(1.1, 0.02, 0.03, 0.10),
        ("dark", "dark"),
        0.015,
    )
    block = [
        (-0.0385, 0.050, 0.036),
        (-0.0405, 0.056, 0.042),
        (-0.0500, 0.057, 0.043),
        (-0.0525, 0.053, 0.039),
    ]
    t.loft([plane(slab(w, d, 0.004, 3), (0, y, 0), X, Z) for y, w, d in block], "ash_b", 0.95)
    # Carved face, black with ink: a frame, a bar and three marks.
    t.loft(
        [plane(slab(0.048, 0.034, 0.003, 3), (0, y, 0), X, Z) for y in (-0.051, -0.0560)],
        "dark_a",
        np.array(INK) * 2.2,
    )
    marks = [
        ((0, 0.0145), (0.046, 0.004)),
        ((0, -0.0145), (0.046, 0.004)),
        ((0.0212, 0), (0.0036, 0.026)),
        ((-0.0212, 0), (0.0036, 0.026)),
        ((0, 0.004), (0.028, 0.0042)),
        ((-0.010, -0.006), (0.006, 0.006)),
        ((0, -0.006), (0.006, 0.006)),
        ((0.010, -0.006), (0.006, 0.006)),
    ]
    for (x, z), (w, d) in marks:
        t.loft(
            [
                plane(slab(w - q, d - q, 0.0010), (x, y, z), X, Z)
                for y, q in ((-0.055, 0), (-0.0594, 0.0002), (-0.060, 0.0012))
            ],
            "dark_a",
            np.array(INK) * 1.5,
        )
    # Cord on the neck and the notch that marks the front.
    t.coil(-0.022, -0.012, 4, 0.0104, 0.0104, 0.0015, "rope", sides=10)
    t.rivet((0, -0.0455, 0.0210), Z, 0.0036, 0.0016, "steel", 1.0, 8)
    for s in (-1, 1):
        t.rivet((s * 0.0280, -0.0455, 0), X * s, 0.0026, 0.0014, "iron", 1.3)
    return t


def needle():
    """Netting shuttle of horn-coloured wood: point, tongue, forked heel, and the twine on it."""
    t = Tool("needle", 6144, seed=59)
    flat = lambda w, h=0.0042: slab(w, h, 0.0014, 3)
    # Pointed head down to the window.
    head = [
        (-0.050, 0.0030),
        (-0.046, 0.0075),
        (-0.036, 0.0140),
        (-0.022, 0.0195),
        (-0.008, 0.0222),
        (0.000, 0.0226),
    ]
    t.loft(
        [
            plane(flat(w, 0.0022 + 0.0022 * min(1, i / 2)), (0, y, 0), X, Z)
            for i, (y, w) in enumerate(head)
        ],
        "horn",
        lambda p, i, j: 0.86 + 0.2 * (i < 2),
    )
    for s in (-1, 1):  # sides of the window, then the prongs of the heel
        rows = [
            (-0.004, 0.0085, 0.0056),
            (0.012, 0.0092, 0.0044),
            (0.040, 0.0094, 0.0042),
            (0.062, 0.0082, 0.0064),
            (0.080, 0.0078, 0.0070),
            (0.098, 0.0088, 0.0052),
            (0.110, 0.0098, 0.0034),
        ]
        t.loft([plane(flat(w, 0.0044), (s * x, y, 0), X, Z) for y, x, w in rows], "horn", 0.92)
    bridge = [(0.054, 0.012), (0.060, 0.0185), (0.078, 0.0185), (0.084, 0.012)]
    t.loft([plane(flat(w, 0.0044), (0, y, 0), X, Z) for y, w in bridge], "horn", 0.88)
    t.tube(
        [(0, 0.058, 0), (0, 0.030, 0), (0, 0.014, 0), (0, 0.006, 0)],
        [0.0026, 0.0023, 0.0018, 0.0007],
        "horn",
        6,
        1.0,
    )
    # Twine: around the tongue and through the fork, lying along the shuttle on both faces.
    for s in (-1, 1):
        for k in range(5):
            x = (k - 2) * 0.0021
            z = 0.0032 + 0.0012 * (2 - abs(k - 2)) / 2
            path = [
                (x * 0.35, 0.012 + 0.0015 * abs(k - 2), s * 0.0018),
                (x * 0.9, 0.024, s * z),
                (x, 0.055, s * (z + 0.0006)),
                (x * 1.05, 0.082, s * z),
                (x * 0.8, 0.094, s * 0.0004),
            ]
            t.tube(path, 0.00115, "rope", 5, 0.95 + 0.05 * (k % 2))
    t.coil(0.038, 0.047, 4, 0.0124, 0.0052, 0.0011, "rope", sides=10)
    # The end that is being knotted.
    tail = [
        (0.0070, 0.092, 0.001),
        (0.013, 0.103, 0.004),
        (0.022, 0.092, 0.007),
        (0.026, 0.060, 0.008),
        (0.023, 0.020, 0.010),
        (0.027, -0.020, 0.009),
        (0.024, -0.060, 0.011),
    ]
    t.tube(curve(tail, 3), 0.0011, "rope", 5, 1.0)
    return t


def spindle():
    t = Tool("spindle", 4096, seed=61)
    # Shaft with a notch at the top, thicker in the middle, pointed below.
    shaft = [
        (-0.018, 0.0030),
        (-0.024, 0.0042),
        (-0.030, 0.0030),
        (-0.036, 0.0040),
        (-0.100, 0.0055),
        (-0.160, 0.0052),
        (-0.200, 0.0040),
        (-0.220, 0.0014),
    ]
    t.tube(
        [(0, y, 0) for y, _ in shaft],
        [r for _, r in shaft],
        "ash_b",
        9,
        0.92,
        ("ash", "flat"),
        0.02,
    )
    # Whorl of dark wood, turned with a groove.
    whorl = [
        (-0.162, 0.0060),
        (-0.1625, 0.0150),
        (-0.166, 0.0250),
        (-0.170, 0.0268),
        (-0.1725, 0.0250),
        (-0.175, 0.0268),
        (-0.180, 0.0240),
        (-0.186, 0.0140),
        (-0.187, 0.0060),
    ]
    t.loft(
        [plane(ellipse(r, None, 16), (0, y, 0), X, Z) for y, r in whorl],
        "dark_b",
        1.0,
        ("dark", "dark"),
    )
    # The spun yarn, wound as a double cone, with real turns on top of it.
    cop = [
        (-0.062, 0.0050),
        (-0.074, 0.0100),
        (-0.098, 0.0170),
        (-0.122, 0.0205),
        (-0.142, 0.0190),
        (-0.158, 0.0120),
        (-0.162, 0.0060),
    ]
    t.loft(
        [plane(ellipse(r, None, 12), (0, y, 0), X, Z) for y, r in cop],
        "bristle",
        np.array([0.96, 0.90, 0.80]) * 0.62,
        (None, None),
    )
    fat = lambda y: np.interp(-y, [-v for v, _ in cop], [r for _, r in cop])
    t.coil(-0.068, -0.156, 17, fat, fat, 0.0026, "bristle", sides=8, tint=(0.96, 0.90, 0.80))
    # Yarn: from the fingers to the notch, then down to the cop.
    path = [
        (0.0015, 0.012, 0.002),
        (0.0005, 0.0, 0.0008),
        (0, -0.018, 0),
        (0.0034, -0.0245, 0.0032),
        (0.0052, -0.034, 0.0012),
        (0.0060, -0.050, -0.001),
        (0.0080, -0.068, 0.001),
    ]
    t.tube(path, 0.0011, "bristle", 5, (0.96, 0.90, 0.80))
    t.coil(-0.0265, -0.0325, 3, 0.0032, 0.0032, 0.0010, "bristle", sides=8, tint=(0.96, 0.90, 0.80))
    # A tuft of fleece still to be spun, in the fingers.
    fleece = [
        (0.050, 0.004),
        (0.044, 0.010),
        (0.030, 0.0135),
        (0.014, 0.0105),
        (0.002, 0.0050),
        (-0.006, 0.0014),
    ]
    t.tube(
        [(0.002 * math.sin(y * 90), y, 0.002) for y, _ in fleece],
        [r for _, r in fleece],
        "bristle",
        9,
        (0.98, 0.94, 0.86),
        ("flat", "flat"),
        0.14,
    )
    return t


def rod():
    t = Tool("rod", 2048, seed=67)
    ys = [-0.35, -0.345, -0.20, 0.0, 0.20, 0.45, 0.75, 1.05, 1.35, 1.65, 1.95, 2.20]
    path = [(0.004 * math.sin(y * 5), y, 0.018 * max(0, y / 2.2) ** 2) for y in ys]
    thick = [
        0.0125,
        0.0148,
        0.0142,
        0.0130,
        0.0118,
        0.0104,
        0.0088,
        0.0074,
        0.0061,
        0.0049,
        0.0036,
        0.0022,
    ]
    t.tube(path, thick, "ash_a", 8, gripped(0.96, 0, 0.12, 0.26, -0.24), ("ash", "ash"), 0.03)
    t.axis = lambda y: np.array(
        [np.interp(y, ys, [p[k] for p in path]) if k != 1 else y for k in range(3)]
    )
    wide = lambda y: np.interp(y, ys, thick)
    # Knots of the hazel, left when the side shoots were cut.
    for y, a in ((0.31, 0.4), (0.62, 2.6), (0.98, 4.4), (1.42, 1.2)):
        out = np.array([math.cos(a), 0.25, math.sin(a)])
        t.rivet(t.axis(y) + out * wide(y) * 0.85, out, wide(y) * 0.62, 0.0035, "ash_b", 0.75)
    t.coil(-0.095, 0.085, 14, wide, wide, 0.0068, "leather", t.axis, 1.15, 8)
    t.coil(-0.330, -0.312, 3, wide, wide, 0.0030, "cord", t.axis, sides=8)
    # Splice of the tip, and the line that runs down to the grip.
    for y, turns in ((1.02, 4), (1.10, 4), (2.165, 5), (0.30, 3)):
        t.coil(y, y + turns * 0.0034, turns, wide, wide, 0.0016, "cord", t.axis, sides=7)
    line = [
        t.axis(y) + np.array([0, 0, wide(y) + 0.0012]) for y in (0.10, 0.31, 0.70, 1.06, 1.60, 2.17)
    ]
    t.tube(line, 0.0009, "bristle", 3, 0.75)
    return t


def rod_line():
    """Line, float and hook: its own node with the origin at the tip of the rod."""
    t = Tool("rod_line", 4096, seed=71)
    t.tube(
        curve([(0, 0, 0), (0.002, -0.35, 0.006), (0, -0.75, 0.003), (0, -1.17, 0)], 2),
        0.0009,
        "bristle",
        3,
        0.82,
    )
    cork = [
        (-1.160, 0.0020),
        (-1.163, 0.0060),
        (-1.180, 0.0125),
        (-1.195, 0.0135),
        (-1.212, 0.0095),
        (-1.226, 0.0030),
    ]
    t.tube(
        [(0, y, 0) for y, _ in cork],
        [r for _, r in cork],
        "ash_a",
        10,
        lambda p, i, j: np.array([0.95, 0.38, 0.28]) if i < 3 else np.array([1.05, 1.0, 0.92]),
    )
    t.tube([(0, -1.148, 0), (0, -1.240, 0)], [0.0022, 0.0018], "dark_a", 5)
    t.tube([(0, -1.235, 0), (0, -1.352, 0)], 0.0008, "bristle", 3, 0.82)
    hook = [
        (0, -1.350, 0),
        (0, -1.378, 0),
        (0, -1.393, 0.004),
        (0, -1.400, 0.0110),
        (0, -1.392, 0.0180),
        (0, -1.380, 0.0190),
    ]
    t.tube(curve(hook, 2), [0.0016] * 8 + [0.0013, 0.0010, 0.0005], "steel", 5)
    t.rivet((0, -1.300, 0.0), Z, 0.0036, 0.0030, "iron", 1.0)
    return t


def mug():
    t = Tool("mug", 3072, seed=73)
    middle, n = np.array([0, 0, 0.070]), 24

    # Eight staves: every third point sits in the joint between two of them.
    def ring(y, r, joint=0.945):
        shape = ellipse(r, None, n, math.pi / 24)
        shape[::3] *= joint
        return plane(shape, middle + Y * y, X, Z)

    wall = [
        (-0.0580, 0.0400),
        (-0.0560, 0.0428),
        (-0.030, 0.0420),
        (0.010, 0.0402),
        (0.0510, 0.0385),
        (0.0550, 0.0372),
    ]
    inside = [(0.0550, 0.0335), (0.0520, 0.0322), (0.0330, 0.0322)]
    loops = [ring(y, r) for y, r in wall] + [ring(y, r, 0.985) for y, r in inside]
    t.loft(
        loops,
        "ash_b",
        lambda p, i, j: (0.70 if j % 3 == 0 else 1.0)
        * (0.98 if i < 6 else (0.85, 0.60, 0.38)[i - 6]),
        ("ash", None),
    )
    # Ale, a finger below the rim, with the last of its foam.
    t.loft(
        [ring(0.0345, 0.0318, 1.0), ring(0.0350, 0.020, 1.0)],
        "leather",
        (1.9, 1.35, 0.75),
        (None, "flat"),
        u0=0.3,
    )
    for k in range(3):
        a = 0.9 + k * 0.62
        t.rivet(
            middle + np.array([math.cos(a) * 0.026, 0.0345, math.sin(a) * 0.026]),
            Y,
            0.0075 - k * 0.0015,
            0.0030,
            "bristle",
            1.05,
            7,
        )
    for y, r, lane in ((-0.036, 0.0424, "iron"), (0.034, 0.0397, "iron")):
        band = [
            (y - 0.0060, r - 0.002),
            (y - 0.0055, r + 0.0014),
            (y + 0.0055, r + 0.0010),
            (y + 0.0060, r - 0.002),
        ]
        t.loft(
            [plane(ellipse(q, None, 20), middle + Y * h, X, Z) for h, q in band],
            lane,
            1.2,
            (None, None),
        )
        t.rivet(
            middle + np.array([0.030, y, -0.0305 if y < 0 else -0.0275]),
            (0.7, 0, -0.7),
            0.0034,
            0.0020,
        )
    # Carved handle in the fist, pegged to a stave.
    path = curve(
        [
            (0, 0.0400, 0.0335),
            (0, 0.0430, 0.0140),
            (0, 0.0300, 0.0010),
            (0, 0.0, -0.0025),
            (0, -0.0290, 0.0030),
            (0, -0.0430, 0.0150),
            (0, -0.0440, 0.0300),
        ],
        2,
    )
    t.tube(
        path,
        [
            0.0092,
            0.0090,
            0.0092,
            0.0096,
            0.0094,
            0.0090,
            0.0088,
            0.0088,
            0.0090,
            0.0092,
            0.0092,
            0.0088,
            0.0085,
        ],
        "dark_b",
        9,
        gripped(1.1, 0, 0.03, 0.12),
        (None, None),
        0.02,
        squash=1.25,
    )
    return t


def scraper():
    t = Tool("scraper", seed=79)
    bar = (
        lambda k: 0.90
        + 0.30 * math.exp(-(((k - 0.5) / 0.20) ** 2))
        + 0.12 * (math.exp(-((k / 0.05) ** 2)) + math.exp(-(((k - 1) / 0.05) ** 2)))
    )
    t.handle(
        -0.15,
        0.45,
        0.0150,
        "ash_b",
        bend=-0.010,
        steps=13,
        tint=gripped(1.0, 0, 0.06, 0.28, 0.30),
        profile=bar,
    )
    # Curved blade let into the wood.
    rows, a, b = [], 0.045, 0.255
    for i, y in enumerate(np.linspace(a, b, 9)):
        k = (y - a) / (b - a) * 2 - 1
        front = 0.066 - 0.014 * k * k - (0.0015 if i in (3, 6) else 0)
        front -= 0.022 if i in (0, 8) else 0
        rows.append(((0, y, 0.004), (0, y, front), 1.0 if 0 < i < 8 else 0.7))
    blade(t, rows, 0.0042, 0.0008, 0.36, tint=1.1)
    for s in (-1, 1):
        for y in (0.085, 0.215):
            p = t.axis(y)
            t.loft(
                [
                    plane(
                        slab(0.0030, w, 0.0009),
                        p * [1, 0, 1] + np.array([s * 0.0150 * q, h, 0.012]),
                        X,
                        Z,
                    )
                    for h, w, q in (
                        (y - 0.016, 0.020, 1),
                        (y - 0.013, 0.027, 1.08),
                        (y + 0.013, 0.027, 1.08),
                        (y + 0.016, 0.020, 1),
                    )
                ],
                "rust",
                1.1,
            )
            t.rivet(p + np.array([s * 0.0175, 0, 0.006]), X * s, 0.0044, 0.0026)
            t.rivet(p + np.array([s * 0.0175, 0, 0.019]), X * s, 0.0044, 0.0026)
    # Leather on the right grip, cord on the left one: two repairs, two moments.
    t.coil(-0.058, 0.034, 8, 0.0148, 0.0148, 0.0060, "leather", t.axis, 1.05, 9)
    t.coil(0.282, 0.318, 6, 0.0148, 0.0148, 0.0030, "rope", t.axis, 1.0, 9)
    return t


def adze():
    t = Tool("adze", 2560, seed=83)
    # Long S of the handle, shaved with a knife, with a knob that stops the hand.
    ys = np.linspace(-0.13, 0.440, 13)
    path = [
        (0, y, 0.016 * (math.sin((y - 0.02) * 7.0) - math.sin(-0.14)) * (1 if y > -0.05 else 0.8))
        for y in ys
    ]
    thick = [
        0.0160,
        0.0172,
        0.0148,
        0.0140,
        0.0140,
        0.0142,
        0.0140,
        0.0138,
        0.0138,
        0.0140,
        0.0145,
        0.0145,
        0.0140,
    ]
    t.tube(
        path,
        thick,
        "ash_a",
        10,
        gripped(1.0, 0, 0.06, 0.28, 0.26),
        ("ash", "ash"),
        0.03,
        0.004,
        1.2,
    )
    t.axis = lambda y: np.array([0, y, np.interp(y, ys, [p[2] for p in path])])
    c = t.axis(0.42)
    # Forged eye, square poll behind.
    body = [
        (-0.052, 0.022, 0.022, 0.003),
        (-0.048, 0.026, 0.026, 0.004),
        (-0.028, 0.026, 0.028, 0.004),
        (-0.021, 0.038, 0.034, 0.006),
        (0.021, 0.038, 0.034, 0.006),
        (0.030, 0.034, 0.022, 0.005),
    ]
    # The blade flares and curves down towards the hand; its edge lies across the handle.
    wing = [
        (0.060, 0.044, 0.0125, -0.003),
        (0.095, 0.058, 0.0085, -0.011),
        (0.125, 0.072, 0.0062, -0.022),
        (0.148, 0.082, 0.0048, -0.034),
        (0.166, 0.087, 0.0010, -0.046),
    ]
    loops = [plane(slab(w, h, b), c + Z * z, X, Y) for z, w, h, b in body]
    for i, (z, w, h, drop) in enumerate(wing):
        q = plane(slab(w, h, h * 0.35), c + Z * z + Y * drop, X, unit([0, 1, 0.12 + 0.16 * i]))
        q[:, 2] -= ((q[:, 0] / w * 2) ** 2) * 0.004 * i
        loops.append(q)
    t.loft(
        loops, "iron", 1.12, ("steel", "steel"), lambda i, j: "steel" if i >= 9 or i == 0 else None
    )
    t.loft(
        [plane(slab(0.004, 0.022, 0.001), c * [0, 0, 1] + Y * y, X, Z) for y in (0.432, 0.4465)],
        "rust",
        1.2,
    )
    t.coil(0.366, 0.396, 5, 0.0145, 0.0172, 0.0030, "rope", t.axis, sides=10)
    for s in (-1, 1):
        t.rivet(c + np.array([s * 0.019, 0, 0]), X * s, 0.0050, 0.0026)
    return t


# name: the parts of the glb, as (function, position of the node)
TOOLS = {
    f.__name__: [(f, (0, 0, 0))]
    for f in (
        broom,
        rake,
        hoe,
        shovel,
        knife,
        cleaver,
        nail_hammer,
        mallet,
        chisel,
        hand_plane,
        brush,
        pestle,
        rolling_cloth,
        quill,
        ledger_stamp,
        needle,
        spindle,
        rod,
        mug,
        scraper,
        adze,
    )
}
TOOLS["rod"].append((rod_line, (0.0, 2.2, 0.018)))
