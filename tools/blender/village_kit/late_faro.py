# ---------- The Floe, tema "faro": lo sperone col segnale di fuoco, il segnavia della sorgente, la buca della slitta-letto.
# Tavole: floe-estensione-2-veduta (sperone), floe-dettagli-3-angoli (cono di pietre, stendardi; slitta nella neve), floe-estensione-3-sorgente (segnavia).
_faro_H, _faro_RT, _faro_W = 10.0, 6.2, 2.7                                                          # quota del terrazzo, raggio del terrazzo, larghezza della rampa
_faro_END, _faro_LAND, _faro_LEAD = 285., 302., -14.                                                 # gradi: la rampa sale da 0 a END, pianerottolo fino a LAND, poi parete a picco fino a 360+LEAD
_faro_DARK, _faro_STONE = ('#565A68', '#646A78', '#4A4F5E', '#707686'), ('#8A94A4', '#7C8898', '#98A0AC', '#6E7A8C')


def _faro_lite(f, *a, **k):
    """Esegue f un livello di dettaglio sotto: per i pezzi piccoli ripetuti a centinaia."""
    o = C.lod; C.lod = min(2, o+1)
    try: return f(*a, **k)
    finally: C.lod = o
def _faro_both(V, F):
    """Aggiunge a F il rovescio delle facce date, su vertici propri: una faccia doppia sugli stessi vertici Blender la butta."""
    k = len(V); return V+V, F+[tuple(k+i for i in f[::-1]) for f in F]
def _faro_ri(t):
    """Raggio del filo interno della rampa a t gradi."""
    return lerp(8.5, _faro_RT+.15, min(1, max(0, t/_faro_END)))


def _faro_zr(t): return _faro_H*min(1, max(0, t/_faro_END))
def _faro_at(t, r, z=0):
    a = math.radians(t-90); return Vector((math.cos(a)*r, math.sin(a)*r, z))


def _faro_profile(t, cliff_, no, ni):
    """Profilo dello sperone a t gradi, dal piede alla cima: [(raggio, quota, quanto puo' sporgere, quanto si allarga in contrafforte)]."""
    nr = 3; foot = 11.6
    if cliff_:
        n = no+nr+ni; out = []
        for j in range(n+1):
            k = j/n; out.append((lerp(foot+.6, _faro_RT, k**1.45), lerp(-1.4, _faro_H, k), min(1, (1-k)*5)*min(1, .4+k*3), (1-k)**1.3))
        return out
    z, ri = _faro_zr(t), _faro_ri(t); ro = ri+_faro_W; out = []
    for j in range(no): k = j/no; out.append((lerp(max(foot, ro+.35), ro, k**.8), lerp(-1.4, z-.02, k), min(1, (1-k)*4)*min(1, z/2.2), (1-k)**1.2*min(1, z/2.5)))
    for j in range(nr): k = j/nr; out.append((lerp(ro, ri, k), z, 0, 0))
    for j in range(ni+1): k = j/ni; out.append((lerp(ri, _faro_RT, k**.8), lerp(z, _faro_H, k), min(1, k*4)*min(1, (1-k)*4)*.75*min(1, (_faro_H-z)/2.), 0))
    return out


def _faro_banner(mb, R, x, y, top, w, h, sg, sd):
    """Stendardo blu strappato che garrisce, con il segno a onda in chiaro."""
    def f(u, v):                                                                                    # u dal palo all'orlo libero, v dal basso all'alto
        tear = (.10*math.sin(v*19+sd)+.13*n3((v*6, sd, 2), 1.)) * u
        return Vector((x+sg*(u*w+tear*w), y+.20*math.sin(u*6.5+sd)*u+.10*u*math.sin(v*5+sd), top-.30*u*u*w*.5-(1-v)*h*(1-.40*u)-.05*math.sin(u*9+sd)*u))
    nu, nv = L3(16, 9, 4), L3(9, 5, 2)
    two_faced(mb, f, nu, nv, '#2E5E8A', lambda u, v: .92+.28*n3((u*5+sd, v*5, 1), 1.)-.16*u, .02)
    if C.lod == 2: return
    for k in range(3):                                                                              # il segno: tre onde chiare, su entrambe le facce
        for off in (-.035, .035):
            cord(mb, [f(.16+.52*i/12, .40+.15*k+.075*math.sin(i*.95+k))+Vector((0, off, 0)) for i in range(13)], .030, '#D2DEE8')
    for k in range(L3(9, 5, 0)):                                                                    # strisce strappate lungo l'orlo
        v = (k+.5)/9; p = f(.98, v); d = Vector((sg*R.uniform(.25, .55), R.uniform(-.1, .1), -R.uniform(.05, .28)))
        two_faced(mb, lambda a, b: p+d*a+Vector((0, .04*math.sin(a*7), (b-.5)*.11*(1-a*.9))), 4, 1, '#28527A', .9, .008)


def _faro_flame(mb, R, h, k):
    """Fiamma scolpita che si vede da lontano: lingue piegate, brace in basso e chiaro nel cuore. La fiamma mossa la aggiunge il gioco."""
    o = getattr(mb, 't', None); mb.t = None; n = L3(6, 5, 3)
    for i in range(k):
        a = 6.2832*i/k+R.uniform(-.3, .3); r = .16+.34*(i % 3)/2; hh = h*(1.05-.62*r)*R.uniform(.8, 1.08); w = .30*R.uniform(.8, 1.15); c = Vector((math.cos(a)*r, math.sin(a)*r, 0)); ph = R.uniform(0, 6)
        for q in (0, 1.05, 2.1):
            d = Vector((math.cos(a+q), math.sin(a+q), 0)); vs, us, cs = [], [], []
            for j in range(n+1):
                t = j/n; ww = w*math.sin(math.pi*min(1, .16+t*.84))**.8*(1-t*.35)*(1 if j < n else 0); m = c*(1-t*.55)+Vector((.16*math.sin(t*4+ph)*t, .12*math.cos(t*3.4+ph)*t, hh*t))
                for s_ in (-1, 1): vs.append(m+d*ww*s_); us.append(uv(FIRE, min(.95, .15+.8*(1-t)*.9), .5)); cs.append((1.25, lerp(1.05, .50, t), lerp(.62, .16, t)))
            F = [(2*j, 2*j+1, 2*j+3, 2*j+2) for j in range(n)]
            mb.add(vs, F, us, cs, smooth=False); mb.add(vs, [f_[::-1] for f_ in F], us, cs, smooth=False)
    mb.t = o


def floe_faro_crag(R):
    """Sperone di roccia del faro, 23 m di diametro e 10 di altezza: una cengia larga 2,7 m sale tutt'attorno (13 gradi) fino al terrazzo di 12 m col muretto a secco. Si sale dal fronte (-Y), verso destra."""
    mb = MB(); no, ni = L3((10, 11), (6, 7), (3, 4)); H, RT = _faro_H, _faro_RT
    f = crag(random.Random(41), 0, 66, -1.4, H, (2.0, 2.7), 66., amp=.80); f2 = crag(random.Random(43), 0, 66, -1.4, H, (.85, 1.2), 66., amp=.20)
    T = [(lerp(_faro_LEAD, _faro_LAND, i/L3(96, 52, 24)), False) for i in range(L3(96, 52, 24)+1)]
    T += [(lerp(_faro_LAND+.4, 360+_faro_LEAD-.4, i/L3(20, 11, 5)), True) for i in range(L3(20, 11, 5)+1)]+[(360+_faro_LEAD, False)]
    mix = L3((.2, .4, .6, .8), (.33, .67), ()); T = [(t, cl, None) for t, cl in T]                       # le due pareti radiali che chiudono la rampa: colonne intermedie mosse dal rumore
    c0 = next(i for i, q in enumerate(T) if q[1]); T = T[:c0]+[(_faro_LAND+.2, True, k) for k in mix]+T[c0:-1]+[(360+_faro_LEAD-.2, True, 1-k) for k in mix]+T[-1:]
    P_, T_ = [], []
    for t, cl, w in T:
        a, b = [], []; tt = t % 360
        prof = _faro_profile(t if t < 330 else t-360 if not cl else t, cl, no, ni)
        if w is not None: q = _faro_profile(_faro_LAND if t < 330 else _faro_LEAD, False, no, ni); prof = [(lerp(a_[0], b_[0], w), lerp(a_[1], b_[1], w), .8*b_[2], b_[3]*w) for a_, b_ in zip(q, prof)]
        for r, z, e, fl in prof:
            s_ = math.radians(tt)*10.5; d, tn, g = f(s_, z); d2, t2, _ = f2(s_, z)
            out = e*(max(-.35, d)+d2+.35*n3((s_*.35, z*.5, 3), 1.)+(.45 if cl else 0)+.9*max(0, n3((s_*.16, 4, z*.12), 1.)))+fl*3.4*max(0, .12+n3((s_*.21, 9, 2), 1.)*1.5); side = 0 if w is None else 4.5*n3((r*.8, z*.7, 7), 1.)*min(1, max(0, (H-z)*.6)); a.append(_faro_at(t+side, r+out, z+(.06*n3((s_*.9, r*1.3, 5), 1.) if e == 0 and not cl and z > .1 else 0))); b.append((tn*(.8+.2*t2), g))
        P_.append(a); T_.append(b)
    rock_grid(mb, R, P_, T_, .56, '#77706C', False, .10)
    first = next(i for i, (_, cl, w) in enumerate(T) if cl)
    for _ in range(L3(16, 9, 3)):                                                                    # neve rimasta sulle cenge della parete a picco
        i, j = R.randrange(first+2, len(P_)-2), R.randrange(3, no+ni); p, q = P_[i][j], P_[i][j+1]
        if (q-p).xy.length > .35*(q-p).length: snow_heap(mb, R, p.x*.5+q.x*.5, p.y*.5+q.y*.5, .40, R.uniform(.5, .9), .22, T[i][0]-90, min(p.z, q.z)+.02)
    # piano del terrazzo: neve battuta, piu' chiara verso il bordo
    n = L3(48, 30, 14)
    with tint(mb, FSNOW): sheet(mb, lambda u, v: _faro_at(360*u, RT*v+.1*(v > .99), H+.015+.05*max(0, v-.75)*n3((u*30, v*3, 1), 1.)), n, L3(6, 4, 2), PLASTER, lambda u, v: .80+.20*v+.14*n3((u*19, v*6, 3), 1.), flip=True, smooth=True)
    # lastre del pavimento, sotto la torre e verso l'arrivo
    for _ in range(L3(44, 20, 0)): q = _faro_at(R.uniform(0, 360), RT*.80*R.random()**.5, H-.02); bcn_slab(mb, R, q, R.uniform(.45, .95), R.uniform(.35, .7), .10, R.uniform(0, 180))
    # gradoni consumati sulla rampa: lastre a filo di neve, piu' fitte verso la cima
    for k in range(L3(54, 30, 0)):
        t = 3+k*(_faro_LAND-6)/L3(54, 30, 1); ri = _faro_ri(t)
        for q in range(2):
            if R.random() < .72: bcn_slab(mb, R, _faro_at(t+R.uniform(-1.4, 1.4), ri+.75+q*.92+R.uniform(-.22, .22), _faro_zr(t)-.02), R.uniform(.38, .74), R.uniform(.55, 1.05), .11, t+R.uniform(-24, 24))
    # neve portata dal vento contro la parete interna della cengia
    for k in range(L3(30, 16, 5)):
        t = 6+k*270/L3(30, 16, 5); q = _faro_at(t, _faro_ri(t)+.12, _faro_zr(t)-.03); _faro_lite(snow_heap, mb, R, q.x, q.y, R.uniform(.25, .42), R.uniform(.5, .9), R.uniform(.14, .34), t, q.z)
    # muretto a secco attorno al terrazzo, aperto dove arriva la rampa; ogni tanto una pietra ritta
    m = L3(46, 34, 20)
    for i in range(m):
        t = 360*i/m
        if 268 < t < 303: continue
        for row, z in enumerate((.02, .34)[:L3(2, 2, 1)]):
            if row and (i % 7 in (2, 3)): continue
            q = _faro_at(t+(3.4 if row else 0), RT-.34, H+z); _faro_lite(stone_, mb, R, tuple(q), (.40, 6.283*RT/m*1.08, R.uniform(.34, .46)*(1 if C.lod < 2 else 1.7)), t-90, R.choice(_faro_STONE))
        if i % 3 == 0 and C.lod < 2: q = _faro_at(t, RT-.34, H+.68 if i % 7 not in (2, 3) else H+.36); _faro_lite(snow_heap, mb, R, q.x, q.y, .18, .40, .10, t-90, q.z)
    for t in (38, 122, 206, 304):
        q = _faro_at(t, RT-.42, H-.05); _faro_lite(stone_, mb, R, tuple(q), (.48, .60, 1.35), t+R.uniform(-8, 8), R.choice(_faro_STONE)); _faro_lite(snow_heap, mb, R, q.x, q.y, .24, .26, .16, 0, H+1.22)
    # lance appoggiate al muretto, a fascio
    for k in range(L3(6, 6, 3)):
        t = 150+k*2.6; a, b = _faro_at(t, RT-.95, H-.02), _faro_at(t+R.uniform(-2, 2), RT-.32, H+2.15+R.uniform(-.15, .2)); woody(mb, R, [a, a.lerp(b, .5), b], .034, .026, BCN_WOOD[k % 3], n=L3(8, 6, 4), tip=False)
        d = (b-a).normalized(); s_ = _faro_at(t+90, .055); blade = [b-d*.02-s_, b+d*.34, b-d*.02+s_]
        for vs in (blade, blade[::-1]): cs_quad(mb, vs, [hx('#8E98A6')]*3)
        if C.lod < 2: fl_lash(mb, b-d*.06, d, .04, 4, .012, FC_HEMP)
    # parapetto della rampa: paletti d'osso e di legno, due corde, straccetti blu
    posts = [t for t in [2+i*17.2 for i in range(17)] if t < 284]; tops = []
    for i, t in enumerate(posts):
        q = _faro_at(t, _faro_ri(t)+_faro_W-.22, _faro_zr(t)); up = q+_faro_at(t, .06, 1.15)
        if i % 3 == 1: painted(mb, M_BONE, lambda: bone(mb, R, [q-Vector((0, 0, .4)), q+Vector((0, 0, .5)), up, up+Vector((0, 0, .16))], (.12, .08, .11, .03), TUSK, seg=L3(4, 2, 1)))
        else: woody(mb, R, [q-Vector((0, 0, .4)), q.lerp(up, .55), up+Vector((0, 0, .10))], .095, .07, BCN_WOOD[i % 3], n=L3(10, 7, 5), frost=.2, tip=False)
        fl_lash(mb, up-Vector((0, 0, .12)), (0, 0, 1), .10, 5, .020, FC_HEMP); tops.append((q, up))
        if C.lod < 2: f_ = q+Vector((0, 0, -.02)); _faro_lite(snow_heap, mb, R, f_.x, f_.y, .26, .22, .12, 0, f_.z)
        if i % 4 == 2: fl_tassel(mb, R, up-Vector((0, 0, .2)), .55, BCN_BLUE)
    for (q0, a), (q1, b) in zip(tops, tops[1:]):
        cord(mb, sag(a-Vector((0, 0, .10)), b-Vector((0, 0, .10)), .14), .026, ROPE_T)
        if C.lod < 2: cord(mb, sag(q0.lerp(a, .48), q1.lerp(b, .48), .10), .022, ROPE_T)
    # i due montanti d'ingresso, zanne incrociate alte 3 m
    for r in (_faro_ri(0)+.05, _faro_ri(0)+_faro_W+.10):
        sg = -1 if r > 9.5 else 1; q = _faro_at(-5, r, -.5)
        painted(mb, M_BONE, lambda: bone(mb, R, [q, q+Vector((0, 0, 1.6)), q+_faro_at(-5, sg*.35, 2.9), q+_faro_at(-5, sg*.95, 3.8)], (.20, .16, .11, .02), TUSK, seg=L3(6, 3, 2)))
        fl_lash(mb, q+Vector((0, 0, 1.35)), (0, 0, 1), .19, 7, .028, FC_HEMP); fl_tassel(mb, R, q+Vector((0, -.18, 1.35)), .75, BCN_BLUE); f_rocks(mb, R, [(q.x+.3, q.y-.2), (q.x-.35, q.y+.1)], (.25, .42), .8)
    rock_tufts(mb, R, P_[first:-1], 26)
    # massi caduti al piede, a gruppi, fuori dall'ingresso
    for t, r, s_ in ((38, 12.3, .9), (47, 12.9, .5), (112, 12.4, 1.1), (121, 13.1, .55), (128, 12.2, .7), (196, 12.5, 1.0), (207, 13.0, .6), (262, 12.4, .9), (316, 12.7, 1.3), (325, 13.6, .7), (331, 12.6, .9)):
        q = _faro_at(t, r); fv_rock(mb, R, q.x, q.y, 1.5*s_, 1.25*s_, 1.15*s_, R.uniform(0, 180), z=-.35)
    snow_strip(mb, R, lambda t: _faro_at(18+310*t, 11.9, -.25), 26, (.6, 1.2), .55)
    # collisione: la stessa forma, senza scabrosita'
    V, F = [], []; K = [_faro_LEAD+i*(_faro_LAND-_faro_LEAD)/52 for i in range(53)]
    for t in K:
        z, ri = _faro_zr(t), _faro_ri(t); ro = ri+_faro_W; V += [tuple(_faro_at(t, r, h)) for r, h in ((max(11.6, ro+.3), -1.4), (ro, z), (ri, z), (RT, H), (ro-.12, z), (ro-.12, z+1.05), (RT-.36, H), (RT-.36, H+.85))]
    for i, t in enumerate(K[:-1]):
        a, b = 8*i, 8*i+8; F += [(a+j, b+j, b+j+1, a+j+1) for j in range(3)]
        if 2 < t < _faro_END: F += [(a+4, b+4, b+5, a+5)]
        if t < 262: F += [(a+6, b+6, b+7, a+7)]
    c0 = len(V); W_ = [lerp(_faro_LAND, 360+_faro_LEAD, i/6) for i in range(7)]
    for t in W_: V += [tuple(_faro_at(t, r, h)) for r, h in ((11.8, -1.4), (RT, H), (RT-.36, H), (RT-.36, H+.85))]
    for i in range(6): a, b = c0+4*i, c0+4*i+4; F += [(a, b, b+1, a+1), (a+2, b+2, b+3, a+3)]
    e = 8*52; F += [(e, c0, c0+1, e+1), (e+1, c0+1, e+2)]; k = c0+24; F += [(k, 0, 2, k+1)]                    # le due pareti radiali che chiudono la rampa
    c1 = len(V); ring = 30; V += [(0, 0, H)]+[tuple(_faro_at(360*i/ring, RT+.02, H)) for i in range(ring)]; F += [(c1, c1+1+i, c1+1+(i+1) % ring) for i in range(ring)]
    V, F = _faro_both(V, F); return mb, [('mesh', V, F)]


def floe_faro_tower(R):
    """Torre del segnale: cono di pietre a secco alto 6 m, scala a pioli del fuochista, conca di ferro larga 2,2 m col fuoco (fondo a 6,1 m), quattro zanne, due aste a lancia di 10 m con gli stendardi blu strappati."""
    mb = MB(); Hc = 5.45; rad = lambda z: lerp(2.05, 1.08, (z/Hc)**.85); rows = L3(17, 11, 5); hh = Hc/rows
    with tint(mb, '#2E323E'): lathe(mb, [(0, -.3, .5), (1.80, -.3, .5), (rad(2)-.24, 2, .6), (rad(Hc)-.22, Hc, .6), (0, Hc+.02, .7)], PLASTER, n=L3(20, 14, 8))
    for i in range(rows):
        z = hh*i; r = rad(z)-.16; n = max(6, round(6.2832*r/L3(.62, .86, 1.5)))
        for k in range(n):
            a = 360*(k+.5*(i % 2)+R.uniform(-.12, .12))/n; q = polar(r+R.uniform(-.04, .05), a, z-.03)
            _faro_lite(stone_, mb, R, tuple(q), (.46, 6.2832*r/n*R.uniform(.98, 1.10), hh*R.uniform(1.06, 1.26)), a, R.choice(_faro_DARK))
        if i in (4, 9, 13) and C.lod < 2:
            for a in (20, 95, 190, 250): q = polar(r+.10, a+R.uniform(-15, 15), z+hh*.80); _faro_lite(snow_heap, mb, R, q.x, q.y, .10, .28, .07, a, q.z)
    for k in range(L3(16, 12, 8)): a = 360*(k+.5)/L3(16, 12, 8); q = polar(1.06, a, Hc-.06); _faro_lite(stone_, mb, R, tuple(q), (.62, .46*L3(1, 1.3, 1.9), .26), a, '#7E8494')     # corona di lastre
    with tint(mb, '#2A2826'):
        lathe(mb, [(.40, Hc+.12, .7), (.58, Hc+.20, 1), (1.02, Hc+.62, 1.15), (1.12, Hc+.98, 1.3), (1.17, Hc+1.02, 1.3), (1.10, Hc+1.05, 1.1), (.98, Hc+.92, .6), (.55, Hc+.62, .5), (0, Hc+.56, .5)], PLASTER, n=L3(28, 18, 10))
    for z, r in ((Hc+.42, .86), (Hc+.92, 1.13)): fc_ring(mb, (0, 0, z), (1, 0, 0), (0, 1, 0), r, r, .035, '#4A403A')
    for k in range(L3(26, 14, 5)):                                                                   # ciocchi e braci nella conca
        a = R.uniform(0, 6.28); r = .80*R.random()**.6; q = Vector((math.cos(a)*r, math.sin(a)*r, Hc+.72))
        if k % 3 == 0:
            with tint(mb, '#3A2A22'): log(mb, R, q+Vector((-.3, 0, .05)), q*.5+Vector((.2, .1, Hc*.5+.62)), .075, .06, wob=.1, seg=2, ends=(1, 1))
        else: _faro_lite(stone_, mb, R, tuple(q), (.20, .16, .13), R.uniform(0, 180), R.choice(('#E0782A', '#C8501C', '#3A241C', '#F0A030')))
    with put(mb, 0, 0, Hc+.70): _faro_flame(mb, R, 2.35, L3(11, 8, 5))
    for a in (45, 135, 225, 315):                                                                    # zanne che abbracciano la conca, legate al cono
        P = [polar(q, a+R.uniform(-4, 4), z) for q, z in ((1.36, 3.6), (1.52, 4.7), (1.62, 5.8), (1.42, 6.9), (1.06, 7.7))]
        painted(mb, M_BONE, lambda: bone(mb, R, P, (.20, .18, .14, .09, .015), TUSK, seg=L3(5, 3, 2)))
        for z in (4.0, 5.0): q = P[0].lerp(P[2], (z-3.6)/2.2); fl_lash(mb, q, (0, 0, 1), .20, 7, .026, FC_HEMP)
        fl_tassel(mb, R, polar(1.72, a, 5.0), .9, BCN_BLUE)
    for z in (4.05, 4.95): r = rad(z)+.10; cord(mb, [polar(r, 360*i/L3(40, 26, 14), z+.03*math.sin(i*1.7)) for i in range(L3(41, 27, 15))], .040, FC_HEMP)
    for sg, h, y in ((-1, 10.6, .55), (1, 9.7, .75)):                                                # aste a lancia
        x = sg*1.62; woody(mb, R, [(x*1.18, y*1.2, -.3), (x*1.02, y, h*.45), (x, y, h)], .125, .075, BCN_WOOD[0 if sg < 0 else 2], n=L3(12, 8, 6), tip=False)
        for vs in ([Vector((x-.13, y, h-.05)), Vector((x+.13, y, h-.05)), Vector((x, y, h+.80))],): cs_quad(mb, vs, [hx('#B8C0CC')]*3); cs_quad(mb, vs[::-1], [hx('#98A2B0')]*3)
        fl_lash(mb, (x, y, h-.08), (0, 0, 1), .12, 8, .024, FC_HEMP)
        for z in (3.2, 4.9): fl_lash(mb, (x*lerp(1.18, 1, z/h), y, z), (0, 0, 1), .16, 7, .028, FC_HEMP); a, b = Vector((x*1.05, y, z)), Vector((sg*rad(z)*.9, y*.8, z)); woody(mb, R, [a, b], .05, .05, BCN_WOOD[1], n=L3(7, 5, 4), tip=False)
        _faro_banner(mb, R, x-.02*sg, y, h-.45, 3.5 if sg < 0 else 2.7, 2.1 if sg < 0 else 1.7, sg, 1.3 if sg < 0 else 4.1)
        for q in range(2): fl_tassel(mb, R, (x-sg*.14, y-.05, h-.5-1.1*q), .85, BCN_BLUE)
    for sg in (-1, 1): woody(mb, R, [(sg*.30, -2.72, -.1), (sg*.29, -2.02, 2.7), (sg*.27, -1.34, 5.6)], .062, .052, BCN_WOOD[0], n=L3(9, 7, 5), tip=False)          # scala a pioli
    for k in range(L3(15, 15, 8)): z = .35+.35*k*L3(1, 1, 1.9); y = lerp(-2.70, -1.36, z/5.6); woody(mb, R, [(-.36, y, z), (.36, y, z)], .034, .032, BCN_WOOD[2], n=L3(7, 5, 4), tip=False)
    # al piede: cassa, cesta, pelli arrotolate
    fc_crate(mb, R, -1.75, -1.75, 0, .78, .60, .52, 28); fc_barrel(mb, R, 1.72, -1.78, 0, .32, .74); roll(mb, R, (-1.05, -2.35, .15), .95, .15, FC_HIDE[0], rz=20); roll(mb, R, (-1.10, -2.10, .38), .80, .13, FC_HIDE[2], rz=26)
    snow_strip(mb, R, lambda t: polar(2.18, 360*t, -.04), 13, (.28, .55), .24)
    n = 12; V = [tuple(polar(r, 360*i/n, z)) for i in range(n) for r, z in ((2.1, -.2), (1.25, Hc+1.0))]; F = [(2*i, 2*((i+1) % n), 2*((i+1) % n)+1, 2*i+1) for i in range(n)]+[tuple(2*i+1 for i in range(n))]
    return mb, [('mesh', V, F), ((-.36, -2.75, 0), (.36, -2.0, 1.9), 'rot', 0), ((-2.15, -2.1, 0), (-1.35, -1.4, .55), 'rot', 0), ((1.4, -2.1, 0), (2.05, -1.45, .74), 'rot', 0)]


def floe_faro_waymark(R):
    """Segnavia della sorgente, 3,7 m: pila di pietre piatte, tronco avvolto in un mantello di pelo, corno in cima, braccio con la lanterna, grande freccia legata alle pietre. La freccia e il braccio indicano +X."""
    mb = MB(); z = -.12
    for i, r in enumerate((1.02, .92, .84, .80, .72, .66, .58, .52, .46)):                           # pietre larghe e basse, sfalsate
        n = max(4, round(r*L3(7.5, 7, 5))); h = R.uniform(.15, .20)
        for k in range(n):
            a = 360*(k+.5*(i % 2)+R.uniform(-.16, .16))/n; q = polar(r*.66, a, z); stone_(mb, R, tuple(q), (r*.72*R.uniform(.9, 1.12), 6.2832*r*.66/n*1.12, h*1.25), a, R.choice(('#B4A896', '#A0968A', '#C4B8A2', '#8E8880')))
            if (i+k) % 5 == 0 and C.lod < 2: snow_heap(mb, R, *polar(r*.93, a).xy, .09, .20, .05, a, z+h*1.02)
        stone_(mb, R, (0, 0, z), (r*.9, r*.9, h*1.1), 0, '#7A746C'); z += h*.90
    zt = z; T_ = [Vector(p) for p in ((0, 0, zt-.35), (.03, 0, zt+.55), (-.02, 0, zt+1.15), (-.05, 0, zt+1.42))]
    woody(mb, R, T_, .30, .23, '#9A8468', n=L3(16, 11, 7), groove=.22, tip=False)                    # tronco
    for a in range(L3(9, 6, 4)): d = polar(1, a*360/L3(9, 6, 4)); q = T_[0]+Vector((0, 0, .30)); woody(mb, R, [q+d*.22, q+d*.40+Vector((0, 0, -.10)), q+d*.52+Vector((0, 0, -.24))], .075, .03, '#8A7458', n=L3(7, 5, 4), tip=False)
    for ring, (zz, r, drop, col) in enumerate(((zt+.78, .27, .95, '#C9BEA8'), (zt+1.06, .26, .86, '#D8D0C0'), (zt+1.30, .24, .66, '#E4DCCB'))):                    # mantello a tre balze
        m = L3(9, 7, 5)
        for k in range(m):
            a = 360*(k+.5*(ring % 2))/m
            if ring == 0 and k == m//2: continue
            d = polar(1, a); s_ = polar(1, a+90); c = d*r+Vector((0, 0, zz)); w = 6.2832*r/m*.72; fv_hide(mb, R, c-s_*w, c+s_*w, drop*R.uniform(.82, 1.1), col, d)
        fur_ring(mb, R, (0, 0, zz+.01), r+.03, L3(70, 34, 0), .17, col)
    painted(mb, M_BONE, lambda: bone(mb, R, [(-.05, 0, zt+1.30), (-.10, 0, zt+1.75), (-.02, 0, zt+2.20), (.16, 0, zt+2.62)], (.20, .165, .10, .010), TUSK, seg=L3(6, 4, 2)))      # corno
    for q, r in ((zt+1.34, .235), (zt+1.44, .215)): fl_lash(mb, (-.06, 0, q), (0, 0, 1), r, 7, .032, FC_HEMP)
    arm = [Vector(p) for p in ((.05, -.10, zt+1.02), (.45, -.20, zt+1.22), (.98, -.26, zt+1.42))]; woody(mb, R, arm, .085, .05, '#9A8468', n=L3(10, 8, 5), tip=False); fl_lash(mb, arm[1].lerp(arm[0], .5), arm[1]-arm[0], .10, 6, .024, FC_HEMP)
    d = (arm[2]-arm[1]).normalized(); up = Vector((-d.z, 0, d.x)).normalized(); tip = arm[2]
    for vs in ([tip-up*.13, tip+d*.36, tip+up*.13],): cs_quad(mb, vs, [hx('#8A92A0')]*3); cs_quad(mb, vs[::-1], [hx('#6A7282')]*3)
    lp = arm[2]-d*.16; cord(mb, [lp, lp-Vector((0, 0, .26))], .014, '#34302C'); fc_lamp(mb, R, lp-Vector((0, 0, .26+.60)), 1.95)
    a, b = Vector((-.92, -.66, .42)), Vector((1.02, -.74, 1.02)); d = (b-a).normalized(); up = Vector((-d.z, 0, d.x)).normalized()            # freccia legata alle pietre
    woody(mb, R, [a, a.lerp(b, .5), b], .042, .038, '#A8845A', n=L3(9, 7, 5), tip=False); o = Vector((0, -.012, 0))
    for vs in ([b-up*.15-d*.05, b+d*.42, b+up*.15-d*.05, b+d*.04],): cs_quad(mb, [v+o for v in vs], [hx('#9AA2B0')]*4); cs_quad(mb, [v-o for v in vs[::-1]], [hx('#6E7686')]*4)
    for t, w in ((0, .17), (.13, .15), (.26, .12)):
        for sg in (-1, 1): p = a+d*(t+.02); q = [p, p+d*.12, p+d*.02+up*sg*w, p-d*.12+up*sg*w]; cs_quad(mb, q, [hx('#D8CFBC')]*4); cs_quad(mb, q[::-1], [hx('#B8AE9A')]*4)
    fl_lash(mb, a.lerp(b, .52), d, .065, 7, .020, FC_HEMP); fl_lash(mb, b-d*.05, d, .055, 5, .016, FC_HEMP); fur_charm(mb, R, tuple(a.lerp(b, .52)+Vector((0, -.05, -.04))), .75)
    woody(mb, R, [(-1.75, -.35, -.35), (-1.73, -.35, .45), (-1.76, -.33, .98)], .125, .115, '#9A8468', n=L3(12, 9, 6), tip=False); snow_heap(mb, R, -1.76, -.33, .16, .15, .10, 0, .97)        # paletto a lato
    f_rocks(mb, R, [(-1.0, .55), (.98, .52), (1.12, -.30), (-.35, 1.10)], (.16, .30), .7); snow_strip(mb, R, lambda t: polar(1.10, 360*t, -.05), 11, (.20, .38), .17); dead_grass(mb, R, 1.05, -.62, 10); dead_grass(mb, R, -1.35, .15, 8)
    return mb, [((-.85, -.85, -.1), (.85, .85, 1.5), 'rot', 0), ((-.32, -.32, 1.5), (.32, .32, 2.7), 'rot', 0), ((-1.88, -.46, 0), (-1.63, -.2, 1.0), 'rot', 0)]


def floe_faro_sled_den(R):
    """Buca nella neve con la slitta-letto, 7,4 x 5,6 m: muro di neve a ferro di cavallo alto fino a 1,9 m, ritti e traverse, slitta coperta di pelli, casse, barile, lance, lanterna, tronco con la pelliccia davanti. Aperta verso -Y."""
    mb = MB(); A0, A1 = 206., -34.                                                                   # gradi: da sinistra davanti, dietro, a destra davanti
    hgt = lambda u: lerp(1.95, 1.05, u)*min(1, .30+3.2*u)*min(1, .34+3.0*(1-u))
    def wall(u, v):                                                                                 # v: 0 piede interno, .45 orlo, 1 piede esterno
        a = lerp(A0, A1, u); h = hgt(u)*(1+.10*n3((u*9, 1, 2), 1.)); d = polar(1, a); wob = .14*n3((u*13, v*2.2, 5), 1.); e = Vector((2.95, 2.15, 0)); c = Vector((d.x*e.x, d.y*e.y+.15, 0)); o_ = Vector((d.x*1.1, d.y, 0)).normalized()
        if v < .42: k = v/.42; r = -.02+.30*k*k-.16*math.sin(k*3.1)+wob*.7; z = lerp(-.08, h*.94, k**.9)       # parete scavata, un poco cava
        elif v < .58: k = (v-.42)/.16; r = lerp(.28, .80, k)+wob; z = h*(.94+.09*math.sin(math.pi*k))
        else: k = (v-.58)/.42; r = lerp(.80, 2.05+.5*n3((u*5, 3, 1), 1.), k)+wob*(1-k); z = lerp(h*.94, -.10, k**.72)+.10*n3((u*11, v*6, 8), 1.)*(1-k)
        return c+o_*r+Vector((0, 0, z))
    def shade(u, v): k = (.74+.20*v/.42 if v < .42 else 1.02 if v < .58 else 1.0-.16*(v-.58)/.42)+.10*n3((u*17, v*9, 2), 1.); return k
    with tint(mb, FSNOW): sheet(mb, wall, L3(64, 34, 14), L3(20, 12, 6), PLASTER, shade, smooth=True)
    for sg, u in ((1, 0.), (-1, 1.)):                                                                # i due capi del muro, chiusi da un cumulo
        q = wall(u, .5); snow_heap(mb, R, q.x, q.y-.10, 1.30, 1.15, hgt(u)*1.30, 0, -.12)
    with tint(mb, '#C4D2E2'): sheet(mb, lambda u, v: (lambda d: Vector((d.x*3.0*v, d.y*2.25*v+.15, .012+.03*n3((d.x*3*v, d.y*3*v, 1), 1.)*v)))(polar(1, 360*u)), L3(30, 18, 10), L3(4, 3, 2), PLASTER, lambda u, v: .86+.12*n3((u*21, v*5, 1), 1.), flip=True, smooth=True)        # neve battuta
    ps = []
    for u, x in ((.13, 0), (.34, 0), (.55, 0), (.75, 0), (.90, 0)):                                   # ritti contro la parete
        q = wall(u, .30); q = Vector((q.x*.95, q.y*.94, 0)); h = hgt(u)+.62-.30*u; woody(mb, R, [q-Vector((0, 0, .3)), q+Vector((R.uniform(-.05, .05), R.uniform(-.04, .04), h*.5)), q+Vector((0, 0, h))], .135, .10, R.choice(('#8A7A68', '#A8987C', '#9A8468')), n=L3(12, 9, 6), groove=.24, frost=.25, tip=False); snow_heap(mb, R, q.x, q.y, .15, .14, .09, 0, h-.02); ps.append((q, h))
    for (a, ha), (b, hb) in zip(ps[:-1], ps[1:]):                                                     # traverse legate, doppie dietro il letto
        for dz in (.34, .82)[:2 if a.y > .6 else 1]:
            p, q = a+Vector((0, 0, ha-dz)), b+Vector((0, 0, hb-dz)); e = (q-p).normalized()*.28; woody(mb, R, [p-e, (p+q)/2+Vector((0, .02, -.03)), q+e], .078, .068, '#8A7A68', n=L3(10, 7, 5), frost=.35, tip=False)
            for r in (p, q): fl_lash(mb, r, (0, 0, 1), .15, 6, .026, FC_HEMP)
    p, q = ps[0][0]+Vector((0, 0, ps[0][1]-.40)), ps[1][0]+Vector((0, 0, ps[1][1]-.40)); c = Vector((-p.x-q.x, -p.y-q.y, 0)).normalized()*.13
    fv_hide(mb, R, p.lerp(q, .16)+c, p.lerp(q, .52)+c, 1.05, '#8E6A4A', c); fv_hide(mb, R, p.lerp(q, .58)+c, p.lerp(q, .80)+c, .80, '#4A6488', c)
    p, q = ps[2][0]+Vector((0, 0, ps[2][1]-.36)), ps[3][0]+Vector((0, 0, ps[3][1]-.36)); c = Vector((-p.x-q.x, -p.y-q.y, 0)).normalized()*.12
    with put(mb, 0, 0, 0): fv_hide(mb, R, p.lerp(q, .30)+c, p.lerp(q, .62)+c, .70, '#C9BCA4', c)
    a = p.lerp(q, .82)+c; cord(mb, [a, a-Vector((0, 0, .22))], .014, FC_LEATH); woody(mb, R, [a-Vector((0, 0, .20)), a-Vector((0, 0, .72))], .028, .026, FC_WOOD[0], n=L3(8, 6, 4), tip=False)
    with tint(mb, '#4C4E54'): plank(mb, R, tuple(a-Vector((0, 0, .74))), (.30, .12, .14), long=0)
    merge(mb, floe_sled_berth(R)[0], .35, .78, 0, -7, 1.06); merge(mb, floe_barrel_nook(R)[0], -1.72, .52, 0, 38, .92); merge(mb, _faro_lite(floe_spear_bundle, R)[0], 2.28, .18, 0, 40, .85)
    merge(mb, _faro_lite(floe_log_seat, R)[0], 1.05, -1.75, 0, 8, .92); merge(mb, _faro_lite(floe_rope_post, R)[0], -1.45, -1.62, 0, 20, 1.0)
    for x, y in ((-2.3, 1.95), (-.8, 2.75), (1.4, 2.65), (3.35, 1.35), (-3.6, .3)): dead_grass(mb, R, x, y, 12, 1.2)
    for g in range(L3(60, 24, 0)): u = R.uniform(.12, .9); q = wall(u, .5); blade(mb, R, (q.x+R.gauss(0, .08), q.y+R.gauss(0, .08), q.z-.03), R.uniform(.18, .42), .026, R.uniform(.4, 1.2), R.uniform(0, 6.28), 1, 1.)
    f_rocks(mb, R, [(-2.65, -1.75), (3.15, -1.55), (3.55, -1.1)], (.22, .42), .8)
    V, F, n = [], [], 14
    for i in range(n+1): V += [tuple(wall(i/n, v)) for v in (.08, .42, .58, 1.)]
    F = [(4*i+j, 4*i+j+1, 4*i+5+j, 4*i+4+j) for i in range(n) for j in range(3)]; V, F = _faro_both(V, F)
    boxes = [('mesh', V, F), ((-1.0, .2, 0), (1.75, 1.35, .62)), ((-2.6, -.2, 0), (-1.0, 1.0, .85)), ((0., -1.95, 0), (2.05, -1.5, .45)), ((-1.6, -1.77, 0), (-1.3, -1.47, 1.5))]
    return mb, boxes


LATE.update({n_: no_skirt(f_) for n_, f_ in (("floe_faro_crag", floe_faro_crag), ("floe_faro_tower", floe_faro_tower), ("floe_faro_waymark", floe_faro_waymark), ("floe_faro_sled_den", floe_faro_sled_den))})
