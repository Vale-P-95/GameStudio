"""Secondo gruppo di arredi di Hollow Plains: cantine, soffitte, pianerottolo (D-055, zero crediti). Stesse convenzioni di
hollow_plains_furniture.py: ogni p_* ritorna un MB, origine al centro a terra, fronte verso -Y, pezzi da parete con schiena su y = 0."""
LILAC, SLATEC, MOSS, WINE, SAGE = '#8E6AA8', '#6E7680', '#6E8440', '#7E2F3E', '#8C9A78'
# ---------- murature a mattoni in rilievo su una superficie qualsiasi
def brick_skin(mb, R, P, U, V, bw, bh, cols, d=.03, gap=.007, reg=None, skip=None, back='#6E5844', herring=False):
    """Mattoni smussati sulla superficie P(u, v) -> Vector (metri, normale = dP/du x dP/dv). skip(u, v) lascia un vano."""
    def N(u, v): a = P(u+.02, v)-P(u-.02, v); b = P(u, v+.02)-P(u, v-.02); return a.cross(b).normalized()
    rows = max(1, round((V[1]-V[0])/bh)); hh = (V[1]-V[0])/rows
    for r_ in range(rows):
        v0 = V[0]+hh*r_; n = max(1, round((U[1]-U[0])/bw)); w = (U[1]-U[0])/n; o = .5*(r_ % 2)
        for i in range(-1 if o else 0, n):
            a, b = max(U[0], U[0]+w*(i+o)), min(U[1], U[0]+w*(i+o+1))
            if b-a < .03 or (skip and skip((a+b)/2, v0+hh/2)): continue
            q = [(a+gap, v0+gap), (b-gap, v0+gap), (b-gap, v0+hh-gap), (a+gap, v0+hh-gap)]; e = .016; t = [(a+gap+e, v0+gap+e), (b-gap-e, v0+gap+e), (b-gap-e, v0+hh-gap-e), (a+gap+e, v0+hh-gap-e)]
            h = d*R.uniform(.75, 1.25); base = [P(*g)-N(*g)*.012 for g in q]; top = [P(*g)+N(*g)*h for g in t]; k = R.uniform(.80, 1.05); ou, ov = R.uniform(.1, .5), R.uniform(.1, .5); L = [uv(reg or PLASTER, ou+(g[0]-a)*.9, ov+(g[1]-v0)*.9) for g in q]
            with tint(mb, R.choice(cols)): mb.add(base+top, [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], L*2, [.45*k]*4+[k]*4, smooth=False)
    if back:
        nu, nv = max(2, round((U[1]-U[0])/.4)), max(2, round((V[1]-V[0])/.3)); fn = lambda u, v: P(lerp(*U, u), lerp(*V, v))-N(lerp(*U, u), lerp(*V, v))*.008
        with tint(mb, back):
            if not skip: sheet(mb, fn, nu, nv, PLASTER, .55, lambda u, v: (.2+.5*u, .2+.5*v))
def wedge(mb, R, poly, z0, z1, col, reg=None, course=.20):
    """Blocco pieno di muratura con pianta poly: corsi di pietra e pedata smussata."""
    n = max(1, round((z1-z0)/course)); h = (z1-z0)/n
    for i in range(n): tile(mb, R, poly, col if not isinstance(col, (list, tuple)) else R.choice(col), reg or S_PAINT, z0+h*(i+1), bev=.022, h=h, gap=.004)
# ---------- pezzi condivisi
def p_ladder(R, h=2.6, w=.46, lean=.55, col=OAK):
    """Scala a pioli appoggiata: piede in -Y, cima su y = 0."""
    mb = MB(); n = round(h/.28)
    for sx in (-1, 1):
        with tint(mb, col): log(mb, R, (sx*w/2*1.08, -lean, 0), (sx*w/2, 0, h), .038, .032, wob=.08, seg=2)
    for i in range(n): t = (i+.7)/n; rod(mb, (-w/2-.05, -lean*(1-t), h*t), (w/2+.05, -lean*(1-t), h*t), .020, HONEY, reg=W_PAINT[1])
    return mb
def p_trapdoor(R, w=.95, col=OAK, open_=False):
    """Botola di assi con cerniere e anello; open_ = alzata, con il buio e i primi pioli della scala."""
    mb = MB(); t = .07
    for sx in (-1, 1): box(mb, R, (sx*(w/2+.05), 0, .025), (.11, w+.22, .06), WALNUT, 1); box(mb, R, (0, sx*(w/2+.05), .025), (w+.22, .11, .06), WALNUT)
    if open_:
        quad(mb, [(-w/2, -w/2, .012), (w/2, -w/2, .012), (w/2, w/2, .012), (-w/2, w/2, .012)], DARK, .5)
        for sx in (-1, 1): rod(mb, (sx*.2, -.12, .01), (sx*.2, .14, .55), .03, OAK, reg=W_PAINT[1])
        for z in (.12, .38): rod(mb, (-.2, -.12+.26*z/.55, z), (.2, -.12+.26*z/.55, z), .02, HONEY, reg=W_PAINT[1])
    with put(mb, 0, w/2, .05, 0, 100 if open_ else 0):
        n = 4
        for i in range(n): box(mb, R, (-w/2+w*(i+.5)/n, -w/2, .03), (w/n-.006, w-.01, .045), col, 1)
        for y in (-w*.2, -w*.8): box(mb, R, (0, y, .06), (w-.10, .10, .03), HONEY); 
        for sx in (-1, 1): box(mb, R, (sx*w*.3, -w*.28, .08), (.05, w*.5, .012), IRONC, 1, bev=.004)
        with put(mb, 0, -w*.88, .07): tube(mb, [(-.06, 0, 0), (-.05, -.05, .01), (0, -.075, .012), (.05, -.05, .01), (.06, 0, 0)], .010, col=IRONC, reg=PLASTER, n=6)
    return mb
def p_crate(R, s=.5, h=.32, fill=None, col=PINE):
    """Cassetta di listelli; fill = colore della frutta, su paglia."""
    mb = MB()
    for sy in (-1, 1): [box(mb, R, (0, sy*s*.42, h*(k+.5)/3), (s*1.2, .025, h/3-.015), col) for k in range(3)]
    for sx in (-1, 1): [box(mb, R, (sx*s*.6, 0, h*(k+.5)/3), (.025, s*.84, h/3-.015), col, 1) for k in range(3)]; [box(mb, R, (sx*s*.57, sy*s*.39, h/2), (.05, .05, h), HONEY, 2) for sy in (-1, 1)]
    box(mb, R, (0, 0, .02), (s*1.15, s*.8, .03), col)
    if fill:
        with tint(mb, STRAWC): [log(mb, R, (R.uniform(-.5, .5)*s, R.uniform(-.36, .36)*s, h*.72), (R.uniform(-.68, .68)*s, R.uniform(-.5, .5)*s, h*1.02), .008, seg=1) for _ in range(22)]
        [soft(mb, (R.uniform(-.45, .45)*s, R.uniform(-.28, .28)*s, h*.68+R.uniform(0, .06)), (.11, .11, .10), fill, 2.1, .04, 10, 6) for _ in range(16)]
    return mb
def p_trunk(R, w=1.0, d=.55, h=.62, col='#A8432F', trim=IRONC, deco=None):
    """Baule con coperchio a botte, bande di ferro e maniglie."""
    mb = MB(); hb = h*.58
    for i in range(3): box(mb, R, (0, 0, .03+hb*(i+.5)/3), (w, d, hb/3-.006), col, bev=.01)
    k = 7
    for i in range(k):
        a = math.pi*(i+.5)/k; y, z = -d/2*math.cos(a), hb+.02+(h-hb)*math.sin(a); box(mb, R, (0, y*.96, z-.02), (w, math.pi*d/2/k*1.12, .045), col, 0, Matrix.Rotation(-(a-math.pi/2), 4, 'X'))
    for sx in (-1, 1):
        n = 14; P = [(-d/2*math.cos(math.pi*i/n)*.97, hb+(h-hb)*math.sin(math.pi*i/n)) for i in range(n+1)]
        with tint(mb, col): mb.add([(sx*(w/2-.01), y, z) for y, z in P], [tuple(range(n+1)) if sx < 0 else tuple(range(n, -1, -1))], [uv(W_PAINT[1], .3+z, .5+y) for y, z in P], [.8]*(n+1), smooth=False)
    for x in (-w*.36, 0, w*.36):
        box(mb, R, (x, 0, hb/2+.02), (.055, d+.03, hb), trim, 2, bev=.006)
        for i in range(k): a = math.pi*(i+.5)/k; box(mb, R, (x, -d/2*math.cos(a), hb+.02+(h-hb)*math.sin(a)+.004), (.055, math.pi*d/2/k*1.16, .018), trim, 1, Matrix.Rotation(-(a-math.pi/2), 4, 'X'), .004)
    box(mb, R, (0, 0, hb+.01), (w+.03, d+.04, .04), trim, bev=.006); box(mb, R, (0, -d/2-.03, hb-.03), (.12, .035, .15), BRASS, 2)
    for sx in (-1, 1): tube(mb, [(sx*w/2, -.09, hb*.66), (sx*(w/2+.05), -.07, hb*.55), (sx*(w/2+.05), .07, hb*.55), (sx*w/2, .09, hb*.66)], .012, col=trim, reg=PLASTER, n=6)
    if deco: [vine(mb, R, sx*w*.18, -d/2-.012, .06, hb-.14, deco, .09) for sx in (-1, 1)]
    return mb
def p_rug_oval(R, rx=1.15, ry=.72, cols=('#A8432F', CREAM)):
    """Tappeto intrecciato ovale con frange."""
    mb = MB(); r = ry; n = 9; w = r/n; e = rx-ry; K = 40
    def ring(q, z): return [((e if math.cos(a) > 0 else -e)*(1 if abs(math.cos(a)) > 1e-3 else 0)+q*math.cos(a), q*math.sin(a), z) for a in (2*math.pi*(i+.5)/K for i in range(K))]
    for i in range(n):
        q0, q1 = max(.001, w*i-.004), w*(i+1); A, B, C_, D = ring(q1, .002), ring(q1-w*.3, .020), ring(q0+w*.3, .021), ring(q0, .002); V = A+B+C_+D
        with tint(mb, cols[(i//2) % len(cols)] if len(cols) == 2 else cols[(i*7//3) % len(cols)]): mb.add(V, [(j*K+k, j*K+(k+1) % K, (j+1)*K+(k+1) % K, (j+1)*K+k) for j in range(3) for k in range(K)], [uv(PLASTER, .3+.2*x, .3+.2*y) for x, y, z in V], [.55]*K+[R.uniform(.92, 1)]*K+[1.]*K+[.55]*K)
    for i in range(70): a = 2*math.pi*i/70; x, y = (e if math.cos(a) > 0 else -e)+r*math.cos(a), r*math.sin(a); rod(mb, (x, y, .006), (x+.055*math.cos(a), y+.055*math.sin(a), .005), .008, cols[0], n=4)
    return mb
def braid(mb, R, x, y, z, col, L=.6, s=.075):
    """Treccia d'aglio o cipolle."""
    rod(mb, (x, y, z), (x, y, z-L), .010, STRAWC, n=5)
    for i in range(int(L/.062)): a = i*2.2; soft(mb, (x+.05*math.cos(a), y+.045*math.sin(a), z-.12-.062*i), (s, s, s*.95), col, 2, .05, 9, 6)
def bed(mb, R, w, L, col, cover, pillow='#F0E6D0', head=.95, foot=.62, style=0, cover2=None):
    """Letto a cassa: testata su y = 0. style 0 assi tonde, 1 montanti e corda, 2 pallet con paglia."""
    zt = .34
    if style == 2:
        for i in range(5): box(mb, R, (0, -L*(i+.5)/5, .06), (w, .14, .10), col)
        for sx in (-1, 1): box(mb, R, (sx*w*.38, -L/2, .03), (.10, L, .06), col, 1)
        with tint(mb, STRAWC):
            for sx in (-1, 1):
                for _ in range(26): t = R.random(); log(mb, R, (sx*w*.47, -L*t, .15), (sx*w*(.52+R.uniform(0, .05)), -L*(t+R.uniform(-.04, .04)), .24), .010, seg=1)
        zt = .12
    else:
        for y, h in ((-.03, head), (-L, foot)):
            for sx in (-1, 1):
                if style == 0: turn(mb, [(.045, 0, .7), (.05, h*.8, 1), (.038, h*.85, .8), (.058, h*.94, 1), (0, h, 1)], col, (sx*w/2, y, 0), n=12, sm=1)
                else: box(mb, R, (sx*w/2, y, h/2), (.09, .09, h), col, 2, bev=.02)
            n = 7
            if style == 0: [box(mb, R, (-w/2+w*(i+.5)/n, y, .20+(h*(.80+.20*math.cos((i+.5-n/2)/n*math.pi))-.20)/2), (w/n-.004, .05, h*(.80+.20*math.cos((i+.5-n/2)/n*math.pi))-.20), col, 2) for i in range(n)]
            else: box(mb, R, (0, y, h-.10), (w, .05, .12), col); [rod(mb, (sx*w/2, y, .42+.14*q), (-sx*w/2, y, .50+.14*q), .014, STRAWC) for sx in (-1, 1) for q in range(2)]
        for sx in (-1, 1): box(mb, R, (sx*w/2, -L/2, .32), (.055, L, .16), col, 1)
        if style == 1: [rod(mb, (sx*(w/2+.035), -L*(i+.5)/9, .28), (sx*(w/2+.035), -L*(i+.5)/9, .38), .014, STRAWC) for i in range(9) for sx in (-1, 1)]
    soft(mb, (0, -L/2, zt-.04), (w-.05, L-.08, .24), CREAM, 9, .01, 20); [soft(mb, (0+dx, -.27-.10*q, zt+.16+.06*q), (w*.66, .36, .16), c, 3.2, .05, 16, 8) for q, (dx, c) in enumerate(((0, pillow), (w*.06, cover2 or pillow))[:2 if cover2 else 1])]
    y0, y1 = -L*.36, -L+.05; W = w+.34; n = 20; sd = R.uniform(0, 9)
    def f(u, v):
        x = (u-.5)*W; y = lerp(y0, y1, v)+.03*math.sin(u*9+sd); e = abs(x)-w/2-.03; z = zt+.245+.018*n3((x*3, y*3, sd), 1.3)+.012*math.sin(v*17+x*2)
        if e > 0: x = math.copysign(w/2+.05+.02*math.sin(y*11+sd), x); z -= e*1.0+.02
        return Vector((x, y, z))
    cv = cover if isinstance(cover, (list, tuple)) else (cover,); g = [[hx(c) for c in (q if isinstance(q, (list, tuple)) else (q,))] for q in cv]     # righe, oppure scacchi se ogni riga ha piu' colori
    o = getattr(mb, 't', None); mb.t = None
    nv = 9 if len(g) > 1 else 1; nc = 8 if max(map(len, g)) > 1 else 1; t_ = lambda q, a, m_: lerp(q/m_, (q+1)/m_, a)
    for j in range(nv):
        for i in range(nc):
            q = g[j % len(g)]; q = q[i % len(q)]; cs = lambda u, v: tuple(a*(.88+.12*math.sin(t_(i, u, nc)*31+t_(j, v, nv)*23)) for a in q)
            for fl in (True, False): sheet(mb, lambda u, v: f(t_(i, u, nc), t_(j, v, nv)), 3 if nc > 1 else n, 4 if nv > 1 else 32, PLASTER, cs, lambda u, v: (.1+.6*t_(i, u, nc), .1+.8*t_(j, v, nv)), flip=fl)
    mb.t = o
    soft(mb, (0, y0+.06, zt+.17), (w+.10, .26, .09), pillow, 5, .03, 18)
def lantern_on(mb, R, x, y, z, s=1.1): lamp(mb, R, x, y, z+.42*s, s)
def garment(mb, w, h, col, seed=0, belt=None):
    """Abito o grembiule appeso a una gruccia: spalle in alto a z = 0."""
    f = lambda u, v: Vector((w*(u-.5)*lerp(1.15, .62, v**.7)*(1-.18*math.exp(-((v-.55)/.12)**2)), -.05-.03*math.sin(u*15+seed)*(1-v), -h*(1-v)-(.05*abs(2*u-1) if v > .95 else 0)))
    with tint(mb, col): [sheet(mb, f, 16, 10, PLASTER, lambda u, v: .82+.18*math.sin(u*15+seed+1), lambda u, v: (.1+.4*u, .1+.8*v), flip=fl) for fl in (False, True)]
    tube(mb, [(-w*.32, -.04, -.03), (0, -.04, .04), (w*.32, -.04, -.03)], .010, col=OAK, n=5); rod(mb, (0, -.04, .04), (0, -.04, .11), .006)
    if belt: box(mb, R0_, (0, -.075, -h*.45), (w*.72, .03, .045), belt)
def p_clothes_rail(R, items):
    """Pertica a muro con abiti: items = (x, larghezza, altezza, colore, cintura)."""
    w = 1.7; mb = MB(); rod(mb, (-w/2, -.16, 0), (w/2, -.16, 0), .022, OAK, reg=W_PAINT[1]); [box(mb, R, (sx*(w/2-.06), -.09, .0), (.06, .18, .07), HONEY, 1) for sx in (-1, 1)]
    for i, (x, wd, h, c, b) in enumerate(items):
        with put(mb, x, -.12, -.10): garment(mb, wd, h, c, i*2., b)
    return mb
# ---------- cantina del forno
def p_mill(R):
    """Mulino a mano: due macine su castello di legno, tramoggia, manovella e scivolo verso -Y."""
    mb = MB(); s = 1.05; h = .82; c = '#7E5638'; g = '#8E9094'
    for sx in (-1, 1):
        for sy in (-1, 1): box(mb, R, (sx*s/2, sy*s/2, h/2), (.13, .13, h), c, 2, bev=.02)
        box(mb, R, (sx*s/2, 0, h-.06), (.12, s, .15), c, 1, bev=.02); box(mb, R, (sx*s/2, 0, .20), (.08, s, .10), c, 1); box(mb, R, (0, sx*s/2, h-.06), (s, .12, .15), c, bev=.02)
    for i in range(5): box(mb, R, (0, -s/2+s*(i+.5)/5, h+.03), (s+.10, s/5-.006, .05), c)
    for z, r, t in ((h+.06, .50, .20), (h+.275, .48, .20)): turn(mb, [(r*.96, z, .6), (r, z+.03, .9), (r, z+t-.04, 1), (r*.95, z+t, 1), (.10, z+t+.012, .95), (.10, z+t-.05, .4), (0, z+t-.05, .3)], g, reg=S_PAINT[0], n=30, wob=.03, rep=3)
    for i in range(16): a = 2*math.pi*i/16; box(mb, R, (.30*math.cos(a), .30*math.sin(a), h+.485), (.30, .022, .012), '#6C6E72', 0, Matrix.Rotation(a+.5, 4, 'Z'), .003)
    for i in range(4):                                                                              # tramoggia
        with put(mb, 0, 0, h+.62, 90*i), tint(mb, '#94663F'): mb.add([(-.10, -.10, 0), (.10, -.10, 0), (.25, -.25, .26), (-.25, -.25, .26), (-.09, -.08, 0), (.09, -.08, 0), (.23, -.225, .26), (-.23, -.225, .26)], [(0, 1, 2, 3), (5, 4, 7, 6), (3, 2, 6, 7)], [uv(W_PAINT[1], q, k) for q, k in ((.1, .1), (.4, .1), (.5, .9), (0, .9))*2], [.7, .7, 1, 1, .5, .5, .8, .8], smooth=False)
        box(mb, R, (.17*math.cos(math.pi/4+math.pi*i/2), .17*math.sin(math.pi/4+math.pi*i/2), h+.55), (.05, .05, .18), c, 2)
    soft(mb, (0, 0, h+.74), (.40, .40, .10), '#D9B45E', 3, .06); tube(mb, [(s/2+.02, .1, h+.0), (s/2+.18, .1, h+.0), (s/2+.20, .1, h+.22), (s/2+.34, .1, h+.22)], .022, col=IRONC, reg=PLASTER)
    with put(mb, 0, -s/2-.30, h-.22):
        r_ = Matrix.Rotation(.72, 4, 'X'); box(mb, R, (0, 0, 0), (.32, .85, .035), '#94663F', 1, r_); [box(mb, R, (sx*.17, 0, .05), (.03, .85, .13), '#94663F', 1, r_) for sx in (-1, 1)]
    return mb
def p_flour_chest(R):
    mb = MB(); w, d, h = .95, .70, .55; c = '#7E5638'
    for sy in (-1, 1): [box(mb, R, (0, sy*d/2, h*(k+.5)/3), (w, .045, h/3-.006), c) for k in range(3)]
    for sx in (-1, 1): [box(mb, R, (sx*w/2, 0, h*(k+.5)/3), (.045, d, h/3-.006), c, 1) for k in range(3)]; [box(mb, R, (sx*(w/2-.02), sy*(d/2-.0), h/2), (.10, .07, h+.03), IRONC, 2, bev=.008) for sy in (-1, 1)]
    f = lambda u, v: Vector(((u-.5)*(w-.06), (v-.5)*(d-.06), h-.14+.17*math.exp(-((u-.5)**2+(v-.6)**2)*9)+.02*n3((u*4, v*4, 0), 1.5)))
    with tint(mb, '#F2EAD8'): sheet(mb, f, 12, 10, PLASTER, lambda u, v: .82+.18*math.exp(-((u-.5)**2+(v-.6)**2)*9))
    return mb
def p_grain_bin(R, r=.34, h=1.0):
    """Tino per il grano con coperchio e sportello a ribalta."""
    mb = MB(); merge(mb, p_barrel(R, r, h)); turn(mb, [(r*.98, h-.01, .8), (r*1.0, h+.04, 1), (0, h+.045, 1)], '#8A5F3C', reg=ENDS[0], n=20); box(mb, R, (0, 0, h+.065), (r*1.7, .09, .04), HONEY); box(mb, R, (.02, .0, h+.10), (.14, .035, .04), IRONC)
    with put(mb, 0, -r*1.06, h*.40):
        box(mb, R, (0, .02, .0), (.34, .06, .38), '#3E2C20', 2); [box(mb, R, (sx*.19, -.01, .0), (.05, .06, .44), HONEY, 2) for sx in (-1, 1)]; [box(mb, R, (-.10+.10*i, -.13, -.17), (.095, .032, .42), '#94663F', 2, Matrix.Rotation(-.50, 4, 'X')) for i in range(3)]; box(mb, R, (0, -.15, -.17), (.30, .025, .05), IRONC, 0, Matrix.Rotation(-.50, 4, 'X'))
    return mb
def p_sack_pile(R, rows=(4, 3, 2), col='#D9C7A0', tie=STRAWC):
    """Catasta di sacchi coricati con uno in piedi in cima."""
    mb = MB()
    for k, n in enumerate(rows):
        for i in range(n):
            with put(mb, -.40*(n-1)/2+.40*i+R.uniform(-.03, .03), -.05-.10*k+R.uniform(-.04, .04), .25*k, R.uniform(70, 110)): soft(mb, (0, 0, 0), (.72, .44, .30), R.choice((col, '#CFBB92', '#E2D2AE')), 3., .07, 18, 10); [box(mb, R, (sx*.345, 0, .15), (.03, .30, .10), '#B8A47C', 1) for sx in (-1, 1)]; [rod(mb, (.12+.05*i_, -.18, .285), (.16+.05*i_, -.12, .295), .005, '#A98A50', n=4) for i_ in range(3)]
    with put(mb, .1, -.18, .25*len(rows)-.02): sack(mb, R, 0, 0, .95, col); turn(mb, [(.10, .40, .8), (.12, .43, 1), (.10, .46, .8)], tie, reg=PLASTER, n=10)
    return mb
def p_handcart(R, load=None, wheels=2, col='#8E6040'):
    """Carretto basso a stanghe: due ruote, oppure carriola a una ruota; load = colore del carico."""
    mb = MB(); w, L, z = .62, .95, .36; sc = .24
    for i in range(3): box(mb, R, (0, -w/2+w*(i+.5)/3, z), (L, w/3-.006, .04), col)
    hs = .26 if load else .16
    for sy in (-1, 1): box(mb, R, (0, sy*w/2, z+hs/2), (L, .035, hs), col); box(mb, R, (-.35, sy*(w/2-.06), z-.05), (1.65, .06, .06), HONEY)
    for sx in (-1, 1): box(mb, R, (sx*L/2, 0, z+hs/2), (.035, w, hs), col, 1); box(mb, R, (sx*L/2, 0, z+hs*.5), (.05, .08, hs+.06), HONEY, 2)
    for y in ((-w/2-.05, w/2+.05) if wheels == 2 else (0,)):
        x0 = .22 if wheels == 2 else .66
        with put(mb, x0, y-.03, sc): wheel(mb, R, sc, .06)
        rod(mb, (x0, -w/2-.06, sc), (x0, w/2+.06, sc), .022)
    if wheels == 1: [rod(mb, (.40, sy*w*.40, z-.04), (.66, sy*.06, sc), .03, HONEY, reg=W_PAINT[1]) for sy in (-1, 1)]
    for sy in (-1, 1): box(mb, R, (-.32, sy*(w/2-.06), .17), (.05, .05, .34), HONEY, 2)
    if load: [soft(mb, (R.uniform(-.36, .36), R.uniform(-.2, .2), z+.08+R.uniform(0, .20)), (.22, .20, .17), load if R.random() < .7 else '#C98A62', 2.6, .15, 9, 6) for _ in range(26)]
    return mb
def p_scale_bench(R):
    """Panchetto con bilancia d'ottone a due piatti."""
    mb = p_bench(R, 1.15, .36, .44); z = .44; turn(mb, [(.13, 0, .7), (.14, .02, 1), (.05, .06, .8), (.03, .12, 1), (.022, .42, 1), (.035, .46, 1), (0, .52, 1)], BRASS, (0, 0, z), PLASTER, 14, sm=1); tube(mb, [(-.34, 0, z+.42), (-.15, 0, z+.46), (.15, 0, z+.46), (.34, 0, z+.42)], .013, col=BRASS, reg=PLASTER, n=6)
    for sx in (-1, 1):
        for a in (.5, 2.6, 4.7): rod(mb, (sx*.34, 0, z+.42), (sx*.34+.12*math.cos(a), .12*math.sin(a), z+.10), .004, BRASS, n=4)
        turn(mb, [(0, .055, .7), (.09, .065, .8), (.135, .10, 1), (.125, .10, .9), (.08, .075, .7), (0, .07, .7)], BRASS, (sx*.34, 0, z), PLASTER, 16)
    return mb
def p_provisions_rack(R, w=1.5):
    """Trave con ganci: trecce d'aglio, cipolle e anello di paglia."""
    mb = MB(); box(mb, R, (0, -.07, 0), (w, .10, .11), HONEY)
    for i, (k, c) in enumerate((('b', '#EFE6D8'), ('b', '#D9C2CC'), ('r', STRAWC), ('b', '#D9A24A'), ('b', '#C98A3A'))):
        x = -w/2+w*(i+.5)/5; rod(mb, (x, -.10, -.03), (x, -.17, -.05), .009)
        if k == 'b': braid(mb, R, x, -.17, -.04, c, R.uniform(.50, .70))
        else: merge(mb, p_straw(R, 'ring'), x, -.10, -.26)
    return mb
def niche_fill(mb, R, w, h, kind='cheese'):
    """Riempie una nicchia ad arco: formaggi sul ripiano alto e miele sotto, o vasi."""
    box(mb, R, (0, -.08, h*.42), (w, .20, .04), OAK)
    for i in range(3): x = -w/2+w*(i+.5)/3; cheese(mb, x, -.09, h*.42+.02, .19-.02*(i % 2)); turn(mb, [(.055, 0, .7), (.068, .03, 1), (.068, .12, 1), (.05, .15, .9)], '#D98A1E', (x, -.09, .03), PLASTER, 12, sm=1); turn(mb, [(.055, .145, .8), (.055, .175, 1), (0, .18, 1)], '#C9A06A', (x, -.09, .03), PLASTER, 12)
def p_scoop(R):
    mb = MB(); f = lambda u, v: Vector((.09*math.cos(math.pi*(1+u)), -.17+.34*v, .10+.09*math.sin(math.pi*(1+u))*(1-.2*v))); 
    with tint(mb, OAK): sheet(mb, f, 8, 3, W_PAINT[1], .7); sheet(mb, f, 8, 3, W_PAINT[1], 1., flip=True)
    tube(mb, [(0, .15, .06), (0, .25, .10), (0, .36, .12)], .018, col=OAK); soft(mb, (0, -.02, .03), (.14, .26, .09), '#F2EAD8', 2.5); return mb
# ---------- camera del fornaio
def p_brick_hearth(R, h=2.9, w=1.35, col=('#A9573C', '#B5633F', '#9A4E36', '#BC6E4A')):
    """Canna di mattoni con camino acceso e mensola; schiena su y = 0."""
    mb = MB(); d = .62
    def face(x0, y0, x1, y1): t = Vector((x1-x0, y1-y0, 0)); L = t.length; t = t/L; return (lambda u, v: Vector((x0, y0, 0))+t*u+Vector((0, 0, v))), L
    for k, (p, q) in enumerate((((-w/2, -d), (w/2, -d)), ((w/2, -d), (w/2, 0)), ((-w/2, 0), (-w/2, -d)))):
        P, L = face(*p, *q); brick_skin(mb, R, P, (0, L), (0, h), .24, .10, col, .02, skip=(lambda u, v: abs(u-w/2) < .36 and .10 < v < .72) if k == 0 else None)
    with tint(mb, '#5E4438'): [quad(mb, pts, PLASTER, .6) for pts in ([(-w/2, -d+.01, 0), (-.36, -d+.01, 0), (-.36, -d+.01, h), (-w/2, -d+.01, h)], [(.36, -d+.01, 0), (w/2, -d+.01, 0), (w/2, -d+.01, h), (.36, -d+.01, h)], [(-.36, -d+.01, .72), (.36, -d+.01, .72), (.36, -d+.01, h), (-.36, -d+.01, h)])]
    quad(mb, [(-.40, -.10, 0), (.40, -.10, 0), (.40, -.10, .8), (-.40, -.10, .8)], DARK, 1.2); [quad(mb, p if sx < 0 else p[::-1], DARK, 1.) for sx in (-1, 1) for p in ([(sx*.36, -d, 0), (sx*.36, -.1, 0), (sx*.36, -.1, .74), (sx*.36, -d, .74)],)]
    for i in range(8): a = 180*(i+.5)/8; box(mb, R, (.38*math.cos(math.radians(a)), -d-.02, .56+.20*math.sin(math.radians(a))), (.11, .10, .15), '#C27A54', 2, Matrix.Rotation(math.radians(90-a), 4, 'Y'), .012)
    with put(mb, 0, -.30, .10): [log(mb, R, (-.24, .06*q, .03+.05*(q % 2)), (.24, -.05*q, .06+.05*(q % 2)), .045, wob=.15, seg=1) for q in (-1, 0, 1)]; embers(mb, R, .5, .3, 26, .06, .8); flame(mb, R, .46, .46, 5)
    for i in range(5): wedge(mb, R, rect_poly(-w/2-.05+(w+.1)*i/5, -w/2-.05+(w+.1)*(i+1)/5, -d-.38, -d), 0, .08, ('#C9B592', '#BBA684'), course=.1)
    box(mb, R, (0, -d-.09, 1.02), (w+.28, .28, .11), HONEY, bev=.025); lantern_on(mb, R, w*.36, -d-.08, 1.08); plant(mb, R, -w*.38, -d-.08, 1.07, .55)
    with put(mb, .02, -d-.23, 1.085): towel(mb, .30, .26, CREAM, over=.18)
    return mb
def p_rocking_chair(R, cushion='#A8432F'):
    mb = MB(); c = '#7A4E30'; w = .56
    for sx in (-1, 1):
        x = sx*w/2; tube(mb, [(x, -.52, .16), (x, -.25, .04), (x, .10, .025), (x, .42, .10), (x, .60, .22)], .026, col=c)
        for y, z1 in ((-.24, .66), (.20, .46)): turn(mb, [(.022, .05, .7), (.030, z1*.5, 1), (.020, z1*.6, .8), (.026, z1, 1)], c, (x, y, 0), n=9)
        tube(mb, [(x, -.34, .66), (x, -.10, .69), (x, .26, .66)], .030, col='#8E5C38'); tube(mb, [(x*.96, .20, .44), (x*.98, .29, .80), (x, .42, 1.18)], .024, col=c)
    for i in range(5): box(mb, R, (0, -.22+.11*i, .43), (w, .10, .035), '#8E5C38')
    for z in (.62, .78, .94, 1.10): box(mb, R, (0, .22+(z-.44)*.27, z), (w-.05, .025, .085), '#8E5C38', 0, Matrix.Rotation(-.26, 4, 'X'))
    soft(mb, (0, -.02, .445), (w*.92, .48, .09), cushion, 4); soft(mb, (.03, .15, .55), (.38, .16, .34), CREAM, 3); 
    with put(mb, -.06, .43, 1.19, 180): towel(mb, .36, .62, cushion, over=.16)
    return mb
def p_proof_shelf(R):
    """Mensola con cestini di lievitazione e telo."""
    mb = MB(); w = 1.45; box(mb, R, (0, -.16, 0), (w, .32, .05), HONEY); [box(mb, R, (sx*.55, -.12, -.12), (.05, .22, .05), HONEY, 1, Matrix.Rotation(-.7, 4, 'X')) for sx in (-1, 1)]
    for i in range(3): x = -.48+.48*i; turn(mb, [(0, 0, .5), (.13, 0, .7), (.20, .10, 1), (.205, .125, 1.05), (.18, .12, .8), (.12, .05, .6), (0, .05, .6)], '#C99A58', (x, -.17, .025), WICK, 22, sm=1, rep=3); soft(mb, (x, -.17, .06), (.30, .30, .12), '#F0E3C6', 2.2)
    with put(mb, -.48, -.36, .15): towel(mb, .26, .32, CREAM, over=.12)
    return mb
# ---------- cantina delle radici
def p_still(R):
    """Alambicco di rame su fornello di mattoni, collo di cigno e serpentina."""
    mb = MB(); s = .78; h = .50; cu = '#B0602E'; bk = ('#A9573C', '#B5633F', '#97503A')
    for x, y, rz, L in face_sides(-s/2, s/2, -s/2, s/2):
        with put(mb, x, y, 0, rz): brick_skin(mb, R, lambda u, v: Vector((u, 0, v)), (0, L), (0, h), .19, .10, bk, .02, skip=(lambda u, v: abs(u-s/2) < .17 and v < .34) if rz == 0 else None)
    quad(mb, [(-.2, -s/2+.02, 0), (.2, -s/2+.02, 0), (.2, -s/2+.02, .36), (-.2, -s/2+.02, .36)], DARK, 1.); box(mb, R, (0, 0, h), (s+.03, s+.03, .05), '#8E5A44')
    with put(mb, 0, -s/2-.02, .03): embers(mb, R, .28, .06, 14, .055, .9); flame(mb, R, .22, .24, 3)
    turn(mb, [(.14, h+.02, .6), (.36, h+.10, .8), (.44, h+.32, 1), (.38, h+.56, 1), (.22, h+.70, .95), (.17, h+.74, .85)], cu, reg=PLASTER, n=32, sm=3)
    for z, r in ((h+.32, .447), (h+.735, .19)): turn(mb, [(r, z-.022, .8), (r+.014, z, 1.1), (r, z+.022, .8)], '#8E4A24', reg=PLASTER, n=32)
    for i in range(18): a = 2*math.pi*i/18; soft(mb, (.45*math.cos(a), .45*math.sin(a), h+.31), (.028, .028, .028), BRASS, 2, 0, 6, 4)
    turn(mb, [(.17, h+.74, .8), (.24, h+.86, 1), (.20, h+1.0, 1), (.09, h+1.10, 1), (.075, h+1.16, 1)], cu, reg=PLASTER, n=26, sm=3)
    tube(mb, [(0, 0, h+1.12), (.0, 0, h+1.34), (-.20, 0, h+1.52), (-.46, 0, h+1.44), (-.66, 0, h+1.16)], .075, .042, cu, n=14, reg=PLASTER, k=8)
    n = 5.5; pts = [(-.80+.17*math.cos(2*math.pi*t), .17*math.sin(2*math.pi*t), h+1.10-1.0*t/n) for t in (i/8 for i in range(int(n*8)+1))]; tube(mb, [(-.66, 0, h+1.17)]+pts+[(-.72, -.24, h+.02)], .026, col=cu, n=8, reg=PLASTER, k=2)
    for sy in (-1, 1): rod(mb, (-.80, sy*.17, 0), (-.80, sy*.17, h+1.12), .018)
    jar(mb, -.72, -.26, 0, '#9A5A30', .40, .14, .5); tube(mb, [(.40, 0, h+.22), (.52, 0, h+.20), (.56, 0, h+.10)], .024, col=BRASS, reg=PLASTER); bottle(mb, .58, -.22, 0, '#8FB0A0', .26, .08); jar(mb, .62, .10, 0, '#8E4E2C', .34, .12, .45); return mb
def root(mb, R, pts, r0, r1, col='#7E5E40', moss=.0):
    """Radice viva, contorta, con ciuffi di muschio sul dorso."""
    tube(mb, pts, r0, r1, col, 10, W_PAINT[2], 6, .20)
    for _ in range(int(moss)): t = R.random()*(len(pts)-1); i = int(t); p = Vector(pts[i]).lerp(Vector(pts[i+1]), t-i); rr = lerp(r0, r1, t/(len(pts)-1)); soft(mb, tuple(p+Vector((R.uniform(-.5, .5)*rr, R.uniform(-.5, .5)*rr, rr*.62))), (R.uniform(.10, .24), R.uniform(.09, .18), .06), R.choice(('#7E9A40', '#93A94C', '#6A8638')), 2.3, .3, 9, 5)
def p_spring(R):
    """Vasca di pietra con sorgente che esce da una radice cava; schiena su y = 0."""
    mb = MB(); r = .62; cy = -.72
    for k in range(3):
        for i in range(14):
            a = 2*math.pi*(i+.5*(k % 2))/14
            with put(mb, r*math.cos(a), cy+r*math.sin(a), .17*k, math.degrees(a)+90), tint(mb, R.choice(('#7E847E', '#8E9288', '#6E766E'))): stone(mb, R, -.145, 0, .29, .175, .13)
    for i in range(12): a0, a1 = 2*math.pi*i/12, 2*math.pi*(i+1)/12; tile(mb, R, [((r-.14)*math.cos(a1), cy+(r-.14)*math.sin(a1)), ((r-.14)*math.cos(a0), cy+(r-.14)*math.sin(a0)), ((r+.13)*math.cos(a0), cy+(r+.13)*math.sin(a0)), ((r+.13)*math.cos(a1), cy+(r+.13)*math.sin(a1))], '#A0A498', S_PAINT, .60, bev=.02, h=.09)
    turn(mb, [(r-.10, .50, .9), (r*.5, .505, 1), (0, .51, 1.1)], '#3E8E8A', (0, cy, 0), PLASTER, 28); [turn(mb, [(q+.02, .512, 1), (q, .518, 1.2), (q-.02, .512, 1)], '#8FD0C4', (0, cy, 0), PLASTER, 22, wob=.05) for q in (.12, .24, .37)]
    root(mb, R, [(-.25, .05, 2.1), (-.10, -.10, 1.85), (0, -.26, 1.62), (.0, -.46, 1.50)], .15, .13, '#7E5E40', 6)
    with put(mb, 0, -.475, 1.495, 0, 62): turn(mb, [(.135, -.02, .8), (.145, .015, 1), (.10, .02, .5), (0, -.02, .2)], '#5E4430', reg=PLASTER, n=14)
    o = getattr(mb, 'cls', None); mb.cls = (0., .08)                                                 # filo d'acqua: esce largo dalla radice, si stringe, si divide in tre e rompe nella vasca
    for j, (dx, w_) in enumerate(((0, .026), (.016, .013), (-.018, .011))):
        f = lambda u, v, dx=dx, w_=w_, j=j: Vector((dx*(.4+v)+w_*(1.35-.65*v+.22*math.sin(v*17+j*2))*math.cos(6.283*u), -.53-.20*v**.55+w_*(.9-.4*v)*math.sin(6.283*u), lerp(1.47, .51, v)))
        with tint(mb, ('#7FB9B8', '#A6D6D2', '#8CC4C2')[j]): sheet(mb, f, 9, 22, PLASTER, lambda u, v: .72+.34*abs(math.sin(u*9+v*23)), flip=True)
    turn(mb, [(.15, .513, .9), (.10, .535, 1.15), (.055, .522, 1.), (.03, .53, 1.2)], '#A6D6D2', (0, cy, 0), PLASTER, 20, wob=.16)
    for _ in range(12): a, q = R.uniform(0, 6.28), R.uniform(.05, .13); e = R.uniform(.010, .020); soft(mb, (q*math.cos(a), cy+q*math.sin(a), R.uniform(.52, .60)), (e, e, e*1.3), '#C4E6E0', 2, 0, 6, 4)
    mb.cls = o
    for i in range(16): a = R.uniform(0, 6.28); soft(mb, ((r+.16)*math.cos(a), cy+(r+.16)*math.sin(a), 0), (R.uniform(.16, .34), R.uniform(.14, .26), .10), R.choice(('#7E9A40', '#93A94C', '#6A8638')), 2.4, .3, 10, 6)
    return mb
def mushroom(mb, R, x, y, z, s, lean=(0, 0)):
    """Fungo a lume freddo: gambo chiaro e cappello che splende."""
    h = s*R.uniform(1.0, 1.4); X, Y = x+lean[0]*h, y+lean[1]*h; tube(mb, [(x, y, z), (x+lean[0]*h*.3, y+lean[1]*h*.3, z+h*.5), (X, Y, z+h)], s*.20, s*.14, '#CFE8DC', 9, PLASTER)
    turn(mb, [(s*.18, h*.86, .4), (s*.60, h*.90, .55)], '#7FC4B4', (X, Y, z), PLASTER, 18)
    with glow(mb, '#4FAFAE'): lathe(mb, [(s*.60, h*.90, 1.02), (s*.64, h*.95, .86), (s*.60, h*1.05, .50), (s*.50, h*1.18, .46), (s*.36, h*1.30, .56), (s*.14, h*1.38, .74), (0, h*1.40, .80)], PLASTER, (X, Y, z), n=18)
    for _ in range(5): a, q = R.uniform(0, 6.28), R.uniform(.15, .45); soft(mb, (X+s*q*math.cos(a), Y+s*q*math.sin(a), z+h*(1.36-.55*q*q*1.9)), (s*.12, s*.12, s*.05), '#D6F2E6', 2, 0, 7, 4)
def p_mushroom_logs(R):
    """Tre tronchi scalati con funghi luminosi."""
    mb = MB()
    for k, (y, z, L) in enumerate(((-.55, .16, 1.35), (-.34, .46, 1.25), (-.14, .76, 1.15))):
        with tint(mb, '#7E5E42'): log(mb, R, (-L/2, y, z), (L/2, y+R.uniform(-.03, .03), z+R.uniform(-.03, .03)), .16, .15, wob=.12)
        for i in range((5, 5, 6)[k]): x = -L*.42+L*.84*(i+R.uniform(.2, .8))/(5+(k == 2)); mushroom(mb, R, x, y-.04+R.uniform(-.05, .05), z+.12, R.uniform(.12, .20)*(1.35 if k == 2 and i in (2, 3) else 1), (R.uniform(-.15, .15), R.uniform(-.3, 0)))
        for _ in range(5): soft(mb, (R.uniform(-L/2, L/2), y+R.uniform(-.06, .06), z+.12), (R.uniform(.12, .25), .14, .06), R.choice(('#7E9A40', '#6A8638')), 2.3, .3, 9, 5)
    for sx in (-1, 1): box(mb, R, (sx*.5, -.02, .48), (.09, .08, .96), HONEY, 2)
    return mb
def p_seed_shelf(R, w=1.6):
    """Scaffale alto e storto con vasetti di semi, bulbi e radici appese."""
    mb = MB(); c = '#6E4A32'; h = 2.05
    for sx in (-1, 1): box(mb, R, (sx*w/2, -.17, h/2), (.07, .34, h), c, 2, Matrix.Rotation(sx*.02, 4, 'Y'))
    for k in range(5):
        z = .12+.44*k; box(mb, R, (0, -.17, z), (w-.02, .34, .045), c, 0, Matrix.Rotation(R.uniform(-.015, .015), 4, 'Y'))
        if k == 4: continue
        if k == 0: [merge(mb, p_basket(R, .20, .20, f), x, -.17, z+.02) for x, f in ((-.48, '#C9B08A'), (0, '#A87A5A'), (.48, '#D9C2CC'))]
        else:
            for i in range(7):
                x = -w/2+.14+(w-.28)*i/6; q = R.choice(('#7E9A5A', '#C98A3A', '#8E5A3A', '#D9C27A', '#6A8E8A', '#A85A4A'))
                if (i+k) % 3: bottle(mb, x, -.17, z+.02, q, R.uniform(.20, .30), .058)
                else: turn(mb, [(.06, 0, .7), (.066, .02, 1), (.066, .15, 1), (.05, .18, .9)], q, (x, -.17, z+.02), PLASTER, 12, sm=1); turn(mb, [(.05, .175, .8), (.055, .21, 1), (0, .215, 1)], '#C9A06A', (x, -.17, z+.02), PLASTER, 10)
    for x in (-.55, -.2, .25, .6): bunch(mb, R, x, -.38, h-.02, R.choice(('#8A9A4A', '#B79A6A', '#7E9A5A')), .38, .10)
    return mb
def p_stone_table(R):
    """Tavolo tondo di pietra con mortaio, tagliere e radici."""
    mb = MB(); turn(mb, [(.30, 0, .6), (.32, .06, .8), (.24, .18, .9), (.22, .50, 1), (.34, .64, .7)], '#8E8C80', reg=S_PAINT[1], n=22, sm=2, wob=.05, rep=2); tile(mb, R, [((.70+.012*math.sin(5*t))*math.cos(t), (.70+.012*math.sin(3*t))*math.sin(t)) for t in (6.2832*i/30 for i in range(30))], '#A8A698', S_PAINT[0], .785, bev=.03, h=.14)
    z = .79; turn(mb, [(.07, 0, .7), (.11, .03, .9), (.13, .13, 1), (.115, .13, .8), (.07, .05, .5), (0, .04, .4)], '#6E7678', (-.28, .06, z), S_PAINT[0], 18, sm=1); tube(mb, [(-.29, .05, z+.05), (-.22, .10, z+.24)], .022, .030, '#C9C2B0', reg=PLASTER)
    box(mb, R, (.18, .16, z+.012), (.46, .28, .03), PINE, rot=Matrix.Rotation(.25, 4, 'Z')); [tube(mb, [(.05+.09*i, .10+.03*i, z+.04), (.10+.09*i, .17, z+.055), (.13+.09*i, .26, z+.035)], .022, .008, R.choice(('#D9C2A0', '#C99A70', '#B87A50')), reg=PLASTER) for i in range(4)]
    with put(mb, .0, -.26, z+.012, 70): box(mb, R, (0, 0, 0), (.04, .24, .008), '#B9C4CA', 1, bev=.003); rod(mb, (0, .11, 0), (0, .24, .004), .014, OAK)
    bowl(mb, .36, -.22, z, .09, '#B9673F', '#7E9A5A'); bowl(mb, .14, -.40, z, .08, '#6E8A8A', '#D9C27A'); bottle(mb, .48, .04, z, '#7E9A6A', .22, .05); return mb
# ---------- cava d'argilla
def p_clay_rack(R):
    """Scaffale robusto con pani d'argilla e teli umidi."""
    mb = MB(); w, d = 1.45, .60
    for sx in (-1, 1):
        for sy in (-1, 1): box(mb, R, (sx*w/2, sy*d/2, .62), (.10, .10, 1.24), '#7E5638', 2, bev=.018)
    for z in (.22, .78):
        for sy in (-1, 1): box(mb, R, (0, sy*d/2, z), (w, .07, .09), '#7E5638')
        for i in range(4): box(mb, R, (0, -d/2+d*(i+.5)/4, z+.06), (w, d/4-.01, .03), '#94663F')
        for r_ in range(2):
            for i in range(4-r_): soft(mb, (-w*.36+.34*i+.17*r_, R.uniform(-.03, .03), z+.075+.17*r_), (.32, .46, .175), R.choice(('#B9684A', '#C27656', '#A95C42')), 7, .03, 14, 8)
        for x, c in ((-.38, '#D9CBB0'), (.16, '#C9BCA4')):
            with put(mb, x, -.27, z+.43): towel(mb, .40, .36, c, over=.46, folds=2, seed=x*7)
    return mb
def p_buried_jar(R, h=1.05, r=.46, col='#8A6A50'):
    """Giara interrata con coperchio di legno e colature di smalto."""
    mb = MB(); turn(mb, [(r*.80, 0, .6), (r*.98, h*.28, .9), (r, h*.45, 1), (r*.86, h*.70, 1), (r*.60, h*.86, .9), (r*.64, h*.94, 1.05), (r*.58, h*.95, .8)], col, reg=PLASTER, n=34, sm=3, wob=.03)
    prof = lambda z: next(lerp(a[0], b[0], (z-a[1])/(b[1]-a[1])) for a, b in zip(((r*.98, h*.28), (r, h*.45), (r*.86, h*.70), (r*.60, h*.86), (r*.64, h*.94)), ((r, h*.45), (r*.86, h*.70), (r*.60, h*.86), (r*.64, h*.94), (r*.7, h))) if a[1] <= z <= b[1]); K = 48; sd = R.uniform(0, 9); m = 8
    end = lambda a: h*(.60+.13*math.sin(a*5+sd)+.09*math.sin(a*9+sd*2)); f = lambda u, v: (lambda a: (lambda z: Vector(((prof(z)*1.03+.012)*math.cos(a), (prof(z)*1.03+.012)*math.sin(a), z)))(lerp(max(h*.30, end(a)), h*.93, v)))(2*math.pi*u)
    with tint(mb, TEAL): sheet(mb, f, K, m, PLASTER, lambda u, v: lerp(1.15, .95, v), lambda u, v: (.2+.6*abs(2*u-1), .2+.5*v))
    turn(mb, [(r*.66, h*.945, .7), (r*.68, h*.97, 1), (r*.68, h*1.0, 1), (0, h*1.005, 1)], '#94663F', reg=ENDS[0], n=24); box(mb, R, (0, 0, h*1.02), (r*1.1, .08, .04), HONEY); 
    with tint(mb, '#A9583A'): [boulder(mb, R, (r*1.02*math.cos(a), r*1.02*math.sin(a), 0), (R.uniform(.10, .2), R.uniform(.1, .16), .09), .25) for a in (2*math.pi*i/11 for i in range(11))]
    return mb
def p_slip_basin(R, w=1.55, d=1.25, h=.58):
    """Vasca di assi con barbottina e pala."""
    mb = MB()
    for sx in (-1, 1):
        for sy in (-1, 1): box(mb, R, (sx*w/2, sy*d/2, h*.56), (.17, .17, h*1.12), '#7E5638', 2, bev=.025)
        for k in range(3): box(mb, R, (sx*w/2, 0, h*(k+.5)/3), (.07, d, h/3-.008), '#94663F', 1, bev=.014); box(mb, R, (0, sx*d/2, h*(k+.5)/3), (w, .07, h/3-.008), '#94663F', 0, bev=.014)
    f = lambda u, v: (lambda x, y: Vector((x, y, h-.12+.014*math.sin(12*math.hypot(x, y)+3*math.atan2(y, x)))))((u-.5)*(w-.06), (v-.5)*(d-.06))
    with tint(mb, '#A99AA2'): sheet(mb, f, 26, 22, PLASTER, lambda u, v: .92+.22*math.sin(12*math.hypot((u-.5)*w, (v-.5)*d)+3*math.atan2((v-.5)*d, (u-.5)*w)))
    tube(mb, [(.10, .05, h-.14), (.38, .30, h+.32), (.62, .50, h+.78)], .024, col=OAK); box(mb, R, (.04, 0, h-.16), (.20, .30, .04), OAK, 1, Matrix.Rotation(-.6, 4, 'Y'))
    with put(mb, -.42, -d/2-.05, h+.01): towel(mb, .36, .30, '#D9CBB0', over=.14)
    return mb
def p_hoist(R, w=1.9, d=1.7, h=2.62):
    """Castello di travi sotto la botola: carrucola, funi e secchio; luce del giorno dal riquadro."""
    mb = MB(); c = '#8A5F3C'
    for sx in (-1, 1):
        for sy in (-1, 1): box(mb, R, (sx*w/2, sy*d/2, h/2), (.20, .20, h), c, 2, bev=.03); box(mb, R, (sx*w/2, sy*(d/2-.24), h-.36), (.10, .62, .10), c, 1, Matrix.Rotation(-sy*.8, 4, 'X'))
        box(mb, R, (sx*w/2, 0, h-.02), (.24, d+.5, .22), c, 1, bev=.03); box(mb, R, (0, sx*d/2, h+.10), (w+.5, .22, .20), c, bev=.03)
    q = .52
    for sx in (-1, 1): box(mb, R, (sx*q, 0, h+.12), (.12, d, .14), c, 1); box(mb, R, (0, sx*q, h+.12), (2*q, .12, .14), c)
    for i in range(3):
        for sx in (-1, 1): box(mb, R, (sx*(q+.08+(w/2-q)*(i+.5)/3), 0, h+.21), ((w/2-q)/3, d+.1, .04), '#A27448', 1)
    with glow(mb, '#CFE6F2'): quad(mb, [(-q, q, h+.28), (q, q, h+.28), (q, -q, h+.28), (-q, -q, h+.28)], PLASTER, 1.)
    box(mb, R, (0, 0, h+.02), (2*q+.1, .10, .12), HONEY); rod(mb, (0, 0, h), (0, 0, h-.16), .014)
    with put(mb, 0, .03, h-.30, 0, 90): turn(mb, [(0, 0, .6), (.13, 0, .7), (.14, .01, 1), (.115, .03, .8), (.14, .05, 1), (.13, .06, .8), (0, .06, .8)], '#5A5654', reg=PLASTER, n=20)
    for x in (-.115, .115): tube(mb, [(x, 0, h-.30), (x*.6, 0, h-.9), (0, 0, h-1.32)], .012, col='#C9A46A', reg=PLASTER, n=6)
    rod(mb, (0, 0, h-1.32), (0, 0, h-1.42), .014); merge(mb, p_bucket(R, .20, .32, '#B9684A'), 0, 0, h-1.95); return mb
def p_spades(R):
    """Vanghe e piccone appoggiati al muro."""
    mb = MB()
    for x, k in ((-.32, 0), (0, 1), (.32, 0)):
        rod(mb, (x, -.34, .10), (x+.05, -.03, 1.40), .020, OAK, reg=W_PAINT[1])
        if k: tube(mb, [(x-.24, -.06, 1.24), (x+.04, -.05, 1.36), (x+.32, -.06, 1.22)], .026, .012, '#6A6F74', reg=PLASTER)
        else: box(mb, R, (x-.005, -.36, .17), (.20, .025, .30), '#7A8288', 2, Matrix.Rotation(-.22, 4, 'X'), .010); rod(mb, (x-.03, -.03, 1.42), (x+.13, -.03, 1.42), .020, OAK)
    return mb
# ---------- cantina della locanda
def p_great_casks(R, n=4, step=1.18):
    """Fila di botti grandi coricate su travi, con rubinetti e ciotole di rame."""
    mb = MB(); r, L = .50, 1.05; W = n*step
    for y in (-.32, -.92): box(mb, R, (0, y, .14), (W+.1, .20, .28), '#5E4030', bev=.03)
    for i in range(n):
        x = -W/2+step*(i+.5)
        for y in (-.32, -.92): [box(mb, R, (x+sx*.36, y, .34), (.20, .16, .16), '#5E4030', 0, Matrix.Rotation(-sx*.65, 4, 'Y'), .02) for sx in (-1, 1)]
        with put(mb, x, -.62, .27+r, 0, 90):
            turn(mb, [(r*.83, -L/2, 1), (r*.88, -L/2, .9), (r*.97, -L*.25, 1), (r, 0, 1), (r*.97, L*.25, 1), (r*.88, L/2, .9), (0, L/2, .8)], '#8E5C38', reg=W_PAINT[1], n=32, rep=6)
            for q in (-.44, -.28, .28, .44): rr = r*(1-.12*(2*q)**2)+.010; turn(mb, [(rr, L*q-.035, .8), (rr+.006, L*q+.035, 1)], IRONC, reg=PLASTER, n=32)
        with put(mb, x, -.62-L/2+.05, .27+r):                                                         # fondo a doghe con traversa e rubinetto
            for j in range(6): a = -r*.82+r*1.64*(j+.5)/6; hh = math.sqrt(max(.01, (r*.83)**2-(abs(a)-.04)**2)); box(mb, R, (a, 0, 0), (r*1.64/6-.004, .03, 2*hh), R.choice(('#9A663C', '#A26E44', '#8E5C36')), 2, bev=.006)
            box(mb, R, (0, -.03, .10), (r*1.55, .035, .11), '#7A4E30'); rod(mb, (0, 0, -.22), (0, -.22, -.22), .034, BRASS, n=10); rod(mb, (0, -.18, -.22), (0, -.18, -.33), .022, BRASS); rod(mb, (-.07, -.14, -.13), (.07, -.14, -.13), .016, BRASS); rod(mb, (0, -.14, -.22), (0, -.14, -.12), .013, BRASS)
        turn(mb, [(0, 0, .6), (.08, 0, .7), (.17, .07, 1), (.16, .07, .9), (.08, .02, .5), (0, .02, .5)], '#B0602E', (x, -1.34, .0), PLASTER, 20, sm=1)
    return mb
def p_bottle_lattice(R, w=1.7, h=1.9):
    """Cantinetta a rombi piena di bottiglie."""
    mb = MB(); d = .34; quad(mb, [(-w/2, -.01, .1), (w/2, -.01, .1), (w/2, -.01, h), (-w/2, -.01, h)], DARK, .9); s = .34
    for sx in (-1, 1): box(mb, R, (sx*w/2, -d/2, h/2), (.11, d+.04, h), '#7E5638', 2, bev=.02)
    for z in (.07, h): box(mb, R, (0, -d/2, z), (w+.18, d+.06, .13), '#7E5638', bev=.02)
    def clipz(x0, sg):
        t0, t1 = 0., 9.
        for lo, hi, o, v in ((-w/2+.05, w/2-.05, x0, sg*.7071), (.13, h-.06, .13, .7071)): a, b = sorted(((lo-o)/v, (hi-o)/v)); t0, t1 = max(t0, a), min(t1, b)
        return t0, t1
    for k in range(-9, 10):
        for sg in (-1, 1):
            t0, t1 = clipz(k*s*1.4142/2, sg)
            if t1-t0 < .12: continue
            x0 = k*s*1.4142/2; m = (t0+t1)/2; box(mb, R, (x0+sg*.7071*m, -d+.02, .13+.7071*m), (t1-t0, .045, .035), '#94663F', 0, Matrix.Rotation(-sg*math.pi/4, 4, 'Y'), .006)
    st = s*1.4142/2
    for i in range(-5, 6):
        for j in range(1, 14):
            if (i+j) % 2: continue
            x, z = i*st, .13+j*st/1.
            if abs(x) > w/2-.16 or z > h-.18: continue
            for dx, dz in ((0, -.055), (-.055, .02), (.055, .02)):
                if R.random() < .80:
                    with put(mb, x+dx, -.05, z+dz, 0, 90): turn(mb, [(.048, 0, .5), (.050, .14, .8), (.024, .22, .9), (.022, .28, 1), (.027, .285, 1.1), (0, .286, .9)], R.choice(('#3E5E3A', '#4E6E40', '#7E4A20', '#5E2F36', '#6A7A3E')), reg=PLASTER, n=10)
    return mb
def p_walled_arch(R, w=1.25, h=2.0, cols=('#7E8894', '#8A929C', '#727C88')):
    """Vecchio arco murato con una pietra smossa e un filo di luce fredda: gancio per un passaggio segreto."""
    mb = MB(); r = w/2; k = 13
    for i in range(k):
        a = 180*(i+.5)/k
        with put(mb, (r+.12)*math.cos(math.radians(a)), -.02, h-r+(r+.12)*math.sin(math.radians(a)), 0, 0, 90-a), tint(mb, R.choice(cols)): stone(mb, R, -.16, -.13, .32, .27, .14)
    for sx in (-1, 1):
        for j in range(5):
            with tint(mb, R.choice(cols)): stone(mb, R, sx*(r+.12)-.14, (h-r)*j/5, .28, (h-r)/5, .14, -.02)
    z = 0
    while z < h-.06:
        hh = R.uniform(.17, .25); hw = r if z+hh/2 < h-r else math.sqrt(max(.0, r*r-(z+hh/2-(h-r))**2)); x = -hw
        while x < hw-.05:
            ww = min(R.uniform(.20, .34), hw-x)
            if not (abs(x+ww/2-.18) < .17 and .42 < z+hh/2 < .72):
                with tint(mb, R.choice(('#8E8C86', '#9A968C', '#7E807E'))): stone(mb, R, x, z, ww, hh, .06)
            x += ww
        z += hh
    n = 18; sh = [R.uniform(.82, 1.12) for _ in range(n)]                                           # lume freddo che filtra dal varco: chiaro solo nella fessura in basso, buio verso i sassi
    with glow(mb, '#8FD0EC'): mb.add([(.19, -.006, .57)]+[(.19+k*.23*sh[i]*math.cos(6.283*i/n), -.006, .57+k*.19*sh[i]*math.sin(6.283*i/n)) for k in (.42, 1.) for i in range(n)], [(0, 1+i, 1+(i+1) % n) for i in range(n)]+[(1+i, n+1+i, n+1+(i+1) % n, 1+(i+1) % n) for i in range(n)], [uv(PLASTER, .4, .4)]*(2*n+1), [.42]+[.30*sh[i] for i in range(n)]+[.03]*n)
    for a_ in range(9): t_ = 6.283*a_/9+.3; stone(mb, R, .19+.21*math.cos(t_)-.07, .57+.17*math.sin(t_)-.05, R.uniform(.10, .17), R.uniform(.08, .12), .07)
    with put(mb, .24, -.42, .0, 24, 14), tint(mb, '#9A968C'): stone(mb, R, -.17, 0, .34, .27, .20)
    with tint(mb, '#8E8C86'): [boulder(mb, R, (.2+R.gauss(0, .22), -.36+R.gauss(0, .12), 0), (.09, .08, .06), .25) for _ in range(9)]
    return mb
def p_meat_rail(R):
    """Barra di ferro con prosciutti, salsicce ed erbe."""
    mb = MB(); w = 1.8; rod(mb, (-w/2, -.20, 0), (w/2, -.20, 0), .018); [tube(mb, [(sx*w/2, 0, .10), (sx*w/2, -.14, .09), (sx*w/2, -.20, 0)], .016, col=IRONC, reg=PLASTER) for sx in (-1, 1)]
    for i, k in enumerate('hbsshs'):
        x = -w/2+w*(i+.5)/6; rod(mb, (x, -.20, .02), (x, -.20, -.10), .007)
        if k == 'h': turn(mb, [(0, -.62, .7), (.09, -.60, .8), (.135, -.46, 1), (.115, -.30, 1), (.05, -.16, .9), (.028, -.09, 1), (0, -.08, 1)], '#A8553E', (x, -.20, 0), PLASTER, 18, sm=2, wob=.12); turn(mb, [(.032, -.15, .8), (.040, -.12, 1), (.030, -.09, .8)], '#E6D6B4', (x, -.20, 0), PLASTER, 10)
        elif k == 'b': bunch(mb, R, x, -.20, -.02, '#7E9A5A', .48, .12)
        else: [tube(mb, [(x+dx, -.20, -.09-.17*j), (x+dx+.035*(-1)**j, -.205, -.17-.17*j), (x+dx, -.20, -.25-.17*j)], .030, .028, '#A8432F' if j % 2 else '#8E3A2A', 9, PLASTER) for dx in (-.05, .05) for j in range(3)]
    return mb
def p_butcher_table(R):
    mb = p_table(R, 1.35, .78, .82, '#8A5A36', 'square', False, .13); z = .82
    box(mb, R, (-.32, -.12, z+.015), (.44, .32, .035), PINE); soft(mb, (-.34, -.12, z+.03), (.36, .22, .17), '#C0604A', 2.6, .05, 18, 10)
    with put(mb, -.155, -.12, z+.115, 0, 0, 90): turn(mb, [(.075, 0, 1), (.03, .004, 1.1), (0, .005, 1)], '#EBC9B4', reg=PLASTER, n=16)
    with put(mb, .02, -.24, z+.01, 40): box(mb, R, (0, 0, 0), (.05, .26, .008), '#B9C4CA', 1, bev=.003); rod(mb, (0, .12, 0), (0, .25, 0), .015, OAK)
    turn(mb, [(.15, 0, .7), (.16, .02, 1), (.16, .20, 1), (.15, .22, .9), (0, .20, .8)], '#94663F', (.42, .14, z), W_PAINT[1], 18, rep=4); [turn(mb, [(.163, q, .8), (.167, q+.03, 1)], IRONC, (.42, .14, z), PLASTER, 18) for q in (.04, .15)]     # torchio del formaggio
    [rod(mb, (.42+sx*.21, .14, z), (.42+sx*.21, .14, z+.52), .018, HONEY) for sx in (-1, 1)]; box(mb, R, (.42, .14, z+.50), (.54, .09, .08), HONEY); rod(mb, (.42, .14, z+.24), (.42, .14, z+.64), .020, '#8A8E92'); rod(mb, (.27, .14, z+.62), (.57, .14, z+.62), .013); turn(mb, [(.13, .21, .8), (.13, .25, 1), (0, .255, 1)], '#7E5638', (.42, .14, z), ENDS[0], 16)
    cheese(mb, .40, -.22, z, .20); return mb
def p_ramp(R, L=1.5, w=.62, h=.62):
    """Scivolo per far rotolare le botti."""
    mb = MB(); a = math.atan2(h, L); r_ = Matrix.Rotation(-a, 4, 'Y')
    for i in range(3): box(mb, R, (0, -w/2+w*(i+.5)/3, h/2), (math.hypot(L, h), w/3-.008, .05), '#A27448', 0, r_)
    for sy in (-1, 1): box(mb, R, (0, sy*w/2, h/2+.03), (math.hypot(L, h)+.05, .08, .13), '#7E5638', 0, r_, .02); box(mb, R, (L/2-.08, sy*(w/2-.05), h*.46), (.10, .10, h*.9), '#7E5638', 2)
    [box(mb, R, (-L/2+L*(i+.7)/7, 0, h*(i+.7)/7+.03), (.04, w-.08, .03), HONEY, 1, r_) for i in range(7)]; return mb
# ---------- soffitta della locanda
def p_hammock(R, L=2.2, cloth='#B4522E', reg=None):
    mb = MB(); c = '#7E5638'
    for sx in (-1, 1): turn(mb, [(.085, 0, .7), (.075, .06, 1), (.07, 1.28, 1), (.10, 1.32, .9), (.09, 1.42, 1), (0, 1.48, 1)], c, (sx*L/2, 0, 0), W_PAINT[1], 14); box(mb, R, (sx*L/2, 0, .05), (.36, .36, .09), c)
    w = .82; f = lambda u, v: Vector(((u-.5)*(L-.55), (v-.5)*w*(.35+.65*math.sin(math.pi*u)), 1.02-.52*math.sin(math.pi*u)+.16*(2*v-1)**2*math.sin(math.pi*u)))
    with tint(mb, '#D9CBB0'): [sheet(mb, f, 20, 8, reg or WICK, lambda u, v: .8+.2*math.sin(u*60), lambda u, v: (tri_wave(u*3), v), flip=fl) for fl in (False, True)]
    for sx in (-1, 1):
        for i in range(7): v = (i+.5)/7; p = f(0 if sx < 0 else 1, v); rod(mb, tuple(p), (sx*(L/2-.08), 0, 1.20), .006, '#C9A46A', n=4)
    g = lambda u, v: f(lerp(.34, .80, u), lerp(0, 1.0, (v-.3)/.7))+Vector((0, 0, .05+.02*math.sin(u*14)+.02*math.sin(v*9))) if v > .3 else f(lerp(.34, .80, u), 0)+Vector((0, -.04-.03*math.sin(u*14)-.02*math.sin(v*20), .05-(.34+.05*math.sin(u*5))*(1-v/.3)))
    with tint(mb, cloth): [sheet(mb, g, 20, 24, PLASTER, lambda u, v: .84+.16*math.sin(u*14+v*3), lambda u, v: (.1+.5*u, .1+.8*v), flip=fl) for fl in (False, True)]
    return mb
def p_cask_table(R):
    """Tavolo ricavato da una botte, lanterna, tavoliere e dadi."""
    mb = p_barrel(R, .34, .70); turn(mb, [(.66, .70, .6), (.70, .72, .9), (.70, .765, 1), (.67, .785, 1.05)], '#8E5C38', reg=W_PAINT[1], n=32, rep=5)
    for i in range(7): y = -.67+1.34*(i+.5)/7; hw = math.sqrt(max(.01, .67**2-(abs(y)-.06)**2)); box(mb, R, (0, y, .765), (2*hw, 1.34/7-.005, .045), R.choice(('#9A663C', '#A26E44')), bev=.008)
    turn(mb, [(.702, .712, .8), (.706, .745, 1)], IRONC, reg=PLASTER, n=32); z = .79; lantern_on(mb, R, -.12, .24, z, 1.05)
    with put(mb, .08, -.14, z, 14):
        box(mb, R, (0, 0, .012), (.46, .34, .025), '#6E4430'); [box(mb, R, (-.18+.06*i, -.12+.06*j, .027), (.056, .056, .006), CREAM if (i+j) % 2 else '#9A5A3A', bev=.001) for i in range(7) for j in range(5)]
        [turn(mb, [(.020, 0, .7), (.024, .008, 1), (.010, .03, .9), (.014, .045, 1), (0, .055, 1)], R.choice(('#3A3230', '#E6D6B4', '#A8432F')), (-.18+.06*R.randrange(7), -.12+.06*R.randrange(5), .03), PLASTER, 10) for _ in range(9)]
    [box(mb, R, (.40+.07*i, .08+.06*(i % 2), z+.022), (.042, .042, .042), CREAM, 0, Matrix.Rotation(.5*i, 4, 'Z'), .008) for i in range(3)]; cup(mb, -.42, -.22, z, '#8E9698', 1.1); bowl(mb, .34, .34, z, .10, OAK, '#D9B45E'); return mb
def p_packs(R):
    """Tre zaini di cuoio con cinghie e coperta arrotolata."""
    mb = MB()
    for x, y, z, a, s, c in ((-.30, 0, 0, 12, 1., '#8E5A38'), (.26, .06, 0, -18, .92, '#7A4A30'), (-.02, -.10, .36, 5, .85, '#A06A42')):
        with put(mb, x, y, z, a, s=s):
            soft(mb, (0, 0, 0), (.50, .36, .42), c, 3.4, .06, 20, 12); soft(mb, (0, -.05, .26), (.52, .34, .18), '#6E4430', 3.6, .05, 18, 8); [box(mb, R, (sx*.13, -.19, .20), (.04, .03, .26), '#4E3426', 2) for sx in (-1, 1)]; [box(mb, R, (sx*.13, -.21, .16), (.06, .02, .05), BRASS) for sx in (-1, 1)]
            with put(mb, 0, .02, .46, 0, 0, 90): turn(mb, [(0, -.27, .6), (.07, -.27, .8), (.08, -.24, 1), (.08, .24, 1), (.07, .27, .8), (0, .27, .6)], R.choice(('#8C9A78', '#4E5E7E', '#C9962F')), reg=PLASTER, n=14, wob=.05)
    return mb
def p_fiddle(R):
    """Violino di paese appeso al chiodo."""
    mb = MB(); rod(mb, (0, 0, .02), (0, -.07, .03), .008); n = 28
    def out(q, y): return [(q*(.105+.028*math.cos(2*a)*-1-.030*math.exp(-((math.sin(a))/.22)**2)+(.018 if math.sin(a) < 0 else 0))*math.cos(a), y, -.52+q*.20*math.sin(a)) for a in (2*math.pi*i/n for i in range(n))]
    A, B = out(1, -.02), out(1, -.075)
    with tint(mb, '#7A3E20'): mb.add(A+B, [(i, (i+1) % n, n+(i+1) % n, n+i)[::-1] for i in range(n)], [uv(W_PAINT[1], .4, .4)]*(2*n), [.8]*(2*n))
    with tint(mb, '#A8602E'): mb.add(out(1.05, -.077)+[(0, -.085, -.52)], [((i+1) % n, i, n)[::-1] for i in range(n)], [uv(W_PAINT[1], .4+.3*x, .4+.8*z) for x, y, z in out(1.05, 0)]+[uv(W_PAINT[1], .4, 0)], [.85]*n+[1.])
    box(mb, R, (0, -.095, -.20), (.034, .025, .46), '#3A2A22', 2); tube(mb, [(0, -.07, .02), (0, -.09, .07), (0, -.13, .06), (0, -.12, .02)], .016, col='#7A3E20'); [rod(mb, (sx*.055, -.08, z), (-sx*.055, -.08, z), .006, '#3A2A22') for sx, z in ((1, .0), (-1, -.04))]; box(mb, R, (0, -.10, -.56), (.07, .012, .03), PINE)
    [rod(mb, (.008*i-.012, -.108, -.68), (.006*i-.009, -.112, .0), .0016, '#E6E0D0', n=3) for i in range(4)]; return mb
def p_stone_flue(R, h=3.2, w=.72, d=.50, col=('#7E8894', '#8E96A0', '#727C88')):
    """Canna di pietra che attraversa la stanza, con ripiano caldo."""
    mb = MB(); 
    for x, y, rz, L in ((-w/2, -d, 0, w), (w/2, -d, 90, d), (-w/2, 0, -90, d)):
        with put(mb, x, y, 0, rz):
            z = 0
            while z < h: hh = min(R.uniform(.18, .28), h-z) if h-z > .1 else h-z; k = 2 if rz == 0 else 1; e = [0]+sorted(L*(i/k+R.uniform(-.08, .08)) for i in range(1, k))+[L]; [(tint_stone(mb, R, a, z, b-a, hh, R.choice(col))) for a, b in zip(e, e[1:])]; z += hh+1e-4
    box(mb, R, (0, -d-.10, 1.05), (w+.24, .30, .10), HONEY, bev=.02); lantern_on(mb, R, -.12, -d-.12, 1.10); plant(mb, R, .28, -d-.10, 1.10, .45); return mb
def tint_stone(mb, R, x, z, w, h, col):
    with tint(mb, col): stone(mb, R, x, z, w, h, .08)
def rope_rail(mb, R, pts, z=0., h=.92):
    """Montanti torniti con due funi a festone."""
    for x, y in pts: turn(mb, [(.065, 0, .7), (.06, .05, 1), (.055, h-.10, 1), (.085, h-.05, .9), (.075, h+.03, 1), (0, h+.08, 1)], '#7E5638', (x, y, z), W_PAINT[1], 12); [turn(mb, [(.066, q-.03, .8), (.074, q, 1), (.066, q+.03, .8)], '#C9A46A', (x, y, z), PLASTER, 10) for q in (h*.45, h*.86)]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]): [tube(mb, [(x0, y0, z+q), ((x0+x1)/2, (y0+y1)/2, z+q-.12), (x1, y1, z+q)], .018, col='#C9A46A', reg=PLASTER, n=7) for q in (h*.45, h*.86)]
def boots(mb, R, x, y, z, col='#6E4430', a=0):
    for sx in (-1, 1):
        with put(mb, x+sx*.075, y, z, a+sx*6): soft(mb, (0, -.05, 0), (.105, .27, .11), col, 3, .03, 12, 7); turn(mb, [(.050, .04, .8), (.052, .16, 1), (.062, .30, 1), (.055, .30, .7), (.04, .2, .3), (0, .2, .2)], col, (0, .04, 0), PLASTER, 12); turn(mb, [(.064, .26, .8), (.068, .28, 1), (.064, .30, .9)], '#8E5C3A', (0, .04, 0), PLASTER, 12); box(mb, R, (0, -.05, .012), (.115, .28, .022), '#3E2C20', 1)
def p_boot_bench(R, w=1.2, cushion=None, cloth=None):
    mb = p_bench(R, w, .40, .46, '#6E4634')
    if cushion: soft(mb, (0, 0, .45), (w*.96, .40, .10), cushion, 7, .02, 22); boots(mb, R, -w*.24, 0, .54); 
    if cloth:
        with put(mb, w*.24, -.21, .55): towel(mb, .34, .34, cloth, over=.40)
    if not cushion: boots(mb, R, -w*.18, 0, 0); boots(mb, R, w*.16, .02, 0, '#8A5A3A', 10)
    return mb
# ---------- pianerottolo
def emblem(mb, kind, col='#D9B45E'):
    """Fregio intagliato: foglia, luna, spiga."""
    if kind == 'moon':
        P = [(.10*math.cos(a), .10*math.sin(a)) for a in (math.radians(60+240*i/14) for i in range(15))]; Q = [(.045+.075*math.cos(a), .075*math.sin(a)) for a in (math.radians(75+210*i/14) for i in range(15))]
        with tint(mb, col):
            V = [(x, -.012, z) for x, z in P+Q]; mb.add(V, [(i+1, i, 15+i, 16+i) for i in range(14)], [uv(PLASTER, .4+x, .4+z) for x, y, z in V], [1.]*30, smooth=False)
    elif kind == 'leaf': rod(mb, (0, -.008, -.16), (0, -.008, .10), .007, col, n=5); [soft(mb, (sx*.045, -.008, -.08+.055*i), (.10-.012*i, .014, .065), col, 1.8, 0, 10, 5) for i in range(4) for sx in (-1, 1)]; soft(mb, (0, -.008, .10), (.06, .014, .10), col, 1.8, 0, 10, 5)
    else: rod(mb, (0, -.008, -.20), (0, -.008, .16), .007, col, n=5); [soft(mb, (sx*.028, -.008, -.05+.045*i), (.045, .016, .062), col, 2, 0, 8, 5) for i in range(5) for sx in (-1, 1)]; soft(mb, (0, -.008, .17), (.04, .016, .07), col, 2, 0, 8, 5)
def p_console(R):
    """Tavolino a mezzaluna con vaso di rami e candela; schiena su y = 0."""
    mb = MB(); r = .50; h = .82; c = '#7A4A2E'; n = 20; P = [(r*1.15*math.cos(math.pi*(1+i/n)), .78*r*math.sin(math.pi*(1+i/n))) for i in range(n+1)]
    tile(mb, R, P, c, W_PAINT, h, bev=.015, h=.05, gap=0, wood=True)
    for i in range(n): (x0, y0), (x1, y1) = P[i], P[i+1]; an = math.atan2(y1-y0, x1-x0); box(mb, R, ((x0+x1)/2*.92, (y0+y1)/2*.90-.01, h-.12), (math.hypot(x1-x0, y1-y0), .03, .13), '#8E5A38', 0, Matrix.Rotation(an, 4, 'Z'), .004)
    for x, y in ((-.42, -.10), (.42, -.10), (0, -.32)): tube(mb, [(x*.95, y, h-.08), (x*1.05, y*1.1, h*.6), (x*.86, y*.9, h*.22), (x*1.05, y*1.15, 0)], .036, .022, c)
    soft(mb, (0, -.375, h-.15), (.04, .04, .04), BRASS, 2, 0, 8, 5); jar(mb, -.20, -.15, h, '#8E9A8E', .28, .10, .45); candle(mb, R, .24, -.18, h, .16)
    for i in range(9): a = R.uniform(0, 6.28); q = Vector((-.20+.26*math.cos(a), -.15+.12*math.sin(a), h+R.uniform(.55, .78))); p0 = Vector((-.20, -.15, h+.24)); tube(mb, [p0, p0.lerp(q, .5)+Vector((0, 0, .06)), q], .006, .003, '#6E5A3A', 5, PLASTER); [leaf(mb, R, p0.lerp(q, t)+Vector((0, 0, .05*math.sin(t*3.1))), .075) for t in (.45, .6, .72, .84, .95, 1.) for _ in (0, 1)]
    return mb
def leaf(mb, R, p, q, cols=('#6E9A40', '#82AC4C', '#557F34')):
    a, e = R.uniform(0, 6.28), R.uniform(-.3, .9); d = Vector((math.cos(a)*math.cos(e), math.sin(a)*math.cos(e), math.sin(e))); t = d.cross(Vector((0, 0, 1))).normalized()
    with tint(mb, R.choice(cols)): mb.add([p, p+d*q*.5+t*q*.28, p+d*q, p+d*q*.5-t*q*.28], [(0, 1, 2, 3)], [uv(PLASTER, *g) for g in ((.4, .3), (.5, .4), (.4, .5), (.3, .4))], [.65, .95, 1., .95], mat=1, smooth=False)
def p_linen_case(R):
    """Credenza alta ad arco con biancheria a vista e due ante sotto."""
    mb = MB(); w, d, h = .92, .46, 1.95; c = '#7A4A2E'
    for sx in (-1, 1): box(mb, R, (sx*w/2, -d/2, h*.47), (.06, d, h*.94), c, 2)
    box(mb, R, (0, -.015, h*.48), (w, .03, h*.96), '#4E3224', 2); box(mb, R, (0, -d/2, .06), (w+.10, d+.08, .13), c, bev=.02); box(mb, R, (0, -d/2, .72), (w+.03, d+.03, .06), c)
    for sx in (-1, 1): box(mb, R, (sx*w*.235, -d-.0, .42), (w*.46, .04, .54), '#8E5A38', 2); box(mb, R, (sx*w*.235, -d-.022, .42), (w*.30, .02, .38), '#9C6842', 2); soft(mb, (sx*.05, -d-.04, .42), (.035, .035, .035), BRASS, 2, 0, 8, 5)
    for k, z in enumerate((.75, 1.10, 1.45)):
        if k: box(mb, R, (0, -d/2, z-.02), (w-.05, d-.04, .035), c)
        for i in range(2): [soft(mb, (-.20+.40*i, -d/2-.02, z+.075*j), (.36, .34, .08), (CREAM, '#E6D2D6', '#A8809A', '#EFE4CC', '#8FA8A0')[(i*2+j+k) % 5], 6, .03) for j in range(3 if (i+k) % 2 else 2)]
    for i in range(9): a = math.pi*(i+.5)/9; box(mb, R, (-w*.53*math.cos(a), -d/2, h*.92+.16*math.sin(a)), (.20, d+.08, .05), c, 1, Matrix.Rotation(-(math.pi/2-a)*.55, 4, 'Y'))
    return mb
def p_key_board(R):
    mb = MB(); box(mb, R, (0, -.02, 0), (.86, .04, .46), '#6E4430'); [box(mb, R, (0, -.045, sz*.21), (.90, .03, .05), HONEY) for sz in (-1, 1)]; [box(mb, R, (sx*.42, -.045, 0), (.05, .03, .46), HONEY, 2) for sx in (-1, 1)]
    for i in range(9):
        x = -.34+.085*i; rod(mb, (x, -.03, .11), (x, -.075, .12), .006, BRASS); n = 8; [rod(mb, (x+.022*math.cos(6.283*j/n), -.07, .09+.022*math.sin(6.283*j/n)), (x+.022*math.cos(6.283*(j+1)/n), -.07, .09+.022*math.sin(6.283*(j+1)/n)), .005, n=4) for j in range(n)]; rod(mb, (x, -.07, .068), (x, -.07, -.06-.02*(i % 3)), .006); [box(mb, R, (x+.016, -.07, -.05-.02*(i % 3)+.022*j), (.028, .008, .011), IRONC, bev=.001) for j in range(2)]
    return mb
def p_tapestry(R, w=.95, h=.80):
    """Arazzo con colline e casale, tessuto a campiture."""
    mb = MB(); rod(mb, (-w/2-.08, -.05, .03), (w/2+.08, -.05, .03), .020, OAK)
    def lay(lo, hi, c, k, y):
        n = 20; xs = [-w/2+w*i/n for i in range(n+1)]
        with tint(mb, c): mb.add([(x, -.03-y, lo(x)) for x in xs]+[(x, -.03-y, hi(x)) for x in xs], [(i, i+1, n+2+i, n+1+i) for i in range(n)], [uv(PLASTER, .2+.5*x, .2+.5*z) for x in xs for z in (0,)]+[uv(PLASTER, .2+.5*x, .6) for x in xs], [k]*(n+1)+[1.]*(n+1), smooth=False)
    lay(lambda x: -h, lambda x: 0, '#6E4634', 1, 0); g = [lambda x: -h*.42+.05*math.sin(x*6), lambda x: -h*.58+.06*math.sin(x*5+2), lambda x: -h*.76+.05*math.sin(x*7+4)]
    lay(g[0], lambda x: -.05, '#E2C98A', .9, .004); lay(g[1], g[0], '#8FA060', .85, .006); lay(g[2], g[1], '#6E8A48', .85, .008); lay(lambda x: -h+.05, g[2], '#A9883E', .85, .010)
    box(mb, R, (.16, -.050, -h*.47), (.16, .010, .11), CREAM, bev=.002); box(mb, R, (.16, -.054, -h*.38), (.20, .010, .06), '#A8432F', bev=.002); [soft(mb, (.32, -.045, -h*.44+.07*j), (.16-.03*j, .016, .13), '#4E6E38', 2, .1, 10, 6) for j in range(2)]; [box(mb, R, (sx*w/2, -.045, -h/2), (.05, .02, h), '#6E3A44', 2, bev=.003) for sx in (-1, 1)]; box(mb, R, (0, -.045, -h), (w+.05, .02, .05), '#6E3A44', bev=.003)
    [rod(mb, (-w/2+w*i/26, -.045, -h-.02), (-w/2+w*i/26, -.045, -h-.085), .005, STRAWC, n=4) for i in range(27)]; return mb
def p_stick_stand(R):
    mb = MB(); s = .30; [box(mb, R, (sx*s/2, sy*s/2, .30), (.045, .045, .60), '#6E4634', 2) for sx in (-1, 1) for sy in (-1, 1)]; [box(mb, R, (sx*s/2, 0, z), (.03, s, .05), '#6E4634', 1) for sx in (-1, 1) for z in (.10, .56)]; [box(mb, R, (0, sy*s/2, z), (s, .03, .05), '#6E4634') for sy in (-1, 1) for z in (.10, .56)]; box(mb, R, (0, 0, .06), (s, s, .03), '#6E4634')
    for i in range(6): x, y = R.uniform(-.09, .09), R.uniform(-.09, .09); X, Y, Z = x*1.7, y*1.7, R.uniform(.85, 1.02); tube(mb, [(x, y, .08), ((x+X)/2, (y+Y)/2, .5), (X, Y, Z), (X+.02, Y, Z+.09), (X+.09, Y, Z+.10), (X+.11, Y, Z+.03)], .014, col=R.choice((OAK, '#A9713E', WALNUT)), n=7)
    return mb
def balusters(mb, R, p, q, z=0., h=.88, col='#8A5636', newels=(True, True)):
    """Ringhiera tornita da p a q con pilastrini intagliati."""
    p, q = Vector((*p, z)), Vector((*q, z)); L = (q-p).length; n = max(2, round(L/.16)); up = Vector((0, 0, 1)); mid = (p+q)/2; an = Matrix.Rotation(math.atan2((q-p).y, (q-p).x), 4, 'Z')
    box(mb, R, tuple(mid+up*h), (L, .10, .08), col, 0, an, .025); box(mb, R, tuple(mid+up*.08), (L, .09, .07), col, 0, an, .015)
    for i in range(n): c = p.lerp(q, (i+.5)/n); turn(mb, [(.020, .10, .7), (.034, .18, 1), (.018, .28, .8), (.036, .46, 1), (.018, .64, .8), (.028, .76, 1), (.020, h-.03, .9)], '#9A6238', tuple(c), n=10)
    for c, k in ((p, newels[0]), (q, newels[1])):
        if k: turn(mb, [(.10, 0, .7), (.105, .20, 1), (.065, .27, .8), (.095, .50, 1), (.065, .78, .8), (.10, .84, 1), (.10, 1.0, 1), (.05, 1.04, .7), (.095, 1.13, 1), (.07, 1.21, 1), (0, 1.25, 1)], col, tuple(c), n=16)
# ---------- soffitta della tintoria
def p_mangle(R):
    """Mangano con due rulli, viti di pressione e manovella."""
    mb = MB(); c = '#7A4E30'; w = 1.25
    for sx in (-1, 1):
        x = sx*w/2; box(mb, R, (x, 0, .06), (.16, .80, .12), c, 1, bev=.02); box(mb, R, (x, 0, .50), (.13, .34, .85), c, 2, bev=.02); [box(mb, R, (x, sy*.25, .30), (.10, .10, .62), c, 2, Matrix.Rotation(sy*.45, 4, 'X')) for sy in (-1, 1)]
        for i in range(9): a = math.pi*(i+.5)/9; box(mb, R, (x, .20*math.cos(a), .94+.19*math.sin(a)), (.13, .085, .10), c, 1, Matrix.Rotation(a-math.pi/2, 4, 'X'), .012)
        soft(mb, (x, 0, 1.13), (.09, .09, .08), '#9A6238', 2.2)
    for z in (.72, .96):
        with put(mb, 0, 0, z, 0, 0, 90): turn(mb, [(0, -w/2+.05, .6), (.112, -w/2+.05, .8), (.118, -w/2+.08, 1), (.118, w/2-.08, 1), (.112, w/2-.05, .8), (0, w/2-.05, .6)], '#C9A070', reg=W_PAINT[1], n=22, rep=3)
    x = -w/2-.12
    with put(mb, x, 0, .72, -90): wheel(mb, R, .27, .06)
    rod(mb, (x-.05, .18, .86), (x-.24, .18, .86), .022, '#9A6238'); rod(mb, (-w/2, 0, .72), (x-.05, 0, .72), .022); box(mb, R, (0, -.24, .50), (w-.1, .26, .035), '#A27448'); 
    with put(mb, .10, -.13, .845): drape(mb, .62, .52, '#3E57B0', .10, .02, 3, .03)
    return mb
def p_folding_table(R, cols=('#3E57B0', '#7E5AB0', '#B8365A', CREAM)):
    mb = p_table(R, 1.75, .66, .80, '#A27448', 'log')
    for i, c in enumerate(cols): x = -.63+.42*i; [soft(mb, (x+R.uniform(-.01, .01), R.uniform(-.01, .01), .80+.062*j), (.36, .44, .068), c if j % 3 else R.choice((c, '#D3A03C', '#6E8E4A', '#C9622E')), 6.5, .02, 18, 6) for j in range(6-(i % 2))]
    return mb
def p_skein_rack(R):
    """Cavalletto inclinato con matasse in scala di colore."""
    mb = MB(); w = .95; h = 1.55; r_ = Matrix.Rotation(-.16, 4, 'X')
    for sx in (-1, 1): box(mb, R, (sx*w/2, 0, h/2), (.05, .06, h), '#A27448', 2, r_); box(mb, R, (sx*w/2, .32, h/2-.05), (.05, .05, h), '#A27448', 2, Matrix.Rotation(.22, 4, 'X'))
    cs = ('#3E57B0', '#5E5AB4', '#8E4AA0', '#B8365A', '#C9502E', '#D3A03C', '#8E9A3E', '#5E8E4A')
    for k in range(3):
        z = .52+.42*k; y = -(z-h/2)*-.16; rod(mb, (-w/2, y, z), (w/2, y, z), .018, HONEY)
        for i, c in enumerate(cs):
            x = -w*.42+w*.84*i/7
            for sy in (-1, 1): tube(mb, [(x, y, z+.025), (x, y+sy*.035, z), (x+R.uniform(-.01, .01), y+sy*.030, z-.17), (x, y, z-.30)], .024, .028, c, 7, PLASTER)
            turn(mb, [(.034, -.20, .8), (.038, -.185, 1), (.034, -.17, .8)], CREAM, (x, y, z), PLASTER, 8)
    return mb
def p_drip_tray(R, col='#4A66B4', s=.80):
    mb = MB(); box(mb, R, (0, 0, .02), (s, s*.78, .03), '#94663F'); [box(mb, R, (sx*s/2, 0, .07), (.045, s*.80, .13), '#7E5638', 1) for sx in (-1, 1)]; [box(mb, R, (0, sy*s*.39, .07), (s, .045, .13), '#7E5638') for sy in (-1, 1)]; [soft(mb, (R.uniform(-.14, .14), R.uniform(-.10, .10), .03), (R.uniform(.24, .36), R.uniform(.18, .28), .06), col, 2.3, .32, 16, 6) for _ in range(4)]; drops(mb, 0, 0, .040, .50, .36, col, 5, R); return mb
def p_laundry_cart(R, cols=('#7E5A8E', '#4E6E9A', '#8E8E92')):
    """Cesta di vimini su quattro ruotine, colma di panni."""
    mb = MB(); w, d, h = .74, .54, .56; z = .20
    for x, y, rz, L in face_sides(-w/2, w/2, -d/2, d/2):
        with put(mb, x, y, z, rz), tint(mb, '#C29A62', False): sheet(mb, lambda u, v: Vector((L*u, -.05*v, h*v)), 8, 5, WICK, lambda u, v: lerp(.62, 1, v), lambda u, v: (tri_wave(u*2), v)); sheet(mb, lambda u, v: Vector((L*u, .02-.05*v, h*v)), 8, 5, WICK, .55, lambda u, v: (tri_wave(u*2), v), flip=True)
        with put(mb, x, y, z, rz): tube(mb, [(-.03, -.05, h), (L/2, -.055, h+.01), (L+.03, -.05, h)], .030, col='#A87E48', reg=WICK); tube(mb, [(0, 0, 0), (L, 0, 0)], .026, col='#A87E48', reg=WICK)
    box(mb, R, (0, 0, z), (w, d, .03), HONEY)
    for sx in (-1, 1):
        for sy in (-1, 1):
            with put(mb, sx*(w/2-.08), sy*(d/2+.02), .09, 0, -90*sy): turn(mb, [(0, -.02, .6), (.085, -.02, .7), (.09, 0, 1), (.085, .025, .9), (.03, .03, .8), (.025, .045, 1), (0, .05, 1)], '#8A5636', n=16)
    [soft(mb, (R.uniform(-.24, .24), R.uniform(-.15, .15), z+h*.62+R.uniform(0, .10)), (.34, .30, .20), R.choice(cols), 2.3, .22, 14, 8) for _ in range(9)]
    with put(mb, .16, -d/2-.07, z+h+.03): towel(mb, .34, .34, cols[0], over=.24)
    tube(mb, [(-w/2-.05, -.18, z+h), (-w/2-.20, -.16, z+h+.24), (-w/2-.20, .16, z+h+.24), (-w/2-.05, .18, z+h)], .022, col=OAK); return mb
def p_drying_pole(R, cs, w=2.6, L=1.7, drop=.9):
    """Pertica sospesa a due carrucole con teli lunghi; origine al gancio in alto."""
    mb = MB()
    for sx in (-1, 1):
        x = sx*w*.36; tube(mb, [(x, 0, 0), (x+.01, 0, -drop*.35)], .011, col='#C9A46A', reg=PLASTER, n=6); soft(mb, (x, 0, -drop*.35-.13), (.09, .07, .15), '#7E5638', 2.6); [tube(mb, [(x, 0, -drop*.35-.12), (x+k*.10, 0, -drop*.75), (x+k*.13, 0, -drop+.02)], .009, col='#C9A46A', reg=PLASTER, n=5) for k in (-1, 1)]
    rod(mb, (-w/2-.12, 0, -drop), (w/2+.12, 0, -drop), .026, OAK, reg=W_PAINT[1])
    for i, c in enumerate(cs):
        x = -w/2+w*(i+.5)/len(cs); q = w/len(cs)*.90; l = L*R.uniform(.80, 1.08)
        with put(mb, x, -.024, -drop+.028): drape(mb, q, l, c, folds=3, amp=.035, seed=i*2.3)
        with put(mb, x, .024, -drop+.028, 180): drape(mb, q, l*R.uniform(.55, .9), c, folds=3, amp=.035, seed=i*3.1)
    return mb
def louvre(mb, R, x, z, w, h, frame=HONEY):
    """Finestra a persiana aperta: stecche inclinate e luce dietro."""
    with put(mb, x, 0, z):
        with put(mb, 0, -.02, 0): view(mb, w, h, x*3)
        for sx in (-1, 0, 1): box(mb, R, (sx*w/2, -.08, h/2), (.09 if sx else .06, .15, h+.08), frame, 2, bev=.015)
        for q in (-.04, h+.04): box(mb, R, (0, -.09, q), (w+.24, .19, .10), frame, bev=.02)
        n = round(h/.12); [box(mb, R, (sx*w/4, -.085, h*(i+.5)/n), (w/2-.07, .11, .016), '#B98A5E', 0, Matrix.Rotation(.60, 4, 'X'), .004) for i in range(n) for sx in (-1, 1)]
