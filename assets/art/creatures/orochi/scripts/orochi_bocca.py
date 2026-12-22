"""Apre davvero la bocca alle otto teste dell'Orochi, per lo scheletro.

La base ha la bocca chiusa: labbra e zanne sono una pelle sola. Qui la pelle si taglia lungo la riga rossa delle labbra, le zanne
fuse si tolgono e si rimodellano, e dentro nascono palato, fondo, gola, due file di denti e la lingua biforcuta.
A bocca chiusa la testa resta uguale. Le otto teste sono copie esatte della stessa mesh: il taglio si calcola una volta.

Uso: python orochi_bocca.py orochi.blend orochi_testa.glb uscita.blend   (con il modulo bpy)
Scrive anche `uscita.npz`: per ogni testa la matrice dal modello della testa al corpo, e per ogni vertice i pesi di mandibola e lingua.
Coordinate della testa: x lato, y in alto, z verso il muso, circa 1 unità di altezza.
"""

import sys

import bpy
import cv2
import numpy as np
import trimesh
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import breadth_first_order, connected_components, maximum_flow
from scipy.spatial import cKDTree

CORNER = 0.27  # dove finiscono le labbra
HINGE = (0.0, 0.47, 0.20)  # perno della mandibola
SIZE = 1024


def ramp(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def arrays(me):
    co = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    uv = np.empty(len(me.loops) * 2)
    me.uv_layers.active.data.foreach_get("uv", uv)
    me.calc_loop_triangles()
    tri = np.array([t.vertices[:] for t in me.loop_triangles])
    loops = np.array([t.loops[:] for t in me.loop_triangles])
    mat = np.array([t.material_index for t in me.loop_triangles])
    nor = np.empty(len(me.loops) * 3, np.float32)
    me.corner_normals.foreach_get("vector", nor)
    return co.reshape(-1, 3), uv.reshape(-1, 2), tri, loops, mat, nor.reshape(-1, 3)


def similarity(a, b):
    """Trasformazione rigida con scala, anche speculare: b = M a + t."""
    ca, cb = a.mean(0), b.mean(0)
    u, s, vt = np.linalg.svd((a - ca).T @ (b - cb))
    r = vt.T @ u.T
    m = r * s.sum() / ((a - ca) ** 2).sum()
    return m, cb - m @ ca


def components(faces, a, b, n):
    keep = np.zeros(n, bool)
    keep[faces] = True
    k = keep[a] & keep[b]
    lab = connected_components(coo_matrix((np.ones(k.sum()), (a[k], b[k])), (n, n)), directed=False)[1]
    groups = {}
    for f in faces:
        groups.setdefault(lab[f], []).append(f)
    return [np.array(g) for g in groups.values()]


def split_lips(C, T, uv, mat, image):
    """Facce sopra (1), sotto (0), tolte (-1); riga delle labbra h(z); denti fusi trovati."""
    L = image.shape[0]
    w = np.array([[1, 1, 1], [4, 1, 1], [1, 4, 1], [1, 1, 4]], float)
    w /= w.sum(1)[:, None]
    q = np.einsum("kj,fjc->fkc", w, uv)
    col = image[((1 - q[..., 1]) * L).astype(int) % L, (q[..., 0] * L).astype(int) % L].mean(1)
    hue, sat, val = cv2.cvtColor((col[None] / 255).astype(np.float32), cv2.COLOR_RGB2HSV)[0].T
    ctr = C[T].mean(1)
    skin = mat == 0
    red = ((hue < 14) | (hue > 345)) & (sat > 0.55) & (val > 0.35) & skin & (ctr[:, 1] < 0.55)
    ivory = (hue > 18) & (hue < 55) & (sat > 0.10) & (val > 0.5) & skin & (ctr[:, 2] > 0.3) & (ctr[:, 1] < 0.56)
    z = np.arange(0.30, 1.2, 0.05)
    hz = np.array([np.median(ctr[red & (abs(ctr[:, 2] - a) < 0.04), 1]) for a in z])
    lip = lambda s: np.interp(s, z, hz)
    g = trimesh.Trimesh(C, T, process=False)
    a, b = g.face_adjacency.T
    ed = g.face_adjacency_edges
    ivory &= abs(ctr[:, 1] - lip(ctr[:, 2])) < 0.13
    teeth = [f for f in components(np.nonzero(ivory)[0], a, b, len(T)) if len(f) >= 3]
    gone = np.zeros(len(T), bool)
    for f in teeth:
        gone[f] = True
    for _ in range(2):  # richiude i buchi e i bordi frastagliati della macchia d'avorio
        near = np.bincount(np.r_[a[gone[b]], b[gone[a]]], minlength=len(T))
        gone |= (near >= 2) & (ctr[:, 2] > 0.3) & skin
    dy = ctr[:, 1] - lip(ctr[:, 2])
    ln = np.linalg.norm(C[ed[:, 0]] - C[ed[:, 1]], axis=1)
    conc = g.face_adjacency_convex if g.volume < 0 else ~g.face_adjacency_convex
    mid = (ctr[a] + ctr[b]) / 2
    cost = ln * np.where(conc, np.exp(-np.degrees(g.face_adjacency_angles) / 12), 1.0)
    cost *= 1 + (abs(mid[:, 1] - lip(mid[:, 2])) / 0.03) ** 2
    k = ~gone[a] & ~gone[b]
    up, lo = (dy > 0.03) & ~gone, (dy < -0.04) & ~gone
    n = len(T)
    cap = np.clip(cost[k] * 2e7, 1, 1e8).astype(np.int32)
    big = np.int32(2e9)
    rows = np.r_[a[k], b[k], np.full(up.sum(), n), np.nonzero(lo)[0]]
    cols = np.r_[b[k], a[k], np.nonzero(up)[0], np.full(lo.sum(), n + 1)]
    vals = np.r_[cap, cap, np.full(up.sum() + lo.sum(), big, np.int32)].astype(np.int32)
    net = coo_matrix((vals, (rows, cols)), (n + 2, n + 2)).tocsr()
    rest = net - maximum_flow(net, n, n + 1).flow
    rest.data = (rest.data > 0).astype(np.int8)
    rest.eliminate_zeros()
    side = np.zeros(n + 2, int)
    side[breadth_first_order(rest, n, return_predecessors=False)] = 1
    side = side[:n]
    side[gone] = -1
    return side, lip, [(C[np.unique(T[f])]) for f in teeth]


def open_edge(T, faces, C):
    """Bordo della parte di pelle lungo le labbra, dall'angolo sinistro al destro passando per il muso."""
    e = np.sort(np.concatenate([T[faces][:, [0, 1]], T[faces][:, [1, 2]], T[faces][:, [2, 0]]]), 1)
    u, n = np.unique(e, axis=0, return_counts=True)
    u = u[(n == 1)]
    u = u[C[u][:, :, 2].min(1) > CORNER - 0.02]
    graph = {}
    for p, q in u:
        graph.setdefault(p, []).append(q)
        graph.setdefault(q, []).append(p)
    ends = [v for v in graph if len(graph[v]) == 1]
    left = min((v for v in ends if C[v][0] < 0), key=lambda v: C[v][2])
    right = min((v for v in ends if C[v][0] > 0), key=lambda v: C[v][2])
    import heapq

    best, prev, heap = {left: 0.0}, {}, [(0.0, left)]
    while heap:
        d, v = heapq.heappop(heap)
        if v == right:
            break
        if d > best[v]:
            continue
        for w in graph[v]:
            c = d + np.linalg.norm(C[v] - C[w])
            if c < best.get(w, 1e9):
                best[w], prev[w] = c, v
                heapq.heappush(heap, (c, w))
    path = [right]
    while path[-1] != left:
        path.append(prev[path[-1]])
    return path[::-1]


class Parts:
    """Raccoglie i pezzi nuovi: punti, triangoli, UV, peso della mandibola e della lingua (due ossa)."""

    def __init__(self):
        self.v, self.f, self.uv, self.w, self.n = [], [], [], [], 0

    def grid(self, pts, uv, w, facing, wrap=False):
        """`facing`: per ogni punto, la direzione da cui la superficie si deve vedere."""
        r, c = pts.shape[:2]
        idx = self.n + np.arange(r * c).reshape(r, c)
        a, b = (idx[:, :], np.roll(idx, -1, 1)) if wrap else (idx[:, :-1], idx[:, 1:])
        q = np.stack([a[:-1], b[:-1], b[1:], a[1:]], -1).reshape(-1, 4)
        t = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
        flat, look = pts.reshape(-1, 3), np.broadcast_to(facing, pts.shape).reshape(-1, 3)
        k = t - self.n
        n = np.cross(flat[k[:, 1]] - flat[k[:, 0]], flat[k[:, 2]] - flat[k[:, 0]])
        self.f.append(t[:, ::-1] if (n * look[k].mean(1)).sum() < 0 else t)
        self.v.append(flat)
        self.uv.append(uv.reshape(-1, 2))
        self.w.append(w.reshape(-1, 3))
        self.n += r * c


def cone(parts, root, tip, radius, jaw, bend=0.18, sides=10, rows=6):
    """Dente curvo a base ovale: avorio nella metà destra della texture, più scuro alla radice."""
    axis = tip - root
    ln = np.linalg.norm(axis)
    axis = axis / ln
    out = np.array([np.sign(root[0]) or 1.0, 0, 0])
    out = out - axis * (out @ axis)
    out /= np.linalg.norm(out)
    fwd = np.cross(axis, out)
    t = np.linspace(0, 1, rows + 1)[:, None]
    ang = np.linspace(0, 2 * np.pi, sides, endpoint=False)[None]
    r = (radius * (1 - t**1.6) + radius * 0.04) * np.sqrt(1 - np.clip(1 - t / 0.16, 0, 1) ** 2 * 0.985)  # radice arrotondata
    curve = root + axis * ln * t + out * (bend * ln * np.sin(np.pi * t) * 0.5)
    pts = curve[:, None] + (np.cos(ang) * r)[..., None] * out + (np.sin(ang) * r)[..., None] * fwd
    uv = np.stack(
        [np.broadcast_to(0.56 + 0.4 * ang / 6.29, r.shape[:1] + (sides,)), np.broadcast_to(0.03 + 0.44 * t, (rows + 1, sides))], -1
    )
    w = np.zeros(pts.shape)
    w[..., 0] = jaw
    parts.grid(pts, uv, w, pts - curve[:, None], wrap=True)


def sheet(parts, edge, lip, sign):
    """Palato (sign 1) o fondo della bocca (sign -1): dal bordo delle labbra alla linea di mezzo, ad arco."""
    s = np.linspace(0, 1, 7)
    z_mid = np.minimum(edge[:, 2], 1.0 - 0.25 * (1.12 - edge[:, 2]))
    mid = np.stack([0 * z_mid, lip(z_mid) + sign * (0.030 + 0.030 * ramp(z_mid, 1.0, 0.5)), z_mid], 1)
    # le tacche lasciate dalle zanne restano solo sul bordo: dentro la guancia è liscia
    pad = np.pad(edge, ((12, 12), (0, 0)), mode="reflect", reflect_type="odd")
    ker = np.exp(-0.5 * (np.arange(-12, 13) / 5) ** 2)
    soft = np.stack([np.convolve(pad[:, c], ker / ker.sum(), mode="valid") for c in range(3)], 1)
    soft[:, 1] = lip(soft[:, 2])
    rows = []
    for k in s:
        p = (edge if k == 0 else soft) * (1 - k) + mid * k
        p[:, 1] += sign * 0.022 * np.sin(np.pi * k) ** 0.7
        p[:, 0] *= 1 - 0.10 * np.sin(np.pi * min(1, k * 4) / 2) * (1 - k)
        rows.append(p)
    pts = np.stack(rows)
    depth = 1 - ramp(pts[..., 2], 0.25, 0.95) * 0.8
    uv = np.stack([0.02 + 0.46 * depth, np.broadcast_to((0.03 + 0.94 * (0.5 + 0.5 * s * sign))[:, None], depth.shape)], -1)
    w = np.zeros(pts.shape)
    w[..., 0] = 0 if sign > 0 else jaw_weight(pts.reshape(-1, 3), lip).reshape(depth.shape)
    parts.grid(pts, uv, w, np.array([0, -sign, 0.0]))
    return pts


def throat(parts, top, bottom, lip):
    """Gola: chiude il fondo fra palato e pavimento e scende nel collo."""
    ring = np.concatenate([top[:, 0], top[::-1, -1][1:], bottom[:, -1][1:], bottom[::-1, 0][1:-1]])
    c = ring.mean(0)
    rows = []
    for k in np.linspace(0, 1, 6):
        p = c + (ring - c) * (1 - 0.75 * k)
        p[:, 2] -= 0.24 * k
        p[:, 1] -= 0.05 * k * k
        rows.append(p)
    pts = np.stack(rows)
    k = np.linspace(0, 1, 6)[:, None]
    uv = np.stack(
        [np.broadcast_to(0.44 + 0.05 * k, pts.shape[:2]), np.broadcast_to(np.linspace(0.05, 0.95, len(ring))[None], pts.shape[:2])], -1
    )
    w = np.zeros(pts.shape)
    n_top = 2 * len(top) - 1
    low = np.zeros(len(ring))
    low[n_top:] = jaw_weight(ring[n_top:], lip)
    w[..., 0] = low * (1 - k)
    parts.grid(pts, uv, w, pts.mean(1, keepdims=True) - pts, wrap=True)


def tongue(parts, lip):
    """Lingua piatta che si divide in due punte; due ossa la muovono."""
    for side in (-1, 1):
        t = np.linspace(0, 1, 25)
        z = 0.30 + 0.72 * t
        fork = ramp(t, 0.72, 1.0)
        width = (0.050 * (1 - ramp(t, 0.45, 1.0) * 0.72)) * (1 - 0.92 * ramp(t, 0.9, 1.0))
        inner = side * 0.030 * fork
        x0, x1 = inner, inner + side * width * (1 - 0.35 * fork)
        y = lip(z) - 0.030 - 0.018 * ramp(z, 1.0, 0.45)
        ang = np.linspace(0, np.pi * 2, 10, endpoint=False)
        cx, rx = (x0 + x1) / 2, abs(x1 - x0) / 2 + 0.0015
        ry = 0.009 * (1 - 0.6 * t)
        pts = np.stack(
            [cx[:, None] + rx[:, None] * np.cos(ang), y[:, None] + ry[:, None] * np.sin(ang), np.broadcast_to(z[:, None], (25, 10))], -1
        )
        uv = np.stack([np.broadcast_to(0.56 + 0.4 * t[:, None], (25, 10)), np.broadcast_to(0.55 + 0.4 * (ang / 6.29), (25, 10))], -1)
        w = np.zeros(pts.shape)
        w[..., 2] = ramp(t, 0.35, 0.75)[:, None]
        w[..., 1] = ramp(t, 0.0, 0.35)[:, None] - w[..., 2]
        w[..., 0] = 1 - w[..., 1] - w[..., 2]
        parts.grid(pts, uv, w, pts - pts.mean(1, keepdims=True), wrap=True)


def jaw_weight(p, lip):
    d = lip(p[:, 2]) - p[:, 1]
    return ramp(p[:, 2], -0.02, 0.36) * np.maximum(ramp(d, 0, 0.12), ramp(p[:, 2], CORNER - 0.01, CORNER + 0.10))


def mouth_texture():
    rng = np.random.default_rng(5)
    y, x = (np.mgrid[0:SIZE, 0:SIZE] + 0.5) / SIZE
    y = 1 - y
    noise = cv2.GaussianBlur(rng.normal(0, 1, (SIZE, SIZE)).astype(np.float32), (0, 0), 6)
    noise /= noise.std()
    fibre = cv2.GaussianBlur(rng.normal(0, 1, (SIZE, SIZE)).astype(np.float32), (0, 0), sigmaX=18, sigmaY=1.6)
    fibre /= fibre.std()
    mix = lambda t, stops: np.stack([np.interp(t, np.linspace(0, 1, len(stops)), [c[i] for c in stops]) for i in range(3)], -1)
    depth = np.clip((x - 0.02) / 0.46, 0, 1)
    flesh = mix(depth, [(176, 52, 44), (150, 38, 38), (104, 22, 28), (52, 10, 16), (20, 5, 8)])
    ridge = np.sin(x * 190 + 2.4 * np.cos((y - 0.5) * 12) + 0.4 * noise)
    flesh *= (1 + 0.10 * ridge * (1 - depth) + 0.05 * noise)[..., None]
    root = np.clip((y - 0.03) / 0.44, 0, 1)
    ivory = mix(root, [(122, 84, 58), (196, 168, 122), (226, 208, 168), (238, 226, 196)]) * (1 + 0.035 * fibre.T + 0.02 * noise)[..., None]
    along = np.clip((x - 0.56) / 0.4, 0, 1)
    tong = mix(along, [(92, 20, 30), (150, 36, 44), (120, 24, 38), (58, 12, 26)]) * (1 + 0.06 * fibre + 0.03 * noise)[..., None]
    out = np.where((x < 0.52)[..., None], flesh, np.where((y < 0.5)[..., None], ivory, tong))
    return np.clip(out, 0, 255)


def material(ref):
    m = bpy.data.materials.new("M_OrochiTesta_Bocca")
    m.use_nodes = True
    img = bpy.data.images.new("T_OrochiTesta_Bocca", SIZE, SIZE)
    px = np.ones((SIZE, SIZE, 4), np.float32)
    px[..., :3] = mouth_texture()[::-1] / 255
    img.pixels.foreach_set(px.ravel())
    img.pack()
    tree = m.node_tree
    b = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Roughness"].default_value = 0.42
    t = tree.nodes.new("ShaderNodeTexImage")
    t.image = img
    tree.links.new(t.outputs["Color"], b.inputs["Base Color"])
    m.use_backface_culling = False
    return m


def build(C, T, uv, mat, image):
    side, lip, teeth = split_lips(C, T, uv, mat, image)
    upper, lower = (open_edge(T, np.nonzero((side == s) & (mat == 0))[0], C) for s in (1, 0))
    parts = Parts()
    top = sheet(parts, C[upper], lip, 1)
    bottom = sheet(parts, C[lower], lip, -1)
    throat(parts, top, bottom, lip)
    big = [t for t in teeth if np.ptp(t[:, 1]) > 0.06 and t[:, 1].min() < lip(t[:, 2].mean()) - 0.015]
    print("labbra", len(upper), len(lower), "denti fusi", len(teeth), "zanne", len(big))
    spots = []
    for t in big:
        hi, lo = t[np.argsort(-t[:, 1])[:3]].mean(0), t[t[:, 1].argmin()]
        body = t[abs(t[:, 1] - (hi[1] + lo[1]) / 2) < np.ptp(t[:, 1]) * 0.2]
        r = max(np.ptp(body[:, 2]), 0.03) * 0.80 if len(body) > 1 else 0.02
        up = (hi - lo) / np.linalg.norm(hi - lo)
        base = hi + up * 0.004 - np.array([np.sign(hi[0]) * r * 0.95, 0, 0])
        cone(parts, base, lo - np.array([np.sign(lo[0]) * 0.002, 0, 0]), min(r, 0.034), 0.0, bend=0.12, sides=14, rows=14)
        spots.append(hi)
    for path, sign in ((upper, 1), (lower, -1)):  # file di denti piccoli, dentro le labbra
        edge = C[path]
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(edge, axis=0), axis=1))]
        for d in np.arange(0.10, s[-1] - 0.10, 0.046):
            p = np.array([np.interp(d, s, edge[:, k]) for k in range(3)])
            p[1] = lip(p[2]) + sign * 0.010
            inward = np.array([-np.sign(p[0]) * 0.016 * min(1, abs(p[0]) / 0.05), 0, -0.016 * ramp(p[2], 1.0, 1.08)])
            if min((np.linalg.norm((p - q)[[0, 2]]) for q in spots), default=1) < (0.04 if sign > 0 else 0.055):
                continue
            ln = 0.034 + 0.010 * np.sin(d * 97)
            cone(parts, p + inward, p + inward * 1.4 + np.array([0, -sign * ln, -0.006]), 0.0095, 0.0 if sign > 0 else 1.0, sides=6, rows=3)
    tongue(parts, lip)
    return side, lip, parts


def main():
    blend, glb, out = sys.argv[1:4]
    ref = max(trimesh.load(glb, process=False).geometry.values(), key=lambda m: len(m.faces))
    image = np.asarray(ref.visual.material.baseColorTexture.convert("RGB")).astype(np.float32)
    tree = cKDTree(np.asarray(ref.visual.uv))
    bpy.ops.wm.open_mainfile(filepath=blend)
    for o in list(bpy.data.objects):
        if "_LOD" in o.name:
            bpy.data.objects.remove(o)
    done, save = None, {}
    mouth = material(None)
    for i in range(1, 9):
        ob = bpy.data.objects[f"orochi_Testa_{i}"]
        co, uv, T, loops, mat, nor = arrays(ob.data)
        d, j = tree.query(uv)
        hit = d < 1e-5
        vert = np.empty(len(uv), int)
        ob.data.loops.foreach_get("vertex_index", vert)
        A = np.full(co.shape, np.nan)
        A[vert[hit]] = np.asarray(ref.vertices)[j[hit]]
        good = A[:, 2] > 0.35
        M, t = similarity(A[good], co[good])
        if done is None:
            C = (co - t) @ np.linalg.inv(M).T
            done = build(C, T, uv[loops], mat, image)
            T0 = T
        side, lip, parts = done
        assert (T == T0).all(), "teste con topologia diversa"
        # pelle: i vertici del taglio si sdoppiano fra sopra e sotto
        front = (co - t) @ np.linalg.inv(M).T
        low = (side == 0) & (mat == 0)
        both = np.intersect1d(np.unique(T[low]), np.unique(T[(side == 1) & (mat == 0)]))
        both = both[front[both, 2] > CORNER]
        extra = np.full(len(co), -1)
        extra[both] = len(co) + np.arange(len(both))
        F = T.copy()
        swap = extra[F] >= 0
        F[low[:, None] & swap] = extra[F][low[:, None] & swap]
        keep = side >= 0
        base = np.concatenate([co, co[both]])
        fr = np.concatenate([front, front[both]])
        is_low = np.zeros(len(base), bool)
        is_low[np.unique(F[low])] = True
        jaw = np.where(is_low, jaw_weight(fr, lip), 0)
        n0 = len(base)
        V = np.concatenate([base, np.concatenate(parts.v) @ M.T + t])
        shift = np.cumsum([0] + [len(p) for p in parts.v[:-1]])
        G = np.concatenate(parts.f)
        if np.linalg.det(M) < 0:
            G = G[:, ::-1]
        del shift
        faces = np.concatenate([F[keep], G + n0])
        W = np.concatenate([np.stack([jaw, 0 * jaw, 0 * jaw], 1), np.concatenate(parts.w)])
        U = np.concatenate([uv[loops][keep].reshape(-1, 2), np.concatenate(parts.uv)[G].reshape(-1, 2)])
        me = bpy.data.meshes.new(f"orochi_Testa_{i}")
        me.from_pydata(V.tolist(), [], faces.tolist())
        for m in ob.data.materials:
            me.materials.append(m)
        me.materials.append(mouth)
        me.polygons.foreach_set("material_index", np.r_[mat[keep], np.full(len(G), len(ob.data.materials))].astype(np.int32))
        me.uv_layers.new(name="UVMap").data.foreach_set("uv", U.ravel())
        me.polygons.foreach_set("use_smooth", np.ones(len(faces), bool))
        me.update()
        cn = np.empty(len(me.loops) * 3, np.float32)
        me.corner_normals.foreach_get("vector", cn)
        cn = cn.reshape(-1, 3)
        cn[: keep.sum() * 3] = nor[loops][keep].reshape(-1, 3)
        me.normals_split_custom_set(cn.tolist())
        ob.data = me
        save[f"M{i}"], save[f"t{i}"], save[f"W{i}"], save[f"A{i}"] = M, t, W, np.concatenate([fr, np.concatenate(parts.v)])
        print("testa", i, len(faces), "tris")
    np.savez(out.replace(".blend", ".npz"), hinge=HINGE, **save)
    bpy.ops.wm.save_as_mainfile(filepath=out)


if __name__ == "__main__":
    main()
