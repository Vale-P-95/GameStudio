# ---------- The Floe: tessuti, tende e reti (tavola concept 185): tenda grande aperta, tendina, riparo inclinato, paravento, rastrelliera dei mantelli, reti, tappeti, fornellino con gli stivali
F_CANVAS, F_CREAM, F_NAVY, F_BLUE, F_PALE, F_MINT, F_SHADE = '#BDAF93', '#CBBD9F', '#213F6C', '#3B6795', '#8DB0C6', '#55C98A', '#77726A'
F_HEMP, F_POLE, F_FUR = '#8C7652', ('#96836A', '#857258', '#A49078'), ('#A89C86', '#908470', '#BCB19A', '#7E7262')
class fab_cloth:
    """Telo sulla superficie f(u, v), dipinto a ritagli: ogni toppa o motivo e' una pelle sottile posata sopra, coi bordi netti."""
    def __init__(s, mb, R, f, out, col=F_CANVAS, nu=18, nv=12, wr=.022, back=F_SHADE):
        s.mb, s.R, s.sd = mb, R, R.uniform(0, 90); s.f = lambda u, v: f(u, v)+Vector(out).normalized()*wr*n3((u*6, v*6, s.sd), 1.)*math.sin(math.pi*u)*math.sin(math.pi*v)
        s.sg = 1; s.sg = 1 if s.nrm(.5, .5).dot(Vector(out)) >= 0 else -1
        s.seg = L3(.13, .26, .6)
        s.patch_((0, 0), (1, 0), (1, 1), (0, 1), col, 0., L3(nu, max(4, nu//2), 3), L3(nv, max(3, nv//2), 2))
        if back: s.patch_((0, 0), (1, 0), (1, 1), (0, 1), back, -.016, L3(nu, max(4, nu//2), 3), L3(nv, max(3, nv//2), 2), True)
    def nrm(s, u, v):
        e = .01; a, b = min(1-e, max(e, u)), min(1-e, max(e, v))
        n = (s.f(a+e, b)-s.f(a-e, b)).cross(s.f(a, b+e)-s.f(a, b-e))
        return n.normalized()*s.sg if n.length > 1e-12 else Vector((0, 0, 1))
    def pt(s, u, v, lift=0.): return s.f(u, v)+s.nrm(u, v)*lift
    def patch_(s, a, b, c, d, col, lift, ni=None, nj=None, flip=False):
        A, B, Cc, D = (Vector((*p, 0)) for p in (a, b, c, d))
        ln = lambda p, q: sum((s.f(*p.lerp(q, (i+1)/3)[:2])-s.f(*p.lerp(q, i/3)[:2])).length for i in range(3))
        ni = ni or max(1, math.ceil(max(ln(A, B), ln(D, Cc))/s.seg)); nj = nj or max(1, math.ceil(max(ln(A, D), ln(B, Cc))/s.seg))
        uvp = [[A.lerp(B, i/ni).lerp(D.lerp(Cc, i/ni), j/nj) for j in range(nj+1)] for i in range(ni+1)]
        vs = [s.pt(q.x, q.y, lift) for row in uvp for q in row]; m = nj+1
        F = [(i*m+j, (i+1)*m+j, (i+1)*m+j+1, i*m+j+1) for i in range(ni) for j in range(nj)]
        q0 = uvp[0][0]; n0 = (vs[m]-vs[0]).cross(vs[1]-vs[0])+(vs[m+1]-vs[0]).cross(vs[1]-vs[0])*.001
        if (n0.dot(s.nrm((A.x+Cc.x)/2, (A.y+Cc.y)/2)) < 0) != flip: F = [g[::-1] for g in F]
        cs = [.9+.18*n3((q.x*9, q.y*9, s.sd+lift*200), 1.) for row in uvp for q in row]
        with tint(s.mb, col): s.mb.add(vs, F, [uv(PLASTER, i/ni, j/nj) for i in range(ni+1) for j in range(nj+1)], cs, smooth=True)
    def rect(s, u0, v0, u1, v1, col, lift=.012): s.patch_((u0, v0), (u1, v0), (u1, v1), (u0, v1), col, lift)
    def quad(s, pts, col, lift=.012): s.patch_(*pts, col, lift)
    def tri(s, a, b, c, col, lift=.018):
        m = tuple((p+q)/2 for p, q in zip(c, b)); m2 = tuple((p+q)/2 for p, q in zip(c, a))
        s.patch_(a, b, m, m2, col, lift); s.patch_(m2, m, tuple(lerp(p, q, .04) for p, q in zip(c, m)), c, col, lift)
    def line(s, pts, w, col, lift=.02):
        """Striscia larga w metri lungo la spezzata pts (in u, v)."""
        for a, b in zip(pts, pts[1:]):
            du = (s.f(min(1, a[0]+.02), a[1])-s.f(max(0, a[0]-.02), a[1])).length/(min(1, a[0]+.02)-max(0, a[0]-.02))
            dv = (s.f(a[0], min(1, a[1]+.02))-s.f(a[0], max(0, a[1]-.02))).length/(min(1, a[1]+.02)-max(0, a[1]-.02))
            x, y = (b[0]-a[0])*du, (b[1]-a[1])*dv; L = math.hypot(x, y)
            if L < 1e-5: continue
            o = (-y/L*w*.5/max(du, 1e-4), x/L*w*.5/max(dv, 1e-4)); e = (x/L*w*.35/max(du, 1e-4), y/L*w*.35/max(dv, 1e-4))
            c01 = lambda p: (min(1, max(0, p[0])), min(1, max(0, p[1])))
            s.patch_(c01((a[0]-e[0]-o[0], a[1]-e[1]-o[1])), c01((b[0]+e[0]-o[0], b[1]+e[1]-o[1])), c01((b[0]+e[0]+o[0], b[1]+e[1]+o[1])), c01((a[0]-e[0]+o[0], a[1]-e[1]+o[1])), col, lift, nj=1)
    def seam(s, pts, col='#5E503C', step=.075, size=.022, lift=.028):
        """Punti di cucitura a cavallo di una linea."""
        if C.lod: return
        for a, b in zip(pts, pts[1:]):
            p, q = s.f(*a), s.f(*b); n = max(1, int((q-p).length/step))
            for i in range(n):
                t = (i+.5)/n; u, v = lerp(a[0], b[0], t), lerp(a[1], b[1], t); o = s.pt(u, v, lift); d = (q-p).normalized().cross(s.nrm(u, v))
                if d.length < .1: continue
                cord(s.mb, [o-d.normalized()*size, o+d.normalized()*size], .0045, col)
    def toppa(s, u0, v0, u1, v1, col, lift=.01):
        k = [s.R.uniform(-.12, .12) for _ in range(4)]; w, h = u1-u0, v1-v0
        c01 = lambda u, v: (min(.998, max(.002, u)), min(.998, max(.002, v)))
        P_ = [c01(u0+w*k[0], v0), c01(u1, v0+h*k[1]), c01(u1+w*k[2], v1), c01(u0, v1+h*k[3])]
        s.quad(P_, col, lift); s.seam(P_+P_[:1], lift=lift+.012)
    def border(s, v0, v1, u0=0., u1=1., n=8, lift=.022, base=F_NAVY):
        """Fascia blu con due righe verdi e una fila di rombi e triangoli."""
        h = v1-v0; s.rect(u0, v0, u1, v1, base, lift)
        for t in (.08, .86): s.rect(u0, v0+h*t, u1, v0+h*(t+.09), F_MINT, lift+.012)
        for t in (.22, .76): s.rect(u0, v0+h*t, u1, v0+h*(t+.04), F_PALE, lift+.012)
        w = (u1-u0)/n
        for i in range(n):
            a = u0+i*w
            s.line([(a+w*.04, v0+h*.32), (a+w*.5, v0+h*.69), (a+w*.96, v0+h*.32)], .032, F_CREAM, lift+.012)
            s.tri((a+w*.30, v0+h*.30), (a+w*.70, v0+h*.30), (a+w*.50, v0+h*.50), F_MINT if i % 2 else F_PALE, lift+.016)
    def chevron(s, u, v0, v1, w, lift=.024):
        """Grande scudo blu a punta in giu' con gli angoli concentrici verdi e chiari."""
        h = v1-v0
        s.quad([(u-w, v0+h*.52), (u, v0+h*.50), (u, v1), (u-w, v1)], F_NAVY, lift); s.quad([(u, v0+h*.50), (u+w, v0+h*.52), (u+w, v1), (u, v1)], F_NAVY, lift)
        s.tri((u+w, v0+h*.52), (u-w, v0+h*.52), (u, v0), F_NAVY, lift)
        for k, col, t in ((.82, F_MINT, .060), (.56, F_CREAM, .050), (.28, F_MINT, .040)):
            s.line([(u-w*k, v0+h*.96), (u-w*k, v0+h*(.52+.02*(1-k))), (u, v0+h*(.08+.44*(1-k))), (u+w*k, v0+h*(.52+.02*(1-k))), (u+w*k, v0+h*.96)], t, col, lift+.016)
def fab_quad(a, b, c, d, sag_=0., axis=(0, 0, -1)):
    """Superficie tesa fra quattro angoli (a-b in basso, d-c in alto) con la pancia nel mezzo."""
    a, b, c, d = (Vector(p) for p in (a, b, c, d)); ax = Vector(axis)
    return lambda u, v: a.lerp(b, u).lerp(d.lerp(c, u), v)+ax*sag_*math.sin(math.pi*u)*(.35+.65*math.sin(math.pi*v))
def fab_fur(mb, R, f, k, l=.10, col=None, d=(0, 0, -1), jit=.012):
    """Orlo di pelo a ciuffi lungo una linea f(t)."""
    n = L3(k, k//3, k//9); d = Vector(d).normalized()
    for i in range(n):
        p = f((i+R.random())/n)+Vector((R.uniform(-jit, jit), R.uniform(-jit, jit), R.uniform(-jit, jit)))
        lam(mb, p, d+Vector((R.gauss(0, .45), R.gauss(0, .45), R.gauss(0, .3))), l*R.uniform(.6, 1.3)*L3(1, 1.5, 2.2), l*.22*L3(1, 1.6, 2.4), hx(col or R.choice(F_FUR)), R.uniform(.85, 1.2))
def fab_edge(mb, R, cl, a, b, k=90, l=.11, rope=.016):
    f = lambda t: cl.pt(lerp(a[0], b[0], t), lerp(a[1], b[1], t), .02)
    cord(mb, [f(i/10) for i in range(11)], rope, F_HEMP); fab_fur(mb, R, f, k, l)
def fab_pole(mb, R, pts, r=.06, col=None):
    fl_branch(mb, R, pts, r, r*.78, col or R.choice(F_POLE))
def fab_tie(mb, R, p, r=.085, axis=(0, 0, 1)):
    fl_lash(mb, p, axis, r, 6, .016, F_HEMP); fl_lash(mb, p, (1, .3, .5), r*1.05, 3, .013, F_BLUE)
def fab_peg(mb, R, x, y, z=0., tx=0., ty=0.):
    fab_pole(mb, R, [(x-tx*.04, y-ty*.04, z-.05), (x+tx*.10, y+ty*.10, z+.34)], .040); fl_lash(mb, (x+tx*.06, y+ty*.06, z+.22), (tx, ty, 1), .042, 3, .011, F_HEMP)
def fab_floe(mb, R, x0, y0, x1, y1, h=.07, step=.55, shard=7):
    """Lastroni di ghiaccio irregolari sotto il pezzo, con qualche scheggia sul bordo."""
    nx, ny = max(2, round((x1-x0)/step)), max(2, round((y1-y0)/step)); w, d = (x1-x0)/nx, (y1-y0)/ny
    for i in range(nx):
        for j in range(ny):
            edge = i in (0, nx-1) or j in (0, ny-1)
            if (i in (0, nx-1)) and (j in (0, ny-1)) and R.random() < .6: continue
            fl_block(mb, R, (x0+(i+.5)*w+(R.uniform(-.09, .09) if edge else 0), y0+(j+.5)*d+(R.uniform(-.09, .09) if edge else 0), h*.45), w*.95, d*.94, h*R.uniform(.8, 1.1), .92)
    for k in range(shard):
        t = 6.2832*(k+R.uniform(-.3, .3))/shard; x = (x0+x1)/2+math.cos(t)*(x1-x0)*.52; y = (y0+y1)/2+math.sin(t)*(y1-y0)*.52; s = R.uniform(.09, .22)
        ice_block(mb, R, Vector((x, y, s*.45)), Vector((-math.sin(t), math.cos(t), 0)), Vector((math.cos(t), math.sin(t), 0)), Vector((math.cos(t)*.3, math.sin(t)*.3, 1)).normalized(), s*.8, s*.75, s, .95)
def fab_bag(mb, R, x, y, z, r, h, col, band=F_BLUE, fur=True, top=None):
    """Borsa appesa: pancia tonda, fascia colorata, collo legato e due corde fino al punto top."""
    with tint(mb, col): lathe(mb, [(0, 0, .65), (r*.72, h*.05, .85), (r, h*.28, 1.05), (r*.86, h*.55, 1.1), (r*.48, h*.80, .95), (r*.55, h, .9), (0, h*.93, .6)], PLASTER, (x, y, z), n=L3(18, 11, 7))
    for t, q, cc in ((.30, 1.015, band), (.40, .965, F_MINT)):
        cord(mb, [Vector((x+math.cos(6.2832*i/18)*r*q, y+math.sin(6.2832*i/18)*r*q, z+h*t)) for i in range(19)], r*(.09 if cc == band else .045), cc)
    cord(mb, [Vector((x+math.cos(6.2832*i/12)*r*.52, y+math.sin(6.2832*i/12)*r*.52, z+h*.82)) for i in range(13)], r*.08, F_HEMP)
    if fur: fab_fur(mb, R, lambda t: Vector((x+math.cos(6.2832*t)*r*.58, y+math.sin(6.2832*t)*r*.58, z+h*.99)), 70, r*.55)
    if top:
        for sg in (-1, 1): cord(mb, [Vector((x+sg*r*.45, y, z+h*.95)), Vector(top)], .011, F_HEMP)
def fab_beads(mb, R, p, l, col=F_NAVY, ice=False):
    """Filo di perle d'osso (o d'azzurro) con il fiocco o il legnetto in fondo."""
    p = Vector(p); cord(mb, [p, p-Vector((0, 0, l))], .010, F_HEMP)
    for i in range(3):
        o = p-Vector((0, 0, l*(.34+.11*i)))
        if ice: ball(mb, R, o+Vector(((i % 2)*.035-.017, 0, 0)), .037, '#8FD0F0', 1.15, n=L3(10, 8, 6))
        else: painted(mb, M_BONE, lambda: ball(mb, R, o, .030, TUSK, n=L3(9, 7, 5)))
    fl_tassel(mb, R, p-Vector((0, 0, l*.72)), l*.55, col)
def fab_bundle(mb, R, p, l, r, col):
    """Fagotto arrotolato e legato che pende."""
    p = Vector(p)
    with tint(mb, col): lathe(mb, [(0, 0, .65), (r*.95, l*.03, .9), (r*1.06, l*.5, 1.1), (r*.9, l*.96, 1.0), (0, l, .7)], PLASTER, (p.x, p.y, p.z-l), n=L3(14, 9, 6))
    for t in (.22, .78): cord(mb, [Vector((p.x+math.cos(6.2832*i/14)*r*1.08, p.y+math.sin(6.2832*i/14)*r*1.08, p.z-l*t)) for i in range(15)], r*.14, F_HEMP)
def fab_rug(mb, R, x, y, z, w, d, rz=0, fringe_=True, motif=True):
    """Tappeto tessuto: fondo blu, cornice verde e chiara, rombi alle testate, frange."""
    M_ = Matrix.Rotation(math.radians(rz), 3, 'Z'); c = Vector((x, y, z))
    f = lambda u, v: c+M_ @ Vector(((u-.5)*w, (v-.5)*d, .006*math.sin(u*11+x)*math.sin(v*8+y)))
    cl = fab_cloth(mb, R, f, (0, 0, 1), F_NAVY, 12, 8, .006, back=None)
    iu, iv = .07/w, .07/d
    cl.line([(iu, iv), (1-iu, iv), (1-iu, 1-iv), (iu, 1-iv), (iu, iv)], .040, F_MINT, .012)
    cl.line([(iu*2.1, iv*2.1), (1-iu*2.1, iv*2.1), (1-iu*2.1, 1-iv*2.1), (iu*2.1, 1-iv*2.1), (iu*2.1, iv*2.1)], .018, F_PALE, .014)
    if motif:
        bw = min(.34, w*.22)/w; n = max(2, round((d-.3)/.26))
        for a in (iu*2.6, 1-iu*2.6-bw):
            cl.line([(a+bw+.01 if a < .5 else a-.01, iv*2.5), (a+bw+.01 if a < .5 else a-.01, 1-iv*2.5)], .026, F_MINT, .014)
            for i in range(n):
                v0 = iv*2.6+(1-iv*5.2)*i/n; h = (1-iv*5.2)/n; m, mv = a+bw/2, v0+h/2
                cl.line([(m-bw*.42, mv), (m, v0+h*.90), (m+bw*.42, mv), (m, v0+h*.10), (m-bw*.42, mv)], .030, F_CREAM if i % 2 == 0 else F_MINT, .016)
                cl.quad([(m-bw*.14, mv), (m, mv-h*.16), (m+bw*.14, mv), (m, mv+h*.16)], F_PALE, .018)
    if fringe_:
        for u, sg in ((0, -1), (1, 1)):
            for i in range(L3(int(d/.035), int(d/.09), 5)):
                v = (i+.5)/max(1, L3(int(d/.035), int(d/.09), 5)); p = f(u, v)
                lam(mb, p, M_ @ Vector((sg, R.uniform(-.25, .25), -.06)), .11*R.uniform(.7, 1.2), L3(.012, .03, .06), hx(R.choice((F_CREAM, F_PALE, '#A89A7C'))), 1.0)
def floe_patch_tent(R):
    """Grande tenda di pelli rattoppate, 4,5 m: colmo su pali incrociati, tettoia aperta sul davanti, scudo blu sul fianco, giacigli, tappeti e borse appese."""
    mb = MB(); H, z0 = 2.45, .09; xl, xr = -1.55, 1.25
    fab_floe(mb, R, -2.45, -1.55, 2.6, 1.55, .08, .62, 14)
    # intelaiatura: coppie di pali incrociati ai capi e colmo
    for x, k in ((xl, -1), (xr, 1)):
        for sg in (-1, 1): fab_pole(mb, R, [(x+k*.03*sg, sg*1.05, .05), (x, sg*.45, 1.45), (x+.03*sg, -sg*.22, H+.36)], .070)
        fab_tie(mb, R, (x, 0, H+.02), .12)
    fab_pole(mb, R, [(xl-.42, 0, H-.02), (0, 0, H-.10), (xr+.45, 0, H)], .070)
    ridge = lambda u: Vector((lerp(xl, xr, u), 0, H+.02-.13*math.sin(math.pi*u)))
    # falda di dietro
    bk = fab_cloth(mb, R, lambda u, v: Vector((lerp(xl-.22, xr+.30, u), lerp(1.42, 0, v), lerp(z0+.06, H+.05, v)-.13*math.sin(math.pi*u)*v))+Vector((0, -.16*math.sin(math.pi*v)*math.sin(math.pi*u), -.08*math.sin(math.pi*v))), (0, .8, .6), F_CANVAS, 20, 14, .03)
    for q in ((.04, .08, .24, .34, F_PALE), (.40, .50, .60, .80, F_BLUE), (.66, .12, .90, .40, F_CREAM), (.10, .55, .30, .86, F_PALE)): bk.toppa(*q)
    bk.border(.02, .16, .30, .66, 4)
    # tettoia aperta sul davanti
    aw = fab_cloth(mb, R, lambda u, v: ridge(u).lerp(Vector((lerp(xl-.02, xr-.05, u), -.88, 1.86-.14*math.sin(math.pi*u))), v)+Vector((0, 0, -.10*math.sin(math.pi*v)*(.3+math.sin(math.pi*u)))), (0, -.5, .85), F_CREAM, 20, 10, .025)
    for q in ((.02, .10, .26, .52, F_CANVAS), (.22, .45, .42, .93, F_PALE), (.47, .05, .66, .40, F_CANVAS), (.30, .06, .47, .46, F_PALE)): aw.toppa(*q)
    aw.quad([(.56, 0), (.86, 0), (.99, .97), (.76, .97)], F_NAVY, .016); aw.quad([(.66, .02), (.75, .02), (.92, .93), (.84, .93)], F_BLUE, .028)
    aw.line([(.585, .02), (.79, .95)], .055, F_MINT, .040); aw.line([(.84, .02), (.975, .95)], .045, F_MINT, .040)
    aw.seam([(.56, 0), (.76, .97)]); aw.seam([(.86, 0), (.99, .97)]); aw.seam([(.02, .5), (.55, .55)])
    fab_edge(mb, R, aw, (.0, .995), (1., .995), 170, .10)
    # montanti della tettoia
    for x, lean in ((xl+.20, .06), (xr-.12, -.20)):
        fab_pole(mb, R, [(x-lean, -.99, .03), (x, -.92, 1.0), (x+lean*.5, -.87, 1.98)], .068); fab_tie(mb, R, (x+lean*.45, -.875, 1.82), .08)
        fab_tie(mb, R, (x-lean*.6, -.96, .42), .075)
    # fianco destro: telo spiovente con lo scudo blu
    rt = fab_cloth(mb, R, fab_quad((xr+.82, -1.26, z0), (xr+1.42, 1.24, z0), (xr+.06, .06, H), (xr, -.06, H), .14, (-1, .2, -.4)), (1, -.3, .7), F_CANVAS, 18, 16, .03)
    for q in ((.02, .10, .20, .34, F_BLUE), (.74, .08, .98, .44, F_PALE), (.62, .46, .97, .70, F_CREAM), (.04, .50, .24, .72, F_PALE)): rt.toppa(*q)
    rt.chevron(.45, .07, .88, .37)
    rt.seam([(.0, .45), (.20, .47)]); rt.seam([(.70, .0), (.66, .55), (.86, .98)])
    fab_edge(mb, R, rt, (0, .005), (1, .005), 110, .09); fab_edge(mb, R, rt, (.0, .0), (.0, .99), 70, .08)
    # lembo davanti a destra, dal montante al telo
    fl = fab_cloth(mb, R, fab_quad((xr+.06, -1.12, z0), (xr+.82, -1.26, z0), (xr+.04, -.10, H-.04), (xr-.12, -.82, 1.84), .08, (0, 1, 0)), (.2, -1, .2), F_CREAM, 10, 14, .03)
    fl.toppa(.40, .10, .72, .30, F_BLUE); fl.toppa(.12, .42, .50, .66, F_PALE); fl.seam([(.3, .0), (.45, .9)])
    # fianco sinistro, la sola meta' di dietro, e lembo scostato
    lf = fab_cloth(mb, R, fab_quad((xl-.66, 1.36, z0), (xl-.74, .05, z0), (xl-.02, -.02, H-.02), (xl-.08, .08, H), .10, (1, 0, 0)), (-1, .1, .5), '#B7AD98', 10, 12, .035)
    lf.toppa(.20, .12, .60, .40, F_PALE); lf.toppa(.35, .50, .80, .72, F_CANVAS); fab_edge(mb, R, lf, (0, .005), (1, .005), 50, .09); fab_edge(mb, R, lf, (.995, 0), (.995, .9), 60, .08)
    lf2 = fab_cloth(mb, R, fab_quad((xl-.80, -.78, z0), (xl-.60, -1.02, z0), (xl+.01, -.20, H-.20), (xl-.02, -.04, H-.04), .12, (1, 1, 0)), (-1, -.4, .4), '#A89F8C', 6, 12, .04)
    fab_edge(mb, R, lf2, (.99, .0), (.99, .95), 40, .08)
    # tappeti
    fab_rug(mb, R, -.10, -.55, .115, 2.45, 1.55, 3, True, True); fab_rug(mb, R, .10, -1.22, .135, 1.55, .55, -4, True, False)
    # giacigli
    for i in range(5): woody(mb, R, [(-1.55, .25+.20*i, .17), (.55, .25+.20*i+R.uniform(-.04, .04), .18)], .055, .050, F_POLE[i % 3], n=8, tip=False)
    fl_cushion(mb, R, (-.55, .62, .31), 1.75, .95, .20, '#9C907E', 420)
    pelt(mb, R, lambda u, v: Vector((lerp(-1.25, .35, u), lerp(1.00, .10, v), .43-.14*max(0, v-.78)/.22+.03*math.sin(u*9+v*5))), '#8E8476', k=12, h=.10)
    fab_fur(mb, R, lambda t: Vector((lerp(-1.2, .3, (t*7) % 1), lerp(.95, .15, t), .45)), 420, .09, None, (0, -.4, .4))
    roll(mb, R, (.62, .62, .34), .78, .17, DEEP, rz=8); roll(mb, R, (-1.22, -.02, .24), .62, .15, DEEP, rz=52); roll(mb, R, (-.92, .02, .48), .46, .11, '#3B6795', rz=48)
    fl_cushion(mb, R, (.40, .86, .58), .58, .40, .24, F_NAVY, 0, 12); fl_cushion(mb, R, (-1.18, .50, .50), .40, .46, .22, F_BLUE, 0, -20)
    for x, y in ((.40, .86), (-1.18, .50)): cord(mb, [Vector((x-.22, y-.19, .60)), Vector((x+.22, y-.16, .60))], .016, F_MINT)
    # cose appese davanti e dentro
    x = xl+.02; fab_bag(mb, R, x-.02, -1.10, .98, .22, .52, F_CREAM, F_BLUE, True, (x+.18, -.90, 1.82))
    for k, cc in enumerate((F_MINT, F_NAVY)): cord(mb, [Vector((x-.17, -1.31+.02*k, 1.28-.05*k)), Vector((x-.02, -1.34, 1.14-.05*k)), Vector((x+.13, -1.31, 1.28-.05*k))], .014, cc)
    fab_bag(mb, R, xl+.52, -.90, 1.14, .13, .30, F_BLUE, F_NAVY, False, (xl+.50, -.87, 1.78))
    fab_beads(mb, R, (xl+.78, -.86, 1.75), .55); fab_bag(mb, R, -.20, -.30, 1.52, .13, .30, '#7E6A4E', '#5A4430', False, (-.20, -.06, H-.10))
    roll(mb, R, (.22, -.66, 1.42), .48, .115, F_CREAM, rz=6); [cord(mb, [Vector((.22+s*.16, -.66, 1.50)), Vector((.22+s*.14, -.72, 1.80))], .011, F_HEMP) for s in (-1, 1)]
    fab_beads(mb, R, (xr-.62, -.90, 1.73), .66, F_CREAM); fab_bundle(mb, R, (xr-.45, -.92, 1.38), .46, .10, F_CREAM); cord(mb, [Vector((xr-.45, -.92, 1.38)), Vector((xr-.45, -.88, 1.73))], .012, F_HEMP)
    fab_beads(mb, R, (xr-.22, -1.0, 1.72), .80, F_HEMP); fab_beads(mb, R, (xr-.05, -.93, 1.78), .34, F_PALE, True)
    for x, l in ((-.75, .55), (-.55, .40), (.55, .34)):
        fab_beads(mb, R, (x, -.02, H-.14), l*.6); fab_bundle(mb, R, (x+.10, .05, H-.45), l*.7, .06, R.choice((F_BLUE, '#8A7C64')))
        cord(mb, [Vector((x+.10, .05, H-.45)), Vector((x+.10, 0, H-.10))], .010, F_HEMP)
    # tiranti e picchetti
    for x, y, a in ((xr+1.32, -1.34, (xr+.55, -.66, 1.28)), (xr+1.22, 1.45, (xr+.52, .72, 1.20)), (xl-.95, 1.45, (xl-.34, .72, 1.25)), (xl-.95, -.95, (xl-.05, -.14, H-.15))):
        cord(mb, sag((x, y, .30), a, .05), .014, F_HEMP); fab_peg(mb, R, x, y, .06, (x-a[0])*.3, (y-a[1])*.3)
    for y in (-1.26, 1.36): fab_pole(mb, R, [(xr+.55, y+.04, .14), (xr+1.32, y, .13)], .072)
    return mb, [((-2.2, .55, 0), (2.0, 1.45, 1.3), 'rot', 0), ((-2.1, -.1, 0), (-1.65, .55, 1.6), 'rot', 0), ((1.55, -1.2, 0), (2.4, .55, 1.3), 'rot', 0)]
def floe_small_tent(R):
    """Tendina di pelli a capanna, 2,4 m: timpano col grande scudo blu, toppe, pali incrociati e picchetti."""
    mb = MB(); H = 1.66; fab_floe(mb, R, -1.35, -1.15, 1.35, 1.15, .07, .55, 9)
    yf, yb = -.78, .78
    for y in (yf, yb):
        for sg in (-1, 1): fab_pole(mb, R, [(sg*1.08, y+(.03 if y > 0 else -.03)+sg*.02, .03), (sg*.46, y+sg*.02, .95), (-sg*.20, y+sg*.03, H+.33)], .052)
        fab_tie(mb, R, (0, y, H+.04), .085)
    fab_pole(mb, R, [(0, yf-.14, H), (0, yb+.14, H-.02)], .045)
    for sg in (-1, 1):
        cl = fab_cloth(mb, R, lambda u, v, sg=sg: Vector((sg*lerp(1.06, .02, v), lerp(yf, yb, u), lerp(.09, H+.03, v)-.07*math.sin(math.pi*u)*v-.05*math.sin(math.pi*v)*math.sin(math.pi*u))), (sg, 0, .7), F_CANVAS, 14, 12, .03)
        for q in ((.08, .14, .34, .38, F_BLUE), (.56, .40, .86, .66, F_PALE), (.14, .55, .42, .80, F_CREAM), (.62, .07, .92, .28, F_CREAM)): cl.toppa(*q)
        cl.quad([(.0, .76), (1, .72), (1, .99), (0, .99)], F_PALE, .018) if sg > 0 else cl.toppa(.36, .30, .60, .52, F_PALE)
        cl.seam([(.5, .02), (.48, .95)]); fab_edge(mb, R, cl, (0, .005), (1, .005), 55, .08, .013)
    # timpano davanti (scudo) e di dietro
    for y, out in ((yf, -1), (yb, 1)):
        cl = fab_cloth(mb, R, fab_quad((-1.05, y+out*.03, .09), (1.05, y+out*.03, .09), (.025, y, H), (-.025, y, H), .09*out, (0, 1, 0)), (0, out, .2), F_CREAM, 18, 14, .025)
        if out < 0:
            cl.toppa(.10, .08, .27, .25, F_BLUE); cl.toppa(.72, .20, .86, .36, F_PALE); cl.toppa(.64, .05, .78, .16, F_BLUE)
            cl.quad([(.24, .46), (.50, .20), (.50, .92), (.22, .80)], F_NAVY, .022); cl.quad([(.50, .20), (.76, .46), (.78, .80), (.50, .92)], F_NAVY, .022)
            for k, col, t in ((.80, F_MINT, .052), (.54, F_CREAM, .042), (.27, F_MINT, .034)):
                cl.line([(.5-.245*k, .50+.30*k), (.5-.225*k, .50-.02*k), (.5, .50-.24*k), (.5+.225*k, .50-.02*k), (.5+.245*k, .50+.30*k)], t, col, .040)
            cl.seam([(.24, .46), (.50, .20), (.76, .46)])
        else: cl.toppa(.30, .15, .62, .45, F_PALE); cl.toppa(.40, .52, .60, .70, F_BLUE)
        fab_edge(mb, R, cl, (0, .0), (.02, .97), 40, .07); fab_edge(mb, R, cl, (1, .0), (.98, .97), 40, .07)
    cord(mb, [Vector((0, yf-.10, H-.02)), Vector((.02, yf-.20, H-.36))], .012, F_HEMP); toggle(mb, R, (.02, yf-.20, H-.38), .08)
    for sx in (-1, 1):
        for y in (-.92, .92): cord(mb, sag((sx*1.22, y*1.08, .26), (sx*.68, y*.86, .72), .03), .012, F_HEMP); fab_peg(mb, R, sx*1.22, y*1.08, .05, sx*.6, y*.4)
    return mb, [((-1.1, -.85, 0), (1.1, .85, .7), 'rot', 0), ((-.55, -.8, .7), (.55, .8, 1.6), 'rot', 0)]
def floe_leanto(R):
    """Riparo inclinato, 2,4 m: telo rattoppato fra un'intelaiatura di pali e i picchetti davanti, con la fascia a rombi e l'orlo di pelo."""
    mb = MB(); fab_floe(mb, R, -1.35, -.95, 1.45, .95, .06, .52, 8)
    tl, tr = Vector((-.92, .30, 1.60)), Vector((1.00, .30, 1.66))
    for x, s in ((-.95, -1), (1.03, 1)):
        fab_pole(mb, R, [(x+s*.10, .06, .03), (x, .30, 1.62), (x-s*.05, .38, 1.90)], .055)
        fab_pole(mb, R, [(x+s*.26, .82, .03), (x+s*.02, .40, 1.45), (x-s*.08, .24, 1.84)], .048); fab_tie(mb, R, (x, .31, 1.64), .085)
        cord(mb, sag((x-s*.02, .36, 1.62), (x+s*.34, .78, .12), .05), .013, F_HEMP); fl_tassel(mb, R, (x+s*.17, .58, .80), .22, F_HEMP)
    fab_pole(mb, R, [(-1.16, .30, 1.60), (0, .31, 1.57), (1.22, .30, 1.67)], .048)
    f = fab_quad((-1.02, -.70, .26), (.82, -.72, .30), tr+Vector((0, -.04, .04)), tl+Vector((0, -.04, .04)), .20, (0, .35, -1))
    cl = fab_cloth(mb, R, f, (0, -.7, .7), F_CANVAS, 22, 18, .022)
    cl.quad([(0, .40), (.14, .42), (.26, 1), (0, 1)], F_NAVY, .016); cl.quad([(.84, .28), (1, .26), (1, 1), (.78, 1)], F_NAVY, .016)
    cl.line([(.89, .28), (.84, .99)], .05, F_MINT, .030); cl.line([(.95, .28), (.93, .99)], .03, F_CREAM, .030)
    for q in ((.20, .62, .44, .92, F_PALE), (.46, .55, .72, .80, F_CREAM), (.60, .78, .80, .99, F_PALE), (.30, .30, .54, .60, F_PALE), (.62, .30, .82, .52, F_BLUE), (.06, .24, .30, .48, F_CREAM), (.44, .80, .58, .97, F_BLUE)): cl.toppa(*q)
    cl.border(.04, .24, .0, 1., 8)
    cl.seam([(0, .25), (1, .25)]); cl.seam([(0, .99), (1, .99)]); cl.seam([(.27, .26), (.25, .98)])
    cord(mb, [cl.pt(i/12, .995, .02) for i in range(13)], .020, F_HEMP)
    fab_edge(mb, R, cl, (0, .01), (1, .01), 150, .11)
    for u in (.05, .35, .65, .95): fl_lash(mb, cl.pt(u, .985, 0), (1, 0, 0), .058, 3, .011, F_HEMP)
    for x, s, u in ((-1.16, -1, 0), (.98, 1, 1)):
        fab_pole(mb, R, [(x-s*.10, -.80, .04), (x+s*.06, -.72, .46)], .040); fab_pole(mb, R, [(x+s*.12, -.76, .05), (x-s*.08, -.72, .38)], .034); fab_tie(mb, R, (x, -.74, .28), .05)
        cord(mb, [cl.pt(u, .0, 0), Vector((x+s*.02, -.74, .34))], .014, F_HEMP)
    return mb, [((-1.1, -.2, 0), (1.15, .75, 1.6), 'rot', 0)]
def floe_patch_screen(R):
    """Paravento a tre ante, 3,4 m: canne legate, telo di toppe e rete chiara con la fascia blu, su travetti a terra."""
    mb = MB(); P_ = ((-1.70, -.35), (-.65, .30), (.62, .30), (1.55, -.30)); H = 1.68
    fab_floe(mb, R, -1.9, -.62, 1.8, .58, .06, .5, 8)
    for i, (x, y) in enumerate(P_):
        fab_pole(mb, R, [(x, y, .03), (x+R.uniform(-.03, .03), y, H*.55), (x+R.uniform(-.03, .03), y, H+.22)], .056)
        for z in (.30, H-.02): fab_tie(mb, R, (x, y, z), .066)
        fab_pole(mb, R, [(x-.10, y-.30, .12), (x+.08, y+.26, .12)], .055)
    for k, (a, b) in enumerate(zip(P_, P_[1:])):
        A, B = Vector((*a, 0)), Vector((*b, 0)); d = (B-A).normalized(); n = Vector((d.y, -d.x, 0))
        for z, r in ((H, .042), (.20, .036)): fab_pole(mb, R, [A-d*.14+Vector((0, 0, z)), (A+B)*.5+Vector((0, 0, z-.02)), B+d*.14+Vector((0, 0, z+.01))], r)
        if k == 0:
            m = L3(30, 18, 10)
            for i in range(m):
                p = A.lerp(B, .05+.90*(i+.5)/m); top = H+R.uniform(-.06, .12)
                woody(mb, R, [p+n*.01+Vector((0, 0, R.uniform(.10, .20))), p+n*(.02+R.uniform(-.01, .01))+Vector((0, 0, .9)), p+n*.01+d*R.uniform(-.02, .02)+Vector((0, 0, top))], L3(.017, .025, .04), L3(.012, .019, .035), R.choice(('#A8987A', '#94846A', '#B6A686')), n=6, groove=.1, tip=False)
            for z in (.55, 1.25):
                cord(mb, [A.lerp(B, t/24)+n*(.035 if t % 2 else .020)+Vector((0, 0, z)) for t in range(1, 24)], .016, F_HEMP)
            continue
        cl = fab_cloth(mb, R, fab_quad(A.lerp(B, .05)+Vector((0, 0, .24)), A.lerp(B, .95)+Vector((0, 0, .24)), A.lerp(B, .95)+Vector((0, 0, H-.07)), A.lerp(B, .05)+Vector((0, 0, H-.07)), .06, n), n, F_CANVAS if k == 1 else F_PALE, 16, 16, .025, back=F_SHADE if k == 1 else '#6A8494')
        if k == 1:
            for q in ((0, .0, .32, .42, F_NAVY), (.14, .34, .44, .72, F_BLUE), (.28, .52, .58, .80, F_PALE), (.60, .38, .86, .78, F_BLUE), (.52, .06, .78, .40, F_PALE), (.74, .0, .99, .30, F_CREAM), (.02, .56, .20, .99, F_CREAM), (.40, .70, .66, .98, F_CREAM), (.78, .66, .99, .99, F_PALE), (.34, .10, .54, .34, F_BLUE)): cl.toppa(q[0], q[1], q[2], q[3], q[4], .008+.0015*R.randrange(5))
            cl.tri((.86, .99), (.99, .99), (.92, .72), F_MINT, .030)
        else:
            cl.border(.04, .30, 0, 1, 5); cl.toppa(.55, .52, .80, .70, F_CREAM); cl.toppa(.14, .40, .30, .50, F_BLUE)
            if C.lod == 0:
                for i in range(1, 16): cl.line([(i/16, .31), (i/16, .99)], .006, '#A9C4D4', .006)
                for j in range(1, 12): cl.line([(.01, .31+.68*j/12), (.99, .31+.68*j/12)], .006, '#6C93AE', .007)
        cl.seam([(.01, .99), (.99, .99)]); cl.seam([(.01, .02), (.01, .98)]); cl.seam([(.99, .02), (.99, .98)])
        for u in (.04, .33, .66, .96): p = cl.pt(u, .99, 0); fl_lash(mb, p+Vector((0, 0, .065)), d, .052, 2, .011, F_HEMP); cord(mb, [p, p+Vector((0, 0, .07))], .010, F_HEMP)
    return mb, [((-1.75, -.45, 0), (-.65, .38, 1.7), 'rot', 0), ((-.65, .18, 0), (.62, .42, 1.7), 'rot', 0), ((.62, -.4, 0), (1.62, .38, 1.7), 'rot', 0)]
def fab_cape(mb, R, x, ztop, w, h, hood):
    """Mantello di pelliccia appeso: spalle gonfie di pelo, falde blu con la fascia verde, cappuccio e alamaro."""
    # pelliccia grigia dietro
    ba = fab_cloth(mb, R, lambda u, v: Vector((x+(u-.5)*w*lerp(1.12, .66, v**1.5), .06+.07*math.sin(u*14)*(1-v), lerp(ztop-h*1.04, ztop+.02, v))), (0, -1, 0), '#8A8274', 10, 12, .03, back='#6E675C')
    if C.lod < 2:
        for i in range(L3(650, 180, 0)):
            u, v = R.random(), R.random(); u = (u**.5*.5 if R.random() < .5 else 1-u**.5*.5) if i % 2 else u
            lam(mb, ba.pt(u, v, .01 if i % 3 else -.03), Vector(((u-.5)*1.1, -.2 if i % 3 else .3, -1)), L3(.11, .2, .2)*R.uniform(.7, 1.3), L3(.022, .045, .05), hx(R.choice(('#8A8274', '#6E675C', '#A49B8C'))), R.uniform(.9, 1.15))
    for sg in (-1, 1):
        def f(u, v, sg=sg):
            wid = lerp(.56, .34, v**1.4)*w
            xx = sg*(.015+u*wid*(1 if v < .8 else 1-.3*(v-.8)/.2))
            return Vector((x+xx, -.10-.045*math.sin(u*9.4+sg)*(1-v*.6)-.03*(1-u), ztop-.10-(h*.82+(.14 if u < .35 else 0)*(1-u/.35))*(1-v)-.10*u*u*v))
        cl = fab_cloth(mb, R, f, (0, -1, 0), F_NAVY if sg > 0 or not hood else F_BLUE, 10, 14, .012)
        cl.quad([(.0, .0), (.30, .0), (.14, .92), (0, .92)], F_BLUE if sg > 0 or not hood else F_NAVY, .012)
        cl.border(.09, .27, 0, 1, 3, .022, F_BLUE)
        cl.line([(.90, .30), (.82, .80)], .034, F_MINT, .028)
        for k in range(4): cl.tri((.74, .34+.12*k), (.74, .42+.12*k), (.62, .38+.12*k), F_MINT, .026)
        fab_edge(mb, R, cl, (.02, .0), (.98, .0), 70, .11); fab_edge(mb, R, cl, (.99, .0), (.99, .9), 60, .09, .010)
    # collo di pelo
    for k, (dz, ww, yy) in enumerate(((-.10, .72, -.09), (-.20, .80, -.11), (-.02, .48, -.07))):
        fab_fur(mb, R, lambda t: Vector((x+(t-.5)*w*ww, yy-.03*math.sin(math.pi*t), ztop+dz-.14*(abs(t-.5)*2)**2)), 190, .13, None, (0, -.55, -.8), .035)
    fl_cushion(mb, R, (x, .0, ztop-.08), w*.66, .22, .18, '#A89E8C', 160)
    if hood:
        c = Vector((x, -.04, ztop+.10))
        with tint(mb, '#8A8274'): sheet(mb, lambda u, v: (lambda a, b: c+Vector((math.cos(a)*math.cos(b)*.23, math.sin(a)*math.cos(b)*.17+.02, math.sin(b)*.27)))(math.pi*u, lerp(-.9, 1.5, v)), L3(14, 9, 6), L3(10, 7, 4), PLASTER, lambda u, v: .9+.2*n3((u*9, v*9, 3), 1.))
        ring = lambda t: c+Vector((math.cos(lerp(-1.05, 4.19, t))*.17, -.05, math.sin(lerp(-1.05, 4.19, t))*.22))
        cord(mb, [ring(i/20) for i in range(21)], .045, '#A89E8C')
        fab_fur(mb, R, ring, 220, .07, None, (0, -.8, -.3), .03)
        with tint(mb, '#2A2620'): sheet(mb, lambda u, v: c+Vector((math.cos(6.2832*u)*.16*v, .0, math.sin(6.2832*u)*.21*v)), L3(16, 10, 8), 2, PLASTER, lambda u, v: .5+.3*v)
    for s in (-1, 1): cord(mb, [Vector((x+s*w*.16, -.20, ztop-.22)), Vector((x, -.23, ztop-.34))], .014, F_HEMP)
    toggle(mb, R, (x, -.245, ztop-.35), .07); cord(mb, [Vector((x, -.24, ztop-.36)), Vector((x+.02, -.23, ztop-.62))], .012, F_HEMP); painted(mb, M_BONE, lambda: ball(mb, R, (x+.02, -.23, ztop-.64), .030, TUSK, n=8))
def floe_cape_rack(R):
    """Rastrelliera di pali, 1,8 m, con due mantelli di pelliccia: uno col cappuccio, l'altro con la mantella blu."""
    mb = MB(); fab_floe(mb, R, -1.05, -.45, 1.05, .45, .06, .42, 7)
    for sg in (-1, 1):
        fab_pole(mb, R, [(sg*.86, .06, .03), (sg*.83, .04, 1.0), (sg*.80, .03, 2.06)], .058); fab_tie(mb, R, (sg*.81, .03, 1.84), .078)
        fab_pole(mb, R, [(sg*.90, -.26, .10), (sg*.84, .30, .11)], .050)
    fab_pole(mb, R, [(-1.04, .03, 1.83), (0, .03, 1.86), (1.04, .03, 1.84)], .050)
    fab_cape(mb, R, -.39, 1.74, .80, 1.42, True); fab_cape(mb, R, .41, 1.78, .78, 1.40, False)
    for x in (-.39, .41): cord(mb, [Vector((x, 0, 1.70)), Vector((x, .02, 1.90))], .014, F_HEMP)
    painted(mb, M_BONE, lambda: bone(mb, R, [(.02, -.04, 1.86), (.02, -.07, 1.74), (.04, -.06, 1.64)], (.030, .022, .034), TUSK, seg=3))
    return mb, [((-.9, -.25, 0), (.9, .2, 1.9), 'rot', 0)]
def fab_float(mb, R, p, r):
    """Galleggiante di vetro azzurro nella sua rete di corda."""
    p = Vector(p); ball(mb, R, p, r, '#4FA4CC', 1.0, n=L3(16, 11, 7))
    if C.lod < 2:
        for k in range(3):
            a = 1.047*k+.3; cord(mb, [p+Vector((math.cos(a)*math.sin(t), math.sin(a)*math.sin(t), math.cos(t)))*r*1.03 for t in (6.2832*i/18 for i in range(19))], r*.055, F_HEMP)
        cord(mb, [p+Vector((math.cos(t)*r*1.04, math.sin(t)*r*1.04, 0)) for t in (6.2832*i/18 for i in range(19))], r*.055, F_HEMP)
        ball(mb, R, p+Vector((-r*.38, -r*.82, r*.38)), r*.16, '#D8F4FF', 1.4, n=6)
def floe_net_rail(R):
    """Due stenditoi, 2,6 m: la rete con i galleggianti di vetro e le borse, e la stanga bassa con pellicce, panno blu e perle."""
    mb = MB(); fab_floe(mb, R, -1.45, -.38, 1.40, .38, .06, .42, 6)
    for x, h in ((-1.20, 1.74), (.18, 1.72)):
        fab_pole(mb, R, [(x, .06, .03), (x+R.uniform(-.03, .03), .05, .9), (x, .05, h)], .055); fab_tie(mb, R, (x, .05, 1.56), .07)
        fab_pole(mb, R, [(x-.06, -.22, .11), (x+.04, .30, .11)], .048)
    fab_pole(mb, R, [(-1.44, .0, 1.58), (-.5, .0, 1.56), (.40, .0, 1.56)], .045)
    top = lambda u: Vector((lerp(-1.02, .10, u), -.02, 1.52-.07*math.sin(math.pi*u)))
    net = lambda u, v: top(u)+Vector((.05*math.sin(v*3)*(.5-u)*3, -.10*math.sin(math.pi*u)*v, -v*(.45+.62*math.sin(math.pi*min(1, u*.85+.06))**.8)))
    N, M = L3(13, 9, 5), L3(12, 8, 4)
    for sg in (1, -1):
        for k in range(-M, N+M):
            pts = [net((k+sg*j*1.0)/N if sg > 0 else (k+j)/N, j/M if sg > 0 else 1-j/M) for j in range(M+1) if 0 <= (k+j)/N <= 1]
            if len(pts) > 1: cord(mb, pts, .0085, '#8E8468')
    cord(mb, [net(i/16, 1) for i in range(17)], .016, F_HEMP); cord(mb, [net(0, i/8) for i in range(9)], .016, F_HEMP); cord(mb, [net(1, i/8) for i in range(9)], .016, F_HEMP)
    for i in range(8): fl_lash(mb, top((i+.5)/8)+Vector((0, .02, .035)), (1, 0, 0), .050, 2, .011, F_HEMP)
    cord(mb, [Vector((-1.20, -.06, 1.54)), Vector((-1.24, -.10, 1.00)), Vector((-1.16, -.12, .50))], .012, F_HEMP)
    for x, z, r in ((-1.25, .98, .11), (-1.10, .72, .095), (-1.04, .40, .12)): fab_float(mb, R, (x, -.13, z), r)
    painted(mb, M_BONE, lambda: (bone(mb, R, [(-.86, -.11, 1.18), (-.80, -.12, .92), (-.84, -.11, .80)], (.040, .030, .048), TUSK, seg=4), bone(mb, R, [(-.82, -.12, .88), (-.66, -.12, .84)], (.035, .045), TUSK, seg=3)))
    fab_bag(mb, R, -.44, -.14, .72, .15, .42, '#857156', F_NAVY, False, (-.44, -.02, 1.46)); fab_bag(mb, R, -.08, -.16, .62, .18, .56, F_CREAM, F_BLUE, False, (-.08, -.02, 1.46))
    for x in (-.44, -.08): fl_lash(mb, (x, -.14, 1.13 if x < -.3 else 1.16), (0, 0, 1), .06, 3, .013, F_HEMP)
    # stanga bassa a destra
    fab_pole(mb, R, [(.95, .10, .03), (.93, .08, .8), (.95, .08, 1.48)], .050); fab_pole(mb, R, [(.90, -.20, .11), (1.0, .30, .11)], .046)
    fab_pole(mb, R, [(.42, -.03, 1.34), (.95, -.02, 1.32), (1.40, -.03, 1.30)], .042); fab_tie(mb, R, (.95, .04, 1.32), .062)
    for x in (.58, .80, 1.18): fl_lash(mb, (x, -.03, 1.33), (1, 0, 0), .048, 3, .012, F_HEMP)
    fab_bag(mb, R, .57, -.07, .66, .14, .42, '#B3A68E', F_BLUE, True, (.58, -.03, 1.32))
    fab_fur(mb, R, lambda t: Vector((.57+math.cos(6.2832*t)*.11, -.07+math.sin(6.2832*t)*.11, .80+.22*((t*5) % 1))), 160, .07)
    for k, (dx, cc) in enumerate(((-.06, F_NAVY), (.05, F_BLUE))):
        cl = fab_cloth(mb, R, lambda u, v, dx=dx, k=k: Vector((.82+dx+(u-.5)*lerp(.24, .06, v**.7)+.02*math.sin(v*5+k), -.07-.03*k-.04*math.sin(u*12)*(1-v*.7), lerp(.50+.08*k+.06*u, 1.16, v))), (0, -1, 0), cc, 6, 10, .012, back=F_NAVY)
        if k == 0: cl.line([(0, .12), (1, .14)], .04, F_MINT, .012)
    cord(mb, [Vector((.82, -.08, 1.16)), Vector((.80, -.03, 1.32))], .016, F_HEMP); fl_lash(mb, (.82, -.08, 1.12), (0, 0, 1), .045, 4, .014, F_HEMP); fl_tassel(mb, R, (.86, -.12, 1.10), .36, F_NAVY)
    cord(mb, [Vector((1.18, -.04, 1.33)), Vector((1.18, -.05, .62))], .012, F_HEMP)
    for i in range(5): painted(mb, M_BONE, lambda: ball(mb, R, (1.18, -.05, 1.12-.085*i), .040-.002*i, TUSK, n=9))
    with tint(mb, '#A89478'): lathe(mb, [(0, 0, .7), (.085, .02, .95), (.07, .20, 1.1), (.028, .30, .9), (0, .31, .8)], PLASTER, (1.18, -.05, .34), n=L3(14, 9, 6))
    fl_lash(mb, (1.18, -.05, .52), (0, 0, 1), .060, 3, .013, F_BLUE)
    return mb, [((-1.35, -.25, 0), (.3, .2, 1.6), 'rot', 0), ((.42, -.2, 0), (1.35, .2, 1.4), 'rot', 0)]
def fab_hank(mb, R, c, a, b, col, turns=3, r=.022, two=None):
    """Matassa di corda posata a terra."""
    c = Vector(c)
    for k in range(turns):
        q = 1-.11*k; off = Vector((R.uniform(-.015, .015), R.uniform(-.015, .015), r*1.1*(k % 2)))
        cord(mb, [c+off+Vector((math.cos(t)*a*q, math.sin(t)*b*q, 0)) for t in (6.2832*i/L3(30, 20, 10) for i in range(L3(31, 21, 11)))], r, two if two and k % 2 else col)
def floe_woven_rugs(R):
    """Tappeti tessuti sovrapposti, 3 m, con uno arrotolato, pelli piegate a pelo lungo e matasse di corda."""
    mb = MB()
    fab_rug(mb, R, .50, .46, .030, 1.85, 1.15, 16); fab_rug(mb, R, -.20, -.30, .058, 2.05, 1.30, 17)
    # tappeto di pelliccia col rombo
    M_ = Matrix.Rotation(math.radians(22), 3, 'Z'); c = Vector((-.34, .18, .13))
    f = lambda u, v: c+M_ @ Vector(((u-.5)*.92, (v-.5)*.74, .022*math.sin(u*7)*math.sin(v*6)))
    cl = fab_cloth(mb, R, f, (0, 0, 1), '#B9AC94', 14, 12, .012, back=None)
    cl.line([(.12, .12), (.88, .12), (.88, .88), (.12, .88), (.12, .12)], .075, F_NAVY, .012)
    cl.line([(.19, .19), (.81, .19), (.81, .81), (.19, .81), (.19, .19)], .022, F_MINT, .022)
    cl.quad([(.30, .50), (.50, .27), (.70, .50), (.50, .73)], F_NAVY, .014); cl.line([(.33, .50), (.50, .31), (.67, .50), (.50, .69), (.33, .50)], .032, F_MINT, .026)
    cl.quad([(.43, .50), (.50, .42), (.57, .50), (.50, .58)], F_PALE, .028)
    for u, v in ((.30, .30), (.70, .30), (.30, .70), (.70, .70)): cl.quad([(u-.05, v), (u, v-.06), (u+.05, v), (u, v+.06)], F_BLUE, .016)
    for a, b in (((0, 0), (1, 0)), ((1, 0), (1, 1)), ((1, 1), (0, 1)), ((0, 1), (0, 0))):
        out = M_ @ Vector((.5*(a[0]+b[0])-.5, .5*(a[1]+b[1])-.5, -.02))
        fab_fur(mb, R, lambda t, a=a, b=b: f(lerp(a[0], b[0], t), lerp(a[1], b[1], t)), 100, .085, None, out)
    # arrotolato
    roll(mb, R, (-1.02, .24, .27), .92, .20, F_BLUE, fur=False, rz=58, straps=2)
    ax = Matrix.Rotation(math.radians(58), 3, 'Z') @ Vector((1, 0, 0)); ay = Vector((-ax.y, ax.x, 0))
    for t, cc, w in ((-.40, F_CREAM, .030), (-.16, F_MINT, .022), (0, F_CREAM, .016), (.16, F_MINT, .022), (.40, F_CREAM, .030)):
        o = Vector((-1.02, .24, .27))+ax*.92*t
        cord(mb, [o+(ay*math.cos(a)+Vector((0, 0, math.sin(a))))*.208 for a in (6.2832*i/24 for i in range(25))], w, cc)
    for sg in (-1, 1):
        o = Vector((-1.02, .24, .27))+ax*sg*.485
        cord(mb, [o+(ay*math.cos(t)+Vector((0, 0, math.sin(t))))*.18*t/18.8 for t in (18.8*i/54 for i in range(1, 55))], .018, F_PALE)
    # pelli piegate
    for k in range(3):
        fl_cushion(mb, R, (.30+.015*k, -.50, .115+.085*k), .72-.06*k, .50-.04*k, .10, ('#A99C86', '#C2B69E', '#B4A790')[k], 260 if k == 2 else 90, 24)
    M2 = Matrix.Rotation(math.radians(24), 3, 'Z')
    g = lambda u, v: Vector((.32, -.50, 0))+M2 @ Vector(((u-.5)*.36+.12, lerp(.24, -.29, v), .345-max(0, v-.72)*.80))
    st = fab_cloth(mb, R, g, (0, -.3, 1), F_BLUE, 6, 12, .006); st.border(.66, .97, 0, 1, 2); st.line([(.1, .02), (.1, .62)], .03, F_MINT, .014); st.line([(.9, .02), (.9, .62)], .03, F_CREAM, .014)
    fab_fur(mb, R, lambda t: g(t, 1), 45, .08); fab_fur(mb, R, lambda t: Vector((.32, -.50, .28))+M2 @ Vector((math.cos(6.2832*t)*.33, math.sin(6.2832*t)*.22, 0)), 190, .075, None, (0, 0, -.6))
    # matasse
    fab_hank(mb, R, (.92, -.72, .035), .22, .17, '#8C7446', 4, .024)
    fab_hank(mb, R, (1.34, -.36, .035), .26, .12, '#7C6A48', 3, .022, F_BLUE); toggle(mb, R, (1.10, -.42, .06), .07)
    fab_hank(mb, R, (1.32, .06, .05), .25, .13, '#9A8254', 4, .026); fl_lash(mb, (1.32, .06, .08), (1, 0, 0), .09, 4, .022, F_HEMP)
    cord(mb, [Vector((1.55, .06, .07)), Vector((1.68, .02, .035)), Vector((1.78, -.08, .025))], .022, '#9A8254'); fl_tassel(mb, R, (1.72, -.02, .26), .22, F_BLUE)
    return mb, [((-1.35, -.75, 0), (.75, .7, .3), 'rot', 0)]
def fab_boot(mb, R, x, y, z, rz):
    """Stivale di feltro con risvolto di pelliccia e lacci blu."""
    with put(mb, x, y, z, rz):
        fl_cushion(mb, R, (0, -.07, .085), .24, .38, .17, '#8E8270', 90)
        with tint(mb, '#A2947C'): lathe(mb, [(.105, .08, .8), (.098, .18, 1.0), (.108, .30, 1.1), (.125, .40, 1.05), (.09, .42, .5), (0, .36, .3)], PLASTER, (0, .02, 0), n=L3(18, 11, 7))
        for k, zz in enumerate((.15, .19, .26)): cord(mb, [Vector((math.cos(6.2832*i/16)*.113, .02+math.sin(6.2832*i/16)*.113, zz+.012*math.sin(6.2832*i/16*2+k))) for i in range(17)], .012, F_BLUE if k != 1 else F_HEMP)
        cord(mb, [Vector((-.02, -.10, .25)), Vector((.03, -.13, .17)), Vector((.02, -.20, .15))], .009, F_HEMP)
        cord(mb, [Vector((math.cos(6.2832*i/16)*.120, .02+math.sin(6.2832*i/16)*.120, .385)) for i in range(17)], .034, '#C4BAA6')
        fab_fur(mb, R, lambda t: Vector((math.cos(6.2832*t*3)*.135, .02+math.sin(6.2832*t*3)*.135, .35+.09*t)), 230, .065, None, (0, 0, -.5))
def floe_boot_warmer(R):
    """Fornellino di pietra col fuoco, bollitore e straccio, e un paio di stivali di pelliccia ad asciugare su un telo."""
    mb = MB(); fab_floe(mb, R, -.78, -.42, .82, .42, .06, .42, 6)
    x = -.38; C_ = ('#4E5058', '#5A5C64', '#44464E')
    for sg in (-1, 1):
        for i in range(3): stone_(mb, R, (x+sg*.19, -.03, .12+.105*i), (.14, .38, .13), R.uniform(-6, 6), R.choice(C_))
    stone_(mb, R, (x, .14, .22), (.34, .12, .34), 0, '#2E2C2E'); stone_(mb, R, (x, -.04, .085), (.40, .42, .08), 0, C_[2])
    stone_(mb, R, (x, -.02, .435), (.58, .46, .11), 0, C_[1])
    cord(mb, [Vector((x+math.cos(a)*.135, -.215, .24+math.sin(a)*.15)) for a in (math.pi*i/12 for i in range(13))], .036, '#6A6C72')
    for i in range(4): woody(mb, R, [(x-.10+.06*i, -.22, .135), (x-.04+.03*i, -.02, .16)], .022, .020, '#4A3222', n=6, tip=False)
    for i in range(7): ball(mb, R, (x+R.uniform(-.09, .09), -.19+R.uniform(-.03, .05), .14), .022, '#E86A20', 1.5, n=6)
    fl_flame(mb, R, x, -.20, .15, .22)
    with tint(mb, '#3A3C42'):
        lathe(mb, [(0, 0, .6), (.12, .005, .8), (.165, .07, 1.1), (.14, .15, 1.2), (.08, .19, 1.0), (.075, .205, 1.4), (0, .215, .9)], PLASTER, (x, 0, .49), n=L3(20, 12, 8))
    ball(mb, R, (x, 0, .72), .024, '#2E3036', n=8)
    cord(mb, [Vector((x+.135, 0, .57)), Vector((x+.22, 0, .60)), Vector((x+.27, 0, .69))], .024, '#34363C')
    cord(mb, [Vector((x+math.cos(a)*.13, 0, .66+math.sin(a)*.17)) for a in (math.pi*i/14 for i in range(15))], .014, '#2A2C30')
    cl = fab_cloth(mb, R, lambda u, v: Vector((x+.09+u*.20+.03*math.sin(v*5)*u, lerp(.10, -.26, min(1, v*1.7))-.02*max(0, v-.6), .50-max(0, v-.58)*.62+.012*math.sin(u*12))), (.1, -.5, 1), F_CREAM, 6, 14, .008)
    cl.line([(.05, .90), (.95, .90)], .022, '#A89878', .008)
    for k, (w, d, col) in enumerate(((.74, .54, '#B5A890'), (.68, .50, '#9C9280'))):
        f = lambda u, v, w=w, d=d, k=k: Vector((.36+(u-.5)*w, -.01+(v-.5)*d, .095+.045*k+.008*math.sin(u*8+v*6)))
        t = fab_cloth(mb, R, f, (0, 0, 1), col, 8, 6, .006, back=None); t.seam([(.04, .06), (.96, .06)]); fab_fur(mb, R, lambda s, f=f: f(s, 0), 50, .05, None, (0, -1, -.3))
    fab_boot(mb, R, .22, .04, .145, -12); fab_boot(mb, R, .52, .0, .145, 10)
    return mb, [((-.68, -.28, 0), (-.08, .22, .72), 'rot', 0), ((.05, -.3, 0), (.72, .25, .55), 'rot', 0)]
FLOE_FABRICS = {n_: no_skirt(f_) for n_, f_ in (("floe_patch_tent", floe_patch_tent), ("floe_small_tent", floe_small_tent), ("floe_leanto", floe_leanto), ("floe_patch_screen", floe_patch_screen), ("floe_cape_rack", floe_cape_rack), ("floe_net_rail", floe_net_rail), ("floe_woven_rugs", floe_woven_rugs), ("floe_boot_warmer", floe_boot_warmer))}
