# Moduli per ambienti su piu' livelli (Stillmere): scale, muri di sostegno, passerella alta, ponte.
# Asse di percorrenza lungo Y di Blender (Z di Godot), origine al centro a terra; le scale salgono verso +Y (verso -Z di Godot).
BOAT, BOAT2, ROPE, WET = '#94806A', '#7C6B5A', '#C9AD78', '#A7A79C'
@contextmanager
def rough():
    """Dentro il blocco ogni pietra e' un concio sbozzato, come nel mastio."""
    global stone
    old = stone; stone = lambda mb, R, x0, z0, w, h, d=.12, y=0, gap=.003, warp=None: block(mb, R, ((x0, z0), (x0+w, z0), (x0+w, z0+h), (x0, z0+h)), d, y)
    try: yield
    finally: stone = old
def cord(mb, pts, r=.028, col=ROPE):
    """Corda ritorta lungo una serie di punti."""
    n = L3(6, 4, 3); vs, cs = [], []
    if C.lod == 0 and r >= .017 and len(pts) > 1:                                                 # tre trefoli attorcigliati: creste chiare, solchi scuri
        P_ = [Vector(p) for p in pts]; D = [0.]; [D.append(D[-1]+(b-a).length) for a, b in zip(P_, P_[1:])]; m = max(1, min(64, math.ceil(D[-1]/(2.6*r)))); pts, j = [], 0
        for i in range(m+1):
            q = D[-1]*i/m
            while j < len(D)-2 and q > D[j+1]: j += 1
            pts.append(P_[j].lerp(P_[j+1], (q-D[j])/max(1e-6, D[j+1]-D[j])))
        tw = min(1.05, D[-1]/m/(8*r)*2*math.pi)
        for i, p in enumerate(pts):
            d = (pts[min(i+1, m)]-pts[max(i-1, 0)]).normalized(); s_ = d.cross(Vector((0, 0, 1))); s_ = s_.normalized() if s_.length > .05 else Vector((1, 0, 0)); t = s_.cross(d)
            for k in range(6): a = math.pi*k/3+i*tw; vs.append(p+(s_*math.cos(a)+t*math.sin(a))*r*(.74 if k % 2 else 1.12)); cs.append(.46 if k % 2 else 1.06)
        with tint(mb, col): mb.add(vs, [(i*6+k, (i+1)*6+k, (i+1)*6+(k+1) % 6, i*6+(k+1) % 6) for i in range(m) for k in range(6)], [uv(PLASTER, .5, .5)]*len(vs), cs)
        return
    for i, p in enumerate(pts):
        d = (pts[min(i+1, len(pts)-1)]-pts[max(i-1, 0)]).normalized(); s_ = d.cross(Vector((0, 0, 1))); s_ = s_.normalized() if s_.length > .05 else Vector((1, 0, 0)); t = s_.cross(d)
        for k in range(n): a = 2*math.pi*k/n+i*.5; vs.append(p+(s_*math.cos(a)+t*math.sin(a))*r); cs.append(.62 if (k+i) % 3 == 0 else 1.)
    with tint(mb, col): mb.add(vs, [(i*n+k, (i+1)*n+k, (i+1)*n+(k+1) % n, i*n+(k+1) % n) for i in range(len(pts)-1) for k in range(n)], [uv(PLASTER, .5, .5)]*len(vs), cs)
def sag(a, b, s, t0=0., t1=1.):
    """Punti di una corda appesa tra a e b con pancia s; t0 e t1 ne prendono solo un tratto (meta' al bordo del modulo)."""
    a, b = Vector(a), Vector(b); m = L3(9, 5, 2); return [a.lerp(b, t)-Vector((0, 0, s*4*t*(1-t))) for t in (lerp(t0, t1, i/m) for i in range(m+1))]
def wrap(mb, x, y, z, r, k=3, col=ROPE):
    """Giri di corda attorno a un palo."""
    if C.lod == 2: return
    for i in range(k if not C.lod else 1): cord(mb, [Vector((x+math.cos(a)*r, y+math.sin(a)*r, z+(i-(k-1)/2)*.055+.03*a/6.28)) for a in (2*math.pi*j/L3(9, 5, 3) for j in range(L3(10, 6, 4)))], .03, col)
def pile(mb, R, x, y, z0, z1, r=.13, lean=.05, rope=None, cloth=False):
    """Palo da ormeggio: due tronconi storti, testa smussata chiara, piede scuro e muschiato."""
    a, b = Vector((x+R.gauss(0, lean), y+R.gauss(0, lean), z0)), Vector((x, y, z1))
    with tint(mb, BOAT2): log(mb, R, a, b, r*1.12, r*.96, wob=.20, seg=max(2, int((z1-z0)/.7)))
    if rope: wrap(mb, x, y, rope, r*1.10)
    if cloth and C.lod < 2:
        wrap(mb, x, y, rope-.13, r*1.12, 2, '#D9CDB4')
        with tint(mb, '#D9CDB4'): [sheet(mb, lambda u, v, w=w: Vector((x+.05*w+(u-.5)*.11+.03*v*w, y-r*1.15-.03*math.sin(v*5+w), rope-.13-v*(.34+.07*w))), 2, 4, PLASTER, lambda u, v: 1-.3*v, flip=f) for w in (-1, 1) for f in (False, True)]
def planks_y(mb, R, x0, x1, y0, y1, z, gone=(), th=.075, wide=.27):
    """Tavolato di traverso: assi di larghezza diversa, teste sfalsate, qualcuna spezzata o rialzata. Le quote restano entro 2 cm da z."""
    n = max(2, round((y1-y0)/(wide*L3(1, 1.25, 2.4)))); w_ = [R.uniform(.72, 1.28) for _ in range(n)]; s_ = (y1-y0)/sum(w_); y = y0; cx, W = (x0+x1)/2, x1-x0
    for i, w in enumerate(q*s_ for q in w_):
        e0, e1 = R.uniform(-.11, .07), R.uniform(-.07, .11); c = R.choice((BOAT, BOAT, '#A08A6E', '#86755F', '#9C9484', '#7F7B62'))
        with tint(mb, c):
            rot = Matrix.Rotation(R.gauss(0, .012), 4, 'Z') @ Matrix.Rotation(R.gauss(0, .012), 4, 'X')
            if i/n in gone or any(abs((i+.5)/n-g) < .5/n for g in gone) and C.lod < 2:                                                  # asse rotta: resta un moncone per lato
                a = R.uniform(.25, .45); plank(mb, R, (x0+W*a/2+e0/2, y+w/2, z-th/2), (W*a, w-.02, th), rot); plank(mb, R, (x1-W*.18, y+w/2, z-th/2-.03), (W*.36, w-.02, th), rot @ Matrix.Rotation(.05, 4, 'Y'))
            else: plank(mb, R, (cx+(e0+e1)/2, y+w/2, z-th/2+R.uniform(-.012, .008)), (W+e1-e0, w-R.uniform(.012, .03), th), rot)
        if C.lod == 0 and W > 1.2:                                                                                                         # chiodi
            with tint(mb, '#4A3A30'): [lathe(mb, [(.017, .0, .8), (.015, .012, 1), (0, .016, 1)], PLASTER, (x, y+w/2+R.uniform(-.03, .03), z-.006), n=5) for x in (x0+.17, x1-.17)]
        if R.random() < .22 and C.lod < 2: moss_lump(mb, R, R.choice((x0+R.uniform(.12, .3), x1-R.uniform(.12, .3))), y, z-.01, .10)
        y += w
def reeds(mb, R, pts, h=1.2):
    for x, y in pts:
        for _ in range(L3(11, 5, 2)): blade(mb, R, (x+R.gauss(0, .10), y+R.gauss(0, .10), -.15), h*R.uniform(.5, 1.15), .042*L3(1, 1.7, 3), R.uniform(.08, .40), R.uniform(0, 6.28), R.choice((0, 2, 1, 3)), .55)
def rope_rail(mb, R, x, ys, z, edge, h=.98, cloth=()):
    """Parapetto: pali alle quote ys gia' piantati; due corde con pancia che proseguono a meta' campata fino ai bordi +-edge."""
    for hh, s_ in ((h-.10, .13), (h*.52, .10)):
        for a, b in zip(ys, ys[1:]): cord(mb, sag((x, a, z(a)+hh), (x, b, z(b)+hh), s_), .03 if hh > .7 else .022)
        g = 2*(edge-ys[-1])
        if g > .1: cord(mb, sag((x, ys[-1], z(ys[-1])+hh), (x, ys[-1]+g, z(ys[-1]+g)+hh), s_, 0, .5), .03 if hh > .7 else .022); cord(mb, sag((x, ys[0]-g, z(ys[0]-g)+hh), (x, ys[0], z(ys[0])+hh), s_, .5, 1), .03 if hh > .7 else .022)
def marsh_stairs_stone(R):
    """Rampa di pietra: 4 m di passo utile, 10 gradini, sale 2 m su 3,6 m."""
    mb = MB(); n, run, rise, W = 10, .36, .2, 2.
    with tint(mb, WET), rough():
        for i in range(n):
            y0 = -1.8+run*i; z = rise*(i+1); m = L3(R.choice((4, 5, 6)), 4, 2); cut = [-W+2*W*(k+(R.uniform(-.28, .28) if 0 < k < m else 0))/m for k in range(m+1)]
            quad(mb, [(-W, y0, z-.06), (W, y0, z-.06), (W, y0+run+.06, z-.06), (-W, y0+run+.06, z-.06)], PLASTER, (.30, .27, .23)); quad(mb, [(-W, y0, z-.5), (W, y0, z-.5), (W, y0, z-.06), (-W, y0, z-.06)], PLASTER, (.30, .27, .23))
            for a, b in zip(cut, cut[1:]):
                o = R.uniform(-.035, .02)
                with put(mb, (a+b)/2, y0+o, z-.075+R.uniform(-.012, .008), R.gauss(0, .7), -90+R.gauss(0, .8)): block(mb, R, ((-(b-a)/2, -.02), ((b-a)/2, -.02), ((b-a)/2, run+.07), (-(b-a)/2, run+.07)), .075, chip=.42)
                block(mb, R, ((a, z-rise-.05), (b, z-rise-.05), (b, z-.025), (a, z-.025)), .07, y0+o+.045, chip=.3)
    with tint(mb, '#A39E92'):
        top = lambda s: .42+s*2/3.6
        for sg in (-1, 1):
            with put(mb, sg*(W+.42), -1.8 if sg > 0 else 1.8, 0, 90*sg):
                old_wall(mb, R, (lambda a, b: [(max(0, min(3.2, (b-.42)*1.8)), 3.6)]) if sg > 0 else (lambda a, b: [(0, 3.6-max(0, min(3.2, (b-.42)*1.8)))]), -.5, 2.38, .44, 3.6, row=(.24, .42), d=.11)
    for sg in (-1, 1):
        for _ in range(L3(16, 8, 2)): i = R.randrange(n); moss_lump(mb, R, sg*(W-.12-R.uniform(.0, .5)*R.random()), -1.8+run*(i+.72), rise*(i+1)+.005, .15)
        for i in range(L3(7, 5, 3)): s_ = R.uniform(.2, .55); chunk(mb, R, (sg*(W+.62+R.uniform(0, .3)), R.uniform(-2.1, 1.7), s_*.16), (s_*1.3, s_, s_*.8))
        reeds(mb, R, [(sg*(W+.75+R.uniform(0, .25)), R.uniform(-1.9, 1.8)) for _ in range(7)], .9)
        pile(mb, R, sg*(W+.22), -2.02, -.5, 1.05, .14, .02, .80, sg > 0)
    for i in range(n):
        for _ in range(L3(6, 3, 1)): blade(mb, R, (R.uniform(-W, W)*R.choice((1, .95)), -1.8+run*i+run*.97, rise*(i+1)), R.uniform(.07, .20), L3(.028, .05, .09), .6, R.uniform(0, 6.28), R.choice((0, 1, 3)), .7)
    return mb, [((-W-.42, -1.8, -.5), (W+.42, 1.8, 0), 0., 2.)]
def marsh_stairs_wood(R):
    """Scala di legno: 1,6 m di passo, 15 gradini, sale 3 m su 5 m, con pali e corde ai lati."""
    mb = MB(); n = 15; run, rise = 5/n, .2; zf = lambda y: (y+2.5)*.6
    with tint(mb, BOAT2):
        for sg in (-1, 1): log(mb, R, (sg*.70, -2.72, -.24), (sg*.70, 2.52, 2.80), .125, .115, wob=.12); log(mb, R, (sg*.70, 2.46, 2.86), (sg*.70, 2.2, 2.70), .10, .10, wob=.1)
    for i in range(n):
        y, z = -2.5+run*i, rise*(i+1); two = R.random() < .55
        for a, b in ((0, .52), (.52, 1)) if two and C.lod < 2 else ((0, 1),):
            w = (run+.05)*(b-a); e = R.uniform(-.05, .05)
            with tint(mb, R.choice((BOAT, '#A08A6E', '#86755F', '#9C9484'))): plank(mb, R, (e, y-.03+(run+.05)*(a+b)/2, z-.04+R.uniform(-.008, .006)), (1.66+R.uniform(-.04, .06), w-.015, .08), Matrix.Rotation(R.gauss(0, .012), 4, 'Z') @ Matrix.Rotation(R.gauss(0, .008), 4, 'Y'))
        if C.lod < 2:
            with tint(mb, BOAT2): [log(mb, R, (sg*.70, y+.17, z-.30), (sg*.70, y+.17, z-.07), .07, .07, wob=.1, seg=1, ends=(0, 0)) for sg in (-1, 1)]          # tacchi sotto le pedate
        if R.random() < .3: moss_lump(mb, R, R.choice((-1, 1))*R.uniform(.55, .75), y+.22, z, .10)
    ys = (-2.35, -.72, .92, 2.38)
    for sg in (-1, 1):
        for k, y in enumerate(ys): pile(mb, R, sg*.90, y, -.6, zf(y)+1.12+(.12 if k in (0, 3) else 0), .105 if 0 < k < 3 else .125, .03, zf(y)+.92, k == 0 and sg > 0)
        rope_rail(mb, R, sg*.90, ys, zf, ys[-1])
    with tint(mb, BOAT2):
        for y in ys[1:]: log(mb, R, (-1.08, y+.10, zf(y)-.34), (1.08, y+.10, zf(y)-.34), .085, wob=.12)
        log(mb, R, (-.92, 2.30, .35), (.92, 2.30, 2.30), .065, wob=.12); log(mb, R, (.92, 2.46, .35), (-.92, 2.46, 2.30), .065, wob=.12); log(mb, R, (-.98, -.72, .30), (-.98, 2.38, 2.35), .065, wob=.12); log(mb, R, (.98, 2.38, .45), (.98, .92, 1.75), .065, wob=.12)
    for sg in (-1, 1): wrap(mb, sg*.90, 2.38, 2.56, .14)
    reeds(mb, R, [(R.choice((-1, 1))*R.uniform(.9, 1.4), R.uniform(-2.2, 2.6)) for _ in range(12)], 1.0)
    for _ in range(L3(8, 5, 2)): s_ = R.uniform(.18, .42); chunk(mb, R, (R.uniform(-1.1, 1.1), R.uniform(-2.9, -2.6), s_*.1), (s_*1.3, s_, s_*.7))
    return mb, [((-.85, -2.5, -.3), (.85, 2.5, 0), 0., 3.)]
def marsh_retain(H):
    def go(R):
        """Muro a secco 4 m, faccia verso -Y: conci sbozzati, travi di costipazione, ciglio di lastroni, muschio e scoli."""
        mb = MB(); T = 1.0; tall = H > 4; beams = (2.05, 4.15) if tall else (1.35,); bat = 1.6 if tall else 2.5
        with tint(mb, '#A8A396'), put(mb, 0, -H*math.tan(math.radians(bat))*.5, 0, 0, -bat):
            old_wall(mb, R, lambda a, b: [(0-2., 2.)], -.6, H-.14, T, 0., row=(.28, .62) if tall else (.24, .50), d=.15, inner=False)
        off = lambda z: (z-H/2)*math.tan(math.radians(bat))
        with tint(mb, '#B4AE9F'), rough():
            k = L3(5, 4, 2); cut = [-2+4*(i+(R.uniform(-.25, .25) if 0 < i < k else 0))/k for i in range(k+1)]
            for a, b in zip(cut, cut[1:]):
                w = b-a; o = R.uniform(-.06, .03)
                with put(mb, (a+b)/2, off(H)-.13+o, H-.02, R.gauss(0, 1.), -90+R.gauss(0, 1.)): block(mb, R, ((-w/2, -.04), (w/2, -.04), (w/2, T+.12), (-w/2, T+.12)), .12)
                block(mb, R, ((a, H-.17), (b, H-.17), (b, H-.01), (a, H-.01)), .07, off(H)-.11+o); block(mb, R, ((a, H-.17), (b, H-.17), (b, H-.01), (a, H-.01)), .0, off(H))
        for z in beams:
            y = off(z)-.10
            with tint(mb, BOAT2): log(mb, R, (-1.98, y, z), (1.98, y, z+R.uniform(-.03, .03)), .13, .12, wob=.16)
            for x in (-1.25+R.uniform(-.2, .2), 1.2+R.uniform(-.2, .2)):
                with tint(mb, BOAT): log(mb, R, (x, y+.6, z+.20), (x+R.uniform(-.03, .03), y-.36, z+.19), .11, .105, wob=.16)
                wrap(mb, x, y-.14, z+.10, .16, 2)
        if tall:                                                                                                                             # scolo di pietra e anello d'ormeggio
            with tint(mb, '#8F8A7E'), put(mb, .55, off(3.1)-.1, 3.1): [plank(mb, R, (sx, -.22, sz), sz_) for sx, sz, sz_ in ((0, -.10, (.40, .62, .09)), (-.17, 0, (.09, .62, .20)), (.17, 0, (.09, .62, .20)))]
            with tint(mb, '#5F564C'), put(mb, -.6, off(1.2)-.19, 1.2): cord(mb, [Vector((math.cos(a)*.15, -.03, math.sin(a)*.15-.13)) for a in (2*math.pi*j/12 for j in range(13))], .024, '#6A5B4C')
        for _ in range(L3(34 if tall else 20, 14, 3)): moss_lump(mb, R, R.uniform(-1.6, 1.6), off(H)+R.uniform(-.02, T-.15), H+.08, .22)
        for z in beams: [moss_lump(mb, R, R.uniform(-1.7, 1.7), off(z)-.08, z+.11, .12) for _ in range(L3(7, 4, 0))]
        with put(mb, 0, off(H)+.4, 0): moss(mb, R, -1.9, 1.9, H+.06, 34, .5)
        with put(mb, 0, -H*math.tan(math.radians(bat))*.5-.05, 0):
            creeper(mb, R, -1.35, H+.02, 1.0, H*.55, 210 if tall else 130, y=.0)
            if tall: creeper(mb, R, 1.45, H+.02, .8, H*.30, 100, y=.0)
        for i in range(L3(13, 8, 4)): s_ = R.uniform(.22, .70); chunk(mb, R, (R.uniform(-1.8, 1.8), off(0)-R.uniform(.25, .65), s_*.14-.05), (s_*1.35, s_, s_*.8))
        reeds(mb, R, [(R.uniform(-1.9, 1.9), off(0)-R.uniform(.5, .95)) for _ in range(9)], 1.1)
        return mb, [((-2., -.25, -.6), (2., T+.1, H+.08))]
    return go
def marsh_walkway(R):
    """Passerella alta: modulo di 4 m, largo 2, piano a 3 m; cavalletti a y = -1 e +1, corde e travi combaciano da un modulo all'altro."""
    mb = MB(); F = 3.; ys = (-1., 1.)
    planks_y(mb, R, -1., 1., -2., 2., F, gone=(.63,))
    with tint(mb, BOAT2):
        for x in (-.72, 0, .72): log(mb, R, (x, -2.0, F-.18), (x, 2.0, F-.18), .10, .10, wob=.08)
        for k, y in enumerate(ys):
            log(mb, R, (-1.30, y, F-.38), (1.30, y, F-.38), .125, .115, wob=.14); s_ = 1 if k else -1
            log(mb, R, (-1.12*s_, y-.13, .55), (1.02*s_, y-.13, F-.62), .07, wob=.14); log(mb, R, (1.12*s_, y+.13, .75), (-1.02*s_, y+.13, F-.55), .065, wob=.14) if k else log(mb, R, (-1.15, y+.12, 1.35), (1.15, y+.12, 1.42), .07, wob=.14)
        for sg in (-1, 1): log(mb, R, (sg*1.17, -1, 1.5), (sg*.78, -.10, F-.24), .06, wob=.12); log(mb, R, (sg*1.17, 1, 1.6), (sg*.78, .10, F-.24), .06, wob=.12)
    for sg in (-1, 1):
        for y in ys: pile(mb, R, sg*1.10, y, -1.2, F+1.10+R.uniform(-.05, .12), .135, .07, F+.88, sg > 0 and y < 0); wrap(mb, sg*1.10, y, F-.38, .17, 3)
        rope_rail(mb, R, sg*1.10, ys, lambda y: F, 2.)
    merge(mb, basket(R, .22, .22), .70, 1.55, F); 
    if C.lod < 2: [cord(mb, [Vector((-.72+math.cos(a)*r_, -1.45+math.sin(a)*r_, F+.03+.05*q)) for a in (2*math.pi*j/L3(14, 8, 5) for j in range(L3(15, 9, 6)))], .032) for q, r_ in enumerate((.19, .18, .165))]
    reeds(mb, R, [(R.uniform(-1.5, 1.5), R.uniform(-1.9, 1.9)) for _ in range(14)], 1.35)
    return mb, [((-1., -2., F-.25), (1., 2., F))]+[((x-.13, y-.13, -.6), (x+.13, y+.13, F)) for x in (-1.1, 1.1) for y in ys]
def marsh_bridge(pier):
    def go(R):
        """Ponte: campata di 5 m, carreggiata larga 4, piano a 8 m. Con pila di pietra al centro oppure sola campata."""
        mb = MB(); F = 8.; ys = (-1.25, 1.25)
        planks_y(mb, R, -2., 2., -2.5, 2.5, F, gone=() if pier else (.42,), th=.10, wide=.32)
        with tint(mb, BOAT2):
            for x in (-1.75, -.6, .6, 1.75): log(mb, R, (x, -2.5, F-.25), (x, 2.5, F-.25), .155, .155, wob=.07)
            for y in ys: log(mb, R, (-2.42, y, F-.50), (2.42, y, F-.50), .15, .14, wob=.13)
        for sg in (-1, 1):
            with tint(mb, BOAT): log(mb, R, (sg*1.90, -2.5, F+.07), (sg*1.90, 2.5, F+.07), .085, .085, wob=.07)                                 # cordolo
            for y in ys:
                pile(mb, R, sg*2.16, y, F-.85, F+1.22+R.uniform(-.04, .08), .14, .01, F+.95, sg < 0 and y > 0); wrap(mb, sg*2.16, y, F-.48, .18, 3)
                with tint(mb, BOAT2): log(mb, R, (sg*2.42, y+.02, F-.42), (sg*2.18, y+.02, F+.55), .055, wob=.12)
            rope_rail(mb, R, sg*2.16, ys, lambda y: F, 2.5, 1.05)
        if pier:
            Zt = F-1.35; a_, b_ = 1.35, .78                                                                                              # semiassi: 1,35 + testate tonde di raggio 0,78
            with tint(mb, '#A29D91'):
                for sg in (-1, 1):
                    with put(mb, sg*a_, sg*b_, 0, 0 if sg < 0 else 180): old_wall(mb, R, lambda a, b: [(0, 2*a_)], -1., Zt, .3, 2*a_, row=(.32, .62), d=.14, inner=False)
                    with put(mb, sg*a_, 0, 0), rough(): 
                        with tint(mb, '#6E6456'): drum(mb, R, b_*.98, -1., Zt, b_*.98)
                        drum_stones(mb, R, b_, -1., Zt, .14, row=(.32, .60), wd=(.42, .90), r1=b_)
            with tint(mb, '#B7B1A2'), rough():
                for z, o, h in ((.0, .26, .85), (Zt-.02, .18, .30)):                                                                      # zoccolo e capitello
                    for sg in (-1, 1):
                        with put(mb, sg*a_, sg*(b_+o), z, 0 if sg < 0 else 180): m = L3(4, 3, 2); kz = 2 if h > .5 else 1; [stone(mb, R, 2*a_*i/m, h*q/kz, 2*a_/m, h/kz, .12) for q in range(kz) for i in range(m)]
                        with put(mb, sg*a_, 0, 0): drum_stones(mb, R, b_+o, z, z+h, .12, row=(h/(2 if h > .5 else 1)-.01, h/(2 if h > .5 else 1)+.01), wd=(.5, .8), r1=b_+o)
                    n = L3(28, 18, 10); O = [(sg*a_+math.cos(t)*(b_+o), math.sin(t)*(b_+o)) for sg, t0 in ((1, -math.pi/2), (-1, math.pi/2)) for t in (t0+math.pi*i/(n//2-1) for i in range(n//2))]
                    mb.add([(x, y, z+h-.01) for x, y in O], [tuple(range(len(O)))], [uv(PLASTER, .5+x*.15, .5+y*.15) for x, y in O], [.72]*len(O), smooth=False)
            with tint(mb, BOAT2):
                for x in (-1.55, 0, 1.55): log(mb, R, (x, -1.18, Zt+.42), (x, 1.18, Zt+.42), .15, .14, wob=.14)
                for y in (-.62, .62): log(mb, R, (-2.15, y, Zt+.64), (2.15, y, Zt+.64), .14, .13, wob=.12)
                for sx in (-1.75, 1.75):
                    for s_ in (-1, 1): log(mb, R, (sx, s_*.80, Zt-1.15), (sx, s_*2.12, F-.42), .115, .105, wob=.12)
                    log(mb, R, (sx, -1.05, Zt-.98), (sx, 1.05, Zt-.98), .11, wob=.12)
                for s_ in (-1, 1): log(mb, R, (-2.0, s_*2.0, F-.50), (2.0, s_*2.0, F-.50), .11, wob=.12)
            for _ in range(L3(34, 14, 3)): t = R.uniform(0, 6.28); moss_lump(mb, R, math.copysign(a_, math.cos(t))+math.cos(t)*(b_+.18), math.sin(t)*(b_+.18), .86, .24)
            with put(mb, 0, -b_-.10, 0): creeper(mb, R, -.9, Zt-.1, .9, 3.1, 170, y=0.)
            with put(mb, 0, b_+.10, 0, 180): creeper(mb, R, -.7, Zt-.1, .8, 2.2, 110, y=0.)
            for i in range(L3(20, 12, 5)): t = R.uniform(0, 6.28); s_ = R.uniform(.3, .85); chunk(mb, R, (math.cos(t)*2.75, math.sin(t)*1.45, s_*.12-.08), (s_*1.3, s_, s_*.8))
            reeds(mb, R, [(math.cos(t)*3.0, math.sin(t)*1.75) for t in (R.uniform(0, 6.28) for _ in range(12))], 1.3); lantern(mb, R, 2.16, -1.55, F+1.15)
        else:
            with tint(mb, BOAT2):
                for sg in (-1, 1): log(mb, R, (sg*1.2, -1.25, F-.62), (-sg*1.2, 1.25, F-.62), .07, wob=.12)
            [blade(mb, R, (R.choice((-1.9, 1.9))+R.gauss(0, .05), R.uniform(-2.4, 2.4), F+.02), R.uniform(.08, .2), L3(.03, .05, .09), .6, R.uniform(0, 6.28), 1, .7) for _ in range(L3(26, 12, 4))]
        return mb, [((-2.05, -2.5, F-.45), (2.05, 2.5, F))]+([((-2.15, -.80, -1.), (2.15, .80, F-.5))] if pier else [])
    return go
LEVELS = {"marsh_stairs_stone": marsh_stairs_stone, "marsh_stairs_wood": marsh_stairs_wood, "marsh_retain_250": marsh_retain(2.5), "marsh_retain_600": marsh_retain(6.), "marsh_walkway_high": marsh_walkway, "marsh_bridge_pier": marsh_bridge(True), "marsh_bridge_span": marsh_bridge(False)}
