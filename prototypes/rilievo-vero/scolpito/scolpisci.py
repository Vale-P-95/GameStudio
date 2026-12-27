"""PROTOTYPE - NOT FOR PRODUCTION
Turns a plain shape with UV in metres and a relief material into a carved mesh: triangles only where
the relief needs them, four nested levels (4, 8, 16, 32 mm of error) over one vertex buffer.
A shape is a set of charts: a map (s, t) -> 3D in metres (s to the right, t DOWN, seen from outside),
outlines (outer ring, holes) and, for open edges, a skirt that turns inwards.
Usage: python3 scolpisci.py casetta            pieces of the test house -> cotto/*.bin
       python3 scolpisci.py file.glb|obj --materiale old_brick [--uv-m 1.0]"""
import json
import os
import struct
import sys
import time

os.environ.setdefault("NUMBA_CACHE_DIR", "/tmp/numba_scolpito")
sys.dont_write_bytecode = True
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates  # noqa: E402
from scipy.spatial import Delaunay  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from triangola import importance, refine, twins  # noqa: E402

MATERIALS = HERE + "/../materiali"
LEVELS = (0.004, 0.008, 0.016, 0.032)


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


class Material:
    """Height in 0..1 with 1 = outwards, whatever the sign of the file: the normal map decides."""

    def __init__(self, name, blur=0.8):
        data = json.load(open(f"{MATERIALS}/{name}.json"))
        self.name, self.tile, self.depth = name, data["tile_m"], data["depth_m"]
        q = np.asarray(Image.open(f"{MATERIALS}/{name}_h.png").convert("L")).astype(np.float32)
        self.sign = height_sign(q, f"{MATERIALS}/{name}_nr.png")
        q = q if self.sign > 0 else 255 - q
        h = q.copy()
        for _ in range(16):  # removes the 8 bit stairs, stays within one step of the file
            h = np.clip(gaussian_filter(h, 1.2, mode="wrap"), q - 1, q + 1)
        self.clean = h / 255
        self.h = gaussian_filter(self.clean, blur, mode="wrap")
        self.n = len(q)

    def height(self, uv):
        c = uv * (self.n / self.tile) - 0.5
        return map_coordinates(self.h, [c[..., 1], c[..., 0]], order=1, mode="grid-wrap")


def height_sign(q, normal_file):
    n = np.asarray(Image.open(normal_file).resize(q.shape[::-1], Image.BOX)).astype(np.float32) / 127.5 - 1
    g = np.roll(q, -1, 1) - np.roll(q, 1, 1)
    return 1 if np.corrcoef(-g.ravel(), n[..., 0].ravel())[0, 1] > 0 else -1


class Curve:
    """Flat line made of straight runs and arcs, by arc length: [(length, turn in degrees), ...]."""

    def __init__(self, start, heading, runs):
        self.runs, p, a, s = [], np.array(start, float), np.radians(heading), 0.0
        for length, turn in runs:
            k = np.radians(turn) / length
            self.runs.append((s, p.copy(), a, k))
            p = p + self._step(length, a, k)
            a += k * length
            s += length
        self.length = s

    @staticmethod
    def _step(d, a, k):
        d = np.asarray(d, float)
        if abs(k) < 1e-9:
            return np.stack([d * np.cos(a), d * np.sin(a)], -1)
        return np.stack([(np.sin(a + k * d) - np.sin(a)) / k, (np.cos(a) - np.cos(a + k * d)) / k], -1)

    def at(self, s):
        """Position and heading."""
        s = np.asarray(s, float)
        out, head = np.zeros(s.shape + (2,)), np.zeros(s.shape)
        for i, (s0, p, a, k) in enumerate(self.runs):
            m = s >= s0 if i else np.ones(s.shape, bool)
            out[m] = p + self._step(s[m] - s0, a, k)
            head[m] = a + k * (s[m] - s0)
        return out, head


def sweep(path, profile, extra=None):
    """Path in plan (x, z), walked with the outside on its RIGHT hand side seen from above with z
    down the page... kept simple: outward = (-sin, cos) of the heading. Profile (outwards, y), top first."""
    def geo(P):
        s, t = P[..., 0], P[..., 1]
        p, a = path.at(s)
        q, _ = profile.at(t)
        off = q[..., 0] + (extra(s, t, q[..., 1]) if extra else 0.0)
        return np.stack([p[..., 0] - np.sin(a) * off, q[..., 1], p[..., 1] + np.cos(a) * off], -1)
    return geo


def plane(origin, s_dir, t_dir):
    o, a, b = (np.array(v, float) for v in (origin, s_dir, t_dir))
    return lambda P: o + P[..., :1] * a + P[..., 1:] * b


class Side:
    """One run of an outline. `pts` = polyline in (s, t); a straight run gets its own points by
    error, a drawn polyline (trimmed eave) keeps all of them at every level.
    `skirt` = metres it turns inwards below the lowest relief; `lean` = how much it draws back on the
    way; `hollow` = (thickness, depth) of an open end, as in a roof tile."""

    def __init__(self, pts, skirt=0.0, lean=0.0, hollow=None):
        self.pts, self.skirt, self.lean, self.hollow = np.array(pts, float), skirt, lean, hollow

    def rows(self, deep):
        """Section of the skirt: (down, back, light)."""
        if not self.hollow:
            return [(0, 0, 1.0), (deep, deep * self.lean, 1.0)]
        wall = min(self.hollow[0], deep)
        back = self.hollow[1] if deep > wall * 2.5 else 0.0
        return [(0, 0, 1.0), (wall, 0, 1.0), (wall, back, 0.45), (deep, back, 0.12 if back else 0.8)]


def ring(corners, skirts=()):
    """Closed outline from corners; `skirts` = {side index: depth}."""
    skirts = dict(skirts)
    n = len(corners)
    return [Side([corners[i], corners[(i + 1) % n]], skirts.get(i, 0.0)) for i in range(n)]


class Chart:
    def __init__(self, geo, rings, uv=(0.0, 0.0), h0=0.5, amp=1.0, uv_map=None, seam=None, frame=None):
        self.geo, self.rings, self.uv_off = geo, rings, np.array(uv, float)
        self.h0, self.amp, self.uv_map, self.seam, self.frame_of = h0, amp, uv_map, seam, frame
        self.shared = []

    def uv(self, P):
        return (self.uv_map(P) if self.uv_map else P) + self.uv_off

    def frame(self, P):
        """Position, outward normal and tangent of the SMOOTH surface."""
        if self.frame_of:
            return self.frame_of(P)
        e = 5e-4
        ds = self.geo(P + [e, 0]) - self.geo(P - [e, 0])
        dt = self.geo(P + [0, e]) - self.geo(P - [0, e])
        n = unit(np.cross(dt, ds))
        o = np.zeros(2)  # the map to the picture is linear: turn (1, 0) of the picture back
        J = np.stack([self.uv(o + [1, 0]) - self.uv(o), self.uv(o + [0, 1]) - self.uv(o)], -1)
        a = np.linalg.solve(J, [1.0, 0.0])
        t = unit(ds * a[0] + dt * a[1])
        return self.geo(P), n, t

    def lift(self, mat, P):
        a = self.amp(P) if callable(self.amp) else self.amp
        return mat.depth * a * (mat.height(self.uv(P)) - self.h0)


def key(p):
    return tuple(np.round(np.asarray(p) * 2000).astype(int))


def spread(normals):
    """One direction for a point shared by faces, long enough that every face keeps its plane."""
    m = unit(np.sum(normals, 0))
    return m / max(min(float(m @ n) for n in normals), 0.5)


def carve(charts, mat, levels=LEVELS, grid=0.003, blend=0.045, name=""):
    """-> dict of vertex arrays + one index list per level (finest first)."""
    start = time.time()
    order = sorted(levels, reverse=True)
    # 1. Corners: one displacement for every chart that meets there.
    corners = {}
    for c in charts:
        for r in c.rings:
            for side in r:
                P = side.pts[0]
                p, n, _ = c.frame(P[None])
                corners.setdefault(key(p[0]), []).append((p[0], n[0], c.lift(mat, P[None])[0]))
    for k, v in corners.items():
        corners[k] = (v[0][0], np.mean([x[2] for x in v]) * spread([x[1] for x in v]))
    # 2. Sides: the same points, in the same places, for the two charts that share one.
    table = {}
    for c in charts:
        c.shared = []
        for r in c.rings:
            for side in r:
                a, b = c.geo(side.pts[:1])[0], c.geo(side.pts[-1:])[0]
                mid = c.geo((side.pts[:1] + side.pts[-1:]) / 2)[0]
                straight = len(side.pts) == 2
                k = tuple(sorted((key(a), key(b)))) + (key(mid) if straight else (id(side),),)
                side.flip = key(a) > key(b)
                table.setdefault(k, []).append((c, side))
    for uses in table.values():
        c, side = uses[0]
        length = np.linalg.norm(np.diff(side.pts, axis=0), axis=1)
        fixed = len(side.pts) > 2
        if fixed:
            q = np.concatenate([[0], np.cumsum(length)]) / length.sum()
        else:
            q = np.linspace(0, 1, max(2, int(np.ceil(length[0] / grid))) + 1)
        if side.flip:
            q = 1 - q[::-1]
        rows = []
        for c2, s2 in uses[:2]:
            P = side_points(s2, q)
            p, n, _ = c2.frame(P)
            rows.append((p, n, c2.lift(mat, P)))
        lift = np.mean([x[2] for x in rows], 0)
        if len(rows) == 1:
            D = lift[:, None] * rows[0][1]
        else:
            m = unit(rows[0][1] + rows[1][1])
            D = lift[:, None] * m / np.maximum((m * rows[0][1]).sum(-1, keepdims=True), 0.5)
        run = q * length.sum()
        for end, i in ((run, 0), (run[-1] - run, -1)):
            D0 = corners[key(rows[0][0][i])][1]
            D = D0 + (D - D0) * smooth(end / blend)[:, None]
        S = rows[0][0] + D
        weight = np.full(len(q), 1e9) if fixed else importance(S)
        edge = {"q": q, "D": D, "S": S, "imp": weight, "n": len(rows)}
        for c2, s2 in uses:
            s2.edge = edge
            if len(rows) > 1 and len(s2.pts) == 2:
                c2.shared.append(s2)
    # 3. First triangulation of every chart; a boundary run it misses gets a middle point.
    for _ in range(12):
        missing = [m for c in charts for m in open_chart(c, grid, order[0])]
        for edge, i in missing:
            edge["imp"][i] = 1e9
        if not missing:
            break
    # 4. Fields on the grid, then the levels from coarse to fine.
    parts, stats = [], []
    for c in charts:
        parts.append(refine_chart(c, mat, grid, order, blend))
    out = assemble(parts, charts, mat, order)
    out["info"] = {"name": name, "material": mat.name, "tile_m": mat.tile, "depth_m": mat.depth,
                   "levels": list(levels), "seconds": round(time.time() - start, 1)}
    return out


def side_points(side, q):
    """Points (s, t) of a side for parameters q given from the canonical end."""
    if len(side.pts) == 2:
        q = 1 - q if side.flip else q
        return side.pts[0] + (side.pts[1] - side.pts[0]) * q[:, None]
    return side.pts[::-1] if side.flip else side.pts


def side_level(side, eps):
    """Ordered (P, S) of a side at a level, without its last point."""
    e = side.edge
    i = np.flatnonzero(e["imp"] > eps)
    if side.flip:
        i = i[::-1]
    return i[:-1]


def open_chart(c, grid, eps):
    """Constrained start: outline at the coarsest level + a sparse inner lattice."""
    c.lo = np.min([s.pts.min(0) for r in c.rings for s in r], 0)
    c.hi = np.max([s.pts.max(0) for r in c.rings for s in r], 0)
    c.shape = tuple(np.ceil((c.hi - c.lo) / grid).astype(int)[::-1] + 1)
    P, S, tag, edges = [], [], [], []
    for r in c.rings:
        first = len(P)
        for side in r:
            q = side_points(side, side.edge["q"])
            for i in side_level(side, eps):
                P.append((q[i] - c.lo) / grid)
                S.append(side.edge["S"][i])
                tag.append((side, i))
        n = len(P) - first
        edges += [(first + i, first + (i + 1) % n) for i in range(n)]
    P = np.array(P)
    if not hasattr(c, "inside"):
        img = Image.new("L", c.shape[::-1], 0)
        d = ImageDraw.Draw(img)
        for k, r in enumerate(c.rings):
            d.polygon([tuple(x) for s in r for x in (s.pts[:-1] - c.lo) / grid], fill=0 if k else 1)
        inside = np.pad(np.asarray(img), 1)
        c.inside = distance_transform_edt(inside)[1:-1, 1:-1]
    step = 0.2 / grid
    gy, gx = np.mgrid[step * 0.5:c.shape[0]:step * 0.87, step * 0.5:c.shape[1]:step]
    gx[1::2] += step / 2
    L = np.stack([gx, gy], -1).reshape(-1, 2).round()
    L = L[(L[:, 0] < c.shape[1]) & (L[:, 1] < c.shape[0])]
    L = L[c.inside[L[:, 1].astype(int), L[:, 0].astype(int)] > 0.05 / grid]
    pts = np.concatenate([P, L]) if len(L) else P
    tri = Delaunay(pts, qhull_options="QJ Pp" if len(pts) < 5 else "Qbb Qc Qz Q12").simplices
    v = pts[tri]
    p, q = v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]
    area = p[:, 0] * q[:, 1] - p[:, 1] * q[:, 0]
    tri[area < 0] = tri[area < 0][:, ::-1]
    tri = tri[np.abs(area) > 1e-6]
    mid = pts[tri].mean(1)
    tri = tri[in_rings(mid, [[(s.pts[:-1] - c.lo) / grid for s in r] for r in c.rings])]
    have = set(map(tuple, tri[:, [0, 1]])) | set(map(tuple, tri[:, [1, 2]])) | set(map(tuple, tri[:, [2, 0]]))
    miss = []
    for a, b in edges:
        if (a, b) not in have:
            side, i = tag[a]
            e = side.edge
            kept = np.flatnonzero(e["imp"] > eps)
            k = np.searchsorted(kept, i)
            j = kept[k - 1] if side.flip else kept[k + 1]
            if abs(j - i) > 1:
                miss.append((e, (i + j) // 2))
    c.start = (tri.astype(np.int64), pts, np.array(S), len(P))
    return miss


def in_rings(p, rings):
    out = np.zeros(len(p), bool)
    for r in rings:
        q = np.concatenate(r)
        a, b = q, np.roll(q, -1, 0)
        for (x0, y0), (x1, y1) in zip(a, b):
            if y0 != y1:
                m = (p[:, 1] >= min(y0, y1)) & (p[:, 1] < max(y0, y1))
                out[m] ^= p[m, 0] < x0 + (p[m, 1] - y0) * (x1 - x0) / (y1 - y0)
    return out


def surface(c, mat, P, blend):
    """Displaced point, smooth normal, tangent, height above the smooth surface."""
    p, n, t = c.frame(P)
    lift = c.lift(mat, P)
    D = lift[..., None] * (c.seam(P) if c.seam else n)
    for side in c.shared:
        a, b = side.pts[0], side.pts[-1]
        d = b - a
        q = ((P - a) @ d) / (d @ d)
        near = np.linalg.norm(P - a - np.clip(q, 0, 1)[..., None] * d, axis=-1)
        m = near < blend
        if m.any():
            e = side.edge
            x = np.clip(1 - q[m] if side.flip else q[m], 0, 1)
            E = np.stack([np.interp(x, e["q"], e["D"][:, k]) for k in range(3)], -1)
            D[m] = E + (D[m] - E) * smooth(near[m] / blend)[:, None]
    return p + D, n, t, lift


def refine_chart(c, mat, grid, order, blend):
    ny, nx = c.shape
    P = np.stack(np.meshgrid(np.arange(nx) * grid + c.lo[0], np.arange(ny) * grid + c.lo[1]), -1)
    S, N, _, lift = surface(c, mat, P, blend)
    # Slope of the relief: the error is measured across the carved surface, not along the normal,
    # so a steep side costs few triangles while its top and bottom lines stay in place.
    soft = gaussian_filter(lift, 0.8)
    gy, gx = np.gradient(soft, grid)
    W = (N / np.sqrt(1 + gx * gx + gy * gy)[..., None].clip(None, 7)).astype(np.float32)
    # Where the relief bends (crests, feet of the stones) a point is worth more.
    bend = np.abs(np.gradient(gx, axis=1) + np.gradient(gy, axis=0))
    crest = (1 + 1.5 * np.clip(bend / max(np.percentile(bend, 97), 1e-9), 0, 1)).astype(np.float32)
    ok = c.inside > 2.2
    tri, pts, SB, nb = c.start
    pts = pts.copy()
    V = np.zeros((len(pts), 3))
    V[:nb] = SB
    ij = pts[nb:].astype(int)
    V[nb:] = S[ij[:, 1], ij[:, 0]]
    cap = max(20000, int(ok.sum() * 0.22) + len(pts))
    bigP, bigV = np.zeros((cap, 2)), np.zeros((cap, 3))
    n = len(pts)
    bigP[:n], bigV[:n] = pts, V
    flat = tri.ravel()
    hal = twins(flat)
    found = {}  # (side id, sample) -> vertex
    k = 0
    for r in c.rings:
        for side in r:
            for i in side_level(side, order[0]):
                found[(id(side), int(i))] = k
                k += 1
    S = S.astype(np.float32)
    snaps, outlines = [], []
    for level, eps in enumerate(order):
        new_prev, first = [], n
        if level:
            for r in c.rings:
                last = None
                for side in r:
                    q = side_points(side, side.edge["q"])
                    for i in side_level(side, eps):
                        ident = (id(side), int(i))
                        if ident not in found:
                            bigP[n], bigV[n] = (q[i] - c.lo) / grid, side.edge["S"][i]
                            found[ident] = n
                            new_prev.append(last)
                            n += 1
                        last = found[ident]
        flat, hal, n = refine(flat, hal, bigP, bigV, n, S, W, crest, ok, first,
                              np.array(new_prev, np.int64), eps, cap)
        snaps.append(flat.reshape(-1, 3))
        outlines.append([[(side, [found[(id(side), int(i))] for i in side_level(side, eps)]) for side in r]
                         for r in c.rings])
    P = bigP[:n] * grid + c.lo
    return {"P": P, "S": bigV[:n], "tri": snaps, "lines": outlines}


def assemble(parts, charts, mat, order):
    pos, nor, tan, uvs, col = [], [], [], [], []
    index = [[] for _ in order]
    base = 0
    for part, c in zip(parts, charts):
        P = part["P"]
        p, n, t = c.frame(P)
        pos.append(part["S"])
        nor.append(n)
        tan.append(t)
        uvs.append(c.uv(P))
        col.append(np.tile([1.0, 1.0, 0.0], (len(P), 1)))
        for i, x in enumerate(part["tri"]):
            index[i].append(x + base)
        base += len(P)
        # Skirts: edge line again, with its own normal, + the rows of the section.
        made = {}
        for i, rings in enumerate(part["lines"]):
            for r in rings:
                for j, (side, line) in enumerate(r):
                    if not side.skirt:
                        continue
                    run = line + r[(j + 1) % len(r)][1][:1]
                    for v in run:
                        if (id(side), v) in made:
                            continue
                        made[(id(side), v)] = base
                        a = side.pts[-1] - side.pts[0]
                        k = int(np.argmin(np.linalg.norm(side.pts - P[v], axis=1))) if len(side.pts) > 2 else 0
                        if len(side.pts) > 2:
                            a = side.pts[min(k + 2, len(side.pts) - 1)] - side.pts[max(k - 2, 0)]
                        a = a / np.linalg.norm(a)
                        out = np.array([a[1], -a[0]])  # the inside is on the left of the outline
                        d = 1e-3
                        o3 = unit(c.geo(P[v][None] + out * d) - c.geo(P[v][None] - out * d))[0]
                        a3 = unit(c.geo(P[v][None] + a * d) - c.geo(P[v][None] - a * d))[0]
                        deep = side.skirt + mat.depth * c.h0 + float((part["S"][v] - p[v]) @ n[v])
                        rows = side.rows(max(deep, 0.001))
                        for x, y, light in rows:
                            pos.append((part["S"][v] - n[v] * x - o3 * y)[None])
                            uvs.append(c.uv((P[v] - out * (0.004 + x + y))[None]))
                        k = len(rows)
                        nor.append(np.tile(o3, (k, 1)))
                        tan.append(np.tile(-a3, (k, 1)))
                        col.append(np.array([[0.0, x[2], 0.0] for x in rows]))
                        base += k
                    e = np.array([made[(id(side), v)] for v in run])
                    for k in range(3 if side.hollow else 1):
                        a, b = e[:-1] + k, e[1:] + k
                        index[i].append(np.concatenate([np.stack([b, a, a + 1], 1), np.stack([b, a + 1, b + 1], 1)]))
    out = {"pos": np.concatenate(pos), "nor": np.concatenate(nor), "tan": np.concatenate(tan),
           "uv": np.concatenate(uvs) / mat.tile, "col": np.concatenate(col)}
    tris = [np.concatenate(x) for x in index][::-1]
    return tidy(out, tris)


def tidy(out, tris):
    """Drops dead triangles, sorts triangles and vertices along a space curve (vertex cache)."""
    p = out["pos"]
    q = ((p - p.min(0)) / max(np.ptp(p, axis=0).max(), 1e-9) * 1023).astype(np.int64)
    code = np.zeros(len(p), np.int64)
    for b in range(10):
        for a in range(3):
            code |= ((q[:, a] >> b) & 1) << (3 * b + a)
    done = []
    for t in tris:
        area = np.linalg.norm(np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]), axis=1)
        t = t[area > 1e-10]
        done.append(t[np.argsort(code[t].min(1), kind="stable")])
    # Vertices of the coarse levels first: each level reads a prefix of the buffer.
    rank = np.full(len(p), len(done))
    for i, t in enumerate(done):
        rank[np.unique(t)] = i
    order = np.lexsort((code, -rank))
    order = order[rank[order] < len(done)]
    back = np.full(len(p), -1)
    back[order] = np.arange(len(order))
    for k in ("pos", "nor", "tan", "uv", "col"):
        out[k] = out[k][order].astype(np.float32)
    out["tri"] = [back[t].astype(np.int32) for t in done]
    return out


def shadow(out, level, shrink=0.006):
    """Mesh for the shadow maps: one level, pulled in a little so that it never shades the
    finer surface in front of it."""
    t = out["tri"][level]
    used, inv = np.unique(t, return_inverse=True)
    n = out["nor"][used] * out["col"][used][:, :1]
    return {"pos": (out["pos"][used] - n * shrink).astype(np.float32), "tri": inv.reshape(-1, 3).astype(np.int32)}


def write(path, out, shadow_level=2):
    s = shadow(out, min(shadow_level, len(out["tri"]) - 1))
    s2 = shadow(out, len(out["tri"]) - 1)
    blobs = {"pos": out["pos"], "nor": out["nor"], "tan": out["tan"], "uv": out["uv"], "col": out["col"],
             "spos": s["pos"], "stri": s["tri"], "s2pos": s2["pos"], "s2tri": s2["tri"]}
    for i, t in enumerate(out["tri"]):
        blobs[f"tri{i}"] = t
    head, at = dict(out["info"], blobs={}), 0
    for k, v in blobs.items():
        head["blobs"][k] = [at, v.nbytes]
        at += v.nbytes
    text = json.dumps(head).encode()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(struct.pack("<I", len(text)) + text)
        for v in blobs.values():
            f.write(v.tobytes())


def horizon_maps(mat):
    """Horizon maps with the right sign (../comune/orizzonte.py does the work)."""
    done = f"{HERE}/cotto/{mat.name}_or1.png"
    if os.path.exists(done):
        return
    sys.path.insert(0, HERE + "/../comune")
    from orizzonte import horizons
    os.makedirs(HERE + "/cotto", exist_ok=True)
    t = horizons(mat.clean * mat.depth, mat.tile)
    u = np.round(np.sqrt(np.clip(t / 2, 0, 1)) * 255).astype(np.uint8)
    for k in (0, 1):
        Image.fromarray(np.moveaxis(u[4 * k:4 * k + 4], 0, -1).copy(), "RGBA").save(
            f"{HERE}/cotto/{mat.name}_or{k}.png", compress_level=1)


def report(out):
    i = out["info"]
    p = out["pos"]
    t = out["tri"][0]
    area = np.linalg.norm(np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]), axis=1).sum() / 2
    print(f"{i['name']:18s} {i['material']:20s} {area:6.1f} m2 carved, vertices {len(p):7d}, triangles "
          + " ".join(f"{len(x):7d}" for x in out["tri"]) + f", open edges {[open_edges(out, k) for k in range(len(out['tri']))]}, "
          f"{i['seconds']} s", flush=True)


def open_edges(out, level):
    """Length (m) of the border left open, after welding equal positions."""
    t = out["tri"][level]
    _, w = np.unique(np.round(out["pos"] * 1e5).astype(np.int64), axis=0, return_inverse=True)
    w = w.ravel()[t]
    e = np.concatenate([w[:, [0, 1]], w[:, [1, 2]], w[:, [2, 0]]])
    raw = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]])
    n = w.max() + 1
    a, b = e[:, 0] * n + e[:, 1], e[:, 1] * n + e[:, 0]
    lone = ~np.isin(a, b)
    d = out["pos"][raw[lone, 0]] - out["pos"][raw[lone, 1]]
    return round(float(np.linalg.norm(d, axis=1).sum()), 2)


def main(argv):
    from pezzi import house, mesh_file
    if argv and argv[0].endswith((".glb", ".obj")):
        opt = dict(zip(argv[1::2], argv[2::2]))
        jobs = [mesh_file(argv[0], opt["--materiale"], float(opt.get("--uv-m", 1)))]
    else:
        jobs = [j for j in house() if len(argv) < 2 or j[0] in argv[1:]]
    mats = {}
    for name, material, charts, opts in jobs:
        if material not in mats:
            mats[material] = Material(material, 2.0 if material.startswith("thatch") else 0.8)
            horizon_maps(mats[material])
        out = carve(charts(mats[material]) if callable(charts) else charts, mats[material], name=name, **opts)
        write(f"{HERE}/cotto/{name}.bin", out)
        report(out)


if __name__ == "__main__":
    main(sys.argv[1:])
