"""Modular pieces with real geometry that wear the 3D material library (triplanar: no UVs, no textures).

Run with Blender or with the bpy module:
    python tools/blender/library3d_pieces.py [name ...]
    blender -b -P tools/blender/library3d_pieces.py -- [name ...]

Writes one GLB per piece to assets/art/environments/library3d/pieces/. Metres, origin at ground
centre, length along X. Material slots are named by role (stone, joint, rock, wood = lying boards, post = upright timber,
bark, endgrain, shingle, shingle_dark);
Godot replaces them with library materials. Every piece is seeded by its name: same output each run.
"""
import math
import random
import sys
from pathlib import Path

import bpy  # first: the bpy module provides bmesh and mathutils
import bmesh
from mathutils import Matrix, Vector, noise

OUT = Path(__file__).resolve().parents[2] / "assets/art/environments/library3d/pieces"
ROLES = ["stone", "joint", "rock", "wood", "post", "bark", "endgrain", "shingle", "shingle_dark"]


class Piece:
    """Collects closed parts, each with a material role, into one mesh."""

    def __init__(self, name):
        self.name = name
        self.rng = random.Random(name)
        self.verts, self.faces, self.roles = [], [], []

    def add(self, bm, role, matrix=None):
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        if matrix is not None:
            bm.transform(matrix)
        # bmesh operators do not keep a stable element order: sort, so a rebuild gives the same file
        bm.verts.index_update()
        order = sorted(bm.verts, key=lambda v: (round(v.co.x, 5), round(v.co.y, 5), round(v.co.z, 5)))
        index = {v.index: len(self.verts) + i for i, v in enumerate(order)}
        self.verts += [v.co.copy() for v in order]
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
        mesh.validate()
        # bevels shade round, broken faces and board edges stay crisp
        mesh.set_sharp_from_angle(angle=math.radians(38))
        obj = bpy.data.objects.new(self.name, mesh)
        bpy.context.collection.objects.link(obj)
        OUT.mkdir(parents=True, exist_ok=True)
        path = OUT / f"{self.name}.glb"
        bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", export_texcoords=False,
                                  export_normals=True, export_materials="EXPORT", export_yup=True)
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


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else (
        [] if "-b" in sys.argv else sys.argv[1:])
    total = 0
    for name, build in PIECES.items():
        if argv and name not in argv:
            continue
        piece = Piece(name)
        build(piece)
        piece.export()
        total += (OUT / f"{name}.glb").stat().st_size
    print(f"total {total / 1024 / 1024:.2f} MB")


if __name__ == "__main__":
    main()
