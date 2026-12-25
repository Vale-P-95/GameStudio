"""La sala di sotto (tavole 303, 310, 319) e la sua porta bassa: volta di legno a costoloni, scudi
dipinti nelle cinque fasi, banco del pittore, finestre, camino franato. In Blender e senza crediti.

Uso:  python tools/blender/sentina_sala_di_sotto.py [uscita] [nomi...]
Coordinate come in Godot (x, su, z), metri; a terra, sul filo del muro (fronte +z) per i pezzi a
parete. Le superfici comuni sono solo nomi, vestiti nel gioco da SentinaProps. Gli scudi portano
dentro il GLB la loro pittura (ritagliata dalla tavola 310), con nomi che SentinaProps non tocca.
"""
import math
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from sentina_model import Model, Matrix, Vector, OUT
from sentina_castle import arch, turn
from sentina_rooms_east import snake, drape, cushion, curve, rope, jar

import bpy

PLATE = os.path.join(HERE, "../../assets/art/concept/environments/sentina-wyrmcrest/310-scudi-ridipinti.jpg")
OAK, DARK, MOSS = "wood_salt", "wood_salt_scuro", "wood_salt_muschio"
IRON, RUST = "iron_worn_nero", "iron_worn_ruggine"

# Il contorno degli scudi sulla tavola: (riga, mezza larghezza), in pixel della tavola ridotta a 2000.
OUTLINE = [(214, 0), (225, 55), (240, 97), (260, 136), (280, 163), (320, 169), (400, 173), (480, 172),
           (560, 163), (640, 140), (700, 108), (735, 87), (765, 55), (790, 24), (803, 0)]
CENTRES = {1: 245.5, 2: 631.0, 3: 1013.5, 4: 1389.5, 5: 1765.0}
TOP, BOTTOM, HALF = 214, 803, 174
TALL = 1.36
_pictures = {}


def half_at(y):
    for (y0, a), (y1, b) in zip(OUTLINE, OUTLINE[1:]):
        if y0 <= y <= y1:
            return a + (b - a) * (y - y0) / (y1 - y0)
    return 0.0


def picture(stage):
    """Il dipinto di uno scudo, ritagliato dalla tavola; la punta coperta dal cavalletto è ridipinta."""
    if stage not in _pictures:
        from PIL import Image, ImageEnhance
        plate = Image.open(PLATE).convert("RGB")
        k = plate.width / 2000.0
        cx = CENTRES[stage]
        crop = plate.crop((round((cx - HALF) * k), round(TOP * k), round((cx + HALF) * k), round(BOTTOM * k)))
        for row in range(int((736 - TOP) * k), crop.height):
            y = TOP + row / k
            src = int((722 - (y - 736) * 0.6 - TOP) * k)
            wide, full = half_at(722 - (y - 736) * 0.6), max(half_at(y), 2.0)
            line = crop.crop((int((HALF - wide) * k), src, int((HALF + wide) * k), src + 1))
            line = line.resize((max(int(2 * full * k), 1), 1), Image.BILINEAR)
            crop.paste(line, (int((HALF - full) * k), row))
        # Un filo più luminosa e viva: la sala è buia e il dipinto si deve leggere.
        crop = ImageEnhance.Brightness(ImageEnhance.Color(crop).enhance(1.12)).enhance(1.08)
        path = os.path.join(tempfile.mkdtemp(), f"sotto_scudo_{stage}.jpg")
        crop.save(path, quality=90)
        _pictures[stage] = path
    return _pictures[stage]


class Painted(Model):
    """Un Model che porta anche materiali con la loro immagine (o un colore luminoso) nel GLB."""

    def __init__(self, seed):
        super().__init__(seed)
        self.images, self.lit = {}, {}

    def face(self, points, uvs, name):
        face = self.mesh.faces.new([self.mesh.verts.new(p) for p in points])
        face.material_index = self.slot(name)
        face.smooth = True
        for loop, uv in zip(face.loops, uvs):
            loop[self.uv].uv = uv

    def export(self, name):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        for v in self.mesh.verts:
            v.co = Vector((v.co.x, -v.co.z, v.co.y))
        mesh = bpy.data.meshes.new(name)
        self.mesh.to_mesh(mesh)
        for surface in self.names:
            paint = bpy.data.materials.new(surface)
            if surface in self.images or surface in self.lit:
                paint.use_nodes = True
                nodes = paint.node_tree.nodes
                shade = nodes["Principled BSDF"]
                shade.inputs["Roughness"].default_value = 0.75
                if surface in self.images:
                    image = nodes.new("ShaderNodeTexImage")
                    image.image = bpy.data.images.load(self.images[surface])
                    image.image.pack()
                    image.extension = "EXTEND"
                    paint.node_tree.links.new(image.outputs["Color"], shade.inputs["Base Color"])
                    # Un velo di luce propria: il dipinto resta leggibile lontano dalle lanterne.
                    paint.node_tree.links.new(image.outputs["Color"], shade.inputs["Emission Color"])
                    shade.inputs["Emission Strength"].default_value = 0.12
                else:
                    color, power = self.lit[surface]
                    shade.inputs["Base Color"].default_value = (*color, 1.0)
                    shade.inputs["Emission Color"].default_value = (*color, 1.0)
                    shade.inputs["Emission Strength"].default_value = power
            mesh.materials.append(paint)
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.scene.collection.objects.link(obj)
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.shade_auto_smooth(angle=math.radians(50))
        os.makedirs(OUT, exist_ok=True)
        bpy.ops.export_scene.gltf(filepath=f"{OUT}/{name}.glb", export_format="GLB",
                                  use_selection=True, export_apply=True, export_animations=False)
        print(name, sum(len(p.vertices) - 2 for p in mesh.polygons), "tri")


# ------------------------------------------------------------------------------------------ scudi

def shield(m, stage, at=(0, 0, 0), basis=None, size=1.0, studs=True):
    """Scudo del casato: origine al centro, sul retro, fronte +z."""
    name = f"sotto_scudo_{stage}"
    m.images[name] = picture(stage)
    place = Matrix.Translation(Vector(at)) @ (basis or Matrix.Identity(3)).to_4x4()
    unit = TALL * size / (BOTTOM - TOP)
    rows = [y for y, _ in OUTLINE]
    # Giro antiorario visto di fronte: giù a sinistra, su a destra.
    ring = [(-half_at(y), y) for y in rows[:-1]] + [(0.0, BOTTOM)] + [(half_at(y), y) for y in rows[-2:0:-1]]

    def point(x, y, z):
        return place @ Vector((x * unit, ((TOP + BOTTOM) / 2 - y) * unit, z))

    def uv(x, y):
        return (0.5 + x * 0.985 / (2 * HALF), 1.0 - ((y - TOP) / (BOTTOM - TOP) * 0.99 + 0.005))

    middle = (0.0, 470.0)
    for a, b in zip(ring, ring[1:] + ring[:1]):
        inner_a = (a[0] * 0.55, middle[1] + (a[1] - middle[1]) * 0.55)
        inner_b = (b[0] * 0.55, middle[1] + (b[1] - middle[1]) * 0.55)
        # Fronte leggermente bombato.
        m.face([point(*a, 0.045), point(*b, 0.045), point(*inner_b, 0.085), point(*inner_a, 0.085)],
               [uv(*a), uv(*b), uv(*inner_b), uv(*inner_a)], name)
        m.face([point(*inner_a, 0.085), point(*inner_b, 0.085), point(*middle, 0.095)],
               [uv(*inner_a), uv(*inner_b), uv(*middle)], name)
        flat = [(0, 0), (1, 0), (1, 0.05), (0, 0.05)]
        m.face([point(*a, 0.0), point(*b, 0.0), point(*b, 0.045), point(*a, 0.045)], flat, DARK)
        m.face([point(*b, 0.0), point(*a, 0.0), point(*middle, 0.0)], flat[:3], DARK)
    if studs:
        for a, b in zip(ring, ring[1:] + ring[:1]):
            p, q = point(a[0] * 0.985, a[1], 0.05), point(b[0] * 0.985, b[1], 0.05)
            m.beam(p, q, 0.022 * size, 0.022 * size, IRON, bevel=0.0)


def shield_model(stage):
    m = Painted(3200 + stage)
    shield(m, stage)
    # La staffa di ferro da cui pende.
    m.box((0.05, 0.12, 0.05), (0, TALL / 2 + 0.03, 0.02), IRON, bevel=0.0)
    return m


def shield_rail():
    """Rastrelliera a muro (4 m): montanti, correnti dietro gli scudi, mensola sotto di essi."""
    m = Painted(3210)
    for y in (1.35, 2.75):
        m.box((4.1, 0.11, 0.08), (0, y, 0.05), DARK, bevel=0.02)
    for x in (-2.02, 2.02):
        m.box((0.14, 3.2, 0.11), (x, 1.6, 0.06), DARK, bevel=0.03)
        m.box((0.24, 0.22, 0.32), (x, 0.11, 0.16), "ashlar_moss", bevel=0.05)
    m.box((4.1, 0.07, 0.34), (0, 0.22, 0.18), MOSS, bevel=0.015)
    for x in (-1.3, 0.0, 1.3):
        m.beam((x, 0.0, 0.02), (x, 0.2, 0.28), 0.09, 0.09, DARK)
    for x in (-1.5, -0.5, 0.5, 1.5):
        m.cylinder(0.03, 0.14, (x, 3.12, 0.1), OAK, "z", 6, bevel=0.0)
    for x in (-1.7, -0.6, 1.25):
        cushion(m, (x, 2.82, 0.08), 0.35, 0.1)
        drape(m, x + 0.55, 1.3, 0.1, m.random.uniform(0.3, 0.9), 0.09)
    return m


def shield_stand():
    """Cavalletto a terra con tre scudi appoggiati, in primo piano nella tavola 303."""
    m = Painted(3211)
    lean = Matrix.Rotation(-0.2, 3, "X")
    for x, stage, roll in ((-0.62, 5, 0.05), (0.22, 3, -0.04), (0.98, 4, 0.09)):
        shield(m, stage, (x, 0.82, 0.3), lean @ Matrix.Rotation(roll, 3, "Z"), 0.85)
    m.box((2.6, 0.1, 0.18), (0.18, 0.24, 0.42), DARK, bevel=0.025)
    m.box((2.5, 0.08, 0.1), (0.18, 0.98, 0.16), DARK, bevel=0.02)
    for x in (-1.1, 1.45):
        m.beam((x, 0.0, 0.58), (x, 1.15, 0.12), 0.1, 0.1, DARK)
        m.beam((x, 0.0, 0.0), (x, 0.95, 0.14), 0.09, 0.09, OAK)
    cushion(m, (-0.3, 0.3, 0.46), 0.7)
    return m


# ------------------------------------------------------------------------------------------ banco

def pot(m, x, y, z, size=1.0, paint="cloth_sage"):
    """Barattolo di vetro: colore, spalla, collo e tappo di sughero."""
    m.cylinder(0.085 * size, 0.16 * size, (x, y + 0.08 * size, z), paint, "y", 12, 1.0, 0.012)
    m.cylinder(0.085 * size, 0.04 * size, (x, y + 0.18 * size, z), paint, "y", 12, 0.65, 0.0)
    m.ring(0.058 * size, 0.012 * size, (x, y + 0.205 * size, z), "plaster", "y", 10, 4)
    m.cylinder(0.05 * size, 0.06 * size, (x, y + 0.23 * size, z), OAK, "y", 8, 1.05, 0.006)


def brush(m, a, b, tint="thatch"):
    a, b = Vector(a), Vector(b)
    step = (b - a).normalized()
    m.beam(a, b, 0.018, 0.018, OAK, bevel=0.0)
    m.beam(b, b + step * 0.04, 0.026, 0.02, IRON, bevel=0.0)
    m.beam(b + step * 0.04, b + step * 0.1, 0.036, 0.02, tint, bevel=0.006)


def paint_bench():
    m = Painted(3220)
    r = m.random
    top = 0.945
    for i in range(3):
        m.box((2.3, 0.09, 0.3), (0, 0.9, -0.31 + i * 0.31), OAK if i != 1 else DARK, bevel=0.016)
    for x in (-0.95, 0.95):
        for z in (-0.3, 0.3):
            m.beam((x * 1.08, 0.0, z * 1.2), (x, 0.86, z), 0.11, 0.11, DARK)
        m.box((0.08, 0.08, 0.66), (x, 0.3, 0), OAK)
    m.box((2.0, 0.07, 0.5), (0, 0.33, 0), OAK)
    m.box((2.1, 0.12, 0.05), (0, 0.8, 0.44), DARK, bevel=0.012)
    for x, z, s, c in ((-1.02, -0.26, 1.25, "cloth_sage"), (-0.82, -0.3, 1.1, "leaf"), (-0.64, -0.24, 1.0, "cloth_rust")):
        pot(m, x, top, z, s, c)
    # Tavolozza con i grumi di colore.
    m.cylinder(0.2, 0.022, (-0.76, top + 0.012, 0.16), OAK, "y", 20, bevel=0.005)
    for k, c in enumerate(("cloth_sage", "leaf", "cloth_rust", "plaster", "thatch", "dark", "cloth_sage")):
        a = k * 0.82
        m.cylinder(r.uniform(0.025, 0.042), 0.016, (-0.76 + math.cos(a) * 0.12, top + 0.03, 0.16 + math.sin(a) * 0.12),
                   c, "y", 8, 0.5, 0.0)
    # Stracci macchiati, pennelli in fila, ciotola.
    for k in range(4):
        m.box((0.3 - k * 0.03, 0.018, 0.2), (-0.44 + k * 0.012, top + 0.01 + k * 0.016, 0.02 + k * 0.01), "plaster",
              turn(0.35 + r.uniform(-0.12, 0.12)), bevel=0.006)
    for k in range(5):
        x = -0.34 + k * 0.055
        brush(m, (x, top + 0.012, 0.4), (x + 0.2, top + 0.012, 0.12), "thatch" if k % 2 else "leaf")
    m.cylinder(0.1, 0.05, (0.06, top + 0.025, 0.3), DARK, "y", 14, 1.15, 0.008)
    m.cylinder(0.085, 0.012, (0.06, top + 0.052, 0.3), "leaf", "y", 14, 1.0, 0.0)
    # Lo scudo in lavorazione, steso di piatto: la mano nuova raschiata a metà, con il raschietto.
    flat = turn(math.pi / 2 + 0.14) @ Matrix.Rotation(-math.pi / 2, 3, "X")
    shield(m, 2, (0.5, top, -0.04), flat, 0.72)
    m.beam((0.3, top + 0.09, 0.3), (0.52, top + 0.09, 0.14), 0.05, 0.04, OAK, bevel=0.012)
    m.box((0.17, 0.008, 0.13), (0.59, top + 0.086, 0.09), IRON, turn(0.62), bevel=0.0)
    for _ in range(14):
        m.box((r.uniform(0.02, 0.06), 0.008, r.uniform(0.02, 0.05)),
              (r.uniform(-0.1, 1.05), top + 0.004, r.uniform(-0.4, 0.4)), "cloth_sage", turn(r.uniform(0, 3)), bevel=0.0)
    # Vaso di pennelli dritti.
    m.cylinder(0.1, 0.16, (1.0, top + 0.08, -0.24), RUST, "y", 12, 0.85, 0.012)
    for k in range(7):
        lean = (k - 3) * 0.032
        brush(m, (1.0 + lean * 0.3, top + 0.1, -0.24 + (k % 3 - 1) * 0.03),
              (1.0 + lean * 1.8, top + 0.3 + (k % 2) * 0.03, -0.24 + (k % 3 - 1) * 0.08),
              ("thatch", "leaf", "cloth_rust")[k % 3])
    # Straccio che pende dal bordo, barattoli sul ripiano.
    m.box((0.34, 0.45, 0.03), (0.88, 0.72, 0.485), "cloth_sage", bevel=0.012)
    m.box((0.34, 0.03, 0.2), (0.88, top + 0.012, 0.37), "cloth_sage", bevel=0.01)
    for x, z, s in ((-0.7, 0.05, 1.3), (-0.45, -0.08, 1.05), (0.3, 0.12, 1.2), (0.65, -0.1, 0.9)):
        pot(m, x, 0.365, z, s)
    # La cassetta bassa con i barattoli grandi, davanti (tavola 303).
    for i in range(3):
        m.box((0.95, 0.06, 0.17), (-0.75, 0.2, 0.55 + i * 0.18), OAK if i != 1 else MOSS, bevel=0.012)
    for x in (-1.18, -0.32):
        m.box((0.08, 0.18, 0.56), (x, 0.09, 0.73), DARK)
    for x, z, s in ((-1.05, 0.6, 1.7), (-0.82, 0.82, 1.5), (-0.55, 0.62, 1.9), (-0.38, 0.84, 1.4)):
        pot(m, x, 0.23, z, s)
    # Sgabello.
    m.cylinder(0.23, 0.08, (1.5, 0.55, 0.3), OAK, "y", 16, bevel=0.016)
    for i in range(3):
        a = math.tau * i / 3
        m.beam((1.5 + math.sin(a) * 0.22, 0, 0.3 + math.cos(a) * 0.22),
               (1.5 + math.sin(a) * 0.1, 0.52, 0.3 + math.cos(a) * 0.1), 0.065, 0.065, DARK)
    m.ring(0.16, 0.018, (1.5, 0.22, 0.3), DARK, "y", 9, 4)
    return m


# ------------------------------------------------------------------------------------------ volta

SPAN, SPRING, CROWN = 4.69, 2.72, 3.97


def bow(t, spring=SPRING, crown=CROWN, half=SPAN, power=0.62):
    """Punto del profilo della volta: t da 0 (muro -z) a 1 (muro +z), leggermente a sesto acuto."""
    lift = max(math.sin(math.pi * t), 0.0) ** power
    return (-math.cos(math.pi * t) * half, spring + lift * (crown - spring))


def vault_boards():
    """Il tavolato curvo (21,4 m lungo x, origine a terra in mezzo alla sala) con gli arcarecci."""
    m = Painted(3230)
    n, long = 30, 21.4
    for i in range(n):
        (z0, y0), (z1, y1) = bow(i / n), bow((i + 1) / n)
        run = Vector((0, y1 - y0, z1 - z0))
        x_axis = Vector((1, 0, 0))
        along = run.normalized()
        up = along.cross(x_axis)
        basis = Matrix((x_axis, up, along)).transposed()
        sink = 0.012 * (i % 3)
        for x0, x1 in ((-long / 2, -long / 2 + 5.0 + (i * 37 % 11)), (-long / 2 + 5.0 + (i * 37 % 11), long / 2)):
            m.box((x1 - x0 - 0.02, 0.05, run.length * 0.975),
                  ((x0 + x1) / 2, (y0 + y1) / 2 + 0.05 + sink, (z0 + z1) / 2), DARK, basis, bevel=0.0)
        m.box((long, 0.02, run.length * 1.05), (0, (y0 + y1) / 2 + 0.11, (z0 + z1) / 2), "dark", basis, bevel=0.0)
    for t in (0.14, 0.3, 0.5, 0.7, 0.86):
        z, y = bow(t)
        m.box((long, 0.13, 0.13), (0, y - 0.07, z), DARK, bevel=0.02)
    for z in (-SPAN + 0.07, SPAN - 0.07):
        m.box((long, 0.2, 0.15), (0, SPRING - 0.06, z), DARK, bevel=0.025)
    r = m.random
    for _ in range(70):
        z, y = bow(r.choice((0.14, 0.3, 0.5, 0.7, 0.86)))
        x = r.uniform(-10.4, 10.4)
        if r.random() < 0.45:
            cushion(m, (x, y - 0.14, z), r.uniform(0.2, 0.55), 0.1)
        else:  # gocce e filacce che pendono
            m.box((0.014, r.uniform(0.08, 0.3), 0.014), (x, y - 0.24, z), "plaster" if r.random() < 0.3 else "leaf",
                  bevel=0.0)
    return m


def rib(posts=True):
    """Costolone ad arco con catena alta, monaco, saette e controventi (lungo x locale, turn 90)."""
    m = Painted(3240 + int(posts))
    n = 16
    pts = [(bow(i / n)[0], bow(i / n)[1] - 0.14, 0) for i in range(n + 1)]
    pts = [(p[0] * 0.985, p[1], 0) for p in pts]
    curve(m, pts, 0.22, 0.26, DARK, 0.035)
    inner = [(p[0] * 0.965, p[1] - 0.16 - 0.1 * math.sin(math.pi * i / n), 0) for i, p in enumerate(pts)]
    curve(m, inner[1:-1], 0.09, 0.15, OAK, 0.018)
    collar = 3.5
    reach = SPAN * 0.66
    m.box((reach * 2, 0.15, 0.18), (0, collar, 0), DARK, bevel=0.025)
    m.box((0.15, CROWN - collar - 0.1, 0.16), (0, (CROWN + collar) / 2 - 0.1, 0), DARK, bevel=0.02)
    for side in (-1.0, 1.0):
        m.beam((0, collar + 0.02, 0), (side * 1.5, bow(0.34)[1] - 0.16, 0), 0.1, 0.11, DARK)
        m.beam((side * 1.6, collar, 0), (side * 2.9, bow(0.22)[1] - 0.16, 0), 0.1, 0.11, DARK)
        m.beam((side * 1.6, collar, 0), (side * 0.6, bow(0.45)[1] - 0.16, 0), 0.09, 0.1, DARK)
        foot = side * (SPAN - 0.09)
        if posts:
            m.box((0.22, SPRING, 0.2), (foot, SPRING / 2, 0), DARK, bevel=0.04)
            m.box((0.34, 0.32, 0.34), (side * (SPAN - 0.17), 0.16, 0), "ashlar_moss", bevel=0.07)
            curve(m, [(foot - side * 0.05, 1.65, 0), (foot - side * 0.2, 2.35, 0), (foot - side * 0.62, 3.0, 0)],
                  0.12, 0.14, DARK, 0.025)
            cushion(m, (foot - side * 0.12, 2.0, 0), 0.2, 0.2)
        m.box((0.36, 0.2, 0.36), (side * (SPAN - 0.17), SPRING - 0.12, 0), "ashlar", bevel=0.05)
        for axis in (-1.0, 1.0):  # controventi verso le campate vicine
            z, y = bow(0.14)
            m.beam((side * -z, SPRING - 0.55, 0), (side * -z * 0.99, y - 0.1, axis * 0.8), 0.08, 0.09, DARK)
    r = m.random
    for i in (3, 5, 7, 10, 12):
        drape(m, pts[i][0], pts[i][1] - 0.22, 0.0, r.uniform(0.18, 0.4), 0.08)
    return m


# ------------------------------------------------------------------------- finestra, camino, porte

def window():
    """Lancetta stretta con la luce pallida di fuori, strombo di conci, inferriata e muschio."""
    m = Painted(3250)
    m.lit["sotto_cielo"] = ((0.55, 0.72, 0.7), 1.1)
    arch(m, (0, 0, 0.14), 0.52, 0.72, 0.22, 0.0, 0.25)
    pane = [(-0.26, 0), (0.26, 0), (0.26, 0.72)] + [
        (math.cos(math.pi * k / 10) * 0.26, 0.72 + math.sin(math.pi * k / 10) * 0.26) for k in range(1, 10)
    ] + [(-0.26, 0.72)]
    m.face([Vector((x, y, 0.035)) for x, y in pane], [(x, y) for x, y in pane], "sotto_cielo")
    m.box((0.035, 0.98, 0.04), (0, 0.49, 0.07), IRON, bevel=0.0)
    for y in (0.25, 0.52, 0.76):
        m.box((0.52, 0.03, 0.04), (0, y, 0.07), IRON, bevel=0.0)
    m.box((0.98, 0.12, 0.34), (0, -0.07, 0.17), "ashlar_moss", bevel=0.04)
    cushion(m, (-0.2, 0.01, 0.28), 0.4)
    drape(m, 0.34, -0.08, 0.35, 0.7, 0.1)
    return m


def banner(m, at, w=0.8, h=1.3):
    """Stendardo verde a coda di rondine col serpente chiaro."""
    at = Vector(at)
    m.beam(at + Vector((-w / 2 - 0.12, 0, 0.02)), at + Vector((w / 2 + 0.12, 0, 0.02)), 0.06, 0.06, IRON)
    cols, rows = 8, 6
    for i in range(cols):
        x = -w / 2 + (i + 0.5) * w / cols
        long = h * (0.8 + 0.2 * abs(x) / (w / 2))
        for j in range(rows):
            y = -(j + 0.5) * long / rows
            m.box((w / cols * 1.04, long / rows * 1.05, 0.02), at + Vector((x, y, math.sin(x * 7 + y * 2) * 0.025 + 0.04)),
                  "cloth_sage", bevel=0.0)
    body = [at + Vector((math.sin(k / 18 * math.tau * 1.1) * w * 0.2, -h * (0.14 + 0.55 * k / 18), 0.09))
            for k in range(19)]
    snake(m, body, w * 0.09, "plaster")


def pennant():
    m = Painted(3251)
    banner(m, (0, 0, 0.05), 1.1, 2.0)
    return m


def hearth():
    """Il camino spento e franato (tavola 303): la canna sparisce nella volta."""
    m = Painted(3260)
    r = m.random
    m.box((3.2, 0.2, 1.1), (0, 0.1, 0.55), "ashlar_moss", bevel=0.06)
    for x in (-1.25, 1.25):
        for row in range(5):
            m.box((0.5 if row % 2 else 0.62, 0.34, 0.85), (x, 0.37 + row * 0.35, 0.45), "ashlar", bevel=0.07)
        curve(m, [(x * 0.85, 1.35, 0.82), (x * 0.82, 1.68, 0.96), (x * 0.8, 1.82, 1.06)], 0.22, 0.22, "ashlar", 0.05)
    m.box((3.4, 0.2, 1.15), (0, 2.0, 0.55), DARK, bevel=0.05)
    m.box((3.55, 0.07, 1.22), (0, 2.13, 0.56), OAK, bevel=0.02)
    for row in range(6):
        wide = 2.7 - row * 0.2
        m.box((wide, 0.27, 0.72 - row * 0.06), (0, 2.3 + row * 0.265, 0.38 - row * 0.03),
              "ashlar_moss" if row > 3 else "ashlar", bevel=0.06)
    m.box((2.0, 1.75, 0.08), (0, 1.05, 0.05), "dark", bevel=0.0)
    for _ in range(60):
        x, z = r.uniform(-0.95, 0.95), r.uniform(0.15, 1.05)
        s = r.uniform(0.1, 0.32) * (1.1 - abs(x) * 0.5)
        m.box((s, s * 0.7, s), (x, 0.2 + s * 0.3 + max(0, 0.45 - abs(x) * 0.45) * r.random(), z),
              "rock" if r.random() < 0.8 else "turf", turn(r.uniform(0, 3)), bevel=0.035)
    for a, b in (((-0.9, 0.3, 0.9), (0.4, 0.78, 0.3)), ((-0.2, 0.3, 1.02), (0.9, 0.58, 0.45)),
                 ((-1.0, 0.22, 1.15), (-0.2, 0.3, 1.2))):
        m.cylinder(0.01, 0.01, a, DARK, "x", 6, bevel=0.0)
        m.beam(a, b, 0.16, 0.16, DARK, bevel=0.06)
    m.cylinder(0.19, 0.28, (0.72, 0.4, 1.0), IRON, "y", 12, 1.15, 0.05)
    m.ring(0.17, 0.014, (0.72, 0.56, 1.0), IRON, "z", 12, 4)
    for x in (-1.5, -1.22, -0.98, 1.02, 1.4):
        jar(m, x, 2.17, 0.98, r.uniform(0.6, 0.95), "cloth_rust" if x > 1.2 else "cloth_sage")
    for x, y in ((-1.6, 1.9), (-0.7, 1.88), (1.05, 1.9)):
        drape(m, x, y, 1.14, r.uniform(0.3, 0.8))
    banner(m, (0.0, 3.3, 0.8), 0.7, 1.12)
    return m


def door_head():
    """La porta bassa dalla sala: piedritti fuori dal vano di 4 m, ghiera ribassata e testa di serpe."""
    m = Painted(3270)
    for side in (-1.0, 1.0):
        for row in range(6):
            wide = 0.46 if row % 2 else 0.34
            m.box((wide, 0.39, 0.24), (side * (2.02 + wide / 2), 0.2 + row * 0.4, 0.1), "ashlar_moss" if row < 2 else "ashlar",
                  bevel=0.05)
    n = 11
    pts = [(-2.2 + 4.4 * i / n, 2.5 + math.sin(math.pi * i / n) * 0.22, 0.13) for i in range(n + 1)]
    for a, b in zip(pts, pts[1:]):
        m.beam(a, Vector(a).lerp(Vector(b), 0.95), 0.24, 0.3, "ashlar", bevel=0.045)
    m.box((0.36, 0.42, 0.14), (0, 2.76, 0.24), "ashlar", bevel=0.05)
    snake(m, [(0.05 + math.sin(k / 9 * math.tau) * 0.09, 2.92 - k * 0.035, 0.34) for k in range(10)], 0.055, "cloth_sage")
    r = m.random
    for x in (-2.3, -1.4, 1.1, 2.25):
        drape(m, x, 2.52 if abs(x) > 2 else 2.62, 0.29, 0.6 if abs(x) > 2 else 0.22, 0.09)
        cushion(m, (x, 2.72, 0.14), 0.4, 0.15)
    return m


def corridor_brace():
    """Centina nella porta bassa (4 m di luce): solo mensole e arco in alto, niente a terra."""
    m = Painted(3271)
    pts = [(-1.9, 2.35, 0), (-1.5, 2.85, 0), (-0.8, 3.15, 0), (0, 3.25, 0), (0.8, 3.15, 0), (1.5, 2.85, 0), (1.9, 2.35, 0)]
    curve(m, pts, 0.18, 0.22, DARK, 0.035)
    for side in (-1.0, 1.0):
        m.box((0.2, 0.9, 0.2), (side * 1.88, 2.5, 0), DARK, bevel=0.035)
        m.box((0.34, 0.22, 0.3), (side * 1.82, 1.95, 0), "ashlar_moss", bevel=0.06)
        m.beam((side * 1.85, 2.3, 0), (side * 1.25, 2.98, 0), 0.1, 0.12, OAK)
        cushion(m, (side * 1.8, 2.1, 0.05), 0.2, 0.2)
    for x, y in ((-1.3, 2.9), (0.4, 3.1), (1.6, 2.7)):
        drape(m, x, y, 0.05, m.random.uniform(0.2, 0.5), 0.09)
    return m


MODELS = {
    "sotto_shield_1": lambda: shield_model(1), "sotto_shield_2": lambda: shield_model(2),
    "sotto_shield_3": lambda: shield_model(3), "sotto_shield_4": lambda: shield_model(4),
    "sotto_shield_5": lambda: shield_model(5), "sotto_shield_rail": shield_rail,
    "sotto_shield_stand": shield_stand, "sotto_paint_bench": paint_bench, "sotto_vault_boards": vault_boards,
    "sotto_rib": rib, "sotto_rib_door": lambda: rib(False), "sotto_window": window, "sotto_pennant": pennant,
    "sotto_hearth": hearth, "sotto_door_head": door_head, "sotto_corridor_brace": corridor_brace,
}

if __name__ == "__main__":
    for name in sys.argv[2:] or MODELS:
        MODELS[name]().export(name)
