"""Orochi: giunto invisibile fra collo vecchio e testa nuova. Il bordo della testa scende lungo il collo e si infila appena sotto la sua pelle con la stessa
sezione e la stessa pendenza; la cima del collo vecchio si stringe dentro. Le normali del bordo sono quelle del collo, cosi' la luce non stacca.
Uso: blender -b orochi.blend --python orochi_giunti.py -- curve.json"""
import bpy, sys, json, math, numpy as np
from mathutils import Vector; from mathutils.bvhtree import BVHTree
K = json.load(open(sys.argv[-1]))["colli"]; st = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1)); GIU, SU = 1.1, 4.6
def leggi(o): v = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", v); return v.reshape(-1, 3)
def scrivi(o, v): o.data.vertices.foreach_set("co", v.astype(np.float32).ravel()); o.data.update()
for lod in ("", "_LOD1", "_LOD2"):
    ini = {n: leggi(bpy.data.objects[n]) for n in [f"orochi{lod}_Collo_{i}" for i, e in enumerate(K, 1) if e["manica"]]}; pf = {n: BVHTree.FromPolygons([Vector(p) for p in v], [p.vertices[:] for p in bpy.data.objects[n].data.polygons]) for n, v in ini.items()}; giu = {n: v.copy() for n, v in ini.items()}
    for i, e in enumerate(K, 1):
        if not e["manica"]: continue
        sotto = f"orochi{lod}_Collo_{i}"; J, T = np.array(e["P"][0]), np.array(e["T"][0]); T /= np.linalg.norm(T); X = np.cross(T, [0, 0, 1.]); X /= np.linalg.norm(X); Y = np.cross(T, X); A = 48
        def sezione(h):                                                                        # raggio del collo per angolo, alla quota h rispetto al taglio
            r = [pf[sotto].ray_cast(Vector(J + T * h), Vector(X * math.cos(u) + Y * math.sin(u)), 4)[3] or np.nan for u in np.linspace(0, 2 * math.pi, A, endpoint=False)]; return np.array(r, float)
        R = np.array([sezione(h) for h in (-.7, -.9, -1.1, -1.3, -1.5)]); m = np.nanmedian(R); R[(R > 1.4 * m) | (R < .6 * m)] = np.nan; r = np.nanmedian(R, 0); r = np.where(np.isnan(r), np.nanmedian(r), r); r = np.real(np.fft.ifft(np.fft.fft(r) * (np.abs(np.fft.fftfreq(A, 1 / A)) < 8)))
        a = lambda P: (lambda q: (q @ T, (q - (q @ T)[:, None] * T)))(P - J)
        o = bpy.data.objects[f"orochi{lod}_Testa_{i}"]; V = leggi(o); ax, q = a(V); rr = np.linalg.norm(q, axis=1); th = np.arctan2(q @ Y, q @ X) % (2 * np.pi); B = (ax < SU) & (rr < 3.6); base = np.interp(th, np.linspace(0, 2 * np.pi, A + 1), np.r_[r, r[0]])
        lib = np.clip(ax[B], 0, None); orlo = np.array([np.median(rr[B & (ax < .5) & (np.abs(np.angle(np.exp(1j * (th - u)))) < .3)]) if (B & (ax < .5) & (np.abs(np.angle(np.exp(1j * (th - u)))) < .3)).any() else np.nan for u in np.linspace(0, 2 * np.pi, A, endpoint=False)]); orlo = np.where(np.isnan(orlo), np.nanmedian(orlo), orlo); mio = np.interp(th, np.linspace(0, 2 * np.pi, A + 1), np.r_[orlo, orlo[0]])
        w = st(SU, .2, lib); nr = rr[B] * (1 + (base[B] / mio[B] - 1) * w) + (.05 - .11 * st(.35, 0, lib)) * w; d = q[B] / rr[B][:, None]; nax = ax[B] - GIU * (1 - lib / SU)
        V2 = V.copy(); V2[B] = J + T * nax[:, None] + d * nr[:, None]; scrivi(o, V2); o.data.polygons.foreach_set("use_smooth", np.ones(len(o.data.polygons), bool))
        nn = np.array([v.normal for v in o.data.vertices]); I = np.nonzero(B)[0]; k = st(3.6, .9, lib)
        for j, x, ww in zip(I, V2[I], k):
            if ww > 0: n = pf[sotto].find_nearest(Vector(J + (x - J) - T * max(0, (x - J) @ T + .6)))[1]; n = np.array(n) if n else nn[j]; n = n if n @ (x - J - T * ((x - J) @ T)) > 0 else nn[j]; z = nn[j] * (1 - ww) + n * ww; nn[j] = z / np.linalg.norm(z)
        o.data.normals_split_custom_set_from_vertices(nn.tolist())
        P = ini[sotto]; ax, q = a(P); rr = np.linalg.norm(q, axis=1); S = (ax > -1.0) & (ax < 1.6) & (rr < 3.4); giu[sotto][S] = P[S] - q[S] * (.35 * st(-1.0, -.5, ax[S]))[:, None] - T * (np.clip(ax[S], 0, None) * .8)[:, None]
        lod or print("GIUNTO", i, "raggio collo", r.min().round(2), r.max().round(2), "orlo prima", orlo.min().round(2), orlo.max().round(2), "vertici", B.sum(), S.sum())
    for n, v in giu.items(): scrivi(bpy.data.objects[n], v)
bpy.ops.wm.save_mainfile()
