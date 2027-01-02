"""Riporta sui capi nuovi la forma e i materiali del Wren di prima (quelli ricavati dalla tavola 3).

Il capo nuovo, con la sua maglia ordinata, i suoi pesi e le sue forme correttive, si adagia sul capo di prima: cosi' ogni suo punto sa
da quale punto di cuoio o di lana prendere colore, rilievo, ruvidita' e ombra. Le pieghe dipinte e quelle vere restano nello stesso posto.

python riporta.py <vestito.glb> <wren_intero.glb del 28/12> <texture di prima> <texture dei capi nuovi> <uscita>
Scrive <uscita>/vestito.glb e <uscita>/texture/."""
import os, shutil, sys
import numpy as np
import cv2
import scipy.sparse as sp
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import splu
from scipy.spatial import cKDTree
import trimesh
from numba import njit

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../corpo-nuovo"))
import glb

SUOLA = np.array([0, 0.010, 0])  # il vestito nuovo nasce 10 mm piu' in basso, per la suola
ls = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
un = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)
lin = lambda v: np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)
srgb = lambda v: np.where(v <= 0.0031308, v * 12.92, 1.055 * np.maximum(v, 1e-9) ** (1 / 2.4) - 0.055)
ARTI = [("DEF-upper_arm", "DEF-forearm"), ("DEF-forearm", "DEF-hand"), ("DEF-thigh", "DEF-shin"), ("DEF-shin", "DEF-foot")]


def salda(x):
    return np.unique((x * 1e5).round().astype(np.int64), axis=0, return_inverse=True)[1].ravel()


def gruppi(t, n):
    return connected_components(sp.coo_matrix((np.ones(len(t) * 2), (t[:, [0, 1]].ravel(), t[:, [1, 2]].ravel())), (n, n)))[1]


def normali(x, t, k=None):
    """normali pesate con l'area; `k` salda i punti doppi"""
    f = np.cross(x[t[:, 1]] - x[t[:, 0]], x[t[:, 2]] - x[t[:, 0]])
    j = t if k is None else k[t]
    n = np.zeros((j.max() + 1 if k is not None else len(x), 3))
    for a in range(3):
        np.add.at(n, j[:, a], f)
    return un(n if k is None else n[k])


def bordo(t):
    e = np.sort(np.r_[t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]], 1)
    u, q = np.unique(e, axis=0, return_counts=True)
    return u[q == 1]


class Ossa:
    """porta un punto dal riposo nuovo a quello di prima: il tronco resta dov'e', braccia e gambe seguono le loro ossa"""

    def __init__(s, nuovo, prima):
        T = []
        for f in (nuovo, prima):
            j, d = glb.apri(f)
            q = j["skins"][0]
            m = np.linalg.inv(glb.leggi(j, d, q["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float))
            T.append({j["nodes"][i]["name"]: m[k][:3, 3] for k, i in enumerate(q["joints"])})
        N, O = ({k: v + d for k, v in t.items()} for t, d in zip(T, (SUOLA, 0 * SUOLA)))
        s.M = {}
        for lato in (".L", ".R"):
            for a, b in ARTI:
                v, w = N[b + lato] - N[a + lato], O[b + lato] - O[a + lato]
                q, r = un(v), un(w)
                c = np.cross(q, r)
                K = np.array([[0, -c[2], c[1]], [c[2], 0, -c[0]], [-c[1], c[0], 0]])
                R = np.eye(3) + K + K @ K / (1 + q @ r)
                S = np.eye(3) + (np.linalg.norm(w) / np.linalg.norm(v) - 1) * np.outer(q, q)
                A = R @ S
                s.M[a + lato] = np.c_[A, O[a + lato] - A @ N[a + lato]]
            s.M["spalla" + lato] = (O["DEF-upper_arm" + lato], un(O["DEF-forearm" + lato] - O["DEF-upper_arm" + lato]))
            s.M["asse" + lato] = (O["DEF-forearm" + lato], un(O["DEF-hand" + lato] - O["DEF-forearm" + lato]))
            s.M["DEF-foot" + lato] = np.c_[np.eye(3), (O["DEF-foot" + lato] - N["DEF-foot" + lato]) * [1, 0, 1]]
        alias = {"DEF-toe": "DEF-foot", "DEF-elbow": "DEF-forearm", "DEF-knee": "DEF-shin", "DEF-deltoid": "DEF-upper_arm", "DEF-hand": "DEF-forearm"}
        s.di = lambda n: s.M.get(n, next((s.M.get(v + n[-2:]) for k, v in alias.items() if n.startswith(k)), None))

    def matrici(s, e, nomi):
        fermo = np.eye(3, 4)
        L = np.stack([fermo if s.di(n) is None else s.di(n) for n in nomi])
        return np.einsum("vk,vkij->vij", e["WEIGHTS_0"] / e["WEIGHTS_0"].sum(1)[:, None], L[e["JOINTS_0"].astype(int)])


def adagia(x, t, qx, qn, meta_b, giri=30, raggio=0.06):
    """x si posa sulla superficie (qx, qn) restando liscio rispetto a com'era; meta_b(punti d'orlo) dice dove vanno gli orli (nan: liberi)"""
    n = len(x)
    e = np.unique(np.sort(np.r_[t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]], 1), axis=0)
    A = sp.coo_matrix((np.ones(len(e) * 2), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (n, n)).tocsr()
    L = sp.identity(n) - sp.diags(1 / np.asarray(A.sum(1)).ravel()) @ A
    L2 = (L.T @ L).tocsc()
    eb = bordo(t)
    b = np.unique(eb)
    # lungo un orlo lo spostamento cambia piano: la linea del capo nuovo resta pulita anche dove quella di prima e' seghettata
    A = sp.coo_matrix((np.ones(len(eb) * 2), (np.r_[eb[:, 0], eb[:, 1]], np.r_[eb[:, 1], eb[:, 0]])), (n, n)).tocsr()
    E = sp.diags((np.asarray(A.sum(1)).ravel() > 0).astype(float)) - sp.diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A
    E2 = 400.0 * (E.T @ E).tocsc()
    T = cKDTree(qx)
    mb = meta_b(x[b]) if meta_b else np.full((len(b), 3), np.nan)
    lb = ~np.isnan(mb[:, 0])
    d = np.zeros_like(x)
    for g in range(giri):
        y = x + d
        N = normali(y, t)
        r, i = T.query(y, k=16, workers=-1)
        c = r + 0.03 * (1 - np.einsum("ij,ikj->ik", N, qn[i]))
        j = c.argmin(1)
        i = i[np.arange(n), j]
        ok = (r[np.arange(n), j] < raggio) & ((N * qn[i]).sum(1) > 0.35)
        h = ((qx[i] - y) * qn[i]).sum(1)
        w = ok / (1 + (h / 0.015) ** 2)
        a = 60 * (0.008 ** (g / (giri - 1)))
        wb = np.zeros(n)
        wb[b] = 3.0 * lb
        meta = np.zeros((n, 3))
        meta[b] = np.where(lb[:, None], mb, 0)
        # punto verso il piano lungo la sua normale, orli verso la linea d'orlo piu' vicina
        W = sp.diags(w + wb + 1e-4)
        rhs = w[:, None] * (d + qn[i] * h[:, None]) + wb[:, None] * (meta - x) + 1e-4 * d
        d = splu((a * L2 + E2 + W).tocsc()).solve(rhs)
    y = x + d
    print("   distanza finale mm, 50/90/99:", np.percentile(np.abs(((qx[T.query(y)[1]] - y) * qn[T.query(y)[1]]).sum(1)) * 1e3, [50, 90, 99]).round(1), "spostamento medio mm", (np.linalg.norm(d, axis=1).mean() * 1e3).round(1))
    return y


@njit(cache=True)
def stendi(uv, R, tri, bar):
    """per ogni pixel del foglio: triangolo e coordinate dentro il triangolo, con due pixel di margine"""
    for k in range(len(uv)):
        a, b, c = uv[k, 0] * R - 0.5, uv[k, 1] * R - 0.5, uv[k, 2] * R - 0.5
        d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(d) < 1e-12:
            continue
        x0, x1 = max(0, int(min(a[0], b[0], c[0])) - 1), min(R - 1, int(max(a[0], b[0], c[0])) + 2)
        y0, y1 = max(0, int(min(a[1], b[1], c[1])) - 1), min(R - 1, int(max(a[1], b[1], c[1])) + 2)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                w1 = ((x - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (y - a[1])) / d
                w2 = ((b[0] - a[0]) * (y - a[1]) - (x - a[0]) * (b[1] - a[1])) / d
                w0 = 1 - w1 - w2
                m = min(w0, w1, w2)
                if m > -0.02 or (m > -0.35 and tri[y, x] < 0):
                    tri[y, x] = k
                    bar[y, x, 0], bar[y, x, 1], bar[y, x, 2] = w0, w1, w2


def tangenti(x, t, uv, n):
    e1, e2 = x[t[:, 1]] - x[t[:, 0]], x[t[:, 2]] - x[t[:, 0]]
    s1, s2 = uv[t[:, 1]] - uv[t[:, 0]], uv[t[:, 2]] - uv[t[:, 0]]
    d = s1[:, 0] * s2[:, 1] - s2[:, 0] * s1[:, 1]
    u = (e1 * s2[:, 1:] - e2 * s1[:, 1:]) * np.sign(d)[:, None]
    T = np.zeros_like(x)
    for a in range(3):
        np.add.at(T, t[:, a], u)
    return un(T - n * (T * n).sum(1)[:, None])


class Vecchio:
    """un capo di prima con i suoi fogli"""

    def __init__(s, parti, tex):
        b = np.cumsum([0] + [len(e["POSITION"]) for e in parti])
        s.e = {k: np.concatenate([e[k] for e in parti]).astype(float) for k in ("POSITION", "NORMAL", "TEXCOORD_0", "TANGENT", "COLOR_0")}
        s.t = np.concatenate([e["i"] + o for e, o in zip(parti, b)])
        s.t0 = s.t
        s.tex = tex

    def verso(s, x, n):
        """solo le facce che guardano dalla stessa parte del capo nuovo: la fodera resta fuori"""
        s.t = s.t0
        c = s.e["POSITION"][s.t].mean(1)
        f = un(np.cross(s.e["POSITION"][s.t[:, 1]] - s.e["POSITION"][s.t[:, 0]], s.e["POSITION"][s.t[:, 2]] - s.e["POSITION"][s.t[:, 0]]))
        d, i = cKDTree(x).query(c, k=4)
        k = ((f[:, None] * n[i]).sum(2).mean(1) > 0.15) & (d[:, 0] < 0.07)
        g = gruppi(salda(s.e["POSITION"])[s.t[k]], len(s.e["POSITION"]))
        o = g[salda(s.e["POSITION"])[s.t[k][:, 0]]]
        s.t = s.t[k][np.isin(o, np.where(np.bincount(o) > 150)[0])]
        return s

    def leggi(s, p, n, tre=0.007):
        """colore lineare, normale nel mondo, ruvidita', luce nel punto del capo di prima che sta sotto p"""
        M = trimesh.Trimesh(s.e["POSITION"], s.t, process=False)
        R = trimesh.ray.ray_pyembree.RayMeshIntersector(M) if hasattr(trimesh.ray, "ray_pyembree") else M.ray
        k = R.intersects_first(p + n * tre, -n)
        ok = k >= 0
        h = np.full(len(p), np.inf)
        q = np.zeros_like(p)
        a, f = M.triangles[k[ok]][:, 0], M.face_normals[k[ok]]
        den = -(n[ok] * f).sum(1)
        l = ((a - p[ok] - n[ok] * tre) * f).sum(1) / np.where(np.abs(den) < 1e-6, 1e-6, den)
        h[ok] = l
        q[ok] = p[ok] + n[ok] * (tre - l)[:, None]
        ok &= (h < 2 * tre + 0.006) & (h >= 0)
        g = (n[ok] * M.face_normals[k[ok]]).sum(1)
        ok[ok] &= (np.abs(g) if s.due else g) > 0.2
        no = np.where(~ok)[0]
        if len(no):
            c, d, kk = trimesh.proximity.closest_point_naive(M, p[no]) if len(no) < 50 else s.vicino(M, p[no], n[no])
            q[no], k[no] = c, kk
        b = trimesh.triangles.points_to_barycentric(M.triangles[k], q).clip(0, 1)
        b /= b.sum(1)[:, None]
        mi = lambda v: (v[s.t[k]] * b[:, :, None]).sum(1)
        uv, N, T = mi(s.e["TEXCOORD_0"]), un(mi(s.e["NORMAL"])), mi(s.e["TANGENT"])
        w = np.sign(T[:, 3:])
        if s.due:
            N = N * np.sign((N * n).sum(1))[:, None]
        T = un(T[:, :3] - N * (T[:, :3] * N).sum(1)[:, None])

        def foto(i):
            h_, w_ = i.shape[:2]
            z = np.concatenate([cv2.remap(i, (u[:, :1] * w_ - 0.5).astype("f"), (u[:, 1:] * h_ - 0.5).astype("f"), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).reshape(len(u), -1) for u in np.array_split(uv, len(uv) // 30000 + 1)])
            return z.astype("f") / 255
        C = lin(foto(s.tex["colore"])[:, ::-1])
        m = foto(s.tex["normale"])[:, ::-1] * 2 - 1
        z = np.sqrt(np.maximum(1 - m[:, 0] ** 2 - m[:, 1] ** 2, 0.02))
        NO = un(T * m[:, :1] + np.cross(N, T) * w * m[:, 1:2] + N * z[:, None])
        v = mi(s.e["COLOR_0"])[:, 3] ** 2
        L = np.clip(foto(s.tex["luce"])[:, 0], v * 0.75, v * 1.3 + 0.02)
        return C, NO, foto(s.tex["orm"])[:, 1], L, (~ok).mean(), N

    def vicino(s, M, p, n):
        c = M.triangles_center
        d, i = cKDTree(c).query(p, k=12, workers=-1)
        o = np.full(len(p), 1e9)
        q, k = np.zeros_like(p), np.zeros(len(p), int)
        for a in range(12):
            z = trimesh.triangles.closest_point(M.triangles[i[:, a]], p)
            r = np.linalg.norm(z - p, axis=1) + 0.01 * (1 - (n * M.face_normals[i[:, a]]).sum(1))
            m = r < o
            o[m], q[m], k[m] = r[m], z[m], i[m, a]
        return q, o, k


def profilo(chiave, x, valore, dove, n, giro=None, liscio=1.5):
    """per ogni fascia di `chiave` il punto di x con `valore` piu' alto; restituisce la linea, liscia, in funzione della chiave"""
    from scipy.ndimage import gaussian_filter1d
    a, b = (-np.pi, np.pi) if giro else (chiave[dove].min(), chiave[dove].max())
    c = a + (np.arange(n) + 0.5) * (b - a) / n
    i = np.clip(((chiave - a) / (b - a) * n).astype(int), 0, n - 1)
    P = np.full((n, 3), np.nan)
    for k in range(n):
        m = np.where(dove & (i == k))[0]
        if len(m):
            P[k] = x[m[np.argsort(-valore[m])[:3]]].mean(0)
    ok = ~np.isnan(P[:, 0])
    P = np.stack([np.interp(c, c[ok], P[ok, j], period=2 * np.pi if giro else None) for j in range(3)], 1)
    P = gaussian_filter1d(P, liscio, axis=0, mode="wrap" if giro else "nearest")
    return lambda q: np.stack([np.interp(q, c, P[:, j], period=2 * np.pi if giro else None) for j in range(3)], 1)


def orli_giacca(qx):
    """orlo in basso, davanti e colletto della giacca di prima: linee pulite su cui vanno gli orli di quella nuova"""
    az = lambda p: np.arctan2(p[:, 0], p[:, 2] + 0.03)
    tronco = np.abs(qx[:, 0]) < 0.19
    sotto = profilo(az(qx), qx, -qx[:, 1], tronco & (qx[:, 1] < 1.16), 60, True)
    sopra = profilo(az(qx), qx, qx[:, 1], (np.hypot(qx[:, 0], qx[:, 2] + 0.03) < 0.115) & (qx[:, 1] > 1.47), 40, True)
    lati = {g: profilo(qx[:, 1], qx, -np.abs(qx[:, 0]), (qx[:, 0] * g > 0) & (qx[:, 2] > 0.0) & (np.abs(qx[:, 0]) < 0.15) & (qx[:, 1] < 1.53), 36) for g in (1, -1)}

    def f(p):
        o = np.full(p.shape, np.nan)
        busto = np.abs(p[:, 0]) < 0.19
        d = busto & (p[:, 2] > 0.0) & (p[:, 1] > 1.135) & (p[:, 1] < 1.52)
        b = busto & (p[:, 1] < 1.125)
        c = busto & (p[:, 1] > 1.545)
        o[b] = sotto(az(p[b]))
        o[c] = sopra(az(p[c]))
        h = (p[:, 1] - 1.12) / (1.53 - 1.12)  # stessa frazione di altezza
        for g in (1, -1):
            k = d & (p[:, 0] * g > 0)
            o[k] = lati[g](1.105 + h[k] * (1.515 - 1.105))
        return o
    return f


def polso(ossa, O):
    """il risvolto di lino: stessa posizione lungo il polso e attorno al polso, letto da fuori"""
    q = [e["POSITION"].astype(float) for e in O["w_giacca"]["parti"] if round(float(e["COLOR_0"][0, 0]) * 8) == 4][0]

    def f(p, n, r):
        p2, n2 = p.copy(), n.copy()
        for g, lato in ((1, ".L"), (-1, ".R")):
            a = ossa.M["asse" + lato]
            k, v = p[:, 0] * g > 0, q[:, 0] * g > 0
            if not k.any():
                continue
            s, t = (p[k] - a[0]) @ a[1], (q[v] - a[0]) @ a[1]
            l, h = np.percentile(t, [14, 84])
            s2 = l + (h - l) * np.clip((s - s.min()) / np.ptp(s), 0, 1)
            cn, cv = (p[k] - a[0] - s[:, None] * a[1]), (q[v] - a[0] - t[:, None] * a[1])
            mn, mv = 0.5 * (cn.min(0) + cn.max(0)), 0.5 * (cv.min(0) + cv.max(0))
            d = un(cn - mn)
            rv = np.percentile(np.linalg.norm(cv - mv, axis=1), 90)
            p2[k] = a[0] + s2[:, None] * a[1] + mv + d * rv
            n2[k] = d
        return p2, n2
    return f


def colletto(p):
    return (p[:, 1] > 1.38) & (np.abs(p[:, 0]) < 0.115) & (p[:, 2] > -0.06)


def spalla(ossa, quanto=0.010):
    """il corpo nuovo ha le spalle 19 mm piu' in fuori per lato: la manica, che sotto non ha piu' pelle, si accosta al busto dove c'e' posto"""
    def f(y, e, nomi):
        y = y.copy()
        br = np.array([n.startswith(("DEF-upper_arm", "DEF-deltoid", "DEF-forearm", "DEF-elbow")) for n in nomi])
        w = (br[e["JOINTS_0"].astype(int)] * e["WEIGHTS_0"]).sum(1)
        for g, lato in ((1, ".L"), (-1, ".R")):
            k = y[:, 0] * g > 0
            a, d = ossa.M["spalla" + lato]
            fuori = np.array([g, 0, 0.0]) - d * (g * d[0])
            t = (y[k] - a) @ d
            y[k] -= un(fuori) * (quanto * ls(w[k] / 0.7) * (1 - ls((t - 0.10) / 0.14)))[:, None]
        return y
    return f


def piede_su(nuovi, prima):
    """il piede nuovo e' piu' lungo e piu' basso di quello di prima: per leggere il cuoio si porta prima alla sua misura"""
    def scatola(x, a, b):
        m = (x[:, 1] > a) & (x[:, 1] < b)
        return x[m].min(0), x[m].max(0)

    def f(x):
        g = np.sign(x[0, 0])
        v = prima[prima[:, 0] * g > 0]
        (a0, a1), (b0, b1) = scatola(x, 0.0, 0.055), scatola(v, 0.028, 0.055)
        y = b0 + (x - a0) / (a1 - a0) * (b1 - b0)
        y[:, 1] = np.where(x[:, 1] < 0.055, 0.026 + (x[:, 1] - a0[1]) * (0.055 - 0.026) / (0.055 - a0[1]), x[:, 1])
        w = (1 - ls((x[:, 1] - 0.05) / 0.07))[:, None]
        y[:, 1] = np.where(x[:, 1] < 0.055, y[:, 1], x[:, 1])
        w[x[:, 1] < 0.05] = 1
        return x * (1 - w) + y * w
    return f


def sopra_il_farsetto(x, n, luce=0.006):
    """la giacca non entra nel farsetto: dove serve si alza, con una spinta larga che non fa bozzi"""
    T = cKDTree(x)

    def f(z, N, t):
        from scipy.sparse import identity
        A = sp.coo_matrix((np.ones(len(t) * 6), (t[:, [0, 1, 2, 1, 2, 0]].ravel(), t[:, [1, 2, 0, 0, 1, 2]].ravel())), (len(z), len(z))).tocsr()
        L = sp.diags(1 / np.asarray(A.sum(1)).ravel()) @ A
        z = z.copy()
        for _ in range(12):
            d, i = T.query(z, k=10)
            c = d + 0.05 * (1 - np.einsum("ij,ikj->ik", N, n[i]))
            j = i[np.arange(len(z)), c.argmin(1)]
            s = ((z - x[j]) * n[j]).sum(1)
            p = np.where((d[:, 0] < 0.03) & ((N * n[j]).sum(1) > 0.3), np.clip(luce - s, 0, 0.03), 0)
            if p.max() < 3e-4:
                break
            q = p.copy()
            for _ in range(8):
                q = np.maximum(L @ q, p)
            z += n[j] * q[:, None] * (d[:, :1] < 0.05)
        print("   farsetto: spinta residua mm", round(p.max() * 1e3, 1))
        return z
    return f


def sopra_la_pelle(pelle, luce=0.005):
    """manica e risvolto girano attorno all'avambraccio: dove il piu' interno entrerebbe nella pelle si allontanano tutti insieme"""
    x = np.concatenate([e["POSITION"].astype(float) for e in pelle])
    n = np.concatenate([e["NORMAL"].astype(float) for e in pelle])
    T = cKDTree(x)
    vic = T.query(x, k=40)[1]

    def f(parti):
        su = np.zeros(len(x))
        for e in parti:
            z = e["POSITION"].astype(float)
            d, i = T.query(z, k=6)
            for a in range(6):
                m = d[:, a] < 0.03
                j = i[m, a]
                np.maximum.at(su, j, np.clip(luce - ((z[m] - x[j]) * n[j]).sum(1), 0, 0.03))
        for _ in range(3):
            su = np.maximum(su[vic].mean(1), su)
        for _ in range(2):
            su = su[vic].mean(1)
        print("   manica: alzata dalla pelle, mm al massimo", (su.max() * 1e3).round(1))
        for e in parti:
            z = e["POSITION"].astype(float)
            d, i = T.query(z, k=12)
            q = su[i].mean(1) * (1 - ls((d[:, 0] - 0.03) / 0.05)) * (np.abs(z[:, 0]) > 0.2)
            e["POSITION"] = (z + un(n[i].mean(1)) * q[:, None]).astype("f")
    return f


def riempi(im, pieno):
    _, l = cv2.distanceTransformWithLabels((~pieno).astype("u1"), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    y, x = np.where(pieno)
    m = np.zeros(l.max() + 1, int)
    m[l[y, x]] = np.arange(len(y))
    return im[y[m[l]], x[m[l]]]


def capo(parti, nomi, vecchi, ossa, foglio, da, a, sposta=None, forma=None):
    """parti: pezzi nuovi che stanno sullo stesso foglio. vecchi: strato -> Vecchio. Cambia le parti sul posto e scrive i fogli"""
    im = {c: cv2.imread(f"{da}/{foglio}_{c}.png").astype("f") / 255 for c in ("colore", "normale", "orm", "luce")}
    R = im["colore"].shape[0]
    C, NO, RU, LU = lin(im["colore"][..., ::-1]).astype("f"), im["normale"][..., ::-1].copy(), im["orm"][..., 1].copy(), im["luce"][..., 0].copy()
    fatto = np.zeros((R, R), bool)
    for e in parti:
        x, t = e["POSITION"].astype(float) + SUOLA, e["i"]
        M = ossa.matrici(e, nomi)
        y = np.einsum("vij,vj->vi", M[:, :, :3], x) + M[:, :, 3]
        k = salda(e["POSITION"])
        pez = gruppi(t, len(x))
        st = (e["COLOR_0"][:, 0] * 8).round().astype(int)
        area = np.linalg.norm(np.cross(x[t[:, 1]] - x[t[:, 0]], x[t[:, 2]] - x[t[:, 0]]), axis=1) / 2
        ap = np.bincount(pez[t[:, 0]], area, minlength=pez.max() + 1)
        # larghezza media di ogni pezza: gli spessori e i ripieghi sono strisce, non stoffa da adagiare
        lb = bordo(t)
        largo = 2 * ap / np.maximum(np.bincount(pez[lb[:, 0]], np.linalg.norm(x[lb[:, 0]] - x[lb[:, 1]], axis=1), minlength=len(ap)), 1e-6)
        n0 = e["NORMAL"].astype(float)
        y2 = y.copy()
        base = {}
        # l'ultimo tratto della manica, sotto il risvolto, era segnato come lino: e' cuoio fino in fondo
        cuoio = np.isin(pez, np.where(largo > 0.04)[0]) & (st == 4) & (foglio == "giacca") & np.isin(pez, np.unique(pez[st == 0]))
        e["COLOR_0"][cuoio, 0] = 0
        st[cuoio] = 0
        # pezzetti sciolti (il laccio incrociato davanti ai calzoni, che nella tavola non c'e'): via
        if foglio == "calzoni":
            via = np.bincount(gruppi(k[t], k.max() + 1), minlength=1)
            g_ = gruppi(k[t], k.max() + 1)[k]
            e["_via"] = via[g_] < 200
        e["_y3"], e["_reg"] = y, np.zeros(len(y), bool)
        for s, v in vecchi.items():
            if not v.adagia:
                base[s] = [g for g in np.where(ap > v.minimo)[0] if s in st[pez == g] and v.scegli(y[pez == g])]
                continue
            gr = [g for g in np.where((ap > v.minimo) & (largo > 0.04))[0] if s in st[pez == g] and v.scegli(y[pez == g])]
            fm = np.isin(pez[t[:, 0]], gr)
            if not fm.any():
                continue
            u, j = np.unique(k[t[fm]], return_inverse=True)
            tt = j.reshape(-1, 3)
            pr = np.zeros(k.max() + 1, int)
            pr[k] = np.arange(len(k))
            xs = y[pr[u]]
            N = normali(xs, tt)
            if (N * un(np.einsum("vij,vj->vi", M[:, :, :3], n0))[pr[u]]).sum() < 0:
                tt = tt[:, ::-1]
                N = -N
            v.verso(xs, N)
            us = np.unique(v.t)
            print("  ", foglio, "strato", s, "punti", len(u), "su", len(us))
            z = adagia(v.avvia(xs) if v.avvia else xs, tt, v.e["POSITION"][us], un(v.e["NORMAL"][us]), v.orli(v.e["POSITION"]) if v.orli else None)
            zg = v.libera(z, N, tt) if v.libera else z
            base[s] = gr
            mm = np.full(k.max() + 1, -1)
            mm[u] = np.arange(len(u))
            # gli altri pezzi (spessori, risvolti, fodera) seguono la stoffa vicina senza cambiare forma
            d_, i_ = cKDTree(xs).query(y, k=10)
            f_ = np.exp(-((d_ / (d_[:, :1] + 0.004)) ** 2))
            f_ /= f_.sum(1)[:, None]
            seg = np.einsum("vk,vkj->vj", f_, (z - xs)[i_])
            giu = mm[k] >= 0
            seg[giu] = (z - xs)[mm[k[giu]]]
            y2 = y + seg
            seg = np.einsum("vk,vkj->vj", f_, (zg - xs)[i_])
            seg[giu] = (zg - xs)[mm[k[giu]]]
            e["_y3"] = y + seg
            e["_reg"] = np.isin(pez, gr)
            base[s] = gr
            mm = np.full(k.max() + 1, -1)
            mm[u] = np.arange(len(u))
            d_, i_ = cKDTree(xs).query(y)
            mio = np.isin(pez, gr)
            stesso = (mm[k] >= 0)
            i_ = np.where(stesso, mm[k], i_)
            vic = (st == s) | (s == min(vecchi)) & ~np.isin(st, [q for q in vecchi if q != s])
            y2[vic] = y[vic] + (z - xs)[i_[vic]]
        e["_y"], e["_y2"] = y, y2
        # fogli: ogni pixel del capo nuovo legge il capo di prima nel punto su cui e' adagiato
        nn = n0.copy()
        tt_ = t
        Nn = normali(y2, t, k)
        Nm = un(np.einsum("vij,vj->vi", M[:, :, :3], n0))
        g = (Nn * Nm).sum(1)
        pieni = np.isin(pez, [q for q in range(len(ap)) if ap[q] > 0.004])
        Nn = np.where((pieni & (np.abs(g) > 0.3))[:, None], Nn * np.sign(g)[:, None], Nm)
        # sugli orli la saldatura mescola dritto e spessore: la normale si prende dalla sola pezza
        Np = np.zeros_like(Nn)
        kp = np.unique(np.c_[k, np.isin(pez, [q for q in range(len(ap)) if ap[q] > 0.004])], axis=0, return_inverse=True)[1].ravel()
        Np = normali(y2, t, kp)
        g = (Np * Nm).sum(1)
        Nn = np.where((np.abs(g) > 0.3)[:, None], Np * np.sign(g)[:, None], Nm)
        uv = e["TEXCOORD_0"].astype(float)
        T = tangenti(y2, t, uv, Nn)
        w = np.sign(e["TANGENT"][:, 3:])
        if (T * np.einsum("vij,vj->vi", M[:, :, :3], e["TANGENT"][:, :3].astype(float))).sum(1).mean() < 0:
            print("   tangenti rovesciate", foglio)
        tri = np.full((R, R), -1, np.int64)
        bar = np.zeros((R, R, 3))
        stendi(uv[t], R, tri, bar)
        for s, v in vecchi.items():
            m = (tri >= 0)
            m[m] = (st[t[tri[m]]] == s).all(1) & ((s == min(vecchi)) | np.isin(pez[t[tri[m]][:, 0]], base.get(s, [])))
            if v.solo is not None:
                m[m] = np.isin(pez[t[tri[m]][:, 0]], [g for g in range(len(ap)) if v.solo(y[pez == g])])
            m &= ~fatto  # lo stivale destro usa il foglio del sinistro
            if not m.any() or s not in base:
                continue
            q, b = t[tri[m]], bar[m]
            mi = lambda a: (a[q] * b[:, :, None]).sum(1)
            p, n, ta = mi(y2), un(mi(Nn)), mi(T)
            ta = un(ta - n * (ta * n).sum(1)[:, None])
            B = np.cross(n, ta) * np.sign(mi(w))
            v.due = not v.adagia  # il lino arrotolato si legge da fuori, da qualunque lato sia girato
            if v.due:
                v.t = v.t0
            pv, nv = v.devia(p, n, e["_reg"][q[:, 0]]) if v.devia else (p, n)
            orlo = np.zeros(len(p), bool)
            if v.piatto:  # spessore e ripiego degli orli: lo stesso cuoio del dritto, 5 mm piu' dentro, senza il suo rilievo
                orlo = ~e["_reg"][q[:, 0]]
                fr = np.where(e["_reg"])[0]
                fr = fr[cKDTree(y2[~e["_reg"] & (st == s)]).query(y2[fr])[0] > 0.006]
                i_ = cKDTree(y2[fr]).query(p[orlo], k=3)[1]
                pv, nv = pv.copy(), nv.copy()
                pv[orlo], nv[orlo] = y2[fr][i_].mean(1), un(Nn[fr][i_].mean(1))
            c, no, ru, lu, per, _ = v.leggi(pv, nv, v.tre)
            if v.devia:  # letto altrove: il rilievo si porta girando la normale di la' su quella di qua
                no = un(no - nv + n)
            no[orlo] = n[orlo]
            print("   pixel", int(m.sum()), "fuori dal raggio %", round(per * 100, 1))
            tn = np.stack([(no * ta).sum(1), (no * B).sum(1), np.maximum((no * n).sum(1), 0.25)], 1)
            tn = un(tn)
            if v.toppa is not None:
                # dove il capo di prima era arricciato su se stesso si vede il buio dell'interno: si stende il cuoio vicino, con la grana del petto
                z = np.zeros((R, R), "f")
                z[m] = v.toppa(p, c, lu)
                z = cv2.morphologyEx(z, cv2.MORPH_OPEN, np.ones((3, 3)))
                z = cv2.GaussianBlur(cv2.dilate(z, np.ones((25, 25))), (0, 0), 6)[m]
                buio = np.where(z > 0.004)[0]
                sano = np.where((z < 0.004) & v.zona(p))[0][::7]
                d_, i_ = cKDTree(p[sano]).query(p[buio], k=160, workers=-1)
                f_ = 1 / (d_ + 0.006) ** 2
                f_ = (f_ / f_.sum(1)[:, None]).astype("f")
                liscio = lambda a: np.einsum("vk,vk...->v...", f_, a[sano[i_]])
                g_ = np.zeros((R, R, 3), "f")
                g_[m] = c
                k_ = cv2.GaussianBlur(m.astype("f"), (0, 0), 25)
                g_ = (c / np.maximum(cv2.GaussianBlur(g_, (0, 0), 25) / np.maximum(k_, 1e-3)[..., None], 1e-3)[m]).clip(0.7, 1.3)
                petto = np.where((z == 0) & (p[:, 1] > 1.2) & (p[:, 1] < 1.4) & (n[:, 2] > 0.5) & (np.abs(p[:, 0]) > 0.07) & (np.abs(p[:, 0]) < 0.14))[0]
                e_ = petto[cKDTree(p[petto]).query(np.c_[np.sign(p[buio, 0]) * (0.075 + 0.5 * np.abs(p[buio, 0])), p[buio, 1] - 0.20, p[buio, 2]], workers=-1)[1]]
                a_ = z[buio][:, None]
                c[buio] = c[buio] * (1 - a_) + a_ * liscio(c) * g_[e_]
                lu[buio] = lu[buio] * (1 - a_[:, 0]) + a_[:, 0] * liscio(lu)
                ru[buio] = ru[buio] * (1 - a_[:, 0]) + a_[:, 0] * liscio(ru)
                tn[buio] = un(tn[buio] * (1 - a_) + a_ * tn[e_])
                print("   toppe: pixel", len(buio))
            if v.specchia is not None:
                # fasce che prima stavano coperte: prendono, specchiata, la stoffa appena accanto
                qui, la, male = v.specchia(p)
                sano = np.where(~male)[0]
                e_ = sano[cKDTree(qui[sano]).query(la[male], workers=-1)[1]]
                c[male], tn[male], ru[male], lu[male] = c[e_], tn[e_], ru[e_], lu[e_]
            C[m], NO[m], RU[m], LU[m] = c, np.c_[tn[:, :2] * 0.5 + 0.5, np.ones(len(tn))], ru, lu
            fatto |= m
        e["_n"], e["_t"] = Nn, T
    # ritorno al riposo nuovo
    for e in parti:
        M = ossa.matrici(e, nomi)
        y, y2 = e.pop("_y"), e.pop("_y3")
        e.pop("_y2")
        q = np.ones(len(y)) if forma is None else forma(y, e.pop("_reg"))
        y2 = y + (y2 - y) * q[:, None]
        if sposta is not None:
            y2 = sposta(y2, e, nomi)
        if "_via" in e:
            y2[e.pop("_via")] = [0, 0.95, 0]
        I = np.linalg.inv(M[:, :, :3])
        x = np.einsum("vij,vj->vi", I, y2 - M[:, :, 3]) - SUOLA
        e["POSITION"] = x.astype("f")
        e["NORMAL"] = un(np.einsum("vji,vj->vi", M[:, :, :3], e.pop("_n"))).astype("f")
        ta = np.einsum("vij,vj->vi", I, e.pop("_t"))
        e["TANGENT"] = np.c_[un(ta - e["NORMAL"] * (ta * e["NORMAL"]).sum(1)[:, None]), e["TANGENT"][:, 3]].astype("f")
    tutti = np.zeros((R, R), np.int64) - 1
    b_ = np.zeros((R, R, 3))
    for e in parti:
        stendi(e["TEXCOORD_0"].astype(float)[e["i"]], R, tutti, b_)
    pieno = tutti >= 0
    salva = lambda n, i: cv2.imwrite(f"{a}/{foglio}_{n}.png", (np.clip(riempi(i, pieno), 0, 1) * 255 + 0.5).astype("u1")[..., ::-1])
    salva("colore", srgb(C))
    salva("normale", NO)
    salva("orm", np.dstack([np.ones((R, R)), RU, np.zeros((R, R))]))
    salva("luce", np.repeat(LU[:, :, None], 3, 2))


def cordino(parti):
    """i tratti del cordino del farsetto che finirebbero sotto la cintura si tolgono: nella tavola si ferma sopra"""
    for e in parti:
        m = ((e["COLOR_0"][:, 0] * 8).round() == 6) & (e["POSITION"][:, 1] < 1.055)
        e["POSITION"][m] -= np.array([0, 0, 0.03], "f")


def tingi(parti, strato, foglio, per=None, tono=None):
    """cambia il colore di uno strato lasciando la sua grana"""
    f = foglio + "_colore.png"
    c = lin(cv2.imread(f)[..., ::-1] / 255.0)
    R = len(c)
    tri, bar = np.full((R, R), -1, np.int64), np.zeros((R, R, 3))
    for e in parti:
        t = e["i"][((e["COLOR_0"][e["i"], 0] * 8).round() == strato).all(1)]
        stendi(e["TEXCOORD_0"].astype(float)[t], R, tri, bar)
    m = cv2.dilate((tri >= 0).astype("u1"), np.ones((5, 5))) > 0
    c[m] *= np.array(per) if per is not None else np.array(tono) / np.median(c[m], 0)
    cv2.imwrite(f, (srgb(np.clip(c, 0, 1)) * 255 + 0.5).astype("u1")[..., ::-1])


def lana(nuovo, prima, campo=(1200, 1640, 1345, 1480)):
    """il farsetto tiene trapunta, cuciture e ombre sue; i trattini chiari incrociati lasciano il posto alla grana della lana di prima,
    presa dal petto (`campo`: righe e colonne del foglio appena riportato) e distesa a toppe sfumate"""
    leggi = lambda f, k: cv2.imread(f"{f}_{k}.png").astype("f") / 255
    y0, y1, x0, x1 = campo
    c, n = lin(leggi(nuovo, "colore")).astype("f"), leggi(nuovo, "normale")
    vc, vn = lin(leggi(prima, "colore")).astype("f")[y0:y1, x0:x1], leggi(prima, "normale")[y0:y1, x0:x1]
    alto = lambda a, q: a - cv2.GaussianBlur(a, (0, 0), q)
    gc = vc.mean(2)
    gc, gn = (gc / cv2.GaussianBlur(gc, (0, 0), 5)).clip(0.6, 1.5), alto(vn, 5)
    R = len(c)
    rng = np.random.default_rng(3)
    G, N, P = np.zeros((R, R), "f"), np.zeros((R, R, 3), "f"), np.zeros((R, R), "f")
    h, w = gc.shape
    f = np.outer(np.hanning(h + 2)[1:-1], np.hanning(w + 2)[1:-1]).astype("f") ** 2
    for y in range(-h // 2, R, h // 4):
        for x in range(-w // 2, R, w // 3):
            a, b = y + rng.integers(-20, 20), x + rng.integers(-15, 15)
            i0, i1, j0, j1 = max(a, 0), min(a + h, R), max(b, 0), min(b + w, R)
            if i1 <= i0 or j1 <= j0:
                continue
            s, k = (slice(i0, i1), slice(j0, j1)), (slice(i0 - a, i1 - a), slice(j0 - b, j1 - b))
            G[s] += f[k] * (gc[k] - 1)
            N[s] += f[k][..., None] * gn[k]
            P[s] += f[k] ** 2
    P = np.sqrt(np.maximum(P, 1e-6))  # cosi' le toppe sovrapposte non perdono contrasto
    # via i trattini: sono piu' chiari e piu' sottili delle cuciture
    q = np.dstack([cv2.medianBlur(cv2.morphologyEx(c[..., a], cv2.MORPH_OPEN, np.ones((7, 7))), 5) for a in range(3)])
    q *= c.mean() / q.mean() * np.median(vc, (0, 1)) / np.median(c, (0, 1)) * 0.5 + 0.5
    cv2.imwrite(prima + "_colore.png", (srgb(np.clip(q * (1 + G / P)[..., None], 0, 1)) * 255 + 0.5).astype("u1"))
    n[..., 1:] += (N / P[..., None])[..., 1:]
    cv2.imwrite(prima + "_normale.png", (np.clip(n, 0, 1) * 255 + 0.5).astype("u1"))
    for k in ("orm", "luce"):
        shutil.copy(f"{nuovo}_{k}.png", f"{prima}_{k}.png")


def main():
    nuovo, prima, tex, da, uscita = sys.argv[1:6]
    soli = sys.argv[6].split(",") if len(sys.argv) > 6 else ["farsetto", "giacca", "calzoni", "stivali", "cintura"]
    os.makedirs(uscita + "/texture", exist_ok=True)
    for f in os.listdir(da):
        if f.endswith(".png"):
            shutil.copy(f"{da}/{f}", f"{uscita}/texture/{f}")
    fogli = {"colore": cv2.imread(tex + "/W_colore.png"), "normale": cv2.imread(tex + "/W_normale.png"), "orm": cv2.imread(tex + "/W_orm.png"), "luce": cv2.imread(tex + "/luce_wren_abiti.png", 0)}
    fogli["orm"] = fogli["orm"][..., ::-1].copy()
    O = glb.pezzi(prima)
    N = glb.pezzi(nuovo)
    ossa = Ossa(nuovo, prima)

    def vecchio(n, strato, minimo=0.004, scegli=lambda y: True, adagia=True, tre=0.007, orli=None, libera=None, devia=None, solo=None, avvia=None, piatto=False, toppa=None, zona=None, specchia=None):
        v = Vecchio([e for k in n.split("+") for e in O[k]["parti"] if round(float(e["COLOR_0"][0, 0]) * 8) == strato], fogli)
        v.minimo, v.scegli, v.orli, v.libera, v.devia, v.solo, v.avvia, v.piatto, v.toppa, v.zona, v.specchia = minimo, scegli, orli, libera, devia, solo, avvia, piatto, toppa, zona, specchia
        v.adagia, v.tre = adagia, tre
        return v
    def risvolto(p, n, r):
        """il risvolto si legge da orlo a orlo; il gambale appena sotto, che prima stava in ombra, si specchia da piu' in basso"""
        o = p.copy()
        a, b = p[~r, 1].min(), p[~r, 1].max()
        o[~r, 1] = 0.362 + (p[~r, 1] - a) / (b - a) * (0.446 - 0.362)
        o[r, 1] = np.where(p[r, 1] > 0.335, np.maximum(0.67 - p[r, 1], 0.28), p[r, 1])
        return o, n

    def gamba(p, piega=0.49, vita=0.945):
        """l'orlo dei calzoni, prima chiuso nello stivale, e la vita, prima sotto il farsetto"""
        g = np.sign(p[:, 0])
        a = np.arctan2(p[:, 0] - g * 0.125, p[:, 2] + 0.045) * 0.06
        y = np.where(p[:, 1] < piega, 2 * piega - p[:, 1], np.minimum(p[:, 1], np.maximum(2 * vita - p[:, 1], 0.90)))
        return np.c_[a, p[:, 1], g], np.c_[a, y, g], (p[:, 1] < piega) | (p[:, 1] > vita)

    def manica(p):
        """il fondo della manica, prima sotto il risvolto di lino"""
        k, k2, male = np.c_[p, p[:, :1] * 0], np.c_[p, p[:, :1] * 0], np.zeros(len(p), bool)
        q = [e["POSITION"].astype(float) for e in O["w_giacca"]["parti"] if round(float(e["COLOR_0"][0, 0]) * 8) == 4][0]
        for g, lato in ((1, ".L"), (-1, ".R")):
            a, d = ossa.M["asse" + lato]
            m = (p[:, 0] * g > 0.2) & ((p - a) @ d > -0.06)
            piega = np.percentile((q[q[:, 0] * g > 0] - a) @ d, 3) - 0.008
            t = (p[m] - a) @ d
            z = p[m] + np.maximum(2 * (piega - t), -0.06)[:, None] * d * (t > piega)[:, None]
            k2[m, :3] = z
            male[m] = t > piega
        return k, k2, male

    piede = piede_su(None, np.concatenate([e["POSITION"] for e in O["w_stivali"]["parti"]]).astype(float))
    P = lambda *n: [e for k in n for e in N[k]["parti"]]
    nomi = N["wren_giacca"]["ossa"]
    fa = [e for k in ("wren_farsetto", "wren_farsetto_sotto") for e in N[k]["parti"]]
    libera = sopra_il_farsetto(np.concatenate([e["POSITION"] for e in fa]) + SUOLA, np.concatenate([e["NORMAL"] for e in fa]))
    if "farsetto" in soli:
        cordino(P("wren_farsetto"))
        capo(P("wren_farsetto"), nomi, {3: vecchio("w_farsetto+w_farsetto_sotto+w_colletto", 3, 0.0005, adagia=False, tre=0.025)}, ossa, "farsetto", uscita + "/texture", uscita + "/texture", forma=lambda y, r: 0 * y[:, 1])
        lana(da + "/farsetto", uscita + "/texture/farsetto")
        tingi(P("wren_farsetto"), 6, uscita + "/texture/farsetto", tono=(0.20, 0.115, 0.055))
    if "cintura" in soli:
        tingi(P("wren_cintura"), 1, uscita + "/texture/accessori", per=(2.0, 1.85, 1.75))
        tingi(P("wren_bracciale"), 1, uscita + "/texture/accessori", per=(1.4, 1.32, 1.28))
        tingi(P("wren_bracciale"), 6, uscita + "/texture/accessori", tono=(0.20, 0.115, 0.055))
        for e in P("wren_fibbie"):  # la fibbia: tondino piu' grosso, si legge anche da lontano
            e["POSITION"] = (e["POSITION"] + 0.0022 * e["NORMAL"] * (e["POSITION"][:, :1] < 0.06)).astype("f")
    bordi = orli_giacca(np.concatenate([e["POSITION"] for e in O["w_giacca"]["parti"] if round(float(e["COLOR_0"][0, 0]) * 8) == 0]).astype(float))

    def filo(p):
        """i 2 cm lungo i due davanti e l'orlo in basso"""
        return np.linalg.norm(np.nan_to_num(bordi(p), nan=9.0) - p, axis=1) < 0.022

    if "giacca" in soli:
        capo(P("wren_giacca"), nomi, {0: vecchio("w_giacca", 0, 0.01, orli=orli_giacca, libera=libera, piatto=True,
                                                      specchia=manica, zona=lambda p: colletto(p) | (np.abs(p[:, 0]) < 0.2) & (p[:, 2] > 0),
                                                      toppa=lambda p, c, lu: colletto(p) & ((c.mean(1) < 0.10) | (lu < 0.35)) | filo(p) & ((c.mean(1) < 0.07) | (lu < 0.3))), 4: vecchio("w_giacca", 4, 0.008, scegli=lambda y: np.abs(y[:, 0]).min() > 0.2, adagia=False, tre=0.03, devia=polso(ossa, O))}, ossa, "giacca", uscita + "/texture", uscita + "/texture",
             forma=lambda y, r: 1 - ls((y[:, 1] - 1.535) / 0.04) * (np.abs(y[:, 0]) < 0.14), sposta=spalla(ossa))
        sopra_la_pelle(P("wren_corpo_braccio_sx", "wren_corpo_braccio_dx"))(P("wren_giacca"))
    if "calzoni" in soli:
        capo(P("wren_calzoni"), nomi, {5: vecchio("w_braghe", 5, 0.01, specchia=gamba)}, ossa, "calzoni", uscita + "/texture", uscita + "/texture",
             forma=lambda y, r: ls((y[:, 1] - 0.47) / 0.06) * (1 - ls((y[:, 1] - 0.86) / 0.05)))
    if "stivali" in soli:
        capo(P("wren_stivale_sx", "wren_stivale_dx"), nomi, {2: vecchio("w_stivali", 2, 0.01, scegli=lambda y: np.ptp(y[:, 1]) > 0.3, avvia=piede, devia=risvolto, tre=0.012, solo=lambda y: np.ptp(y[:, 1]) > 0.06)}, ossa, "stivali", uscita + "/texture", uscita + "/texture",
             forma=lambda y, r: r * ls((y[:, 1] - 0.02) / 0.05) * (1 - ls((y[:, 1] - 0.36) / 0.04)))
    for f in sorted(os.listdir(uscita + "/texture")):
        if f.endswith("_luce.png"):  # l'ombra e' morbida: a meta' misura non cambia e libera memoria
            i = cv2.imread(f"{uscita}/texture/{f}", 0)
            if i.shape[0] == 2048:
                cv2.imwrite(f"{uscita}/texture/{f}", cv2.resize(i, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA))
    riscrivi(nuovo, N, uscita + "/vestito.glb")


def riscrivi(da, N, a):
    """stesso file, con posizioni, normali e tangenti nuove nei capi cambiati"""
    import json, struct
    j, d = glb.apri(da)
    d = bytearray(d)
    for n in j["nodes"]:
        if "mesh" not in n or n["name"] not in N:
            continue
        for q, e in zip(j["meshes"][n["mesh"]]["primitives"], N[n["name"]]["parti"]):
            for c in ("POSITION", "NORMAL", "TANGENT", "COLOR_0"):
                if c not in q["attributes"]:
                    continue
                ac = j["accessors"][q["attributes"][c]]
                v = j["bufferViews"][ac["bufferView"]]
                o = v.get("byteOffset", 0) + ac.get("byteOffset", 0)
                x = np.ascontiguousarray(e[c], "<f4")
                d[o:o + x.nbytes] = x.tobytes()
                if "min" in ac:
                    ac["min"], ac["max"] = x.min(0).tolist(), x.max(0).tolist()
    t = json.dumps(j, separators=(",", ":")).encode()
    t += b" " * (-len(t) % 4)
    with open(a, "wb") as h:
        h.write(struct.pack("<4sII", b"glTF", 2, 28 + len(t) + len(d)) + struct.pack("<I4s", len(t), b"JSON") + t + struct.pack("<I4s", len(d), b"BIN\0") + bytes(d))


if __name__ == "__main__":
    main()
