# Panni stesi: stoffa simulata qui (nessun credito), orli, mollette e corda ritorta. Superficie 3 = M_HP_HouseCloth (storybook_cloth.gdshader nel gioco).
# UV della stoffa: u = (disegno + x in metri/2.4 + 0.5)/4 con disegno 0 tinta unita, 1 righe, 2 quadri, 3 fasce; v = metri sotto la corda/2 (peso del vento).
import numpy as np
from mathutils.geometry import delaunay_2d_cdt
LINEN_ = {}                                                                                        # un capo si simula una volta sola: i livelli di dettaglio leggono la stessa forma
def _outline(poly, s):
    """Bordo del cartamodello diviso in passi di lunghezza s."""
    out = []
    for a, b in zip(poly, poly[1:]+poly[:1]): a, b = np.array(a, float), np.array(b, float); m = max(1, round(np.linalg.norm(b-a)/s)); out += [a+(b-a)*i/m for i in range(m)]
    return np.array(out)
def _inside(p, B):
    x, z = p[:, 0:1], p[:, 1:2]; a, b = B, np.roll(B, -1, 0); hit = ((a[:, 1] > z) != (b[:, 1] > z)) & (x < (b[:, 0]-a[:, 0])*(z-a[:, 1])/np.where(b[:, 1] == a[:, 1], 1e-9, b[:, 1]-a[:, 1])+a[:, 0]); return hit.sum(1) % 2 == 1
def _pattern_mesh(poly, s, hem=.028):
    """Triangola un cartamodello: bordo, riga dell'orlo e interno a passo s. Restituisce punti, triangoli e quanti punti stanno sul bordo."""
    B = _outline(poly, s); D = np.roll(B, -1, 0)-np.roll(B, 1, 0); N = np.stack([-D[:, 1], D[:, 0]], 1); N /= np.maximum(1e-9, np.linalg.norm(N, axis=1))[:, None]; area = np.sum(B[:, 0]*np.roll(B[:, 1], -1)-np.roll(B[:, 0], -1)*B[:, 1]); H = B+N*hem*(1 if area > 0 else -1)
    lo, hi = B.min(0), B.max(0); g = np.array([(x+(s*.5 if j % 2 else 0), z) for j, z in enumerate(np.arange(lo[1]+s*.5, hi[1], s*.87)) for x in np.arange(lo[0]+s*.25, hi[0], s)]).reshape(-1, 2)
    far = lambda p, q, d: np.min(np.linalg.norm(p[:, None]-q[None], axis=2), 1) > d
    if len(g): g = g[_inside(g, B)]
    if len(g): g = g[far(g, B, s*.55 if hem <= 0 else hem+s*.45)]
    P = B
    if hem > 0: H = H[_inside(H, B) & far(H, B, hem*.7)]; P = np.concatenate([P, H])
    if len(g): P = np.concatenate([P, g])
    n = len(B); vs, _, fs, *_ = delaunay_2d_cdt([Vector((float(p[0]), float(p[1]))) for p in P], [(i, (i+1) % n) for i in range(n)], [], 1, 1e-5)
    return np.array([(v.x, v.y) for v in vs]), np.array([f if (vs[f[1]]-vs[f[0]]).cross(vs[f[2]]-vs[f[0]]) > 0 else f[::-1] for f in fs]), n
def _drape(poly, pins, two, sewn, sd, breeze=1.5, bend=.40, steps=130, its=44):
    """Lascia cadere la stoffa: distanze costanti fra i punti, peso, un filo d'aria. pins(x, z) -> posizione fissa o None; sewn(x, z) -> cucito fra davanti e dietro."""
    q, T, nb = _pattern_mesh(poly, .042); n = len(q); rng = np.random.default_rng(sd); E = np.unique(np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), axis=1), axis=0)
    opp = {}; [opp.setdefault(tuple(sorted((t[i], t[(i+1) % 3]))), []).append(t[(i+2) % 3]) for t in T.tolist() for i in range(3)]; X = np.array([v for v in opp.values() if len(v) == 2]).reshape(-1, 2)
    rest = lambda e: np.linalg.norm(q[e[:, 0]]-q[e[:, 1]], axis=1); ly = 2 if two else 1; C_ = np.concatenate([np.concatenate([E, X])+n*k for k in range(ly)]); L_ = np.tile(np.concatenate([rest(E), rest(X)]), ly); W_ = np.tile(np.concatenate([np.ones(len(E)), np.full(len(X), bend)]), ly)
    if two: sw = np.array([i for i in range(n) if i < nb and sewn(*q[i])], int); C_ = np.concatenate([C_, np.stack([sw, sw+n], 1)]); L_ = np.concatenate([L_, np.full(len(sw), .004)]); W_ = np.concatenate([W_, np.ones(len(sw))])
    k1, k2 = rng.uniform(0, 6, 2); wav = .022*np.sin(q[:, 0]*24+k1+.6*np.sin(q[:, 1]*3))+.012*np.sin(q[:, 0]*43+k2+q[:, 1]*3)+rng.normal(0, .002, n); P = np.concatenate([np.stack([q[:, 0], wav+(-.008 if k == 0 else .008)*(ly-1), q[:, 1]], 1) for k in range(ly)]); fx = [(i+n*k, p) for i in range(n) for p in (pins(*q[i]),) if p is not None for k in range(ly)]; fi = np.array([a for a, _ in fx], int); fp = np.array([b for _, b in fx], float)
    if two: fp[fi >= n] += (0, .010, 0); fp[fi < n] -= (0, .010, 0)
    free = np.ones(len(P)); free[fi] = 0; V = np.zeros_like(P); a, b = C_[:, 0], C_[:, 1]; val = np.bincount(np.concatenate([a, b]), minlength=len(P)).astype(float); dt = 1/40; ab = np.concatenate([a, b])
    for st in range(steps):
        gust = breeze*(.6+.4*math.sin(st*.09+k1))*(1+.8*np.sin(P[:, 0]*5+st*.05+k2)); V[:, 2] -= 9.8*dt; V[:, 1] += gust*dt; V *= .965; O = P.copy(); P = P+V*dt*free[:, None]; P[fi] = fp
        for _ in range(its):
            d = P[b]-P[a]; l = np.maximum(1e-7, np.linalg.norm(d, axis=1)); wa, wb = free[a], free[b]; c = (W_*(l-L_)/l/np.maximum(1e-9, wa+wb))[:, None]*d; mv = np.concatenate([c*wa[:, None], -c*wb[:, None]]); P += np.stack([np.bincount(ab, mv[:, j], len(P)) for j in range(3)], 1)/val[:, None]*1.7
            if two: gap = np.maximum(0, .009-(P[n:, 1]-P[:n, 1])); gap[sw] = 0; P[n:, 1] += gap*.5*free[n:]; P[:n, 1] -= gap*.5*free[:n]
            P[fi] = fp
        V = (P-O)/dt
    A = np.zeros(len(P)); m_ = np.bincount(np.concatenate([E[:, 0], E[:, 1]]), minlength=n).astype(float); near = lambda f: (np.bincount(np.concatenate([E[:, 0], E[:, 1]]), np.concatenate([f[E[:, 1]], f[E[:, 0]]]), n)/m_)
    for k in range(ly):                                                                           # ombra nelle pieghe: quanto un punto sta indietro rispetto a chi gli sta attorno
        y = P[n*k:n*(k+1), 1]; f = y.copy()
        for _ in range(9): f = near(f)
        A[n*k:n*(k+1)] = (y-f)*(-1 if k else 1)
    return q, T, P, A, n, nb
def _sample(q, T, p):
    """Triangolo e pesi del punto p nel cartamodello fitto."""
    a, b, c = q[T[:, 0]], q[T[:, 1]], q[T[:, 2]]; d = (b[:, 0]-a[:, 0])*(c[:, 1]-a[:, 1])-(c[:, 0]-a[:, 0])*(b[:, 1]-a[:, 1]); u = ((p[0]-a[:, 0])*(c[:, 1]-a[:, 1])-(c[:, 0]-a[:, 0])*(p[1]-a[:, 1]))/d; v = ((b[:, 0]-a[:, 0])*(p[1]-a[:, 1])-(p[0]-a[:, 0])*(b[:, 1]-a[:, 1]))/d; w = np.stack([1-u-v, u, v], 1); i = int(np.argmax(w.min(1))); w = np.clip(w[i], 0, 1); return T[i], w/w.sum()
def capo(kind, w, h):
    """Cartamodello, doppio strato, cuciture e mollette (x, z del cartamodello) di un capo largo w e alto h."""
    top = lambda z: z > -.001
    if kind == 'lenzuolo': return [(-w/2, 0), (-w/2, -h), (w/2, -h), (w/2, 0)], True, lambda x, z: top(z), (-.42*w, 0., .42*w), True
    if kind == 'telo': return [(-w/2, 0), (-w/2, -h), (w/2, -h), (w/2, 0)], False, None, (-.46*w, .46*w) if w < .6 else (-.47*w, 0., .47*w), False
    if kind == 'camicia': a = w*.36; return [(-a*.42, 0), (-a, -.05), (-a-.36, -.40), (-a-.25, -.52), (-a-.02, -.27), (-a*1.06, -h), (a*1.06, -h), (a+.02, -.27), (a+.25, -.52), (a+.36, -.40), (a, -.05), (a*.42, 0), (a*.2, -.05), (-a*.2, -.05)], True, lambda x, z: z > -h+.01 and not (abs(x) < a*.4 and z > -.06) and not (abs(x) > a+.24 and z < -.39), (-a*.62, a*.62), False
    if kind == 'camicia_orlo': a = w*.36; return [(-a*1.06, 0), (-a, -h+.27), (-a-.14, -h+.10), (-a-.40, -h+.36), (-a-.48, -h+.24), (-a-.10, -h-.05), (-a*.42, -h), (-a*.2, -h+.05), (a*.2, -h+.05), (a*.42, -h), (a+.10, -h-.05), (a+.48, -h+.24), (a+.40, -h+.36), (a+.14, -h+.10), (a, -h+.27), (a*1.06, 0)], True, lambda x, z: z < -.01 and not (abs(x) < a*.4) and not (abs(x) > a+.38), (-a*.9, a*.9), False
    if kind == 'brache': a = w*.32; return [(-a, 0), (-a*1.12, -.28), (-a*1.05, -h), (-a*.28, -h), (-a*.06, -.32), (a*.06, -.32), (a*.28, -h), (a*1.05, -h), (a*1.12, -.28), (a, 0)], True, lambda x, z: -h+.01 < z < -.001, (-a*.9, a*.9), False
    if kind == 'veste': a = w*.26; return [(-a*.8, 0), (-a, -.22), (-a*.86, -.40), (-w/2, -h), (0, -h-.03), (w/2, -h), (a*.86, -.40), (a, -.22), (a*.8, 0), (a*.45, 0), (a*.3, -.12), (-a*.3, -.12), (-a*.45, 0)], True, lambda x, z: z > -h+.01 and not (abs(x) < a*.5 and z > -.13), (-a*.62, a*.62), False
    if kind == 'grembiule': return [(-w*.22, 0), (-w*.24, -.26), (-w/2, -.32), (-w*.5, -h+.10), (-w*.38, -h), (w*.38, -h), (w*.5, -h+.10), (w/2, -.32), (w*.24, -.26), (w*.22, 0)], False, None, (-w*.2, w*.2), False
    if kind == 'calza': return [(-.055, 0), (-.05, -h*.62), (-.07, -h*.80), (-.05, -h), (.03, -h*.98), (.14, -h*.93), (.15, -h*.83), (.055, -h*.70), (.055, 0)], True, lambda x, z: z < -.001, (0.,), False
def garment(mb, R, kind, w, h, col, dis=0, trim=None, z=lambda x: 0., drop0=0.):
    """Un capo appeso alla corda z(x), davanti verso -Y: pieghe simulate, orlo cucito, tinta stinta dal sole. drop0 = quanto pende gia' la corda."""
    sd = R.randrange(10**6); poly, two, sewn, pegs, over = capo(kind, w, h); key = (kind, round(w, 3), round(h, 3), sd); sl = .80 if over else .955
    def pins(x, zz):
        if zz < -.0275: return None
        if over: return (x*sl, .016*math.sin(x*26+sd % 7)+.008*math.sin(x*47+sd % 5), z(x*sl)) if zz > -.001 else None
        k = min(pegs, key=lambda p: abs(p-x)); return (k*sl+(x-k), 0, z(k*sl)-.012+zz) if abs(k-x) < .032 else None
    if key not in LINEN_: LINEN_[key] = _drape(poly, pins, two, sewn or (lambda x, zz: False), sd % 9973, bend=.16 if over else .40)
    q, T, P, A, n, nb = LINEN_[key]; c = np.array(hx(col)); t_ = np.array(hx(trim)) if trim else c*.72; hem = .028
    if C.lod: q2, T2, _ = _pattern_mesh(poly, L3(0, .095, .24), 0 if C.lod == 2 else hem); S = [_sample(q, T, p) for p in q2]; I = np.array([i for i, _ in S]); K = np.array([k for _, k in S]); G = lambda F, k: (F[I+n*k].T*K.T).sum(1).T if F.ndim > 1 else (F[I+n*k]*K).sum(1)
    else: q2, T2 = q, T; G = lambda F, k: F[n*k:n*(k+1)]
    B = _outline(poly, .02); edge = np.min(np.linalg.norm(q2[:, None]-B[None], axis=2), 1); old = getattr(mb, 't', None); mb.t = None
    for k in range(2 if two else 1):
        Q, a = G(P, k), G(A, k); rec = np.clip(a/.013, -1, 1); sh = .95-.38*np.clip(rec, 0, 1)+.10*np.clip(-rec, 0, 1)
        fade = np.array([n3((p[0]*2.2+sd % 97, p[1]*2.2, k), 1.) for p in q2])*.16; cs = [tuple(np.clip((t_ if e < hem*.6 and C.lod < 2 else c)*(s_+f_)*(1-.05*min(1, -p[1]/h)), 0, 1)) for e, s_, f_, p in zip(edge, sh, fade, q2)]
        us = [((dis+min(.99, max(.01, p[0]/2.4+.5)))/4, max(0, min(1, -p[1]/2))) for p in q2]; F = [tuple(int(i) for i in f) for f in T2]; mb.add([Vector(p) for p in Q.tolist()], F if k == 0 else [f[::-1] for f in F], us, cs, mat=3)
    mb.t = old
    if C.lod < 2:
        for p in pegs: peg(mb, R, p*sl, z(p*sl))
def peg(mb, R, x, z):
    """Molletta di legno spaccato: due ganasce e il giro di filo che le stringe."""
    with put(mb, x, 0, z, R.uniform(-5, 5), R.uniform(-9, 9), 0), tint(mb, R.choice(('#C9A06A', '#B98A55', '#D2B07C'))):
        for sg in (-1, 1): plank(mb, R, (0, sg*.017, .006), (.021, .011, .098), Matrix.Rotation(math.radians(sg*4), 4, 'X'), long=2, bev=.003)
    if C.lod == 0:
        with put(mb, x, 0, z+.030): lathe(mb, [(.021, -.006, .7), (.025, 0, 1.), (.021, .006, .7)], IRON, n=6)
def linen_line(L, items, sag_=.055):
    """Panni stesi fra due appoggi: corda ritorta a x = -L/2 e +L/2, quota 0 = punto di attacco. items: (capo, larghezza, altezza, colore, disegno, orlo)."""
    def go(R):
        mb = MB(); s_ = L*sag_; z = lambda x: -s_*(1-(2*x/L)**2); m = L3(28, 12, 6); cord(mb, [Vector((-L/2+L*i/m, 0, z(-L/2+L*i/m))) for i in range(m+1)], L3(.0172, .016, .02))
        for sg in (-1, 1):
            with put(mb, sg*L/2, 0, 0, 90): lathe(mb, [(.03, -.05, .7), (.045, -.03, 1), (.05, .05, 1), (0, .05, 1)], IRON, n=L3(10, 6, 5))
            if C.lod < 2: a = Vector((sg*(L/2-.05), 0, z(L/2-.05))); cord(mb, [a+Vector((-sg*.012*i, .026*math.cos(i*1.25), .026*math.sin(i*1.25))) for i in range(L3(16, 6, 0))], .009); cord(mb, [a+Vector((-sg*.15, .02, 0)), a+Vector((-sg*.17, .03, -.09)), a+Vector((-sg*.15, .02, -.20))], .008)
        tot = sum(i[1] for i in items); gap = (L-1.0-tot)/(len(items)-1); x = -L/2+.5
        for kind, w, h, col, dis, trim in items:
            c = x+w/2; garm = lambda dx, *k: None
            with put(mb, c, 0, 0):
                if kind == 'calze':
                    for q in (-.10, .10):
                        with put(mb, q, 0, 0): garment(mb, R, 'calza', .2, h*(1 if q < 0 else .94), col, dis, trim, lambda t, q=q: z(c+q+t))
                else: garment(mb, R, kind, w, h, col, dis, trim, lambda t: z(c+t))
            x += w+gap
        blade(mb, R, (0, 0, -s_-.004), .002, .001, 0, 0, 1, .5)                                   # un filo minuscolo: il materiale dell'erba deve esserci in ogni pezzo
        return mb, []
    return go
LINEN = {"clothesline_6": linen_line(6, (('lenzuolo', .95, 1.05, '#F1E7D2', 0, '#D8C7A6'), ('camicia', .78, .80, '#B9583F', 0, '#8E3F2C'), ('telo', .62, .86, '#6F9DAE', 3, None), ('calze', .34, .44, '#D9A441', 1, None), ('brache', .74, .92, '#7E8F6A', 0, None), ('grembiule', .66, .84, '#EADCC0', 1, '#B5533A'))),
         "clothesline_10": linen_line(10, (('telo', .66, .95, '#C97A8E', 2, None), ('camicia_orlo', 1.0, .78, '#EFE3CA', 0, '#CDB890'), ('lenzuolo', 1.25, 1.12, '#5F86A0', 3, '#3F6078'), ('calze', .34, .46, '#B5533A', 0, None), ('veste', .86, 1.08, '#E2B65F', 0, '#B98436'), ('brache', .74, .94, '#8A6E5A', 0, None), ('telo', .50, .70, '#F1E7D2', 1, None), ('camicia', .78, .80, '#8FA97A', 2, '#66805A'), ('lenzuolo', 1.05, 1.0, '#F1E7D2', 2, '#D8C7A6'), ('grembiule', .66, .86, '#8C7AB8', 0, '#EADCC0'))) }
def marsh_laundry(R):
    """Panni ad asciugare fra due pali piantati nella palude, 4 m: tela, verde acqua e ruggine."""
    mb = MB(); z = lambda x: 2.17-.22*(1-(x/1.9)**2); m = L3(16, 8, 4)
    for x in (-1.95, 1.95): pile(mb, R, x, 0, -.5, 2.35, .07, .10, 2.15)
    cord(mb, [Vector((-1.9+3.8*i/m, 0, z(-1.9+3.8*i/m))) for i in range(m+1)], L3(.0175, .017, .022))
    for x, k, w, h, c, d, t in ((-1.28, 'telo', .58, .86, '#E2D6B8', 1, None), (-.50, 'camicia', .74, .78, '#5E9C8C', 0, '#3F766A'), (.36, 'brache', .70, .90, '#A98A62', 0, None), (1.0, 'telo', .46, .92, '#C0553A', 3, None), (1.52, 'calza', .2, .44, '#7C97A0', 1, None)):
        with put(mb, x, 0, 0): garment(mb, R, k, w, h, c, d, t, lambda q, x=x: z(x+q))
    blade(mb, R, (-1.95, 0, 0), .2, .04, .3, 0, 1, .7); [blade(mb, R, (R.choice((-1.95, 1.95))+R.gauss(0, .1), R.gauss(0, .1), 0), R.uniform(.1, .3), .03, .4, R.uniform(0, 6.28), 1, .7) for _ in range(L3(14, 5, 0))]
    return mb, [((x-.10, -.10, -.4), (x+.10, .10, 2.3)) for x in (-1.95, 1.95)]
LINEN["marsh_laundry"] = marsh_laundry
