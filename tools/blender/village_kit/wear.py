# Usura: intonaco scrostato e macchiato, travi sbozzate, tegole rotte e muschio, ferramenta, oggetti appoggiati ai muri.
# Si carica dopo parts.py e ne sostituisce le primitive. Usa un generatore proprio (seme dalla posizione): la disposizione degli edifici non cambia.
_beam, _door, _win, _roof_face, _arch_win, _round_win = beam, door, win, roof_face, arch_win, round_win
OPEN, SCARS = [], []
def opening(mb, w, h, z=0): OPEN.append((mb.M @ Vector((0, 0, z+h/2)), max(w, .1)/2+.12, h/2+.10, mb.M.to_3x3() @ Vector((1, 0, 0))))
def arch_win(mb, R, w=.55, h=1.2, *a, **k): opening(mb, w+.2, h); return _arch_win(mb, R, w, h, *a, **k)
def round_win(mb, R, r=.36): opening(mb, 2*r+.2, 2*r+.2, -r-.1); return _round_win(mb, R, r)
def patch_stones(mb, R, w, h, k, z0=0, base=True):
    """Come prima, ma ogni macchia di pietre e' registrata: prune la toglie se cade su una porta o una finestra."""
    if base: stone_field(mb, R, 0, w, z0-.25, z0+.30, .09, row=(.26, .32), wd=(.35, .75), top_jag=.10)
    for _ in range(k if C.lod < 2 else k//2):
        x, z = R.uniform(.2, max(.3, w-.9)), z0+R.uniform(.45, max(.5, h-.5))
        for q in range(3): v0, f0 = len(mb.v), len(mb.f); x_, z_ = x+R.uniform(-.1, .35)+.3*q, z+.21*(q % 2); a = R.uniform(.28, .42); stone(mb, R, x_, z_, a, .2, .05, .015); SCARS.append((mb.M @ Vector((x_+a/2, 0, z_+.1)), a*.35, .06, v0, len(mb.v), f0, len(mb.f)))
def prune(mb):
    """Toglie gli strappi d'intonaco finiti sopra porte e finestre."""
    dead, kept = [], {}
    for c, hw, hh, v0, v1, f0, f1, *w in SCARS:
        for o, ow, oh, X in OPEN:
            d = c-o; s_ = d.dot(X); q = (d-X*s_); q.z = 0
            if q.length < .5 and abs(s_) < hw+ow and abs(d.z) < hh+oh: dead.append((v0, v1, f0, f1)); break
        else:
            if not w: continue
            g = kept.setdefault(w[0], [])                                                         # per ogni muro: al massimo w[1] strappi, mai sovrapposti
            if len(g) >= w[1] or any((c-a).length < (hw+b)*1.1 for a, b in g): dead.append((v0, v1, f0, f1))
            else: g.append((c, hw))
    for v0, v1, f0, f1 in sorted(dead, reverse=True):
        n = v1-v0
        for L in (mb.v, mb.c): del L[v0:v1]
        for L in (mb.f, mb.uv, mb.m, mb.sm): del L[f0:f1]
        for i in range(f0, len(mb.f)): mb.f[i] = [k-n if k >= v1 else k for k in mb.f[i]]
        for H in globals().get('HOLES', ()): H['f0'] -= (f1-f0)*(H['f0'] >= f1); H['f1'] -= (f1-f0)*(H['f1'] >= f1)
        if 'SKIP' in globals(): SKIP[:] = [(a-(f1-f0)*(a >= f1), b-(f1-f0)*(b >= f1)) for a, b in SKIP]
def own(mb, *k):
    """Generatore legato alla posizione nel pezzo, uguale in tutti i LOD."""
    p = mb.M @ Vector((0, 0, 0)); a = mb.M.to_3x3() @ Vector((1, 0, 0)); return random.Random(repr([round(q*50) for q in (*p, a.x, a.y, *k)]))
class _Mute(MB):
    """Assorbe la geometria vecchia: serve solo a consumare gli stessi numeri casuali."""
    def add(s, *a, **k): pass
def soil(p, foot=.75):
    """Sporco dell'intonaco: schizzi di fango in basso, colature, macchie larghe calde e fredde. p in coordinate dell'edificio."""
    s_ = p.x+p.y*1.31; big = n3((p.x, p.y, p.z), .45, 21); r, g, b = [1+.24*big+k for k in (.05*big, 0, -.09*big)]
    top = .75+1.0*max(0, .5+n3((s_*1.7, 0, 0), 1., 23)); k = max(0, 1-p.z/top)*(1.2-foot)*1.9 if p.z < top else 0; k = min(.62, k); r, g, b = lerp(r, r*.60, k), lerp(g, g*.53, k), lerp(b, b*.42, k)
    q = max(0, n3((s_*2.1, p.z*.13, 0), 1., 25)-.10)*1.1; q = min(.50, q*1.7); return lerp(r, r*.62, q), lerp(g, g*.60, q), lerp(b, b*.58, q)
def brick(mb, x, z, w, h, y, d, r, e):
    a, b, c = w/2, h/2, .012; P_ = [(x-a, y, z-b), (x+a, y, z-b), (x+a, y, z+b), (x-a, y, z+b), (x-a+c, y-d, z-b+c), (x+a-c, y-d, z-b+c), (x+a-c, y-d, z+b-c), (x-a+c, y-d, z+b-c)]
    mb.add(P_, [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], [uv(r, .2+.5*((q[0]-x)/w+.5), .2+.5*((q[2]-z)/h+.5)) for q in P_], [e*.35]*4+[e]*4, smooth=False)
def scar(mb, W, surf, x, z, w, h, kind='brick', wall=()):
    v0, f0 = len(mb.v), len(mb.f); scar_(mb, W, surf, x, z, w, h, kind); SCARS.append((mb.M @ Vector((x, 0, z)), w*.62, h*.62, v0, len(mb.v), f0, len(mb.f), *wall))
def scar_(mb, W, surf, x, z, w, h, kind):
    """Intonaco caduto: labbro rialzato e spezzato, sotto si vedono mattoni o pietre; una crepa parte dal bordo."""
    n = L3(18, 11, 7); sd = W.uniform(0, 99); O = []
    for i in range(n): a = 2*math.pi*i/n; k = 1+.42*n3((math.cos(a), math.sin(a), sd), 1.5)+W.uniform(-.09, .09)*(C.lod == 0); O.append((x+w/2*math.cos(a)*k, z+h/2*math.sin(a)*k))
    y0 = lambda a, b: surf(a, b); lev = min(y0(*p) for p in O+[(x, z)]); inn = [(a, lev-.004, b) for a, b in O]; lip = [(a+(a-x)*.03, y0(a, b)-.034, b+(b-z)*.03) for a, b in O]; out = [(x+(a-x)*1.24+W.uniform(-.02, .02), y0(x+(a-x)*1.24, z+(b-z)*1.24)+.006, z+(b-z)*1.24) for a, b in O]
    vs = inn+lip+out; cs = [(.30, .24, .19)]*n+[1.12]*n+[tuple(.92*q for q in soil(mb.M @ Vector(p))) for p in out]; F = [f for i in range(n) for j in [(i+1) % n] for f in ((n+i, n+j, j, i)[::-1], (2*n+i, 2*n+j, n+j, n+i))]
    mb.add(vs, F, [uv(PLASTER, tri_wave(p[0]/4), tri_wave(p[2]/2.4)) for p in vs], cs, smooth=False)
    o = mb.t if hasattr(mb, 't') else None; mb.t = None; mb.add(inn, [tuple(range(n))], [uv(PLASTER, tri_wave(p[0]/2), tri_wave(p[2]/2)) for p in inn], [(.30, .24, .19)]*n, smooth=False)
    ang = lambda a, b: max(1e-3, math.hypot((a-x)/(w/2), (b-z)/(h/2)))
    def inside(a, b, m=.86): t = math.atan2((b-z)/(h/2), (a-x)/(w/2)) % (2*math.pi); i = t/(2*math.pi)*n; p, q = O[int(i) % n], O[(int(i)+1) % n]; return ang(a, b) < m*lerp(ang(*p), ang(*q), i % 1)
    bw, bh = (.235, .082) if kind == 'brick' else (.27, .16); bw, bh = bw*L3(1, 1.5, 3), bh*L3(1, 1.6, 3); mb.t = hx('#B4704E') if kind == 'brick' else hx('#B9AA90'); zz = z-h; r_ = 0
    while zz < z+h:
        xx = x-w+(r_ % 2)*bw/2
        while xx < x+w:
            if inside(xx, zz) and W.random() > .07: brick(mb, xx, zz, bw*W.uniform(.86, .95)*(1 if kind == 'brick' else W.uniform(.7, 1)), bh*.86, lev-.003, W.uniform(.012, .030), W.choice(S_PAINT), W.uniform(.70, 1.08))
            xx += bw
        zz += bh; r_ += 1
    mb.t = o
    if C.lod == 0:                                                                                # crepe
        for _ in range(2):
            i = W.randrange(n); a, b = O[i]; dx, dz = (a-x)/w, (b-z)/h; l = math.hypot(dx, dz); dx, dz = dx/l, dz/l; pts = [(a, b)]
            for _ in range(5): dx, dz = dx+W.uniform(-.7, .7), dz+W.uniform(-.7, .7); l = math.hypot(dx, dz); dx, dz = dx/l, dz/l; pts.append((pts[-1][0]+dx*.11, pts[-1][1]+dz*.11))
            if min(p[0] for p in pts) < .05 or min(p[1] for p in pts) < .05: continue
            v = [(p[0]+s_*.007*(1-i/5), surf(*p)-.006, p[1]-s_*.007*(1-i/5)) for i, p in enumerate(pts) for s_ in (-1, 1)]; mb.add(v, [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(5)]+[(2*i+2, 2*i+3, 2*i+1, 2*i) for i in range(5)], [uv(PLASTER, .5, .5)]*12, [(.34, .27, .22)]*12, smooth=False)
def plaster_wall(mb, R, w, h, z0=0, foot=.75, st=None):
    st = st or L3(.30, .9, 2.); nx, nz = max(1, round(w/st)), max(1, round(h/st)); sd = R.uniform(0, 50); W = own(mb, w, h, z0)
    surf = lambda x, z: -.03*n3((x+sd, 0, z-z0), 1.3)*(1 if .01 < x < w-.01 else 0)
    def col(u, v): k = soil(mb.M @ Vector((w*u, 0, z0+h*v)), foot)[0:3]; q = lerp(.5+foot*.5, 1, min(1, v*2.2))*(1-.08*(v > .95)); return tuple(q*a for a in k)
    sheet(mb, lambda u, v: Vector((w*u, surf(w*u, z0+h*v), z0+h*v)), nx, nz, PLASTER, col, lambda u, v: (tri_wave((u*w+sd)/4.), tri_wave((v*h+z0)/2.4)))
    if w < 1.4 or h < 1.2: return
    low = max(z0, 0); kind = W.choice(('brick', 'brick', 'stone')); area = w*(z0+h-low); most = 1+(area > 5)+(area > 10); wall = (repr([round(q*20) for q in mb.M @ Vector((w/2, 0, z0))]), most)
    for i in range(most*4):                                                                       # piu' tentativi del necessario: prune toglie quelli su porte e finestre e tiene i primi
        a, b = W.uniform(.45, .95), W.uniform(.38, .80); hi = z0+h-b*.62-.05; lo = min(hi, low+b*.62+(.10 if foot < .8 else .05)); e = i % 3
        x = W.uniform(a*.62, max(a*.63, w-a*.62)) if e == 2 else W.choice((a*.62+.05, w-a*.62-.05)); z = lerp(lo, hi, (W.uniform(.25, .60), W.uniform(.75, 1), W.uniform(.2, 1))[e])
        if a*1.24 < w and hi > low and (C.lod < 2 or a*b > .35): scar(mb, W, surf, x, z, a, b, kind, wall)
def drum(mb, R, r, z0, z1, r1=None, n=None, foot=.75, wob=.012):
    r1 = r if r1 is None else r1; sd = R.uniform(0, 50); n = n or L3(32, 16, 10)
    f = lambda u, v: (lambda k: Vector((math.cos(2*math.pi*u)*k, math.sin(2*math.pi*u)*k, lerp(z0, z1, v))))(lerp(r, r1, v)*(1+wob*n3((math.cos(2*math.pi*u)*2, math.sin(2*math.pi*u)*2, v*3+sd), 1.4)))
    sheet(mb, f, n, L3(max(5, round((z1-z0)/.5)), 3, 1), PLASTER, lambda u, v: tuple(lerp(.5+foot*.5, 1, min(1, v*2.4))*q for q in soil(mb.M @ f(u, v), foot)), lambda u, v: (tri_wave(u*4), v*.95))
    if r < 1.3 or z1-z0 < 1.6: return
    W = own(mb, r, z0, z1); kind = W.choice(('brick', 'stone')); low = max(z0, 0)
    for _ in range(round(r*1.6)):
        z = W.choice((low+W.uniform(.5, 1.1), W.uniform(low+.5, z1-.5))); rr = lerp(r, r1, (z-z0)/(z1-z0)); lean = math.degrees(math.atan2(r-r1, z1-z0)); w = W.uniform(.45, .85); h = W.uniform(.4, .75)
        with on_drum(mb, rr, W.uniform(0, 360), z, -lean): scar(mb, W, lambda x, q: rr-math.sqrt(max(.01, rr*rr-x*x))-.012, 0, 0, w, h, kind)
def beam(mb, R, a, b, t=.16, d=.14):
    """Trave sbozzata ad ascia: asse un po' curvo, spigoli consumati e chiari, fenditure e cavicchi."""
    t, d = t*BK, d*lerp(1, BK, .6)
    if C.lod == 2: return _beam(mb, R, a, b, t, d)
    mu = _Mute(); mu.M = mb.M; _beam(mu, R, a, b, t, d); W = own(mb, *a, *b); A, B = Vector((a[0], 0, a[1])), Vector((b[0], 0, b[1])); L = (B-A).length; X = (B-A)/L; Z = Vector((-X.z, 0, X.x)); A -= X*.01; L += .02; m = L3(max(2, round(L/.42)), 1, 1); r = W.choice(WOODS); e = W.uniform(.80, 1.02); u0 = W.uniform(0, max(0, 1-L/2.2)); sd = W.uniform(0, 99); t *= W.uniform(.90, 1.14); vs, cs, us = [], [], []
    yc = -d*.32; c = min(.034, t*.2, d*.25)
    for i in range(m+1):
        s_ = i/m; bow = .020*min(1, L)*n3((s_*L*.9, 0, sd), 1.) if 0 < i < m else 0; k = 1+.10*n3((s_*L*1.7, 3, sd), 1.); T, D = t/2*k, d/2*(1+.08*n3((s_*L*1.7, 7, sd), 1.))
        for (y, z, w_) in ((D, -T, .55), (-D+c, -T, .74), (-D, -T+c, 1.12), (-D, T-c, 1.14), (-D+c, T, 1.02), (D, T, .85)):
            j = (W.uniform(-.006, .006), W.uniform(-.006, .006)) if C.lod == 0 else (0, 0); vs.append(A+X*(L*s_)+Vector((0, yc+y+j[0], 0))+Z*(z+bow+j[1])); cs.append(e*w_*(1+.10*n3((s_*L*3, y*9, z*9+sd), 1.)))
        us += [uv(r, u0+s_*L/2.2, q) for q in (.05, .22, .30, .70, .78, .95)]
    F = [(6*i+k, 6*(i+1)+k, 6*(i+1)+k+1, 6*i+k+1) for i in range(m) for k in range(5)]; mb.add(vs, F, us, cs, smooth=False)
    for i, f in ((0, (0, 1, 2, 3, 4, 5)), (m, (5, 4, 3, 2, 1, 0))): q = [vs[6*i+k] for k in f]; mb.add(q, [tuple(range(6))], [uv(ENDS[0], .5+.35*math.cos(k), .5+.35*math.sin(k)) for k in range(6)], [.8]*6, smooth=False)
    if C.lod: return
    yf = yc-d/2
    if L > .8:
        for s_ in (.10/L, 1-.10/L):                                                               # cavicchi
            p = A+X*(L*s_)+Vector((0, yf-.004, 0))+Z*W.uniform(-.02, .02); q = [p+X*math.cos(k*math.pi/3)*.017+Z*math.sin(k*math.pi/3)*.017 for k in range(6)]; mb.add(q+[v+Vector((0, -.012, 0)) for v in q], [tuple(range(6, 12))]+[(k, (k+1) % 6, 6+(k+1) % 6, 6+k) for k in range(6)], [uv(ENDS[0], .5, .5)]*12, [.35]*6+[.78]*6, smooth=False)
        for _ in range(1+(L > 1.8)):                                                              # fenditure
            s0 = W.uniform(.15, .6)*L; l = W.uniform(.18, .42)*min(1.3, L); z = W.uniform(-.22, .22)*t; P_ = [A+X*(s0+l*u)+Vector((0, yf-.007, 0))+Z*(z+v) for u, v in ((0, 0), (.35, -.006), (1, .004), (.45, .007))]; mb.add(P_, [(0, 1, 2, 3)], [uv(DARK, .5, .5)]*4, [.8]*4, smooth=False)
def iron_strap(mb, x0, x1, z, y, w=.055, n=3):
    """Bandella di ferro battuto con punta a goccia e chiodi."""
    s_ = 1 if x1 > x0 else -1; L = abs(x1-x0); P_ = [(0, -.5), (.80*L, -.32), (.86*L, -.85), (L, 0), (.86*L, .85), (.80*L, .32), (0, .5)]; f = [(x0+s_*a, y-.012, z+b*w) for a, b in P_]; k = [(a, y+.01, b) for a, _, b in f]; m = len(f); F = [tuple(range(m))]+[(m+i, m+(i+1) % m, (i+1) % m, i) for i in range(m)]
    mb.add(f+k, F if s_ > 0 else [q[::-1] for q in F], [uv(IRON, .2+.5*i/m, .5) for i in range(m)]*2, [1.15]*m+[.5]*m, smooth=False)
    for i in range(n): x = x0+s_*L*(.10+.62*i/max(1, n-1)); c = [(x+math.cos(q*math.pi/2+.8)*.012, y-.012, z+math.sin(q*math.pi/2+.8)*.012) for q in range(4)]; mb.add(c+[(x, y-.024, z)], [(q, (q+1) % 4, 4) for q in range(4)], [uv(IRON, .5, .5)]*5, [.7]*4+[1.5], smooth=False)
def door(mb, R, w=1.1, h=2.1, arch=True, col=None, stones=True, step=True, open_=False):
    opening(mb, w+.5, h+.35); n0 = len(DOORS); _door(mb, R, w, h, arch, col, stones, step, open_)
    if C.lod: return
    for lf, *_ in DOORS[n0:]:
        M, t = lf.M.copy(), lf.t; lf.t = None
        try:
            for z in (.35, h*.62): iron_strap(lf, .01, w*.80, z, -.062, .075, 4)
            y = -.055; q = [(w*.76, y, h*.46-.10), (w*.84, y, h*.46-.10), (w*.84, y, h*.46+.10), (w*.76, y, h*.46+.10)]; lf.add(q, [(0, 1, 2, 3)], [uv(IRON, .3, .3)]*4, [.9, .9, 1.2, 1.2], smooth=False)
        finally: lf.M, lf.t = M, t
def win(mb, R, w=.7, h=.8, arch=False, shutters=None, box=False, frame='#8A6A4C', lit=False):
    opening(mb, w+(.75 if shutters else .2), h+.2, -.1); _win(mb, R, w, h, arch, shutters, box, frame, lit)
    if C.lod: return
    W = own(mb, w, h); o, mb.t = getattr(mb, 't', None), None
    try:
        if shutters:
            for sg in (-1, 1): [iron_strap(mb, sg*(w/2+.02), sg*(w/2+.34), h*q, -.098, .045, 2) for q in (.25, .75)]
        for sg in (-1, 1): iron_strap(mb, sg*(w/2+.10), sg*(w/2+.10-.12), -.02, -.196, .04, 1)
        for sg in (-1, 1):                                                                        # colature sotto il davanzale
            x = sg*(w/2+.02); l = W.uniform(.25, .55); 
    finally: mb.t = o
def roof_face(mb, R, f, cover='shingle', col='#6B7078', su=.36, sv=.30, T=.14, curved=1, under=True):
    """Come prima, poi usura: file di tegole con qualche pezzo scivolato o rotto e cuscini di muschio verso la gronda."""
    b = len(mb.v); n_f = len(mb.f); _roof_face(mb, R, f, cover, col, su, sv, T, curved, under)
    if cover == 'thatch' or C.lod == 2: return
    W = own(mb, *f(0, 0), *f(1, 1)); step = 8; end = len(mb.v); start = end; 
    e = .02; p0, p1, p2 = f(.5-e, .3), f(.5+e, .3), f(.5, .3+e); n = (p1-p0).cross(p2-p0).normalized(); n = -n if n.z < 0 else n; M3 = mb.M.to_3x3(); nw = M3 @ n; dw = M3 @ (f(.5, .2)-f(.5, .3)).normalized(); cnt = (end-b)
    k = (cnt-(cnt % 8))//8; tiles = TILES.get('n', 0); s0 = end-tiles*8
    for i in range(tiles):
        s_ = s0+8*i; c = sum((mb.v[s_+q] for q in range(8)), Vector())/8; g = n3(c, .75, 31); q = W.random()
        lich = max(0, g-.05)*1.5; mul = (1-.22*lich, 1-.02*lich, 1-.45*lich) if cover != 'slate' else (1-.10*lich, 1+.06*lich, 1-.32*lich); dk = (1-.28*max(0, n3(c, 1.1, 33)))*W.choice((1, 1, 1, .84, .72, 1.12)); wm_ = W.gauss(0, .05); mul = (mul[0]*(1+wm_), mul[1], mul[2]*(1-wm_))
        for j in range(8): mb.c[s_+j] = tuple(min(1, a*m*dk) for a, m in zip(mb.c[s_+j], mul))
        if q < .035:                                                                              # scivolata e storta
            sl = W.uniform(.05, .13); r_ = Matrix.Rotation(W.gauss(0, .16), 3, nw)
            for j in range(8): mb.v[s_+j] = c+r_ @ (mb.v[s_+j]-c)+dw*sl+nw*.012
        elif q < .075 and cover != 'coppo':                                                       # angolo spezzato
            j = W.choice((0, 1)); mv = (mb.v[s_+3-j]-mb.v[s_+j])*W.uniform(.22, .5)
            for o_ in (0, 4): mb.v[s_+o_+j] = mb.v[s_+o_+j]+mv
            mb.v[s_+(7-j)] = mb.v[s_+(7-j)]+mv
        elif q < .12:                                                                             # sollevata
            for j in range(8):
                if j in (0, 1, 4, 5): mb.v[s_+j] = mb.v[s_+j]+nw*W.uniform(.018, .05)
    Lw = wide(f, 0)
    for _ in range(L3(int(Lw*2.6), int(Lw), 0)):
        u, v = W.random(), W.random()**2.2*.8; p = f(u, v)
        if n3(mb.M @ p, .75, 31) < -.02: continue
        with tint(mb, W.choice(('#7E9A4A', '#90A552', '#6B8A40'))):
            for _ in range(L3(3, 1, 1)): s_ = W.uniform(.045, .105); d_ = (f(min(1, u+.01), v)-p); chunk(mb, W, p+n*.05+(f(u, max(0, v-.02))-p).normalized()*W.uniform(-.1, .1)+(d_.normalized()*W.uniform(-.12, .12) if d_.length else Vector()), (s_*1.3, s_, s_*.62), fine=False)
TILES = {}
# ---------- oggetti appoggiati ai muri: X lungo il muro, muro a y = 0, fuori verso -Y
def sack(mb, R, x, y, s=1., col='#C9B48A', lean=0):
    with put(mb, x, y, 0, R.uniform(0, 360), lean, 0, s), tint(mb, col): lathe(mb, [(0, 0, .6), (.20, .01, .7), (.25, .14, .95), (.22, .36, 1), (.13, .50, .9), (.07, .54, .55), (.11, .62, 1.), (.0, .60, .5)], PLASTER, n=L3(12, 8, 5), wob=.14, seed=R.randrange(99))
    with put(mb, x, y, 0, 0, lean, 0, s): wrap(mb, 0, 0, .54, .082, 2)
def pail(mb, R, x, y, full=None):
    with put(mb, x, y, 0, R.uniform(0, 360)): barrel(mb, R, .16, .27, liquid=full); cord(mb, [Vector((math.cos(a)*.15, 0, .26+math.sin(a)*.17)) for a in (math.pi*i/L3(8, 5, 3) for i in range(L3(9, 6, 4)))], .009, '#5F564C')
def broom(mb, R, x):
    a, b = Vector((x, -.34, .30)), Vector((x+R.uniform(-.12, .12), -.05, 1.52)); log(mb, R, a, b, .020, .017, wob=.12, seg=3); d = (a-b).normalized()
    with tint(mb, '#C9A860'):
        for i in range(L3(22, 9, 3)): q = a+d*.30+Vector((R.gauss(0, .055), R.gauss(0, .03), 0)); log(mb, R, a+Vector((R.gauss(0, .014), R.gauss(0, .014), 0)), q, .010*L3(1, 1.6, 3), .006*L3(1, 1.6, 3), wob=.1, seg=1, ends=(0, 0))
    if C.lod < 2: wrap(mb, a.x, a.y, a.z-.03, .036, 3)
def lean_planks(mb, R, x, w=.7):
    for i in range(4):
        h = R.uniform(1.15, 1.95); q = x-w/2+w*(i+.5)/4; o = .34+.05*i; an = math.atan2(o-.04, h)
        with put(mb, q, -o, 0, R.uniform(-6, 6), 0, R.uniform(-3, 3)), tint(mb, R.choice(('#A08A6E', '#8C7760', '#B39A78'))): plank(mb, R, (0, math.sin(an)*h/2, math.cos(an)*h/2), (.17, .032, h), Matrix.Rotation(-an, 4, 'X'), long=2)
def wood_rick(mb, R, x, w=1.2, h=.85):
    """Catasta di ciocchi spaccati, teste chiare verso fuori."""
    r = .075*L3(1, 1.35, 2.2); z = r; k = 0
    while z < h:
        n = int(w/(2*r)); 
        for i in range(n):
            q = x-w/2+(i+.5+.5*(k % 2))*w/n
            if q > x+w/2-r*.5 or z > h*.75 and R.random() < .35: continue
            s_ = r*R.uniform(.80, 1.12); y = R.uniform(-.03, .03); log(mb, R, (q, -.06, z), (q+R.uniform(-.02, .02), -.44+y, z+R.uniform(-.01, .01)), s_, s_, wob=.28, seg=1, ends=(0, 1))
        z += r*1.72; k += 1
    for sg in (-1, 1): log(mb, R, (x+sg*(w/2+.05), -.25, -.05), (x+sg*(w/2+.08), -.25, h+.14), .035, .03, wob=.1, seg=2)
def wall_coil(mb, R, x):
    """Matassa di corda e falcetto appesi a due pioli."""
    for q in (x-.22, x+.22): log(mb, R, (q, .02, 1.52), (q, -.15, 1.56), .020, wob=.1, seg=1)
    for i in range(L3(4, 2, 1)): r_ = .15+.012*i; cord(mb, [Vector((x-.22+math.cos(a)*r_*.72, -.055-.022*i, 1.38+math.sin(a)*r_*1.25)) for a in (2*math.pi*j/L3(14, 8, 5) for j in range(L3(15, 9, 6)))], .016)
    log(mb, R, (x+.22, -.07, 1.56), (x+.20, -.07, 1.28), .017, wob=.1, seg=1); m = L3(7, 4, 3); P_ = [Vector((x+.20+.17*math.sin(a)*1.1, -.07, 1.28-.17*(1-math.cos(a)))) for a in (2.5*i/m for i in range(m+1))]; c_ = Vector((x+.25, -.07, 1.14)); w_ = [p+(c_-p)*(.24*math.sin(math.pi*(i+.6)/(m+1.2))) for i, p in enumerate(P_)]
    vs = P_+w_; F = [(i, i+1, m+2+i, m+1+i) for i in range(m)]; mb.add(vs, F+[f[::-1] for f in F], [uv(IRON, .5, .5)]*len(vs), [1.]*len(P_)+[1.6]*len(w_), smooth=False)
def cart_wheel(mb, R, x):
    with put(mb, x, -.24, .50, R.uniform(-8, 8), 14): wheel(mb, R, .46, .07)
def jars(mb, R, x):
    for i, s_ in enumerate((1.25, .9, .7)): merge(mb, pot(R, s_, i == 1), x-.34+.36*i, -.26-.06*(i % 2))
def casks(mb, R, x):
    for q, s_ in ((x-.32, .30), (x+.30, .25)):
        with put(mb, q, -.36, 0): barrel(mb, R, s_, s_*2.5)
PROPS = {'rick': (1.45, .52, 1.05, lambda mb, R, x: wood_rick(mb, R, x), 1), 'sacks': (.95, .55, .75, lambda mb, R, x: (sack(mb, R, x-.24, -.28), sack(mb, R, x+.24, -.27, .9, '#B8A47E'), sack(mb, R, x+.02, -.52, .72, '#D6C6A0', 0)), 0), 'broom': (.45, .42, 1.6, broom, 0), 'planks': (.9, .55, 2.0, lean_planks, 0), 'coil': (.75, .16, 1.75, wall_coil, 0),
    'wheel': (1.05, .40, 1.05, cart_wheel, 0), 'jars': (1.05, .45, .7, jars, 0), 'casks': (1.15, .70, .8, casks, 1), 'pail': (.42, .40, .55, lambda mb, R, x: pail(mb, R, x, -.22, '#7FA0A6'), 0), 'crate': (.70, .62, .9, lambda mb, R, x: crate_at(mb, R, x), 0)}
def crate_at(mb, R, x):
    with put(mb, x, -.34, 0, R.uniform(-9, 9)): crate(mb, R, .52, .40); heap(mb, R, 0, 0, .26, .34, .34, R.choice(('#B4532E', '#8E9A48', '#D9A441')), 9, .10)
SPOTS = {}
def clutter(mb, name, i, box, front=True, sides=(0, 1, 2, 3)):
    """Riempie i tratti di muro liberi: prova una posizione alla volta e la tiene solo se non tocca nulla di gia' costruito (porte, finestre, scale)."""
    extra = []
    if C.lod == 0:
        W = random.Random(4000+i*17); (x0, y0, z0), (x1, y1, _) = box; V = [v for v in mb.v if -.2 < v.z < 2.2]; SPOTS[name] = S = []; bag = []; mine = list(who(name))
        for q, (x, y, rz, L) in enumerate(face_sides(x0, x1, y0, y1)):
            if q not in sides: continue
            M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(rz), 4, 'Z'); I = M.inverted(); loc = [I @ v for v in V]; loc = [p for p in loc if -1. < p.y < -.02]; dr = [(I @ Vector(d[1])).x+s_*0 for d in DOORS for s_ in (0,) if abs((I @ Vector(d[1])).y) < 1.2]; op = [(I @ o[0]).x for o in OPEN if abs((I @ o[0]).y) < .6 and (I @ o[0]).z < 2.6]; want = min(4, max(1, round(L/2.0))) if q else 3
            for turn in range(150):
                if want == 0: break
                if not bag: bag = list(COMMON); W.shuffle(bag)
                if mine and turn < 100: bag.insert(0, mine.pop(0)); own_ = True
                else: own_ = False
                k = bag[0]; w, d, h, _f, _c = PROPS[k]; a = W.uniform(w/2+.12, max(w/2+.13, L-w/2-.12))
                if h > 1.2 and any(abs(t-a) < w/2+.62 for t in op): (mine if own_ else bag).append(bag.pop(0)); continue
                if L < w+.3 or any(-1.0-w/2 < a-t < 2.0+w/2 for t in dr) or any(abs(p.x-a) < w/2+.04 and -d < p.y < -.19 and .10 < p.z < h for p in loc): (mine if own_ else bag).append(bag.pop(0)); continue
                sh = min(.17, max([0]+[-p.y for p in loc if p.y >= -.19 and abs(p.x-a) < w/2 and .05 < p.z < h])); S.append((k, q, a, W.randrange(9999), sh*.8)); bag.pop(0); want -= 1; loc += [Vector((a+w*(u/8-.5), -.25, z)) for u in range(9) for z in (.2, .5, .9)]
        if mine: print('SENZA POSTO', name, mine)
    for k, q, a, sd, sh in SPOTS.get(name, []):
        x, y, rz, L = face_sides(box[0][0], box[1][0], box[0][1], box[1][1])[q]
        with put(mb, x, y, 0, rz), put(mb, 0, -sh, 0):
            PROPS[k][3](mb, random.Random(sd), a)
            if PROPS[k][4]: w, d, h = PROPS[k][:3]; c = [mb.M @ Vector(p) for p in ((a-w/2+.1, -d, 0), (a+w/2-.1, 0, 0))]; extra.append(((min(p.x for p in c), min(p.y for p in c), -.2), (max(p.x for p in c), max(p.y for p in c), h*.85)))
    return extra
