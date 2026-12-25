# PROTOTYPE - NOT FOR PRODUCTION
"""How far each formula of light_path (v1, v2) is from the Monte Carlo truth in data/.

Prints the tables of the README, writes data/riferimento.json (used by test_light_path.gd) and the
pictures in plots/.   Needs numpy, scipy, matplotlib.   Run run_truth.py and path_encoding.py first.
"""
import json, os
import numpy as np
from scipy.optimize import least_squares
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
load = lambda n: json.load(open(f"{HERE}/data/{n}.json"))
report = {}


def colour(albedo): # colour of an endless body from its single scattering albedo (van de Hulst)
    s = np.sqrt(1 - np.asarray(albedo, float))
    return (1 - s) * (1 - 0.139 * s) / (1 + 1.17 * s)


# --- The shader's formulas ----------------------------------------------------------------------

def layer(pile, fall):
    e = np.exp(-fall)
    return (1 - pile ** 2) * e / (1 - (pile * e) ** 2)


def sheet(paint, sx):
    r = np.clip(paint, 0.005, 0.95)
    return layer(r, 0.5 * (1 / r - r) * sx)


def sheet_seen(seen, sx):
    r = np.clip(seen, 0.005, 0.95)
    x = 0.5 * (1 / r - r) * sx
    a = np.maximum(0.5 * (1 / r + r - r * 2.2 / ((x * x + 2.2) * sx * sx)), 1.0005)
    b = np.sqrt(a * a - 1)
    return np.minimum(layer(a - b, b * sx), 1 - r)


def burley(albedo, mfp, depth):
    s = 1.85 - albedo + 7 * abs(albedo - 0.8) ** 3
    f = np.exp(-depth * s / (3 * mfp))
    return 0.25 * albedo * (f ** 3 + 3 * f)


def body(albedo, mfp, depth, half=1e6):
    a = np.clip(albedo, 0, 0.995)
    t, side = depth / mfp, 1.24 * mfp / half
    k = np.minimum((1 - a) * (1.25 - 0.5 * a), 1)
    dive = (1 - np.exp(-t)) * (0.25 + 0.18 * k) * np.minimum(6.5 * a, 1)
    return layer(a * np.maximum(1 - 0.465 * side, 0), np.sqrt(k * k + side * side) * t) * (1 + dive)


def split_v1(x, s):
    return np.exp(-x * np.sqrt(1 - s)) - np.exp(-x)


def glow(x, y, s, p=(0.344, 1.5, 0.9, 0.57, 0.75)):
    k = np.sqrt(1 - p[2] * s)
    return p[0] * np.maximum(np.exp(-k * x) * (1 + p[1]) / (1 + p[1] * k) - np.exp(-x), 0) * (1 - p[4] * np.exp(-p[3] * y))


def wrap_v1(x, w):
    return np.maximum(x + w, 0) / (1 + w) ** 2


def wrap(x, w):
    return np.maximum(x + w, 0) / np.where(w < 1, (1 + w) ** 2, 4 * w)


def errors(tag, model, truth, weight=None):
    e = np.asarray(model) - truth
    w = np.ones_like(e) if weight is None else np.broadcast_to(weight, e.shape)
    big = np.broadcast_to(truth, e.shape) > 0.01
    r = dict(max=float(abs(e).max()), rms=float(np.sqrt((e ** 2 * w).sum() / w.sum())),
             ratio=[float(q) for q in np.quantile((np.asarray(model) / np.maximum(truth, 1e-9))[big], [0.05, 0.5, 0.95])])
    report[tag] = r
    print("%-46s max %.3f  rms %.4f  model/truth 5%% %.2f  50%% %.2f  95%% %.2f" % (tag, r["max"], r["rms"], *r["ratio"]))


BLUE, RED, INK, SOFT = "#2a6fb0", "#c8553d", "#222222", "#8a8a8a"


def axes(n, title, w=4.2):
    fig, ax = plt.subplots(1, n, figsize=(w * n, 3.3), squeeze=False)
    fig.suptitle(title, fontsize=11)
    for a in ax[0]:
        a.spines[["top", "right"]].set_visible(False)
        a.grid(alpha=0.2)
    return fig, ax[0]


def save(fig, name):
    fig.tight_layout()
    fig.savefig(f"{HERE}/plots/{name}.png", dpi=90)
    plt.close(fig)


def slabs():
    d = load("slab")
    out = {}
    for kind in ("normal_g0", "diffuse_g0", "diffuse_g86"):
        t = np.array(d[kind]["tau"])[:, None]
        T, alb = np.array(d[kind]["T"]), np.array(d[kind]["albedo"])
        if kind == "diffuse_g86": # similarity: forward scattering counts for 1 - g of itself
            t = t * (1 - 0.86 * alb) / 0.14
            alb = alb * 0.14 / (1 - 0.86 * alb)
        A = colour(alb)
        errors(f"slab {kind}: Burley (v1)", burley(A, 1.0, t), T)
        errors(f"slab {kind}: body (v2)", body(A, 1.0, t), T)
        if kind == "diffuse_g0":
            errors("slab diffuse_g0: KM sheet, S = 3/4", sheet(A, 0.75 * t), T)
        if kind == "normal_g0":
            fig, ax = axes(3, "Lastra spessa: quanta luce esce dietro (sole di fronte)")
            for a, i in zip(ax, (3, 6, 9)):
                a.semilogy(t[:, 0], T[:, i], "o", color=INK, ms=4, label="Monte Carlo")
                q = np.linspace(0, 10, 200)
                a.semilogy(q, burley(A[i], 1.0, q), "--", color=RED, label="v1 (Burley)")
                a.semilogy(q, body(A[i], 1.0, q), color=BLUE, label="v2")
                a.set(xlim=(0, 10), ylim=(1e-4, 1.2), title=f"colore {A[i]:.2f}", xlabel="spessore (cammini liberi)")
            ax[0].legend(frameon=False)
            save(fig, "lastra")
            out["slab"] = dict(albedo=A.round(6).tolist(), depth=t[:, 0].tolist(), T=T.round(5).tolist())
    return out


def leaves():
    R = np.array([[.15, .22, .03], [.06, .11, .03], [.48, .31, .02]])
    T = np.array([[.20, .27, .01], [.05, .10, .001], [.41, .24, .001]])
    a = (1 + R * R - T * T) / (2 * R)
    b = np.sqrt(a * a - 1)
    sx = np.arcsinh(b * R / T) / b
    print("leaf sx per channel\n", sx.round(3))
    errors("KM round trip (paint = thick colour)", sheet(a - b, sx), T)
    errors("leaf, its own colour as paint (v1)", sheet(R, sx), T)
    errors("leaf, sheet_transmittance_seen (v2)", sheet_seen(R, sx), T)
    return dict(leaf=dict(R=R.tolist(), T=T.tolist(), sx=sx.round(5).tolist(), pile=(a - b).round(6).tolist()))


def spheres():
    d = load("sphere")
    x, R = np.array(d["cosine"]), d["radius"]
    A, M = colour(d["albedo"]), np.array(d["M"])
    pick = [0, 3, 6, 8]
    fig, ax = axes(3, "Sfera: la luce gira attorno (diviso il colore, punti = Monte Carlo)")
    v1, v2, tr = [], [], []
    for ir in range(2, 7):
        w = (2 + 0.8 * A) / R[ir]
        y = M[ir] / A
        level = y.mean(0) * 4 / 1.0 # energy of the ball itself, not the job of the wrap
        v1.append((wrap_v1(x[:, None], w) * level)[:, pick]); v2.append((wrap(x[:, None], w) * level)[:, pick]); tr.append(y[:, pick])
    for a, ir in zip(ax, (2, 4, 6)):
        a.plot(x, M[ir, :, 0], "o", ms=3, color=INK, label="Monte Carlo")
        a.plot(x, np.maximum(x, 0), ":", color=SOFT, label="Lambert")
        w = 2.8 / R[ir]
        a.plot(x, wrap_v1(x, w), "--", color=RED, label="v1, stesso avvolgimento")
        a.plot(x, wrap(x, w), color=BLUE, label="v2")
        a.set(title=f"raggio {R[ir]} cammini", xlabel="N.L")
    ax[0].legend(frameon=False, fontsize=8)
    save(fig, "sfera")
    errors("sphere, plain Lambert", np.repeat(np.maximum(x, 0)[None, :, None], 5, 0) * np.ones((1, 1, 4)) * np.array(tr).mean(1, keepdims=True) * 4, np.array(tr))
    errors("sphere, wrap = (2 + .8A) mfp/R (v1 norm)", v1, np.array(tr))
    errors("sphere, wrap = (2 + .8A) mfp/R (v2 norm)", v2, np.array(tr))
    # Dark side, where only what crossed the ball arrives.
    m = x < -0.6
    t = np.array([M[i][m] + np.array(d["beam"][i])[m][:, None] for i in (3, 4, 5, 6)])
    c = -x[m][:, None]
    for tag, f in (("v1", lambda r: burley(A, 1.0, 2 * r * c)), ("v2, no half width", lambda r: c * body(A, 1.0, 2 * r * c)),
                   ("v2", lambda r: c * body(A, 1.0, 2 * r * c, r))):
        errors(f"sphere, dark pole through the ball: {tag}", np.array([f(R[i]) for i in (3, 4, 5, 6)]), t)
    return dict(sphere=dict(cosine=x.tolist(), radius=R[2:], albedo=A[pick].round(6).tolist(),
                            shape=[(M[i][:, pick] / A[pick] / (M[i][:, pick] / A[pick]).mean(0) / 4).round(5).tolist() for i in range(2, 7)]))


def chord_poly(pts, p, l):
    ts = []
    for a, b in zip(pts, np.roll(pts, -1, 0)):
        e, r = b - a, a - p
        den = l[0] * e[1] - l[1] * e[0]
        if abs(den) < 1e-12: continue
        t, u = (r[0] * e[1] - r[1] * e[0]) / den, (r[0] * l[1] - r[1] * l[0]) / den
        if t > 1e-5 and 0 <= u < 1: ts.append(t)
    ts.sort()
    if len(ts) % 2 == 0: return -1.0
    return ts[0] + sum(ts[i + 1] - ts[i] for i in range(1, len(ts) - 1, 2))


def outlines():
    P = load("poly")
    fig, ax = axes(3, "Forme vere: luce che esce dal lato opposto")
    for a, (name, chan) in zip(ax, (("wedge_wax", 0), ("wedge_skin", 0), ("drift_snow", 0))):
        for key in (("wedge_ice_dm",) if name == "wedge_wax" else ()) + (name,):
            c = P[key]
            pts, l = np.array(c["points"]), np.array(c["light"], float)
            l /= np.hypot(*l)
            s, ab, t = np.array(c["s"]), np.array(c["a"]), np.array(c["table"])
            A, mfp = colour(s / (s + ab)), 1 / (s + ab)
            nxt = np.roll(pts, -1, 0) - pts
            nrm = np.stack([nxt[:, 1], -nxt[:, 0]], 1) / np.hypot(*nxt.T)[:, None]
            depth = np.array([chord_poly(pts, t[i, :2], l) for i in range(len(t))])
            facing = nrm @ l
            ok = (depth > 0) & (facing < -0.02) & (t[:, 9] < 1e-3) & (t[:, 0] > (-1e9 if "wedge" in key else 0)) & (t[:, 1] > 5)
            truth = t[ok, 3:6] + t[ok, 6:9]
            m1, m2 = burley(A, mfp, depth[ok][:, None]), abs(facing[ok])[:, None] * body(A, mfp, depth[ok][:, None])
            errors(f"{key}: Burley (v1)", m1, truth)
            errors(f"{key}: body (v2)", m2, truth)
        o = np.argsort(depth[ok])
        x = depth[ok][o] / mfp[chan]
        a.semilogy(x, truth[o, chan], "o", ms=4, color=INK, label="Monte Carlo")
        a.semilogy(x, np.maximum(m1[o, chan], 1e-6), "--", color=RED, label="v1")
        a.semilogy(x, m2[o, chan], color=BLUE, label="v2")
        a.set(ylim=(1e-4, 1.2), title={"wedge_wax": "cuneo di cera", "wedge_skin": "cuneo di pelle (rosso)", "drift_snow": "labbro di neve"}[name], xlabel="spessore verso il sole (cammini)")
    ax[0].legend(frameon=False)
    save(fig, "cuneo-neve")


LEAF_S = np.array([.15, .22, .03, .06, .11, .03, .48, .31, .02]) + np.array([.20, .27, .01, .05, .10, .00, .41, .24, .00])


def crowns():
    C = load("crown")
    cells = {n: np.array(c["cells"]) for n, c in C.items()}
    mean = lambda c: 0.5 * (c[:, 5:14] + c[:, 14:23])
    weight = lambda c: np.minimum(c[:, :1], 1000) / 1000
    train = ["round_t3", "round_t6", "soft_t6", "wide_t6"]
    test = [n for n in C if n not in train]
    cat = lambda names: np.concatenate([cells[n] for n in names])

    def residual(p, c):
        t = mean(c)
        return (np.sqrt(weight(c) / (t + 0.02)) * (glow(c[:, 1:2], c[:, 2:3], LEAF_S, p) - t)).ravel()
    q = least_squares(residual, [0.3, 1.0, 0.9, 0.6, 0.7], args=(cat(train),)).x
    print("constants from", train, q.round(3), "(shader: .344 1.5 .9 .57 .75)")
    errors("crowns NOT used in that fit, its constants", glow(cat(test)[:, 1:2], cat(test)[:, 2:3], LEAF_S, q), mean(cat(test)), weight(cat(test)))
    c = cat(list(C))
    x, y, S, w = c[:, 1:2], c[:, 2:3], mean(c), weight(c)
    errors("crown beam exp(-tau)", np.exp(-x), 2 * c[:, 4:5], w)
    errors("crown glow: v1 path_split", split_v1(x, LEAF_S), S, w)
    errors("crown glow: nothing at all", 0 * S, S, w)
    errors("crown glow: v2 path_glow", glow(x, y, LEAF_S), S, w)
    errors("crown glow: v2, far side unknown", glow(x, 2.0, LEAF_S), S, w)
    net = 0.5 * (c[:, 5:14] - c[:, 14:23])
    errors("crown, sunny minus shaded side: zero (v1)", 0 * net, net, w)
    errors("crown, sunny minus shaded side: v2 net", glow(x, y, LEAF_S) * (0.25 - 0.46 * np.exp(-x)), net, w)
    fig, ax = axes(3, "Chioma di foglie vere (sfera, spessore 6): luce diffusa lungo il raggio del sole", 4.4)
    c = cells["round_t6"]
    for a, (i, name) in zip(ax, ((6, "foglia gialla, rosso"), (1, "foglia giovane, verde"), (4, "foglia matura, verde"))):
        m = abs(c[:, 1] + c[:, 2] - 5.2) < 0.8
        o = np.argsort(c[m, 1])
        u, v = c[m, 1][o], c[m, 2][o]
        a.plot(u, mean(c)[m, i][o], "o", ms=4, color=INK, label="Monte Carlo")
        a.plot(u, split_v1(u, LEAF_S[i]), "--", color=RED, label="v1")
        z = np.linspace(0, 5.2, 100)
        a.plot(z, glow(z, 5.2 - z, LEAF_S[i]), color=BLUE, label="v2")
        a.set(title=name, xlabel="profondita' dal lato al sole")
    ax[0].legend(frameon=False)
    save(fig, "chioma")
    big = c[:, 0] > 150
    out = []
    for n in C:
        k = cells[n][cells[n][:, 0] > 400]
        out += [[*r[1:3].round(4).tolist(), *r2.round(5).tolist()] for r, r2 in zip(k, mean(k))]
    return dict(crown=dict(element=LEAF_S.round(4).tolist(), rows=out, note="depth in, depth out, then glow for the nine colours"))


def encoding():
    e = load("encoding")
    names = list(e["shapes"])
    keys = ["L1 (v1)", "L1 pesata", "L1+quadrato (5)", "corda (v2)", "corda rifinita"]
    fig, ax = plt.subplots(figsize=(8.4, 3.3))
    for i, k in enumerate(keys):
        ax.bar(np.arange(len(names)) + (i - 2) * 0.16, [e["shapes"][n][k]["rms"] for n in names], 0.15, label=k,
               color=["#c8553d", "#e0957f", "#b9b9b9", "#8db4d8", "#2a6fb0"][i])
    ax.set_xticks(range(len(names)), names)
    ax.set(title="Quattro numeri per vertice: errore medio sulla luce che arriva", ylabel="rms di exp(-tau)")
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, fontsize=8, ncol=3)
    save(fig, "codifica")


if __name__ == "__main__":
    os.makedirs(f"{HERE}/plots", exist_ok=True)
    ref = {}
    for step in (slabs, leaves, spheres, outlines, crowns, encoding):
        ref.update(step() or {})
    json.dump(ref, open(f"{HERE}/data/riferimento.json", "w"), separators=(",", ":"))
    json.dump(report, open(f"{HERE}/data/errori.json", "w"), indent=1)
