# ---------- Cedar Deep, tavola concept 103: la chiusa di tronchi (forest_log_weir) alleggerita a pari sagoma, ingombro e collisione.
# Da eseguire dopo cedar_flora.py (e dopo story_props.py, che crea BARE) nello stesso namespace: ridefinisce il pezzo e tiene il suo seme.
# Erba e felci sono lamine opache nella superficie delle foglie; resta un solo filo nella superficie dell'erba con alpha (build.py la richiede).
WL_STONE = ('#6E706C', '#62655F', '#7B7A72', '#696B6A', '#75736B')                                 # la pietra del torrente, non un'ardesia blu
def wl_log(mb, R, p0, p1, r0, r1, col):
    """Come bark_log, ma con i lati scelti per un tronco sottile."""
    p0, p1 = Vector(p0), Vector(p1); ax = p1-p0; L = ax.length; ax.normalize(); sx = ax.cross(Vector((0, 0, 1))).normalized(); sy = sx.cross(ax)
    n = L3(16, 8, 6); m = L3(5, 2, 1); sd = R.uniform(0, 90); ph = R.uniform(0, 6.28); bk, ct = hx(col), hx(CUT); o = getattr(mb, 't', None); mb.t = None; V, cs, us = [], [], []
    for j in range(m+1):
        t = j/m; c = p0+ax*(L*t)
        for i in range(n+1):
            a = 6.2832*(i % n)/n; g = min(1, abs(math.sin(a*3.5+ph+1.9*n3((L*t*.7, math.cos(a)*2.6, math.sin(a)*2.6+sd), 1.5)))*1.35)
            q = lerp(r0, r1, t)*(1+(.062*(g-1) if C.lod < 2 else 0)+.05*n3((math.cos(a)*2, math.sin(a)*2, L*t*.6+sd), 1.4))
            V.append(c+sx*math.cos(a)*q+sy*math.sin(a)*q); cs.append(tuple(max(.05, .30+.72*g)*z for z in bk)); us.append(uv(CLEAN, tri_wave(j*.4), tri_wave(2*i/n)))
    mb.add(V, [(j*(n+1)+i, (j+1)*(n+1)+i, (j+1)*(n+1)+i+1, j*(n+1)+i+1) for j in range(m) for i in range(n)], us, cs)
    for e in (0, 1):                                                                                 # teste segate
        rg = V[e*m*(n+1):e*m*(n+1)+n]; ctr = (p1 if e else p0)+ax*(.03 if e else -.03)*r0; er = ENDS[0]
        rr = [ctr+(p-ctr)*.82 for p in rg]; U = lambda k: [uv(er, .5+k*math.cos(6.2832*i/n), .5+k*math.sin(6.2832*i/n)) for i in range(n)]
        F = [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]+[(n+i, n+(i+1) % n, 2*n) for i in range(n)]; F = [f[::-1] for f in F] if e else F
        mb.add(rg+rr+[ctr], F, U(.48)+U(.40)+[uv(er, .5, .5)], [tuple(.55*z for z in bk)]*n+[(.95*ct[0]/max(ct), .90*ct[1]/max(ct), .84*ct[2]/max(ct))]*n+[(1.05, 1., .9)], smooth=False)
    mb.t = o
def wl_post(mb, R, x, y, z0, z1, r):
    """Palo: sette lati, testa smussata e chiara."""
    k = C.log_n; C.log_n = L3(7, 5, 3)
    with tint(mb, FL_WOOD): log(mb, st_sub(R), (x, y, z0), (x+R.gauss(0, .015), y+R.gauss(0, .015), z1), r*1.05, r*.95, ends=(0, 1), seg=1)
    C.log_n = k
    if C.lod < 2: fl_tri(mb, [(x+math.cos(a)*r*.8, y+math.sin(a)*r*.8, z1+.016) for a in (6.2832*i/L3(7, 5, 3) for i in range(L3(7, 5, 3)))], '#E0A868')   # testa chiara
def wl_rope(mb, pts, r=.03):
    with st_lod(1): st_rope(mb, pts, r)
def wl_lash(mb, x, y, z, r):
    """Due giri in un solo canapo a spirale."""
    if C.lod < 2: wl_rope(mb, [Vector((x+math.cos(a)*r, y+math.sin(a)*r, z-.05+.10*a/12.57)) for a in (12.566*j/L3(12, 8, 8) for j in range(L3(13, 9, 9)))], .034)
def wl_moss(mb, R, p, r, h):
    """Cuscino di muschio con meno spicchi e meno zolle."""
    p = Vector(p); n, m = L3(9, 7, 5), L3(3, 2, 1); sd = R.uniform(0, 90); V, cs, us = [p+Vector((0, 0, h))], [fl_col(ST_MOSS[2])], [uv(S_PAINT[0], .5, .5)]
    def at(a, t):
        k = 1+.22*n3((math.cos(a)*1.7, math.sin(a)*1.7, sd+t), 1.); z = h*math.cos(t*1.45)*(1+.3*n3((math.cos(a)*2.5*t, math.sin(a)*2.5*t, sd+4), 1.)) if t < 1 else (-.03 if C.lod < 2 else h*.45)
        return p+Vector((math.cos(a)*r*t*k, math.sin(a)*r*t*k, z))
    for j in range(1, m+1):
        for i in range(n):
            t = j/m; q = at(6.2832*i/n, t); V.append(q); g = min(1, max(0, 1-t*.8+.5*n3((q.x*4, q.y*4, q.z*4), 1., sd)))
            cs.append(fl_col(ST_MOSS[0], .9+.3*g) if g < .35 else fl_col(ST_MOSS[1], .8+.4*g) if g < .75 else fl_col(ST_MOSS[2], .85)); us.append(uv(S_PAINT[0], tri_wave(q.x*.9), tri_wave(q.y*.9)))
    o = getattr(mb, 't', None); mb.t = None
    mb.add(V, [(0, 1+i, 1+(i+1) % n) for i in range(n)]+[(1+(j-1)*n+i, 1+j*n+i, 1+j*n+(i+1) % n, 1+(j-1)*n+(i+1) % n) for j in range(1, m) for i in range(n)], us, cs); mb.t = o
    for _ in range(L3(int(40*r*r*1.6)+2, 0, 0)):
        a, t = R.uniform(0, 6.28), math.sqrt(R.random())*.95; q = at(a, t); nn = Vector((q.x-p.x, q.y-p.y, h*.8*(1-t*t)+.15)).normalized()
        st_clump(mb, R, q-nn*.01, nn, R.uniform(.045, .08), R.choice(ST_MOSS[1:]), h=.55)
def wl_cob(mb, R, p, s, col):
    """Ciottolo basso: cupola di pochi spicchi, il fondo e' nel terreno."""
    n = L3(7, 5, 4); a0 = R.uniform(0, 6.3); c = Vector(p); b = hx(col); tile = S_PAINT[R.randrange(len(S_PAINT))]; V = [c+Vector((0, 0, s[2]*.55))]; cs = [tuple(min(1, q*1.15) for q in b)]; us = [uv(tile, .5, .5)]
    for t, z, k in ((.72, .38, 1.0), (1.0, -.15, .55)):
        for i in range(n):
            a = a0+6.2832*i/n; w = t*R.uniform(.85, 1.15); V.append(c+Vector((math.cos(a)*s[0]*.56*w, math.sin(a)*s[1]*.56*w, s[2]*z))); cs.append(tuple(q*k for q in b)); us.append(uv(tile, .5+.42*t*math.cos(a), .5+.42*t*math.sin(a)))
    o = getattr(mb, 't', None); mb.t = None
    mb.add(V, [(0, 1+i, 1+(i+1) % n) for i in range(n)]+[(1+i, 1+n+i, 1+n+(i+1) % n, 1+(i+1) % n) for i in range(n)], us, cs, smooth=False); mb.t = o
def wl_wall(mb, R, x0, x1, y0, y1, z, moss=.7, row=.42, wd=.75):
    """Come fl_wall; il muschio solo sul corso di cima e, da lontano, un solo corso di conci lunghi."""
    a, b = Vector((x0, y0, 0)), Vector((x1, y1, 0)); L = (b-a).length; d = (b-a)/L; ang = math.degrees(math.atan2(d.y, d.x)); h = -.12; lv = 0
    if C.lod == 2: row, wd = z+.12, wd*1.7
    elif C.lod == 1: wd *= 1.2
    while h < z-.08:
        hh = min(row, z-h); u = -(lv % 2)*wd*.4; top = h+hh >= z-.05
        while u < L-.1:
            w = wd*R.uniform(.75, 1.25); a0, a1 = max(0, u), min(L, u+w)
            if a1-a0 > .15:
                p = a+d*((a0+a1)/2); st_rock(mb, R, (p.x+R.uniform(-.05, .05), p.y+R.uniform(-.05, .05), h), (a1-a0+.04, R.uniform(.55, .72), hh+.04), rz=ang+R.uniform(-4, 4), col=R.choice(WL_STONE), moss=moss if top and C.lod == 0 else (.15 if top and C.lod == 1 else 0), cuts=L3(2, 1, 0), depth=(.03, .1), rough=0)
            u += w
        h += hh; lv += 1
def wl_grass(mb, R, x, y, s=1., z=0.):
    """Ciuffo di lame opache: stessa altezza e apertura dell'erba, senza trasparenze."""
    for _ in range(L3(9, 5, 3)):
        p = Vector((x+R.gauss(0, .08), y+R.gauss(0, .08), z-.03)); h = R.uniform(.2, .4)*s; a = R.uniform(0, 6.28); d = Vector((math.cos(a), math.sin(a), 0)); w = Vector((-d.y, d.x, 0))*L3(.022, .033, .05); t = p+d*h*R.uniform(.25, .7)+Vector((0, 0, h))
        fl_tri(mb, [p-w, p+w, t], R.choice(FL_LEAF[1:]), shades=(.6, .6, 1.2))
def wl_fern(mb, R, x, y, z, s):
    """Felce di lamine opache: fronde ad arco a punte alterne."""
    if C.lod == 2: k, m = 4, 1
    else: k, m = L3(7, 5, 4), L3(5, 2, 1)
    for i in range(k):
        a = 6.28*i/k+R.uniform(-.3, .3); d = Vector((math.cos(a), math.sin(a), 0)); w = Vector((-d.y, d.x, 0)); l = s*R.uniform(.75, 1.15); col = R.choice(FL_LEAF[1:3])
        P_ = [Vector((x, y, z))+d*l*t+Vector((0, 0, l*(1.1*t-.95*t*t))) for t in (j/m for j in range(m+1))]
        for j in range(m):
            q = l*(.27 if m > 1 else .2)*(1-.4*j/m); b, c = P_[j], P_[j+1]
            fl_tri(mb, [b, b.lerp(c, .4)+w*q-Vector((0, 0, q*.35)), c, b.lerp(c, .4)-w*q-Vector((0, 0, q*.35))], col, shades=(.65, 1.0, 1.15, .85))
def forest_log_weir(R):
    """Chiusa di tronchi legati: lunga 7,3 m in X con il bacino cinto di pietre, alta 1,05, stramazzo largo 1,4 al centro (soglia a z = 0,68). Monte = +Y (pelo a z = 0,8), valle = -Y."""
    mb = MB(); rg = st_sub(R); ST_CFG.update(dens=1.6, cap=3, drapes=0, leaf=0.); r = .175
    for i in range(3):
        z = r*(1.9*i+.85)
        spans = ((-2.75, 2.75),) if i < 2 else ((-2.75, -.68), (.68, 2.75))
        for x0, x1 in spans: wl_log(mb, R, (x0+rg.uniform(-.08, .08), rg.uniform(-.02, .02), z), (x1+rg.uniform(-.08, .08), rg.uniform(-.02, .02), z), r*rg.uniform(.98, 1.08), r, rg.choice(('#8A4A2C', '#9A5632')))
    wl_log(mb, R, (-2.7, .28, r), (2.7, .28, r), r, r, '#7A4228')                                    # secondo corso a monte
    for x in (-1.95, -.88, .88, 1.95):                                                            # pali a valle e a monte, con le fasce di canapo
        h = 1.35 if abs(x) > 1.5 else 1.17
        wl_post(mb, R, x, -.27, -.3, h, .095); wl_post(mb, R, x, .29, -.3, h-.06, .095)
        for k in (-.05, .05) if C.lod < 2 else (0,): wl_rope(mb, [(x+k, -.4, .1), (x+k, -.38, .6), (x+k, -.36, 1.02), (x+k, 0, 1.06), (x+k, .36, 1.0)] if C.lod == 0 else [(x+k, -.4, .1), (x+k, -.36, 1.02), (x+k, .36, 1.0)], .024 if C.lod < 2 else .06)
        if C.lod == 0 or (C.lod == 1 and abs(x) > 1.5):
            wl_rope(mb, [(x-.13, -.41, .42), (x+.13, -.41, .68)], .026); wl_rope(mb, [(x+.13, -.41, .42), (x-.13, -.41, .68)], .026)
        wl_lash(mb, x, -.27, h-.27, .12)
    for x in (-.62, .62):
        k = C.log_n; C.log_n = L3(7, 5, 3); fl_wood(mb, R, (x, -.24, .66), (x, .34, .72), .07, seg=1); C.log_n = k
    for sg in (-1, 1):                                                                            # spalle di pietra e orlo del bacino a monte
        wl_wall(mb, R, sg*2.7, sg*3.6, -.42, -.42, .8, moss=.8, row=.4, wd=.55); wl_wall(mb, R, sg*2.7, sg*3.65, .25, .35, 1.1, moss=.8, row=.45, wd=.55)
        wl_wall(mb, R, sg*3.3, sg*3.05, .65, 2.4, .95, moss=.85, row=.42, wd=.65)
        for x, y, z in ((3.05, -.4, .78), (3.3, .32, 1.08), (3.2, 1.3, .93), (3.05, 2.2, .9)): wl_moss(mb, R, (sg*x, y, z), .36, .16)
        for p, s, a in (((sg*3.65, -.95, -.12), (.7, .65, .45), sg*20), ((sg*2.7, -.85, -.12), (.6, .5, .35), sg*55)):
            st_rock(mb, R, p, s, rz=a, col=R.choice(WL_STONE), moss=.6 if C.lod < 2 else 0, cuts=L3(4, 2, 0), rough=0)
    for _ in range(L3(16, 8, 4)):
        q = R.uniform(.12, .3); wl_cob(mb, R, (R.uniform(-2.0, 2.0), R.uniform(-1.4, -.6), -.03), (q*1.3, q, q*.45), R.choice(('#5A6070', '#74706A', '#8A7A62', '#6A7448')))
    for x in (-2.45, -1.4, 1.4, 2.45): wl_moss(mb, R, (x, .02, r*5.45), .24, .08)
    S = st_sub(R)
    for x, y, z, s in ((-3.2, -1.1, 0, .55), (3.1, -1.0, 0, .5), (-3.9, .9, 0, .6), (3.85, 1.6, 0, .55)): wl_fern(mb, S, x, y, z, s)
    for x, y in ((-3.9, -.6), (-2.6, -1.15), (2.7, -1.2), (3.9, -.3), (3.75, .9), (-3.7, 1.9)): wl_grass(mb, S, x, y)
    blade(mb, S, (-2.6, -1.15, -.03), .25, L3(.03, .055, .12), .5, 1.0, 1, .55)                      # l'unico filo con alpha
    return mb, [((-2.7, -.4, -.3), (-.68, .45, 1.1)), ((.68, -.4, -.3), (2.7, .45, 1.1)), ((-.68, -.3, -.3), (.68, .35, .68)), ((-3.7, -.75, -.3), (-2.7, .65, 1.1)), ((2.7, -.75, -.3), (3.7, .65, 1.1)),
                ((-3.6, .65, -.3), (-2.75, 2.45, .95)), ((2.75, .65, -.3), (3.6, 2.45, .95))]
FLORA['forest_log_weir'] = ALL['forest_log_weir'] = fl_piece(forest_log_weir, 7300+17*23)          # stesso seme del pezzo di cedar_flora.py
BARE.add('forest_log_weir')                                                                        # niente erba ai piedi: i ciuffi sono gia' nel pezzo
