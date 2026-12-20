"""Bonnacon high poly (workflow A, solo Blender + script): forme come campo di distanza (SDF), dettaglio come spostamento.

Uso (fuori da Blender, Python 3.12):
  uv run -p 3.12 --with numpy --with scipy --with scikit-image --with trimesh --with fast-simplification \\
      python 06_sdf_highpoly.py <cartella_out> [voxel_m]

Scrive in <cartella_out>: corpo_high.ply (corpo + criniera + coda, una mesh chiusa, colori per vertice R = carbonizzato,
G = criniera, B = muso), corna_high.ply, zoccoli_high.ply, occhi_high.ply. Metri, Z in alto, fronte verso -Y.
Proporzioni misurate sul riferimento Higgsfield con la camera calibrata (calib.py, unproject.py). Inferiti: lato destro
(simmetrico), retro e ventre. Testa diritta (nel riferimento e girata verso la camera).
"""
import sys, os, math, time
import numpy as np
from scipy.ndimage import map_coordinates
from skimage.measure import marching_cubes
import trimesh, fast_simplification

OUT = sys.argv[1]; VOX = float(sys.argv[2]) if len(sys.argv) > 2 else 0.009
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(11)
T0 = time.time()
def log(*a): print(f"[{time.time() - T0:6.1f}s]", *a, flush=True)

# ------------------------------------------------------------------ primitive SDF (vettoriali)
def sd_ellipsoid(P, c, r, R=None):
    q = P - c
    if R is not None: q = q @ R          # R: matrice di rotazione (colonne = assi locali)
    r = np.asarray(r, float)
    k0 = np.linalg.norm(q / r, axis=-1); k1 = np.linalg.norm(q / (r * r), axis=-1)
    return k0 * (k0 - 1.0) / np.maximum(k1, 1e-9)

def sd_round_cone(P, a, b, r1, r2):
    a = np.asarray(a, float); b = np.asarray(b, float)
    ba = b - a; l2 = ba @ ba; rr = r1 - r2; a2 = l2 - rr * rr; il2 = 1.0 / l2
    pa = P - a; y = pa @ ba; z = y - l2
    xv = pa * l2 - y[..., None] * ba; x2 = np.einsum('...i,...i->...', xv, xv)
    y2 = y * y * l2; z2 = z * z * l2
    k = np.sign(rr) * rr * rr * x2
    d3 = (np.sqrt(np.maximum(x2 * a2 * il2, 0)) + y * rr) * il2 - r1
    d1 = np.sqrt(x2 + z2) * il2 - r2
    d2 = np.sqrt(x2 + y2) * il2 - r1
    return np.where(np.sign(z) * a2 * z2 > k, d1, np.where(np.sign(y) * a2 * y2 < k, d2, d3))

def sd_box(P, c, h):
    q = np.abs(P - np.asarray(c, float)) - np.asarray(h, float)
    return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0)

def sd_sphere(P, c, r): return np.linalg.norm(P - c, axis=-1) - r

def smin(a, b, k):
    h = np.maximum(k - np.abs(a - b), 0.0) / k
    return np.minimum(a, b) - h * h * k * 0.25

def smax(a, b, k): return -smin(-a, -b, k)

def rot(ax_deg=0, ay_deg=0, az_deg=0):
    ax, ay, az = np.radians([ax_deg, ay_deg, az_deg])
    Rx = np.array([[1, 0, 0], [0, np.cos(ax), -np.sin(ax)], [0, np.sin(ax), np.cos(ax)]])
    Ry = np.array([[np.cos(ay), 0, np.sin(ay)], [0, 1, 0], [-np.sin(ay), 0, np.cos(ay)]])
    Rz = np.array([[np.cos(az), -np.sin(az), 0], [np.sin(az), np.cos(az), 0], [0, 0, 1]])
    return Rz @ Ry @ Rx

class Shape:
    """Lista ordinata di primitive con operazione (unione morbida o sottrazione) e raggio di raccordo k."""
    def __init__(self): self.ops = []
    def ell(self, c, r, k=0.08, R=None, op='u'):
        c = np.asarray(c, float); ext = max(r) + k
        self.ops.append((op, k, c - ext, c + ext, lambda P, c=c, r=r, R=R: sd_ellipsoid(P, c, r, R)))
    def cone(self, a, b, r1, r2, k=0.08, op='u'):
        a = np.asarray(a, float); b = np.asarray(b, float); ext = max(r1, r2) + k
        self.ops.append((op, k, np.minimum(a, b) - ext, np.maximum(a, b) + ext, lambda P, a=a, b=b: sd_round_cone(P, a, b, r1, r2)))
    def sph(self, c, r, k=0.02, op='u'):
        c = np.asarray(c, float)
        self.ops.append((op, k, c - r - k, c + r + k, lambda P, c=c: sd_sphere(P, c, r)))
    def custom(self, lo, hi, f, k, op='u'):
        self.ops.append((op, k, np.asarray(lo, float), np.asarray(hi, float), f))
    def chain(self, pts, radii, k=0.05):
        for i in range(len(pts) - 1):
            self.cone(pts[i], pts[i + 1], radii[i], radii[i + 1], k)
    def mirror_x(self):
        """Duplica le primitive con x > 0 sul lato sinistro (le funzioni lavorano su P specchiato)."""
        new = []
        for op, k, lo, hi, f in self.ops:
            if lo[0] > 0.0:
                nlo = np.array([-hi[0], lo[1], lo[2]]); nhi = np.array([-lo[0], hi[1], hi[2]])
                new.append((op, k, nlo, nhi, (lambda P, f=f: f(P * np.array([-1.0, 1.0, 1.0])))))
        self.ops += new
    def eval_points(self, P, big=1.0):
        d = np.full(P.shape[:-1], big)
        for op, k, lo, hi, f in self.ops:
            v = f(P)
            d = smin(d, v, k) if op == 'u' else smax(d, -v, k)
        return d

class Grid:
    def __init__(self, lo, hi, vox):
        self.lo = np.asarray(lo, float); self.vox = vox
        self.n = np.ceil((np.asarray(hi, float) - self.lo) / vox).astype(int) + 1
        self.ax = [self.lo[i] + np.arange(self.n[i]) * vox for i in range(3)]
        log("griglia", self.n, f"{np.prod(self.n) / 1e6:.1f} M voxel")
    def field(self, shape, big=0.5):
        D = np.full(tuple(self.n), big, np.float32)
        for op, k, lo, hi, f in shape.ops:
            i0 = np.clip(np.floor((lo - self.lo) / self.vox).astype(int), 0, self.n)
            i1 = np.clip(np.ceil((hi - self.lo) / self.vox).astype(int) + 1, 0, self.n)
            if np.any(i1 <= i0): continue
            sl = tuple(slice(i0[i], i1[i]) for i in range(3))
            X, Y, Z = np.meshgrid(self.ax[0][sl[0]], self.ax[1][sl[1]], self.ax[2][sl[2]], indexing='ij')
            P = np.stack([X, Y, Z], -1)
            v = f(P).astype(np.float32)
            D[sl] = smin(D[sl], v, k) if op == 'u' else smax(D[sl], -v, k)
        return D
    def sample(self, D, V):
        idx = ((V - self.lo) / self.vox).T
        return map_coordinates(D, idx, order=1, mode='nearest')
    def mesh(self, D):
        v, f, _, _ = marching_cubes(D, 0.0, spacing=(self.vox,) * 3)
        return trimesh.Trimesh(v + self.lo, f[:, ::-1], process=True)

def sd_ribbon(P, a, b, r1, r2, nrm, flat):
    """Segmento di ciocca: cono arrotondato schiacciato lungo nrm (spessore = raggio * flat)."""
    a = np.asarray(a, float); b = np.asarray(b, float); t = b - a; L = np.linalg.norm(t); t = t / max(L, 1e-9)
    n = np.asarray(nrm, float); n = n - (n @ t) * t; n = n / max(np.linalg.norm(n), 1e-9); w = np.cross(t, n)
    q = P - a
    Q = np.stack([q @ w, (q @ n) / flat, q @ t], -1)
    return sd_round_cone(Q, (0, 0, 0), (0, 0, L), r1, r2) * flat

def add_ribbon(shape, a, b, r1, r2, nrm, flat, k):
    a = np.asarray(a, float); b = np.asarray(b, float); ext = max(r1, r2) + k
    shape.ops.append(('u', k, np.minimum(a, b) - ext, np.maximum(a, b) + ext,
                      lambda P, a=a, b=b, nrm=np.asarray(nrm, float): sd_ribbon(P, a, b, r1, r2, nrm, flat)))

# ------------------------------------------------------------------ corpo (misure prese sul riferimento con la camera calibrata)
# Punti chiave ricavati dal riferimento (scripts/unproject.py): naso y -1,32 z 0,90; nuca y -1,18 z 1,49; cresta della criniera
# z 1,83 a y -0,64; dorso z 1,59 a y 0,0 e 1,49 a y 0,48; groppa z 1,36 a y 0,95; attacco coda y 1,11 z 1,20; ventre z 0,51;
# petto basso z 0,55 a y -0,77; zampe anteriori a y -0,60, posteriori a y 0,62, larghezza tra gli zoccoli 0,48 m.
body = Shape()
body.ell((0, -0.55, 1.10), (0.43, 0.42, 0.55), k=0.12)               # avantreno (petto e spalle)
body.ell((0, -0.15, 1.06), (0.47, 0.60, 0.52), k=0.12)               # costato
body.ell((0, -0.46, 1.42), (0.28, 0.42, 0.30), k=0.16)               # gobba al garrese
body.ell((0, 0.60, 1.07), (0.39, 0.43, 0.41), k=0.12)                # bacino e groppa
body.ell((0, 0.84, 1.14), (0.27, 0.24, 0.21), k=0.10)                # punta della groppa
body.ell((0, 0.05, 0.84), (0.43, 0.55, 0.32), k=0.12)                # ventre
body.ell((0, -0.76, 0.74), (0.26, 0.20, 0.20), k=0.10)               # sterno
body.ell((0.27, 0.40, 1.31), (0.06, 0.08, 0.05), k=0.10)               # anca (tuberosita' coxale)
# muscolatura (lato destro, poi specchiata)
body.ell((0.33, -0.62, 1.24), (0.16, 0.30, 0.40), k=0.10, R=rot(ax_deg=-15))   # scapola
body.ell((0.30, -0.50, 1.50), (0.10, 0.22, 0.12), k=0.10)                      # trapezio sulla gobba
body.ell((0.32, -0.68, 0.84), (0.17, 0.24, 0.24), k=0.09)                      # tricipite
body.ell((0.35, -0.78, 1.02), (0.10, 0.12, 0.16), k=0.08)                      # punta della spalla
body.ell((0.37, -0.52, 0.92), (0.08, 0.10, 0.12), k=0.06)                      # gomito
body.ell((0.30, 0.60, 0.92), (0.19, 0.34, 0.38), k=0.10, R=rot(ax_deg=10))     # coscia
body.ell((0.22, 0.90, 1.04), (0.17, 0.17, 0.28), k=0.10)                       # natica
body.ell((0.40, 0.30, 1.10), (0.06, 0.26, 0.18), k=0.10)                       # fianco
# zampe anteriori: gomito, avambraccio, carpo, stinco, nodello, pastorale
body.chain([(0.27, -0.60, 0.86), (0.26, -0.59, 0.55), (0.25, -0.59, 0.34), (0.245, -0.60, 0.22), (0.245, -0.61, 0.13), (0.245, -0.63, 0.09)],
           [0.15, 0.10, 0.08, 0.066, 0.07, 0.062], k=0.02)
body.ell((0.25, -0.585, 0.34), (0.082, 0.075, 0.07), k=0.03)                    # carpo
body.ell((0.29, -0.64, 0.60), (0.06, 0.09, 0.14), k=0.05)                       # estensore dell'avambraccio
# zampe posteriori: grassella, gamba, garretto, stinco, nodello
body.chain([(0.28, 0.60, 0.80), (0.26, 0.72, 0.56), (0.25, 0.79, 0.37), (0.245, 0.71, 0.21), (0.245, 0.68, 0.13), (0.245, 0.66, 0.09)],
           [0.16, 0.11, 0.075, 0.064, 0.07, 0.062], k=0.02)
body.ell((0.25, 0.795, 0.37), (0.06, 0.07, 0.065), k=0.02)                      # garretto
body.ell((0.25, 0.85, 0.39), (0.04, 0.05, 0.05), k=0.03)                        # punta del garretto
# collo e giogaia
body.cone((0, -0.80, 1.25), (0, -1.12, 1.30), 0.36, 0.25, k=0.12)
body.ell((0, -1.00, 0.92), (0.13, 0.20, 0.22), k=0.12)
# testa: cranio, fronte, canna nasale, musello, mascella, guance (la testa scende quasi in verticale, come nel riferimento)
# profilo da bisonte: fronte larga e piatta che scende quasi diritta fino al naso, mascella sotto, gola che torna al collo
body.ell((0, -1.17, 1.38), (0.18, 0.17, 0.17), k=0.10)                          # cranio e nuca
body.cone((0, -1.27, 1.30), (0, -1.43, 0.97), 0.165, 0.118, k=0.08)             # fronte e canna nasale (un solo cono: profilo diritto)
body.ell((0, -1.30, 1.25), (0.185, 0.07, 0.15), k=0.07, R=rot(ax_deg=-28))      # piano frontale largo
body.ell((0, -1.455, 0.915), (0.13, 0.085, 0.095), k=0.05)                      # musello largo
body.cone((0, -1.16, 0.99), (0, -1.40, 0.86), 0.11, 0.085, k=0.08)              # mascella
body.ell((0.115, -1.24, 1.06), (0.065, 0.10, 0.11), k=0.06, R=rot(ax_deg=-30))  # guancia
body.ell((0.09, -1.15, 0.99), (0.05, 0.08, 0.075), k=0.05)                      # massetere
body.ell((0.15, -1.18, 1.47), (0.07, 0.07, 0.06), k=0.06)                       # base del corno
# orecchie: guscio appiattito con la conca scavata, rivolte di lato e in basso
EAR_R = rot(ax_deg=0, ay_deg=-28, az_deg=18)
body.ell((0.25, -1.17, 1.31), (0.11, 0.032, 0.055), k=0.03, R=EAR_R)
body.ell((0.27, -1.182, 1.307), (0.088, 0.018, 0.037), k=0.012, R=EAR_R, op='s')
# coda: sottile e lunga fino al garretto
body.chain([(0, 1.00, 1.22), (0, 1.12, 1.15), (0, 1.19, 0.95), (0, 1.22, 0.72), (0, 1.23, 0.58)], [0.055, 0.04, 0.03, 0.026, 0.024], k=0.04)
body.mirror_x()

# occhi, narici e bocca vanno sulla superficie: li proietto sul corpo prima di scavare
def grad(shape, p, h=0.004):
    e = np.eye(3) * h
    P = np.stack([p + e[i] for i in range(3)] + [p - e[i] for i in range(3)])
    d = shape.eval_points(P)
    g = np.array([d[i] - d[i + 3] for i in range(3)]); return g / (np.linalg.norm(g) + 1e-9)

def project(shape, p, off=0.0, it=6):
    for _ in range(it):
        d = shape.eval_points(p[None])[0]; g = grad(shape, p)
        p = p - (d - off) * g
    return p, grad(shape, p)

EYE, EN = project(body, np.array([0.15, -1.34, 1.20]), -0.012)
NOS, NN = project(body, np.array([0.05, -1.55, 0.94]), 0.0)
extra = Shape()
for sx in (1, -1):
    m = np.array([sx, 1, 1])
    extra.sph(EYE * m, 0.044, k=0.012, op='s')                                                       # orbita
    extra.ell(EYE * m + (sx * -0.004, -0.010, 0.034), (0.045, 0.040, 0.018), k=0.012, R=rot(ax_deg=-20, az_deg=sx * 30))  # palpebra sup. (sguardo torvo)
    extra.ell(EYE * m + (sx * -0.002, -0.006, -0.030), (0.038, 0.036, 0.014), k=0.012, R=rot(ax_deg=10, az_deg=sx * 30))  # palpebra inf.
    extra.ell(EYE * m + (sx * -0.01, -0.005, 0.060), (0.06, 0.045, 0.030), k=0.03, R=rot(az_deg=sx * 25))               # arcata sopracciliare
    extra.ell(NOS * m, (0.026, 0.03, 0.034), k=0.012, R=rot(az_deg=sx * -25), op='s')                                   # narice
    extra.ell(NOS * m + (sx * 0.018, 0.012, 0.010), (0.022, 0.02, 0.03), k=0.012, R=rot(az_deg=sx * -25))              # ala della narice
extra.ell((0, -1.47, 0.835), (0.11, 0.08, 0.009), k=0.008, op='s')                                   # rima della bocca
extra.ell((0, -1.545, 0.88), (0.011, 0.02, 0.045), k=0.008, op='s')                                  # solco del labbro
body.ops += extra.ops

# ------------------------------------------------------------------ criniera: ciocche a nastro, stratificate, che seguono il corpo
mane = Shape()
locks = []
def lock(root_guess, length, width, back, sway, layer, segs=8, flat=0.38, k=0.007, down_bias=1.0, rise=0.06):
    """Ciocca a nastro: sale e va indietro dal crinale (volume), poi ricade seguendo il corpo con un'onda a S e punta affilata."""
    root, n = project(body, np.asarray(root_guess, float))
    sx = np.sign(root[0]) if abs(root[0]) > 0.02 else rng.choice([-1, 1])
    lift0 = 0.010 + 0.016 * layer
    pts = [root - n * 0.02, root + n * (lift0 + 0.015) + np.array([0, 0.02, 0.01])]
    pts.append(pts[-1] + n * rise * (1 + 0.6 * layer) + np.array([sx * 0.04, 0.05 + back * 0.15, 0.0]))     # gonfiore sul crinale
    phase = rng.uniform(0, 2 * np.pi)
    for i in range(segs - 2):
        u = (i + 1) / (segs - 2)
        step = np.array([sx * 0.035 * down_bias + sway * 0.06 * np.sin(phase + 4.0 * u), back / (segs - 2), -down_bias * length / (segs - 2)])
        q = pts[-1] + step
        lift = lift0 * (1 - 0.6 * u) + 0.006
        d = body.eval_points(q[None])[0]
        if d < lift: q, _ = project(body, q, lift, it=3)
        pts.append(q)
    m = len(pts)
    w = [width * 0.7, width * 0.95, width] + [width * (1.0 - 0.9 * ((i + 1) / (m - 3)) ** 1.6) for i in range(m - 3)]
    w[-1] = 0.005
    for i in range(m - 1):
        nrm = grad(body, (pts[i] + pts[i + 1]) / 2)
        add_ribbon(mane, pts[i], pts[i + 1], w[i], w[i + 1], nrm, flat, k)
    locks.append(pts)

# crinale: dalla fronte alla gobba (y, z della pelle sotto la criniera)
crest = np.array([(-1.08, 1.58), (-0.95, 1.66), (-0.80, 1.72), (-0.64, 1.75), (-0.48, 1.75), (-0.32, 1.71), (-0.16, 1.65)])
def crest_at(u):
    f = u * (len(crest) - 1); i = min(int(f), len(crest) - 2); t = f - i
    return crest[i] * (1 - t) + crest[i + 1] * t
HORN_ZONE = lambda p: np.linalg.norm(p - np.array([np.sign(p[0]) * 0.30, -1.15, 1.47])) < 0.17
for layer in range(3):                                   # 0 = strato a contatto, 2 = strato esterno
    n_locks = (85, 70, 55)[layer]
    for _ in range(n_locks):
        u = rng.random() ** 1.3
        y, z = crest_at(u)
        a = np.radians(rng.uniform(-100, 100) * (1.0 - 0.15 * layer))
        g = np.array([0.50 * np.sin(a), y, z - 0.40 + 0.40 * np.cos(a)])
        if HORN_ZONE(g): continue
        front = 1.0 - u                                  # davanti le ciocche sono piu' lunghe e cadono sul petto
        L = rng.uniform(0.55, 0.95) * (0.40 + 0.80 * front) * (1.0 + 0.10 * layer)
        lock(g, L, rng.uniform(0.065, 0.10), back=0.04 + 0.30 * u, sway=rng.uniform(0.3, 1.0), layer=layer,
             down_bias=1.0 - 0.30 * u)
# ciuffo sulla fronte: scende tra le corna fino agli occhi, aperto al centro
for _ in range(34):
    x = rng.uniform(-0.17, 0.17)
    root, n = project(body, np.array([x, -1.12, 1.62]))
    sx = np.sign(x)
    pts = [root - n * 0.02, root + n * 0.05 + np.array([0, -0.05, 0.02])]
    for j in range(4):
        q = pts[-1] + np.array([sx * 0.025 * (j + 1) * 0.6, -0.03, -0.09])
        q, _ = project(body, q, 0.022 + 0.008 * (3 - j), 3); pts.append(q)
    w = [0.045, 0.05, 0.045, 0.035, 0.022, 0.007]
    for i in range(len(pts) - 1):
        add_ribbon(mane, pts[i], pts[i + 1], w[i], w[i + 1], grad(body, (pts[i] + pts[i + 1]) / 2), 0.35, 0.01)
# barba sotto la gola e sul petto
for _ in range(50):
    x = rng.uniform(-0.2, 0.2); y = rng.uniform(-1.12, -0.75)
    lock((x, y, 0.70), rng.uniform(0.25, 0.45), rng.uniform(0.04, 0.06), back=0.03, sway=0.4, layer=rng.integers(0, 2), segs=4)
# fiocco della coda
tip = np.array([0, 1.23, 0.60])
for i in range(16):
    a = 2 * np.pi * i / 16; o = np.array([0.035 * np.cos(a), 0.035 * np.sin(a), 0])
    pts = [tip + o + (0, -0.01, 0.10), tip + o * 1.5 + (0, 0.02, -0.08), tip + o * 1.9 + (0, 0.04, -0.22), tip + o * 1.4 + (0, 0.05, -0.34)]
    for j in range(3):
        nn = o / np.linalg.norm(o)
        add_ribbon(body, pts[j], pts[j + 1], (0.025, 0.025, 0.018)[j], (0.025, 0.018, 0.005)[j], nn, 0.4, 0.008)   # fiocco scuro come nel riferimento
log("ciocche criniera", len(locks) + 34 + 16, "primitive totali", len(body.ops) + len(mane.ops))

# ------------------------------------------------------------------ corna a spirale con anelli (come nel riferimento: si avvolgono in avanti)
horn = Shape()
def horn_path(sx, n=90):
    nrm = np.array([sx * 0.756, -0.655, 0.0]); u = np.array([sx * 0.655, 0.756, 0.0]); v = np.array([0, 0, 1.0])
    C = np.array([sx * 0.47, -1.25, 1.50])
    th = np.radians(np.linspace(-150, 300, n)); t = np.linspace(0, 1, n)
    r = 0.19 * (1 - 0.74 * t)
    P = C + r[:, None] * (np.cos(th)[:, None] * u + np.sin(th)[:, None] * v) + ((-0.08 + 0.10 * t)[:, None]) * nrm
    base = np.array([sx * 0.14, -1.20, 1.47])
    return np.concatenate([base[None], P])
for sx in (1, -1):
    P = horn_path(sx); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    base_r = 0.066 * (1 - 0.82 * s / s[-1]) + 0.010
    ring = 1 + 0.06 * np.maximum(0, np.sin(2 * np.pi * s / 0.04)) * (1 - 0.9 * s / s[-1])
    horn.chain(list(P), list(base_r * ring), k=0.008)

# ------------------------------------------------------------------ zoccoli fessi
hoof = Shape()
for (x, y) in ((0.245, -0.635), (0.245, 0.655), (-0.245, -0.635), (-0.245, 0.655)):
    for side in (-1, 1):
        cx = x + side * 0.04
        hoof.custom((cx - 0.08, y - 0.12, -0.02), (cx + 0.08, y + 0.10, 0.14),
                    lambda P, cx=cx, y=y: np.maximum(np.maximum(sd_ellipsoid(P, (cx, y - 0.015, 0.05), (0.05, 0.088, 0.085), rot(ax_deg=-14)), 0.0015 - P[..., 2]),
                                                         (P[..., 1] - y) * 0.5 + (P[..., 2] - 0.11) * 0.866), 0.008)   # unghione tagliato in alto dietro
    hoof.custom((x - 0.03, y - 0.16, -0.03), (x + 0.03, y + 0.06, 0.12),
                lambda P, x=x, y=y: sd_box(P, (x, y - 0.06, 0.03), (0.0045, 0.08, 0.06)), 0.004, op='s')   # fessura tra gli unghioni
    hoof.sph((x, y + 0.085, 0.12), 0.018, k=0.008)                                 # sperone

# ------------------------------------------------------------------ campi, marching cubes
G = Grid((-0.78, -1.52, -0.02), (0.78, 1.52, 1.98), VOX)
Db = G.field(body); log("campo corpo")
Dm = G.field(mane) if not os.environ.get("NOMANE") else np.full(tuple(G.n), 0.5, np.float32); log("campo criniera")
D = smin(Db, Dm, 0.025).astype(np.float32)
m = G.mesh(D); log("mesh corpo", len(m.faces), "tri")
m = max(m.split(only_watertight=False), key=lambda x: len(x.faces))     # tiene il pezzo principale
trimesh.smoothing.filter_taubin(m, lamb=0.5, nu=-0.53, iterations=6)

def noise3(P, seed=0):
    """Value noise 3D con interpolazione smoothstep."""
    Pi = np.floor(P).astype(np.int64); f = P - Pi; u = f * f * (3 - 2 * f)
    def h(ix, iy, iz):
        n = (ix * 73856093) ^ (iy * 19349663) ^ (iz * 83492791) ^ (seed * 2654435761)
        n = (n ^ (n >> 13)) * 1274126177
        return ((n ^ (n >> 16)) & 0xFFFFFF) / float(0xFFFFFF)
    r = 0.0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (u[:, 0] if dx else 1 - u[:, 0]) * (u[:, 1] if dy else 1 - u[:, 1]) * (u[:, 2] if dz else 1 - u[:, 2])
                r = r + w * h(Pi[:, 0] + dx, Pi[:, 1] + dy, Pi[:, 2] + dz)
    return r * 2 - 1

def fbm(P, oct=4, seed=0):
    a, s, r = 0.5, 1.0, 0.0
    for o in range(oct):
        r = r + a * noise3(P * s, seed + o); a *= 0.5; s *= 2.0
    return r

def voronoi_edge(P, seed=5):
    """Distanza F2-F1 della cella di Voronoi: piccola lungo i bordi (crepe)."""
    Pi = np.floor(P).astype(np.int64); F1 = np.full(len(P), 9.0); F2 = np.full(len(P), 9.0)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                c = Pi + np.array([dx, dy, dz])
                fp = c + np.stack([(noise3(c + 0.5, seed + j) + 1) * 0.5 for j in range(3)], -1) * 0 + \
                     np.stack([((c[:, 0] * 92837111 ^ c[:, 1] * 689287499 ^ c[:, 2] * 283923481 ^ (j * 97)) & 0xFFFF) / 65535.0 for j in range(3)], -1)
                d = np.linalg.norm(P - fp, axis=1)
                F2 = np.where(d < F1, F1, np.minimum(F2, d)); F1 = np.minimum(F1, d)
    return F2 - F1

def smooth01(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)

V = m.vertices.copy(); N = m.vertex_normals.copy()
db = G.sample(Db, V); dm = G.sample(Dm, V)
is_mane = smooth01(0.004, -0.004, dm - db)                    # 1 dove vince la criniera
# carbonizzato: solo il posteriore, dal bordo obliquo natica-grassella in giu' (come nel riferimento), coda esclusa
front = (V[:, 1] - 0.62) + 0.9 * (0.80 - V[:, 2]) + 0.10 * fbm(V * 3.0, 3, 7)
char = smooth01(-0.02, 0.06, front)
char *= 1 - smooth01(1.10, 1.16, V[:, 1]) * smooth01(0.11, 0.07, np.abs(V[:, 0]))
char *= (1 - is_mane)
muzzle = smooth01(-1.40, -1.47, V[:, 1]) * smooth01(1.04, 0.98, V[:, 2]) * (1 - is_mane)
# dettaglio terziario (come pennelli di scultura): ciuffi di pelo sul corpo, fili nella criniera, crepe sul carbonizzato
fur = fbm(V * np.array([14.0, 14.0, 5.0]), 3, 1) * 0.006
strands = fbm(V * np.array([70.0, 70.0, 5.0]), 2, 3) * 0.004 + fbm(V * np.array([22, 22, 3.0]), 2, 4) * 0.004
cracks = voronoi_edge(V * 7.0)
crack_d = -0.012 * smooth01(0.10, 0.0, cracks) + 0.004 * fbm(V * 9.0, 2, 9)        # solchi tra placche in rilievo
disp = (1 - is_mane) * (fur * (1 - char) + crack_d * char) + is_mane * strands
m.vertices = V + N * disp[:, None]
trimesh.smoothing.filter_taubin(m, lamb=0.3, nu=-0.31, iterations=1)
log("dettaglio applicato")

def save(mesh, name, colors=None, target=None):
    if target and len(mesh.faces) > target:
        v, f = fast_simplification.simplify(mesh.vertices, mesh.faces, target_reduction=1 - target / len(mesh.faces))
        new = trimesh.Trimesh(v, f, process=True)
        if colors is not None:
            from scipy.spatial import cKDTree
            _, idx = cKDTree(mesh.vertices).query(new.vertices); colors = colors[idx]
        mesh = new
    if colors is not None:
        mesh.visual.vertex_colors = colors if colors.shape[1] == 4 else np.concatenate([colors, np.full((len(colors), 1), 255, np.uint8)], 1)
    mesh.export(os.path.join(OUT, name)); log("scritto", name, len(mesh.faces), "tri")

groove = smooth01(0.05, 0.0, cracks) * char * smooth01(-0.1, 0.25, fbm(V * 4.0, 2, 13))   # solo alcune crepe ardono                     # A = fondo delle crepe (braci)
cols = (np.stack([char, is_mane, muzzle, 1 - groove], 1) * 255).astype(np.uint8)
save(m, "corpo_high.ply", cols, target=900_000)

for shp, name, tgt in ((horn, "corna_high.ply", 120_000), (hoof, "zoccoli_high.ply", 60_000)):
    Dx = G.field(shp); mx = G.mesh(Dx); trimesh.smoothing.filter_taubin(mx, lamb=0.5, nu=-0.53, iterations=4)
    save(mx, name, target=tgt)
eyes = trimesh.util.concatenate([trimesh.creation.icosphere(3, 0.037).apply_translation(EYE * s) for s in (np.array([1, 1, 1]), np.array([-1, 1, 1]))])
save(eyes, "occhi_high.ply")
log("fine")
