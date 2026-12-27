# PROTOTYPE - NOT FOR PRODUCTION
"""Runs the Monte Carlo tracer over every case and keeps the results in data/ (small, committed).

python3 run_truth.py [slab|sphere|poly|crown ...]   needs: numpy, gcc
"""
import io, json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TMP = os.environ.get("RIF_TMP", "/tmp/rif")
MC = os.path.join(TMP, "mc")
DATA = os.path.join(HERE, "data")

# Optics, per millimetre: reduced scattering, absorption RGB, true g used in the tracer.
# Skin: Jensen 2001, skin 1. Snow: grain 0.2 mm, 300 kg/m3 (sigma_t = 3 rho / 2 rho_ice r, absorption
# of ice Warren-Brandt 2008 times 1.6 for the longer path in a grain). Ice: transport path 10 cm of
# bubbles, pure ice absorption. Wax: ASSUMED numbers (no measured table was at hand).
MATERIALS = {
    "skin": dict(s=(0.74, 0.88, 1.01), a=(0.032, 0.17, 0.48)),
    "snow": dict(s=(0.343, 0.343, 0.343), a=(6.3e-5, 2.7e-5, 0.5e-5)),
    "ice": dict(s=(0.01, 0.01, 0.01), a=(1.2e-4, 0.5e-4, 0.1e-4)),
    "wax": dict(s=(1.5, 1.5, 1.5), a=(0.003, 0.008, 0.045)),
}


def mc(*args):
    env = dict(os.environ, OMP_NUM_THREADS="1")
    return subprocess.run([MC, *map(str, args)], check=True, capture_output=True, env=env).stdout


def table(raw):
    text = raw.decode()
    return text.split("\n", 1)[0].split(","), np.loadtxt(io.StringIO(text), delimiter=",", skiprows=1)


def pool(jobs):
    with ThreadPoolExecutor(3) as ex:
        return list(ex.map(lambda j: mc(*j), jobs))


def slab():
    taus = [0.05, 0.1, 0.25, 0.5, 1, 1.5, 2, 3, 4, 5, 7, 10, 15, 25]
    out = {}
    for name, g, mu0, scale in (("diffuse_g0", 0, -1, 1), ("normal_g0", 0, 1.0, 1), ("grazing_g0", 0, 0.3, 1),
                                ("diffuse_g86", 0.86, -1, 1 / 0.14)):
        raws = pool([("slab", t * scale, g, mu0, int(2e6 if t < 8 else 4e5) // (4 if g else 1)) for t in taus])
        t = np.array([table(r)[1] for r in raws])
        out[name] = dict(tau=taus, albedo=t[0, :, 0].tolist(), R=t[:, :, 1].round(6).tolist(),
                         T=t[:, :, 2].round(6).tolist(), beam=t[:, 0, 3].round(6).tolist())
        if name != "diffuse_g86":
            out[name]["fluence"] = {str(taus[i]): t[i, :, 4:].round(4).tolist() for i in (4, 7, 9, 11)}
    # A slab this thick is, for any albedo below one, a body without a far side: its colour.
    alb, R = np.array(out["diffuse_g0"]["albedo"]), out["diffuse_g0"]["R"][-1]
    out["thick_colour"] = dict(albedo=alb.tolist(), A=R)
    json.dump(out, open(f"{DATA}/slab.json", "w"))


def sphere():
    radii = [0.5, 1, 2, 4, 8, 16, 32]
    raws = pool([("sphere", r, 0, int(3e6 if r < 10 else 8e5)) for r in radii])
    t = [table(r) for r in raws]
    alb = [float(h[1:]) for h in t[0][0][2:]]
    json.dump(dict(radius=radii, cosine=t[0][1][:, 0].tolist(), albedo=alb,
                   beam=[x[1][:, 1].round(6).tolist() for x in t],
                   M=[x[1][:, 2:].round(6).tolist() for x in t]), open(f"{DATA}/sphere.json", "w"))


def outline_wedge():
    # A 12 degree wedge, tip up, 60 mm tall: lit from +x, watched from -x.
    h, half = 60.0, 60.0 * np.tan(np.radians(6))
    k = 40
    right = [(half * (1 - i / k), h * i / k) for i in range(k)]
    left = [(-half * i / k, h * (1 - i / k)) for i in range(k)]
    return right + left


def outline_drift():
    # Wind-blown drift, millimetres: gentle windward slope, a lip that hangs over a hollow lee face.
    top = [(x, 60 + 340 * (1 - np.cos(np.pi * np.clip((x + 900) / 900, 0, 1))) / 2) for x in np.linspace(-900, 0, 40)]
    t = np.linspace(0, 1, 40)[1:]
    lip = [(130 * np.sin(np.pi * 0.5 * u), 400 - 22 * u) for u in t[:20] / t[19]]
    lee = [(130 - 165 * np.sin(np.pi * u) ** 0.8 * (1 - 0.35 * u) + 320 * u ** 3, 378 - 378 * u) for u in t]
    base = [(-900, 0)]
    pts = top + lip + lee[:-1] + [(450, 0)] + base
    return pts[::-1]


def poly():
    out = {}
    for name, pts, light, scale, n in (("wedge", outline_wedge(), (1, 0.15), 1.0, 600000),
                                    ("drift", outline_drift(), (-1, 0.45), 1.0, 250000)):
        path = f"{TMP}/{name}.txt"
        np.savetxt(path, pts)
        mats = ("skin", "wax", "ice_dm") if name == "wedge" else ("snow",)
        for m in mats:
            mat = MATERIALS["ice" if m == "ice_dm" else m]
            k = 100.0 if m == "ice_dm" else 1.0 # ice: the same wedge a hundred times larger
            # One run per channel when scattering differs, reduced scattering with g = 0.
            chans = range(3) if m == "skin" else (0,)
            raws = pool([("poly", path, *light, 0, n, mat["s"][c] * k, *[a * k for a in mat["a"]]) for c in chans])
            t = [table(r)[1] for r in raws]
            r = t[0].copy()
            for c in chans:
                if m == "skin":
                    r[:, 3 + c], r[:, 6 + c] = t[c][:, 3 + c], t[c][:, 6 + c]
            out[f"{name}_{m}"] = dict(points=np.round(pts, 4).tolist(), light=light, s=[x * k for x in mat["s"]],
                                      a=[x * k for x in mat["a"]], table=r.round(6).tolist())
    json.dump(out, open(f"{DATA}/poly.json", "w"))


# name: semi-axes, leaf radius, optical depth across, falloff exponent, leaves per tuft
CROWNS = {
    "round_t3": ((2, 2, 2), 0.05, 3, 4, 1), "round_t6": ((2, 2, 2), 0.05, 6, 4, 1),
    "round_t12": ((2, 2, 2), 0.05, 12, 4, 1), "soft_t6": ((2, 2, 2), 0.05, 6, 1, 1),
    "wide_t6": ((2.6, 2.6, 1.5), 0.05, 6, 3, 1), "tall_t6": ((1.4, 1.4, 2.6), 0.05, 6, 3, 1),
    "tufts_t6": ((2, 2, 2), 0.05, 6, 3, 40),
}


def crown():
    """Leaves are averaged in cells of (depth from the sun, depth to the far side, mean depth)."""
    path = f"{DATA}/crown.json"
    out = json.load(open(path)) if os.path.exists(path) else {}
    for name, (ax, lr, tau, fall, clump) in CROWNS.items():
        if name in out: # slow: delete data/crown.json to start over
            continue
        jobs = [("crown", *ax, lr, tau, fall, clump, seed, 1500000, el) for seed in range(1, 5) for el in (25, 60)]
        rows = []
        for raw in pool(jobs):
            nl = np.frombuffer(raw[:4], np.int32)[0]
            rows.append(np.frombuffer(raw[4:], np.float32).reshape(nl, -1))
        r = np.concatenate(rows).astype(float)
        np.save(f"{TMP}/crown_{name}.npy", r.astype(np.float32))
        edges = np.array([0, .15, .3, .5, .75, 1, 1.4, 1.9, 2.5, 3.3, 4.3, 5.5, 7, 9, 12, 20])
        ix, iy = np.digitize(r[:, 3], edges), np.digitize(r[:, 4], edges)
        cells = []
        for key in sorted(set(zip(ix, iy))):
            m = (ix == key[0]) & (iy == key[1])
            if m.sum() >= 40:
                cells.append([int(m.sum())] + r[m][:, 3:].mean(0).round(5).tolist())
        out[name] = dict(axes=ax, leaf=lr, across=tau, falloff=fall, tuft=clump, cells=cells)
        print(name, len(r), len(cells), flush=True)
        json.dump(out, open(path, "w"))


if __name__ == "__main__":
    os.makedirs(TMP, exist_ok=True)
    os.makedirs(DATA, exist_ok=True)
    subprocess.run(["gcc", "-O3", "-march=native", "-fopenmp", os.path.join(HERE, "mc_volume.c"), "-o", MC, "-lm"], check=True)
    for step in sys.argv[1:] or ["slab", "sphere", "poly", "crown"]:
        globals()[step]()
        print(step, "done", flush=True)
