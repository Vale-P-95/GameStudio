"""python3 controlli/matematica/formule.py : independent checks in plain numpy (float64)."""
import numpy as np
hg = lambda mu, g: (1 - g * g) / (4 * np.pi * (1 + g * g - 2 * g * mu) ** 1.5)
two = lambda mu, a, b, w: (1 - w) * hg(mu, a) + w * hg(mu, b)
mu = -1 + (np.arange(400000) + .5) / 200000
for name, l in dict(frazione=(.68, -.2, .35), volume=(.72, -.2, .3), lontano=(.62, -.2, .3), riferimento=(.75, -.2, .35)).items():
    print("phase", name, "integral %.6f" % (two(mu, *l).sum() * 2 * np.pi / 200000), "mu=1,.7,0,-1:", np.round(two(np.array([1, .7, 0, -1]), *l), 4))
def octaves(mu, tau, l=(.72, -.2, .3), a=.45, b=.45, c=.55, n=3):
    k = np.arange(n); w = b ** k / (b ** k).sum()
    return sum(w[i] * two(mu, l[0] * c**i, l[1] * c**i, l[2]) * np.exp(-a**i * tau) for i in k)
print("octaves integral at tau 0: %.6f" % (octaves(mu, 0.).sum() * 2 * np.pi / 200000))
for m in (1, .9, .5, 0, -1):
    print("seam at 160 m, mu %.1f: sun light in the air, volume (gain 1.7, octaves) / lontano (gain 1.2) = %.2f" % (m, 1.7 * octaves(m, 0.) / (1.2 * two(m, .62, -.2, .3))))
# flusso/marcia.glslinc phase is missing 1/(4 pi)
f = lambda mu: .45 * (1 - .49) / (1.49 - 1.4 * mu) ** 1.5 + .55 * (1 - .0225) / (1.0225 + .3 * mu) ** 1.5
print("flusso/marcia phase integral %.3f = 4 pi; with its 0.62 the sun is %.2f PI of a unit sun" % (f(mu).sum() * 2 * np.pi / 200000, .62 * 4 * np.pi / np.pi))
# profile
s = (np.arange(200000) + .5) / 200000
print("profile integral %.8f; share'(s)-profile max %.1e" % ((2 * (1 - 3*s**2 + 2*s**3)).mean(), np.abs((2 - 6*s**2 + 4*s**3) - 2*(1 - 3*s**2 + 2*s**3)).max()))
# self shadow of volume: 3 midpoint steps 6, 12, 24 m through a heavy layer, against the exact depth
share = lambda s: (lambda s: 2*s - 2*s**3 + s**4)(np.clip(s, 0, 1))
prof = lambda s: np.where((s >= 0) & (s < 1), 2 * (1 - 3*s**2 + 2*s**3), 0)
for thick in (1.5, 3, 7):
    for el in (15, 35, 60):
        sy = np.sin(np.radians(el)); y = np.linspace(0, .9 * thick, 50); dens = .05
        q = sum(dens * prof((y + sy * m) / thick) * L for m, L in ((3, 6), (12, 12), (30, 24)))
        ex = dens * thick * (1 - share(y / thick)) / sy
        print("self shadow: thick %.1f sun %d: exp(-tau) error max %.3f mean %+.3f" % (thick, el, np.abs(np.exp(-q) - np.exp(-ex)).max(), (np.exp(-q) - np.exp(-ex)).mean()))
# sun_left of frazione: how much darker than volume, lontano and the reference, that have none
for sy in (.2, .4, .8):
    print("frazione sun_fade at the ground, sin sun %.1f: x %.2f" % (sy, np.exp(-(.022 * 8 + .0008 * 130) / sy)))
# reversed depth, three writings
n, F = .05, 900.
z = np.geomspace(.06, 899, 2000); d = (n * F / z - n) / (F - n)
print("depth: frazione %.1e riferimento %.1e" % (np.abs((n*F/(F-n)) / (d + n/(F-n)) / z - 1).max(), np.abs(n*F / (d*(F-n)+n) / z - 1).max()))
d32 = d.astype(np.float32); zz = (np.float32(n*F/(F-n)) / (d32 + np.float32(n/(F-n)))) ; print("  in float32: %.1e" % np.abs(zz / z - 1).max())
