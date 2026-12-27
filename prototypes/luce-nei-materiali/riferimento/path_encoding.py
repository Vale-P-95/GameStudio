# PROTOTYPE - NOT FOR PRODUCTION
"""Which few numbers per vertex keep the optical depth in every direction best?

Compares, on the true depths of six crowns and a pierced solid, the encodings that fit in four or
five bytes. The error is measured on what the eye sees, exp(-tau). Also: 8 bit packing, and why the
bake must average transmittance and not depth. Writes data/encoding.json.   Needs only numpy.
"""
import json, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
rng = np.random.default_rng(3)


def sphere_dirs(n):
    i = np.arange(n) + 0.5
    z, a = 1 - 2 * i / n, i * 2.399963
    r = np.sqrt(1 - z * z)
    d = np.stack([r * np.cos(a), r * np.sin(a), z], 1)
    return np.concatenate([d, -d]) # opposite pairs: the closed form bake needs both ends


HALF = 96
DIRS = sphere_dirs(HALF)


def ell(p, c, a, fall):
    u = np.sqrt((((p - np.array(c)) / np.array(a)) ** 2).sum(-1))
    return np.where(u < 1, 1 - np.minimum(u, 1) ** fall, 0.0)


BLOBS = [((0, 0, 0), 1.1), ((1.1, 0, .3), .9), ((-.9, .6, .2), .95), ((-.2, -1.1, -.3), .9), ((.2, .2, 1.2), .85), ((.5, .9, -.7), .7)]


def cone(p):
    h = np.clip((p[..., 2] + 2) / 4, 0, 1)
    r = np.hypot(p[..., 0], p[..., 1])
    return np.where((np.abs(p[..., 2]) < 2) & (r < 1.4 * (1 - h)), 1.0, 0.0)


SHAPES = { # name: (density, optical depth across)
    "tonda": (lambda p: ell(p, (0, 0, 0), (2, 2, 2), 4), 6),
    "morbida": (lambda p: ell(p, (0, 0, 0), (2, 2, 2), 1), 6),
    "larga": (lambda p: ell(p, (0, 0, 0), (2.6, 2.6, 1.5), 3), 6),
    "alta": (lambda p: ell(p, (0, 0, 0), (1.4, 1.4, 2.6), 3), 6),
    "a ciuffi": (lambda p: np.max([ell(p, c, (r, r, r), 4) for c, r in BLOBS], axis=0), 6),
    "cono": (cone, 5),
}


def depths(density, across, p, dirs, steps=90, far=5.6):
    t = (np.arange(steps) + 0.5) * far / steps
    ref = density(np.linspace((-far, 0, 0), (far, 0, 0), 400)).sum() * 2 * far / 400
    out = np.empty((len(p), len(dirs)))
    for i, q in enumerate(p):
        out[i] = density(q + dirs[:, None, :] * t[None, :, None]).sum(1) * far / steps
    return out * across / ref


def points(density, n):
    p = rng.uniform(-2.7, 2.7, (200000, 3))
    return p[rng.random(len(p)) < density(p)][:n]


def basis_l1(d):
    return np.concatenate([d, np.ones((len(d), 1))], 1)


def fit_l1(tau, d):
    return np.linalg.lstsq(basis_l1(d), tau.T, rcond=None)[0].T


def eval_l1(f, d):
    return np.maximum(f @ basis_l1(d).T, 0)


def fit_l1_seen(tau, d):
    """L1 again, but fitted where it matters: weights exp(-tau), refined a few times."""
    B, out = basis_l1(d), fit_l1(tau, d)
    for i in range(len(tau)):
        w = np.exp(-tau[i]) + 0.02
        out[i] = np.linalg.lstsq(B * w[:, None], tau[i] * w, rcond=None)[0]
    return out


def fit_quad(tau, d):
    """L1 plus a curvature along its own axis: five numbers."""
    f = fit_l1(tau, d)
    out = []
    for i in range(len(tau)):
        n = f[i, :3] / (np.linalg.norm(f[i, :3]) + 1e-9)
        m = d @ n
        c = np.linalg.lstsq(np.stack([m, np.ones_like(m), m * m], 1), tau[i], rcond=None)[0]
        out.append([*(n * c[0]), c[1], c[2]])
    return np.array(out)


def eval_quad(f, d):
    n = f[:, :3] / (np.linalg.norm(f[:, :3], axis=1, keepdims=True) + 1e-9)
    return np.maximum(f[:, :3] @ d.T + f[:, 3:4] + f[:, 4:5] * (n @ d.T) ** 2, 0)


def fit_chord(tau, d):
    """The two ends of a chord: tau(w) - tau(-w) is linear in w, tau(w) tau(-w) is a constant.
    Exact for a uniform ball (Euclid III.35) and closed form for everything else."""
    half = len(d) // 2
    a, b = tau[:, :half], tau[:, half:]
    v = np.linalg.lstsq(2 * d[:half], (a - b).T, rcond=None)[0].T
    q = np.sqrt((a * b).mean(1))
    return np.concatenate([v, q[:, None]], 1)


def eval_chord(f, d):
    s = f[:, :3] @ d.T
    return s + np.sqrt(s * s + f[:, 3:4] ** 2)


def fit_chord_seen(tau, d, steps=8):
    """Same four numbers, moved by a few Gauss-Newton steps to fit exp(-tau), what the eye sees."""
    out = fit_chord(tau, d)
    for i in range(len(tau)):
        f, t = out[i].copy(), np.exp(-tau[i])
        f[3] = max(f[3], 0.05)
        lam, err = 1e-2, ((np.exp(-eval_chord(f[None], d)[0]) - t) ** 2).sum()
        for _ in range(steps):
            s = d @ f[:3]
            h = np.sqrt(s * s + f[3] ** 2)
            e = np.exp(-s - h)
            J = -e[:, None] * np.concatenate([d * (1 + s / h)[:, None], (f[3] / h)[:, None]], 1)
            g = f - np.linalg.solve(J.T @ J + lam * np.eye(4), J.T @ (e - t))
            g[3] = abs(g[3])
            new = ((np.exp(-eval_chord(g[None], d)[0]) - t) ** 2).sum()
            if new < err:
                f, err, lam = g, new, lam * 0.3
            else:
                lam *= 5
        out[i] = f
    return out


def squash(d, axes):
    """A stretched crown is a ball seen in stretched space: direction there, and its length."""
    w = d / np.array(axes) * np.prod(axes) ** (1 / 3)
    n = np.linalg.norm(w, axis=1, keepdims=True)
    return w / n, n[:, 0]


def score(tau, model):
    e = np.exp(-model) - np.exp(-tau)
    return dict(rms=float(np.sqrt((e ** 2).mean())), p99=float(np.quantile(abs(e), 0.99)), bias=float(e.mean()))


def pack_linear(f, rng_):
    v = np.round(np.clip(f[:, :3] / rng_ * 0.5 + 0.5, 0, 1) * 255) / 255
    w = np.round(np.clip(f[:, 3:4] / rng_, 0, 1) * 255) / 255
    return np.concatenate([(v * 2 - 1) * rng_, w * rng_], 1)


def pack_root(f, rng_):
    """Square root companding: fine steps where the light still gets through."""
    v = np.sign(f[:, :3]) * np.sqrt(np.clip(abs(f[:, :3]) / rng_, 0, 1))
    v = np.round((v * 0.5 + 0.5) * 254) / 254 * 2 - 1 # 254: zero is exact
    w = np.round(np.sqrt(np.clip(f[:, 3:4] / rng_, 0, 1)) * 255) / 255
    return np.concatenate([v * abs(v) * rng_, w * w * rng_], 1)


AXES = {"larga": (2.6, 2.6, 1.5), "alta": (1.4, 1.4, 2.6), "cono": (1.4, 1.4, 2.0)}


def fit_chord_seen_scaled(tau, w, n):
    return fit_chord(tau * n, w)


def main():
    out = {"shapes": {}, "packing": {}, "mean": {}}
    keep = []
    for name, (dens, across) in SHAPES.items():
        p = points(dens, 250)
        tau = depths(dens, across, p, DIRS)
        f = fit_chord(tau, DIRS)
        out["shapes"][name] = {
            "L1 (v1)": score(tau, eval_l1(fit_l1(tau, DIRS), DIRS)),
            "L1 pesata": score(tau, eval_l1(fit_l1_seen(tau, DIRS), DIRS)),
            "L1+quadrato (5)": score(tau, eval_quad(fit_quad(tau, DIRS), DIRS)),
            "corda (v2)": score(tau, eval_chord(f, DIRS)),
            "corda rifinita": score(tau, eval_chord(fit_chord_seen(tau, DIRS), DIRS))}
        if name in AXES:
            w, n = squash(DIRS, AXES[name])
            g = fit_chord_seen_scaled(tau, w, n)
            out["shapes"][name]["corda + assi"] = score(tau, eval_chord(g, w) / n)
        keep.append((tau, f, fit_l1(tau, DIRS)))
        print(name, {k: (round(v["rms"], 4), round(v["p99"], 3)) for k, v in out["shapes"][name].items()})
    for r in (4.0, 8.0, 12.0):
        e = {}
        for tag, idx, pk, ev in (("corda, passi uguali", 1, pack_linear, eval_chord), ("corda, radice", 1, pack_root, eval_chord),
                                 ("L1, passi uguali", 2, pack_linear, eval_l1)):
            d = np.concatenate([(np.exp(-ev(pk(k[idx], r), DIRS)) - np.exp(-ev(k[idx], DIRS))).ravel() for k in keep])
            e[tag] = dict(rms=float(np.sqrt((d ** 2).mean())), max=float(abs(d).max()))
        out["packing"][str(r)] = e
        print("range", r, e)
    # Leaves in tufts: a vertex speaks for a neighbourhood. Average the depth, or the light?
    for clump in (1.0, 2.0, 4.0):
        t = 2.0 * rng.gamma(2.0 / clump, clump / 2.0, 200000) # same mean depth, more and more uneven
        out["mean"][str(clump)] = dict(truth=float(np.exp(-t).mean()), mean_depth=float(np.exp(-t.mean())),
                                       sigma=float(t.std()))
        print("uneven", clump, out["mean"][str(clump)])
    json.dump(out, open(os.path.join(HERE, "data/encoding.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
