# PROTOTYPE - NOT FOR PRODUCTION
"""How much of four pieces of sky a leaf sees, from the four numbers of its path field.

A wide light of axis a dims like  T(a) = exp(-(k s + sqrt((k s)^2 + (m q)^2))),  s = d.a: the
chord of path_chord with a softer direction (k) and a smaller core (m), because the mean of
exp(-tau) over a wide lobe always finds the gaps. Finds k and m on the oak, checks on the alder.
"""
import numpy as np
from scipy.optimize import least_squares
import bake_2 as b

SUN = np.array([0.985, 0.174, 0.0])
LOBES = {  # axis, weight over the sphere
    "zenith": (np.array([0, 1.0, 0]), lambda d: np.maximum(d[:, 1], 0)),
    "sun side": (SUN, lambda d: np.maximum(d @ SUN, 0) ** 3 * (d[:, 1] > 0)),
    "far side": (SUN * (-1, 1, 1), lambda d: np.maximum(d @ (SUN * (-1, 1, 1)), 0) ** 3 * (d[:, 1] > 0)),
    "ground": (np.array([0, -1.0, 0]), lambda d: np.maximum(-d[:, 1], 0)),
}


def model(x, f, a):
    s = x[0] * (f[:, :3] @ a)
    return np.exp(-(s + np.sqrt(s * s + (x[1] * f[:, 3]) ** 2)))


def crown(who):
    c = b.Crown(f"tree_{who}_a", who, 0.22)
    c.calibrate(np.random.default_rng(5))
    c.scale *= min(0.5 * b.SPECIES[who][0] * b.SPECIES[who][1] / c.across(), 1.0)
    p = c.leaves(1500, np.random.default_rng(2))
    tau = c.march(p, b.DIRS)
    return np.exp(-tau), b.fit_chord(tau)


if __name__ == "__main__":
    data = {w: crown(w) for w in ("oak", "alder")}
    for name, (a, lobe) in LOBES.items():
        w = lobe(b.DIRS)
        w /= w.sum()
        light, f = data["oak"]
        x = least_squares(lambda x: model(x, f, a) - light @ w, (0.7, 0.7)).x
        line = f"{name:9s} k {x[0]:.3f} m {x[1]:.3f}"
        for who, (light, f) in data.items():
            t = light @ w
            e = model(x, f, a) - t
            narrow = model((1, 1), f, a) - t
            line += f" | {who}: mean {t.mean():.3f}, rms {np.sqrt((e**2).mean()):.3f}, bias {e.mean():+.3f}, no fit {np.sqrt((narrow**2).mean()):.3f}"
        print(line)
