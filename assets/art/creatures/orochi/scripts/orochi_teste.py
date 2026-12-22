"""Monta sugli otto colli dell'Orochi la testa nuova (base Hunyuan a parte), con il suo tratto di collo a scaglie.

La base intera aveva sette colli: la seconda testa era un moncone fuso al terzo collo. Qui si tolgono le teste vecchie, il collo della testa nuova
si stende lungo tutto il collo, dal muschio alla testa: i colli corti sono un pezzo solo, i quattro lunghi hanno sotto un secondo tratto della stessa
pelle. Del collo vecchio resta solo il colletto di muschio alla base, che si chiude sotto le scaglie.
Uso: python orochi_teste.py corpo.blend testa.blend uscita.blend curve.json   (con il modulo bpy)
"""
import bpy, sys, json, math, numpy as np
from mathutils import Vector
from scipy.interpolate import CubicSpline
from mathutils.bvhtree import BVHTree
CORPO, TESTA, OUT, CJ = sys.argv[-4:]
GIU = 1.98; S = 6.0; B = np.array([0, -.09, .50]); C = np.array([0, 1.049, .281]); N = np.array([0, .891, -.455]); T0 = .13
v3 = lambda *a: np.array(a, float); uni = lambda v: v / np.linalg.norm(v); st = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1))
# asse vecchio di ogni collo, dal corpo al muso; J = indice del punto di taglio
COLLI = [
 dict(ax=[(-2.8,-25.9,12),(-3.3,-26.8,13.4),(-3.7,-27.9,14.9),(-4.1,-29.5,16.2),(-4.5,-31.1,16.4),(-5.6,-36.3,16.2)], J=2, H=(-4.5,-31.0,16.9), f=(-1.1,-5.2,-.5)),
 dict(ax=None, base=(-4.7,-23.0,9.6), H=(-5.6,-29.6,21.0), f=(-.9,-5.5,-.5)),
 dict(ax=[(-3.3,-21.6,14),(-3.9,-23.0,18),(-4.2,-23.8,20.7),(-4.4,-25,23),(-4.65,-27,24),(-5,-31.1,25.2)], extra=[(-4.65,-29,24),(-4.6,-31,22),(-4.7,-35.4,20.4)], J=2, H=(-4.7,-27.3,25.0), f=(-.6,-5.5,-.3)),
 dict(ax=[(-2.4,-19.6,14),(-2.8,-20.4,21.4),(-2.65,-20.15,23.8),(-2.4,-20.5,25.2),(-2.0,-21.4,27.5),(-1.7,-23.5,28.3),(-.7,-26.3,29.2)], J=2, H=(-1.9,-22.6,28.6), f=(.8,-5.3,-.4)),
 dict(ax=[(4.6,-16.6,14),(5.1,-16.5,20.4),(5.8,-15.75,25),(6.2,-15.9,26.4),(7,-17,28.2),(8,-19.2,28.3),(9.9,-22.9,28)], J=1, H=(7.6,-18.2,28.9), f=(2.6,-4.8,-.5)),
 dict(ax=[(6.0,-13,15),(6.5,-12.5,18.5),(7,-12.2,21.7),(7.9,-11.4,23.8),(9.6,-9.7,25),(11,-8.4,26.4)], J=2, H=(9.6,-10.0,26.0), f=(5.2,3.2,-.4)),
 dict(ax=[(6.6,-11.3,15),(7.0,-9.8,18.3),(7.9,-8.5,20.4),(9.4,-7.3,21.2),(10.6,-7.2,22),(13.6,-4.4,21.7)], J=2, H=(10.6,-7.0,21.7), f=(4.4,3.8,-.5)),
 dict(ax=[(7.2,-11.4,14),(8.4,-10.9,14.8),(9.2,-10.2,15.7),(10.3,-9.2,16.5),(12,-7.8,16.7),(15.7,-4.6,16.5)], J=2, H=(11.9,-7.9,17.1), f=(4.6,3.9,-.5)),
]
def hermite(p0, t0, p1, t1, n=200):
    u = np.linspace(0, 1, n)[:, None]; L = np.linalg.norm(p1 - p0) * 1.15; a, b, c, d = 2*u**3-3*u**2+1, u**3-2*u**2+u, -2*u**3+3*u**2, u**3-u**2
    P = a*p0 + b*uni(t0)*L + c*p1 + d*uni(t1)*L; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; g = np.gradient(P, axis=0); return P, g / np.linalg.norm(g, axis=1)[:, None], s
AP, AT, AS = hermite(C, -N, B, v3(0, -1, 0)); T = AS[-1]                      # asse della testa nuova: 0 = taglio, T = base del cranio
def dritto(V):
    """coordinate (destra, dorso, t) lungo l'asse; davanti alla base del cranio t prosegue rigido"""
    o = np.zeros_like(V); av = V[:, 1] < B[1]; o[av] = np.c_[V[av, 0], V[av, 2] - B[2], T + (B[1] - V[av, 1])]
    I = np.nonzero(~av)[0]; k = ((V[I, None] - AP[None]) ** 2).sum(-1).argmin(1); P, Tt = AP[k], AT[k]; D = np.cross(np.array([1., 0, 0]), Tt) * 1.0; D *= np.sign(D[:, 2:3]); q = V[I] - P
    o[I] = np.c_[q[:, 0], (q * D).sum(1), AS[k] + (q * Tt).sum(1)]; return o
def nuvola(o): return np.array([o.matrix_world @ v.co for v in o.data.vertices])
bpy.ops.wm.open_mainfile(filepath=CORPO); corpi = {o.name: o for o in bpy.data.objects if o.type == "MESH" and "_Testa" not in o.name}
with bpy.data.libraries.load(TESTA) as (a, b): b.objects = [n for n in a.objects if n.startswith("orochi_testa")]
occ = [o for o in b.objects if o and "_Occhio_" in o.name]; teste = {o.name: o for o in b.objects if o and "_Occhio_" not in o.name}
for o in teste.values():                                      # ogni testa si porta i suoi occhi, con il loro materiale
    [bpy.context.collection.objects.link(o)] if o.name not in bpy.context.collection.objects else None; dup = []
    for q in occ: d = q.copy(); d.data = q.data.copy(); bpy.context.collection.objects.link(d); dup.append(d)
    with bpy.context.temp_override(active_object=o, object=o, selected_objects=dup + [o], selected_editable_objects=dup + [o]): bpy.ops.object.join()
print("TESTE", list(teste), "T", round(T, 3)); full = corpi["orochi"]; VF = nuvola(full); tree = BVHTree.FromPolygons([Vector(p) for p in VF], [p.vertices[:] for p in full.data.polygons]); curve = []
# segmenti dell'asse vecchio, con etichetta sopra/sotto il taglio
seg = []
for i, c in enumerate(COLLI):
    if c["ax"]:
        A = [v3(*p) for p in c["ax"]]
        for j in range(len(A) - 1): seg.append((A[j], A[j + 1], i, j >= c["J"]))
        X = [v3(*p) for p in c.get("extra", [])]
        for j in range(len(X) - 1): seg.append((X[j], X[j + 1], i, True))
def dist(V, a, b): h = np.clip(((V - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1); return np.linalg.norm(V - a - h[:, None] * (b - a), axis=1)
def raggio(J, Tj, R, D, giu):
    """sezione del collo vecchio attorno all'asse: raggio per angolo (0 = dorso)"""
    out = []
    for th in np.linspace(0, 2 * math.pi, 72, endpoint=False):
        d = Vector(D * math.cos(th) + R * math.sin(th)); r = [x for g in (0, .3, .6) for x in [tree.ray_cast(Vector(J - Tj * g), d, 5)[3]] if x]; out.append(np.median(r) if r else np.nan)
    o = np.array(out); m = np.nanmedian(o); o = np.where(np.isnan(o) | (o > 1.35 * m) | (o < .7 * m), m, o); return np.real(np.fft.ifft(np.fft.fft(o) * (np.abs(np.fft.fftfreq(72, 1 / 72)) < 6)))
def posa(src, nome, P, Tt, s, fwd, L0, L1, t_da, t_a, rag=None, stretch=1.0, rag_a=None, profilo=None):
    """copia src, tiene t in [t_da, t_a] e la stende sulla curva"""
    o = src.copy(); o.data = src.data.copy(); o.name = o.data.name = nome; bpy.context.collection.objects.link(o); V = dritto(nuvola(src)); o.matrix_world.identity(); o.parent = None; o.data.vertices.foreach_set("co", V.astype(np.float32).ravel()); o.data.update()
    import bmesh; bm = bmesh.new(); bm.from_mesh(o.data)
    for z, n in ((t_da, -1), (t_a, 1)):
        if z is not None: bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, z), plane_no=(0, 0, n), clear_outer=True)
    bm.to_mesh(o.data); bm.free(); V = np.array([v.co for v in o.data.vertices]); t = V[:, 2]; a = (t - t_da) * S * stretch; Lt = s[-1]; q = np.clip(a, 0, Lt); R0 = uni(np.cross(fwd, v3(0, 0, 1)))
    c = np.stack([np.interp(q, s, P[:, j]) for j in range(3)], 1); tt = np.stack([np.interp(q, s, Tt[:, j]) for j in range(3)], 1); tt /= np.linalg.norm(tt, axis=1)[:, None]; R = R0 - tt * (tt @ R0)[:, None]; R /= np.linalg.norm(R, axis=1)[:, None]; D = np.cross(R, tt)
    x, y = V[:, 0] * S, V[:, 1] * S; rr = np.hypot(x, y); th = np.arctan2(x, y); ex = np.where(a > Lt, (t - t_da) * S - Lt / stretch, 0)
    for g, lato in ((rag, a), (rag_a, (t_a - t) * S * stretch if t_a is not None else None)):
        if g is None: continue
        w = st(2.6, .1, lato); ro = np.interp(th % (2 * math.pi), np.linspace(0, 2 * math.pi, 73), np.r_[g, g[0]]) + .05
        kb = (lato < .25); mio = np.array([np.median(rr[kb & (np.abs(np.angle(np.exp(1j * (th - h)))) < .35)]) if (kb & (np.abs(np.angle(np.exp(1j * (th - h)))) < .35)).any() else np.nan for h in np.linspace(0, 2 * math.pi, 24, endpoint=False)]); mio = np.where(np.isnan(mio), np.nanmedian(mio), mio)
        k = ro / np.interp(th % (2 * math.pi), np.linspace(0, 2 * math.pi, 25), np.r_[mio, mio[0]]); f = 1 + (k - 1) * w; x, y, rr = x * f, y * f, rr * f
    if profilo is not None:                                      # tratto basso: rastremazione continua dalla base al giunto, senza strozzature
        nb = 24; bi = np.clip(a / Lt * nb, 0, nb - 1e-6); m_ = np.array([np.median(rr[bi.astype(int) == j]) if (bi.astype(int) == j).any() else np.nan for j in range(nb)]); m_ = np.interp(np.arange(nb), np.nonzero(~np.isnan(m_))[0], m_[~np.isnan(m_)]); m_ = np.convolve(np.pad(m_, 2, mode="edge"), np.ones(5) / 5, "valid")
        f = np.interp(a / Lt, [0, 1], profilo) / np.interp(bi, np.arange(nb) + .5, m_); x, y = x * f, y * f
    W = c + R * x[:, None] + D * y[:, None] + tt * ex[:, None]; o.data.vertices.foreach_set("co", W.astype(np.float32).ravel()); o.data.update()
    for p in o.data.polygons: p.use_smooth = True
    return o
for lod in ("", "_LOD1", "_LOD2"):
    corpo, src = corpi["orochi" + lod], teste["orochi_testa" + lod]; V = nuvola(corpo); D_ = np.stack([dist(V, a, b) for a, b, _, _ in seg]); k = D_.argmin(0); sopra = np.array([x[3] for x in seg])[k] & (D_.min(0) < 5.5) & ((V[:, 2] > 13.5) | (V[:, 2] > 10) & (V[:, 1] < -29)); nuovi = []; brici = []; via = sopra.copy()
    for i, c in enumerate(COLLI):
        f = uni(v3(*c["f"])); H = v3(*c["H"]); R0 = uni(np.cross(f, v3(0, 0, 1))); g2 = None
        if c["ax"]:
            A = [v3(*p) for p in c["ax"]]; j = c["J"]; J = A[j]; Tj = uni(uni(A[j] - A[j - 1]) + uni(A[j + 1] - A[j])); P, Tt, s = hermite(J, Tj, H, f); base = A[0]; u0 = uni(A[1] - A[0])
            Q = np.array([base - u0 * (2.8 if i in (0, 7) else 1.6)] + A[:j] + ([(A[j - 1] + J) / 2] if j == 1 else []) + [P[60], P[125], P[199]]); w = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; P = CubicSpline(w, Q, bc_type=((1, u0), (1, uni(f))))(np.linspace(0, w[-1], 400))
            mio = np.array([x[2] for x in seg])[k] == i; q = V - base; alt = q @ u0; tra = q - alt[:, None] * u0; r = np.linalg.norm(tra, axis=1); an = np.arctan2(tra[:, 0], tra[:, 1]); cima = 1.35 + .45 * np.sin(an * 3 + i) + .25 * np.sin(an * 7 + 2 * i)   # orlo di muschio irregolare
            via |= mio & (alt > cima) & (D_.min(0) < 4.6); I = np.nonzero(mio & (alt > -.6) & (alt <= cima) & (r < 4))[0]; w = st(-.6, 1, (alt - cima)[I] + .55); V[I] -= tra[I] * (w * np.clip(1 - 1.55 / np.maximum(r[I], 1e-6), 0, 1))[:, None]
        else:
            J = v3(*c["base"]) - uni(v3(-.12, -.25, 1)) * 1.6; P = hermite(J, v3(-.12, -.25, 1), H, f)[0]
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; Tt = np.gradient(P, axis=0); Tt /= np.linalg.norm(Tt, axis=1)[:, None]; nat = (T - T0) * S; intero = P; largo = np.full(72, 2.15); g = np.full(72, 1.78); manica = s[-1] > nat * 1.5
        if manica:
            stre = max(1.3, s[-1] / (nat * 1.80)); m = s >= s[-1] - nat * stre; ps, ts, ss = P[~m], Tt[~m], s[~m]; n = int(np.searchsorted(s[m] - s[m][0], .25)) + 1; ps = np.r_[ps, P[m][:n]]; ts = np.r_[ts, Tt[m][:n]]; ss = np.r_[ss, s[m][:n]]; ta = T0 + ss[-1] / S / stre; assert ta < T * .90, (i, ta)
            nuovi.append(posa(src, f"orochi{lod}_Collo_{i + 1}", ps, ts, ss, f, 0, 0, T0, ta, None, stre, None, (2.45, GIU))); P, Tt, s = P[m], Tt[m], s[m] - s[m][0]; t0 = T0; J = P[0]; g = np.full(72, GIU)
        else: stre = max(1.0, s[-1] / nat); t0 = T - s[-1] / S / stre; g = largo
        o = posa(src, f"orochi{lod}_Testa_{i + 1}", P, Tt, s, f, 0, 0, t0, None, g, stre); nuovi.append(o); lod or print("COLLO", i, "lungo", s[-1].round(2), "stretch", round(stre, 2), "t0", round(t0, 3), "raggio", g.min().round(2), g.max().round(2))
        if not lod: curve.append(dict(J=J.tolist(), P=P[::10].tolist(), T=Tt[::10].tolist(), s=s[::10].tolist(), intero=intero[::10].tolist(), manica=bool(manica), f=f.tolist(), t0=t0, stretch=stre, ax=c["ax"], j=c.get("J"), H=H.tolist()))
    corpo.data.vertices.foreach_set("co", np.array([corpo.matrix_world.inverted() @ Vector(p) for p in V], np.float32).ravel()); import bmesh; bm = bmesh.new(); bm.from_mesh(corpo.data); [w.__setattr__('tag', False) for w in bm.verts]; bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[x] for x in np.nonzero(via)[0]], context="VERTS"); visti = set()
    for v0 in list(bm.verts):                                    # briciole delle teste vecchie rimaste staccate
        if v0 in visti: continue
        pila, isola = [v0], {v0}
        while pila:
            for e in pila.pop().link_edges:
                for w in e.verts:
                    if w not in isola: isola.add(w); pila.append(w)
        visti |= isola
        if len(isola) < 400 and min((corpo.matrix_world @ w.co).z for w in isola) > 10 and max(min(dist(np.array([corpo.matrix_world @ w.co]), a, b)[0] for a, b, _, su in seg if su) for w in list(isola)[:6]) < 5.5: brici.append(len(isola)); [w.__setattr__("tag", True) for w in isola]
    bmesh.ops.delete(bm, geom=[w for w in bm.verts if w.tag], context="VERTS"); print("briciole", brici)
    bm.to_mesh(corpo.data); bm.free(); corpo.data.update(); print("LOD", lod, "corpo", len(corpo.data.polygons), "teste", sum(len(p.vertices) - 2 for o in nuovi for p in o.data.polygons))
for o in teste.values(): bpy.data.objects.remove(o)
json.dump(dict(S=S, T=T, T0=T0, AP=AP[::4].tolist(), colli=curve), open(CJ, "w")); bpy.ops.wm.save_as_mainfile(filepath=OUT)
