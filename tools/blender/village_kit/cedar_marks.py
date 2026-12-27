# ---------- Cedar Deep, segni e riti: luci e fuochi (tavola 110), insegne, campane e confini (111), oggetti di rito e memoria (112)
# Riferimenti approvati in concept-2026-12-23/cedar/. Fronte verso -Y, origine al centro a terra, metri (eroe 1,70 m).
# Eccezioni: forest_wall_torch ha l'origine sul muro, al centro della piastra; forest_hanging_brazier ce l'ha in cima al gancio e pende.
MK_WOOD, MK_DARK, MK_PALE, MK_RED = '#94502C', '#5C3020', '#C8884A', '#A83C24'
MK_ROOF = ('#9E4026', '#AE4A28', '#86341F', '#B65A30', '#8E3C24')
MK_ROPE, MK_IRON, MK_GOLD, MK_GREEN = '#C28E48', '#4A3A34', '#F0B428', '#2E4A34'
MK_STONE = ('#46505A', '#3E4A48', '#4E5058', '#424660', '#4A5450')
MK_MOSSC = ('#55702C', '#6A8434', '#465E26', '#7E8E3A')
def mk_moss(mb, R, x, y, z, rx, ry, k, s=(.06, .13)):
    """Cuscini di muschio sparsi su un'area, con qualche filo d'erba."""
    for _ in range(L3(k, max(1, k//3), 0)):
        cushion(mb, R, Vector((x+R.uniform(-rx, rx), y+R.uniform(-ry, ry), z)), R.uniform(*s), R.choice(MK_MOSSC))
def mk_grass(mb, R, x, y, z=0., k=14, h=(.08, .2), r=.14):
    """Ciuffo (almeno un filo a ogni LOD)."""
    for _ in range(L3(k, max(2, k//3), 1)): blade(mb, R, (x+R.gauss(0, r*.5), y+R.gauss(0, r*.5), z-.01), R.uniform(*h), .03, R.uniform(.3, 1.), R.uniform(0, 6.28), R.choice((0, 1, 2)), .75)
def mk_needles(mb, R, x, y, rx, ry, k, z=.012, col='#8A6A34'):
    """Aghi secchi di cedro a terra: rametti piatti color ruggine."""
    for _ in range(L3(k, k//4, 0)):
        a = R.uniform(0, 6.28); p = Vector((x+math.cos(a)*rx*R.uniform(.82, 1.12), y+math.sin(a)*ry*R.uniform(.82, 1.12), z)); d = Vector((math.cos(a+R.uniform(-.8, .8)), math.sin(a+R.uniform(-.8, .8)), 0)); l = R.uniform(.14, .3); w = Vector((-d.y, d.x, 0))
        with tint(mb, R.choice((col, '#A0662C', '#6E6A2E'))):
            sheet(mb, lambda u, v: p+d*l*u+w*(v-.5)*.012, 1, 1, PLASTER, 1., flip=False, smooth=False)
            for i in range(L3(4, 2, 0)):
                q = p+d*l*(.2+.2*i)
                for sg in (-1, 1): t = q+d*l*.22+w*sg*l*.2; mb.add([q-d*.012, q+d*.012, t], [(0, 1, 2) if sg < 0 else (0, 2, 1)], [uv(PLASTER, .5, .5)]*3, [1.]*3, smooth=False)
def mk_sprig(mb, R, p, d, l, col=(.55, .75, .5, .7)):
    """Rametto di cedro: asse di legno e aghi verdi ai due lati."""
    p, d = Vector(p), Vector(d).normalized(); s_ = d.cross(Vector((0, -1, 0))); s_ = s_.normalized() if s_.length > .05 else Vector((1, 0, 0))
    with tint(mb, MK_DARK): log(mb, R, p, p+d*l, .016, .006, wob=.05, seg=2, ends=(0, 0))
    for i in range(L3(11, 5, 2)):
        t = (i+.5)/L3(11, 5, 2); q = p+d*l*t
        for sg in (-1, 1):
            e = q+(s_*sg+d*.7).normalized()*l*.34*(1-t*.55)+Vector((0, R.uniform(-.04, .02), -.02))
            frond(mb, [q-d*.02, q+d*.05, e], R.choice((0, 2)), col)
def mk_slab(mb, pts, y0, y1, col, shade=1., side=.62, back_=False):
    """Poligono estruso: contorno pts (x, z) antiorario visto da -Y, faccia in y0 e fianchi fino a y1."""
    n = len(pts); cx, cz = sum(p[0] for p in pts)/n, sum(p[1] for p in pts)/n; W = max(max(p[0] for p in pts)-min(p[0] for p in pts), .3)
    U = lambda x, z: uv(W_PAINT[1], .5+(x-cx)/(W*1.4), .5+(z-cz)/(W*1.4))
    with tint(mb, col):
        V = [(x, y0, z) for x, z in pts]
        mb.add(V, [tuple(range(n))], [U(x, z) for x, z in pts], [shade*(.90+.16*((z-cz) > 0)) for x, z in pts], smooth=False)
        for i in range(n):
            (a, b), (c, d) = pts[i], pts[(i+1) % n]
            mb.add([(a, y0, b), (a, y1, b), (c, y1, d), (c, y0, d)], [(0, 1, 2, 3)], [U(a, b), U(a+.03, b), U(c+.03, d), U(c, d)], [shade*side*(1.25 if d < b or c < a else .9)]*4, smooth=False)
        if back_: mb.add([(x, y1, z) for x, z in pts], [tuple(range(n))[::-1]], [U(x, z) for x, z in pts], [shade*.7]*n, smooth=False)
def mk_stroke(mb, pts, y, w, col, lit=False):
    """Intaglio o doratura: nastro piatto lungo la spezzata pts (x, z), rivolto verso -Y."""
    with tint(mb, col):
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            a, b = Vector((a[0], y, a[1])), Vector((b[0], y, b[1])); d = (b-a).normalized(); n = Vector((-d.z, 0, d.x))*w/2; a, b = a-d*w*.3, b+d*w*.3; o = Vector((0, -.0015*(i % 3), 0))
            mb.add([a-n+o, b-n+o, b+n+o, a+n+o], [(0, 1, 2, 3)], [uv(PLASTER, .5, .5)]*4, [.78, .9, 1., 1.], smooth=False)
def mk_arc(cx, cz, r, a0=0., a1=6.283, n=None, k=1.):
    n = n or L3(16, 9, 6); return [(cx+r*math.cos(lerp(a0, a1, i/n)), cz+r*k*math.sin(lerp(a0, a1, i/n))) for i in range(n+1)]
def mk_diamond(mb, x, y, z, w, h, d=None):
    """Borchia d'oro a punta di diamante, con la cornice scura."""
    d = d or w*.42
    mk_stroke(mb, [(x-w*.62, z), (x, z-h*.62), (x+w*.62, z), (x, z+h*.62), (x-w*.62, z)], y-.004, w*.14, MK_DARK)
    P_ = [(x-w/2, y-.006, z), (x, y-.006, z-h/2), (x+w/2, y-.006, z), (x, y-.006, z+h/2), (x, y-.006-d, z)]
    with tint(mb, MK_GOLD):
        for (a, b), q in zip(((0, 1), (1, 2), (2, 3), (3, 0)), (.78, .62, 1., 1.15)): mb.add([P_[a], P_[b], P_[4]], [(0, 1, 2)], [uv(PLASTER, .5, .5)]*3, [q, q, q*1.1], smooth=False)
def mk_coil(mb, c, axis, r, k=4, rr=.028, gap=2.1, col=MK_ROPE, ry=None):
    """Giri di corda attorno a un asse qualunque (ry = raggio sull'altra direzione)."""
    if C.lod == 2: k = 1
    c, ax = Vector(c), Vector(axis).normalized(); s_ = ax.cross(Vector((0, 0, 1) if abs(ax.z) < .9 else (1, 0, 0))).normalized(); t = ax.cross(s_); m = L3(14, 8, 5); ry = ry or r
    for i in range(k if C.lod != 1 else max(1, k//2)):
        o = c+ax*(i-((k if C.lod != 1 else max(1, k//2))-1)/2)*rr*gap*(1 if C.lod != 1 else 2)
        cord(mb, [o+s_*math.cos(a)*r+t*math.sin(a)*ry+ax*rr*.6*math.sin(a*.5+i) for a in (6.283*j/m for j in range(m+1))], rr, col)
def mk_cross(mb, c, r, h, rr=.028, col=MK_ROPE, k=2):
    """Legatura a croce attorno a un palo verticale."""
    c = Vector(c); m = L3(16, 8, 5)
    for sg in (-1, 1):
        for q in range(k if C.lod == 0 else 1):
            cord(mb, [c+Vector((math.cos(a)*r, math.sin(a)*r, sg*math.cos(a-1.571*0)*h/2*math.copysign(1, 1)*math.sin(a*.5*0+1.571) if False else sg*h/2*math.cos(a+1.0)+(q-.5)*rr*2.2)) for a in (6.283*j/m for j in range(m+1))], rr, col)
def mk_knot(mb, R, p, s, col=MK_ROPE):
    """Nodo: tre anelli intrecciati."""
    for i in range(L3(3, 2, 1)):
        a = (1, 0, .3) if i == 0 else (0, 1, .5) if i == 1 else (.4, .3, 1)
        mk_coil(mb, p, a, s, 1, s*.45, col=col)
def mk_rope(mb, pts, r, col=MK_ROPE, m=None):
    Q, _ = spline(pts, m or L3(20, 10, 5)); cord(mb, Q, r, col)
def mk_tassel(mb, R, p, l, r, col=MK_ROPE):
    p = Vector(p)
    with tint(mb, col): lathe(mb, [(0, 0, .8), (r*.7, -r*.3, 1), (r*.5, -r*.9, .7), (r*.9, -r*1.5, 1)], PLASTER, c=tuple(p), n=L3(8, 6, 4))
    for _ in range(L3(18, 7, 3)):
        a = R.uniform(0, 6.28); q = p+Vector((math.cos(a)*r*.6, math.sin(a)*r*.6, -r*1.4)); cord(mb, [q, q+Vector((math.cos(a)*r*.8, math.sin(a)*r*.8, -l*R.uniform(.7, 1.)))], .008, col)
def mk_ribbon(mb, R, pts, w, col, sm=None, side=(1, 0, 0), notch=True, trim=None):
    """Nastro di stoffa lungo pts; side = direzione della larghezza."""
    Q, _ = spline(pts, sm or L3(12, 7, 4)); m = len(Q)-1; side = Vector(side).normalized()
    def f(t):
        i = min(m, int(round(t*m))); d = (Q[min(m, i+1)]-Q[max(0, i-1)]).normalized(); s_ = side-d*side.dot(d); return Q[i]+Vector((0, -.012*math.sin(t*9+Q[0].x*5), 0)), (s_.normalized() if s_.length > .05 else side)
    cloth_strip(mb, R, f, col, m, lambda t: w*(.85+.3*t)*(.55 if notch and t > .999 else 1))
def mk_chain(mb, a, b, H=.062, w=.034, r=.012, sd=1., k=.62):
    """Catena di ferro fra a e b, a maglie alternate."""
    a, b = Vector(a), Vector(b); d = b-a; L = d.length; d.normalize(); s0 = d.cross(Vector((0, 1, 0))); s0 = s0.normalized() if s0.length > .05 else Vector((1, 0, 0)); t0 = d.cross(s0)
    pitch = 2*(H-r)*.98*(1 if C.lod == 0 else 1.7); n = max(1, round(L/pitch))
    for j in range(n):
        c = a+d*L*(j+.5)/n; ang = math.radians(90*(j % 2)+20); s_ = s0*math.cos(ang)+t0*math.sin(ang); m = L3(8, 6, 4); hh = L/n/2+r*1.2
        iron_tube(mb, [c+s_*math.cos(q)*w+d*math.sin(q)*hh for q in (6.283*i/m for i in range(m))], lambda t: r*L3(1, 1.2, 1.5), 4 if C.lod == 0 else 3, sd+j, True, k)
def mk_ring(mb, c, rad, r, axis=(0, 1, 0), col=None, sd=3., k=.6):
    c, ax = Vector(c), Vector(axis).normalized(); s_ = ax.cross(Vector((0, 0, 1) if abs(ax.z) < .9 else (1, 0, 0))).normalized(); t = ax.cross(s_); m = L3(16, 10, 6)
    P_ = [c+(s_*math.cos(a)+t*math.sin(a))*rad for a in (6.283*i/m for i in range(m))]
    if col:
        cord(mb, P_+P_[:1], r, col)
    else: iron_tube(mb, P_, lambda q: r, L3(6, 4, 3), sd, True, k)
def mk_flame(mb, R, p, h, r, lean=(0, 0), tone=1.):
    """Lingua di fuoco piena, ritorta: gialla alla base, arancio in punta (cella accesa dell'atlante)."""
    p = Vector(p); n, m = L3(7, 5, 3), L3(7, 4, 2); vs, us, cs = [], [], []; ph = R.uniform(0, 6.3); o = getattr(mb, 't', None); mb.t = None
    for j in range(m+1):
        t = j/m; q = r*max(.02, math.sin(math.pi*min(1, .22+.78*t)))**1.1*(1-.25*t)
        c = p+Vector((lean[0]*t*t+math.sin(t*5+ph)*r*.6*t, lean[1]*t*t+math.cos(t*4+ph)*r*.35*t, h*t))
        for i in range(n+1):
            a = 6.283*(i % n)/n+t*2.2; vs.append(c+Vector((math.cos(a)*q, math.sin(a)*q*.7, 0))); us.append(uv(LITC, (1-.55*t)*tone, .2+.6*(i % n)/n)); cs.append((1., lerp(.80, .24, t**.8)*tone, lerp(.24, .03, t**.5)))
    w = n+1; mb.add(vs, [(j*w+i, j*w+i+1, (j+1)*w+i+1, (j+1)*w+i) for j in range(m) for i in range(n)], us, cs); mb.t = o
def mk_coals(mb, R, x, y, z, rx, ry, k):
    """Braci: carboni neri e tizzoni accesi."""
    o = getattr(mb, 't', None); mb.t = None
    with tint(mb, '#1E1614'): quad_ = [(x+rx*math.cos(a), y+ry*math.sin(a), z) for a in (6.283*i/L3(20, 12, 8) for i in range(L3(20, 12, 8)))]; mb.add(quad_, [tuple(range(len(quad_)))], [uv(PLASTER, .5, .5)]*len(quad_), [.8]*len(quad_), smooth=False)
    mb.t = o
    for i in range(L3(k, k//2, k//6)):
        a, q = R.uniform(0, 6.3), math.sqrt(R.random())*.95; hot = R.random() < .5; s_ = R.uniform(.035, .07)*L3(1, 1.3, 2.)
        with tint(mb, '#FF6414' if hot else '#2E2220'), fired(hot): chunk(mb, R, (x+math.cos(a)*q*rx, y+math.sin(a)*q*ry, z+s_*.35+.05*(1-q)), (s_*1.3, s_*1.1, s_), False, False)
def mk_block(mb, R, c, size, rz=0., col='#46505A', moss_=.45, sq=6., tilt=(0., 0.)):
    """Concio squadrato dagli spigoli smussati, muschio dove guarda in su e sul piede."""
    n, m = L3(12, 8, 4), L3(7, 5, 3); sd = R.uniform(0, 90); r = S_PAINT[R.randrange(len(S_PAINT))]; base = hx(col); mo = hx(R.choice(MK_MOSSC)); o = getattr(mb, 't', None); mb.t = None
    M_ = Matrix.Rotation(math.radians(rz), 3, 'Z') @ Matrix.Rotation(math.radians(tilt[0]), 3, 'X') @ Matrix.Rotation(math.radians(tilt[1]), 3, 'Y'); vs, us, cs = [], [], []
    for j in range(m+1):
        ph = math.pi*j/m
        for i in range(n+1):
            th = 6.283*(i % n)/n+math.pi/n*0; d = Vector((math.sin(ph)*math.cos(th), math.sin(ph)*math.sin(th), math.cos(ph))); k = sum(abs(q)**sq for q in d)**(-1/sq); p = d*k*(1+.10*n3(d, 1.6, sd)+.05*n3(d, 4., sd))
            p = M_ @ Vector((p.x*size[0]/2, p.y*size[1]/2, p.z*size[2]/2)); up = (M_ @ d).z
            h = step01(.35, .75, up+.9*n3((p.x*4+c[0], p.y*4+c[1], p.z*4), 1., sd)+moss_-.55)
            h = max(h, .7*step01(.2, .5, n3((p.x*7+c[0], p.y*7, p.z*7), 1., sd+2)-.45+moss_*.4))
            e = (.66+.45*step01(-.9, .8, up))*(.9+.35*n3(p, 7., sd+4))
            vs.append(Vector(c)+p+Vector((0, 0, .018*h))); us.append(uv(r, .5+.45*d.x, .5+.45*(d.z if abs(d.z) < .7 else d.y))); cs.append(tuple(min(1, lerp(a, b, h)*e) for a, b in zip(base, mo)))
    w = n+1; mb.add(vs, [(j*w+i, (j+1)*w+i, (j+1)*w+i+1, j*w+i+1) for j in range(m) for i in range(n)], us, cs, smooth=False); mb.t = o
def mk_loft(mb, R, rings, col, at=(0, 0), slant=0., cham=.22, top=True, tcol=None, twist=0.):
    """Palo squadrato a smussi: rings = [(z, mezzo lato, ombra)]; le strozzature fanno le tacche. slant inclina la testa."""
    vs, us, cs = [], [], []; N = 9; u0 = R.uniform(0, .3)
    for j, (z, a, sh) in enumerate(rings):
        c = a*cham; P_ = [(-a+c, -a), (a-c, -a), (a, -a+c), (a, a-c), (a-c, a), (-a+c, a), (-a, a-c), (-a, -a+c)]
        for i in range(N):
            x, y = P_[i % 8]; vs.append((at[0]+x, at[1]+y, z+(x/max(a, .01)*slant if j == len(rings)-1 else 0))); us.append(uv(W_PAINT[2], u0+z/2.6, .05+.9*tri_wave(i/8*3))); cs.append(sh*(1.0 if i % 2 else .9)*(.92+.14*n3((x*4, y*4, z*3), 1.)))
    with tint(mb, col): mb.add(vs, [(j*N+i, j*N+i+1, (j+1)*N+i+1, (j+1)*N+i) for j in range(len(rings)-1) for i in range(8)], us, cs, smooth=False)
    if top:
        g = vs[-N:-1]; ctr = tuple(sum(p[k] for p in g)/8 for k in range(3))
        with tint(mb, tcol or MK_PALE): mb.add(g+[ctr], [(i, (i+1) % 8, 8) for i in range(8)], [uv(ENDS[0], .5+.46*math.cos(6.283*i/8), .5+.46*math.sin(6.283*i/8)) for i in range(8)]+[uv(ENDS[0], .5, .5)], [.9]*8+[1.], smooth=False)
def mk_grooves(mb, R, x, y, z0, z1, hw, k):
    """Venature scavate sulla faccia di un palo."""
    for _ in range(L3(k, k//3, 0)):
        px = x+R.uniform(-hw, hw); a = R.uniform(z0, z1-.1); b = min(z1, a+R.uniform(.1, .45)); mk_stroke(mb, [(px, a), (px+R.uniform(-.015, .015), (a+b)/2), (px+R.uniform(-.02, .02), b)], y-.002, .012, '#4A2416')
def mk_roof(mb, R, x0, x1, ye, yr, ze, zr, moss=.6, ex=.2, w=.2, trim=True, inside=None):
    """Due falde di scandole rosse: colmo lungo X in (yr, zr), gronde a y = yr -/+ ye."""
    for sg in (-1, 1):
        f = lambda u, v, sg=sg: Vector((lerp(x0, x1, u), yr+sg*ye*(1-v), lerp(ze, zr, v)-.03*math.sin(math.pi*u)))
        ch_shakes(mb, R, f, inside or ((x0+x1)/2, yr, ze-.5), ex, w, .035, cols=MK_ROOF, lining=MK_DARK, moss=moss)
        if trim:
            for u, s_ in ((0, -1), (1, 1)): timber(mb, R, f(u, -.02)+Vector((s_*.03, 0, -.02)), f(u, 1.0)+Vector((s_*.03, 0, -.02)), .09, .12, MK_DARK, (1, 0, 0), .015)
            timber(mb, R, f(0, .03)+Vector((0, 0, -.09)), f(1, .03)+Vector((0, 0, -.09)), .08, .1, MK_WOOD, (0, 0, 1), .012)
    timber(mb, R, (x0-.1, yr, zr+.04), (x1+.1, yr, zr+.04), .14, .14, MK_WOOD, (0, 0, 1), .025)
def mk_tube(mb, R, P_, rad, col=('#8A4A2A', '#B26C3C', '#4E2414'), m=None, n=None, ridge=.16):
    """Fusto o radice liscia e nervata lungo P_: rad(t) = raggio."""
    Q, L = spline(P_, m or L3(10, 7, 4)); n = n or L3(8, 6, 4); sd = R.uniform(0, 90); G, C_ = [], []; a_ = None
    for i, p in enumerate(Q):
        t = i/(len(Q)-1); d = (Q[min(len(Q)-1, i+1)]-Q[max(0, i-1)]).normalized(); s_ = a_-d*a_.dot(d) if a_ else d.cross(Vector((0, 1, 0) if abs(d.y) < .9 else (1, 0, 0))); s_.normalize(); u = s_.cross(d); g_, c_ = [], []
        for k in range(n):
            a = 6.283*k/n; g = 1. if k % 2 else .0; r = rad(t)*(1+ridge*(g-.5)*(1 if C.lod < 2 else 0)+.14*n3((t*L*2.2+sd, math.cos(a), math.sin(a)), 1.)); v = p+s_*math.cos(a)*r+u*math.sin(a)*r; g_.append(v); c_.append(bark_tone(v, g*.8+.2, sd, col))
        a_ = s_; G.append(g_); C_.append(c_)
    o = getattr(mb, 't', None); mb.t = None; bark_grid(mb, G, C_, 1, L/max(1, len(Q)-1)); mb.t = o
def mk_root(mb, R, P_, r0, r1, m=None, n=None):
    mk_tube(mb, R, P_, lambda t: lerp(r0, r1, t**.85), m=m, n=n)
def mk_slats(mb, R, rf, hf, n, lx=0., h=(.2, .5), w=.2):
    """Schegge di corteccia sull'orlo di un ceppo tagliato."""
    for i in range(L3(n, n*2//3, n//3)):
        a = 6.283*(i+R.random()*.6)/L3(n, n*2//3, n//3); r = rf(1, a)*.95; l = R.uniform(*h); x, y, z = math.cos(a)*r+lx, math.sin(a)*r, hf(a)-.12; ww = w*R.uniform(.7, 1.2)
        s_ = Vector((-math.sin(a), math.cos(a), 0))*ww/2; o = Vector((math.cos(a), math.sin(a), 0)); b = Vector((x, y, z)); tip = b+Vector((R.uniform(-.04, .04), R.uniform(-.04, .04), l+.1))
        P_ = [b-s_+o*.04, b+s_+o*.04, tip+s_*.4, tip-s_*R.uniform(.1, .6)+Vector((0, 0, R.uniform(-.12, .08))), b-s_-o*.08, b+s_-o*.08]
        with tint(mb, R.choice(('#7A3A20', '#9A522C', '#64301C'))): mb.add(P_, [(0, 1, 2, 3), (1, 5, 2), (4, 0, 3), (5, 4, 3, 2)], [uv(W_PAINT[2], .2+.3*(k % 2), .1+.2*(k//2)) for k in range(6)], [.8, .8, 1.1, 1.1, .5, .5], smooth=False)
def mk_base(mb, R, x, y, r, k, h=.26, s=.3):
    """Zoccolo di pietre muschiate attorno al piede di un palo, con erba."""
    for i in range(L3(k, k, max(3, k//2))):
        a = 6.283*i/L3(k, k, max(3, k//2))+R.uniform(-.2, .2); q = r*R.uniform(.85, 1.15)
        mk_block(mb, R, (x+math.cos(a)*q, y+math.sin(a)*q, h*.3), (s*R.uniform(.8, 1.2), s*R.uniform(.65, .9), h*R.uniform(.8, 1.35)), math.degrees(a)+90, R.choice(MK_STONE), .5, 4.5, (R.uniform(-9, 9), R.uniform(-9, 9)))
    for i in range(L3(6, 3, 1)):
        a = R.uniform(0, 6.28); mk_grass(mb, R, x+math.cos(a)*(r+s*.55), y+math.sin(a)*(r+s*.55), 0, 10, (.07, .2), .1)
def mk_frustum(mb, R, c, r0, r1, h, n, col, sh=1.):
    with tint(mb, col): lathe(mb, [(0, 0, .6*sh), (r0, 0, .8*sh), (r1, h, sh), (0, h, .9*sh)], W_PAINT[1], c=c, n=n)
def mk_done(mb, R, x=0, y=0, z=0.):
    """Un filo d'erba garantito (il gioco vuole la superficie dell'erba in ogni pezzo e LOD)."""
    blade(mb, R, (x, y, z), .05, .015, .3, R.uniform(0, 6.3), 2, .7)
# ====================== tavola 110: luci e fuochi
def forest_wall_torch(R):
    """Torcia da muro: piastra chiodata, braccio con legatura e cappio, fusto rosso scuro, stoppa di pece colante e fiamma."""
    mb = MB()
    timber(mb, R, (0, -.06, -.27), (0, -.06, .27), .19, .12, MK_WOOD, (1, 0, 0), .02)
    for z in (.18, -.18):
        with put(mb, 0, -.125, z): lathe(mb, [(.034, 0, .7), (.02, .02, 1.3), (0, .026, 1)], IRON, n=L3(8, 6, 4)) if False else None
        log_iron(mb, R, (0, -.10, z), (0, -.15, z))
    timber(mb, R, (0, -.10, -.06), (0, -.56, -.14), .09, .12, MK_WOOD, (1, 0, 0), .018)
    timber(mb, R, (0, -.10, -.22), (0, -.38, -.13), .07, .08, MK_DARK, (1, 0, 0), .012)
    foot, head = Vector((0, -.50, -.42)), Vector((0, -.66, .58)); d = (head-foot).normalized()
    at = lambda z: foot+d*((z-foot.z)/d.z)
    with tint(mb, '#7E3422'): log(mb, R, foot, at(.34), .045, .068, wob=.07, seg=4)
    mk_coil(mb, at(-.16), d, .078, 4, .016); mk_coil(mb, at(-.155)+Vector((0, .02, .0)), (0, 1, .25), .085, 2, .016)
    mk_rope(mb, [at(-.2)+Vector((-.06, -.04, 0)), at(-.36)+Vector((-.09, -.07, 0)), at(-.5)+Vector((0, -.08, 0)), at(-.4)+Vector((.08, -.06, 0)), at(-.2)+Vector((.06, -.04, 0))], .018)
    mk_knot(mb, R, at(-.15)+Vector((-.07, -.05, 0)), .028)
    with tint(mb, '#4A2A18'): log(mb, R, at(.20), at(.50), .092, .112, wob=.1, seg=3)
    for i, z in enumerate((.215, .26, .31, .355, .40)): mk_coil(mb, at(z), (d.x+.28*(-1)**i, d.y+.1*(i % 3-1), d.z), .108+.004*i, 1, .019)
    top = at(.52)
    for i in range(L3(5, 4, 2)):
        a = 6.283*i/L3(5, 4, 2)
        with tint(mb, '#6E2E14'): plank(mb, R, (top.x+math.cos(a)*.06, top.y+math.sin(a)*.06, top.z+.04+.02*(i % 2)), (.085, .075, .14), Matrix.Rotation(a, 4, 'Z'), long=2, bev=.014)
    with tint(mb, '#FF9A18'), fired(True): chunk(mb, R, (top.x, top.y, top.z+.085), (.17, .16, .07), False, False)
    o = getattr(mb, 't', None); mb.t = None
    for i in range(L3(11, 6, 3)):                                                                  # colature di pece accesa
        a = R.uniform(0, 6.28); q = Vector((top.x+math.cos(a)*.105, top.y+math.sin(a)*.105, top.z+R.uniform(.02, .09))); l = R.uniform(.07, .24)
        with tint(mb, '#FFB02C'):
            with fired(True): log(mb, R, q, q+Vector((math.cos(a)*.012, math.sin(a)*.012, -l)), .013, .007, wob=.1, seg=1, ends=(0, 0))
            chunk(mb, R, tuple(q+Vector((math.cos(a)*.012, math.sin(a)*.012, -l))), (.03, .03, .045), False, False)
    mb.t = o
    mk_flame(mb, R, top+Vector((0, 0, .05)), .52, .12, (-.06, 0))
    for i in range(L3(6, 4, 2)):
        a = 6.283*i/L3(6, 4, 2); mk_flame(mb, R, top+Vector((math.cos(a)*.07, math.sin(a)*.07, .04)), R.uniform(.2, .38), .055, (math.cos(a)*.08, math.sin(a)*.05))
    mk_done(mb, R, .05, -.12, .27)
    return mb, []
def forest_hanging_brazier(R):
    """Braciere appeso: gancio, anello, tre catene, bacile di ferro nero con orlo, sostegni a ricciolo, punta sotto, braci e fiamma."""
    mb = MB(); sd = R.uniform(0, 80); zr = -1.55; rad = .55
    mk_ring(mb, (0, 0, -.06), .06, .017); iron_tube(mb, spline([(0, 0, -.11), (0, 0, -.17), (.05, 0, -.22), (.015, 0, -.28), (-.045, 0, -.25)], L3(12, 8, 4))[0], lambda t: .022*(1-.4*t), L3(6, 4, 3), sd, False, .62)
    mk_ring(mb, (0, 0, -.34), .10, .022)
    with put(mb, 0, 0, zr):
        with tint(mb, '#3E302A'): lathe(mb, [(0, -.30, .55), (.20, -.29, .6), (.38, -.22, .8), (.48, -.11, 1), (rad-.02, .01, .9), (rad+.03, .02, 1.25), (rad+.035, .08, 1.35), (rad-.02, .095, 1.0), (rad-.07, .07, .7), (.42, -.03, .45), (0, -.10, .4)], IRON, n=L3(28, 14, 8))
        for z, r_ in ((-.02, rad-.015), (-.17, .435)): mk_ring(mb, (0, 0, z), r_, .018, (0, 0, 1))
        if C.lod == 0:
            for i in range(18): a = 6.283*i/18; log_iron(mb, R, (math.cos(a)*(rad+.02), math.sin(a)*(rad+.02), .045), (math.cos(a)*(rad+.055), math.sin(a)*(rad+.055), .045))
        mk_coals(mb, R, 0, 0, .0, .45, .45, 56)
        for a in (.5, 2.3, 4.1):
            with tint(mb, '#3A1E14'): log(mb, R, (math.cos(a)*.36, math.sin(a)*.36, .06), (-math.cos(a)*.14, -math.sin(a)*.14, .12), .045, .035, wob=.15)
        mk_flame(mb, R, (.0, 0, .06), .34, .08)
        for i in range(L3(5, 3, 1)): mk_flame(mb, R, (R.uniform(-.18, .18), R.uniform(-.16, .16), .04), R.uniform(.10, .2), .04)
        for i, a in enumerate((math.radians(-90), math.radians(30), math.radians(150))):            # attacchi e riccioli sotto il bacile
            c, s_ = math.cos(a), math.sin(a); P = lambda r_, z: (c*r_, s_*r_, z)
            mk_ring(mb, P(rad+.05, .09), .045, .016, (-s_, c, 0))
            iron_tube(mb, spline([P(rad+.05, .05), P(rad+.10, -.08), P(rad+.05, -.22), P(.40, -.27), P(.34, -.18), P(.42, -.13), P(.47, -.2)], L3(20, 12, 6))[0], lambda t: .024*(1-.35*t), L3(6, 4, 3), sd+i, False, .6)
            iron_tube(mb, spline([P(.40, -.27), P(.24, -.40), P(.08, -.40), P(.05, -.33)], L3(10, 7, 4))[0], lambda t: .026, L3(6, 4, 3), sd+i+9, False, .6)
        with tint(mb, '#3E302A'): lathe(mb, [(0, -.62, 1), (.035, -.55, .9), (.02, -.50, .7), (.075, -.45, 1), (.05, -.40, .7), (.10, -.34, .9), (.06, -.29, .6)], IRON, n=L3(10, 6, 4))
    for i, a in enumerate((math.radians(-90), math.radians(30), math.radians(150))):
        mk_chain(mb, (math.cos(a)*.05, math.sin(a)*.05, -.42), (math.cos(a)*(rad+.05), math.sin(a)*(rad+.05), zr+.12), .062, .036, .0125, sd+i*7)
    mk_done(mb, R, .1, -.5, zr+.09)
    return mb, []
def mk_cauldron(mb, R, x, y, z):
    """Paiolo di ferro nero; z = fondo. Manico ad arco, orecchie ad anello."""
    with put(mb, x, y, z):
        with tint(mb, '#352C2A'): lathe(mb, [(0, 0, .7), (.2, .015, 1.2), (.34, .10, 1.15), (.40, .24, 1), (.375, .38, .85), (.31, .45, .65), (.315, .49, .7), (.37, .50, 1.3), (.37, .55, 1.4), (.32, .555, 1), (.29, .52, .4), (0, .47, .35)], IRON, n=L3(28, 14, 8))
        with tint(mb, '#1C2830'): lathe(mb, [(0, .50, 1), (.295, .50, .8)], PLASTER, n=L3(20, 12, 8))
        mk_ring(mb, (0, 0, .14), .385, .014, (0, 0, 1))
        for sg in (-1, 1): mk_ring(mb, (sg*.40, 0, .41), .055, .018, (0, 1, 0))
        iron_tube(mb, spline([(-.41, 0, .44), (-.36, 0, .72), (-.18, 0, .90), (0, 0, .94), (.18, 0, .90), (.36, 0, .72), (.41, 0, .44)], L3(20, 12, 6))[0], lambda t: .022, L3(6, 4, 3), 5., False, .55)
def forest_cauldron_hearth(R):
    """Focolare da campo: anello di conci scuri muschiati, braci e ceppi accesi, gru di legno col paiolo in catena, legna e corda a lato."""
    mb = MB(); Rr = 1.12
    for i in range(14):
        a = 6.283*(i+.5)/14; p = (math.cos(a)*Rr, math.sin(a)*Rr)
        mk_block(mb, R, (p[0], p[1], .21+R.uniform(-.02, .03)), (6.283*Rr/14*1.02, .40*R.uniform(.9, 1.12), .44*R.uniform(.92, 1.1)), math.degrees(a)+90, R.choice(MK_STONE), .4, 7., (R.uniform(-3, 3), R.uniform(-3, 3)))
        if C.lod < 2 and R.random() < .7: mk_moss(mb, R, p[0], p[1], .43, .1, .1, 2, (.06, .12))
    mk_coals(mb, R, 0, 0, .10, .94, .94, 130)
    for i, a in enumerate((.35, 1.5, 2.75, 3.6, 4.55, 5.6)):
        c, s_ = math.cos(a), math.sin(a); p0, p1 = Vector((c*.82, s_*.82, .20)), Vector((c*.12, s_*.12, .27+.03*(i % 3)))
        with tint(mb, '#6E3418'): log(mb, R, p0, p1, .085, .07, wob=.14, seg=2)
        for k in range(L3(5, 2, 0)):
            q = p0.lerp(p1, .45+.11*k)
            with tint(mb, '#FF6A14'), fired(True): chunk(mb, R, (q.x+R.uniform(-.03, .03), q.y+R.uniform(-.03, .03), q.z+.065), (.09, .05, .03), False, False)
    for i in range(L3(20, 9, 4)):
        a, q = R.uniform(0, 6.28), R.uniform(.18, .52); mk_flame(mb, R, (math.cos(a)*q, math.sin(a)*q, .18), R.uniform(.22, .55), R.uniform(.05, .10), (math.cos(a)*.08, math.sin(a)*.08))
    mk_cauldron(mb, R, 0, 0, .66)
    # gru: palo dietro a destra, braccio fin sopra il paiolo, saetta
    px, py, zb = 1.28, .50, 2.72
    timber(mb, R, (px, py, 0), (px+.02, py, 3.06), .27, .27, MK_WOOD)
    d = Vector((-px, -py, 0)).normalized(); tip = Vector((0, 0, zb))-d*-.24; back_ = Vector((px, py, zb))-d*.55
    timber(mb, R, back_, (tip.x, tip.y, zb+.04), .19, .23, MK_WOOD, (-d.y, d.x, 0), .03)
    timber(mb, R, (px, py, 1.95), (px+d.x*.78, py+d.y*.78, zb-.06), .15, .16, MK_DARK, (-d.y, d.x, 0))
    for q in ((px, py-.14, zb), (px, py-.14, 1.98)):
        with tint(mb, MK_IRON): plank(mb, R, q, (.16, .03, .16), bev=.008); peg(mb, R, (q[0], q[1]-.02, q[2]), r=.028)
    grooves = [mk_grooves(mb, R, px, py-.135, .2, 2.5, .1, 14)]
    mk_coil(mb, (0, 0, zb+.03), d, .16, 4, .022); mk_coil(mb, (px, py, zb-.2), (0, 0, 1), .19, 3, .024)
    mk_ring(mb, (0, 0, zb-.18), .075, .022)
    mk_chain(mb, (0, 0, zb-.24), (0, 0, 1.88), .075, .042, .016, 11)
    iron_tube(mb, spline([(0, 0, 1.90), (0, 0, 1.80), (.055, 0, 1.72), (.045, 0, 1.62), (-.02, 0, 1.585), (-.065, 0, 1.64)], L3(14, 9, 5))[0], lambda t: .024, L3(6, 4, 3), 8., False, .58)
    # legna appoggiata e corda arrotolata
    for i in range(11):
        k = 0 if i < 5 else 1 if i < 9 else 2; x = 1.55+(i-(0, 5, 9)[k])*.17+k*.09
        with tint(mb, R.choice(('#8A4A24', '#9A582C', '#7A3E20'))): log(mb, R, (x+R.uniform(-.05, .05), .55+R.uniform(-.1, .1), .09+k*.15), (x+R.uniform(-.08, .08), -.32+R.uniform(-.1, .1), .09+k*.15), .088, .078, wob=.12)
    with tint(mb, '#7A3E20'): log(mb, R, (1.55, .25, .1), (1.38, .55, .95), .06, .05, wob=.2); log(mb, R, (1.75, .45, .1), (1.45, .5, .8), .045, .035, wob=.2)
    m = L3(56, 26, 10); cord(mb, [Vector((1.30+(.30-.035*(a/6.28))*math.cos(a), -.95+(.22-.025*(a/6.28))*math.sin(a), .035+.016*(a/6.28))) for a in (6.283*3.2*i/m for i in range(m+1))], .03, MK_ROPE)
    mk_rope(mb, [(1.02, -.92, .05), (.85, -1.15, .03), (1.15, -1.3, .03)], .03)
    mk_needles(mb, R, 0, 0, 1.45, 1.42, 80)
    for i in range(L3(13, 7, 3)):
        a = 6.283*i/13+R.uniform(-.2, .2); mk_grass(mb, R, math.cos(a)*1.38, math.sin(a)*1.38, 0, 12, (.07, .2), .12)
    mk_done(mb, R, -1.35, -.3)
    return mb, [((-1.33, -1.33, 0), (1.33, 1.33, .45)), ((px-.15, py-.15, .45), (px+.15, py+.15, 3.05)), ((1.45, -.4, 0), (2.45, .65, .45))]
def forest_shingle_lantern(R):
    """Lanterna di legno col tettuccio di scandole rosse, quattro vetri ambrati con la candela, basamento ferrato e anello d'ottone."""
    mb = MB(); zb = .14; zg0, zg1 = .17, .62; a0, a1 = .185, .245
    mk_loft(mb, R, [(0, a0+.05, .9), (.035, a0+.065, 1), (.13, a0+.055, .85), (.17, a0+.02, 1)], '#4A2418', cham=.1, top=True, tcol=MK_DARK)
    for sg in (-1, 1):
        for x in (-a0*.8, a0*.8): log_iron(mb, R, (x, sg*(a0+.06), .085), (x, sg*(a0+.085), .085))
    for i in range(L3(5, 3, 0)): mk_stroke(mb, [(-.11+i*.035, .04), (-.11+i*.035, .10)], -a0-.066, .016, '#160C0A')
    mk_ring(mb, (.11, -a0-.075, .05), .045, .012, (0, 1, 0), None, 4, .9)
    for k in range(4):
        with put(mb, 0, 0, 0, 90*k):
            G = [(-a0+.025, -a0, zg0), (a0-.025, -a0, zg0), (a1-.03, -a1, zg1), (-a1+.03, -a1, zg1)]
            with tint(mb, '#F4B048'): mb.add([(x, y+.022, z) for x, y, z in G], [(0, 1, 2, 3)], [uv(LITC, *q) for q in ((.25, .3), (.6, .3), (.75, .7), (.35, .7))], [1., .9, .7, .95], smooth=False)
            timber(mb, R, (-a0, -a0, zg0), (-a1, -a1, zg1), .06, .06, MK_WOOD, (1, 0, 0), .012)
            timber(mb, R, (-a0, -a0, zg0+.02), (a0, -a0, zg0+.02), .045, .055, MK_WOOD, (0, 0, 1), .01)
            timber(mb, R, (-a1-.02, -a1, zg1), (a1+.02, -a1, zg1), .065, .06, MK_WOOD, (0, 0, 1), .012)
            if C.lod == 0:
                for x, z in ((-a0, zg0+.03), (-a1+.01, zg1-.01), (a1-.01, zg1-.01), (a0, zg0+.03)): log_iron(mb, R, (x, -a0-(z-zg0)/(zg1-zg0)*(a1-a0)-.02, z), (x, -a0-(z-zg0)/(zg1-zg0)*(a1-a0)-.045, z))
    # candele dipinte sul vetro, davanti a ogni faccia (la fiamma e' la parte piu' accesa)
    for k in range(L3(4, 4, 1)):
        with put(mb, 0, 0, 0, 90*k):
            for x, h in ((-.055, .17), (.055, .12)):
                yy = -(a0+(a1-a0)*(h+.04)/(zg1-zg0))+.006
                mk_slab(mb, [(x-.032, zg0+.04), (x+.032, zg0+.04), (x+.03, zg0+.04+h), (x-.03, zg0+.04+h)], yy, yy+.012, '#FFDCA0', 1., .7)
                with fired(True), tint(mb, '#FFF0A8'): mb.add([(x, yy-.003, zg0+h+.05), (x+.024, yy-.003, zg0+h+.09), (x, yy-.003, zg0+h+.16), (x-.024, yy-.003, zg0+h+.09)], [(0, 1, 2, 3)], [uv(LITC, .95, .5)]*4, [1.]*4, smooth=False)
    # tetto a padiglione: tre corsi di scandole
    for row, (r0, r1, z0, z1) in enumerate(((.43, .27, .62, .76), (.34, .18, .72, .88), (.245, .075, .84, 1.02))):
        for k in range(4):
            with put(mb, 0, 0, 0, 90*k):
                n = L3(5-row, 3, 1)
                for i in range(n):
                    u0, u1 = i/n*2-1, (i+1)/n*2-1; dz = R.uniform(-.012, .012); P_ = [(u0*r0*.985, -r0, z0+dz), (u1*r0*.985, -r0, z0+dz), (u1*r1, -r1, z1), (u0*r1, -r1, z1)]; T = [(x, y-.022, z+.012) for x, y, z in P_]
                    with tint(mb, R.choice(MK_ROOF)): mb.add(T+P_[:2], [(0, 1, 2, 3), (4, 5, 1, 0)], [uv(W_PAINT[1], .1+.1*i, .1), uv(W_PAINT[1], .2+.1*i, .1), uv(W_PAINT[1], .2+.1*i, .8), uv(W_PAINT[1], .1+.1*i, .8), uv(W_PAINT[1], .1+.1*i, .0), uv(W_PAINT[1], .2+.1*i, .0)], [1., 1., .72, .72, .55, .55], smooth=False)
                log(mb, R, (-r0, -r0, z0+.01), (-r1, -r1, z1+.015), .018, .016, seg=1) if False else None
                timber(mb, R, (-r0, -r0, z0), (-r1, -r1, z1+.01), .035, .03, MK_DARK, (1, 0, 0), .006)
        with tint(mb, MK_DARK): lathe(mb, [(r0*1.28, z0-.002, .5), (r1*1.1, z1-.02, .5)], W_PAINT[0], n=4) if False else None
        with tint(mb, '#4A2015'): mb.add([(sx*r0, sy*r0, z0) for sx, sy in ((-1, -1), (-1, 1), (1, 1), (1, -1))], [(0, 1, 2, 3)], [uv(W_PAINT[0], q, q) for q in (0, .2, .5, .7)], [.7]*4, smooth=False)
    mk_frustum(mb, R, (0, 0, 1.0), .12, .09, .05, L3(8, 6, 4), '#6E4A1E')
    with tint(mb, '#B08430'): lathe(mb, [(.085, 1.05, .8), (.05, 1.10, 1.2), (.02, 1.13, .9), (.03, 1.16, 1.2), (0, 1.18, 1)], PLASTER, n=L3(10, 7, 4))
    with tint(mb, '#A87C2C'):
        for c, rad, r, ax in (((0, 0, 1.21), .045, .015, (1, 0, 0)), ((0, 0, 1.33), .095, .022, (0, 1, 0))):
            m = L3(16, 10, 6); c = Vector(c); s_ = Vector((0, 1, 0) if ax[0] else (1, 0, 0))
            cord(mb, [c+(s_*math.cos(q)+Vector((0, 0, 1))*math.sin(q))*rad for q in (6.283*i/m for i in range(m+1))], r, '#B08430') if False else iron_tube(mb, [c+(s_*math.cos(q)+Vector((0, 0, 1))*math.sin(q))*rad for q in (6.283*i/m for i in range(m))], lambda t: r, L3(6, 4, 3), 2., True, 1.5)
    mk_moss(mb, R, -.2, -.28, .70, .1, .04, 3, (.03, .06)); mk_moss(mb, R, .25, .1, .73, .04, .15, 2, (.03, .06)); mk_moss(mb, R, .02, -.2, .86, .08, .03, 2, (.025, .05))
    mk_done(mb, R, .2, .2, .13)
    return mb, [((-.26, -.26, 0), (.26, .26, 1.05))]
def mk_mushroom(mb, R, x, y, z, r, stem=None, lit=.55, moss=4):
    """Fungo-lampada: cappello rosso bruno lucido, lamelle chiare che fanno luce, gambo color crema. z = orlo del cappello."""
    n = L3(32, 16, 8)
    with put(mb, x, y, z, 0, -13 if z > 1 else 0):
        with tint(mb, '#96381A'): lathe(mb, [(r*.96, -.02*r, .5), (r*1.02, .08*r, .8), (r*.90, .30*r, 1.0), (r*.66, .50*r, 1.45), (r*.36, .63*r, 1.05), (0, .68*r, .75)], PLASTER, n=n, wob=.035, seed=R.randrange(99))
        o = getattr(mb, 't', None); mb.t = None; vs, us, cs = [], [], []; R_ = ((r*.96, -.02*r), (r*.62, .14*r), (r*.22, .07*r))
        k = n*2
        for j, (rr, zz) in enumerate(R_):
            for i in range(k+1):
                a = 6.283*(i % k)/k; g = i % 2; vs.append((math.cos(a)*rr, math.sin(a)*rr, zz-(.03*r*g if j == 1 else 0))); us.append(uv(LITC, (.40+.3*j/2+.2*g)*lit/.55, .5)); cs.append((1., .80+.1*g, .42+.16*g) if g else (.82, .52, .22))
        mb.add(vs, [(j*(k+1)+i, (j+1)*(k+1)+i, (j+1)*(k+1)+i+1, j*(k+1)+i+1) for j in range(2) for i in range(k)], us, cs, smooth=False); mb.t = o
        with tint(mb, '#F2D29A'):
            L = stem or r*.75
            lathe(mb, [(.24*r, .03*r, .8), (.20*r, -L*.25, 1.1), (.17*r, -L*.6, 1), (.24*r, -L*.85, 1.15), (.20*r, -L, .8), (0, -L-.02*r, .7)], PLASTER, n=L3(14, 9, 6), wob=.07, seed=7)
            for i in range(L3(9, 5, 0)): a = R.uniform(0, 6.28); lathe(mb, [(0, -.07*r, .9), (.07*r, -.02*r, 1.1), (0, .05*r, 1)], PLASTER, c=(math.cos(a)*.22*r, math.sin(a)*.22*r, -L*R.uniform(.12, .3)), n=5)   # veletto a brandelli
    for i in range(L3(6, 3, 0)):                                                                   # gocce che colano dall'orlo
        a = R.uniform(0, 6.28); q = Vector((x+math.cos(a)*r*.93, y+math.sin(a)*r*.93, z)); l = R.uniform(.08, .22)*r*1.4
        with tint(mb, '#F6C468'): log(mb, R, q, q-Vector((0, 0, l)), .012*r, .008*r, seg=1, ends=(0, 0)); chunk(mb, R, tuple(q-Vector((0, 0, l))), (.05*r, .05*r, .08*r), False, False)
    for _ in range(L3(moss, moss//2, 0)):
        a, q = R.uniform(0, 6.28), R.uniform(.25, .6); cushion(mb, R, Vector((x+math.cos(a)*q*r, y+math.sin(a)*q*r, z+r*(.66-.45*q*q)-.02)), r*R.uniform(.09, .18), R.choice(MK_MOSSC))
def forest_mushroom_lamps(R):
    """Trave di ramo con tre funghi-lampada appesi (quello grande con la lanterna d'ottone sotto), gocce d'ambra, rametti di cedro e un fungo a terra."""
    mb = MB(); za, zb = 3.75, 3.22; bz = lambda x: lerp(za, zb, (x+2.0)/4.0)
    with tint(mb, '#7E4326'): log(mb, R, (-2.05, 0, za), (0, .02, (za+zb)/2+.05), .12, .11, wob=.16, seg=5); log(mb, R, (0, .02, (za+zb)/2+.05), (2.05, 0, zb), .11, .095, wob=.16, seg=5)
    for x in (-1.3, .12, 1.45): mk_coil(mb, (x, 0, bz(x)+.01), (1, 0, -.13), .135, 4, .026)
    for x, z in ((-1.3, 2.05), (1.45, 1.75)):                                                      # funghi piccoli in corda
        mk_rope(mb, [(x, -.06, bz(x)-.12), (x+.01, -.02, (bz(x)+z)/2), (x, 0, z+.55)], .03); mk_knot(mb, R, (x, 0, z+.62), .055)
        mk_ring(mb, (x, 0, z+.47), .075, .02); mk_mushroom(mb, R, x, 0, z, .52 if x < 0 else .45, None, .6)
        mk_chain(mb, (x, 0, z-.38), (x, 0, z-.72), .045, .024, .009, 3+x)
        with tint(mb, '#FFC050'), fired(True): lathe(mb, [(0, -.18, .9), (.06, -.13, 1), (.07, -.07, 1), (.035, .0, 1), (0, .03, .9)], PLASTER, c=(x, 0, z-.72), n=L3(10, 7, 4)) if False else chunk(mb, R, (x, 0, z-.78), (.11, .11, .16), False, False)
    mk_chain(mb, (-.78, -.05, bz(-.78)-.08), (-.78, -.05, 2.82), .05, .027, .01, 9)
    with tint(mb, '#FFC050'), fired(True): chunk(mb, R, (-.78, -.05, 2.74), (.12, .12, .19), False, False)
    # grande: campana di catene, cappello, lanterna
    mk_chain(mb, (.12, 0, bz(.12)-.14), (.12, 0, 2.93), .085, .048, .018, 17, .7)
    mk_mushroom(mb, R, .12, 0, 2.02, .92, 1.0, .6, 7)
    for sg in (-1, 1):
        mk_ring(mb, (.12+sg*.45, -.05, 1.62), .05, .017)
        mk_chain(mb, (.12+sg*.17, -.05, 1.83), (.12+sg*.45, -.05, 1.66), .045, .025, .009, 20+sg); mk_chain(mb, (.12+sg*.45, -.05, 1.57), (.12+sg*.28, -.05, .93), .048, .027, .01, 30+sg)
    with tint(mb, '#A87428'):
        lathe(mb, [(0, .62, .6), (.26, .64, .8), (.31, .72, 1.3), (.27, .80, .9), (.33, .84, 1.4), (.30, .92, .8), (.14, .95, 1.1), (.10, 1.01, .9)], PLASTER, c=(.12, 0, 0), n=L3(20, 12, 8))
        for sg in (-1, 1): mk_ring(mb, (.12+sg*.30, -.02, .93), .045, .016)
        lathe(mb, [(.12, 1.46, .9), (.17, 1.50, 1.2), (.07, 1.56, .8)], PLASTER, c=(.12, 0, 0), n=L3(14, 9, 6))
    with tint(mb, '#FFCE68'), fired(True): lathe(mb, [(.09, 1.0, 1), (.17, 1.14, 1), (.16, 1.30, .9), (.10, 1.47, .8)], PLASTER, c=(.12, 0, 0), n=L3(14, 9, 6))
    mk_flame(mb, R, (.12, -.19, 1.06), .30, .055, (0, 0))
    # fungo a terra, rametti, aghi
    mk_mushroom(mb, R, -.85, -.1, .52, .34, .52, .35, 2)
    mk_needles(mb, R, -.85, -.1, .42, .35, 26); mk_needles(mb, R, 1.35, .1, .4, .3, 20)
    for x in (-1.15, -.5, 1.3): mk_grass(mb, R, x, -.15, 0, 16, (.1, .28), .18)
    for x, d, l in ((-1.55, (-.7, 0, -.55), .65), (-1.45, (-.1, 0, -1), .7), (-.6, (.3, 0, .9), .35), (1.6, (.5, 0, -.8), .6), (1.75, (.95, 0, -.2), .5), (-1.9, (.2, 0, .9), .3), (.7, (.4, 0, .8), .35)):
        mk_sprig(mb, R, (x, -.07, bz(x)), d, l)
    mk_done(mb, R, 1.4, -.2)
    return mb, []
# ====================== tavola 111: insegne, campane e confini
def mk_drum(mb, R, c, ro, L, moss=8):
    """Tamburo di tronco cavo, verde scuro, a doghe scortecciate, con le bocche aperte. Asse lungo X."""
    c = Vector(c); n = L3(14, 10, 8); ri = ro*.62
    with put(mb, c.x, c.y, c.z, 0, 0, 90):                                                        # asse locale Z -> X
        with tint(mb, '#33442E'):
            lathe(mb, [(0, -L/2+.42, .15), (ri*.85, -L/2+.40, .2), (ri, -L/2+.03, .4), (ri*1.05, -L/2, 1.0), (ro*.92, -L/2-.01, 1.25), (ro, -L/2+.07, .8), (ro*1.02, 0, .75), (ro, L/2-.07, .8), (ro*.92, L/2+.01, 1.25), (ri*1.05, L/2, 1.0), (ri, L/2-.03, .4), (ri*.85, L/2-.40, .2), (0, L/2-.42, .15)], W_PAINT[2], n=n+4)
        for i in range(n):
            a = 6.283*i/n+R.uniform(-.06, .06); w = 6.283*ro/n*R.uniform(.72, .9)
            z0, z1 = -L/2+R.uniform(.0, .09), L/2-R.uniform(.0, .09)
            timber(mb, R, (math.cos(a)*ro, math.sin(a)*ro, z0), (math.cos(a)*ro, math.sin(a)*ro, z1), w, .055, R.choice(('#33442E', '#3E5034', '#2A3828', '#46462E')), (-math.sin(a), math.cos(a), 0), .012)
        if C.lod == 0:                                                                            # venature sulle bocche
            for e in (-1, 1):
                for k in (.72, .86): mk_ring(mb, (0, 0, e*(L/2+.012)), ro*k, .008, (0, 0, 1), '#1E2618')
    for _ in range(L3(moss, moss//2, 0)): cushion(mb, R, c+Vector((R.uniform(-L*.4, L*.4), R.uniform(-.1, .1), ro*.98)), R.uniform(.04, .09), R.choice(MK_MOSSC))
def mk_bell(mb, R, x, y, z, r, rope=.0, toggle=True):
    """Campana di bronzo con la fascia verde; z = orlo in basso, altezza circa 1.7 r."""
    n = L3(24, 14, 8)
    with put(mb, x, y, z):
        with tint(mb, '#C08A2E'): lathe(mb, [(0, r*.35, .25), (r*.82, .02*r, .4), (r*.98, -.02*r, 1.0), (r*1.09, .08*r, 1.35), (r*1.0, .22*r, .9), (r*.86, .45*r, 1.0), (r*.74, .9*r, 1.1), (r*.66, 1.3*r, 1.2), (r*.45, 1.52*r, 1.0), (r*.18, 1.62*r, .8), (0, 1.64*r, .8)], PLASTER, n=n)
        with tint(mb, '#2C5A42'): lathe(mb, [(r*.905, .44*r, .8), (r*.90, .52*r, 1.1), (r*.80, .82*r, 1.0), (r*.775, .90*r, .7)], PLASTER, n=n)
        with tint(mb, '#D8A038'):
            for q, rr in ((.43, .885), (.92, .745), (1.30, .675)): mk_ring(mb, (0, 0, q*r), r*rr+.004, r*.045, (0, 0, 1), '#D8A038')
        mk_ring(mb, (0, 0, 1.76*r), r*.19, r*.075, (0, 1, 0), None, 3, .9)
        log_iron(mb, R, (0, 0, .4*r), (0, 0, -.18*r))
        with tint(mb, '#7A5420'): lathe(mb, [(0, -.45*r, .8), (r*.18, -.34*r, 1.2), (r*.18, -.22*r, 1), (0, -.12*r, .8)], PLASTER, n=L3(10, 7, 4))
    if rope:
        cord(mb, [Vector((x, y, z-.4*r)), Vector((x+.01, y, z-.4*r-rope*.5)), Vector((x, y, z-.4*r-rope))], .022, MK_ROPE)
        if toggle:
            mk_knot(mb, R, (x, y, z-.4*r-rope*.93), .03)
            with tint(mb, MK_PALE): lathe(mb, [(0, -.17, .8), (.055, -.14, 1), (.035, -.06, .8), (.045, -.02, 1), (0, .01, .9)], W_PAINT[0], c=(x, y, z-.4*r-rope), n=L3(10, 7, 4))
def forest_bell_frame(R):
    """Grande incastellatura: tronco squadrato con borchie d'oro, tetto di scandole, tamburo di tronco e campana appesi, tettoia piccola dietro, braccio coi legnetti, zoccolo e radici."""
    mb = MB(); px = .85
    mk_loft(mb, R, [(0, .42, .8), (.5, .34, .95), (.62, .30, 1), (3.55, .29, 1), (3.66, .21, .45), (3.78, .29, 1.1), (4.05, .29, 1), (4.16, .19, .4), (4.36, .29, 1.1), (5.05, .27, .95), (5.55, .26, .9)], MK_WOOD, (px, 0))
    f = -.29
    mk_diamond(mb, px, f, 2.98, .24, .36); mk_diamond(mb, px, f, 3.95, .34, .24); mk_diamond(mb, px, f+.06, 4.3, .2, .22)
    mk_stroke(mb, [(px-.26, 3.5), (px, 3.82), (px+.26, 3.5)], f-.012, .05, MK_DARK); mk_grooves(mb, R, px, f, .8, 3.3, .24, 26); mk_grooves(mb, R, px, f, 4.4, 5.2, .2, 8)
    mk_coil(mb, (px, 0, 2.42), (0, 0, 1), .355, 3, .048, 2.0)
    # tetto grande: colmo quasi lungo Y visto di tre quarti -> colmo lungo X, gronda davanti
    mk_roof(mb, R, -2.75, 1.75, 1.18, 0, 4.72, 5.72, .5, .48, .46)
    timber(mb, R, (-2.45, 0, 4.66), (1.55, 0, 4.66), .22, .26, MK_WOOD, (0, 0, 1), .035)
    for y in (-.72, .72): timber(mb, R, (-2.5, y, 4.90), (1.6, y, 4.90), .13, .15, MK_DARK, (0, 0, 1), .02)
    for x in (-2.35, -.6, px+.45): timber(mb, R, (x, -.95, 4.80), (x, 0, 5.55), .12, .13, MK_DARK, (1, 0, 0)); timber(mb, R, (x, .95, 4.80), (x, 0, 5.55), .12, .13, MK_DARK, (1, 0, 0)); timber(mb, R, (x, -.95, 4.80), (x, .95, 4.80), .12, .13, MK_WOOD, (1, 0, 0))
    timber(mb, R, (px-.16, 0, 3.25), (-.55, 0, 4.60), .25, .27, MK_WOOD, (0, 1, 0), .035)
    timber(mb, R, (px, -.16, 3.6), (px, -.92, 4.55), .17, .18, MK_DARK, (1, 0, 0)); timber(mb, R, (px, .16, 3.6), (px, .92, 4.55), .17, .18, MK_DARK, (1, 0, 0))
    for p in ((-.45, -.14, 4.55), (px-.22, -.3, 3.3)): peg(mb, R, p, r=.055)
    # tamburo
    mk_drum(mb, R, (-1.55, 0, 2.85), .55, 2.0, 5)
    for x in (-2.15, -1.0):
        mk_coil(mb, (x, 0, 2.85), (1, 0, 0), .615, 2, .034, 2.0)
        mk_rope(mb, [(x, -.1, 4.56), (x-.02, -.08, 4.0), (x, -.04, 3.45)], .034); mk_rope(mb, [(x+.05, .1, 4.56), (x+.04, .08, 4.0), (x+.02, .04, 3.45)], .034)
        mk_knot(mb, R, (x, -.03, 3.52), .075); mk_coil(mb, (x, 0, 4.66), (1, 0, 0), .17, 3, .03)
    mk_rope(mb, [(-1.9, -.5, 2.45), (-1.85, -.45, 1.75), (-1.35, -.4, 1.35), (-.85, -.4, 1.55), (-.95, -.45, 2.35)], .038)
    mk_rope(mb, [(-.93, -.43, 1.52), (-.86, -.45, 1.05), (-.98, -.45, .86), (-1.14, -.45, 1.04), (-1.0, -.45, 1.2), (-.88, -.45, 1.08)], .036); mk_knot(mb, R, (-.91, -.43, 1.38), .085)
    # campana
    cord(mb, [Vector((-.1, -.35, 4.6)), Vector((-.1, -.35, 4.32))], .03, MK_ROPE); mk_coil(mb, (-.1, -.35, 4.62), (1, 0, 0), .08, 3, .022)
    mk_bell(mb, R, -.1, -.35, 3.52, .40)
    # braccio basso coi legnetti
    timber(mb, R, (-.75, -.33, 1.78), (px+.45, -.33, 1.74), .24, .26, MK_WOOD, (0, 0, 1), .035)
    timber(mb, R, (px-.2, -.25, .85), (-.35, -.33, 1.66), .16, .18, MK_DARK, (0, 1, 0))
    mk_coil(mb, (-.42, -.33, 1.77), (1, 0, 0), .19, 4, .028)
    for x, dx in ((-.5, -.13), (-.34, .14)):
        cord(mb, [Vector((-.42, -.52, 1.66)), Vector((-.42+dx*.5, -.52, 1.45)), Vector((-.42+dx, -.52, 1.3))], .022, MK_ROPE)
        with tint(mb, MK_WOOD): lathe(mb, [(0, -.38, .7), (.12, -.37, .9), (.085, -.02, 1.1), (0, 0, 1)], W_PAINT[1], c=(-.42+dx, -.52, 1.28), n=L3(10, 8, 5))
    # tettoia piccola dietro a destra
    for x, y in ((2.35, -.15), (2.35, .75)): timber(mb, R, (x, y, 0), (x, y, 2.55), .18, .18, MK_WOOD)
    for y in (-.15, .75): timber(mb, R, (px, y*.5, 2.85), (2.5, y, 2.5), .15, .17, MK_WOOD, (0, 1, 0))
    timber(mb, R, (px+.2, -.15, 1.5), (2.3, -.15, 2.35), .12, .13, MK_DARK, (0, 1, 0)); timber(mb, R, (2.35, -.15, 1.55), (1.75, -.15, 2.6), .11, .12, MK_DARK, (0, 1, 0))
    f_ = lambda u, v: Vector((lerp(2.95, px+.15, v), lerp(-.65, 1.15, u), lerp(2.45, 3.35, v)))
    ch_shakes(mb, R, f_, (px, .2, 0), .36, .36, .035, cols=MK_ROOF, lining=MK_DARK, moss=.9)
    for u in (0, 1): timber(mb, R, f_(u, 0)+Vector((0, 0, -.02)), f_(u, 1)+Vector((0, 0, -.02)), .09, .12, MK_DARK, (0, 1, 0))
    with put(mb, 1.55, -.45, .62, 0, 0, 38): [timber(mb, R, (-.45, -.2+.21*i, 0), (.55, -.2+.21*i, 0), .2, .07, MK_WOOD, (0, 1, 0)) for i in range(3)]
    # zoccolo, radici, verde
    for x, y, z, s_ in ((.45, -.42, .2, (.55, .45, .46)), (1.2, -.45, .17, (.6, .4, .4)), (1.55, .1, .22, (.55, .5, .5)), (.35, .3, .2, (.55, .5, .45)), (1.05, .45, .2, (.6, .45, .45)), (2.35, -.15, .14, (.45, .45, .32)), (2.35, .75, .13, (.45, .4, .3)), (1.8, .3, .3, (.7, .6, .7))):
        mk_block(mb, R, (x, y, z), s_, R.uniform(-20, 20), R.choice(MK_STONE), .5, 5.)
    mk_root(mb, R, [(px+.1, -.3, .75), (px+.5, -.55, .45), (px+1.0, -.75, .12), (px+1.55, -1.0, .02)], .16, .03)
    mk_root(mb, R, [(px-.15, -.3, .6), (px-.45, -.65, .18), (px-.9, -.85, .06), (px-1.35, -.75, -.02)], .13, .025)
    mk_root(mb, R, [(px+.3, .0, .9), (px+.9, -.3, .65), (px+1.2, -.7, .28), (px+1.15, -1.1, .02)], .14, .03)
    mk_root(mb, R, [(px-.3, .1, .55), (px-.9, .25, .12), (px-1.3, .55, -.02)], .11, .02)
    mk_moss(mb, R, px, -.28, .65, .25, .04, 7); mk_moss(mb, R, px+.6, -.1, .5, .5, .3, 9); mk_moss(mb, R, -.4, 0, 5.83, 1.9, .05, 12, (.07, .14))
    for x, y, s_ in ((1.95, -.35, .75), (.2, .55, .5), (2.6, .35, .6)):
        fern(mb, R, x, y, .02, s_, 4)
    for x, y in ((.2, -.7), (1.4, -.75), (2.45, -.5), (-.1, -.2), (2.7, .8)): mk_grass(mb, R, x, y, 0, 11, (.1, .3), .18)
    mk_needles(mb, R, .9, -.55, 1.0, .5, 14)
    return mb, [((px-.45, -.45, 0), (px+.45, .45, 5.5)), ((1.2, -.45, 0), (2.5, .95, 1.0)), ((-2.6, -.58, 2.3), (-.5, .58, 3.4)), ((-2.75, -1.2, 4.7), (1.75, 1.2, 5.75))]
def mk_post_foot(mb, R, r, k=7, h=.24, s=.27, fern_=True):
    mk_base(mb, R, 0, 0, r, k, h, s)
    mk_moss(mb, R, 0, -.02, h*.9, r, r, 6, (.05, .11))
    if fern_:
        for sg in (-1, 1): fern(mb, R, sg*(r+.2), -.05, .02, .38)
def forest_boundary_post_a(R):
    """Cippo di confine alto, testa a punta, grande diamante d'oro con la tacca a freccia, legatura a croce al piede."""
    mb = MB(); a = .19
    mk_loft(mb, R, [(0, .24, .7), (.35, .21, .95), (1.62, a, 1), (1.72, a*.72, .45), (1.90, a, 1.1), (2.04, a, 1), (2.22, .02, 1.15)], MK_WOOD, top=False, cham=.2)
    f = -a-.004
    mk_slab(mb, [(-a*.8, 1.74), (0, 1.55), (a*.8, 1.74), (0, 1.97)], f-.004, f+.04, '#4A2014', .9)
    mk_diamond(mb, 0, f-.01, 1.76, .2, .27)
    mk_stroke(mb, [(-a*.85, 1.66), (0, 1.44), (a*.85, 1.66)], f-.012, .04, MK_GOLD); mk_stroke(mb, [(-a*.85, 1.59), (0, 1.37), (a*.85, 1.59)], f-.008, .028, MK_DARK)
    mk_grooves(mb, R, 0, f, .2, 1.35, a*.75, 16)
    mk_cross(mb, (0, 0, .5), .235, .26, .03); mk_coil(mb, (0, 0, .34), (0, 0, 1), .245, 2, .028)
    mk_post_foot(mb, R, .28)
    return mb, [((-.24, -.24, 0), (.24, .24, 2.2))]
def forest_boundary_post_b(R):
    """Cippo basso dalla testa tagliata di sbieco, fasciato di corda, tacche e diamanti d'oro."""
    mb = MB(); a = .20
    mk_loft(mb, R, [(0, .25, .7), (.3, .215, .95), (.66, a, 1), (.74, a*.74, .45), (.90, a, 1.05), (1.58, a*.98, 1)], MK_WOOD, slant=-.13, cham=.14, tcol='#E0A860')
    f = -a-.004
    mk_coil(mb, (0, 0, 1.28), (0, 0, 1), .235, 4, .028)
    mk_diamond(mb, 0, f, 1.45, .15, .19); mk_diamond(mb, 0, f, .50, .10, .13)
    mk_stroke(mb, [(-a*.85, 1.19), (0, .96), (a*.85, 1.19)], f-.008, .05, MK_GOLD); mk_stroke(mb, [(-a*.85, 1.10), (0, .87), (a*.85, 1.10)], f-.006, .03, MK_DARK)
    mk_stroke(mb, [(-a*.8, .60), (0, .78), (a*.8, .60)], f-.006, .03, MK_DARK); mk_grooves(mb, R, 0, f, .15, .6, a*.75, 8); mk_grooves(mb, R, 0, f, .9, 1.1, a*.8, 4)
    mk_post_foot(mb, R, .29, fern_=False)
    for sg in (-1, 1): mk_grass(mb, R, sg*.45, -.1, 0, 16, (.12, .34), .1)
    return mb, [((-.25, -.25, 0), (.25, .25, 1.65))]
def forest_boundary_post_c(R):
    """Cippo alto a punta con due strozzature, diamanti d'oro, scheggia di roccia muschiata al piede legata a croce."""
    mb = MB(); a = .195
    mk_loft(mb, R, [(0, .25, .7), (.9, a, .95), (1.30, a, 1), (1.42, a*.68, .45), (1.56, a, 1.1), (1.68, a, 1), (1.80, a*.68, .45), (1.94, a, 1.1), (2.14, a, 1), (2.32, .02, 1.15)], MK_WOOD, top=False, cham=.2)
    f = -a-.004
    mk_diamond(mb, 0, f, 2.02, .18, .23); mk_diamond(mb, 0, f, 1.20, .11, .15)
    mk_stroke(mb, [(-a*.85, 1.90), (0, 1.70), (a*.85, 1.90)], f-.008, .035, MK_GOLD)
    mk_stroke(mb, [(-a*.85, 1.54), (0, 1.36), (a*.85, 1.54)], f-.008, .03, MK_DARK); mk_grooves(mb, R, 0, f, .95, 1.3, a*.7, 5)
    mk_block(mb, R, (-.07, -.1, .42), (.42, .34, 1.12), 12, '#3E4A50', .55, 3.2, (-4, 9))
    mk_cross(mb, (0, -.02, .55), .275, .28, .03)
    mk_post_foot(mb, R, .31)
    return mb, [((-.3, -.3, 0), (.3, .3, 2.3))]
def forest_boundary_post_d(R):
    """Ceppo di palo con la testa gialla tagliata, legatura grossa, piolo e cappio di corda col pendaglio di legno."""
    mb = MB()
    with put(mb, 0, 0, 0, 0, 0, 4):
        mk_loft(mb, R, [(0, .29, .7), (.25, .235, .95), (.85, .21, 1), (1.62, .235, 1.05)], MK_WOOD, slant=.10, cham=.3, tcol='#E8B050')
        mk_grooves(mb, R, 0, -.22, .2, 1.55, .16, 18)
    mk_coil(mb, (.06, 0, .98), (0, 0, 1), .265, 5, .032, 1.9); mk_cross(mb, (.06, 0, .98), .30, .28, .026)
    with tint(mb, MK_PALE): log(mb, R, (.05, -.27, 1.05), (.72, -.27, 1.17), .042, .034, wob=.08, seg=2)
    mk_knot(mb, R, (.40, -.29, 1.14), .085); mk_coil(mb, (.40, -.28, 1.12), (1, 0, .2), .06, 3, .022)
    mk_rope(mb, [(.02, -.1, 1.55), (.06, -.05, 1.86), (.26, -.12, 1.93), (.40, -.25, 1.66), (.40, -.3, 1.14), (.41, -.3, .82), (.42, -.3, .62)], .034, MK_ROPE, L3(34, 16, 8))
    mk_knot(mb, R, (.415, -.3, .68), .04)
    with tint(mb, MK_PALE): lathe(mb, [(0, -.20, .8), (.075, -.17, 1), (.055, -.06, .85), (.02, 0, .9), (0, .01, .9)], W_PAINT[0], c=(.42, -.3, .62), n=L3(10, 7, 4))
    mk_post_foot(mb, R, .31, 7, .22, .26)
    return mb, [((-.28, -.28, 0), (.28, .28, 1.65))]
def forest_boundary_rock(R):
    """Masso muschiato con il piolo inclinato legato di corda, il nodo col legnetto e il piccolo diamante d'oro."""
    mb = MB()
    mk_block(mb, R, (0, 0, .28), (1.35, 1.0, .86), 8, '#3E4A4C', .62, 2.4)
    mk_block(mb, R, (-.34, -.14, .2), (.66, .6, .6), -25, '#46505A', .55, 2.8); mk_block(mb, R, (.45, .02, .14), (.6, .55, .42), 30, '#424660', .55, 3.)
    for x, y, z in ((-.2, -.1, .68), (.05, .05, .70), (-.38, -.2, .5), (-.05, -.35, .58), (.2, .2, .65), (-.45, .1, .5)): mk_moss(mb, R, x, y, z, .14, .1, 4, (.07, .14))
    a, b = Vector((.12, -.05, .50)), Vector((.40, -.1, 1.24)); d = (b-a).normalized()
    with tint(mb, MK_WOOD): log(mb, R, a, b, .17, .15, wob=.06, seg=3)
    for t, k in ((.50, 4), (.16, 2)): mk_coil(mb, a.lerp(b, t), d, .185, k, .03, 1.9)
    mk_rope(mb, [(.30, -.27, .86), (.46, -.40, .66), (.43, -.55, .34), (.44, -.6, .14)], .03); mk_rope(mb, [(.22, -.22, .76), (.3, -.44, .5), (.40, -.55, .3), (.62, -.6, .08)], .028)
    mk_knot(mb, R, (.43, -.57, .2), .07)
    with tint(mb, MK_PALE): log(mb, R, (.24, -.66, .12), (.68, -.56, .08), .045, .038, wob=.08)
    mk_diamond(mb, -.02, -.52, .36, .14, .16)
    for i in range(L3(9, 5, 3)):
        a_ = 6.283*i/L3(9, 5, 3); mk_grass(mb, R, math.cos(a_)*.72, math.sin(a_)*.56, 0, 12, (.07, .22), .1)
    fern(mb, R, .68, .1, .05, .42); fern(mb, R, -.66, -.2, .02, .3); mk_needles(mb, R, 0, 0, .75, .6, 22)
    return mb, [((-.65, -.5, 0), (.7, .5, .65)), ((.1, -.25, .65), (.55, .1, 1.2))]
def forest_clacker_post(R):
    """Palo storto col tettuccio a due falde, due battole di legno appese, corda con anello, zoccolo di pietre."""
    mb = MB(); px = .62
    mk_tube(mb, R, [(px, 0, 0), (px+.04, 0, .5), (px+.13, 0, 1.1), (px-.02, 0, 1.75), (px+.03, 0, 2.35), (px-.06, 0, 2.72)], lambda t: lerp(.18, .125, t), m=L3(16, 8, 5), n=L3(14, 8, 5), ridge=.12)
    with tint(mb, MK_WOOD): log(mb, R, (px+.1, -.02, 1.35), (px+.3, -.05, 1.62), .06, .03, wob=.2)
    mk_diamond(mb, px+.09, -.17, 1.3, .09, .11)
    mk_coil(mb, (px+.02, 0, 2.08), (0, 0, 1), .175, 4, .028); mk_coil(mb, (px+.02, 0, .52), (0, 0, 1), .19, 3, .03)
    timber(mb, R, (-.72, -.1, 2.44), (px+.25, -.1, 2.44), .15, .16, MK_WOOD, (0, 0, 1))
    timber(mb, R, (px-.03, -.02, 1.92), (.2, -.08, 2.38), .11, .12, MK_DARK, (0, 1, 0))
    mk_roof(mb, R, -.98, .72, .55, -.05, 2.73, 3.26, .25, .2, .19)
    for x in (-.88, .62):
        for sg in (-1, 1): timber(mb, R, (x, -.05+sg*.48, 2.73), (x, -.05, 3.14), .08, .09, MK_DARK, (1, 0, 0))
        timber(mb, R, (x, -.5, 2.70), (x, .4, 2.70), .08, .1, MK_WOOD, (1, 0, 0))
    timber(mb, R, (-.9, -.05, 2.66), (.65, -.05, 2.66), .1, .12, MK_WOOD, (0, 0, 1))
    for x in (-.55, .15): timber(mb, R, (x, -.08, 2.46), (-.2, -.08, 2.96), .07, .08, MK_DARK, (0, 1, 0))
    timber(mb, R, (-.2, -.08, 2.45), (-.2, -.08, 2.98), .09, .09, MK_DARK, (0, 1, 0))
    for x, z in ((-.55, 2.02), (.16, 2.08)):
        cord(mb, [Vector((x, -.12, 2.40)), Vector((x, -.12, z))], .022, MK_ROPE); mk_coil(mb, (x, -.1, 2.44), (1, 0, 0), .11, 3, .022)
        with tint(mb, '#A85E32'): lathe(mb, [(0, -.62, .6), (.135, -.62, .9), (.14, -.55, 1.1), (.105, -.06, 1.05), (.085, 0, .9), (0, .0, .9)], W_PAINT[2], c=(x, -.12, z), n=L3(14, 9, 6))
        mk_ring(mb, (x, -.12, z-.54), .138, .014, (0, 0, 1), MK_DARK)
        with tint(mb, MK_DARK): lathe(mb, [(0, -.09, .8), (.04, -.05, 1.1), (0, 0, 1)], PLASTER, c=(x, -.12, z-.62), n=L3(8, 6, 4))
    mk_rope(mb, [(-.2, -.2, 2.40), (-.19, -.2, 1.7), (-.2, -.2, .98)], .03); mk_knot(mb, R, (-.2, -.2, 1.04), .045)
    mk_ring(mb, (-.2, -.2, .83), .14, .034, (0, 1, 0), MK_ROPE)
    mk_block(mb, R, (px, -.02, .2), (.62, .56, .44), 8, '#3E4A48', .5, 6.); mk_base(mb, R, px, 0, .32, 6, .18, .24); mk_moss(mb, R, px, -.05, .42, .25, .2, 8, (.05, .11))
    fern(mb, R, px+.48, -.1, .02, .4)
    return mb, [((px-.3, -.3, 0), (px+.3, .3, 2.7)), ((-.98, -.6, 2.65), (.72, .5, 3.28))]
def forest_drum_frame(R):
    """Tamburo di tronco appeso fra due cavalletti a X, legato con quattro corde, col mazzuolo pendente e i piedi fra pietre e felci."""
    mb = MB(); X = 1.55; zb = 2.18
    for sg in (-1, 1):
        x = sg*X
        for s_ in (-1, 1):
            foot, tip = Vector((x+s_*sg*.34+s_*.12*0, s_*.62, 0)), Vector((x-sg*.05-s_*.0, -s_*.17, 2.62))
            foot = Vector((x+sg*(.30 if s_ < 0 else -.30), s_*.55, 0)); tip = Vector((x-sg*(.08 if s_ < 0 else -.08), -s_*.16, 2.62))
            with tint(mb, MK_WOOD): log(mb, R, foot, tip, .14, .12, wob=.09, seg=4)
            mk_block(mb, R, (foot.x, foot.y, .1), (.46, .42, .28), R.uniform(-30, 30), R.choice(MK_STONE), .55, 4.5)
            mk_coil(mb, foot.lerp(tip, .13), tip-foot, .15, 2, .024); mk_moss(mb, R, foot.x, foot.y, .24, .12, .1, 3)
            mk_grass(mb, R, foot.x+.2*sg, foot.y-.1, 0, 14, (.1, .26), .13)
        mk_coil(mb, (x, 0, zb), (1, 0, 0), .25, 3, .03); mk_cross(mb, (x, 0, zb), .24, .34, .028)
        fern(mb, R, x+sg*.42, -.35, .02, .5); mk_needles(mb, R, x, -.2, .5, .6, 18)
    mk_root(mb, R, [(X+.3, -.45, .25), (X+.0, -.75, .08), (X-.4, -.85, -.01)], .08, .02)
    with tint(mb, '#8A4626'): log(mb, R, (-X-.36, 0, zb), (X+.36, 0, zb), .125, .12, wob=.07, seg=6)
    mk_drum(mb, R, (0, 0, 1.22), .43, 1.55, 6)
    mk_diamond(mb, .25, -.47, 1.30, .11, .13)
    for x in (-.48, .48):
        mk_coil(mb, (x, 0, 1.22), (1, 0, 0), .49, 2, .03, 2.0)
        for y in (-.07, .07): mk_rope(mb, [(x, y, zb+.1), (x, y*1.3, 1.88), (x, y*.8, 1.66)], .028)
        mk_knot(mb, R, (x, -.1, 1.70), .058); mk_coil(mb, (x, 0, zb), (1, 0, 0), .15, 3, .026)
    mk_rope(mb, [(-.25, -.42, .82), (-.2, -.42, .48), (-.05, -.42, .36), (.08, -.42, .40)], .024)
    cord(mb, [Vector((.40, -.45, .9)), Vector((.41, -.46, .62))], .024, MK_ROPE); mk_knot(mb, R, (.41, -.46, .66), .035)
    with tint(mb, MK_PALE): lathe(mb, [(0, -.40, .7), (.075, -.39, 1), (.06, -.30, .9), (.028, -.14, 1), (.035, 0, 1), (0, .01, .9)], W_PAINT[0], c=(.41, -.46, .62), n=L3(12, 8, 5))
    return mb, [((-X-.45, -.65, 0), (-X+.45, .65, 2.4)), ((X-.45, -.65, 0), (X+.45, .65, 2.4)), ((-.8, -.46, .78), (.8, .46, 1.68))]
def mk_stump(mb, R, rf, hf, n=None, m=None, col=('#8E4E2C', '#B8703C', '#54281A'), nr=23, lean=(0, 0), moss=.0, sd=None):
    """Ceppo di cedro: rf(t, a) = raggio, hf(a) = altezza del taglio; coste di corteccia verticali, orlo a schegge, legno vivo in testa."""
    n = n or L3(96, 48, 20); m = m or L3(14, 7, 3); sd = R.uniform(0, 80) if sd is None else sd; G, C_ = [], []; a_, b_, d_ = (hx(q) for q in col)
    for i in range(m+1):
        t = i/m; g_, c_ = [], []
        for k in range(n):
            a = 6.283*k/n; w = a*nr+2.2*n3((math.cos(a)*3, math.sin(a)*3, t*1.6+sd), 1.)*2+1.4*math.sin(t*3+a*5); g = min(1, abs(math.sin(w*.5))*1.5)
            if C.lod == 2: g = .7
            r = rf(t, a)*(1+.075*(g-1)+.05*n3((math.cos(a)*4, math.sin(a)*4, t*2+sd), 1.)); h = hf(a)
            g_.append(Vector((math.cos(a)*r+lean[0]*t, math.sin(a)*r+lean[1]*t, h*t-(.0 if i else .05))))
            q = .5+.5*n3((math.cos(a)*9, math.sin(a)*9, t*2.5), 1., sd+3); c = mix3(d_, mix3(a_, b_, q*g), .08+.92*g**1.5)
            mo = step01(.15, .65, n3((math.cos(a)*3, math.sin(a)*3, t*5+sd), 1.)+moss+.5*step01(.22, .0, t)-.55)
            c_.append(tuple(z*(.78+.26*step01(0, .35, t)) for z in mix3(c, hx('#56702A'), mo)))
        G.append(g_); C_.append(c_)
    o = getattr(mb, 't', None); mb.t = None; bark_grid(mb, G, C_, max(1, round(rf(.5, 0)*3)), 1./m*2, caps=False)
    top = G[-1]; ctr = sum(top, Vector())/n; ctr.z = min(p.z for p in top)-.04; inner = [ctr+(p-ctr)*.86+Vector((0, 0, (ctr.z-p.z)*.62)) for p in top]
    E = ENDS[0]; U = lambda s_: [uv(E, .5+s_*math.cos(6.283*k/n), .5+s_*math.sin(6.283*k/n)) for k in range(n)]; raw = hx('#94562E')
    mb.add(list(top)+inner+[ctr], [(k, (k+1) % n, n+(k+1) % n, n+k) for k in range(n)]+[(n+k, n+(k+1) % n, 2*n) for k in range(n)], U(.48)+U(.40)+[uv(E, .5, .5)], [tuple(z*.7 for z in raw)]*n+[tuple(z*.85 for z in raw)]*n+[raw], smooth=False); mb.t = o
    return G
def forest_carved_face_stump(R):
    """Ceppo cavo con il volto intagliato che dorme, radici nodose, pietre e felci ai piedi."""
    mb = MB()
    hf = lambda a: 1.95+.22*abs(n3((math.cos(a)*6, math.sin(a)*6, 1), 1.))+.30*max(0, n3((math.cos(a)*3, math.sin(a)*3, 7), 1.))+.18*max(0, math.sin(a))+.16*max(0, -math.cos(a-0.3))**6
    rf = lambda t, a: lerp(1.10, .80, min(1, t*1.6))*(1+.10*math.sin(a*5+1)*(1-t))*(1-.16*max(0, -math.sin(a))**3*step01(.1, .4, t))
    mk_stump(mb, R, rf, hf, col=('#7E4428', '#A86838', '#4E2416'), moss=.05)
    mk_slats(mb, R, rf, hf, 30, h=(.12, .45), w=.22)
    y = -.90; W_ = '#9A5A30'
    mk_slab(mb, [(-.46, .42), (-.24, .26), (.24, .26), (.46, .42), (.54, 1.05), (.56, 1.55), (.40, 1.98), (.12, 2.07), (-.16, 2.02), (-.44, 1.94), (-.56, 1.52), (-.54, 1.02)], y, y+.34, W_, .95)
    mk_slab(mb, [(-.54, 1.47), (-.09, 1.40), (.0, 1.46), (.09, 1.40), (.54, 1.47), (.52, 1.62), (.08, 1.62), (.0, 1.68), (-.08, 1.62), (-.52, 1.62)], y-.13, y, '#A26232', 1.05, .5)
    for sg in (-1, 1):                                                                            # occhiaie, palpebre chiuse, zigomi
        X = lambda pts: [(sg*x, z) for x, z in pts][::sg]
        mk_slab(mb, X([(.09, 1.30), (.20, 1.22), (.36, 1.25), (.47, 1.38), (.30, 1.40)]), y-.055, y, '#B06C38', 1.05, .5)
        mk_stroke(mb, [(sg*.10, 1.315), (sg*.22, 1.268), (sg*.34, 1.285), (sg*.45, 1.37)], y-.06, .035, '#2E140C')
        mk_slab(mb, X([(.18, .98), (.47, 1.16), (.50, 1.26), (.34, 1.16), (.20, 1.12)]), y-.04, y, W_, 1.0, .55)
        mk_stroke(mb, [(sg*.17, .95), (sg*.30, .80), (sg*.33, .62)], y-.006, .022, '#4A2414')
    # naso a cuneo
    V = [(-.085, y, 1.50), (.085, y, 1.50), (.155, y, .90), (-.155, y, .90), (-.05, y-.16, 1.46), (.05, y-.16, 1.46), (.10, y-.27, .95), (-.10, y-.27, .95)]
    with tint(mb, '#A86434'):
        for f, q in (((4, 7, 6, 5), 1.1), ((0, 3, 7, 4), .72), ((5, 6, 2, 1), .9), ((7, 3, 2, 6), .5), ((0, 4, 5, 1), 1.)): mb.add([V[i] for i in f], [(0, 1, 2, 3)], [uv(W_PAINT[1], *p) for p in ((.2, .2), (.4, .2), (.4, .6), (.2, .6))], [q]*4, smooth=False)
    mk_slab(mb, [(-.27, .70), (.27, .70), (.22, .78), (-.22, .78)], y-.07, y, '#AE6C3A', 1.05, .5)
    mk_stroke(mb, [(-.30, .655), (-.18, .69), (.18, .69), (.30, .655)], y-.075, .032, '#2E140C')
    mk_slab(mb, [(-.20, .56), (.20, .56), (.24, .65), (-.24, .65)], y-.06, y, W_, .9, .5)
    mk_stroke(mb, [(-.14, .42), (.14, .42)], y-.006, .02, '#4A2414'); mk_stroke(mb, [(0, 2.05), (.0, 1.72)], y-.006, .02, '#4A2414')
    for sg in (-1, 1): mk_stroke(mb, [(sg*.46, 1.70), (sg*.26, 1.78), (sg*.09, 1.74)], y-.006, .022, '#4A2414')
    mk_grooves(mb, R, 0, y, .45, 1.95, .44, 20)
    # radici
    for a, r0, l, z in ((-2.15, .25, 1.05, 1.15), (-1.0, .26, 1.0, 1.05), (-2.75, .24, .95, .95), (-.35, .25, .9, .9), (.45, .2, .85, .7), (2.6, .2, .8, .7), (1.6, .18, .7, .55), (-1.72, .14, .75, .42), (-1.38, .13, .8, .4), (3.4, .2, .9, .8)):
        c, s_ = math.cos(a), math.sin(a); j = R.uniform(-.25, .25); c2, s2 = math.cos(a+j), math.sin(a+j)
        mk_root(mb, R, [(c*.78, s_*.78, z+.15), (c*1.02, s_*1.02, z*.55), (c2*1.3, s2*1.3, .17), (c2*(1.05+l*.85), s2*(1.05+l*.85), .0)], r0*.9, .07, m=L3(11, 6, 4))
        if r0 > .2: mk_root(mb, R, [(c*.9, s_*.9, z*.7), (math.cos(a-.3)*1.3, math.sin(a-.3)*1.3, .2), (math.cos(a-.38)*1.75, math.sin(a-.38)*1.75, -.02)], r0*.42, .02, m=L3(8, 5, 3))
    for sg in (-1, 1): mk_root(mb, R, [(sg*.56, -.82, 1.95), (sg*.64, -.90, 1.4), (sg*.60, -.99, .8), (sg*.82, -1.15, .3), (sg*1.2, -1.45, .0)], .13, .03, m=L3(12, 7, 4))
    for i in range(14):
        a = 6.283*(i+.3)/14; q = R.uniform(1.2, 1.55)
        if abs(a-4.71) < .25: q = 1.35
        mk_block(mb, R, (math.cos(a)*q, math.sin(a)*q, .11), (R.uniform(.3, .55), R.uniform(.26, .4), R.uniform(.22, .38)), math.degrees(a)+90, R.choice(MK_STONE), .5, 4.5, (R.uniform(-10, 10), R.uniform(-10, 10)))
    for a in (-.3, -2.8, .6, 2.5, -2.3):
        fern(mb, R, math.cos(a)*1.45, math.sin(a)*1.45, .12, R.uniform(.5, .7))
    for i in range(L3(12, 7, 3)):
        a = R.uniform(0, 6.28); mk_grass(mb, R, math.cos(a)*1.6, math.sin(a)*1.6, 0, 12, (.08, .24), .12)
    mk_moss(mb, R, 0, 0, .55, 1.0, 1.0, 14, (.08, .16)); mk_needles(mb, R, 0, -.2, 1.8, 1.6, 50); mk_done(mb, R, 0, -1.7)
    return mb, [((-1.0, -1.0, 0), (1.0, .95, 2.1)), ((-1.5, -1.5, 0), (1.5, 1.4, .3))]
def forest_bell_post(R):
    """Palo col tettuccio di scandole, braccio con la saetta curva legata, campana di bronzo col batacchio a corda."""
    mb = MB(); px = -.45
    mk_loft(mb, R, [(0, .17, .75), (.5, .145, .95), (2.55, .135, 1), (2.9, .12, .95)], MK_WOOD, (px, 0), cham=.3)
    mk_grooves(mb, R, px, -.14, .5, 2.4, .1, 16); mk_diamond(mb, px, -.15, 1.55, .08, .1) if False else None
    with tint(mb, MK_WOOD): log(mb, R, (px-.12, -.02, 1.55), (px-.24, -.04, 1.72), .045, .025, wob=.2)
    timber(mb, R, (px-.4, 0, 2.62), (.78, 0, 2.62), .17, .18, '#A0582E', (0, 0, 1), .03)
    Q = spline([(px+.06, -.03, 1.75), (px+.18, -.03, 2.22), (px+.42, -.02, 2.46), (.45, 0, 2.60)], L3(10, 6, 4))[0]
    with tint(mb, '#96542C'):
        for a, b in zip(Q, Q[1:]): log(mb, R, a, b+(b-a)*.1, .085, .085, wob=.08, seg=1, ends=(0, 0))
    for t in (.12, .55):
        i = int(t*(len(Q)-1)); mk_coil(mb, Q[i].lerp(Q[i+1], .5), Q[i+1]-Q[i], .10, 3, .024)
    mk_coil(mb, (px+.02, -.02, 1.80), (0, 0, 1), .175, 4, .026); mk_coil(mb, (.32, 0, 2.62), (1, 0, 0), .135, 4, .026)
    mk_roof(mb, R, -1.15, .12, .56, 0, 2.80, 3.24, .5, .2, .18)
    timber(mb, R, (px, -.48, 2.77), (px, .48, 2.77), .09, .1, MK_DARK, (1, 0, 0))
    for sg in (-1, 1): timber(mb, R, (px, sg*.45, 2.78), (px, 0, 3.14), .08, .09, MK_DARK, (1, 0, 0))
    cord(mb, [Vector((.48, 0, 2.54)), Vector((.48, 0, 2.3))], .03, MK_ROPE); mk_coil(mb, (.48, 0, 2.62), (1, 0, 0), .12, 3, .022)
    mk_bell(mb, R, .48, 0, 1.55, .42, .36)
    mk_block(mb, R, (px, 0, .17), (.56, .52, .40), -6, '#3E4A48', .55, 6.); mk_base(mb, R, px, 0, .3, 6, .15, .22); mk_moss(mb, R, px, -.05, .37, .22, .18, 8, (.05, .1))
    fern(mb, R, px+.45, .0, .02, .35); mk_needles(mb, R, px, -.2, .55, .4, 16)
    return mb, [((px-.28, -.28, 0), (px+.28, .28, 2.75)), ((.05, -.45, 1.3), (.9, .45, 2.3))]
# ====================== tavola 112: oggetti di rito e memoria
def mk_token(mb, R, kind, w, h, th=.045, col='#94522C', gold=False):
    """Gettone intagliato nel piano XZ (faccia verso -Y): disco, quadro nel disco, foglia, freccia, tavoletta."""
    if kind in ('disc', 'target', 'eye'):
        pts = mk_arc(0, 0, w/2, 0, 6.283, L3(22, 12, 8), h/w)[:-1]
    elif kind == 'leaf':
        pts = [(0, -h/2), (w*.34, -h*.26), (w/2, h*.04), (w*.34, h*.28), (0, h/2), (-w*.34, h*.28), (-w/2, h*.04), (-w*.34, -h*.26)]
    elif kind == 'arrow': pts = [(0, -h/2), (w/2, -h*.22), (w/2, h*.5), (-w/2, h*.5), (-w/2, -h*.22)]
    else: pts = [(-w*.42, -h/2), (w*.42, -h/2), (w/2, h/2), (-w/2, h/2)]
    mk_slab(mb, pts, -th/2, th/2, col, 1., .6, True)
    k = w*.055; y = -th/2-.003; D = '#3E1C10'; lt = '#C88A50'
    mk_stroke(mb, [(x*.84, z*.86) for x, z in pts+pts[:1]], y, k*.8, D)
    if C.lod < 2:
        if kind == 'disc':
            for q in (.30, .18): mk_stroke(mb, mk_arc(0, 0, w*q), y, k, D); mk_stroke(mb, mk_arc(k*.5, k*.5, w*q), y-.001, k*.4, lt)
            mk_stroke(mb, mk_arc(0, 0, w*.05, n=6), y, k*1.4, D); mk_stroke(mb, mk_arc(0, -w*.36, w*.2, .2, 2.94), y, k, D)
        elif kind == 'target':
            for q in (.27, .13): mk_stroke(mb, [(0, -w*q), (w*q, 0), (0, w*q), (-w*q, 0), (0, -w*q), (w*q, 0)], y, k, D)
        elif kind == 'eye':
            mk_stroke(mb, [(-w*.3, 0), (-w*.1, w*.17), (w*.1, w*.17), (w*.3, 0), (w*.1, -w*.17), (-w*.1, -w*.17), (-w*.3, 0)], y, k, D); mk_stroke(mb, [(-w*.22, 0), (w*.22, 0)], y, k, D)
        elif kind == 'leaf':
            mk_stroke(mb, [(0, -h*.38), (0, h*.38)], y, k, D)
            for i in range(4): z = -h*.22+h*.14*i; mk_stroke(mb, [(-w*.28, z+h*.11), (0, z), (w*.28, z+h*.11)], y-.001, k*.8, D)
        else:
            for i in range(3):
                z = -h*.18+h*.19*i; mk_stroke(mb, [(-w*.34, z+h*.13), (0, z-h*.01), (w*.34, z+h*.13)], y-.001, k*1.3, MK_GOLD if gold and i == 1 else D)
                mk_stroke(mb, [(-w*.34, z+h*.17), (0, z+h*.03), (w*.34, z+h*.17)], y-.002, k*.5, lt)
    if kind != 'disc' or True:
        with tint(mb, '#1E0E08'): mk_stroke(mb, mk_arc(0, h*.40, w*.05, n=6), y-.002, k*1.2, '#1E0E08')
def forest_stump_shrine(R):
    """Santuario nel ceppo di un grande cedro: zoccolo di pietre muschiate, sportello a chevron, mensa di pietra, nicchia col tettuccio a capanna, candela, ciotola, sassi impilati, nastri e la grossa corda."""
    mb = MB(); H = 5.9
    hf = lambda a: H*(.94+.05*abs(n3((math.cos(a)*7, math.sin(a)*7, 1), 1.))+.05*n3((math.cos(a)*2, math.sin(a)*2, 9), 1.))+.3*max(0, math.sin(a*1+.6))-.0*a
    def rf(t, a):
        t = max(0., min(1., t)); flare = lerp(1.38, 1.0, step01(0, .42, t))-.04*t
        lobes = 1+.11*math.sin(a*7+1.3)*(1-t)**1.5+.05*math.sin(a*11)*(1-t)
        r = 2.18*flare*lobes; sa = math.sin(a)
        if sa < -.2:                                                                              # facciata piana dietro il santuario
            front = (1.55+.15*t)/-sa; r = min(r, lerp(r, front, step01(-.45, -.8, sa)))
        return r
    cy = .9
    with put(mb, 0, cy, 0):
        mk_stump(mb, R, rf, hf, L3(72, 44, 22), L3(8, 7, 4), ('#8A482A', '#B46A38', '#4C2214'), 34, moss=-.02)
        mk_slats(mb, R, rf, hf, 30, h=(.2, .65), w=.42)
        for a, l, r0 in ((-2.55, 1.6, .36), (-.6, 1.5, .34), (-3.0, 1.4, .3), (-.05, 1.5, .34), (.7, 1.3, .3), (2.4, 1.3, .3), (1.55, 1.1, .28)):
            c, s_ = math.cos(a), math.sin(a); mk_root(mb, R, [(c*2.3, s_*2.3, 1.5), (c*3.25, s_*3.25, .55), (c*(2.8+l*.55), s_*(2.8+l*.55), .14), (c*(2.8+l*.8), s_*(2.8+l*.8), -.08)], r0*1.15, .13)
    f = -1.25                                                                                     # piano della facciata
    # zoccolo di pietre ai lati e mensa
    for sg in (-1, 1):
        z = 0.
        for row, (h, w) in enumerate(((.5, .95), (.48, .8), (.46, .7), (.44, .62))):
            x = sg*(.92+w/2-.04*row)
            mk_block(mb, R, (x, f+.02+.04*row, z+h/2), (w, .95, h*1.08), R.uniform(-3, 3), R.choice(('#46504A', '#3E4844', '#525258')), .42, 7.)
            z += h*.98
        mk_block(mb, R, (sg*2.05, f+.25, .2), (.7, .8, .46), sg*14, R.choice(MK_STONE), .55, 5.)
        mk_block(mb, R, (sg*2.55, f-.05, .1), (.42, .4, .26), sg*30, R.choice(MK_STONE), .6, 3.5)
    mk_block(mb, R, (0, f-.04, 1.99), (2.75, 1.05, .28), 0, '#6E6A70', .15, 9.)
    mk_block(mb, R, (0, f-.35, .08), (1.9, .55, .2), 0, '#525258', .35, 8.)
    # sportello intagliato
    d = f-.42
    mk_slab(mb, [(-.82, .18), (.82, .18), (.82, 1.82), (-.82, 1.82)], d, d+.4, '#8E4A28', .95, .55)
    for x in (-.86, .86): timber(mb, R, (x, d-.03, .15), (x, d-.03, 1.86), .15, .12, MK_WOOD)
    for z in (.24, 1.77): timber(mb, R, (-.9, d-.04, z), (.9, d-.04, z), .14, .1, MK_WOOD, (0, 0, 1))
    for z0, s_ in ((.42, 1.), (.66, 1.), (.90, 1.)):
        mk_stroke(mb, [(-.76, z0+.52), (-.38, z0+.08), (0, z0+.48), (.38, z0+.08), (.76, z0+.52)], d-.008, .045, '#4A2414')
        mk_stroke(mb, [(-.76, z0+.585), (-.38, z0+.145), (0, z0+.545), (.38, z0+.145), (.76, z0+.585)], d-.009, .018, '#C8804A')
    for q in (.16, .09): mk_stroke(mb, [(0, .68-q), (q, .68), (0, .68+q), (-q, .68), (0, .68-q)], d-.01, .026, '#4A2414')
    with put(mb, -.66, d-.03, 1.22):
        with tint(mb, MK_PALE): lathe(mb, [(0, -.07, 1), (.07, -.045, 1.1), (.075, .02, .8), (0, .04, .6)], W_PAINT[0], n=L3(10, 7, 5))
    # nicchia: fondo, pareti, arco
    b = f+.30
    mk_slab(mb, [(-.95, 2.12), (.95, 2.12), (.95, 3.55), (.55, 3.95), (0, 4.08), (-.55, 3.95), (-.95, 3.55)], b, b+.3, '#70482E', .75, .5)
    for i in range(7): x = -.82+i*.27; mk_stroke(mb, [(x, 2.15), (x+R.uniform(-.02, .02), 3.6+.35*(1-abs(x)))], b-.005, .016, '#3A2014')
    for sg in (-1, 1):
        timber(mb, R, (sg*1.05, f-.36, 2.12), (sg*1.05, f-.36, 4.02), .24, .22, MK_WOOD)
        timber(mb, R, (sg*1.0, f+.2, 2.12), (sg*1.0, f+.2, 3.9), .18, .2, MK_DARK)
        for z in (2.16, 3.85): timber(mb, R, (sg*1.05, f-.42, z), (sg*1.05, f+.55, z), .14, .14, MK_DARK, (1, 0, 0))
        Q = [(sg*.95, 3.05), (sg*.82, 3.38), (sg*.55, 3.62), (sg*.22, 3.78), (0, 3.82)]
        for a, c_ in zip(Q, Q[1:]): timber(mb, R, (a[0], f-.36, a[1]), (c_[0], f-.36, c_[1]), .14, .15, '#9A582E', (0, 1, 0), .022)
        timber(mb, R, (sg*1.05, f-.47, 2.12), (sg*1.05, f-.47, 2.45), .17, .08, MK_DARK); peg(mb, R, (sg*1.05, f-.48, 3.62), r=.07)
        mk_coil(mb, (sg*1.05, f-.36, 2.28), (0, 0, 1), .17, 3, .028)
    timber(mb, R, (-1.5, f-.40, 4.04), (1.5, f-.40, 4.04), .24, .26, MK_WOOD, (0, 0, 1), .035)
    for x in (-1.36, 1.36): peg(mb, R, (x, f-.53, 4.04), r=.075)
    # tettuccio a capanna, colmo lungo Y
    zr, ze, hw = 5.28, 4.20, 1.88
    for sg in (-1, 1):
        fn = lambda u, v, sg=sg: Vector((sg*hw*(1-v), lerp(f-.85, f+.75, u), lerp(ze, zr, v)))
        ch_shakes(mb, R, fn, (0, f, 3.8), .40, .36, .045, cols=('#96522C', '#A86032', '#7E4024', '#B46C38'), lining=MK_DARK, moss=.35)
        timber(mb, R, (sg*(hw+.02), f-.82, ze-.05), (0, f-.82, zr-.03), .14, .17, MK_WOOD, (0, 1, 0), .022)
        timber(mb, R, (sg*(hw+.02), f-.84, ze-.02), (sg*(hw+.02), f+.75, ze-.02), .1, .12, MK_DARK, (1, 0, 0))
        timber(mb, R, (sg*1.25, f-.48, 4.15), (0, f-.48, 4.9), .13, .14, MK_WOOD, (0, 1, 0))
        timber(mb, R, (sg*.58, f-.46, 4.15), (sg*.2, f-.46, 4.62), .09, .1, MK_DARK, (0, 1, 0))
    mk_slab(mb, [(-1.35, 4.12), (1.35, 4.12), (0, 4.98)], f-.33, f-.25, '#5E321E', .8)
    timber(mb, R, (0, f-.48, 4.1), (0, f-.48, 5.0), .14, .14, MK_WOOD)
    timber(mb, R, (0, f-1.0, zr+.05), (0, f+.8, zr+.05), .18, .18, MK_WOOD, (0, 0, 1), .03)
    with tint(mb, MK_PALE): plank(mb, R, (0, f-1.015, zr+.05), (.17, .02, .17), bev=.004)
    mk_moss(mb, R, -1.2, f-.3, 4.62, .25, .5, 7, (.07, .14)); mk_moss(mb, R, 1.3, f+.2, 4.56, .25, .4, 6, (.07, .14)); mk_moss(mb, R, 0, f+.1, 5.38, .04, .6, 5, (.06, .11))
    # pendente a foglia
    cord(mb, [Vector((0, f-.4, 3.94)), Vector((0, f-.4, 3.45))], .026, MK_ROPE); mk_knot(mb, R, (0, f-.4, 3.52), .045); mk_coil(mb, (0, f-.4, 3.94), (1, 0, 0), .15, 2, .02)
    with put(mb, 0, f-.4, 3.08): mk_token(mb, R, 'leaf', .36, .62, .07, '#A86030')
    # candela e ciotola, gettone, sassi
    with tint(mb, '#4A4650'): lathe(mb, [(0, 0, .6), (.16, .0, .7), (.30, .09, 1.1), (.33, .20, 1.3), (.28, .21, .9), (.20, .13, .4), (0, .11, .4)], PLASTER, c=(-.56, f-.3, 2.12), n=L3(18, 10, 7))
    for i in range(L3(16, 10, 3)):
        a, q = R.uniform(0, 6.3), math.sqrt(R.random())*.21
        with tint(mb, R.choice(('#E89A28', '#F0B440', '#C87420'))): chunk(mb, R, (-.56+math.cos(a)*q, f-.3+math.sin(a)*q, 2.30+.05*(1-q*4)+R.uniform(-.01, .02)), (.09, .08, .07), False, False)
    with tint(mb, '#F6E2B0'): lathe(mb, [(.075, 0, .85), (.07, .26, 1.1), (.05, .28, 1.), (0, .27, .9)], PLASTER, c=(-.56, f-.26, 2.30), n=L3(12, 8, 5))
    cord(mb, [Vector((-.56, f-.26, 2.56)), Vector((-.56, f-.26, 2.62))], .008, '#3A2418'); mk_flame(mb, R, (-.56, f-.26, 2.60), .19, .045)
    with put(mb, -.05, f-.18, 2.30, -8): mk_token(mb, R, 'disc', .30, .32, .06, '#A86030')
    z = 2.13
    for i, (w, h) in enumerate(((.60, .15), (.48, .14), (.36, .13))):
        mk_block(mb, R, (.52+R.uniform(-.02, .02), f-.14, z+h/2), (w, w*.75, h*1.12), R.uniform(-20, 20), ('#4A3830', '#3A3438', '#52382C')[i], .0, 2.6); z += h*.95
    # nastri sulla mensa
    y0 = f-.58
    for x, w, col, l in ((.20, .24, '#1F4A34', .85), (.42, .20, '#B0341E', .80), (.60, .17, '#24503A', .62), (.92, .27, '#F4EAD0', 1.38), (1.10, .10, '#B0341E', 1.12)):
        mk_ribbon(mb, R, [(x-.12, f-.05, 2.16), (x-.04, y0+.06, 2.17), (x, y0-.02, 2.05), (x+.02, y0-.04, 2.13-l*.55), (x+.03, y0-.04, 2.13-l)], w, col)
    mk_stroke(mb, [(.83, 1.6), (.92, 1.5), (1.01, 1.6)], y0-.075, .03, '#B07A30'); mk_stroke(mb, [(.83, 1.35), (.92, 1.25), (1.01, 1.35)], y0-.075, .03, '#B07A30')
    mk_tassel(mb, R, (.52, y0-.07, 1.35), .26, .05, '#C8A050'); cord(mb, [Vector((.52, y0-.04, 1.9)), Vector((.52, y0-.07, 1.35))], .02, MK_ROPE)
    for x in (-1.38, -.05): mk_rope(mb, [(x, y0+.05, 2.16), (x+.02, y0-.02, 2.0), (x+.01, y0-.03, 1.82)], .024) if x < -1 else None
    mk_moss(mb, R, -.9, y0+.15, 2.13, .3, .08, 5, (.05, .1)); mk_moss(mb, R, .9, f, 2.13, .4, .3, 4, (.05, .1))
    # fascia di stoffa e corda grossa sul fianco sinistro, avvolte sul ceppo
    def hug(a, z, off=.09):
        r = rf(z/H, a)+off; return (math.cos(a)*r, cy+math.sin(a)*r, z)
    for dz, col, w in ((0, '#B0341E', .34), (-.16, '#1F4A34', .22)):
        mk_ribbon(mb, R, [hug(math.radians(a), z+dz, .11 if dz == 0 else .08) for a, z in ((163, 4.25), (181, 3.95), (199, 3.65), (215, 3.35), (231, 3.18))], w, col, L3(20, 10, 5), (0, 0, 1), False)
    k = hug(math.radians(214), 3.34, .22); mk_knot(mb, R, k, .15, '#B0341E')
    mk_ribbon(mb, R, [k, (k[0]+.1, k[1]-.25, 2.7), (k[0]+.16, k[1]-.3, 1.95)], .27, '#B0341E', side=(1, 0, 0)); mk_ribbon(mb, R, [k, (k[0]-.18, k[1]-.2, 2.75), (k[0]-.32, k[1]-.24, 2.15)], .25, '#1F4A34', side=(1, -.3, 0))
    for dz in (0, .1):
        mk_rope(mb, [hug(math.radians(a), z+dz, .14) for a, z in ((170, 2.75), (188, 2.35), (206, 1.85), (222, 1.38), (234, 1.12))], .066, MK_ROPE, L3(22, 16, 8))
    k = hug(math.radians(233), 1.14, .2); mk_knot(mb, R, k, .13); mk_tassel(mb, R, (k[0], k[1]-.08, k[2]-.12), .6, .1)
    # verde
    for a, z, s_ in ((200, 4.6, .65), (190, 3.0, .6), (-22, 1.9, .65), (-15, .5, .55), (215, 5.2, .5)):
        p = hug(math.radians(a), z, .0); fern(mb, R, p[0], p[1]-.05, p[2], s_, 4);
        for _ in range(L3(3, 2, 0)): cushion(mb, R, Vector(p)+Vector((R.uniform(-.2, .2), R.uniform(-.2, .2), R.uniform(-.2, .1))), R.uniform(.1, .18), R.choice(MK_MOSSC))
    for x, y, s_ in ((-2.5, f-.1, .6), (2.55, f+.1, .55), (-1.9, f-.55, .4)):
        fern(mb, R, x, y, .02, s_, 5)
    for x in (-2.9, -2.2, -1.45, 1.4, 2.2, 3.0): mk_grass(mb, R, x, f-.55-R.uniform(0, .2), 0, 9, (.1, .28), .2)
    mk_needles(mb, R, 0, f-.55, 2.6, .5, 20); mk_done(mb, R, 1.0, f-.8)
    return mb, [((-2.6, -.75, 0), (2.6, 3.9, H*.9)), ((-1.9, f-.6, 0), (1.9, -.75, 2.1)), ((-1.2, f-.5, 2.1), (-.9, -.75, 4.0)), ((.9, f-.5, 2.1), (1.2, -.75, 4.0)), ((-3.3, -.1, 0), (3.3, 2.6, 1.6))]
def forest_ribboned_stump(R):
    """Ceppo inclinato fasciato di corde intrecciate, con nastri rossi, verdi e crema, il medaglione e il gettone a chevron."""
    mb = MB(); H = 2.55; lx = .42
    hf = lambda a: H+.20*abs(n3((math.cos(a)*7, math.sin(a)*7, 4), 1.))+.12*n3((math.cos(a)*2, math.sin(a)*2, 2), 1.)+.2*math.cos(a-.2)*-1*.6
    rf = lambda t, a: lerp(1.25, .98, step01(0, .5, t))*(1+.09*math.sin(a*6)*(1-t)**2)-.06*t
    mk_stump(mb, R, rf, hf, col=('#8E462A', '#B8683A', '#4E2214'), lean=(lx, 0), nr=26, moss=-.12)
    mk_slats(mb, R, rf, hf, 28, lx=lx, h=(.1, .36), w=.24)
    def hug(a, z, off=.06): t = z/H; r = rf(t, a)+off; return Vector((math.cos(a)*r+lx*t, math.sin(a)*r, z))
    m = L3(34, 18, 9)
    for z0, tl, ph in ((1.92, .16, 0), (1.74, -.10, 1.5), (1.60, .20, 3.0)):
        cord(mb, [hug(a, z0+tl*math.cos(a+ph), .075+.015*math.sin(a*3+ph)) for a in (6.283*i/m for i in range(m+1))], .048, MK_ROPE)
    kn = hug(math.radians(252), 1.80, .14); mk_knot(mb, R, kn, .11, '#1F4A34'); mk_knot(mb, R, hug(math.radians(238), 1.88, .13), .08); mk_knot(mb, R, hug(math.radians(303), 1.33, .13), .09)
    for a0, z0, off, w, col, dx, l in ((252, 1.82, .14, .25, '#1F4A34', -.05, 1.65), (240, 1.83, .13, .21, '#B0341E', -.36, 1.66), (232, 1.80, .11, .17, '#F6EED8', -.55, 1.15), (262, 1.78, .10, .12, '#F2E6C4', .28, .75),
                                     (302, 1.30, .12, .20, '#F6EED8', .30, 1.2), (340, 1.66, .12, .24, '#B0341E', .22, 1.05), (208, 1.76, .10, .18, '#B0341E', -.35, .85), (214, 1.72, .08, .15, '#F2E6C4', -.55, .9)):
        a = math.radians(a0); p = hug(a, z0, off); o = Vector((math.cos(a), math.sin(a), 0)); s_ = Vector((-o.y, o.x, 0))
        z1 = max(.06, z0-l); q = hug(a, max(.1, z1+.25), .17)+Vector((dx*.7, 0, 0))
        e = hug(a, max(.05, z1), .34)+Vector((dx, 0, 0))
        mk_ribbon(mb, R, [p, hug(a, (z0+q.z)/2+.1, .14)+Vector((dx*.3, 0, 0)), q, e]+([Vector((e.x+dx*.3, e.y-.18, .03))] if z1 < .2 else []), w, col, side=s_)
    # medaglione tondo e gettone
    a = math.radians(236); p = hug(a, 1.30, .2)
    cord(mb, [hug(math.radians(238), 1.86, .13), p+Vector((0, 0, .2))], .022, MK_ROPE)
    with put(mb, p.x, p.y, p.z, -34): mk_token(mb, R, 'disc', .36, .36, .07, '#A87434')
    a = math.radians(302); p = hug(a, .78, .2)
    cord(mb, [hug(math.radians(303), 1.33, .14), p+Vector((0, 0, .4))], .024, MK_ROPE)
    with put(mb, p.x, p.y, p.z, 26, -8, 9): mk_token(mb, R, 'arrow', .40, .82, .08, '#A86A38')
    for a_, l, r0 in ((200, 1.0, .18), (335, .9, .17), (265, .6, .1), (90, .8, .16), (30, .8, .16)):
        a = math.radians(a_); c, s_ = math.cos(a), math.sin(a); mk_root(mb, R, [(c*1.0, s_*1.0, .55), (c*1.3, s_*1.3, .2), (c*(1.2+l*.6), s_*(1.2+l*.6), .02)], r0, .03)
    for x, y in ((1.15, -.75), (-1.2, -.55), (1.45, .15)): mk_block(mb, R, (x, y, .1), (.4, .34, .26), R.uniform(-40, 40), R.choice(MK_STONE), .55, 3.5)
    for a in (210, 250, 290, 330, 160, 20):
        q = hug(math.radians(a), .1, .1); mk_grass(mb, R, q.x, q.y, 0, 14, (.08, .24), .14); mk_moss(mb, R, q.x, q.y, .16, .18, .12, 3)
    for a, z in ((222, 1.05), (315, .95), (345, .5)):
        q = hug(math.radians(a), z, .0); fern(mb, R, q.x, q.y, q.z, .32)
    mk_needles(mb, R, 0, 0, 1.45, 1.35, 65); mk_done(mb, R, 0, -1.4)
    return mb, [((-1.0, -1.0, 0), (1.3, 1.0, 2.5))]
def forest_incense_bowl(R):
    """Braciere dell'incenso: ciotola di pietra scura muschiata con la spirale, sgabello di legno legato, resina d'ambra, due bastoncini, coppetta d'ottone."""
    mb = MB(); zt = .40
    for x in (-.52, .52):
        for y in (-.36, .36):
            timber(mb, R, (x, y, 0), (x*.96, y*.96, zt-.02), .14, .14, MK_WOOD)
            mk_coil(mb, (x*.965, y*.965, zt-.14), (0, 0, 1), .097, 3, .02)
    for y in (-.36, .36): timber(mb, R, (-.72, y, zt-.01), (.72, y, zt-.01), .14, .13, MK_WOOD, (0, 0, 1), .022)
    for y in (-.20, -.02, .18): timber(mb, R, (-.62, y, zt+.04), (.62, y, zt+.04), .17, .06, '#A0582E', (0, 1, 0), .012)
    for x in (-.52, .52): timber(mb, R, (x, -.46, zt+.015), (x, .46, zt+.015), .09, .08, MK_DARK, (1, 0, 0))
    z = zt+.07; n = L3(34, 18, 10)
    with tint(mb, '#3E4638'):
        lathe(mb, [(0, 0, .5), (.38, .0, .7), (.45, .05, 1.0), (.47, .16, 1.15), (.445, .21, .8), (.43, .23, .45), (.47, .25, .9), (.50, .34, 1.25), (.47, .41, 1.2), (.40, .43, 1.0), (.33, .39, .55), (.28, .30, .4), (0, .28, .4)], PLASTER, c=(0, 0, z), n=n, wob=.04, seed=3)
    mk_stroke(mb, mk_arc(.02, z+.11, .085, 0, 5.2, L3(14, 8, 5)), -.485, .012, '#222C1C'); mk_stroke(mb, [(.105, z+.11), (.12, z+.165), (.30, z+.165)], -.478, .012, '#222C1C'); mk_stroke(mb, [(-.3, z+.07), (-.07, z+.07), (-.05, z+.12)], -.478, .012, '#222C1C')
    for _ in range(L3(22, 9, 2)):
        a = R.uniform(0, 6.28); r, h = R.choice(((.46, .41), (.48, .10), (.47, .33))); cushion(mb, R, Vector((math.cos(a)*r*.96, math.sin(a)*r*.96, z+h)), R.uniform(.03, .065), R.choice(MK_MOSSC))
    for i in range(L3(75, 30, 9)):                                                                 # resina d'ambra
        a, q = R.uniform(0, 6.3), math.sqrt(R.random())*.31; s_ = R.uniform(.055, .10)*L3(1, 1.3, 2.)
        hot = R.random() < .28
        with tint(mb, R.choice(('#F0A020', '#FFC040', '#D87C18'))), fired(hot): chunk(mb, R, (math.cos(a)*q, math.sin(a)*q, z+.34+.14*(1-(q/.31)**2)+R.uniform(-.02, .02)), (s_, s_*.9, s_*.85), False, False)
    for x, lx in ((-.04, -.16), (.06, -.10)):
        with tint(mb, '#3A2018'): log(mb, R, (x, .02, z+.40), (x+lx, .0, z+.88), .011, .009, seg=2, ends=(0, 1))
        with tint(mb, '#FF5A14'), fired(True): chunk(mb, R, (x+lx, .0, z+.89), (.022, .022, .03), False, False)
    for i in range(L3(40, 14, 4)):                                                                 # mucchietto di resina sul piano
        a, q = R.uniform(0, 6.3), math.sqrt(R.random()); s_ = R.uniform(.04, .065)*L3(1, 1.3, 2.)
        with tint(mb, R.choice(('#F0A828', '#FFC848', '#E09420'))): chunk(mb, R, (-.16+math.cos(a)*q*.20, -.38+math.sin(a)*q*.08, zt+.095+.07*(1-q)), (s_, s_, s_*.8), False, False)
    with tint(mb, '#C89430'): lathe(mb, [(0, 0, .7), (.07, 0, .8), (.095, .12, 1.3), (.085, .13, 1.0), (.07, .05, .45), (0, .045, .5)], PLASTER, c=(.33, -.36, zt+.075), n=L3(16, 10, 6))
    mk_ring(mb, (.33, -.36, zt+.145), .087, .008, (0, 0, 1), '#8A6420')
    for p, d, l in (((.42, -.2, zt+.1), (.8, -.2, .5), .24), ((.45, -.25, zt+.09), (.9, -.4, .1), .2), ((-.55, -.35, zt+.09), (-.8, -.3, .1), .18), ((.05, -.58, .03), (.9, -.3, .0), .22)): mk_sprig(mb, R, p, d, l)
    mk_needles(mb, R, 0, 0, .75, .55, 16); mk_grass(mb, R, -.65, .2, 0, 8, (.05, .12), .08); mk_done(mb, R, .5, -.3, zt+.07)
    return mb, [((-.75, -.5, 0), (.75, .5, .93))]
def forest_token_string(R):
    """Filo dei gettoni posato a terra: cappio di corda annodata, sette gettoni intagliati a ventaglio e nastri."""
    mb = MB()
    def lay_(x, y, rz, kind, w, h, z=.045, gold=False, col=None):
        with put(mb, x, y, z, rz, -90): mk_token(mb, R, kind, w, h, .06, col or R.choice(('#94522C', '#884826', '#9E5C32')), gold)
    loop = [(0, .16, .04), (-.22, .24, .035), (-.24, .44, .035), (-.02, .52, .035), (.20, .46, .035), (.24, .30, .035), (.08, .19, .045), (0, .16, .05)]
    mk_rope(mb, loop, .028, MK_ROPE, L3(36, 18, 10))
    for p in ((-.21, .25, .042), (-.14, .485, .042), (.14, .49, .042), (.0, .17, .055), (.23, .34, .042)): mk_knot(mb, R, p, .034)
    mk_rope(mb, [(.2, .46, .035), (.3, .56, .03), (.36, .58, .03)], .024); mk_tassel(mb, R, (.37, .585, .05), .07, .03)
    for x, y in ((-.55, .05), (-.33, -.14), (.02, .0), (.45, .12), (.55, -.12), (.33, -.34), (-.1, -.42)):
        mk_rope(mb, [(x*.25, .17+(.02 if y > 0 else 0), .03), (x*.6, (y+.17)/2+.03, .028), (x, y+.1, .045)], .018, MK_ROPE, L3(10, 6, 4))
    lay_(-.56, .02, -8, 'disc', .36, .36)
    lay_(-.29, -.14, -38, 'leaf', .24, .52, .06)
    lay_(.05, -.04, 9, 'plate', .26, .48, .095, True, '#A05C30')
    lay_(.44, .17, 12, 'eye', .28, .24)
    lay_(.56, -.17, 42, 'arrow', .20, .52, .055)
    lay_(.30, -.36, 24, 'leaf', .26, .40, .045)
    lay_(-.09, -.43, -4, 'target', .30, .30, .05)
    mk_rope(mb, [(.14, .14, .05), (.32, .02, .06), (.44, -.03, .06)], .02); mk_knot(mb, R, (.30, .03, .065), .03)
    for pts, w, col in (([(-.2, -.12, .02), (-.5, -.22, .03), (-.75, -.36, .012)], .11, '#B0341E'), ([(-.2, -.2, .012), (-.42, -.36, .018), (-.66, -.52, .01)], .10, '#F4EAD0'),
                        ([(.4, .05, .02), (.62, -.02, .03), (.85, -.0, .012)], .09, '#F4EAD0'), ([(.5, -.28, .012), (.68, -.34, .016), (.82, -.44, .008)], .07, '#F6EED8')):
        mk_ribbon(mb, R, pts, w, col, side=(-(pts[-1][1]-pts[0][1]), pts[-1][0]-pts[0][0], 0))
    mk_needles(mb, R, .05, -.1, .7, .5, 8); mk_done(mb, R, -.7, .2)
    return mb, []
def forest_memory_cairn(R):
    """Pila della memoria: cinque sassi piatti scuri muschiati, la spirale incisa, il nastro rosso annodato, il gettone e le offerte."""
    mb = MB(); z = 0.
    for i, (w, h, col) in enumerate(((1.20, .30, '#423C44'), (1.02, .27, '#3A3E46'), (.80, .23, '#46403C'), (.62, .18, '#3C3A44'), (.46, .15, '#44403E'))):
        n, m = L3(30, 14, 8), L3(9, 6, 3); x, y = R.uniform(-.04, .04), R.uniform(-.03, .03); sd = R.uniform(0, 90); zc = z+h/2; base = hx(col); o = getattr(mb, 't', None); mb.t = None; vs, us, cs = [], [], []
        for j in range(m+1):
            ph = math.pi*j/m
            for k in range(n+1):
                th = 6.283*(k % n)/n; sh, ch = math.sin(ph)**.55, math.copysign(abs(math.cos(ph))**.8, math.cos(ph)); q = 1+.08*n3((math.cos(th)*1.5, math.sin(th)*1.5, sd), 1.)+.03*n3((math.cos(th)*5, math.sin(th)*5, ph*3+sd), 1.)
                p = Vector((x+math.cos(th)*sh*w/2*q, y+math.sin(th)*sh*w*.40*q, zc+ch*h*.56)); vs.append(p); us.append(uv(S_PAINT[(i*3) % len(S_PAINT)], .5+.45*math.cos(th)*sh, .5+.45*ch))
                mo = step01(.2, .55, math.cos(ph)*.45+n3((p.x*5, p.y*5, p.z*5), 1., sd+2)-.12); e = .62+.62*step01(-.7, .9, math.cos(ph))
                cs.append(tuple(min(1, a*e) for a in mix3(base, hx('#5C722C'), mo)))
        mb.add(vs, [(j*(n+1)+k, (j+1)*(n+1)+k, (j+1)*(n+1)+k+1, j*(n+1)+k+1) for j in range(m) for k in range(n)], us, cs); mb.t = o
        for _ in range(L3(7, 3, 0)):
            a, q = R.uniform(0, 6.3), R.uniform(.6, .92); cushion(mb, R, Vector((x+math.cos(a)*w/2*q*.95, y+math.sin(a)*w*.40*q*.95, zc+h*.40)), R.uniform(.035, .075), R.choice(MK_MOSSC))
        if i == 1:
            yy = -w*.40*1.06+y
            for r in (.10, .058, .02): mk_stroke(mb, mk_arc(-.16+x, zc+.0, r*1.25, 0, 6.283, L3(16, 10, 6), .8), yy-.012, .016, '#16121A')
            mk_stroke(mb, [(.0+x, zc), (.2+x, zc+.01)], yy-.01, .014, '#16121A')
        z += h*.93
    m = L3(20, 12, 6)
    mk_ribbon(mb, R, [(math.cos(a)*.66, math.sin(a)*.54, .17+.025*math.sin(a*2)) for a in (math.radians(lerp(190, 300, i/6)) for i in range(7))], .11, '#B0341E', L3(16, 9, 5), (0, 0, 1), False)
    k = (.12, -.57, .17); mk_knot(mb, R, k, .07, '#B0341E')
    mk_ribbon(mb, R, [k, (-.02, -.66, .08), (-.22, -.78, .012)], .13, '#B0341E', side=(.7, -.6, 0)); mk_ribbon(mb, R, [k, (.14, -.68, .05), (.02, -.88, .008)], .09, '#8E2818', side=(1, .3, 0))
    with put(mb, .42, -.52, .21, 24, -16): mk_token(mb, R, 'leaf', .26, .30, .06, '#A8662E')
    with tint(mb, '#C89430'): lathe(mb, [(0, 0, .8), (.05, .025, 1.3), (.035, .065, 1), (0, .075, 1)], PLASTER, c=(.28, -.76, 0), n=L3(10, 7, 4))
    mk_block(mb, R, (.34, -.9, .035), (.2, .14, .09), 20, '#3A3E46', .2, 2.6)
    for i in range(L3(60, 20, 4)):                                                                 # spighe e erbe secche offerte
        p = Vector((.52+R.gauss(0, .05), -.56+R.gauss(0, .04), .02)); a = R.uniform(-2.2, .4); d = Vector((math.cos(a)*.6, math.sin(a)*.6, R.uniform(.05, .8))).normalized(); l = R.uniform(.1, .26)
        cord(mb, [p, p+d*l], .006, '#C8A04A')
        if i % 3 == 0:
            with tint(mb, '#D8B058'): chunk(mb, R, tuple(p+d*l), (.035, .035, .045), False, False)
    for p, d, l in (((-.6, -.2, .03), (-1, -.3, .25), .34), ((.62, -.15, .03), (1, -.3, .2), .3), ((-.05, 0, z), (.1, -.1, 1), .2)): mk_sprig(mb, R, p, d, l, (.8, .85, .45, .9) if d[2] < .5 else (.55, .75, .5, .7))
    mk_needles(mb, R, 0, -.1, .82, .66, 40); mk_grass(mb, R, -.55, .2, 0, 10, (.05, .14), .1); mk_grass(mb, R, .6, .2, 0, 10, (.05, .14), .1); mk_done(mb, R, -.5, -.5)
    return mb, [((-.6, -.48, 0), (.6, .48, z))]
MARKS = {n_: own_ground(f_) for n_, f_ in (("forest_wall_torch", forest_wall_torch), ("forest_hanging_brazier", forest_hanging_brazier), ("forest_cauldron_hearth", forest_cauldron_hearth), ("forest_shingle_lantern", forest_shingle_lantern), ("forest_mushroom_lamps", forest_mushroom_lamps),
    ("forest_bell_frame", forest_bell_frame), ("forest_boundary_post_a", forest_boundary_post_a), ("forest_boundary_post_b", forest_boundary_post_b), ("forest_boundary_post_c", forest_boundary_post_c), ("forest_boundary_post_d", forest_boundary_post_d), ("forest_boundary_rock", forest_boundary_rock),
    ("forest_clacker_post", forest_clacker_post), ("forest_drum_frame", forest_drum_frame), ("forest_carved_face_stump", forest_carved_face_stump), ("forest_bell_post", forest_bell_post),
    ("forest_stump_shrine", forest_stump_shrine), ("forest_ribboned_stump", forest_ribboned_stump), ("forest_incense_bowl", forest_incense_bowl), ("forest_token_string", forest_token_string), ("forest_memory_cairn", forest_memory_cairn))}
