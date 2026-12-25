"""Modular pieces with real geometry that wear the 3D material library (triplanar: no UVs, no textures).

Run with Blender or with the bpy module:
    python tools/blender/library3d_pieces.py [name ...]
    blender -b -P tools/blender/library3d_pieces.py -- [name ...]

Writes one GLB per piece to assets/art/environments/library3d/pieces/. Metres, origin at ground
centre, length along X. Material slots are named by role (stone, joint, rock, wood = lying boards, post = upright timber,
bark, endgrain, shingle, shingle_dark);
Godot replaces them with library materials. Every piece is seeded by its name: same output each run.
Vertex colour (COLOR_0) carries one tone per stone, board or shingle, to multiply the material by.

The rocks of the lands (LAND_PIECES) are signed distance fields, meshed finely and then reduced;
each has a second GLB, <name>_lod1, with about a quarter of the triangles.
"""
import math
import random
import sys
from pathlib import Path

import bpy  # first: the bpy module provides bmesh and mathutils
import bmesh
import numpy as np
from mathutils import Matrix, Vector, noise

OUT = Path(__file__).resolve().parents[2] / "assets/art/environments/library3d/pieces"
ROLES = ["stone", "joint", "rock", "wood", "post", "bark", "endgrain", "shingle", "shingle_dark",
         "ice", "soil", "resin"]


class Piece:
    """Collects closed parts, each with a material role, into one mesh."""

    sharp = 38.0  # degrees above which an edge stays hard

    def __init__(self, name):
        self.name = name
        self.rng = random.Random(name)
        # tones have their own generator: colouring a piece never changes its shape
        self.tint = random.Random(name + ":tone")
        self.verts, self.faces, self.roles, self.tones = [], [], [], []
        self.low = None

    def tone(self, spread=0.11, warmth=0.055):
        """One stone's colour: a little lighter or darker, a little warmer or colder, never above 1."""
        v = 0.89 + self.tint.uniform(-spread, spread)
        w = self.tint.uniform(-warmth, warmth)
        return tuple(min(1.0, c) for c in (v * (1 + w), v, v * (1 - w)))

    def add_arrays(self, verts, faces, colours, role):
        """A ready mesh: arrays of positions, triangles and vertex colours."""
        first = len(self.verts)
        self.verts += [Vector(v) for v in verts.tolist()]
        self.faces += [[first + i for i in f] for f in faces.tolist()]
        self.roles += [ROLES.index(role)] * len(faces)
        self.tones += [tuple(c) for c in colours.tolist()]

    def add(self, bm, role, matrix=None):
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        if matrix is not None:
            bm.transform(matrix)
        # bmesh operators do not keep a stable element order: sort, so a rebuild gives the same file
        bm.verts.index_update()
        order = sorted(bm.verts, key=lambda v: (round(v.co.x, 5), round(v.co.y, 5), round(v.co.z, 5)))
        index = {v.index: len(self.verts) + i for i, v in enumerate(order)}
        self.verts += [v.co.copy() for v in order]
        self.tones += [self.tone()] * len(order)
        faces = []
        for f in bm.faces:
            loop = [index[v.index] for v in f.verts]
            first = loop.index(min(loop))
            faces.append(loop[first:] + loop[:first])
        for loop in sorted(faces):
            self.faces.append(loop)
            self.roles.append(ROLES.index(role))
        bm.free()

    def triangles(self):
        return sum(len(f) - 2 for f in self.faces)

    def export(self):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        used = sorted(set(self.roles))
        mesh = bpy.data.meshes.new(self.name)
        mesh.from_pydata(self.verts, [], self.faces)
        for r in used:
            mesh.materials.append(bpy.data.materials.new(ROLES[r]))
        for poly, r in zip(mesh.polygons, self.roles):
            poly.material_index = used.index(r)
            poly.use_smooth = True
        colour = mesh.color_attributes.new("tone", "FLOAT_COLOR", "POINT")
        colour.data.foreach_set("color", [c for t in self.tones for c in (*t, 1.0)])
        mesh.color_attributes.active_color = colour
        mesh.validate()
        # bevels shade round, broken faces and board edges stay crisp
        mesh.set_sharp_from_angle(angle=math.radians(self.sharp))
        obj = bpy.data.objects.new(self.name, mesh)
        bpy.context.collection.objects.link(obj)
        # large faces lead the shading, so flat sides look flat and only the bevels turn
        weighted = obj.modifiers.new("weighted", "WEIGHTED_NORMAL")
        weighted.keep_sharp = True
        weighted.weight = 60
        OUT.mkdir(parents=True, exist_ok=True)
        path = OUT / f"{self.name}.glb"
        bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", export_texcoords=False,
                                  export_normals=True, export_materials="EXPORT", export_yup=True, export_apply=True,
                                  export_vertex_color="ACTIVE")
        print(f"{self.name}: {self.triangles()} tris, {path.stat().st_size / 1024:.0f} KB")


# ---------------------------------------------------------------- primitives

def at(x=0.0, y=0.0, z=0.0, rx=0.0, ry=0.0, rz=0.0):
    rot = Matrix.Rotation(rz, 4, "Z") @ Matrix.Rotation(ry, 4, "Y") @ Matrix.Rotation(rx, 4, "X")
    return Matrix.Translation((x, y, z)) @ rot


def stone(rng, sx, sy, sz, bevel=0.22, rough=0.06, cuts=1, jitter=0.12):
    """An irregular bevelled block centred on the origin."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    half = Vector((sx, sy, sz)) * 0.5
    small = min(sx, sy, sz)
    for v in bm.verts:
        v.co = Vector([v.co[i] * 2 * half[i] - math.copysign(rng.random() * jitter * small, v.co[i])
                       for i in range(3)])
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=small * bevel, segments=1, affect="EDGES",
                    profile=0.5, clamp_overlap=True)
    if cuts:
        bmesh.ops.subdivide_edges(bm, edges=list(bm.edges), cuts=cuts, use_grid_fill=True)
    bm.normal_update()
    offset = Vector((rng.random() * 40, rng.random() * 40, rng.random() * 40))
    amp = small * rough
    for v in bm.verts:
        v.co += v.normal * noise.noise(v.co * (2.2 / max(small, 0.08)) * 0.7 + offset) * amp * 2.0
    return bm


def loft(rng, length, width, height, chamfer=0.01, segments=5, warp=0.0, twist=0.0, wobble=0.0,
         taper=0.0, chip=0.0):
    """A board or beam along X with chamfered edges, bowed, twisted and unevenly sawn."""
    bm = bmesh.new()
    w, h, c = width / 2, height / 2, min(chamfer, width * 0.3, height * 0.3)
    section = [(-w + c, -h), (w - c, -h), (w, -h + c), (w, h - c), (w - c, h), (-w + c, h), (-w, h - c),
               (-w, -h + c)]
    phase = rng.random() * 6.28
    bow_z, bow_y = rng.uniform(-warp, warp), rng.uniform(-warp, warp)
    turn = rng.uniform(-twist, twist)
    rings = []
    for i in range(segments + 1):
        t = i / segments
        s = 1.0 - taper * t
        arc = math.sin(t * math.pi)
        ring = []
        for y, z in section:
            y *= s * (1 + rng.uniform(-wobble, wobble))
            z *= s * (1 + rng.uniform(-wobble, wobble))
            a = turn * (t - 0.5)
            y, z = y * math.cos(a) - z * math.sin(a), y * math.sin(a) + z * math.cos(a)
            x = (t - 0.5) * length
            if i in (0, segments):
                x += rng.uniform(-chip, chip)
            ring.append(bm.verts.new((x, y + bow_y * arc + math.sin(phase + t * 5) * wobble * width * 0.4,
                                      z + bow_z * arc)))
        rings.append(ring)
    n = len(section)
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(rings[0])
    bm.faces.new(rings[-1])
    return bm


def log(piece, length, radius, matrix, sides=10, rings=4, bark="bark"):
    """A round log along X: bark tube with knots, sawn ends in their own role."""
    rng = piece.rng
    profile = [radius * rng.uniform(0.9, 1.1) for _ in range(sides)]
    xs = [-length / 2 + length * i / rings for i in range(rings + 1)]

    def ring(bm, x, k, shift=(0.0, 0.0)):
        out = []
        for i in range(sides):
            a = 2 * math.pi * i / sides
            r = profile[i] * k * rng.uniform(0.95, 1.05)
            out.append(bm.verts.new((x, math.cos(a) * r + shift[0], math.sin(a) * r + shift[1])))
        return out

    bm = bmesh.new()
    shifts = [(rng.uniform(-1, 1) * radius * 0.08, rng.uniform(-1, 1) * radius * 0.08) for _ in xs]
    all_rings = [ring(bm, x, 1.0 - 0.05 * i / rings, shifts[i]) for i, x in enumerate(xs)]
    for a, b in zip(all_rings, all_rings[1:]):
        for i in range(sides):
            bm.faces.new((a[i], a[(i + 1) % sides], b[(i + 1) % sides], b[i]))
    caps = [[v.co.copy() for v in all_rings[0]], [v.co.copy() for v in all_rings[-1]]]
    bm.faces.new(all_rings[0])
    bm.faces.new(all_rings[-1])
    piece.add(bm, bark, matrix)
    # the pale sawn disc, a little smaller and proud of the bark
    for end, pts in zip((-1, 1), caps):
        centre = sum(pts, Vector()) / len(pts)
        cap = bmesh.new()
        back = [cap.verts.new(centre + (p - centre) * 0.86) for p in pts]
        front = [cap.verts.new(centre + (p - centre) * 0.74 + Vector((end * 0.014, 0, 0))) for p in pts]
        for i in range(sides):
            cap.faces.new((back[i], back[(i + 1) % sides], front[(i + 1) % sides], front[i]))
        cap.faces.new(front)
        cap.faces.new(back)
        piece.add(cap, "endgrain", matrix)


def slab(piece, poly, height, role="stone", bevel=0.025, base=0.0, tilt=0.008):
    """A flagstone: polygon (x, y) raised to `height` with a worn, bevelled top."""
    rng = piece.rng
    centre = Vector((sum(p[0] for p in poly) / len(poly), sum(p[1] for p in poly) / len(poly), 0))
    lean = (rng.uniform(-tilt, tilt) / 0.3, rng.uniform(-tilt, tilt) / 0.3)

    def z_at(p, z):
        return base + z + (p.x - centre.x) * lean[0] + (p.y - centre.y) * lean[1]

    bm = bmesh.new()
    foot, shoulder, top = [], [], []
    for x, y in poly:
        p = Vector((x, y, 0))
        inward = centre - p
        reach = inward.length
        inward.normalize()
        for ring, inset, z in ((foot, 0.0, 0.0), (shoulder, 0.004, height - bevel),
                               (top, min(bevel * 1.4, reach * 0.3), height)):
            q = p + inward * inset
            zz = z_at(q, z + (rng.uniform(-0.006, 0.006) if z else 0.0)) if z else base
            ring.append(bm.verts.new((q.x, q.y, zz)))
    middle = bm.verts.new((centre.x, centre.y, base + height + rng.uniform(-0.004, 0.012)))
    n = len(poly)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((foot[i], foot[j], shoulder[j], shoulder[i]))
        bm.faces.new((shoulder[i], shoulder[j], top[j], top[i]))
        bm.faces.new((top[i], top[j], middle))
    bm.faces.new(foot)
    piece.add(bm, role)


def clip(poly, point, normal):
    """The part of a 2D polygon on the near side of a line."""
    out = []
    for i, a in enumerate(poly):
        b = poly[(i + 1) % len(poly)]
        da = (a[0] - point[0]) * normal[0] + (a[1] - point[1]) * normal[1]
        db = (b[0] - point[0]) * normal[0] + (b[1] - point[1]) * normal[1]
        if da <= 0:
            out.append(a)
        if da * db < 0:
            t = da / (da - db)
            out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return out


def rock(piece, size, matrix, subdiv=3, cuts=11, strata=0.0, role="rock"):
    """A faceted, weathered rock sitting on z = 0 (slightly buried). `size` is full x, y, z."""
    rng = piece.rng
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv + 1, radius=1.0)
    offset = Vector((rng.random() * 50, rng.random() * 50, rng.random() * 50))
    planes = []
    for i in range(cuts):
        n = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1) * 0.7)).normalized()
        planes.append((n, rng.uniform(0.62, 0.88)))
    planes.append((Vector((0.1, -0.05, 1)).normalized(), 0.78))
    for v in bm.verts:
        p = v.co.copy()
        p *= 1.0 + noise.noise(p * 1.3 + offset) * 0.5
        for n, d in planes:
            over = p.dot(n) - d
            if over > 0:
                p -= n * over * 0.96
        p *= 1.0 + noise.fractal(p * 2.6 + offset, 0.7, 2.0, 4) * 0.11
        if strata:
            # weathered beds: tilted ledges with undercut seams
            band = (p.z + p.x * 0.22 + noise.noise(p * 2 + offset) * 0.12) * 4.0
            seam = max(0.0, 1.0 - abs(band - round(band)) * 4.5)
            p.x *= 1 - seam * strata
            p.y *= 1 - seam * strata
        v.co = p
    lo = Vector([min(v.co[i] for v in bm.verts) for i in range(3)])
    hi = Vector([max(v.co[i] for v in bm.verts) for i in range(3)])
    floor = lo.z + (hi.z - lo.z) * 0.14
    for v in bm.verts:
        z = max(v.co.z, floor)
        v.co = Vector(((v.co.x - (lo.x + hi.x) / 2) * size[0] / (hi.x - lo.x),
                       (v.co.y - (lo.y + hi.y) / 2) * size[1] / (hi.y - lo.y),
                       (z - floor) * size[2] / (hi.z - floor) - 0.03))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.012)
    # merge the flat facets the plane cuts left, keep the broken ridges
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(4), verts=bm.verts, edges=bm.edges)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.dissolve_degenerate(bm, dist=0.004, edges=bm.edges)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    piece.add(bm, role, matrix)


# ---------------------------------------------------------------- pieces

def courses(piece, x0, x1, depth, heights, widths, z=0.0, batter=0.04):
    """Coursed dry stones between x0 and x1; returns the top."""
    rng = piece.rng
    for row, h in enumerate(heights):
        x = x0
        d = depth - batter * row
        while x < x1 - 0.01:
            w = rng.uniform(*widths)
            if x1 - x - w < widths[0] * 0.8:
                w = x1 - x
            hh = h * rng.uniform(0.86, 1.1)
            piece.add(stone(rng, w - 0.012, d * rng.uniform(0.88, 1.08), hh, bevel=0.24, rough=0.09,
                            cuts=1, jitter=0.16),
                      "stone", at(x + w / 2, rng.uniform(-0.025, 0.025), z + hh / 2,
                                  ry=rng.uniform(-0.035, 0.035), rz=rng.uniform(-0.05, 0.05)))
            x += w
        z += h - 0.008
    return z


def wall(piece, heights, cap="upright"):
    rng = piece.rng
    top = courses(piece, -1.0, 1.0, 0.44, heights, (0.2, 0.46))
    piece.add(stone(rng, 1.94, 0.2, top - 0.08, bevel=0.05, rough=0.02, cuts=0), "joint",
              at(z=(top - 0.08) / 2))
    x = -1.0
    while x < 0.99:
        if cap == "upright":
            w = rng.uniform(0.09, 0.16)
        else:
            w = rng.uniform(0.38, 0.6)
        if 1.0 - x - w < 0.09:
            w = 1.0 - x
        if cap == "upright":
            h = rng.uniform(0.17, 0.25)
            piece.add(stone(rng, w - 0.008, rng.uniform(0.34, 0.42), h, bevel=0.3, rough=0.09, cuts=0),
                      "stone", at(x + w / 2, 0, top + h * 0.45, ry=rng.uniform(-0.2, 0.2),
                                  rz=rng.uniform(-0.08, 0.08)))
        else:
            h = rng.uniform(0.09, 0.13)
            piece.add(stone(rng, w - 0.01, 0.48, h, bevel=0.26, rough=0.08), "stone",
                      at(x + w / 2, 0, top + h / 2 - 0.01, ry=rng.uniform(-0.03, 0.03),
                         rz=rng.uniform(-0.05, 0.05)))
        x += w


def pillar(piece, width, rows, capped=True):
    rng = piece.rng
    z = 0.0
    for row in range(rows):
        h = rng.uniform(0.18, 0.24)
        w = width * (1.0 - row * 0.018)
        along = row % 2 == 0
        split = rng.uniform(0.38, 0.62)
        for part, centre in ((split, -0.5 + split / 2), (1 - split, 0.5 - (1 - split) / 2)):
            sx, sy = (w * part - 0.01, w) if along else (w, w * part - 0.01)
            px, py = (centre * w, 0) if along else (0, centre * w)
            piece.add(stone(rng, sx, sy, h, bevel=0.2, rough=0.08), "stone",
                      at(px, py, z + h / 2, rz=rng.uniform(-0.05, 0.05)))
        z += h - 0.008
    if capped:
        piece.add(stone(rng, width * 1.15, width * 1.15, 0.13, bevel=0.3, rough=0.07, cuts=2), "stone",
                  at(z=z + 0.06, rz=rng.uniform(-0.06, 0.06)))
        piece.add(stone(rng, width * 0.55, width * 0.55, 0.2, bevel=0.45, rough=0.1, cuts=2), "stone",
                  at(z=z + 0.2, rz=rng.uniform(0.3, 1.0)))


def wall_end(piece):
    """The last metre-half of a wall: stepped courses closed by big quoins."""
    rng = piece.rng
    z = 0.0
    for row, h in enumerate((0.2, 0.18, 0.17, 0.16)):
        long = 0.42 if row % 2 == 0 else 0.26
        courses(piece, -0.4, 0.4 - long, 0.44 - 0.04 * row, (h,), (0.18, 0.34), z=z, batter=0)
        piece.add(stone(rng, long - 0.012, 0.52 - 0.02 * row, h, bevel=0.18, rough=0.07), "stone",
                  at(0.4 - long / 2, 0, z + h / 2, rz=rng.uniform(-0.04, 0.04)))
        z += h - 0.008
    piece.add(stone(rng, 0.72, 0.2, z - 0.1, bevel=0.05, rough=0.02, cuts=0), "joint",
              at(-0.02, 0, (z - 0.1) / 2))
    piece.add(stone(rng, 0.82, 0.5, 0.12, bevel=0.28, rough=0.08, cuts=2), "stone", at(z=z + 0.05))


def flagstones(piece, nx, ny, size=2.0):
    rng = piece.rng
    cell = (size / nx, size / ny)
    seeds = []
    for j in range(ny):
        for i in range(nx):
            shift = cell[0] * 0.5 if j % 2 else 0.0
            seeds.append((-size / 2 + (i + 0.25) * cell[0] + shift + rng.uniform(-0.2, 0.2) * cell[0],
                          -size / 2 + (j + 0.5) * cell[1] + rng.uniform(-0.3, 0.3) * cell[1]))
    for k, s in enumerate(seeds):
        # ragged outline so the patch melts into the ground around it
        poly = [(-size / 2, -size / 2), (size / 2, -size / 2), (size / 2, size / 2), (-size / 2, size / 2)]
        for m, t in enumerate(seeds):
            if m == k:
                continue
            d = Vector((t[0] - s[0], t[1] - s[1]))
            d.normalize()
            gap = 0.014 + rng.random() * 0.01
            mid = ((s[0] + t[0]) / 2 - d.x * gap, (s[1] + t[1]) / 2 - d.y * gap)
            poly = clip(poly, mid, d)
        # knock off the corners and roughen long edges
        out = []
        for i, p in enumerate(poly):
            a, b = Vector(poly[i - 1]), Vector(poly[(i + 1) % len(poly)])
            p = Vector(p)
            for other in (a, b):
                e = other - p
                out.append(tuple(p + e.normalized() * min(e.length * 0.3, rng.uniform(0.03, 0.09))))
        slab(piece, out, rng.uniform(0.055, 0.09), bevel=0.022)


def kerb(piece, cobble_rows):
    rng = piece.rng
    x = -1.0
    while x < 0.99:
        w = rng.uniform(0.22, 0.4)
        if 1.0 - x - w < 0.18:
            w = 1.0 - x
        h = rng.uniform(0.17, 0.21)
        piece.add(stone(rng, w - 0.014, rng.uniform(0.17, 0.2), h, bevel=0.26, rough=0.07), "stone",
                  at(x + w / 2, 0.14, h / 2 - 0.04, rz=rng.uniform(-0.05, 0.05), rx=rng.uniform(-0.05, 0.05)))
        x += w
    for row in range(cobble_rows):
        x = -1.0
        while x < 0.95:
            w = min(rng.uniform(0.1, 0.17), 1.0 - x)
            piece.add(stone(rng, w - 0.006, rng.uniform(0.11, 0.135), rng.uniform(0.09, 0.12), bevel=0.38,
                            rough=0.08, cuts=0), "stone",
                      at(x + w / 2, -0.02 - row * 0.125 + rng.uniform(-0.01, 0.01), 0.006,
                         rz=rng.uniform(-0.25, 0.25), rx=rng.uniform(-0.1, 0.1), ry=rng.uniform(-0.1, 0.1)))
            x += w


def platform(piece, boards, height=0.32):
    rng = piece.rng
    for x in (-0.86, 0.0, 0.86):
        piece.add(loft(rng, 1.96, 0.13, 0.15, chamfer=0.018, warp=0.008, wobble=0.05, chip=0.02), "wood",
                  at(x, 0, height - 0.135, rz=math.pi / 2))
    for x in (-0.86, 0.86):
        for y in (-0.82, 0.82):
            log(piece, height - 0.19, 0.09, at(x, y, (height - 0.19) / 2 - 0.01, ry=-math.pi / 2), sides=8,
                rings=2, bark="post")
    widths = [rng.uniform(0.75, 1.3) for _ in range(boards)]
    scale = 2.0 / sum(widths)
    y = -1.0
    for w in widths:
        w *= scale
        piece.add(loft(rng, rng.uniform(1.93, 2.03), w - 0.016, 0.06, chamfer=0.012, segments=7, warp=0.012,
                       twist=0.07, wobble=0.04, chip=0.035), "wood",
                  at(rng.uniform(-0.025, 0.025), y + w / 2, height - 0.03 + rng.uniform(-0.008, 0.008),
                     rz=rng.uniform(-0.008, 0.008)))
        for x in (-0.86, 0.0, 0.86):
            # pegs
            piece.add(stone(rng, 0.028, 0.028, 0.02, bevel=0.4, cuts=0, rough=0), "endgrain",
                      at(x + rng.uniform(-0.02, 0.02), y + w / 2, height + 0.002))
        y += w


def log_stack(piece, base, length, radius):
    rng = piece.rng
    for row in range(base - 1):
        for i in range(base - row):
            r = radius * rng.uniform(0.82, 1.08)
            y = (i - (base - row - 1) / 2) * radius * 2.04
            log(piece, length * rng.uniform(0.92, 1.04), r,
                at(rng.uniform(-0.05, 0.05), y, radius * 0.95 + row * radius * 1.74,
                   rz=rng.uniform(-0.025, 0.025), rx=rng.uniform(0, 6.28)))
    edge = base * radius * 1.02 + 0.055
    for x in (-length * 0.32, length * 0.32):
        for side in (-1, 1):
            log(piece, radius * 5.0, 0.045, at(x, side * edge, radius * 2.3, ry=-math.pi / 2,
                                                rx=side * -0.08), sides=7, rings=3, bark="post")


def rock_cluster(piece, layout):
    for x, y, sx, sy, sz, turn in layout:
        rock(piece, (sx, sy, sz), at(x, y, 0, rz=turn), subdiv=3, cuts=11, strata=0.08)
    rng = piece.rng
    for _ in range(5):
        s = rng.uniform(0.09, 0.2)
        a = rng.uniform(0, 6.28)
        piece.add(stone(rng, s * 1.3, s, s * 0.7, bevel=0.2, rough=0.14, cuts=0, jitter=0.35), "rock",
                  at(math.cos(a) * rng.uniform(0.55, 0.85), math.sin(a) * rng.uniform(0.5, 0.7), s * 0.2,
                     rx=rng.uniform(-0.4, 0.4), rz=rng.uniform(0, 3)))


def roof(piece, exposure, width, pitch=math.radians(36)):
    """2 m wide, 2 m down the slope; eave at -Y with its underside near z = 0, ridge side up at +Y."""
    rng = piece.rng
    run, rise = 2.0 * math.cos(pitch), 2.0 * math.sin(pitch)
    slope = Matrix.Translation((0, -run / 2, 0.09)) @ Matrix.Rotation(pitch, 4, "X")
    # local frame: x across, y up the slope, z out of the roof
    for i in range(8):
        piece.add(loft(rng, 1.98, 0.235, 0.025, chamfer=0.005, segments=2, wobble=0.01), "wood",
                  slope @ at(0, 0.125 + i * 0.25, -0.03))
    for x in (-0.82, 0.0, 0.82):
        piece.add(loft(rng, 2.02, 0.09, 0.11, chamfer=0.012, segments=3, wobble=0.03), "wood",
                  slope @ at(x, 1.0, -0.1, rz=math.pi / 2))
    rows = int((2.0 - 0.12) / exposure)
    for row in range(rows):
        y = row * exposure
        long = min(exposure * 1.85, 2.02 - y)
        x = -1.0 - (width * 0.5 if row % 2 else 0.0)
        while x < 0.995:
            w = width * rng.uniform(0.7, 1.3)
            if 1.0 - x - w < width * 0.45:
                w = 1.0 - x
            left, right = max(x, -1.0), min(x + w, 1.0)
            x += w
            if right - left < 0.04:
                continue
            length = long * rng.uniform(0.94, 1.06)
            thick = rng.uniform(0.034, 0.055)
            bm = shingle(rng, right - left - 0.016, length, thick)
            piece.add(bm, "shingle_dark" if rng.random() < 0.35 else "shingle", slope @ at((left + right) / 2, y - 0.02 + rng.uniform(-0.018, 0.018),
                                                0.012, rx=-0.12, ry=rng.uniform(-0.04, 0.04),
                                                rz=rng.uniform(-0.035, 0.035)))


def shingle(rng, width, length, thick):
    """A split wooden shingle: thick rounded butt at y = 0, thin head up the slope."""
    w = width / 2
    drop = rng.uniform(0.02, 0.075)
    outline = [(-w, drop * rng.uniform(0.6, 1.2)), (-w * 0.55, drop * 0.2), (rng.uniform(-0.2, 0.2) * w, 0.0),
               (w * 0.55, drop * 0.2), (w, drop * rng.uniform(0.6, 1.2)), (w * 0.96, length), (-w * 0.96, length)]
    bm = bmesh.new()
    under = [bm.verts.new((x, y, 0.0)) for x, y in outline]
    over = [bm.verts.new((x * 0.94, y + (0.008 if y < length * 0.5 else 0.0),
                          thick * (1.0 if y < length * 0.5 else 0.35))) for x, y in outline]
    n = len(outline)
    for i in range(n):
        bm.faces.new((under[i], under[(i + 1) % n], over[(i + 1) % n], over[i]))
    bm.faces.new(under)
    bm.faces.new(over)
    return bm


def fence(piece, rails, split=False):
    """2 m bay: post at x = -1 and a mid post at 0; the next bay or a lone post closes it at +1."""
    rng = piece.rng

    def post(x, h):
        piece.add(loft(rng, h + 0.05, 0.12, 0.12, chamfer=0.025, segments=4, wobble=0.07, twist=0.15,
                       chip=0.015), "post", at(x, 0, h / 2 - 0.025, ry=-math.pi / 2, rz=rng.uniform(-0.04, 0.04)))
        piece.add(stone(rng, 0.085, 0.085, 0.05, bevel=0.4, cuts=0, rough=0.02), "endgrain",
                  at(x, 0, h + 0.012))

    post(-0.95, 1.05)
    post(0.05, rng.uniform(0.98, 1.08))
    if split:
        # crossed split rails
        for tilt in (-1, 1):
            for x in (-0.45, 0.55):
                piece.add(loft(rng, 1.1, 0.07, 0.05, chamfer=0.016, warp=0.02, wobble=0.1, twist=0.4,
                               chip=0.03), "wood", at(x, -0.08 - tilt * 0.015, 0.55, ry=tilt * 0.5))
        rails = (0.9,)
    for z in rails:
        for x in (-0.45, 0.53):
            piece.add(loft(rng, 1.05, 0.055, rng.uniform(0.085, 0.11), chamfer=0.018, segments=6, warp=0.022,
                           twist=0.25, wobble=0.09, chip=0.025), "wood",
                      at(x, 0.075 * (1 if x < 0 else 0.85), z + rng.uniform(-0.025, 0.025),
                         ry=rng.uniform(-0.035, 0.035)))


# ---------------------------------------------------------------- rocks of the lands (distance fields)

def lattice(cells, seed):
    """Repeatable random 32-bit integers for integer cells (n, 3)."""
    c = cells.astype(np.int64)
    h = (c[..., 0] * 73856093) ^ (c[..., 1] * 19349663) ^ (c[..., 2] * 83492791) ^ (seed * 2654435761)
    h &= 0xFFFFFFFF
    h = ((h ^ (h >> 15)) * 0x2C1B3C6D) & 0xFFFFFFFF
    h = ((h ^ (h >> 12)) * 0x297A2D39) & 0xFFFFFFFF
    return h ^ (h >> 15)


def chance(h, k):
    """Independent numbers in 0..1 from the same hash."""
    return (((h * (2 * k + 1) * 0x9E3779B1) & 0xFFFFFFFF) >> 8).astype(np.float32) / 16777216.0


def gradient_noise(p, seed):
    base = np.floor(p)
    f = (p - base).astype(np.float32)
    u = f * f * f * (f * (f * 6 - 15) + 10)
    total = np.zeros(len(p), np.float32)
    for i in (0, 1):
        for j in (0, 1):
            for k in (0, 1):
                corner = np.array((i, j, k), np.float32)
                h = lattice(base + corner, seed)
                d = f - corner
                dot = sum((chance(h, a) * 2 - 1) * d[:, a] for a in range(3))
                w = np.prod(np.where(corner > 0, u, 1 - u), axis=1)
                total += dot * w
    return total * 1.6


def fractal(p, seed, octaves=3, gain=0.5):
    return sum(gradient_noise(p * 2.03 ** i, seed + i * 17) * gain ** i for i in range(octaves))


def smooth_max(a, b, k):
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.maximum(a, b) + h * h * k * 0.25


def chips(p, seed, cell):
    """Split-stone faces: every cell is a small tilted plane that meets its neighbours in a groove.
    Returns the relief in -1..1 and the cell's hash."""
    q = p / cell
    base = np.floor(q)
    near = np.full(len(p), 9.0, np.float32)
    second = np.full(len(p), 9.0, np.float32)
    best, plane = np.zeros(len(p), np.int64), np.zeros(len(p), np.float32)
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            for k in (-1, 0, 1):
                corner = base + np.array((i, j, k))
                h = lattice(corner, seed)
                d = [q[:, a] - corner[:, a] - 0.1 - chance(h, a) * 0.8 for a in range(3)]
                dist = np.sqrt(d[0] ** 2 + d[1] ** 2 + d[2] ** 2).astype(np.float32)
                closer = dist < near
                second = np.where(closer, near, np.minimum(second, dist))
                near = np.where(closer, dist, near)
                best = np.where(closer, h, best)
                slope = sum((chance(h, a + 3) * 2 - 1) * d[a] for a in range(3)) + chance(h, 7) - 0.5
                plane = np.where(closer, slope, plane)
    edge = np.clip((second - near) / 0.16, 0, 1)
    return plane * edge - (1 - edge) * 0.35, best


def beds(p, seed, normal, thickness, length, tilt=0.0):
    """Rock beds stacked along `normal`, each broken into blocks: relief -1..1 and the block's hash."""
    rng = random.Random(seed)
    m = Vector(normal).normalized()
    run = m.cross(Vector((0, 1, 0))).normalized()
    side = m.cross(run)
    waves = gradient_noise(p * 0.45, seed + 5) * 0.16
    up = p @ np.array(m, np.float32) + waves
    edges = [-12.0]
    while edges[-1] < 12.0:
        edges.append(edges[-1] + rng.uniform(*thickness))
    edges = np.array(edges, np.float32)
    row = np.clip(np.searchsorted(edges, up) - 1, 0, len(edges) - 2)
    seam = np.minimum(up - edges[row], edges[row + 1] - up)
    shift = np.array([rng.random() for _ in edges], np.float32)[row]
    along = p @ np.array(run, np.float32) / length + shift * 5 + gradient_noise(p * 0.9, seed + 9) * 0.12
    across = p @ np.array(side, np.float32) / (length * 1.1) + shift * 3
    a, b = np.floor(along), np.floor(across)
    joint = np.minimum(np.minimum(along - a, 1 - along + a), np.minimum(across - b, 1 - across + b)) * length
    h = lattice(np.stack([a, b, row], 1), seed)
    relief = chance(h, 1) * 1.1 - 0.5 + (shift - 0.5) * 0.9
    relief += gradient_noise(p * 1.1 + row[:, None] * 3.7, seed + 2) * 0.4
    relief -= 0.55 * np.exp(-(seam / 0.028) ** 2) + 0.35 * np.exp(-(joint / 0.03) ** 2)
    return relief, h


class Body:
    """One solid: distance function in its own axes, a bounding sphere and a colour."""

    def __init__(self, field, radius, matrix=None, tone=(1, 1, 1), painter=None):
        self.field, self.radius, self.painter = field, radius, painter
        matrix = matrix or Matrix.Identity(4)
        self.centre = np.array(matrix.translation, np.float32)
        self.turn = np.array(matrix.to_3x3(), np.float32)
        self.tone = np.array(tone, np.float32)

    def local(self, p):
        return (p - self.centre) @ self.turn

    def distance(self, p):
        return self.field(self.local(p))

    def colour(self, p):
        base = np.repeat(self.tone[None], len(p), 0)
        return base * self.painter(self.local(p)) if self.painter else base


def hull(p, planes, soft):
    """Rounded convex solid from (normal, distance) planes."""
    d = None
    for n, reach in planes:
        n = Vector(n)
        size = n.length
        side = p @ np.array(n / size, np.float32) - reach / size
        d = side if d is None else smooth_max(d, side, soft)
    return d


def block(rng, size, matrix, tone, sides=6, jitter=0.35, lean=0.12, soft=0.16, cuts=2, rough=0.05, tilt=0.06,
          split=0.0):
    """A broken stone: `sides` uneven faces around, a top and a bottom, some corners knocked off."""
    sx, sy, sz = size
    small = min(size)
    planes = []
    phase = rng.random() * 6.28 if sides != 4 else rng.uniform(-0.05, 0.05)
    for i in range(sides):
        a = phase + (i + rng.uniform(-jitter, jitter) * 0.5) * 2 * math.pi / sides
        n = Vector((math.cos(a) / sx, math.sin(a) / sy, 0))
        reach = 0.5 * rng.uniform(1 - jitter * 0.35, 1.0)
        planes.append((n + Vector((0, 0, rng.uniform(-lean, lean) * n.length)), reach))
    for s in (1, -1):
        planes.append(((rng.uniform(-tilt, tilt), rng.uniform(-tilt, tilt), s), sz / 2))
    for _ in range(cuts):
        n = Vector((rng.uniform(-1, 1) / sx, rng.uniform(-1, 1) / sy, rng.choice((-1, 1, 1)) * rng.uniform(0.4, 1) / sz))
        planes.append((n, rng.uniform(0.56, 0.68) * n.length * max(0.6 * small, (sx * sy * sz) ** (1 / 3) * 0.9)))
    seed = rng.randrange(1 << 20)

    def field(p):
        d = hull(p, planes, small * soft)
        d = d + fractal(p * (1.5 / small ** 0.7), seed, 3) * small * rough
        if split:
            # thin beds showing on the broken sides
            z = p[:, 2] / small * 5 + gradient_noise(p * 2, seed + 3) * 0.6
            d = d + np.abs(z - np.round(z)) * split * small * (np.abs(p[:, 2]) < sz * 0.42)
        return d

    return Body(field, 0.5 * math.sqrt(sx * sx + sy * sy + sz * sz) * 1.15, matrix, tone)


def surface(values, lo, voxel):
    """Triangles around the zero of a sampled field (marching tetrahedra: always a clean, closed skin)."""
    inside = values < 0
    count = sum(inside[i:inside.shape[0] - 1 + i, j:inside.shape[1] - 1 + j, k:inside.shape[2] - 1 + k].astype(np.int8)
                for i in (0, 1) for j in (0, 1) for k in (0, 1))
    cells = np.argwhere((count > 0) & (count < 8))
    ny, nz = values.shape[1:]
    flat, side = values.ravel(), inside.ravel()
    corner = [cells @ np.array((ny * nz, nz, 1)) + (c >> 2 & 1) * ny * nz + (c >> 1 & 1) * nz + (c & 1) for c in range(8)]
    pairs = []
    for path in ((1, 3), (3, 2), (2, 6), (6, 4), (4, 5), (5, 1)):
        tet = np.stack([corner[c] for c in (0, *path, 7)], 1)
        code = side[tet] @ np.array((1, 2, 4, 8))
        for mask in range(1, 15):
            t = tet[code == mask]
            if not len(t):
                continue
            solid = [i for i in range(4) if mask >> i & 1]
            void = [i for i in range(4) if not mask >> i & 1]
            if len(solid) == 2:
                (a, b), (c, d) = solid, void
                loops = (((a, c), (a, d), (b, d)), ((a, c), (b, d), (b, c)))
            else:
                one, rest = (solid[0], void) if len(solid) == 1 else (void[0], solid)
                loops = (tuple((one, r) for r in rest),)
            for loop in loops:
                pairs.append(np.stack([np.stack([t[:, i], t[:, j]], 1) for i, j in loop], 1))
    pairs = np.sort(np.concatenate(pairs), axis=2)
    keys, faces = np.unique(pairs[..., 0] * values.size + pairs[..., 1], return_inverse=True)
    faces = faces.reshape(-1, 3)
    a, b = keys // values.size, keys % values.size
    t = np.clip(flat[a] / (flat[a] - flat[b]), 0.06, 0.94)[:, None]
    grid = [np.stack(np.unravel_index(k, values.shape), 1).astype(np.float32) for k in (a, b)]
    verts = (grid[0] * (1 - t) + grid[1] * t) * voxel + np.array(lo, np.float32)
    # every cut edge runs from solid to void: turn each triangle that way
    out = np.where(inside.ravel()[a][:, None], grid[1] - grid[0], grid[0] - grid[1])[faces].sum(1)
    p, q, w = (verts[faces[:, i]] for i in range(3))
    wrong = np.einsum("ij,ij->i", np.cross(q - p, w - p), out) < 0
    faces[wrong] = faces[wrong][:, ::-1]
    return verts.astype(np.float32), faces


def without_crumbs(verts, faces, least=5e-4):
    """Drops specks and the closed hollows left between stones (their volume is negative)."""
    label = np.arange(len(verts))
    while True:
        low = label.copy()
        np.minimum.at(low, faces.ravel(), np.repeat(label[faces].min(1), 3))
        low = low[low]
        if np.array_equal(low, label):
            break
        label = low
    a, b, c = (verts[faces[:, i]].astype(np.float64) for i in range(3))
    volume = np.bincount(label[faces[:, 0]], np.einsum("ij,ij->i", a, np.cross(b, c)) / 6, len(verts))
    return faces[volume[label[faces[:, 0]]] > least]


def reduce_mesh(verts, faces, triangles):
    """Collapse decimation to a triangle budget."""
    mesh = bpy.data.meshes.new("fine")
    mesh.from_pydata(verts.tolist(), [], faces.tolist())
    obj = bpy.data.objects.new("fine", mesh)
    bpy.context.collection.objects.link(obj)
    modifier = obj.modifiers.new("reduce", "DECIMATE")
    modifier.ratio = min(1.0, triangles / (len(faces)))
    modifier.use_collapse_triangulate = True
    done = obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    points = np.empty(len(done.vertices) * 3, np.float32)
    done.vertices.foreach_get("co", points)
    tris = np.array([tuple(p.vertices) for p in done.polygons], np.int64)
    bpy.data.objects.remove(obj)
    bpy.data.meshes.remove(mesh)
    points = points.reshape(-1, 3)
    # one pass can stop early when most of the mesh has to go
    if len(tris) > triangles * 1.04 and len(tris) < len(faces) * 0.98:
        return reduce_mesh(points, tris, triangles)
    return points, tris


def sample(body, axes, voxel, stride=5):
    """The body's distances on a grid: coarse everywhere, exact only near the surface."""
    def points(some):
        return np.stack(np.meshgrid(*some, indexing="ij"), -1)
    middle = [a[np.minimum(np.arange(0, len(a), stride) + stride // 2, len(a) - 1)] for a in axes]
    p = points(middle)
    rough = body.distance(p.reshape(-1, 3)).reshape(p.shape[:3]).astype(np.float32)
    out = rough
    for a in range(3):
        out = np.repeat(out, stride, axis=a)
    out = out[:len(axes[0]), :len(axes[1]), :len(axes[2])].copy()
    near = np.abs(out) < voxel * stride * 0.9 + min(0.14, body.radius * 0.08)
    index = np.nonzero(near)
    out[near] = body.distance(np.stack([axes[a][index[a]] for a in range(3)], 1))
    return out


def carve(piece, bodies, role, triangles, voxel, least=5e-4):
    """Unites the bodies, meshes them finely and adds the reduced result to the piece and its LOD.
    Loose bits under `least` cubic metres are dropped."""
    lo = np.min([b.centre - b.radius for b in bodies], 0) - voxel * 2
    hi = np.max([b.centre + b.radius for b in bodies], 0) + voxel * 2
    lo[2] = max(lo[2], -0.1 - voxel * 2)
    n = np.ceil((hi - lo) / voxel).astype(int) + 1
    values = np.full(tuple(n), voxel * 2, np.float32)
    for b in bodies:
        i0 = np.clip(np.floor((b.centre - b.radius - lo) / voxel).astype(int), 0, n - 1)
        i1 = np.clip(np.ceil((b.centre + b.radius - lo) / voxel).astype(int) + 1, 1, n)
        axes = [np.arange(i0[a], i1[a], dtype=np.float32) * voxel + lo[a] for a in range(3)]
        part = values[i0[0]:i1[0], i0[1]:i1[1], i0[2]:i1[2]]
        np.minimum(part, sample(b, axes, voxel), out=part)
    values[0], values[-1], values[:, 0], values[:, -1] = (voxel,) * 4
    values[:, :, 0], values[:, :, -1] = voxel, voxel
    verts, faces = surface(values, lo, voxel)
    faces = without_crumbs(verts, faces, 0.02 if role == "soil" else least)
    # what is under the ground is never seen
    faces = faces[verts[faces][:, :, 2].max(1) > -0.05]
    keep, faces = np.unique(faces, return_inverse=True)
    verts, faces = verts[keep], faces.reshape(-1, 3)
    for target, budget in ((piece, triangles), (piece.low, triangles // 4)):
        v, f = reduce_mesh(verts, faces, budget)
        nearest = np.argmin(np.stack([b.distance(v) for b in bodies]), 0)
        colours = np.ones((len(v), 3), np.float32)
        for i, b in enumerate(bodies):
            mine = nearest == i
            if mine.any():
                colours[mine] = b.colour(v[mine])
        target.add_arrays(v, f, np.clip(colours, 0, 1), role)


def pebbles(piece, count, ring, sizes, tone=None, flat=0.6):
    """Loose stones on an oval ring (inner x, inner y, outer factor)."""
    rng = piece.rng
    out = []
    for _ in range(count):
        a, k = rng.uniform(0, 6.28), rng.uniform(1.0, ring[2])
        s = rng.uniform(*sizes)
        size = (s * rng.uniform(0.9, 1.4), s, s * rng.uniform(flat, 1))
        out.append(block(rng, size, at(math.cos(a) * ring[0] * k, math.sin(a) * ring[1] * k, size[2] * 0.28,
                                       rx=rng.uniform(-0.35, 0.35), ry=rng.uniform(-0.35, 0.35),
                                       rz=rng.uniform(0, 6)),
                         tone() if tone else piece.tone(), sides=5, cuts=2, soft=0.1))
    return out


SANDSTONE = ((1.0, 0.97, 0.88), (1.0, 0.86, 0.66), (0.86, 0.66, 0.5), (0.97, 0.9, 0.76))


def pick_tones(palette):
    """Painter that gives every hashed cell one of the palette's colours."""
    table = np.array(palette, np.float32)

    def paint(h):
        colour = table[(chance(h, 5) * len(table)).astype(int) % len(table)]
        return colour * (0.9 + 0.1 * chance(h, 6))[:, None]
    return paint


def mound(rng, rx, ry, height, seed_tone=(1, 1, 1), rough=0.3, x=0.0, y=0.0):
    """A low heap of earth that fades into the ground."""
    seed = rng.randrange(1 << 20)

    def field(p):
        r = np.sqrt((p[:, 0] / rx) ** 2 + (p[:, 1] / ry) ** 2) + gradient_noise(p * np.array((1.3, 1.3, 0)), seed) * 0.2
        top = height * np.clip(1 - r * r, -0.3, 1)
        return (p[:, 2] - top - fractal(p * np.array((2.2, 2.2, 0)), seed + 4, 2) * height * rough
                * np.clip(1.15 - r * r, 0, 1)) * 0.8
    return Body(field, max(rx, ry) * 1.25, at(x, y, 0), seed_tone)


def plains_overhang(piece):
    """Hollow Plains: a sandstone shelf hollowed by the wind, 6.4 m long, high enough to shelter under."""
    rng = piece.rng
    seed, paint = 311, pick_tones(SANDSTONE)
    planes = [((-0.93, 0, 0.42), 2.95), ((1, 0, -0.12), 3.0), ((0, -1, 0.16), 1.75), ((0, 1, 0.1), 1.75),
              ((-0.15, -0.06, 1), 3.45), ((0.72, -0.7, 0), 2.75), ((-0.6, -0.8, 0.25), 2.75), ((0.7, 0.7, 0), 2.9),
              ((-0.7, 0.7, 0.2), 2.8), ((0, 0, -1), 0.3)]

    def field(p):
        q = p + np.stack([fractal(p * 0.6, seed + a, 2) * 0.28 for a in range(3)], 1)
        relief, _ = beds(p, seed, (-0.1, 0, 1), (0.13, 0.42), 1.5)
        d = hull(q, planes, 0.35) - relief * 0.2
        cave = (np.linalg.norm((q - np.array((2.1, -1.0, 0.45))) / np.array((2.75, 2.1, 2.35)), axis=1) - 1) * 2.0
        open_side = np.linalg.norm((q - np.array((4.0, 0.9, 0.5))) / np.array((1.0, 1.0, 1.0)), axis=1) - 2.1
        return smooth_max(d, -np.minimum(cave, open_side) - relief * 0.07, 0.16) * 0.8

    def painter(p):
        return paint(beds(p, seed, (-0.1, 0, 1), (0.13, 0.42), 1.5)[1])

    bodies = [Body(field, 4.6, at(), painter=painter)]
    for x, y, sx, sy, sz, turn in ((-1.0, -1.95, 1.5, 0.9, 0.95, 0.3), (-0.1, -2.25, 1.0, 0.8, 0.55, 0.9),
                                   (-1.9, -1.9, 1.0, 0.9, 1.3, 0.1), (0.55, -2.3, 0.6, 0.5, 0.3, 0.2),
                                   (2.3, 0.6, 1.1, 0.8, 0.75, 0.5), (2.75, 0.1, 0.6, 0.6, 0.4, 1.2)):
        bodies.append(block(rng, (sx, sy, sz), at(x, y, sz * 0.4, ry=rng.uniform(0.05, 0.3), rz=turn),
                            rng.choice(SANDSTONE), split=0.12, soft=0.12))
    carve(piece, bodies, "rock", 7600, 0.045, least=0.01)


def plains_cairn(piece):
    """Hollow Plains: a wayfarers' cairn of nine split slabs, 2.7 m high."""
    rng = piece.rng
    cream, ochre, brown = (1, 0.97, 0.88), (1, 0.84, 0.62), (0.82, 0.62, 0.46)
    z = 0.0
    bodies = []
    for sx, sy, sz, dx, dy, turn, tone in (
            (2.3, 1.9, 0.38, 0, 0, 0.1, cream), (1.75, 1.5, 0.2, 0.32, -0.1, 0.9, brown),
            (2.2, 1.5, 0.36, -0.05, 0.02, -0.25, cream), (1.7, 1.45, 0.22, -0.18, 0.05, 0.6, brown),
            (1.35, 1.2, 0.3, -0.05, -0.05, 1.2, cream), (1.2, 1.1, 0.2, 0.05, 0.0, 0.1, ochre),
            (1.65, 1.05, 0.27, 0.14, -0.03, -0.2, cream), (1.3, 1.0, 0.26, -0.12, 0.03, 0.4, ochre),
            (1.35, 1.05, 0.3, 0.02, -0.02, -0.1, cream)):
        bodies.append(block(rng, (sx, sy, sz), at(dx, dy, z + sz / 2, rx=rng.uniform(-0.05, 0.05),
                                                  ry=rng.uniform(-0.07, 0.07), rz=turn),
                            tone, sides=6, jitter=0.5, lean=0.3, soft=0.2, cuts=3, rough=0.09, split=0.14))
        z += sz - 0.025
    bodies.append(block(rng, (1.25, 0.46, 0.24), at(1.3, -1.0, 0.13, ry=-0.05, rz=0.55), cream, sides=4, jitter=0.2,
                        lean=0.25, cuts=2, split=0.12))
    bodies += pebbles(piece, 15, (1.15, 1.05, 1.35), (0.1, 0.26), lambda: rng.choice(SANDSTONE))
    carve(piece, bodies, "rock", 7600, 0.026)


def plains_millstone(piece):
    """Hollow Plains: a giant millstone sunk on edge in its own earth."""
    rng = piece.rng
    seed, radius, half = 77, 1.05, 0.2

    def cut(p):
        """Depth of the dressing: worn rings and curved furrows."""
        r = np.hypot(p[:, 0], p[:, 1])
        around = np.arctan2(p[:, 1], p[:, 0])
        deep = np.zeros(len(p), np.float32)
        for ring, most in ((0.42, 0.05), (0.66, 0.055), (0.87, 0.04)):
            present = np.clip(0.75 + gradient_noise(np.stack([np.cos(around), np.sin(around), around * 0 + ring * 9], 1)
                                                    * 1.6, seed + 3) * 2.2, 0, 1)
            deep += most * present * np.exp(-((r - ring) / 0.036) ** 2)
        furrow = np.abs(np.mod(around * 8 / (2 * math.pi) + r * 0.45, 1) - 0.5) * r * 0.785
        return deep + 0.034 * np.exp(-(furrow / 0.028) ** 2) * ((r > 0.42) & (r < 0.84))

    def field(p):
        # axis along local z
        r = np.hypot(p[:, 0], p[:, 1])
        worn = fractal(p * 2.2, seed, 3)
        rim = radius - 0.05 * np.clip(gradient_noise(p * 2.3, seed + 7) - 0.05, 0, 1) * 3
        face = half + 0.012 * worn - cut(p)
        d = smooth_max(r - rim + 0.02 * worn, np.abs(p[:, 2]) - face, 0.09)
        hole = np.maximum(np.abs(p[:, 0]), np.abs(p[:, 1])) - 0.17
        return smooth_max(d, -hole, 0.03) * 0.9

    def painter(p):
        # earth stays in the cuts
        v = (0.92 + 0.1 * gradient_noise(p * 2.0, seed + 21)) * (1 - np.clip(cut(p) * 9, 0, 0.5))
        return np.stack([v, v * 0.985, v * 0.93], 1)

    stone_at = at(0, 0.05, 0.52, rx=math.radians(72), rz=math.radians(-24)) @ Matrix.Rotation(0.7, 4, "Z")
    carve(piece, [Body(field, 1.2, stone_at, painter=painter)], "stone", 5600, 0.02)
    heap = [mound(rng, 1.9, 1.4, 0.26, rough=0.35), mound(rng, 0.62, 0.45, 0.5, x=0.75, y=-0.3, rough=0.3)]
    carve(piece, heap, "soil", 1300, 0.045)
    carve(piece, pebbles(piece, 11, (1.0, 0.85, 1.55), (0.12, 0.3), lambda: rng.choice(SANDSTONE)), "rock", 1000, 0.025)


def floe_basalt(piece):
    """The Floe: a stepped stand of basalt columns with frozen spray around its foot."""
    rng = piece.rng
    step, bodies = 0.98, []
    for i in range(-4, 5):
        for j in range(-3, 4):
            x, y = (i + (j % 2) * 0.5) * step, j * step * 0.87
            r = math.hypot(x / 1.05, (y - 0.25) / 0.95)
            if r > 2.3:
                continue
            h = 3.3 - r * 1.08 - (0.25 if y < 0 else 0) + rng.uniform(-0.28, 0.28)
            h = max(0.75, round(h / 0.42) * 0.42 + rng.uniform(-0.06, 0.06))
            size = step * rng.uniform(1.08, 1.2)
            v = rng.uniform(0.72, 1.0)
            tone = (v * rng.uniform(0.96, 1.0), v * 0.98, v * rng.uniform(0.96, 1.02))
            bodies.append(basalt_column(rng, x, y, h, size, tone))
    loose = []
    for x, y, s, turn in ((-2.75, -1.5, 0.62, 0.3), (-2.0, -2.15, 0.7, 1.0), (-1.1, -2.45, 0.45, 2.0),
                          (2.6, -1.6, 0.4, 0.4), (2.9, 0.9, 0.5, 1.4)):
        loose.append(block(rng, (s * 1.1, s, s * 0.7), at(x, y, s * 0.27, rx=rng.uniform(-0.2, 0.2), rz=turn),
                           piece.tone(), sides=6, jitter=0.15, soft=0.14, cuts=1))
    carve(piece, bodies + loose, "rock", 6000, 0.034)

    seed = 91

    def spray(p):
        q = p * np.array((1 / 2.75, 1 / 2.45, 0), np.float32)
        around = np.arctan2(p[:, 1], p[:, 0])
        lobes = np.stack([np.cos(around) * 2.2, np.sin(around) * 2.2, around * 0], 1)
        r = np.linalg.norm(q, axis=1) * (1 + 0.24 * gradient_noise(lobes, seed) + 0.08 * gradient_noise(lobes * 3, seed + 1))
        # a thin frozen sheet that climbs in flutes where it meets the columns
        flutes = gradient_noise(lobes * 3.2, seed + 2)
        climb = np.clip((0.86 - r) / 0.2, 0, 1)
        top = 0.1 * np.clip((1.05 - r) / 0.06, -1, 1) + climb ** 1.5 * (0.5 + 0.22 * flutes)
        top = top + fractal(p * 2.6, seed + 3, 2) * 0.05
        return (p[:, 2] - top) * 0.55
    carve(piece, [Body(spray, 3.4, at(), painter=lambda p: cold(p, seed))], "ice", 2000, 0.05)


def basalt_column(rng, x, y, height, size, tone):
    start = rng.uniform(-0.12, 0.12)
    planes = []
    for i in range(6):
        a = start + (i + rng.uniform(-0.13, 0.13)) * math.pi / 3
        planes.append(((math.cos(a), math.sin(a), rng.uniform(-0.015, 0.03)), size * 0.5 * rng.uniform(0.88, 1.0)))
    planes.append(((rng.uniform(-0.1, 0.1), rng.uniform(-0.12, 0.04), 1), height))
    planes.append(((0, 0, -1), 0.3))
    seed = rng.randrange(1 << 20)
    cracks = [height - rng.uniform(0.3, 0.55), height - rng.uniform(0.85, 1.3)]

    def field(p):
        d = hull(p, planes, 0.09) + fractal(p * np.array((2.4, 2.4, 0.9)), seed, 3) * 0.06
        for z in cracks:
            line = p[:, 2] - z - gradient_noise(p * 2.0, seed + 6) * 0.1
            d = d + 0.035 * np.exp(-(line / 0.03) ** 2)
        return d
    return Body(field, height + 0.55, at(x, y, 0), tone)


def cold(p, seed):
    """Ice tone: whiter on top of the swells, bluer in the hollows."""
    t = np.clip(0.5 + gradient_noise(p * 1.1, seed + 30) * 0.9, 0, 1)[:, None]
    return np.array((0.8, 0.92, 1.0), np.float32) * (1 - t) + np.array((1.0, 1.0, 1.0), np.float32) * t


def floe_ice_slabs(piece):
    """The Floe: pressure ridge, plates of ice pushed up on a broken floe."""
    rng = piece.rng
    ice = lambda: rng.choice(((1, 1, 1), (0.93, 0.98, 1), (0.84, 0.94, 1), (0.76, 0.9, 1)))
    bodies = [block(rng, (6.4, 2.7, 1.3), at(0.1, 0.15, 0.1, rz=0.0), (0.95, 0.99, 1), sides=4, jitter=0.12,
                    lean=0.06, soft=0.05, cuts=2, rough=0.05, tilt=0.03)]
    # centre, size, then lean back (rx), roll (ry), turn (rz)
    for x, y, z, sx, sy, sz, rx, ry, rz in (
            (-1.75, -0.45, 1.05, 2.3, 1.5, 0.3, 0.06, 0.12, -0.2), (-1.65, -0.35, 1.5, 2.6, 1.55, 0.36, 0.1, 0.3, -0.25),
            (0.0, -0.1, 1.65, 1.55, 2.2, 0.36, 0.95, -0.35, 0.25), (-0.75, 0.55, 1.6, 1.3, 1.9, 0.32, 1.05, -0.15, -0.1),
            (1.1, 0.1, 2.1, 1.7, 2.9, 0.38, 1.0, -0.45, 0.35), (1.75, 0.55, 2.75, 1.75, 3.6, 0.42, 1.0, -0.5, 0.45),
            (2.45, 0.35, 1.7, 1.5, 2.5, 0.36, 0.75, -0.55, 0.7), (2.6, -0.25, 1.15, 1.6, 1.8, 0.34, 0.35, -0.4, 0.8),
            (0.65, -0.75, 1.15, 0.9, 1.1, 0.28, 0.8, 0.2, 0.0), (-0.45, 1.05, 1.5, 1.0, 1.7, 0.3, 1.25, 0.2, 0.1)):
        bodies.append(block(rng, (sx, sy, sz), at(x, y, z, rx, ry, rz), ice(), sides=4, jitter=0.22, lean=0.2,
                            soft=0.07, cuts=1, rough=0.045, tilt=0.05))
    for x, y, s, high in ((-3.2, -0.9, 1.0, 1.2), (-2.5, -1.7, 1.15, 0.95), (-1.35, -1.75, 0.7, 0.5), (0.2, -1.75, 0.65, 0.6),
                          (1.0, -1.9, 0.45, 0.3), (-3.6, -0.1, 0.8, 0.6), (3.4, -1.0, 0.6, 0.45), (-0.5, -2.1, 0.4, 0.3),
                          (0.95, -0.95, 0.5, 1.7), (0.35, -0.95, 0.4, 1.5), (-0.3, -0.85, 0.45, 1.6)):
        lift = 0.0 if high < 1.4 else 0.75
        high = high if high < 1.4 else 0.45
        bodies.append(block(rng, (s * 1.15, s, high), at(x, y, lift + high * 0.36, rx=rng.uniform(-0.3, 0.3),
                                                         ry=rng.uniform(-0.35, 0.35), rz=rng.uniform(0, 3)),
                            ice(), sides=5, cuts=3, soft=0.04, rough=0.03, tilt=0.25))
    carve(piece, bodies, "ice", 7600, 0.042)


def stillmere_standing_stone(piece):
    """Stillmere: a leaning marsh stone, bitten on one side, with the drowned eye carved in its face."""
    rng = piece.rng
    seed = 53
    planes = [((-1, 0, 0.1), 0.62), ((1, 0, 0.02), 0.6), ((0, -1, 0.05), 0.3), ((0, 1, 0.1), 0.32), ((0.12, 0, 1), 2.5),
              ((-0.75, 0, 0.66), 1.86), ((-0.95, 0, 0.4), 1.36), ((0.6, 0, 0.8), 2.2), ((0.7, -0.7, 0), 0.6),
              ((-0.7, 0.7, 0), 0.62), ((0, -0.6, 0.8), 2.12), ((0, 0, -1), 0.3)]
    eye = Vector((-0.06, 1.42))
    strokes = []
    # two lids that cross at the corners, long tails, and a spiral pupil
    lid = [(-0.42 + 0.84 * t, 0.3 * math.sin(math.pi * t) ** 0.8) for t in [i / 16 for i in range(17)]]
    strokes.append([(x, y) for x, y in lid] + [(0.5, -0.12), (0.5, -0.26)])
    strokes.append([(x, -y) for x, y in reversed(lid)] + [(-0.5, 0.12), (-0.5, 0.26)])
    strokes.append([(math.cos(a) * a * 0.0148, math.sin(a) * a * 0.0148) for a in [i * 0.4 for i in range(4, 33)]])
    strokes.append([(-0.34, -0.42), (-0.1, -0.5), (0.16, -0.47), (0.36, -0.36)])
    turn = math.radians(38)

    def cut(p):
        """0..1: how deep the chisel went here."""
        u, v = p[:, 0] - eye.x, p[:, 2] - eye.y
        x, z = u * math.cos(turn) + v * math.sin(turn), -u * math.sin(turn) + v * math.cos(turn)
        near = np.full(len(p), 9.0, np.float32)
        for line in strokes:
            for (ax, az), (bx, bz) in zip(line, line[1:]):
                ex, ez = bx - ax, bz - az
                t = np.clip(((x - ax) * ex + (z - az) * ez) / (ex * ex + ez * ez), 0, 1)
                near = np.minimum(near, np.hypot(x - ax - ex * t, z - az - ez * t))
        worn = np.clip(0.9 + gradient_noise(p * 2.4, seed + 12) * 0.7, 0.3, 1)
        return worn * np.clip(1 - (near / 0.042) ** 2, 0, 1) * (p[:, 1] < 0)

    def field(p):
        q = p + np.stack([gradient_noise(p * 1.1, seed + a) * 0.05 for a in range(3)], 1)
        d = hull(q, planes, 0.1)
        for x, z, r in ((0.68, 1.98, 0.27), (0.7, 1.55, 0.22)):
            bite = (np.linalg.norm((q - np.array((x, 0, z))) * np.array((1, 0.35, 1)), axis=1) - r)
            d = smooth_max(d, -bite, 0.05)
        relief, _ = chips(p, seed + 3, 0.55)
        d = d - relief * 0.035 * np.clip((p[:, 1] + 0.2) * 5, 0.12, 1) + fractal(p * 3.0, seed + 8, 3) * 0.018
        return (d + 0.055 * cut(p)) * 0.85

    def painter(p):
        v = (0.9 + 0.12 * gradient_noise(p * 1.4, seed + 21)) * (1 - 0.6 * cut(p))
        return np.stack([v * 0.97, v, v * 0.97], 1)

    carve(piece, [Body(field, 2.75, at(0, 0, -0.08, rx=-0.05, ry=math.radians(9), rz=math.radians(-14)), painter=painter)],
          "stone", 5600, 0.02)
    extra = [block(rng, (0.5, 0.42, 0.75), at(0.95, -0.35, 0.26, ry=0.22, rz=0.5), piece.tone(), sides=5, soft=0.12)]
    extra += pebbles(piece, 10, (1.0, 0.85, 1.6), (0.1, 0.24))
    carve(piece, extra, "rock", 1100, 0.024)
    carve(piece, [mound(rng, 1.7, 1.4, 0.2, rough=0.3)], "soil", 1000, 0.045)


def cedar_split_rock(piece):
    """Cedar Deep: a great boulder split by the cold, old resin running down the cleft."""
    rng = piece.rng
    bodies = []
    for x, y, z, sx, sy, sz, rx, ry, rz in (
            (-1.45, 0.3, 1.1, 2.1, 2.5, 2.7, -0.25, -0.38, 0.3), (-0.62, -0.7, 0.65, 1.5, 1.35, 1.95, -0.42, -0.3, -0.15),
            (0.3, 0.95, 1.6, 1.15, 1.3, 2.4, -0.1, 0.12, 0.3), (1.6, 0.35, 0.95, 2.3, 2.5, 2.35, -0.25, 0.2, -0.25),
            (2.65, 0.1, 0.5, 1.3, 1.8, 1.6, -0.15, 0.4, 0.3), (-2.6, 0.0, 0.45, 1.3, 1.6, 1.5, -0.15, -0.5, 0.1),
            (1.25, -1.0, 0.3, 1.0, 0.9, 1.1, -0.4, 0.2, 0.3), (-1.85, -1.05, 0.3, 1.0, 0.9, 1.0, -0.35, -0.35, 0.5),
            (0.1, 1.4, 0.7, 3.4, 1.5, 1.9, 0.2, 0.0, 0.0)):
        bodies.append(block(rng, (sx, sy, sz), at(x, y, z, rx, ry, rz), piece.tone(0.09, 0.05), sides=5, jitter=0.4,
                            lean=0.25, soft=0.035, cuts=4, rough=0.028, tilt=0.3))
    for x, y, s in ((-0.75, -1.75, 0.62), (0.0, -1.9, 0.4), (0.95, -1.65, 0.45), (1.45, -1.9, 0.34), (-1.35, -1.95, 0.3),
                    (2.1, -1.35, 0.5), (0.62, -2.15, 0.26), (-2.35, -1.2, 0.4)):
        bodies.append(block(rng, (s * 1.35, s, s * 0.8), at(x, y, s * 0.26, rx=rng.uniform(-0.3, 0.3),
                                                            ry=rng.uniform(-0.3, 0.3), rz=rng.uniform(0, 3)),
                            piece.tone(), sides=5, soft=0.06))
    carve(piece, bodies, "rock", 6600, 0.04)

    path = [Vector(v) for v in ((-0.1, 0.72, 2.2), (0.02, 0.48, 1.85), (0.2, 0.14, 1.4), (0.36, -0.25, 0.92),
                                (0.4, -0.72, 0.42), (0.34, -1.2, 0.04), (0.25, -1.7, -0.08))]
    widths = (0.2, 0.3, 0.34, 0.27, 0.22, 0.24, 0.26)
    seed = 19

    def resin(p):
        d = np.full(len(p), 9.0, np.float32)
        for a, b, wa, wb in zip(path, path[1:], widths, widths[1:]):
            e = b - a
            t = np.clip((p - np.array(a, np.float32)) @ np.array(e, np.float32) / e.length_squared, 0, 1)
            gap = np.linalg.norm(p - np.array(a, np.float32) - t[:, None] * np.array(e, np.float32), axis=1)
            d = -smooth_max(-d, -(gap - wa - (wb - wa) * t), 0.15)
        ropes = gradient_noise(p * np.array((4.5, 4.5, 1.0)), seed)
        return (d + ropes * 0.13) * 0.8
    carve(piece, [Body(resin, 3.2, at())], "resin", 1200, 0.028)


def vales_slab_crag(piece):
    """Eight Vales: slate beds standing on edge, slabs sliding off towards the valley."""
    rng = piece.rng
    seed = 733
    lean = (-0.76, 0.0, 0.65)
    paint = pick_tones(((1.0, 0.99, 0.95), (0.86, 0.89, 0.92), (0.74, 0.78, 0.86), (0.95, 0.9, 0.82), (0.82, 0.82, 0.94)))
    planes = [((-0.78, 0, 0.6), 2.3), ((1, 0, -0.16), 2.55), ((0, -1, 0.14), 1.6), ((0, 1, 0.1), 1.7),
              ((-0.1, 0.05, 1), 3.55), ((0.75, -0.65, 0), 2.65), ((0.7, 0.7, 0), 2.7), ((-0.66, -0.6, 0.45), 2.35),
              ((0, 0, -1), 0.3)]
    shape = dict(normal=lean, thickness=(0.24, 0.6), length=1.9)

    def field(p):
        q = p + np.stack([fractal(p * 0.5, seed + a, 2) * 0.15 for a in range(3)], 1)
        relief, _ = beds(p, seed, **shape)
        split, _ = chips(p, seed + 40, 0.8)
        return (hull(q, planes, 0.14) - relief * 0.3 * np.clip((3.75 - p[:, 2]) * 2, 0.15, 1) - split * 0.05) * 0.7

    bodies = [Body(field, 4.6, at(), painter=lambda p: paint(beds(p, seed, **shape)[1]))]
    for x, y, z, sx, sy, sz, ry in ((-2.6, -0.9, 0.45, 2.2, 0.9, 0.36, -0.72), (-2.95, 0.25, 0.4, 2.0, 1.1, 0.4, -0.66),
                                    (-1.7, -1.75, 0.5, 2.2, 0.7, 0.4, -0.7), (-0.4, -1.95, 0.4, 1.7, 0.6, 0.4, -0.62),
                                    (-3.2, -0.6, 0.12, 1.2, 0.8, 0.3, -0.2), (0.8, -1.95, 0.25, 1.1, 0.7, 0.4, -0.4),
                                    (-2.5, 1.1, 0.4, 1.9, 0.9, 0.35, -0.7), (1.9, -1.75, 0.18, 0.7, 0.6, 0.35, 0.2)):
        bodies.append(block(rng, (sx, sy, sz), at(x, y, z, ry=ry, rz=rng.uniform(-0.12, 0.12)),
                            paint(np.array([rng.randrange(1 << 31)]))[0], sides=5, jitter=0.4, lean=0.2, soft=0.14))
    bodies += pebbles(piece, 9, (2.7, 1.9, 1.2), (0.16, 0.4))
    carve(piece, bodies, "rock", 7600, 0.045, least=0.002)


def narrows_arch(piece):
    """The Narrows: a sea arch of warm rock, the passage 2.2 m wide."""
    rng = piece.rng
    seed = 421
    paint = pick_tones(((1, 0.97, 0.9), (0.93, 0.86, 0.76), (0.84, 0.8, 0.76), (0.98, 0.9, 0.78), (0.88, 0.84, 0.86)))
    planes = [((-0.92, 0, 0.36), 2.95), ((0.92, 0, 0.36), 3.0), ((0, -0.96, 0.24), 1.95), ((0, 0.96, 0.24), 1.95),
              ((0.06, 0, 1), 4.0), ((-0.62, 0, 0.78), 3.95), ((0.66, 0, 0.75), 3.9), ((-0.7, -0.7, 0.2), 2.75),
              ((0.7, -0.7, 0.2), 2.7), ((0, 0, -1), 0.3)]

    def field(p):
        q = p + np.stack([fractal(p * 0.55, seed + a, 2) * 0.32 for a in range(3)], 1)
        big, _ = chips(p, seed + 5, 1.15)
        small, _ = chips(p, seed + 6, 0.5)
        d = hull(q, planes, 0.25) - big * 0.42 - small * 0.09
        # the passage leans a little and opens towards the sea
        wide = 1.0 + (q[:, 1] < 0) * -q[:, 1] * 0.12
        x, z = (q[:, 0] - 0.05 - q[:, 1] * 0.12) / (1.2 * wide), (q[:, 2] - 1.3) / (1.25 * wide)
        passage = (np.sqrt(x * x + z * z) - 1) * 1.3
        return smooth_max(d, -passage - big * 0.2, 0.12) * 0.65

    bodies = [Body(field, 4.7, at(), painter=lambda p: paint(chips(p, seed + 5, 1.15)[1]))]
    for x, y, s, high in ((-1.75, -2.0, 1.3, 1.1), (-2.8, -1.1, 1.2, 1.4), (-0.85, -2.2, 0.8, 0.55), (1.8, -1.95, 1.25, 1.25),
                          (2.75, -0.9, 1.0, 1.0), (1.0, -1.95, 0.6, 0.45), (-2.9, 0.4, 0.9, 1.0), (2.95, 0.5, 0.9, 0.8),
                          (2.4, -2.15, 0.55, 0.45), (-2.2, -2.3, 0.5, 0.4)):
        bodies.append(block(rng, (s * 1.15, s, high), at(x, y, high * 0.36, rx=rng.uniform(-0.25, 0.25),
                                                         ry=rng.uniform(-0.25, 0.25), rz=rng.uniform(0, 3)),
                            paint(np.array([rng.randrange(1 << 31)]))[0], sides=5, soft=0.07, cuts=4, rough=0.05, tilt=0.25))
    # the knob on the crown
    bodies.append(block(rng, (1.0, 0.9, 1.0), at(1.1, 0.2, 3.95, rx=0.1, ry=0.25, rz=0.4), paint(np.array([77]))[0], soft=0.06,
                        cuts=4, tilt=0.3))
    carve(piece, bodies, "rock", 7600, 0.046, least=0.01)


def scrivenhold_ruin(piece):
    """Scrivenhold: a corner of old paving broken off with its bedding, fallen masonry on top."""
    rng = piece.rng
    grey = ((1, 0.98, 0.94), (0.9, 0.88, 0.86), (0.8, 0.8, 0.84), (0.94, 0.88, 0.8))
    blue, red = (0.5, 0.62, 0.95), (0.95, 0.42, 0.34)
    bodies = []
    # paving: four uneven rows of slabs
    y = -1.6
    for row in range(4):
        deep = (0.86, 0.72, 0.9, 0.72)[row]
        x = -1.6 + rng.uniform(-0.1, 0.1)
        col = 0
        while x < 1.45:
            w = min(rng.uniform(0.6, 1.1), 1.66 - x)
            tone = {(0, 2): blue, (1, 0): (0.72, 0.78, 0.95), (2, 2): blue}.get((row, col), rng.choice(grey))
            if not (row == 0 and col == 0):
                bodies.append(block(rng, (w - 0.02, deep - 0.02, 0.2),
                                    at(x + w / 2, y + deep / 2, 0.66 + rng.uniform(-0.02, 0.02), rx=rng.uniform(-0.03, 0.03),
                                       ry=rng.uniform(-0.03, 0.03), rz=rng.uniform(-0.025, 0.025)),
                                    tone, sides=4, jitter=0.05, lean=0.06, soft=0.2, cuts=0, rough=0.05, tilt=0.03))
            x += w
            col += 1
        y += deep
    # foundation course, set back under the bedding
    for side in range(4):
        t = -1.62
        while t < 1.5:
            w = min(rng.uniform(0.6, 1.2), 1.66 - t)
            c, s = math.cos(side * math.pi / 2), math.sin(side * math.pi / 2)
            px, py = t + w / 2, -1.36
            bodies.append(block(rng, (w - 0.02, 0.6, 0.36), at(px * c - py * s, px * s + py * c, 0.15,
                                                               rz=side * math.pi / 2 + rng.uniform(-0.05, 0.05)),
                                rng.choice(grey), sides=4, jitter=0.08, lean=0.05, soft=0.14, cuts=0, rough=0.06))
            t += w
    # fallen masonry
    for x, y, z, sx, sy, sz, rx, ry, rz in ((-0.75, 0.6, 1.3, 1.1, 0.85, 1.55, -0.2, -0.42, 0.25), (0.35, 1.25, 1.35, 1.15, 0.9, 1.5, 0.1, 0.3, 0.5),
                                            (-1.45, 0.95, 0.98, 0.65, 0.6, 0.6, 0, 0.2, 0.3), (1.2, 1.2, 1.05, 0.7, 0.65, 0.7, 0.2, 0, 0.8)):
        bodies.append(block(rng, (sx, sy, sz), at(x, y, z, rx, ry, rz), rng.choice(grey), sides=5, jitter=0.25, soft=0.06,
                            cuts=3, rough=0.035, tilt=0.15))
    for x, y, z, s in ((0.15, 0.55, 0.92, 0.42), (0.55, 0.7, 0.95, 0.46), (0.95, 0.7, 0.92, 0.4), (1.35, 0.7, 0.9, 0.36),
                       (-0.05, 0.9, 1.0, 0.45), (0.75, 0.95, 1.1, 0.4), (-1.35, 0.35, 0.9, 0.38), (-1.1, 0.05, 0.86, 0.26),
                       (1.25, 0.3, 0.85, 0.24), (0.35, 0.2, 0.84, 0.2), (-1.5, -0.2, 0.84, 0.22)):
        bodies.append(block(rng, (s * 1.15, s, s * 0.85), at(x, y, z, rx=rng.uniform(-0.3, 0.3), rz=rng.uniform(0, 3)),
                            rng.choice(grey), sides=5, soft=0.1, cuts=3, tilt=0.15))
    # the red one is meshed alone, or its colour would run into the slab below
    brick = block(rng, (0.62, 0.34, 0.2), at(-0.35, -0.12, 0.86, ry=-0.1, rz=0.4), red, sides=4, jitter=0.05,
                  lean=0.04, soft=0.15, cuts=0)
    carve(piece, [brick], "stone", 200, 0.02)
    bodies += pebbles(piece, 16, (1.9, 1.9, 1.2), (0.2, 0.52), lambda: rng.choice(grey), flat=0.7)
    carve(piece, bodies, "stone", 6800, 0.034)
    seed = 12

    def bedding(p):
        q = np.abs(p[:, :2]) - 1.5
        d = np.maximum(np.maximum(q[:, 0], q[:, 1]), np.abs(p[:, 2]) - 0.17)
        return (d + fractal(p * np.array((2.2, 2.2, 7)), seed, 3) * 0.07) * 0.8
    carve(piece, [Body(bedding, 2.3, at(0, 0, 0.45))], "soil", 900, 0.05)


PIECES = {
    "wall_drystone_a": lambda p: wall(p, (0.21, 0.18, 0.17, 0.15)),
    "wall_drystone_b": lambda p: wall(p, (0.25, 0.2, 0.18), cap="flat"),
    "wall_drystone_c": lambda p: wall(p, (0.19, 0.17, 0.15, 0.14)),
    "wall_end_a": wall_end,
    "wall_pillar_a": lambda p: pillar(p, 0.56, 5),
    "wall_pillar_b": lambda p: pillar(p, 0.5, 7, capped=False),
    "flagstones_a": lambda p: flagstones(p, 3, 4),
    "flagstones_b": lambda p: flagstones(p, 4, 4),
    "kerb_cobble_a": lambda p: kerb(p, 2),
    "kerb_cobble_b": lambda p: kerb(p, 1),
    "platform_plank_a": lambda p: platform(p, 9),
    "platform_plank_b": lambda p: platform(p, 7, height=0.45),
    "log_stack_a": lambda p: log_stack(p, 4, 1.4, 0.13),
    "log_stack_b": lambda p: log_stack(p, 3, 1.0, 0.15),
    "rock_cluster_a": lambda p: rock_cluster(p, [(-0.2, 0.08, 0.95, 0.8, 0.72, 0.4), (0.45, -0.1, 0.62, 0.55, 0.45, 2.0),
                                                 (0.05, -0.45, 0.45, 0.38, 0.26, 4.0)]),
    "rock_cluster_b": lambda p: rock_cluster(p, [(0.15, 0.12, 0.7, 0.62, 1.1, 1.3), (-0.42, -0.05, 0.75, 0.6, 0.5, 3.1),
                                                 (0.42, -0.35, 0.5, 0.46, 0.34, 5.0)]),
    "boulder_a": lambda p: rock(p, (2.3, 1.9, 1.75), at(), subdiv=4, cuts=17, strata=0.1),
    "boulder_b": lambda p: rock(p, (1.7, 1.5, 2.4), at(), subdiv=4, cuts=15, strata=0.13),
    "boulder_c": lambda p: rock(p, (2.8, 2.0, 1.2), at(), subdiv=4, cuts=16, strata=0.09),
    "roof_shingle_a": lambda p: roof(p, 0.22, 0.17),
    "roof_shingle_b": lambda p: roof(p, 0.28, 0.24),
    "fence_rail_a": lambda p: fence(p, (0.45, 0.85)),
    "fence_rail_b": lambda p: fence(p, (0.32, 0.62, 0.9)),
    "fence_rail_c": lambda p: fence(p, (), split=True),
    "fence_post": lambda p: (p.add(loft(p.rng, 1.1, 0.12, 0.12, chamfer=0.025, segments=4, wobble=0.07, twist=0.15),
                                   "post", at(0, 0, 0.5, ry=-math.pi / 2)),
                             p.add(stone(p.rng, 0.085, 0.085, 0.05, bevel=0.4, cuts=0, rough=0.02), "endgrain",
                                   at(0, 0, 1.062))),
}

# rocks from the approved boards concept-varieta-2026-12-24/<land>-1-rocce-terreni.jpg
LAND_PIECES = {
    "plains_overhang": plains_overhang,
    "plains_cairn": plains_cairn,
    "plains_millstone": plains_millstone,
    "floe_basalt": floe_basalt,
    "floe_ice_slabs": floe_ice_slabs,
    "stillmere_standing_stone": stillmere_standing_stone,
    "cedar_split_rock": cedar_split_rock,
    "vales_slab_crag": vales_slab_crag,
    "narrows_arch": narrows_arch,
    "scrivenhold_ruin": scrivenhold_ruin,
}


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else (
        [] if "-b" in sys.argv else sys.argv[1:])
    total = 0
    for name, build in {**PIECES, **LAND_PIECES}.items():
        if argv and name not in argv:
            continue
        piece = Piece(name)
        if name in LAND_PIECES:
            piece.sharp = 55.0
            piece.low = Piece(name + "_lod1")
            piece.low.sharp = 60.0
        build(piece)
        for version in (piece, piece.low):
            if version is not None:
                version.export()
                total += (OUT / f"{version.name}.glb").stat().st_size
    print(f"total {total / 1024 / 1024:.2f} MB")


if __name__ == "__main__":
    main()
