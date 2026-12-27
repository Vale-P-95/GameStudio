"""Cut stone of Scrivenhold, after the plate scrivenhold-1-rocce-terreni: the brass lines and the
drain grates of the avenue, the border course of the terraces, broken slabs with rubble and weeds,
heaps of dressed blocks and the moss of the quay. The coloured flags are in the ground itself
(tools/art/scrivenhold_masonry.py).

Usage: python make_scriven_stone.py <out_dir> [name ...]
The vertex colour is the paint itself: storybook_stone.gdshader multiplies its washes by it, so the
dressing gives that shader pale stone colours. No textures.
"""

import sys
from pathlib import Path

import bpy
import bmesh  # only after bpy
import numpy as np

# Colours of the plate (sRGB).
GREY = ["#8E8A92", "#A29A98", "#77757F", "#B0A49A"]
BLUE = ["#4E6AA2", "#455F9A", "#6E86B2"]
RED = ["#944436", "#803A30"]
MORTAR = "#4C4650"
DIRT = "#8A6E54"
BRASS = ["#9A7C3A", "#8C7034", "#AA8A44"]
KERB = ["#5A627E", "#666A84", "#525A74"]
IRON = ["#2C3454", "#262D48"]
HOLE = "#0A0A10"
LEAF = ["#5C7A34", "#769440", "#486432"]
MOSS = ["#3C5228", "#4A6430", "#2E442A", "#556B34"]


def linear(code):
    rgb = np.array([int(code[i:i + 2], 16) / 255 for i in (1, 3, 5)])
    return np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)


class Piece:
    def __init__(self, seed, level):
        self.rng = np.random.default_rng(seed)
        self.level = level
        self.mesh = bmesh.new()
        self.paint = self.mesh.loops.layers.float_color.new("Color")

    def colour(self, faces, code, shade):
        rgba = (*(linear(code) * shade), 1.0)
        for face in faces:
            for loop in face.loops:
                loop[self.paint] = rgba

    def pick(self, codes):
        return codes[self.rng.integers(len(codes))]

    def block(self, at, size, code, yaw=0.0, lean=(0.0, 0.0), rough=0.08, worn=0.016):
        """A dressed stone: a box with uneven corners and a chamfer. `at` is its middle."""
        rng = self.rng
        made = bmesh.ops.create_cube(self.mesh, size=1.0)["verts"]
        c, s = np.cos(yaw), np.sin(yaw)
        for vert in made:
            p = np.array(vert.co) * size
            p[:2] *= 1 + rng.uniform(-rough, rough, 2)
            p[2] *= 1 + rng.uniform(-rough, rough) * 0.6
            p[2] += p[0] * lean[0] + p[1] * lean[1]
            vert.co = (at[0] + c * p[0] - s * p[1], at[1] + s * p[0] + c * p[1], at[2] + p[2])
        faces = {f for v in made for f in v.link_faces}
        if self.level == 0 and worn > 0:
            edges = {e for f in faces for e in f.edges}
            got = bmesh.ops.bevel(self.mesh, geom=list(edges), offset=min(worn, min(size) * 0.3),
                                  segments=1, affect="EDGES", profile=0.5)
            faces = {f for v in got["verts"] for f in v.link_faces}
        self.colour(faces, code, rng.uniform(0.88, 1.10))

    def leaf(self, at, way, long, wide, up, code):
        """A pointed leaf of two folded triangles, seen from both sides."""
        side = np.array([-np.sin(way), np.cos(way), 0.0]) * wide / 2
        out = np.array([np.cos(way), np.sin(way), 0.0]) * long
        base = np.array(at, dtype=float)
        mid = base + out * 0.5 + [0, 0, up * 0.75]
        tip = base + out + [0, 0, up]
        points = [base, mid + side, tip, mid - side]
        shade = self.rng.uniform(0.85, 1.15)
        for order in ((0, 1, 2), (0, 2, 3), (2, 1, 0), (3, 2, 0)):
            face = self.mesh.faces.new([self.mesh.verts.new(points[i]) for i in order])
            self.colour([face], code, shade)

    def tuft(self, x, y, size, z=0.0):
        rng = self.rng
        for i in range((9, 6, 3)[self.level]):
            self.leaf((x, y, z), i * 2.4 + rng.uniform(0, 1), size * rng.uniform(0.6, 1.2),
                      size * 0.26, size * rng.uniform(0.6, 1.5), self.pick(LEAF))

    def chips(self, count, reach, size, codes, ring=0.0):
        rng = self.rng
        for _ in range((count, count // 2, 0)[self.level]):
            way, far = rng.uniform(0, 6.28), rng.uniform(ring, reach)
            wide = size * rng.uniform(0.5, 1.4)
            self.block((np.cos(way) * far, np.sin(way) * far, wide * 0.22),
                       (wide, wide * 0.7, wide * 0.5), self.pick(codes), rng.uniform(0, 6.28),
                       rng.uniform(-0.3, 0.3, 2), 0.25)

    def export(self, path):
        bmesh.ops.recalc_face_normals(self.mesh, faces=[f for f in self.mesh.faces
                                                        if len(f.verts) > 3])
        mesh = bpy.data.meshes.new(path.stem)
        self.mesh.to_mesh(mesh)
        self.mesh.free()
        # Without an active colour the exporter leaves the paint out.
        mesh.color_attributes.active_color_index = 0
        mesh.color_attributes.render_color_index = 0
        mesh.materials.append(bpy.data.materials.new("stone"))
        item = bpy.data.objects.new(path.stem, mesh)
        bpy.context.collection.objects.link(item)
        bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", export_yup=True,
                                  export_tangents=False, export_vertex_color="ACTIVE",
                                  export_all_vertex_colors=False)
        mesh.calc_loop_triangles()
        print(path.stem, len(mesh.loop_triangles), "tris")


def brass(p):
    """5.5 m of avenue, along Y: two brass lines between long border stones, level with the setts."""
    rng = p.rng
    for x in (-2.3, 2.3):
        for i in range((5, 5, 2)[p.level]):
            long = 5.5 / (5, 5, 2)[p.level]
            p.block((x, -2.75 + (i + 0.5) * long, 0.036), (0.062, long - 0.006, 0.066),
                    p.pick(BRASS), rough=0.0, worn=0.008)
        if p.level < 2:
            for side in (-0.115, 0.115):
                y = -2.75
                while y < 2.74:
                    long = min(rng.uniform(0.6, 1.0), 2.75 - y)
                    long = 2.75 - y if 2.75 - y - long < 0.3 else long
                    p.block((x + side, y + long / 2, 0.028), (0.145, long - 0.018, 0.062),
                            p.pick(KERB), rough=0.012, worn=0.012)
                    y += long


def drain(p):
    """An iron grate, 0.95 x 0.45 m, over a black hole; its top is level with the setts."""
    wide, deep, top = 0.95, 0.45, 0.068
    p.block((0, 0, 0.018), (wide - 0.04, deep - 0.04, 0.03), HOLE, rough=0.0, worn=0.0)
    for side in (-1, 1):
        p.block((0, side * (deep / 2 - 0.03), top / 2), (wide, 0.06, top), IRON[0], rough=0.0, worn=0.01)
        p.block((side * (wide / 2 - 0.03), 0, top / 2), (0.06, deep, top), IRON[0], rough=0.0, worn=0.01)
    bars = (9, 9, 0)[p.level]
    for i in range(bars):
        p.block((((i + 0.5) / bars - 0.5) * (wide - 0.12), 0, top / 2 - 0.004),
                (0.042, deep - 0.1, top - 0.008), IRON[1], rough=0.0, worn=0.008)


def border(p):
    """4 m of border course, along X: one row of big slabs from the origin towards -Y, up to the
    parapet of a terrace. Its top is level with the flags."""
    rng = p.rng
    x = -2.0
    while x < 1.99:
        wide = min(rng.uniform(0.75, 1.25), 2.0 - x)
        wide = 2.0 - x if 2.0 - x - wide < 0.5 else wide
        p.block((x + wide / 2, -0.43, -0.045), (wide - 0.018, 0.86, 0.12), p.pick(GREY + GREY + BLUE),
                0, rng.uniform(-0.004, 0.004, 2), 0.01, 0.014)
        x += wide


def bank(p):
    """Rough stone facing, 3 m along X and 2.4 m high, on a bank that rises 2.4 m in 1 m towards +Y.
    The origin is the foot of the bank."""
    rng = p.rng
    z = 0.0
    while z < 2.35:
        high = min(rng.uniform(0.26, 0.44), 2.42 - z)
        x = -1.5
        while x < 1.48:
            wide = min(rng.uniform(0.4, 0.85), 1.5 - x)
            p.block((x + wide / 2, (z + high / 2) / 2.4 + 0.08 + rng.uniform(-0.03, 0.03), z + high / 2),
                    (wide - 0.02, 0.42, high - 0.02), p.pick(GREY), rng.uniform(-0.03, 0.03),
                    rng.uniform(-0.03, 0.03, 2), 0.04, 0.03)
            x += wide
        z += high
    for x in (-1.1, -0.2, 0.7, 1.2):
        p.tuft(x, -0.14, 0.13)


def broken(p):
    """Lifted slabs on bare earth, a few red bricks, chips and weeds in the joints."""
    rng = p.rng
    for i, (x, y) in enumerate([(-0.55, -0.35), (0.25, -0.5), (0.7, 0.15), (-0.2, 0.3),
                                (-0.8, 0.45), (0.3, 0.7)]):
        wide = rng.uniform(0.55, 0.8)
        p.block((x, y, 0.035), (wide, wide * rng.uniform(0.7, 0.95), 0.085),
                p.pick(BLUE if i == 2 else GREY), rng.uniform(0, 1.5),
                rng.uniform(-0.09, 0.09, 2), 0.22, 0.025)
    if p.level < 2:
        for x, y, wide in [(0.0, 0.0, 1.2), (-0.5, 0.2, 0.8), (0.45, 0.3, 0.8)]:
            p.block((x, y, 0.004), (wide, wide, 0.012), DIRT, rng.uniform(0, 1.5), rough=0.35)
    for i, (x, y, z) in enumerate([(0.05, -0.12, 0.10), (0.27, -0.08, 0.09), (0.15, -0.1, 0.18)]):
        p.block((x, y, z), (0.24, 0.12, 0.085), p.pick(RED), 0.2 + i * 0.25, rough=0.06)
    p.block((-0.55, 0.05, 0.17), (0.42, 0.3, 0.24), p.pick(GREY), 0.5, (0.22, -0.1), 0.2, 0.035)
    p.chips(30, 1.45, 0.14, GREY, 0.35)
    for x, y, size in [(-0.95, -0.05, 0.2), (0.55, -0.15, 0.14), (0.0, 0.55, 0.17),
                       (0.95, 0.5, 0.13), (-0.3, -0.75, 0.12)]:
        p.tuft(x, y, size)


def rubble(p):
    """A heap of fallen ashlar against the foot of a wall (the wall lies towards +Y)."""
    rng = p.rng
    for x, y, z, w, d, h in [(-0.42, 0.12, 0.13, 0.56, 0.36, 0.26), (0.2, 0.18, 0.14, 0.50, 0.34, 0.28),
                             (-0.12, 0.14, 0.36, 0.42, 0.30, 0.22), (0.66, 0.05, 0.09, 0.34, 0.30, 0.18),
                             (0.05, -0.22, 0.09, 0.40, 0.26, 0.17), (-0.72, -0.1, 0.07, 0.27, 0.25, 0.15)]:
        p.block((x, y, z), (w, d, h), p.pick(GREY), rng.uniform(-0.5, 0.5),
                rng.uniform(-0.18, 0.18, 2), 0.16, 0.035)
    p.chips(24, 1.15, 0.13, GREY + GREY + BLUE, 0.4)
    for x, y, size in [(-0.6, 0.25, 0.18), (0.5, -0.22, 0.14), (0.85, 0.2, 0.12)]:
        p.tuft(x, y, size)


def weeds(p):
    """Small weeds and loose stones in the joints."""
    for x, y, size in [(-0.35, 0.05, 0.16), (0.1, -0.08, 0.11), (0.42, 0.12, 0.14),
                       (-0.05, 0.2, 0.08)]:
        p.tuft(x, y, size)
    p.chips(8, 0.6, 0.075, GREY, 0.1)


def setts(p):
    """Setts that feet and carts have loosened at the edge of a pavement: some still stand in their
    course, others lie where they were kicked, with grass between them. 2.4 m wide, 9 cm high."""
    rng = p.rng
    for row in range(4):
        for col in range((7, 5, 3)[p.level]):
            x, y = -0.75 + col * (0.27, 0.37, 0.62)[p.level], -0.35 + row * 0.15
            if rng.random() < 0.25 + 0.12 * row:
                continue
            p.block((x + rng.uniform(-0.03, 0.03) + 0.13 * (row % 2), y, 0.005 + rng.uniform(-0.01, 0.015)),
                    (0.24, 0.13, 0.09), p.pick(GREY + BLUE[2:]), rng.uniform(-0.14, 0.14),
                    rng.uniform(-0.10, 0.10, 2), 0.06, 0.014)
    for _ in range((13, 7, 0)[p.level]):
        x, y = rng.uniform(-1.2, 1.2), rng.uniform(0.15, 0.95)
        p.block((x, y, 0.015), (0.23, 0.13, 0.10), p.pick(GREY), rng.uniform(0, 3.1),
                rng.uniform(-0.35, 0.35, 2), 0.09, 0.016)
    for _ in range(9):
        p.tuft(rng.uniform(-1.1, 1.1), rng.uniform(-0.35, 0.9), rng.uniform(0.07, 0.15))


def moss(p):
    """2 m of green on a quay wall, along X, at the waterline: the wall is at +Y. A thin mat that
    clings to the stone, wet and dark at the water, with a ragged crest that stays under the ledge
    of the wall (21 cm up), and a few strands that trail down it. The origin is the water."""
    rng = p.rng
    cols, rows = (96, 40, 14)[p.level], (5, 3, 2)[p.level]
    across = np.linspace(-1.0, 1.0, cols + 1)
    crest = 0.13 + 0.04 * np.sin(across * 4.3) + 0.03 * np.sin(across * 11.0 + 1)
    crest = np.clip(crest + rng.uniform(-0.045, 0.045, cols + 1), 0.03, 0.22)
    # Thin at the two ends, where the next one overlaps it.
    crest *= np.clip((1.0 - np.abs(across)) / 0.25, 0.15, 1)
    grid = []
    for r in range(rows + 1):
        up = r / rows
        out = (0.035 + 0.012 * np.sin(across * 7.0) + rng.uniform(0, 0.012, cols + 1)) * (1 - up ** 3)
        grid.append([p.mesh.verts.new((x, -o, -0.08 + (c + 0.08) * up))
                     for x, o, c in zip(across, out, crest)])
    # Patches of a few hand widths share a green, or the mat breaks up into chips.
    patch = [p.pick(MOSS) for _ in range(12)]
    for r in range(rows):
        for c in range(cols):
            corner = (grid[r][c], grid[r][c + 1], grid[r + 1][c + 1], grid[r + 1][c])
            shade = (0.55 + 0.55 * r / rows) * rng.uniform(0.94, 1.06)
            code = patch[int((c / cols + 0.03 * np.sin(r * 2.1)) * 11.99) % 12]
            # Triangles: export() leaves their side alone, and an open sheet has no inside.
            p.colour([p.mesh.faces.new([corner[i] for i in half]) for half in ((0, 1, 2), (0, 2, 3))],
                     code, shade)
    for _ in range((44, 14, 0)[p.level]):
        x = rng.uniform(-0.9, 0.9)
        high = np.interp(x, across, crest)
        p.leaf((x, -0.045, high * rng.uniform(0.5, 1.0)), -1.57 + rng.uniform(-0.5, 0.5), 0.012, 0.014,
               -rng.uniform(0.04, 0.10), p.pick(MOSS))


PIECES = {"sc_brass_a": (brass, 11), "sc_drain_a": (drain, 29), "sc_border_a": (border, 4), "sc_bank_a": (bank, 6),
          "sc_broken_a": (broken, 5),
          "sc_rubble_a": (rubble, 8), "sc_weeds_a": (weeds, 3), "sc_moss_a": (moss, 21),
          "sc_setts_a": (setts, 14)}


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    out = Path(argv[0])
    out.mkdir(parents=True, exist_ok=True)
    for name, (build, seed) in PIECES.items():
        if argv[1:] and name not in argv[1:]:
            continue
        for level in range(3):
            bpy.ops.wm.read_factory_settings(use_empty=True)
            made = Piece(seed, level)
            build(made)
            made.export(out / f"{name}_LOD{level}.glb")


if __name__ == "__main__":
    main()
