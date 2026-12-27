"""Carrying frog of the land weapons: a leather plate with two buckled straps that hold the haft
against the back or the belt. Drawn along +Y for a haft of radius RADIUS at the origin, with its
plate on -Z (the wearer's side); WeaponVisual scales it to the weapon (Weapon.stow_holder_fit)."""

import math

import numpy as np
from mathutils import Matrix, Vector
from regional_kit import LANDS, TAU, Piece, charm, pick
from weapon_kit import rivet, solid, spline, sweep

RADIUS = 0.022
KINDS = ["stow_frog"]


def _strap(y, half, thick):
    """One turn of leather around the haft, open to the plate behind it."""
    r = RADIUS + thick * 0.5 + 0.0004
    path = [(r * 1.25, y, -r - 0.0045), (r * 1.06, y, -r * 0.55)]
    path += [(r * math.cos(a), y, r * math.sin(a)) for a in np.linspace(0.0, math.pi, 13)]
    path += [(-r * 1.06, y, -r * 0.55), (-r * 1.25, y, -r - 0.0045)]
    section = [(b * thick * 0.5, a * half) for a, b in ((-1, -0.6), (-0.9, -1), (0.9, -1), (1, -0.6), (1, 0.6), (0.9, 1), (-0.9, 1), (-1, 0.6))]
    return sweep(spline(path, 44), 1.0, section=section, up=[(0, 1, 0)] * 44)


def frog(land):
    p = Piece(land, 98)
    metal = pick(land, "iron", "bronze", "floeiron") if land in LANDS else "collar"
    back = -RADIUS - 0.0062
    outline = []
    for k in range(40):
        a = TAU * k / 40
        c, s = math.cos(a), math.sin(a)
        outline.append((0.034 * math.copysign(abs(c) ** 0.55, c), 0.066 * math.copysign(abs(s) ** 0.45, s)))
    p.put("leather", solid(outline, 0.0052, 0.0014, 2), Matrix.Translation((0, 0, back)))
    # Stitches along the rim.
    for k in range(44):
        a = TAU * k / 44
        c, s = math.cos(a), math.sin(a)
        at = Vector((0.0295 * math.copysign(abs(c) ** 0.55, c), 0.061 * math.copysign(abs(s) ** 0.45, s), back + 0.0028))
        way = Vector((-s * 0.0295, c * 0.061, 0)).normalized() * 0.0026
        p.put("cord", sweep([at - way, at + Vector((0, 0, 0.0007)), at + way], 0.0006, 5))
    for y in (-0.036, 0.036):
        p.put("leather", _strap(y, 0.0098, 0.0030))
        front = RADIUS + 0.0046
        buckle = [(0.0085 * c, y + 0.0135 * s, front) for c, s in ((1, 0.7), (0.7, 1), (-0.7, 1), (-1, 0.7), (-1, -0.7), (-0.7, -1), (0.7, -1), (1, -0.7))]
        p.put(metal, sweep(spline(buckle + buckle[:1], 30)[:-1], 0.0016, 8, closed=True))
        p.put(metal, sweep([(-0.0088, y, front + 0.0004), (0, y, front + 0.0016), (0.0090, y, front + 0.0010)], 0.0011, 7))
        for s in (1, -1):
            p.put(metal, rivet((s * 0.0290, y, back + 0.0024), (0, 0, 1), 0.0032))
    if land in LANDS:
        charm(p, (0.030, -0.048, back + 0.004), 0.042)
    return p
