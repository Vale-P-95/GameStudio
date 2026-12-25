"""Gli esterni di Wyrmcrest (tavole 305, 321, 322, 323), in Blender e senza crediti.

Uso:  python tools/blender/sentina_exterior.py [uscita] [nomi...]
Scrive i modelli out_*.glb, le carte dipinte di salici, edera e tife (textures/sentina_*.png) e la
disposizione src/levels/sentina/data/sentina_exterior.json. Coordinate come in Godot (x, su, z),
fronte verso +z, metri, acqua a y = 0; i materiali sono solo nomi, vestiti da SentinaProps.
"""
import json
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sentina_castle
import sentina_model
from sentina_model import Model, Matrix, Vector
from sentina_castle import arch, serpent, steps, turn, wall

import bmesh
from mathutils import noise

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
TEXTURES = os.path.join(ROOT, "assets/art/3d/environments/sentina/textures")
LAYOUT = os.path.join(ROOT, "src/levels/sentina/data/sentina_exterior.json")
UP = Vector((0, 1, 0))
TOP = 9.0
# Il mastio: pianta, rotazione, quota dello sperone sopra il cortile, mezzi lati e altezza del fusto.
KEEP, LEAN, KEEP_UP = (2.0, -5.0), -0.5, 4.8
HALF_W, HALF_D, KEEP_HIGH = 4.1, 3.7, 16.8
# Nomi usati dai pezzi di sentina_castle -> tinte più fredde e spente delle tavole.
REMAP = {"ashlar": "ashlar_cool", "thatch": "thatch_old", "plaster": "plaster_2s"}
sentina_model.TILE.update({"moss": 3.0, "banner_sage": 2.0, "ivy": 1.0, "willow": 1.0, "cattail": 1.0,
                           "crag": 6.0, "crag_deep": 6.0, "crag_grey": 6.0, "cream": 1.0, "lake_dark": 1.0, "ashlar_cool": 4.0,
                           "thatch_old": 3.0, "bark_dead": 4.0, "straw_dark": 3.0, "cream": 1.0, "plaster_2s": 3.0})


class Piece(Model):
    """Model con le carte dipinte (UV intere) e le facce libere."""

    def card(self, corners, surface, uvs=((0, 0), (1, 0), (1, 1), (0, 1))):
        index = self.slot(surface)
        face = self.mesh.faces.new([self.mesh.verts.new(Vector(c)) for c in corners])
        face.material_index = index
        for loop, uv in zip(face.loops, uvs):
            loop[self.uv].uv = uv

    def poly(self, rings, surface, cap=None, faceted=False):
        """Superficie chiusa ad anelli (dal basso in alto); `cap` è il materiale del coperchio."""
        index = self.slot(surface)
        top = self.slot(cap) if cap else index
        verts = [[self.mesh.verts.new(p) for p in ring] for ring in rings]
        count = len(rings[0])
        faces = []
        for j in range(len(rings) - 1):
            for i in range(count):
                k = (i + 1) % count
                faces.append((self.mesh.faces.new((verts[j][i], verts[j][k], verts[j + 1][k])), index))
                faces.append((self.mesh.faces.new((verts[j][i], verts[j + 1][k], verts[j + 1][i])), index))
        faces.append((self.mesh.faces.new(verts[-1]), top))
        for face, material in faces:
            face.material_index = material
            face.smooth = not faceted
            if faceted:
                for edge in face.edges:
                    edge.smooth = False
            face.normal_update()
            drop = max(range(3), key=lambda i: abs(face.normal[i]))
            axes = [i for i in range(3) if i != drop]
            for loop in face.loops:
                loop[self.uv].uv = (loop.vert.co[axes[0]] / 4.0, loop.vert.co[axes[1]] / 4.0)

    def export(self, name):
        self.names = [REMAP.get(n, n) for n in self.names]
        super().export(name)


# --------------------------------------------------------------------------- pezzi comuni
# Conci leggeri: faccia smussata e fianchi; il retro c'è solo se il muro si vede da dentro.
BACKS = {"on": True}
# Dove il ponte coperto del porto entra nel cortile (x del varco nella cinta).
POSTERN = 10.8


def stone(m, size, at, basis=None, mossy=False, rnd=None, back=None):
    """Un concio smussato: 18 triangoli (28 col retro) invece dei 44 del cubo smussato."""
    r = m.random
    w, h, d = (v * (1.0 + r.uniform(-0.02, 0.02)) for v in size)
    bevel = min(0.05, w * 0.3, h * 0.3, d * 0.3)
    basis = basis or Matrix.Identity(3)
    surface = "ashlar_moss" if mossy else "ashlar"
    index, tile = m.slot(surface), sentina_model.TILE[surface]
    shift = Vector((r.random(), r.random()))
    at = Vector(at)

    def rect(z, inset):
        x, y = w / 2 - inset, h / 2 - inset
        local = [Vector((-x, -y, z)), Vector((x, -y, z)), Vector((x, y, z)), Vector((-x, y, z))]
        return [(m.mesh.verts.new(at + basis @ p), p) for p in local]

    def face(corners):
        new = m.mesh.faces.new([v for v, _ in corners])
        new.material_index = index
        new.smooth = True
        p = [c for _, c in corners]
        n = (p[1] - p[0]).cross(p[2] - p[0])
        drop = max(range(3), key=lambda i: abs(n[i]))
        axes = [i for i in range(3) if i != drop]
        for loop, co in zip(new.loops, p):
            loop[m.uv].uv = (co[axes[0]] / tile + shift.x, co[axes[1]] / tile + shift.y)

    front, side, rear = rect(d / 2, bevel), rect(d / 2 - bevel, 0.0), rect(-d / 2 + bevel, 0.0)
    face(front)
    for i in range(4):
        k = (i + 1) % 4
        face((side[i], side[k], front[k], front[i]))
        face((rear[i], rear[k], side[k], side[i]))
    if BACKS["on"] if back is None else back:
        cap = rect(-d / 2, bevel)
        face(cap[::-1])
        for i in range(4):
            k = (i + 1) % 4
            face((cap[i], cap[k], rear[k], rear[i]))


sentina_castle.stone = stone  # anche i muri e gli archi di sentina_castle usano i conci leggeri


def slab(m, wide, deep, at, surface_mossy, pitch=None, high=0.3):
    """Una lastra di selciato: si vede solo da sopra."""
    lay = Matrix.Rotation(-math.pi / 2, 3, "X")
    stone(m, (wide, deep, high), at, lay if pitch is None else pitch @ lay, surface_mossy, back=False)


def limb(m, points, radius, tip, surface="bark_dead", sides=8):
    """Tronco o ramo: anelli lungo una spezzata, dal raggio `radius` al raggio `tip`."""
    rings = []
    last = len(points) - 1
    for k, p in enumerate(points):
        p = Vector(p)
        ahead = (Vector(points[min(k + 1, last)]) - Vector(points[max(k - 1, 0)])).normalized()
        side = ahead.cross(Vector((0, 0, 1)) if abs(ahead.z) < 0.9 else Vector((1, 0, 0))).normalized()
        other = ahead.cross(side)
        r = radius + (tip - radius) * (k / last)
        ring = []
        for i in range(sides):
            a = math.tau * i / sides
            gnarl = 1.0 + noise.noise(Vector((i * 1.7, k * 0.9, p.x))) * 0.35
            ring.append(p + (side * math.cos(a) + other * math.sin(a)) * r * gnarl)
        rings.append(ring)
    m.poly(rings, surface)


def crooked(m, start, direction, length, count, wander, droop=0.0):
    """Punti di un ramo storto."""
    p, d = Vector(start), Vector(direction).normalized()
    points = [p.copy()]
    r = m.random
    for _ in range(count):
        d = (d + Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1))) * wander
             - UP * droop).normalized()
        p = p + d * (length / count)
        points.append(p.copy())
    return points


def leaf_card(m, at, normal, size, surface="ivy"):
    """Un ciuffo dipinto appoggiato a una parete di normale `normal`."""
    r = m.random
    n = Vector(normal).normalized()
    side = UP.cross(n)
    side = side.normalized() if side.length > 0.1 else Vector((1, 0, 0))
    up = n.cross(side)
    spin = Matrix.Rotation(r.uniform(-0.7, 0.7), 3, n)
    side, up = spin @ side * size / 2, spin @ up * size / 2
    at = Vector(at) + n * r.uniform(0.02, 0.1)
    m.card((at - side - up, at + side - up, at + side + up, at - side + up), surface)


def ivy_fall(m, top, normal, length, width=1.0):
    """Un rampicante che scende da un punto lungo la parete."""
    r = m.random
    at = Vector(top)
    n = Vector(normal).normalized()
    side = UP.cross(n).normalized()
    for k in range(max(int(length / 0.45), 1)):
        t = k * 0.45 / max(length, 0.5)
        p = at - UP * (k * 0.45) + side * (math.sin(k * 0.9) * 0.2 + r.uniform(-0.2, 0.2)) * width
        leaf_card(m, p, n, width * (1.15 - 0.6 * t) * r.uniform(0.7, 1.2))


def hanging(m, top, length, width, angle=None, surface="willow", sway=0.12):
    """Una ciocca di salice: striscia verticale in tre tratti."""
    r = m.random
    a = r.uniform(0, math.pi) if angle is None else angle
    side = Vector((math.cos(a), 0, math.sin(a))) * width / 2
    drift = Vector((r.uniform(-1, 1), 0, r.uniform(-1, 1))) * sway
    top = Vector(top)
    previous = top
    for k in range(1, 4):
        t = k / 3
        point = top - UP * (length * t) + drift * (t * t * length * 0.5)
        m.card((point - side, point + side, previous + side, previous - side), surface,
               ((0, 1 - t), (1, 1 - t), (1, 1 - (k - 1) / 3), (0, 1 - (k - 1) / 3)))
        previous = point


def moss_clump(m, at, size):
    piece = bmesh.new()
    bmesh.ops.create_icosphere(piece, subdivisions=1, radius=1.0)
    r = m.random
    for v in piece.verts:
        v.co *= r.uniform(0.7, 1.3)
    bmesh.ops.scale(piece, vec=(size, size * 0.38, size * r.uniform(0.6, 1.0)), verts=piece.verts)
    m.add(piece, Vector(at), Matrix.Rotation(r.uniform(0, 6.3), 3, "Y"), "moss", 0, 0.0)


def shard(m, at, direction, length, radius, surface="crag"):
    """Una punta di roccia a tre spigoli."""
    at, d = Vector(at), Vector(direction).normalized()
    side = d.cross(Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))).normalized()
    other = d.cross(side)
    spin = m.random.uniform(0, 6.3)

    def ring(along, k):
        return [at + d * along + (side * math.cos(spin - math.tau * i / 3) + other * math.sin(spin - math.tau * i / 3)) * k
                for i in range(3)]

    m.poly([ring(0.0, radius), ring(length * 0.55, radius * 0.6), ring(length, 0.02)], surface, faceted=True)


def tangle(m, start, out, length, radius):
    """Un groviglio di radici: un ceppo che si divide e serpeggia giù per la roccia."""
    r = m.random
    out = Vector(out).normalized()
    side = out.cross(UP).normalized()
    for k in range(r.randint(3, 4)):
        d = out * 0.35 - UP + side * r.uniform(-0.8, 0.8)
        points = crooked(m, start, d, length * r.uniform(0.5, 1.0), 6, 0.5, 0.3)
        limb(m, points, radius * r.uniform(0.6, 1.0), 0.025, "bark_dead", 5)
        if k < 2:
            fork = crooked(m, points[2], side * r.choice((-1, 1)) + out * 0.2 - UP * 0.6, length * 0.3, 4, 0.5, 0.25)
            limb(m, fork, radius * 0.4, 0.015, "bark_dead", 4)


def column(m, centre, rx, rz, low, high, lean=(0, 0), sides=9, surface="crag", cap="moss", seed=0.0, spike=None):
    """Una lama di roccia: spigoli verticali vivi, cenge a gradino col muschio, cima scheggiata."""
    r = m.random
    if surface == "crag" and r.random() < 0.4:
        surface = "crag_grey"
    x, z = centre
    if low < 0 and z > 11.5 and 8.0 < x < 15.5:  # il ponte coperto e la rampa del porto passano qui
        high, spike = min(high, TOP - 1.6 if z < 16.0 else 2.0), False
    angles = [math.tau * (i + r.uniform(-0.3, 0.3)) / sides for i in range(sides)]
    bulge = [r.uniform(1.08, 1.45) if i % 2 else r.uniform(0.55, 0.82) for i in range(sides)]
    levels = max(int((high - low) / 1.25), 3)
    slant = [r.uniform(-1.1, 1.1) for _ in range(sides)]
    big = high > 2.5
    rings, ledges = [], []
    step = 1.0

    def ring_at(t, shrink, y):
        ring = []
        for i, a in enumerate(angles):
            wob = 1.0 + noise.noise(Vector((i * 2.3 + seed, y * 0.7, centre[0] * 0.3))) * 0.42
            lift = slant[i] * min(t * 3, 1.0) * (0.35 if t < 1.0 else 1.0)
            ring.append(Vector((centre[0] + lean[0] * t + math.sin(a) * rx * bulge[i] * shrink * wob, y + lift,
                                centre[1] + lean[1] * t + math.cos(a) * rz * bulge[i] * shrink * wob)))
        return ring

    for j in range(levels + 1):
        t = j / levels
        y = low + (high - low) * t
        shrink = 1.0 - 0.3 * t ** 1.6
        rings.append(ring_at(t, step * shrink, y))
        if big and 0 < j < levels and r.random() < 0.38:
            step *= r.uniform(0.74, 0.9)
            ledges.append(len(rings) - 1)
            rings.append(ring_at(t, step * shrink, y + 0.07))  # la cengia piatta
    if spike is None:
        spike = high > 0.8 and r.random() < 0.3
    if spike:
        crown = ring_at(1.0, step * 0.52, high + min(rx, rz) * r.uniform(0.25, 0.7))
        for i, p in enumerate(crown):
            p.y += r.uniform(-0.5, 0.8) if i % 2 else r.uniform(-0.7, 0.3)
        rings.append(crown)
    m.poly(rings, surface, cap, faceted=True)
    mid = lambda ring: sum(ring, Vector()) / len(ring)
    if cap != "moss":
        return
    for k in ledges:
        middle = mid(rings[k])
        for i in range(sides):
            if r.random() < 0.42 and rings[k][i].y > 0.4:
                p = rings[k][i].lerp(rings[k + 1][i], 0.5)
                moss_clump(m, p - UP * 0.05, r.uniform(0.25, 0.55))
                out = Vector((p.x - middle.x, 0, p.z - middle.z))
                if out.length > 0.2 and r.random() < 0.45:
                    leaf_card(m, rings[k][i] - UP * 0.35, out, r.uniform(0.6, 1.4))
    # Schegge inclinate che escono dalla parete: gli strati spezzati.
    if big:
        for _ in range(int(high / 2.6)):
            ring = rings[r.randint(1, len(rings) - 2)]
            p = ring[r.randrange(sides)]
            middle = mid(ring)
            out = Vector((p.x - middle.x, 0, p.z - middle.z))
            if p.y < 0.4 or out.length < 0.3:
                continue
            out.normalize()
            shard(m, p - out * 0.45, out * r.uniform(0.15, 0.45) + UP, r.uniform(1.2, 2.8), r.uniform(0.25, 0.55),
                  surface)
    if high > 0.5:
        top = rings[-2] if spike else rings[-1]
        middle = mid(top)
        for i in range(0, sides, 2):
            p = middle.lerp(top[i], 0.92)
            moss_clump(m, p - UP * 0.08, r.uniform(0.25, 0.5))
            out = Vector((top[i].x - middle.x, 0, top[i].z - middle.z))
            if out.length > 0.2 and r.random() < 0.6:
                ivy_fall(m, top[i] + out.normalized() * 0.05, out, min(r.uniform(0.8, 3.4), high), 0.85)


def thatch(m, centre, width, depth, eave, ridge, angle=0.0, over=1.0, sag=0.25, gables=True):
    """Tetto di paglia: strati spessi dal bordo a ciuffi, frange lunghe, colmo legato, travi incrociate."""
    basis = turn(angle)
    c = Vector(centre)
    r = m.random
    half, long = width / 2 + over, depth / 2 + over * 0.8
    rise = ridge - eave
    slope = math.hypot(half, rise)
    rows = max(int(slope / 1.25), 3)
    cols = max(int(long * 2 / 0.2), 8)

    def at(side, t, z, lift):
        # La falda si insella appena e la gronda si apre verso fuori.
        x = side * half * (1.0 - t)
        y = eave + rise * (max(t, 0.0) ** 1.08 + min(t, 0.0)) - sag * math.sin(math.pi * t) + lift
        y -= sag * 0.6 * math.sin(math.pi * (z + long) / (2 * long)) * t
        return c + basis @ Vector((x, y, z))

    def card(side, quad, surface, uvs):
        if side < 0:
            quad, uvs = quad[::-1], uvs[::-1]
        m.card(quad, surface, uvs)

    for side in (-1.0, 1.0):
        for row in range(rows):
            low, high = row / rows, min((row + 1.35) / rows, 1.0)
            lift = 0.52 if row else 0.6
            edge = [(-long + i * 2 * long / cols + (r.uniform(-0.05, 0.05) if 0 < i < cols else 0.0),
                     low - (r.uniform(0.1, 0.5) if i % 2 else r.uniform(-0.12, 0.1)) / rows,
                     r.uniform(-0.09, 0.12)) for i in range(cols + 1)]
            for i in range(cols):
                (za, ta, ja), (zb, tb, jb) = edge[i], edge[i + 1]
                quad = [at(side, ta, za, lift + ja), at(side, tb, zb, lift + jb),
                        at(side, high, zb, 0.06), at(side, high, za, 0.06)]
                shade, run = r.random(), slope / 1.6
                card(side, quad, "thatch", [(za / 1.6 + shade, ta * run), (zb / 1.6 + shade, tb * run),
                                            (zb / 1.6 + shade, high * run), (za / 1.6 + shade, high * run)])
                # Il taglio in ombra dello strato: dà spessore al bordo.
                under = [at(side, ta + 0.12 / rows, za, 0.04), at(side, tb + 0.12 / rows, zb, 0.04),
                         at(side, tb, zb, lift + jb), at(side, ta, za, lift + ja)]
                card(side, under, "straw_dark", [(za, 0.0), (zb, 0.0), (zb, 0.3), (za, 0.3)])
            # Ciocche che sporgono dal bordo di ogni strato.
            for k in range(int(long * 2 / 0.17)):
                z = -long + k * 0.17 + r.uniform(-0.06, 0.06)
                t = low + r.uniform(0.0, 0.22) / rows
                hang = r.uniform(0.3, 0.85) * (1.5 if not row else 1.0)
                foot = at(side, t - hang / slope, z + 0.07 + r.uniform(-0.12, 0.12),
                          lift + r.uniform(-0.25, 0.18))
                quad = [at(side, t + 0.3 / rows, z - 0.02, lift - 0.02), foot,
                        at(side, t + 0.3 / rows, z + 0.17, lift - 0.02)]
                card(side, quad, "thatch" if k % 4 else "straw_dark", [(z, 0.9), (z + 0.08, 0.0), (z + 0.17, 0.9)])
        # Fili e ciuffi sciolti che rompono la falda.
        for i in range(int(long * 2 * slope * 1.1)):
            z, t, wide = r.uniform(-long, long - 0.1), r.uniform(0.05, 0.93), r.uniform(0.06, 0.14)
            low = max(t - r.uniform(0.5, 1.2) / slope, -0.03)
            quad = [at(side, t, z, 0.3), at(side, low, z + r.uniform(-0.15, 0.15), 0.72), at(side, t, z + wide, 0.3)]
            card(side, quad, "straw_dark" if i % 3 else "thatch", [(z, t), (z + 0.05, low), (z + wide, t)])
        # Lo spessore della gronda e dei fianchi.
        m.box((0.55, 0.42, long * 2), at(side, 0.05, 0, 0.04), "thatch",
              basis @ Matrix.Rotation(-side * math.atan2(rise, half), 3, "Z"), bevel=0.16)
        for end in (-1.0, 1.0):
            for k in range(6):
                m.beam(at(side, k / 6, end * long, 0.12), at(side, (k + 1) / 6, end * long, 0.12),
                       0.36, 0.45, "thatch", bevel=0.13)
            # La barba di paglia lungo il fianco del timpano.
            for k in range(int(slope / 0.2)):
                t = k * 0.2 / slope
                z = end * (long + 0.12)
                drop = r.uniform(0.3, 0.75)
                m.card((at(side, t, z, 0.3), at(side, t + 0.3 / slope, z, 0.3),
                        at(side, t, z + end * r.uniform(0.0, 0.2), -drop)), "thatch",
                       ((t, 1.0), (t + 0.2, 1.0), (t + 0.1, 0.2)))
    pieces = max(int(long * 2 / 0.6), 3)
    for i in range(pieces + 1):
        z = -long + i * 2 * long / pieces
        m.box((0.85, 0.52, 0.56), at(1, 1.0, z, 0.3), "thatch", basis, bevel=0.2, jitter=0.18)
        if i % 2 == 0:
            m.box((1.0, 0.07, 0.09), at(1, 1.0, z, 0.58), "wood_salt_scuro", basis, bevel=0.0)
            for side in (-1.0, 1.0):
                m.beam(at(1, 1.0, z, 0.45), at(1, 1.0, z, 0.95) + basis @ Vector((side * 0.3, 0, 0)),
                       0.07, 0.07, "wood_salt_scuro", 0.0)
    for end in (-1.0, 1.0):
        z = end * (long + 0.2)
        for side in (-1.0, 1.0):
            foot = at(side, 0.0, z, 0.05)
            top = at(1, 1.0, z, 0.3)
            m.beam(foot, top + (top - foot).normalized() * 1.1, 0.22, 0.28, "wood_salt_scuro")
        if not gables:
            continue
        face = end * (depth / 2 - 0.1)
        infill(m, [c + basis @ Vector((-width / 2 - 0.3, eave, face)), c + basis @ Vector((width / 2 + 0.3, eave, face)),
                   c + basis @ Vector((0, ridge - 0.25, face))][::int(end)])
        out = face + end * 0.08
        for x, y in ((-width / 2, eave), (0.0, eave), (width / 2, eave)):
            top = Vector((0, ridge - 0.2, out))
            m.beam(c + basis @ Vector((x, y, out)), c + basis @ top, 0.2, 0.18, "wood_salt_scuro")
        for h in (0.02, 0.4, 0.7):
            span = (width / 2 + 0.3) * (1 - h)
            m.beam(c + basis @ Vector((-span, eave + rise * h, out)), c + basis @ Vector((span, eave + rise * h, out)),
                   0.2, 0.2, "wood_salt_scuro")
        for x in (-width * 0.22, width * 0.22):
            m.beam(c + basis @ Vector((x, eave, out)), c + basis @ Vector((x * 0.35, eave + rise * 0.4, out)),
                   0.14, 0.16, "wood_salt_scuro")


def infill(m, corners):
    """Il tamponamento grigio-bruno dei timpani (l'intonaco comune viene arancio)."""
    m.card(corners, "ashlar_cool", tuple((i % 2 * 0.5 + i // 2 * 0.25, i // 2 * 0.5) for i in range(len(corners))))


def window(m, at, angle=0.0, lit=True, w=0.7, h=1.1, arched=True):
    """Finestra stretta nel muro: vano, ghiera di conci, grata a rombi e davanzale."""
    basis = turn(angle)
    at = Vector(at)

    def put(size, x, y, z, surface, spin=0.0, bevel=0.02):
        m.box(size, at + basis @ Vector((x, y, z)), surface,
              basis @ Matrix.Rotation(spin, 3, "Z"), bevel=bevel)

    put((w, h, 0.1), 0, 0, 0, "glow" if lit else "dark", bevel=0.0)
    if arched:
        m.cylinder(w / 2, 0.1, at + basis @ Vector((0, h / 2, 0)), "glow" if lit else "dark", "z", 10) \
            if angle == 0.0 else put((w * 0.72, w * 0.5, 0.1), 0, h / 2 + w * 0.12, 0, "glow" if lit else "dark")
        for i in range(5):
            a = math.pi * (i + 0.5) / 5
            put((0.24, 0.22, 0.24), -math.cos(a) * (w / 2 + 0.1), h / 2 + math.sin(a) * (w / 2 + 0.1), 0.06,
                "ashlar_moss", math.pi / 2 - a, 0.04)
    for side in (-1, 1):
        for k in range(3):
            put((0.2 if k % 2 else 0.28, h / 3 - 0.02, 0.24), side * (w / 2 + 0.11), (k - 1) * h / 3, 0.06,
                "ashlar", 0.0, 0.04)
    for spin in (-0.7, 0.7):
        for k in (-1, 0, 1):
            put((0.035, min(w, h) * 1.05, 0.05), k * w * 0.22, 0, 0.07, "iron_worn_nero", spin, 0.0)
    put((w + 0.55, 0.16, 0.4), 0, -h / 2 - 0.08, 0.12, "ashlar_moss", 0.0, 0.05)


def lantern(m, at, angle=0.0, bracket=True):
    """Lanterna esagonale di ferro su mensola a ricciolo (tavola 321)."""
    basis = turn(angle)
    at = Vector(at)
    body = at + basis @ Vector((0, -0.3, 0.45))
    if bracket:
        m.box((0.1, 0.5, 0.06), at, "iron_worn_nero", basis, bevel=0.012)
        m.beam(at + UP * 0.12, at + basis @ Vector((0, 0.16, 0.45)), 0.055, 0.055, "iron_worn_nero", 0.01)
        m.beam(at - UP * 0.2, at + basis @ Vector((0, 0.12, 0.3)), 0.04, 0.04, "iron_worn_nero", 0.01)
        m.ring(0.07, 0.018, body + UP * 0.38, "iron_worn_nero", "x" if angle == 0 else "z", 8, 4)
    m.cylinder(0.14, 0.34, body, "glow", "y", 6, 1.15, 0.0)
    m.cylinder(0.24, 0.12, body + UP * 0.23, "iron_worn_nero", "y", 6, 0.3, 0.012)
    m.cylinder(0.11, 0.08, body - UP * 0.21, "iron_worn_nero", "y", 6, 1.5, 0.012)
    for i in range(6):
        a = math.tau * i / 6
        off = basis @ Vector((math.cos(a) * 0.155, 0, math.sin(a) * 0.155))
        m.beam(body + off * 0.9 - UP * 0.18, body + off * 1.05 + UP * 0.18, 0.025, 0.025, "iron_worn_nero", 0.0)


def banner(m, at, angle=0.0, w=1.2, h=3.4):
    """Stendardo verde salvia: tela liscia a coda appuntita, orlo, serpente del casato e asta."""
    basis = turn(angle)
    at = Vector(at)
    r = m.random

    def p(x, y, lift=0.0):
        wave = math.sin(x * 4.0 + y * 1.7) * 0.06 * min(-y, 1.0) + 0.17
        return at + basis @ Vector((x, y, wave + lift))

    m.beam(at + basis @ Vector((-w / 2 - 0.25, 0, 0.16)), at + basis @ Vector((w / 2 + 0.25, 0, 0.16)),
           0.09, 0.09, "wood_salt_scuro")
    for x in (-w / 2 - 0.28, w / 2 + 0.28):
        m.box((0.13, 0.13, 0.13), at + basis @ Vector((x, 0, 0.16)), "iron_worn_nero", basis, bevel=0.04)
    for x in (-w * 0.35, w * 0.35):
        m.beam(at + basis @ Vector((x, 0.3, 0)), at + basis @ Vector((x, 0.0, 0.18)), 0.05, 0.05, "rope", 0.0)
    cols, rows = 10, 10
    lengths = [h * (1.0 - 0.2 * abs(i - cols / 2) / (cols / 2)) - r.uniform(0.0, 0.07) for i in range(cols + 1)]
    for i in range(cols):
        xa, xb = -w / 2 + i * w / cols, -w / 2 + (i + 1) * w / cols
        for j in range(rows):
            m.card((p(xa, -(j + 1) * lengths[i] / rows), p(xb, -(j + 1) * lengths[i + 1] / rows),
                    p(xb, -j * lengths[i + 1] / rows), p(xa, -j * lengths[i] / rows)), "banner_sage",
                   ((xa, -(j + 1) * h / rows), (xb, -(j + 1) * h / rows), (xb, -j * h / rows), (xa, -j * h / rows)))
    for x in (-w / 2 + 0.07, w / 2 - 0.07):
        for j in range(rows):
            m.beam(p(x, -j * h * 0.8 / rows, 0.015), p(x, -(j + 1) * h * 0.8 / rows, 0.015), 0.04, 0.012,
                   "cream", 0.0)
    body = [p(math.sin(k / 24 * math.tau * 1.5) * w * 0.2 * (1 - 0.3 * k / 24), -h * (0.16 + 0.5 * k / 24), 0.025)
            for k in range(25)]
    for k in range(24):
        wide = w * 0.15 * (1.0 - 0.75 * k / 24)
        m.beam(body[k], body[k + 1] + (body[k + 1] - body[k]) * 0.3, wide, 0.02, "cream", 0.0)
    head = body[0] + UP * 0.08
    m.box((w * 0.18, w * 0.13, 0.02), head, "cream", basis, bevel=0.0)
    for sx in (-1, 1):
        m.beam(head, head + basis @ Vector((sx * w * 0.16, w * 0.16, 0)), 0.03, 0.02, "cream", 0.0)


def turret(m, centre, base, height, radius, roof=False):
    """Torretta tonda: scarpa, corsi di conci, beccatelli, merli muschiosi o cono di paglia."""
    cx, cz = centre
    course = 0.55
    rows = int(height / course)
    count = max(int(math.tau * radius / 0.95), 10)
    r = m.random

    def ring_of(y, rad, high, offset, mossy, n=count, deep=0.55, wide=0.97):
        for i in range(n):
            a = math.tau * (i + offset) / n
            at = Vector((cx + math.sin(a) * (rad - deep / 2), y, cz + math.cos(a) * (rad - deep / 2)))
            stone(m, (math.tau * rad / n * wide, high, deep), at, turn(a), r.random() < mossy,
                  back=0.6 < high < 0.75)

    for row in range(rows):
        flare = 1.0 + max(0.0, 1.0 - row / 5.0) * 0.16
        ring_of(base + (row + 0.5) * course, radius * flare * r.uniform(0.995, 1.012), course - 0.02,
                0.5 * (row % 2), 0.5 if row < 3 else 0.14)
    top = base + rows * course
    for i in range(count):
        a = math.tau * i / count
        foot = Vector((cx + math.sin(a) * (radius + 0.12), top - 0.3, cz + math.cos(a) * (radius + 0.12)))
        stone(m, (0.26, 0.5, 0.45), foot, turn(a))
    m.cylinder(radius + 0.42, 0.28, (cx, top + 0.1, cz), "ashlar_moss", "y", count, bevel=0.07)
    if roof:
        ring_of(top + 0.7, radius + 0.1, 0.9, 0.0, 0.1)
        eave = top + 1.1
        cone_high = radius * 2.0
        layers = 7
        for k in range(layers):
            t = k / layers
            teeth = 44
            low, high = [], []
            rad = (radius + 0.85) * (1.0 - t)
            for i in range(teeth):
                a = math.tau * i / teeth
                jag = r.uniform(0.0, 0.3) if i % 2 else 0.0
                low.append(Vector((cx + math.sin(a) * (rad + jag * 0.3), eave + cone_high * t - jag,
                                   cz + math.cos(a) * (rad + jag * 0.3))))
                inner = (radius + 0.85) * max(1.0 - t - 1.5 / layers, 0.03) * 0.92
                high.append(Vector((cx + math.sin(a) * inner, eave + cone_high * min(t + 1.5 / layers, 1.02),
                                    cz + math.cos(a) * inner)))
            for i in range(teeth):
                j = (i + 1) % teeth
                m.card((low[i], low[j], high[j], high[i]), "thatch",
                       ((i * 0.12, 0), (i * 0.12 + 0.12, 0), (i * 0.12 + 0.12, 0.5), (i * 0.12, 0.5)))
                if i % 2:
                    hang = low[i] - UP * r.uniform(0.25, 0.65)
                    m.card((low[i - 1], hang, low[j]), "straw_dark" if i % 4 == 1 else "thatch",
                           ((0, 0.6), (0.1, 0), (0.2, 0.6)))
        tip = eave + cone_high
        m.cylinder(0.3, 0.45, (cx, tip, cz), "thatch", "y", 10, 0.4, 0.1)
        m.cylinder(0.06, 1.1, (cx, tip + 0.7, cz), "iron_worn_nero", "y", 6)
        m.box((0.2, 0.2, 0.2), (cx, tip + 0.9, cz), "iron_worn_nero", bevel=0.07)
    else:
        ring_of(top + 0.6, radius + 0.36, 0.72, 0.0, 0.2)
        ring_of(top + 1.3, radius + 0.36, 0.7, 0.0, 0.25, max(count // 2, 6), 0.5, 0.6)
        for i in range(count):
            a = math.tau * i / count
            p = Vector((cx + math.sin(a) * (radius + 0.2), top + 1.65, cz + math.cos(a) * (radius + 0.2)))
            if i % 2 == 0:
                moss_clump(m, p, r.uniform(0.3, 0.55))
            if r.random() < 0.45:
                out = Vector((math.sin(a), 0, math.cos(a)))
                ivy_fall(m, p - UP * 0.7 + out * 0.2, out, r.uniform(0.8, 3.2), 0.8)
    for a, y in ((0.0, 0.62), (1.7, 0.35), (-1.6, 0.5)):
        out = Vector((math.sin(a), 0, math.cos(a)))
        window(m, Vector((cx, base + height * y, cz)) + out * (radius + 0.02), a, False, 0.28, 0.8, False)


def dress_wall(m, a, b, top, ivy, long=3.5):
    """Muschio sulla merlatura ed edera che cola dalla faccia esterna del muro da a a b."""
    a, b = Vector((a[0], top, a[1])), Vector((b[0], top, b[1]))
    out = (b - a).normalized().cross(UP)
    r = m.random
    for _ in range(int((b - a).length * 0.9)):
        p = a.lerp(b, r.random())
        moss_clump(m, p + out * r.uniform(0.3, 0.8) + UP * r.uniform(-0.05, 0.1), r.uniform(0.2, 0.5))
    for _ in range(ivy):
        p = a.lerp(b, r.random()) + out * 0.86
        ivy_fall(m, p, out, r.uniform(0.8, long), r.uniform(0.6, 1.2))


def balcony(m, at, angle=0.0, width=3.0, roof=True):
    """Ballatoio di legno a sbalzo su saettoni, con ringhiera e tettuccio di paglia."""
    basis = turn(angle)
    at = Vector(at)

    def p(x, y, z):
        return at + basis @ Vector((x, y, z))

    for i in range(int(width / 0.3)):
        x = -width / 2 + (i + 0.5) * 0.3
        m.box((0.27, 0.1, 1.5), p(x, 0, 0.75), "wood_salt", basis, bevel=0.015, jitter=0.04)
    for x in (-width / 2 + 0.15, 0.0, width / 2 - 0.15):
        m.beam(p(x, -0.14, 0), p(x, -0.14, 1.6), 0.18, 0.2, "wood_salt_scuro")
        m.beam(p(x, -1.3, 0.05), p(x, -0.2, 1.3), 0.14, 0.16, "wood_salt_scuro")
    for i in range(7):
        x = -width / 2 + i * width / 6
        m.beam(p(x, 0.05, 1.45), p(x, 1.05, 1.45), 0.09, 0.09, "wood_salt_scuro")
    m.beam(p(-width / 2 - 0.1, 1.08, 1.45), p(width / 2 + 0.1, 1.08, 1.45), 0.13, 0.11, "wood_salt")
    for x in (-width / 2, width / 2):
        m.beam(p(x, 1.08, 0.05), p(x, 1.08, 1.45), 0.11, 0.11, "wood_salt")
        if roof:
            m.beam(p(x, 0.05, 1.45), p(x, 2.35, 1.45), 0.13, 0.13, "wood_salt_scuro")
    if roof:
        for i in range(int((width + 0.5) / 0.2)):
            x = -width / 2 - 0.25 + i * 0.2
            m.beam(p(x, 2.8, 0.0), p(x, 2.25 - m.random.uniform(0, 0.12), 1.85), 0.21, 0.13, "thatch", 0.04)


def chimney(m, at, high):
    at = Vector(at)
    course = 0.45
    for row in range(int(high / course)):
        for i in range(4):
            a = i * math.pi / 2
            stone(m, (0.95 - 0.1 * (row % 2), course - 0.02, 0.32),
                  at + turn(a) @ Vector((0.06 * (-1) ** row, (row + 0.5) * course, 0.36)), turn(a))
    top = int(high / course) * course
    m.box((1.35, 0.22, 1.35), at + UP * (top + 0.1), "ashlar_moss", bevel=0.06)
    m.cylinder(0.3, 0.6, at + UP * (top + 0.5), "ashlar", "y", 8, 0.85)


# --------------------------------------------------------------------------- roccia
def foam_heap(m, at, size):
    """Un grumo di schiuma che ribolle: mezza sfera schiacciata e irregolare."""
    piece = bmesh.new()
    bmesh.ops.create_icosphere(piece, subdivisions=1, radius=1.0)
    r = m.random
    for v in piece.verts:
        v.co *= r.uniform(0.6, 1.4)
    bmesh.ops.scale(piece, vec=(size * 1.3, size * 0.5, size), verts=piece.verts)
    m.add(piece, Vector(at), Matrix.Rotation(r.uniform(0, 6.3), 3, "Y"), "cream", 0, 0.0)


def falls_dress(m):
    """Acqua limacciosa (tavola 322): nastri bruni davanti alle cascate del gioco e schiuma al piede."""
    import sentina_exterior_layout

    r = m.random
    for x, y, z, yaw, width, drop in sentina_exterior_layout.layout()["falls"]:
        basis = turn(math.radians(yaw))
        lip = Vector((x, y, z))

        def p(across, s, front):
            f = s ** 1.5
            out = -1.0 + min(s * 8, 1.0) + 1.1 * s ** 0.75
            bulge = math.cos(max(min(across, 0.5), -0.5) * math.pi) * 0.45 * f ** 0.5
            return lip + basis @ Vector((across * width * (1 + 0.16 * f), 0.07 - f * (drop + 0.2), out + bulge + front))

        for k in range(13):
            streak = k % 4 == 3  # qualche filo di schiuma tra i nastri di fango
            across = -0.45 + k * 0.075 + r.uniform(-0.03, 0.03)
            half = r.uniform(0.008, 0.016) if streak else r.uniform(0.018, 0.055)
            front = r.uniform(0.18, 0.32)
            phase = r.uniform(0, 6)
            start = r.uniform(0.15, 0.45) if streak else (0.0 if k % 3 else 0.06)
            end = 1.0 if k % 2 else r.uniform(0.7, 0.96)
            previous = None
            for j in range(9):
                t = start + (end - start) * j / 8
                sway = math.sin(phase + t * 9) * 0.03
                taper = 0.2 if j in (0, 8) and start > 0.1 else (0.25 if j == 8 else 0.75 + 0.5 * r.random())
                pair = (p(across + sway - half * taper, t, front), p(across + sway + half * taper, t, front))
                if previous:
                    m.card((previous[0], previous[1], pair[1], pair[0]), "cream" if streak else "plaster_2s",
                           ((across, t * drop / 3), (across + half, t * drop / 3),
                            (across + half, (t + 0.1) * drop / 3), (across, (t + 0.1) * drop / 3)))
                previous = pair
        foot = lip + basis @ Vector((0, 0, 1.25))
        foot.y = 0.0
        # La schiuma: fiocchi fitti al piede, radi e piccoli più in là, e spruzzi che saltano.
        def patch(at, rx, rz, h, sides):
            """Una chiazza di schiuma dal bordo frastagliato."""
            ring = []
            for j in range(sides):
                a = -math.tau * j / sides
                k = r.uniform(0.55, 1.35) if j % 2 else r.uniform(0.4, 0.85)
                ring.append(at + basis @ Vector((math.cos(a) * rx * k, h, -math.sin(a) * rz * k)))
            middle = at + Vector((0, h + 0.03, 0))
            for j in range(sides):
                m.card((middle, ring[j], ring[(j + 1) % sides]), "cream", ((0.5, 0.5), (0, 0), (1, 0)))

        patch(foot + basis @ Vector((0, 0, 0.1)), width * 1.05, width * 0.75, 0.04, 22)
        for i in range(70):
            a, far = r.uniform(0, math.tau), width * 0.7 + abs(r.gauss(0, width * 0.7))
            at = foot + basis @ Vector((math.cos(a) * far * 1.2, 0, math.sin(a) * far * 0.75 + 0.2))
            size = r.uniform(0.08, 0.3) * max(1.0 - far / (width * 3.2), 0.25)
            patch(at, size * 1.7, size, 0.035 + r.uniform(0, 0.015), 7)
        for i in range(16):
            heap = foot + basis @ Vector((r.uniform(-0.65, 0.65) * width, 0.06, r.uniform(-0.25, 0.45) * width))
            foam_heap(m, heap, r.uniform(0.14, 0.34))
        for i in range(70):
            at = foot + Vector((r.gauss(0, width * 0.4), 0, r.gauss(0, width * 0.3)))
            h = r.uniform(0.15, 0.85) * math.exp(-(at - foot).length / width)
            s_ = r.uniform(0.03, 0.08)
            m.card((at + Vector((-s_, h, 0)), at + Vector((s_, h + s_ * 0.5, 0)), at + Vector((0, h + s_ * 2.5, 0))),
                   "cream" if i % 3 else "plaster_2s", ((0, 0), (1, 0), (0, 1)))


def crag():
    """Lo sperone (tavole 322/323): colonne verticali di roccia viola, cenge muschiose, radici."""
    m = Piece(11)
    r = m.random

    def rim(a, rx, rz):
        sx, sz = math.cos(a), math.sin(a)
        k = (abs(sx) ** 4 + abs(sz) ** 4) ** -0.25
        return sx * k * rx, sz * k * rz

    def clear(x, z):
        """Dove stanno la porta d'acqua, la ruota e il ponte la roccia bassa si ritira."""
        if 8.5 < x < 19.5 and z > 12.0:
            return False
        if x < -17.0 and -3.0 < z < 7.0:
            return False
        return not (abs(x) < 4.0 and z > 13.0)

    # Il cuore pieno.
    ring = lambda y, k: [Vector((rim(-math.tau * i / 28, 17.5 * k, 12.5 * k)[0], y,
                                 rim(-math.tau * i / 28, 17.5 * k, 12.5 * k)[1])) for i in range(28)]
    m.poly([ring(-3.0, 1.12), ring(3.0, 1.04), ring(TOP - 0.2, 1.0)], "crag_deep", "moss")
    # La parete: colonne fino alla spianata.
    for i in range(52):
        a = math.tau * (i + r.uniform(-0.3, 0.3)) / 52
        x, z = rim(a, 18.6, 13.4)
        if abs(x) < 6.0 and z > 11.0:
            x, z = x, 12.6
        column(m, (x * 1.06, z * 1.07), r.uniform(1.5, 2.3), r.uniform(1.5, 2.3), -3.0, TOP - r.uniform(0.1, 1.6),
               (-x * 0.05, -z * 0.07), r.randint(7, 10), "crag", "moss", i)
    # I contrafforti: lame più basse addossate alla parete.
    for i in range(46):
        a = math.tau * (i + r.uniform(-0.35, 0.35)) / 46
        x, z = rim(a, 21.2, 16.0)
        if not clear(x, z):
            continue
        high = r.choice((1.2, 2.4, 3.6, 5.0, 6.6)) * r.uniform(0.85, 1.2)
        column(m, (x, z), r.uniform(1.1, 2.2), r.uniform(1.1, 2.2), -3.0, high, (-x * 0.09, -z * 0.11),
               r.randint(5, 7), "crag_deep" if i % 3 else "crag", "moss", i + 70)
    # Le punte che salgono oltre le mura, ai fianchi del corpo di guardia e del mastio.
    for (x, z), rad, high, lean in (((11.5, 14.2), 2.2, 12.6, (-0.8, -0.6)), ((22.0, 8.5), 2.6, 12.0, (-1.6, -0.5)),
                                    ((22.3, 3.5), 2.0, 9.5, (-1.0, 0.0)), ((-21.6, 11.0), 2.4, 11.2, (1.0, -0.5)),
                                    ((-22.0, -9.0), 2.2, 8.5, (0.8, 0.4)), ((21.0, -11.0), 2.3, 10.5, (-0.8, 0.5)),
                                    ((-13.0, -16.0), 2.0, 8.0, (0.2, 0.8)), ((1.0, -16.3), 2.4, 7.4, (0.0, 0.9))):
        column(m, (x, z), rad, rad * 0.85, -3.0, high, lean, 7, "crag", "moss", x)
        column(m, (x + 1.3, z + 0.9), rad * 0.6, rad * 0.55, -3.0, high * 0.68, lean, 6, "crag_deep", "moss", z)
    # Le spalle di roccia davanti alle mura, ai due lati del corpo di guardia.
    for x, high, rad in ((-8.0, 12.2, 1.9), (-9.9, 9.8, 1.7), (7.6, 11.4, 1.7), (-16.0, 10.6, 1.8)):
        column(m, (x, 14.7), rad, rad * 0.8, -3.0, high, (0, -0.9), 7, "crag", "moss", x)
        column(m, (x + 0.9, 15.9), rad * 0.65, rad * 0.55, -3.0, high * 0.66, (0, -0.8), 6, "crag_deep", "moss", -x)
    # Appoggi degli scarichi e degli anelli d'ormeggio.
    for x, z, high in ((6.2, 17.0, 3.0), (-6.6, 16.6, 2.6), (-6.0, -15.8, 6.3), (6.0, -15.8, 6.3)):
        column(m, (x, z), 1.7, 1.3, -3.0, high, (0, 0), 7, "crag", "moss", x)
    for x in (-14.6, -13.2, -11.8):
        column(m, (x, 17.0), 1.3, 1.45, -3.0, 6.4 + (x + 13.2) * 0.8, (0, -1.6), 6, "crag", "moss", x)
    # Scogli affioranti attorno.
    for i in range(70):
        a = r.uniform(0, math.tau)
        x, z = rim(a, r.uniform(23.0, 27.5), r.uniform(17.5, 22.0))
        if not clear(x, z) or (7.0 < x < 27 and z > 11):
            continue
        column(m, (x, z), r.uniform(0.4, 1.3), r.uniform(0.4, 1.3), -2.0, r.uniform(0.15, 1.6), (0, 0),
               r.randint(5, 6), "crag_deep", "moss" if i % 2 else "crag", i)
    for i in range(260):
        a = r.uniform(0, math.tau)
        x, z = rim(a, 20.3, 15.3)
        if (abs(x) < 4.5 and z > 12) or not clear(x, z):
            continue
        out = Vector((x / 20.3 ** 2, 0, z / 15.3 ** 2)).normalized()
        leaf_card(m, (x, r.uniform(0.3, TOP - 0.3), z), out, r.uniform(0.8, 2.2))
    # Edera lunga e radici che scendono dalla spianata.
    for i in range(90):
        a = r.uniform(0, math.tau)
        x, z = rim(a, 20.4, 15.2)
        if abs(x) < 4.5 and z > 12:
            continue
        out = Vector((x / 20.4 ** 2, 0, z / 15.2 ** 2)).normalized()
        ivy_fall(m, (x, TOP - r.uniform(0.0, 2.0), z), out, r.uniform(1.5, 5.0), r.uniform(0.8, 1.5))
    for i in range(56):
        a = math.tau * (i + r.uniform(-0.4, 0.4)) / 56
        x, z = rim(a, 20.6, 15.5)
        if not clear(x, z):
            continue
        out = Vector((x / 20.6 ** 2, 0, z / 15.5 ** 2)).normalized()
        start = Vector((x, TOP - r.uniform(0.3, 3.5), z)) - out * 0.4
        tangle(m, start, out * 1.3, r.uniform(3.5, 8.5), r.uniform(0.24, 0.46))
    # Spalle alte davanti alle mura di destra e di sinistra: la rocca nasce dentro lo scoglio.
    for x, z, high, rad in ((9.8, 14.0, 13.6, 1.7), (12.2, 13.6, 12.4, 1.6), (15.6, 13.8, 13.2, 1.9),
                            (19.6, 11.0, 14.6, 1.7), (-7.2, 14.0, 13.2, 1.5), (-12.6, 14.1, 11.6, 1.7),
                            (-19.4, 11.6, 13.4, 1.6), (20.6, -2.0, 11.8, 1.8), (-20.4, -2.0, 10.8, 1.8)):
        column(m, (x, z), rad, rad * 0.75, -3.0, high, (-x * 0.03, -0.7), 7, "crag", "moss", x + z, True)
    # La roccia sotto il corpo di guardia: niente vuoto ai lati del ponte.
    for x, z, rad in ((-4.3, 15.4, 1.5), (4.3, 15.4, 1.5), (-2.6, 13.4, 1.6), (2.6, 13.4, 1.6), (0.0, 12.8, 1.8),
                      (-6.0, 14.2, 1.4), (6.0, 14.2, 1.4)):
        column(m, (x, z), rad, rad * 0.85, -3.0, TOP - 0.45, (0, 0), 7, "crag_deep", "moss", x + 3, False)
    # Lo sperone che porta il mastio sopra il cortile.
    basis = turn(LEAN)
    base = Vector((KEEP[0], TOP - 0.3, KEEP[1]))

    def foot(y, k):
        out = []
        for i in range(16):
            a = -math.tau * i / 16
            sx, sz = math.cos(a), math.sin(a)
            n = (abs(sx) ** 5 + abs(sz) ** 5) ** -0.2
            out.append(base + basis @ Vector((sx * n * (HALF_W + 0.55) * k, y, sz * n * (HALF_D + 0.55) * k)))
        return out

    m.poly([foot(0.0, 1.16), foot(KEEP_UP * 0.5, 1.06), foot(KEEP_UP + 0.25, 1.0)], "crag_deep", "moss", True)
    for i in range(22):
        a = math.tau * (i + r.uniform(-0.25, 0.25)) / 22
        sx, sz = math.sin(a), math.cos(a)
        n = (abs(sx) ** 5 + abs(sz) ** 5) ** -0.2
        p = base + basis @ Vector((sx * n * (HALF_W + 0.9), 0, sz * n * (HALF_D + 0.9)))
        front = sz > 0.6
        column(m, (p.x, p.z), r.uniform(0.8, 1.3), r.uniform(0.8, 1.3), TOP - 0.3,
               TOP + KEEP_UP * (r.uniform(0.35, 0.95) if front else r.uniform(0.75, 1.3)),
               (-(p.x - KEEP[0]) * 0.1, -(p.z - KEEP[1]) * 0.1), 6, "crag", "moss", i + 300)
    # La cresta che si arrampica sul fianco del mastio, visibile sopra le mura (tavola 322).
    for x, z, high, rad in ((6.4, 0.2, 9.6, 1.7), (8.2, -2.2, 8.4, 1.9), (9.0, -5.8, 6.8, 1.8), (4.0, 1.6, 6.6, 1.3),
                            (9.6, 1.4, 6.0, 1.5)):
        column(m, (x, z), rad, rad * 0.8, TOP - 0.3, TOP + high, (-(x - 2) * 0.16, -(z + 5) * 0.14), 7, "crag",
               "moss", x * 3, False)
        for k in range(3):
            leaf_card(m, (x + rad * 0.9, TOP + high * r.uniform(0.3, 0.9), z + r.uniform(-0.4, 0.9)), (1, 0, 0.6),
                      r.uniform(1.0, 1.9))
    for i in range(14):
        a = math.tau * i / 14
        out = basis @ Vector((math.sin(a), 0, math.cos(a)))
        start = base + basis @ Vector((math.sin(a) * (HALF_W + 1.2), KEEP_UP - 0.2, math.cos(a) * (HALF_D + 1.2)))
        ivy_fall(m, start + out * 0.4, out, r.uniform(1.5, 4.0), 1.1)
        if i % 2:
            # La radice 13 sbucherebbe dagli archi fioriti: resta dentro la roccia.
            tangle(m, start - out * (2.5 if i == 13 else 0.0), out, r.uniform(2.5, 4.5), 0.18)
    falls_dress(m)
    return m


# --------------------------------------------------------------------------- mura e mastio
def castle():
    """La cinta, le torrette, il cortile lastricato e il mastio storto (tavola 323)."""
    m = Piece(323)
    r = m.random
    x0, x1, z0, z1 = -18.0, 18.0, -13.0, 13.0
    sides = (((x0, z1), (-5.0, z1), 5.6), ((5.0, z1), (x1, z1), 5.6), ((x1, z1), (x1, z0), 5.4),
             ((x1, z0), (x0, z0), 6.0), ((x0, z0), (x0, z1), 5.4))
    for a, b, high in sides:
        # Nel tratto a destra della porta si apre la postierla del ponte coperto (tavola 330).
        wall(m, a, b, TOP, high, 1.4, 0.56, 1.15, True, (POSTERN - 5.85, POSTERN - 4.15, 2.75) if a == (5.0, z1) else None)
        # L'anima del muro: chiude le fughe fra i conci, che lasciavano passare la luce.
        va, vb = Vector((a[0], TOP + high / 2 - 0.1, a[1])), Vector((b[0], TOP + high / 2 - 0.1, b[1]))
        cuts = ((5.0, POSTERN - 0.9), (POSTERN + 0.9, x1)) if a == (5.0, z1) else None
        for p, q in [(Vector((u, va.y, z1)), Vector((v, va.y, z1))) for u, v in cuts] if cuts else [(va, vb)]:
            m.beam(p, q, 0.5 if p.x != q.x else high - 0.3, high - 0.3 if p.x != q.x else 0.5, "ashlar", 0.0)
        dress_wall(m, a, b, TOP + high, 7, 3.6)
        dress_wall(m, a, b, TOP + 0.5, 6, 2.2)
    turret(m, (x0, z1), TOP - 1.5, 10.6, 1.9)
    turret(m, (x1, z1), TOP - 1.5, 12.6, 1.8)
    turret(m, (x0, z0), TOP - 1.5, 9.8, 1.9)
    turret(m, (x1, z0), TOP - 1.5, 10.4, 2.2, True)
    turret(m, (x1 + 1.6, 2.0), TOP - 2.0, 9.2, 1.25)
    gallows(m, (x1 + 2.6, TOP + 3.4, 3.4))
    arch(m, (POSTERN, TOP + 0.1, z1 + 0.05), 1.6, 1.75, 1.5, 0.0, 0.32)
    # Selciato del cortile, lastra per lastra.
    z = z0 + 0.8
    while z < z1 - 0.8:
        deep = r.uniform(0.8, 1.4)
        x = x0 + 0.7
        while x < x1 - 0.7:
            wide = min(r.uniform(0.8, 1.9), x1 - 0.7 - x)
            slab(m, wide - 0.05, deep - 0.05, (x + wide / 2, TOP + 0.03 + r.uniform(0, 0.035), z + deep / 2),
                 r.random() < 0.3)
            if r.random() < 0.06:
                moss_clump(m, (x, TOP + 0.18, z), r.uniform(0.2, 0.55))
            x += wide
        z += deep
    # Feritoie, finestre e stendardi.
    for x, lit in ((-13.5, False), (-9.5, True), (8.0, True), (14.4, False)):
        window(m, (x, TOP + 3.0, z1 + 0.74), 0.0, lit, 0.45, 0.9)
    for x in (-12.6, 14.8):
        banner(m, (x, TOP + 4.9, z1 + 0.72), 0.0, 1.2, 3.6)
    for x in (-10.0, 10.0):
        banner(m, (x, TOP + 4.6, z0 - 0.75), math.pi, 1.3, 3.8)
    for z in (-7.5, 7.5):
        banner(m, (x0 - 0.75, TOP + 4.4, z), -math.pi / 2, 1.2, 3.2)
    banner(m, (x1 + 0.75, TOP + 4.6, -5.0), math.pi / 2, 1.2, 3.2)
    banner(m, (x1 + 0.75, TOP + 0.6, 7.5), math.pi / 2, 1.1, 3.0)
    # Verso il cortile.
    banner(m, (11.0, TOP + 4.6, z0 + 0.75), 0.0, 1.0, 2.6)
    # Ballatoi e scale sulle mura (tavola 323, fianco).
    balcony(m, (x1 + 0.72, TOP + 1.2, -1.8), math.pi / 2, 3.4, False)
    balcony(m, (x0 - 0.72, TOP + 0.8, -2.0), -math.pi / 2, 3.0, True)
    # Scudi con la biscia.
    for at, angle in (((x1 + 0.78, TOP + 3.6, -9.0), math.pi / 2), ((x0 - 0.78, TOP + 3.6, 2.5), -math.pi / 2)):
        basis = turn(angle)
        c = Vector(at)
        m.box((1.0, 1.2, 0.14), c, "wood_salt_scuro", basis, bevel=0.2)
        m.box((0.82, 1.0, 0.06), c + basis @ Vector((0, 0, 0.1)), "banner_sage", basis, bevel=0.2)
        serpent(m, [c + basis @ Vector((math.sin(k / 12 * math.tau) * 0.22, 0.38 - k * 0.065, 0.16))
                    for k in range(13)], 0.1)
    yard(m)
    BACKS["on"] = False
    keep(m)
    BACKS["on"] = True
    return m


def gallows(m, at):
    """Il braccio di legno sul fianco di destra (tavola 322): montante, braccio, saettoni, carrucola."""
    at = Vector(at)

    def p(x, y, z=0.0):
        return at + Vector((x, y, z))

    wood = "wood_salt_scuro"
    for y in (-0.1, 2.6):
        m.beam(p(-2.4, y), p(0.1, y), 0.3, 0.3, wood)
    m.beam(p(0, -3.0), p(0, 4.4), 0.4, 0.4, wood, 0.05)
    m.beam(p(-0.3, 3.5), p(5.0, 3.5), 0.32, 0.36, wood, 0.05)
    m.beam(p(0.1, 1.2), p(2.8, 3.4), 0.24, 0.26, wood)
    m.beam(p(0.0, 4.4), p(3.9, 3.6), 0.09, 0.09, "rope", 0.0)
    for x in (0.0, 2.8, 4.9):
        m.box((0.16, 0.46, 0.46), p(x, 3.5), "iron_worn_nero", bevel=0.02)
    m.ring(0.26, 0.07, p(4.6, 3.05), "iron_worn_ruggine", "z", 12, 5)
    m.beam(p(4.85, 3.05), p(4.85, -1.4), 0.07, 0.07, "rope", 0.0)
    m.beam(p(4.35, 3.05), p(1.0, 0.4), 0.07, 0.07, "rope", 0.0)
    m.ring(0.2, 0.05, p(4.85, -1.65), "iron_worn_nero", "z", 10, 5)
    m.box((0.9, 0.75, 0.8), p(4.85, -2.3), "wood_salt", turn(0.4), bevel=0.05)
    for dy in (-0.24, 0.24):
        m.box((0.95, 0.08, 0.85), p(4.85, -2.3 + dy), wood, turn(0.4), bevel=0.01)
    for x, z in ((-0.3, -0.3), (0.3, 0.3)):
        m.beam(p(4.85, -1.65), p(4.85 + x, -1.93, z), 0.04, 0.04, "rope", 0.0)
    for k in range(5):
        moss_clump(m, p(m.random.uniform(0.2, 4.6), 3.72), 0.2)
    ivy_fall(m, p(1.6, 3.4, 0.2), (0, 0, 1), 1.8, 0.7)


def woodpile(m, at, angle=0.0, long=3.2, rows=4):
    basis = turn(angle)
    at = Vector(at)
    r = m.random
    per = int(long / 0.34)
    for row in range(rows):
        for i in range(per - row % 2):
            x = -long / 2 + 0.17 + i * 0.34 + 0.17 * (row % 2)
            c = at + basis @ Vector((x, 0.17 + row * 0.29, r.uniform(-0.07, 0.07)))
            d = basis @ Vector((0, 0, 0.5))
            m.beam(c - d, c + d, 0.3, 0.3, "bark_dead", 0.09)
            for end in (-1, 1):
                m.box((0.2, 0.2, 0.03), c + d * end * 1.02, "wood_salt", basis, bevel=0.06)
    for x in (-long / 2 - 0.1, long / 2 + 0.1):
        m.beam(at + basis @ Vector((x, 0, 0)), at + basis @ Vector((x, rows * 0.3 + 0.35, 0)), 0.14, 0.14,
               "wood_salt_scuro")


def yard(m):
    """Il lato est del cortile: la legna accatastata al riparo del muro. Il resto è in sentina_ext_landmarks."""
    y = TOP + 0.2
    woodpile(m, (16.4, y, 9.4), math.pi / 2, 3.2, 4)
    woodpile(m, (13.0, y, -11.6), 0.0, 2.6, 3)


def keep(m):
    """Il mastio: canna di pietra a scarpa, sporto a graticcio e gran tetto di paglia."""
    r = m.random
    lean = LEAN  # girato verso il ponte, come nella tavola 322
    basis = turn(lean)
    c = Vector((KEEP[0], TOP + KEEP_UP, KEEP[1]))
    half_w, half_d, high = HALF_W, HALF_D, KEEP_HIGH

    def p(x, y, z):
        return c + basis @ Vector((x, y, z))

    for y0, y1, grow in ((0.0, 3.4, 0.55), (3.4, high, 0.0)):
        w, d = half_w + grow, half_d + grow
        corners = [p(-w, 0, d), p(w, 0, d), p(w, 0, -d), p(-w, 0, -d)]
        for i in range(4):
            a, b = corners[i], corners[(i + 1) % 4]
            wall(m, (a.x, a.z), (b.x, b.z), c.y + y0, y1 - y0, 0.9, 0.56, 1.05, False)
    # Cantonali sporgenti.
    for sx in (-1, 1):
        for sz in (-1, 1):
            for k in range(int(high / 0.56)):
                wide = 1.15 if k % 2 else 0.75
                stone(m, (wide, 0.52, 1.9 - wide), p(sx * (half_w + 0.14), 3.4 + k * 0.56, sz * (half_d + 0.14)),
                      basis, r.random() < 0.15)
                if k * 0.56 > high - 4.2:
                    break
    for y, wide in ((3.4, 0.6), (10.6, 0.25), (high, 0.55)):
        m.box((half_w * 2 + wide * 2, 0.3, half_d * 2 + wide * 2), p(0, y, 0), "ashlar_moss", basis, bevel=0.08)
    # Lo sporto a graticcio.
    sw, sd, base = half_w + 0.75, half_d + 0.75, high + 0.2
    m.box((sw * 2 - 0.2, 3.0, sd * 2 - 0.2), p(0, base + 1.5, 0), "ashlar_cool", basis, bevel=0.02)
    for face, length, spin, off in ((0.0, sw, 0.0, sd), (math.pi, sw, math.pi, sd),
                                    (math.pi / 2, sd, math.pi / 2, sw), (-math.pi / 2, sd, -math.pi / 2, sw)):
        side = basis @ turn(face)

        def q(x, y, z=0.0):
            return c + side @ Vector((x, base + y, off + z))

        for y in (0.05, 1.55, 2.95):
            m.beam(q(-length, y), q(length, y), 0.22, 0.24, "wood_salt_scuro")
        n = 6
        for i in range(n + 1):
            x = -length + i * 2 * length / n
            m.beam(q(x, 0), q(x, 3.0), 0.2, 0.22, "wood_salt_scuro")
            m.beam(q(x, -1.1, -0.72), q(x, -0.05, 0.02), 0.18, 0.22, "wood_salt_scuro")
            if i < n and i % 2 == 0:
                m.beam(q(x, 0.1), q(x + 2 * length / n, 1.5), 0.13, 0.14, "wood_salt_scuro")
                m.beam(q(x, 2.9), q(x + 2 * length / n, 1.6), 0.13, 0.14, "wood_salt_scuro")
        for x in (-length / n * 3 + length / n * 2, length / n * 2):
            window(m, q(x * 0.75, 2.2, 0.06), lean + face, r.random() < 0.6, 0.62, 0.8, False)
    # Il tetto maestro, con gli abbaini.
    thatch(m, p(0, 0, 0), sw * 2, sd * 2, base + 3.0, base + 9.6, lean, 1.35, 0.45)
    for side in (-1.0, 1.0):
        dormer = p(side * (sw - 0.4), 0, side * 0.6)
        m.box((2.4, 1.9, 2.4), dormer + UP * (base + 4.0), "ashlar_cool", basis @ turn(math.pi / 2), bevel=0.02)
        face = dormer + basis @ Vector((side * 1.25, base + 4.0, 0))
        window(m, face, lean + side * math.pi / 2, True, 0.75, 0.9, False)
        for dz in (-1.15, 1.15):
            m.beam(face + basis @ Vector((0, -0.95, dz)), face + basis @ Vector((0, 0.95, dz)), 0.18, 0.18,
                   "wood_salt_scuro")
        thatch(m, dormer, 2.4, 2.4, base + 4.9, base + 6.5, lean + math.pi / 2, 0.45, 0.08)
    # Oriel sul fronte e ballatoi.
    oriel = p(-1.9, 0, half_d + 0.9)
    m.box((3.0, 2.5, 1.8), oriel + UP * (base - 2.3), "ashlar_cool", basis, bevel=0.02)
    for x in (-1.5, -0.5, 0.5, 1.5):
        m.beam(oriel + basis @ Vector((x, base - 3.55, 0.92)), oriel + basis @ Vector((x, base - 1.05, 0.92)),
               0.17, 0.14, "wood_salt_scuro")
        m.beam(oriel + basis @ Vector((x, base - 4.8, -0.9)), oriel + basis @ Vector((x, base - 3.6, 0.8)),
               0.16, 0.18, "wood_salt_scuro")
    for y in (-3.55, -2.9, -1.05):
        m.beam(oriel + basis @ Vector((-1.6, base + y, 0.94)), oriel + basis @ Vector((1.6, base + y, 0.94)),
               0.2, 0.16, "wood_salt_scuro")
    for x in (-1.0, 0.0, 1.0):
        window(m, oriel + basis @ Vector((x, base - 2.0, 0.94)), lean, True, 0.5, 0.85, False)
    thatch(m, oriel, 3.0, 1.8, base - 1.0, base + 0.4, lean, 0.4, 0.05)
    balcony(m, p(half_w + 0.3, 10.8, 0.6), lean + math.pi / 2, 3.8, True)
    balcony(m, p(half_w + 0.6, 3.6, -0.8), lean + math.pi / 2, 3.2, False)
    balcony(m, p(-half_w - 0.3, 8.0, -0.5), lean - math.pi / 2, 2.6, True)
    for x, y, lit in ((0.0, 8.0, True), (-2.2, 5.6, False), (2.2, 6.0, False), (2.0, 13.4, True)):
        window(m, p(x, y, half_d + 0.47), lean, lit, 0.55, 1.0)
    for x, y in ((-2.0, 6.0), (2.0, 12.0)):
        window(m, p(x, y, -half_d - 0.47), lean + math.pi, False, 0.55, 1.0)
    # Comignoli, pinnacolo ed edera.
    chimney(m, p(-3.4, base + 4.6, -2.2), 4.6)
    chimney(m, p(3.6, base + 4.0, 2.2), 3.4)
    spire = p(-0.3, 0, -sd - 0.3)
    m.cylinder(0.55, 5.0, spire + UP * (base + 6.6), "ashlar", "y", 8, 0.9, 0.06)
    m.cylinder(0.8, 1.9, spire + UP * (base + 10.0), "thatch", "y", 8, 0.05, 0.1)
    m.cylinder(0.06, 1.4, spire + UP * (base + 11.6), "iron_worn_nero", "y", 6)
    for i in range(56):
        face = turn(math.pi / 2 * r.randint(0, 3))
        out = basis @ face @ Vector((0, 0, 1))
        off = half_d if abs(out.z) > 0.7 else half_w
        side = UP.cross(out)
        along = r.uniform(-0.95, 0.95) * (half_w if abs(out.z) > 0.7 else half_d)
        ivy_fall(m, c + out * (off + 0.47) + side * along + UP * r.uniform(2.0, high - 0.5), out,
                 r.uniform(0.8, 3.5), r.uniform(0.7, 1.3))


def gatehouse():
    """Il corpo di guardia: arco a saracinesca, chiave con la biscia, fregio, timpano e paglia."""
    m = Piece(322)
    BACKS["on"] = False
    r = m.random
    front, back, half = 17.2, 12.6, 5.0
    wall(m, (-half, front), (-2.35, front), TOP, 6.5, 1.1, 0.54, 1.0, False)
    wall(m, (2.35, front), (half, front), TOP, 6.5, 1.1, 0.54, 1.0, False)
    wall(m, (-2.35, front), (2.35, front), TOP + 4.95, 1.55, 1.1, 0.5, 0.95, False)
    for a, b in (((half, front - 0.4), (half, back)), ((-half, back), (-half, front - 0.4))):
        wall(m, a, b, TOP, 6.5, 1.0, 0.54, 1.1, False)
    for side in (-1, 1):
        # Lesene d'angolo.
        for k in range(12):
            wide = 1.05 if k % 2 else 0.85
            stone(m, (wide, 0.52, 1.35), (side * (half - 0.2), TOP + 0.27 + k * 0.54, front + 0.05), None, k < 2)
        for k in range(3):
            stone(m, (1.3 - 0.2 * k, 0.45, 1.6 - 0.2 * k), (side * (half - 0.2), TOP + 0.22 + k * 0.45, front + 0.1),
                  None, True)
    # L'arco, i battenti e la grata sopra.
    arch(m, (0, TOP, front + 0.4), 3.6, 2.7, 1.2, 0.0, 0.62)
    arch(m, (0, TOP, front + 0.72), 4.2, 2.55, 0.5, 0.0, 0.3)
    m.box((3.8, 4.8, 0.1), (0, TOP + 2.4, front - 0.6), "dark", bevel=0.0)
    for i in range(12):
        x = -1.8 + (i + 0.5) * 0.3
        high = 3.1
        m.box((0.285, high, 0.14), (x, TOP + high / 2, front - 0.1), "wood_salt_scuro", bevel=0.02)
        if i % 2 == 0:
            for y in (0.3, 1.5, 2.8):
                m.cylinder(0.045, 0.07, (x + 0.15, TOP + y, front + 0.05), "iron_worn_ruggine", "z", 6)
    for y in (0.45, 2.55):
        m.box((3.55, 0.14, 0.05), (0, TOP + y, front + 0.0), "iron_worn_nero", bevel=0.012)
    m.box((0.05, 3.1, 0.06), (0, TOP + 1.55, front), "iron_worn_nero", bevel=0.0)
    for i in range(10):
        x = -1.62 + i * 0.36
        high = 2.7 + math.sqrt(max(1.8 ** 2 - x * x, 0.0))
        m.beam((x, TOP + 3.0, front + 0.05), (x, TOP + high, front + 0.05), 0.09, 0.09, "iron_worn_nero", 0.012)
    for y in (3.15, 3.65, 4.15):
        span = math.sqrt(max(1.8 ** 2 - (y - 2.7) ** 2, 0.0))
        m.beam((-span, TOP + y, front + 0.08), (span, TOP + y, front + 0.08), 0.09, 0.09, "iron_worn_nero", 0.012)
    # La chiave di volta con la biscia alata.
    key = Vector((0, TOP + 4.95, front + 1.1))
    m.box((1.0, 1.3, 0.35), key, "ashlar_moss", bevel=0.18)
    coil = [key + Vector((math.sin(k / 20 * math.tau * 1.4) * 0.27, 0.34 - k * 0.043, 0.22)) for k in range(21)]
    for k in range(20):
        m.beam(coil[k], coil[k + 1] + (coil[k + 1] - coil[k]) * 0.3, 0.18 - k * 0.006, 0.12, "crag_grey", 0.04)
    m.box((0.34, 0.24, 0.2), key + Vector((0.07, 0.45, 0.22)), "crag_grey", bevel=0.08)
    # Il fregio col motivo a onde.
    m.box((5.8, 1.25, 0.22), (0, TOP + 5.9, front + 0.6), "ashlar_moss", bevel=0.06)
    for y, s in ((0.66, 0.16), (-0.66, 0.16)):
        m.box((6.2, s, 0.36), (0, TOP + 5.9 + y, front + 0.62), "ashlar_moss", bevel=0.05)
    for row in (-0.18, 0.18):
        wave = [Vector((-2.6 + k * 0.13, TOP + 5.9 + row + math.sin(k * 0.62) * 0.11, front + 0.73))
                for k in range(41)]
        for k in range(40):
            m.beam(wave[k], wave[k + 1], 0.06, 0.05, "ashlar", 0.0)
    # Il timpano a graticcio con quattro finestrelle, sotto la gran falda.
    eave, ridge = TOP + 6.75, TOP + 11.3
    thatch(m, (0, 0, (front + back) / 2 + 0.2), half * 2, front - back + 0.3, eave, ridge, 0.0, 1.25, 0.2, False)
    face = front + 0.3
    infill(m, ((-5.4, eave, face), (5.4, eave, face), (0, ridge - 0.1, face)))
    for y, span in ((0.05, 5.7), (1.55, 3.55), (3.0, 1.75)):
        m.beam((-span, eave + y, face + 0.1), (span, eave + y, face + 0.1), 0.3, 0.26, "wood_salt_scuro")
    for x in (-3.3, -2.2, -0.0, 2.2, 3.3):
        m.beam((x, eave, face + 0.08), (x, eave + 4.4 * (1 - abs(x) / 5.4), face + 0.08), 0.22, 0.2,
               "wood_salt_scuro")
    for side in (-1, 1):
        m.beam((side * 5.6, eave - 0.1, face + 0.1), (0, ridge + 0.1, face + 0.1), 0.26, 0.24, "wood_salt_scuro")
        m.beam((side * 0.1, eave + 1.6, face + 0.08), (side * 1.3, eave + 3.0, face + 0.08), 0.16, 0.14,
               "wood_salt_scuro")
    for x in (-1.6, -0.6, 0.6, 1.6):
        window(m, (x, eave + 0.8, face + 0.08), 0.0, False, 0.42, 0.55)
    for x in (-4.6, -2.7, 2.7, 4.6):
        m.beam((x, eave - 0.9, front + 0.5), (x, eave - 0.05, front + 1.3), 0.2, 0.22, "wood_salt_scuro")
    # Stendardi, lanterne e verde.
    for x in (-3.4, 3.4):
        banner(m, (x, TOP + 4.7, front + 0.62), 0.0, 1.15, 3.8)
        lantern(m, (x * 0.73, TOP + 3.1, front + 0.62))
    for i in range(30):
        x = r.choice((-1, 1)) * r.uniform(2.4, 5.2)
        ivy_fall(m, (x, TOP + r.uniform(1.0, 6.3), front + 0.62), (0, 0, 1), r.uniform(0.5, 2.0), 0.8)
    for i in range(70):
        moss_clump(m, (r.uniform(-5.2, 5.2), TOP + r.choice((6.55, 6.6, 0.1)), front + r.uniform(0.4, 0.8)),
                   r.uniform(0.15, 0.4))
    BACKS["on"] = True
    return m


# --------------------------------------------------------------------------- ponte
Z_GATE, Z_END, LINK_Z = 17.6, 50.0, 36.05
Y_GATE, Y_END = TOP + 0.05, 0.85


def road_y(z):
    return Y_GATE + (Y_END - Y_GATE) * min(max((z - Z_GATE) / (Z_END - Z_GATE), 0.0), 1.0)


def causeway():
    """La strada selciata sul ponte ad arco, coi pali legati da funi (tavole 322 e 323)."""
    m = Piece(77)
    r = m.random
    basis = Matrix.Rotation(math.atan2(Y_GATE - Y_END, Z_END - Z_GATE), 3, "X")
    z = Z_GATE - 0.3
    while z < Z_END:
        deep = r.uniform(0.6, 1.1)
        x = -2.2
        while x < 2.2:
            wide = min(r.uniform(0.6, 1.5), 2.2 - x)
            slab(m, wide - 0.05, deep - 0.05,
                 (x + wide / 2, road_y(z + deep / 2) - 0.14 + r.uniform(0, 0.03), z + deep / 2), r.random() < 0.28,
                 basis)
            x += wide
        for side in (-1, 1):
            if side > 0 and abs(z + deep / 2 - LINK_Z) < 1.1:
                continue  # qui la scala scende alla banchina
            stone(m, (0.62, 0.55, deep - 0.04), (side * 2.5, road_y(z + deep / 2) - 0.05, z + deep / 2), basis,
                  r.random() < 0.5)
            if r.random() < 0.55:
                moss_clump(m, (side * r.uniform(1.8, 2.8), road_y(z) + r.uniform(0.02, 0.25), z), r.uniform(0.15, 0.45))
            if r.random() < 0.2:
                ivy_fall(m, (side * 2.84, road_y(z) - 0.1, z), (side, 0, 0), r.uniform(0.6, 2.4))
        z += deep
    # Il corpo del ponte, a corsi, con la gran luce ad arco.
    arch_z, arch_r, spring = 24.6, 3.3, 1.0
    course = 0.55
    for side in (-1, 1):
        y = -2.0
        row = 0
        while y < TOP:
            z = Z_GATE - 3.6 + (0.45 if row % 2 else 0.0)
            while z < Z_END - 1:
                wide = r.uniform(0.8, 1.35)
                mid = z + wide / 2
                inside = abs(mid - arch_z) < arch_r + 0.2 and (
                    y < spring or math.hypot(mid - arch_z, y - spring) < arch_r + 0.45)
                if y + course / 2 < road_y(mid) - 0.3 and not inside:
                    stone(m, (wide - 0.03, course - 0.03, 0.9), (side * 2.2, y, mid), turn(side * math.pi / 2),
                          y < 1.5 or r.random() < 0.14, back=False)
                z += wide
            y += course
            row += 1
        arch(m, (side * 2.3, -0.2, arch_z), arch_r * 2, spring + 0.2, 0.9, side * math.pi / 2, 0.7)
    for i in range(14):
        a = math.pi * (i + 0.5) / 14
        m.box((4.0, 0.35, math.pi * arch_r / 14 * 1.08),
              (0, spring + math.sin(a) * (arch_r + 0.3), arch_z - math.cos(a) * (arch_r + 0.3)), "ashlar_moss",
              Matrix.Rotation(math.pi / 2 - a, 3, "X"), bevel=0.04)
    # Rocce ai piedi delle spalle e sotto la testata.
    for i in range(46):
        z = r.uniform(Z_GATE, Z_END - 2)
        if abs(z - arch_z) < arch_r + 0.6:
            continue
        side = r.choice((-1, 1))
        column(m, (side * r.uniform(2.9, 4.0), z), r.uniform(0.5, 1.3), r.uniform(0.5, 1.3), -2.0,
               max(road_y(z) * r.uniform(0.1, 0.65), 0.25), (-side * 0.4, 0), r.randint(5, 6), "crag_deep", "moss", i)
    # Lo slargo d'arrivo, lastricato, sulle rocce.
    z = Z_END
    while z < Z_END + 8.0:
        deep = r.uniform(0.8, 1.3)
        x = -5.0
        while x < 5.0:
            wide = min(r.uniform(0.8, 1.7), 5.0 - x)
            slab(m, wide - 0.05, deep - 0.05, (x + wide / 2, Y_END - 0.2 + r.uniform(0, 0.03), z + deep / 2),
                 r.random() < 0.35, None, 0.4)
            x += wide
        z += deep
    for i in range(46):
        a = math.tau * i / 46
        x, z = math.sin(a) * 5.4, Z_END + 4.2 + math.cos(a) * 4.8
        column(m, (x, z), r.uniform(0.7, 1.4), r.uniform(0.7, 1.4), -2.0,
               Y_END - r.uniform(0.15, 0.55) if z < Z_END + 8 else r.uniform(0.1, 0.5), (0, 0), 6, "crag_deep",
               "moss", i)
    # Pali capitozzati col cappello di ferro e le funi molli.
    posts = [Z_GATE + 1.2 + k * 3.45 for k in range(10)]
    for side in (-1, 1):
        heads = []
        for z in posts:
            if side > 0 and abs(z - LINK_Z) < 1.0:
                heads.append(None)
                continue
            base = road_y(z) - 0.1
            tall = r.uniform(1.15, 1.35)
            m.cylinder(0.2, tall, (side * 2.52, base + tall / 2, z), "wood_salt_scuro", "y", 9, 0.85)
            m.cylinder(0.22, 0.12, (side * 2.52, base + tall + 0.03, z), "iron_worn_nero", "y", 9, 0.7)
            for k in range(3):
                m.ring(0.2, 0.035, (side * 2.52, base + tall - 0.28 - k * 0.07, z), "rope", "y", 10, 5)
            heads.append(Vector((side * 2.52, base + tall - 0.3, z)))
        for a, b in zip(heads, heads[1:]):
            if a is None or b is None:
                continue
            points = [a.lerp(b, t / 8) - UP * math.sin(math.pi * t / 8) * 0.42 for t in range(9)]
            for p, q in zip(points, points[1:]):
                m.beam(p, q, 0.07, 0.07, "rope", 0.0)
    return m


def banner_post():
    """Il grande stendardo su due pali all'inizio della salita (tavole 322 e 323)."""
    m = Piece(5)
    for x in (-0.85, 0.85):
        m.cylinder(0.11, 6.4, (x, 3.2, 0), "wood_salt_scuro", "y", 9, 0.8)
        m.cylinder(0.14, 0.3, (x, 6.5, 0), "iron_worn_nero", "y", 6, 0.1)
        for k in range(3):
            m.ring(0.12, 0.028, (x, 5.6 + k * 0.06, 0), "rope", "y", 10, 4)
    banner(m, (0, 5.75, -0.14), 0.0, 1.3, 4.2)
    for k in range(6):
        moss_clump(m, (m.random.uniform(-1.1, 1.1), 0.05, m.random.uniform(-0.4, 0.4)), 0.3)
    return m


# --------------------------------------------------------------------------- acqua: porta, moli, barche
def planks(m, x0, x1, z0, z1, y, along_x=False):
    """Impalcato di assi un po' sconnesse, con le travi sotto."""
    r = m.random
    a0, a1, b0, b1 = (z0, z1, x0, x1) if along_x else (x0, x1, z0, z1)
    b = b0
    while b < b1:
        w = r.uniform(0.3, 0.44)
        ends = (a0 - r.uniform(0, 0.12), a1 + r.uniform(0, 0.12))
        size = (ends[1] - ends[0], 0.11, w - 0.035)
        at = ((ends[0] + ends[1]) / 2, y - 0.055 + r.uniform(-0.012, 0.012), b + w / 2)
        if along_x:
            size, at = (size[2], size[1], size[0]), (at[2], at[1], at[0])
        m.box(size, at, "wood_salt_muschio" if r.random() < 0.15 else "wood_salt", bevel=0.018)
        b += w
    for x in (x0 + 0.25, x1 - 0.25):
        m.beam((x, y - 0.25, z0), (x, y - 0.25, z1), 0.24, 0.26, "wood_salt_scuro")


def pile(m, x, z, top, rope=True):
    m.cylinder(0.19, top + 2.5, (x, (top - 2.5) / 2, z), "wood_salt_scuro", "y", 9, 0.9)
    m.cylinder(0.18, 0.08, (x, top + 0.02, z), "wood_salt", "y", 9, 0.8)
    if rope:
        for k in range(4):
            m.ring(0.2, 0.04, (x, top - 0.3 - k * 0.075, z), "rope", "y", 10, 5)


def hull(m, length, beam, depth):
    """Scafo di barca a fasciame sovrapposto, a punta ai due capi; prua verso +z."""
    r = m.random
    n = 16

    def p(u, side, v):
        wide = beam / 2 * math.sin(math.pi * (0.07 + 0.86 * u)) ** 0.65
        sheer = 0.32 * (2 * u - 1) ** 4
        return Vector((side * wide * (0.55 + 0.45 * v ** 0.6), -0.25 + (depth + sheer) * v, (u - 0.5) * length))

    for side in (-1, 1):
        for i in range(n):
            for k in range(4):
                a, b = p(i / n, side, (k + 0.5) / 4), p((i + 1) / n, side, (k + 0.5) / 4)
                out = Vector((side * 0.02 * k, 0, 0))
                m.beam(a + out, b + out + (b - a) * 0.04, 0.09, (depth) / 4 * 1.2,
                       "wood_salt_scuro" if k < 3 else "wood_salt_muschio", 0.015)
            m.beam(p(i / n, side, 1.06), p((i + 1) / n, side, 1.06), 0.16, 0.1, "wood_salt", 0.02)
    for i in range(int(length / 0.36)):
        u = (i + 0.5) / int(length / 0.36)
        wide = abs(p(u, 1, 0).x) * 2
        m.box((wide, 0.08, 0.34), (0, -0.18 + r.uniform(0, 0.02), (u - 0.5) * length), "wood_salt", bevel=0.012)
    for end in (0.0, 1.0):
        a = p(end, 1, 0)
        stem = Vector((0, a.y, a.z))
        m.beam(stem, stem + Vector((0, depth + 0.75, (end - 0.5) * 0.7)), 0.18, 0.22, "wood_salt_scuro")
    for u in (0.22, 0.5, 0.78):
        wide = abs(p(u, 1, 0.8).x) * 2
        m.box((wide, 0.08, 0.3), (0, -0.25 + depth * 0.75, (u - 0.5) * length), "wood_salt", bevel=0.015)


def barge():
    """La chiatta col tendone e il carico (tavola 323)."""
    m = Piece(8)
    r = m.random
    hull(m, 9.0, 2.5, 0.9)
    for x in (-1.05, 1.05):
        for z in (-1.8, 1.4):
            m.beam((x, 0.2, z), (x, 2.3, z), 0.11, 0.11, "wood_salt_scuro")
    cols = 16
    for i in range(cols):
        za, zb = -2.1 + i * 3.8 / cols, -2.1 + (i + 1) * 3.8 / cols
        for side in (-1, 1):
            sag = -0.07 * abs(math.sin(i / cols * math.pi * 4))
            quad = [(0, 2.75 + sag, za), (side * 1.3, 2.25 + sag, za), (side * 1.3, 2.25 + sag, zb),
                    (0, 2.75 + sag, zb)]
            m.card(quad[::side], "plaster", ((0, za / 2), (0.7, za / 2), (0.7, zb / 2), (0, zb / 2)))
            m.card([(side * 1.3, 2.25 + sag, za), (side * 1.33, 2.02 + (0.06 if i % 2 else 0), (za + zb) / 2),
                    (side * 1.3, 2.25 + sag, zb)][::side], "plaster", ((0, 0), (0.1, 0.1), (0.2, 0)))
    for x, z, s in ((-0.4, -1.2, 0.7), (0.45, -0.6, 0.55), (0.3, -1.45, 0.45), (-0.3, 0.8, 0.6), (0.1, 2.6, 0.55)):
        m.box((s, s * 0.8, s), (x, -0.14 + s * 0.4, z), "wood_salt", turn(r.uniform(-0.4, 0.4)), bevel=0.04)
        for dy in (-0.25, 0.25):
            m.box((s + 0.04, 0.07, s + 0.04), (x, -0.14 + s * (0.4 + dy), z), "wood_salt_scuro", bevel=0.01)
    for k in range(3):
        m.ring(0.3 - k * 0.05, 0.05, (0.2, -0.08 + k * 0.07, 3.3), "rope", "y", 14, 5)
    lantern(m, (0.0, 1.35, 3.1), 0.0, False)
    m.beam((0, 0.0, 3.55), (0, 1.3, 3.55), 0.1, 0.1, "wood_salt_scuro")
    return m


def rowboat():
    m = Piece(9)
    hull(m, 5.2, 1.7, 0.65)
    m.beam((-0.45, 0.35, -1.6), (0.35, 0.3, 1.5), 0.07, 0.07, "wood_salt")
    m.box((0.18, 0.04, 0.6), (0.42, 0.3, 1.75), "wood_salt", turn(0.25), bevel=0.012)
    return m


def spout():
    """Lo scolo di legno su saettoni, fasciato di ferro (tavola 321): la soglia è all'origine."""
    m = Piece(321)
    for i in range(4):
        x = -0.6 + i * 0.4
        m.box((0.38, 0.12, 2.3), (x, -0.08, -0.95), "wood_salt_scuro", bevel=0.02)
    for x in (-0.82, 0.82):
        for k in range(3):
            m.box((0.14, 0.24, 2.3 - 0.02 * k), (x, 0.1 + k * 0.25, -0.95), "wood_salt", bevel=0.025, jitter=0.01)
        for z in (-0.15, -0.95, -1.75):
            m.box((0.19, 0.86, 0.1), (x, 0.33, z), "iron_worn_nero", bevel=0.01)
            for y in (0.0, 0.35, 0.65):
                m.cylinder(0.035, 0.05, (x * 1.12, y, z), "iron_worn_ruggine", "x", 6)
        m.beam((x, -0.3, -2.1), (x, -0.3, 0.1), 0.2, 0.24, "wood_salt_scuro")
        m.beam((x, -1.55, -1.95), (x, -0.4, -0.45), 0.18, 0.2, "wood_salt_scuro")
        m.beam((x, -1.7, -2.02), (x, -0.2, -2.02), 0.2, 0.18, "wood_salt_scuro")
    m.box((2.2, 0.2, 0.5), (0, 1.35, -1.95), "wood_salt_scuro", bevel=0.04)
    for x in (-0.95, 0.95):
        m.beam((x, -0.2, -2.02), (x, 1.3, -2.02), 0.18, 0.18, "wood_salt_scuro")
    m.card(((-0.72, 0.06, -1.9), (0.72, 0.06, -1.9), (0.72, 0.06, 0.2), (-0.72, 0.06, 0.2))[::-1], "water")
    for k in range(9):
        moss_clump(m, (m.random.uniform(-1.0, 1.0), 1.45, -1.95 + m.random.uniform(-0.2, 0.2)), 0.22)
    return m


def stone_spout():
    """La bocca di pietra dello scarico sul retro (tavola 323, quarta vista)."""
    m = Piece(12)
    for x in (-0.85, 0.85):
        for k in range(4):
            stone(m, (0.55, 0.48, 1.6), (x, -0.2 + k * 0.5, -0.5), None, k == 0)
    stone(m, (2.5, 0.5, 1.7), (0, 1.8, -0.5), None, True)
    stone(m, (1.9, 0.4, 1.9), (0, -0.3, -0.35), None, True)
    m.box((1.2, 1.55, 0.2), (0, 0.75, -0.9), "dark", bevel=0.0)
    for i in range(4):
        m.beam((-0.45 + i * 0.3, 0.0, -0.3), (-0.45 + i * 0.3, 1.55, -0.3), 0.07, 0.07, "iron_worn_nero")
    for k in range(12):
        moss_clump(m, (m.random.uniform(-1.2, 1.2), 2.05, m.random.uniform(-1.0, 0.2)), 0.3)
    for x in (-1.1, -0.6, 0.7, 1.15):
        ivy_fall(m, (x, 1.7, 0.4), (0, 0, 1), 1.6, 0.6)
    return m


def wheel_arch():
    """La ruota dello scarico sotto il grande arco a saracinesca (tavola 321)."""
    m = Piece(13)
    r = m.random
    arch(m, (0, -0.8, 0), 6.0, 2.6, 1.6, 0.0, 0.85)
    arch(m, (0, -0.8, 0.45), 6.9, 2.4, 0.6, 0.0, 0.4)
    m.box((6.2, 6.4, 0.2), (0, 2.0, -2.3), "dark", bevel=0.0)
    for side in (-1, 1):
        wall(m, (side * 4.2 - 0.55, -0.1), (side * 4.2 + 0.55, -0.1), -1.0, 5.4, 1.2, 0.54, 0.6, False)
    for i in range(15):
        x = -2.8 + i * 0.4
        high = 1.8 + math.sqrt(max(3.0 ** 2 - x * x, 0.0))
        m.beam((x, -0.4, -0.55), (x, high, -0.55), 0.09, 0.09, "iron_worn_nero")
    for y in (1.0, 2.4, 3.8):
        m.beam((-2.9, y, -0.52), (2.9, y, -0.52), 0.11, 0.11, "iron_worn_nero")
    hub = Vector((0.3, 1.0, 0.75))
    for dz in (-0.35, 0.35):
        for i in range(24):
            a, b = math.tau * i / 24, math.tau * (i + 1) / 24
            m.beam(hub + Vector((math.cos(a) * 2.2, math.sin(a) * 2.2, dz)),
                   hub + Vector((math.cos(b) * 2.2, math.sin(b) * 2.2, dz)), 0.14, 0.3, "wood_salt_scuro")
        for i in range(8):
            a = math.tau * i / 8 + 0.2
            m.beam(hub + Vector((0, 0, dz)), hub + Vector((math.cos(a) * 2.2, math.sin(a) * 2.2, dz)),
                   0.16, 0.2, "wood_salt")
    for i in range(24):
        a = math.tau * i / 24
        m.box((0.34, 0.2, 0.95), hub + Vector((math.cos(a) * 2.42, math.sin(a) * 2.42, 0)), "wood_salt",
              Matrix.Rotation(a, 3, "Z"), bevel=0.04)
    m.cylinder(0.42, 1.3, hub, "iron_worn_nero", "z", 14, bevel=0.06)
    m.cylinder(0.16, 2.6, hub, "iron_worn_ruggine", "z", 10)
    for k in range(70):
        a = math.pi * r.random()
        moss_clump(m, (math.cos(a) * r.uniform(3.6, 4.6), 1.8 + math.sin(a) * r.uniform(3.6, 4.4), 0.5),
                   r.uniform(0.25, 0.6))
    for k in range(16):
        x = r.uniform(-4.5, 4.5)
        ivy_fall(m, (x, 1.8 + math.sqrt(max(4.0 ** 2 - x * x, 0.2)), 0.85), (0, 0, 1), r.uniform(0.6, 2.2), 0.8)
    for i in range(18):
        column(m, (r.choice((-1, 1)) * r.uniform(3.6, 6.0), r.uniform(-2.5, -0.6)), r.uniform(0.9, 1.6), 1.1, -2.0,
               r.uniform(3.0, 7.5), (0, -0.5), 6, "crag", "moss", i)
    for i in range(8):
        column(m, (-3.4 + i, -1.8), 1.2, 1.3, 5.0, r.uniform(6.4, 7.6), (0, -0.6), 6, "crag", "moss", i + 30)
    planks(m, 2.4, 6.6, 0.6, 2.4, 0.55)
    for x, z in ((2.5, 2.3), (4.6, 2.3), (6.6, 2.3), (6.6, 0.7)):
        pile(m, x, z, 1.2)
    lantern(m, (4.9, 1.7, 0.6))
    return m


def mooring_ring():
    """Anello di ferro nella roccia con la cima che scende nell'acqua (tavola 321)."""
    m = Piece(14)
    m.box((0.62, 0.7, 0.14), (0, 0, 0), "iron_worn_nero", bevel=0.04)
    for x in (-0.22, 0.22):
        for y in (-0.26, 0.26):
            m.cylinder(0.05, 0.08, (x, y, 0.09), "iron_worn_ruggine", "z", 6)
    m.ring(0.12, 0.05, (0, -0.02, 0.14), "iron_worn_nero", "x", 10, 6)
    m.ring(0.36, 0.07, (0, -0.42, 0.22), "iron_worn_ruggine", "z", 20, 7)
    points = [Vector((0, -0.78, 0.24)), Vector((0.08, -1.4, 0.34)), Vector((0.02, -2.1, 0.5)),
              Vector((-0.18, -2.6, 0.9)), Vector((-0.5, -2.9, 1.5))]
    for a, b in zip(points, points[1:]):
        m.beam(a, b, 0.11, 0.11, "rope", 0.02)
    for k in range(4):
        m.ring(0.11, 0.045, (0, -0.8 - k * 0.07, 0.24), "rope", "y", 10, 5)
    return m


# --------------------------------------------------------------------------- cortile
def stall():
    """Tettoia di tela col banco da lavoro e le ceste (tavola 323)."""
    m = Piece(16)
    r = m.random
    for x in (-1.9, 1.9):
        for z, high in ((-1.1, 2.9), (1.1, 2.25)):
            m.beam((x, 0, z), (x, high, z), 0.14, 0.14, "wood_salt_scuro")
        m.beam((x, 2.85, -1.1), (x, 2.2, 1.1), 0.09, 0.09, "wood_salt_scuro")
    for i in range(14):
        xa, xb = -2.15 + i * 4.3 / 14, -2.15 + (i + 1) * 4.3 / 14
        sag = -0.09 * abs(math.sin(i / 14 * math.pi * 3))
        m.card(((xa, 2.22 + sag, 1.35), (xb, 2.22 + sag, 1.35), (xb, 3.0, -1.3), (xa, 3.0, -1.3)), "plaster",
               ((xa / 2, 0), (xb / 2, 0), (xb / 2, 1.3), (xa / 2, 1.3)))
        m.card(((xa, 2.22 + sag, 1.35), ((xa + xb) / 2, 1.95 + (0.08 if i % 2 else 0), 1.37),
                (xb, 2.22 + sag, 1.35)), "plaster", ((0, 0), (0.1, 0.1), (0.2, 0)))
    m.box((3.2, 0.12, 0.95), (0, 0.95, 0.2), "wood_salt", bevel=0.03)
    for x in (-1.4, 1.4):
        for z in (-0.15, 0.55):
            m.beam((x, 0, z), (x, 0.92, z), 0.12, 0.12, "wood_salt_scuro")
    for i in range(14):
        x = -1.45 + i * 0.22
        kind = r.randint(0, 2)
        if kind == 0:
            m.cylinder(r.uniform(0.07, 0.12), r.uniform(0.15, 0.3), (x, 1.14, r.uniform(-0.05, 0.45)),
                       "cloth_rust", "y", 8, 0.7)
        elif kind == 1:
            m.box((0.2, 0.14, 0.26), (x, 1.08, r.uniform(-0.05, 0.45)), "cloth_sage", turn(r.uniform(-1, 1)),
                  bevel=0.05)
        else:
            m.cylinder(0.09, 0.06, (x, 1.05, r.uniform(-0.05, 0.45)), "iron_worn_ruggine", "y", 10)
    for x, z in ((-1.5, -0.7), (-0.8, -0.85), (1.4, -0.7)):
        m.cylinder(0.3, 0.45, (x, 0.23, z), "rope", "y", 10, 1.25, 0.04)
        for k in range(5):
            moss_clump(m, (x + r.uniform(-0.18, 0.18), 0.5, z + r.uniform(-0.18, 0.18)), 0.12)
    return m


# --------------------------------------------------------------------------- alberi e canne
def dead_tree(seed, tall):
    """Il tronco morto e contorto delle tavole, coi moncherini e le barbe di muschio."""
    m = Piece(seed)
    r = m.random
    trunk = crooked(m, (0, -1.0, 0), (r.uniform(-0.25, 0.25), 1.0, r.uniform(-0.25, 0.25)), tall, 8, 0.3)
    limb(m, trunk, tall * 0.075, 0.04, "bark_dead", 9)
    for i in range(5):
        a = math.tau * i / 5 + r.uniform(-0.3, 0.3)
        limb(m, [trunk[1], trunk[0] + Vector((math.cos(a) * 1.4, 0.2, math.sin(a) * 1.4)) * tall * 0.1,
                 trunk[0] + Vector((math.cos(a) * 2.8, -0.5, math.sin(a) * 2.8)) * tall * 0.1],
             tall * 0.035, 0.02, "bark_dead", 6)
    for i in range(7):
        a = r.uniform(0, math.tau)
        k = r.randint(3, 7)
        points = crooked(m, trunk[k], (math.cos(a), r.uniform(0.2, 1.2), math.sin(a)), tall * r.uniform(0.2, 0.4), 5,
                         0.45)
        limb(m, points, tall * 0.022, 0.012, "bark_dead", 5)
        twig = crooked(m, points[2], (math.cos(a + 1.5), 0.6, math.sin(a + 1.5)), tall * 0.13, 3, 0.5)
        limb(m, twig, tall * 0.008, 0.008, "bark_dead", 3)
        for p in points[2:4]:
            hanging(m, p, r.uniform(0.5, 1.6), r.uniform(0.25, 0.45), sway=0.1)
    return m


def cattails():
    """Ciuffo di tife e canne: tre carte incrociate (si ripete a centinaia)."""
    m = Piece(21)
    for k in range(5):
        a = math.pi * k / 5
        at = Vector((math.sin(k * 2.4) * 0.45, -0.25, math.cos(k * 2.4) * 0.45))
        side = Vector((math.cos(a), 0, math.sin(a))) * 0.6
        high = 2.3 - 0.22 * (k % 3)
        m.card((at - side, at + side, at + side + UP * high, at - side + UP * high), "cattail")
    return m


MODELS = {
    "out_crag": crag, "out_castle": castle, "out_gatehouse": gatehouse, "out_causeway": causeway,
    "out_banner_post": banner_post, "out_barge": barge,
    "out_rowboat": rowboat, "out_spout": spout, "out_stone_spout": stone_spout, "out_wheel_arch": wheel_arch,
    "out_mooring_ring": mooring_ring, "out_stall": stall,
    "out_dead_a": lambda: dead_tree(61, 12.0),
    "out_dead_b": lambda: dead_tree(67, 8.5), "out_cattails": cattails,
}


# --------------------------------------------------------------------------- carte dipinte
def paint_cards():
    """Le tre carte con trasparenza: ciocca di salice, ciuffo d'edera, tife."""
    from PIL import Image, ImageDraw

    r = random.Random(3)
    ink = (38, 40, 30, 255)

    def leaf(draw, x, y, angle, long, wide, colour):
        dx, dy = math.cos(angle), math.sin(angle)
        points = []
        for t, w in ((0, 0), (0.25, 0.8), (0.55, 1.0), (0.8, 0.6), (1, 0), (0.8, -0.6), (0.55, -1.0), (0.25, -0.8)):
            points.append((x + dx * long * t - dy * wide * w, y + dy * long * t + dx * wide * w))
        draw.polygon(points, fill=colour, outline=ink)

    def green(base, k):
        return tuple(min(int(c * k), 255) for c in base) + (255,)

    willow_card = Image.new("RGBA", (512, 2048), (100, 110, 60, 0))
    d = ImageDraw.Draw(willow_card)
    for stem in range(6):
        x = 50 + stem * 82 + r.uniform(-20, 20)
        end = r.uniform(1300, 2020)
        phase = r.uniform(0, 6)
        y = 0.0
        path = []
        while y < end:
            path.append((x + math.sin(y * 0.006 + phase) * 24, y))
            y += 24
        d.line(path, fill=(92, 88, 50, 255), width=6)
        for px, py in path:
            for side in (-1, 1):
                base = r.choice(((112, 128, 62), (134, 146, 70), (88, 108, 60), (154, 156, 82)))
                leaf(d, px, py + r.uniform(-10, 10), math.pi / 2 - side * r.uniform(0.25, 0.75),
                     r.uniform(52, 90), r.uniform(7, 12), green(base, r.uniform(0.85, 1.12)))
    ivy = Image.new("RGBA", (1024, 1024), (90, 105, 50, 0))
    d = ImageDraw.Draw(ivy)
    for _ in range(420):
        a, rad = r.uniform(0, math.tau), 440 * r.random() ** 0.7
        x, y = 512 + math.cos(a) * rad * 0.9, 512 + math.sin(a) * rad
        base = r.choice(((86, 112, 52), (112, 134, 58), (66, 90, 50), (140, 150, 68)))
        leaf(d, x, y, math.pi / 2 + r.uniform(-1.3, 1.3), r.uniform(46, 82), r.uniform(20, 34),
             green(base, r.uniform(0.85, 1.15) * (1.08 - y / 3000)))
    cat = Image.new("RGBA", (512, 1024), (110, 115, 65, 0))
    d = ImageDraw.Draw(cat)
    for _ in range(46):
        x = r.uniform(120, 392)
        top = (x + r.uniform(-150, 150), r.uniform(90, 650))
        mid = ((x + top[0]) / 2 + r.uniform(-30, 30), (1024 + top[1]) / 2 - 60)
        colour = green(r.choice(((106, 118, 62), (132, 130, 70), (84, 98, 58), (150, 134, 80))), r.uniform(0.8, 1.15))
        d.polygon([(x - 9, 1024), (mid[0] - 7, mid[1]), top, (mid[0] + 7, mid[1]), (x + 9, 1024)],
                  fill=colour, outline=ink)
    for _ in range(9):
        x = r.uniform(110, 400)
        y = r.uniform(60, 420)
        d.line([(x, y - 45), (x, y + 10), (256 + (x - 256) * 0.4, 1024)], fill=(116, 108, 62, 255), width=6)
        d.rounded_rectangle([x - 13, y, x + 13, y + 130], 13, fill=(96, 62, 40, 255), outline=ink, width=3)
    for name, image in (("willow", willow_card), ("ivy", ivy), ("cattail", cat)):
        image.save(os.path.join(TEXTURES, "sentina_%s.png" % name))


if __name__ == "__main__":
    import sentina_exterior_layout

    wanted = sys.argv[2:] or list(MODELS)
    if not sys.argv[2:]:
        paint_cards()
        sentina_exterior_layout.write(LAYOUT)
    for name in wanted:
        if name == "layout":
            sentina_exterior_layout.write(LAYOUT)
        elif name == "cards":
            paint_cards()
        else:
            MODELS[name]().export(name)
