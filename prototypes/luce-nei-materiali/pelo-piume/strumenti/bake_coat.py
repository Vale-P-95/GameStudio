# PROTOTYPE - NOT FOR PRODUCTION
"""Eight bytes a vertex that tell the shader how the coat is made around it.

    python3 bake_coat.py MODEL HAIRS_PER_METRE REACH [sheets|shells]

With sheets (feathers as cards) or shells (thin closed ones) the path counts vanes, not hairs.

CUSTOM0  path field in tangent space: hairs crossed towards w = c0 + c.w (xyz = c, w = c0)
CUSTOM1  xy = where the hairs run, on the surface, root to tip; z = coat (1) or skin (0);
         w = height in the coat: 1 on the tips, 0 at the roots between the locks
"""

import json
import math
import pathlib
import sys

import numpy as np
from embreex import rtcore_scene as rtcs
from embreex.mesh_construction import TriangleMesh
from PIL import Image
from scipy.sparse import coo_matrix, diags
from scipy.sparse.csgraph import connected_components

RANGE = 24.0  # hairs; beyond this nothing gets through whatever the colour
ASSETS = pathlib.Path(__file__).resolve().parent.parent / "tmp_assets"


def load(model):
    raw = (ASSETS / f"{model}.verts").read_bytes()
    count, corners = np.frombuffer(raw, "<u4", 2)
    at = 8
    out = []
    for width in (3, 3, 4, 2):
        out.append(np.frombuffer(raw, "<f4", count * width, at).reshape(-1, width).astype(np.float64))
        at += int(count) * width * 4
    faces = np.frombuffer(raw, "<i4", corners, at).reshape(-1, 3)
    return (*out, faces)


def sphere(count):
    k = np.arange(count) + 0.5
    z = 1.0 - 2.0 * k / count
    phi = np.pi * (1.0 + 5.0**0.5) * k
    r = np.sqrt(1.0 - z * z)
    return np.stack([r * np.cos(phi), r * np.sin(phi), z], 1)


def vanes_crossed(points, normals, faces, dirs, reach, shells):
    """Feathers are sheets: what counts is how many the light meets, the first one included."""
    scene = rtcs.EmbreeScene()
    TriangleMesh(scene, points[faces].astype(np.float32))
    out = np.zeros((len(points), len(dirs)))
    for d, w in enumerate(dirs):
        side = np.sum(normals * w, 1)
        at = np.full(len(points), 4e-4)
        live = np.arange(len(points))
        for _ in range(16):
            way = np.repeat(w[None].astype(np.float32), len(live), 0)
            hit = scene.run((points[live] + w * at[live, None]).astype(np.float32), way, output=1)
            stop = at[live] + hit["tfar"]
            met = (hit["primID"] >= 0) & (stop < reach)
            live, stop = live[met], stop[met]
            out[live, d] += 1.0
            at[live] = stop + 4e-4
            if len(live) == 0:
                break
        # The vane the point belongs to is on the way of a light that comes from behind it.
        # Modelled as a closed shell, a vane is met twice.
        out[:, d] += side < 0
        if shells:
            out[:, d] *= 0.5
    return out


def path_lengths(points, normals, faces, dirs, reach):
    """Metres of coat between each vertex and the open air, for each direction, within `reach`."""
    corner = points[faces]
    face_n = np.cross(corner[:, 1] - corner[:, 0], corner[:, 2] - corner[:, 0])
    # The winding depends on the exporter: the painted normals know which side is out.
    flip = np.sum(face_n * normals[faces].sum(1), 1) < 0
    face_n[flip] *= -1
    scene = rtcs.EmbreeScene()
    TriangleMesh(scene, corner.astype(np.float32))
    start = points - normals * 0.0015
    out = np.zeros((len(points), len(dirs)))
    for d, w in enumerate(dirs):
        way = np.repeat(w[None].astype(np.float32), len(points), 0)
        at = np.zeros(len(points))
        inside = np.ones(len(points))
        length = np.zeros(len(points))
        live = np.arange(len(points))
        for _ in range(24):
            hit = scene.run((start[live] + way[live] * at[live, None]).astype(np.float32), way[live], output=1)
            face = hit["primID"]
            # A ray that never leaves belongs to an open shell: the last stretch does not count.
            far = np.where(face >= 0, hit["tfar"], 0.0)
            stop = at[live] + far
            step = np.minimum(stop, reach) - at[live]
            length[live] += np.where(inside[live] > 0, step, 0.0)
            leaving = np.sum(face_n[np.maximum(face, 0)] * w, 1) > 0
            inside[live] = np.maximum(inside[live] + np.where(leaving, -1, 1), 0)
            at[live] = stop + 2e-4
            live = live[(face >= 0) & (stop < reach)]
            if len(live) == 0:
                break
        out[:, d] = length
    return out


def fit_field(hair, dirs, normals, fall):
    """The four numbers whose clamped line gives the closest LIGHT, not the closest thickness.

    A straight fit of the thickness wastes its freedom on how open the open side is. Here the error
    is exp(-fall * hairs), descended by Gauss-Newton from the answer for a round lock."""
    basis = np.concatenate([dirs, np.ones((len(dirs), 1))], 1)
    goal = np.exp(-fall * hair)
    through = np.sum(hair * np.maximum(-(normals @ dirs.T), 0.0), 1) / (len(dirs) / 6.0)
    field = np.concatenate([-normals * np.maximum(through, 0.5)[:, None], np.full((len(hair), 1), 0.3)], 1)

    def cost(f):
        return np.sum((np.exp(-fall * np.maximum(f @ basis.T, 0.0)) - goal) ** 2, 1)

    best = cost(field)
    damp = np.full(len(hair), 1e-2)
    for _ in range(30):
        tau = field @ basis.T
        light = np.exp(-fall * np.maximum(tau, 0.0))
        # A little slope below zero, or an open side could never close again.
        slope = -fall * light * np.where(tau > 0.0, 1.0, 0.05)
        jj = np.einsum("vd,da,db->vab", slope**2, basis, basis)
        jr = np.einsum("vd,vd,da->va", slope, light - goal, basis)
        step = np.linalg.solve(jj + damp[:, None, None] * np.eye(4), jr[:, :, None])[:, :, 0]
        trial = field - step
        trial[:, 3] = np.clip(trial[:, 3], 0.0, RANGE)
        trial[:, :3] /= np.maximum(np.linalg.norm(trial[:, :3], axis=1) / RANGE, 1.0)[:, None]
        now = cost(trial)
        good = now < best
        field[good], best[good] = trial[good], now[good]
        damp = np.where(good, damp * 0.4, damp * 4.0)
    return field


def weld(points, faces):
    """Vertices split by the texture seams are one point of the surface."""
    key = np.round(points * 20000).astype(np.int64)
    _, first, back = np.unique(key, axis=0, return_index=True, return_inverse=True)
    return first, back.ravel(), back.ravel()[faces]


def outward(points, normals, faces):
    """Some models of the game are inside out (the bittern is) and show only thanks to the two-sided
    material: the volume of each closed piece tells which way is out."""
    _, back, tri = weld(points, faces)
    count = back.max() + 1
    links = coo_matrix((np.ones(len(tri) * 2), (np.r_[tri[:, 0], tri[:, 1]], np.r_[tri[:, 1], tri[:, 2]])), (count, count))
    _, piece = connected_components(links, directed=False)
    corner = points[faces]
    cross = np.cross(corner[:, 1] - corner[:, 0], corner[:, 2] - corner[:, 0])
    cross[np.sum(cross * normals[faces].sum(1), 1) < 0] *= -1
    of_face = piece[tri[:, 0]]
    middle = points.mean(0)
    volume = np.bincount(of_face, np.sum((corner.mean(1) - middle) * cross, 1), piece.max() + 1)
    return normals * np.where(volume < 0, -1.0, 1.0)[piece[back]][:, None]


def smoother(count, faces, points):
    a = np.concatenate([faces[:, [0, 1]], faces[:, [1, 2]], faces[:, [2, 0]]])
    a = np.concatenate([a, a[:, ::-1]])
    a = a[a[:, 0] != a[:, 1]]
    m = coo_matrix((np.ones(len(a)), (a[:, 0], a[:, 1])), shape=(count, count)).tocsr()
    m.data[:] = 1.0
    m = m + diags(np.ones(count))
    return diags(1.0 / np.asarray(m.sum(1)).ravel()) @ m


def fibre_flow(points, normals, uv, faces, paint, steps=6):
    """Hairs run where the relief and the paint change least: the weakest axis of both gradients."""
    first, back, tri = weld(points, faces)
    p = points[first]
    n = np.zeros_like(p)
    np.add.at(n, back, normals)
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    ok = (tri[:, 0] != tri[:, 1]) & (tri[:, 1] != tri[:, 2]) & (tri[:, 0] != tri[:, 2])
    tri, uv_t = tri[ok], uv[faces[ok]]
    e1, e2 = p[tri[:, 1]] - p[tri[:, 0]], p[tri[:, 2]] - p[tri[:, 0]]
    cross = np.cross(e1, e2)
    area = np.linalg.norm(cross, axis=1) + 1e-12
    face_n = cross / area[:, None]
    # Gradient of any quantity given at the corners, as a vector on the triangle.
    g1 = np.cross(e2, face_n) / area[:, None]
    g2 = np.cross(face_n, e1) / area[:, None]
    tensor = np.zeros((len(tri), 3, 3))
    for axis in range(3):
        v = n[tri][:, :, axis]
        g = (v[:, 1] - v[:, 0])[:, None] * g1 + (v[:, 2] - v[:, 0])[:, None] * g2
        tensor += g[:, :, None] * g[:, None, :]
    scale = np.median(np.trace(tensor, axis1=1, axis2=2)) + 1e-9
    tensor /= scale
    # The painted strands, measured in the texture, carried to space by the same triangle.
    size = paint.shape[0]
    gy, gx = np.gradient(paint)
    mid = uv_t.mean(1) % 1.0
    px, py = (mid[:, 0] * size).astype(int) % size, (mid[:, 1] * size).astype(int) % size
    du1, du2 = uv_t[:, 1] - uv_t[:, 0], uv_t[:, 2] - uv_t[:, 0]
    for oy in (-3, 0, 3):
        for ox in (-3, 0, 3):
            u = gx[(py + oy) % size, (px + ox) % size] * size
            v = gy[(py + oy) % size, (px + ox) % size] * size
            rise1, rise2 = u * du1[:, 0] + v * du1[:, 1], u * du2[:, 0] + v * du2[:, 1]
            g = rise1[:, None] * g1 + rise2[:, None] * g2
            strong = np.linalg.norm(g, axis=1, keepdims=True)
            g = g / (np.median(strong) * 2.0 + strong + 1e-9)
            tensor += g[:, :, None] * g[:, None, :] * 0.25
    weight = area / area.mean()
    vert = np.zeros((len(p), 3, 3))
    for c in range(3):
        np.add.at(vert, tri[:, c], (tensor / (1.0 + np.trace(tensor, axis1=1, axis2=2))[:, None, None]) * weight[:, None, None])
    mean = smoother(len(p), tri, p)
    flat = vert.reshape(-1, 9)
    for _ in range(steps):
        flat = mean @ flat
    vert = flat.reshape(-1, 3, 3)
    # The normal is never the answer.
    trace = np.trace(vert, axis1=1, axis2=2)[:, None, None]
    vert = vert + np.eye(3) * 1e-9 + n[:, :, None] * n[:, None, :] * trace * 50.0
    values, axes = np.linalg.eigh(vert)
    flow = axes[:, :, 0]
    sure = 1.0 - (values[:, 0] / np.maximum(values[:, 1], 1e-12))
    # Root to tip: down, and away from the thick of the body; then neighbours agree.
    down = np.array([0.0, -1.0, 0.0])
    away = p - p.mean(0)
    away[:, 1] = 0.0
    away /= np.linalg.norm(away, axis=1, keepdims=True) + 1e-6
    guide = down + 0.5 * away
    flow *= np.where(np.sum(flow * guide, 1) < 0, -1.0, 1.0)[:, None]
    for _ in range(5):
        near = mean @ (flow * sure[:, None])
        flow *= np.where(np.sum(flow * near, 1) < 0, -1.0, 1.0)[:, None]
    lay = guide - n * np.sum(guide * n, 1)[:, None]
    # Where relief and paint say nothing the coat simply hangs.
    flow = flow * sure[:, None] + lay * (1.0 - sure[:, None]) * 0.6
    for _ in range(2):
        flow = mean @ flow
    flow -= n * np.sum(flow * n, 1)[:, None]
    flow /= np.linalg.norm(flow, axis=1, keepdims=True) + 1e-9
    return flow[back], sure[back], back, mean


def main():
    model, hairs, reach = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
    points, normals, tangents, uv, faces = load(model)
    image = np.asarray(Image.open(ASSETS / f"{model}_paint.png").convert("RGB"), np.float64) / 255.0
    linear = np.where(image <= 0.04045, image / 12.92, ((image + 0.055) / 1.055) ** 2.4)
    luma = linear @ np.array([0.2126, 0.7152, 0.0722])

    dirs = sphere(96)
    if len(sys.argv) > 4:
        out = outward(points, normals, faces) if sys.argv[4] == "shells" else normals
        crossed = vanes_crossed(points, out, faces, dirs, reach, sys.argv[4] == "shells")
        if sys.argv[4] == "shells":
            # A body is a closed shell too, but a full one: a vane every 2.5 millimetres inside.
            crossed = np.maximum(crossed, path_lengths(points, out, faces, dirs, 0.5) / 0.0025 - 3.0)
        hair = np.minimum(crossed * hairs, RANGE)
    else:
        hair = np.minimum(path_lengths(points, normals, faces, dirs, reach) * hairs, RANGE)
    fall = 0.25
    field = fit_field(hair, dirs, normals, fall)
    limit = np.maximum(np.linalg.norm(field[:, :3], axis=1) / RANGE, 1.0)
    field[:, :3] /= limit[:, None]
    field[:, 3] = np.clip(field[:, 3], 0.0, RANGE)
    fitted = np.maximum(field[:, :3] @ dirs.T + field[:, 3:4], 0.0)
    error = np.exp(-fall * fitted) - np.exp(-fall * hair)

    flow, sure, back, mean = fibre_flow(points, normals, uv, faces, luma)

    # Height: how much of the sky above the lie of the coat a point sees through the hairs.
    cosine = np.maximum(normals @ dirs.T, 0.0)
    height = np.sum(cosine * np.exp(-fall * hair), 1) / np.sum(cosine, 1)
    low, high = np.percentile(height, [3, 85])
    height = np.clip((height - low) / (high - low), 0.0, 1.0)

    texel = (uv % 1.0 * image.shape[0]).astype(int) % image.shape[0]
    colour = linear[texel[:, 1], texel[:, 0]]
    coat = np.ones(len(points))
    if model == "basajaun":
        # Face, hands and feet are pink: far redder than green and light.
        ratio = colour[:, 0] / (colour[:, 1] + 1e-4)
        coat = 1.0 - np.clip((ratio - 1.75) / 0.3, 0, 1) * np.clip((colour[:, 0] - 0.10) / 0.06, 0, 1)
    welded = np.zeros(back.max() + 1)
    np.add.at(welded, back, coat)
    welded /= np.bincount(back)
    for _ in range(2):
        welded = mean @ welded
    coat = np.clip(welded[back] * 1.4 - 0.3, 0.0, 1.0)

    t = tangents[:, :3]
    b = np.cross(normals, t) * tangents[:, 3:4]
    frame = np.stack([t, b, normals], 1)
    local = np.einsum("vij,vj->vi", frame, field[:, :3])
    lie = np.einsum("vij,vj->vi", frame, flow)
    lie[:, :2] /= np.linalg.norm(lie[:, :2], axis=1, keepdims=True) + 1e-9
    first = np.concatenate([local / RANGE * 0.5 + 0.5, field[:, 3:4] / RANGE], 1)
    second = np.concatenate([lie[:, :2] * 0.5 + 0.5, coat[:, None], height[:, None]], 1)
    packed = np.concatenate([first, second], 1)
    (ASSETS / f"{model}.coat").write_bytes(np.round(np.clip(packed, 0, 1) * 255).astype(np.uint8).tobytes())
    print(
        json.dumps(
            {
                "model": model,
                "vertices": len(points),
                "transmittance_rms": round(float(np.sqrt(np.mean(error**2))), 4),
                "transmittance_bias": round(float(error.mean()), 4),
                "height_mean": round(float(height.mean()), 3),
                "coat_share": round(float(coat.mean()), 3),
                "flow_sure": round(float(sure.mean()), 3),
                "hairs_median_through": round(float(np.median(hair[:, dirs[:, 2] > 0].min(1))), 2),
            }
        )
    )


if __name__ == "__main__":
    main()
