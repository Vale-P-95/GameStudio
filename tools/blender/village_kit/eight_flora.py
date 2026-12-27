"""Eight Vales, flora (tavole approvate il 24/12): risaia, riso maturo, gelso, stagno dei loti, pergola di glicine,
gradini muschiosi, cespo di felci e vasi di crisantemi. Bambu', acero, susino, iris, pino contorto e aiuola del te' sono gia' nel kit.
Origine al centro a terra, fronte verso -Y, metri. Collisione solo su fusti, pali e massi. Nomi interni col prefisso ew_."""
EW_RICE = ('#6FB830', '#8CCC3C', '#549A28')
EW_STRAW = ('#D8A83C', '#E8C050', '#C08C30', '#B0A040')
EW_WIST = ('#9C7AD8', '#B494E6', '#8260C4', '#CBB2F0')


def ew_blade(mb, p, az, L, rise, w, col, k=1., droop=1.):
    """Foglia a nastro arcuata, stretta in punta (superficie foglie): parte da p, sale di rise e ricade."""
    p = Vector(p); d = Vector((math.cos(az), math.sin(az), 0)); s_ = Vector((-d.y, d.x, 0)); m = L3(5, 3, 2); c = hx(col)
    P_ = [p+d*L*t+Vector((0, 0, rise*(2*t-droop*t*t))) for t in (i/m for i in range(m+1))]
    W = [w*math.sin(math.pi*min(.93, .18+.8*i/m)) for i in range(m+1)]; W[-1] = .002
    o = getattr(mb, 't', None); mb.t = None
    for i in range(m):
        mb.add([P_[i]-s_*W[i], P_[i]+s_*W[i], P_[i+1]+s_*W[i+1], P_[i+1]-s_*W[i+1]], [(0, 1, 2, 3)], [uv(PLASTER, .5, .5)]*4, [tuple(q*k*(.75+.5*(i+j)/m) for q in c) for j in (0, 0, 1, 1)], mat=2, smooth=False)
    mb.t = o


def ew_water(mb, x0x1, sd):
    """Specchio d'acqua ellittico o rettangolare: x0x1(u, v) -> punto."""
    el_water(mb, x0x1, 12, 12, sd)


def mountain_rice_paddy(_):
    """Riquadro di risaia allagata 3,2 x 3,2 m: argine di terra e sassi muschiati, file di piantine."""
    mb = MB(); S, R = el_rng('mountain_rice_paddy'); H = 1.45
    el_water(mb, lambda u, v: Vector((lerp(-H, H, u), lerp(-H, H, v), .085+.004*n3((u*7, v*7, 2), 1.))), 10, 10, 11)
    for k in range(4):
        with put(mb, 0, 0, 0, k*90):
            es_block(mb, S, (0, -H-.08, .02), (2*H+.34, .24, .24), EL_SOIL, 0, .08, .06)
            x = -H-.12
            while x < H-.05:
                w = S.uniform(.24, .44); el_block(mb, S, (x+w/2, -H-.2+S.uniform(-.03, .02), .07+S.uniform(-.02, .03)), (w*.94, S.uniform(.17, .24), S.uniform(.16, .23)), S.uniform(-8, 8), S.choice(EN_SLATE), .2, cheap=C.lod > 0); x += w
            for _ in range(L3(7, 4, 2)): cushion(mb, R, Vector((R.uniform(-H, H), -H-R.uniform(.02, .16), .12)), R.uniform(.09, .17), R.choice(EN_MOSS))
    for i in range(4):
        for j in range(4):
            x, y = -1.02+i*.68+S.uniform(-.08, .08), -1.02+j*.68+S.uniform(-.08, .08)
            for b in range(en_k(13, 4, .55, .35)):
                ew_blade(mb, (x+R.gauss(0, .02), y+R.gauss(0, .02), .07), R.uniform(0, 6.28), R.uniform(.06, .2), R.uniform(.24, .46), .016*L3(1, 1.6, 2.4), R.choice(EW_RICE), R.uniform(.9, 1.1), .7)
    es_grass(mb, R, [(x*1.66, y*1.66) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1), (0, 1.04), (-1.02, .1), (.5, -1.03))], 1.)
    return mb, []


def mountain_golden_rice(_):
    """Cespo di riso maturo alto 1,4 m: steli, foglie dorate arcuate e pannocchie piegate piene di chicchi."""
    mb = MB(); S, R = el_rng('mountain_golden_rice')
    for _ in range(en_k(170, 40, .5, .22)):
        a, q = S.uniform(0, 6.28), .26*S.random()**.5; az = a+S.gauss(0, .5)
        ew_blade(mb, (math.cos(a)*q, math.sin(a)*q, -.02), az, S.uniform(.2, .8), S.uniform(.4, 1.0), .022*L3(1, 1.5, 2.3), S.choice(EW_STRAW), S.uniform(.85, 1.15), S.uniform(.8, 1.35))
    N = en_k(46, 14, .6, .3)
    for i in range(N):
        a = 2.4*i+S.uniform(-.3, .3); q = .25*math.sqrt((i+.5)/N); d = Vector((math.cos(a), math.sin(a), 0)); b = d*q
        h = S.uniform(.95, 1.35)-q*.6; top = b+d*S.uniform(.12, .3)+Vector((0, 0, h))
        es_tube(mb, [b, b.lerp(top, .5)+Vector((0, 0, h*.08))-d*.04, top], [.011, .009, .005], '#C8A238', 3, caps=False)
        P_ = en_path([top, top+d*.14+Vector((0, 0, .08)), top+d*.3+Vector((0, 0, -.03)), top+d*.37+Vector((0, 0, -.26))], 12)
        if C.lod < 2: es_tube(mb, [P_[j] for j in (0, 4, 8, 12)], .004, '#C8A238', 3, caps=False)
        col = S.choice(('#F2C840', '#E8B830', '#F8D458'))
        for j in range(en_k(24, 4, .45, .2)):
            p = P_[2+j*10//en_k(24, 4, .45, .2)]+Vector((R.gauss(0, .022), R.gauss(0, .022), R.gauss(0, .018)))
            en_leaf(mb, p, en_dir(R, -.3, 1.), .027*L3(1, 1.6, 2.8), col, R.uniform(.9, 1.2), R.uniform(0, 6.28), .55)
    for i in range(7):
        a = .9*i+.2; el_block(mb, S, (math.cos(a)*.58, math.sin(a)*.54, .02), (S.uniform(.18, .34), S.uniform(.14, .24), .11), math.degrees(a)+90, S.choice(EN_SLATE), .24, cheap=C.lod > 0)
    for _ in range(L3(14, 6, 0)):
        a = R.uniform(0, 6.28); ew_blade(mb, (math.cos(a)*.3, math.sin(a)*.3, .05), a, R.uniform(.35, .6), .03, .018, R.choice(EW_STRAW), .9, 1.3)
    el_surface(mb, R, -.38, .38, -.36, .36, .025, EL_SOIL, 5, 5, .03)
    es_grass(mb, R, [(math.cos(a)*.55, math.sin(a)*.5) for a in (.5, 1.9, 3.3, 4.6, 5.6)], .8)
    return mb, []


def ew_heart(mb, R, p, n, s, col, k=1.):
    """Foglia di gelso a cuore con nervatura chiara; la punta pende."""
    n = Vector(n).normalized(); d = Vector((0, 0, -1))-n*(-n.z); d = d.normalized() if d.length > .1 else n.orthogonal().normalized(); e = n.cross(d); p = Vector(p); c = hx(col)
    if C.lod == 2: en_leaf(mb, p, n, s, col, k, R.uniform(0, 6.28), .75); return
    P_ = ((-.7, 0), (-1.0, .45), (-.55, .82), (.25, .66), (1.05, 0), (.25, -.66), (-.55, -.82), (-1.0, -.45))
    o = getattr(mb, 't', None); mb.t = None
    vs = [p]+[p+d*x*s+e*y*s+n*s*.16*abs(y) for x, y in P_]
    mb.add(vs, [(0, 1+i, 1+(i+1) % 8) for i in range(8)], [uv(PLASTER, .5, .5)]*9, [tuple(q*k*1.3 for q in c)]+[tuple(q*k*(.82+.28*(i > 2 and i < 7)) for q in c) for i in range(8)], mat=2, smooth=False); mb.t = o


def mountain_mulberry(_):
    """Gelso da baco alto 4 m: fusto chiaro e nodoso, chioma di grandi foglie a cuore, more bianche e viola."""
    mb = MB(); S, R = el_rng('mountain_mulberry')
    en_bark(mb, S, [(.1, 0, -.12), (.0, 0, .3), (-.14, .02, .95), (-.1, 0, 1.6), (.02, 0, 2.3)], [.42, .26, .2, .17, .1], '#A88058', .1, 7, L3(18, 10, 6), L3(18, 10, 4), 1.2, .2)
    for i in range(5):
        a = 1.26*i+.4; d = Vector((math.cos(a), math.sin(a), 0))
        en_bark(mb, S, [(0, 0, .3), d*.42+Vector((0, 0, .08)), d*.75+Vector((0, 0, -.05))], [.14, .08, .025], '#96704C', .2, 3, L3(7, 5, 3), L3(6, 4, 2), .8)
    pads = (((0, 0, 3.15), 1.05, .95, .75), ((-.95, -.05, 2.65), .72, .66, .55), ((.95, .05, 2.7), .76, .68, .55), ((.05, -.6, 2.55), .68, .55, .52), ((-.05, .65, 2.65), .7, .58, .55), ((-.4, -.1, 3.5), .66, .6, .46), ((.52, .08, 3.45), .66, .6, .46))
    for i, (p, a, b, c) in enumerate(pads):
        s_ = Vector((-.06, 0, 1.45+.12*(i % 5)))
        es_tube(mb, [s_, s_.lerp(Vector(p), .55)+Vector((0, 0, .08)), Vector(p)], [.1, .065, .025], '#8A6644', L3(7, 5, 3), jit=.18, seed=i)
        with tint(mb, '#3E7A2A'):
            f = lambda u, v, p=p, a=a, b=b, c=c: Vector(p)+Vector((math.cos(6.2832*u)*math.cos(math.pi*(v-.5))*a, math.sin(6.2832*u)*math.cos(math.pi*(v-.5))*b, math.sin(math.pi*(v-.5))*c))*.58
            sheet(mb, f, L3(10, 7, 6), L3(6, 4, 3), PLASTER, lambda u, v: .45+.6*v, lambda u, v: (.3+.3*tri_wave(u*2), .3+.4*v))
        for _ in range(en_k(round(111*a*b)+9, 14, .4, .2)):
            d = en_dir(R, -.6, 1.); q = R.uniform(.78, 1.06); v = Vector(p)+Vector((d.x*a*q, d.y*b*q, d.z*c*q))
            ew_heart(mb, R, v, d+Vector((R.gauss(0, .25), R.gauss(0, .25), .45)), R.uniform(.11, .16)*L3(1, 1.45, 2.3), R.choice(('#62AA34', '#7CC044', '#4E942E', '#94CC4C')), .82+.3*max(0, d.z))
    for i in range(en_k(26, 10, .6, 0) if C.lod < 2 else 0):                                      # grappoli di more sotto la chioma
        a = 2.4*i; p, rx, ry, rz_ = pads[1+i % 4]; v = Vector(p)+Vector((math.cos(a)*rx*.85, math.sin(a)*ry*.85, -rz_*R.uniform(.5, .85)))
        col = R.choice(('#F0E8C8', '#6A2A62', '#4A1C4C', '#9A3A58'))
        for j in range(L3(4, 2, 0)): es_dome(mb, v+Vector((R.gauss(0, .025), R.gauss(0, .025), -j*.042)), .038*L3(1, 1.4, 1), col, (0, -1, 0), L3(5, 4, 3), .9)
    en_slates(mb, S, [(math.cos(a)*S.uniform(.9, 1.15), math.sin(a)*S.uniform(.8, 1.05), S.uniform(.14, .26), S.uniform(.11, .18), .06, -.01) for a in (.3, 1.2, 2.5, 3.6, 4.3, 5.1, 5.8)], .5)
    for i in range(6): en_fern(mb, R, math.cos(i*1.1)*.55, math.sin(i*1.1)*.5, 0, .34)
    es_grass(mb, R, [(math.cos(a)*.8, math.sin(a)*.75) for a in (0, .8, 1.9, 3.0, 4.0, 4.9, 5.5)], 1.)
    return mb, [((-.3, -.24, -.2), (.2, .24, 1.9), 'rot', 0)]


def ew_pad(mb, R, x, y, z, r, tilt, az, col):
    """Foglia di loto: disco a coppa con lo spacco e le nervature chiare."""
    n = L3(18, 11, 7); c = hx(col); o = getattr(mb, 't', None); mb.t = None
    with put(mb, x, y, z, math.degrees(az), tilt):
        def P_(q, i): a = .18+(6.2832-.36)*i/n; return Vector((math.cos(a)*r*q, math.sin(a)*r*q, r*.2*q*q+(.035*r*math.sin(a*6) if q > .9 else 0)))
        for i in range(n):
            k = 1.12 if i % 2 else .94
            mb.add([Vector((0, 0, 0)), P_(.6, i), P_(.6, i+1)], [(0, 1, 2)], [uv(PLASTER, .5, .5)]*3, [tuple(q*1.45 for q in c), tuple(q*k for q in c), tuple(q*k for q in c)], mat=2, smooth=False)
            mb.add([P_(.6, i), P_(1, i), P_(1, i+1), P_(.6, i+1)], [(0, 1, 2, 3)], [uv(PLASTER, .5, .5)]*4, [tuple(q*k*g for q in c) for g in (1.0, 1.15, 1.15, 1.0)], mat=2, smooth=False)
    mb.t = o


def ew_lotus(mb, R, p, s, openness=1.):
    """Fiore di loto: corone di petali appuntiti; openness basso = bocciolo."""
    p = Vector(p); rows = ((8, 1.0, .28, '#E8789C'), (8, .9, .62, '#F29AB4'), (6, .72, 1.0, '#F8BCCC')) if openness > .3 else ((5, .9, 1.25, '#E46A92'), (4, .75, 1.45, '#F090AC'))
    for j, (n, l, el, col) in enumerate(rows):
        for i in range(L3(n, n, (n+1)//2)):
            a = 6.2832*i/L3(n, n, (n+1)//2)+j*.4; d = Vector((math.cos(a), math.sin(a), 0)); w = Vector((-d.y, d.x, 0))*s*l*.3
            m = p+d*math.cos(el)*s*l*.55+Vector((0, 0, math.sin(el)*s*l*.55)); el2 = el+(.35 if openness > .3 else .35)
            tip = m+d*math.cos(el2)*s*l*.5+Vector((0, 0, math.sin(el2)*s*l*.5))
            o = getattr(mb, 't', None); mb.t = None; c = hx(col); pale = hx('#FFF0E4')
            mb.add([p, m+w, tip, m-w], [(0, 1, 2), (0, 2, 3)], [uv(PLASTER, .5, .5)]*4, [tuple(pale), tuple(c), tuple(q*.9 for q in c), tuple(c)], mat=2, smooth=False); mb.t = o
    if openness > .3: es_dome(mb, p+Vector((0, 0, s*.08)), s*.24, '#F4C838', (0, 0, 1), L3(9, 6, 4), .9)


def mountain_lotus_pond(_):
    """Stagno rotondo di loti, raggio 1,6 m: bordo di pietre muschiate, foglie a disco, fiori rosa e un bocciolo."""
    mb = MB(); S, R = el_rng('mountain_lotus_pond'); Rx, Ry = 1.55, 1.4
    el_water(mb, lambda u, v: Vector((math.cos(6.2832*u)*Rx*v, -math.sin(6.2832*u)*Ry*v, .1)), 24, 5, 23)
    n = 24
    for i in range(n):
        a = 6.2832*i/n; el_block(mb, S, (math.cos(a)*(Rx+.08), math.sin(a)*(Ry+.08), .07), (6.2832*Rx/n*S.uniform(.85, 1.02), S.uniform(.22, .32), S.uniform(.17, .25)), math.degrees(a)+90, S.choice(EN_SLATE), .2, cheap=C.lod > 0)
        if i % 2 == 0 and C.lod < 2: cushion(mb, R, Vector((math.cos(a)*(Rx+.14), math.sin(a)*(Ry+.14), .15)), R.uniform(.1, .17), R.choice(EN_MOSS))
    pads = ((-.62, -.05, .62, .44, 8), (.3, -.02, .9, .46, 12), (.8, .35, .78, .48, -14), (-.05, -.55, .34, .34, 6), (.35, -.9, .13, .26, 0), (-.25, .55, .7, .36, 16), (-.85, .5, .13, .25, 0), (.95, -.35, .14, .27, 0))
    for i, (x, y, z, r, tilt) in enumerate(pads):
        ew_pad(mb, R, x, y, z, r, tilt, S.uniform(0, 6.28), ('#4EA83C', '#64BC48', '#3C9440')[i % 3])
        if z > .2: es_tube(mb, [(x*.8, y*.8, .05), (x*.95, y*.95, z*.6), (x, y, z-.01)], [.022, .018, .016], '#548A30', L3(5, 4, 3), caps=False)
    for x, y, z, s_, o_ in ((-.2, -.1, 1.15, .27, 1.), (.5, .3, 1.45, .29, 1.), (-.82, -.1, 1.08, .2, 0.)):
        es_tube(mb, [(x*.6, y*.6, .05), (x*.9, y*.9, z*.6), (x, y, z)], [.02, .016, .014], '#548A30', L3(5, 4, 3), caps=False)
        ew_lotus(mb, R, (x, y, z), s_, o_)
    for a in (.35, 2.75, 3.6, 5.9):
        x, y = math.cos(a)*1.32, math.sin(a)*1.2
        for _ in range(en_k(16, 5, .5, .3)): ew_blade(mb, (x+R.gauss(0, .05), y+R.gauss(0, .05), .05), R.uniform(0, 6.28), R.uniform(.08, .24), R.uniform(.3, .6), .014*L3(1, 1.6, 2.4), R.choice(EW_RICE), 1., .75)
    es_grass(mb, R, [(math.cos(a)*1.85, math.sin(a)*1.68) for a in (.2, 1.1, 2.0, 2.9, 3.8, 4.4, 5.2, 5.8)], 1.)
    return mb, []


def mountain_wisteria_pergola(_):
    """Pergola di glicine larga 2,6 m: due pali legati, traverse intrecciate, tralcio contorto e grappoli lilla su lastra di pietra."""
    mb = MB(); S, R = el_rng('mountain_wisteria_pergola'); X, H = 1.1, 2.5
    el_flags(mb, S, -1.3, 1.3, -.7, .7, .07, .62, 1., .12)
    for sx in (-X, X):
        es_wood(mb, R, (sx, 0, H/2), (.15, .15, H), '#7A5236', 2)
        for y in (-1, 1): es_beam2(mb, R, (sx, 0, H-.45), (sx, y*.45, H-.02), .08, .08, '#6E4830')
        es_beam2(mb, R, (sx, -.62, H+.02), (sx, .62, H+.02), .1, .1, '#86603E')
    for y in (-.42, 0, .42): es_wood(mb, R, (0, y, H+.12), (2*X+.55, .1, .1), '#86603E', 0)
    es_beam2(mb, R, (-X, 0, H-.35), (-X+.45, 0, H+.06), .07, .07, '#6E4830'); es_beam2(mb, R, (X, 0, H-.35), (X-.45, 0, H+.06), .07, .07, '#6E4830')
    vine = [Vector((-X+math.cos(i*1.25)*.14*(1+.4*(i == 0)), math.sin(i*1.25)*.14, .02+i*H/12)) for i in range(13)]
    es_tube(mb, vine, [lerp(.075, .035, i/12) for i in range(13)], '#6A4A30', L3(7, 5, 3), jit=.2, seed=4)
    for k in range(3):                                                                            # tralci intrecciati sul tetto
        pts = [Vector((lerp(-X-.1, X+.15, i/10), math.sin(i*1.3+k*2.1)*.4, H+.2+.07*math.cos(i*2+k))) for i in range(11)]
        es_tube(mb, ([vine[-1]]+pts) if k == 0 else pts, .03, '#705032', L3(6, 4, 3), jit=.2, seed=k)
    for i in range(en_k(54, 24, .55, .3)):                                                      # grappoli: piu' lunghi ai lati, il passaggio resta libero
        x = S.uniform(-X-.35, X+.35); y = S.uniform(-.62, .62); side = min(1., abs(x)/X)
        L = S.uniform(.28, .5)+side**3*S.uniform(.15, .55); z = H+S.uniform(-.02, .18); col = S.choice(EW_WIST)
        if C.lod < 2: es_tube(mb, [(x, y, z+.05), (x, y, z-L*.9)], [.006, .003], '#6E8A40', 3, caps=False)
        m = en_k(22, 6, .4, .2)
        for j in range(m):
            t = (j+.5)/m; r = .1*(1-t*.8); a = R.uniform(0, 6.28)
            en_leaf(mb, (x+math.cos(a)*r, y+math.sin(a)*r, z-L*t), (math.cos(a), math.sin(a), .35), lerp(.068, .034, t)*L3(1, 1.6, 2.6), col if t < .7 else EW_WIST[2], R.uniform(.9, 1.25), 1.57, .8)
    for i in range(en_k(68, 22, .5, .26)):                                                      # foglie composte sopra
        p = Vector((R.uniform(-X-.3, X+.3), R.uniform(-.65, .65), H+R.uniform(.14, .34))); a = R.uniform(0, 6.28); d = Vector((math.cos(a), math.sin(a), 0)); w = Vector((-d.y, d.x, 0)); col = R.choice(EN_LEAF)
        for j in range(L3(5, 3, 2)):
            for sg in (-1, 1): en_leaf(mb, p+d*j*.07*L3(1, 1.6, 2.4)+w*sg*.05+Vector((0, 0, -j*j*.008)), (R.gauss(0, .25), R.gauss(0, .25), 1), .06*L3(1, 1.5, 2.4), col, R.uniform(.9, 1.15), math.atan2(w.y, w.x)+sg*.3, .42)
    for x, y in ((-1.3, -.55), (-1.25, .55), (1.3, .5), (.3, .72), (-.4, -.72)): cushion(mb, R, Vector((x, y, .05)), R.uniform(.1, .18), R.choice(EN_MOSS))
    es_grass(mb, R, ((-1.42, -.4), (-1.3, .7), (1.4, -.55), (1.35, .65), (-.7, .78), (.8, -.8), (-1.0, -.78)), .9)
    return mb, [((-X-.12, -.12, -.2), (-X+.12, .12, H), 'rot', 0), ((X-.09, -.09, -.2), (X+.09, .09, H), 'rot', 0)]


def mountain_mossy_steps(_):
    """Cinque gradini di ardesia (1 m di salita) stretti fra massi coperti di muschio e felci."""
    mb = MB(); S, R = el_rng('mountain_mossy_steps'); N, rise, run = 5, .2, .34; y0 = -.85
    for i in range(N):
        y = y0+i*run; z = (i+1)*rise
        es_block(mb, S, (0, y+run/2+.03, z-rise*.75), (1.02, run+.1, rise*.5), '#6E7690', 0, .1, .03)
        x = -.6
        for w in (S.uniform(.4, .75), 0):
            w = w or .6-x; el_block(mb, S, (x+w/2, y+run/2, z-.06), (w*.97, run+.08, .13), S.uniform(-3, 3), S.choice(EN_SLATE), .09, cheap=C.lod > 1); x += w
        for _ in range(L3(2, 2, 1)): cushion(mb, R, Vector((R.choice((-1, 1))*R.uniform(.38, .55), y+R.uniform(.05, .3), z-.02)), R.uniform(.07, .13), R.choice(EN_MOSS))
    for sx in (-1, 1):
        for j, (y, h, rx) in enumerate(((-.68, .26, .34), (-.2, .46, .4), (.3, .68, .42), (.75, .86, .46))):
            c = (sx*(.82+S.uniform(-.05, .1)), y, h*.35)
            el_rock(mb, S, c, (rx, .38, h*.78), S.uniform(0, 180), S.choice(EN_SLATE), 0., .42, L3(13, 11, 9))
            for _ in range(L3(3, 3, 2)):
                a, q = R.uniform(0, 6.28), R.random()**.6
                cushion(mb, R, Vector((c[0]+math.cos(a)*q*rx*.65, c[1]+math.sin(a)*q*.26, h*(.88-.2*q*q))), R.uniform(.13, .22), R.choice(EN_MOSS))
            for _ in range(en_k(12, 6, .5, .3)):
                d = en_dir(R, .1, 1.); en_leaf(mb, (c[0]+d.x*rx*.8, c[1]+d.y*.3, c[2]+d.z*h*.72), d+Vector((0, 0, .6)), R.uniform(.035, .055)*L3(1, 1.4, 2.2), R.choice(EN_LEAF), 1., R.uniform(0, 6.28), .8)
    el_block(mb, S, (0, .95, .42), (1.25, .42, 1.1), 0, S.choice(EN_SLATE), .12, cheap=C.lod > 1)
    for x, y, z, s_ in ((-.78, .5, .66, .5), (.92, .0, .46, .38), (-1.1, -.35, .2, .4), (.35, 1.05, .9, .36)): en_fern(mb, R, x, y, z, s_, 5)
    es_grass(mb, R, ((-1.2, -.75), (1.25, -.6), (-.72, -1.02), (.68, -1.05), (-1.3, .35), (1.35, .45), (.4, 1.25)), 1.1)
    return mb, [((-.6, y0, -.2), (.6, y0+N*run, 0), 'rot', 0, .05, N*rise), ((-.6, y0+N*run, -.2), (.6, 1.16, N*rise), 'rot', 0), ((-1.3, -.9, -.2), (-.6, 1.1, .6), 'rot', 0), ((.6, -.9, -.2), (1.3, 1.1, .6), 'rot', 0)]


def ew_frond(mb, R, base, az, L, rise, col):
    """Fronda di felce: rachide arcuata e coppie di foglioline appuntite che calano verso la punta."""
    base = Vector(base); d = Vector((math.cos(az), math.sin(az), 0)); w = Vector((-d.y, d.x, 0)); c = hx(col)
    at = lambda t: base+d*L*t+Vector((0, 0, rise*(2.3*t-1.7*t*t)))
    if C.lod < 2: es_tube(mb, [at(t) for t in (0, .25, .5, .75, 1.)], [.014, .011, .008, .005, .002], '#6E8A34', 3, caps=False)
    m = L3(14, 7, 4); o = getattr(mb, 't', None); mb.t = None
    for i in range(m):
        t = .14+.86*i/m; p = at(t); f = (at(min(1, t+.02))-at(t-.02)).normalized(); q = L*.23*math.sin(math.pi*min(.95, .2+.8*t))*(1.05-.35*t); h = L*.8/m*.62
        for sg in (-1, 1):
            tip = p+w*sg*q+f*q*.45-Vector((0, 0, q*.3))
            mb.add([p-f*h*.6, p+w*sg*q*.45+f*(h*1.1+q*.1)-Vector((0, 0, q*.08)), tip, p+w*sg*q*.5-f*(h*.6-q*.2)-Vector((0, 0, q*.14))], [(0, 1, 2, 3)], [uv(PLASTER, .5, .5)]*4, [tuple(v*k*(.85+.35*t) for v in c) for k in (.75, 1.12, 1.2, .92)], mat=2, smooth=False)
    p = at(.96); mb.add([p-w*.02, at(1.08), p+w*.02], [(0, 1, 2)], [uv(PLASTER, .5, .5)]*3, [tuple(v*1.25 for v in c)]*3, mat=2, smooth=False); mb.t = o


def mountain_fern_clump(_):
    """Grande cespo di felci alto 0,9 m e largo 2 m, su sassi muschiati."""
    mb = MB(); S, R = el_rng('mountain_fern_clump')
    for n, L, rise, q in ((9, 1.0, .34, .12), (7, .82, .55, .08), (5, .55, .72, .04)):
        for i in range(L3(n, n, (n+1)//2+1)):
            k = L3(n, n, (n+1)//2+1); a = 6.2832*i/k+S.uniform(-.25, .25)+n
            ew_frond(mb, R, (math.cos(a)*q, math.sin(a)*q, .12), a, L*S.uniform(.85, 1.12), rise*S.uniform(.85, 1.15), S.choice(('#5CA22E', '#74B838', '#8ECA44', '#4C8C2C')))
    for x, y, r in ((-.55, -.35, .26), (.55, -.28, .22), (.42, .45, .28), (-.45, .46, .2), (.05, -.62, .15)):
        el_rock(mb, S, (x, y, r*.18), (r*1.3, r, r*.7), S.uniform(0, 180), S.choice(EN_SLATE), 0., .45, 9)
        cushion(mb, R, Vector((x*.95, y*.95, r*.6)), r*.75, R.choice(EN_MOSS))
    el_moss(mb, R, [(math.cos(a)*S.uniform(.2, .75), math.sin(a)*S.uniform(.2, .7), .02) for a in (.2, .9, 1.9, 2.8, 3.5, 4.1, 5.0, 5.7)], (.16, .26))
    for x, y in ((-.82, -.1), (.8, .12), (-.1, -.8), (.25, .72)):
        for _ in range(en_k(5, 2)): en_flower(mb, R, (x+R.gauss(0, .08), y+R.gauss(0, .08), R.uniform(.1, .2)), (0, -.3, 1), .032*L3(1, 1.3, 1.8), EN_WHITE[0])
    es_grass(mb, R, ((-.9, -.4), (.85, -.5), (.75, .6), (-.8, .55), (-.3, -.75), (.4, -.7)), 1.1)
    return mb, []


def ew_mum(mb, R, p, r, col, d=(0, -.4, 1.)):
    """Crisantemo: corone fitte di petali sottili che si richiudono al centro."""
    p = Vector(p); d = Vector(d).normalized(); a = d.orthogonal().normalized(); b = d.cross(a); c = hx(col); o = getattr(mb, 't', None); mb.t = None
    for j, (n, l, el, g) in enumerate(((18, 1.0, .02, .82), (15, .9, .38, .98), (11, .72, .8, 1.12), (7, .48, 1.2, 1.25))):
        n = L3(n, (n+1)//2, 0 if j > 1 else 6)
        for i in range(n):
            t = 6.2832*i/n+j*.5+R.uniform(-.1, .1); u = a*math.cos(t)+b*math.sin(t); s_ = d.cross(u)*r*.12*L3(1, 1.8, 2.8); l_ = r*l*R.uniform(.88, 1.12)
            m = p+(u*math.cos(el)+d*math.sin(el))*l_*.65; tip = m+(u*math.cos(el+.55)+d*math.sin(el+.55))*l_*.4
            mb.add([p, m+s_, tip, m-s_], [(0, 1, 2, 3)], [uv(PLASTER, .5, .5)]*4, [tuple(q*g*k for q in c) for k in (.7, 1.0, 1.15, 1.0)], mat=2, smooth=False)
    mb.t = o


def mountain_chrysanthemums(_):
    """Tre vasi di terracotta con crisantemi gialli, bianchi e cremisi."""
    mb = MB(); S, R = el_rng('mountain_chrysanthemums')
    for x, y, r, h, pot, col, n, fr in ((.02, -.12, .34, .52, '#8A5232', '#F4BC24', 8, .15), (-.55, .06, .24, .34, '#7A4A30', '#FFF4DC', 6, .125), (.56, .1, .22, .4, '#C0563A', '#B8244C', 7, .11)):
        jar = pot != '#C0563A'
        prof = ((0, .0, .6), (r*.66, .0, .7), (r*1.0, h*.45, 1.05), (r*.95, h*.72, 1.12), (r*.72, h*.93, .9), (r*.82, h*.95, 1.2), (r*.82, h, 1.15), (r*.66, h, .7)) if jar else ((0, 0, .6), (r*.7, 0, .75), (r*.93, h*.84, 1.05), (r*1.08, h*.85, 1.2), (r*1.08, h, 1.15), (r*.86, h, .7))
        es_rev_at(mb, x, y, 0, prof, L3(20, 12, 8), pot, True)
        es_rev_at(mb, x, y, 0, ((r*.82, h*.95, .8), (0, h*.99, .9)), L3(12, 8, 6), EL_SOIL)
        with tint(mb, '#356A28'):
            sheet(mb, lambda u, v: Vector((x+math.cos(6.2832*u)*math.cos(math.pi*v/2)*r*.8, y+math.sin(6.2832*u)*math.cos(math.pi*v/2)*r*.8, h+.02+math.sin(math.pi*v/2)*r*.75)), L3(10, 7, 5), L3(4, 3, 2), PLASTER, lambda u, v: .5+.5*v, lambda u, v: (.3+.3*tri_wave(u*2), .3+.4*v))
        for _ in range(en_k(round(r*330), 18, .4, .2)):
            d = en_dir(R, -.25, 1.); en_leaf(mb, (x+d.x*r*1.0, y+d.y*r*1.0, h+.06+d.z*r*.9), d+Vector((0, 0, .5)), R.uniform(.045, .07)*L3(1, 1.5, 2.3), R.choice(('#3E7A2C', '#589832', '#4C8A30')), R.uniform(.9, 1.15), R.uniform(0, 6.28), .72)
        for i in range(n):
            a = 2.4*i; q = math.sqrt((i+.25)/n); dx, dy = math.cos(a)*q, math.sin(a)*q
            p = Vector((x+dx*r*.98, y+dy*r*.9, h+.1+r*1.2*(1-q*q*.6)+S.uniform(-.02, .05)))
            es_tube(mb, [(x+dx*r*.4, y+dy*r*.4, h), p], [.01, .007], '#4E7A30', 3, caps=False)
            ew_mum(mb, R, p, fr*S.uniform(.85, 1.08), col, (dx*.7, dy*.7-.35, 1))
    for x, y in ((-.82, -.2), (-.3, -.44), (.4, -.42), (.84, -.1), (.3, .4), (-.4, .38)):
        el_block(mb, S, (x, y, .02), (S.uniform(.14, .24), S.uniform(.12, .18), .08), S.uniform(0, 180), S.choice(EN_SLATE), .25, cheap=C.lod > 0)
        if C.lod < 2: cushion(mb, R, Vector((x*.92, y*.92, .02)), R.uniform(.08, .14), R.choice(EN_MOSS))
    es_grass(mb, R, ((-.85, .12), (-.55, -.34), (.15, -.52), (.72, -.32), (.8, .3), (-.1, .42)), .7)
    return mb, []


EIGHT_FLORA = {f.__name__: f for f in (mountain_rice_paddy, mountain_golden_rice, mountain_mulberry, mountain_lotus_pond, mountain_wisteria_pergola, mountain_mossy_steps, mountain_fern_clump, mountain_chrysanthemums)}
