"""Stillmere's hidden cache (plate 02): an eel trap sunk beside a jetty, and the far-away sign,
a knot with a red-brown ribbon on the railing post.

Cache origin: on the WATER SURFACE under the trap, where it floats once hauled up and opened.
It is modelled closed, sunk SINK metres below that; the "open" clip brings it up.
The rope runs to ANCHOR, the knot on the post: place `stillmere_cache_sign` (origin at the post's
foot, on the deck) at SIGN_AT in the cache's space."""

import math
import random

from mathutils import Matrix, Vector

from kit import TAU, Container, Piece, binder, surface, weapon_kit as wk
from land_stillmere import R, T, circle, laid, round_weave, straw, stud

CONTAINERS = {}
SINK = 0.95
DECK = 1.07  # the piers of the village stand this high over the water
KNOT_HEIGHT = 0.86
ANCHOR = Vector((-0.90, DECK + KNOT_HEIGHT, 0.075))
SIGN_AT = (-0.90, DECK, 0.0)
EYE = Vector((-0.378, 0.372, 0.0))


def container(fn):
    CONTAINERS["stillmere_" + fn.__name__] = fn
    return fn


def _lid_height(r):
    return 0.418 + 0.110 * max(0.0, 1 - (r / 0.33) ** 2)


def _funnel(part, side):
    """Mouth of the trap: a flaring cage of split reed pointing down and out."""
    top = Vector((side * 0.165, 0.235, 0.100))
    low = Vector((side * 0.330, 0.122, 0.205))
    axis = wk.aim(low - top, top)
    length = (low - top).length
    for k in range(22):
        a = TAU * k / 22
        part.put("waxed" if k % 3 else "oak", wk.sweep([(r * math.cos(a), y, r * math.sin(a)) for r, y in ((0.080, -0.01), (0.112, length * 0.55), (0.146, length + 0.012))], 0.0085, 4), axis)
    for r, y, thick in ((0.104, length * 0.45, 0.009), (0.138, length * 0.90, 0.012)):
        part.put("ochrecord", wk.torus((0, y, 0), r, thick, "Y", 40, 8), axis)
    # Dark throat behind the slats, so that the mouth reads deep.
    part.put("barkcord", wk.lathe([(0.070, 0.0), (0.122, length * 0.95), (0.114, length * 0.95), (0.062, 0.0)], 22, 0.0), axis)
    part.put("pitch", wk.lathe([(0, 0.0), (0.066, 0.0), (0.066, 0.012), (0, 0.012)], 20, 0.0), axis)


def _rope(part, pulled):
    """The haul line, from the knot on the post to the eye of the trap."""
    if pulled:
        eye = EYE
        mids = [ANCHOR.lerp(eye, f) + Vector((0, -0.16 * math.sin(math.pi * f), 0.02 * math.sin(math.pi * f))) for f in (0.2, 0.4, 0.6, 0.8)]
    else:
        eye = EYE - Vector((0, SINK, 0))
        mids = [ANCHOR.lerp(eye, f) for f in (0.2, 0.4, 0.6, 0.8)]
    part.put("hemp", laid([ANCHOR, *mids, eye + Vector((-0.012, 0.022, 0))], 0.0165, 30, 150, 5))


@container
def cache():
    """Sunken eel trap, 0.75 m: hauled up by its rope, it swings, settles on the water, the wooden
    peg turns and the lid tips back on the oilcloth parcel and the painted lure."""
    c = Container("stillmere_cache", 71, 4.0)
    rng = random.Random(71)
    down = Vector((0, -SINK, 0))
    at = lambda p: tuple(Vector(p) + down)  # noqa: E731
    low = T(0, -SINK, 0)
    # The drum hangs from the eye: its pivot is there, so that the swing keeps the rope tied.
    trap = c.part("Trap", at(EYE))
    drum = Piece("stillmere", 7)

    def radius(y):
        return 0.318 + 0.026 * math.sin(math.pi * min(1.0, max(0.0, (y - 0.09) / 0.31)))

    round_weave(drum, radius, 0.118, 12, 0.0245, 30, n=84)
    drum.put("barkcord", wk.lathe([(0, 0.100), (0.306, 0.100), (0.330, 0.25), (0.306, 0.392), (0.292, 0.392), (0.316, 0.25), (0.292, 0.118), (0, 0.118)], 52, 0.0))
    for y, r, thick in ((0.106, 0.320, 0.022), (0.398, 0.322, 0.024)):
        drum.put("hemp", wk.rope(circle(r, y, 64), thick, closed=True))
    for k in range(5):
        a = TAU * k / 5 + 0.95
        drum.put("ochrecord", wk.rope([((radius(y) + 0.017) * math.cos(a), y, (radius(y) + 0.017) * math.sin(a)) for y in (0.10, 0.18, 0.26, 0.34, 0.40)], 0.0135))
    for side in (-1, 1):
        _funnel(drum, side)
    # Rope eye on the left rim.
    drum.put("hemp", wk.torus((EYE.x + 0.012, EYE.y, 0), 0.034, 0.011, "Z", 24, 8))
    drum.put("ochrecord", wk.torus((-0.345, 0.385, 0), 0.030, 0.010, "Z", 20, 8))
    # Staple of the peg.
    drum.put("oak", wk.box((0, 0.372, 0.352), (0.090, 0.030, 0.020), 0.006))
    # Inside: false floor, wet straw, the oilcloth parcel tied with cord, the lure.
    drum.put("barkcord", wk.lathe([(0, 0.275), (0.300, 0.275), (0.300, 0.295), (0, 0.298)], 40, 0.002))
    straw(drum, rng, 120, 0.22, 0.22, 0.298, 0.322, 0.13, 0.0034, ("mossreed", "reed", "seareed"))
    goods = Piece("stillmere", 13)  # taken away once found
    parcel = T(-0.075, 0.362, -0.010) @ R(18) @ Matrix.Scale(1.12, 4)
    goods.put("canvas", binder.soft_box((0, 0, 0), (0.230, 0.085, 0.190), 6, 0.15, 9, 18, 36), parcel)
    goods.put("hemp", wk.sweep([(-0.118, 0.0, 0.0), (-0.085, 0.043, 0), (0.0, 0.047, 0), (0.085, 0.043, 0), (0.118, 0.0, 0)], 0.0055, 6), parcel)
    goods.put("hemp", wk.sweep([(0, 0.0, -0.098), (0, 0.043, -0.068), (0, 0.047, 0), (0, 0.043, 0.068), (0, 0.0, 0.098)], 0.0055, 6), parcel)
    knot = Piece("stillmere", 3)
    binder.tie_ends(knot, (0, 0.052, 0), "hemp", 0.0045, 0.055, 4)
    goods.take(knot, parcel)
    lure = T(0.135, 0.352, 0.050) @ R(48) @ Matrix.Scale(1.2, 4)
    spindle = lambda pts: wk.lathe(pts, 20, 0.001)  # noqa: E731
    goods.put("redcord", spindle([(0, 0.010), (0.028, 0.012), (0.026, 0.050), (0.015, 0.082), (0, 0.092)]), lure @ R(90, "X"))
    goods.put("bone", spindle([(0, -0.095), (0.008, -0.090), (0.022, -0.040), (0.028, 0.008), (0, 0.012)]), lure @ R(90, "X"))
    for s in (-1, 1):
        goods.put("pitch", wk.pebble((s * 0.020, 0.012, 0.050), (0.006, 0.006, 0.006), 2, 0.0, 2), lure)
    for z in (-0.092, 0.092):
        sign = 1 if z > 0 else -1
        goods.put("marshiron", wk.torus((0, 0, z + sign * 0.008), 0.010, 0.0022, "Y", 16, 6), lure)
        for a in (-1, 0, 1):
            hook = [(0, 0, z + sign * 0.014), (a * 0.006, 0, z + sign * 0.040), (a * 0.022, 0, z + sign * 0.044), (a * 0.028 + (0.008 if not a else 0), 0.004, z + sign * 0.028)]
            goods.put("marshiron", wk.sweep(wk.spline(hook, 14), lambda f: 0.0030 * (1 - 0.75 * f), 5), lure)
    trap.take(drum, low)
    c.part("Goods", at(EYE), "Trap").take(goods, low)
    trap.move(0.0, 0.62, shift=(0, SINK, 0))
    trap.move(0.08, 0.30, turn=(0, 0, -17))
    trap.move(0.46, 0.64, turn=(0, 0, 17))
    # A small dip and recovery as it meets the water.
    trap.move(0.62, 0.69, shift=(0, -0.030, 0))
    trap.move(0.69, 0.78, shift=(0, 0.030, 0))
    rope = c.part("Rope")
    _rope(rope, False)
    hauled = Piece("stillmere", 1)
    _rope(hauled, True)
    rope.morph(hauled, 0.0, 0.62)
    # Lid, hinged on the back rim.
    hinge = (0, 0.418, -0.335)
    lid = c.part("Lid", at(hinge), "Trap")
    cover = Piece("stillmere", 9)
    for k in range(13):
        r = 0.026 + 0.0236 * k
        cover.put("waxed" if k % 4 else "ochrecord", wk.sweep(circle(r, _lid_height(r), 44), 0.0136, 5, closed=True))
    cover.put("ochrecord", wk.pebble((0, _lid_height(0), 0), (0.026, 0.014, 0.026), 2, 0.05, 2))
    for k in range(14):
        a = TAU * k / 14
        cover.put("barkcord", wk.sweep(wk.spline([(r * math.cos(a), _lid_height(r) + 0.013, r * math.sin(a)) for r in (0.04, 0.12, 0.20, 0.28, 0.325)], 14), 0.0042, 4))
        cover.put("ochrecord", wk.sweep(wk.spline([(r * math.cos(a), _lid_height(r) - 0.013, r * math.sin(a)) for r in (0.04, 0.12, 0.20, 0.28, 0.315)], 10), 0.0045, 4))
    cover.put("hemp", wk.rope(circle(0.326, 0.428, 64), 0.022, closed=True))
    cover.put("hemp", wk.rope(wk.spline([(-0.05, 0.520, 0), (-0.028, 0.562, 0), (0.028, 0.562, 0), (0.05, 0.520, 0)], 20), 0.014))
    for x in (-0.09, 0.09):
        cover.put("ochrecord", wk.torus((x, 0.408, -0.335), 0.028, 0.009, "X", 18, 8))
    cover.put("ochrecord", wk.torus((0, 0.406, 0.356), 0.022, 0.007, "X", 18, 8))
    lid.take(cover, low)
    lid.move(0.74, 1.0, turn=(-108, 0, 0), ease="lid")
    peg = c.part("Peg", at((0, 0.372, 0.372)), "Trap")
    peg.put("oak", wk.lathe([(0, -0.050), (0.009, -0.046), (0.011, 0), (0.009, 0.046), (0, 0.050)], 12, 0.001), T(0, -SINK + 0.392, 0.374))
    peg.put("oak", wk.box((0, -SINK + 0.372, 0.372), (0.016, 0.050, 0.014), 0.004))
    peg.move(0.64, 0.76, turn=(0, 0, 95))
    return c


@container
def cache_sign():
    """Jetty railing post with the knot and the red-brown ribbon that mark the sunken trap."""
    c = Container("stillmere_cache_sign", 81)
    body = c.part("Body")
    body.put("tarwood", binder.plank((0, 0.56, 0), (0.115, 1.12, 0.115), 3, "Y", 10, 0.008))
    body.put("tarwood", binder.plank((0, KNOT_HEIGHT, -0.078), (0.96, 0.095, 0.042), 5, "X", 9, 0.006))
    for x in (-0.028, 0.028):
        body.put("marshiron", stud((x, KNOT_HEIGHT, 0.058), (0, 0, 1), 0.009))
    moss = random.Random(5)
    for k in range(34):
        a, y = k * 2.4, moss.uniform(0.012, 0.11) if k % 3 else 0.012
        x, z = 0.062 * math.copysign(abs(math.cos(a)) ** 0.3, math.cos(a)), 0.062 * math.copysign(abs(math.sin(a)) ** 0.3, math.sin(a))
        body.put(("mossreed", "mossrag")[k % 2], wk.pebble((x, y, z), (0.020, 0.011 + 0.008 * (k % 2), 0.020), k, 0.3, 1))

    def turns(path, r=0.0125, twists=12):
        body.put("hemp", laid(path, r, twists, 60, 5))

    # Crossed lashing round post and rail.
    for s in (1, -1):
        turns([(-0.078, KNOT_HEIGHT + s * 0.060, -0.040), (-0.058, KNOT_HEIGHT + s * 0.052, 0.064), (0, KNOT_HEIGHT, 0.078),
               (0.058, KNOT_HEIGHT - s * 0.052, 0.064), (0.078, KNOT_HEIGHT - s * 0.060, -0.040), (0.0, KNOT_HEIGHT - s * 0.064, -0.112),
               (-0.078, KNOT_HEIGHT - s * 0.060, -0.040)], 0.012, 14)
    for dy in (-0.022, 0.022):
        turns([(0.066 * math.sin(TAU * k / 8), KNOT_HEIGHT + dy, 0.066 * math.cos(TAU * k / 8)) for k in range(9)], 0.012, 12)
    knot = Vector((0.012, KNOT_HEIGHT, 0.092))
    body.put("redcord", wk.pebble(knot, (0.034, 0.032, 0.022), 6, 0.16, 3))
    for k, lean in enumerate((-35, 40, 90)):
        body.put("redcord", wk.torus((0, 0, 0), 0.028, 0.0085, "Y", 18, 6), T(*knot) @ R(lean, "Z") @ R(30, "X"))
    # Ribbon tails.
    for k, (x, drop, out, width) in enumerate(((0.060, 0.32, 0.030, 0.042), (0.115, 0.25, 0.055, 0.040), (0.030, 0.21, 0.018, 0.032), (0.165, 0.11, 0.045, 0.032))):
        path = [knot, knot + Vector((x * 0.55, -0.025, out)), knot + Vector((x * 0.85, -drop * 0.55, out * 0.9)), knot + Vector((x, -drop, out * 0.7))]
        body.put("oxblood" if k % 2 else "redcord", binder.ribbon(path, width, k + 2, 0.5, 0.0016, (0.15, 0, 1), 16))
    turns([(-0.012, KNOT_HEIGHT - 0.01, 0.082), (-0.022, 0.70, 0.080), (-0.010, 0.55, 0.076), (-0.024, 0.42, 0.080)], 0.014, 14)
    body.put("hemp", wk.pebble((-0.024, 0.41, 0.080), (0.021, 0.020, 0.020), 3, 0.2, 3))
    for k in range(9):
        a = k * 2.4
        body.put("hemp", wk.sweep([(-0.024, 0.41, 0.080), (-0.024 + 0.022 * math.cos(a), 0.355 + 0.006 * (k % 3), 0.080 + 0.012 * math.sin(a))], 0.0032, 4))
    return c
