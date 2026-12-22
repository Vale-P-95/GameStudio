"""La fionda di Wren da tenere in mano: impugnatura, due corde intrecciate, tasca di cuoio con il sasso.

Uso:
  blender -b --python build_sling_hand.py -- <out.glb> [--hip] [--res 4096]

Il concept (assets/art/concept/characters/wren/riferimenti-3d/ref_wpn_sling.jpg) e' una tavola con la fionda arrotolata,
il sacchetto e i sassi: va bene sul fianco (wpn_hero_sling.glb), non nel pugno. Qui la stessa fionda e' tesa e carica.
Convenzione delle armi (WeaponVisual): presa nell'origine, la tasca verso +Z di Blender (+Y in glTF).
Ossa SLING-1..4 dall'impugnatura alla tasca, +Y verso la tasca: il gioco le fa oscillare. Mesh separate: SlingBody e
Stone, cosi' il sasso si nasconde quando parte.
Con --hip la stessa fionda e' arrotolata e appesa alla cintura, rigida e senza sasso: origine al passante, verso il
basso -Z di Blender, fuori dal corpo -Y.
"""
import argparse
import math
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("--hip", action="store_true")
ap.add_argument("--res", type=int, default=4096)
args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])

GRIP = (0.021, 0.018)  # semiassi dell'impugnatura: riempie il pugno di Wren (foro di circa 4,5 cm)
GRIP_ENDS = (-0.058, 0.052)
CORD = 0.0052  # raggio della corda
STONE = (0.024, 0.029, 0.024)
CUP = 0.560  # centro del sasso
FORK = 0.448  # dove le corde entrano nella tasca
if args.hip:  # tasca vuota, piegata su se stessa
    STONE = (0.007, 0.012, 0.012)
CURL = 0.30 if args.hip else 0.95  # quanto i bordi della tasca si chiudono sul sasso
JOINTS = (0.050, 0.180, 0.310, 0.440, 0.590)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def lathe(rings, closed_u=True, caps=False):
    """Facce di una griglia di anelli (n, m, 3); uv in metri lungo la superficie."""
    rings = np.asarray(rings, float)
    n, m = rings.shape[:2]
    verts = rings.reshape(-1, 3)
    faces, uvs = [], []
    along = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(rings.mean(1), axis=0), axis=1))])
    if along[-1] < 1e-6:
        along = np.linspace(0, 0.01, n)
    loop = np.linalg.norm(np.diff(np.concatenate([rings, rings[:, :1]], 1), axis=1), axis=2)
    size = loop.sum(1).max() if closed_u else loop[:, :-1].sum(1).max()
    span = m if closed_u else m - 1
    for i in range(n - 1):
        for j in range(span):
            k = (j + 1) % m
            faces.append((i * m + j, i * m + k, (i + 1) * m + k, (i + 1) * m + j))
            a, b = j / span * size, (j + 1) / span * size
            uvs.append(((a, along[i]), (b, along[i]), (b, along[i + 1]), (a, along[i + 1])))
    if caps:
        for i, flip in ((0, True), (n - 1, False)):
            ring = [i * m + j for j in range(m)]
            ring = ring[::-1] if flip else ring
            faces.append(tuple(ring))
            c = rings[i].mean(0)
            r = np.linalg.norm(rings[i] - c, axis=1).mean()
            turn = [(r * math.cos(2 * math.pi * j / m), r * math.sin(2 * math.pi * j / m)) for j in range(m)]
            uvs.append(tuple(turn[::-1] if flip else turn))
    return verts, faces, uvs


parts = []


def add(name, grid, material, **kw):
    verts, faces, uvs = lathe(grid, **kw)
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    layer = me.uv_layers.new(name="UVMap")
    flat = [c for f in uvs for c in f]
    for loop, c in zip(layer.data, flat):
        loop.uv = c
    strip = me.uv_layers.new(name="Along")  # coordinate in metri per i materiali
    for loop, c in zip(strip.data, flat):
        loop.uv = c
    me.materials.append(material)
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    o.select_set(False)
    parts.append(o)
    return o


def smooth_path(points, count):
    """Catmull-Rom con passo uniforme."""
    p = np.asarray(points, float)
    p = np.concatenate([[2 * p[0] - p[1]], p, [2 * p[-1] - p[-2]]])
    out = []
    for i in range(1, len(p) - 2):
        t = np.linspace(0, 1, 60, endpoint=False)[:, None]
        a, b, c, d = p[i - 1:i + 3]
        out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    out = np.concatenate(out + [p[-2:-1]])
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(out, axis=0), axis=1))])
    want = np.linspace(0, s[-1], count)
    return np.stack([np.interp(want, s, out[:, c]) for c in range(3)], 1), s[-1]


def frames(path, up=(0, 1, 0)):
    d = np.gradient(path, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    n = np.array(up, float)
    side = []
    for t in d:
        n = n - t * (n @ t)
        n /= np.linalg.norm(n)
        side.append(n.copy())
    side = np.array(side)
    return d, side, np.cross(d, side)


def tube(path, radius, sides, flat=1.0, up=(0, 1, 0)):
    d, n, b = frames(path, up)
    turn = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    r = np.broadcast_to(np.asarray(radius, float), len(path))[:, None, None]
    return path[:, None] + r * (np.cos(turn)[None, :, None] * n[:, None] + flat * np.sin(turn)[None, :, None] * b[:, None])


def braid(name, points, radius, material, pitch=0.030, up=(0, 1, 0)):
    """Treccia a tre capi lungo il percorso."""
    _, length = smooth_path(points, 50)
    count = max(int(length / pitch * 9), 14)
    path, _ = smooth_path(points, count)
    _, n, b = frames(path, up)
    t = np.linspace(0, length / pitch * 2 * np.pi, count)
    for k in range(3):
        f = t + k * 2 * np.pi / 3
        strand = path + n * (np.sin(f) * radius * 0.56)[:, None] + b * (np.sin(2 * f) * radius * 0.34)[:, None]
        add(f"{name}_{k}", tube(strand, radius * 0.60, 6, 0.85, up), material, caps=True)


# --- materiali: solo procedurali, poi cotti in un'unica mappa ---------------------------------------------------
def srgb(code):
    c = [int(code[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1.0,)


def material(name, stops, rough, stretch, scale, bump, distance, edge=None, cavity=0.55):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t = m.node_tree
    nodes, links = t.nodes, t.links
    shader = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    uv = nodes.new("ShaderNodeUVMap")
    uv.uv_map = "Along"
    place = nodes.new("ShaderNodeMapping")
    place.inputs["Scale"].default_value = (*stretch, 1)
    links.new(uv.outputs[0], place.inputs[0])
    fine = nodes.new("ShaderNodeTexNoise")
    fine.inputs["Scale"].default_value = scale
    fine.inputs["Detail"].default_value = 6
    links.new(place.outputs[0], fine.inputs["Vector"])
    where = nodes.new("ShaderNodeTexCoord")
    broad = nodes.new("ShaderNodeTexNoise")
    broad.inputs["Scale"].default_value = 38
    broad.inputs["Detail"].default_value = 3
    links.new(where.outputs["Object"], broad.inputs["Vector"])
    mix = nodes.new("ShaderNodeMath")
    mix.operation = "MULTIPLY_ADD"
    mix.inputs[1].default_value = 0.5
    half = nodes.new("ShaderNodeMath")
    half.operation = "MULTIPLY"
    half.inputs[1].default_value = 0.5
    links.new(broad.outputs[0], half.inputs[0])
    links.new(fine.outputs[0], mix.inputs[0])
    links.new(half.outputs[0], mix.inputs[2])
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[-1].position = 0.32, 0.70
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[-1].color = srgb(stops[0]), srgb(stops[-1])
    for i, c in enumerate(stops[1:-1]):
        ramp.color_ramp.elements.new(0.32 + 0.38 * (i + 1) / (len(stops) - 1)).color = srgb(c)
    links.new(mix.outputs[0], ramp.inputs[0])
    color = ramp.outputs[0]
    if edge:  # spigoli consumati, piu' chiari
        geo = nodes.new("ShaderNodeNewGeometry")
        worn = nodes.new("ShaderNodeMapRange")
        worn.inputs["From Min"].default_value, worn.inputs["From Max"].default_value = 0.53, 0.62
        links.new(geo.outputs["Pointiness"], worn.inputs["Value"])
        over = nodes.new("ShaderNodeMix")
        over.data_type = "RGBA"
        over.inputs["B"].default_value = srgb(edge)
        over.inputs[7].default_value = srgb(edge)
        links.new(worn.outputs[0], over.inputs[0])
        links.new(color, over.inputs[6])
        color = over.outputs[2]
    hole = nodes.new("ShaderNodeAmbientOcclusion")  # le pieghe piu' scure, come nella tavola dipinta
    hole.samples, hole.inputs["Distance"].default_value = 8, 0.006
    dark = nodes.new("ShaderNodeMapRange")
    dark.inputs["From Min"].default_value, dark.inputs["From Max"].default_value = 0.15, 0.85
    dark.inputs["To Min"].default_value = 1 - cavity
    links.new(hole.outputs["AO"], dark.inputs["Value"])
    shade = nodes.new("ShaderNodeMix")
    shade.data_type, shade.blend_type = "RGBA", "MULTIPLY"
    shade.inputs[0].default_value = 1
    links.new(color, shade.inputs[6])
    links.new(dark.outputs[0], shade.inputs[7])
    links.new(shade.outputs[2], shader.inputs["Base Color"])
    relief = nodes.new("ShaderNodeBump")
    relief.inputs["Strength"].default_value, relief.inputs["Distance"].default_value = bump, distance
    links.new(fine.outputs[0], relief.inputs["Height"])
    links.new(relief.outputs[0], shader.inputs["Normal"])
    shine = nodes.new("ShaderNodeMapRange")
    shine.inputs["To Min"].default_value, shine.inputs["To Max"].default_value = rough
    links.new(mix.outputs[0], shine.inputs["Value"])
    links.new(shine.outputs[0], shader.inputs["Roughness"])
    return m


hemp = material("Hemp", ("7a5a38", "a98a5e", "c9ad7f"), (0.95, 0.75), (900, 60), 1.0, 0.8, 0.0006)
thread = material("Thread", ("a07a4c", "cbaa78", "e0c596"), (0.9, 0.7), (900, 90), 1.0, 0.5, 0.0003)
leather = material("Leather", ("3f1d12", "6b3320", "8a4a2c", "a5673f"), (0.72, 0.42), (260, 260), 1.0, 0.45, 0.0006, "b87a4e")
strap = material("Strap", ("4a2415", "713a22", "935334"), (0.7, 0.45), (300, 160), 1.0, 0.45, 0.0005, "bd8455")
river = material("River", ("565c60", "7a8084", "9aa09c", "b39a62"), (0.7, 0.35), (120, 120), 1.0, 0.35, 0.0006, None, 0.35)

# --- impugnatura: striscia di cuoio avvolta a spirale sulle due corde, legata alle estremita' -----------------
if not args.hip:
    low, high = GRIP_ENDS
    turns, sides = 7, 28
    z = np.linspace(low, high, 92)
    turn = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    wrap = []
    for h in z:
        lap = ((h - low) / (high - low) * turns - turn / (2 * np.pi)) % 1.0
        ridge = 1.0 + 0.085 * lap - 0.05 * np.exp(-((lap - 0.0) / 0.10) ** 2)
        swell = 1.0 - 0.13 * abs((h - (low + high) / 2) / ((high - low) / 2)) ** 3
        wrap.append(np.stack([np.cos(turn) * GRIP[0] * ridge * swell, np.sin(turn) * GRIP[1] * ridge * swell, np.full(sides, h)], 1))
    add("Grip", wrap, strap, caps=True)
    for end, way in ((low + 0.004, 1), (high - 0.004, -1)):
        for k in range(3):
            a = np.linspace(0, 2 * np.pi + 0.15, 33)  # i capi si sovrappongono: nessuna fessura
            ring = np.stack([np.cos(a) * (GRIP[0] * 0.98), np.sin(a) * (GRIP[1] * 0.98), np.full(33, end + way * k * 0.0040)], 1)
            add(f"Whip_{'a' if way > 0 else 'b'}{k}", tube(ring, 0.0024, 7, up=(0, 0, 1)), hemp, closed_u=True)

    # --- corde: dal fondo del pugno alla tasca ----------------------------------------------------------------------
    for side in (-1, 1):
        x = 0.0085 * side
        braid(f"Cord{'L' if side < 0 else 'R'}", [
            (x, 0, high - 0.006), (0.0085 * side, 0.001 * side, 0.12), (0.013 * side, 0.004 * side, 0.22),
            (0.0165 * side, 0.002, 0.33), (0.018 * side, 0, 0.42), (0.0185 * side, 0, FORK + 0.004)], CORD, hemp)
    # capi corti sotto il pugno: il cappio per il dito e il nodo
    loop = [(0.004, 0, low + 0.004), (0.012, 0.002, low - 0.022), (0.016, 0.003, low - 0.048), (0.004, 0.001, low - 0.066),
            (-0.010, -0.002, low - 0.050), (-0.009, -0.002, low - 0.022), (-0.004, 0, low + 0.004)]
    braid("FingerLoop", loop, 0.0040, hemp, 0.024)

# --- tasca: rombo di cuoio piegato a U attorno al sasso ---------------------------------------------------------
drop = CUP - FORK
reach = STONE[0] + 0.0045
arc = [(-0.0185, FORK - 0.004), (-0.0205, FORK + 0.022), (-0.0245, FORK + 0.058), (-reach, CUP), (-reach * 0.72, CUP + reach * 0.72)]
curve = arc + [(0.0, CUP + reach * 1.04)] + [(-a, b) for a, b in arc[::-1]]
along, length = smooth_path([(a, 0, b) for a, b in curve], 65)
direction, _, _ = frames(along)
u = np.linspace(-1, 1, 65)
half = 0.0080 + 0.0440 * np.clip(1 - np.abs(u) ** 1.55, 0, 1) ** 0.85
across = np.linspace(-1, 1, 25)
face, back = [], []
THICK = 0.0026
for i in range(65):
    outward = np.array([-direction[i][2], 0, direction[i][0]])  # via dal sasso
    if outward @ (along[i] - np.array([0, 0, CUP - 0.03])) < 0:
        outward = -outward
    # la tasca avvolge anche di lato: i bordi si piegano verso il sasso
    wrapped = np.clip(1 - np.abs(u[i]) ** 2.5, 0, 1)
    bend = across * half[i] / 0.036
    y = np.where(True, np.sin(bend * wrapped * CURL + 1e-9) * 0.036 / max(wrapped * CURL, 1e-3) * 1.0, 0)
    dip = (1 - np.cos(bend * wrapped * CURL)) * 0.036
    seam = 0.0011 * np.exp(-(across / 0.05) ** 2) * wrapped  # cucitura centrale in rilievo
    rim = 0.0007 * np.exp(-((np.abs(across) - 0.98) / 0.05) ** 2)
    wave = 0.0009 * np.sin(5 * across + 7 * u[i]) * wrapped
    offset = -dip + seam + rim + wave
    ring = along[i] + outward * (offset + THICK / 2)[:, None] + np.array([0, 1, 0]) * y[:, None]
    under = along[i] + outward * (offset - THICK / 2)[:, None] + np.array([0, 1, 0]) * y[:, None] * 0.985
    face.append(np.concatenate([ring, under[::-1]]))
pouch = add("Pouch", face, leather, caps=True)
face = np.array(face)


def stitches(row, name, step=0.0062):
    """Punti di filo lungo una linea della tasca: indice di colonna sul lato esterno."""
    line, size = smooth_path(face[4:-4, row], 400)
    out = []
    for i in range(4, 61):
        out.append(np.cross(face[i, min(row + 1, 24)] - face[i, max(row - 1, 0)], face[min(i + 1, 64), row] - face[max(i - 1, 0), row]))
    out = np.array(out) / np.linalg.norm(out, axis=1)[:, None]
    center = np.array([0, 0, CUP - 0.02])
    count = int(size / step)
    for k in range(count):
        a, b = (k + 0.18) / count, (k + 0.80) / count
        s = np.linspace(a, b, 5)
        at = np.stack([np.interp(s, np.linspace(0, 1, 400), line[:, c]) for c in range(3)], 1)
        n = np.array([np.interp(s[2], np.linspace(0, 1, 57), out[:, c]) for c in range(3)])
        n = n if n @ (at[2] - center) > 0 else -n
        rise = np.array([-0.0005, 0.0006, 0.0009, 0.0006, -0.0005])
        add(f"{name}{k}", tube(at + n * rise[:, None], 0.00085, 5, up=tuple(n)), thread, caps=True)


for row, name in ((2, "StitchA"), (22, "StitchB"), (12, "StitchC")):
    stitches(row, name)
# nodi dove le corde entrano nella tasca
for side in (-1, 1):
    for k in range(4):
        a = np.linspace(0, 2 * np.pi + 0.15, 21)  # i capi si sovrappongono: nessuna fessura
        c = np.array([0.0185 * side, 0, FORK - 0.006 + k * 0.0043])
        tilt = 0.0016 * (1 if k % 2 else -1)
        r = 0.0076 + 0.0012 * math.sin(math.pi * (k + 0.5) / 4)
        ring = c + np.stack([np.cos(a) * r, np.sin(a) * r, np.sin(a) * tilt], 1)
        add(f"Knot{side}{k}", tube(ring, 0.0026, 7, up=(0, 0, 1)), hemp)
# lacci di cuoio in fondo alla tasca, come nella tavola
base = CUP + reach + THICK
for side, size in ((-1, 0.052), (1, 0.064)):
    path, _ = smooth_path([(0.001 * side, 0, base - 0.004), (0.004 * side, 0.004, base + 0.012), (0.009 * side, 0.002 * side, base + size * 0.6), (0.011 * side, 0.006, base + size)], 14)
    grid = []
    for i, p in enumerate(path):
        w, h = 0.0048 + 0.0022 * i / 13, 0.0013
        grid.append([p + np.array(c) for c in ((-w, -h, 0), (0, -h * 1.3, 0), (w, -h, 0), (w, h, 0), (0, h * 1.3, 0), (-w, h, 0))])
    add(f"Tail{side}", grid, strap, caps=True)
for k in range(3):
    a = np.linspace(0, 2 * np.pi + 0.15, 19)  # i capi si sovrappongono: nessuna fessura
    ring = np.stack([np.cos(a) * 0.0068, np.sin(a) * 0.0050, base + 0.004 + k * 0.0038 + 0.001 * np.sin(a + k)], 1)
    add(f"TailKnot{k}", tube(ring, 0.0023, 7, up=(0, 0, 1)), hemp)

if args.hip:  # --- rotolo appeso alla cintura
    turn_over = Matrix.Translation((0.002, -0.034, 0.252)) @ Matrix.Rotation(math.pi / 2, 4, "Z") @ Matrix.Rotation(math.pi, 4, "X") @ Matrix.Diagonal((0.62, 1, 1, 1))
    for o in parts:
        o.data.transform(turn_over)
    t = np.linspace(0, 2 * np.pi * 3.5, 60)
    lap = t / (2 * np.pi)
    wide, tall = 0.034 + 0.004 * np.sin(2.1 * lap), 0.098 + 0.007 * np.sin(1.7 * lap + 1)
    coil = np.stack([np.sin(t) * wide + 0.003 * np.sin(5 * lap), -0.010 - 0.0085 * lap, -0.125 + np.cos(t) * tall], 1)
    coil[:, 0] *= 1 - 0.38 * np.exp(-(((coil[:, 2] + 0.092) / 0.038) ** 2))  # la legatura stringe i giri
    braid("Coil", np.concatenate([coil[:-2], [(0.0, -0.040, -0.200)]]), CORD, hemp)
    braid("CoilEnd", [(-0.026, -0.022, -0.150), (-0.012, -0.034, -0.180), (0.004, -0.024, -0.200)], CORD, hemp)
    for k in range(6):  # legatura che tiene insieme i giri
        a = np.linspace(0, 2 * np.pi + 0.15, 41)  # i capi si sovrappongono: nessuna fessura
        z = -0.078 - k * 0.0062
        ring = np.stack([np.cos(a) * 0.0305, -0.025 + np.sin(a) * 0.0235, z + 0.0015 * np.sin(a + k)], 1)
        add(f"Bind{k}", tube(ring, 0.0034, 7, up=(0, 0, 1)), hemp)
    path, _ = smooth_path([(0, 0.004, 0.012), (0, -0.012, 0.022), (0, -0.032, 0.010), (0, -0.044, -0.020), (0, -0.040, -0.052),
                           (0, -0.022, -0.056), (0, -0.004, -0.046), (0, 0.003, -0.018), (0, 0.004, 0.006), (0, 0.0025, 0.016), (0, -0.006, 0.0245)], 52)
    _, thick, wide_axis = frames(path, (0, 1, 0.01))
    band = []
    for p, n, b in zip(path, thick, wide_axis):
        band.append([p + b * u * 0.013 + n * v * 0.0016 for u, v in ((-1, -1), (-0.5, -1.2), (0.5, -1.2), (1, -1), (1, 1), (0.5, 1.2), (-0.5, 1.2), (-1, 1))])
    add("Band", band, strap, caps=True)
body_parts = list(parts)
# --- sasso ------------------------------------------------------------------------------------------------------
bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, radius=1, location=(0, 0, 0))
stone = bpy.context.object
stone.name = "Stone"
for v in stone.data.vertices:
    p = np.array(v.co)
    lump = 1 + 0.05 * math.sin(3.1 * p[0] + 1) + 0.045 * math.sin(4.0 * p[1] + 2.2 * p[2]) + 0.03 * math.sin(6 * p[2] - 2 * p[0])
    v.co = Vector(p * lump * STONE)
stone.data.transform(Matrix.Translation((0, 0, CUP - 0.001)))
stone.data.uv_layers[0].name = "UVMap"
strip = stone.data.uv_layers.new(name="Along")
for a, b in zip(strip.data, stone.data.uv_layers[0].data):
    a.uv = (b.uv[0] * 0.14, b.uv[1] * 0.07)
stone.data.materials.append(river)
stone.data.polygons.foreach_set("use_smooth", [True] * len(stone.data.polygons))

bpy.ops.object.select_all(action="DESELECT")
for o in body_parts:
    o.select_set(True)
bpy.context.view_layer.objects.active = body_parts[0]
bpy.ops.object.join()
body = bpy.context.object
body.name = "SlingBody"
clean = bmesh.new()
clean.from_mesh(body.data)
bmesh.ops.dissolve_degenerate(clean, dist=1e-6, edges=clean.edges)
bmesh.ops.triangulate(clean, faces=clean.faces)
bmesh.ops.delete(clean, geom=[f for f in clean.faces if f.calc_area() < 1e-10], context="FACES")
clean.to_mesh(body.data)
clean.free()
made = [body, stone]
if args.hip:
    bpy.data.objects.remove(stone)
    made = [body]
bpy.ops.object.select_all(action="DESELECT")
for o in made:
    o.data.uv_layers.active = o.data.uv_layers["UVMap"]
    o.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.select_all(action="SELECT")
bpy.ops.uv.average_islands_scale()
bpy.ops.uv.pack_islands(margin=0.0012, rotate=True)
bpy.ops.object.mode_set(mode="OBJECT")
print("SLING triangoli", sum(len(p.vertices) - 2 for o in made for p in o.data.polygons))

# --- cottura ----------------------------------------------------------------------------------------------------
scene.render.engine = "CYCLES"
scene.cycles.device, scene.cycles.samples = "CPU", 1
scene.render.bake.margin = 12


def bake(kind, name, data):
    image = bpy.data.images.new(name, args.res, args.res, alpha=False)
    if data:
        image.colorspace_settings.name = "Non-Color"
    undo = []
    for m in {s.material for o in made for s in o.material_slots}:
        nodes, links = m.node_tree.nodes, m.node_tree.links
        target = nodes.new("ShaderNodeTexImage")
        target.image = image
        nodes.active = target
        if kind == "EMIT":
            out = next(n for n in nodes if n.type == "OUTPUT_MATERIAL")
            shader = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
            glow = nodes.new("ShaderNodeEmission")
            links.new(shader.inputs["Base Color"].links[0].from_socket, glow.inputs[0])
            links.new(glow.outputs[0], out.inputs[0])
            undo.append((links, shader, out))
    bpy.ops.object.select_all(action="DESELECT")
    for o in made:
        o.select_set(True)
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.bake(type=kind)
    for links, shader, out in undo:
        links.new(shader.outputs[0], out.inputs[0])
    return image


# T_: la cache dei test riconosce le texture estratte dai .glb da *_T_*
TEXTURE = "T_SlingHip_" if args.hip else "T_SlingHand_"
color = bake("EMIT", TEXTURE + "BC", False)
normal = bake("NORMAL", TEXTURE + "N", True)
rough = bake("ROUGHNESS", TEXTURE + "R", True)
final = bpy.data.materials.new("SlingHand")
final.use_nodes = True
nodes, links = final.node_tree.nodes, final.node_tree.links
shader = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
for image, socket in ((color, "Base Color"), (rough, "Roughness")):
    tex = nodes.new("ShaderNodeTexImage")
    tex.image = image
    links.new(tex.outputs[0], shader.inputs[socket])
tex, turn_map = nodes.new("ShaderNodeTexImage"), nodes.new("ShaderNodeNormalMap")
tex.image = normal
links.new(tex.outputs[0], turn_map.inputs["Color"])
links.new(turn_map.outputs[0], shader.inputs["Normal"])
for o in made:
    o.data.materials.clear()
    o.data.materials.append(final)
    for p in o.data.polygons:
        p.material_index = 0
    o.data.uv_layers.remove(o.data.uv_layers["Along"])



def deliver():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.export_scene.gltf(filepath=args.out, export_format="GLB", use_selection=True, export_skins=not args.hip,
                              export_animations=False, export_image_format="WEBP", export_image_quality=96)
    print("SLING scritto", args.out)


if args.hip:
    deliver()
    raise SystemExit

# --- ossa e pesi ------------------------------------------------------------------------------------------------
rig = bpy.data.objects.new("SlingRig", bpy.data.armatures.new("SlingRig"))
scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
root = rig.data.edit_bones.new("SLING-root")
root.head, root.tail = (0, 0, 0), (0, 0, JOINTS[0])
up = root
for i in range(4):
    bone = rig.data.edit_bones.new(f"SLING-{i + 1}")
    bone.head, bone.tail, bone.parent = (0, 0, JOINTS[i]), (0, 0, JOINTS[i + 1]), up
    up = bone
bpy.ops.object.mode_set(mode="OBJECT")
names = ["SLING-root"] + [f"SLING-{i + 1}" for i in range(4)]
for o in made:
    groups = [o.vertex_groups.new(name=n) for n in names]
    for v in o.data.vertices:
        h = v.co.z if o is body else CUP
        # la tasca e il sasso seguono interi l'ultimo osso, la corda si piega tra un osso e l'altro
        w = np.zeros(5)
        steps = [min(max((h - (j - 0.045)) / 0.09, 0), 1) for j in JOINTS[:4]]
        steps = [s * s * (3 - 2 * s) for s in steps]
        if h > FORK - 0.03:
            w[4] = 1
        else:
            level = [1.0] + steps
            for i in range(5):
                w[i] = level[i] * (1 - (level[i + 1] if i < 4 else 0))
        if h < GRIP_ENDS[1]:
            w[:] = 0
            w[0] = 1
        w /= w.sum()
        for g, x in zip(groups, w):
            if x > 1e-3:
                g.add([v.index], float(x), "REPLACE")
    o.parent = rig
    o.modifiers.new("Rig", "ARMATURE").object = rig

deliver()
