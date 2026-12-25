"""Trascrizione fedele (numpy) di horizon_field.gd, horizon_shadow.glsl e horizon_shadow.gdshaderinc.
I numeri di riga nei commenti sono quelli dei file originali."""
import numpy as np
F = np.float32
NO_TOP, NO_BASE, TRUNK = -1000.0, 1000.0, 1.2


# ---- horizon_field.gd ----
def cloud(faces, limit=2000):
    """_cloud(), righe 144-168. faces: (n,3,3)."""
    e1, e2 = faces[:, 1] - faces[:, 0], faces[:, 2] - faces[:, 0]
    area = np.cumsum(np.linalg.norm(np.cross(e1, e2), axis=1) * .5)
    wanted = int(np.clip(int(area[-1] / .3), 64, limit))
    n = np.arange(wanted)
    f = np.minimum(np.searchsorted(area, (n + .5) / wanted * area[-1]), len(faces) - 1)
    u, v = (n * .7548776662) % 1, (n * .5698402909) % 1
    flip = u + v > 1
    u, v = np.where(flip, 1 - u, u), np.where(flip, 1 - v, v)
    return faces[f, 0] + e1[f] * u[:, None] + e2[f] * v[:, None]


class Field:
    def __init__(s, size, cell, ground):
        s.size, s.cell = size, cell
        c = (np.arange(size) + .5) * cell - size * cell * .5
        x, z = np.meshgrid(c, c)
        g = ground(x, z).astype(F)
        s.data = np.stack([g, g, np.full_like(g, NO_TOP), np.full_like(g, NO_BASE)], -1)
        s.max_height = max(0., float(g.max()))

    def stamp(s, pts, crown):
        """stamp(), righe 79-98: massimi e minimi per cella."""
        i = np.floor(pts[:, 0] / s.cell + s.size * .5).astype(int)
        j = np.floor(pts[:, 2] / s.cell + s.size * .5).astype(int)
        y = pts[:, 1].astype(F)
        ok = (i >= 0) & (j >= 0) & (i < s.size) & (j < s.size)
        i, j, y = i[ok], j[ok], y[ok]
        g = s.data[j, i, 0]
        ok = y >= g + .2
        if crown:
            ok &= y > g + TRUNK
        i, j, y = i[ok], j[ok], y[ok]
        if len(y) == 0:
            return
        if crown:
            np.maximum.at(s.data[..., 2], (j, i), y)
            np.minimum.at(s.data[..., 3], (j, i), y)
        else:
            np.maximum.at(s.data[..., 1], (j, i), y)
        s.max_height = max(s.max_height, float(y.max()))

    def mips(s):
        """mips(), righe 110-130."""
        out = [s.data]
        while out[-1].shape[0] > 1:
            a = out[-1]
            q = np.stack([a[0::2, 0::2], a[0::2, 1::2], a[1::2, 0::2], a[1::2, 1::2]])
            m = q.max(0)
            m[..., 3] = q[..., 3].min(0)
            out.append(m)
        return out


def bilinear(tex, u, v):
    n = tex.shape[0]
    x, y = u * n - .5, v * n - .5
    i, j = np.floor(x).astype(int), np.floor(y).astype(int)
    a, b = (x - i).astype(F), (y - j).astype(F)
    if tex.ndim == 3:
        a, b = a[..., None], b[..., None]
    q = lambda k: np.clip(k, 0, n - 1)
    i0, i1, j0, j1 = q(i), q(i + 1), q(j), q(j + 1)
    return (tex[j0, i0] * (1-a) + tex[j0, i1] * a) * (1-b) + (tex[j1, i0] * (1-a) + tex[j1, i1] * a) * b


def nearest(tex, u, v):
    n = tex.shape[0]
    q = lambda k: np.clip(np.floor(k * n).astype(int), 0, n - 1)
    return tex[q(v), q(u)]


# ---- horizon_shadow.glsl ----
def march(field, sun, growth=.025, iters=400, half=True, fix_penumbra=False, pen=.012, cells=None, solid_near=False):
    """main(), righe 24-67. sun = (sx, sz, tan). cells = (cx, cz) facoltativi.
    fix_penumbra = correzione proposta (scelta per copertura e non per altezza).
    solid_near = correzione proposta: suolo lineare, solidi dal texel piu' vicino, livello per eccesso."""
    mips, cell, size = field.mips(), field.cell, field.size
    if cells is None:
        cx, cz = np.meshgrid(np.arange(size), np.arange(size))
    else:
        cx, cz = cells
    shape = cx.shape
    u0, v0 = (cx.ravel() + .5) / size, (cz.ravel() + .5) / size
    h0 = bilinear(mips[0][..., 0], u0, v0)
    n = len(u0)
    solid, sd = np.full(n, -4., F), np.zeros(n, F)
    top, base, cd = np.full(n, -4., F), np.full(n, -4., F), np.zeros(n, F)
    key = np.full(n, -1e9, F)
    live = np.ones(n, bool)
    d, inv = cell, 1 / (size * cell)
    steps = 0
    for _ in range(iters):
        stride = max(cell, d * growth)
        lvl = int(min(np.floor(np.log2(stride / cell) + .5), len(mips) - 1))
        if solid_near:
            lvl = int(min(np.ceil(np.log2(stride / cell) - 1e-6), len(mips) - 1))
        u, v = u0 + sun[0] * d * inv, v0 + sun[1] * d * inv
        live &= (u >= 0) & (v >= 0) & (u <= 1) & (v <= 1)
        drop = d * sun[2]
        ws = np.clip(d * pen, .3, 8.) if fix_penumbra else 0.
        wc = np.clip(d * pen, .5, 8.) if fix_penumbra else 0.
        if fix_penumbra:
            live &= ~(field.max_height - drop - h0 < np.maximum(solid, 0) - wc)
        else:
            live &= ~(field.max_height - drop - h0 < np.maximum(solid, -1.))
        w = np.nonzero(live)[0]
        if len(w) == 0:
            break
        steps += 1
        val = bilinear(mips[lvl][..., 1], u[w], v[w]) - drop - h0[w]
        if solid_near:
            q = nearest(mips[lvl], u[w], v[w])
            g = bilinear(mips[lvl][..., 0], u[w], v[w])
            val = np.where(q[:, 1] > q[:, 0] + .5, np.maximum(g, q[:, 1]), g) - drop - h0[w]
        if fix_penumbra:
            r = (val - .35) / ws
            k = np.where(r < 1, r, 1 + (val - .35 - ws))
            up = k > key[w]
            key[w[up]] = k[up]
        else:
            up = val > solid[w]
        solid[w[up]] = val[up]; sd[w[up]] = d
        kk = nearest(mips[lvl], u[w], v[w])[:, 2:]
        nx, ny = kk[:, 0] - drop - h0[w], kk[:, 1] - drop - h0[w]
        ok = (kk[:, 0] > kk[:, 1]) & (nx > -wc)
        a, nx, ny = w[ok], nx[ok], ny[ok]
        t, b = top[a], base[a]
        first = (cd[a] == 0) if fix_penumbra else (t <= 0)
        touch = ~first & (ny <= t + .5) & (nx >= b - .5)
        rest = ~first & ~touch
        better = rest & (np.minimum(nx, 4) - np.maximum(ny, 0) > np.minimum(t, 4) - np.maximum(b, 0))
        take = first | better
        top[a] = np.where(take, nx, np.where(touch, np.maximum(t, nx), t))
        base[a] = np.where(take, ny, np.where(touch, np.minimum(b, ny), b))
        cd[a[take]] = d
        d += stride
    out = np.stack([solid, sd, np.maximum(top, -4), np.clip(base, -4, 500)], -1).reshape(shape + (4,))
    cd = cd.reshape(shape)
    if half:
        out, cd = out.astype(np.float16).astype(F), cd.astype(np.float16).astype(F)
    march.steps = steps
    return out, cd


# ---- horizon_shadow.gdshaderinc ----
def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def coverage(m, cd, agl, pen, view_w, skip):
    """righe 29-37"""
    ws, wc = np.clip(m[..., 1] * pen, .3, 8), np.clip(cd * pen, .5, 8)
    solid = 1 - ss(-ws, ws, agl - m[..., 0])
    can = ss(-wc, wc, agl - m[..., 3]) * (1 - ss(-wc, wc, agl - m[..., 2]))
    can = can * ss(-1., .5, m[..., 2]) * .96
    solid = solid * np.maximum(view_w, ss(25., 55., m[..., 1] + skip))
    can = can * np.maximum(view_w, ss(25., 55., cd + skip))
    return (1 - solid) * (1 - can)


def lit(field, out, cd, sun, x, y, z, skip=0., view_w=1., pen=.012, pcf=False, bias=.35):
    """hs_one(), righe 20-38. pcf = correzione proposta: prima il confronto, poi il filtro."""
    world = field.size * field.cell
    u, v = (x + sun[0] * skip) / world + .5, (z + sun[1] * skip) / world + .5
    agl = y + skip * sun[2] - bilinear(field.data[..., 0], u, v) + bias
    if not pcf:
        return coverage(bilinear(out, u, v), bilinear(cd, u, v), agl, pen, view_w, skip)
    n = field.size
    px, py = u * n - .5, v * n - .5
    i, j = np.floor(px).astype(int), np.floor(py).astype(int)
    a, b = px - i, py - j
    tot = 0
    for dj in (0, 1):
        for di in (0, 1):
            q, r = np.clip(j + dj, 0, n - 1), np.clip(i + di, 0, n - 1)
            tot = tot + (a if di else 1 - a) * (b if dj else 1 - b) * coverage(out[q, r], cd[q, r], agl, pen, view_w, skip)
    return tot


def sun_param(azimuth_deg, elev_deg):
    a, e = np.radians(azimuth_deg), np.radians(elev_deg)
    return np.array([np.cos(a), np.sin(a), np.tan(e)])
