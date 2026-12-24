"""Paint the wear each land leaves on Wren's clothes (mud, dust, salt, frost, ink).
Usage:
  blender -b char_wren_v01.blend --python wren_land_wear.py -- dump <uv.npz>
  python3 wren_land_wear.py <uv.npz> <out_dir>
  python3 wren_land_wear.py unrolled <out_dir>

Step one (inside Blender) dumps every triangle's UVs, rest positions and normals.
Step two rasterizes them into UV space, so each texel knows its height on the body,
which way it faces and a 3D position for noise, then paints per land:
- hem:     a band rising from the boots with a ragged top edge (mud, dust, salt, frost);
- top:     what settles on surfaces facing up (dust on the shoulders, frost);
- speckle: blobs scattered in 3D (resin, ink, sealing wax), so they cross UV seams;
- bleach:  sun fading, stronger high up.
Each land writes T_Wren_Wear_<land>.png (RGB colour) and T_Wren_WearMask_<land>.png
(how much of it covers the base colour). Godot lays them over any coat as the body
material's detail layer, so the four coat variants combine with every land.
Head and hair (above the neck) are left clean. Colours come from the land palettes in
design/art/art-direction.md.

"unrolled" paints one picture per land for every outfit whose second UV is the unrolled
body (u = angle around the body or the leg, v = height / 1.8 m): T_Wren_WearUnrolled_<land>.png,
colour plus cover in the alpha. It needs no model, so new outfits get their dirt for free."""
import sys, os

SIZE = 1024
NECK_Z = 1.40
LANDS = {
    # sage-green water line and marsh mud up the boots and hem
    'stillmere': [('hem', '#5A4A38', 0.28, 0.7), ('hem', '#7E8F5A', 0.46, 0.22)],
    # forest floor, cedar resin specks and bark dust on the shoulders
    'cedar_deep': [('hem', '#1F3A2E', 0.22, 0.5), ('speckle', '#7A3E2A', 0.011, 0.75), ('top', '#3B4A2E', 0.55, 0.3)],
    # sun-faded cloth and dry dust over everything below the waist
    'hollow_plains': [('bleach', '#E7D9B8', 0.18, 0.0), ('hem', '#C9AE78', 0.55, 0.32), ('top', '#E7D9B8', 0.6, 0.35)],
    # slate grit at the knees and hem, a thread of vermilion dust
    'eight_vales': [('hem', '#6C7FA3', 0.34, 0.35), ('speckle', '#C8452F', 0.003, 0.5)],
    # salt rings up to the shins, spray on the shoulders
    'narrows': [('hem', '#E4EEEA', 0.32, 0.45), ('hem', '#2F7F86', 0.12, 0.3), ('top', '#A9D6CF', 0.6, 0.25)],
    # frost on the hem and on every surface facing the sky
    'floe': [('hem', '#BFE1EE', 0.36, 0.5), ('top', '#EFEFE6', 0.45, 0.55)],
    # soot at the hem, ink spatters and a few drops of sealing wax
    'scrivenhold': [('hem', '#8E8C86', 0.2, 0.4), ('speckle', '#1E2A44', 0.011, 0.85), ('speckle', '#8C2F2F', 0.002, 0.8)],
}


def dump(out):
    import bpy
    import numpy as np
    me = [o for o in bpy.data.objects if o.type == 'MESH'][0]
    m = me.data
    m.calc_loop_triangles()
    uv = m.uv_layers.active.data
    n = len(m.loop_triangles)
    U = np.zeros((n, 3, 2), np.float32)
    P = np.zeros((n, 3, 3), np.float32)
    N = np.zeros((n, 3, 3), np.float32)
    for i, t in enumerate(m.loop_triangles):
        for k in range(3):
            U[i, k] = uv[t.loops[k]].uv
            v = m.vertices[t.vertices[k]]
            P[i, k] = me.matrix_world @ v.co
            N[i, k] = v.normal
    np.savez(out, U=U, P=P, N=N)
    print('RESULT', n)


def rasterize(U, P, N, size):
    """Per texel: position (3), normal z, coverage."""
    import numpy as np
    pos = np.zeros((size, size, 3), np.float32)
    nz = np.zeros((size, size), np.float32)
    cov = np.zeros((size, size), bool)
    px = U * size
    px[..., 1] = size - px[..., 1]          # image rows go down
    for t in range(len(U)):
        a, b, c = px[t]
        x0, y0 = np.floor(np.minimum(np.minimum(a, b), c)).astype(int)
        x1, y1 = np.ceil(np.maximum(np.maximum(a, b), c)).astype(int)
        x0, y0 = max(x0, 0), max(y0, 0)
        x1, y1 = min(x1, size - 1), min(y1, size - 1)
        if x1 < x0 or y1 < y0:
            continue
        xs, ys = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(d) < 1e-9:
            continue
        w0 = ((b[1] - c[1]) * (xs - c[0]) + (c[0] - b[0]) * (ys - c[1])) / d
        w1 = ((c[1] - a[1]) * (xs - c[0]) + (a[0] - c[0]) * (ys - c[1])) / d
        w2 = 1 - w0 - w1
        e = -0.02                            # a little bleed over the edges
        inside = (w0 >= e) & (w1 >= e) & (w2 >= e)
        if not inside.any():
            continue
        yy, xx = (ys[inside] - 0.5).astype(int), (xs[inside] - 0.5).astype(int)
        W = np.stack([w0[inside], w1[inside], w2[inside]], -1)
        pos[yy, xx] = W @ P[t]
        nz[yy, xx] = W @ N[t][:, 2]
        cov[yy, xx] = True
    return pos, nz, cov


def noise3(p, scale, seed):
    """Smooth value noise in 3D, 0..1."""
    import numpy as np
    rng = np.random.default_rng(seed)
    g = rng.random((32, 32, 32)).astype(np.float32)
    q = p * scale
    i = np.floor(q).astype(int)
    f = q - i
    f = f * f * (3 - 2 * f)
    out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (f[..., 0] if dx else 1 - f[..., 0]) * (f[..., 1] if dy else 1 - f[..., 1]) * (f[..., 2] if dz else 1 - f[..., 2])
                out = out + w * g[(i[..., 0] + dx) % 32, (i[..., 1] + dy) % 32, (i[..., 2] + dz) % 32]
    return out


def fbm(p, scale, seed):
    return 0.6 * noise3(p, scale, seed) + 0.3 * noise3(p, scale * 2.3, seed + 1) + 0.1 * noise3(p, scale * 5.1, seed + 2)


def hexrgb(h):
    h = h.lstrip('#')
    return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]


def layered(pos, z, nz, body, li, layers):
    """Colour and cover of one land, layer over layer."""
    import numpy as np
    col = np.zeros((*z.shape, 3), np.float32)
    mask = np.zeros(z.shape, np.float32)
    for k, (kind, hexc, a, b) in enumerate(layers):
        c = np.array(hexrgb(hexc), np.float32)
        seed = 100 * li + 10 * k
        n = fbm(pos, 9.0, seed)
        if kind == 'hem':
            top = a + (n - 0.5) * 0.18     # ragged edge
            m = np.clip((top - z) / 0.06, 0, 1) * b
            # patchy, never a flat band: splashes thin out towards the top
            patch = np.clip((fbm(pos, 22.0, seed + 5) - 0.3) / 0.35, 0, 1)
            m *= 0.35 + 0.65 * patch
        elif kind == 'top':
            m = np.clip((nz - a) / 0.25, 0, 1) * b * (0.6 + 0.8 * n)
        elif kind == 'speckle':
            s = fbm(pos, 60.0, seed)
            cut = 1 - a * 18                 # density -> threshold
            m = np.clip((s - cut) / 0.03, 0, 1) * b
        else:                                # bleach
            m = np.clip((z - 0.5) / 0.8, 0, 1) * a * (0.7 + 0.6 * n)
        m = np.clip(m, 0, 1) * body
        col = col * (1 - m[..., None]) + c * m[..., None]
        mask = mask + m * (1 - mask)
    # keep colour defined everywhere the mask could be sampled (mip bleeding)
    filled = mask > 0.001
    if filled.any():
        mean = col[filled].mean(0) / np.maximum(mask[filled].mean(), 1e-3)
        col[~filled] = np.clip(mean, 0, 1)
    col = np.where(filled[..., None], col / np.maximum(mask[..., None], 1e-3), col)
    return col, mask


def paint(npz, out_dir):
    import numpy as np
    from PIL import Image
    d = np.load(npz)
    pos, nz, cov = rasterize(d['U'], d['P'], d['N'], SIZE)
    z = pos[..., 2]
    body = cov & (z < NECK_Z)
    os.makedirs(out_dir, exist_ok=True)
    for li, (land, layers) in enumerate(LANDS.items()):
        col, mask = layered(pos, z, nz, body, li, layers)
        Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8)).save(os.path.join(out_dir, f'T_Wren_Wear_{land}.png'))
        Image.fromarray((np.clip(mask, 0, 1) * 255).astype(np.uint8)).save(os.path.join(out_dir, f'T_Wren_WearMask_{land}.png'))
        print('wrote', land, 'cover', round(float((mask > 0.2).sum() / max(body.sum(), 1)), 3))


def unrolled(out_dir):
    """The body as a tube: every pixel gets a height, a rough 3D point for the noise and how much it faces up."""
    import numpy as np
    from PIL import Image
    w, h = 1024, 2048
    z = (1 - (np.arange(h) + 0.5) / h) * 1.8
    a = ((np.arange(w) + 0.5) / w - 0.5) * 2 * np.pi
    z, a = np.meshgrid(z, a, indexing='ij')
    r = np.interp(z, [0, 0.3, 0.8, 0.95, 1.3, 1.4], [0.06, 0.06, 0.08, 0.15, 0.16, 0.08])
    pos = np.stack([np.sin(a) * r, -np.cos(a) * r, z], -1).astype(np.float32) + 0.5
    # toe caps, tops of the shoulders
    nz = np.maximum(np.interp(z, [1.27, 1.37, 1.44], [0, 1, 1]), np.interp(z, [0, 0.05, 0.10], [0.7, 0.6, 0]) * np.clip(np.cos(a), 0, 1))
    nz = np.where(nz > 0.05, nz + (fbm(pos, 16.0, 7) - 0.5) * 1.1, 0)  # ragged, not a band
    cloth = z < 1.44
    os.makedirs(out_dir, exist_ok=True)
    for li, (land, layers) in enumerate(LANDS.items()):
        col, mask = layered(pos, z, nz, cloth, li, layers)
        rgba = np.dstack([col, mask])
        Image.fromarray((np.clip(rgba, 0, 1) * 255).astype(np.uint8)).save(os.path.join(out_dir, f'T_Wren_WearUnrolled_{land}.png'))
        print('wrote', land, 'cover', round(float((mask > 0.2).mean()), 3))


if __name__ == '__main__':
    if 'unrolled' in sys.argv:
        unrolled(sys.argv[-1])
    elif 'dump' in sys.argv:
        dump(sys.argv[-1])
    else:
        paint(sys.argv[-2], sys.argv[-1])
