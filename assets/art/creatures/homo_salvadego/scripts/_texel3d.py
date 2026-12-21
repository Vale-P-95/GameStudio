"""Mappa texel -> posizione 3D (rasterizzazione delle UV con coordinate baricentriche), comune ai ritocchi di texture."""
import numpy as np

def texel_positions(ob, W, H):
    me = ob.data; mw = ob.matrix_world
    co = np.array([mw @ v.co for v in me.vertices], np.float32)
    me.calc_loop_triangles()
    tri_v = np.zeros((len(me.loop_triangles), 3), np.int64); me.loop_triangles.foreach_get("vertices", tri_v.ravel())
    tri_l = np.zeros((len(me.loop_triangles), 3), np.int64); me.loop_triangles.foreach_get("loops", tri_l.ravel())
    luv = np.zeros((len(me.loops), 2), np.float32); me.uv_layers.active.data.foreach_get("uv", luv.ravel())
    pos = np.full((H, W, 3), np.nan, np.float32)
    for tv, tl in zip(tri_v, tri_l):
        P = luv[tl] * (W, H); x0, y0 = np.floor(P.min(0)).astype(int); x1, y1 = np.ceil(P.max(0)).astype(int)
        x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, W - 1), min(y1, H - 1)
        if x1 < x0 or y1 < y0: continue
        yy, xx = np.mgrid[y0:y1 + 1, x0:x1 + 1]; q = np.stack([xx + 0.5, yy + 0.5], -1)
        v0, v1 = P[1] - P[0], P[2] - P[0]; d = v0[0] * v1[1] - v0[1] * v1[0]
        if abs(d) < 1e-9: continue
        r = q - P[0]; b1 = (r[..., 0] * v1[1] - r[..., 1] * v1[0]) / d; b2 = (v0[0] * r[..., 1] - v0[1] * r[..., 0]) / d; b0 = 1 - b1 - b2
        m = (b0 >= -0.02) & (b1 >= -0.02) & (b2 >= -0.02)
        if not m.any(): continue
        C = co[tv]; p3 = b0[..., None] * C[0] + b1[..., None] * C[1] + b2[..., None] * C[2]
        sub = pos[y0:y1 + 1, x0:x1 + 1]; sub[m] = p3[m]
    return pos

def hsv(rgb):
    mx = rgb.max(-1); mn = rgb.min(-1); sat = np.where(mx > 1e-4, (mx - mn) / np.maximum(mx, 1e-4), 0)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]; d = np.maximum(mx - mn, 1e-5)
    hue = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) / 6
    return hue, sat, mx

def noise3(p, scale, seed=0):
    """rumore a valori 3D (reticolo casuale, interpolazione smoothstep) in [0, 1]."""
    rng = np.random.default_rng(seed); G = rng.random((64, 64, 64)).astype(np.float32)
    q = np.nan_to_num(p) / scale; i = np.floor(q).astype(np.int64); f = q - i; f = f * f * (3 - 2 * f)
    out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (f[..., 0] if dx else 1 - f[..., 0]) * (f[..., 1] if dy else 1 - f[..., 1]) * (f[..., 2] if dz else 1 - f[..., 2])
                out = out + w * G[(i[..., 0] + dx) % 64, (i[..., 1] + dy) % 64, (i[..., 2] + dz) % 64]
    return out

def dilate_into(rgb, edited, ok, n=10):
    """estende i texel ritoccati nei texel fuori dai triangoli (niente cuciture al mip)."""
    for _ in range(n):
        acc = np.zeros_like(rgb); cnt = np.zeros(edited.shape, np.float32)
        for ax in (0, 1):
            for s in (-1, 1):
                e = np.roll(edited, s, ax); acc += np.roll(rgb, s, ax) * e[..., None]; cnt += e
        g = ~ok & ~edited & (cnt > 0); rgb[g] = acc[g] / cnt[g, None]; edited = edited | g
    return rgb
