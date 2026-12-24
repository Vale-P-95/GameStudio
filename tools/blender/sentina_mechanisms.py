"""Meccanismi della Sentina di Wyrmcrest (tavole 302 e 315), in Blender e senza crediti (D-055).

Uso:  python tools/blender/sentina_mechanisms.py [uscita]
Scrive great_wheel, wheel_frame, bucket_chain, hand_wheel e punt in formato GLB. I materiali escono
senza immagini: nel gioco SentinaProps li veste con le superfici 4K condivise (stesso nome).
Coordinate come in Godot (x, su, z), metri. Le UV sono in metri divisi per la misura del tile, con le
fibre del legno lungo il lato lungo di ogni pezzo.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sentina_model import Model, Matrix, Vector


def around(angle, radius, x=0.0):
    """Punto sulla ruota (asse lungo x) e base con y verso l'esterno e z lungo il giro."""
    out = Vector((0, math.cos(angle), math.sin(angle)))
    along = Vector((0, -math.sin(angle), math.cos(angle)))
    return Vector((x, 0, 0)) + out * radius, Matrix((Vector((1, 0, 0)), out, along)).transposed()


def great_wheel(radius=7.0, width=3.0):
    """La ruota a pedana: due fasce di doghe, tavole del cammino, raggi, cerchi e mozzo di ferro."""
    m = Model(302)
    half = width / 2
    staves = 72
    chord = math.tau * radius / staves
    for i in range(staves):
        a = math.tau * i / staves
        # La pedana: tavole traverse su cui si cammina, con qualche listello per il piede.
        at, basis = around(a, radius - 0.14)
        m.box((width - 0.2, 0.16, chord * 0.93), at, "wood_salt_scuro", basis, jitter=0.02)
        if i % 3 == 0:
            at, basis = around(a, radius - 0.27)
            m.box((width - 0.7, 0.1, 0.14), at, "wood_salt", basis, bevel=0.02)
        for side in (-half, half):
            # Fascia: due giri di doghe curve sfalsate.
            for ring, depth in enumerate((0.34, 1.02)):
                at, basis = around(a + ring * math.tau / staves / 2, radius - depth, side)
                length = math.tau * (radius - depth) / staves
                m.box((0.22 + 0.03 * ring, 0.66, length * 0.97), at, "wood_salt_scuro", basis,
                      bevel=0.025, jitter=0.03)
    for side in (-half, half):
        face = side + math.copysign(0.15, side)
        for i in range(48):
            a = math.tau * (i + 0.5) / 48
            for r, deep in ((radius - 0.12, 0.2), (radius - 1.38, 0.16)):
                at, basis = around(a, r, face)
                m.box((0.07, deep, math.tau * r / 48 * 1.04), at, "iron_worn_nero", basis, bevel=0.015)
                m.cylinder(0.055, 0.07, at + Vector((math.copysign(0.05, side), 0, 0)),
                           "iron_worn_ruggine", sides=6, bevel=0.012)
        # Otto raggi doppi per faccia, con piastra e bulloni dove entrano nella fascia.
        for k in range(8):
            a = math.tau * k / 8
            for lean in (-0.2, 0.2):
                tip, basis = around(a, radius - 1.3, side)
                root, _ = around(a + lean * 3.2, 0.75, side)
                m.beam(root, tip, 0.2, 0.26, "wood_salt")
            at, basis = around(a, radius - 0.8, side + math.copysign(0.19, side))
            m.box((0.06, 1.5, 0.55), at, "iron_worn_nero", basis, bevel=0.015)
            for dy in (-0.55, 0.0, 0.55):
                for dz in (-0.17, 0.17):
                    bolt = at + basis @ Vector((0, dy, dz)) + Vector((math.copysign(0.05, side), 0, 0))
                    m.cylinder(0.05, 0.08, bolt, "iron_worn_ruggine", sides=6, bevel=0.01)
        m.cylinder(1.0, 0.34, (side, 0, 0), "wood_salt_scuro", sides=24)
        m.cylinder(0.78, 0.2, (face + math.copysign(0.1, side), 0, 0), "iron_worn_nero", sides=24)
        for k in range(12):
            at, _ = around(math.tau * k / 12, 0.6, face + math.copysign(0.22, side))
            m.cylinder(0.07, 0.12, at, "iron_worn_ruggine", sides=6, bevel=0.012)
    m.cylinder(0.42, width + 1.6, (0, 0, 0), "wood_salt_scuro", sides=14)
    for x in (-half - 0.55, -half + 0.3, half - 0.3, half + 0.55):
        m.cylinder(0.48, 0.14, (x, 0, 0), "iron_worn_nero", sides=18)
    return m


def wheel_frame(axle=7.2, width=3.0):
    """I due cavalletti che reggono l'asse; l'origine è a terra sotto il centro della ruota."""
    m = Model(303)
    for side in (-1.0, 1.0):
        x = side * (width / 2 + 0.55)
        for z in (-2.6, 2.6):
            m.beam((x, 0.3, z), (x, axle - 0.45, z * 0.12), 0.42, 0.42, "wood_salt", bevel=0.05)
            m.box((0.9, 0.34, 0.9), (x, 0.17, z), "wood_salt_muschio", bevel=0.06)
            for y in (0.7, axle - 0.9):
                t = (y - 0.3) / (axle - 0.75)
                m.box((0.52, 0.12, 0.54), (x, y, z + (z * 0.12 - z) * t), "iron_worn_nero", bevel=0.02)
        for y, reach in ((2.4, 1.9), (4.8, 1.05)):
            m.beam((x, y, -reach - 0.3), (x, y, reach + 0.3), 0.24, 0.3, "wood_salt")
        m.beam((x, 2.4, -1.9), (x, 4.8, 1.05), 0.18, 0.2, "wood_salt")
        m.beam((x, 2.4, 1.9), (x, 4.8, -1.05), 0.18, 0.2, "wood_salt")
        m.box((0.6, 0.5, 1.3), (x, axle - 0.62, 0), "wood_salt_scuro", bevel=0.08)
        m.ring(0.56, 0.09, (x, axle, 0), "iron_worn_nero", segments=20)
    return m


def bucket(m, at, tip):
    """Un secchio di doghe cerchiato, inclinato di `tip` radianti."""
    basis = Matrix.Rotation(tip, 3, "X")
    for k in range(12):
        a = math.tau * k / 12
        out = Vector((math.cos(a), 0, math.sin(a)))
        side = Vector((-math.sin(a), 0, math.cos(a)))
        turn = basis @ Matrix((side, Vector((0, 1, 0)), out)).transposed()
        m.box((0.23, 0.8, 0.06), Vector(at) + basis @ (out * 0.42), "wood_salt_scuro", turn, bevel=0.012)
    m.cylinder(0.4, 0.07, Vector(at) + basis @ Vector((0, -0.36, 0)), "wood_salt_scuro", "y", 12)
    for y in (-0.25, 0.25):
        piece_at = Vector(at) + basis @ Vector((0, y, 0))
        for k in range(12):
            a = math.tau * (k + 0.5) / 12
            out = Vector((math.cos(a), 0, math.sin(a)))
            side = Vector((-math.sin(a), 0, math.cos(a)))
            turn = basis @ Matrix((side, Vector((0, 1, 0)), out)).transposed()
            m.box((0.25, 0.07, 0.035), piece_at + basis @ (out * 0.465), "iron_worn_ruggine", turn, bevel=0.008)


def chain(m, a, b, link=0.17):
    """Catena di anelli alternati da `a` a `b`."""
    a, b = Vector(a), Vector(b)
    count = int((b - a).length / (link * 1.35))
    for i in range(count + 1):
        at = a.lerp(b, i / max(count, 1))
        m.ring(link * 0.62, link * 0.17, at, "iron_worn_nero", "x" if i % 2 else "z", 8, 4)


def bucket_chain(height=15.0, lean=3.0):
    """La catena a secchi che porta l'acqua dalla vasca in alto, con ruote dentate e castello."""
    m = Model(304)
    low, high = Vector((0, 1.0, lean)), Vector((0, height, 0))
    for off in (-0.62, 0.62):
        chain(m, low + Vector((off, 0, 0)), high + Vector((off, 0, 0)))
        chain(m, low + Vector((off, 0, 1.1)), high + Vector((off, 0, 1.1)))
    for i in range(9):
        t = (i + 0.4) / 9
        bucket(m, low.lerp(high, t), 0.25)
        bucket(m, low.lerp(high, t - 0.05) + Vector((0, 0, 1.1)), math.pi - 0.35)
    for centre in (low + Vector((0, 0, 0.55)), high + Vector((0, 0, 0.55))):
        m.cylinder(0.14, 2.1, centre, "iron_worn_nero", sides=10)
        for off in (-0.62, 0.62):
            hub = centre + Vector((off, 0, 0))
            m.ring(0.55, 0.08, hub, "iron_worn_ruggine", segments=20)
            for k in range(6):
                tip = Vector((0, math.cos(math.tau * k / 6), math.sin(math.tau * k / 6)))
                m.beam(hub, hub + tip * 0.55, 0.08, 0.08, "iron_worn_ruggine", bevel=0.01)
    for x in (-1.15, 1.15):
        m.beam((x, 0.0, lean + 0.55), (x, height + 0.2, 0.55), 0.3, 0.3, "wood_salt", bevel=0.04)
        m.beam((x, 0.0, -0.9), (x, height - 1.0, 0.4), 0.26, 0.26, "wood_salt", bevel=0.04)
        for y in (3.0, 7.0, 11.0):
            m.beam((x, y, -0.9 + y * 0.09), (x, y, lean * (1 - y / height) + 0.55), 0.16, 0.2, "wood_salt")
    return m


def hand_wheel():
    """Il volantino di una chiusa: ceppo, ruota a otto raggi con pioli, perno e corda."""
    m = Model(315)
    m.box((0.7, 0.14, 0.7), (0, 0.07, 0), "wood_salt_muschio")
    m.box((0.3, 1.05, 0.3), (0, 0.6, 0), "wood_salt", bevel=0.05)
    for y in (0.24, 0.86):
        m.box((0.36, 0.08, 0.36), (0, y, 0), "iron_worn_nero", bevel=0.015)
    for x, z in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        m.beam((x * 0.3, 0.12, z * 0.3), (x * 0.1, 0.5, z * 0.1), 0.09, 0.09, "wood_salt", bevel=0.015)
    centre = Vector((0, 1.05, 0.3))
    m.cylinder(0.07, 0.4, (0, 1.05, 0.17), "iron_worn_nero", "z", 10)
    m.ring(0.46, 0.045, centre, "wood_salt_scuro", "z", 28, 8)
    m.ring(0.46, 0.018, centre + Vector((0, 0, 0.04)), "iron_worn_nero", "z", 28, 5)
    for k in range(8):
        a = math.tau * k / 8
        out = Vector((math.cos(a), math.sin(a), 0))
        m.beam(centre, centre + out * 0.46, 0.05, 0.05, "wood_salt_scuro", bevel=0.012)
        m.beam(centre + out * 0.47, centre + out * 0.62, 0.055, 0.055, "wood_salt", bevel=0.02)
    m.cylinder(0.12, 0.1, centre, "iron_worn_ruggine", "z", 12)
    for i in range(5):
        m.ring(0.18, 0.022, (0, 0.32 + i * 0.045, 0), "rope", "y", 16, 6)
    return m


def punt(length=3.0, beam_width=2.4):
    """La chiatta: fondo piatto, coperta a 0,3 m (come la collisione), falchette e bitte."""
    m = Model(316)
    half_x, half_z = length / 2, beam_width / 2
    for i in range(8):
        z = -half_z + (i + 0.5) * beam_width / 8
        m.box((length - 0.16, 0.08, beam_width / 8 - 0.02), (0, 0.26, z), "wood_salt", bevel=0.012, jitter=0.01)
    for side in (-1.0, 1.0):
        z = side * (half_z - 0.05)
        m.box((length, 0.34, 0.1), (0, 0.11, z), "wood_salt_scuro", bevel=0.025)
        m.box((length + 0.04, 0.07, 0.15), (0, 0.29, z), "wood_salt_muschio", bevel=0.02)
        m.box((0.1, 0.34, beam_width), (side * (half_x - 0.05), 0.11, 0), "wood_salt_scuro", bevel=0.025)
        for x in (-half_x + 0.18, half_x - 0.18):
            m.cylinder(0.07, 0.34, (x, 0.43, side * (half_z - 0.18)), "wood_salt_scuro", "y", 10, 0.85)
            m.ring(0.085, 0.022, (x, 0.45, side * (half_z - 0.18)), "rope", "y", 14, 6)
        for k in range(7):
            x = -half_x + 0.2 + k * (length - 0.4) / 6
            m.cylinder(0.035, 0.05, (x, 0.17, side * (half_z + 0.005)), "iron_worn_ruggine", "z", 6)
    m.box((length - 0.1, 0.08, beam_width - 0.1), (0, -0.04, 0), "wood_salt_muschio")
    return m


for name, build in (("great_wheel", great_wheel), ("wheel_frame", wheel_frame),
                    ("bucket_chain", bucket_chain), ("hand_wheel", hand_wheel), ("punt", punt)):
    build().export(name)
