# ---- carbonai e raccolta della resina di Cedar Deep (tavole estensione 3 e 5)
# Carbonaie, fossa di carbone, capanno dei carbonai, banco per affilare, cedro da resina e secchi. Prefisso cc_ per le funzioni di supporto.
CC_EARTH, CC_EARTH_LO, CC_EARTH_DK, CC_OCHRE = '#76492E', '#C08A36', '#503224', '#B9833C'
CC_COAL = ('#262022', '#312A2C', '#1C181A', '#3A3234')
CC_STONE = ('#8E7A68', '#9C8874', '#7E6C5E', '#A8947C')
CC_WOOD, CC_DARK, CC_RED, CC_PALE, CC_AMBER, CC_ROPE = '#94552E', '#62341F', '#8A3A22', '#E2AE6A', '#E89A1E', '#B89055'
CC_SHINGLE = ('#A8461F', '#96391C', '#B85526', '#85331B', '#9E4A28', '#C0602C')
CC_IRON, CC_STEEL, CC_BLUE, CC_GOLD = '#4A4644', '#8C939C', '#2C6A80', '#E0B050'
# ---------- primitive
# Le superfici condivise servono da qui in poi (cedar_charcoal.py e' il primo dei moduli dei nuclei).
exec(compile(open(f"{HERE}/cedar_surfaces.py").read(), "cedar_surfaces.py", "exec"), globals())


def cc_glow(mb, pts, u, col=(1., .45, .16)):
    """Faccia accesa (cella LITC): u per vertice, 0 = brace, 1 = fiamma."""
    o = getattr(mb, 't', None); mb.t = None; mb.add(pts, [tuple(range(len(pts)))], [uv(LITC, k, .25+.5*(i % 2)) for i, k in enumerate(u)], [col]*len(pts), smooth=False); mb.t = o
def cc_ember(mb, R, p, s):
    """Tizzone acceso: piccolo ottaedro nella cella accesa."""
    p = Vector(p); V = [p+Vector(v)*s*R.uniform(.7, 1.2) for v in ((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, .6), (0, 0, -.4))]; k = R.uniform(.0, .28)
    for f in ((0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)): cc_glow(mb, [V[i] for i in f], [k, k+.18, k+.08], (.75, .13, .02))
def cc_coal(mb, R, p, s, col=None):
    """Pezzo di carbone a spigoli vivi."""
    p = Vector(p); M = Matrix.Rotation(R.uniform(0, 6.28), 4, 'Z') @ Matrix.Rotation(R.uniform(-.7, .7), 4, 'X')
    V = [p+M @ Vector((x*s*R.uniform(.6, 1.15), y*s*R.uniform(.45, .85), z*s*R.uniform(.4, .75))) for x, y, z in ((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (.2, .1, 1), (-.1, -.2, -1))]
    with tint(mb, col or R.choice(CC_COAL)): mb.add(V, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)], [uv(PLASTER, .45+.04*i, .5) for i in range(6)], [1.1, 1., .8, .9, 1.5, .6], smooth=False)
def cc_stone(mb, R, c, size, rz=0., ry=0., col=None):
    with put(mb, c[0], c[1], c[2], rz, 0, ry): cp_puff(mb, R, (0, 0, 0), size, col or R.choice(CC_STONE), p=3.4, n=L3(8, 7, 5), m=L3(4, 4, 3), rough=.09)
def cc_flake(mb, R, x, y, z, l, col):
    """Scheggia piatta a terra: un rombo storto."""
    a = R.uniform(0, 6.28); d = Vector((math.cos(a), math.sin(a), 0))*l/2; e = Vector((-d.y, d.x, 0))*R.uniform(.4, .65); p = Vector((x, y, z+.012))
    with tint(mb, col): mb.add([p-d, p-e, p+d+Vector((0, 0, R.uniform(-.005, .03))), p+e], [(0, 1, 2, 3)], [uv(PLASTER, *q) for q in ((.4, .4), (.6, .4), (.6, .6), (.4, .6))], [R.uniform(.85, 1.1)]*4, smooth=False)
def cc_strip(mb, pts, ns, w, col, lift=.01, q=1.):
    """Nastro piatto che segue una superficie: punti, normali e larghezza (lista o numero)."""
    V = []
    for i, (p, n) in enumerate(zip(pts, ns)):
        d = (pts[min(i+1, len(pts)-1)]-pts[max(i-1, 0)]).normalized(); s_ = n.cross(d).normalized(); k = w[i] if isinstance(w, list) else w
        V += [p+n*lift-s_*k/2, p+n*lift+s_*k/2]
    F = [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(len(pts)-1)]
    if (V[1]-V[0]).cross(V[2]-V[0]).dot(ns[0]) < 0: F = [f[::-1] for f in F]
    with tint(mb, col): mb.add(V, F, [uv(PLASTER, .45+.1*(i % 2), .3+.4*(i//2 % 2)) for i in range(len(V))], [q]*len(V), smooth=False)
# ---------- carbonaie
def cc_dome_r(RR, H, a, z, sd):
    t = min(1., max(0., z/H)); return RR*max(0, 1-t**2.5)**.54*(1+.045*n3((math.cos(a)*2.2, math.sin(a)*2.2, z*2.2+sd), 1.3))+.10*max(0, 1-z/.28)
def cc_dome_pt(RR, H, a, z, sd):
    r = cc_dome_r(RR, H, a, z, sd); return Vector((math.cos(a)*r, math.sin(a)*r, z))
def cc_dome_n(RR, H, a, z, sd):
    p = cc_dome_pt(RR, H, a, z, sd); du = cc_dome_pt(RR, H, a+.02, z, sd)-p; dv = cc_dome_pt(RR, H, a, z+.02, sd)-p; return du.cross(dv).normalized()
def cc_dome(mb, R, RR, H, sd, cut=None, top=.985):
    """Cupola di terra: ocra e muschio al piede, terra bruciata in alto, chiazze."""
    n, m = L3(46, 30, 16), L3(16, 10, 6); vs, us, cs = [], [], []; lo, mid, hi = hx(CC_EARTH_LO), hx(CC_EARTH), hx(CC_EARTH_DK)
    for j in range(m+1):
        z = H*top*(1-(1-j/m)**1.35)-(.06 if not j else 0)
        for i in range(n+1):
            a = 2*math.pi*(i % n)/n; vs.append(cc_dome_pt(RR, H, a, z, sd)); t = z/H+.16*n3((math.cos(a)*3, math.sin(a)*3, z*3+sd), 1.2)
            c = [lerp(x, y, min(1, max(0, (t-.26)/.28))) for x, y in zip(lo, mid)]; c = [lerp(x, y, min(1, max(0, (t-.60)/.3))) for x, y in zip(c, hi)]
            q = 1+.45*n3((math.cos(a)*7, math.sin(a)*7, z*7+sd), 1.); cs.append(tuple(max(.04, v*q) for v in c)); us.append(uv(PLASTER, tri_wave(i/n*8), tri_wave(z*.9)))
    F = []
    for j in range(m):
        for i in range(n):
            f = (j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i)
            if cut and cut(sum((vs[k] for k in f), Vector())/4): continue
            F.append(f)
    o = getattr(mb, 't', None); mb.t = None; mb.add(vs, F, us, cs, smooth=C.lod < 2); mb.t = o
def cc_clods(mb, R, RR, H, sd, k, avoid=None, cols=('#5A3A28', '#6E4630', '#4A3022', '#7A5030'), zr=(.12, .9)):
    """Piote e zolle schiacciate che coprono la cupola."""
    for _ in range(L3(k, k//3, 0)):
        a = R.uniform(0, 6.28); z = H*R.uniform(*zr); p = cc_dome_pt(RR, H, a, z, sd)
        if avoid and avoid(p): continue
        nr = cc_dome_n(RR, H, a, z, sd); s_ = R.uniform(.11, .22); col = R.choice(cols)
        if z < .65 and R.random() < .65: col = R.choice(('#5F6E2E', '#6E7C34', CC_OCHRE))
        with put(mb, *(p-nr*s_*.10), math.degrees(math.atan2(nr.y, nr.x)), 0, math.degrees(math.acos(max(-1, min(1, nr.z))))):
            if col in cols:                                                                        # le zolle di terra prendono l'argilla affumicata, l'erba resta tinta
                with surf(mb, 'kiln_clay', 'affumicato', .6): cushion(mb, R, Vector((0, 0, 0)), s_*.85, col)
            else: cushion(mb, R, Vector((0, 0, 0)), s_*.85, col)
def cc_cracks(mb, R, RR, H, sd, k, avoid=None, col='#2E1C14'):
    for _ in range(L3(k, k//2, 0)):
        a = R.uniform(0, 6.28); z = H*R.uniform(.25, .8); P_, N_ = [], []
        for i in range(5):
            P_.append(cc_dome_pt(RR, H, a, z, sd)); N_.append(cc_dome_n(RR, H, a, z, sd)); a += R.uniform(-.09, .09); z -= R.uniform(.04, .16)
        if not (avoid and any(avoid(p) for p in P_)): cc_strip(mb, P_, N_, [.004, .03, .022, .016, .003], col, .018)
def cc_clay_dome(mb, R, RR, H, sd, w, hs, cut, top=.985):
    """Cupola in due superfici: argilla cruda al piede, affumicata attorno alla bocca e verso lo sfiato."""
    def smoked(p):
        a = math.atan2(p.y, p.x); wav = .16*n3((math.cos(a)*3, math.sin(a)*3, p.z*2+sd), 1.3)
        return p.z > H*(.52+wav) or (p.y < 0 and math.hypot(p.x, p.z-hs-.15) < w+.62+wav)
    with surf(mb, 'kiln_clay', None, .8, cyl=(0, 0)): cc_dome(mb, R, RR, H, sd, lambda p: cut(p) or smoked(p), top)
    with surf(mb, 'kiln_clay', 'affumicato', .8, cyl=(0, 0)): cc_dome(mb, R, RR, H, sd, lambda p: cut(p) or not smoked(p), top)
def cc_vent(mb, R, RR, H, sd):
    """Sfiato in cima: collare di terra e sassi attorno a un buco nero."""
    r = cc_dome_r(RR, H, 0, H*.975, sd)*.8; r = min(.30, max(.2, r)); z = H*.985
    for i in range(L3(11, 8, 6)):
        a = 6.283*i/L3(11, 8, 6)
        with surf(mb, 'kiln_clay', 'affumicato', .5): cc_stone(mb, R, (math.cos(a)*r, math.sin(a)*r, z-.01), (.20, .15, .14), math.degrees(a)+90, col=R.choice(('#6A4A38', '#5A3E30', '#7C5A42')))
    with tint(mb, '#181214'): lathe(mb, [(r*.95, z+.02, .8), (r*.6, z-.10, .35), (.0, z-.16, .15)], PLASTER, n=L3(14, 9, 6))
    for i in range(L3(7, 3, 0)): cc_coal(mb, R, (R.uniform(-.1, .1), R.uniform(-.1, .1), z-.06), .07)
def cc_arch_pts(w, hs, n):
    """Profilo dell'arco: piedritti e semicerchio, da sinistra a destra."""
    return [(-w, -.05), (-w, hs*.5)]+[(-w*math.cos(math.pi*i/n), hs+w*math.sin(math.pi*i/n)) for i in range(n+1)]+[(w, hs*.5), (w, -.05)]
def cc_mouth(mb, R, yf, w, hs, depth, glow=True, ring=.24):
    """Bocca ad arco: collare di terra, conci di pietra, volta annerita e fondo acceso."""
    n = L3(10, 7, 5); I = cc_arch_pts(w, hs, n); O = cc_arch_pts(w+ring+.10, hs, n); K = len(I)
    def band(A, yA, B, yB, cA, cB, col, flip):
        V = [Vector((x, yA, z)) for x, z in A]+[Vector((x, yB, z)) for x, z in B]; F = [(i, i+1, K+i+1, K+i) for i in range(K-1)]
        with tint(mb, col): mb.add(V, [f[::-1] for f in F] if flip else F, [uv(PLASTER, tri_wave(i*.3), .2+.6*(i//K)) for i in range(2*K)], [cA]*K+[cB]*K, smooth=False)
    with surf(mb, 'kiln_clay', None, .6): band(O, yf+.05, O, yf+depth, 1., .8, CC_EARTH, False)                                          # collare esterno verso la cupola
    band(I, yf+.02, O, yf+.05, .55, .8, CC_EARTH_DK, False)                                        # fronte dietro i conci
    mid = [(x*.96, z*.96) for x, z in I]
    band(I, yf+.02, mid, yf+depth*.5, .55, .5, '#4A2A1C', True)
    band(mid, yf+depth*.5, mid, yf+depth, .55, 1.15, '#8A3214' if glow else '#241818', True)     # volta: in fondo riflette la brace
    ya = yf+depth
    if glow:
        for i in range(K-1):
            cc_glow(mb, [Vector((mid[i][0], ya, mid[i][1])), Vector((0, ya, .10)), Vector((mid[i+1][0], ya, mid[i+1][1]))], [.10+.2*R.random(), .95, .10+.2*R.random()])
    else:
        with tint(mb, '#17110F'): mb.add([Vector((x, ya, z)) for x, z in mid], [tuple(range(K))], [uv(PLASTER, .5, .5)]*K, [1.]*K, smooth=False)
    with surf(mb, 'charcoal', 'brace' if glow else None, .8), tint(mb, '#E0D0C8'): mb.add([Vector((-w, yf-.05, .025)), Vector((w, yf-.05, .025)), Vector((w, ya, .025)), Vector((-w, ya, .025))], [(0, 1, 2, 3)], [uv(PLASTER, .5, .5)]*4, [1.]*4, smooth=False)
    k = L3(11, 9, 6); rr = w+ring/2
    for i in range(k):                                                                             # conci dell'arco
        a = math.pi*(i+.5)/k; cc_stone(mb, R, (-math.cos(a)*rr, yf, hs+math.sin(a)*rr), (math.pi*rr/k*1.12, .26, ring*R.uniform(.95, 1.15)), 0, math.degrees(a)-90)
    for sg in (-1, 1):
        for j in range(2): cc_stone(mb, R, (sg*(rr+.01), yf, hs*(j+.5)/2), (ring*R.uniform(1., 1.2), .28, hs/2*1.04))
def cc_black_logs(mb, R, x, y, rows, r, L):
    """Catasta di ciocchi carbonizzati, teste in avanti."""
    for q, n in enumerate(rows):
        for i in range(n):
            cx = x+(i-(n-1)/2)*2*r*1.02+R.uniform(-.02, .02); z = r+q*r*1.7; y0 = y+R.uniform(-.08, .08)
            with tint(mb, R.choice(CC_COAL)): log(mb, R, (cx, y0, z), (cx+R.uniform(-.04, .04), y0+L, z), r*R.uniform(.82, 1.05), wob=.2, seg=1)
def cc_kiln_ground(mb, R, RR, k=1.):
    mound(mb, R, 0, 0, RR*1.13, RR*1.11, .09, '#7A4A2A')
    for i in range(L3(20, 14, 7)):
        a = 6.283*i/L3(20, 14, 7)+R.uniform(-.1, .1)
        if 4.2 < a < 5.2: continue
        p = (math.cos(a)*RR*1.05, math.sin(a)*RR*1.05)
        if i % 3 == 0: cc_stone(mb, R, (p[0], p[1], .07), (R.uniform(.2, .34), R.uniform(.18, .28), .18), R.uniform(0, 180))
        else: cushion(mb, R, Vector((p[0], p[1], .02)), R.uniform(.12, .2), R.choice(('#5F6E2E', '#6E7C34', '#56682C')))
        if i % 3: cushion(mb, R, Vector((p[0]*.95, p[1]*.95, .16)), R.uniform(.11, .19), R.choice(('#6E7C34', '#7E8A3A')))
        for _ in range(L3(4, 3, 1)): blade(mb, R, (p[0]*1.04+R.gauss(0, .07), p[1]*1.04+R.gauss(0, .07), -.02), R.uniform(.12, .28)*k, L3(.022, .045, .1), R.uniform(.3, .9), R.uniform(0, 6.28), R.choice((0, 1, 3)), .7)
def forest_charcoal_kiln(R):
    """Carbonaia accesa: cupola di terra e piote, bocca ad arco di pietra con la brace, ciocchi neri, sfiato."""
    mb = MB(); RR, H, sd = 1.70, 2.34, 3.7; w, hs, yf = .56, .62, -1.78
    inside = lambda p: p.y < 0 and abs(p.x) < w+.22 and p.z < hs+math.sqrt(max(0, (w+.22)**2-p.x**2))
    near = lambda p: p.y < 0 and abs(p.x) < w+.42 and p.z < hs+w+.46
    cc_clay_dome(mb, R, RR, H, sd, w, hs, inside); cc_clods(mb, R, RR, H, sd, 62, near); cc_cracks(mb, R, RR, H, sd, 22, near); cc_vent(mb, R, RR, H, sd)
    cc_mouth(mb, R, yf, w, hs, .78)
    with surf(mb, 'charcoal', None, .7): cc_black_logs(mb, R, 0, yf-.06, (5, 4, 3), .10, .62)
    with surf(mb, 'charcoal', 'brace', .6):
        for _ in range(L3(18, 8, 4)): cc_coal(mb, R, (R.uniform(-w+.1, w-.1), yf+R.uniform(.02, .5), .09), R.uniform(.08, .12), '#C8B8B0')
    for _ in range(L3(34, 14, 6)): cc_ember(mb, R, (R.uniform(-w+.08, w-.08), yf+R.uniform(.05, .7), R.uniform(.04, .09)+(.45 if R.random() < .2 else 0)), .045)
    with surf(mb, 'charcoal', None, .6):
        for _ in range(L3(26, 10, 4)): cc_coal(mb, R, (R.gauss(.0, .35), yf-R.uniform(.05, .45), .08), R.uniform(.05, .11))
    for i, (x, y, z) in enumerate(((1.30, -1.62, .12), (1.55, -1.48, .12), (1.80, -1.34, .12), (1.45, -1.56, .33), (1.70, -1.40, .33))):
        with tint(mb, R.choice((CC_DARK, '#4A2A1A', CC_WOOD))): log(mb, R, (x-.30, y-.34, z), (x+.20, y+.30, z), .105, wob=.16, seg=2)
    with surf(mb, 'charcoal', None, .6):
        for _ in range(L3(34, 12, 4)): cc_coal(mb, R, (1.05+R.gauss(0, .2), -1.85+R.gauss(0, .14), .06+R.uniform(0, .10)), R.uniform(.07, .12))
    cc_kiln_ground(mb, R, RR)
    for _ in range(L3(18, 8, 0)): cc_flake(mb, R, -.9+R.gauss(0, .25), -2.0+R.gauss(0, .15), 0, R.uniform(.08, .15), '#E2AE6A')
    for x, y in ((-1.75, -.85), (1.95, .35), (-1.3, 1.5)): fern(mb, R, x, y, 0, .5)
    return mb, [((-1.25, -1.25, 0), (1.25, 1.25, 1.95)), ((-1.75, -.7, 0), (-1.25, .7, 1.2)), ((1.25, -.7, 0), (1.75, .7, 1.2)), ((-.7, 1.25, 0), (.7, 1.75, 1.2)), ((-.84, -1.92, 0), (.84, -1.25, 1.35)), ((1.0, -1.95, 0), (2.0, -1.2, .45))]
def forest_charcoal_kiln_b(R):
    """Carbonaia piccola, mezza spenta: bocca murata a meta', rattoppi d'argilla, scaletta di tronchi sul fianco."""
    mb = MB(); RR, H, sd = 1.34, 1.66, 11.3; w, hs, yf = .42, .42, -1.40
    inside = lambda p: p.y < 0 and abs(p.x) < w+.20 and p.z < hs+math.sqrt(max(0, (w+.20)**2-p.x**2))
    near = lambda p: p.y < 0 and abs(p.x) < w+.40 and p.z < hs+w+.40
    cc_clay_dome(mb, R, RR, H, sd, w, hs, inside, .975); cc_clods(mb, R, RR, H, sd, 48, near, ('#584034', '#66483A', '#4A362C', '#705240')); cc_cracks(mb, R, RR, H, sd, 14, near); cc_vent(mb, R, RR, H, sd)
    cc_mouth(mb, R, yf, w, hs, .60, glow=False, ring=.19)
    for q, (n, z) in enumerate(((3, .11), (3, .31), (2, .49))):                                   # muratura provvisoria a chiudere
        for i in range(n): cc_stone(mb, R, ((i-(n-1)/2)*.27+R.uniform(-.02, .02)-(.08 if q == 2 else 0), yf+.04, z), (.29, .22, .21), R.uniform(-9, 9), col=R.choice(('#8A6A50', '#9A7A5A', '#7A5E48')))
    for _ in range(L3(6, 3, 2)): cc_ember(mb, R, (R.uniform(.02, .3), yf+R.uniform(.1, .3), .62), .035)
    for a0, z0, s_ in ((math.radians(318), .95, .34), (math.radians(212), .66, .30), (math.radians(75), 1.0, .38)):   # rattoppi chiari
        k = L3(12, 8, 6); V = [cc_dome_pt(RR, H, a0, z0, sd)+cc_dome_n(RR, H, a0, z0, sd)*.07]
        for i in range(k):
            t = 6.283*i/k; q = s_*R.uniform(.75, 1.15); a = a0+math.cos(t)*q/RR; z = z0+math.sin(t)*q*.75; V.append(cc_dome_pt(RR, H, a, z, sd)+cc_dome_n(RR, H, a, z, sd)*.035)
        with surf(mb, 'kiln_clay', None, .6), tint(mb, '#F0D0B0'): mb.add(V, [(0, 1+i, 1+(i+1) % k) for i in range(k)], [uv(PLASTER, .5+.02*i, .5) for i in range(k+1)], [1.08]+[.8]*k, smooth=False)
    a = math.radians(0); P_ = [cc_dome_pt(RR, H, a, z, sd)+cc_dome_n(RR, H, a, z, sd)*.14 for z in (.0, .45, .9, 1.3, 1.55)]; P_[0] = Vector((RR+.42, 0, -.08))
    with tint(mb, CC_WOOD):                                                                        # scaletta di tronchi appoggiata
        for sg in (-1, 1):
            for p, q in zip(P_, P_[1:]): log(mb, R, p+Vector((0, sg*.24, 0)), q+Vector((0, sg*.24, 0)), .05, .046, wob=.1, seg=1, ends=(1, 1))
        for i in range(1, 8):
            t = i/8*(len(P_)-1); j = min(int(t), len(P_)-2); p = P_[j].lerp(P_[j+1], t-j)+Vector((.04, 0, .02)); log(mb, R, p+Vector((0, -.34, 0)), p+Vector((0, .34, 0)), .036, wob=.12, seg=1)
    with surf(mb, 'charcoal', None, .6):
        cc_black_logs(mb, R, -1.08, -1.66, (3, 2), .09, .55)
        for _ in range(L3(40, 14, 5)): cc_coal(mb, R, (.95+R.gauss(0, .22), -1.3+R.gauss(0, .15), .05+R.uniform(0, .13)), R.uniform(.07, .12))
    for i, (x, y, z) in enumerate(((-1.55, .1, .09), (-1.72, .15, .09), (-1.63, .12, .24))):
        with tint(mb, CC_WOOD): log(mb, R, (x, y-.55, z), (x+.03, y+.5, z), .09, wob=.18, seg=2)
    cc_kiln_ground(mb, R, RR)
    for x, y in ((1.2, 1.0), (-1.0, 1.25)): fern(mb, R, x, y, 0, .45)
    return mb, [((-.95, -.95, 0), (.95, .95, 1.4)), ((-1.38, -.55, 0), (-.95, .55, .9)), ((.95, -.55, 0), (1.55, .55, .9)), ((-.55, .95, 0), (.55, 1.38, .9)), ((-.62, -1.52, 0), (.62, -.95, .9)), ((-1.82, -.45, 0), (-1.45, .65, .3))]
# ---------- fossa di carbonizzazione
def cc_stake(mb, R, p, lean, h, r, col):
    """Palo scortecciato con la punta appuntita a colpi d'ascia; lean = spostamento della cima."""
    p = Vector(p); ax = Vector((lean.x, lean.y, h)).normalized(); b = p-ax*.2; s = p+ax*(h*.76); tip = p+ax*h; n = L3(7, 5, 4); sx = ax.orthogonal().normalized(); sy = ax.cross(sx)
    ring = lambda c, k: [c+(sx*math.cos(6.283*i/n)+sy*math.sin(6.283*i/n))*k for i in range(n)]
    with tint(mb, col): mb.add(ring(b, r*1.08)+ring(s, r), [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)], [uv(CLEAN, .2+.6*(i % n)/n, .1+.8*(i//n)) for i in range(2*n)], [.6 if i < n else 1.-.25*(i % 2) for i in range(2*n)], smooth=False)
    with tint(mb, CC_PALE): mb.add(ring(s, r)+[tip], [(i, (i+1) % n, n) for i in range(n)], [uv(PLASTER, .3+.05*i, .5) for i in range(n+1)], [.85+.25*(i % 2) for i in range(n)]+[1.1], smooth=False)
def forest_coal_pit(R):
    """Fossa di carbonizzazione: cerchio di pali appuntiti legati, carbone e braci dentro."""
    mb = MB(); N, rr = 24, 1.78
    mound(mb, R, 0, 0, 2.05, 2.0, .07, '#3A2620')
    with surf(mb, 'charcoal', 'brace'): mound(mb, R, 0, 0, 1.45, 1.45, .30, '#8A7A78')
    tops = []
    for i in range(N):
        a = 6.283*i/N+R.uniform(-.04, .04); d = Vector((math.cos(a), math.sin(a), 0)); h = R.uniform(.92, 1.14) if i % 2 == 0 else R.uniform(.70, .88); p = d*(rr+R.uniform(-.03, .03)); lean = d*R.uniform(.05, .16)+Vector((-d.y, d.x, 0))*R.uniform(-.06, .06)
        cc_stake(mb, R, p, lean, h, R.uniform(.062, .078), R.choice((CC_WOOD, '#7E4626', '#A05C30'))); tops.append(p+lean*(.45/h)+Vector((0, 0, .45)))
    for i in range(N):
        a, b = tops[i], tops[(i+1) % N]; d = Vector((a.x, a.y, 0)).normalized()
        with tint(mb, '#7A4424'): log(mb, R, a+d*.07+Vector((0, 0, R.uniform(-.04, .04))), b+d*.07+Vector((0, 0, R.uniform(-.04, .04))), .035, .032, wob=.12, seg=1, ends=(0, 0))
        if C.lod == 0:
            for sg in (-1, 1): cord(mb, [a+d*.02+Vector((-d.y*.08, d.x*.08, -.08*sg)), a+d*.125, a+d*.02+Vector((d.y*.08, -d.x*.08, .08*sg))], .014, CC_ROPE)
    with surf(mb, 'charcoal', None, .7):
        for _ in range(L3(300, 110, 36)):
            a = R.uniform(0, 6.28); q = math.sqrt(R.random())*1.55; z = .08+.26*max(0, 1-(q/1.45)**2)+R.uniform(-.03, .05); cc_coal(mb, R, (math.cos(a)*q, math.sin(a)*q, z), R.uniform(.10, .18)*L3(1, 1.6, 2.6), '#9A8C8A')
    for cx, cy, k, s_ in ((.05, -.05, 46, .34), (-.6, .45, 18, .2), (.65, .35, 14, .18), (-.3, -.7, 12, .18)):
        for _ in range(L3(k, k//3, k//8)):
            x, y = cx+R.gauss(0, s_*.6), cy+R.gauss(0, s_*.6); cc_ember(mb, R, (x, y, .17+.26*max(0, 1-(math.hypot(x, y)/1.45)**2)+R.uniform(-.02, .03)), R.uniform(.035, .07))
    for i in range(3):
        a = R.uniform(0, 6.28); d = Vector((math.cos(a), math.sin(a), 0))
        with surf(mb, 'charcoal', 'brace', .7), tint(mb, '#8A7A78'): log(mb, R, d*.75+Vector((0, 0, .26)), d*-.1+Vector((R.uniform(-.2, .2), 0, .46)), .09, .07, wob=.2, seg=2)
    for i in range(L3(36, 22, 12)):
        a = 6.283*i/L3(36, 22, 12)+R.uniform(-.06, .06); q = rr+R.uniform(.16, .30); cc_stone(mb, R, (math.cos(a)*q, math.sin(a)*q, .07), (R.uniform(.2, .36), R.uniform(.18, .28), R.uniform(.14, .24)), math.degrees(a)+90, col=R.choice(('#3E3436', '#4A4042', '#564A48', '#2E2628')))
    for _ in range(L3(26, 12, 5)):
        a = R.uniform(0, 6.28); blade(mb, R, (math.cos(a)*2.12, math.sin(a)*2.12, -.02), R.uniform(.1, .2), L3(.02, .045, .1), R.uniform(.3, .9), R.uniform(0, 6.28), 1, .7)
    q = 12; boxes = []
    for i in range(q):
        a = 360*(i+.5)/q; boxes.append(((-.52, rr-.12, 0), (.52, rr+.22, 1.0), 'rot', a))
    return mb, boxes+[((-1.1, -1.1, 0), (1.1, 1.1, .35))]
# ---------- capanno dei carbonai
def cc_shingles(mb, R, f, su=.27, sv=.30):
    """Scandole rosse a corsi sfalsati sulla falda f(u, v), v = 0 in gronda."""
    k = (1, 1.6, 2.8)[C.lod]; su, sv = su*k, sv*k; W = (f(1, 0)-f(0, 0)).length; L = (f(.5, 1)-f(.5, 0)).length; rows, cols = max(2, round(L/sv)), max(2, round(W/su))
    for r_ in range(rows):
        off = .5*(r_ % 2)
        for i in range(-1 if off else 0, cols):
            u0, u1 = max(0, (i+off+.02)/cols), min(1, (i+off+.96)/cols)
            if u1-u0 < .2/cols: continue
            v0 = r_/rows+R.uniform(-.2, .12)/rows; v1 = min(1, (r_+1.35)/rows)
            a, b, c, d = f(u0, v0), f(u1, v0), f(u1, v1), f(u0, v1); n = (b-a).cross(d-a).normalized(); fl = n.z < 0; n = -n if fl else n
            th = R.uniform(.045, .08); tw = R.uniform(-.012, .012); P_ = [a+n*(th+tw), b+n*(th-tw), c+n*.015, d+n*.015, a+n*.006, b+n*.006, d+n*.006, c+n*.006]
            F = [(0, 1, 2, 3), (4, 5, 1, 0), (6, 4, 0, 3) if i % 2 else (5, 7, 2, 1)]; F = [q[::-1] for q in F] if fl else F
            if C.lod == 2: F = F[:1]
            q = R.uniform(.82, 1.14)
            with tint(mb, R.choice(CC_SHINGLE)):
                rs = R.choice(WOODS); uo, vo = R.uniform(0, .75), R.uniform(0, .2)
                mb.add(P_, F, [uv(rs, uo+x*.2, vo+y*.7) for x, y in ((0, 0), (1, 0), (1, 1), (0, 1), (0, .05), (1, .05), (0, .9), (1, .9))], [q*1.1, q*1.1, q*.78, q*.78, q*.45, q*.45, q*.4, q*.4], smooth=False)
    fl = (f(.6, .5)-f(.4, .5)).cross(f(.5, .7)-f(.5, .3)).z < 0
    with tint(mb, '#6E4228'): sheet(mb, lambda u, v: f(u, v)-Vector((0, 0, .03)), L3(6, 4, 2), 2, W_PAINT[1], .75, lambda u, v: (tri_wave(u*6), tri_wave(v*3)), flip=not fl)
def cc_beam(mb, R, a, b, r=.08, col=CC_WOOD, **k):
    with tint(mb, col): log(mb, R, a, b, r, r*.95, wob=.07, **k)
def cc_boards(mb, R, x0, x1, y, z0, z1, along='x', w=.24, col=('#8A4A28', '#9A5630', '#7A4024')):
    """Parete di assi verticali lungo X (quota y) o lungo Y (quota x = y). z1 puo' essere una funzione della posizione."""
    n = max(1, round((x1-x0)/(w*L3(1, 1.5, 3))))
    for i in range(n):                                                                             # fondo scuro nelle fughe
        a, b = lerp(x0, x1, i/n), lerp(x0, x1, (i+1)/n); za, zb = (z1(a), z1(b)) if callable(z1) else (z1, z1)
        Q = [(a, z0), (b, z0), (b, zb-.02), (a, za-.02)]
        for sg in (1, -1):
            with tint(mb, '#3A2216'): mb.add([(t, y, z) if along == 'x' else (y, t, z) for t, z in Q][::sg], [(0, 1, 2, 3)], [uv(PLASTER, .5, .5)]*4, [1.]*4, smooth=False)
    for i in range(n):
        x = lerp(x0, x1, (i+.5)/n); zt = z1(x) if callable(z1) else z1
        with tint(mb, R.choice(col)): plank(mb, R, (x, y, (z0+zt)/2) if along == 'x' else (y, x, (z0+zt)/2), ((x1-x0)/n-.004, .07, zt-z0) if along == 'x' else (.07, (x1-x0)/n-.004, zt-z0), long=2, bev=.01)
def cc_banner(mb, R, x, y, z, w=.40, h=.78):
    """Stendardo azzurro con la foglia di cedro dorata, appeso a un bastone."""
    cc_beam(mb, R, (x-w/2-.07, y, z+.02), (x+w/2+.07, y, z+.02), .025, CC_DARK, seg=1)
    f = lambda u, v: Vector((x-w/2+w*u, y-.02*math.sin(u*7)*(1-v), z-h*(1-v)-(.12*(1-abs(2*u-1)) if v < .01 else 0)))
    cp_cloth(mb, f, L3(8, 4, 2), L3(8, 4, 2), CC_BLUE, hang=z, out=1)
    leaf = [[(.5, .80), (.34, .62), (.5, .56)], [(.5, .80), (.5, .56), (.66, .62)], [(.5, .64), (.24, .45), (.5, .40)], [(.5, .64), (.5, .40), (.76, .45)], [(.5, .48), (.30, .28), (.5, .26)], [(.5, .48), (.5, .26), (.70, .28)], [(.46, .30), (.54, .30), (.52, .14), (.48, .14)]]
    cp_motif(mb, f, leaf+cp_stripe(.04, .96, .91, .95, 4)+cp_stripe(.04, .96, .05, .08, 4), CC_GOLD, 1, .016, hang=z)
def cc_keg(mb, R, x, y, z, r=.2, h=.46):
    with put(mb, x, y, z):
        with tint(mb, R.choice(('#8E4A26', '#7C3E22', '#A05A2E'))): lathe(mb, [(0, 0, .5), (r*.82, 0, .6), (r, h*.3, .95), (r*1.03, h*.55, 1.05), (r*.9, h*.9, .95), (r*.82, h, .9), (r*.70, h*.96, 1.15), (0, h*.96, 1.1)], W_PAINT[1], n=L3(12, 8, 6), rep=3)
        with tint(mb, CC_IRON):
            for q, k in ((.22, .985), (.76, 1.0)): lathe(mb, [(r*k, h*q-.022, .8), (r*k+.01, h*q, 1.2), (r*k, h*q+.022, .9)], PLASTER, n=L3(12, 8, 6))
def forest_collier_hut(R):
    """Capanno dei carbonai: portico aperto, pianale basso, tetto di scandole col colmo a punte rialzate, branda, mensole, lanterna e stendardi."""
    mb = MB(); F = .22; X = 2.30; YF, YB, YW = -1.90, 1.75, .15
    ye0, ye1, yr = -2.38, 2.22, .12; ze0, ze1, zr = 2.34, 2.36, 3.86
    zf = lambda y: ze0+(zr-.10-ze0)*(y-ye0)/(yr-ye0) if y < yr else ze1+(zr-.10-ze1)*(ye1-y)/(ye1-yr)          # quota sotto la falda
    # pianale di assi su sassi, gradino basso davanti
    deck(mb, R, -X-.15, X+.15, YF-.15, YB+.10, F-.035, along='y')
    for x in (-X-.1, -1.2, 0, 1.2, X+.1):
        for y in (YF-.06, YB): cc_stone(mb, R, (x, y, .06), (.40, .34, .24), R.uniform(-20, 20), col=R.choice(('#7E746C', '#8C8278', '#6E665E')))
    for y in (YF-.17, YB+.12): cc_beam(mb, R, (-X-.22, y, .12), (X+.22, y, .12), .085, CC_DARK, seg=2)
    for x in (-X-.17, X+.17): cc_beam(mb, R, (x, YF-.2, .12), (x, YB+.14, .12), .085, CC_DARK, seg=2)
    with tint(mb, CC_WOOD):
        for q, y in enumerate((-2.20, -2.42)): plank(mb, R, (-.85, y, .10-.055*q), (1.7, .24, .06), bev=.012)
    # montanti, architravi e saette
    for x in (-X, .55, X):
        cc_beam(mb, R, (x, YF, F-.05), (x, YF, zf(YF)-.12), .11, CC_WOOD); cc_stone(mb, R, (x, YF, F+.09), (.34, .34, .18), col='#8C8278'); wrap(mb, x, YF, F+1.72, .12, 1)
        for sg in (-1, 1):
            if abs(x+sg*.5) <= X+.05: cc_beam(mb, R, (x, YF, zf(YF)-.66), (x+sg*.46, YF, zf(YF)-.20), .05, CC_DARK, seg=1)
    for x in (-X, X):
        cc_beam(mb, R, (x, YB, F-.05), (x, YB, zf(YB)-.10), .11); cc_beam(mb, R, (x, YW, F-.05), (x, YW, zf(YW)-.12), .10)
        cc_beam(mb, R, (x, YF-.25, zf(YF)-.14), (x, YB+.25, zf(YF)-.14), .085, CC_DARK); cc_beam(mb, R, (x, YW, zf(YF)-.1), (x, yr, zr-.22), .075)
        for sg, y in ((1, YF+.05), (-1, YB-.05)): cc_beam(mb, R, (x, y, zf(y)-.14), (x, yr, zr-.20), .08)
    cc_beam(mb, R, (-X-.3, YF, zf(YF)-.14), (X+.3, YF, zf(YF)-.14), .10); cc_beam(mb, R, (-X-.3, YB, zf(YB)-.12), (X+.3, YB, zf(YB)-.12), .09); cc_beam(mb, R, (-X, YW, zf(YF)-.14), (X, YW, zf(YF)-.14), .08)
    # pareti: fondo, fianchi della stanza, tratto con la finestra
    cc_boards(mb, R, -X, X, YB, F, zf(YB)-.12)
    for x in (-X, X): cc_boards(mb, R, YW, YB, x, F, lambda y: zf(YF)-.14, along='y')
    cc_boards(mb, R, -X, -1.50, YW, F, zf(YF)-.14); cc_boards(mb, R, -.80, -.50, YW, F, zf(YF)-.14); cc_boards(mb, R, -1.50, -.80, YW, F, F+.86); cc_boards(mb, R, -1.50, -.80, YW, F+1.62, zf(YF)-.14)
    with put(mb, -1.15, YW-.02, F+.88): win(mb, R, .66, .72, frame='#7A4224', lit=True)
    cc_beam(mb, R, (-.48, YW-.02, F), (-.48, YW-.02, zf(YF)-.14), .075, CC_DARK)
    for x in (-X, X):                                                                             # timpani: assi, travatura e fregio
        cc_boards(mb, R, YF+.55, YB-.05, x, zf(YF)-.12, lambda y: max(zf(YF)-.05, zf(y)-.16), along='y', w=.22, col=('#9A5A32', '#8A4E2C'))
        cc_beam(mb, R, (x*1.015, yr, zf(YF)-.1), (x*1.015, yr, zr-.12), .06, CC_DARK, seg=1)
        for sg in (-1, 1): cc_beam(mb, R, (x*1.015, yr, zf(YF)+.05), (x*1.015, yr+sg*.82, zf(yr+sg*.82)-.2), .055, CC_DARK, seg=1)
        with tint(mb, CC_GOLD), put(mb, x*1.045, yr, zf(YF)+.55): plank(mb, R, (0, 0, 0), (.03, .20, .24), long=2, bev=.02)
    # tetto
    XR = X+.42
    for y0, z0, sg in ((ye0, ze0, -1), (ye1, ze1, 1)):
        fl = lambda u, v, y0=y0, z0=z0: Vector((lerp(-XR, XR, u), lerp(y0, yr, v), lerp(z0, zr, v)-.07*math.sin(math.pi*v)+.035*(2*u-1)**4))
        with surf(mb, 'cedar_shakes'): cc_shingles(mb, R, fl, .40, .40)
        cc_beam(mb, R, fl(0, 0)+Vector((-.03, 0, -.06)), fl(1, 0)+Vector((.03, 0, -.06)), .06, CC_DARK)
        for u in (0, 1):
            x = -XR if not u else XR
            for v0, v1 in ((-.02, .5), (.5, 1.0)): cc_beam(mb, R, fl(u, max(0, v0))+Vector((0, 0, .03)), fl(u, v1)+Vector((0, 0, .03)), .085, '#B0662E')
    pr = [(-XR-.30, zr+.30), (-XR-.02, zr+.09), (-XR*.6, zr+.035), (0, zr+.02), (XR*.6, zr+.035), (XR+.02, zr+.09), (XR+.30, zr+.30)]                # colmo con le punte rialzate
    for (xa, za), (xb, zb) in zip(pr, pr[1:]): cc_beam(mb, R, (xa, yr, za), (xb, yr, zb), .12, '#B86A30', seg=1)
    for sg in (-1, 1):                                                                            # croce intagliata sul colmo
        cc_beam(mb, R, (sg*.30, yr-.14, zr-.02), (-sg*.10, yr-.14, zr+.46), .045, '#C47A38', seg=1)
    cc_beam(mb, R, (-.28, yr-.14, zr+.10), (.28, yr-.14, zr+.10), .04, '#C47A38', seg=1)
    for _ in range(L3(12, 6, 0)):
        u, v = R.random(), R.random()**2; cushion(mb, R, Vector((lerp(-XR, XR, u), lerp(ye0, yr, v), lerp(ze0, zr, v)-.02)), R.uniform(.06, .14), R.choice(('#5F6E2E', '#6E7C34')))
    # tettoia laterale a destra
    fs = lambda u, v: Vector((lerp(3.22, X+.06, v), lerp(-1.05, 1.90, u), lerp(1.98, 2.34, v)-.03*math.sin(math.pi*v)))
    with surf(mb, 'cedar_shakes', 'muschio'): cc_shingles(mb, R, fs, .40, .40)
    cc_beam(mb, R, fs(0, 0)+Vector((0, 0, -.05)), fs(1, 0)+Vector((0, 0, -.05)), .055, CC_DARK)
    for u in (.04, .96):
        p = fs(u, .06); cc_beam(mb, R, (p.x, p.y, -.08), (p.x, p.y, p.z-.05), .085); cc_beam(mb, R, (p.x, p.y, 1.55), (p.x-.36, p.y, 2.08), .04, CC_DARK, seg=1)
    for q, n in enumerate((4, 3, 2)):                                                             # legnaia sotto la tettoia
        for i in range(n):
            y = .35+(i-(n-1)/2)*.27; sawlogs_z = .13+q*.23
            with tint(mb, R.choice((CC_WOOD, CC_DARK, '#A2602E'))): log(mb, R, (X+.20, y, sawlogs_z), (X+.82+R.uniform(-.05, .05), y, sawlogs_z), .13, wob=.14, seg=1)
    # stanza: branda, coperta, mensole con vasi, erbe
    bx0, bx1, by0, by1 = .55, 2.20, .86, 1.66
    with tint(mb, CC_DARK):
        for x in (bx0, bx1):
            for y in (by0, by1): plank(mb, R, (x, y, F+.30 if x == bx1 else F+.24), (.10, .10, .62 if x == bx1 else .50), long=2)
        for y in (by0, by1): plank(mb, R, ((bx0+bx1)/2, y, F+.32), (bx1-bx0, .08, .14))
    cp_puff(mb, R, ((bx0+bx1)/2, (by0+by1)/2, F+.43), (bx1-bx0-.08, by1-by0-.06, .20), '#C9B48A', p=5)
    cp_puff(mb, R, (bx0+.66, (by0+by1)/2, F+.50), (1.10, by1-by0+.02, .16), '#8A9AA6', p=5)
    cp_puff(mb, R, (bx1-.28, (by0+by1)/2, F+.56), (.38, .58, .18), '#E4D3AC', p=2.6)
    for z, x0, x1 in ((1.34, -.35, .95), (1.72, -.35, 2.15)):
        with tint(mb, CC_WOOD): plank(mb, R, ((x0+x1)/2, YB-.14, F+z), (x1-x0, .22, .05))
        x = x0+.14
        while x < x1-.1:
            h = R.uniform(.13, .24); r = R.uniform(.055, .085)
            with tint(mb, R.choice(('#B5683A', '#8A6A4C', '#C9A678', '#5E7A6A'))), put(mb, x, YB-.15, F+z+.025): lathe(mb, [(0, 0, .6), (r*.8, 0, .8), (r, h*.5, 1.), (r*.55, h*.85, .9), (r*.6, h, 1.1), (0, h, .5)], PLASTER, n=L3(9, 6, 4))
            x += R.uniform(.22, .34)
    if C.lod < 2:
        for x, y, z in ((-.55, YW-.14, 2.0), (1.5, YB-.14, 2.45)): herbs(mb, R, x, z, y=y)
        for i in range(2): herbs(mb, R, X+.34+.3*i, 1.82, y=-.98)
        lantern(mb, R, .55, YF-.22, 1.90); lantern(mb, R, .3, .9, 2.45)
    cc_beam(mb, R, (.55, YF, 2.10), (.55, YF-.28, 2.12), .03, CC_DARK, seg=1)
    # portico: banco sotto la finestra, sgabello, barilotti
    with tint(mb, '#A0602E'):
        for i in range(2): plank(mb, R, (-1.35, -.22+.19*i, F+.76), (1.45, .185, .07), bev=.014)
    with tint(mb, CC_DARK):
        for x in (-1.95, -.75):
            for y in (-.24, .02): plank(mb, R, (x, y, F+.36), (.09, .09, .74), long=2)
        plank(mb, R, (-1.35, -.11, F+.24), (1.3, .26, .05))
    for x, h, col in ((-1.85, .19, '#5E7A6A'), (-1.55, .12, '#B5683A'), (-.95, .15, '#8A6A4C')):
        with tint(mb, col), put(mb, x, -.12, F+.80): lathe(mb, [(0, 0, .6), (.06, 0, .8), (.075, h*.5, 1.), (.035, h*.85, .9), (.04, h, 1.1), (0, h, .5)], PLASTER, n=L3(9, 6, 4))
    cc_keg(mb, R, -1.35, -.10, F+.29, .13, .30)
    for x, y, r, h in ((-2.02, -1.05, .19, .44), (2.02, -.45, .21, .50), (2.00, -.02, .18, .40), (1.62, -.10, .15, .34)): cc_keg(mb, R, x, y, F, r, h)
    cc_banner(mb, R, -1.72, YF-.14, 2.14); cc_banner(mb, R, 1.90, YF-.14, 2.14, .34, .70)
    for _ in range(L3(120, 40, 10)):
        side = R.randrange(3); p = (R.uniform(-X-.3, X+.3), YB+R.uniform(.2, .45)) if side == 0 else (-X-R.uniform(.25, .5), R.uniform(YF, YB)) if side == 1 else (R.choice((-1, 1))*R.uniform(.9, 2.6), YF-R.uniform(.25, .5))
        if side == 2 and -1.8 < p[0] < .1: continue
        blade(mb, R, (p[0], p[1], -.02), R.uniform(.08, .24), L3(.025, .05, .11), R.uniform(.3, .8), R.uniform(0, 6.28), R.choice((0, 1, 3)), .65)
    for x, y in ((-2.75, -1.2), (2.9, -1.6)): fern(mb, R, x, y, 0, .48)
    Z = F+2.0; YP = YF-.18
    b = [((-X-.17, YF-.19, -.2), (X+.17, YB+.12, F)), ((-X-.17, -2.95, -.2), (X+.17, YF-.19, .02), .02, F),
         ((-X-.75, YF-.19, -.2), (-X-.17, YB, .02), .02, F, 'x'),
         ((-X-.08, YB-.06, F), (X+.08, YB+.08, Z)), ((-X-.08, YW, F), (-X+.08, YB, Z)), ((X-.08, YW, F), (X+.08, YB, Z)),
         ((-X, YW-.06, F), (-.42, YW+.08, Z)), ((-2.08, -.34, F), (-.62, .10, F+.82)), ((bx0-.06, by0-.05, F), (bx1+.06, by1+.05, F+.6))]
    b += [((x-.12, YF-.12, F), (x+.12, YF+.12, Z)) for x in (-X, .55, X)]
    b += [((-2.22, -1.25, F), (-1.82, -.85, F+.45)), ((1.45, -.66, F), (2.24, .12, F+.5)), ((X+.17, -.1, 0), (3.2, .85, .68))]
    b += [((3.06, y-.1, 0), (3.22, y+.1, 1.9)) for y in (-.92, 1.78)]
    b += [((-X, YW, zf(YF)), (X, YB, zr-.2))]
    return mb, b
# ---------- banco per affilare del capo dei taglialegna
def cc_plate(mb, R, pts, x, y, z, col, th=.035, ry=0.):
    with put(mb, x, y, z, 0, 0, ry): cp_prism(mb, R, pts, th, col, wood=False)
def cc_axe_hung(mb, R, x, y, z, L=.85, big=True):
    """Scure appesa per la testa: ferro in alto, manico curvo in giu'."""
    with tint(mb, R.choice(('#8A4A26', '#7C3E20', '#9C5A30'))): root(mb, R, [Vector((x, y, z+.06)), Vector((x+.015, y, z-L*.35)), Vector((x-.02, y, z-L*.72)), Vector((x+.01, y, z-L))], .032, .036, R.choice(('#8A4A26', '#9C5A30')), .12)
    s = 1. if big else .7
    cc_plate(mb, R, [(.04*s, -.06*s), (.04*s, .06*s), (-.07*s, .055*s), (-.19*s, .13*s), (-.23*s, .0), (-.20*s, -.14*s), (-.07*s, -.05*s)], x, y, z, CC_IRON, .055)
    cc_plate(mb, R, [(-.19*s, .13*s), (-.23*s, .0), (-.20*s, -.14*s), (-.255*s, -.13*s), (-.285*s, .0), (-.245*s, .12*s)], x, y, z, CC_STEEL, .02)
    cc_plate(mb, R, [(.035*s, -.05*s), (.10*s, -.045*s), (.10*s, .045*s), (.035*s, .05*s)], x, y, z, CC_IRON, .06)
def forest_whetting_bench(R):
    """Banco del capo dei taglialegna: pietra per affilare sul ceppo, rastrelliera di scuri, sega e martelli, ripiano di assi, ruote da un lato."""
    mb = MB(); W, D, H = 1.70, .80, .86; yk = .34
    with tint(mb, '#A0622E'):
        for i in range(4): plank(mb, R, (R.uniform(-.015, .015), -D/2+D*(i+.5)/4, H-.045), (W+.14+R.uniform(-.03, .03), D/4-.008, .09), bev=.016)
    with tint(mb, CC_DARK):
        for x in (-W/2+.08, W/2-.08):
            for y in (-D/2+.09, D/2-.09): plank(mb, R, (x, y, (H-.09)/2), (.13, .13, H-.09), long=2, bev=.02)
            plank(mb, R, (x, 0, .25), (.10, D-.18, .09), long=1); plank(mb, R, (x, 0, H-.14), (.10, D-.06, .10), long=1)
        for y in (-D/2+.09, D/2-.09): plank(mb, R, (0, y, H-.15), (W-.06, .08, .11)); plank(mb, R, (0, y, .25), (W-.06, .08, .09))
    with tint(mb, '#8E5228'):
        for i in range(5): plank(mb, R, (lerp(-W/2+.2, W/2-.2, (i+.5)/5), 0, .31), (.24, D-.16, .04), long=1)
    for x in (-W/2+.02, W/2-.02):                                                                  # montanti della rastrelliera
        cc_beam(mb, R, (x, yk, -.06), (x, yk, 1.98), .065, CC_WOOD); wrap(mb, x, yk, 1.80, .075, 3)
        cc_beam(mb, R, (x, yk, 1.42), (x-math.copysign(.34, x), yk, 1.80), .035, CC_DARK, seg=1)
    cc_beam(mb, R, (-W/2-.62, yk-.02, 1.83), (W/2+.20, yk-.02, 1.83), .062, CC_WOOD)
    cc_axe_hung(mb, R, -1.22, yk-.11, 1.78, .92); cc_axe_hung(mb, R, -.90, yk-.11, 1.76, .84); cc_axe_hung(mb, R, -.60, yk-.11, 1.74, .66, False)
    # seghetto a mano appeso
    teeth = [(-.10, 1.66)]
    for i in range(9): z = 1.60-.052*i; teeth += [(-.135+.006*i, z-.03), (-.098+.006*i, z-.05)]
    cc_plate(mb, R, teeth+[(-.02, 1.13), (.11, 1.66)], -.10, yk-.11, 0, CC_STEEL, .012)
    for a, b in (((-.20, 1.66), (.03, 1.66)), ((-.20, 1.66), (-.19, 1.80)), ((-.19, 1.80), (.02, 1.78)), ((.02, 1.78), (.03, 1.66))): cc_beam(mb, R, (a[0], yk-.11, a[1]), (b[0], yk-.11, b[1]), .028, '#A03A20', seg=1)
    for x, L, k in ((.24, .46, 1.), (.46, .38, .8), (.65, .30, .65)):                             # martelli e asce da digrosso
        cc_beam(mb, R, (x, yk-.10, 1.78), (x+.02, yk-.10, 1.78-L), .026, '#7C4222', seg=1)
        cc_plate(mb, R, [(-.09*k, -.055*k), (.09*k, -.06*k), (.085*k, .05*k), (-.085*k, .055*k)], x, yk-.10, 1.73, CC_IRON, .09)
    cc_beam(mb, R, (-.34, yk-.10, 1.76), (-.34, yk-.10, 1.34), .02, CC_STEEL, seg=1); cc_beam(mb, R, (-.34, yk-.10, 1.34), (-.34, yk-.10, 1.18), .034, '#7C4222', seg=1)
    for k in range(2): cp_loop(mb, (W/2+.13+.02*k, yk-.03, 1.57-.03*k), .07, .25, .016, CC_ROPE, k=L3(18, 10, 6), plane='xz')
    # pietra per affilare sul suo zoccolo
    with tint(mb, '#7A4220'):
        plank(mb, R, (-.22, -.13, H+.035), (.80, .30, .07), Matrix.Rotation(.05, 4, 'Z'), bev=.014)
        for sg in (-1, 1): plank(mb, R, (-.22+sg*.36, -.13+sg*.018, H+.09), (.07, .26, .08), Matrix.Rotation(.05, 4, 'Z'), long=1)
    with tint(mb, '#8E949C'): plank(mb, R, (-.22, -.13, H+.125), (.62, .20, .11), Matrix.Rotation(.05, 4, 'Z'), bev=.022)
    cc_beam(mb, R, (-.22, -.14, H+.19), (.02, -.24, H+.19), .017, '#C9A06A', seg=1)
    with tint(mb, CC_DARK): plank(mb, R, (.45, .14, H+.07), (.36, .24, .14), Matrix.Rotation(-.15, 4, 'Z')); plank(mb, R, (.45, .14, H+.155), (.38, .26, .03), Matrix.Rotation(-.15, 4, 'Z'))
    with tint(mb, '#A87434'), put(mb, .70, .12, H): lathe(mb, [(0, 0, .6), (.08, 0, .7), (.095, .05, 1.), (.095, .17, 1.15), (.035, .22, .9), (.033, .27, 1.), (.05, .28, 1.1), (0, .29, .7)], PLASTER, n=L3(12, 8, 6))
    cc_beam(mb, R, (.30, -.20, H+.02), (.58, -.13, H+.02), .020, '#9C5A30', seg=1); cc_plate(mb, R, [(-.06, -.015), (.06, -.015), (.05, .03), (-.05, .03)], .60, -.13, H+.02, CC_IRON, .05)
    with tint(mb, CC_DARK): lathe(mb, [(.015, 0, .8), (.02, .02, 1)], PLASTER, (.55, .12, H), n=6)
    for k in range(3): cp_loop(mb, (-W/2+.08, -D/2+.09, H-.22-.035*k), .085, .085, .016, CC_ROPE, k=L3(10, 7, 5))
    cord(mb, [Vector((W/2+.05, -.2, H-.05)), Vector((W/2+.09, -.21, .55)), Vector((W/2+.08, -.21, .42))], .012, CC_ROPE)
    with tint(mb, '#A03A20'), put(mb, W/2+.08, -.21, .33): lathe(mb, [(0, 0, .8), (.035, .02, 1), (.025, .09, 1.1), (0, .10, .9)], PLASTER, n=L3(8, 6, 4))
    for y in (-D/2+.02, D/2-.02):                                                                  # ruote piccole
        with put(mb, W/2+.06, y, .17):
            with tint(mb, CC_DARK): wheel(mb, R, .14, .07)
            with tint(mb, CC_IRON), put(mb, 0, -.05, 0, 0, 90): lathe(mb, [(.175, 0, .8), (.19, .03, 1.1), (.175, .075, .8)], PLASTER, n=L3(14, 10, 7))
    with tint(mb, CC_IRON): log(mb, R, (W/2+.06, -D/2, .17), (W/2+.06, D/2, .17), .025, wob=0, seg=1)
    chips(mb, R, -.2, -.6, .7, 22)
    for x, y in ((-W/2, -.5), (-W/2+.1, .5), (W/2+.1, .6), (.2, .55)):
        for _ in range(L3(10, 4, 2)): blade(mb, R, (x+R.gauss(0, .08), y+R.gauss(0, .08), -.02), R.uniform(.1, .25), L3(.022, .045, .1), R.uniform(.3, .8), R.uniform(0, 6.28), R.choice((0, 1)), .65)
    return mb, [((-W/2-.07, -D/2, 0), (W/2+.24, D/2, H)), ((-W/2-.07, yk-.08, H), (W/2+.07, yk+.08, 1.9))]
# ---------- resina
def cc_bucket(mb, R, x, y, z, r=.17, h=.34, full=True, handle=True, up=True):
    """Secchio a doghe con due cerchi di ferro e la resina ambrata."""
    n = L3(11, 9, 6)
    with put(mb, x, y, z):
        for i in range(n):                                                                         # doghe con tono proprio
            a, b = 6.283*i/n, 6.283*(i+.94)/n; q = R.uniform(.82, 1.12); P_ = [Vector((math.cos(t)*rr, math.sin(t)*rr, zz)) for rr, zz in ((r*.82, 0), (r, h)) for t in (a, b)]
            with tint(mb, R.choice(('#8A5228', '#9C6030', '#7C4620'))): mb.add(P_, [(0, 1, 3, 2)], [uv(R.choice(WOODS), u_, v_) for u_, v_ in ((.2, .1), (.35, .1), (.2, .9), (.35, .9))], [q*.8, q*.8, q, q], smooth=False)
        with tint(mb, '#6A3A1C'):
            lathe(mb, [(r*.82, 0, .6), (0, .004, .5)], PLASTER, n=n)
            lathe(mb, [(r, h, 1.25), (r*.86, h+.006, 1.1), (r*.83, h*.80, .5), (0, h*.78, .4)], PLASTER, n=n)
        with tint(mb, CC_IRON):
            for q, k in ((.18, .854), (.78, .960)): lathe(mb, [(r*k, h*q-.022, .8), (r*k+.012, h*q, 1.35), (r*k+.004, h*q+.024, .9)], PLASTER, n=n)
        if full:
            with surf(mb, 'resin'), tint(mb, '#FFF0D0'): lathe(mb, [(r*.855, h*.90, .85), (r*.5, h*.93, 1.2), (0, h*.95, 1.35)], PLASTER, n=n)
        if handle:
            k = L3(6, 5, 4); arc = [Vector((math.cos(math.pi*i/k)*r*.98, 0 if up else -math.sin(math.pi*i/k)*r*.9, h*.9+(math.sin(math.pi*i/k)*r*1.15 if up else .01))) for i in range(k+1)]
            cord(mb, arc, .011, CC_IRON)
# Il guscio segue il fusto vero dei cedri colonna (a e b: il gioco ne pianta uno dei due, stesso punto e stessa rotazione).
CC_TREES = []
def cc_trees():
    """BVH della corteccia dei due cedri colonna, letta dai loro GLB (LOD0)."""
    if not CC_TREES:
        from mathutils.bvhtree import BVHTree
        for k in 'ab':
            b = open(f"{HERE}/../../../assets/art/3d/environments/trees/tree_cedar_column_{k}_LOD0.glb", "rb").read(); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20+n]); blob = b[28+n:]
            def acc(i, fmt, width):
                a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; o = v.get("byteOffset", 0)+a.get("byteOffset", 0); size = struct.calcsize("<"+fmt*width); step = v.get("byteStride", size)
                return [struct.unpack_from("<"+fmt*width, blob, o+q*step) for q in range(a["count"])]
            V, F = [], []
            for prim in j["meshes"][0]["primitives"]:
                if j["materials"][prim["material"]]["name"] != "bark": continue
                off = len(V); V += [Vector((x, -z, y)) for x, y, z in acc(prim["attributes"]["POSITION"], "f", 3)]
                ids = [q[0] for q in acc(prim["indices"], {5121: "B", 5123: "H", 5125: "I"}[j["accessors"][prim["indices"]]["componentType"]], 1)]
                F += [[off+q for q in ids[i:i+3]] for i in range(0, len(ids), 3)]
            CC_TREES.append(BVHTree.FromPolygons(V, F))
    return CC_TREES
CC_ENV = {}
def cc_env(a, z):
    """(raggio del fusto piu' magro, del piu' grosso) all'angolo a e alla quota z, lisciati sui due angoli vicini."""
    key = (round(a, 3), round(z, 3))
    if key not in CC_ENV:
        out = []
        for t in cc_trees():
            got = []
            for da in (-.06, 0, .06):
                d = Vector((math.cos(a+da), math.sin(a+da), 0)); hit = t.ray_cast(d*8+Vector((0, 0, z)), -d); got.append(math.hypot(hit[0].x, hit[0].y) if hit[0] else .9)
            out.append(max(got[1], sum(got)/3))
        CC_ENV[key] = (min(out), max(out))
    return CC_ENV[key]
def cc_resin_r(a, z):
    """Raggio del guscio: appena fuori dal fusto, con solchi verticali; dove un albero sporge di molto (una radice) la lascia uscire."""
    lo, hi = cc_env(a, z); g = abs(math.sin(a*13+1.7*n3((math.cos(a)*2, math.sin(a)*2, z*.55), 1.3)+.35*math.sin(z*1.7)))
    front = max(0, -math.sin(a)-.7)/.3                                                             # dove si incide la corteccia e' piu' piana
    return min(hi, lo+.15)+.040-.030*(1-min(1, g*1.6))*(1-.8*min(1, front))
def cc_on(a, z): r = cc_resin_r(a, z); return Vector((math.cos(a)*r, math.sin(a)*r, z))
def cc_on_n(a, z): p = cc_on(a, z); return (cc_on(a+.03, z)-p).cross(cc_on(a, z+.03)-p).normalized()
def cc_front(x, z):
    """Punto della corteccia sul davanti alla coordinata x."""
    a = -math.pi/2
    for _ in range(4): a = -math.acos(max(-.95, min(.95, x/cc_resin_r(a, z))))
    return a
CC_GROUND_BUCKETS = ((.80, -1.72, .19, .36), (1.24, -1.42, .17, .32), (1.18, -1.90, .15, .28), (-1.10, -1.52, .16, .30))
# ---- corteccia uguale a quella dell'albero: stessa texture e stesso passo (4 giri attorno al fusto, 3,4 m in altezza)
CC_BARK_MAT = "M_cedar_treebark"
def cc_bark_add(mb, vs, F, ks, smooth=True):
    """Facce di corteccia: UV come make_conifer.py, tinta dei vertici = sola ombra e muschio al piede."""
    slot = next((i for i, m in enumerate(MATS) if m.name == CC_BARK_MAT), None)
    if slot is None:
        m = bpy.data.materials.new(CC_BARK_MAT); m.use_nodes = True; MATS.append(m); slot = len(MATS)-1
    ang = [math.atan2(v.y, v.x) for v in vs]; ang = [a+6.2831853 if a > math.pi/2 else a for a in ang]   # taglio dietro, dove il guscio non arriva
    uvs = [(a/6.2831853*4, v.z/3.4) for a, v in zip(ang, vs)]
    cs = []
    for v, k in zip(vs, ks):
        moss = min(1, max(0, (1.25-v.z)/.9))*min(1, max(0, .35+1.6*n3((v.x*2.3, v.y*2.3, v.z*2.3), 1.)))
        cs.append((k*(1-.32*moss), k*(1-.08*moss), k*(1-.45*moss)))
    f0 = len(mb.f); o = getattr(mb, 't', None); mb.t = None; mb.add(vs, F, [(0, 0)]*len(vs), cs, smooth=smooth and C.lod < 2); mb.t = o
    for fi, f in zip(range(f0, len(mb.f)), F): mb.uv[fi] = [uvs[i] for i in f]; mb.m[fi] = slot
_cc_cs_inject = cs_inject
def cs_inject(path, out_root):
    """Oltre alle superfici condivise, collega la corteccia del fusto (gli stessi file dei cedri, senza copie)."""
    _cc_cs_inject(path, out_root)
    b = open(path, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20+n])
    found = [m for m in j.get("materials", []) if m["name"] == CC_BARK_MAT]
    if not found: return
    images, textures = j.setdefault("images", []), j.setdefault("textures", []); j.setdefault("samplers", [{}])
    def tex(name):
        images.append({"mimeType": "image/png", "name": name, "uri": "../../trees/textures/%s.png" % name}); textures.append({"sampler": 0, "source": len(images)-1}); return {"index": len(textures)-1}
    for m in found:
        m["name"] = "M_surface_treebark"                                                          # col prefisso delle superfici il gioco le da' il contorno
        m["pbrMetallicRoughness"] = {"baseColorTexture": tex("tree_cedar_bark"), "roughnessFactor": 1.0, "metallicFactor": 0.0}; m["normalTexture"] = tex("tree_cedar_bark_normal")
    t = json.dumps(j, separators=(",", ":")).encode(); t += b" "*(-len(t) % 4); rest = b[20+n:]
    open(path, "wb").write(b[:8]+struct.pack("<II", 20+len(t)+len(rest), len(t))+b[16:20]+t+rest)
CC_PEAKS = ((-.93, .35, .10), (-.72, .80, .13), (-.47, .40, .10), (-.22, .95, .15), (.04, .45, .10), (.27, .75, .13), (.52, .35, .09), (.74, .85, .14), (.95, .30, .09))   # lingue in alto: posizione, altezza, mezza larghezza
def cc_sleeve(mb, R):
    """Guscio davanti al fusto: bordi frastagliati che si infilano sotto la corteccia dell'albero."""
    n, m = L3(72, 40, 18), L3(32, 18, 9); vs, ks = [], []; sm = lambda t: (lambda t: t*t*(3-2*t))(min(1, max(0, t)))
    for j in range(m+1):
        for i in range(n+1):
            s_ = -1+2*i/n
            top = 2.85-.55*s_*s_+max(0, max(h*(1-abs(s_-c)/w) for c, h, w in CC_PEAKS))
            bot = .28+.30*abs(math.sin(s_*11.3+.6))**3+.12*s_*s_
            z = lerp(bot, top, j/m); lim = math.radians(96)+.20*n3((z*2.6, 3.1 if s_ > 0 else 8.7, 0), 1.)
            a = -math.pi/2+s_*lim; lo = cc_env(a, z)[0]
            w = min(sm((top-z)/.42), sm((z-bot)/.30), sm((1-abs(s_))/.20))
            r = lerp(lo-.07, cc_resin_r(a, z), w); vs.append(Vector((math.cos(a)*r, math.sin(a)*r, z)))
            ks.append(.82+.18*w)
    cc_bark_add(mb, vs, [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(m) for i in range(n)], ks)
def cc_tongue(mb, da, z0, z1, width, bend=.0):
    """Lingua di corteccia: listello a dorso rilevato che parte dal guscio e muore a filo del fusto."""
    k = L3(8, 5, 3); vs, ks = [], []
    for i in range(k+1):
        t = i/k; z = lerp(z0, z1, t); a = -math.pi/2+da+bend*t*t; lo, hi = cc_env(a, z); base = min(hi, lo+.15)
        r = base+.050 if t < .7 else lerp(base+.050, lo-.02, (t-.7)/.3); half = width/2*(1-t**1.6)+.004
        for q, up in ((-1, -.045), (0, .022), (1, -.045)):
            aa = a+q*half/r; rr = r+up; vs.append(Vector((math.cos(aa)*rr, math.sin(aa)*rr, z))); ks.append(1.08 if q == 0 else .72)
    F = []
    for i in range(k):
        for q in (0, 1): b_ = 3*i+q; F.append((b_, b_+1, b_+4, b_+3))
    cc_bark_add(mb, vs, F, ks, smooth=False)
def forest_resin_cedar(R):
    """Piede di un cedro rosso vivo inciso a V, con canalette, colate, secchi appesi e secchi pieni a terra; la corteccia e' quella dell'albero che sta nello stesso punto."""
    mb = MB(); cc_sleeve(mb, R)
    for da, z0, z1, wd, bend in ((-1.28, 2.0, 3.05, .17, .05), (-.98, 2.5, 3.85, .20, -.04), (-.66, 2.45, 3.30, .16, .05), (-.30, 2.75, 4.20, .22, -.03),
                                 (.08, 2.70, 3.55, .15, .04), (.40, 2.65, 3.95, .20, .03), (.78, 2.45, 3.45, .16, -.05), (1.10, 2.15, 3.55, .19, .03), (1.36, 1.7, 2.75, .15, -.04)):
        cc_tongue(mb, da, z0, z1, wd, bend)
    for da, z0, z1, wd in ((-1.52, 1.5, .75, .13), (1.55, 1.9, .9, .13), (-1.45, 2.3, 2.9, .10), (1.48, 1.0, 1.7, .11)): cc_tongue(mb, da, z0, z1, wd)   # sfilacci sui fianchi
    # incisioni: tre V una dentro l'altra, con il solco chiaro e il canale centrale
    for q, (z0, half, rise) in enumerate(((1.32, .50, .52), (1.72, .46, .50), (2.12, .38, .44))):
        for sg in (-1, 1):
            k = L3(9, 5, 3); xs = [sg*half*i/k for i in range(k+1)]; P_ = [cc_front(x, z0+rise*abs(x)/half) for x in xs]; Z_ = [z0+rise*abs(x)/half for x in xs]
            pts = [cc_on(a, z) for a, z in zip(P_, Z_)]; ns = [cc_on_n(a, z) for a, z in zip(P_, Z_)]
            cc_strip(mb, pts, ns, [.17-.08*i/k for i in range(k+1)], '#E9B26C', .045, 1.1)
            cc_strip(mb, pts, ns, [.09-.05*i/k for i in range(k+1)], '#4A2012', .058)
            with surf(mb, 'resin'): cc_strip(mb, [p+Vector((0, 0, -.005)) for p in pts], ns, [.036-.022*i/k for i in range(k+1)], '#FFF0D0', .068, 1.2)
    k = L3(10, 6, 3); Z_ = [.92+.62*i/k for i in range(k+1)]; pts = [cc_on(cc_front(0, z), z) for z in Z_]; ns = [cc_on_n(cc_front(0, z), z) for z in Z_]
    cc_strip(mb, pts, ns, .07, '#C98A4C', .04)
    with surf(mb, 'resin'):
        cc_strip(mb, pts, ns, .046, '#FFF0D0', .068, 1.25)
        for x, z0, z1, wd in ((-.50, 1.84, 1.30, .05), (.46, 2.22, 1.80, .042), (-.20, 1.52, 1.12, .036), (.28, 1.62, 1.18, .046), (.36, 2.46, 2.20, .03)):   # colate dai bordi delle V
            kk = L3(6, 4, 2); Z_ = [lerp(z0, z1, i/kk) for i in range(kk+1)]; A_ = [cc_front(x+.012*math.sin(i*2.1), z) for i, z in enumerate(Z_)]
            cc_strip(mb, [cc_on(a, z) for a, z in zip(A_, Z_)], [cc_on_n(a, z) for a, z in zip(A_, Z_)], [wd*(.45+.55*i/kk) if i < kk else wd*.5 for i in range(kk+1)], '#FFF0D0', .058, 1.15)
    # beccuccio, colata e secchio sotto il canale
    p = cc_on(cc_front(0, .94), .94)
    with tint(mb, CC_PALE): plank(mb, R, (0, p.y-.09, .93), (.11, .24, .035), Matrix.Rotation(.28, 4, 'X'), long=1)
    with surf(mb, 'resin'): cord(mb, [Vector((0, p.y-.20, .89)), Vector((0, p.y-.215, .74)), Vector((0, p.y-.215, .60))], .022, '#FFF0D0')
    cc_bucket(mb, R, 0, p.y-.22, .28, .22, .40)
    cord(mb, [Vector((-.21, p.y-.22, .63)), Vector((-.10, p.y-.14, .90)), Vector((0, p.y-.01, 1.02))], .012, CC_IRON)
    for x, z, r in ((-.62, 1.60, .13), (.58, 1.50, .12), (.50, 2.16, .10), (-.46, 2.36, .095)):   # secchi appesi ai chiodi
        a = cc_front(x, z+.3); p = cc_on(a, z+.34); nr = cc_on_n(a, z+.34); nr.z = 0; nr.normalize(); c = cc_on(cc_front(x, z), z)+nr*(r*.95+.02)
        cc_beam(mb, R, p-nr*.08, p+nr*.09, .022, CC_DARK, seg=1); cc_bucket(mb, R, c.x, c.y, z, r, r*1.9, handle=False)
        for sg in (-1, 1): cord(mb, [Vector((c.x+sg*r*.96, c.y, z+r*1.75)), p+nr*.06], .009, CC_IRON)
        with tint(mb, CC_PALE): plank(mb, R, c+Vector((0, 0, r*1.9+.07))-nr*r*.7, (.07, .20, .025), Matrix.Rotation(math.atan2(nr.y, nr.x)+1.5708, 4, 'Z') @ Matrix.Rotation(-.35, 4, 'X'), long=1)
    for x, y, r, h in CC_GROUND_BUCKETS: cc_bucket(mb, R, x, y, 0, r, h)
    for _ in range(L3(90, 30, 8)):                                                                 # scaglie di corteccia a terra
        a = R.uniform(3.4, 6.0); q = R.uniform(1.6, 2.2); cc_flake(mb, R, math.cos(a)*q, math.sin(a)*q, R.uniform(0, .025), R.uniform(.1, .22), R.choice(('#A04A28', '#B85C30', '#7E3820')))
    for i in range(L3(16, 10, 6)):
        a = R.uniform(0, 6.28); z = R.uniform(.05, .7) if i % 3 else R.uniform(.02, .2)
        if 4.1 < a < 5.3: continue
        r = cc_env(a, z)[0]; p = Vector((math.cos(a)*r, math.sin(a)*r, z)); cushion(mb, R, p, R.uniform(.08, .17), R.choice(('#5F6E2E', '#6E7C34', '#56682C')))
    for x, y, s_ in ((-1.45, -.75, .6), (1.6, -.45, .55), (-1.3, 1.1, .5)): fern(mb, R, x, y, 0, s_)
    for _ in range(L3(40, 24, 10)):
        a = R.uniform(0, 6.28); q = R.uniform(1.6, 2.1)
        if 4.3 < a < 5.1: continue
        blade(mb, R, (math.cos(a)*q, math.sin(a)*q, -.02), R.uniform(.1, .26), L3(.022, .045, .1), R.uniform(.3, .8), R.uniform(0, 6.28), R.choice((0, 1, 3)), .65)
    b = [((-.95, -.45, 0), (.95, .45, 4.0)), ((-.72, -.82, 0), (.72, -.45, 4.0)), ((-.72, .45, 0), (.72, .82, 4.0)), ((-.26, -1.36, 0), (.26, -.95, .7))]
    b += [((x-r, y-r, 0), (x+r, y+r, h)) for x, y, r, h in CC_GROUND_BUCKETS]
    return mb, b
def forest_resin_buckets(R):
    """Secchi di resina, mestolo e carretto a mano."""
    mb = MB()
    for x, y, r, h in ((-.82, -.42, .19, .36), (-.44, -.55, .20, .39), (-.62, -.10, .16, .30), (-.08, -.40, .15, .29)): cc_bucket(mb, R, x, y, 0, r, h)
    cc_bucket(mb, R, -1.05, .02, 0, .17, .33, full=False, up=False)
    # mestolo appoggiato nel secchio grande
    cc_beam(mb, R, (-.44, -.55, .36), (-.20, -.66, .80), .018, '#A86A34', seg=1)
    with tint(mb, '#8A5228'), put(mb, -.45, -.55, .33): lathe(mb, [(0, 0, .6), (.055, .012, .8), (.072, .05, 1.), (.062, .055, .6)], PLASTER, n=L3(10, 7, 5))
    # carretto a mano
    cx, cy = .62, .12
    with tint(mb, '#8E5430'):
        for i in range(4): plank(mb, R, (cx, cy-.27+.18*i, .40), (.92, .17, .045), bev=.008)
        for sg in (-1, 1):
            for z in (.49, .60): plank(mb, R, (cx, cy+sg*.37, z), (.92, .035, .085), bev=.008)
        for x in (-.46, .46): plank(mb, R, (cx+x, cy, .53), (.035, .74, .21), long=1, bev=.008)
    with tint(mb, CC_DARK):
        for x in (-.45, .45):
            for sg in (-1, 1): plank(mb, R, (cx+x, cy+sg*.38, .50), (.065, .065, .30), long=2)
        for sg in (-1, 1):
            log(mb, R, (cx-.50, cy+sg*.30, .34), (cx+.52, cy+sg*.30, .36), .035, wob=.05, seg=1)
            log(mb, R, (cx+.48, cy+sg*.30, .36), (cx+1.05, cy+sg*.26, .60), .032, wob=.05, seg=1)
            log(mb, R, (cx+.40, cy+sg*.30, .34), (cx+.46, cy+sg*.32, -.02), .03, wob=.05, seg=1)
        log(mb, R, (cx-.08, cy-.48, .28), (cx-.08, cy+.48, .28), .032, wob=0, seg=1)
    for sg in (-1, 1):
        with put(mb, cx-.08, cy+sg*.45, .28):
            with tint(mb, '#7A4626'): wheel(mb, R, .25, .06)
            with tint(mb, CC_IRON), put(mb, 0, sg*-.03 if sg > 0 else -.03, 0, 0, 90): lathe(mb, [(.305, 0, .8), (.32, .03, 1.1), (.305, .065, .8)], PLASTER, n=L3(18, 12, 8))
    for x, y in ((.40, .00), (.78, .25)): cc_bucket(mb, R, x, y, .42, .15, .28)
    for _ in range(L3(30, 10, 4)):
        with tint(mb, R.choice((CC_PALE, '#C9884C', '#A0602E'))): plank(mb, R, (R.uniform(-.9, .2), R.uniform(-.8, .0), .012), (R.uniform(.06, .14), .035, .016), Matrix.Rotation(R.uniform(0, 3), 4, 'Z'), bev=.003)
    for x, y in ((-1.2, .2), (-.5, .2), (1.3, .5), (.1, .6), (-.9, -.7)):
        for _ in range(L3(10, 4, 2)): blade(mb, R, (x+R.gauss(0, .08), y+R.gauss(0, .08), -.02), R.uniform(.08, .2), L3(.02, .045, .1), R.uniform(.3, .8), R.uniform(0, 6.28), R.choice((0, 1)), .65)
    return mb, [((-1.25, -.75, 0), (.08, .18, .38)), ((.14, -.36, 0), (1.12, .60, .66))]
BARE.update(('forest_charcoal_kiln', 'forest_charcoal_kiln_b', 'forest_coal_pit', 'forest_collier_hut', 'forest_whetting_bench', 'forest_resin_cedar', 'forest_resin_buckets'))     # l'erba ai piedi e' gia' messa a mano
CHARCOAL = {f.__name__: f for f in (forest_charcoal_kiln, forest_charcoal_kiln_b, forest_coal_pit, forest_collier_hut, forest_whetting_bench, forest_resin_cedar, forest_resin_buckets)}
