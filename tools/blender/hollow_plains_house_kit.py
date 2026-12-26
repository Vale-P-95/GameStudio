"""Kit modulare delle case di Hollow Plains costruito in Blender (D-055, zero crediti).
Uso: python hollow_plains_house_kit.py <cartella atlante> <cartella uscita> [--fast]   (Blender 5.3 come modulo bpy, piu' pillow)
Scrive glb/<edificio>/<edificio>{,_LOD1,_LOD2,_collision}.glb, stats.json e hp_house_kit.blend. L'atlante nasce da
hollow_plains_house_atlas.py. Un edificio nuovo e' una riga in HOUSES: elenco di moduli con la loro posizione.
Moduli su griglia di 2 m, origine a terra. Unita' in metri, Z in alto, facciata verso -Y. Un solo materiale (atlante 4K)
piu' uno a due facce per i fili d'erba. LOD0/1/2 nascono dagli stessi semi con meno dettaglio, non da decimazione."""
import bpy, sys, math, random, os, time, json, tempfile
from mathutils import Vector, Matrix, noise
TEX, OUT = sys.argv[1], sys.argv[2]; T0 = time.time()
P = 4096.
def rect(x, y, w, h, m=6): return ((x+m)/P, 1-(y+h-m)/P, (w-2*m)/P, (h-2*m)/P)     # u0,v0,du,dv (v in alto)
WOODS = [rect((i % 2)*2048, (i//2)*256, 2048, 256) for i in range(8)]
STONES = [rect((i % 8)*512, 1024+(i//8)*512, 512, 512, 40) for i in range(16)]
PLASTER = rect(0, 2048, 2048, 1024); THATCH = rect(0, 3072, 2048, 1024); TURF = rect(2048, 2048, 2048, 1024)
ENDS = [rect(2048, 3072, 512, 512, 30), rect(2560, 3072, 512, 512, 30)]
TERRA = rect(3072, 3072, 512, 512); WICK = rect(3584, 3072, 512, 512); IRON = rect(2048, 3584, 512, 512)
DARK = rect(2560, 3584, 512, 512); BLADES = [rect(3072+k*128, 3584, 128, 512) for k in range(4)]; GLASS = rect(3584, 3584, 512, 512)
INK = (.30, .20, .15)
class LodCfg:
    def __init__(s, lod): s.lod = lod; s.wide = 1.; s.stone_n = (10, 6, 4)[lod]; s.log_n = (8, 5, 3)[lod]; s.blade = (.8, .2, .06)[lod]; s.seg = (6, 2, 1)[lod]
C = LodCfg(0)
def lerp(a, b, t): return a + (b-a)*t
def uv(r, u, v): return (r[0]+r[2]*min(max(u, 0), 1), r[1]+r[3]*min(max(v, 0), 1))
class MB:
    """Accumula vertici, facce, UV e tinta per vertice."""
    def __init__(s): s.v = []; s.f = []; s.uv = []; s.c = []; s.m = []; s.sm = []; s.M = Matrix()
    def add(s, vs, fs, uvs, cs, mat=0, smooth=True):
        """uvs: funzione(faccia, indice) oppure lista per vertice"""
        b = len(s.v); flip = s.M.determinant() < 0
        s.v += [s.M @ Vector(v) for v in vs]; s.c += [c if isinstance(c, tuple) else (c, c, c) for c in cs]
        for fi, f in enumerate(fs):
            u = [uvs(fi, i) for i in f] if callable(uvs) else [uvs[i] for i in f]
            if flip: f = f[::-1]; u = u[::-1]
            s.f.append([b+i for i in f]); s.uv.append(u); s.m.append(mat); s.sm.append(smooth)
    def obj(s, name, col):
        me = bpy.data.meshes.new(name); me.from_pydata(s.v, [], s.f)
        ul = me.uv_layers.new(name="UVMap"); k = 0
        for u in s.uv:
            for q in u: ul.data[k].uv = q; k += 1
        ca = me.color_attributes.new("Col", 'FLOAT_COLOR', 'POINT')
        for i, c in enumerate(s.c): ca.data[i].color = (*c, 1)
        me.polygons.foreach_set("material_index", s.m); me.polygons.foreach_set("use_smooth", s.sm)
        for m in MATS: me.materials.append(m)
        o = bpy.data.objects.new(name, me); col.objects.link(o); return o
def n3(p, sc, seed=0): return noise.noise(Vector(p)*sc + Vector((seed*7.3, seed*3.1, seed*1.7)))
# ---------- primitive
def stone(mb, R, x0, z0, w, h, d=.12, y=0, gap=.003, warp=None, wrap=False):
    """Pietra a cuscino sul piano XZ che sporge verso -Y; anello esterno color inchiostro = linea del concept.
    wrap: la texture gira anche sui fianchi, per le pietre spesse che altrimenti la stirano."""
    n = C.stone_n; cx, cz = x0+w/2, z0+h/2; a, b = w/2-gap, h/2-gap; sq = R.uniform(3.6, 9); ph = R.uniform(0, 1)
    jit = [R.uniform(.93, 1.03) for _ in range(max(12, n))]; jit = [(jit[i-1]+jit[i])/2 for i in range(n)] if n > 12 else jit; tw = R.uniform(-.05, .05); r = R.choice(STONES); fu, fv = R.random() < .5, R.random() < .5
    tint = R.uniform(.80, 1.0); warm = R.uniform(-.05, .05); base = (tint*(1+warm), tint, tint*(1-warm))
    out = []
    for i in range(n):
        t = 2*math.pi*(i+ph)/n; ct, st = math.cos(t), math.sin(t); k = (abs(ct)**sq+abs(st)**sq)**(-1/sq)*jit[i]
        out.append((a*k*ct, b*k*st))
    tx, tz = R.uniform(-.16, .16), R.uniform(-.16, .08); dd = d*R.uniform(.75, 1.2)
    prof = {0: [(1.02, 0, .15), (.99, .62, .62), (.84, .97, 1)], 1: [(1.02, 0, .25), (.90, .88, 1)], 2: [(1.04, 0, .35), (.86, 1, 1)]}[C.lod]
    vs, cs, us = [], [], []
    for s_, q, sh in prof:
        f = 1-(dd*q+(prof[0][0]-s_)*min(a, b))/(dd*1.03+min(a, b)) if wrap else 1
        for (px, pz) in out:
            X, Z = px*s_, pz*s_; X, Z = X-Z*tw*.4, Z+X*tw*.4
            if warp: u_, w_ = X/(w/2), (Z/(h/2)+1)/2; X += lerp(warp[2], warp[3], (u_+1)/2)*(w_-.5)*2; Z += lerp(warp[0](cx+X), warp[1](cx+X), w_)
            yy = -dd*q*(1+tx*px/a+tz*pz/b)
            if 0 < q: yy += .018*n3((cx+X, Z+cz, 0), 9)
            vs.append((cx+X, y+yy, cz+Z)); cs.append(tuple(lerp(INK[j], base[j]*(1 if pz > -b*.3 else .88), sh) for j in range(3)))
            us.append(uv(r, .5+(-1 if fu else 1)*.5*f*X/max(a, b), .5+(-1 if fv else 1)*.5*f*Z/max(a, b)))
    vs.append((cx, y-dd*1.03, cz+((warp[0](cx)+warp[1](cx))/2 if warp else 0))); cs.append(base); us.append(uv(r, .5, .5)); N = len(prof); fs = []
    for q in range(N-1):
        for i in range(n): j = (i+1) % n; fs.append((q*n+i, q*n+j, (q+1)*n+j, (q+1)*n+i))
    for i in range(n): fs.append(((N-1)*n+i, (N-1)*n+(i+1) % n, N*n))
    mb.add(vs, fs, us, cs)
def stone_field(mb, R, x0, x1, z0, z1, d=.12, y=0, top_jag=0, hole=None, row=(.17, .34), wd=(.24, .74)):
    """Corsi con giunti orizzontali ondulati e verticali inclinati. Ai bordi del campo i giunti tornano dritti, cosi' i moduli combaciano."""
    z = z0; k = 0; sd = R.uniform(0, 90); flat = lambda x: 0.
    def wave(k): return lambda x: .075*n3((x*1.0, k*3.7+sd, 0), 1.9, 6)*min(1, max(0, (x-x0)/.25))*min(1, max(0, (x1-x)/.25))
    low = flat
    while z < z1-.06:
        h = min(R.uniform(*row), z1-z); h = z1-z if z1-z-h < .12 else h; x = x0; k += 1; last = z+h >= z1-.01; up = flat if last else wave(k); sl = 0
        while x < x1-.02:
            w = R.uniform(*wd); w = x1-x if x1-x-w < .2 else w; end = x+w >= x1-.02; sr = 0 if end else R.uniform(-.05, .05)
            hz = h+R.uniform(-.5, 1)*top_jag if top_jag and last else h
            if not (hole and x+w > hole[0]+.03 and x < hole[1]-.03 and z+h > hole[2]+.03 and z < hole[3]-.03):
                if h > .25 and w < .42 and R.random() < .5:
                    q = R.uniform(.38, .62); mid = lambda x, a=low, b=up, q=q: lerp(a(x), b(x), q)+.03*n3((x, sd, k), 4, 2)
                    stone(mb, R, x, z, w, hz*q, d, y, warp=(low, mid, sl*q, sr*q)); stone(mb, R, x, z+hz*q, w, hz*(1-q), d, y, warp=(mid, up, sl*(1-q), sr*(1-q)))
                else: stone(mb, R, x, z, w, hz, d, y, warp=(low, up, sl, sr))
            x += w; sl = sr
        z += h; low = up
def quad(mb, pts, r, c=1., us=None): mb.add(pts, [tuple(range(len(pts)))], [uv(r, *q) for q in (us or [(0, 0), (1, 0), (1, 1), (0, 1)])], [c]*len(pts), smooth=False)
def log(mb, R, p0, p1, r0, r1=None, wob=.10, seg=None, ends=(1, 1), flat=1.):
    """Tronco sbozzato: sezione irregolare, asse ondulato, teste con anelli."""
    p0, p1 = Vector(p0), Vector(p1); r1 = r1 or r0*R.uniform(.86, 1); ax = (p1-p0); L = ax.length; ax.normalize()
    up = Vector((0, 0, 1)) if abs(ax.z) < .9 else Vector((0, 1, 0)); sx = ax.cross(up).normalized(); sy = sx.cross(ax)
    n = C.log_n; seg = min(seg or max(2, int(L/.6)), C.seg*2 if C.lod else 99); sec = [R.uniform(1-wob, 1+wob*.6) for _ in range(max(9, n))]; sd = R.randint(0, 999)
    rw = R.choice(WOODS); u0 = R.uniform(0, max(0, 1-L/2.2)); tint = R.uniform(.82, 1.); vs, cs, us, fs = [], [], [], []
    tiles = max(1, math.ceil(L/2.2)); tiles = min(tiles, seg); seg = math.ceil(seg/tiles)*tiles if C.lod == 0 else seg
    grain = (lambda d: u0+d/2.2) if tiles == 1 else (lambda d: tri_wave(d/L*tiles))              # oltre i 2,2 m la vena si specchia, non si stira
    rings = [(0, .86)] + [(max(.03, min(L-.03, L*i/seg)), 1) for i in range(seg+1)] + [(L, .86)] if C.lod == 0 else [(L*i/seg, 1) for i in range(seg+1)]
    for (d, k) in rings:
        t = d/L; r = lerp(r0, r1, t)*k; off = (sx*n3((d, 0, 0), 1.1, sd)+sy*n3((d, 5, 0), 1.1, sd))*r*.45*(1 if 0 < t < 1 else .8)
        for i in range(n+1):
            a = 2*math.pi*i/n; q = r*sec[i % n]*(1+.10*n3((d*2, i % n, 0), 1.3, sd))
            vs.append(p0+ax*d+off+sx*math.cos(a)*q+sy*math.sin(a)*q*flat); v = i/n*2; v = v if v <= 1 else 2-v
            us.append(uv(rw, grain(d), .06+.88*v)); cs.append(tint*(.62 if k < 1 else 1))
    m = n+1; Q = len(rings)
    for q in range(Q-1):
        for i in range(n): fs.append((q*m+i, (q+1)*m+i, (q+1)*m+i+1, q*m+i+1))
    mb.add(vs, fs, us, cs)
    for e, on in ((0, ends[0]), (1, ends[1])):
        if not on: continue
        ring = vs[(Q-1)*m*e:(Q-1)*m*e+n]; ctr = sum(ring, Vector())/n; er = R.choice(ENDS); bulge = ctr+ax*(r0*.10*(1 if e else -1))
        u = [uv(er, .5+.46*math.cos(2*math.pi*i/n), .5+.46*math.sin(2*math.pi*i/n)) for i in range(n)]+[uv(er, .5, .5)]
        F = [((i+1) % n, i, n) for i in range(n)]; F = F if e else [f[::-1] for f in F]
        mb.add(ring+[bulge], F, u, [(.72, .66, .62)]*n+[1.]) if not LOG_END[0] else cut_end(mb, ring+[bulge], F, u, n)
LOG_END = [None]                                                                                 # tinta delle teste tagliate: None = quella del tronco
def cut_end(mb, vs, F, u, n):
    """Testa segata di fresco: anelli chiari, corteccia piu' scura sul bordo."""
    o = getattr(mb, "t", None); mb.t = LOG_END[0]; mb.add(vs, F, u, [.92]*n+[1.55]); mb.t = o
def plank(mb, R, c, size, rot=None, long=0, bev=.012):
    """Asse smussata: size=(x,y,z), long = asse della fibra."""
    hx = [s/2 for s in size]; bev = min(bev, min(hx)*.6); r = R.choice(WOODS); tint = R.uniform(.80, 1.); u0 = R.uniform(0, max(0, 1-size[long]/2.1))
    M = Matrix.Translation(Vector(c)) @ (rot or Matrix.Rotation(0, 4, 'Z')); nb = 0 if C.lod else 1; vs, fs, us, cs = [], [], [], []
    for ax in range(3):
        a, b = [q for q in range(3) if q != ax]; 
        for sg in (-1, 1):
            i0 = len(vs)
            for (p, q) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                v = [0, 0, 0]; v[ax] = sg*hx[ax]; v[a] = p*(hx[a]-bev*nb); v[b] = q*(hx[b]-bev*nb); vs.append(M @ (Vector(v)+Vector([R.uniform(-.003, .003) for _ in range(3)])))
                la, lb = (v[long], [v[k] for k in range(3) if k not in (ax, long)][0]) if ax != long else (0, 0)
                if ax != long:
                    o_ = [k for k in range(3) if k not in (ax, long)][0]; us.append(uv(r, u0+(la+hx[long])/max(2.1, size[long]), .08+.84*(lb+hx[o_])/(2*hx[o_])))
                else: us.append(uv(ENDS[0], .3+.2*(p+1), .3+.2*(q+1)))
                cs.append(tint)
            f = (i0, i0+1, i0+2, i0+3); nrm = Vector((0, 0, 0)); nrm[ax] = sg; e = Vector((0, 0, 0)); e[a] = 1; g = Vector((0, 0, 0)); g[b] = 1
            fs.append(f if e.cross(g).dot(nrm) > 0 else f[::-1])
    mb.add(vs, fs, us, cs, smooth=False)
    if nb:   # smussi: collega i lati delle facce vicine
        fv = {}
        for ax in range(3):
            a, b = [q for q in range(3) if q != ax]
            for si, sg in enumerate((-1, 1)):
                for k, (p, q) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
                    key = [0]*3; key[ax] = sg; key[a] = p; key[b] = q; fv[(ax, tuple(key))] = (ax*2+si)*4+k
        F = []; ctr = M @ Vector((0, 0, 0))
        def put(ids):
            pp = [vs[i] for i in ids]; nn = (pp[1]-pp[0]).cross(pp[2]-pp[0]); F.append(tuple(ids) if nn.dot(sum(pp, Vector())/len(pp)-ctr) > 0 else tuple(ids[::-1]))
        for e in range(3):
            a, b = [q for q in range(3) if q != e]
            for p in (-1, 1):
                for q in (-1, 1):
                    k0, k1 = [0]*3, [0]*3; k0[a] = k1[a] = p; k0[b] = k1[b] = q; k0[e], k1[e] = -1, 1; k0, k1 = tuple(k0), tuple(k1)
                    put([fv[(a, k0)], fv[(a, k1)], fv[(b, k1)], fv[(b, k0)]])
        for p in (-1, 1):
            for q in (-1, 1):
                for w in (-1, 1): put([fv[(k, (p, q, w))] for k in range(3)])
        mb.add(vs, F, [uv(r, .3, .5)]*len(vs), [tint*.62]*len(vs), smooth=False)
def lathe(mb, prof, r, c=(0, 0, 0), n=None, wob=0, seed=0, rep=1, tint=1., inner=True):
    n = n or (16, 8, 5)[C.lod]; prof = prof if C.lod < 2 else prof[::2]+([prof[-1]] if len(prof) % 2 == 0 else []); vs, us, cs = [], [], []; Q = len(prof)
    for q, (rr, z, sh) in enumerate(prof):
        for i in range(n+1):
            a = 2*math.pi*(i % n)/n; k = rr*(1+wob*n3((math.cos(a)*2, math.sin(a)*2, z*14), 1.6, seed)); vs.append((c[0]+k*math.cos(a), c[1]+k*math.sin(a), c[2]+z+wob*.15*n3((a, z, 1), 3, seed)))
            u = i/n*rep; u = u % 2; us.append(uv(r, u if u <= 1 else 2-u, q/(Q-1))); cs.append(sh*tint)
    m = n+1; mb.add(vs, [(q*m+i, q*m+i+1, (q+1)*m+i+1, (q+1)*m+i) for q in range(Q-1) for i in range(n)], us, cs)
def blade(mb, R, p, h, w, lean, az, k, dark=.7, ang=None):
    """Filo d'erba: 3 triangoli, radice scura, normale verso l'alto data in seguito."""
    ang = R.uniform(0, math.pi) if ang is None else ang; sx = Vector((math.cos(ang), math.sin(ang), 0))*w/2; d = Vector((math.cos(az), math.sin(az), 0))*lean*h; p = Vector(p); r = BLADES[k]
    m = p+d*.32+Vector((0, 0, h*.55)); t = p+d+Vector((0, 0, h*(1-.25*lean)))
    if C.lod: mb.add([p-sx, p+sx, t], [(0, 1, 2)], [uv(r, 0, 0), uv(r, 1, 0), uv(r, .5, 1)], [dark, dark, 1.], mat=1); return
    mb.add([p-sx, p+sx, m+sx*.72, m-sx*.72, t], [(0, 1, 2, 3), (3, 2, 4)], [uv(r, 0, 0), uv(r, 1, 0), uv(r, .9, .55), uv(r, .1, .55), uv(r, .5, 1)], [dark, dark, 1., 1., 1.], mat=1)
# ---------- moduli
EAVE, RISE, DEP, OVH, TH = 2.42, 1.25, 4.0, .62, .32     # gronda, salita del tetto, profondita', sporto, spessore muro
def plaster(mb, R, x0, x1, z0, z1, hole=None, y=-.075):
    """Intonaco a griglia con superficie mossa e bordo inferiore irregolare; hole = (x0,x1,z0,z1) lasciato aperto."""
    st = (.2, .4, 1.)[C.lod]; xs = sorted(set([x0+(x1-x0)*i/max(1, round((x1-x0)/st)) for i in range(max(1, round((x1-x0)/st))+1)]+([hole[0], hole[1]] if hole else []))); zs = sorted(set([z0+(z1-z0)*i/max(1, round((z1-z0)/st)) for i in range(max(1, round((z1-z0)/st))+1)]+([q for q in hole[2:] if z0 < q < z1] if hole else [])))
    ox = R.uniform(0, .0); vs, us, cs, fs = [], [], [], []; W = len(xs)
    for j, z in enumerate(zs):
        for i, x in enumerate(xs):
            ed = 1 if 0 < i < W-1 else 0; dz = (.13*n3((x*1.0, 3, 0), 3.1, 4)*ed if j == 0 else 0)
            vs.append((x, y+(.030*n3((x, 0, z), 2.3, 2)*ed+(.05 if j == 0 else 0)), z+dz)); us.append(uv(PLASTER, tri_wave((x+XW)/2.), z/2.4))
            cs.append((.55, .43, .36) if j == 0 else lerp(.86, 1, min(1, (z-z0)/.7)))
    for j in range(len(zs)-1):
        for i in range(W-1):
            if hole and xs[i] >= hole[0]-1e-4 and xs[i+1] <= hole[1]+1e-4 and zs[j] >= hole[2]-1e-4 and zs[j+1] <= hole[3]+1e-4: continue
            fs.append((j*W+i, j*W+i+1, (j+1)*W+i+1, (j+1)*W+i))
    mb.add(vs, fs, us, cs)
XW = 0
INNER = (.30, .25, .22)                                                       # tinta della faccia interna; le case in cui si entra la schiariscono
def tri_wave(t): t = t % 2; return t if t <= 1 else 2-t
def back(mb, w, h=EAVE, hole=None):
    """Malta scura dietro le pietre e faccia interna intonacata."""
    def face(y, r, c, fl):
        rs_ = [(0, w, 0, h)] if not hole else [(0, hole[0], 0, h), (hole[1], w, 0, h), (hole[0], hole[1], 0, hole[2]), (hole[0], hole[1], hole[3], h)]
        for a, b, d, e in rs_:
            if b-a < .01 or e-d < .01: continue
            q = [(a, y, d), (b, y, d), (b, y, e), (a, y, e)]; us = [(a/w, d/h), (b/w, d/h), (b/w, e/h), (a/w, e/h)]
            quad(mb, q[::-1] if fl else q, r, c, us[::-1] if fl else us)
    face(-.02, PLASTER, (.42, .33, .27), False); v0 = len(mb.v); face(TH, PLASTER, INNER, True); mb.inner = getattr(mb, 'inner', [])+[(v0, len(mb.v))]
    if hole:
        a, b, d, e = hole; c = (.62, .5, .42)
        for q in ([(a, -.07, d), (a, TH, d), (a, TH, e), (a, -.07, e)], [(b, TH, d), (b, -.07, d), (b, -.07, e), (b, TH, e)], [(a, -.07, e), (a, TH, e), (b, TH, e), (b, -.07, e)], [(a, TH, d), (a, -.07, d), (b, -.07, d), (b, TH, d)]): quad(mb, q, PLASTER, c, [(0, 0), (.15, 0), (.15, .8), (0, .8)])
def window(mb, R, cx, z0, w=.62, h=.78):
    log(mb, R, (cx-w/2-.22, -.14, z0+h+.09), (cx+w/2+.24, -.13, z0+h+.07), .085, flat=.9)              # architrave
    plank(mb, R, (cx, -.13, z0-.035), (w+.34, .26, .07)); f = .06
    for s_ in (-1, 1): plank(mb, R, (cx+s_*(w/2-f/2), .02, z0+h/2), (f, .09, h), long=2)
    for zz in (z0+f/2, z0+h-f/2): plank(mb, R, (cx, .02, zz), (w-2*f, .08, f))
    plank(mb, R, (cx, .02, z0+h/2), (.035, .05, h-2*f), long=2, bev=.006)
    for k in (1, 2): plank(mb, R, (cx, .025, z0+h*k/3), (w-2*f, .045, .032), bev=.006)
    quad(mb, [(cx-w/2, .045, z0), (cx+w/2, .045, z0), (cx+w/2, .045, z0+h), (cx-w/2, .045, z0+h)], GLASS, 1.)
def herbs(mb, R, x, z, y=-.17):
    log(mb, R, (x, y+.03, z+.02), (x, y-.07, z+.03), .012, ends=(0, 1), seg=2)
    for i in range((9, 5, 3)[C.lod]):                                                      # gambi sopra il nodo
        a = R.uniform(-.35, .35); log(mb, R, (x, y, z-.02), (x+a*.16, y+R.uniform(-.03, .03), z+.13), .006, seg=1, ends=(0, 0))
    lathe(mb, [(.018, -.03, .5), (.026, 0, .8), (.018, .03, .5)], WOODS[2], (x, y, z-.02), n=(8, 5, 4)[C.lod])
    for i in range((70, 20, 6)[C.lod]):
        t = R.random(); rr = .024+.115*math.sin(min(1, t*1.25)*math.pi*.62); a = R.uniform(0, 2*math.pi); p = Vector((x+rr*math.cos(a), y+rr*.75*math.sin(a), z-.05-.46*t)); L = R.uniform(.07, .13); w = R.uniform(.028, .045)*(1, 1.5, 2.4)[C.lod]
        o_ = Vector((math.cos(a)*.45, math.sin(a)*.4, -1)).normalized(); s_ = o_.cross(Vector((math.sin(a), -math.cos(a), .3))).normalized(); s_ = Vector((-math.sin(a), math.cos(a), 0)); r = BLADES[R.choice((0, 2, 2, 1))]
        mb.add([p, p+o_*L*.5+s_*w/2, p+o_*L, p+o_*L*.5-s_*w/2], [(0, 1, 2, 3)], [uv(r, .5, .05), uv(r, 1, .4), uv(r, .5, .95), uv(r, 0, .4)], [.5, .82, .95, .82], mat=1)
def wall_stone(R, w=2.):
    mb = MB(); back(mb, w); stone_field(mb, R, 0, w, 0, EAVE, .13); return mb
def wall_plaster(R, kind):
    global XW
    mb = MB(); H = 1.0; XW = 1 if kind == "door" else 3
    if kind == "door":
        o = (.40, 1.60, .24, 2.2); back(mb, 2, hole=o); stone_field(mb, R, 0, .30, 0, H, .14, top_jag=.10, wd=(.3, .42)); stone_field(mb, R, 1.70, 2, 0, .72, .13, top_jag=.08, wd=(.3, .4)); stone_field(mb, R, .3, 1.7, 0, .22, .10, row=(.2, .24)); plaster(mb, R, 0, .4, H-.04, EAVE); plaster(mb, R, .4, 1.6, 2.2, EAVE); plaster(mb, R, 1.6, 2., .70, EAVE)
        for x in (.32, 1.68): log(mb, R, (x, -.13, .0), (x+R.uniform(-.02, .02), -.13, 2.24), .105, wob=.14, ends=(0, 0), flat=.85)
        log(mb, R, (.06, -.17, 2.30), (1.96, -.15, 2.27), .125, wob=.12)
        herbs(mb, R, .10, 2.06); herbs(mb, R, 1.90, 1.96)
    elif kind == "door_stone":
        o = (.40, 1.60, .24, 2.2); back(mb, 2, hole=o); stone_field(mb, R, 0, .32, 0, EAVE, .14, wd=(.3, .4)); stone_field(mb, R, 1.68, 2, 0, EAVE, .14, wd=(.3, .4)); stone_field(mb, R, .3, 1.7, 0, .22, .10, row=(.2, .24)); stone_field(mb, R, .32, 1.68, 2.2, EAVE, .10)
        for x in (.36, 1.64): log(mb, R, (x, -.13, .0), (x, -.13, 2.24), .10, wob=.14, ends=(0, 0), flat=.85)
        log(mb, R, (.04, -.18, 2.31), (1.98, -.17, 2.29), .13, wob=.12)
    elif kind == "window_stone":
        o = (.70, 1.32, .98, 1.76); back(mb, 2, hole=o); stone_field(mb, R, 0, 2, 0, .96, .13); stone_field(mb, R, 0, .64, .96, 1.9, .13); stone_field(mb, R, 1.38, 2, .96, 1.9, .13); stone_field(mb, R, 0, 2, 1.98, EAVE, .13); window(mb, R, 1.01, .98)
    elif kind == "window":
        o = (.52, 1.14, .98, 1.76); back(mb, 2, hole=o); stone_field(mb, R, 0, 1.66, 0, .72, .13, top_jag=.08); plaster(mb, R, 0, 1.68, .70, EAVE, o); window(mb, R, .83, .98)
        for z, h, x, w in ((.98, .22, 1.18, .26), (1.20, .24, 1.17, .22), (1.44, .22, 1.18, .27)): stone(mb, R, x, z, w, h, .11, -.03)
        quoin(mb, R, 1.64, 2.0)
    return mb
def quoin(mb, R, x0, x1, h=EAVE):
    z = 0
    while z < h-.03:
        a = R.uniform(.19, .27); a = h-z if h-z-a < .12 else a; stone(mb, R, x0-R.uniform(0, .12), z, x1-x0+R.uniform(.06, .14), a, .17, -.02); z += a
def gable(R):
    """Triangolo del timpano, base 4 m: pietra, incavallatura e piccola apertura."""
    mb = MB(); W = DEP; mb.add([(0, 0, 0), (W, 0, 0), (W/2, 0, RISE)], [(0, 1, 2)], [uv(DARK, 0, 0), uv(DARK, 1, 0), uv(DARK, .5, 1)], [1.6]*3, smooth=False)
    mb.add([(0, TH, 0), (W, TH, 0), (W/2, TH, RISE)], [(2, 1, 0)], [uv(PLASTER, 0, 0), uv(PLASTER, 1, 0), uv(PLASTER, .5, .5)], [(.5, .42, .36)]*3, smooth=False); z = 0
    while z < RISE-.16:
        h = R.uniform(.2, .28); xa = (z+h*.55)/RISE*W/2; x = xa
        while x < W-xa-.05:
            w = R.uniform(.3, .6); w = W-xa-x if W-xa-x-w < .2 else w; stone(mb, R, x, z, w, h, .10); x += w
        z += h
    log(mb, R, (-.30, -.20, -.02), (W+.30, -.20, .02), .13, wob=.12); log(mb, R, (W/2, -.18, .05), (W/2, -.18, RISE-.02), .095, ends=(0, 0), flat=.9)
    for s_ in (-1, 1): log(mb, R, (W/2+s_*1.02, -.18, .06), (W/2+s_*.10, -.18, RISE*.62), .07, ends=(0, 0))
    return mb
def roof_z(s, x=0):
    """s in [-1,1] da gronda a gronda; colmo tondo, falda appena convessa, zolla spessa."""
    e = 1+OVH/(DEP/2); a = math.sqrt((s*e)**2+.012); return EAVE+RISE*(1.10-a)+.10*math.cos(min(1, abs(s))*math.pi/2)+.27
def roof(R, L=2., x_end=(0, 0), cover='turf'):
    """Falda doppia in zolle: x lungo il colmo. Il rumore si annulla ai bordi di modulo, quindi i pezzi combaciano."""
    mb = MB(); hw = DEP/2+OVH; ns = (18, 10, 6)[C.lod]; nx = (8, 4, 2)[C.lod]; a0, a1 = -x_end[0], L+x_end[1]
    def pt(i, j):
        x = lerp(a0, a1, i/nx); s = -1+2*j/ns; k = math.sin(math.pi*min(1, max(0, x/L)))**.5 if 0 < x < L else 0; dr = 0
        if x < 0: dr = (x/x_end[0])**2*.09
        if x > L: dr = ((x-L)/x_end[1])**2*.09
        nz = (.30 if cover == 'turf' else .12)*n3((x+R0, s*hw, 0), .85, 3)*k+.05*n3((x+R0, s*hw, 0), 4, 5)*k; return Vector((x, s*hw+(.05*n3((x*3+R0, s, 0), 1.7, 8)*k if abs(s) == 1 else 0), roof_z(s)+nz-dr))
    R0 = R.uniform(0, 50); G = [[pt(i, j) for j in range(ns+1)] for i in range(nx+1)]; vs = [G[i][j] for i in range(nx+1) for j in range(ns+1)]; m = ns+1
    CV = THATCH if cover == 'thatch' else TURF; sl = math.hypot(hw, roof_z(0)-roof_z(1)); vv = (lambda s_: 1-tri_wave(abs(s_)*sl/1.)) if cover == 'thatch' else (lambda s_: 1-abs(s_)*.98); uu = (lambda t: tri_wave(t*L/2)) if cover == 'thatch' else (lambda t: t*L/3+.02)
    if cover != 'plank':
        us = [uv(CV, uu(i/nx), vv(-1+2*j/ns)) for i in range(nx+1) for j in range(ns+1)]
        cs = [lerp(1.0, .80, abs(-1+2*j/ns)**6) for i in range(nx+1) for j in range(ns+1)]
        mb.add(vs, [(i*m+j, (i+1)*m+j, (i+1)*m+j+1, i*m+j+1) for i in range(nx) for j in range(ns)], us, cs)
        # bordo di terra e sottotetto di assi
        T = .20 if cover != 'thatch' else .30
        for j, sg in ((0, 1), (ns, -1)):
            top = [G[i][j] for i in range(nx+1)]; bot = [p+Vector((0, sg*.05, -T+.03*n3((p.x+R0, 7, 0), 6)*(1 if 0 < p.x < L else 0))) for p in top]; F = [(i, nx+1+i, nx+2+i, i+1) for i in range(nx)]
            mb.add(top+bot, F if j == 0 else [f[::-1] for f in F], [uv(CV, i/nx*L/3, .06) for i in range(nx+1)]+[uv(CV, i/nx*L/3, 0) for i in range(nx+1)], [.72]*(nx+1)+[(.42, .32, .26)]*(nx+1))
        for i, sg in ((0, -1), (nx, 1)):
            if not x_end[0 if sg < 0 else 1]: continue
            top = G[i]; bot = [p+Vector((-sg*.05, 0, -T)) for p in top]; F = [(j, j+1, ns+2+j, ns+1+j) for j in range(ns)]
            mb.add(top+bot, F if sg < 0 else [f[::-1] for f in F], [uv(CV, j/ns, .08) for j in range(ns+1)]+[uv(CV, j/ns, 0) for j in range(ns+1)], [.72]*(ns+1)+[(.42, .32, .26)]*(ns+1))

    T = .30 if cover == 'thatch' else .20
    n_ = 8 if C.lod == 0 else 4 if C.lod == 1 else 1
    for sg in (-1, 1):
        for q in range(n_):
            s0, s1 = q/n_, (q+1)/n_; z0, z1 = roof_z(s0)-T-.03, roof_z(s1)-T-.03
            p = [(a0+.04, sg*s0*hw, z0), (a1-.04, sg*s0*hw, z0), (a1-.04, sg*s1*hw*.985, z1), (a0+.04, sg*s1*hw*.985, z1)]; w_ = WOODS[q % 8]; quad(mb, p if sg < 0 else p[::-1], w_, .62, [(0, .05), (1, .05), (1, .95), (0, .95)][::1 if sg < 0 else -1])
    # travetti a vista sulla gronda + tronco di gronda
    zE = roof_z(.93)-T-.12; k = 3; 
    for sg in (-1, 1):
        for q in range(k):
            x = L*(q+.5)/k+R.uniform(-.06, .06); y1 = hw+R.uniform(-.02, .10); s1 = y1/hw; s0 = .60; log(mb, R, (x, sg*s0*hw, roof_z(s0)-T-.13), (x+R.uniform(-.03, .03), sg*y1, roof_z(min(1, s1))-T-.13), .085*R.uniform(.85, 1.15), wob=.14, ends=(0, 1), seg=3)
        log(mb, R, (a0-(.12 if x_end[0] else 0), sg*(DEP/2+.10), roof_z((DEP/2+.10)/hw)-T-.24), (a1+(.12 if x_end[1] else 0), sg*(DEP/2+.10), roof_z((DEP/2+.10)/hw)-T-.24), .10, .10, ends=x_end)
        log(mb, R, (a0-(.10 if x_end[0] else 0), sg*(hw-.02), roof_z(1)-T+.0), (a1+(.16 if x_end[1] else 0), sg*(hw-.02), roof_z(1)-T+.0), .055, .055, wob=.2, ends=x_end)
    if x_end[0] or x_end[1]:                                                                    # falsi puntoni del timpano
        x = a0+.05 if x_end[0] else a1-.05
        for sg in (-1, 1):
            log(mb, R, (x, sg*(hw+.10), roof_z(1)-T-.10), (x+R.uniform(-.01, .01), sg*-.10, roof_z(0)-T-.10), .115, .10, wob=.13)
        for y in (-DEP/2-.1, 0, DEP/2+.1): 
            zz = roof_z(abs(y)/hw)-T-(.30 if y == 0 else .24); log(mb, R, (0 if x_end[0] else L, y, zz), (x+(-.24 if x_end[0] else .24), y, zz), .12, wob=.12, ends=(1, 1))
    if cover == 'plank':                                                                        # assi lungo la falda, correnti e sassi
        an = math.atan2(roof_z(.3)-roof_z(.95), .65*hw); ln = hw/math.cos(an)+.05; k = max(1, int((a1-a0)/(.21, .21, .5)[C.lod])); w = (a1-a0)/k
        for sg in (-1, 1):
            RT = Matrix.Rotation(sg*an*-1, 4, 'X')
            def at(d, up): q = Vector((0, sg*d*math.cos(an), -d*math.sin(an))); return Vector((0, 0, roof_z(0)-.06))+q+Vector((0, sg*math.sin(an), math.cos(an)))*up
            for q in range(k): p = at(ln/2+R.uniform(-.05, .05), (.0 if q % 2 else .028)-.04); plank(mb, R, (a0+w*(q+.5), p.y, p.z), (w+(.03 if q % 2 else -.02), ln, .035), RT @ Matrix.Rotation(R.uniform(-.012, .012), 4, 'Z'), long=1, bev=.008)
            for d in (.35, ln*.5, ln-.35): p = at(d, .03); log(mb, R, (a0-(.08 if x_end[0] else 0), p.y, p.z), (a1+(.08 if x_end[1] else 0), p.y, p.z), .045, .045, wob=.2, ends=x_end)
            for q in range(3): p = at(R.choice((ln*.5, ln-.35))-.12, .02); mb.M = Matrix.Translation((R.uniform(a0+.3, a1-.3), p.y, p.z)) @ RT @ Matrix.Rotation(-math.pi/2, 4, 'X'); stone(mb, R, -.15, -.11, R.uniform(.24, .36), R.uniform(.18, .24), .13); mb.M = Matrix()
        p = roof_z(0)-.01; log(mb, R, (a0, 0, p), (a1, 0, p), .09, .09, ends=x_end); return mb
    if cover == 'thatch':                                                                       # colmo di paglia legato e frangia di steli
        z = roof_z(0)+.02; n = (9, 6, 4)[C.lod]; xs = [lerp(a0, a1, i/6) for i in range(7)]; vs, us, cs, fs = [], [], [], []
        for i, x in enumerate(xs):
            for q in range(n+1): a = math.pi*q/n; b = 1+.10*n3((x+R0, a, 0), 3, 4)*(1 if 0 < i < 6 else 0); vs.append((x, .34*math.cos(a)*b, z-.12+.24*math.sin(a)*b)); us.append(uv(THATCH, .1+.8*q/n, .1+.8*i/6)); cs.append(.95)
        fs = [(i*(n+1)+q, i*(n+1)+q+1, (i+1)*(n+1)+q+1, (i+1)*(n+1)+q) for i in range(6) for q in range(n)]; mb.add(vs, fs, us, cs)
        if C.lod < 2:
            for q in range(4):
                x = a0+(a1-a0)*(q+.5)/4
                for sg in (-1, 1): log(mb, R, (x-.12*sg, sg*.38, z-.16), (x+.12*sg, sg*.02, z+.15), .018, seg=2, ends=(0, 0))
        wm = (1.8, 3.4, 6)[C.lod]*C.wide
        for sg in (-1, 1):
            for lay, (s_, m_) in enumerate(((1., 90), (.72, 46), (.44, 46))):
                for _ in range(int((a1-a0)*m_*C.blade)):
                    x = R.uniform(a0, a1); h = R.uniform(.08, .20)*(1.3 if not lay else .9); w = R.uniform(.014, .026)*wm; y = sg*(s_*hw+R.uniform(-.03, .03)); zz = roof_z(s_)+(.0 if not lay else .015); r = (THATCH[0]+R.uniform(0, .45)*THATCH[2]*2, THATCH[1]+.05*THATCH[3], THATCH[2]*.02, THATCH[3]*.5); dx = R.uniform(-.03, .03); dy = sg*(.05 if not lay else h*.86); dz = -h if not lay else -h*RISE/hw*.9+.02
                    mb.add([(x-w/2, y-sg*.05, zz+.03), (x+w/2, y-sg*.05, zz+.03), (x+w/2+dx/2, y+dy*.5, zz+dz*.45+.01), (x-w/2+dx/2, y+dy*.5, zz+dz*.45+.01), (x+dx, y+dy, zz+dz)], [(0, 1, 2, 3), (3, 2, 4)], [uv(r, 0, .3), uv(r, 1, .3), uv(r, 1, .6), uv(r, 0, .6), uv(r, .5, 1)], [.8, .8, .95, .95, 1.], mat=1)
        return mb
    # erba a ciuffi, piu' alta sul colmo e in gronda pendente
    A = (a1-a0)*2*hw*1.15; nt = int(A*(34 if not FAST else 12)*C.blade); per = (4, 3, 2)[C.lod]; wm = (1.55, 3.4, 6.5)[C.lod]*C.wide
    for _ in range(nt):
        x = R.uniform(a0+.02, a1-.02); s = R.uniform(-1, 1); y = s*hw; z = roof_z(s)-.03; patch = n3((x+R0, y, 0), .9, 11); tall = 1+.7*max(0, patch*2)
        if x < 0: z -= (x/x_end[0])**2*.09
        if x > L: z -= ((x-L)/x_end[1])**2*.09
        kk = R.choice((1, 1, 3, 0)) if patch > -.05 else R.choice((0, 2, 2, 0, 1)); wind = .55+R.uniform(-.5, .5)
        for b in range(per): blade(mb, R, (x+R.uniform(-.05, .05), y+R.uniform(-.05, .05), z), R.uniform(.14, .34)*tall, R.uniform(.020, .034)*wm, R.uniform(.35, 1.0), wind+R.uniform(-.6, .6), kk, .86)
    for sg in (-1, 1):                                                                          # frangia pendente
        for _ in range(int((a1-a0)*(80 if not FAST else 30)*C.blade)):
            x = R.uniform(a0, a1); cl = .5+.5*n3((x+R0, 0, 0), 5, 2)+.25; h = R.uniform(.05, .30)*cl*1.3; w = R.uniform(.016, .03)*wm; y = sg*(hw+R.uniform(-.05, .02)); z = roof_z(1)+R.uniform(-.05, .05); k_ = R.choice((0, 0, 2, 1, 3)); r = BLADES[k_]; dx = R.uniform(-.12, .12)
            mb.add([(x-w/2, y-sg*.06, z+.02), (x+w/2, y-sg*.06, z+.02), (x+w/2+dx*.5, y+sg*.07, z-h*.4), (x-w/2+dx*.5, y+sg*.07, z-h*.4), (x+dx, y+sg*.05, z-h)], [(0, 1, 2, 3), (3, 2, 4)], [uv(r, 0, .3), uv(r, 1, .3), uv(r, 1, .6), uv(r, 0, .6), uv(r, .5, 1)], [.7, .7, .85, .85, .95], mat=1)
    return mb
def porch(R):
    """Tettoia a punta sopra la porta: origine al centro della porta sul filo del muro. Colmo verso la facciata."""
    mb = MB(); HW, RI, Y0, Y1 = 1.42, .78, -1.12, .95; zb = roof_z(1)-.02; sd = R.uniform(0, 50); ns = (12, 8, 4)[C.lod]; ny = (6, 3, 1)[C.lod]
    hz = lambda s: zb+RI*(1.03-math.sqrt(s*s+.006))+.05*math.cos(s*math.pi/2)
    def pt(i, j):
        y = lerp(Y0, Y1, i/ny); s_ = -1+2*j/ns; return Vector((s_*HW+(.03*n3((y+sd, s_, 0), 2, 1) if abs(s_) == 1 else 0), y, hz(s_)+.10*n3((s_*HW+sd, y, 0), 1.6, 3)-.10*max(0, 1-(y-Y0)/.35)**2))
    G = [[pt(i, j) for j in range(ns+1)] for i in range(ny+1)]; m = ns+1; vs = [p for g in G for p in g]
    mb.add(vs, [(i*m+j, i*m+j+1, (i+1)*m+j+1, (i+1)*m+j) for i in range(ny) for j in range(ns)], [uv(TURF, .2+i/ny*.7, 1-abs(-1+2*j/ns)*.6) for i in range(ny+1) for j in range(m)], [lerp(1, .8, abs(-1+2*j/ns)**6) for i in range(ny+1) for j in range(m)])
    T = .17; g = G[0]; bot = [p+Vector((0, .04, -T)) for p in g]; mb.add(g+bot, [(j, m+j, m+j+1, j+1) for j in range(ns)], [uv(TURF, j/ns, .08) for j in range(m)]+[uv(TURF, j/ns, 0) for j in range(m)], [.72]*m+[(.42, .32, .26)]*m)
    for j, sg in ((0, -1), (ns, 1)):
        top = [G[i][j] for i in range(ny+1)]; bot = [p+Vector((-sg*.05, 0, -T)) for p in top]; F = [(i, i+1, ny+2+i, ny+1+i) for i in range(ny)]; mb.add(top+bot, F if sg > 0 else [f[::-1] for f in F], [uv(TURF, i/ny, .06) for i in range(ny+1)]+[uv(TURF, i/ny, 0) for i in range(ny+1)], [.72]*(ny+1)+[(.42, .32, .26)]*(ny+1))
    for sg in (-1, 1):                                                                           # sottotetto e puntone
        p = [(0, Y0+.05, hz(0)-T-.04), (sg*HW*.98, Y0+.05, hz(1)-T-.03), (sg*HW*.98, .3, hz(1)-T-.03), (0, .3, hz(0)-T-.04)]; quad(mb, p if sg < 0 else p[::-1], WOODS[2], .62)
        log(mb, R, (sg*(HW+.12), Y0+.06, hz(1)-T-.12), (sg*-.08, Y0+.06, hz(0)-T-.10), .10, .09, wob=.14)
    quad(mb, [(-HW, -.74, zb-.32), (HW, -.74, zb-.32), (HW*.98, -.74, hz(1)-T-.02), (0, -.74, hz(0)-T-.02), (-HW*.98, -.74, hz(1)-T-.02)], WOODS[4], (.62, .54, .48), [(0, 0), (1, 0), (1, .3), (.5, 1), (0, .3)])
    for s_ in (-.80, -.42, 0, .42, .80): log(mb, R, (s_*HW, .1, hz(s_)-T-.13), (s_*HW+R.uniform(-.02, .02), Y0-R.uniform(.10, .20), hz(s_)-T-.13), .088*R.uniform(.9, 1.12), wob=.14, ends=(0, 1), seg=3)
    A = 2*HW*(Y1-Y0)*1.15; per = (4, 3, 3)[C.lod]; wm = (1.35, 2.1, 3.4)[C.lod]
    for _ in range(int(A*34*C.blade)):
        s_ = R.uniform(-1, 1); y = R.uniform(Y0+.02, .35); z = hz(s_)-.03-.10*max(0, 1-(y-Y0)/.35)**2; kk = R.choice((0, 2, 1, 1, 3))
        for b in range(per): blade(mb, R, (s_*HW+R.uniform(-.05, .05), y+R.uniform(-.05, .05), z), R.uniform(.14, .34), R.uniform(.02, .034)*wm, R.uniform(.35, 1), .55+R.uniform(-1, 1), kk, .86)
    for _ in range(int(2*HW*70*C.blade)):                                                        # frangia corta sul fronte
        s_ = R.uniform(-1, 1); x = s_*HW; h = R.uniform(.04, .17); w = R.uniform(.016, .03)*wm; z = hz(s_)-.10; r = BLADES[R.choice((0, 2, 1, 3))]; dx = R.uniform(-.06, .06)
        mb.add([(x-w/2, Y0+.03, z+.03), (x+w/2, Y0+.03, z+.03), (x+w/2+dx/2, Y0-.05, z-h*.4), (x-w/2+dx/2, Y0-.05, z-h*.4), (x+dx, Y0-.04, z-h)], [(0, 1, 2, 3), (3, 2, 4)], [uv(r, 0, .3), uv(r, 1, .3), uv(r, 1, .6), uv(r, 0, .6), uv(r, .5, 1)], [.7, .7, .85, .85, .95], mat=1)
    return mb
def wall_plank(R, kind="solid", w=2.):
    """Parete di assi verticali su zoccolo di pietra; kind barn = portone doppio socchiuso."""
    mb = MB(); hole = (.22, 1.78, .02, 2.15) if kind == "barn" else None; back(mb, w, hole=hole); stone_field(mb, R, 0, w, 0, .42, .14, top_jag=.05, hole=(.2, 1.8, -1, 9) if hole else None, wd=(.2, .5)); n = int(w/.2)
    for i in range(n):
        x = w*(i+.5)/n; z0 = .38+R.uniform(-.03, .03); 
        if hole and .18 < x < 1.82: z0 = 2.22
        plank(mb, R, (x, -.07, (z0+EAVE)/2), (w/n-.012, .045, EAVE-z0), Matrix.Rotation(R.uniform(-.006, .006), 4, 'Y'), long=2, bev=.01)
    if hole:
        for x in (.13, 1.87): log(mb, R, (x, -.13, 0), (x, -.13, 2.25), .10, ends=(0, 0), flat=.85)
        log(mb, R, (-.02, -.16, 2.27), (2.02, -.16, 2.25), .11)
        for sg, a in ((1, -14), (-1, 38)):
            H = 2.10; M = Matrix.Translation((.24 if sg > 0 else 1.76, -.13, .05)) @ Matrix.Rotation(math.radians(a if sg > 0 else a), 4, 'Z')
            for i in range(4): c = M @ Vector((sg*(i+.5)*.19, 0, H/2)); plank(mb, R, c, (.182, .045, H+R.uniform(-.04, .02)), M.to_3x3().to_4x4(), long=2, bev=.008)
            for z in (.35, 1.0, 1.65): plank(mb, R, M @ Vector((sg*.38, -.04, z)), (.72, .035, .13), M.to_3x3().to_4x4())
    else:
        for z in (.75, 1.75): plank(mb, R, (w/2, -.105, z), (w, .035, .13))
    return mb
def wall_ruin(R, prof, w=2., fill=.03, wrap=False):
    """Muro crollato: prof = altezze da x=0 a x=w. Pietre dentro e fuori, cresta irregolare.
    fill: quanto il riempimento resta sotto la cresta; wrap: texture anche sui fianchi delle pietre in cima."""
    mb = MB(); H = lambda x: (lambda t: lerp(prof[min(int(t), len(prof)-1)], prof[min(int(t)+1, len(prof)-1)], t-int(t)))(max(0, min(1, x/w))*(len(prof)-1)); n = 8
    for i in range(n):
        a, b = w*i/n, w*(i+1)/n; ha, hb = H(a)-fill, H(b)-fill
        for y, fl in ((-.02, 0), (TH+.02, 1)): p = [(a, y, 0), (b, y, 0), (b, y, hb), (a, y, ha)]; quad(mb, p[::-1] if fl else p, PLASTER, (.42, .33, .27))
        quad(mb, [(a, -.02, ha), (b, -.02, hb), (b, TH+.02, hb), (a, TH+.02, ha)], PLASTER, (.42, .33, .27))
    for M in (Matrix(), Matrix.Translation((w, TH, 0)) @ Matrix.Rotation(math.pi, 4, 'Z')):
        mb.M = M; inn = M != Matrix(); z = 0
        while z < max(prof)-.1:
            h = R.uniform(.18, .32); x = 0
            while x < w-.02:
                ww = R.uniform(.25, .7); ww = w-x if w-x-ww < .2 else ww; xm = (w-x-ww/2) if inn else x+ww/2
                if z+h*.85 < min(H(xm), H(xm-ww*.4), H(xm+ww*.4))+.03: dz = R.uniform(-.018, .018); stone(mb, R, x, z+dz, ww, h*R.uniform(.94, 1.12), .13*R.uniform(.85, 1.25))
                x += ww
            z += h
    for M, h_ in ((Matrix.Translation((0, TH, 0)) @ Matrix.Rotation(-math.pi/2, 4, 'Z'), H(0)), (Matrix.Translation((w, 0, 0)) @ Matrix.Rotation(math.pi/2, 4, 'Z'), H(w))):
        mb.M = M; quad(mb, [(-.02, .0, 0), (TH+.02, .0, 0), (TH+.02, .0, h_-max(.12, fill)), (-.02, .0, h_-max(.12, fill))], PLASTER, (.42, .33, .27)); stone_field(mb, R, -.06, TH+.06, 0, h_-.05, .08, row=(.2, .32), wd=(.3, .5))
    x = .0
    while x < w-.1: ww = min(R.uniform(.22, .42), w-x); mb.M = Matrix.Translation((x+ww/2, TH/2, H(x+ww/2)-.32)) @ Matrix.Rotation(-math.pi/2, 4, 'X') @ Matrix.Rotation(R.uniform(-.2, .2), 4, 'Y'); stone(mb, R, -ww/2-.02, -TH/2-.07, ww+.04, TH+.14, R.uniform(.32, .42), wrap=wrap); x += ww
    mb.M = Matrix(); return mb
def foundation(R, w=2.):
    mb = MB(); back_ = [(0, -.02, -.8), (w, -.02, -.8), (w, -.02, .02), (0, -.02, .02)]; quad(mb, back_, PLASTER, (.42, .33, .27)); stone_field(mb, R, 0, w, -.8, 0, .15, row=(.34, .46), wd=(.45, .95)); return mb
def rubble(R):
    mb = MB()
    for i in range((22, 14, 8)[C.lod]):
        s_ = R.uniform(.16, .42); mb.M = Matrix.Translation((R.gauss(0, .55), R.gauss(0, .4), -.02)) @ Matrix.Rotation(R.uniform(0, 6.28), 4, 'Z') @ Matrix.Rotation(-math.pi/2+R.uniform(-.3, .3), 4, 'X'); stone(mb, R, -s_/2, -s_*.36, s_, s_*.72, s_*R.uniform(.4, .7))
    mb.M = Matrix(); return mb
def beams_fallen(R):
    mb = MB()
    for p, q, r_ in (((-1.6, .3, .12), (1.3, -.5, .10), .11), ((-.9, -.9, .10), (.6, 1.0, 1.55), .10), ((1.2, -.8, .1), (.2, 1.1, .32), .09)): log(mb, R, p, q, r_, wob=.16)
    for i in range(4): plank(mb, R, (R.uniform(-1, 1), R.uniform(-.7, .7), .05+.03*i), (1.3, .19, .04), Matrix.Rotation(R.uniform(0, 3), 4, 'Z') @ Matrix.Rotation(R.uniform(-.05, .08), 4, 'Y'))
    return mb
def ring_stack(mb, R, half, z0, z1, d=.12, taper=0):
    """Quattro lati di pietre attorno a un pilastro quadrato (camino)."""
    M0 = mb.M.copy(); z = z0
    while z < z1-.05:
        h = min(R.uniform(.17, .25), z1-z); hf = half-taper*(z-z0)/(z1-z0); off = R.uniform(-.06, .06)
        for q in range(4):
            mb.M = M0 @ Matrix.Rotation(q*math.pi/2, 4, 'Z') @ Matrix.Translation((0, -hf+.06, 0)); cut = off*(1 if q % 2 else -1); e = .035
            if R.random() < .55: stone(mb, R, -hf-e, z, hf+cut+e, h, d, gap=.008); stone(mb, R, cut, z, hf-cut+e, h, d, gap=.008)
            else: stone(mb, R, -hf-e, z, 2*hf+2*e, h, d, gap=.008)
        z += h
    mb.M = M0
def chimney(R):
    mb = MB(); H = 1.25; ring_stack(mb, R, .33, 0, H, .13, taper=.06); ring_stack(mb, R, .37, H, H+.21, .17)
    M0 = mb.M.copy(); b = .28
    for q in range(4):
        mb.M = Matrix.Rotation(q*math.pi/2, 4, 'Z'); quad(mb, [(-b, -b, 0), (b, -b, 0), (b, -b, H+.2), (-b, -b, H+.2)], PLASTER, (.40, .32, .27)); quad(mb, [(b, -.2, H+.02), (-b, -.2, H+.02), (-b, -.2, H+.30), (b, -.2, H+.30)][::1], DARK, .8)
        mb.M = mb.M @ Matrix.Translation((0, 0, H+.18)) @ Matrix.Rotation(-math.pi/2, 4, 'X'); c_ = .50; stone(mb, R, -c_, .18, 2*c_-.32, .32, .12)
    mb.M = Matrix(); quad(mb, [(-b, -b, H+.1), (b, -b, H+.1), (b, b, H+.1), (-b, b, H+.1)], DARK, 1.); mb.M = M0
    return mb
def door_leaf(R):
    mb = MB(); W, H = 1.16, 1.94; x = 0; k = 5
    for i in range(k):
        w = W/k; plank(mb, R, (x+w/2, 0, H/2+R.uniform(-.012, .012)), (w-.008, .05, H), long=2, bev=.008); x += w
    for s_ in (-1, 1):
        for z in (.24, H-.30): plank(mb, R, (W/2-.02, s_*.043, z), (W-.10, .04, .15))
    a = math.atan2(H-.86, W-.2); plank(mb, R, (W/2, .043, H/2-.03), (math.hypot(H-.80, W-.25), .035, .12), Matrix.Rotation(-a, 4, 'Y'))
    for z in (.24, H-.30):
        for q in range(3): lathe(mb, [(.016, 0, .8), (.012, .012, 1.2), (.0, .016, 1.3)], IRON, n=(6, 5, 4)[C.lod]) if False else None
    if C.lod < 2:
        pr = [(W-.10, -.03, .98), (W-.10, -.085, 1.0), (W-.10, -.10, .90), (W-.10, -.085, .80), (W-.10, -.03, .82)]
        for a_, b_ in zip(pr, pr[1:]): log_iron(mb, R, a_, b_)
    return mb
def log_iron(mb, R, a, b):
    a, b = Vector(a), Vector(b); d = (b-a).normalized(); s_ = Vector((1, 0, 0)); t = d.cross(s_); vs = []
    for p in (a, b): vs += [p+(s_*math.cos(k*math.pi/3)+t*math.sin(k*math.pi/3))*.013 for k in range(6)]
    mb.add(vs, [((k+1) % 6, k, 6+k, 6+(k+1) % 6)[::-1] for k in range(6)], [uv(IRON, .2+.1*k, .5) for k in range(6)]*2, [1.]*12)
def steps(R):
    mb = MB()
    for i, (y, z, w) in enumerate(((-.42, .22, 1.35), (-.78, .13, 1.55), (-1.12, .045, 1.75))):
        for q in range(2): plank(mb, R, (R.uniform(-.05, .05), y+.18*q-.09, z), (w+R.uniform(-.08, .08), .172, .075), Matrix.Rotation(R.uniform(-.02, .02), 4, 'Z'), bev=.014)
    for i, (x, y, w, d_) in enumerate(((-1.05, -.42, .85, .55),)):                              # blocco di pietra accanto
        mb.M = Matrix.Translation((x, y-d_/2, 0)); stone_field(mb, R, -w/2, w/2, 0, .30, .10); mb.M = Matrix.Translation((x-w/2, y, 0)) @ Matrix.Rotation(-math.pi/2, 4, 'Z'); stone_field(mb, R, -d_/2, d_/2, 0, .30, .10)
        mb.M = Matrix.Translation((x, y, .28)) @ Matrix.Rotation(-math.pi/2, 4, 'X'); stone_field(mb, R, -w/2, w/2, -d_/2, d_/2, .06, wd=(.35, .5)); mb.M = Matrix()
    return mb
def bench(R):
    mb = MB(); W, D, H = 1.75, .46, .66; stone_field(mb, R, -W/2, W/2, 0, H, .13, y=-D+.1)
    for s_, a in ((-1, -1), (1, 1)): mb.M = Matrix.Translation((s_*(W/2-.10), -D/2, 0)) @ Matrix.Rotation(a*math.pi/2, 4, 'Z'); stone_field(mb, R, -D/2+.02, D/2, 0, H, .12)
    mb.M = Matrix(); plank(mb, R, (0, -D+.04, H+.045), (W+.20, .25, .095), bev=.02); plank(mb, R, (.02, -D+.285, H+.045), (W+.14, .23, .09), bev=.02); return mb
def pot(R, s=1., plant=False):
    mb = MB(); pr = [(0, 0, .6), (.085, 0, .6), (.135, .06, .85), (.158, .13, 1), (.145, .20, 1), (.105, .25, .85), (.10, .262, .55), (.125, .275, 1.05), (.128, .30, 1.1), (.108, .30, .9), (.09, .25, .35), (0, .22, .25)]
    lathe(mb, [(a*s, b*s, c) for a, b, c in pr], TERRA, seed=2, wob=.03)
    if plant:
        for i in range((14, 8, 4)[C.lod]): blade(mb, R, (R.uniform(-.04, .04), R.uniform(-.04, .04), .22*s), R.uniform(.12, .28), .045, R.uniform(.2, .9), R.uniform(0, 6.28), R.choice((0, 2)), .6)
    return mb
def basket(R, rx=.24, h=.2):
    mb = MB(); lathe(mb, [(0, 0, .6), (rx*.72, 0, .55), (rx*.92, h*.35, .95), (rx, h*.8, 1), (rx*1.06, h*.92, .7), (rx*1.07, h, 1.1), (rx*.96, h, .8), (rx*.86, h*.5, .4), (0, h*.25, .3)], WICK, rep=2, wob=.05, seed=5, n=(24, 12, 7)[C.lod]); return mb
def woodpile(R, w=1.3, rows=6):
    mb = MB(); r = .085
    for q in range(rows):
        n = int(w/(2*r))-q//2
        for i in range(n):
            if C.lod == 2 and (i+q) % 2: continue
            x = (i-(n-1)/2)*2*r*1.02+R.uniform(-.015, .015); z = r+q*r*1.72; k = (1, 1, 1.4)[C.lod]
            log(mb, R, (x+R.uniform(-.03, .03), -.62+R.uniform(-.05, .05), z), (x, -.10, z), r*R.uniform(.82, 1.05)*k, wob=.22, seg=1, ends=(1, 0))
    return mb
def post(R, h=EAVE+.02):
    mb = MB(); log(mb, R, (0, 0, -.08), (R.uniform(-.03, .03), 0, h), .15, .135, wob=.13, ends=(0, 1)); return mb
def grass_tuft(R):
    mb = MB()
    for i in range(int(48*max(C.blade, .3))): a = R.uniform(0, 6.28); blade(mb, R, (R.gauss(0, .09), R.gauss(0, .07), -.02), R.uniform(.18, .5), .028*(1, 1.6, 2.4)[C.lod], R.uniform(.2, .7), a, R.choice((0, 1, 1, 3, 2)), .55)
    return mb
def floor(R):
    mb = MB(); n = 1 if C.lod == 2 else 8
    for i in range(n): plank(mb, R, (1, (i+.5)*4./n, .19), (1.99, 4./n-.012, .08), bev=.006)
    quad(mb, [(0, 0, EAVE), (2, 0, EAVE), (2, 4, EAVE), (0, 4, EAVE)][::-1], DARK, 1.); return mb
# ---------- materiali
# ---------- pezzi da esterno: ogni voce di OUTDOOR diventa una cartella con LOD e collisione. Origine al centro a terra.
CLOTH = (PLASTER[0]+.02, PLASTER[1]+.05, PLASTER[2]*.4, PLASTER[3]*.6)
def shift(mb, x=0, y=0, z=0): mb.v = [v+Vector((x, y, z)) for v in mb.v]; return mb
def boulder(mb, R, c, size, rough=.16, flat_base=True):
    """Masso o pietra eretta: sfera squadrata e scolpita dal rumore, base scura."""
    n, m = ((14, 9), (9, 6), (6, 4))[C.lod]; sd = R.uniform(0, 90); r = R.choice(STONES); sq = R.uniform(2.6, 3.6); t0 = R.uniform(.86, 1.); vs, us, cs, fs = [], [], [], []
    for j in range(m+1):
        ph = math.pi*j/m
        for i in range(n+1):
            th = 2*math.pi*(i % n)/n; d = Vector((math.sin(ph)*math.cos(th), math.sin(ph)*math.sin(th), math.cos(ph))); k = sum(abs(q)**sq for q in d)**(-1/sq); p = d*k*(1+rough*1.6*n3(d, 1.5, sd)+rough*.8*n3(d, 3.3, sd))
            z = c[2]+p.z*size[2]/2+size[2]/2*.86; vs.append((c[0]+p.x*size[0]/2, c[1]+p.y*size[1]/2, z)); us.append(uv(r, .5+.44*(p.x*.8+p.y*.6)/1.35, .5+.44*(p.z*.85+p.y*.25)/1.35)); q = t0*lerp(.55, 1, min(1, max(0, (z-c[2])/(size[2]*.35)))); cs.append((q, q*.985, q*.96))
    w = n+1; mb.add(vs, [(j*w+i, (j+1)*w+i, (j+1)*w+i+1, j*w+i+1) for j in range(m) for i in range(n)], us, cs)
SAME_TUFTS = [False]                                                                             # vero = gli stessi fili nei tre modelli: avvicinandosi non spunta erba
def tufts(mb, R, pts, s=1.):
    for x, y in pts:
        for _ in range(5 if SAME_TUFTS[0] else (16, 6, 3)[C.lod]): blade(mb, R, (x+R.gauss(0, .07), y+R.gauss(0, .06), -.03), R.uniform(.16, .42)*s, (.045*(1, 1.25, 1.5)[C.lod] if SAME_TUFTS[0] else .03*(1, 1.8, 2.8)[C.lod]), R.uniform(.2, .7), R.uniform(0, 6.28), R.choice((0, 1, 1, 3)), .55)
def fence(R, kind='a'):
    """Staccionata di pali spaccati, modulo da 3 m. Il palo e' solo a sinistra: la fila si chiude con fence_post."""
    mb = MB(); L = 1.5; lean = {'a': .02, 'b': .07, 'broken': .20}[kind]
    log(mb, R, (-L, 0, -.45), (-L+R.uniform(-lean, lean), R.uniform(-lean, lean), 1.22), .085, .07, wob=.18); log(mb, R, (0, .03, -.45), (R.uniform(-lean, lean), .03+lean, 1.10), .07, .06, wob=.18)
    for z in (.42, .88):
        if kind == 'broken' and z > .5: log(mb, R, (-L-.12, -.07, z), (-.15, -.10, z-.12), .05, .042, wob=.22); log(mb, R, (.25, -.40, .05), (L+.05, -.06, .62), .05, .042, wob=.22); continue
        log(mb, R, (-L-.14, -.08, z+R.uniform(-.03, .03)), (L+.14, -.08, z+R.uniform(-.05, .05)), .052, .044, wob=.22)
    if kind == 'b': log(mb, R, (-L+.1, -.15, .30), (-.05, -.13, 1.02), .040, .034, wob=.22)
    tufts(mb, R, [(-L, -.08), (.05, .1)]+([(.9, -.3)] if kind == 'broken' else [])); return mb
def fence_post(R): mb = MB(); log(mb, R, (0, 0, -.45), (.02, .01, 1.22), .085, .07, wob=.18); tufts(mb, R, [(0, -.08)]); return mb
def fence_gate(R):
    """Cancello aperto, 3 m: due pali grossi e un battente di assi girato verso l'interno."""
    mb = MB()
    for x in (-1.5, 1.5): log(mb, R, (x, 0, -.5), (x+.02, 0, 1.5), .11, .095, wob=.16)
    M = Matrix.Translation((-1.38, .06, 0)) @ Matrix.Rotation(math.radians(68), 4, 'Z'); Q = M.to_3x3().to_4x4()
    for z in (.30, .66, 1.02): plank(mb, R, M @ Vector((1.28, 0, z)), (2.5, .04, .12), Q)
    for x in (.10, 1.28, 2.46): plank(mb, R, M @ Vector((x, -.045, .67)), (.10, .045, 1.05), Q, long=2)
    plank(mb, R, M @ Vector((1.28, .04, .66)), (2.45, .035, .10), Q @ Matrix.Rotation(-.29, 4, 'Y')); tufts(mb, R, [(-1.5, -.1), (1.5, -.1)]); return mb
def drywall(prof, w=3.):
    def go(R): mb = shift(wall_ruin(R, prof, w, .24, True), -w/2, -TH/2); tufts(mb, R, [(R.uniform(-w/2, w/2), s_*.36) for s_ in (-1, 1, -1)]); return mb
    return go
def boundary_stone(R):
    mb = MB(); boulder(mb, R, (0, 0, -.25), (.50, .34, 1.45), .13); boulder(mb, R, (.36, -.10, -.08), (.38, .32, .30)); boulder(mb, R, (-.33, .12, -.07), (.30, .28, .24)); tufts(mb, R, [(.1, -.28), (-.3, -.12)]); return mb
def standing_stone(R):
    mb = MB(); boulder(mb, R, (0, 0, -.5), (1.15, .62, 3.5), .20); boulder(mb, R, (.75, -.25, -.12), (.62, .5, .45)); tufts(mb, R, [(.2, -.45), (-.55, -.2), (.5, .4)]); return mb
def rocks(R):
    mb = MB()
    for p, s_ in (((0, 0, -.2), (1.25, .95, .95)), ((.85, -.3, -.12), (.7, .6, .5)), ((-.75, .25, -.1), (.55, .5, .38)), ((.2, -.75, -.06), (.34, .30, .22))): boulder(mb, R, p, s_, .20)
    tufts(mb, R, [(.5, -.55), (-.5, -.35), (-.9, .5)]); return mb
def sheaf_blades(mb, R, z, rad, k, h, lean, tot):
    for _ in range(max(6, int(tot*(1, .4, .18)[C.lod]))): a = R.uniform(0, 6.28); q = rad*math.sqrt(R.random()); blade(mb, R, (q*math.cos(a), q*math.sin(a), z), h*R.uniform(.7, 1.15), .032*(1, 1.7, 2.8)[C.lod], lean*q/rad, a+R.uniform(-.3, .3), R.choice(k), .75)
def sheaf(R):
    """Covone in piedi, legato a meta'."""
    mb = MB(); lathe(mb, [(.34, -.03, .55), (.27, .28, .85), (.17, .58, .8), (.24, .88, 1.), (.0, .93, .9)], THATCH, n=(16, 9, 6)[C.lod], wob=.12, seed=R.randint(0, 99), rep=2); lathe(mb, [(.176, .54, .6), (.205, .58, 1), (.176, .62, .6)], WICK, n=(16, 9, 6)[C.lod], rep=2); sheaf_blades(mb, R, .80, .23, (1, 1, 3), .42, .55, 90)
    for _ in range((34, 12, 5)[C.lod]): a = R.uniform(0, 6.28); blade(mb, R, (.30*math.cos(a), .30*math.sin(a), .16), -.17, .03, -.5, a, 1, .8)
    return mb
def haystack(R):
    """Pagliaio a cupola con il palo al centro."""
    mb = MB(); sd = R.randint(0, 99); lathe(mb, [(1.18, -.05, .5), (1.36, .35, .8), (1.40, .85, .95), (1.18, 1.45, 1.), (.74, 2.0, 1.), (.30, 2.38, 1.), (.0, 2.50, 1.)], THATCH, n=(28, 14, 8)[C.lod], wob=.14, seed=sd, rep=6); log(mb, R, (0, 0, 2.2), (.05, .02, 2.95), .055, .045, wob=.2)
    for _ in range((520, 130, 40)[C.lod]):
        t = R.random(); z = lerp(.1, 2.35, t); pf = [(1.18, -.05), (1.36, .35), (1.40, .85), (1.18, 1.45), (.74, 2.0), (.30, 2.38), (.0, 2.50)]; q = next(lerp(a_[0], b_[0], (z-a_[1])/(b_[1]-a_[1])) for a_, b_ in zip(pf, pf[1:]) if z <= b_[1])+.02; a = R.uniform(0, 6.28); c_ = Vector((q*math.cos(a), q*math.sin(a), z)); d = Vector((math.cos(a)*(.25 if z < 1 else .75), math.sin(a)*(.25 if z < 1 else .75), -1)).normalized(); h = R.uniform(.16, .34); s_ = Vector((-math.sin(a), math.cos(a), 0))*.016*(1, 1.9, 3.2)[C.lod]; r = BLADES[R.choice((1, 1, 3))]
        mb.add([c_-s_, c_+s_, c_+d*h+Vector((math.cos(a), math.sin(a), 0))*.05], [(0, 1, 2)], [uv(r, 0, .3), uv(r, 1, .3), uv(r, .5, 1)], [.75, .75, 1.], mat=1)
    return mb
def scarecrow(R):
    mb = MB(); log(mb, R, (0, 0, -.4), (.03, .02, 1.95), .055, .045, wob=.2); log(mb, R, (-.82, -.02, 1.42), (.82, .02, 1.50), .04, .034, wob=.2)
    n = (16, 10, 6)[C.lod]; sd = R.randint(0, 99); b0 = len(mb.c); lathe(mb, [(.40, .62, .7), (.33, .95, .9), (.25, 1.22, 1.), (.22, 1.46, 1.), (.09, 1.60, .8)], CLOTH, n=n, wob=.22, seed=sd); mb.c[b0:] = [(c[0]*.62, c[1]*.36, c[2]*.27) for c in mb.c[b0:]]
    for sg in (-1, 1):                                                                           # maniche
        K = MB(); lathe(K, [(.15, 0, .7), (.12, .25, .95), (.10, .52, .9)], CLOTH, n=(10, 7, 5)[C.lod], wob=.2, seed=sd+sg); M = Matrix.Translation((sg*.70, 0, 1.455)) @ Matrix.Rotation(-sg*math.pi/2, 4, 'Y'); b0 = len(mb.v); mb.v += [M @ Vector(v) for v in K.v]; mb.f += [[b0+i for i in f] for f in K.f]; mb.uv += K.uv; mb.c += [(c[0]*.60, c[1]*.35, c[2]*.27) for c in K.c]; mb.m += K.m; mb.sm += K.sm
        for _ in range((14, 7, 3)[C.lod]): blade(mb, R, (sg*.70, 0, 1.46), .0, .03, 0, 0, 1) if False else None
        for _ in range((16, 7, 3)[C.lod]): a = R.uniform(-.5, .5); p = Vector((sg*.68, 0, 1.46)); q = p+Vector((sg*.26, a*.25, R.uniform(-.14, .06))); s_ = Vector((0, .014, .014)); r = BLADES[1]; mb.add([p-s_, p+s_, q], [(0, 1, 2)], [uv(r, 0, .2), uv(r, 1, .2), uv(r, .5, 1)], [.7, .7, 1.], mat=1)
    b0 = len(mb.c); lathe(mb, [(.05, 1.56, .5), (.13, 1.63, .9), (.155, 1.75, 1), (.12, 1.88, 1), (.0, 1.94, .9)], CLOTH, n=n, wob=.10, seed=sd+3); mb.c[b0:] = [(c[0]*.86, c[1]*.70, c[2]*.50) for c in mb.c[b0:]]
    lathe(mb, [(.0, 1.86, .4), (.36, 1.82, .6), (.37, 1.84, 1.05), (.16, 1.92, .9), (.13, 2.06, 1.), (.0, 2.10, 1.)], WICK, n=n, wob=.12, seed=sd+5, rep=2); sheaf_blades(mb, R, .66, .34, (1, 3), -.30, -.35, 60); tufts(mb, R, [(0, -.1)]); return mb
def trough(R):
    mb = MB(); W, D, H = 1.9, .56, .34
    for s_ in (-1, 1):
        for q in range(2): plank(mb, R, (0, s_*(D/2+q*.0), .30+q*.17), (W, .05, .165), Matrix.Rotation(s_*.10, 4, 'X'))
        plank(mb, R, (s_*(W/2-.08), 0, .40), (.05, D, .36), long=1)
        for y in (-.22, .22): log(mb, R, (s_*.68, y*1.25, -.05), (s_*.68, y, .30), .06, wob=.16)
    plank(mb, R, (0, 0, .235), (W-.1, D-.04, .05)); quad(mb, [(-W/2+.1, -D/2+.03, .47), (W/2-.1, -D/2+.03, .47), (W/2-.1, D/2-.03, .47), (-W/2+.1, D/2-.03, .47)], GLASS, (.62, .66, .60)); tufts(mb, R, [(-.8, -.35), (.5, .35)]); return mb
def signpost(R):
    """Cartello senza scritte: le insegne del mondo usano i glifi, da aggiungere come decal."""
    mb = MB(); log(mb, R, (0, 0, -.45), (.05, .02, 2.25), .085, .065, wob=.18)
    for z, a, s_ in ((1.92, 8, 1), (1.56, -24, -1)):
        M = Matrix.Translation((.03, -.09, z)) @ Matrix.Rotation(math.radians(a), 4, 'Z') @ Matrix.Rotation(R.uniform(-.05, .05), 4, 'Y'); plank(mb, R, M @ Vector((s_*.36, 0, 0)), (1.0, .045, .24), M.to_3x3().to_4x4(), bev=.02)
    boulder(mb, R, (.16, -.10, -.08), (.34, .30, .26)); boulder(mb, R, (-.17, .06, -.07), (.28, .26, .22)); tufts(mb, R, [(.05, -.28)]); return mb
def log_steps(R):
    """Scala di tronchi nella terra: 6 gradini, larga 1,6 m, sale di 1,2 m verso +Y di Blender (retro)."""
    mb = MB()
    for i in range(6):
        y = -1.25+.5*i; z = .2*i; log(mb, R, (-.88, y, z+.10), (.88, y+R.uniform(-.03, .03), z+.10), .105, .095, wob=.14)
        for x in (-.72, .72): log(mb, R, (x, y-.13, z-.35), (x, y-.13, z+.24), .035, wob=.2, seg=2)
        p = [(-.85, y, z+.17), (.85, y, z+.17), (.85, y+.52, z+.185), (-.85, y+.52, z+.185)]; quad(mb, p, TURF, (.60, .47, .36), [(.1, .4), (.5, .4), (.5, .55), (.1, .55)])
        for s_ in (-1, 1): q = [(s_*.85, y, z-.5), (s_*.85, y+.52, z-.5), (s_*.85, y+.52, z+.185), (s_*.85, y, z+.17)]; quad(mb, q if s_ > 0 else q[::-1], TURF, (.42, .33, .26), [(0, .4), (.15, .4), (.15, .6), (0, .6)])
    tufts(mb, R, [(s_*.95, y) for s_ in (-1, 1) for y in (-1.1, -.1, .9)]); return mb
def boardwalk(R):
    """Passerella di assi, modulo da 2 m lungo X, larga 1,3 m."""
    mb = MB()
    for y in (-.42, .42): log(mb, R, (-1.0, y, .06), (1.0, y, .06), .075, .075, wob=.12, ends=(1, 1))
    for i in range(9): plank(mb, R, (-1+(i+.5)*2/9, R.uniform(-.03, .03), .165), (2/9-.018, 1.3+R.uniform(-.08, .08), .05), Matrix.Rotation(R.uniform(-.02, .02), 4, 'Z'), long=1)
    tufts(mb, R, [(-.6, -.72), (.45, .72)]); return mb
def watchtower(R):
    """Torre di guardia di legno, base 3 m, piano a 6,6 m, colmo a circa 10 m."""
    mb = MB(); F = 6.6; hb, ht = 1.42, 1.05; at = lambda z: lerp(hb, ht, min(z, F)/F)
    for sx in (-1, 1):
        for sy in (-1, 1): log(mb, R, (sx*hb, sy*hb, -.8), (sx*ht, sy*ht, F+2.15), .15, .11, wob=.14)
    for z0, z1 in ((.5, 3.2), (3.5, 6.2)):
        for q in range(4):
            mb.M = Matrix.Rotation(q*math.pi/2, 4, 'Z'); a, b = at(z0), at(z1); log(mb, R, (-a, -a-.12, z0), (b, -b-.12, z1), .065, .055, wob=.18); log(mb, R, (a, -a-.02, z0), (-b, -b-.02, z1), .065, .055, wob=.18); log(mb, R, (-b-.2, -b-.05, z1+.14), (b+.2, -b-.05, z1+.14), .085, .08, wob=.14)
    mb.M = Matrix(); P_ = 1.55
    for y in (-1.1, 0, 1.1): log(mb, R, (-P_-.12, y, F-.14), (P_+.12, y, F-.14), .10, wob=.12)
    n = 11
    for i in range(n):
        y = -P_+(i+.5)*2*P_/n
        if y > .75: plank(mb, R, (.40, y, F), (2*P_-.80, 2*P_/n-.015, .06))
        else: plank(mb, R, (0, y, F), (2*P_+R.uniform(-.06, .06), 2*P_/n-.015, .06))
    for q in range(4):                                                                          # parapetto
        mb.M = Matrix.Rotation(q*math.pi/2, 4, 'Z')
        for i in range(8): x = -P_+.1+(i+.5)*(2*P_-.2)/8; plank(mb, R, (x, -P_+.05, F+.52), (.30, .04, .92+R.uniform(-.06, .08)), Matrix.Rotation(R.uniform(-.02, .02), 4, 'Y'), long=2)
        log(mb, R, (-P_-.06, -P_, F+.98), (P_+.06, -P_, F+.98), .055, .05, wob=.16)
        E, zt, ap = 1.95, F+2.10, F+3.45; k = 7                                                 # tetto a padiglione di assi
        for i in range(k):
            x0, x1 = -E+2*E*i/k, -E+2*E*(i+1)/k; t0, t1 = 1-abs(x0)/E, 1-abs(x1)/E; pt = lambda x, t, dz=0: Vector((x, -E*(1-t), lerp(zt, ap, t)+dz)); o_ = .035*(i % 2)
            if i == k//2: pts = [pt(x0, 0, o_), pt(x1, 0, o_), pt(x1, t1, o_), pt(0, 1, o_), pt(x0, t0, o_)]; us = [(0, .05), (0, .95), (.8, .95), (1, .5), (.8, .05)]
            else: pts = [pt(x0, 0, o_), pt(x1, 0, o_), pt(x1, t1, o_), pt(x0, t0, o_)]; us = [(0, .05), (0, .95), (.8, .95), (.8, .05)]
            r = R.choice(WOODS); c_ = R.uniform(.78, 1.); quad(mb, pts, r, c_, us); quad(mb, [p+Vector((0, 0, -.05)) for p in pts][::-1], r, .55, us[::-1])
            quad(mb, [pts[0]+Vector((0, 0, -.05)), pts[1]+Vector((0, 0, -.05)), pts[1], pts[0]], r, .7)
        log(mb, R, (-E-.05, -E-.05, zt+.02), (0, 0, ap+.05), .06, .055, wob=.14)
        log(mb, R, (-1.25, -1.10, F+2.02), (1.25, -1.10, F+2.02), .08, wob=.12)
    mb.M = Matrix()
    for x in (-1.32, -.78): log(mb, R, (x, 2.05, -.1), (x, 1.12, F+.9), .055, .048, wob=.12)      # scala a pioli sul retro
    for i in range(19): z = .3+i*.345; y = lerp(2.05, 1.12, (z+.1)/(F+1)); log(mb, R, (-1.40, y-.0, z), (-.70, y, z), .026, wob=.14, seg=1)
    tufts(mb, R, [(sx*1.5, sy*1.5) for sx in (-1, 1) for sy in (-1, 1)]); return mb
OUTDOOR = {   # nome: (funzione, scatole di collisione (min, max))
 "fence_a": (lambda R: fence(R, 'a'), [((-1.55, -.14, 0), (1.55, .10, 1.2))]), "fence_b": (lambda R: fence(R, 'b'), [((-1.55, -.16, 0), (1.55, .10, 1.2))]), "fence_broken": (lambda R: fence(R, 'broken'), [((-1.6, -.14, 0), (.1, .12, 1.1))]),
 "fence_post": (fence_post, [((-.09, -.09, 0), (.09, .09, 1.2))]), "fence_gate": (fence_gate, [((-1.62, -.12, 0), (-1.38, .12, 1.5)), ((1.38, -.12, 0), (1.62, .12, 1.5)), ((-1.42, .05, 0), (-.40, 2.45, 1.2))]),
 "drystone_a": (drywall((1.02, .96, 1.05, 1.0, 1.02)), [((-1.5, -.24, 0), (1.5, .24, 1.05))]), "drystone_b": (drywall((1.0, 1.08, .92, 1.04, 1.0)), [((-1.5, -.24, 0), (1.5, .24, 1.05))]), "drystone_broken": (drywall((1.0, .85, .35, .22, .42, .9, 1.0)), [((-1.5, -.24, 0), (-.7, .24, .95)), ((-.7, -.24, 0), (.8, .24, .32)), ((.8, -.24, 0), (1.5, .24, .95))]),
 "drystone_end": (drywall((1.0, .95, .80, .50, .28)), [((-1.5, -.24, 0), (.2, .24, .95)), ((.2, -.24, 0), (1.5, .24, .5))]),
 "boundary_stone": (boundary_stone, [((-.25, -.17, 0), (.25, .17, 1.1))]), "standing_stone": (standing_stone, [((-.55, -.3, 0), (.55, .3, 2.8))]), "field_rocks": (rocks, [((-.6, -.45, 0), (.6, .45, .7)), ((.5, -.6, 0), (1.2, 0, .35))]),
 "sheaf": (sheaf, [((-.24, -.24, 0), (.24, .24, 1.1))]), "haystack": (haystack, [((-1.1, -1.1, 0), (1.1, 1.1, 1.5)), ((-.6, -.6, 1.5), (.6, .6, 2.3))]), "scarecrow": (scarecrow, [((-.2, -.2, 0), (.2, .2, 2.0))]), "trough": (trough, [((-.98, -.32, 0), (.98, .32, .56))]),
 "signpost": (signpost, [((-.1, -.1, 0), (.12, .1, 2.2))]), "log_steps": (log_steps, None), "boardwalk": (boardwalk, [((-1, -.65, 0), (1, .65, .19))]),
 "watchtower": (watchtower, [((sx*1.42-.16, sy*1.42-.16, 0), (sx*1.42+.16, sy*1.42+.16, 2.5)) for sx in (-1, 1) for sy in (-1, 1)]+[((-1.55, -1.55, 6.5), (1.55, 1.55, 6.65))])}
def materials():
    alb = bpy.data.images.load(f"{TEX}/hp_house_kit_albedo.png"); nrm = bpy.data.images.load(f"{TEX}/hp_house_kit_normal.png"); nrm.colorspace_settings.name = 'Non-Color'; out = []
    for name, two in (("M_HP_HouseKit", False), ("M_HP_HouseGrass", True)):
        m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .92; b.inputs["Specular IOR Level"].default_value = .15
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = alb; ca = nt.nodes.new("ShaderNodeVertexColor"); ca.layer_name = "Col"; mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1
        nt.links.new(t.outputs[0], mx.inputs[6]); nt.links.new(ca.outputs[0], mx.inputs[7]); nt.links.new(mx.outputs[2], b.inputs["Base Color"])
        if not two:
            tn = nt.nodes.new("ShaderNodeTexImage"); tn.image = nrm; nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs[0].default_value = .4; nt.links.new(tn.outputs[0], nm.inputs[1]); nt.links.new(nm.outputs[0], b.inputs["Normal"])
        m.use_backface_culling = not two; out.append(m)
    return out
FAST = "--fast" in sys.argv
bpy.ops.wm.read_factory_settings(use_empty=True); MATS = materials(); sc = bpy.context.scene
KIT = {"wall_stone_a": lambda R: wall_stone(R), "wall_stone_b": lambda R: wall_stone(R), "wall_plaster_door": lambda R: wall_plaster(R, "door"), "wall_plaster_window": lambda R: wall_plaster(R, "window"),
       "gable": gable, "roof_mid": lambda R: roof(R), "roof_end_l": lambda R: roof(R, x_end=(.55, 0)), "roof_end_r": lambda R: roof(R, x_end=(0, .55)), "chimney": chimney, "door_leaf": door_leaf, "steps": steps, "porch": porch, "bench": bench,
       "pot_a": lambda R: pot(R, 1.15), "pot_plant": lambda R: pot(R, 1.05, True), "basket_low": lambda R: basket(R, .27, .15), "basket_tall": lambda R: basket(R, .24, .30), "woodpile": woodpile, "post": post, "grass_tuft": grass_tuft, "floor": floor}
def T(x, y, z=0, rz=0, s=1.): return Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rz), 4, 'Z') @ Matrix.Scale(s, 4)
TUFT = [("grass_tuft", T(*p)) for p in ((.45, -.55), (3.0, -.62), (-.6, .3))]
def shell(L, front, side=('wall_stone_b', 'wall_stone_a'), cover='', gab='gable'):
    """Guscio di lunghezza L: facciata data, retro e fianchi in pietra, tetto e timpani."""
    P = []; x = 0
    for k, w in front: P.append((k, T(x, 0))); x += w
    P += [(side[i % 2], T(L-2*i, 4, 0, 180)) for i in range(L//2)]
    P += [(side[0], T(L, 0, 0, 90)), (side[1], T(L, 2, 0, 90)), (side[0], T(0, 4, 0, -90)), (side[1], T(0, 2, 0, -90)), (gab, T(L, 0, EAVE, 90)), (gab, T(0, 4, EAVE, -90))]
    P += [(f"roof_{cover}end_l", T(0, 2))]+[(f"roof_{cover}mid", T(2*i, 2)) for i in range(1, L//2-1)]+[(f"roof_{cover}end_r", T(L-2, 2))]
    P += [("post", T(.02, -.16)), ("post", T(L+.10, 4.08)), ("post", T(-.06, 4.08))]+[("floor", T(2*i, 0)) for i in range(L//2)]; return P
def dr(x, a): return ("door_leaf", T(x+.41, -.16, .26, a))
def found(L): return [("foundation", T(2*i, 0)) for i in range(L//2)]+[("foundation", T(L-2*i, 4, 0, 180)) for i in range(L//2)]+[("foundation", T(L, 2*i, 0, 90)) for i in (0, 1)]+[("foundation", T(0, 4-2*i, 0, -90)) for i in (0, 1)]
def tuft(*p): return [("grass_tuft", T(*q)) for q in p]
HP, D, W_, HS = ("wall_half_plaster", 1), ("wall_plaster_door", 2), ("wall_plaster_window", 2), ("wall_half_stone", 1)
CZ = EAVE+1.03
HOUSES = {
 "house_a": (6, 1, shell(6, [HP, D, W_, HS])+[("porch", T(2, 0)), ("chimney", T(4.35, 2.25, CZ)), dr(1, -62), ("steps", T(2, 0)), ("bench", T(4.12, -.12)), ("pot_a", T(.96, -.62, .31)), ("pot_plant", T(3.62, -.42, .76)), ("basket_low", T(4.72, -.40, .76)), ("basket_tall", T(5.35, -.62)), ("woodpile", T(-.05, 1.55, 0, -90)), ("woodpile", T(6.05, 2.6, 0, 90))]+tuft((3.1, -.62), (5.9, -.4), (6.6, .6), (-.6, .3))),
 "house_b": (6, 3, shell(6, [("wall_stone_window", 2), HS, ("wall_stone_door", 2), HS])+[("porch", T(4, 0)), ("chimney", T(1.3, 2.6, CZ-.25, 14, .95)), dr(3, -6), ("steps", T(4, 0)), ("pot_plant", T(2.9, -.62, .31)), ("woodpile", T(1.05, -.05)), ("basket_tall", T(5.6, -.6))]+tuft((2.1, -.5), (5.9, -.3), (6.5, 1.8), (-.5, .5))),
 "house_long": (8, 3, shell(8, [HS, W_, D, W_, HS])+[("chimney", T(6.6, 1.7, CZ, 12)), dr(3, -95), ("steps", T(4, 0)), ("bench", T(6.3, -.12)), ("pot_a", T(5.75, -.42, .76, 40)), ("basket_tall", T(1.2, -.62)), ("basket_low", T(1.75, -.7)), ("woodpile", T(8.05, 1.5, 0, 90)), ("woodpile", T(8.05, 2.75, 0, 90))]+tuft((.5, -.5), (2.5, -.6), (7.4, -.6), (8.6, .4))),
 "house_thatch": (6, 3, shell(6, [W_, HP, D, HS], cover="thatch_", gab="gable_steep")+[("chimney", T(1.5, 2.2, EAVE+1.75, 5)), dr(3, -20), ("steps", T(4, 0)), ("bench", T(1.0, -.12)), ("pot_plant", T(.5, -.42, .76)), ("pot_a", T(1.5, -.44, .76, 80, .8)), ("basket_tall", T(5.5, -.55)), ("woodpile", T(6.05, 1.4, 0, 90))]+tuft((2.4, -.5), (5.9, -.5), (-.5, .6))),
 "barn": (8, 3, shell(8, [("wall_plank", 2), ("wall_half_plank", 1), ("wall_barn_door", 2), ("wall_half_plank", 1), ("wall_plank", 2)], side=("wall_plank", "wall_plank"), cover="plank_")+[("post", T(8.02, -.16)), ("basket_tall", T(2.3, -.6)), ("basket_tall", T(2.75, -.45, 0, 50, .8)), ("woodpile", T(6.8, -.05))]+tuft((.4, -.4), (5.6, -.5), (8.6, 1.))),
 "house_ruin": (6, 2, [("ruin_corner", T(0, 0)), ("ruin_low", T(4, 0)), ("ruin_corner", T(6, 0, 0, 90)), ("ruin_low", T(6, 2, 0, 90)), ("ruin_mid", T(6, 4, 0, 180)), ("ruin_high", T(4, 4, 0, 180)), ("ruin_corner", T(2, 4, 0, 180)), ("ruin_gable", T(0, 4, 0, -90)), ("ruin_mid", T(0, 2, 0, -90)), ("rubble", T(3.2, -.5)), ("rubble", T(6.7, 2.8, 0, 70)), ("rubble", T(1.6, 1.6, 0, 200)), ("beams_fallen", T(3.4, 2.2)), ("post", T(-.06, 4.08)), ("post", T(.02, -.16))]+tuft((2.2, 1.0), (4.6, 2.9), (.8, -.4), (5.2, -.5), (4.0, .9), (7.2, 1.7)))}
for L_, _, pl_ in HOUSES.values(): pl_ += found(L_)
RISES = {"house_thatch": 2.0}
# eta' e usura: tinta della casa (pietra e legno), cosi' le case dello stesso villaggio non sono identiche
TINT = {"house_a": (1, 1, 1), "house_b": (.93, .94, .95), "house_long": (.97, .92, .88), "house_thatch": (1, .97, .93), "barn": (.86, .87, .90), "house_ruin": (.84, .88, .84)}
# primo muro frontale: la facciata e' 1 m di pietra+intonaco, porta 2 m, finestra 2 m (+1 m di pietra): moduli da 1 m ai lati
def half_plank(R): return wall_plank(R, "solid", 1.)
def styled(rise, fn):
    def go(R):
        global RISE
        o, RISE = RISE, rise
        try: return fn(R)
        finally: RISE = o
    return go
def half(R):
    global XW
    XW = 0; mb = MB(); back(mb, 1); stone_field(mb, R, 0, 1, 0, 1.05, .14, top_jag=.1); plaster(mb, R, 0, 1, 1.0, EAVE); return mb
def half_stone(R): return wall_stone(R, 1.)
KIT["wall_stone_door"] = lambda R: wall_plaster(R, "door_stone"); KIT["wall_stone_window"] = lambda R: wall_plaster(R, "window_stone")
KIT["wall_half_plaster"] = half; KIT["wall_half_stone"] = half_stone
KIT.update({"wall_plank": wall_plank, "wall_barn_door": lambda R: wall_plank(R, "barn"), "wall_half_plank": half_plank, "gable_steep": styled(2.0, gable), "rubble": rubble, "foundation": foundation, "beams_fallen": beams_fallen,
  "ruin_corner": lambda R: wall_ruin(R, (2.2, 1.9, 1.5, .9, .7)), "ruin_low": lambda R: wall_ruin(R, (.7, .55, .8, .45, .3)), "ruin_gable": lambda R: wall_ruin(R, (2.2, 2.5, 2.9, 2.7, 1.6)), "ruin_high": lambda R: wall_ruin(R, (2.3, 2.1, 2.35, 1.9, 1.7)), "ruin_mid": lambda R: wall_ruin(R, (1.6, 2.0, 1.4, 1.0, .7))})
for cv, ri in (("thatch", 2.0), ("plank", 1.25)):
    for nm, xe in (("mid", (0, 0)), ("end_l", (.55, 0)), ("end_r", (0, .55))): KIT[f"roof_{cv}_{nm}"] = styled(ri, lambda R, xe=xe, cv=cv: roof(R, x_end=xe, cover=cv))
def collision(L, door, places, name, col):
    """Scatole semplici: muri con il vano porta aperto, due falde, gradini, panca, camino, legnaie."""
    vs, fs = [], []
    def box(M, a, b):
        k = len(vs); vs.extend(M @ Vector((x, y, z)) for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])); fs.extend(tuple(k+i for i in f) for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)))
    I = Matrix(); d0, d1 = door+.42, door+1.58; Y = -.12
    for a, b in (((-.12, Y, 0), (d0, TH, EAVE)), ((d1, Y, 0), (L+.12, TH, EAVE)), ((d0, Y, 2.2), (d1, TH, EAVE)), ((-.12, 4-TH, 0), (L+.12, 4.12, EAVE)), ((-.12, 0, 0), (TH, 4, EAVE)), ((L-TH, 0, 0), (L+.12, 4, EAVE)), ((-.12, -.12, -.8), (L+.12, 4.12, .23))): box(I, a, b)
    if name.startswith('house_ruin'):
        vs.clear(); fs.clear()
        for a, b in (((-.12, -.12, 0), (2, TH, 1.6)), ((4, -.12, 0), (6.12, TH, .6)), ((6-TH, 0, 0), (6.12, 2, 1.6)), ((6-TH, 2, 0), (6.12, 4, .6)), ((-.12, 4-TH, 0), (6.12, 4.12, 1.6)), ((-.12, 0, 0), (TH, 4, 2.0))): box(I, a, b)
        me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); o = bpy.data.objects.new(name, me); col.objects.link(o); return o
    if name.startswith('barn'): d0, d1 = 3.24, 4.76; vs.clear(); fs.clear(); [box(I, a, b) for a, b in (((-.12, Y, 0), (d0, TH, EAVE)), ((d1, Y, 0), (L+.12, TH, EAVE)), ((d0, Y, 2.15), (d1, TH, EAVE)), ((-.12, 4-TH, 0), (L+.12, 4.12, EAVE)), ((-.12, 0, 0), (TH, 4, EAVE)), ((L-TH, 0, 0), (L+.12, 4, EAVE)), ((-.12, -.12, -.8), (L+.12, 4.12, .23)))]
    hw = DEP/2+OVH; z0, z1 = roof_z(1), roof_z(0); an = math.atan2(z1-z0, hw); ln = math.hypot(hw, z1-z0)
    for sg in (-1, 1): box(Matrix.Translation((0, 2, z1-.02)) @ Matrix.Rotation(-sg*an, 4, 'X'), (-.55, 0 if sg > 0 else -ln, -.22), (L+.55, ln if sg > 0 else 0, 0))
    for k, M in places:
        if k == "steps": box(M @ Matrix.Translation((0, -1.24, .02)) @ Matrix.Rotation(math.atan2(.24, 1.1), 4, 'X'), (-.75, 0, -.12), (.75, 1.16, 0))
        if k == "bench": box(M, (-.95, -.60, 0), (.95, .1, .75))
        if k == "chimney": box(M, (-.45, -.45, -.4), (.45, .45, 1.5))
        if k == "woodpile": box(M, (-.68, -.66, 0), (.68, 0, .95))
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); o = bpy.data.objects.new(name, me); col.objects.link(o); return o
stats = {"moduli": {}, "case": {}}; tri = lambda me: sum(len(p.vertices)-2 for p in me.polygons)
for lod in (0, 1, 2):
    C = LodCfg(lod); C.stone_n, C.blade, C.wide = (8, .54, 1.22) if lod == 0 else (C.stone_n, C.blade, 1.); col = bpy.data.collections.new(f"KIT_LOD{lod}"); sc.collection.children.link(col); me = {}
    for i, (k, fn) in enumerate(KIT.items()):
        o = fn(random.Random(101+i*17)).obj(f"hp_{k}_LOD{lod}", col); me[k] = o.data; stats["moduli"].setdefault(k, []).append(tri(o.data)); o.location = ((i % 7)*4.5, 14+(i//7)*7, 0)
    for v, (L, door, places) in HOUSES.items():
        hc = bpy.data.collections.new(f"HOUSE_{v}_LOD{lod}"); sc.collection.children.link(hc)
        for j, (k, M) in enumerate(places): h = bpy.data.objects.new(f"casa_{v}{lod}_{j:02d}_{k}", me[k]); hc.objects.link(h); h.matrix_world = M
        stats["case"].setdefault(v, []).append(sum(tri(me[k]) for k, _ in places))
        RISE = RISES.get(v, 1.25)
        if lod == 0: cc = bpy.data.collections.new(f"COL_{v}"); sc.collection.children.link(cc); collision(L, door, places, f"{v}_col-colonly", cc)
        RISE = 1.25
print("STATS", json.dumps(stats)); json.dump(stats, open(f"{OUT}/stats.json", "w"), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=f"{OUT}/hp_house_kit.blend")
import struct
def patch(path, kit="hp_house_kit"):
    """Toglie le immagini incorporate e punta all'atlante condiviso: Godot carica una sola texture per tutti gli edifici."""
    b = open(path, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; g = json.loads(b[20:20+n]); binb = b[20+n+8:]
    for m in g["meshes"]: m["primitives"].reverse()   # Godot 4.7.2 non legge i colori dei vertici sulla prima superficie: davanti va l'erba, che ne fa a meno
    for im in g.get("images", []): im.pop("bufferView"); im["uri"] = "../hp_house_kit/hp_house_kit_normal.png" if "normal" in im["name"] else f"../{kit}/{kit}_albedo.png"; im["mimeType"] = "image/png"
    import numpy as np; buf = bytearray(binb)                                                 # via i triangoli di area nulla (poli di massi e coni)
    def acc(i, t, k): a = g["accessors"][i]; v = g["bufferViews"][a["bufferView"]]; o = v.get("byteOffset", 0)+a.get("byteOffset", 0); return np.frombuffer(bytes(buf), t, a["count"]*k, o).reshape(-1, k), o
    for m in g["meshes"]:
        for p in m["primitives"]:
            a = g["accessors"][p["indices"]]; t = {5123: "<u2", 5125: "<u4"}[a["componentType"]]; f, o = acc(p["indices"], t, 1); f = f.reshape(-1, 3); v, _ = acc(p["attributes"]["POSITION"], "<f4", 3)
            f = f[np.linalg.norm(np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]]), axis=1) > 1e-7]; d = f.astype(t).tobytes(); buf[o:o+len(d)] = d; a["count"] = f.size; [a.pop(q, None) for q in ("min", "max")]
    binb = bytes(buf)
    j = json.dumps(g, separators=(",", ":")).encode(); j += b" "*(-len(j) % 4); open(path, "wb").write(struct.pack("<4sII", b"glTF", 2, 12+8+len(j)+8+len(binb))+struct.pack("<I4s", len(j), b"JSON")+j+struct.pack("<I4s", len(binb), b"BIN\0")+binb)
from PIL import Image as PI
SMALL = tempfile.mkdtemp()
for im in list(bpy.data.images):                                                              # segnaposto minuscoli: vengono tolti dal GLB
    if im.filepath: p = f"{SMALL}/{os.path.basename(im.filepath)}"; PI.new("RGB", (4, 4), (128, 128, 255)).save(p); im.filepath = p; im.reload()
def export(o, path, imgs=True):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_format='GLB', export_vertex_color='ACTIVE', export_yup=True, export_animations=False)
    if imgs: patch(path)
for v, (L, door, places) in HOUSES.items():
    os.makedirs(f"{OUT}/glb/{v}", exist_ok=True); ctr = Matrix.Translation((-L/2, -DEP/2, 0))
    for lod in (0, 1, 2):
        src = bpy.data.collections[f"HOUSE_{v}_LOD{lod}"]; cp = []
        for o in src.objects: c = o.copy(); c.data = o.data.copy(); c.matrix_world = ctr @ o.matrix_world; sc.collection.objects.link(c); cp.append(c)
        bpy.context.view_layer.update(); bpy.ops.object.select_all(action='DESELECT'); [c.select_set(True) for c in cp]; bpy.context.view_layer.objects.active = cp[0]; bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        o.name = o.data.name = v+("" if not lod else f"_LOD{lod}"); t = TINT[v]; ca = o.data.color_attributes["Col"]
        for c in ca.data: k = c.color; c.color = (k[0]*t[0], k[1]*t[1], k[2]*t[2], 1)
        bpy.data.materials["M_HP_HouseGrass"].use_backface_culling = False
        export(o, f"{OUT}/glb/{v}/{v}{'' if not lod else f'_LOD{lod}'}.glb"); d = o.dimensions
        if lod == 0: stats.setdefault("misure_xyz_m", {})[v] = [round(d.x, 2), round(d.y, 2), round(max((o.matrix_world @ Vector(c)).z for c in o.bound_box), 2)]
        bpy.data.objects.remove(o)
    c = bpy.data.collections[f"COL_{v}"].objects[0]; c.data.transform(ctr); export(c, f"{OUT}/glb/{v}/{v}_collision.glb", False)
oc = bpy.data.collections.new("OUTDOOR"); sc.collection.children.link(oc)
for i, (v, (fn, boxes)) in enumerate(OUTDOOR.items()):
    os.makedirs(f"{OUT}/glb/{v}", exist_ok=True)
    for lod in (0, 1, 2):
        C = LodCfg(lod); o = fn(random.Random(701+i*13)).obj(v+("" if not lod else f"_LOD{lod}"), oc); bpy.context.view_layer.update()
        assert any(p.material_index == 1 for p in o.data.polygons), v   # serve un filo d'erba: vedi patch()
        export(o, f"{OUT}/glb/{v}/{v}{'' if not lod else f'_LOD{lod}'}.glb"); stats.setdefault("esterni", {}).setdefault(v, []).append(tri(o.data))
        if lod == 0: d = o.dimensions; stats["misure_xyz_m"][v] = [round(d.x, 2), round(d.y, 2), round(max((Vector(c)).z for c in o.bound_box), 2)]
        o.location = ((i % 7)*4.5, -14-(i//7)*7-lod*30, 0)
    if boxes is None: boxes = [((-.88, -1.35+.5*k, -.5), (.88, 1.77, .2*(k+1))) for k in range(6)]     # log_steps
    vs, fs = [], []
    for a, b in boxes: k = len(vs); vs += [(x, y, z) for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])]; fs += [tuple(k+q for q in f) for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
    me = bpy.data.meshes.new(v+"_col-colonly"); me.from_pydata(vs, [], fs); c = bpy.data.objects.new(v+"_col-colonly", me); oc.objects.link(c); export(c, f"{OUT}/glb/{v}/{v}_collision.glb", False)
json.dump(stats, open(f"{OUT}/stats.json", "w"), indent=1); print("MISURE", stats["misure_xyz_m"]); print("OK", round(time.time()-T0, 1))
