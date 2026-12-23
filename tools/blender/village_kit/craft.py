# Mestiere: pietre sbozzate una per una, angolate a denti alterni, intonaco con rappezzi e colature, vani veri per porte e finestre.
# Si carica dopo wear.py e ne sostituisce le primitive. I vani si tagliano alla fine, in finish(): prima si costruisce tutto, poi si buca.
_stone, _w_door, _w_win, _w_arch, _w_round, _w_plaster, _w_ivy, _w_cloth, _w_drum = stone, door, win, arch_win, round_win, plaster_wall, ivy_leaf, cloth, drum
import numpy as np
HOLES, COATS_, SKIP = [], [], []
CLAN = ((1, .97, .90), (1.03, .95, .84), (.90, .93, .96), (1.04, .90, .80), (.84, .82, .80), (.95, .97, .86), (1.08, 1.05, .98))
def stone(mb, R, x0, z0, w, h, d=.12, y=0, gap=.003, warp=None):
    """Pietra spaccata: contorno di quattro lati quasi dritti con angoli rotti a misure diverse, faccia a piani, bordo consumato piu' chiaro."""
    if C.lod == 2 or w < .09 or h < .07: return _stone(mb, R, x0, z0, w, h, d, y, gap, warp)
    mu = _Mute(); mu.M = mb.M; _stone(mu, R, x0, z0, w, h, d, y, gap, warp); W = own(mb, x0, z0, w, h); r = W.choice(STONES); m = min(w, h); cx, cz = x0+w/2, z0+h/2; a, b = w/2-gap-.002, h/2-gap-.002; near = C.lod == 0
    k_ = W.choice(CLAN); e = W.choice((W.uniform(.62, .82), W.uniform(.76, 1.0), W.uniform(.76, 1.0))); base = tuple(e*q for q in k_); big = W.randrange(4) if W.random() < .45 else -1; O = []
    P_ = [(sx*a+W.uniform(-.06, .03)*m*sx, sz*b+W.uniform(-.07, .03)*m*sz) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for i in range(4):
        (x, z), (xp, zp), (xn, zn) = P_[i], P_[i-1], P_[(i+1) % 4]; lp, ln = math.hypot(xp-x, zp-z), math.hypot(xn-x, zn-z)
        k1, k2 = [m*(W.uniform(.26, .46) if i == big else W.choice((W.uniform(.05, .12), W.uniform(.10, .24)))) for _ in (0, 1)]
        O.append((x+(xp-x)*min(.45, k1/lp), z+(zp-z)*min(.45, k1/lp)))
        if near and max(k1, k2) > .13*m: O.append((x+(xp-x)*.24*k1/lp+(xn-x)*.24*k2/ln, z+(zp-z)*.24*k1/lp+(zn-z)*.24*k2/ln))
        O.append((x+(xn-x)*min(.45, k2/ln), z+(zn-z)*min(.45, k2/ln)))
        if near and ln > .42 and W.random() < .7: t = W.uniform(.38, .62); o = W.uniform(-.075, .02)*m; O.append((lerp(x, xn, t)+(zn-z)/ln*o, lerp(z, zn, t)-(xn-x)/ln*o))
    n = len(O); dd = d*W.uniform(.72, 1.22); tx, tz = W.uniform(-.24, .24), W.uniform(-.26, .14); S_ = max(.52, max(w, h)*1.08); cu, cv = [W.uniform(.5*q/S_+.02, 1-.5*q/S_-.02) if q/S_ < .94 else .5 for q in (w, h)]; fu, fv, ro = W.choice((-1, 1)), W.choice((-1, 1)), W.random() < .5 and w < S_*.9 and h < S_*.9
    if ro: cu, cv = [W.uniform(.5*q/S_+.02, 1-.5*q/S_-.02) for q in (h, w)]
    vs, cs, us = [], [], []
    def pt(X, Z, q, sh, top=1.):
        U, V = (Z, X) if ro else (X, Z); us.append(uv(r, cu+fu*U/S_, cv+fv*V/S_)); yy = -dd*q*(1+tx*X/a+tz*Z/b) if q else 0
        if warp: w_ = (Z/b*(1-2*(gap+.002)/h)+1)/2; X += lerp(warp[2], warp[3], (X/a+1)/2)*(w_-.5)*2; Z += lerp(warp[0](cx+X), warp[1](cx+X), w_)
        vs.append((cx+X, y+yy, cz+Z)); cs.append(tuple(lerp(INK[j], base[j]*top, sh) for j in range(3)))
    for x, z in O: pt(x, z, 0, .16)
    for x, z in O: l = max(.02, math.hypot(x, z)); bv = min(.42*m, W.choice((W.uniform(.008, .02), W.uniform(.02, .05))))/l; pt(x*(1-bv), z*(1-bv), W.uniform(.70, .98), 1., 1.10 if z > -b*.2 else .90)
    F = [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]
    if not near: F.append(tuple(range(n, 2*n)))
    else:                                                                                         # cresta: una o due cime spostate, le facce partono da li'
        lng = w > h*1.35; q_ = [(W.uniform(-.42, -.12)*a, W.uniform(-.35, .35)*b), (W.uniform(.12, .42)*a, W.uniform(-.35, .35)*b)] if lng else [(W.uniform(-.38, .38)*a, W.uniform(-.38, .38)*b)]
        for x, z in q_: pt(x, z, W.uniform(1.0, 1.16), 1., 1.0)
        own_ = [2*n+min(range(len(q_)), key=lambda j: (x-q_[j][0])**2+(z-q_[j][1])**2) for x, z in O]
        for i in range(n):
            j = (i+1) % n; F.append((n+i, n+j, own_[i]))
            if own_[i] != own_[j]: F.append((n+j, own_[j], own_[i]))
    mb.add(vs, F, us, cs, smooth=False)
def quoins(mb, R, w, z0, z1, d=.12, ends=(0, 1), long=.62, short=.36, row=(.24, .42)):
    """Cantonali ammorsati: file uguali sui due lati dello spigolo, lunghe da un lato e corte dall'altro, ogni concio con la sua misura."""
    face = abs((mb.M.to_3x3() @ Vector((1, 0, 0))).x) > .5
    for e in ends:
        c = mb.M @ Vector((w*e, 0, 0)); W = random.Random(repr((round(c.x*4), round(c.y*4), round(z0*4)))); z = z0; i = W.randrange(2)
        while z < z1-.05:
            h = W.uniform(*row); h = z1-z if z1-z-h < .16 else h; q = W.uniform(.8, 1.22); L = (long if (i+face) % 2 else short)*q; x = -.05 if e == 0 else w+.05-L
            stone(mb, R, x, z, L, h, d*W.uniform(.85, 1.3)); z += h; i += 1
# ---------- intonaco
def blot(W, x, z, w, h, n):
    """Contorno libero: ellisse storta con lobi grandi, denti e rientranze, mai due volte uguale."""
    t0 = W.uniform(0, 6.28); lob = [(k, W.uniform(0, a), W.uniform(0, 6.28)) for k, a in ((2, .30), (3, .26), (4, .16), (7, .10), (11, .06))]; O = []; c, s_ = math.cos(W.gauss(0, .5)), 0; ro = W.gauss(0, .45)
    for i in range(n): t = 2*math.pi*i/n; k = 1+sum(a*math.sin(q*t+p) for q, a, p in lob)+W.uniform(-.13, .13)*(C.lod == 0); X, Z = math.cos(t+t0*0)*k*w/2, math.sin(t)*k*h/2; O.append((x+X*math.cos(ro)-Z*math.sin(ro), z+X*math.sin(ro)+Z*math.cos(ro)))
    return O
def scar_(mb, W, surf, x, z, w, h, kind):
    """Intonaco caduto a strati: finitura, arriccio grigio piu' indietro, poi mattoni, pietrame o cannicciato."""
    n = L3(30, 14, 8); O = blot(W, x, z, w, h, n); y0 = surf; o = getattr(mb, 't', None); lev = min(y0(*p) for p in O+[(x, z)]); W2 = [W.uniform(.70, .93) for _ in O]; W2 = [(W2[i-1]+W2[i]+W2[(i+1) % n])/3 for i in range(n)]
    I = [(x+(a-x)*k, z+(b-z)*k) for (a, b), k in zip(O, W2)]; J = [(i, (i+1) % n) for i in range(n)]
    out = [(x+(a-x)*1.10, y0(a, b)-.001, z+(b-z)*1.10) for a, b in O]; lip = [(a, y0(a, b)-.026, b) for a, b in O]; low = [(a+(x-a)*.02, y0(a, b)-.013, b+(z-b)*.02) for a, b in O]; so = [tuple(q for q in soil(mb.M @ Vector(p))) for p in lip]
    P_ = out+lip+low; mb.add(P_, [f for i, j in J for f in ((i, j, n+j, n+i), (n+i, n+j, 2*n+j, 2*n+i))], [uv(PLASTER, tri_wave(p[0]/4), tri_wave(p[2]/2.4)) for p in P_], so+[tuple(1.13*q for q in s_) for s_ in so]+[(.46, .38, .31)]*n, smooth=False)
    mb.t = hx(W.choice(('#B3A58E', '#A89A86', '#BBA98C'))); r1 = [(a+(x-a)*.02, lev-.012, b+(z-b)*.02) for a, b in O]; r2 = [(a, lev-.012, b) for a, b in I]; r3 = [(a, lev-.001, b) for a, b in I]
    mb.add(r1+r2+r3, [f for i, j in J for f in ((i, j, n+j, n+i), (n+i, n+j, 2*n+j, 2*n+i))]+[tuple(range(2*n, 3*n))], [uv(PLASTER, tri_wave(p[0]/2), tri_wave(p[2]/1.3)) for p in r1+r2+r3], [.72]*n+[.92]*n+[(.42, .34, .27)]*n, smooth=False)
    ang = [math.atan2(b-z, a-x) % 6.2832 for a, b in I]; st = min(range(n), key=lambda i: ang[i]); I = I[st:]+I[:st]
    def inside(a, b):
        k = False
        for (xa, za), (xb, zb) in zip(I, I[1:]+I[:1]):
            if (za > b) != (zb > b) and a < (xb-xa)*(b-za)/(zb-za)+xa: k = not k
        return k
    try:
        if kind == 'lath':                                                                        # listelli di legno spaccato
            s_ = W.gauss(0, .03); q = z-h
            while q < z+h:
                xs = [i/24*w*2+x-w for i in range(25)]; k = [v for v in xs if inside(v, q+(v-x)*s_)]
                if len(k) > 2:
                    a, b = k[0]-.02, k[-1]+.02; dz = .034; zz = lambda v: q+(v-x)*s_; mb.t = hx(W.choice(('#A98A64', '#94765A', '#BC9C72')))
                    v = [(a, lev-.012, zz(a)-dz/2), (b, lev-.012, zz(b)-dz/2), (b, lev-.012, zz(b)+dz/2), (a, lev-.012, zz(a)+dz/2)]; mb.add(v+[(p[0], lev, p[2]) for p in v], [(0, 1, 2, 3), (4, 5, 1, 0), (3, 2, 6, 7)], [uv(W.choice(W_PAINT), .1+.4*(i in (1, 2, 5, 6)), .4+.15*(i in (2, 3, 6, 7))) for i in range(8)], [W.uniform(.8, 1.)]*4+[.45]*4, smooth=False)
                q += .062*L3(1, 1.6, 3)
        elif kind == 'stone':
            q = z-h
            while q < z+h:
                hh = W.uniform(.10, .19); v = x-w+W.uniform(-.1, .1)
                while v < x+w:
                    ww = W.uniform(.13, .30)
                    if inside(v+ww*.2, q+hh/2) and inside(v+ww*.8, q+hh/2): mb.t = None; stone(mb, W, v, q, ww, hh, .030, lev+.004)
                    v += ww
                q += hh
        else:
            bw, bh = .225*L3(1, 1.5, 3), .078*L3(1, 1.6, 3); s_ = W.gauss(0, .025); fam = W.choice((('#A9573A', '#B96A48', '#8E4A36', '#C98660'), ('#B4704E', '#A2603F', '#C48A62', '#94503C'), ('#C09264', '#B27C52', '#A5683F', '#D0A778'))); q = z-h; r_ = 0
            while q < z+h:
                v = x-w+(r_ % 2)*bw/2+W.uniform(-.02, .02)
                while v < x+w:
                    zz = q+(v-x)*s_
                    if all(inside(v+c*bw*.30, zz) for c in (-1, 1)) and W.random() > .06: mb.t = hx(W.choice(fam)); brick(mb, v, zz, bw*W.uniform(.86, .95), bh*W.uniform(.78, .9), lev-.001, W.choice((W.uniform(.004, .012), W.uniform(.012, .026))), W.choice(S_PAINT), W.uniform(.70, 1.06))
                    v += bw
                q += bh; r_ += 1
    finally: mb.t = o
def crack(mb, W, surf, x, z, w, h):
    """Crepa che scende a zig zag e si dirama: due bordi, uno scuro e uno chiaro."""
    def run(x, z, dx, dz, L, t):
        pts = [(x, z)]; m = max(3, int(L/.085))
        for _ in range(m): dx, dz = dx*.7+W.uniform(-.7, .7), dz+W.uniform(-.25, .12); l = math.hypot(dx, dz); dx, dz = dx/l, dz/l; pts.append((pts[-1][0]+dx*.085, pts[-1][1]+dz*.085))
        if min(p[0] for p in pts) < .04 or max(p[0] for p in pts) > w-.04 or min(p[1] for p in pts) < z-h: return
        v, c = [], []
        for i, (a, b) in enumerate(pts):
            k = t*(1-(i/m)**1.5)+.0012; y = surf(a, b)-.004; q = pts[min(m, i+1)]; p = pts[max(0, i-1)]; dx_, dz_ = q[0]-p[0], q[1]-p[1]; l = math.hypot(dx_, dz_); nx, nz = -dz_/l, dx_/l; v += [(a-nx*k, y, b-nz*k), (a+nx*k, y, b+nz*k), (a+nx*k*2.2, y, b+nz*k*2.2)]; c += [(.30, .24, .19), (.34, .27, .22), 1.12]
        F = [(3*i+j, 3*i+3+j, 3*i+4+j, 3*i+1+j) for i in range(m) for j in (0, 1)]; mb.add(v, F+[f[::-1] for f in F], [uv(PLASTER, .5, .5)]*len(v), c, smooth=False)
        if t > .003 and m > 5: i = W.randrange(2, m-2); run(*pts[i], W.choice((-1, 1)), -.4, L*.45, t*.6)
    run(x, z, W.uniform(-.5, .5), -1, W.uniform(.7, 1.5), W.uniform(.0022, .0045))
def mend(mb, W, surf, x, z, w, h):
    """Rappezzo: malta di un altro tono, stesa sopra, con il bordo spalmato."""
    n = L3(22, 12, 8); O = blot(W, x, z, w, h, n); o = getattr(mb, 't', None) or (1, 1, 1); g = sum(o)/3; k = W.choice((.35, .5, .65)); mb.t = tuple(lerp(q, g*1.04, k)*W.choice((.90, 1.08)) for q in o)
    try: V = [(a, surf(a, b)-.002, b) for a, b in O]+[(x+(a-x)*.9, surf(a, b)-.013, z+(b-z)*.9) for a, b in O]+[(x, surf(x, z)-.016, z)]; mb.add(V, [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]+[(n+i, n+(i+1) % n, 2*n) for i in range(n)], [uv(PLASTER, tri_wave(p[0]/2.2+.3), tri_wave(p[2]/1.4+.2)) for p in V], [tuple(.80*q for q in soil(mb.M @ Vector(p))) for p in V[:n]]+[soil(mb.M @ Vector(p)) for p in V[n:]], smooth=False)
    finally: mb.t = o if o != (1, 1, 1) else None
def plaster_wall(mb, R, w, h, z0=0, foot=.75, st=None):
    """Parete intonacata: superficie mossa, poi strappi, rappezzi e crepe in posizioni proprie. prune toglie quelli su porte e finestre."""
    st = st or L3(.17, .9, 2.); nx, nz = max(1, round(w/st)), max(1, round(h/st)); sd = R.uniform(0, 50); W = own(mb, w, h, z0); v0 = len(mb.v)
    surf = lambda x, z: (-.03*n3((x+sd, 0, z-z0), 1.3)-.007*n3((x+sd, 3, z-z0), 4.5))*(1 if .01 < x < w-.01 else 0)
    def col(u, v): k = soil(mb.M @ Vector((w*u, 0, z0+h*v)), foot); q = lerp(.5+foot*.5, 1, min(1, v*2.2))*(1-.08*(v > .95)); return tuple(q*a for a in k)
    o_ = _sunny(mb); sheet(mb, lambda u, v: Vector((w*u, surf(w*u, z0+h*v), z0+h*v)), nx, nz, PLASTER, col, lambda u, v: (tri_wave((u*w+sd)/4.), tri_wave((v*h+z0)/2.4))); mb.t = o_; COATS_.append((v0, len(mb.v)))
    if w < 1.1 or h < 1.: return
    low = max(z0, 0); area = w*(z0+h-low); key = repr([round(q*20) for q in mb.M @ Vector((w/2, 0, z0))]); frame = foot > .8; kind = W.choice(('lath', 'lath', 'brick') if frame else ('brick', 'stone', 'stone'))
    def tries(fn, most, tag, size):
        for i in range(most*5):
            a, b = size(); hi = z0+h-b*.6-.05; lo = min(hi, low+b*.6+.06); x = W.choice((a*.62+.05, w-a*.62-.05)) if i % 2 == 0 else W.uniform(a*.6, max(a*.61, w-a*.6)); z = lerp(lo, hi, W.choice((W.uniform(0, .35), W.random())))
            if a*1.2 > w or hi < low or (C.lod == 2 and a*b < .35): continue
            v_, f_ = len(mb.v), len(mb.f); fn(x, z, a, b); SCARS.append((mb.M @ Vector((x, 0, z)), a*.66, b*.66, v_, len(mb.v), f_, len(mb.f), key+tag, most))
    tries(lambda x, z, a, b: scar_(mb, W, surf, x, z, a, b, kind), 1+(area > 7)+(area > 14), 's', lambda: W.choice(((W.uniform(.5, 1.15), W.uniform(.35, .6)), (W.uniform(.35, .55), W.uniform(.6, 1.2)), (W.uniform(.25, .4), W.uniform(.2, .35)))))
    if C.lod < 2: tries(lambda x, z, a, b: mend(mb, W, surf, x, z, a, b), 1+(area > 9), 's', lambda: (W.uniform(.35, .9), W.uniform(.3, .8)))
    if C.lod == 0:
        for i in range(1+int(area/5)):
            x, z = W.uniform(.2, w-.2), low+(z0+h-low)*W.uniform(.45, .97); v_, f_ = len(mb.v), len(mb.f); crack(mb, W, surf, x, z, w, z-low-.05)
            if len(mb.f) > f_: SCARS.append((mb.M @ Vector((x, 0, z-.35)), .22, .4, v_, len(mb.v), f_, len(mb.f)))
# ---------- vani: porte e finestre scavate nel muro
def hole(mb, poly, depth, f0, drop):
    """Annota un vano: contorno convesso (x, z) antiorario, facce proprie da f0 in poi, quote y dei fondali piatti da togliere."""
    HOLES.append({'I': mb.M.inverted(), 'M': mb.M.copy(), 'P': poly, 'f0': f0, 'f1': len(mb.f), 'drop': drop, 'd': depth})
def tube(mb, poly, ys, cols, r=PLASTER):
    n = len(poly); vs = [(x, y, z) for y in ys for x, z in poly]; F = [(k*n+i, k*n+(i+1) % n, (k+1)*n+(i+1) % n, (k+1)*n+i) for k in range(len(ys)-1) for i in range(n)]; per = [0]
    for a, b in zip(poly, poly[1:]+poly[:1]): per.append(per[-1]+math.hypot(b[0]-a[0], b[1]-a[1]))
    mb.add(vs, F, [uv(r, tri_wave(per[i]/2.5), tri_wave(y/1.5+.1)) for y in ys for i in range(n)], [c for c in cols for _ in range(n)], smooth=False)
def room(mb, R, poly, w, h, warm):
    """Ingresso visibile a porta aperta: spalle di muro, pavimento di assi, parete di fondo in penombra e una luce bassa di focolare."""
    W = own(mb, w, h); g = '#8C6A48' if warm else '#75695C'; D = 1.05
    with tint(mb, '#A3937C'): tube(mb, poly, (-.012, .34), (.80, .50))
    X, H = w/2+.24, h+.12; box = [(-X, .02), (X, .02), (X, H), (-X, H)]
    with tint(mb, g):
        tube(mb, box, (.34, .66, D), (.52, .40, .26)); quad(mb, [(-X, D, .02), (X, D, .02), (X, D, H), (-X, D, H)], PLASTER, .24)
        mb.add([(0, D-.004, .35)]+[(X*.95*math.cos(t), D-.004, max(.03, .35+H*.62*math.sin(t))) for t in (2*math.pi*i/14 for i in range(14))], [(0, 1+i, 1+(i+1) % 14) for i in range(14)], [uv(PLASTER, .3+.01*i, .4) for i in range(15)], [(.95, .60, .30) if warm else (.44, .40, .36)]+[.24]*14)
    with tint(mb, '#7C634B'): [plank(mb, R, (0, .06+(i+.5)*.17, .012), (2*X, .16, .03)) for i in range(6)]
    o = getattr(mb, 't', None); s_ = W.choice((-1, 1)); n0 = len(mb.v)
    with put(mb, s_*(X-.30), D-.30, .02): barrel(mb, R, .20, .55) if W.random() < .5 else crate(mb, R, .42, .36)
    with put(mb, -s_*(X-.45), D-.09, 1.25): plank(mb, R, (0, 0, 0), (.7, .16, .035)); [merge(mb, pot(R, .42), -.22+.22*i, 0, .02) for i in range(3)]
    for i in range(n0, len(mb.v)): mb.c[i] = tuple(q*k for q, k in zip(mb.c[i], (.52, .40, .30) if warm else (.40, .37, .35)))
def door(mb, R, w=1.1, h=2.1, arch=True, col=None, stones=True, step=True, open_=False):
    f0 = len(mb.f); _w_door(mb, R, w, h, arch, col, stones, step, open_)
    if C.lod: return
    r = w/2; n = 10; poly = [(-r, .012), (r, .012)]+([(r*math.cos(math.pi*i/n), h-r+r*math.sin(math.pi*i/n)) for i in range(n+1)] if arch else [(r, h), (-r, h)])
    room(mb, random.Random(5), poly, w, h, own(mb, 3).random() < .6); hole(mb, poly, 1.05, f0, (-.010, -.006))
    if arch:
        lf = DOORS[-1][0]                                                                         # le assi seguono l'arco invece di finire a gradini
        for i, v in enumerate(lf.v):
            if v.z > h-r-.04: lf.v[i] = Vector((v.x, v.y, h-r+math.sqrt(max(0, r*r-(v.x-r)**2))-.015))
def sash(mb, R, poly, w, h, lit, frame, z0=0., y=.075):
    """Vetrata: spalle del vano, telaio interno, vetri piccoli ognuno con la sua inclinazione e il suo tono, tenda o oggetti sul davanzale."""
    W = own(mb, w, h, z0); xs = [p[0] for p in poly]; zs = [p[1] for p in poly]; X0, X1, Z0, Z1 = min(xs), max(xs), min(zs), max(zs); nx, nz = max(2, round((X1-X0)/.22)), max(2, round((Z1-Z0)/.25)); nx += nx % 2
    with tint(mb, '#8D7F6C'): tube(mb, poly, (-.02, y+.01), (.62, .40))
    warm = hx('#F2B04E') if lit else hx('#7F98A2'); o = getattr(mb, 't', None); mb.t = None; dead = (W.randrange(nx), W.randrange(nz)) if W.random() < .35 else None; cur = W.choice(('l', 'r', 'lr', '', '')); glow = (W.uniform(.3, .7), W.uniform(.10, .35)); rc = W.choice(('#A4493C', '#5E7F78', '#C9A25A', '#7D5670'))
    keep = lambda x, z: all((b[0]-a[0])*(z-a[1])-(b[1]-a[1])*(x-a[0]) > -1e-6 for a, b in zip(poly, poly[1:]+poly[:1]))
    try:
        for i in range(nx):
            for j in range(nz):
                q = [(lerp(X0, X1, (i+a)/nx), lerp(Z0, Z1, (j+b)/nz)) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]
                if not keep(*[sum(p[k] for p in q)/4 for k in (0, 1)]) and not any(keep(*p) for p in q): continue
                t = [W.gauss(0, .006) for _ in range(3)]; e = W.uniform(.84, 1.10); cs, us = [], []
                for k, (x, z) in enumerate(q):
                    u, v = (x-X0)/(X1-X0), (z-Z0)/(Z1-Z0); g = math.exp(-((u-glow[0])**2*3.2+(v-glow[1])**2*2.4)); c = tuple(min(1.25, e*lerp(p, q, g)) for p, q in zip((.60, .19, .03), (1.12, .62, .17))) if lit else tuple(a*e*lerp(.42, 1.15, max(0, min(1, v*.8+.35*n3((u*2, v*2, W.random()*0+w), 1.6))))for a in warm); cs.append(c); us.append(min(1, max(0, g*1.05+(e-.97)*1.2)))
                if (i, j) == dead: mb.t = hx('#B7A47E'); mb.add([(x, y-.012, z) for x, z in q], [(0, 1, 2, 3)], [uv(PLASTER, .2+.1*k, .5) for k in range(4)], [.8]*4, smooth=False); mb.t = None; continue
                mb.add([(x, y+t[0]*(k in (1, 2))+t[1]*(k > 1), z) for k, (x, z) in enumerate(q)], [(0, 1, 2, 3)], [uv(LITC, q_, .5) for q_ in us] if lit else [uv(PLASTER, .4+.02*(k in (1, 2)), .4+.02*(k > 1)) for k in range(4)], cs, smooth=False)
        if cur:                                                                                   # tende raccolte
            for sd in cur:
                m = 6; e = X0 if sd == 'l' else X1; s_ = 1 if sd == 'l' else -1; f = lambda u, v: (e+s_*(u*(X1-X0)*(.40-.24*math.sin(math.pi*min(1, (1-v)*1.25))*.9)), y-.018-.008*math.cos(u*m*math.pi), lerp(Z0+(Z1-Z0)*.05, Z1, v)); mb.t = hx(rc)
                vs = [f(i/m, j/4) for i in range(m+1) for j in range(5)]; F = [(i*5+j, (i+1)*5+j, (i+1)*5+j+1, i*5+j+1) for i in range(m) for j in range(4)]; mb.add(vs, F if s_ > 0 else [q[::-1] for q in F], [uv(PLASTER, .1*i, .2*j) for i in range(m+1) for j in range(5)], [(.62, .52, .42) if (i % 2) else (.95, .80, .62) for i in range(m+1) for j in range(5)])
        mb.t = None
        with tint(mb, frame):
            for i in range(1, nx): x = lerp(X0, X1, i/nx); t = [z for z in (Z0+(Z1-Z0)*k/24 for k in range(25)) if keep(x, z)]; (plank(mb, R, (x, y-.026, (t[0]+t[-1])/2), (.022 if i != nx//2 else .045, .03, t[-1]-t[0]), long=2, bev=.004) if len(t) > 2 else None)
            for j in range(1, nz): z = lerp(Z0, Z1, j/nz); t = [x for x in (X0+(X1-X0)*k/24 for k in range(25)) if keep(x, z)]; (plank(mb, R, ((t[0]+t[-1])/2, y-.026, z), (t[-1]-t[0], .03, .022), bev=.004) if len(t) > 2 else None)
    finally: mb.t = o
def win(mb, R, w=.7, h=.8, arch=False, shutters=None, box=False, frame='#8A6A4C', lit=False):
    f0 = len(mb.f); _w_win(mb, R, w, h, arch, shutters, box, frame, lit)
    if C.lod: return
    poly = [(-w/2, .01), (w/2, .01), (w/2, h), (-w/2, h)]; sash(mb, random.Random(7), poly, w, h, lit, frame)
    if box: posy(mb, own(mb, 5), w)
    hole(mb, poly, .1, f0, (-.02,))
def arch_win(mb, R, w=.55, h=1.2, lit=True, frame='#8A6A4C', surround=True, pointed=False, st='#D9CBB0'):
    f0 = len(mb.f); _w_arch(mb, R, w, h, lit, frame, surround, pointed, st)
    if C.lod: return
    r = w/2; n = 8; poly = [(-r, 0), (r, 0)]+[(r*math.cos(math.pi*i/n), h-r+r*math.sin(math.pi*i/n)*(1.7 if pointed else 1)) for i in range(n+1)]; sash(mb, random.Random(7), poly, w, h, lit, frame); hole(mb, poly, .1, f0, (-.03,))
def round_win(mb, R, r=.36):
    f0 = len(mb.f); _w_round(mb, R, r)
    if C.lod: return
    poly = [(r*math.cos(2*math.pi*i/12), r*math.sin(2*math.pi*i/12)) for i in range(12)]; sash(mb, random.Random(7), poly, 2*r, 2*r, False, '#6E5238', -r); hole(mb, poly, .1, f0, (-.03,))
def cloth(mb, *a, **k): f0 = len(mb.f); _w_cloth(mb, *a, **k); SKIP.append((f0, len(mb.f)))
def rounded(p, k=4):
    """Profilo per lathe [(raggio, quota, colore)] ammorbidito con una spline: niente sagome a segmenti."""
    if C.lod: return p
    q = [p[0]]+list(p)+[p[-1]]; o = []
    for i in range(1, len(q)-2):
        for j in range(k): t = j/k; a, b, c, d = q[i-1:i+3]; o.append(tuple(max(0, .5*(2*b[m]+(c[m]-a[m])*t+(2*a[m]-5*b[m]+4*c[m]-d[m])*t*t+(3*b[m]-a[m]-3*c[m]+d[m])*t**3)) if m != 1 else .5*(2*b[m]+(c[m]-a[m])*t+(2*a[m]-5*b[m]+4*c[m]-d[m])*t*t+(3*b[m]-a[m]-3*c[m]+d[m])*t**3) for m in range(3)))
    return o+[tuple(p[-1])]
def niche(mb, R, w, h, D=.45, col='#8C6A48', arch=True, fire=False):
    """Vano vero in un muro o in un forno (muro a y = 0): spalle, fondo e, se fire, brace che schiarisce le pareti dal basso."""
    f0 = len(mb.f); r = w/2; n = L3(10, 6, 4); poly = [(-r, 0), (r, 0)]+([(r*math.cos(math.pi*i/n), h-r+r*math.sin(math.pi*i/n)) for i in range(n+1)] if arch else [(r, h), (-r, h)])
    if C.lod: quad(mb, [(x, -.09, z) for x, z in poly], PLASTER, .12, [(.4+x*.05, .4+z*.05) for x, z in poly]) if len(poly) == 4 else mb.add([(x, -.09, z) for x, z in poly], [tuple(range(len(poly)))], [uv(PLASTER, .4+x*.05, .4+z*.05) for x, z in poly], [.12]*len(poly), smooth=False); return
    ys = (-.02, .16, D); k = len(poly); vs = [(x, y, z) for y in ys for x, z in poly]; hot = lambda z, y: (tuple(q*lerp(1., .18, min(1, z/h))*(.6 if y < 0 else 1) for q in (1.5, .72, .30)) if fire else (lerp(.62, .34, max(0, y)/D),)*3); per = [math.hypot(x, z) for x, z in poly]
    with tint(mb, col):
        mb.add(vs, [(j*k+i, j*k+(i+1) % k, (j+1)*k+(i+1) % k, (j+1)*k+i) for j in range(2) for i in range(k)], [uv(PLASTER, tri_wave(per[i]/2), .2+y*.4) for y in ys for i in range(k)], [hot(z, y) for y in ys for x, z in poly], smooth=False)
        mb.add([(x, D, z) for x, z in poly], [tuple(range(k))], [uv(PLASTER, .5+x*.3, .3+z*.3) for x, z in poly], [hot(z, D) for x, z in poly], smooth=False)
    hole(mb, poly, D, f0, ())
@contextmanager
def fired(on):
    """Le pietre posate qui dentro prendono la cella accesa: tizzoni che fanno luce."""
    global STONES
    o = STONES; STONES = [LITC]*len(o) if on else o
    try: yield
    finally: STONES = o
def embers(mb, R, x, y, z, w, d, n=16, flame=.30):
    """Letto di braci: carboni scuri, tizzoni accesi e lingue di fuoco a lama."""
    for i in range(L3(n, n//2, n//4)):
        a, r = R.uniform(0, 6.3), math.sqrt(R.random()); hot = R.random() < .55
        with tint(mb, '#FF5A12' if hot else '#2B2422'), fired(hot): s_ = R.uniform(.045, .085); chunk(mb, R, (x+math.cos(a)*r*w/2, y+math.sin(a)*r*d/2, z+s_*.4+(.03 if hot else 0)), (s_*1.3, s_, s_), False, False)
    if not flame or C.lod: return
    for i in range(7):
        px, py, h, b, k = x+R.uniform(-.3, .3)*w, y+R.uniform(-.2, .3)*d, flame*R.uniform(.55, 1.1), R.uniform(.05, .09), R.uniform(-.06, .06); L_ = [(-b, 0), (-b*.95, .3), (-b*.35+k*.5, .7), (k, 1.), (b*.5+k*.5, .62), (b, .28), (b*.8, 0)]
        for sg in (0, 1): mb.t = None; mb.add([(px+a, py-.004*sg, z+c*h) for a, c in L_], [tuple(range(7))[::-1] if sg else tuple(range(7))], [uv(LITC, 1-.75*c, .5) for a, c in L_], [tuple(lerp(p, q, c**.7) for p, q in zip((1., .82, .30), (1., .26, .05))) for a, c in L_], smooth=False)
def depth_room(mb, R, X, H, D, kind, y0=.02):
    """Interno in penombra dietro un portone: pareti di assi con montanti, travi, paglia a terra e il contenuto del mestiere. X e' la mezza larghezza."""
    n0 = len(mb.v); f = lambda y: lerp(.60, .20, max(0, min(1, (y-y0)/(D-y0)))); W = random.Random(repr((X, H, D, kind)))
    if C.lod:
        with tint(mb, '#4A382B'): quad(mb, [(-X, y0+.2, 0), (X, y0+.2, 0), (X, y0+.2, H), (-X, y0+.2, H)], PLASTER, .35)
        return
    with tint(mb, '#9A7A58'):
        for pts, L, ax in (([(-X, D, 0), (-X, D, H), (-X, y0, H), (-X, y0, 0)], D, 'l'), ([(X, y0, H), (X, D, H), (X, D, 0), (X, y0, 0)], D, 'r'), ([(-X, D, H), (X, D, H), (X, y0, H), (-X, y0, H)], X, 't')): quad(mb, pts, W_PAINT[1], .8, [(.1, .1), (.1, .9), (.9, .9), (.9, .1)])
        k = max(5, round(2*X/.24)); [plank(mb, W, (-X+2*X*(i+.5)/k, D-.02, H/2), (2*X/k-.02, .05, H), long=2) for i in range(k)]
        for sg in (-1, 1): log(mb, W, (sg*(X-.06), D*.55, 0), (sg*(X-.06), D*.55, H), .08, wob=.08, seg=2); log(mb, W, (sg*(X-.06), D-.10, 0), (sg*(X-.06), D-.10, H), .08, wob=.08, seg=2)
        log(mb, W, (-X, D*.55, H-.12), (X, D*.55, H-.12), .09, wob=.06)
    with tint(mb, '#A88A58'): quad(mb, [(-X, y0-.02, .015), (X, y0-.02, .015), (X, D, .015), (-X, D, .015)], PLASTER, .8)
    for _ in range(int(X*D*60)): x, y = W.uniform(-X, X)*.95, W.uniform(y0+.05, D-.1); a = W.uniform(0, 6.3); d = Vector((math.cos(a), math.sin(a), 0))*W.uniform(.06, .14); s_ = Vector((-d.y, d.x, 0))*.09; p = Vector((x, y, .022+W.random()*.02)); mb.add([p-d-s_, p+d-s_, p+d+s_, p-d+s_], [(0, 1, 2, 3)], [uv(THATCH, .3, .8)]*4, [W.uniform(.7, 1.2)]*4, smooth=False)
    if kind == 'hay':
        for i, (x, y, z) in enumerate(((-.55, .35, .02), (.20, .30, .02), (-.20, .32, .50), (.72, .34, .02))):
            with put(mb, x*X, D-y, z+.23, W.uniform(-8, 8)), tint(mb, '#D9B860'): sheet(mb, lambda u, v: Vector((.42*math.cos(6.2832*u)*(1+.28*abs(math.sin(12.566*u)))*(1-.10*(2*v-1)**2), .27*math.sin(6.2832*u)*(1+.28*abs(math.sin(12.566*u))), .46*(v-.5))), 16, 3, THATCH, .95, lambda u, v: (tri_wave(u*2), .7+.2*v)); quad(mb, [(-.42, -.27, .23), (.42, -.27, .23), (.42, .27, .23), (-.42, .27, .23)], THATCH, 1., [(.1, .8), (.4, .8), (.4, .95), (.1, .95)])
        sack(mb, W, -X+.38, D*.62); sack(mb, W, -X+.80, D*.66, .9, '#B8A47E')
        with put(mb, X-.45, D*.40, 0): barrel(mb, W, .28, .72)
    elif kind == 'casks':
        for x, z in ((-.62, .42), (.18, .42), (-.22, 1.12)):
            with put(mb, x, D-.72, z, 0, -90): barrel(mb, W, .36, .66)
            with put(mb, x, D-.72, z, 0, 90), tint(mb, '#C08A56'): lathe(mb, [(.30, -.03, .8), (0, -.028, 1.)], WOODS[0], n=12)
        plank(mb, W, (-.2, D-.42, .06), (1.7, .5, .10)); 
        with put(mb, X-.42, D*.5, 0): barrel(mb, W, .24, .55)
    else:                                                                                         # box della stalla: mangiatoia, rastrelliera, secchio
        plank(mb, W, (0, D-.34, .62), (2*X-.1, .05, .30)); plank(mb, W, (0, D-.18, .50), (2*X-.1, .34, .05)); [log(mb, W, (-X+.15+(2*X-.3)*i/8, D-.10, 1.15), (-X+.15+(2*X-.3)*i/8, D-.34, 1.75), .018, seg=1) for i in range(9)]; log(mb, W, (-X, D-.34, 1.75), (X, D-.34, 1.75), .03, wob=.05, seg=2)
        for _ in range(70): blade(mb, W, (W.uniform(-X, X)*.85, D-.24+W.uniform(-.1, .08), W.choice((.72, 1.35))), W.uniform(.2, .42), .03, W.uniform(.4, 1.2), W.uniform(0, 6.28), 1, .9)
    I = mb.M.inverted()
    for i in range(n0, len(mb.v)): mb.c[i] = tuple(q*f((I @ mb.v[i]).y) for q in mb.c[i])
def _sunny(mb): o = getattr(mb, 't', None); mb.t = tuple(q*k for q, k in zip(o or (1, 1, 1), (1.06, .985, .84))); return o
def drum(mb, *a, **k): o = _sunny(mb); _w_drum(mb, *a, **k); mb.t = o
def ivy_leaf(mb, *a, **k): f0 = len(mb.f); _w_ivy(mb, *a, **k); SKIP.append((f0, len(mb.f)))
def posy(mb, W, w):
    """Fiori nella cassetta: tre specie a macchie, foglie sotto."""
    cols = W.sample(('#D9707E', '#F0D27A', '#F3EBDD', '#B65A8C', '#E08A4A', '#8E7CC0'), 2)
    for i in range(int(w*34)):
        x = W.uniform(-w/2, w/2); p = Vector((x, -.24+W.uniform(-.09, .08), .02+W.uniform(-.02, .17))); s_ = W.uniform(.022, .036); a0 = W.random()*6; mb.t = None
        with tint(mb, cols[int((x/w+.5)*2.99) % 2]):
            q = [p+Vector((math.cos(a0+k*1.2566)*s_, -.012*(k % 2), math.sin(a0+k*1.2566)*s_)) for k in range(5)]; mb.add([p+Vector((0, -.016, 0))]+q, [(0, 1+k, 1+(k+1) % 5) for k in range(5)]+[(0, 1+(k+1) % 5, 1+k) for k in range(5)], [uv(PLASTER, .5, .5)]*6, [(1.1, .95, .6)]+[1.]*5, smooth=False)
# ---------- finitura
def minus(P_, K):
    """Poligono convesso P_ [(x, z, attributi)] meno il convesso K: lista di pezzi convessi fuori da K."""
    out = []; rest = P_
    for a, b in zip(K, K[1:]+K[:1]):
        dx, dz = b[0]-a[0], b[1]-a[1]; l = math.hypot(dx, dz)
        if l < 1e-6: continue
        d = [(dx*(p[1]-a[1])-dz*(p[0]-a[0]))/l for p in rest]; I, O = [], []
        for i, p in enumerate(rest):
            j = (i+1) % len(rest); q = rest[j]
            (I if d[i] >= 0 else O).append(p)
            if (d[i] >= 0) != (d[j] >= 0): t = d[i]/(d[i]-d[j]); m = tuple(u+(v-u)*t for u, v in zip(p, q)); I.append(m); O.append(m)
        if len(O) > 2: out.append(O)
        rest = I
        if len(rest) < 3: return out
    return out
def drip(mb):
    """Colature sotto i davanzali e agli spigoli dei vani: scuriscono l'intonaco gia' steso."""
    for (c, hw, hh, X) in OPEN:
        for v0, v1 in COATS_:
            a = mb.v[v0]-c; N_ = Vector((-X.y, X.x, 0))
            if abs(a.dot(N_)) > .4 or (mb.v[v1-1]-c).length > 12: continue
            for i in range(v0, v1):
                p = mb.v[i]-c; s_ = p.dot(X); z = p.z+hh-.1
                if abs(p.dot(N_)) > .3 or abs(s_) > hw+.12 or z > .06 or z < -1.5: continue
                k = max(0, .30+.9*n3((s_*5.5+c.x*3, c.y, 0), 1., 51)+.35*(abs(s_) > hw-.14))*(1+z/1.5)**1.3; k = min(.62, k); mb.c[i] = tuple(q*lerp(1, e, k) for q, e in zip(mb.c[i], (.52, .47, .40)))
def tidy(mb):
    """Toglie facce senza area e vertici rimasti soli."""
    def area(f): a = mb.v[f[0]]; return sum(((mb.v[f[i]]-a).cross(mb.v[f[i+1]]-a) for i in range(1, len(f)-1)), Vector()).length/2
    keep = [i for i, f in enumerate(mb.f) if area(f) > 2e-9]
    for A_ in ('f', 'uv', 'm', 'sm'): L = getattr(mb, A_); setattr(mb, A_, [L[i] for i in keep])
    used = sorted({i for f in mb.f for i in f}); mp = {j: i for i, j in enumerate(used)}; mb.v = [mb.v[j] for j in used]; mb.c = [mb.c[j] for j in used]; mb.f = [[mp[i] for i in f] for f in mb.f]
def finish(mb):
    """Colature, poi prune, poi il taglio dei vani in tutto quello che sta davanti o dentro il muro."""
    if C.lod < 2: drip(mb)
    prune(mb)
    if not HOLES: return
    dead = set(); own_f = [(H['f0'], H['f1']) for H in HOLES]
    for H in HOLES:                                                                               # uno alla volta: i pezzi tagliati da un vano possono incontrare il successivo
        I, K, yr = H['I'], H['P'], H.get('y'); X0, X1, Z0, Z1 = min(p[0] for p in K), max(p[0] for p in K), min(p[1] for p in K), max(p[1] for p in K)
        L = np.array([tuple(v) for v in mb.v]) @ np.array(I.to_3x3()).T+np.array(I.translation); cnt = np.array([len(f) for f in mb.f]); st = np.concatenate(([0], np.cumsum(cnt)[:-1])); Q = L[np.concatenate([np.array(f) for f in mb.f])]
        lo, hi, mid = np.minimum.reduceat(Q, st), np.maximum.reduceat(Q, st), np.add.reduceat(Q[:, 1], st)/cnt
        cut = (hi[:, 0] > X0) & (lo[:, 0] < X1) & (hi[:, 2] > Z0) & (lo[:, 2] < Z1) & (((mid > yr[0]) & (mid < yr[1])) if yr else ((lo[:, 1] >= -.17) & (hi[:, 1] <= .13)))
        for fi in range(H['f0'], H['f1']):                                                        # fondali piatti del vano stesso
            if any(abs(lo[fi, 1]-e) < 2e-4 and abs(hi[fi, 1]-e) < 2e-4 for e in H['drop']): dead.add(fi)
        for fi in np.nonzero(cut)[0].tolist():
            if fi in dead or (mb.m[fi] == 1 and not yr) or any(a <= fi < b for a, b in own_f) or any(a <= fi < b for a, b in SKIP): continue
            f = mb.f[fi]; P_ = [(L[i, 0], L[i, 2], *mb.v[i], *mb.c[i], *u) for i, u in zip(f, mb.uv[fi])]; dead.add(fi); m_, s_ = mb.m[fi], mb.sm[fi]
            for o in minus(P_, K):
                o = [p for i, p in enumerate(o) if math.dist(p[2:5], o[i-1][2:5]) > 1e-4]
                if len(o) < 3 or sum((Vector(o[i][2:5])-Vector(o[0][2:5])).cross(Vector(o[i+1][2:5])-Vector(o[0][2:5])).length for i in range(1, len(o)-1)) < 2e-6: continue
                b = len(mb.v); mb.v += [Vector(p[2:5]) for p in o]; mb.c += [tuple(p[5:8]) for p in o]; mb.f.append(list(range(b, b+len(o)))); mb.uv.append([tuple(p[8:10]) for p in o]); mb.m.append(m_); mb.sm.append(s_)
    keep = [i for i in range(len(mb.f)) if i not in dead]
    for A_ in ('f', 'uv', 'm', 'sm'): L = getattr(mb, A_); setattr(mb, A_, [L[i] for i in keep])
    used = sorted({i for f in mb.f for i in f}); mp = {j: i for i, j in enumerate(used)}; mb.v = [mb.v[j] for j in used]; mb.c = [mb.c[j] for j in used]; mb.f = [[mp[i] for i in f] for f in mb.f]
SEPOLTI = ('wall_retain', 'forest_claw_bark', 'forest_hook_chain', 'forest_fungus_log', 'forest_fallen_giant', 'forest_great_roots', 'forest_rope_ladder', 'forest_cairn_axe', 'mountain_retain', 'mountain_gorge_cliff', 'mountain_fall', 'floe_cliff', 'floe_shelf', 'floe_ice', 'floe_mountain', 'floe_snow', 'coast_quay_300', 'hold_plaza_wall', 'hold_rampart', 'hold_lock', 'hold_canal', 'marsh_retain', 'stairs_', 'mountain_stairs', 'mountain_path', 'hold_stairs', 'hold_grand', 'hold_stair_block', 'hold_plaza_stairs', 'coast_stairs', 'cellar_hatch', 'mountain_bamboo', 'mountain_maple', 'threshing', 'mountain_undergrowth', 'mountain_pool')
def line_backs(mb, v):
    """Fodera i rovesci che si vedono da fuori: raggi dall'altezza degli occhi e dall'alto, tutto intorno al pezzo; dove colpiscono il retro di una faccia
    aggiunge una copia girata, scura, 12 mm piu' in la'. Senza, il retro si vede bruno pieno per via del contorno. SEPOLTI = pezzi col dorso nel terreno."""
    if v.startswith(SEPOLTI) or C.lod == 2: return 0
    from mathutils.bvhtree import BVHTree
    K = [k for k, m in enumerate(mb.m) if m == 0]; P_ = [Vector(p) for p in mb.v]; F_ = [mb.f[k] for k in K]
    if not F_: return 0
    T = BVHTree.FromPolygons(P_, F_); N_ = []
    for f in F_:
        n = Vector()
        for a, b in zip(f, f[1:]+f[:1]): n += P_[a].cross(P_[b])
        N_.append(n.normalized() if n.length > 1e-12 else Vector((0, 0, 1)))
    used = {i for f in F_ for i in f}; lo = [min(P_[i][k] for i in used) for k in range(3)]; hi = [max(P_[i][k] for i in used) for k in range(3)]; r = max(hi[0]-lo[0], hi[1]-lo[1])/2; cx, cy, z0 = (lo[0]+hi[0])/2, (lo[1]+hi[1])/2, max(lo[2], 0); bad = set()
    bare = lambda k, h: not T.ray_cast(h-N_[k]*.004, -N_[k], .035)[0]
    for a in range(16):
        for ez, q in ((z0+1.6, .35), (z0+1.6, 1.), (hi[2]*1.05+1, 1.2)):
            e = Vector((cx+math.sin(a*.3927)*(r*q+2.5), cy-math.cos(a*.3927)*(r*q+2.5), ez))
            for i in range(26):
                for j in range(20):
                    z = lerp(lo[2], hi[2], (j+.5)/20); w = Vector((lerp(lo[0], hi[0], (i+.5)/26), cy, z)) if a % 8 in (0, 1, 7) else Vector((cx, lerp(lo[1], hi[1], (i+.5)/26), z)); d = (w-e).normalized(); h = T.ray_cast(e, d)
                    if h[0] and N_[h[2]].dot(d) > .03 and bare(h[2], h[0]): bad.add(h[2])
    if not bad: return 0
    key = lambda i: tuple(round(c, 3) for c in P_[i]); E = {}
    for k, f in enumerate(F_):
        for a, b in zip(f, f[1:]+f[:1]): E.setdefault(frozenset((key(a), key(b))), []).append(k)
    todo = list(bad)
    while todo and len(bad) < 4000:
        k = todo.pop(); f = F_[k]
        for a, b in zip(f, f[1:]+f[:1]):
            for g in E[frozenset((key(a), key(b)))]:
                if g not in bad and N_[g].dot(N_[k]) > .85 and bare(g, sum((P_[i] for i in F_[g]), Vector())/len(F_[g])): bad.add(g); todo.append(g)
    for k in sorted(bad):
        c = sum((P_[i] for i in F_[k]), Vector())/len(F_[k])-N_[k]*.012
        if any(N_[j].dot(N_[k]) < -.95 for _, _, j, _ in T.find_nearest_range(c, .010)): continue      # li' c'e' gia' la faccia vera: la copia sfarfallerebbe
        f, u = F_[k], mb.uv[K[k]]; b = len(mb.v); mb.v += [P_[i]-N_[k]*.012 for i in f][::-1]; mb.c += [tuple(.58*c for c in mb.c[i]) for i in f][::-1]; mb.f.append([b+i for i in range(len(f))]); mb.uv.append(list(u)[::-1]); mb.m.append(0); mb.sm.append(False)
    return len(bad)
