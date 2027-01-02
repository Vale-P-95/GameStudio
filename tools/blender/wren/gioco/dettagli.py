"""Suola con guardolo cucito e tacco, fibbia forgiata: prendono il posto dei pezzi semplici di vestiti/accessori.
Chiamato da corpo.py: `fogli` disegna le texture nuove accanto alle altre, `suola` e `fibbia` cambiano le forme."""
import shutil, os
import numpy as np
import cv2
from scipy.ndimage import gaussian_filter, gaussian_filter1d
from scipy.spatial import cKDTree

un = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
ls = lambda x: (lambda t: t * t * (3 - 2 * t))(np.clip(x, 0, 1))
srgb = lambda c: np.where(c < 0.0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - 0.055)
# rettangoli nel foglio degli stivali (u0, u1, v0, v1): erano della suola e del tacco di prima
R_SUOLA, R_TACCO, R_SOTTO = (0.002, 0.998, 0.791, 0.896), (0.002, 0.420, 0.912, 0.998), (0.430, 0.998, 0.912, 0.998)
# profilo della suola: (in fuori, in su dal fondo), metri. Fondo, costa, solco, guardolo, rientro sotto la tomaia
PROFILO = np.array([[-0.0100, 0.0], [-0.0015, 0.0], [0.0006, 0.0013], [0.0012, 0.0045], [0.0006, 0.0078], [-0.0012, 0.0086], [0.0016, 0.0094],
                    [0.0024, 0.0112], [0.0016, 0.0130], [-0.0008, 0.0137], [-0.0045, 0.0139], [-0.0095, 0.0132]])
TACCO = np.array([[-0.0060, -0.0005], [-0.0022, -0.0003], [-0.0008, 0.0014], [0.0, 0.0060], [0.0006, 0.0120], [0.0008, 0.0174]])


def nastro(anello, fuori, su, profilo):
    """punti (anello x profilo) di una fascia chiusa; `fuori` sono le direzioni orizzontali, `su` la quota di partenza"""
    p = anello[:, None] + fuori[:, None] * profilo[None, :, :1]
    p[..., 1] = su[:, None] + profilo[None, :, 1]
    return p


def griglia(p, uv, verso):
    """normali e tangenti di una griglia chiusa sul primo lato (l'ultima riga ripete la prima)"""
    a = np.gradient(p, axis=0)
    a[0] = a[-1] = p[1] - p[-2]
    b = np.gradient(p, axis=1)
    n = un(np.cross(b, a)) * verso
    t = un(a - n * (a * n).sum(-1, keepdims=True))
    r, c = p.shape[:2]
    i = np.arange(r * c).reshape(r, c)
    q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    tr = np.r_[q[:, [0, 1, 2]], q[:, [0, 2, 3]]]
    x = p.reshape(-1, 3)
    f = np.cross(x[tr[:, 1]] - x[tr[:, 0]], x[tr[:, 2]] - x[tr[:, 0]])
    if (f * n.reshape(-1, 3)[tr[:, 0]]).sum() < 0:
        tr = tr[:, ::-1]
    return x, n.reshape(-1, 3), t.reshape(-1, 3), uv.reshape(-1, 2), tr


def tappo(bordo, rett, centro=None):
    """fondo piatto: ventaglio dal centro, mappa in pianta"""
    c = bordo.mean(0) if centro is None else centro
    x = np.r_[bordo, c[None]]
    k = len(bordo)
    lo, hi = bordo[:, [2, 0]].min(0), bordo[:, [2, 0]].max(0)
    uv = (x[:, [2, 0]] - lo) / (hi - lo) * [rett[1] - rett[0], rett[3] - rett[2]] + [rett[0], rett[2]]
    tr = np.c_[np.arange(k), np.roll(np.arange(k), -1), np.full(k, k)]
    f = np.cross(x[tr[:, 1]] - x[tr[:, 0]], x[tr[:, 2]] - x[tr[:, 0]])
    if f[:, 1].sum() > 0:
        tr = tr[:, ::-1]
    return x, np.tile([0.0, -1, 0], (k + 1, 1)), np.tile([0.0, 0, 1], (k + 1, 1)), uv, tr


def attacca(e, togli, pezzi, strato, uv1):
    """`e` senza i punti `togli` e con i pezzi nuovi; pesi e forme dal punto tolto piu' vicino"""
    via = np.where(togli)[0]
    tieni = np.where(~togli)[0]
    nuovo = np.full(len(togli), -1)
    nuovo[tieni] = np.arange(len(tieni))
    o = {k: v[tieni] for k, v in e.items() if k not in ("i", "forme", "materiale")}
    forme = {n: {c: x[tieni] for c, x in f.items()} for n, f in e["forme"].items()}
    tri = [nuovo[e["i"][~togli[e["i"]].any(1)]]]
    base = len(tieni)
    albero = cKDTree(e["POSITION"][via])
    agg = {k: [v] for k, v in o.items()}
    fa = {n: {c: [x] for c, x in f.items()} for n, f in forme.items()}
    for (x, n, t, uv, tr), u1 in zip(pezzi, uv1):
        j = via[albero.query(x)[1]]
        w = np.einsum("ij,ij->i", np.cross(n, t), np.zeros_like(n)) * 0
        # il verso della bitangente si legge dai triangoli: nel foglio la v scende
        a, b, c = tr.T
        du, dv = uv[b] - uv[a], uv[c] - uv[a]
        B = ((x[c] - x[a]) * du[:, :1] - (x[b] - x[a]) * dv[:, :1]) / np.where(np.abs(d := du[:, 0] * dv[:, 1] - du[:, 1] * dv[:, 0]) < 1e-12, 1e-12, d)[:, None]
        w = np.sign(-np.median((B * np.cross(n[a], t[a])).sum(1))) or 1.0
        agg["POSITION"].append(x)
        agg["NORMAL"].append(n)
        agg["TANGENT"].append(np.c_[t, np.full(len(x), w)])
        agg["TEXCOORD_0"].append(uv)
        agg["TEXCOORD_1"].append(u1)
        col = e["COLOR_0"][j].copy()
        col[:, 0] = strato / 8
        agg["COLOR_0"].append(col)
        agg["JOINTS_0"].append(e["JOINTS_0"][j])
        agg["WEIGHTS_0"].append(e["WEIGHTS_0"][j])
        for m, f in fa.items():
            for c_, L in f.items():
                L.append(e["forme"][m][c_][j] * (c_ == "POSITION"))
        tri.append(tr + base)
        base += len(x)
    o = {k: np.concatenate(v).astype(o[k].dtype) for k, v in agg.items()}
    o["i"] = np.concatenate(tri)
    o["forme"] = {n: {c: np.concatenate(L).astype("f") for c, L in f.items()} for n, f in fa.items()}
    if "materiale" in e:
        o["materiale"] = e["materiale"]
    return o


def suola(e, n=88):
    uv, p = e["TEXCOORD_0"], e["POSITION"].astype(float)
    sotto = uv[:, 1] > 0.79
    giro = np.where((np.abs(uv[:, 1] - 0.817) < 0.002) & sotto)[0]
    giro = giro[np.argsort(uv[giro, 0])][:-1]
    fondo = np.where((np.abs(uv[:, 1] - 0.869) < 0.002) & sotto)[0]
    a = p[giro]
    l = np.r_[0, np.linalg.norm(np.diff(np.r_[a, a[:1]], axis=0), axis=1).cumsum()]
    s = np.linspace(0, l[-1], n + 1)
    c = np.stack([np.interp(s, l, np.r_[a[:, k], a[:1, k]]) for k in range(3)], 1)
    c[:-1] = gaussian_filter1d(c[:-1], 0.8, axis=0, mode="wrap")
    c[-1] = c[0]
    q = p[fondo]
    o = np.argsort(q[:, 2])
    alto = gaussian_filter1d(np.interp(c[:, 2], q[o, 2], q[o, 1]), 1)  # il fondo sale verso il tacco
    alto[-1] = alto[0]
    t = np.roll(c[:-1], -1, 0) - np.roll(c[:-1], 1, 0)
    f = un(np.c_[t[:, 2], t[:, 0] * 0, -t[:, 0]])
    f *= np.sign((f * (c[:-1] - c[:-1].mean(0))).sum())
    f = np.r_[f, f[:1]]
    c[:, 1] = 0
    # la costa e' passata a mano e consumata: niente bordo perfetto
    rng = np.random.default_rng(5)
    onda = gaussian_filter1d(rng.normal(0, 1, n), 2, mode="wrap") * 0.0010
    S = nastro(c + f * np.r_[onda, onda[:1]][:, None], f, alto, PROFILO)
    h = np.r_[0, np.linalg.norm(np.diff(PROFILO, axis=0), axis=1).cumsum()]
    U = np.stack(np.broadcast_arrays((s / s[-1])[:, None], (h / h[-1])[None]), -1)
    r = R_SUOLA
    uS = np.stack([r[0] + U[..., 0] * (r[1] - r[0]), r[3] - U[..., 1] * (r[3] - r[2])], -1)
    verso = np.sign((np.cross(np.gradient(S, axis=1), np.gradient(S, axis=0))[:, 3] * f).sum())
    pezzi = [griglia(S, uS, verso), tappo(S[:-1, 0], R_SOTTO)]
    u1 = [np.stack(np.broadcast_arrays(s[:, None], h[None]), -1).reshape(-1, 2), pezzi[1][0][:, [0, 2]]]
    # tacco: il pezzo di contorno dietro il filo, chiuso da un taglio un po' incavato
    z0 = p[(uv[:, 1] > 0.91), 2].max()
    k = np.where(c[:-1, 2] < z0)[0]
    k = np.roll(k, -np.argmax(np.diff(np.r_[k, k[0] + n]) > 1) - 1)
    A, F = c[k], f[k]
    w = np.linspace(0, 1, 12)[1:-1, None]
    B = A[-1] * (1 - w) + A[0] * w
    B[:, 2] -= np.sin(np.pi * w[:, 0]) * 0.004
    an = np.r_[A, B]
    fu = np.r_[F, np.tile([0.0, 0, 1], (len(B), 1))]
    an, fu = np.r_[an, an[:1]], un(np.r_[fu, fu[:1]])
    terra = alto.min()
    cima = np.interp(an[:, 2], q[o, 2], q[o, 1]) + 0.0006
    T = an[:, None] + fu[:, None] * TACCO[None, :, :1]
    T[..., 1] = terra + (TACCO[None, :, 1] + 0.0005) / (TACCO[-1, 1] + 0.0005) * (cima - terra)[:, None]
    st = np.r_[0, np.linalg.norm(np.diff(an, axis=0), axis=1).cumsum()]
    hh = np.r_[0, np.linalg.norm(np.diff(TACCO, axis=0), axis=1).cumsum()]
    r = R_TACCO
    U = np.stack(np.broadcast_arrays(r[0] + (st / st[-1])[:, None] * (r[1] - r[0]), r[3] - (hh / hh[-1])[None] * (r[3] - r[2])), -1)
    verso = np.sign((np.cross(np.gradient(T, axis=1), np.gradient(T, axis=0))[:, 3] * fu).sum())
    pezzi += [griglia(T, U, verso), tappo(T[:-1, 0], R_SOTTO)]
    u1 += [np.stack(np.broadcast_arrays(st[:, None], hh[None]), -1).reshape(-1, 2), pezzi[3][0][:, [0, 2]]]
    return attacca(e, sotto, pezzi, 2, u1)


def rumore(h, w, s, seme):
    a = gaussian_filter(np.random.default_rng(seme).normal(0, 1, (h, w)), s, mode="wrap")
    return a / a.std()


def rilievo(a, mm_x, mm_y, forza=1.0):
    """altezze in mm -> normale nel verso dei fogli (rosso a destra, verde in su)"""
    n = np.dstack([-np.gradient(a, axis=1) / mm_x * forza, np.gradient(a, axis=0) / mm_y * forza, np.ones_like(a)])
    return un(n) * 0.5 + 0.5


def fogli(da, a):
    """copia i fogli e ridisegna suola e tacco in quello degli stivali"""
    os.makedirs(a, exist_ok=True)
    for f in os.listdir(da):
        if f.endswith(".png"):
            shutil.copy(f"{da}/{f}", f"{a}/{f}")
    im = {c: cv2.imread(f"{a}/stivali_{c}.png") for c in ("colore", "normale", "orm", "luce")}
    R = im["colore"].shape[0]
    cuoio = np.array([0.135, 0.070, 0.041])  # costa: cuoio spesso, piu' chiaro dove sfrega
    terra = np.array([0.060, 0.045, 0.032])

    def posa(rett, c, alt, ru, lu, mmx, mmy):
        x0, x1, y0, y1 = [int(round(k * R)) for k in rett]
        h, w = y1 - y0, x1 - x0
        im["colore"][y0:y1, x0:x1] = (srgb(np.clip(c, 0, 1))[..., ::-1] * 255 + 0.5).astype("u1")
        im["normale"][y0:y1, x0:x1] = (rilievo(alt, mmx, mmy)[..., ::-1] * 255 + 0.5).astype("u1")
        im["orm"][y0:y1, x0:x1, 1] = (np.clip(ru, 0, 1) * 255).astype("u1")
        m = im["luce"].shape[0] / R
        Y0, X0 = int(y0 * m), int(x0 * m)
        l = cv2.resize(lu.astype("f"), (int(w * m), int(h * m)), interpolation=cv2.INTER_AREA)
        im["luce"][Y0:Y0 + l.shape[0], X0:X0 + l.shape[1]] = (np.clip(l, 0, 1) * 255).astype("u1")[..., None]

    def misura(rett):
        x0, x1, y0, y1 = [int(round(k * R)) for k in rett]
        return y1 - y0, x1 - x0

    def costa(h, w, mmx, mmy, seme):
        """cuoio di taglio: fibre orizzontali, graffi, sporco in basso, creste schiarite"""
        fibra = rumore(h, w, (0.35 / mmy, 9 / mmx), seme)
        macchia = rumore(h, w, (4 / mmy, 14 / mmx), seme + 1)
        grana = rumore(h, w, (0.3 / mmy, 0.4 / mmx), seme + 2)
        graffi = np.clip(rumore(h, w, (0.25 / mmy, 4 / mmx), seme + 3) - 1.9, 0, 1.5)
        c = cuoio * (1 + 0.06 * fibra + 0.20 * macchia + 0.06 * grana)[..., None].clip(0.35, 2)
        c = c + np.array([0.16, 0.10, 0.06]) * graffi[..., None] * 0.8
        return c, 0.02 * fibra + 0.04 * grana - 0.08 * graffi, 0.72 + 0.05 * macchia - 0.06 * graffi

    # suola: la v scende dal guardolo (in alto) al fondo
    h, w = misura(R_SUOLA)
    d = np.r_[0, np.linalg.norm(np.diff(PROFILO, axis=0), axis=1).cumsum()] * 1000
    mmx, mmy = 800 / w, d[-1] / h
    y = d[-1] - (np.arange(h) + 0.5) * mmy
    x = (np.arange(w) + 0.5) * mmx
    c, alt, ru = costa(h, w, mmx, mmy, 1)
    lu = np.ones((h, w))
    solco = np.exp(-((y - d[5]) / 0.55) ** 2)[:, None]
    strato = np.exp(-((y - (d[3] + d[2]) / 2 - 0.3) / 0.22) ** 2)[:, None] * (0.7 + 0.3 * rumore(1, w, (0, 6 / mmx), 9).clip(-1, 1))
    spigolo = (np.exp(-((y - d[7]) / 0.7) ** 2) + 0.7 * np.exp(-((y - d[2]) / 0.7) ** 2))[:, None] * (0.6 + 0.4 * rumore(h, w, (1, 8 / mmx), 10)).clip(0, 1.6)
    c = c * (1 - 0.65 * solco - 0.28 * strato)[..., None].clip(0.1) + np.array([0.10, 0.062, 0.036]) * spigolo[..., None]
    alt = alt - 0.5 * solco - 0.22 * strato
    lu = lu * (1 - 0.5 * solco)
    sporco = ls((d[3] - y[:, None]) / 3.0 + 0.25 * rumore(h, w, (2 / mmy, 8 / mmx), 11)) * 0.75
    c = c * (1 - sporco[..., None]) + terra * sporco[..., None] * (1 + 0.15 * rumore(h, w, 2, 12))[..., None]
    ru = ru + 0.15 * sporco
    # cucitura del guardolo: un punto ogni 6 mm, filo cerato dentro un solco
    passo, riga = x[-1] / round(x[-1] / 6.0), d[9] + 1.5
    fase = (x % passo) / passo - 0.5
    bordo = np.exp(-((y - riga) / 0.9) ** 2)[:, None]
    corpo = np.clip(1 - ((y[:, None] - riga - fase[None] * 0.5) / 0.62) ** 2, 0, 1) * (np.abs(fase) < 0.36)
    alt = alt - 0.25 * bordo + 0.75 * np.sqrt(corpo)
    filo = ls(corpo * 3)[..., None]
    c = c * (1 - 0.45 * bordo[..., None]) * (1 - filo) + np.array([0.30, 0.195, 0.105]) * filo * (0.85 + 0.25 * np.sin((fase * 5 + y[:, None] / 0.6) * 2 * np.pi))[..., None]
    lu = lu * (1 - 0.25 * bordo * (1 - corpo))
    posto = ls((y - d[9] - 2.6) / 2.5)[:, None]  # sotto la tomaia: ombra
    lu, c = lu * (1 - 0.55 * posto), c * (1 - 0.35 * posto[..., None])
    posa(R_SUOLA, c, alt, ru, lu, mmx, mmy)
    # tacco: cinque strati di cuoio, l'ultimo di gomma scura di terra
    h, w = misura(R_TACCO)
    mmx, mmy = 260 / w, 19.0 / h
    y = 19.0 - (np.arange(h) + 0.5) * mmy
    c, alt, ru = costa(h, w, mmx, mmy, 21)
    tono = np.random.default_rng(4).uniform(0.93, 1.06, 6)
    quote = np.array([4.2, 7.6, 11.0, 14.4])
    c *= tono[np.searchsorted(quote, y)][:, None, None]
    for k, q in enumerate(quote):
        g = np.exp(-((y[:, None] - q - 0.25 * rumore(1, w, (0, 10 / mmx), 30 + k)) / 0.28) ** 2)
        c, alt = c * (1 - 0.32 * g[..., None]), alt - 0.20 * g
    sporco = ls((4.0 - y[:, None]) / 3.5 + 0.25 * rumore(h, w, (3 / mmy, 8 / mmx), 24)) * 0.85
    c = c * (1 - sporco[..., None]) + terra * sporco[..., None]
    posa(R_TACCO, c, alt, ru + 0.12 * sporco, np.ones((h, w)) * (1 - 0.35 * ls((y - 16) / 3))[:, None], mmx, mmy)
    h, w = misura(R_SOTTO)
    m = rumore(h, w, 6, 40)
    posa(R_SOTTO, terra * (1 + 0.25 * m + 0.1 * rumore(h, w, 1, 41))[..., None], 0.1 * m, 0.9 + 0 * m, np.ones((h, w)), 0.3, 0.7)
    # ferro della fibbia e degli anelli: battuto e brunito, ruggine nei bassi, chiaro dove sfrega
    c, o = cv2.imread(f"{a}/accessori_colore.png"), cv2.imread(f"{a}/accessori_orm.png")
    for u0, u1, v0, v1 in ((0.433, 0.932, 0.843, 0.892), (0.294, 0.476, 0.907, 0.944), (0.476, 0.835, 0.907, 0.938)):
        x0, x1, y0, y1 = [int(k * R) for k in (u0, u1, v0, v1)]
        h, w = y1 - y0, x1 - x0
        m = rumore(h, w, (5, 14), 50)[..., None]
        g = rumore(h, w, 1.2, 51)[..., None]
        rug = ls((m - 0.5) / 1.2 + 0.25 * g)
        ferro = np.array([0.205, 0.19, 0.175]) * (1 + 0.18 * m * -1 + 0.10 * g).clip(0.5, 1.6)
        q = ferro * (1 - 0.75 * rug) + np.array([0.105, 0.055, 0.028]) * 0.75 * rug
        c[y0:y1, x0:x1] = (srgb(np.clip(q, 0, 1))[..., ::-1] * 255 + 0.5).astype("u1")
        o[y0:y1, x0:x1, 1] = (np.clip(0.46 + 0.06 * g + 0.34 * rug, 0, 1)[..., 0] * 255).astype("u1")
    cv2.imwrite(f"{a}/accessori_colore.png", c)
    cv2.imwrite(f"{a}/accessori_orm.png", o)
    for k, i in im.items():
        cv2.imwrite(f"{a}/stivali_{k}.png", i if k != "luce" else i[..., 0])


def fibbia(P):
    """anello forgiato piu' largo e battuto, ardiglione che scavalca il cuoio e si posa sull'anello, capo della cintura girato attorno all'anello"""
    ci = P["wren_cintura"]["parti"][0]
    e = P["wren_fibbie"]["parti"][0]
    p, uv = e["POSITION"].astype(float), e["TEXCOORD_0"]
    an = (uv[:, 1] > 0.843) & (uv[:, 1] < 0.892) & (uv[:, 0] > 0.43)
    pu = (uv[:, 0] > 0.294) & (uv[:, 0] < 0.475) & (uv[:, 1] > 0.907)
    c = (p[an].min(0) + p[an].max(0)) / 2
    a = np.arctan2(p[:, 1] - c[1], p[:, 0] - c[0])
    N = 48
    k = ((a + np.pi) / (2 * np.pi) * N).astype(int) % N
    med = np.stack([gaussian_filter1d(np.array([p[an & (k == j), i].mean() for j in range(N)]), 1.2, mode="wrap") for i in range(3)], 1)
    fase = (a + np.pi) / (2 * np.pi) * N - 0.5
    asse = np.stack([np.interp(fase, np.arange(-1, N + 1), np.r_[med[-1:], med, med[:1]][:, i]) for i in range(3)], 1)
    rng = np.random.default_rng(8)
    batte = np.interp(fase, np.arange(-1, N + 1), (lambda g: np.r_[g[-1:], g, g[:1]])(gaussian_filter1d(rng.normal(0, 1, N), 0.9, mode="wrap")))
    # dov'e' sopra la cintura l'anello le passa davanti, come nel Wren di prima: da lontano si legge intero
    cu = ci["POSITION"].astype(float)
    cu = cu[(cu[:, 2] > 0.09) & (np.abs(cu[:, 0]) < 0.09)]
    G = np.stack([np.cos(np.linspace(-np.pi, np.pi, 97)), np.sin(np.linspace(-np.pi, np.pi, 97))], 1) * 0.033 + c[:2]
    alto = np.array([cu[np.linalg.norm(cu[:, :2] - g, axis=1) < 0.010, 2].max(initial=0) for g in G])
    alto = gaussian_filter1d(np.maximum(alto + 0.0026, np.interp(np.linspace(-np.pi, np.pi, 97), np.linspace(-np.pi, np.pi, N), med[:, 2])), 5, mode="nearest")
    med[:, 2] = np.maximum(med[:, 2], np.interp(np.linspace(-np.pi, np.pi, N), np.linspace(-np.pi, np.pi, 97), alto))
    d = p - asse
    asse[:, 2] = np.maximum(asse[:, 2], np.interp(a, np.linspace(-np.pi, np.pi, 97), alto))
    ra = np.c_[np.cos(a), np.sin(a), 0 * a]
    dr, dz = (d * ra).sum(1), d[:, 2]
    x = asse + ra * (dr * (1.22 + 0.10 * batte))[:, None]
    x[:, 2] = asse[:, 2] + np.clip(dz * 1.05, -1, 0.0032 + 0.0003 * batte) + 0.0012
    p[an] = x[an]
    # ardiglione: dal perno a sinistra fin sopra l'anello a destra; un po' piu' grosso e mai dentro il cuoio
    m = p[pu].mean(0)
    L, R_ = p[pu, 0].min(), p[pu, 0].max()
    p[pu, 0] = L + (p[pu, 0] - L) * 0.55  # corto: entra nel foro, non arriva all'altro lato
    R_ = L + (R_ - L) * 0.55
    t = (p[:, 0] - L) / (R_ - L)
    cu = cu[(np.abs(cu[:, 1] - m[1]) < 0.02) & (cu[:, 2] > 0.09) & (np.abs(cu[:, 0]) < 0.09)]
    T = np.linspace(0, 1, 16)
    X = L + T * (R_ - L)
    asse_z = np.array([np.median(p[pu & (np.abs(t - q) < 0.09), 2]) for q in T])
    sopra = np.array([cu[np.abs(cu[:, 0] - q) < 0.006, 2].max(initial=0) for q in X])
    sinistra = p[an & (np.abs(a) > np.pi - 0.25), 2].max() + 0.0022
    nz = np.maximum(asse_z, sopra + 0.0034)
    nz = np.maximum(nz, np.where(T < 0.30, sinistra + 0.0022, 0))
    nz = gaussian_filter1d(nz, 1.0, mode="nearest")
    o = p[pu] - np.c_[p[pu, 0], np.full(pu.sum(), m[1]), np.interp(t[pu], T, asse_z)]
    g = 1.05 - 0.30 * ls((t[pu] - 0.6) / 0.4)
    allunga = (m[0] - p[pu, 0]) * 0.0
    p[pu] = np.c_[p[pu, 0] + allunga, m[1] + o[:, 1] * g, np.interp(t[pu], T, nz) + o[:, 2] * g]
    e["POSITION"] = p.astype("f")
    for q in (an, pu):
        tri = e["i"][q[e["i"]].all(1)]
        # punti doppi sulle cuciture della mappa: la normale si somma per posizione
        _, u = np.unique(p.round(5), axis=0, return_inverse=True)
        u = u.ravel()
        f = np.cross(p[tri[:, 1]] - p[tri[:, 0]], p[tri[:, 2]] - p[tri[:, 0]])
        s = np.zeros((u.max() + 1, 3))
        for j in range(3):
            np.add.at(s, u[tri[:, j]], f)
        v = un(s[u])
        e["NORMAL"][q] = v[q].astype("f")
        ta = e["TANGENT"][q, :3]
        e["TANGENT"][q, :3] = un(ta - v[q] * (ta * v[q]).sum(1, keepdims=True))
    # il capo di cuoio girato attorno all'anello, a sinistra
    th = np.radians(np.linspace(128, 232, 22))
    f2 = (th + np.pi) / (2 * np.pi) * N - 0.5
    f2 = np.where(f2 > N - 0.5, f2 - N, f2)
    A = np.stack([np.interp(f2, np.arange(-1, N + 1), np.r_[med[-1:], med, med[:1]][:, i]) for i in range(3)], 1)
    Ra = np.c_[np.cos(th), np.sin(th), 0 * th]
    fi = np.linspace(0, 2 * np.pi, 15)
    gonfio = np.ones(22)
    gonfio[[0, -1]] = 0.80
    gonfio[[1, -2]] = 0.97
    x = A[:, None] + Ra[:, None] * (np.cos(fi)[None, :, None] * 0.0066 * gonfio[:, None, None]) + np.array([0, 0, 1.0]) * (np.sin(fi)[None, :, None] * 0.0052 * gonfio[:, None, None]) + [0, 0, 0.0012]
    x = np.transpose(x, (1, 0, 2))  # chiuso attorno al tubo
    uc = ci["TEXCOORD_0"]
    s = (uc[:, 1] > 0.625) & (uc[:, 1] < 0.73)
    v0, v1 = uc[s, 1].min(), uc[s, 1].max()
    u = np.stack(np.broadcast_arrays(0.30 + np.linspace(0, 0.045, 15)[:, None], np.linspace(v0 + 0.30 * (v1 - v0), v0 + 0.70 * (v1 - v0), 22)[None]), -1)
    cen = A + [0, 0, 0.0012]
    verso = np.sign((np.cross(np.gradient(x, axis=1), np.gradient(x, axis=0)) * (x - cen[None])).sum())
    z = griglia(x, u, verso)
    u1 = np.stack(np.broadcast_arrays(np.linspace(0, 0.042, 15)[:, None], np.linspace(0, 0.06, 22)[None]), -1).reshape(-1, 2)
    P["wren_cintura"]["parti"][0] = attacca_vicino(ci, z, 1, u1)


def attacca_vicino(e, pezzo, strato, u1):
    """aggiunge un pezzo senza togliere nulla: pesi e forme dai punti piu' vicini"""
    n = len(e["POSITION"])
    o = attacca({**e, "i": e["i"]}, np.zeros(n, bool), [], strato, [])
    finto = {**e, "i": np.zeros((0, 3), int)}
    k = attacca(finto, np.ones(n, bool), [pezzo], strato, [u1])
    for c in o:
        if c not in ("i", "forme", "materiale"):
            o[c] = np.concatenate([o[c], k[c]])
    o["i"] = np.concatenate([o["i"], k["i"] + n])
    o["forme"] = {m: {c: np.concatenate([x, k["forme"][m][c]]) for c, x in f.items()} for m, f in o["forme"].items()}
    return o
