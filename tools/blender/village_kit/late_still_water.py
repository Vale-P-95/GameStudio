# Le cose a pelo d'acqua di Stillmere rifatte sulla tavola: barca di canne, canneti, nasse, panni. Quota 0 = pelo dell'acqua.
_sw_smooth = lambda a, b, x: (lambda t: t*t*(3-2*t))(max(0., min(1., (x-a)/(b-a))))
def _sw_wet(z, dry=1.):
    """Tinta del bagnato: sotto e appena sopra il pelo dell'acqua il materiale e' scuro e verdastro."""
    k = _sw_smooth(.055, .165, z); return tuple(dry*lerp(w, 1, k) for w in (.36, .37, .34))
def _sw_tube(mb, pts, rad, n, region, shade, caps=(0, 0), rep=1.4, wet=False):
    """Fascio tondo lungo una curva: rad(t) raggio, shade(t, i) chiaro o scuro, trama che corre per il lungo."""
    P_ = [Vector(p) for p in pts]; m = len(P_)-1; vs, cs, us = [], [], []; s_ = None; D = 0.
    for j, p in enumerate(P_):
        d = (P_[min(j+1, m)]-P_[max(j-1, 0)]).normalized(); s_ = (s_-d*s_.dot(d)) if s_ else d.cross(Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((0, 1, 0))); s_.normalize(); u = d.cross(s_); D += (p-P_[j-1]).length if j else 0
        for i in range(n):
            a = 2*math.pi*i/n; q = p+(s_*math.cos(a)+u*math.sin(a))*rad(j/m); e = shade(j/m, i); vs.append(q); cs.append(_sw_wet((mb.M @ q).z, e) if wet else (e, e, e)); us.append(uv(region, tri_wave(i/n*.5+.2), .56+.38*tri_wave(D*rep/2)))
    F = [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(m) for i in range(n)]
    if caps[0]: F.append(tuple(range(n))[::-1])
    if caps[1]: F.append(tuple(range(m*n, m*n+n)))
    mb.add(vs, F, us, cs)
# ---------- barca
_SW_L = 2.92
_sw_B = lambda t: .665*max(0., 1-abs(t)**2.15)**.95+.022                                             # mezza larghezza
_sw_g = lambda t: .40+.42*abs(t)**2.7+(.10*(-t)**5 if t < 0 else 0)                                 # bordo appena insellato, prua un filo piu' alta
_sw_k = lambda t: -.24+(_sw_g(1)+.10)*abs(t)**4.2                                                   # chiglia: pesca 24 cm, risale solo alle punte
def _sw_hull(t, v, inn=0., floor=None):
    a = math.pi*v; b = max(.004, _sw_B(t)-inn); z = lerp(_sw_g(t), min(_sw_k(t)+inn, _sw_g(t)-.03), math.sin(a)**.66); return Vector((_SW_L*t, -b*math.cos(a), z if floor is None else max(z, min(floor, _sw_g(t)-.03))))
def marsh_reed_boat(R):
    """Barca di canne lunga 6 m: scafo basso di fasci dorati cuciti da corde a passo regolare, tre traverse, remo, cima e cesto. Pesca 24 cm; il pagliolo sta sopra il pelo dell'acqua."""
    mb = MB(); N = L3(30, 14, 8); V = L3(11, 7, 8); sub = L3(3, 2, 1); T_ = [math.sin(math.pi/2*(2*i/N-1))*.35+(2*i/N-1)*.65 for i in range(N+1)]; tone = [R.uniform(.80, 1.) for _ in range(11)]; ph = [R.uniform(0, 6) for _ in range(11)]
    vs, cs, us = [], [], []; W = V*sub+1
    for t in T_:                                                                                    # fuori: fasci di canne affiancati, solco scuro fra l'uno e l'altro
        for q in range(W):
            v = q/(W-1); j = min(V-1, q//sub); fr = q/sub-j; e = 1e-3; p = _sw_hull(t, v); dt = _sw_hull(min(1, t+e), v)-_sw_hull(max(-1, t-e), v); dv = _sw_hull(t, min(1, v+e))-_sw_hull(t, max(0, v-e)); n = dv.cross(dt); n = n.normalized() if n.length > 1e-12 else Vector((0, 0, -1)); n = -n if n.dot(p-Vector((p.x, 0, _sw_g(t)+.2))) < 0 else n
            ridge = 0. if sub == 1 else math.sin(math.pi*fr)**.6 if 0 < fr < 1 else 0.; vs.append(p+n*(.030*ridge*min(1, _sw_B(t)*4)+(.015 if sub == 1 else 0)))
            c = (.93 if sub == 1 else lerp(.56, 1., ridge))*tone[j]*(1+.05*math.sin(t*9+ph[j])); cs.append(_sw_wet(vs[-1].z, c)); us.append(uv(THATCH, tri_wave(j*.37+q*.05), .56+.38*tri_wave((t+1)*_SW_L*.75+j*.3)))
    H_ = [(i*W+q, i*W+q+1, (i+1)*W+q+1, (i+1)*W+q) for i in range(N) for q in range(W-1)]
    with tint(mb, '#DCB084', False): mb.add(vs, H_, us, cs)
    m = L3(12, 6, 4); vs, cs, us = [], [], []                                                       # dentro: fianco in ombra e fondo piatto
    for t in T_:
        for q in range(m+1): p = _sw_hull(t*.985, q/m, .055, .075); vs.append(p); cs.append(lerp(.46, .86, _sw_smooth(.07, .42, p.z))); us.append(uv(THATCH, tri_wave(q/m*2.1), .56+.38*tri_wave((t+1)*_SW_L*.75)))
    with tint(mb, '#B08A62', False): mb.add(vs, [(i*(m+1)+q, i*(m+1)+q+1, (i+1)*(m+1)+q+1, (i+1)*(m+1)+q)[::-1] for i in range(N) for q in range(m)], us, cs)
    lip = lambda t, sg, up=0.: Vector((_SW_L*t, sg*(_sw_B(t)-.012), _sw_g(t)+up))
    with tint(mb, '#E4B686', False):                                                                # orlo: un fascio tondo per lato, le due punte si chiudono in un ceppo legato
        for sg in (-1, 1): _sw_tube(mb, [lip(t, sg) for t in T_], lambda q: .062*lerp(.62, 1, min(1, 5*min(q, 1-q)+.1)), L3(8, 5, 3), THATCH, lambda q, i: (.98, .80, 1.)[i % 3])
        for sg, up in ((-1, .20), (1, .10)):
            P_ = [_sw_hull(sg*.90, .5)+Vector((0, 0, .03)), _sw_hull(sg*.965, .5)+Vector((sg*.02, 0, 0)), Vector((sg*(_SW_L+.02), 0, _sw_g(sg)-.10)), Vector((sg*(_SW_L+.075), 0, _sw_g(sg)+up))]
            _sw_tube(mb, catmull(P_, L3(9, 4, 3)), lambda q: lerp(.050, .066, q), L3(9, 5, 4), THATCH, lambda q, i: (1., .78, .92)[i % 3], (0, 1), wet=True)
    rope = '#94683C'
    for i in range(L3(13, 7, 5)):                                                                   # legature a passo regolare, girate attorno all'orlo
        t = lerp(-.88, .88, i/(L3(13, 7, 5)-1)); q = L3(14, 7, 4); K = [(lambda p, c: p+(p-c).normalized()*L3(.034, .050, .080))(_sw_hull(t, lerp(.02, .98, k/q)), Vector((_SW_L*t, 0, _sw_g(t)+.15))) for k in range(q+1)]
        cord(mb, K, L3(.0155, .02, .03), rope)
        if C.lod == 0:
            for sg in (-1, 1): c = lip(t, sg); cord(mb, [c+Vector((.012*math.sin(a), math.cos(a)*.073, math.sin(a)*.073)) for a in (2*math.pi*k/9 for k in range(10))], .0155, rope)
    if C.lod < 2:
        for sg, up in ((-1, .20), (1, .10)):
            for h in L3((.0, .036, .072), (.03,), ()): c = Vector((sg*(_SW_L+.035+.25*h), 0, _sw_g(sg)-.035+up*.35+h)); cord(mb, [c+Vector((math.cos(a)*.079, math.sin(a)*.079, 0)) for a in (2*math.pi*k/L3(10, 6, 4) for k in range(L3(11, 7, 5)))], .018, '#B08850')
    with tint(mb, '#A9794A'):
        for y, l in ((-.30, 2.5), (-.10, 3.3), (.10, 3.3), (.30, 2.5))[::L3(1, 1, 9)]: plank(mb, R, (0, y, .088), (l, .185, .030), bev=.006) if C.lod < 2 else None   # pagliolo
    with tint(mb, '#BC8850'):
        for t in (-.50, .02, .52): plank(mb, R, (_SW_L*t, 0, .325), (.25, 2*_sw_B(t)-.07, .048), long=1, bev=.010)
    # remo posato sulla traversa di mezzo e sull'orlo, fermato da una cima; la pala sporge di poco
    a, b = Vector((1.35, .20, .385)), Vector((-1.05, -.735, .515)); d = (b-a).normalized(); s_ = d.cross(Vector((0, 0, 1))).normalized(); u = s_.cross(d)
    with tint(mb, '#B98A5A'):
        log(mb, R, a, b, .024, .021, wob=.05, seg=3, ends=(1, 0)); pr = ((-.06, .021, .021), (.10, .052, .017), (.24, .094, .013), (.50, .108, .010), (.62, .060, .008))[::L3(1, 1, 2)]; vs = [b+d*x+s_*w*c+u*h*e for x, w, h in pr for c, e in ((1, 0), (0, 1), (-1, 0), (0, -1))]; k = len(pr)
        mb.add(vs, [(i*4+q, i*4+(q+1) % 4, i*4+4+(q+1) % 4, i*4+4+q) for i in range(k-1) for q in range(4)]+[(3, 2, 1, 0), (k*4-4, k*4-3, k*4-2, k*4-1)], [uv(WOODS[2], .1+.09*i, .2+.2*q) for i in range(k) for q in range(4)], [.78 if q == 3 else .95 for i in range(k) for q in range(4)])
    if C.lod < 2: c = a.lerp(b, .80); cord(mb, [c+Vector((0, 0, -.03))+d*.03*math.cos(3*q)+u*math.cos(q)*.062+s_*math.sin(q)*.05 for q in (2*math.pi*k/8*2 for k in range(9))], .013, rope)
    with put(mb, -2.02, .0, .075, 20): merge(mb, basket(R, .20, .25))
    if C.lod < 2:                                                                                   # cima: rotolo sul pagliolo di poppa e capo dato volta al ceppo
        K = [Vector((1.98+math.cos(q)*(.10+.011*q*.55), math.sin(q)*(.10+.011*q*.55)*.88, .10+.012*math.sin(q*1.7)+.035*(q > 12))) for q in (i*.62 for i in range(L3(34, 18, 0)))]; e = K[-1]
        cord(mb, K[::L3(1, 2, 1)]+[e.lerp(Vector((_SW_L-.10, .03, _sw_g(.97)+.03)), q)+Vector((0, 0, -.05*math.sin(math.pi*q))) for q in (.35, .7, 1.)], .020, '#C49A62')
    blade(mb, R, (0, 0, .05), .02, .004, .1, 0, 1, .6)                                             # la superficie dell'erba deve esserci in ogni pezzo
    S_ = [-.98, -.8, -.5, 0, .5, .8, .98]; vs = [Vector((_SW_L*t, s*(_sw_B(t)+.05)*w, z)) for t in S_ for s, w, z in ((-1, .62, max(-.24, _sw_k(t))), (-1, 1, max(.30, _sw_g(t)-.10)), (1, 1, max(.30, _sw_g(t)-.10)), (1, .62, max(-.24, _sw_k(t))))]; k = len(S_)
    return mb, [('mesh', vs, [(i*4+q, i*4+4+q, i*4+4+(q+1) % 4, i*4+(q+1) % 4) for i in range(k-1) for q in range(4)]+[(0, 1, 2, 3), (k*4-1, k*4-2, k*4-3, k*4-4)])]
# ---------- canneti
def _sw_leaf(mb, R, p, h, w, az, out, k, lit):
    """Foglia larga che parte dal fondo, sale dritta fino al pelo e poi si piega in fuori: radice scura, punta chiara."""
    d = Vector((math.cos(az), math.sin(az), 0)); a = az+math.pi/2+R.gauss(0, .5); s_ = Vector((math.cos(a), math.sin(a), 0))*w/2; r = BLADES[k]; p = Vector(p); H = h-p.z; arc = L3(1, 1, .62)*out*R.uniform(.85, 1.35); cv = R.uniform(1.7, 2.5)
    f = lambda s: p+d*(arc*h*(.10*s+.90*s**cv))+Vector((0, 0, H*s*(1+.10*arc*(1-s))-.62*arc*h*s**4.5)); Q = L3((0, .50, .78, 1.), (0, .62, 1.), (0, 1.)); wd = L3((.75, 1., .72), (.85, .95), (1.1,)); m = len(wd)
    sh = L3((.30, .76, 1., 1.), (.36, .90, 1.), (.42, 1.)); vs = [f(s)+s_*g*q for s, q in zip(Q, wd) for g in (-1, 1)]+[f(1.)]
    mb.add(vs, [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(m-1)]+[(2*m-2, 2*m-1, 2*m)], [uv(r, g, s*.9) for s in Q[:-1] for g in (0, 1)]+[uv(r, .5, 1)], [tuple(lit*e*q for q in ((.80, .95, .80) if i == 0 else (.96, 1., .84) if i < m else (1., 1., 1.))) for i, e in enumerate(sh[:-1]) for _ in (0, 1)]+[(lit, lit, lit)], mat=1)
def _sw_plume(mb, R, p, h, az):
    """Pannocchia di canna: stelo e piuma chiara che pende da un lato."""
    d = Vector((math.cos(az), math.sin(az), 0)); q = p+d*.16*h+Vector((0, 0, h+.8)); mid = p+d*.03*h+Vector((0, 0, (h+.8)*.6)); r = BLADES[1]; s_ = Vector((-d.y, d.x, 0))
    for a, b in ((p, mid), (mid, q)): mb.add([a-s_*.009, a+s_*.009, b+s_*.006, b-s_*.006], [(0, 1, 2, 3)], [uv(r, 0, .1), uv(r, 1, .1), uv(r, 1, .6), uv(r, 0, .6)], [.6, .6, .85, .85], mat=1)
    n = L3(9, 4, 0)
    for i in range(n):
        t = i/(n-1); o = q+d*.13*t**1.5+Vector((0, 0, .20*t)); sg = -1 if i % 2 else 1; l = lerp(.25, .13, t)*L3(1, 1.4, 1); e = (d*.75+s_*sg*.55*(1-t*.5)+Vector((0, 0, .35+.4*t))).normalized()*l; w = e.cross(d+s_*.2).normalized()*.028*L3(1, 1.8, 1)
        mb.add([o, o+e*.45+w, o+e, o+e*.45-w], [(0, 1, 2, 3)], [uv(r, .5, .3), uv(r, 1, .6), uv(r, .5, 1), uv(r, 0, .6)], [(.80, .72, .66), (1., .93, .86), (1., 1., .98), (.90, .82, .76)], mat=1)
def _sw_reeds(tufts_, n0, n1, n2, npl, ncat):
    """tufts_: (x, y, raggio al piede, altezza, quota di foglie); un canneto e' fatto di pochi ciuffi compatti con l'acqua libera in mezzo."""
    def go(R):
        mb = MB(); tot = sum(q[4] for q in tufts_); tall = []
        for x, y, r, h, q in tufts_:
            for _ in range(max(3, round(L3(n0, n1, n2)*q/tot))):
                az = R.uniform(0, 6.283); e = R.random()**.55; p = (x+math.cos(az)*r*e, y+math.sin(az)*r*e, L3(-.8, -.8, -.3)); hh = h*lerp(1., .72, e**2)*R.uniform(.62, 1.14)
                _sw_leaf(mb, R, p, hh, R.uniform(.036, .062)*L3(1, 1.75, 6.5), az+R.gauss(0, .35), lerp(.10, .74, e)*R.uniform(.7, 1.2), R.choice((0, 2, 0, 0, 3, 1)), R.uniform(.80, 1.))
            tall.append((x, y, r, h))
        S = random.Random(11)
        if C.lod < 2:
            for i in range(npl): x, y, r, h = tall[i % len(tall)]; az = S.uniform(0, 6.28); _sw_plume(mb, S, Vector((x+math.cos(az)*r*.4, y+math.sin(az)*r*.4, -.8)), h*S.uniform(.92, 1.06), az)
            for i in range(ncat):
                x, y, r, h = tall[i % len(tall)]; az = S.uniform(0, 6.28); p = Vector((x+math.cos(az)*r*.5, y+math.sin(az)*r*.5, -.8)); q = p+Vector((math.cos(az)*.14, math.sin(az)*.14, .8+h*S.uniform(.90, 1.02))); d = (q-p).normalized(); s_ = d.cross(Vector((1, 0, 0))).normalized()*.008; rb = BLADES[2]
                mb.add([p-s_, p+s_, q+s_*.5, q-s_*.5], [(0, 1, 2, 3)], [uv(rb, 0, .1), uv(rb, 1, .1), uv(rb, 1, .8), uv(rb, 0, .8)], [.5, .5, .9, .9], mat=1)
                with tint(mb, '#7A4A2C'): lathe(mb, [(.010, -.30, .7), (.029, -.27, .9), (.031, -.10, 1.), (.0, -.05, 1.)], PLASTER, tuple(q), n=L3(6, 4, 3))
        pads = []
        for i in range(L3(4, 4, 1)):                                                               # ninfee al piede dei ciuffi, verso l'acqua libera
            x, y, r, h = tall[i % len(tall)]; a = math.atan2(-y, -x)+S.uniform(-1.2, 1.2) if i % 2 else S.uniform(-2.4, -.8); pads.append((x+math.cos(a)*(r+S.uniform(.24, .40)), y+math.sin(a)*(r+S.uniform(.24, .40)), S.uniform(.13, .21)))
        for x, y, r in pads:
            m = L3(11, 6, 4); a0 = S.uniform(0, 6.28); rs = S_PAINT[S.choice((0, 3, 4, 7))]; pts = [Vector((x, y, .022))]+[Vector((x+math.cos(a0+5.75*i/m)*r, y+math.sin(a0+5.75*i/m)*r, .026+S.uniform(0, .022))) for i in range(m+1)]
            with tint(mb, S.choice(('#6F9448', '#7FA352', '#97A35A'))): mb.add(pts, [(0, 1+i, 2+i) for i in range(m)], [uv(rs, .5+(p.x-x)*1.5, .5+(p.y-y)*1.5) for p in pts], [.8]+[1.1]*(m+1))
        return mb, []
    return go
# ---------- nasse
def _sw_trap(mb, R, x, y, r, h, z0=-.15, lean_=0, rz=0):
    """Campana di vimini: fondo piatto e chiuso, fianco quasi dritto, spalla tonda, collo stretto col collare. h = altezza sopra lo zero."""
    H = h-z0; prof = ((0., .95), (.06, 1.), (.30, .985), (.50, .94), (.64, .865), (.75, .755), (.84, .60), (.91, .41), (.945, .29), (1., .275)); S = random.Random(int(r*1000))
    def pr(t):
        for (a, p), (b, q) in zip(prof, prof[1:]):
            if t <= b: return r*lerp(p, q, (t-a)/(b-a))
        return r*prof[-1][1]
    wet = lambda z, e=1.: _sw_wet(z, e); on = lambda a, t, o=0.: Vector((math.cos(a)*(pr(t)+o), math.sin(a)*(pr(t)+o), z0+H*t))
    m = L3(16, 9, 7); T_ = L3((0, .08, .3, .5, .64, .75, .84, .91, .95, 1.), (0, .3, .64, .84, 1.), (0, .3, .64, .84, 1.)); k = len(T_)
    with put(mb, x, y, 0, rz, lean_):
        vs = [on(2*math.pi*i/m, t, -.020*L3(1, 1, .3)) for t in T_ for i in range(m+1)]; e = L3(.56, .66, .82); cs = [wet(v.z, e*lerp(1, .9, i % 2)) for i, v in enumerate(vs)]       # intreccio fitto dietro le coste: si legge pieno, il fondo e' chiuso
        with tint(mb, L3('#D0A06C', '#D0A06C', '#CDAE84'), False): mb.add(vs, [(j*(m+1)+i, j*(m+1)+i+1, (j+1)*(m+1)+i+1, (j+1)*(m+1)+i) for j in range(k-1) for i in range(m)]+[tuple(range(m))[::-1], tuple((k-1)*(m+1)+i for i in range(m))], [uv(WICK, tri_wave(i/m*2), t) for t in T_ for i in range(m+1)], cs)
        rib, ring = L3(18, 8, 0), L3(12, 6, 3)
        def rod(P_, rr, col, n):
            with tint(mb, col): _sw_tube(mb, P_, lambda q: rr, n, PLASTER, lambda q, i: (1., .62)[i % 2], wet=True)
        for i in range(rib): a = 2*math.pi*i/rib; rod([on(a, t, .006) for t in ((0., .2, .4, .55, .68, .79, .87, .93, 1.) if C.lod == 0 else (0., .3, .7, .9, 1.))], L3(.0095, .017, 0), S.choice(('#A9763F', '#94652F', '#B98850')), L3(4, 3, 3))
        for j in range(ring):
            t = lerp(.03, .90, (j/(ring-1))**.92); q = L3(27, 10, 7); rod([on(2*math.pi*i/q, t+S.gauss(0, .004)*(0 < i < q), (.011+(.008 if (i+j) % 2 else -.003)) if C.lod == 0 else .010) for i in range(q+1)], (.0175 if j == 0 else .0105)*L3(1, 1.8, 1.7), S.choice(('#C08F55', '#A97A45', '#CB9C62')), L3(4, 3, 3))
        for t, rr in L3(((.95, .016), (1., .020)), ((.98, .030),), ()): q = L3(14, 7, 5); rod([on(2*math.pi*i/q, t, .012) for i in range(q+1)], rr, '#7E552C', L3(5, 3, 3))
        with tint(mb, '#6E4C2C'): lathe(mb, [(r*.25, H+z0-.012, .55), (r*.10, H+z0-.03, .22), (0, H+z0-.03, .22)], PLASTER, n=L3(10, 6, 4))
def marsh_fish_traps(R):
    """Tre nasse a campana di misura diversa, legate fra loro da una cima col sughero. Il fondo e' chiuso e sta 15 cm sotto lo zero: vanno bene nell'acqua bassa e posate sulle assi."""
    mb = MB(); A = ((-.52, .18, .46, .92), (.50, .30, .385, .74), (.08, -.60, .31, .56)); [_sw_trap(mb, R, *q, lean_=l, rz=z) for q, l, z in zip(A, (2, -3, 3), (10, 60, 120))]
    if C.lod < 2:
        top = [Vector((x, y, h+.01)) for x, y, r, h in A]; side = lambda i, a, z: Vector((A[i][0]+math.cos(a)*A[i][2]*.40, A[i][1]+math.sin(a)*A[i][2]*.40, z))
        for i in (0, 1, 2): x, y, r, h = A[i]; cord(mb, [Vector((x+math.cos(a)*r*.43, y+math.sin(a)*r*.43, h-.105*(h+.15)+.01*math.sin(a))) for a in (2*math.pi*k/L3(10, 6, 4) for k in range(L3(11, 7, 5)))], L3(.0165, .02, 0), '#C6A470')
        for i, j, s in ((0, 1, .16), (1, 2, .10)):
            a = math.atan2(A[j][1]-A[i][1], A[j][0]-A[i][0]); p, q = side(i, a, A[i][3]-.08), side(j, a+math.pi, A[j][3]-.07); cord(mb, sag(p, q, s), L3(.0165, .02, 0), '#C6A470')
            if i == 0:
                c = p.lerp(q, .5)-Vector((0, 0, s))
                with put(mb, c.x, c.y, c.z-.06), tint(mb, '#C4543A'): lathe(mb, [(0, 0, .7), (.05, .015, .85), (.065, .06, 1), (.05, .105, 1), (0, .12, .9)], PLASTER, n=L3(12, 7, 5))
    blade(mb, R, (0, .1, -.12), .02, .004, .1, 0, 1, .5)
    return mb, [((x-r*.86, y-r*.86, -.15), (x+r*.86, y+r*.86, h*.93)) for x, y, r, h in A]
# ---------- panni
def _sw_peg(mb, R, x, z):
    """Molletta di legno spaccato a cavallo della corda. Il peg di linen.py e' coperto da quello di sawmill.py, che e' un piolo."""
    with put(mb, x, 0, z, R.uniform(-5, 5), R.uniform(-7, 7), 0), tint(mb, R.choice(('#C9A06A', '#B98A55', '#D2B07C'))):
        for sg in (-1, 1): plank(mb, R, (0, sg*.018, .004), (.025, .012, .115), Matrix.Rotation(math.radians(sg*4), 4, 'X'), long=2, bev=.003)
def marsh_laundry(R):
    """Cinque panni rettangolari stesi fra due pali su una corda che si insella, 4 m: crema, verde acqua, mattone. Stoffa simulata, pieghe morbide e mollette."""
    mb = MB(); z = lambda x: 2.17-.30*(1-(x/1.9)**2); m = L3(18, 8, 4)
    for x in (-1.95, 1.95): pile(mb, R, x, 0, -.5, 2.35, .07, .06, 2.15)
    cord(mb, [Vector((-1.9+3.8*i/m, 0, z(-1.9+3.8*i/m))) for i in range(m+1)], L3(.0175, .018, .024))
    global peg
    old, peg = peg, _sw_peg
    for x, w, h, c, d, t in ((-1.34, .52, .80, '#EADDC0', 0, '#CDB78E'), (-.67, .56, .72, '#5FA596', 0, '#437F73'), (.02, .58, .92, '#C2502F', 0, '#8E3A22'), (.70, .54, .76, '#F0E5CC', 3, None), (1.33, .48, .66, '#6FA9A0', 0, '#EADDC0')):
        k0 = len(mb.v); f0 = len(mb.f)
        with put(mb, x, 0, 0): garment(mb, R, 'telo', w, h, c, d, t, lambda q, x=x: z(x+q))
        ph = x*7; cut = {i for f, q in zip(mb.f[f0:], mb.m[f0:]) if q == 3 for i in f} if C.lod < 2 else ()
        for i in cut:                                                                              # pieghe morbide a canna che nascono dalle mollette e si aprono verso l'orlo
            v = mb.v[i]; q = v.x-x; g = _sw_smooth(.02, .45, z(v.x)-v.z); a = q*21/(1+.25*g)+ph+.8*math.sin(q*5+ph); e = math.sin(a)+.35*math.sin(a*1.9+1); v.y += .023*g*e; k = 1-.13*g*max(0, e)+.05*g*max(0, -e); mb.c[i] = tuple(min(1., p*k) for p in mb.c[i])
    peg = old
    blade(mb, R, (-1.95, 0, .02), .02, .004, .1, 0, 1, .7)
    return mb, []
LATE.update({"marsh_reed_boat": marsh_reed_boat, "marsh_fish_traps": marsh_fish_traps, "marsh_laundry": marsh_laundry,
             "marsh_reed_bed": _sw_reeds(((-1.18, .30, .27, 1.78, 1.35), (.05, -.42, .20, 1.30, .85), (1.22, .20, .25, 1.58, 1.2), (.42, .82, .15, 1.0, .5)), 540, 150, 61, 5, 3),
             "marsh_reed_bed_b": _sw_reeds(((-.62, .22, .24, 1.66, 1.3), (.70, .02, .18, 1.18, .8), (-.02, -.72, .13, .88, .45)), 345, 74, 40, 3, 2)})
BARE.update(("marsh_reed_boat", "marsh_fish_traps", "marsh_laundry"))                               # stanno nell'acqua o sulle assi: niente erba ai piedi
