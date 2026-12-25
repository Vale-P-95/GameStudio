# ---- nuclei a ovest di Cedar Deep, tavole di dettaglio approvate il 24/12
# Bottega della resina e del miele (tavola "dettagli 1 negozi", in alto a sinistra). Prefisso sr_ per le funzioni di supporto.
# Fronte (banco dei barattoli) verso -Y, timpano col paiolo e la porta verso +X; origine al centro a terra, metri, eroe 1,70 m.
from contextlib import contextmanager
SHOP_RESIN = {}
SR_WOOD, SR_DARK, SR_POST, SR_PALE, SR_PLANK = '#94522E', '#5E321F', '#874828', '#B87440', ('#8A4A2A', '#7C4026', '#965430', '#6E3A22')
SR_SHAKES = ('#A8461F', '#963A1C', '#B85526', '#85331B', '#9E4A28', '#C0602C')
SR_HONEY = ('#DC7606', '#C86204', '#EA8C0A', '#A84C04', '#BC5A06')
SR_IRON, SR_GLASS, SR_CLOTH = '#3E3A3C', '#C49050', '#D9C49A'
@contextmanager
def sr_coarse(k=1):
    """Parti piccole o in ombra: dettaglio di k LOD piu' in basso (niente smussi, tronchi e torniti con meno lati)."""
    global C
    old = C; C = LodCfg(min(2, old.lod+k))
    try: yield
    finally: C = old
def sr_slim(fn):
    """Botteghe: al LOD0 tronchi a 6 lati e niente smussi sulle assi sottili, per stare vicino al budget di triangoli."""
    def run(R):
        global plank
        full, old_n = plank, C.log_n
        def thin(mb, R, c, size, rot=None, long=0, bev=.012): full(mb, R, c, size, rot, long, bev) if min(size) > .075 or C.lod else plank_flat(full, mb, R, c, size, rot, long)
        if not C.lod: C.log_n = 6; plank = thin
        try: return fn(R)
        finally: plank = full; C.log_n = old_n
    run.__name__ = fn.__name__
    return run
def plank_flat(full, mb, R, c, size, rot, long):
    with sr_coarse(): full(mb, R, c, size, rot, long, 0)
def sr_skin(mb, f0, f1, name, variant=None, scale=1.0, axes=None, keep=None):
    """Superficie condivisa sulle facce f0..f1; axes=(E, S): UV lungo la gronda E e su per la falda S; keep(centro) filtra le facce."""
    slot, tile = cs_slot(name, variant), CS_LIB.tile(name)*scale; done = set()
    for fi in range(f0, f1):
        p = [mb.v[i] for i in mb.f[fi]]; c = sum(p, Vector())/len(p)
        if keep and not keep(c): continue
        E, S = axes
        mb.uv[fi], mb.m[fi] = [(q.dot(E)/tile, q.dot(S)/tile) for q in p], slot; done.update(mb.f[fi])
    for i in done:
        k = min(1.0, max(0.55, 0.55+0.7*sum(mb.c[i][:3])/3)); mb.c[i] = (k, k, k)
def sr_slope(a, b):
    """Assi UV di una falda dal punto di gronda a al punto di colmo b, con la gronda lungo X."""
    S = (Vector(b)-Vector(a)).normalized(); S.x = 0; S.normalize()
    return Vector((1 if S.y > 0 else -1, 0, 0)), S
def sr_skin_auto(mb, f0, name, scale=1.0):
    """surf() su tutte le facce aggiunte da f0 (proiezione a scatola)."""
    f1 = len(mb.f); tile = CS_LIB.tile(name)*scale
    for fi in range(f0, f1):
        p = [mb.v[i] for i in mb.f[fi]]; n = (p[1]-p[0]).cross(p[-1]-p[0]); a = max(range(3), key=lambda k: abs(n[k]))
        mb.uv[fi], mb.m[fi] = [tuple(q[k]/tile for k in range(3) if k != a) for q in p], cs_slot(name, None)
    for i in {i for fi in range(f0, f1) for i in mb.f[fi]}:
        k = min(1.0, max(0.55, 0.55+0.7*sum(mb.c[i][:3])/3)); mb.c[i] = (k, k, k)
def sr_shred(mb, R, x, y, rx, ry, h, scale=.5):
    """Mucchietto di segatura e corteccia sfilacciata."""
    with surf(mb, "bark_shred", scale=scale), sr_coarse(): mound(mb, R, x, y, rx, ry, h, '#FFFFFF')
def sr_tube(mb, pts, rad, col, n=None, q=1.):
    """Colata o gambo liscio lungo i punti, con un raggio per punto."""
    n = n or L3(7, 5, 4); P_ = [Vector(p) for p in pts]; vs, cs = [], []
    for i, p in enumerate(P_):
        d = (P_[min(i+1, len(P_)-1)]-P_[max(i-1, 0)]).normalized(); s_ = d.cross(Vector((0, 1, 0))); s_ = s_.normalized() if s_.length > .1 else Vector((1, 0, 0)); t = s_.cross(d)
        for k in range(n): a = 6.2832*k/n; vs.append(p+(s_*math.cos(a)+t*math.sin(a))*rad[i]); cs.append(q*(.85+.3*max(0, math.cos(a-.9))))
    F = [(i*n+k, i*n+(k+1) % n, (i+1)*n+(k+1) % n, (i+1)*n+k) for i in range(len(P_)-1) for k in range(n)]+[tuple(range(n))[::-1], tuple(range((len(P_)-1)*n, len(P_)*n))]
    with tint(mb, col): mb.add(vs, F, [uv(PLASTER, .5, .5)]*len(vs), cs)
def sr_ring(mb, c, rx, ry, r, col, k, n=4, plane='xy'):
    """Anello di corda o di ferro leggero."""
    if C.lod == 2 and max(rx, ry) < .2: return
    n = min(n, 4 if max(rx, ry) > .08 else 3); c = Vector(c); P_ = [c+Vector((u, v, 0) if plane == 'xy' else (u, 0, v) if plane == 'xz' else (0, u, v)) for u, v in ((math.cos(6.2832*i/k)*rx, math.sin(6.2832*i/k)*ry) for i in range(k+1))]
    sr_tube(mb, P_, [r]*len(P_), col, n=n)
def sr_jar(mb, R, x, y, z, r, h, col=None, lid='cork', far=False):
    """Barattolo d'ambra: miele fino alle spalle, vetro chiaro, riflesso, tappo di sughero o telo legato."""
    col = col or R.choice(SR_HONEY[:3]); n = L3(6 if far else 8, 5 if far else 6, 4)
    if C.lod == 2:
        if not far:
            with tint(mb, col): lathe(mb, [(r*.8, 0, .6), (r, h*.6, 1.2), (r*.5, h, .9), (0, h, .8)], PLASTER, (x, y, z), n=4)
        return
    with tint(mb, col): lathe(mb, [(0, 0, .5), (r*.78, 0, .6), (r, h*.18, .9), (r*1.03, h*.45, 1.2), (r*.97, h*.64, 1.35)], PLASTER, (x, y, z), n=n)
    with tint(mb, SR_GLASS): lathe(mb, [(r*.97, h*.64, 1.15), (r*.80, h*.76, 1.), (r*.56, h*.82, .8), (r*.62, h*.90, 1.15), (0, h*.90, .7)], PLASTER, (x, y, z), n=n)
    if C.lod < 2 and not far:
        for dx, k in ((-.45, .8),):
            a = -1.5708+dx; c, s_ = math.cos(a), math.sin(a); e = Vector((-s_, c, 0))*r*.09*k; p = Vector((x+c*r*1.05, y+s_*r*1.05, z))
            cp_flat(mb, [p-e+Vector((0, 0, h*.24)), p+e+Vector((0, 0, h*.24)), p+e+Vector((0, 0, h*.60)), p-e+Vector((0, 0, h*.60))], [(0, 1, 2, 3)], '#F8C870', 1.)
    if lid == 'cork':
        with tint(mb, '#A87C4A'): lathe(mb, [(r*.46, h*.89, .8), (r*.50, h*1.04, 1.1), (0, h*1.06, 1)], PLASTER, (x, y, z), n=L3(5 if far else 8, 5, 4))
    elif lid == 'cloth':
        with tint(mb, SR_CLOTH): lathe(mb, [(r*.66, h*.85, .8), (r*.56, h*.92, 1), (r*.36, h*.97, 1.1), (0, h*.99, 1)], PLASTER, (x, y, z), n=n)
    if lid == 'cloth' and C.lod == 0 and not far: sr_ring(mb, (x, y, z+h*.86), r*.66, r*.66, .011, CP_ROPE, 7)
def sr_lump(mb, R, p, s):
    """Grumo di resina: scheggia sfaccettata."""
    with surf(mb, "resin", scale=.7): cc_coal(mb, R, p, s, R.choice(('#FFFFFF', '#E0D0C0', '#C8B0A0')))
def sr_pot(mb, R, x, y, z, r, col='#6E5448', fill=None, stick=True):
    cp_turn(mb, col, [(0, 0, .5), (r*.72, 0, .65), (r, r*.45, .95), (r*1.02, r*.9, 1.1), (r*.82, r*1.25, .8), (r*.94, r*1.42, 1.25), (r*.74, r*1.42, .7), (0, r*1.15, .4)], (x, y, z), n=L3(9, 7, 5))
    if fill: cp_turn(mb, fill, [(r*.78, r*1.30, 1.), (0, r*1.36, 1.2)], (x, y, z), n=L3(9, 7, 5))
    if stick: cp_stick(mb, R, (x+r*.1, y, z+r*1.1), (x-r*1.2, y-r*.2, z+r*2.5), r*.14, r*.20, col=SR_PALE, seg=1)
def sr_cauldron(mb, R, x, y, z):
    """Paiolo sul banco, miele che cola dal bordo verso +X e mestolo ritto."""
    r = .23; n = L3(16, 11, 8)
    cp_turn(mb, '#4A4648', [(0, 0, .5), (r*.62, 0, .6), (r*.98, r*.35, .85), (r*1.06, r*.75, 1.15), (r*.92, r*1.2, .9), (r*.96, r*1.34, .8), (r*1.08, r*1.42, 1.5), (r*1.04, r*1.54, 1.3), (r*.88, r*1.52, .7), (r*.84, r*1.2, .35)], (x, y, z), n=n)
    zt = z+r*1.46
    with surf(mb, "resin"): cp_turn(mb, '#FFFFFF', [(r*.89, r*1.43, .9), (r*.45, r*1.49, 1.15), (0, r*1.52, 1.25)], (x, y, z), n=n)
    for sg in (-1, 1): cp_loop(mb, (x, y+sg*r*1.12, z+r*1.05), .045, .045, .014, col=SR_IRON, k=L3(8, 6, 4), plane='yz')
    ex = x+r*1.08
    for dy, w, low in ((0., .045, z+.004), (.075, .022, z+.17), (-.06, .016, z+.23)):
        P_ = [(x+r*.75, y+dy, zt+.012), (ex, y+dy, zt+.02), (ex+.035, y+dy, zt-.05), (x+r*1.12+.02, y+dy, z+r*.8), (ex+.02, y+dy, low+.05), (ex+.03, y+dy, low)]
        with surf(mb, "resin", scale=.6): sr_tube(mb, P_, [w*.6, w, w*.75, w*.55, w*.7, w*(1.5 if low < z+.05 else 1.1)], '#FFFFFF', q=1.2)
    with surf(mb, "resin", scale=.6): cp_turn(mb, '#FFFFFF', [(.085, .002, .9), (.06, .022, 1.2), (0, .03, 1.3)], (ex+.035, y, z), n=L3(10, 7, 5))
    sr_tube(mb, [(x-.02, y, zt-.08), (x+.09, y-.01, zt+.20), (x+.17, y-.02, zt+.36), (x+.215, y-.02, zt+.385)], [.018, .019, .018, .017], SR_IRON, q=1.)
    cp_loop(mb, (x+.23, y-.02, zt+.415), .038, .038, .012, col=SR_IRON, k=L3(8, 6, 4), plane='xz')
def sr_chain(mb, x, y, z0, z1):
    """Catena di anelli alternati da z0 (in alto) a z1."""
    k = max(2, int((z0-z1)/.09)); h = (z0-z1)/k
    if C.lod == 2: cord(mb, [Vector((x, y, z0)), Vector((x, y, z1))], .012, SR_IRON); return
    for i in range(k): sr_ring(mb, (x, y, z0-h*(i+.5)), .024, h*.66, .009, SR_IRON, L3(6, 5, 4), 3, 'xz' if i % 2 else 'yz')
def sr_ladle(mb, R, x, y, z0, L, chain, r):
    """Mestolo di ferro appeso a una catena."""
    sr_chain(mb, x, y, z0, z0-chain); z = z0-chain
    cp_loop(mb, (x, y, z-.025), .026, .032, .010, col=SR_IRON, k=L3(8, 6, 4), plane='xz')
    if L > .01: sr_tube(mb, [(x, y, z-.05), (x, y, z-L)], [.017, .020], SR_IRON, n=L3(6, 4, 4))
    zc = z-L-r*.75
    with put(mb, x, y, zc, 0, 90): cp_turn(mb, SR_IRON, [(0, -r*.55, .7), (r*.7, -r*.4, .9), (r, -r*.05, 1.3), (r*.96, r*.12, 1.6), (r*.78, r*.08, .6), (r*.45, -r*.16, .4), (0, -r*.22, .35)], n=L3(10, 8, 5))
def sr_wraps(mb, x, y, z, r, k=3):
    for i in range(L3(k, 2, 1)): sr_ring(mb, (x, y, z+(i-(k-1)/2)*.052), r, r, .028, CP_ROPE if i % 2 else '#C49A5C', L3(8, 6, 4), L3(4, 3, 3))
def sr_planks(mb, R, a, b, z0, z1, w=.225, th=.06, cols=SR_PLANK, jag=.015):
    """Assito verticale da a a b (x, y)."""
    a, b = Vector((*a, 0)), Vector((*b, 0)); d = b-a; L = d.length; d.normalize(); k = max(1, round(L/L3(w, w*1.6, w*3.5))); rot = Matrix.Rotation(math.atan2(d.y, d.x), 4, 'Z')
    for i in range(k):
        p = a+d*L*(i+.5)/k; h = z1-z0-R.uniform(0, jag)
        with tint(mb, R.choice(cols)): plank(mb, R, (p.x, p.y, z0+h/2), (L/k+.002, th+R.uniform(-.008, .008), h), rot, long=2, bev=.008)
def sr_box(mb, R, x, y, z, sx, sy, sz, rz=0):
    """Cassetta chiusa con le traverse."""
    with put(mb, x, y, z, rz):
        cp_box(mb, R, (0, 0, sz/2), (sx, sy, sz), SR_WOOD, long=0, bev=.012)
        if C.lod < 2:
            for dz in (.03, sz-.03): cp_box(mb, R, (0, 0, dz), (sx+.025, sy+.025, .04), SR_DARK, long=0, bev=.006)
def forest_resin_shop(R):
    """Bottega della resina e del miele: banco ad angolo coi barattoli ambrati, paiolo che cola, mestoli in catena, scaffali e porta sul fianco."""
    mb = MB(); X, Yf, Yb, F = 1.45, -.90, 1.12, .12; zc = .98; zp = 2.26
    # ---------------- assito a terra e pedana davanti alla porta
    with tint(mb, SR_POST), sr_coarse():
        k = L3(14, 9, 3)
        for i in range(k): hb_box(mb, R, (lerp(-X, X, (i+.5)/k), (Yf+Yb)/2, F-.035), (2*X/k-.012, Yb-Yf, .07), 1)
    for i in range(L3(6, 4, 2)):
        k = L3(6, 4, 2)
        with tint(mb, R.choice(SR_PLANK)): hb_box(mb, R, (X+.04+.50*(i+.5)/k, .64, F-.03), (.50/k-.012, 1.04+R.uniform(-.05, .05), .06), 1)
    with tint(mb, SR_DARK): hb_box(mb, R, (X+.56, .64, .04), (.07, 1.06, .09), 1)
    # ---------------- muri di assi: retro, sinistra, tramezzo dietro lo scaffale
    with sr_coarse():
        sr_planks(mb, R, (-X, Yb), (X, Yb), 0, zp)
        sr_planks(mb, R, (-X, Yf+.05), (-X, Yb), 0, zp)
        sr_planks(mb, R, (.92, .12), (.92, Yb-.05), F, zp, cols=('#6E3A22', '#5E321F'))
        sr_planks(mb, R, (.92, .10), (X, .10), F, zp, cols=('#6E3A22', '#7C4026'))
    with tint(mb, SR_DARK):
        for z in (.5, 1.55): plank(mb, R, (-X-.04, (Yf+Yb)/2, z), (.05, Yb-Yf, .10), long=1); plank(mb, R, (0, Yb+.04, z), (2*X, .05, .10))
    # ---------------- zoccolo del fronte, sotto il banco
    with sr_coarse(): sr_planks(mb, R, (-X, Yf), (X, Yf), 0, zc-.08, w=.20)
    with tint(mb, SR_DARK):
        plank(mb, R, (0, Yf-.045, .08), (2*X, .06, .13)); plank(mb, R, (0, Yf-.04, zc-.16), (2*X, .05, .08))
    # ---------------- banco ad angolo: fronte e fianco del paiolo
    with tint(mb, SR_WOOD):
        plank(mb, R, (.02, -1.04, zc-.045), (3.42, .42, .09), bev=.02)
        plank(mb, R, (1.53, -.37, zc-.048), (.44, .93, .09), long=1, bev=.02)
    with tint(mb, SR_PALE): plank(mb, R, (.02, -1.245, zc-.03), (3.42, .03, .05))
    with tint(mb, SR_DARK):
        for x in (-1.60, -.55, 1.62): log(mb, R, (x, Yf-.02, .50), (x, -1.18, zc-.11), .04, seg=1)
        for y in (-.62, -.08): log(mb, R, (X+.02, y, .48), (1.68, y, zc-.11), .04, seg=1)
    # ---------------- sotto il fianco: tavole di fondo, casse e ciocchi
    sr_planks(mb, R, (1.12, Yf+.05), (1.12, .08), F, zc-.1, cols=('#5E321F', '#6E3A22'))
    with sr_coarse():
     sr_box(mb, R, 1.36, -.14, F, .34, .34, .36, 4); sr_box(mb, R, 1.34, -.58, F, .30, .40, .26, -8); sr_box(mb, R, 1.33, -.55, F+.26, .26, .26, .20, 12)
     for x, z, h in ((.62, 0, .17), (.98, 0, .17), (.80, .17, .15), (1.24, 0, .26)): sr_box(mb, R, x, -1.04, z, .33 if h < .2 else .22, .22, h, R.uniform(-8, 8))
    for i, (x, z) in enumerate(((.20, .07), (.36, .07), (.28, .20))): cp_stick(mb, R, (x, -1.22, z), (x+.02, -.94, z), .072, col=SR_PALE, seg=1)
    # ---------------- pali legati, travi, saette
    with tint(mb, SR_POST):
        for x, y in ((-X, Yf), (X, Yf), (-X, Yb), (X, Yb), (X, .10)):
            plank(mb, R, (x, y, zp/2), (.18 if y != .10 else .14, .18 if y != .10 else .14, zp), long=2, bev=.035)
        for y in (Yf, Yb): plank(mb, R, (-.08, y, zp+.05), (3.46, .15, .15), bev=.025)
        for x in (-X, X): plank(mb, R, (x, (Yf+Yb)/2, zp+.06), (.14, Yb-Yf+.36, .14), long=1, bev=.022)
        for x, s_ in ((-X, 1), (X, -1)): log(mb, R, (x, Yf, 1.80), (x+s_*.40, Yf, 2.24), .048, seg=1)
        for y, s_ in ((Yf, 1), (.10, -1), (.10, 1), (Yb, -1)): log(mb, R, (X, y, 1.82), (X, y+s_*.36, 2.24), .042, seg=1)
    for x, y in ((X, Yf), (-X, Yf)): sr_wraps(mb, x, y, 2.00, .125, 2); sr_wraps(mb, x, y, zc+.07, .125, 2)
    sr_wraps(mb, X, Yb, 2.02, .125)
    # ---------------- tetto: falde di scandole che si allargano in gronda, colmo a sella
    RX, yf, yb, yr, zf, zb, zr = 1.76, -1.42, 1.45, .10, 2.20, 2.22, 3.12
    lift = lambda u, v: .11*(2*u-1)**2*(.35+.65*v)
    fr = lambda u, v: Vector((lerp(-RX, RX, u), lerp(yf, yr, v), lerp(zf, zr, v**1.25)+lift(u, v)))
    bk = lambda u, v: Vector((lerp(-RX, RX, u), lerp(yb, yr, v), lerp(zb, zr, v**1.25)+lift(u, v)))
    for f, var in ((fr, None), (bk, "muschio")):
        f0 = len(mb.f)
        ch_shakes(mb, R, f, (0, yr, 1.8), ex=.31, w=.31, th=.05, cols=SR_SHAKES, lining='#5E2A1A', moss=0.)
        sr_skin(mb, f0+2*L3(8, 5, 2)*L3(10, 6, 3), len(mb.f), "cedar_shakes", var, 1.3, sr_slope(f(.5, 0), f(.5, 1)))        # dopo la fodera
        for u, sx in ((0, -1), (1, 1)): ch_barge(mb, R, f, u, (sx*.035, 0, -.005), SR_WOOD, L3(5, 3, 2), .15)
    with tint(mb, SR_WOOD):
        P_ = [Vector((x, yr, zr+.05+.11*(x/RX)**2+.06*(abs(x)/RX)**8)) for x in (lerp(-RX-.10, RX+.10, i/L3(8, 5, 3)) for i in range(L3(8, 5, 3)+1))]
        for i in range(len(P_)-1): lay(mb, R, P_[i], P_[i+1]+(P_[i+1]-P_[i])*.05, .15, .19, Vector((0, 0, 1)))
        for sx in (-1, 1): plank(mb, R, (sx*(RX+.04), yr, zr+.07), (.11, .26, .14), long=1, bev=.03)
    # ---------------- timpani a graticcio
    for sx in (-1, 1):
        with put(mb, sx*(X-.02), 0, 0, 90*sx):
            u = lambda y: sx*y
            cp_prism(mb, R, [(u(Yf), zp+.10), (u(Yb), zp+.10), (u(yr), zr-.06)], .07, '#B98454', wood=False)
            with tint(mb, SR_POST):
                y_ = -.045
                for a, b, w in (((Yf, zp+.12), (yr, zr-.04), .11), ((Yb, zp+.12), (yr, zr-.04), .11), ((yr, zp+.1), (yr, zr-.08), .12), ((yr-.06, zp+.16), (-.55, 2.70), .08), ((yr+.06, zp+.16), (.72, 2.70), .08)):
                    lay(mb, R, Vector((u(a[0]), y_, a[1])), Vector((u(b[0]), y_, b[1])), w, .07, Vector((0, 1, 0)).cross(Vector((u(b[0])-u(a[0]), 0, b[1]-a[1]))).normalized())
    # ---------------- telo appeso alla trave, sopra il paiolo
    sd = R.uniform(0, 9)
    with tint(mb, SR_DARK): log(mb, R, (X+.09, -.66, 2.17), (X+.09, -.12, 2.17), .022, seg=1)
    rag = lambda u, v: Vector((lerp(-.25, .25, u)*(1-.03*(1-v)), -.035*math.sin(u*11+sd)*(1-v*.6), 2.17-(1-v)*(.60+.10*math.sin(u*math.pi)+.055*math.sin(u*23+sd))))
    with put(mb, X+.10, -.39, 0, 90): cp_cloth(mb, rag, L3(12, 7, 4), L3(5, 3, 2), SR_CLOTH, hang=2.17)          # x locale lungo il telo: le UV della stoffa si stendono
    # ---------------- barattoli sul banco del fronte
    for x, y, r, h, lid in ((-1.14, -1.08, .150, .30, 'cloth'), (-.82, -.90, .165, .41, 'cloth'), (-.50, -.98, .085, .24, 'cork'), (-.56, -1.15, .100, .21, 'cork'), (.08, -1.08, .125, .26, 'cloth'), (-1.55, -1.02, .075, .17, 'cork')):
        sr_jar(mb, R, x, y, zc, r, h, lid=lid)
    cp_stick(mb, R, (.06, -1.06, zc+.19), (.30, -1.12, zc+.40), .014, .024, col=SR_PALE, seg=1)
    sr_pot(mb, R, -.90, -1.17, zc, .066, '#8A6A50')
    sr_pot(mb, R, .40, -1.08, zc, .085, '#6E6A6C', fill=SR_HONEY[3])
    sr_pot(mb, R, .98, -1.07, zc, .098, '#7A4A36', fill=SR_HONEY[1])
    cp_turn(mb, '#8A5030', [(0, 0, .5), (.11, 0, .7), (.13, .028, 1.1), (.10, .028, .7), (0, .02, .6)], (-.25, -1.12, zc), n=L3(10, 7, 5))
    for i in range(L3(7, 4, 2)): sr_lump(mb, R, (-.25+R.uniform(-.06, .06), -1.12+R.uniform(-.05, .05), zc+.05+R.uniform(0, .025)), .045)
    for x, y in ((-1.34, -1.16), (-.04, -1.18), (.66, -.98), (1.30, -1.10), (1.40, -1.02)): sr_lump(mb, R, (x, y, zc+.02), R.uniform(.028, .045))
    # ---------------- paiolo sul fianco, con orciolo e muschio
    sr_cauldron(mb, R, 1.46, -.40, zc)
    sr_jar(mb, R, 1.55, -.78, zc, .085, .19, SR_HONEY[4], 'cork')
    hb_moss_patch(mb, R, 1.62, -.02, zc+.005, .08, .09, 5, .045)
    # ---------------- interno dietro il banco: due mensole di barattoli e il piano di lavoro
    with tint(mb, SR_DARK), sr_coarse():
        for z in (1.25, 1.68): plank(mb, R, (-.35, Yb-.16, z), (1.95, .26, .045))
        plank(mb, R, (-.35, Yb-.24, .80), (2.0, .42, .06))
        for x in (-1.28, .58): plank(mb, R, (x, Yb-.10, 1.30), (.07, .14, .90), long=2)
    for z, step in ((1.27, .31), (1.70, .36)):
        x = -1.15
        while x < .5 and C.lod < 2:
            sr_jar(mb, R, x, Yb-.17, z, R.uniform(.065, .095), R.uniform(.17, .27), R.choice(SR_HONEY), R.choice(('cork', None)), far=True); x += step*1.1
    for x in (-1.05, -.35): sr_pot(mb, R, x, Yb-.28, .83, .11, '#6E5448', stick=False)
    for i in range(L3(6, 4, 2)): sr_lump(mb, R, (.25+R.gauss(0, .12), Yb-.28+R.gauss(0, .06), .86), .06)
    # ---------------- scaffale della porta (guarda verso +X), botticelle sotto
    with tint(mb, SR_WOOD), sr_coarse():
        for y in (.17, .93): plank(mb, R, (1.06, y, (F+2.0)/2), (.22, .05, 2.0-F), long=2)
        for z in (.86, 1.27, 1.68, 2.0): plank(mb, R, (1.07, .55, z), (.25, .80, .045), long=1)
    for z in (.88, 1.29, 1.70):
        for i, y in enumerate((.30, .55, .79) if C.lod < 2 else ()):
            sr_jar(mb, R, 1.09, y+R.uniform(-.02, .02), z, R.uniform(.072, .092), R.uniform(.19, .27), '#4A1E10' if (z, i) == (1.29, 2) else R.choice(SR_HONEY), 'cork', far=True)
    with put(mb, 1.33, .34, F): barrel(mb, R, .19, .56, col=SR_WOOD)
    with put(mb, 1.24, .74, F): barrel(mb, R, .17, .46, col='#8A4A28')
    # ---------------- porta aperta sul fianco
    with put(mb, X+.03, Yb-.07, F, -38):
        for i in range(3):
            with tint(mb, SR_PLANK[i]): plank(mb, R, (.095+.168*i, 0, .98), (.16, .055, 1.92), long=2)
        with tint(mb, SR_DARK):
            for z in (.22, 1.12, 1.74): plank(mb, R, (.26, -.042, z), (.50, .035, .10))
        cp_loop(mb, (.43, -.075, 1.02), .035, .045, .012, col=SR_IRON, k=L3(8, 6, 4), plane='xz')
    # ---------------- mestoli appesi alle catene, trave sporgente a sinistra
    with tint(mb, SR_WOOD): plank(mb, R, (-1.68, -1.10, zp-.04), (.52, .12, .13), bev=.025); log(mb, R, (-X, Yf-.04, 1.92), (-1.74, -1.10, zp-.08), .038, seg=1)
    with tint(mb, SR_POST): plank(mb, R, (-X, -1.02, zp-.04), (.11, .30, .11), long=1)
    sr_ladle(mb, R, -1.86, -1.10, zp-.10, .36, .16, .095)
    sr_ladle(mb, R, -1.66, -1.10, zp-.10, .33, .12, .082)
    with tint(mb, SR_POST): plank(mb, R, (-1.12, -1.02, zp+.03), (.09, .30, .09), long=1)
    sr_ladle(mb, R, -1.12, -1.13, zp-.02, 0, .34, .100)
    # ---------------- lanterne
    for x, y, z in ((-.28, -1.06, 1.80), (1.56, .50, 1.78)):
        sr_chain(mb, x, y, zp+.02, z+.16); lantern(mb, R, x, y, z)
        with tint(mb, SR_DARK): log(mb, R, (x, y, zp+.03), (x if x < 1 else X, Yf if x < 1 else y, zp+.04), .028, seg=1)
    HANG.clear()                                                                                  # appese alle catene, l'appoggio c'e' gia'
    # ---------------- barile della resina, orcio col pestello, grumi d'ambra a terra
    bx, by = -1.76, -1.20
    with put(mb, bx, by, 0): barrel(mb, R, .28, .66, liquid=SR_HONEY[0], col='#9A5A30')
    with surf(mb, "resin"):
        cp_turn(mb, '#FFFFFF', [(.21, .575, 1.), (.11, .595, 1.2), (0, .60, 1.3)], (bx, by, 0), n=L3(12, 8, 6))
        for a, low in (((-1.9, .20), (-1.3, .38), (-2.5, .44)) if C.lod < 2 else ((-1.9, .20),)):          # colate oltre il bordo del barile
            d = Vector((math.cos(a), math.sin(a), 0)); c = Vector((bx, by, 0))
            sr_tube(mb, [c+d*.20+Vector((0, 0, .60)), c+d*.25+Vector((0, 0, .67)), c+d*.275+Vector((0, 0, .60)), c+d*.30+Vector((0, 0, .48)), c+d*.305+Vector((0, 0, low+.04)), c+d*.30+Vector((0, 0, low))], [.03, .032, .026, .018, .024, .03], '#FFFFFF', q=1.2)
        cp_turn(mb, '#FFFFFF', [(.17, .004, .9), (.12, .016, 1.1), (0, .02, 1.2)], (bx+.05, by-.30, 0), n=L3(11, 8, 5))
    sr_shred(mb, R, -1.66, -1.56, .52, .30, .055)
    sr_shred(mb, R, 1.55, -1.12, .40, .24, .045)
    sr_shred(mb, R, 1.95, .55, .24, .55, .05)
    with sr_coarse():                                                                              # legna spaccata contro il muro di sinistra, corda arrotolata
        for row, (n_, z) in enumerate(((6, .075), (5, .20), (4, .325))):
            for i in range(n_ if C.lod < 2 else 2):
                y = .02+.15*i+.075*row if C.lod < 2 else .25+.4*i
                cp_stick(mb, R, (-X-.44+R.uniform(-.03, .03), y, z), (-X-.07, y, z), .075 if C.lod < 2 else .14, col=SR_PALE, seg=1)
        for k, z in enumerate((1.34, 1.31)): sr_ring(mb, (X+.02+.012*k, Yf-.115-.01*k, z), .10-.012*k, .19-.02*k, .017, CP_ROPE, L3(12, 8, 6), 4, 'xz')
    sr_pot(mb, R, -1.44, -1.43, 0, .125, '#5E4A44')
    for i in range(L3(18, 10, 5)):
        a = R.uniform(0, 6.28); d = math.sqrt(R.random()); sr_lump(mb, R, (-1.66+math.cos(a)*.27*d, -1.62+math.sin(a)*.16*d, .035+.11*(1-d)*R.random()), R.uniform(.045, .085))
    # ---------------- muschio, felci, erba e aghi secchi al piede
    for x, y, rx in ((-1.50, -.98, .20), (-.95, -1.00, .26), (.45, -1.16, .22), (1.45, -1.05, .24), (1.90, -.05, .14), (1.80, 1.22, .24), (-1.55, 1.15, .22), (-1.55, .1, .12), (.2, 1.20, .3)):
        hb_moss_patch(mb, R, x, y, .025, rx, .10, 2, .12)
    for x, y, s in ((1.80, 1.28, .48), (1.62, 1.42, .34), (-1.68, 1.22, .42)): fern(mb, R, x, y, 0, s, 4)
    cp_grass(mb, R, [(-2.05, -1.05), (-1.30, -1.08), (-.85, -1.10), (.48, -1.30), (1.55, -1.10), (1.92, .02), (-1.62, -.3), (-1.62, .9)], .55)
    for _ in range(L3(16, 8, 0)):
        x, y = R.choice(((-1.6, -1.55), (-.5, -1.25), (1.0, -1.35), (1.75, -.6), (1.85, .1))); cc_flake(mb, R, x+R.gauss(0, .2), y+R.gauss(0, .1), 0, R.uniform(.08, .15), R.choice(('#8A3A1C', '#A8561E', '#6E3A1E')))
    b = [((-1.69, -1.26, 0), (1.73, -.82, zc)), ((1.12, -.84, 0), (1.76, .10, zc)), ((-X-.06, Yf, 0), (-X+.08, Yb, zp)), ((-X, Yb-.08, 0), (X, Yb+.07, zp)), ((.86, .08, 0), (1.20, Yb, 2.0)),
         ((1.14, .15, 0), (1.52, .93, .68)), ((X, .08, 0), (X+.56, 1.16, F)), ((X-.09, Yb-.09, 0), (X+.09, Yb+.09, zp)), ((X-.09, Yf-.09, zc), (X+.09, Yf+.09, zp)), ((-X-.09, Yf-.09, zc), (-X+.09, Yf+.09, zp)),
         ((bx-.28, by-.28, 0), (bx+.28, by+.28, .66)), ((-1.60, -1.58, 0), (-1.28, -1.28, .28))]
    hb_done(mb, [])
    boxes = [(*q, 'rot', 0) for q in b]+[((X+.02, Yb-.12, F), (X+.45, Yb-.02, 2.05))]
    k, kz = .91, .95; mb.v = [Vector((v.x*k, v.y*k, v.z*kz)) for v in mb.v]                             # ingombro finale circa 3,9 x 3,1 x 3,4 m
    return mb, [((a[0]*k, a[1]*k, a[2]*kz), (c[0]*k, c[1]*k, c[2]*kz), 'rot', 0) for a, c, *_ in boxes]
BARE.add('forest_resin_shop')                                                                     # l'erba ai piedi e' messa a mano
SHOP_RESIN = {'forest_resin_shop': sr_slim(forest_resin_shop)}
