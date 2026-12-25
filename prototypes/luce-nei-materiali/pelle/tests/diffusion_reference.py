# PROTOTYPE - NOT FOR PRODUCTION
"""Exact diffusion of a distant light in a sphere of skin, and the fits used by the shader.

The profile is Burley's: p(r) dr = (exp(-r/D) + exp(-r/3D)) / 4D dr, normalised over the plane.
On a sphere of radius R the area between two chords is still 2 pi r dr, so the same p(r) applies
with cos(angle) = 1 - r^2 / 2R^2, cut at r = 2R. A kernel that depends only on the angle multiplies
each Legendre term of the light by a number: no Monte Carlo needed.
"""
import numpy as np
from numpy.polynomial.legendre import leggauss, legval
from scipy.special import eval_legendre
from scipy.optimize import minimize

SIGMA_S = np.array([0.74, 0.88, 1.01])  # 1/mm, Jensen 2001, skin1
SIGMA_A = np.array([0.032, 0.17, 0.48])
DMFP = 1.0 / np.sqrt(3.0 * SIGMA_A * (SIGMA_A + SIGMA_S))
D = DMFP / 3.5  # Burley's d for the searchlight + dmfp configuration, s = 3.5 at albedo 0.33

DEGREES = 160
_x, _w = leggauss(4000)
_half = _x > 0
COSINE = np.array([(2 * l + 1) / 2 * np.sum(_w[_half] * _x[_half] * eval_legendre(l, _x[_half])) for l in range(DEGREES)])


def kernel(a):
    """Legendre multipliers of the profile on a sphere, a = D / R."""
    t, w = leggauss(600)
    # Substitution r = u^2 packs points near the centre, where the profile lives.
    top = np.sqrt(2.0 / a)
    u = 0.5 * top * (t + 1)
    r = u * u
    p = (np.exp(-r) + np.exp(-r / 3)) / 4 * 2 * u * 0.5 * top * w
    p /= p.sum()
    cos = 1 - (r * a) ** 2 / 2
    return np.array([np.sum(p * eval_legendre(l, cos)) for l in range(DEGREES)])


def exact(mu, a):
    # Gentle low-pass against ringing of the cut series (invisible once the kernel damps it).
    return legval(mu, COSINE * kernel(a))


def k1_exact(a):
    return kernel(a)[1]


if __name__ == "__main__":
    print("dmfp mm", DMFP.round(3), "D mm", D.round(3))
    mu = np.linspace(-1, 1, 401)
    for a in (0.005, 0.02, 0.05, 0.1, 0.2, 0.4, 0.8):
        e = exact(mu, a)
        print(f"a {a}: k1 {k1_exact(a):.4f}  7a^2 {1-7*a*a:.4f}  D(-1) {e[0]:.4f} D(0) {e[200]:.4f} D(1) {e[-1]:.4f}  mean {np.trapezoid(e, mu)/2:.4f}")
    # Fit even part: e(mu) = sqrt(c^2 + (h mu)^2), h from mean = 1/4
    even = {}
    for a in (0.01, 0.02, 0.04, 0.07, 0.1, 0.15, 0.2, 0.3, 0.4, 0.6, 0.8):
        k = k1_exact(a); e = exact(mu, a) - 0.5 * k * mu
        f = lambda p: np.sqrt(p[0] ** 2 + (p[1] * mu) ** 2)
        r = minimize(lambda p: np.sum((f(p) - e) ** 2), (a, .5), method="Nelder-Mead")
        print(a, "k1", round(k, 4), "c", r.x.round(4), "rms", round(float(np.sqrt(np.mean((f(r.x) - e) ** 2))), 5), "c vs sqrt(1-k1)", round(float(r.x[0] / np.sqrt(1 - k)), 4))
