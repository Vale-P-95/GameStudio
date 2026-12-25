"""Pushes the relief of a bark into the mesh of a trunk, so its outline is as rough as its face.

The trunk of make_tree.py and make_conifer.py is a grid of rings and sides. Here the grid is
drawn again with a point every few centimetres, each point moves along the normal by the height
of the bark picture at its own UV, and Blender's decimation spends the triangles where the edges
of the plates are. The normals stay those of the smooth trunk: the normal map already holds the
slope of the plates, and with one source of slope the levels of detail share the same light.
"""

import json
from pathlib import Path

import bpy
import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree


class Bark:
    """The height of a bark made by tools/art/bark/make_bark.py, sampled by UV."""

    def __init__(self, folder, name):
        base = Path(folder) / f"tree_bark_{name}"
        facts = json.loads(base.with_suffix(".json").read_text())
        self.name, self.wide, self.relief = name, facts["wide_m"], facts["relief_m"]
        image = bpy.data.images.load(str(base) + "_albedo.webp")
        image.colorspace_settings.name = "Non-Color"
        w, h = image.size
        pixels = np.empty(w * h * 4, np.float32)
        image.pixels.foreach_get(pixels)
        bpy.data.images.remove(image)
        # Blender keeps the first row at the bottom, as the V of its UVs.
        full = pixels.reshape(h, w, 4)[..., 3]
        step = w // 512
        self.high = full[: h // step * step, : w // step * step].reshape(h // step, step, w // step, step).mean((1, 3))

    def at(self, u, v, soft):
        """Height 0..1 at a UV; `soft` (tiles) blurs what the mesh is too coarse to carry."""
        h, w = self.high.shape
        field = gaussian_filter(self.high, (soft * h / 2, soft * w), mode="wrap") if soft > 0 else self.high
        x, y = (u % 1.0) * w - 0.5, (v % 1.0) * h - 0.5
        x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
        fx, fy = x - x0, y - y0
        x1, y1 = (x0 + 1) % w, (y0 + 1) % h
        x0, y0 = x0 % w, y0 % h
        low = field[y0, x0] * (1 - fx) + field[y0, x1] * fx
        top = field[y1, x0] * (1 - fx) + field[y1, x1] * fx
        return low * (1 - fy) + top * fy

    def on_trunk(self, u, v, stretch, soft):
        """The same blend of repeats as storybook_bark.gdshader where the foot flares."""
        few = np.floor(stretch + 0.01)
        more = np.clip((stretch - few - 0.3) / 0.4, 0, 1)
        more = more * more * (3 - 2 * more)
        return self.at(u * few, v, soft) * (1 - more) + self.at(u * (few + 1), v, soft) * more


def roughen(mesh, start, rows, sides, bark, budget, fine_to, cell, join=None):
    """Replaces the grid added to `mesh` since vertex `start` with one that carries the relief.

    rows x (sides + 1) vertices; budget: triangles kept; fine_to: height (m) up to which the
    relief is full, it fades out in the next half; cell: spacing of the points (m); join: puts points and normals on the skin
    shared with the limbs and tells how free of them each point is (limb_joint.py).
    """
    shape = (rows, sides + 1)
    v = np.array(mesh.v[start:], float).reshape(*shape, 3)
    n = np.array(mesh.n[start:], float).reshape(*shape, 3)
    uv = np.array(mesh.uv[start:], float).reshape(*shape, 2)
    c = np.array(mesh.c[start:], float).reshape(*shape, 4)
    first_face = next(i for i, f in enumerate(mesh.f) if min(f) >= start)
    high = float(np.interp(fine_to * 1.5, v[..., 2].mean(1), np.arange(rows)))
    last = min(rows - 1, int(np.ceil(high)))
    # Rings: evenly spaced along the bole. Sides: enough for the widest ring.
    length = np.r_[0, np.cumsum(np.linalg.norm(np.diff(v[: last + 1], axis=0), axis=2).mean(1))]
    girth = np.linalg.norm(np.diff(v[: last + 1], axis=1), axis=2).sum(1)
    many_s = int(np.clip(np.percentile(girth, 80) / cell, sides, 900))
    many_t = int(np.clip(length[-1] / cell, last + 1, 1400))
    t_old, t_new = length, np.linspace(0, length[-1], many_t)
    s_old, s_new = np.linspace(0, 1, sides + 1), np.linspace(0, 1, many_s + 1)

    def redraw(field, smooth):
        field = field[: last + 1]
        across = field.copy()
        if smooth:
            across[:, -1] = across[:, 0]
            across = CubicSpline(s_old, across, axis=1, bc_type="periodic")(s_new)
        else:
            across = np.stack([[np.interp(s_new, s_old, row[:, k]) for k in range(field.shape[2])]
                               for row in field]).transpose(0, 2, 1)
        return PchipInterpolator(t_old, across, axis=0)(t_new)

    p, nn = redraw(v, True), redraw(n, True)
    nn /= np.linalg.norm(nn, axis=2, keepdims=True) + 1e-9
    free = 1.0
    if join:
        flat, faced, free = join(p.reshape(-1, 3), nn.reshape(-1, 3))
        p, nn, free = flat.reshape(p.shape), faced.reshape(p.shape), free.reshape(p.shape[:2])
    tex, col = redraw(uv, False), np.clip(redraw(c, False), 0, 1)
    soft = 0.35 * cell / bark.wide
    h = bark.on_trunk(tex[..., 0], tex[..., 1], 1 + 3 * (1 - col[..., 3]), soft)
    fade = np.clip((fine_to * 1.5 - p[..., 2]) / (fine_to * 0.5), 0, 1)
    # Crests stand a little out, furrows go in: the trunk keeps its girth and its collision.
    depth = (h - 0.62) * bark.relief * fade * free * min(1.0, girth.mean() / (bark.wide * 0.9))
    # The end rows must meet what is not redrawn: the rest of the trunk, a sawn face.
    depth[0] = depth[-1] = 0
    moved = p + nn * depth[..., None]
    moved[:, -1] = moved[:, 0]
    verts, faces = _decimate(moved, budget)
    tree = cKDTree(moved[:, :-1].reshape(-1, 3))
    _, near = tree.query(verts)
    ti, si = near // many_s, near % many_s
    # Correct the parameter of the points that decimation moved off the grid.
    ds = (np.roll(moved[:, :-1], -1, 1) - np.roll(moved[:, :-1], 1, 1)) / 2
    dt = np.gradient(moved[:, :-1], axis=0)
    off = verts - moved[ti, si]
    fs = si + np.clip((off * ds[ti, si]).sum(1) / ((ds[ti, si] ** 2).sum(1) + 1e-9), -0.7, 0.7)
    ft = np.clip(ti + np.clip((off * dt[ti, si]).sum(1) / ((dt[ti, si] ** 2).sum(1) + 1e-9), -0.7, 0.7), 0, many_t - 1)
    old_faces = [f for f in mesh.f[first_face:]]
    keep_rows = v[last:], n[last:], uv[last:], c[last:]
    for name in ("v", "n", "uv", "c"):
        del getattr(mesh, name)[start:]
    del mesh.f[first_face:]

    def sample(field, t, s):
        t0 = np.clip(np.floor(t).astype(int), 0, many_t - 2)
        s0 = np.clip(np.floor(s).astype(int), 0, many_s - 1)
        a, b = (t - t0)[:, None], (s - s0)[:, None]
        return ((field[t0, s0] * (1 - b) + field[t0, s0 + 1] * b) * (1 - a)
                + (field[t0 + 1, s0] * (1 - b) + field[t0 + 1, s0 + 1] * b) * a)

    # A triangle over the seam takes the points of its far side one turn further.
    split, out_v, out_s, out_t, out_f = {}, [], [], [], []
    for face in faces:
        s = fs[face]
        if s.max() - s.min() > many_s / 2:
            s = np.where(s < many_s / 2, s + many_s, s)
        corner = []
        for index, side in zip(face, s):
            key = (int(index), side > many_s + 1e-6 or side - fs[index] > 1)
            if key not in split:
                split[key] = len(out_v)
                out_v.append(verts[index])
                out_s.append(side)
                out_t.append(ft[index])
            corner.append(split[key])
        out_f.append(tuple(corner))
    out_s, out_t = np.array(out_s), np.array(out_t)
    beyond = np.maximum(out_s - many_s, 0) + np.minimum(out_s, 0)
    inside = np.clip(out_s, 0, many_s)
    texture = sample(tex, out_t, inside)
    texture[:, 0] += beyond / many_s * uv[0, -1, 0]
    normal = sample(nn, out_t, inside)
    normal /= np.linalg.norm(normal, axis=1, keepdims=True) + 1e-9
    mesh.add(out_v, normal, texture, np.clip(sample(col, out_t, inside), 0, 1), out_f)
    if last < rows - 1:
        # What is above keeps its rings.
        w = sides + 1
        grid = [(k * w + s, k * w + s + 1, (k + 1) * w + s + 1, (k + 1) * w + s)
                for k in range(rows - 1 - last) for s in range(sides)]
        mesh.add(*(part.reshape(-1, part.shape[-1]) for part in keep_rows), grid)
    return len(old_faces) * 2, len(out_f)


def _decimate(grid, budget):
    """Welds the closed grid, lets Blender collapse its flat edges, gives vertices and triangles."""
    rows, columns = grid.shape[0], grid.shape[1] - 1
    index = np.arange(rows * columns).reshape(rows, columns)
    right = np.roll(index, -1, 1)
    quads = np.stack([index[:-1], right[:-1], right[1:], index[1:]], -1).reshape(-1, 4)
    data = bpy.data.meshes.new("relief")
    data.from_pydata(grid[:, :-1].reshape(-1, 3).tolist(), [], quads.tolist())
    obj = bpy.data.objects.new("relief", data)
    bpy.context.scene.collection.objects.link(obj)
    # The two open rims must stay where the rest of the tree meets them.
    rim = obj.vertex_groups.new(name="free")
    rim.add(index[1:-1].ravel().tolist(), 1.0, "REPLACE")
    modifier = obj.modifiers.new("relief", "DECIMATE")
    modifier.ratio = min(1.0, budget / (len(quads) * 2))
    modifier.use_collapse_triangulate = True
    modifier.vertex_group = "free"
    modifier.vertex_group_factor = 1.0
    done = obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    verts = np.empty(len(done.vertices) * 3)
    done.vertices.foreach_get("co", verts)
    done.calc_loop_triangles()
    faces = np.empty(len(done.loop_triangles) * 3, int)
    done.loop_triangles.foreach_get("vertices", faces)
    bpy.data.objects.remove(obj)
    bpy.data.meshes.remove(data)
    return verts.reshape(-1, 3), faces.reshape(-1, 3)
