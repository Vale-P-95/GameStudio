# ---------- pezzi del villaggio: tinte, tetti a scandole, muri tondi, telai di legno, porte, arredi di bottega
from contextlib import contextmanager
W_NAT, W_PAINT, S_NAT, S_PAINT = WOODS[:4], WOODS[4:], STONES[:8], STONES[8:]
WOODS, STONES = W_NAT, S_NAT
LITC = rect(2012, 1500, 72, 72, 8); FIRE = (LITC[0]+LITC[2]*.6, LITC[1], LITC[2]*.4, LITC[3])          # cella accesa dell'atlante (light.py): u = 0 brace, 1 fiamma
_add = MB.add
def _tadd(s, vs, fs, uvs, cs, mat=0, smooth=True):
    t = getattr(s, 't', None)
    _add(s, vs, fs, uvs, [tuple(min(1., q*k) for q, k in zip(c if isinstance(c, tuple) else (c, c, c), t)) for c in cs] if t else cs, mat, smooth)
MB.add = _tadd
def hx(h, base=.80, sat=.80):
    c = [(int(h[i:i+2], 16)/255)**2.2 for i in (1, 3, 5)]; g = .3*c[0]+.59*c[1]+.11*c[2]; return tuple((g+(q-g)*sat)/base for q in c)
@contextmanager
def tint(mb, h, neutral=True):
    """Tinge i pezzi: con neutral usa legni e pietre quasi bianchi dell'atlante, altrimenti moltiplica il colore naturale."""
    global WOODS, STONES
    o = (getattr(mb, 't', None), WOODS, STONES); mb.t = hx(h) if neutral else hx(h, .55)
    if neutral: WOODS, STONES = W_PAINT, S_PAINT
    try: yield
    finally: mb.t, WOODS, STONES = o
@contextmanager
def put(mb, x=0, y=0, z=0, rz=0, rx=0, ry=0, s=1.):
    o = mb.M.copy(); mb.M = o @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rz), 4, 'Z') @ Matrix.Rotation(math.radians(rx), 4, 'X') @ Matrix.Rotation(math.radians(ry), 4, 'Y') @ Matrix.Scale(s, 4)
    try: yield
    finally: mb.M = o
def merge(mb, o, x=0, y=0, z=0, rz=0, s=1.):
    M = mb.M @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rz), 4, 'Z') @ Matrix.Scale(s, 4); b = len(mb.v); mb.v += [M @ Vector(v) for v in o.v]; mb.f += [[b+i for i in f] for f in o.f]; mb.uv += o.uv; mb.c += o.c; mb.m += o.m; mb.sm += o.sm
def L3(a, b, c): return (a, b, c)[C.lod]
def face_sides(x0, x1, y0, y1):
    """Le quattro facce di una pianta rettangolare: X locale lungo il muro, -Y verso l'esterno. Ordine: fronte, destra, retro, sinistra."""
    return ((x0, y0, 0, x1-x0), (x1, y0, 90, y1-y0), (x1, y1, 180, x1-x0), (x0, y1, -90, y1-y0))
def sheet(mb, f, nu, nv, r, cs=1., uvf=None, flip=False, smooth=True):
    vs = [f(i/nu, j/nv) for i in range(nu+1) for j in range(nv+1)]; m = nv+1; uvf = uvf or (lambda u, v: (u, v)); F = [(i*m+j, (i+1)*m+j, (i+1)*m+j+1, i*m+j+1) for i in range(nu) for j in range(nv)]
    mb.add(vs, [g[::-1] for g in F] if flip else F, [uv(r, *uvf(i/nu, j/nv)) for i in range(nu+1) for j in range(nv+1)], [cs(i/nu, j/nv) if callable(cs) else cs for i in range(nu+1) for j in range(nv+1)], smooth=smooth)
def wide(f, v, n=6): p = [f(i/n, v) for i in range(n+1)]; return sum((b-a).length for a, b in zip(p, p[1:]))
def roof_face(mb, R, f, cover='shingle', col='#6B7078', su=.36, sv=.30, T=.14, curved=1, under=True):
    """Falda su una superficie f(u, v), v = 0 in gronda e 1 al colmo. cover: shingle (scandole o ardesia), coppo, thatch."""
    e = .02; a, b, c = f(.5-e, .3), f(.5+e, .3), f(.5, .3+e); flip = (b-a).cross(c-a).dot(Vector((0, 0, 1))+Vector((a.x, a.y, 0))*.15) < 0; up = lambda p, q, w: ((q-p).cross(w-p).normalized())*(-1 if flip else 1)
    Lv = sum((f(.5, (i+1)/8)-f(.5, i/8)).length for i in range(8)); nu = L3(8, 5, 3)*curved; nv = L3(6, 4, 3)
    nrm = lambda u, v: up(f(u, v), f(min(1, u+e), v) if u < .5 else f(u, v)*2-f(u-e, v), f(u, min(1, v+e)) if v < .9 else f(u, v)*2-f(u, v-e))
    if under:
        low = lambda u, v: f(u, v)-Vector((0, 0, T))
        WD = W_NAT[1]; sheet(mb, low, nu, nv, WD, .55, lambda u, v: (tri_wave(u*3), tri_wave(v*2)), flip=not flip)
        ER, EC = (THATCH, .80) if cover == 'thatch' else (WD, .6); n_e = L3(16, 8, 4)*curved if cover == 'thatch' else nu; L_e = wide(f, 0)
        sheet(mb, lambda u, v: f(u, 0)-Vector((0, 0, T*(1-v))), n_e, 1, ER, (lambda u, v: lerp(.52, .9, v)) if cover == 'thatch' else EC, lambda u, v: (tri_wave(u*L_e/2.2), .55+.4*v) if cover == 'thatch' else (tri_wave(u*3), .3+.2*v), flip=flip)
        for q in (0, 1): sheet(mb, lambda u, v, q=q: f(q, u)-Vector((0, 0, T*(1-v)))+(nrm(q, u)*.15*v if cover == 'thatch' else Vector()), nv, 1, ER, EC, lambda u, v: (u, .3+.2*v), flip=flip == (q == 1))
    if cover == 'thatch':
        mt = getattr(mb, 't', None); n_t = max(2, round(Lv/.85)); wu = wide(f, 0)
        for k in range(n_t):
            v0, v1 = max(0, k/n_t-.02), min(1, (k+1.3)/n_t); g = lambda u, v: (lambda vv: f(u, vv)+nrm(u, vv)*(.13*(1-v)+.02))(lerp(v0, v1, v)); rep = max(1, round(wu/2.2))
            sheet(mb, lambda u, v: g(u, 0)-nrm(u, v0)*(.155*(1-v)), L3(14, 8, 5)*curved, 1, THATCH, lambda u, v: lerp(.42, .80, v), lambda u, v: (tri_wave(u*rep), .6+.3*v), flip=flip)
            sheet(mb, g, L3(14, 8, 5)*curved, L3(3, 2, 1), THATCH, lambda u, v: lerp(.90, 1., min(1, v*2)), lambda u, v: (tri_wave(u*rep), lerp(.64, 1, v)), flip=flip)
            N = int(wide(f, v0)*L3(26, 9, 3.5)); wm = L3(.045, .10, .22)
            for _ in range(N):
                u = R.random(); p = g(u, 0); d = (g(u, 0)-g(u, .3)).normalized(); s_ = (f(min(1, u+.01), v0)-f(max(0, u-.01), v0)).normalized()*wm/2; h = R.uniform(.10, .26); r = (THATCH[0]+R.uniform(0, .95)*THATCH[2], THATCH[1]+.05*THATCH[3], THATCH[2]*.03, THATCH[3]*.4)
                q0 = p-d*.10+nrm(u, v0)*.02; mb.add([q0-s_, q0+s_, p+d*h+Vector((0, 0, -.25*h))+s_*R.uniform(-1.5, 1.5)], [(0, 1, 2)], [uv(r, 0, 1), uv(r, 1, 1), uv(r, .5, 0)], [.82, .82, 1.], mat=1)
        return
    base = tuple(q*1.45 for q in hx(col, sat=.95)); base = tuple(q/max(1, max(base)*1.05) for q in base); K = L3(1, 1.55, 2.7); su, sv = su*K, sv*K; rows = max(2, round(Lv/sv)); TX = {'shingle': W_PAINT, 'slate': S_PAINT, 'coppo': S_PAINT}[cover]
    sheet(mb, lambda u, v: f(u, v)-Vector((0, 0, .05)), nu, nv, W_PAINT[0], tuple(q*.42 for q in base), lambda u, v: (tri_wave(u*3), tri_wave(v*2)), flip=flip)
    ot, mb.t = getattr(mb, 't', None), None; vs, fs, us, cs = [], [], [], []
    for r_ in range(rows):
        v0 = r_/rows; v1 = min(1, (r_+1.3)/rows); w = wide(f, v0); k = max(1, round(w/su)); off = .5*(r_ % 2) if cover != 'coppo' else 0
        for i in range(-1 if off else 0, k):
            u0, u1 = max(0, (i+off+.02)/k), min(1, (i+off+.98)/k)
            if u1-u0 < .15/k: continue
            dv = R.uniform(-.10, .06)/rows; va = max(0, v0+dv); a, b, c_, d = f(u0, va), f(u1, va), f(u1, v1), f(u0, v1); n = up(a, b, (c_+d)/2) if (c_-d).length > 1e-4 or True else 0; th = .045*K**.5*R.uniform(.7, 1.4); q = R.uniform(.70, 1.08); w_ = R.uniform(-.06, .06); co = tuple(min(1, m*q*(1+w_*s_)) for m, s_ in zip(base, (1, 0, -1))); dk = tuple(m*.42 for m in co); z = len(vs); tr = R.choice(TX); uo = R.uniform(0, .7); rw = [uv(tr, uo, .1), uv(tr, uo, .9), uv(tr, uo+.25, .9), uv(tr, uo+.25, .1)]
            if cover == 'coppo' and C.lod < 2:
                m0, m1 = f((u0+u1)/2, va)+n*(th+.085), f((u0+u1)/2, v1)+n*.05; vs += [a+n*th*.4, m0, b+n*th*.4, c_+n*.005, m1, d+n*.005, a, b]; F = [(0, 1, 4, 5), (1, 2, 3, 4), (0, 6, 7, 2, 1)[::1]]; us += [rw[0], uv(tr, uo, .5), rw[1], rw[2], uv(tr, uo+.25, .5), rw[3], rw[0], rw[1]]; cs += [dk, co, dk, tuple(m*.7 for m in co), co, tuple(m*.7 for m in co), dk, dk]
            else:
                vs += [a+n*th, b+n*th, c_+n*.006, d+n*.006, a+n*th, b+n*th, b-n*.01, a-n*.01]; F = [(0, 1, 2, 3)]+([(7, 6, 5, 4)] if C.lod < 2 else []); us += rw+[rw[0], rw[1], rw[1], rw[0]]; cs += [co]*4+[dk]*4
                if C.lod == 2: del vs[-4:], us[-4:], cs[-4:]
            fs += [tuple(z+x for x in (g[::-1] if flip else g)) for g in F]
    mb.add(vs, fs, us, cs, smooth=False); mb.t = ot; TILES['n'] = len(vs)//8
def gable_f(x0, x1, y, zE, zR, sag=0, flare=0, eave=0):
    """Falda a due spioventi: lato y (con segno), colmo a y=0. sag abbassa il centro del colmo, flare incurva verso la gronda, eave ondula la gronda."""
    return lambda u, v: Vector((lerp(x0, x1, u), y*(1-v), lerp(zE, zR, v**(1+flare))+sag*((2*u-1)**2)*(.4+.6*v)+eave*math.sin(u*math.pi*3)*(1-v)))
def gable_roof(mb, R, x0, x1, yh, zE, zR, cover='shingle', col='#6B7078', sag=0, flare=0, ridge=True, **k):
    for sg in (-1, 1): roof_face(mb, R, gable_f(x0, x1, sg*yh, zE, zR, sag, flare), cover, col, **k)
    if ridge:
        n = 6 if sag else 1
        for i in range(n): a, b = i/n, (i+1)/n; z = lambda u: zR+sag*(2*u-1)**2+(.10 if cover != 'thatch' else .03); log(mb, R, (lerp(x0-.06, x1+.06, a), 0, z(a)), (lerp(x0-.06, x1+.06, b), 0, z(b)), .10 if cover != 'thatch' else .13, .10 if cover != 'thatch' else .13, wob=.1, ends=(i == 0, i == n-1))
def cone_f(r0, r1, z0, h, prof=None, wob=0, n=1.):
    """Cono; prof = curva r(v) da 1 a 0 (campana, cupola)."""
    pr = prof or (lambda v: 1-v); return lambda u, v: Vector((math.cos(2*math.pi*u)*(r1+(r0-r1)*pr(v))*(1+wob*math.sin(6*math.pi*u)), math.sin(2*math.pi*u)*(r1+(r0-r1)*pr(v))*(1+wob*math.sin(6*math.pi*u)), z0+h*v))
def hip_f(a, b, z0, h, top=.0, flare=0):
    """Falda triangolare di un padiglione: mezzo lato a, distanza b dal centro, lato -Y."""
    return lambda u, v: Vector((lerp(-a, a, u)*lerp(1, top, v), -b*lerp(1, top, v), z0+h*(v**(1+flare))))
def plaster_wall(mb, R, w, h, z0=0, foot=.75, st=None):
    """Intonaco mosso con la fascia bassa piu' scura."""
    st = st or L3(.5, 1., 2.); nx, nz = max(1, round(w/st)), max(1, round(h/st)); sd = R.uniform(0, 50)
    sheet(mb, lambda u, v: Vector((w*u, -.03*n3((u*w+sd, 0, v*h), 1.3)*(1 if 0 < u < 1 else 0), z0+h*v)), nx, nz, PLASTER, lambda u, v: lerp(foot, 1, min(1, v*2.2))*(1-.08*(v > .95)), lambda u, v: (tri_wave((u*w+sd)/4.), tri_wave((v*h+z0)/2.4)))
def patch_stones(mb, R, w, h, k, z0=0, base=True):
    """Pietre a vista: una fila di base e macchie sparse sull'intonaco."""
    if base: stone_field(mb, R, 0, w, z0-.25, z0+.30, .09, row=(.26, .32), wd=(.35, .75), top_jag=.10)
    for _ in range(k if C.lod < 2 else k//2):
        x, z = R.uniform(.2, max(.3, w-.9)), z0+R.uniform(.45, max(.5, h-.5))
        for q in range(3): stone(mb, R, x+R.uniform(-.1, .35)+.3*q, z+.21*(q % 2), R.uniform(.28, .42), .2, .05, .015)
BK = 1.                                                                                           # spessore delle travi: vedi thick()
@contextmanager
def thick(k):
    """Telai di legno piu' grossi per gli edifici che nel concept hanno travi importanti."""
    global BK
    o = BK; BK = k
    try: yield
    finally: BK = o
def beam(mb, R, a, b, t=.16, d=.14):
    """Trave squadrata sul piano del muro (y = 0) tra due punti (x, z)."""
    a, b = Vector((a[0], 0, a[1])), Vector((b[0], 0, b[1])); v = b-a; plank(mb, R, (a+b)/2+Vector((0, -d*.32, 0)), (v.length+.02, d, t*R.uniform(.88, 1.1)), Matrix.Rotation(-math.atan2(v.z, v.x), 4, 'Y'), bev=.016)
def timber_wall(mb, R, w, h, z0, col, bays=3, brace=(0,), skip=(), wood='#8A6A4C'):
    """Telaio di legno con pannelli intonacati colorati."""
    with tint(mb, col): plaster_wall(mb, R, w, h, z0, foot=.88)
    xs = [w*i/bays for i in range(bays+1)]; H = z0+h
    with tint(mb, wood):
        for z in (z0+.07, H-.07-.16*(BK-1)): beam(mb, R, (-.08, z), (w+.08, z), .17, .17)
        for i, x in enumerate(xs): beam(mb, R, (min(max(x, .06), w-.06), z0+.1), (min(max(x, .06), w-.06), H-.1), .15 if 0 < i < bays else .19)
        for i in brace: a, b = (xs[abs(i)]+.1, xs[abs(i)+1]-.1); beam(mb, R, (a, z0+.16) if i % 2 == 0 else (b, z0+.16), (b, H-.16) if i % 2 == 0 else (a, H-.16), .12, .11)
def stone_wall(mb, R, w, h, z0=-.4, hole=None, d=.11, back_=True, row=(.26, .42), wd=(.38, .95)):
    if back_: quad(mb, [(0, .0, z0), (w, .0, z0), (w, .0, h), (0, .0, h)], PLASTER, (.36, .29, .24))
    stone_field(mb, R, -.05, w+.05, z0, h, d, .0, row=row, wd=wd, hole=hole)
def drum_stones(mb, R, r, z0, z1, d=.10, row=(.26, .38), wd=(.4, .8), keep=1., skip=(), r1=None, inset=0.):
    """Pietre su un muro tondo di raggio r (r1 in alto). skip = settori (gradi0, gradi1, zmin, zmax) lasciati liberi; keep < 1 ne lascia solo alcune."""
    z = z0; r1 = r if r1 is None else r1
    while z < z1-.08:
        h = min(R.uniform(*row), z1-z); h = z1-z if z1-z-h < .12 else h; rr = lerp(r, r1, (z-z0)/(z1-z0))-inset; n = max(5, round(2*math.pi*rr/R.uniform(*wd))); off = R.uniform(0, 360); W = 2*math.pi*rr/n; lean = math.degrees(math.atan2(r-r1, z1-z0))
        for i in range(n):
            a = (off+360*i/n) % 360; ok = R.random() < keep
            if any((s0 <= a <= s1 or s0 <= a-360 <= s1) and z+h > q0+.05 and z < q1-.05 for s0, s1, q0, q1 in skip) or not ok: continue
            with put(mb, rr*math.cos(math.radians(a)), rr*math.sin(math.radians(a)), z, a+90, -lean): stone(mb, R, -W/2, 0, W, h, d)
        z += h
def drum(mb, R, r, z0, z1, r1=None, n=None, foot=.75, wob=.012):
    r1 = r if r1 is None else r1; sd = R.uniform(0, 50); n = n or L3(28, 16, 10)
    sheet(mb, lambda u, v: (lambda k: Vector((math.cos(2*math.pi*u)*k, math.sin(2*math.pi*u)*k, lerp(z0, z1, v))))(lerp(r, r1, v)*(1+wob*n3((math.cos(2*math.pi*u)*2, math.sin(2*math.pi*u)*2, v*3+sd), 1.4))), n, L3(5, 3, 1), PLASTER, lambda u, v: lerp(foot, 1, min(1, v*2.4)), lambda u, v: (tri_wave(u*4), v*.95))
def on_drum(mb, r, deg, z=0, lean=0): a = math.radians(deg); return put(mb, r*math.cos(a), r*math.sin(a), z, deg+90, lean)
DOORS = []
def door(mb, R, w=1.1, h=2.1, arch=True, col=None, stones=True, step=True, open_=False):
    """Porta sul piano y = 0, centrata in x = 0, soglia a z = 0."""
    r = w/2; top = (lambda x: h-r+math.sqrt(max(0, r*r-x*x))) if arch else (lambda x: h); k = L3(5, 5, 3)
    def leaf():
        for i in range(k): x = -r+(i+.5)*w/k; hh = min(top(x-w/k*.42), top(x+w/k*.42)); plank(mb, R, (x, -.045, hh/2), (w/k-.014, .07, hh), long=2, bev=.012)
        for z in (.35, h*.62): plank(mb, R, (0, -.09, z), (w*.94, .035, .11))
    if C.lod == 0:                                                                                # anta in un file a parte, origine sul cardine
        lf = MB(); lf.t = getattr(mb, 't', None); body, mb = mb, lf
        with put(mb, r, .045):
            if col:
                with tint(mb, col): leaf()
            else: leaf()
            with put(mb, r*.58, -.12, h*.46, 0, 90): lathe(mb, [(.045, 0, .8), (.062, .012, 1.2), (.045, .024, .8)], IRON, n=8)
        blade(mb, R, (r, .03, .4), .05, .01, .1, 0, 0); mb = body; q = mb.M @ Vector((-r, -.045, 0)); X_ = mb.M.to_3x3() @ Vector((1, 0, 0)); DOORS.append((lf, tuple(round(k, 3) for k in q), round(math.degrees(math.atan2(X_.y, X_.x)), 1), round(w, 2), round(h, 2)))
    n = 6; yb = -.050 if C.lod else -.010                                                           # da lontano non c'e' il vano: il fondo scuro sta davanti ad assi e muro (dentro lo spessore dell'anta), o la porta aperta si chiude da sola
    pts = [(-r, yb, 0), (r, yb, 0)]+([(r*math.cos(math.pi*i/n), yb, h-r+r*math.sin(math.pi*i/n)) for i in range(n+1)] if arch else [(r, yb, h), (-r, yb, h)])
    with tint(mb, '#403A3A' if C.lod else '#3A2C24'): mb.add(pts, [tuple(range(len(pts)))], [uv(PLASTER, .5, .5)]*len(pts), [.5]*len(pts), smooth=False)
    if stones and arch:
        n = L3(9, 7, 5); quad(mb, [(-r-.16, -.006, 0), (r+.16, -.006, 0), (r+.16, -.006, h+.04), (-r-.16, -.006, h+.04)], DARK, 1.)
        for i in range(n):
            a = 180*(i+.5)/n; R_ = r+.02; ww = math.pi*(R_+.12)/n
            with put(mb, math.cos(math.radians(a))*R_, 0, h-r+math.sin(math.radians(a))*R_, 0, 0, 90-a): stone(mb, R, -ww/2, 0, ww, R.uniform(.22, .28), .17)
        for sg in (-1, 1):
            z = 0
            while z < h-r-.05: hh = min(R.uniform(.26, .4), h-r-z); stone(mb, R, sg*(r+.13)-.13, z, .26, hh, .17); z += hh
    else:
        for sg in (-1, 1): log(mb, R, (sg*(r+.08), -.06, -.05), (sg*(r+.08), -.06, h+.05), .095, wob=.1, ends=(0, 0), flat=.9)
        log(mb, R, (-r-.28, -.08, h+.10), (r+.28, -.08, h+.10), .115, wob=.1)
    if step: 
        with put(mb, 0, -.30, .0, 0, -90): stone(mb, R, -w*.62, -.32, w*1.24, .62, .13)
def win(mb, R, w=.7, h=.8, arch=False, shutters=None, box=False, frame='#8A6A4C', lit=False):
    """Finestra centrata in x = 0, davanzale a z = 0."""
    if lit:
        with tint(mb, '#F0B24E'): mb.add([(-w/2, -.02, 0), (w/2, -.02, 0), (w/2, -.02, h), (-w/2, -.02, h)], [(0, 1, 2, 3)], [uv(LITC, *q) for q in ((.3, .3), (.8, .3), (.5, .5), (.2, .5))], [.62, .8, 1., .9], smooth=False)
    else: quad(mb, [(-w/2, -.02, 0), (w/2, -.02, 0), (w/2, -.02, h), (-w/2, -.02, h)], GLASS, 1.)
    with tint(mb, frame):
        for sg in (-1, 1): plank(mb, R, (sg*w/2, -.06, h/2), (.09, .13, h+.06), long=2)
        plank(mb, R, (0, -.06, h), (w+.16, .14, .10)); plank(mb, R, (0, -.09, -.02), (w+.24, .22, .08))
        if C.lod < 2: plank(mb, R, (0, -.04, h/2), (.04, .05, h), long=2, bev=.006); plank(mb, R, (0, -.04, h*.55), (w, .05, .04), bev=.006)
    if shutters:
        with tint(mb, shutters):
            for sg in (-1, 1):
                for q in range(2): plank(mb, R, (sg*(w/2+.13+.17*q), -.06, h/2), (.16, .04, h*.98), long=2, bev=.008)
                if C.lod < 2: plank(mb, R, (sg*(w/2+.215), -.09, h*.25), (.32, .025, .07)); plank(mb, R, (sg*(w/2+.215), -.09, h*.75), (.32, .025, .07))
    if box:
        plank(mb, R, (0, -.24, -.12), (w+.1, .20, .16))
        for i in range(L3(26, 10, 4)): blade(mb, R, (R.uniform(-w/2, w/2), -.24+R.uniform(-.06, .06), -.05), R.uniform(.12, .26), L3(.04, .07, .12), R.uniform(.2, .8), R.uniform(0, 6.28), R.choice((0, 2)), .6)
def round_win(mb, R, r=.36):
    n = L3(10, 8, 6); mb.add([(0, -.03, 0)]+[(r*math.cos(2*math.pi*i/n), -.03, r*math.sin(2*math.pi*i/n)) for i in range(n)], [(0, 1+i, 1+(i+1) % n) for i in range(n)], [uv(GLASS, .5, .5)]*(n+1), [1.]*(n+1), smooth=False)
    for i in range(n):
        with put(mb, 0, 0, 0, 0, 0, 90-360*(i+.5)/n), put(mb, 0, 0, r): stone(mb, R, -math.pi*(r+.08)/n, 0, 2*math.pi*(r+.08)/n, .16, .12)
    for a in (0, 90): 
        with put(mb, 0, -.05, 0, 0, 0, a): plank(mb, R, (0, 0, 0), (2*r, .04, .045), bev=.006)
CHIMNEY_SEAT = ((.11, -.11), (.03, .15))   # base e collo del comignolo: quanto escono dal raggio alto della canna, quota. Stessi numeri in tools/pipelines/chimney_collar_fix.py
def round_chimney(mb, R, r, h, r1=None, col=None):
    """Camino tondo di pietra con collare e cappello. La base del comignolo e' il cono che regge le pietre del collare: parte dalla testa della canna."""
    r1 = r1 or r*.72
    def go():
        drum_stones(mb, R, r, 0, h, .07, row=(.18, .28), wd=(.28, .45), r1=r1); drum_stones(mb, R, r1+.07, h, h+.18, .08, row=(.18, .18), wd=(.26, .34)); 
    with tint(mb, '#B9A98F'): drum(mb, R, r, 0, h, r1, n=L3(10, 8, 6), foot=.7)
    if col:
        with tint(mb, col): go()
    else: go()
    with put(mb, 0, 0, h+.10): lathe(mb, [(r1+CHIMNEY_SEAT[0][0], CHIMNEY_SEAT[0][1], .5), (r1+CHIMNEY_SEAT[1][0], CHIMNEY_SEAT[1][1], .6), (r1*1.35, .17, .8), (r1*1.25, .24, 1.), (.0, .42, 1.)], TERRA, n=L3(10, 7, 5))
def barrel(mb, R, r=.30, h=.75, liquid=None, col=None):
    k = L3(12, 8, 6)
    def go(): lathe(mb, [(r*.82, 0, .7), (r*1.02, h*.5, 1), (r*.86, h, 1), (r*.74, h, .8), (r*.72, h*.86, .4)], WOODS[1], n=k, rep=3)
    if col:
        with tint(mb, col): go()
    else: go()
    for z in (.18, .80): lathe(mb, [(r*lerp(.82, 1.02, z*2 if z < .5 else 2-2*z)+.012, h*z-.03, .8), (r*lerp(.82, 1.02, z*2 if z < .5 else 2-2*z)+.016, h*z+.03, .9)], IRON, n=k)
    c = liquid or '#4A3626'
    with tint(mb, c): lathe(mb, [(r*.73, h*.86, 1.), (.0, h*.87, 1.)], PLASTER, n=k)
def crate(mb, R, s=.55, h=.4):
    for z in (h*.25, h*.75):
        for sg in (-1, 1): plank(mb, R, (0, sg*s*.5, z), (s, .03, h*.42)); plank(mb, R, (sg*s*.5, 0, z), (.03, s, h*.42), long=1)
    quad(mb, [(-s/2, -s/2, h*.62), (s/2, -s/2, h*.62), (s/2, s/2, h*.62), (-s/2, s/2, h*.62)], DARK, 1.)
def heap(mb, R, x, y, z, w, d, col, k=8, s=.12):
    """Mucchietto di pani, frutti o braci."""
    with tint(mb, col):
        for _ in range(L3(k, max(3, k//2), max(2, k//3))): boulder(mb, R, (x+R.uniform(-w, w)/2, y+R.uniform(-d, d)/2, z-.02), (s*R.uniform(1.2, 1.7), s*R.uniform(.9, 1.2), s*R.uniform(.7, .95)), .05) if C.lod == 0 and s > .08 else lathe(mb, [(s*.55, 0, .6), (s*.85, s*.45, .9), (s*.6, s*.95, 1), (0, s*1.1, 1)] if C.lod == 0 else [(s*.7, 0, .7), (s*.6, s*.5, 1), (0, s*.8, 1)], PLASTER, (x+R.uniform(-w, w)/2, y+R.uniform(-d, d)/2, z), n=L3(8, 5, 5))
def cloth(mb, R, w, h, col, sway=.10):
    """Telo appeso lungo X al bordo superiore (z = 0), a due facce."""
    sd = R.uniform(0, 9); f = lambda u, v: Vector((w*(u-.5)*(1-.06*math.sin(math.pi*(1-v))), sway*math.sin(u*9+sd)*(1-v), -h*(1-v)+.04*math.sin(u*7+sd)*(1-v)))
    with tint(mb, col):
        for fl in (False, True): sheet(mb, lambda u, v: f(u, v)+Vector((0, .010 if fl else 0, 0)), L3(14, 6, 3), L3(5, 2, 1), PLASTER, lambda u, v: .82+.18*math.sin(u*9+sd+1.2), flip=fl)
def awning(mb, R, w, d, drop, c1, c2, k=8):
    """Tenda a strisce: attaccata al muro (y = 0, z = 0) e scende verso -Y; bordo a smerlo."""
    for i in range(k):
        a, b = -w/2+w*i/k, -w/2+w*(i+1)/k
        with tint(mb, c1 if i % 2 else c2):
            p = [(a, -d, -drop), (b, -d, -drop), (b, 0, 0), (a, 0, 0)]; q = [(a, -d, -drop), (a, -d, -drop-.12), ((a+b)/2, -d, -drop-.20), (b, -d, -drop-.12), (b, -d, -drop)]
            for g in (p, q): u = [(.1, .1), (.3, .1), (.3, .6), (.1, .6), (.1, .4)][:len(g)]; quad(mb, g, PLASTER, 1., u); quad(mb, [Vector(x)-Vector((0, 0, .012)) if g is p else Vector(x)+Vector((0, .012, 0)) for x in g][::-1], PLASTER, .78, u[::-1])
def wheel(mb, R, r=.6, t=.09):
    """Ruota di carro nel piano XZ."""
    n = L3(14, 10, 7)
    for i in range(n): a = 2*math.pi*(i+.5)/n; plank(mb, R, (math.cos(a)*r, 0, math.sin(a)*r), (2*math.pi*r/n+.03, t, .11), Matrix.Rotation(-a+math.pi/2, 4, 'Y'), bev=.01)
    for i in range(L3(8, 8, 4)): a = 2*math.pi*i/L3(8, 8, 4); plank(mb, R, (math.cos(a)*r*.52, 0, math.sin(a)*r*.52), (r*.92, t*.6, .055), Matrix.Rotation(-a, 4, 'Y'), bev=.006)
    with put(mb, 0, t*.9, 0, 0, 90): lathe(mb, [(0, 0, .8), (.12, .01, 1), (.13, t*1.6, 1), (.0, t*1.9, .8)], WOODS[0], n=L3(10, 7, 5))
def rail(mb, R, a, b, h=.95, k=None):
    """Ringhiera di legno tra due punti a terra (x, y, z)."""
    a, b = Vector(a), Vector(b); U = Vector((0, 0, h)); L = (b-a).length; k = k or max(1, round(L/1.1))
    log(mb, R, a+U, b+U, .055, wob=.1); log(mb, R, a+U*.45, b+U*.45, .035, wob=.1, seg=2)
    for i in range(k+1): p = a+(b-a)*i/k; log(mb, R, p-Vector((0, 0, .05)), p+U*1.06, .055, wob=.1, seg=2)
def deck(mb, R, x0, x1, y0, y1, z, along='x', t=.07):
    n = max(1, round((y1-y0 if along == 'x' else x1-x0)/L3(.24, .34, .8)))
    for i in range(n):
        if along == 'x': plank(mb, R, ((x0+x1)/2, lerp(y0, y1, (i+.5)/n), z), (x1-x0+R.uniform(-.05, .05), (y1-y0)/n-.012, t))
        else: plank(mb, R, (lerp(x0, x1, (i+.5)/n), (y0+y1)/2, z), ((x1-x0)/n-.012, y1-y0+R.uniform(-.05, .05), t), long=1)
def stair(mb, R, p0, p1, w=1., rails=(1,)):
    """Scala di legno da p0 (basso) a p1 (alto)."""
    p0, p1 = Vector(p0), Vector(p1); d = p1-p0; hd = Vector((d.x, d.y, 0)).normalized(); s_ = Vector((-hd.y, hd.x, 0)); n = max(2, round(d.z/.22)); rz = math.degrees(math.atan2(hd.y, hd.x))
    for sg in (-1, 1): log(mb, R, p0+s_*sg*w/2, p1+s_*sg*w/2-Vector((0, 0, .1)), .08, wob=.08, flat=1.2)
    for i in range(n):
        if C.lod == 2 and i % 2: continue
        p = p0+d*(i+.7)/n
        with put(mb, p.x, p.y, p.z, rz): plank(mb, R, (0, 0, 0), (.27, w+.08, .055), long=1)
    for sg in rails: rail(mb, R, p0+s_*sg*w/2, p1+s_*sg*w/2, .9, 3)
def sign_iron(mb, R, L=1.2):
    """Insegna da locanda: braccio di ferro battuto col ricciolo, tavola incorniciata e brocca di terracotta in rilievo sui due lati."""
    pt = [(0, .04, 0), (0, -L*.5, .02), (0, -L*.93, .03), (0, -L*1.02, .08), (0, -L*1.0, .15), (0, -L*.93, .14)]; [log_iron(mb, R, a, b) for a, b in zip(pt, pt[1:])]
    q = [(0, .02, -.42), (0, -L*.16, -.34), (0, -L*.34, -.16), (0, -L*.46, .0)]; [log_iron(mb, R, a, b) for a, b in zip(q, q[1:])]; log_iron(mb, R, (0, .03, -.52), (0, .03, .16))
    for y in (-L*.42, -L*.86): log_iron(mb, R, (0, y, .02), (0, y, -.20))
    c = -L*.64
    with tint(mb, '#A9744A'): plank(mb, R, (0, c, -.54), (.06, .60, .66), long=2, bev=.02)
    with tint(mb, '#6B4630'): [plank(mb, R, (0, c+s*.31, -.54), (.11, .08, .78), long=2, bev=.02) for s in (-1, 1)]; [plank(mb, R, (0, c, -.54+s*.35), (.11, .66, .08), bev=.02) for s in (-1, 1)]
    with tint(mb, '#C8683A'):
        for sx in (-1, 1):
            with put(mb, sx*.035, c, -.80, 0): lathe(mb, [(.06, 0, .7), (.145, .11, 1), (.135, .23, 1.05), (.06, .34, .9), (.055, .40, .95), (.09, .46, 1.1), (0, .46, .5)], PLASTER, n=L3(12, 8, 5))
            h = [Vector((sx*.05, c+.07, -.42)), Vector((sx*.05, c+.19, -.44)), Vector((sx*.05, c+.21, -.54)), Vector((sx*.05, c+.13, -.63))]; [cord(mb, [a, b], .022, "#C8683A") for a, b in zip(h, h[1:])]
def sign(mb, R, kind='brocca', L=.9):
    """Insegna appesa: braccio che esce dal muro verso -Y, tavola con una forma scolpita e niente scritte."""
    log(mb, R, (0, .05, 0), (0, -L, .06), .045, wob=.1); log(mb, R, (0, 0, -.45), (0, -L*.6, 0), .03, wob=.1, seg=2)
    for y in (-L*.45, -L*.88): log_iron(mb, R, (0, y, .02), (0, y, -.18))
    plank(mb, R, (0, -L*.66, -.48), (.05, .62, .62), long=2, bev=.03)
    with tint(mb, '#D9B25F'):
        for sx in (-1, 1): 
            with put(mb, sx*.025, -L*.66, -.66, 0): lathe(mb, [(.05, 0, .8), (.13, .10, 1), (.11, .20, 1), (.05, .27, .9), (.08, .34, 1), (0, .34, .7)], PLASTER, n=L3(10, 7, 5))
LEAF = [(0, .06), (.30, .16), (.56, -.10), (.36, -.30), (.42, -.58), (.17, -.66), (0, -1.), (-.17, -.66), (-.42, -.58), (-.36, -.30), (-.56, -.10), (-.30, .16)]
LEAF6 = [(0, .1), (.58, -.04), (.30, -.44), (0, -1.), (-.30, -.44), (-.58, -.04)]
def ivy_leaf(mb, R, p, n, q, col, roll=None, back=True):
    """Foglia d'edera a cinque lobi, piegata sulla nervatura: p attacco, n direzione verso fuori, q lunghezza. Da lontano un rombo piu' grande."""
    n = Vector(n).normalized(); t = n.cross(Vector((0, 0, 1))); t = t.normalized() if t.length > .05 else Vector((1, 0, 0)); u = t.cross(n); a = R.gauss(0, .55) if roll is None else roll
    X, Z = t*math.cos(a)+u*math.sin(a), u*math.cos(a)-t*math.sin(a); lift = R.uniform(.10, .45); e = R.uniform(.78, 1.12); warm = R.uniform(-.06, .10); p = Vector(p)+n*R.uniform(.01, .05); c = lambda k: (e*k*(1+warm), e*k, e*k*(1-warm)); rear = lambda m: [tuple(range(1, m+1))[::-1]] if back and C.lod == 0 else []      # rovescio in un pezzo solo
    P_ = lambda x, z, o: p+X*x*q+Z*z*q+n*q*(o+lift*(-z)*.55)
    U = lambda x, z: uv(PLASTER, .5+x*.05, .5+z*.05)
    with tint(mb, col):
        if C.lod:
            q *= (1, 1.35, 2.2)[C.lod]; mb.add([P_(0, .1, 0), P_(-.52, -.35, .02), P_(0, -1, 0), P_(.52, -.35, .02)], [(3, 2, 1, 0)], [U(0, 0)]*4, [c(.7), c(.95), c(1.), c(.9)], smooth=False); return
        if (mb.M @ p).z > 4.2:                                                                     # in alto bastano tre lobi: sei triangoli
            vs = [P_(0, -.30, .10)]+[P_(x, z, -.2*abs(x)) for x, z in LEAF6]; mb.add(vs, [(0, 1+i, 1+(i+1) % 6) for i in range(6)]+rear(6), [U(0, 0)]*7, [c(1.1), c(.62), c(.9), c(.74), c(1.), c(.74), c(.9)], smooth=False); return
        ring = [P_(x, z, -.10*abs(x)*2) for x, z in LEAF]; k = len(ring)
        vs = [P_(0, -.30, .10)]+ring; cs = [c(1.12)]+[c(.62 if i == 0 else 1.02 if i == 6 else .74 if i in (3, 5, 7, 9) else .92) for i in range(k)]
        mb.add(vs, [(0, 1+i, 1+(i+1) % k) for i in range(k)]+rear(k), [U(0, 0)]*(k+1), cs, smooth=False)
IVY = ('#6F9A3E', '#8DB04C', '#557F34', '#5F8C3C', '#7FA547', '#A9A24A')
def ivy(mb, R, f, k, s=.14, cols=IVY):
    """Foglie sparse su una superficie f(u, v) -> (punto, normale)."""
    for _ in range(L3(k, k//2, k//7)):
        p, n = f(R.random(), R.random()); ivy_leaf(mb, R, p, Vector(n)+Vector((R.gauss(0, .22), R.gauss(0, .22), R.gauss(.10, .2))), s*R.uniform(.85, 1.65), R.choice(cols))
def twig(mb, a, b, r0, r1):
    """Rametto sottile a quattro facce."""
    d = (b-a).normalized(); s_ = d.cross(Vector((0, 1, 0))).normalized(); t = s_.cross(d); rw = WOODS[0]
    mb.add([p+(s_*math.cos(k*math.pi/2)+t*math.sin(k*math.pi/2))*r for p, r in ((a-d*r0, r0), (b+d*r1, r1)) for k in range(4)], [(k, (k+1) % 4, 4+(k+1) % 4, 4+k) for k in range(4)], [uv(rw, .1+.6*(i//4), .2+.15*(i % 4)) for i in range(8)], [.62, .5, .8, .7]*2)
def vines(mb, R, roots, zmax, d=.16, spread=.30, dens=2.4, cols=IVY, lim=None, fold=None):
    """Edera che sale sul piano y = 0 del riferimento corrente: tralci ramificati che partono da terra, foglie addensate lungo il tralcio.
    lim devia i tralci prima dei bordi; fold=(x0, x1) ripiega sul muro cio' che uscirebbe dallo spigolo, senza cambiare i sorteggi."""
    def bent(x): return x if not fold else fold[1]-(x-fold[1])*.5 if x > fold[1] else fold[0]+(fold[0]-x)*.5 if x < fold[0] else x
    def on_wall(p): return Vector((bent(p.x), p.y, p.z))
    todo = [(x, .0, R.uniform(.55, 1.)*zmax, 0) for x in roots]
    while todo:
        x, z, top, g = todo.pop(); a = R.gauss(0, spread); q0 = Vector((x, -d*.7, z)); 
        while z < top:
            a = a*.86+R.gauss(0, spread*.55); st = .30 if z < 4.2 else .5; a = max(-1.0, min(1.0, a)); a = abs(a)*.6 if lim and x < lim[0]+.12 else -abs(a)*.6 if lim and x > lim[1]-.12 else a; x += math.sin(a)*st; z += math.cos(a)*st; q1 = Vector((x, -d*R.uniform(.6, .9), z)); fade = 1-(z/top)**3*.6
            if C.lod < 2 and g < 2: twig(mb, on_wall(q0), on_wall(q1), .026*fade+.007, .024*fade+.006)
            q0 = q1; m = dens*fade*st/.30*(1.25 if z < zmax*.45 else .9)*L3(1, .55, .16)
            for _ in range(int(m)+(R.random() < m-int(m))): ivy_leaf(mb, R, (bent(x+R.gauss(0, .15)), -d*R.uniform(.85, 1.35), z+R.gauss(0, st*.43)), (R.gauss(0, .30), -1, R.gauss(.15, .22)), R.uniform(.13, .27), R.choice(cols), back=not lim or not lim[0]+.5 < x < lim[1]-.5)
            if g < 2 and R.random() < .13: todo.append((x, z, min(zmax, z+R.uniform(1.2, 3.8)), g+1))
def flowers(mb, R, pts, col='#C9607A'):
    tufts(mb, R, pts, .8)
    with tint(mb, col):
        for x, y in pts:
            for _ in range(L3(5, 3, 1)): p = Vector((x+R.gauss(0, .12), y+R.gauss(0, .1), R.uniform(.16, .34))); mb.add([p+Vector((-.045, 0, 0)), p+Vector((0, -.045, .01)), p+Vector((.045, 0, 0)), p+Vector((0, .045, .01))], [(0, 1, 2, 3), (3, 2, 1, 0)], [uv(PLASTER, .5, .5)]*4, [1.]*4, smooth=False)
HANG = []                                                                                         # capi alti dei fili delle lanterne, da portare fino a un appoggio
def hang_up(mb, R):
    """Nessuna lanterna sospesa nel vuoto: se il filo non tocca nulla lo allunga fino a cio' che ha sopra, altrimenti mette una staffa di legno alla parete vicina."""
    if not HANG: return
    from mathutils.bvhtree import BVHTree
    T = BVHTree.FromPolygons([tuple(p) for p in mb.v], [tuple(f) for f in mb.f]); up = Vector((0, 0, 1))
    for p in HANG:
        if any(T.ray_cast(p+up*.012-d*.05, d, .13)[0] for d in (Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((-1, 0, 0)), Vector((0, -1, 0)))) and T.ray_cast(p+up*.012, up, .10)[0]: continue
        h = T.ray_cast(p+up*.012, up, 2.6)
        if h[0]:
            if h[3] > .02: cord(mb, [p-up*.03, p.lerp(h[0], .5), h[0]+up*.02], .012)
            continue
        W = [(q[3], q[0], d) for d in (Vector((math.cos(a), math.sin(a), 0)) for a in (k*math.pi/4 for k in range(8))) for q in (T.ray_cast(p-up*.05, d, 1.4),) if q[0]]
        if not W: print('LANTERNA senza appoggio', tuple(round(c, 2) for c in p)); continue
        _, w, d = min(W, key=lambda t: t[0])
        with tint(mb, '#6E5038'): log(mb, R, w+d*.05, p-d*.10+up*.01, .032, .026, wob=.05, seg=1); log(mb, R, w+d*.05-up*.32, p.lerp(w, .45), .022, wob=.05, seg=1)
    HANG.clear()
def lantern(mb, R, x, y, z):
    log_iron(mb, R, (x, y, z), (x, y, z+.16)); HANG.append(mb.M @ Vector((x, y, z+.16)))
    with put(mb, x, y, z-.26): 
        with tint(mb, '#F2A23E'): lathe(mb, [(.065, .02, 1), (.075, .2, 1)], FIRE, n=6)
        lathe(mb, [(0, 0, .8), (.09, .0, .8), (.09, .03, .9)], IRON, n=6); lathe(mb, [(.10, .2, .8), (.02, .28, 1), (0, .28, 1)], IRON, n=6)
HATCH_BOXES = [((-1.13, -.8, -.3), (1.13, 0, .5)), ((-1.13, 0, -.3), (1.13, .8, .85))]
def hatch(mb, R, s=1., col='#8E5A3C', st='#CDBB98'):
    """Botola di cantina addossata al muro (muro a y = +0,8 s): spallette di pietra e due ante inclinate in file a parte, cardine lungo la pendenza."""
    X, y0, y1, z0, z1 = .78, -.8, .8, .30, .92; sl = math.degrees(math.atan2(z1-z0, y1-y0)); Ls = math.hypot(z1-z0, y1-y0)
    def leaf(m, sg):
        with tint(m, col):
            for i in range(3): plank(m, R, (-sg*(.03+.245*(i+.5)), Ls/2, .02), (.235, Ls-.10, .05), long=1)
            for t in (.22, .78): plank(m, R, (-sg*.39, Ls*t, .06), (.72, .12, .035))
        with put(m, -sg*.66, Ls*.5, .05): lathe(m, [(.05, 0, .8), (.06, .02, 1.2), (.0, .03, 1)], IRON, n=8)
    with put(mb, 0, 0, 0, 0, 0, 0, s):
        with tint(mb, st):
            for sg in (-1, 1):
                for i in range(3): a, b = lerp(y0, y1, i/3), lerp(y0, y1, (i+1)/3); h = lerp(z0, z1, (i+.5)/3); boulder(mb, R, (sg*(X+.17), (a+b)/2, -.25), (.36, (b-a)*1.10, h+.34), .05)
            with put(mb, 0, y0-.02, 0): stone_field(mb, R, -X-.32, X+.32, -.3, z0, .10, row=(.24, .3), wd=(.35, .6))
        with tint(mb, '#2E241E'): quad(mb, [(-X-.02, y0, z0-.06), (X+.02, y0, z0-.06), (X+.02, y1, z1-.06), (-X-.02, y1, z1-.06)], PLASTER, .5)
        with tint(mb, '#8A6844'):
            for sg in (-1, 1): log(mb, R, (sg*(X+.04), y0-.05, z0+.0), (sg*(X+.04), y1, z1+.0), .07, wob=.06)
            log(mb, R, (-X-.1, y0-.02, z0-.02), (X+.1, y0-.02, z0-.02), .07, wob=.06); log(mb, R, (-X-.1, y1-.03, z1+.03), (X+.1, y1-.03, z1+.03), .07, wob=.06)
        if C.lod == 0:
            for sg in (-1, 1):
                lf = MB(); X_ = mb.M.to_3x3() @ Vector((1, 0, 0)); q = mb.M @ Vector((sg*(X-.01), y0+.02, z0+.03))
                with put(lf, 0, 0, 0, 0, 0, 0, s): leaf(lf, sg)
                blade(lf, R, (-sg*.3*s, .5*s, .02), .03, .01, .1, 0, 0); DOORS.append((lf, tuple(round(k, 3) for k in q), round(math.degrees(math.atan2(X_.y, X_.x)), 1), round(.77*s, 2), round(Ls*s, 2), sg*105, round(sl, 1)))
        else:
            with put(mb, 0, y0+.02, z0+.03, 0, sl):                                               # da lontano le ante sono chiuse e fanno parte del corpo
                for sg in (-1, 1):
                    with put(mb, sg*(X-.01), 0, 0): leaf(mb, sg)
def grate(mb, R, w=.6, h=.3, st='#B5A78F'):
    """Presa d'aria di cantina a filo terra: sbarre di ferro in una cornice di pietra."""
    quad(mb, [(-w/2, -.05, 0), (w/2, -.05, 0), (w/2, -.05, h), (-w/2, -.05, h)], DARK, .7)
    for i in range(L3(5, 4, 3)): x = lerp(-w/2, w/2, (i+.5)/L3(5, 4, 3)); log_iron(mb, R, (x, -.09, -.02), (x, -.09, h+.02))
    with tint(mb, st): stone(mb, R, -w/2-.16, h, w+.32, .19, .19); stone(mb, R, -w/2-.15, -.12, .15, h+.12, .17); stone(mb, R, w/2, -.12, .15, h+.12, .17); stone(mb, R, -w/2-.12, -.14, w+.24, .13, .20)
def louvre(mb, R, w=.6, h=.7, frame='#5C4638', col='#8A6A4C'):
    """Presa d'aria con lamelle inclinate."""
    quad(mb, [(-w/2, -.03, 0), (w/2, -.03, 0), (w/2, -.03, h), (-w/2, -.03, h)], DARK, .7); k = L3(6, 5, 3)
    with tint(mb, col): [plank(mb, R, (0, -.09, h*(i+.5)/k), (w-.04, .10, .025), Matrix.Rotation(math.radians(38), 4, 'X')) for i in range(k)]
    with tint(mb, frame):
        for sg in (-1, 1): plank(mb, R, (sg*w/2, -.09, h/2), (.08, .14, h+.06), long=2)
        plank(mb, R, (0, -.09, h), (w+.16, .16, .08)); plank(mb, R, (0, -.10, 0), (w+.18, .20, .07))
def coll_box(L, a, b): L.append((a, b))

def skirt(mb, R, boxes, step=.75, front=.35):
    """Erba ai piedi dei muri, piu' rada sul fronte; mai dentro un altro volume."""
    g = [(a, b) for a, b in boxes if a[2] <= .05 and b[2] > .4]; pts = []
    for a, b in g:
        for (x0, y0, x1, y1, k) in ((a[0], a[1], b[0], a[1], front), (b[0], a[1], b[0], b[1], .8), (a[0], b[1], b[0], b[1], .85), (a[0], a[1], a[0], b[1], .8)):
            n = max(1, round(math.hypot(x1-x0, y1-y0)/step)); dx, dy = (0, (-1 if y0 == a[1] else 1)) if y0 == y1 else ((-1 if x0 == a[0] else 1), 0)
            for i in range(n):
                t, o, q = (i+R.random())/n, R.uniform(.08, .30), R.random(); p = (lerp(x0, x1, t)+dx*o, lerp(y0, y1, t)+dy*o)
                if q < k and not any(c[0]-.02 < p[0] < d[0]+.02 and c[1]-.02 < p[1] < d[1]+.02 for c, d in g): pts.append(p)
    tufts(mb, R, pts)
