# PROTOTYPE - NOT FOR PRODUCTION
"""Pieces shared by the two sowers: reading a GLB, looking up its surface, writing a .celle file.

A cell is one painted element (scale, shingle). Its outline is 16 radii, one for each of 16 points around the
border of a 4 x 4 square, so a rectangle keeps its corners. Its plane is (across, along): along points to the tip.
"""
import json
import struct

import cv2
import numpy as np
from scipy.sparse import coo_matrix, diags
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

MOST_RADIUS = 2.0  # radii are stored in 0..2 half sizes
MOST_HEIGHT = 1.0  # heights of the rim in -1..1 sizes
MOST_LIFT = 8.0
CONTROLS = 16
AT_ONCE = 400_000  # points looked up together: keeps the memory low


def control_directions():
    """The 16 unit directions (across, along), in the order of element_cell.gdshader."""
    points = []
    for k in range(CONTROLS):
        u = k * 2
        side, step = divmod(u, 8)
        points.append([(step - 4, -4), (4, step - 4), (4 - step, 4), (-4, 4 - step)][side])
    points = np.array(points, float)
    return points / np.linalg.norm(points, axis=1, keepdims=True)


def read_glb(path):
    """The JSON of a GLB and a function that reads an accessor (normalised integers become 0..1)."""
    raw = open(path, "rb").read()
    size = struct.unpack("<I", raw[12:16])[0]
    tree = json.loads(raw[20 : 20 + size])
    start = 20 + size + 8
    kinds = {5126: "<f4", 5123: "<u2", 5125: "<u4", 5121: "u1"}
    wide = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}

    def accessor(index):
        a = tree["accessors"][index]
        view = tree["bufferViews"][a["bufferView"]]
        kind, n = np.dtype(kinds[a["componentType"]]), wide[a["type"]]
        at = start + view.get("byteOffset", 0) + a.get("byteOffset", 0)
        stride = view.get("byteStride", 0) or kind.itemsize * n
        rows = np.ndarray((a["count"], n), kind, raw, at, (stride, kind.itemsize)).copy()
        return rows / np.iinfo(kind).max if a.get("normalized") else rows

    return tree, accessor


def primitive(tree, accessor, material):
    """Arrays of the first primitive that uses `material`."""
    names = [m["name"] for m in tree["materials"]]
    for mesh in tree["meshes"]:
        for p in mesh["primitives"]:
            if names[p["material"]] == material:
                a = {k: accessor(v) for k, v in p["attributes"].items()}
                return a, accessor(p["indices"]).reshape(-1, 3).astype(np.int64)
    raise SystemExit(f"no primitive with material {material}")


class Surface:
    """Nearest point, normal and uv of a mesh, by many samples then the exact triangle."""

    def __init__(self, places, normals, uvs, tris, samples=1_200_000):
        self.p, self.n, self.uv, self.t = places, normals, uvs, tris
        c = places[tris]
        area = np.linalg.norm(np.cross(c[:, 1] - c[:, 0], c[:, 2] - c[:, 0]), axis=1)
        rng = np.random.default_rng(3)
        self.tri = rng.choice(len(tris), samples, p=area / area.sum())
        a, b = rng.random((2, samples))
        flip = a + b > 1
        a[flip], b[flip] = 1 - a[flip], 1 - b[flip]
        self.points = c[self.tri, 0] * (1 - a - b)[:, None] + c[self.tri, 1] * a[:, None] + c[self.tri, 2] * b[:, None]
        self.tree = cKDTree(self.points)
        n = len(places)
        # Vertices split only for the normals are still one island of the uv.
        _, same = weld(np.concatenate([places, uvs], 1))
        links = np.concatenate([tris[:, :2], tris[:, 1:], np.stack([np.arange(n), n + same], 1)])
        _, label = connected_components(coo_matrix((np.ones(len(links)), links.T), (2 * n, 2 * n)), False)
        self.island = label[tris[:, 0]]

    def near(self, points, facing=None, tries=12):
        """Triangle, weights and distance of the surface nearest to each point, on the side of `facing`."""
        if len(points) > AT_ONCE:
            cuts = range(0, len(points), AT_ONCE)
            parts = [self.near(points[i : i + AT_ONCE], None if facing is None else facing[i : i + AT_ONCE], tries) for i in cuts]
            return tuple(np.concatenate(k) for k in zip(*parts))
        d, i = self.tree.query(points, tries, workers=-1)
        if facing is not None:
            wrong = np.einsum("ijk,ik->ij", self.n[self.t[self.tri[i], 0]], facing) < 0.2
            d = d + wrong * 1e3
        k = np.argmin(d, 1)
        row = np.arange(len(points))
        tri = self.tri[i[row, k]]
        return tri, self.weights(tri, points), d[row, k]

    def weights(self, tri, points):
        """Weights of the points in the planes of the triangles."""
        a, b, c = (self.p[self.t[tri, k]] for k in range(3))
        e1, e2, q = b - a, c - a, points - a
        g11, g12, g22 = (e1 * e1).sum(1), (e1 * e2).sum(1), (e2 * e2).sum(1)
        p1, p2 = (q * e1).sum(1), (q * e2).sum(1)
        det = np.maximum(g11 * g22 - g12 * g12, 1e-18)
        u, v = (p1 * g22 - p2 * g12) / det, (p2 * g11 - p1 * g12) / det
        w = np.clip(np.stack([1 - u - v, u, v], 1), 0, 1)
        return w / w.sum(1, keepdims=True)

    def at(self, values, tri, w):
        return np.einsum("ijk,ij->ik", values[self.t[tri]], w)


def weld(places, digits=4):
    """Number of the shared point of each vertex, and the shared points."""
    points, same = np.unique(places.round(digits), axis=0, return_inverse=True)
    return points, same.ravel()


def smoother(tris, count):
    """Matrix that gives each point the mean of its neighbours."""
    e = np.concatenate([tris[:, [0, 1]], tris[:, [1, 2]], tris[:, [2, 0]]])
    a = coo_matrix((np.ones(len(e)), e.T), (count, count))
    a = ((a + a.T) > 0).astype(float)
    return diags(1 / np.maximum(np.asarray(a.sum(1)).ravel(), 1)) @ a


def octahedron(n):
    n = n / np.abs(n).sum(1, keepdims=True)
    xy = n[:, :2].copy()
    low = n[:, 2] < 0
    # The same as Vector3.octahedron_encode, undone in skin.glsl.
    sign = np.where(xy >= 0, 1.0, -1.0)
    xy[low] = ((1 - np.abs(xy[:, ::-1])) * sign)[low]
    return xy * 0.5 + 0.5


def u16(x):
    return np.clip(np.round(x * 65535), 0, 65535).astype("<u2")


def write_cells(path, mesh, cells, notes):
    """`mesh`: places, normals, uvs, bones, weights, tris. `cells`: tri, inside, along_edges, size (length,
    width), lift, uv, uv_across, uv_along, raised, radii, heights, seam (2 = its own picture, else the grey tint of the vertices),
    bend (optional: the skin as a xx + b xz + c zz + d x + e z, in sizes)."""
    used, tris = np.unique(mesh["tris"][cells["tri"]], return_inverse=True)
    tris = tris.reshape(-1, 3)
    record = np.zeros(len(used), [("p", "<f4", 3), ("n", "<u2", 2), ("uv", "<u2", 2), ("b", "u1", 4), ("w", "<u2", 4)])
    record["p"] = mesh["places"][used]
    record["n"] = u16(octahedron(mesh["normals"][used]))
    if mesh.get("bones") is not None:
        record["b"], record["w"] = mesh["bones"][used], u16(mesh["weights"][used])
    else:
        record["w"][:, 0] = 65535
    n = len(tris)
    anchor = np.zeros(n, [("t", "<u4"), ("w", "<u2", 2), ("e", "<f2", 2), ("s", "<f2", 2)])
    lift = np.clip(np.round(cells["lift"] / MOST_LIFT * 255), 1, 255).astype(np.uint32)
    anchor["t"] = np.arange(n, dtype=np.uint32) | (lift << 24)
    anchor["w"], anchor["e"], anchor["s"] = u16(cells["inside"][:, 1:]), cells["along_edges"], cells["size"]
    bend = np.zeros((n, 8))
    if "bend" in cells:
        bend[:, :5] = cells["bend"]
    still = np.concatenate([cells["uv"], cells["uv_across"], cells["uv_along"], cells["raised"][:, None], cells["seam"][:, None], bend], 1)
    outline = np.concatenate([cells["radii"] / MOST_RADIUS, cells["heights"] / MOST_HEIGHT * 0.5 + 0.5], 1)
    outline = np.clip(np.round(outline * 255), 0, 255).astype("u1")
    blobs = [record.tobytes(), tris.astype("<u4").tobytes(), anchor.tobytes(), still.astype("<f4").tobytes(), outline.tobytes()]
    head = {"count": n, "vertices": len(used), "seams": int((cells["seam"] > 1.5).sum()), "longest": float(cells["size"].max()), "blobs": [len(b) for b in blobs], **notes}
    text = json.dumps(head).encode()
    with open(path, "wb") as f:
        f.write(struct.pack("<I", len(text)) + text + b"".join(blobs))
    print("written", path, {**head, "bytes_per_cell": round(sum(head["blobs"]) / n, 1)})


def bilinear(image, uv):
    """Image rows (float) at uv, wrapping."""
    h, w = image.shape[:2]
    x, y = uv[:, 0] * w - 0.5, uv[:, 1] * h - 0.5
    x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = (x - x0)[:, None], (y - y0)[:, None]
    pick = lambda a, b: image[b % h, a % w].reshape(len(uv), -1).astype(float)
    return (pick(x0, y0) * (1 - fx) + pick(x0 + 1, y0) * fx) * (1 - fy) + (pick(x0, y0 + 1) * (1 - fx) + pick(x0 + 1, y0 + 1) * fx) * fy


def edges_of(places, tris, tri, way):
    """A direction of the plane of the triangles as amounts of their two edges."""
    a, b, c = (places[tris[tri, k]] for k in range(3))
    e1, e2 = b - a, c - a
    g11, g12, g22 = (e1 * e1).sum(1), (e1 * e2).sum(1), (e2 * e2).sum(1)
    p, q = (way * e1).sum(1), (way * e2).sum(1)
    det = np.maximum(g11 * g22 - g12 * g12, 1e-18)
    return np.stack([(p * g22 - q * g12) / det, (q * g11 - p * g12) / det], 1)


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def load_rgb(path):
    return cv2.imread(path, cv2.IMREAD_COLOR)[..., ::-1]
