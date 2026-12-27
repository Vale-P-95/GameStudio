"""Rocks of Stillmere, after the plate stillmere-1-rocce-terreni: erratics left by the ice, blue-grey, broken in
flat faces with hard edges, nests of the flat dark stones the Slow drags along its bed, and the hummocks that stay at the
edge of a pool where roots hold the peat and the water carries the rest away.

Usage: python make_stillmere_rocks.py <out_dir> [name ...]
The erratics have the box of boulder_a, b and c (make_boulder.py), so they take their place in the
dressing rules without moving a collision. The vertex colour is a tint that storybook_stone.gdshader multiplies with
its paint; the moss on the faces that look up comes from the shader.
"""

import sys
from pathlib import Path

import bpy
import bmesh  # noqa: I001 - comes with bpy, after it
import numpy as np
from mathutils import kdtree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_standing_stone import step, waves  # noqa: E402

BOULDER_TRIANGLES = (6800, 1500, 240)
PEBBLE_TRIANGLES = (3000, 800, 220)
HUMMOCK_TRIANGLES = (2600, 700, 150)
# Box of the boulder each one replaces: low and high corner, Blender axes (m).
BOXES = {"st_boulder_a": ((-0.762, -0.737, -0.245), (0.756, 0.730, 0.672)),
         "st_boulder_b": ((-0.965, -0.691, -0.143), (0.822, 0.527, 0.407)),
         "st_boulder_c": ((-0.845, -0.654, -0.340), (0.857, 0.683, 0.765))}
FOOT = 0.45
PALE = np.array([1.0, 0.95, 0.86])
BLUE = np.array([0.80, 0.88, 0.97])
VIOLET = np.array([0.47, 0.48, 0.67])
WET = np.array([0.10, 0.10, 0.13])
# River stones of the plate: slate blue, dark slate, warm brown, grey, violet grey.
RIVER = np.array([[0.40, 0.46, 0.56], [0.27, 0.31, 0.38], [0.52, 0.42, 0.35], [0.50, 0.51, 0.53],
                  [0.38, 0.36, 0.46]])


def ball(detail):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=detail, radius=1.0)
    item = bpy.context.object
    points = np.array([v.co[:] for v in item.data.vertices])
    faces = np.array([p.vertices[:] for p in item.data.polygons])
    bpy.data.objects.remove(item)
    return points, faces


def erratic(name, seed):
    """A block the ice let fall: flat breaks that meet in hard edges, halves that slipped along the joints, chips
    along the arrises, a rounder crown where the moss lies, a dark wet foot."""
    rng = np.random.default_rng(seed)
    way, faces = ball(8)
    planes = []
    for count, low, high, near, far in ((7, -0.10, 0.30, 0.76, 1.0), (6, 0.45, 0.95, 0.78, 0.96),
                                        (3, 1.8, 4.0, 0.80, 0.90)):
        turn = rng.uniform(0, 6.28)
        for i in range(count):
            a = turn + (i + rng.uniform(-0.42, 0.42)) * 2 * np.pi / count
            n = np.array([np.cos(a), np.sin(a), rng.uniform(low, high)])
            planes.append((n / np.linalg.norm(n), rng.uniform(near, far)))
    normals = np.array([n for n, _ in planes])
    # Two joints split the block: what lies beyond one has slipped inwards, so every face it crosses makes a step.
    depth = np.zeros(len(way))
    seam = np.zeros(len(way))
    for turn, slip in ((rng.uniform(0, 3.1), 0.11), (rng.uniform(0, 3.1), 0.07)):
        n = np.array([np.cos(turn), np.sin(turn), rng.uniform(-0.7, 0.7)])
        line = way @ (n / np.linalg.norm(n)) - rng.uniform(0.05, 0.35)
        line += 0.075 * waves(way, rng, 2.6) + 0.022 * waves(way, rng, 9.0)
        depth -= slip * step(-0.012, 0.012, line) * step(-0.9, 0.5, waves(way, rng, 1.6))
        crack = np.exp(-(line / 0.016) ** 2) * step(-0.7, 0.4, waves(way, rng, 2.2))
        depth -= 0.05 * crack
        seam = np.maximum(seam, crack)
    warped = way + 0.022 * np.stack([waves(way, rng, 2.4) for _ in range(3)], -1)
    reach = np.stack([np.maximum(warped @ n, 1e-4) / h for n, h in planes], -1)
    radius = 1 / np.maximum(reach.max(-1), 1 / 1.05)
    points = way * (radius + depth)[:, None]
    tone = rng.uniform(0.62, 1.0, len(planes))[reach.argmax(-1)]
    order = np.sort(reach, -1)
    arris = np.exp(-((order[:, -1] - order[:, -2]) / 0.045) ** 2)
    # Chips: flat cuts, most of them on the arrises, where a stone breaks.
    share = arris + 0.05
    share = share / share.sum()
    chip = np.zeros(len(points))
    for size in np.concatenate([rng.uniform(0.20, 0.34, 12), rng.uniform(0.06, 0.16, 70)]):
        at = points[rng.choice(len(points), p=share)]
        n = at / np.linalg.norm(at) + rng.normal(0, 0.22, 3)
        n /= np.linalg.norm(n)
        near = 1 - step(size * 1.4, size * 2.2, np.linalg.norm(points - at, axis=1))
        over = np.maximum((points - at) @ n + size ** 2 * rng.uniform(0.35, 0.65), 0) * near * 0.95
        points -= over[:, None] * n
        chip = np.where(over > 0.002, rng.uniform(-0.4, 1.0), chip)
    # Every break is itself a patchwork of smaller ones: angular pieces, each tilted and lit on its own.
    seeds = points[rng.choice(len(points), 110)]
    bent = points + 0.03 * np.stack([waves(points, rng, 6.0) for _ in range(3)], -1)
    piece = np.zeros(len(points), int)
    least = np.full(len(points), np.inf)
    for i, at in enumerate(seeds):
        far = ((bent - at) ** 2 * np.array([1.0, 1.0, 1.8])).sum(-1) * rng.uniform(0.5, 1.6)
        piece = np.where(far < least, i, piece)
        least = np.minimum(far, least)
    tilt = rng.normal(0, 0.13, (len(seeds), 3))[piece]
    lift = ((points - seeds[piece]) * tilt).sum(-1) + rng.uniform(-0.012, 0.004, len(seeds))[piece]
    lift *= 1 - 0.8 * step(0.40, 0.75, way[:, 2])  # worn round under the moss
    points *= (1 + np.clip(lift, -0.035, 0.02) / np.maximum(np.linalg.norm(points, axis=1), 0.3))[:, None]
    chip += rng.uniform(-0.8, 0.7, len(seeds))[piece]
    # Tool-like ripples of a break, and the grain.
    ripple = waves(points * np.array([1, 1, 2.6]), rng, 7.0)
    grain = 0.5 * waves(points, rng, 13.0) + 0.5 * waves(points, rng, 27.0)
    points += ((0.009 * np.abs(ripple) + 0.006 * grain)
               / np.maximum(np.linalg.norm(points, axis=1), 0.3))[:, None] * points
    points[:, :2] *= (1.05 - 0.12 * step(-0.2, 1.0, points[:, 2]))[:, None]
    points[:, 2] = np.maximum(points[:, 2], -FOOT)
    low, high = (np.array(side) for side in BOXES[name])
    points = (points - points.min(0)) / np.ptp(points, axis=0) * (high - low) + low

    colour = BLUE * tone[:, None]
    up = step(0.0, 0.8, normals[reach.argmax(-1), 2])
    colour += (PALE - colour) * (0.40 * up + 0.35 * arris * step(-0.2, 0.5, waves(way, rng, 4.0)))[:, None]
    colour *= (1 + 0.26 * chip + 0.10 * np.clip(grain, -1, 1) - 0.10 * step(0.2, 0.9, ripple))[:, None]
    # Violet low down; then the ragged line up to which the bog wets the stone, a hand over the ground: the
    # dressing sinks these stones to about half of their box.
    tall = (points[:, 2] - low[2]) / (high[2] - low[2])
    shade = (1 - step(0.52, 0.85, tall + 0.10 * waves(way, rng, 2.6)))[:, None]
    colour += (VIOLET - colour) * 0.55 * shade
    wet = 1 - step(0.545, 0.585, tall + 0.05 * waves(way, rng, 3.4) + 0.02 * waves(way, rng, 11.0))
    colour += (WET - colour) * (0.85 * wet)[:, None]
    colour *= (1 - 0.85 * seam)[:, None]
    return points, faces, np.clip(colour, 0, 1)


def pebble(rng, size):
    """A flat stone worn by the water: oval, never quite even, paler on the crown."""
    way, faces = ball(4)
    way = way * (1 + 0.09 * waves(way, rng, 1.2))[:, None]
    shape = np.sign(way) * np.abs(way) ** np.array([0.92, 0.92, 0.85])
    points = shape * np.array([1.0, rng.uniform(0.62, 0.88), rng.uniform(0.26, 0.42)]) * size
    a = rng.uniform(0, 6.28)
    lean = rng.uniform(-0.22, 0.22, 2)
    points[:, 2] += points[:, 0] * lean[0] + points[:, 1] * lean[1]
    points[:, :2] = points[:, :2] @ np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]])
    tint = RIVER[rng.choice(len(RIVER), p=[0.30, 0.28, 0.18, 0.12, 0.12])] * rng.uniform(0.85, 1.15)
    veil = 0.62 + 0.42 * step(-0.2, 0.9, way[:, 2]) + 0.05 * waves(way, rng, 3.0)
    return points, faces, np.clip(tint * veil[:, None], 0, 1)


def nest(name, seed):
    """Stones packed as the current leaves them: the big ones on top, the small ones between."""
    rng = np.random.default_rng(seed)
    placed, parts = [], []
    for size in np.concatenate([rng.uniform(0.20, 0.30, 5), rng.uniform(0.11, 0.17, 12),
                                rng.uniform(0.045, 0.09, 44)]):
        for _ in range(60):
            a, far = rng.uniform(0, 6.28), np.sqrt(rng.uniform(0, 1)) * (0.55 + 0.45 * (size < 0.18))
            at = np.array([np.cos(a) * far * 0.95, np.sin(a) * far * 0.68])
            if all(np.hypot(*(at - p)) > 0.74 * (size + s) for p, s in placed):
                break
        else:
            continue
        placed.append((at, size))
        points, faces, colour = pebble(rng, size)
        parts.append((points + [at[0], at[1], size * 0.12], faces, colour))
    count = np.cumsum([0] + [len(p[0]) for p in parts])
    return (np.concatenate([p[0] for p in parts]),
            np.concatenate([p[1] + c for p, c in zip(parts, count)]),
            np.concatenate([p[2] for p in parts]))


def hummock(name, seed):
    """Turf on a block of eaten peat: the crown overhangs, roots hang down the flank, the foot slumps outwards."""
    rng = np.random.default_rng(seed)
    turns, rings = 176, 64
    a = np.arange(turns) * 2 * np.pi / turns
    t = np.linspace(0, 1, rings) ** 0.9
    ring, turn = np.meshgrid(t, a, indexing="ij")
    around = np.stack([np.cos(turn), np.sin(turn), ring * 2.2], -1).reshape(-1, 3)
    # Crown, lip, hollow under it, foot: radius and height along the way down.
    way = (0.0, 0.30, 0.46, 0.52, 0.56, 0.66, 0.80, 0.92, 1.0)
    radius = np.interp(ring, way, (0.0, 0.34, 0.55, 0.60, 0.585, 0.54, 0.555, 0.60, 0.66)).ravel()
    height = np.interp(ring, way, (0.34, 0.31, 0.245, 0.20, 0.17, 0.12, 0.04, -0.03, -0.14)).ravel()
    ring, turn = ring.ravel(), turn.ravel()
    flat = around * np.array([1, 1, 0])
    outline = 1 + 0.10 * waves(flat, rng, 1.6) + 0.05 * waves(flat, rng, 4.2)
    flank = step(0.50, 0.60, ring) * (1 - step(0.90, 1.0, ring))
    # Water cuts gullies between the roots.
    gully = np.clip(waves(flat, rng, 6.0), -1, 1)
    radius = radius * outline + 0.060 * flank * gully
    radius += 0.016 * waves(around, rng, 9.0) * step(0.5, 0.6, ring)
    radius += 0.03 * waves(flat, rng, 8.0) * step(0.42, 0.52, ring) * (1 - step(0.56, 0.64, ring))
    root = np.zeros_like(ring)
    for _ in range(34):
        start, end = rng.uniform(0.50, 0.56), rng.uniform(0.82, 1.02)
        path = rng.uniform(0, 6.28) + rng.uniform(-0.5, 0.5) * (ring - 0.5)
        path = path + rng.uniform(0.03, 0.08) * np.sin(ring * rng.uniform(6, 12) + rng.uniform(0, 6))
        off = (turn - path + np.pi) % (2 * np.pi) - np.pi
        thick = rng.uniform(0.030, 0.065) * (1.15 - 0.6 * (ring - start) / (end - start))
        here = np.exp(-(off / thick) ** 2) * step(start - 0.03, start + 0.03, ring) * (1 - step(end - 0.08, end, ring))
        root = np.maximum(root, here)
    radius += 0.052 * root
    tuft = waves(flat * radius[:, None], rng, 14.0)
    height += (0.035 * waves(flat * radius[:, None], rng, 5.0) + 0.010 * tuft) * (1 - step(0.45, 0.56, ring))
    points = np.stack([np.cos(turn) * radius, np.sin(turn) * radius * 0.88, height], -1)
    faces = []
    for i in range(rings - 1):
        for j in range(turns):
            k = (j + 1) % turns
            faces += [(i * turns + j, (i + 1) * turns + j, (i + 1) * turns + k),
                      (i * turns + j, (i + 1) * turns + k, i * turns + k)]
    # Layers of the cut in the plate: brown under the turf, a black band of old peat, brown again.
    band = height + 0.02 * waves(flat, rng, 3.0)
    black = step(0.07, 0.09, band) * (1 - step(0.14, 0.16, band))
    colour = np.array([0.34, 0.31, 0.31]) * (0.85 + 0.12 * np.clip(waves(around, rng, 7.0), -1, 1))[:, None]
    colour += (np.array([0.13, 0.12, 0.16]) - colour) * (0.85 * black)[:, None]
    colour *= (1 - 0.30 * np.clip(-gully, 0, 1) * flank)[:, None]
    colour += (np.array([0.52, 0.47, 0.45]) - colour) * np.clip(root * 1.1, 0, 1)[:, None]
    turf = 1 - step(0.46, 0.54, ring + 0.03 * waves(flat, rng, 9.0))
    colour += (np.array([0.62, 0.62, 0.62]) - colour) * turf[:, None]
    return points, np.array(faces), np.clip(colour, 0, 1)


def paint_corners(mesh, points, colours):
    """Colours the thinned mesh inside each face, not at its edge: a break keeps its own tone up to the edge instead
    of fading into the next one, which made the stones look like cushions. Corners that share a normal share a
    colour, so no vertex is added to the file."""
    tree = kdtree.KDTree(len(points))
    for i, at in enumerate(points):
        tree.insert(at, i)
    tree.balance()
    where = np.array([v.co[:] for v in mesh.vertices])
    corners = np.array([p.vertices[:] for p in mesh.polygons])
    spots = where[corners] * 0.72 + where[corners].mean(1, keepdims=True) * 0.28
    seen = np.array([colours[[hit[1] for hit in tree.find_n(at, 4)]].mean(0) for at in spots.reshape(-1, 3)])
    turned = np.array([n.vector[:] for n in mesh.corner_normals])
    keys = np.c_[corners.ravel(), np.round(turned * 200)]
    group = np.unique(keys, axis=0, return_inverse=True)[1].ravel()
    count = np.bincount(group)
    shared = np.stack([np.bincount(group, seen[:, c]) / count for c in range(3)], -1)[group]
    paint = mesh.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
    paint.data.foreach_set("color", np.c_[shared, np.ones(len(shared))].ravel())
    mesh.color_attributes.active_color = paint


PIECES = (("st_boulder_a", erratic, 13, BOULDER_TRIANGLES, 0.28),
          ("st_boulder_b", erratic, 27, BOULDER_TRIANGLES, 0.28),
          ("st_boulder_c", erratic, 41, BOULDER_TRIANGLES, 0.28),
          ("st_pebbles_a", nest, 5, PEBBLE_TRIANGLES, 1.1),
          ("st_pebbles_b", nest, 12, PEBBLE_TRIANGLES, 1.1),
          ("st_hummock_a", hummock, 3, HUMMOCK_TRIANGLES, 1.3),
          ("st_hummock_b", hummock, 9, HUMMOCK_TRIANGLES, 1.3))


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    out = Path(argv[0])
    out.mkdir(parents=True, exist_ok=True)
    for name, build, seed, triangles, angle in PIECES:
        if argv[1:] and name not in argv[1:]:
            continue
        for level, wanted in enumerate(triangles):
            bpy.ops.wm.read_factory_settings(use_empty=True)
            points, faces, colours = build(name, seed)
            mesh = bpy.data.meshes.new(f"{name}_LOD{level}")
            mesh.from_pydata(points.tolist(), [], faces.tolist())
            mesh.validate()
            weld = bmesh.new()  # the crown of a hummock is one point, not a ring of them
            weld.from_mesh(mesh)
            bmesh.ops.remove_doubles(weld, verts=weld.verts, dist=1e-6)
            weld.to_mesh(mesh)
            weld.free()
            item = bpy.data.objects.new(mesh.name, mesh)
            bpy.context.collection.objects.link(item)
            bpy.context.view_layer.objects.active = item
            item.select_set(True)
            thin = item.modifiers.new("thin", "DECIMATE")
            thin.ratio = wanted / len(mesh.polygons)
            bpy.ops.object.modifier_apply(modifier="thin")
            mesh.materials.append(bpy.data.materials.new("stone"))
            bpy.ops.object.shade_smooth_by_angle(angle=angle)
            paint_corners(item.data, points, colours)
            bpy.ops.export_scene.gltf(filepath=str(out / f"{mesh.name}.glb"), export_format="GLB",
                                      export_yup=True, export_tangents=False, export_apply=True,
                                      export_vertex_color="ACTIVE", export_all_vertex_colors=False)
            print(mesh.name, len(mesh.polygons), "tris")


if __name__ == "__main__":
    main()
