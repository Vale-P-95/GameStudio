"""Superfici dei letti di fuoco: legno carbonizzato, legno appena bruciacchiato, cenere e carbone in un atlante solo.
Scrive fire_bed_albedo.png (RGB colore, A quanto la crepa puo' ardere) e fire_bed_normal.png (RG normale, B rugosita').
Quadranti (u, v dal basso): 0,0 carbone di legna a scaglie · 1,0 legno bruno striato · 0,1 cenere · 1,1 testa del ceppo.
Uso: python tools/blender/fire_beds/textures.py <cartella>"""
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.spatial import cKDTree

HALF = 1024


def noise(rng, sx, sy, n=HALF):
    """Rumore senza cuciture, macchie larghe sx x sy pixel, media 0 e deviazione 1."""
    q = gaussian_filter(rng.standard_normal((n, n)), (sy, sx), mode="wrap")
    return (q-q.mean())/q.std()


def cells(rng, count, stretch, n=HALF):
    """Distanza dal bordo piu' vicino delle celle (0 sulla crepa) e un numero per cella. `stretch` allunga le celle lungo x."""
    pts = rng.random((count, 2))*n
    pts = np.concatenate([pts+np.array([i, j])*n for i in (-1, 0, 1) for j in (-1, 0, 1)])
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    x = x+noise(rng, 22, 22)*9
    y = y+noise(rng, 22, 22)*9
    scale = np.array([1/stretch, 1.])
    dist, who = cKDTree(pts*scale).query(np.stack([x.ravel(), y.ravel()], 1)*scale, k=2, workers=4)
    return (dist[:, 1]-dist[:, 0]).reshape(n, n), rng.random(len(pts))[who[:, 0] % len(pts)].reshape(n, n)


def step(a, b, x):
    t = np.clip((x-a)/(b-a), 0, 1)
    return t*t*(3-2*t)


def mix(a, b, t):
    return np.asarray(a)*(1-t[..., None])+np.asarray(b)*t[..., None]


def charcoal(rng):
    """Pelle di coccodrillo del legno arso: scaglie quasi quadrate, crepe profonde, un velo di cenere sui bordi alti."""
    edge, own = cells(rng, 170, 1.55)
    fine, _ = cells(rng, 1500, 2.2)
    grain = noise(rng, 60, 1.6)
    high = step(1., 17., edge)*(.86+.14*own)-.10*(1-step(0, 3.5, fine))+.030*grain
    col = mix((.018, .015, .015), (.105, .092, .090), np.clip(high*.8+.10*own+.05*noise(rng, 14, 14), 0, 1))
    veil = step(.35, 1.5, noise(rng, 70, 60)+.5*noise(rng, 9, 9))*step(8, 24, edge)
    col = mix(col, (.50, .475, .45), veil*.62)
    return col, high*9, 1-step(1.5, 11., edge), .92-.25*step(20, 40, edge)*own


def scorched(rng):
    """Legno ancora sano in punta al ceppo: fibra lunga, spacchi neri, riflessi bruni."""
    fibre = .6*noise(rng, 90, 1.5)+.5*noise(rng, 130, 5)+.3*noise(rng, 30, .8)
    split = step(1.35, 2.2, noise(rng, 110, 2.6))
    col = mix((.20, .112, .060), (.47, .305, .180), np.clip(.5+.26*fibre, 0, 1))
    col = mix(col, (.035, .024, .02), split)
    return col, fibre*.9-split*7, split*.35, np.full((HALF, HALF), .88)


def ash(rng):
    """Cenere: soffice, a grumi, con briciole nere."""
    lump = .8*noise(rng, 26, 26)+.45*noise(rng, 8, 8)+.22*noise(rng, 2, 2)
    crumb = step(1.9, 2.6, noise(rng, 3.2, 3.2))
    col = mix((.36, .335, .315), (.70, .675, .645), np.clip(.5+.24*lump, 0, 1))
    col = mix(col, (.06, .052, .05), crumb*.85)
    return col, lump*1.7+crumb*2, crumb*.6, np.full((HALF, HALF), .97)


def stump(rng):
    """Testa del ceppo: anelli e raggi spaccati, nera dal bordo verso il centro."""
    y, x = (np.mgrid[0:HALF, 0:HALF].astype(np.float32)-HALF/2)/(HALF/2)
    r = np.hypot(x, y)*(1+.05*noise(rng, 90, 90))
    a = np.arctan2(y, x)
    ring = .5+.5*np.sin(r*95+1.2*noise(rng, 60, 60))
    ray = np.zeros_like(r)
    for i in range(11):
        th = rng.uniform(-np.pi, np.pi)
        off = np.abs((a-th-.12*np.sin(7*r+i)+np.pi) % (2*np.pi)-np.pi)*r
        ray = np.maximum(ray, (1-step(.004, .030*(.3+r), off))*step(rng.uniform(0, .5), 1, r+.25))
    col = mix((.20, .115, .062), (.46, .30, .17), ring*.55+.2)
    dark = step(.12, .85, r+.16*noise(rng, 50, 50))
    col = mix(col, (.045, .036, .034), np.maximum(dark*.93, ray))
    return col, ring*1.4*(1-dark*.6)-ray*9, ray, np.full((HALF, HALF), .9)


def main():
    out = sys.argv[1]
    rng = np.random.default_rng(271)
    quads = {(0, 0): charcoal(rng), (1, 0): scorched(rng), (0, 1): ash(rng), (1, 1): stump(rng)}
    albedo, normal = np.zeros((2*HALF, 2*HALF, 4), np.uint8), np.zeros((2*HALF, 2*HALF, 3), np.uint8)
    for (u, v), (col, high, glow, rough) in quads.items():
        dy, dx = np.roll(high, -1, 0)-np.roll(high, 1, 0), np.roll(high, -1, 1)-np.roll(high, 1, 1)
        n = np.stack([-dx*.5, dy*.5, np.ones_like(high)], -1)
        n /= np.linalg.norm(n, axis=-1, keepdims=True)
        rows, cols = slice((1-v)*HALF, (2-v)*HALF), slice(u*HALF, (u+1)*HALF)
        srgb = np.clip(col, 0, 1)**(1/2.2)
        albedo[rows, cols] = np.concatenate([srgb, np.clip(glow, 0, 1)[..., None]], -1)*255+.5
        normal[rows, cols] = np.stack([n[..., 0]*.5+.5, n[..., 1]*.5+.5, np.clip(rough, 0, 1)], -1)*255+.5
    Image.fromarray(albedo, "RGBA").save(f"{out}/fire_bed_albedo.png")
    Image.fromarray(normal).save(f"{out}/fire_bed_normal.png")


if __name__ == "__main__":
    main()
