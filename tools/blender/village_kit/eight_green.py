"""Eight Vales, lotto 4 (tavole 137 e 138): ciliegio contorto, ceppi, tronchi caduti, arbusti, fiori, piume e funghi.
Origine al centro a terra, fronte verso -Y, metri. Piedi e sassi scendono sotto quota 0 per i terreni in lieve pendenza.
Collisione solo su fusti, ceppi e tronchi ('rot', 0: la gonna d'erba di build.py non li circonda).
Ogni pezzo ha due generatori seminati dal nome (el_rng): i LOD coincidono. Nomi interni col prefisso en_."""
EN_BARK, EN_PALE, EN_WOOD = '#8A6A4E', '#AC8E6C', '#E2B474'
EN_SLATE = ('#7E8CAC', '#8E9BB8', '#6E7C9E', '#98A4BC')
EN_LEAF = ('#69B83C', '#8CD04A', '#4C9636', '#A6DC54')
EN_MOSS = ('#88A838', '#A0BE46', '#6E9434')
EN_WHITE, EN_PINK = ('#FFF6E4', '#FFEDDC', '#FBE4D8'), '#F4C4C4'


def en_k(n, lo=1, f1=.45, f2=.16): return max(lo, int(n*L3(1, f1, f2)))


def en_dir(R, z0=-.2, z1=1.):
    z = R.uniform(z0, z1); a = R.uniform(0, 6.28); q = math.sqrt(max(0, 1-z*z)); return Vector((math.cos(a)*q, math.sin(a)*q, z))


def en_leaf(mb, p, n, s, col, k=1., az=0., w=.62):
    """Fogliolina a rombo nella superficie delle foglie (doppia faccia): p centro, n normale, s mezza lunghezza."""
    n = Vector(n).normalized(); a = n.orthogonal().normalized(); b = n.cross(a); d = a*math.cos(az)+b*math.sin(az); e = n.cross(d); p = Vector(p)
    o = getattr(mb, 't', None); mb.t = None; c = hx(col)
    mb.add([p-d*s, p+e*s*w+n*s*.18, p+d*s, p-e*s*w+n*s*.18], [(0, 1, 2, 3)], [uv(PLASTER, .5, .5)]*4, [tuple(q*k*g for q in c) for g in (.80, 1.0, 1.18, 1.0)], mat=2, smooth=False); mb.t = o


def en_moss(mb, R, spots, s=(.09, .2)):
    for i, (x, y, z) in enumerate(spots):
        q = R.uniform(*s)
        if C.lod == 2 or i % 3 == 2: continue
        cushion(mb, R, Vector((x, y, z)), q, R.choice(EN_MOSS))


def en_fern(mb, R, x, y, z, s=.6, k=7):
    """Felce delle tavole: stessa maglia di fern(), ma verde vivo e chiara in punta (superficie foglie)."""
    if C.lod == 2: return
    o = getattr(mb, 't', None); mb.t = None
    for i in range(L3(k, k//2+1, 0)):
        a = 6.28*i/k+R.uniform(-.3, .3); d = Vector((math.cos(a), math.sin(a), 0)); w = Vector((-d.y, d.x, 0)); l = s*R.uniform(.7, 1.15); m = L3(8, 3, 2)
        P_ = [Vector((x, y, z))+d*l*t+Vector((0, 0, l*(1.1*t-1.05*t*t))) for t in (j/m for j in range(m+1))]; c = hx(R.choice(('#5C9E34', '#74B23C', '#8CC448')))
        for j in range(m):
            q = l*.22*math.sin(math.pi*min(1, (j+.8)/m))+.01; b, e = P_[j], P_[j+1]; g = .75+.5*j/m
            for sg in (-1, 1): mb.add([b, e, b.lerp(e, .8)+w*sg*q-Vector((0, 0, q*.35)), b.lerp(e, .2)+w*sg*q*.8-Vector((0, 0, q*.2))][::sg], [(0, 1, 2, 3)], [uv(PLASTER, .5, .5)]*4, [tuple(v*g*f for v in c) for f in (.8, 1.05, 1.15, .95)][::sg], mat=2, smooth=False)
    mb.t = o


def en_flower(mb, R, p, n, r, col, eye='#F2C43C', full=False):
    """Fiore a cinque petali a coppa; da lontano un rombo pieno."""
    n = Vector(n).normalized(); a = n.orthogonal().normalized(); b = n.cross(a); p = Vector(p); a0 = R.uniform(0, 6.28); k = R.uniform(.92, 1.08)
    if C.lod == 2: en_leaf(mb, p, n, r*1.15, col, k, a0, .95); return
    o = getattr(mb, 't', None); mb.t = None; c = hx(col); U = [uv(PLASTER, .5, .5)]
    d = lambda t: a*math.cos(t)+b*math.sin(t)
    if C.lod == 1:
        mb.add([p+d(a0+1.2566*i)*r+n*r*.2 for i in range(5)], [(0, 1, 2, 3, 4)], U*5, [tuple(q*k for q in c)]*5, mat=2, smooth=False)
    else:
        for i in range(5):
            t = a0+1.2566*i
            if full:                                                                              # petalo tondo per i fiori grandi
                mb.add([p, p+d(t-.62)*r*.74+n*r*.2, p+d(t-.3)*r*1.1+n*r*.36, p+d(t+.3)*r*1.1+n*r*.36, p+d(t+.62)*r*.74+n*r*.2], [(0, 1, 2, 3, 4)], U*5, [tuple(q*k*g for q in c) for g in (.80, 1.0, 1.14, 1.14, 1.0)], mat=2, smooth=False); continue
            mb.add([p, p+d(t-.55)*r*.82+n*r*.24, p+d(t)*r*1.08+n*r*.34, p+d(t+.55)*r*.82+n*r*.24], [(0, 1, 2, 3)], U*4, [tuple(q*k*g for q in c) for g in (.82, 1.0, 1.12, 1.0)], mat=2, smooth=False)
    e = hx(eye); h = p+n*r*.16
    mb.add([h+d(a0+2.094*i)*r*.28 for i in range(3)], [(0, 1, 2)], U*3, [tuple(e)]*3, mat=2, smooth=False); mb.t = o


def en_path(P_, m):
    """Catmull-Rom sui punti P_, m campioni."""
    P_ = [Vector(p) for p in P_]; out = []
    for i in range(m+1):
        t = i/m*(len(P_)-1); a = min(int(t), len(P_)-2); u = t-a; p0, p1, p2, p3 = P_[max(0, a-1)], P_[a], P_[a+1], P_[min(len(P_)-1, a+2)]
        out.append(.5*((2*p1)+(p2-p0)*u+(2*p0-5*p1+4*p2-p3)*u*u+(3*p1-p0-3*p2+p3)*u**3))
    return out


def en_bark(mb, R, P_, rad, col=EN_BARK, moss=0., ridges=7, n=None, m=None, twist=1.5, lichen=0.):
    """Fusto a coste: rad = raggi lungo i punti; moss = quanto il dorso diventa verde (0..1)."""
    m = m or (len(P_)-1)*L3(5, 3, 1); n = n or L3(18, 10, 6); Q = en_path(P_, m); sd = R.uniform(0, 90)
    c, g, li = hx(col), hx('#8AAA38'), hx('#B8C4A0'); vs, cs, us = [], [], []; s_ = None
    for i, p in enumerate(Q):
        d = (Q[min(i+1, m)]-Q[max(i-1, 0)]).normalized(); s_ = (s_-d*s_.dot(d)).normalized() if s_ else d.orthogonal().normalized(); t = d.cross(s_)
        x = i/m*(len(rad)-1); j = min(int(x), len(rad)-2); r = lerp(rad[j], rad[j+1], x-j)*(1+.10*n3((i*.7, sd, 0), 1.))
        for k in range(n+1):
            a = 2*math.pi*(k % n)/n; w = math.sin(ridges*a+i/m*twist*6+sd+2*n3((i*.4, k % n, sd), 1.)); o = s_*math.cos(a)+t*math.sin(a)
            vs.append(p+o*r*(1+(.15 if C.lod == 0 else .07)*w)); sh = .80+.40*w+.16*o.z+.14*n3((i*1.9, k % n*1.3, sd), 1.)
            green = moss and o.z+.9*n3((p.x*2.6+o.x, p.y*2.6+o.y, p.z*2.6+sd), 1.) > 1-moss
            pale = lichen and n3((p.x*5.+o.y*2, p.y*5.+o.z*2, p.z*5.+sd), 1.) > 1-lichen*2
            cs.append(tuple(q*(.90+.40*max(0, o.z)+.25*n3((i*2.3, k % n*2.1, sd), 1.)) for q in g) if green else tuple(q*sh for q in (li if pale else c))); us.append(uv(CLEAN, tri_wave(i*.11), .1+.8*k/n))
    F = [(i*(n+1)+k, i*(n+1)+k+1, (i+1)*(n+1)+k+1, (i+1)*(n+1)+k) for i in range(m) for k in range(n)]
    o = getattr(mb, 't', None); mb.t = None; mb.add(vs, F, us, cs, smooth=C.lod < 2); mb.t = o
    return Q


def en_cut(mb, R, c, ax, r, rings=6):
    """Taglio netto: anelli del legno chiari e scuri, bordo di corteccia."""
    c, ax = Vector(c), Vector(ax).normalized(); s_ = ax.orthogonal().normalized(); t = ax.cross(s_); n = L3(20, 12, 7); rings = L3(rings, 3, 1); sd = R.uniform(0, 9)
    def ring(q): return [c+(s_*math.cos(6.2832*i/n)+t*math.sin(6.2832*i/n))*r*q*(1+.07*n3((math.cos(6.2832*i/n)*2, math.sin(6.2832*i/n)*2, sd), 1.))+ax*.012*(1-q) for i in range(n)]
    qs = [1.02]+[1-(j+1)/(rings+1) for j in range(rings)]
    for j in range(rings):
        col = '#7C5A3C' if j == 0 else ('#E4B878' if j % 2 else '#C8955A')
        es_add(mb, ring(qs[j])+ring(qs[j+1]), [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)], col, r=PLASTER)
    es_add(mb, ring(qs[-1])+[c+ax*.02], [(i, (i+1) % n, n) for i in range(n)], EN_WOOD)


def en_splint(mb, R, c, ax, r):
    """Testata spezzata: fondo chiaro e schegge lunghe."""
    c, ax = Vector(c), Vector(ax).normalized(); s_ = ax.orthogonal().normalized(); t = ax.cross(s_); n = L3(14, 9, 6)
    ring = [c+(s_*math.cos(6.2832*i/n)+t*math.sin(6.2832*i/n))*r for i in range(n)]
    es_add(mb, ring+[c+ax*.10], [(i, (i+1) % n, n) for i in range(n)], EN_WOOD, ks=[.8]*n+[1.15])
    for i in range(n):                                                                            # corona di denti attorno al bordo
        a, b = ring[i], ring[(i+1) % n]; tip = c+((a+b)/2-c)*R.uniform(.86, 1.04)+ax*r*(R.uniform(.85, 1.5) if i % 3 == 0 else R.uniform(.25, .7))
        es_add(mb, [a, b, tip], [(0, 1, 2)], '#B08458', R.uniform(.9, 1.05)); es_add(mb, [b*.94+c*.06, a*.94+c*.06, tip], [(0, 1, 2)], '#EECA90', R.uniform(.95, 1.12))
    for i in range(L3(16, 9, 5)):
        a = R.uniform(0, 6.28); q = R.uniform(.25, .88)*r; o = s_*math.cos(a)*q+t*math.sin(a)*q; w = r*R.uniform(.16, .3)
        L = R.uniform(.1, .42)*(1.2 if i % 4 == 0 else .8)
        vs = [c+o+s_*w, c+o+t*w*.6, c+o-s_*w, c+o-t*w*.6, c+o*1.08+ax*L]
        es_add(mb, vs, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], R.choice(('#E0B070', '#C08C56', '#EBC68C')), R.uniform(.85, 1.1))


def en_slates(mb, R, spots, moss=.6):
    """Lastre di ardesia: (x, y, rx, ry, rz, z)."""
    for x, y, rx, ry, rz_, z in spots:
        el_block(mb, R, (x, y, z), (rx*2, ry*2, rz_*2), R.uniform(-25, 25), R.choice(EN_SLATE), .16, None, R.uniform(-6, 6), R.uniform(-6, 6))
        if moss and R.random() < moss and C.lod < 2: cushion(mb, R, Vector((x+R.uniform(-.5, .5)*rx, y+R.uniform(-.5, .5)*ry, z+rz_*.92)), min(rx, ry)*R.uniform(.5, .75), R.choice(EN_MOSS))


def en_ring_slates(mb, R, n, rx, ry, s=(.16, .3), h=.09, moss=.55):
    sp = []
    for i in range(n):
        a = 6.28*(i+R.uniform(-.25, .25))/n; q = R.uniform(.82, 1.05); w = R.uniform(*s)
        sp.append((math.cos(a)*rx*q, math.sin(a)*ry*q, w, w*R.uniform(.65, .95), h*R.uniform(.7, 1.5), h*.2))
    en_slates(mb, R, sp, moss)


def en_tufts(mb, R, spots, s=1., col=None):
    for x, y, z in spots:
        with tint(mb, '#96E868', False):
            for _ in range(L3(10, 4, 2)): blade(mb, R, (x+R.gauss(0, .06), y+R.gauss(0, .06), z-.03), R.uniform(.12, .32)*s, L3(.026, .05, .09), R.uniform(.25, .9), R.uniform(0, 6.28), R.choice((0, 1, 3)), .65)


def en_sprig(mb, R, p, d, s=1., col=EN_LEAF):
    """Germoglio: rametto con ciuffi di foglie a lancia."""
    p, d = Vector(p), Vector(d).normalized(); e = p+d*.45*s; mid = p.lerp(e, .5)+Vector((R.uniform(-.07, .07), R.uniform(-.07, .07), 0))*s
    es_tube(mb, [p, mid, e], [.028*s, .02*s, .008*s], '#8A6A48', L3(6, 4, 3))
    for q, k in ((mid, 4), (e, 7)):
        for i in range(en_k(k, 2, .6, .35)):
            a = 6.28*i/k+R.uniform(-.3, .3); v = Vector((math.cos(a), math.sin(a), R.uniform(.1, .5))).normalized()
            lam(mb, q, v, R.uniform(.2, .3)*s*L3(1, 1.2, 1.5), .072*s*L3(1, 1.3, 1.8), tuple(hx(R.choice(col))), R.uniform(.85, 1.1))


def en_mushroom(mb, R, x, y, z, h, r, cap, tilt=0.):
    n = L3(12, 8, 6)
    with put(mb, x, y, z, R.uniform(0, 360), 0, tilt):
        es_rev(mb, [(r*.36, -.08, .7), (r*.30, h*.35, 1.0), (r*.21, h*.72, 1.1), (r*.2, h, .85)], L3(8, 6, 4), '#F1E6CE', smooth=True)
        if h > .2 and C.lod < 2: es_rev(mb, [(r*.43, h*.50, .82), (r*.34, h*.60, 1.12), (r*.22, h*.66, 1.0)], L3(10, 7, 0), '#FBF1DA', smooth=True)   # anello a gonnellina
        es_rev(mb, [(r*.22, h*.92, .6), (r*.96, h*.90, .72)], n, '#E6C9A0')
        es_rev(mb, [(r*.96, h*.90, .72), (r, h*.99, .85), (r*.86, h+r*.34, 1.0), (r*.52, h+r*.6, 1.12), (0, h+r*.7, 1.18)], n, cap, smooth=True)
        if C.lod == 0 and cap.startswith('#C'):
            for _ in range(6):
                a, q = R.uniform(0, 6.28), R.uniform(.25, .75)
                es_dome(mb, (math.cos(a)*r*q, math.sin(a)*r*q, h+r*(.70-.42*q*q)-.012), r*.09, '#FBE9CC', (math.cos(a)*q*.7, math.sin(a)*q*.7, 1), 5, .4)


def en_pad(mb, R, c, rx, ry, rz, k):
    """Nuvola di chiome a grumi: nucleo a cavolfiore, cime gialloverdi e solchi scuri, foglioline tonde."""
    c = Vector(c); sd = R.uniform(0, 90)
    B_ = []                                                                                       # centri dei grumi, distribuiti a spirale sulla cupola
    for i in range(14):
        z = 1-1.15*(i+.5)/14; a = 2.4*i+sd; q = math.sqrt(max(0, 1-z*z)); B_.append(Vector((math.cos(a)*q, math.sin(a)*q, z)))
    def crest(d): return max(0., (max(d.dot(b) for b in B_)-.82)/.18)
    def f(d): return c+Vector((d.x*rx, d.y*ry, max(-.25, d.z)*rz))*(.84+.38*math.sqrt(crest(d))+.10*n3(d*2.6, 1., sd))
    def D(u, v): t = math.pi*(v-.5); return Vector((math.cos(6.2832*u)*math.cos(t), math.sin(6.2832*u)*math.cos(t), math.sin(t)))
    m, r_ = L3(15, 10, 6), L3(8, 5, 3)
    with tint(mb, '#62A836'):
        sheet(mb, lambda u, v: c+(f(D(u, v))-c)*.90, m, r_, PLASTER, lambda u, v: .42+.48*v+.55*crest(D(u, v)), lambda u, v: (.3+.3*tri_wave(u*2), .3+.4*v))
    for _ in range(en_k(k, 8, .36, .12)):
        d = en_dir(R, -.22, 1.); p = f(d); up = max(0, d.z); h = crest(d)
        col = EN_LEAF[2] if d.z < -.02 or h < .12 else (EN_LEAF[3] if h > .55 and d.z > .25 else R.choice(EN_LEAF[:2]))
        en_leaf(mb, p, d+Vector((R.gauss(0, .2), R.gauss(0, .2), R.gauss(.1, .18))), R.uniform(.046, .064)*L3(1, 1.55, 2.6), col, .80+.22*up+.20*h, R.uniform(0, 6.28), .66)


# ================================================================ tavola 137
def mountain_blossom_tree(_):
    """Susino fiorito dal fusto a S su lastre di ardesia, fascia di bronzo con pioli rossi."""
    mb = MB(); S, R = el_rng('mountain_blossom_tree')
    T = [(.55, 0, -.1), (.05, -.02, .45), (-.55, 0, .85), (-.55, .02, 1.35), (.05, 0, 1.75), (.45, -.02, 2.2), (.12, 0, 2.75), (-.35, .02, 3.15)]
    Q = en_bark(mb, S, T, [.38, .31, .26, .22, .18, .14, .10, .05], '#6E5240', .34, 5, L3(15, 10, 6), L3(28, 18, 9), 2.4, .34)
    for a, l, r in ((.1, 1.15, .15), (1.6, .8, .11), (2.8, .95, .13), (3.9, .9, .12), (5.3, .85, .13)):      # radici sulle lastre
        d = Vector((math.cos(a), math.sin(a), 0))
        en_bark(mb, S, [(.5, 0, .28), Vector((.55, 0, 0))+d*l*.5+Vector((0, 0, .17)), Vector((.6, 0, 0))+d*l+Vector((0, 0, -.06))], [r*1.4, r*.8, .045], '#6E5240', .25, 4, L3(8, 6, 4), L3(8, 4, 2))
    # rami: (partenza, gomito, punta) e mazzi di fiori lungo la parte esterna
    B = (((-.55, .02, 1.3), (-1.15, -.1, 1.75), (-1.85, -.15, 1.85), .085), ((-.45, .05, 1.45), (-1.05, .25, 2.3), (-1.75, .2, 2.65), .08),
         ((.05, 0, 1.75), (-.35, -.35, 2.45), (-1.15, -.45, 2.9), .08), ((.45, -.02, 2.2), (1.05, -.15, 2.15), (1.8, -.2, 1.85), .085),
         ((.4, 0, 2.3), (1.0, .2, 2.65), (1.65, .15, 2.55), .07), ((.12, 0, 2.75), (.55, .1, 3.25), (1.05, .05, 3.35), .06),
         ((-.35, .02, 3.15), (-.85, 0, 3.45), (-1.4, .05, 3.45), .045), ((.12, 0, 2.7), (-.05, .45, 3.2), (-.3, .8, 3.3), .05),
         ((-.35, .02, 3.1), (-.2, -.2, 3.55), (.25, -.25, 3.7), .045))
    for i, (a, b, c, r) in enumerate(B):
        P_ = en_path([a, b, c], 12)
        es_tube(mb, [P_[j] for j in (0, 3, 6, 9, 12)], [r, r*.75, r*.55, r*.35, r*.16], '#54403A', L3(7, 5, 3), jit=.22, seed=i)
        for j in (5, 7, 9, 11, 12):
            p = P_[j]; e = p+Vector((R.uniform(-.28, .28), R.uniform(-.3, .3), R.uniform(.02, .36)))
            if C.lod < 2: es_tube(mb, [p, p.lerp(e, .5)+Vector((0, 0, .06)), e], [r*.22, r*.16, .006], '#54403A', L3(4, 3, 3), caps=False)
            for q, k, rad in ((e, 7, .21), (p, 3, .16)):
                for _ in range(en_k(k, 1, .42, .2)):
                    d = en_dir(R, -.35, 1.); v = q+Vector((d.x*rad, d.y*rad, d.z*rad*.6))
                    en_flower(mb, R, v, d*.7+Vector((0, -.35, .9)), R.uniform(.074, .104)*L3(1, 1.45, 2.3), R.choice(EN_WHITE+(EN_WHITE[0], '#FFFDF4', EN_PINK)), '#E89A50')
    # fascia di bronzo con i due pioli rossi e la corda
    i = min(range(len(Q)), key=lambda k: abs(Q[k].z-1.25)); p = Q[i]; d = (Q[i+1]-Q[i-1]).normalized(); s_ = d.orthogonal().normalized(); t = d.cross(s_); n = L3(20, 12, 8); rr = .255
    es_add(mb, [p+d*h+(s_*math.cos(6.2832*k/n)+t*math.sin(6.2832*k/n))*rr for h in (-.085, .085) for k in range(n)], [(k, (k+1) % n, n+(k+1) % n, n+k) for k in range(n)], ES_BRONZE, 1.05, True)
    for h in (-.085, .085): es_tube(mb, [p+d*h+(s_*math.cos(6.2832*k/n)+t*math.sin(6.2832*k/n))*rr for k in range(n+1)], .018, ES_BRASS, L3(5, 4, 3), caps=False)
    for v in (Vector((-.25, -1, .5)), Vector((-1, -.35, -.3))):
        v = (v-d*v.dot(d)).normalized(); es_tube(mb, [p+v*(rr-.04), p+v*(rr+.13)], [.055, .048], ES_RED, L3(6, 5, 4)); es_dome(mb, p+v*(rr+.13), .045, ES_BRASS, v)
    en_slates(mb, S, ((.55, .1, .72, .55, .1, -.05), (-.35, -.2, .5, .42, .09, -.02), (1.3, -.25, .42, .38, .085, -.03), (.35, -.68, .46, .3, .075, -.04), (-.9, .25, .32, .3, .07, -.03), (1.15, .5, .36, .3, .08, -.03), (.1, .65, .4, .28, .065, -.04), (-.55, -.65, .26, .2, .055, -.02), (1.7, .15, .2, .18, .05, -.01)), .8)
    en_moss(mb, R, [(.2, -.15, .18), (.95, -.3, .1), (-.3, .2, .1), (.7, .35, .12), (-.65, -.3, .09)], (.12, .22))
    en_tufts(mb, R, ((-1.05, -.35, 0), (-.95, .5, 0), (1.55, -.55, 0), (1.6, .55, 0), (.0, -.9, 0), (.9, .8, 0)), 1.25)
    for _ in range(en_k(60, 8, .4, .15)):                                                        # petali caduti
        x, y = R.uniform(-1.6, 1.8), R.uniform(-1.0, .9); en_leaf(mb, (x, y, .09 if abs(x-.4) < .5 and abs(y) < .35 else .014), (R.gauss(0, .15), R.gauss(0, .15), 1), .035*L3(1, 1.3, 1.8), EN_PINK, 1.1, R.uniform(0, 6.28))
    return mb, [((.1, -.4, -.3), (.95, .4, .5), 'rot', 0), ((-.82, -.27, .5), (-.1, .27, 1.6), 'rot', 0), ((-.3, -.22, 1.6), (.55, .22, 2.3), 'rot', 0)]


def en_stump(mb, S, R, h, r, roots, jag=0.):
    """Ceppo: fusto a coste che si allarga al piede, radici, taglio ad anelli."""
    en_bark(mb, S, [(0, 0, -.12), (0, 0, h*.12), (.01, 0, h*.4), (.0, .01, h*.72), (-.01, 0, h)], [r*1.55, r*1.28, r*1.06, r*.99, r], EN_PALE, .24, 11, L3(32, 18, 9), L3(8, 5, 3), .25)
    en_cut(mb, R, (-.01, 0, h+.004), (0, 0, 1), r*1.02, 6)
    for a, l in roots:
        d = Vector((math.cos(a), math.sin(a), 0)); s_ = Vector((-d.y, d.x, 0))*S.uniform(-.14, .14)
        en_bark(mb, S, [d*r*.75+Vector((0, 0, h*.48)), d*r*1.3+Vector((0, 0, h*.17))+s_*.5, d*(r+l*.65)+s_+Vector((0, 0, .07)), d*(r+l)-s_*.3+Vector((0, 0, -.05))], [r*.34, r*.34, r*.21, .055], EN_PALE, .4, 4, L3(8, 6, 4), L3(10, 6, 3), .6)
    if jag and C.lod < 2:
        for i in range(L3(11, 7, 0)):
            a = R.uniform(.3, 2.9); p = Vector((math.cos(a)*r*.96, math.sin(a)*r*.96, h-.04)); w = Vector((-math.sin(a), math.cos(a), 0))*R.uniform(.04, .09)
            es_add(mb, [p+w, p-w, p*1.0+Vector((0, 0, R.uniform(.06, jag))), p-Vector((math.cos(a), math.sin(a), 0))*.09], [(0, 2, 1), (0, 3, 2), (1, 2, 3)], R.choice((EN_WOOD, EN_PALE, '#B8865A')))


def mountain_stump_sapling(_):
    """Ceppo alto tagliato netto, ramo ricacciato, felci e un funghetto fra le radici."""
    mb = MB(); S, R = el_rng('mountain_stump_sapling')
    en_stump(mb, S, R, .95, .46, ((.25, .85), (1.7, .6), (2.9, .75), (3.95, .85), (5.45, .9)))
    es_tube(mb, [(.36, -.05, .55), (.62, -.08, .82), (.66, -.06, 1.12), (.58, -.04, 1.38)], [.11, .09, .065, .03], EN_PALE, L3(8, 6, 4), jit=.18, seed=3)
    es_tube(mb, [(.62, -.08, .82), (.82, -.1, .94), (.9, -.1, 1.05)], [.06, .05, .045], '#A8865E', L3(8, 6, 4))
    en_cut(mb, R, (.905, -.1, 1.055), (.45, -.05, .9), .048, 3)
    for p, d, s_ in (((.58, -.04, 1.36), (-.15, 0, 1), 1.0), ((.64, -.06, 1.14), (.8, -.2, .5), .7), ((.6, -.05, 1.25), (-.7, -.2, .6), .65), ((-.4, .28, .9), (-.5, .2, .9), .6)):
        en_sprig(mb, R, p, d, s_)
    for x, y, z, s_ in ((-.62, .05, .16, .62), (-.45, -.5, .02, .5), (.72, .25, .04, .45), (-.3, .42, .88, .34)): en_fern(mb, R, x, y, z, s_)
    en_mushroom(mb, R, -.02, -.76, .03, .17, .12, '#E9D8BC', 6); en_mushroom(mb, R, .14, -.8, .02, .08, .06, '#D8B890', -10)
    en_ring_slates(mb, S, 11, 1.12, .95, (.17, .3))
    en_moss(mb, R, [(math.cos(a)*S.uniform(.55, .9), math.sin(a)*S.uniform(.55, .85), .03) for a in (.0, .9, 2.3, 3.4, 4.3, 4.9, 6.0)], (.14, .24))
    en_moss(mb, R, [(-.33, -.34, .42), (.36, .3, .5), (-.45, .1, .62), (.1, -.5, .2)], (.09, .15))
    en_tufts(mb, R, ((-.95, -.45, 0), (.95, -.5, 0), (.6, .75, 0), (-.55, .75, 0), (.3, -.85, 0)), 1.1)
    return mb, [((-.6, -.56, -.3), (.58, .56, .96), 'rot', 0)]


def mountain_stump_fern(_):
    """Ceppo basso e largo dal taglio scheggiato, con felci tutto intorno."""
    mb = MB(); S, R = el_rng('mountain_stump_fern')
    en_stump(mb, S, R, .52, .46, ((.1, .85), (1.25, .65), (2.6, .8), (3.55, .7), (4.55, .75), (5.6, .8)), .2)
    for x, y, z, s_ in ((-.62, .28, .08, .65), (-.72, -.3, .02, .5), (.6, .45, .06, .6), (.78, -.22, .02, .42), (.1, .62, .12, .5)): en_fern(mb, R, x, y, z, s_)
    en_ring_slates(mb, S, 10, 1.1, .92, (.15, .28), .08)
    en_moss(mb, R, [(math.cos(a)*S.uniform(.55, .85), math.sin(a)*S.uniform(.55, .8), .03) for a in (.4, 1.6, 2.9, 3.9, 5.0, 5.9)], (.13, .23))
    en_moss(mb, R, [(-.3, -.3, .50), (.34, .22, .51), (-.1, .42, .52), (.42, -.22, .3)], (.09, .16))
    en_tufts(mb, R, ((-.9, -.55, 0), (.7, -.65, 0), (.95, .35, 0), (-.85, .5, 0), (-.2, -.82, 0), (.15, .85, 0)), 1.15)
    en_sprig(mb, R, (.6, -.55, 0), (.2, -.3, 1), .55)
    return mb, [((-.56, -.56, -.3), (.56, .56, .54), 'rot', 0)]


def mountain_log_roots(_):
    """Tronco abbattuto con il ceppo di radici in aria (a -X) e la punta spezzata (a +X)."""
    mb = MB(); S, R = el_rng('mountain_log_roots')
    P_ = [(-1.35, .02, .62), (-.45, -.03, .47), (.6, .02, .33), (1.75, 0, .27)]
    en_bark(mb, S, P_, [.42, .36, .32, .30], '#8E7052', .42, 9, L3(22, 12, 7), L3(16, 8, 4), .3)
    en_splint(mb, R, (1.75, 0, .27), (1, 0, -.02), .30)
    base = Vector((-1.35, .02, .62))
    es_block(mb, S, (-1.42, .02, .6), (.34, .74, .72), '#6E5440', 0, .22, .14)
    for i in range(16):                                                                        # zolla di radici: a raggiera, contorte
        a = 6.2832*i/16+S.uniform(-.18, .18); l = S.uniform(.62, 1.05); v = Vector((0, math.cos(a), math.sin(a)))
        m = base+Vector((-S.uniform(.12, .42), 0, 0))+v*l*.55+Vector((0, S.uniform(-.14, .14), S.uniform(-.14, .14)))
        e = base+Vector((-S.uniform(.2, .75), 0, 0))+v*l+Vector((0, S.uniform(-.2, .2), S.uniform(-.2, .2)))
        e.z = max(-.08, e.z); m.z = max(.03, m.z)
        side = Vector((0, -v.z, v.y))*S.uniform(-.3, .3); tip = e+side+Vector((S.uniform(-.1, .25), 0, S.uniform(-.25, .1))); tip.z = max(-.06, tip.z)          # punta arricciata
        es_tube(mb, en_path([base+v*.12, m, e, tip], L3(6, 4, 2)), [lerp(.12 if i % 2 else .085, .006, (j/L3(6, 4, 2))**.7) for j in range(L3(6, 4, 2)+1)], '#967A58' if i % 3 else '#6E5440', L3(6, 4, 3), jit=.2, seed=i)
        if C.lod < 2 and i % 2 == 0:
            f = m+Vector((-S.uniform(.1, .3), S.uniform(-.3, .3), S.uniform(-.25, .3))); f.z = max(.02, f.z); g_ = f+Vector((-.08, S.uniform(-.2, .2), S.uniform(-.2, .2))); g_.z = max(0, g_.z)
            es_tube(mb, [m, f, g_], [.04, .022, .004], '#8A6E50', L3(4, 3, 3))
    for x, y, s_ in ((-.15, -.22, .42), (.35, .28, .36), (-.9, .3, .4)): en_fern(mb, R, x, y, .55 if x > -.5 else .62, s_)
    for x, y, s_ in ((-.6, -.55, .5), (.9, -.4, .36), (-1.05, .55, .45)): en_fern(mb, R, x, y, 0, s_)
    en_moss(mb, R, [(x, R.uniform(-.14, .14), z) for x, z in ((-1.0, .93), (-.55, .82), (-.1, .73), (.55, .64), (1.1, .59))], (.13, .24))
    en_slates(mb, S, ((-1.55, -.55, .25, .2, .07, 0), (-.85, -.52, .3, .2, .06, -.01), (-1.3, .62, .28, .22, .07, 0), (.1, -.48, .24, .18, .05, 0), (.75, .45, .3, .2, .06, -.01), (1.55, -.35, .2, .17, .05, 0)), .6)
    en_tufts(mb, R, ((-1.75, -.3, 0), (-.3, -.55, 0), (.45, -.45, 0), (1.3, .42, 0), (-.5, .5, 0), (1.95, .2, 0), (-2.0, .35, 0)), 1.1)
    for _ in range(en_k(14, 3)):
        x = R.uniform(.4, 1.3); a = R.uniform(.05, .65); q = lerp(.34, .31, x-.4)*1.06; en_leaf(mb, (x, -q*math.cos(a), lerp(.35, .29, x-.4)+q*math.sin(a)), (0, -math.cos(a), math.sin(a)), .045*L3(1, 1.3, 1.8), '#C8481F', 1., R.uniform(0, 6.28))
    return mb, [((-1.8, -.6, -.2), (-1.15, .6, 1.3), 'rot', 0), ((-1.15, -.36, -.2), (.4, .36, .8), 'rot', 0), ((.4, -.3, -.2), (1.85, .3, .6), 'rot', 0)]


def mountain_log_arch(_):
    """Tronco spezzato e inarcato, appoggiato ai due capi su lastre, con germogli dal dorso."""
    mb = MB(); S, R = el_rng('mountain_log_arch')
    P_ = [(-1.55, 0, .22), (-.75, -.02, .55), (.15, 0, .7), (1.0, .02, .48), (1.85, 0, .05)]
    Q = en_bark(mb, S, P_, [.27, .27, .25, .23, .17], '#96785A', .45, 8, L3(22, 12, 7), L3(28, 14, 6), .35)
    en_splint(mb, R, (-1.53, 0, .23), (-1, 0, -.42), .27)
    es_add(mb, [(-1.4, -.2, .44), (-1.55, -.12, .5), (-1.86, -.14, .27), (-1.45, -.25, .34)], [(0, 1, 2), (0, 2, 3), (1, 3, 2)], '#D8A868')
    for p, d, s_ in (((-.8, 0, .76), (-.3, 0, 1), .72), ((1.05, .02, .65), (.25, -.1, 1), .66), ((1.6, -.02, .28), (.5, -.3, .8), .42)):
        en_sprig(mb, R, p, d, s_)
    es_tube(mb, [(.35, .05, .85), (.45, .15, 1.0), (.62, .2, 1.03)], [.07, .045, .025], '#8A6C50', L3(7, 5, 4))
    en_moss(mb, R, [(x, R.uniform(-.1, .1), z) for x, z in ((-1.15, .67), (-.4, .87), (-.05, .92), (.65, .82), (1.3, .54))], (.11, .21))
    en_slates(mb, S, ((-1.45, .05, .42, .34, .08, -.03), (-.9, -.34, .28, .22, .06, -.01), (1.7, .02, .45, .36, .09, -.04), (2.15, -.25, .24, .2, .06, 0), (1.25, .35, .25, .2, .055, 0), (-1.9, -.3, .2, .16, .05, 0)), .7)
    en_fern(mb, R, 1.45, .32, .04, .4); en_fern(mb, R, -1.2, .35, .04, .42)
    en_tufts(mb, R, ((-1.85, .2, 0), (-1.0, .4, 0), (1.3, -.38, 0), (2.1, .25, 0), (-.6, -.4, 0), (.3, .3, 0)), 1.05)
    return mb, [((-1.75, -.28, -.2), (-.65, .28, .75), 'rot', 0), ((-.65, -.26, .4), (.85, .26, .95), 'rot', 0), ((.85, -.25, -.2), (1.95, .25, .65), 'rot', 0)]


# ================================================================ tavola 138
def mountain_cloud_shrub(_):
    """Arbusto potato a nuvole: ceppaia contorta, radici in vista e cinque cuscini di foglioline tonde."""
    mb = MB(); S, R = el_rng('mountain_cloud_shrub')
    en_bark(mb, S, [(0, 0, -.05), (-.08, 0, .25), (.07, 0, .5), (-.02, 0, .8), (.02, 0, 1.1)], [.22, .15, .13, .10, .05], '#7A5A40', .1, 4, L3(12, 8, 5), L3(16, 10, 5), 2.)
    for i in range(7):
        a = .9*i+.3; d = Vector((math.cos(a), math.sin(a), 0)); l = S.uniform(.42, .62)
        en_bark(mb, S, [(0, 0, .28), d*l*.45+Vector((0, 0, .11)), d*l+Vector((0, 0, .03))], [.09, .065, .02], '#7A5A40', 0., 3, L3(6, 5, 3), L3(6, 4, 2), .8)
    pads = (((-.02, .02, 1.36), .46, .42, .32), ((-.58, -.05, .9), .38, .34, .24), ((.58, .0, .98), .40, .36, .25), ((.14, -.3, .72), .3, .27, .19), ((-.2, .36, 1.02), .36, .3, .22))
    for i, (p, a, b, c) in enumerate(pads):
        s_ = Vector((0, 0, .3+.12*(i % 3)))
        es_tube(mb, [s_, s_.lerp(Vector(p), .55)-Vector((0, 0, .04)), Vector(p)-Vector((0, 0, c*.25))], [.075, .05, .028], '#70523A', L3(7, 5, 3), jit=.2, seed=i)
        en_pad(mb, R, p, a, b, c, round(1380*a*b))
    en_slates(mb, S, ((0, 0, .5, .42, .05, -.02), (.42, -.28, .2, .16, .045, -.01), (-.4, .26, .22, .18, .045, -.01)), 0)
    en_moss(mb, R, [(-.25, -.2, .03), (.22, .15, .03), (.3, -.2, .03), (-.3, .18, .03)], (.15, .24))
    en_tufts(mb, R, ((-.55, -.25, 0), (.55, .25, 0), (.25, -.5, 0), (-.35, .42, 0)), .8)
    return mb, [((-.16, -.16, -.2), (.16, .16, .9), 'rot', 0)]


def mountain_mound_shrub(_):
    """Arbusto basso a cuscino, fitto, con pochi fiorellini bianchi."""
    mb = MB(); S, R = el_rng('mountain_mound_shrub')
    pads = (((0, 0, .24), .5, .44, .38), ((-.46, .02, .18), .36, .33, .29), ((.46, -.02, .17), .38, .32, .28), ((.12, .3, .2), .36, .3, .30), ((-.18, -.3, .13), .3, .27, .24), ((.3, -.24, .11), .26, .24, .2))
    for p, a, b, c in pads: en_pad(mb, R, p, a, b, c, round(1600*a*b))
    for x, y, z in ((-.62, -.2, .34), (-.44, -.24, .40), (-.55, -.28, .25), (.1, -.42, .42), (.5, .05, .46), (-.02, .02, .65), (.22, -.12, .60)):
        en_flower(mb, R, (x, y, z+.02), (x*.4, y*.6-.3, 1), .052*L3(1, 1.2, 1.7), EN_WHITE[0])
    for i in range(6):
        a = 1.05*i+.4; es_tube(mb, [(0, 0, -.05), (math.cos(a)*.2, math.sin(a)*.2, .06), (math.cos(a)*.42, math.sin(a)*.38, .14)], [.045, .03, .012], '#6E5038', L3(5, 4, 3))
    en_tufts(mb, R, ((-.85, -.1, 0), (.85, .1, 0), (.1, -.62, 0), (-.3, .52, 0), (.6, -.35, 0)), .7)
    return mb, []


def mountain_rock_blooms(_):
    """Scaglie di ardesia aperte a coppa con fiori bianchi e vermigli, foglie tonde e una cascata di piantine grasse."""
    mb = MB(); S, R = el_rng('mountain_rock_blooms')
    for x, y, sx, sy, sz, rz_, ry in ((-.5, -.02, .42, .5, .62, 15, -20), (.5, .06, .38, .46, .82, -18, 17), (.02, .3, .72, .3, .56, 4, 0), (-.08, -.28, .62, .28, .3, -8, 3), (.42, -.3, .24, .22, .26, 30, 10), (-.62, .24, .26, .24, .3, -30, -12)):
        el_block(mb, S, (x, y, sz*.42), (sx, sy, sz), rz_, S.choice(EN_SLATE), .2, None, 0, ry)
    es_block(mb, S, (0, .01, .25), (.6, .4, .36), '#62543A', 0, .14, .08)
    heads = ((-.36, -.14, .76, EN_WHITE[0], .125), (-.08, -.24, .60, EN_WHITE[0], .13), (-.1, .06, .92, EN_WHITE[1], .13), (.2, .0, .78, '#E8522A', .12), (.22, -.27, .55, '#E0401F', .115), (.02, .18, .86, '#EE6A34', .09), (-.3, .12, .80, EN_WHITE[0], .09))
    for x, y, z, col, r in heads:
        es_tube(mb, [(x*.6, y*.5, .4), (x*.9, y*.9, z-.12), (x, y, z-.015)], [.014, .011, .008], '#4E7A34', L3(5, 3, 3), caps=False)
        en_flower(mb, R, (x, y, z), (x*.7, y-.45, .9), r*L3(1.08, 1.12, 1.25), col, full=True)
    for _ in range(en_k(260, 30, .35, .12)):
        d = en_dir(R, 0, 1.); p = Vector((d.x*.44, d.y*.32-.03, .42+d.z*.34))
        en_leaf(mb, p, d+Vector((0, -.2, .5)), R.uniform(.045, .075)*L3(1, 1.5, 2.3), R.choice(EN_LEAF), R.uniform(.8, 1.1), R.uniform(0, 6.28), .75)
    for x, z in ((.3, .52), (.36, .4), (.3, .29), (.38, .17), (.33, .06)):                              # rosette grasse che scendono
        for i in range(en_k(11, 4, .55, .4)):
            a = 6.28*i/11+R.uniform(-.2, .2); v = Vector((math.cos(a), -.6, math.sin(a))).normalized()
            en_leaf(mb, Vector((x, -.34-.1*(1-z), z))+Vector((math.cos(a)*.045, 0, math.sin(a)*.045)), v+Vector((0, -1.4, .3)), .04*L3(1, 1.3, 1.8), '#86C25A' if i % 2 else '#5E9E46', 1.05, R.uniform(0, 6.28), .85)
    for x, y, z in ((-.2, .1, .5), (.12, -.1, .52), (.0, .2, .55)):
        for _ in range(L3(6, 3, 1)): lam(mb, Vector((x, y, z)), en_dir(R, .4, 1.), R.uniform(.22, .34), .032*L3(1, 1.4, 2.4), tuple(hx('#57923A')), 1.)
    en_tufts(mb, R, ((-.75, -.2, 0), (.72, -.2, 0), (.1, -.52, 0), (-.4, .5, 0), (.5, .45, 0)), .75)
    return mb, []


def en_reed(mb, R, base, az, h, out, w, col):
    """Foglia lunga arcuata: nastro affusolato a due falde di colore."""
    base = Vector(base); d = Vector((math.cos(az), math.sin(az), 0)); s_ = Vector((-d.y, d.x, 0)); m = L3(6, 3, 2); c = hx(col)
    P_ = [base+d*out*t**1.6+Vector((0, 0, h*(1.55*t-.72*t*t)/.84)) for t in (i/m for i in range(m+1))]
    vs = [p+s_*sg*w*(1-(i/m)**1.7)*.5 for i, p in enumerate(P_[:-1]) for sg in (-1, 1)]+[P_[-1]]
    cs = [tuple(q*(.62+.62*(i/m))*(1.08 if sg > 0 else .9) for q in c) for i in range(m) for sg in (-1, 1)]+[tuple(q*1.3 for q in c)]
    F = [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(m-1)]+[(2*m-2, 2*m-1, 2*m)]
    o = getattr(mb, 't', None); mb.t = None; mb.add(vs, F, [uv(PLASTER, .5, .5)]*len(vs), cs, mat=2, smooth=False); mb.t = o


def mountain_plume_grass(_):
    """Cespo di erba alta dalle foglie arcuate, con pennacchi color crema."""
    mb = MB(); S, R = el_rng('mountain_plume_grass')
    for i in range(en_k(190, 30, .45, .18)):
        a = R.uniform(0, 6.28); q = R.random()**.6; h = R.uniform(.45, 1.15)*(1.1-.3*q)
        en_reed(mb, R, (math.cos(a)*q*.22, math.sin(a)*q*.2, -.06), a+R.uniform(-.4, .4), h, R.uniform(.1, .42)+q*.45, R.uniform(.036, .062)*L3(1, 1.8, 3.6), R.choice(('#8CC240', '#AAD24C', '#6CA036', '#CCD862')))
    for i in range(9):
        a = 6.28*i/9+S.uniform(-.3, .3); out = S.uniform(.15, .65); h = S.uniform(1.25, 1.65)
        d = Vector((math.cos(a), math.sin(a), 0)); P_ = [d*out*t*t+Vector((0, 0, h*t)) for t in (0, .35, .7, 1.)]
        es_tube(mb, P_, [.014, .011, .009, .005], '#D2C068', L3(4, 3, 3), caps=False)
        e = P_[-1]; ax = (P_[-1]-P_[-2]).normalized(); ax = (ax+d*.45-Vector((0, 0, .15))).normalized()
        for k in range(en_k(30, 7, .45, .24)):
            t = R.random(); v = (ax+en_dir(R, -.6, .9)*.55).normalized()
            lam(mb, e-ax*.04+ax*t*.3, v, R.uniform(.09, .17)*(1-.45*t)*L3(1, 1.3, 1.9), .024*L3(1, 1.9, 3.), tuple(hx(R.choice(('#F6E29A', '#FFF0BC', '#E6C878')))), 1.)
    en_tufts(mb, R, [(math.cos(a)*.3, math.sin(a)*.27, 0) for a in (0, 1.05, 2.1, 3.14, 4.2, 5.25)], 1.4)
    return mb, []


def mountain_toadstools(_):
    """Famiglia di funghi (cappelli vermigli e un gruppo chiaro) su muschio e scaglie di ardesia."""
    mb = MB(); S, R = el_rng('mountain_toadstools')
    for x, y, h, r, col, tl in ((-.24, .05, .52, .29, '#CC4424', -5), (-.5, -.14, .22, .17, '#C63A20', -16), (.02, -.17, .26, .15, '#CC4C26', 12), (.36, .14, .46, .22, '#F0E4CC', 7), (.58, -.02, .28, .15, '#E8DCC4', 18), (.3, -.18, .18, .11, '#F0E6D0', -8), (.14, .22, .30, .11, '#EADFC8', -3), (.66, -.24, .12, .09, '#C8421F', 14)):
        en_mushroom(mb, R, x, y, .03, h, r, col, tl)
    en_moss(mb, R, [(x, y, -.01) for x, y in ((-.3, -.05), (.3, .0), (-.02, .12), (-.55, .1), (.55, .14), (.02, -.3), (.45, -.25), (-.35, -.28))], (.17, .26))
    en_ring_slates(mb, S, 10, .72, .45, (.09, .16), .045, .3)
    en_tufts(mb, R, ((-.68, .06, 0), (-.12, -.36, 0), (.55, .28, 0), (.78, -.04, 0), (-.34, .34, 0), (.14, -.36, 0)), .6)
    return mb, []


EIGHT_GREEN = {f.__name__: f for f in (mountain_blossom_tree, mountain_stump_sapling, mountain_stump_fern, mountain_log_roots, mountain_log_arch,
                                       mountain_cloud_shrub, mountain_mound_shrub, mountain_rock_blooms, mountain_plume_grass, mountain_toadstools)}
