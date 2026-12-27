# ---------- erbolaria con sorgente di Cedar Deep (tavole estensione 4 e 5)
# Fronte verso -Y, origine al centro a terra, metri, protagonista di riferimento 1,70 m. Prefisso hb_ per non pestare gli altri moduli.
HERBALIST = {}
HB_WOOD, HB_DARK, HB_PALE, HB_PLASTER = '#99562F', '#6A3A22', '#C98E52', '#D9B888'
HB_SHAKES, HB_LINING = ('#A04A22', '#B45C2A', '#8C3C1E', '#C26C30', '#A8542A'), '#5E2E1C'
HB_BLUE, HB_GOLD = '#2F6488', '#E0B04A'
HB_STONE = ('#788690', '#858F98', '#687682', '#8C969A', '#707E84')
HB_MOSS = ('#5F7A34', '#6E8A3C', '#4F6A2E', '#8A9A40')
HB_LEAF = ('#6E9A34', '#88AE40', '#4F7A2C', '#A2BC50')
HB_DRY = (('#7E9A3A', '#98AE48', '#647E2E'), ('#B0A23C', '#C8B650', '#8E8230'), ('#8FA84A', '#AEC060', '#728A36'), ('#5F8434', '#76983C', '#4A6A2A'))
HB_PURPLE = ('#7A5AA8', '#9472C0', '#66489A')
# ---------- primitive
HB_FAR = [False]                                   # acceso da casa, bottega e pozza: in LOD2 (oltre 45 m) la minuteria non si disegna
def hb_far():
    return HB_FAR[0] and C.lod == 2
def hb_leaves(mb, R, p, rad, k, cols, L=.11, w=.032, up=.5, q=1.):
    """Cespo di foglie a lancia attorno a p (rad = semiassi)."""
    n = L3(k, max(3, k*4//10), max(2, k//7)); g = L3(1, 1.5, 2.6); c = [hx(h) for h in cols]
    for _ in range(n):
        a = R.uniform(0, 6.28); d = math.sqrt(R.random()); o = Vector((math.cos(a)*rad[0]*d, math.sin(a)*rad[1]*d, rad[2]*R.random()*(1-.5*d)))
        e = Vector((math.cos(a)*(.4+d)+R.gauss(0, .3), math.sin(a)*(.4+d)+R.gauss(0, .3), up+R.gauss(0, .35)))
        lam(mb, Vector(p)+o, e, L*R.uniform(.7, 1.3)*g**.6, w*g, R.choice(c), q*R.uniform(.85, 1.15))
def hb_bunch(mb, R, x, y, z, L, cols):
    """Mazzo d'erbe appeso a testa in giu': cordino, legatura chiara e foglie a goccia."""
    cord(mb, [Vector((x, y, z+.03)), Vector((x, y, z-L*.22))], .009, CP_ROPE)
    with tint(mb, '#C9A868'): lathe(mb, [(.012, 0, .8), (.036, -.02, 1), (.040, -.075, 1.1), (.02, -.10, .8)], PLASTER, (x, y, z-L*.16), n=L3(8, 6, 4))
    for i in range(L3(62, 26, 9)):
        t = R.random(); r = .085*math.sin(math.pi*min(1, t*.82+.10)); a = R.uniform(0, 6.28); p = Vector((x+math.cos(a)*r*.45, y+math.sin(a)*r*.35, z-L*(.24+.48*t)))
        lam(mb, p, Vector((math.cos(a)*r*4, math.sin(a)*r*3, -1)), L*R.uniform(.22, .36), .024*L3(1, 1.5, 2.4), hx(R.choice(cols)), R.uniform(.8, 1.15))
def hb_jar(mb, R, x, y, z, r, h, col, cork=True):
    if hb_far(): return
    n = L3(6, 5, 4)
    with tint(mb, col): lathe(mb, [(0, 0, .5), (r*.8, 0, .7), (r, h*.4, 1.05), (r*.85, h*.72, 1.15), (r*.5, h*.82, .8), (r*.58, h*.9, 1.1), (0, h*.9, .5)], PLASTER, (x, y, z), n=n)
    if cork and C.lod < 2:
        with tint(mb, '#A87C4A'): lathe(mb, [(r*.42, h*.89, .8), (r*.40, h*1.04, 1), (0, h*1.05, 1)], PLASTER, (x, y, z), n=L3(6, 5, 4))
def hb_bottle(mb, R, x, y, z, s, col, cork=True):
    if hb_far(): return
    with tint(mb, col): lathe(mb, [(0, 0, .5), (.045*s, 0, .8), (.052*s, .06*s, 1.2), (.04*s, .11*s, 1.1), (.014*s, .14*s, .9), (.015*s, .20*s, 1.3), (0, .20*s, .8)], PLASTER, (x, y, z), n=L3(5, 5, 4))
    if C.lod == 0 and cork:
        with tint(mb, '#8A5A34'): lathe(mb, [(.017*s, .195*s, .8), (.016*s, .23*s, 1), (0, .232*s, 1)], PLASTER, (x, y, z), n=6)
HB_GLASSES = ('#5E8A6E', '#7AA0A8', '#B4763A', '#6E8A48', '#8A5A86', '#C9A060')
def hb_row(mb, R, x0, x1, y, z):
    """Fila di vasi e ampolle su un ripiano."""
    if hb_far(): return
    x = x0+.09
    while x < x1-.07:
        k = R.random()
        if k < .45: r = R.uniform(.055, .085); hb_jar(mb, R, x, y, z, r*1.12, R.uniform(.16, .27), R.choice(('#A8603A', '#C98A4A', '#5E7A68', '#8E4A30', '#D0AE7A')), R.random() < .4); x += r*2+.13
        elif k < .80: hb_bottle(mb, R, x, y, z, R.uniform(1., 1.35), R.choice(HB_GLASSES), False); x += .22
        else: hb_bowl(mb, x, y, z, .10, R.choice(('#8A5030', '#6E6A66')), None); x += .28
def hb_bowl(mb, x, y, z, r, col, fill=None):
    if hb_far(): return
    n = L3(8, 6, 5)
    with tint(mb, col): lathe(mb, [(0, 0, .5), (r*.6, 0, .6), (r*.98, r*.55, 1), (r*1.04, r*.66, 1.15), (r*.86, r*.66, .7), (0, r*.3, .45)], PLASTER, (x, y, z), n=n)
    if fill:
        with tint(mb, fill): lathe(mb, [(r*.84, r*.56, .9), (0, r*.66, 1.1)], PLASTER, (x, y, z), n=n)
def hb_mortar(mb, R, x, y, z, r, col='#8C8C86', pestle=True):
    if hb_far(): return
    n = L3(14, 9, 6)
    with tint(mb, col): lathe(mb, [(0, 0, .5), (r*.8, 0, .6), (r*.62, r*.18, .7), (r*.95, r*.55, .95), (r*1.06, r*1.15, 1.1), (r*1.1, r*1.28, 1.25), (r*.82, r*1.28, .8), (r*.66, r*.9, .5), (0, r*.72, .4)], PLASTER, (x, y, z), n=n)
    if pestle:
        a, b = Vector((x-r*.1, y, z+r*.85)), Vector((x+r*1.25, y-r*.35, z+r*2.05))
        with tint(mb, '#B07A44'): log(mb, R, a, b, r*.24, r*.13, wob=.06, seg=2)
def hb_book(mb, R, x, y, z, rz=0):
    """Libro aperto: coperta scura, due pagine gonfie con le righe."""
    if hb_far(): return
    with put(mb, x, y, z, rz):
        with tint(mb, '#5A2E22'): plank(mb, R, (0, 0, .012), (.46, .32, .024), bev=.004)
        for sg in (-1, 1):
            f = lambda u, v, sg=sg: Vector((sg*(.008+.205*u), -.14+.28*v, .028+.035*math.sin(math.pi*min(1, u*1.15))*.9))
            cp_cloth(mb, f, L3(5, 3, 2), 1, '#EEE0BC', out=sg)
            if C.lod == 0: cp_motif(mb, f, [q for i in range(5) for q in cp_stripe(.18, .86, .14+.16*i, .17+.16*i, 1)], '#7A5A40', out=sg, off=.003)
def hb_table(mb, R, x0, x1, y0, y1, z0, h, col=HB_WOOD, shelf=True):
    """Banco di assi su quattro gambe con il ripiano basso."""
    if hb_far():
        with tint(mb, col): hb_box(mb, R, ((x0+x1)/2, (y0+y1)/2, z0+h-.035), (x1-x0+.08, y1-y0, .07), 0)
        return
    with tint(mb, col):
        for i in range(3): plank(mb, R, ((x0+x1)/2, lerp(y0, y1, (i+.5)/3), z0+h-.035), (x1-x0+.08, (y1-y0)/3-.01, .07), bev=.012)
        for x in (x0+.07, x1-.07):
            for y in (y0+.07, y1-.07): plank(mb, R, (x, y, z0+(h-.07)/2), (.09, .09, h-.07), long=2)
            plank(mb, R, (x, (y0+y1)/2, z0+h-.12), (.06, y1-y0-.1, .09), long=1)
        for y in (y0+.07, y1-.07): plank(mb, R, ((x0+x1)/2, y, z0+h-.12), (x1-x0-.1, .05, .09))
        if shelf:
            for i in range(2): plank(mb, R, ((x0+x1)/2, lerp(y0+.05, y1-.05, (i+.5)/2), z0+.22), (x1-x0-.08, (y1-y0-.1)/2-.012, .045))
def hb_shelves(mb, R, x0, x1, y, z0, levels, d=.26):
    """Scaffale addossato a un muro (muro a y, ripiani verso -Y) con vasi e ampolle."""
    H = levels[-1]+.34
    with tint(mb, HB_DARK):
        for x in (x0, x1): plank(mb, R, (x, y-d/2, (z0+H)/2), (.06, d, H-z0), long=2)
    for z in levels+[H]:
        with tint(mb, HB_WOOD): plank(mb, R, ((x0+x1)/2, y-d/2, z), (x1-x0+.1, d+.02, .045))
    for z in levels: hb_row(mb, R, x0+.03, x1-.03, y-d/2, z+.022)
def hb_banner(mb, R, w, h, z_top=0.):
    """Stendardo azzurro a punta con la spiga d'oro, appeso al suo bastone; faccia verso -Y."""
    with tint(mb, HB_DARK): log(mb, R, (-w/2-.09, .0, .035), (w/2+.09, 0, .035), .025, .025, wob=.04, seg=1)
    f = lambda u, v: Vector((w*(u-.5)*(1-.04*math.sin(math.pi*v)), .016*math.sin(u*7+v*3)*(1-v), -(1-v)*(h-h*.17*abs(2*u-1))))
    cp_cloth(mb, f, L3(8, 4, 2), L3(8, 4, 2), HB_BLUE, hang=0.)
    cp_motif(mb, f, cp_stripe(.04, .11, .06, .97, 1)+cp_stripe(.89, .96, .06, .97, 1)+cp_stripe(.11, .89, .90, .96, 4), HB_GOLD, hang=0., sub=L3(3, 2, 1))
    leaf = lambda u, v, du, dv: [(u, v), (u+du*.45-.02, v+dv*.62), (u+du, v+dv), (u+du*.62+.02, v+dv*.32)]
    M = cp_stripe(.475, .525, .24, .70, 1)+[[(.5, .66), (.42, .74), (.5, .86), (.58, .74)]]
    for q, v in enumerate((.34, .47, .59)): M += [leaf(.50, v, -.27+.03*q, .12), leaf(.50, v, .27-.03*q, .12)]
    cp_motif(mb, f, M, HB_GOLD, off=.011, hang=0.)
def hb_rock(mb, R, c, size, col, rz=0., p=4., rough=.11, n=None, m=None):
    """Pietra a blocco: superellissoide scolpito dal rumore, piede scuro. c = centro."""
    n = n or L3(12, 9, 6); m = m or L3(7, 5, 3); sd = R.uniform(0, 90); r = R.choice(STONES); vs, us, cs = [], [], []
    M = Matrix.Translation(Vector(c)) @ Matrix.Rotation(math.radians(rz), 4, 'Z')
    for j in range(m+1):
        ph = math.pi*j/m
        for i in range(n+1):
            th = 2*math.pi*(i % n)/n+.26; d = Vector((math.sin(ph)*math.cos(th), math.sin(ph)*math.sin(th), -math.cos(ph))); k = sum(abs(q)**p for q in d)**(-1/p)
            q = d*k*(1+rough*1.4*n3(d, 1.6, sd)+rough*.6*n3(d, 3.6, sd))
            vs.append(M @ Vector((q.x*size[0]/2, q.y*size[1]/2, q.z*size[2]/2))); us.append(uv(r, .5+.42*(q.x*.8+q.y*.6)/1.3, .5+.42*(q.z*.85+q.y*.25)/1.3)); v = lerp(.56, 1.12, min(1, max(0, q.z*.75+.6))); cs.append((v, v, v))
    w = n+1
    with tint(mb, col): mb.add(vs, [(j*w+i, j*w+i+1, (j+1)*w+i+1, (j+1)*w+i) for j in range(m) for i in range(n)], us, cs, smooth=False)
def hb_moss(mb, R, p, s, col=None):
    """Cuscino di muschio leggero: cupola a sette spicchi dal bordo irregolare."""
    p = Vector(p); s *= L3(1, 1.15, 1.4); n = L3(7, 6, 4); a0 = R.uniform(0, 6.3); h = s*R.uniform(.36, .54); rs = S_PAINT[R.choice((0, 3, 4, 7))]
    vs, cs = [p+Vector((0, 0, h))], [1.14]
    for j, (t, z, c) in enumerate(((.62, .72, 1.02), (1.05, -.06, .58))[0 if C.lod < 2 else 1:]):
        for i in range(n):
            a = a0+6.2832*i/n; k = s*t*(1+R.uniform(-.28, .28)); vs.append(p+Vector((math.cos(a)*k*1.22, math.sin(a)*k*.92, h*z))); cs.append(c*R.uniform(.9, 1.1))
    F = [(0, 1+i, 1+(i+1) % n) for i in range(n)]
    if C.lod < 2: F += [(1+i, 1+n+i, 1+n+(i+1) % n, 1+(i+1) % n) for i in range(n)]
    with tint(mb, col or R.choice(HB_MOSS)): mb.add(vs, F, [uv(rs, .5+.3*math.cos(i), .5+.3*math.sin(i)) for i in range(len(vs))], cs)
def hb_moss_patch(mb, R, x, y, z, rx, ry, k, s=.11):
    for _ in range(L3(k, max(1, k//2), k//4)):
        a = R.uniform(0, 6.28); d = math.sqrt(R.random()); hb_moss(mb, R, (x+math.cos(a)*rx*d, y+math.sin(a)*ry*d, z-.02*d*d*3), s*R.uniform(.7, 1.3))
def hb_box(mb, R, c, size, long=0):
    """Asse a spigolo vivo (12 triangoli) per i pezzi piccoli o ripetuti."""
    hs = [q/2 for q in size]; r = R.choice(WOODS); t = R.uniform(.82, 1.); u0 = R.uniform(0, max(0, 1-size[long]/2.1)); vs, us, cs, fs = [], [], [], []
    for ax in range(3):
        a, b = (ax+1) % 3, (ax+2) % 3; al, ot = (a, b) if b != long else (b, a)
        for sg in (-1, 1):
            j = len(vs)
            for p_, q_ in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                v = [0, 0, 0]; v[ax] = sg*hs[ax]; v[a] = p_*hs[a]; v[b] = q_*hs[b]; vs.append(Vector(c)+Vector(v)); cs.append(t if ax != long else t*.8)
                us.append(uv(r, u0+(v[al]+hs[al])/2.1, .08+.84*(v[ot]+hs[ot])/(2*hs[ot])) if ax != long else uv(ENDS[0], .5+.2*p_, .5+.2*q_))
            fs.append((j, j+1, j+2, j+3) if sg > 0 else (j+3, j+2, j+1, j))
    mb.add(vs, fs, us, cs, smooth=False)
def hb_wall(mb, R, w, h, z0, col, bays=3, brace=(), wood=HB_WOOD):
    """Graticcio pulito sul piano y = 0 (fronte -Y): intonaco liscio, pali, traversi e saette."""
    sd = R.uniform(0, 50)
    with tint(mb, col): sheet(mb, lambda u, v: Vector((w*u, -.022*n3((u*w+sd, 0, v*h), 1.3), z0+h*v)), L3(max(2, round(w*2)), 3, 1), L3(4, 2, 1), PLASTER, lambda u, v: lerp(.80, 1.02, min(1, v*2.4))-.10*(v > .99), lambda u, v: (tri_wave((u*w+sd)/4.), tri_wave((v*h+z0)/2.4)))
    xs = [w*i/bays for i in range(bays+1)]; H = z0+h
    with tint(mb, wood):
        for z in (z0+.07, H-.07): hb_box(mb, R, (w/2, -.048, z), (w+.12, .15, .16), 0)
        for i, x in enumerate(xs): x = min(max(x, .07), w-.07); hb_box(mb, R, (x, -.042, (z0+H)/2), (.14 if 0 < i < bays else .17, .13, h-.2), 2)
        for i in brace:
            a, b = xs[abs(i)]+.09, xs[abs(i)+1]-.09
            beam(mb, R, (a, z0+.15) if i >= 0 else (b, z0+.15), (b, H-.15) if i >= 0 else (a, H-.15), .11, .10)
def hb_wrap(mb, x, y, z, r, k=2):
    """Giri di corda leggeri attorno a un palo."""
    for i in range(L3(k, 1, 0)): cord(mb, [Vector((x+math.cos(a)*r, y+math.sin(a)*r, z+(i-(k-1)/2)*.04)) for a in (6.2832*j/L3(8, 5, 4) for j in range(L3(9, 6, 5)))], .016, CP_ROPE)
def hb_basket(mb, x, y, z, r, h):
    """Cesto a fasce intrecciate."""
    if hb_far(): return
    n = L3(12, 8, 6)
    with tint(mb, '#A87C46'): lathe(mb, [(r*.72, 0, .6), (r*.90, h*.25, 1.1), (r*.86, h*.45, .65), (r*1.0, h*.68, 1.12), (r*.96, h*.86, .65), (r*1.07, h, 1.15), (r*.86, h, .7), (0, h*.7, .35)], WOODS[1], (x, y, z), n=n, rep=4)
def hb_done(mb, boxes):
    HB_FAR[0] = False
    cp_seed(mb); return mb, [(*q, 'rot', 0) if len(q) == 2 else q for q in boxes]
# ====================================================================== casa dell'erbolaria
def forest_herb_house(R):
    """Bottega aperta sul fronte: zoccolo di pietra, assito a 0,28 m, scandole rosse, banco, scaffali, mazzi appesi, stendardi e lanterne."""
    mb = MB(); X, Yf, Yb, F = 2.9, -2.1, 1.9, .28
    HB_FAR[0] = True
    # versioni leggere, solo per la casa (budget LOD0 17k triangoli): stessa sagoma a 6-15 m, meno segmenti e niente fondi nascosti
    @contextmanager
    def lite():
        """Nel livello vicino costruisce con la definizione di LOD1 le parti che a 6 m non cambiano."""
        global C
        old = C
        if old.lod == 0: C = LodCfg(1)
        try: yield
        finally: C = old
    def hb_jar(mb, R, x, y, z, r, h, col, cork=True):
        if hb_far(): return
        with tint(mb, col): lathe(mb, [(r*.8, 0, .65), (r, h*.45, 1.15), (r*.52, h*.88, .85), (0, h*.9, .5)], PLASTER, (x, y, z), n=L3(6, 5, 4))
        if cork and C.lod == 0:
            with tint(mb, '#A87C4A'): lathe(mb, [(r*.42, h*.9, .8), (r*.36, h*1.05, 1), (0, h*1.05, 1)], PLASTER, (x, y, z), n=4)
    def hb_bottle(mb, R, x, y, z, s, col, cork=True):
        if hb_far(): return
        with tint(mb, col): lathe(mb, [(.047*s, 0, .7), (.052*s, .07*s, 1.2), (.015*s, .14*s, .9), (.016*s, .21*s, 1.3), (0, .21*s, .8)], PLASTER, (x, y, z), n=L3(5, 4, 4))
    def hb_bowl(mb, x, y, z, r, col, fill=None):
        if hb_far(): return
        with tint(mb, col): lathe(mb, [(r*.6, 0, .6), (r*1.03, r*.64, 1.15), (r*.86, r*.66, .7), (0, r*.3, .45)], PLASTER, (x, y, z), n=L3(7, 6, 5))
        if fill:
            with tint(mb, fill): lathe(mb, [(r*.86, r*.57, .9), (0, r*.68, 1.1)], PLASTER, (x, y, z), n=L3(7, 6, 5))
    def hb_mortar(mb, R, x, y, z, r, col='#8C8C86', pestle=True):
        if hb_far(): return
        with tint(mb, col): lathe(mb, [(r*.8, 0, .6), (r*.62, r*.2, .7), (r*1.09, r*1.22, 1.2), (r*.82, r*1.28, .8), (0, r*.72, .4)], PLASTER, (x, y, z), n=L3(9, 7, 6))
        if pestle:
            with lite(), tint(mb, '#B07A44'): log(mb, R, Vector((x-r*.1, y, z+r*.85)), Vector((x+r*1.25, y-r*.35, z+r*2.05)), r*.24, r*.13, wob=.06, seg=1)
    def hb_basket(mb, x, y, z, r, h):
        if hb_far(): return
        with tint(mb, '#A87C46'): lathe(mb, [(r*.72, 0, .6), (r*.90, h*.28, 1.1), (r*.86, h*.5, .65), (r*1.0, h*.73, 1.12), (r*1.07, h, 1.15), (r*.86, h, .7), (0, h*.7, .35)], WOODS[1], (x, y, z), n=L3(9, 7, 6), rep=4)
    def barrel(mb, R, r=.30, h=.75, col=None):
        n = L3(9, 8, 6)
        with tint(mb, col): lathe(mb, [(r*.82, 0, .7), (r*1.02, h*.5, 1), (r*.86, h, 1), (r*.74, h, .8), (r*.72, h*.86, .4)], WOODS[1], n=n, rep=3)
        for z in (.18, .80):
            q = r*lerp(.82, 1.02, z*2 if z < .5 else 2-2*z)
            lathe(mb, [(q+.014, h*z-.03, .8), (q+.018, h*z+.03, .9)], IRON, n=n)
        with tint(mb, '#4A3626'): lathe(mb, [(r*.73, h*.86, 1.), (0, h*.87, 1.)], PLASTER, n=n)
    def crate(mb, R, s=.55, h=.4):
        for z in (h*.25, h*.75):
            for sg in (-1, 1): hb_box(mb, R, (0, sg*s*.5, z), (s, .03, h*.42), 0); hb_box(mb, R, (sg*s*.5, 0, z), (.03, s, h*.42), 1)
        quad(mb, [(-s/2, -s/2, h*.62), (s/2, -s/2, h*.62), (s/2, s/2, h*.62), (-s/2, s/2, h*.62)], DARK, 1.)
    def hx_pot(mb, R, x, y, z, r, k, col='#A8603A'):
        hb_jar(mb, R, x, y, z, r, r*1.5, col, False); hb_leaves(mb, R, (x, y, z+r*1.35), (r*.95, r*.95, r*1.1), k*3//4, HB_LEAF, r*1.15, r*.45, .9)
    def hb_row(mb, R, x0, x1, y, z):
        if hb_far(): return
        x = x0+.09
        while x < x1-.07:
            k = R.random()
            if k < .45: r = R.uniform(.055, .085); hb_jar(mb, R, x, y, z, r*1.12, R.uniform(.16, .27), R.choice(('#A8603A', '#C98A4A', '#5E7A68', '#8E4A30', '#D0AE7A')), False); x += r*2+.13
            elif k < .80: hb_bottle(mb, R, x, y, z, R.uniform(1., 1.35), R.choice(HB_GLASSES)); x += .22
            else: hb_bowl(mb, x, y, z, .10, R.choice(('#8A5030', '#6E6A66'))); x += .28
    def hb_shelves(mb, R, x0, x1, y, z0, levels, d=.26):
        H = levels[-1]+.34
        with tint(mb, HB_DARK):
            for x in (x0, x1): hb_box(mb, R, (x, y-d/2, (z0+H)/2), (.06, d, H-z0), 2)
        with tint(mb, HB_WOOD):
            for z in levels+[H]: hb_box(mb, R, ((x0+x1)/2, y-d/2, z), (x1-x0+.1, d+.02, .045), 0)
        for z in levels: hb_row(mb, R, x0+.03, x1-.03, y-d/2, z+.022)
    def hb_table(mb, R, x0, x1, y0, y1, z0, h):
        if hb_far():
            with tint(mb, HB_WOOD): hb_box(mb, R, ((x0+x1)/2, (y0+y1)/2, z0+h-.035), (x1-x0+.08, y1-y0, .07), 0)
            return
        with tint(mb, HB_WOOD):
            for i in range(3): hb_box(mb, R, ((x0+x1)/2, lerp(y0, y1, (i+.5)/3), z0+h-.035), (x1-x0+.08, (y1-y0)/3-.01, .07), 0)
            for x in (x0+.07, x1-.07):
                for y in (y0+.07, y1-.07): hb_box(mb, R, (x, y, z0+(h-.07)/2), (.09, .09, h-.07), 2)
                hb_box(mb, R, (x, (y0+y1)/2, z0+h-.12), (.06, y1-y0-.1, .09), 1)
            for y in (y0+.07, y1-.07): hb_box(mb, R, ((x0+x1)/2, y, z0+h-.12), (x1-x0-.1, .05, .09), 0)
            hb_box(mb, R, ((x0+x1)/2, (y0+y1)/2, z0+.22), (x1-x0-.08, y1-y0-.1, .045), 0)
    def bunch(mb, R, x, y, z, L, cols, turn=0.):
        """Una sola variante di herb_bundle per tutta la casa (una copia della lista: hx_bunch sceglie la variante per identita')."""
        with lite(): hx_bunch(mb, R, x, y, z, L, list(cols), turn)
    # zoccolo, assito e gradino (pietra del kit: niente superficie in piu', il muschio lo danno i cuscini al piede)
    # pietre, travi, muri e tronchetti si fanno sotto lite(): niente smussi e meno lati, cosi' il decimate quasi non serve
    for x0, y0, rz, w in face_sides(-X, X, Yf, Yb):
        with lite(), put(mb, x0, y0, 0, rz), tint(mb, '#8E9092'): stone_field(mb, R, 0, w, -.22, .21, .09, row=(.42, .43), wd=(1., 1.5) if rz == 180 else (.5, .9))
    with tint(mb, HB_WOOD):
        for i in range(L3(15, 10, 5)): k = L3(15, 10, 5); hb_box(mb, R, (lerp(-X, X, (i+.5)/k), (Yf-.05+Yb)/2, F-.035+R.uniform(-.003, .003)), (2*X/k-.014, Yb-Yf+.05+R.uniform(-.03, .03), .07), 1)
        plank(mb, R, (0, Yf-.06, F-.075), (2*X+.12, .10, .13))
    with tint(mb, HB_PALE): hb_box(mb, R, (.85, Yf-.25, .122), (3.3, .34, .055), 0)
    with tint(mb, HB_DARK):
        hb_box(mb, R, (.85, Yf-.22, .045), (3.16, .24, .10), 0)
        for x in (-.75, .85, 2.45): hb_box(mb, R, (x, Yf-.27, .045), (.14, .30, .12), 1)
    # muri a graticcio (dentro e fuori)
    H = 2.17
    with lite(), put(mb, -X, Yb, 0): hb_wall(mb, R, 2*X, H, F, HB_PLASTER, 4, (0, -3))
    with lite(), put(mb, X, Yb+.12, 0, 180): hb_wall(mb, R, 2*X, H, F, HB_PLASTER, 2, ())                      # esterno sul retro: solo il telaio
    with lite(), put(mb, -X, Yb, 0, -90): hb_wall(mb, R, Yb-Yf-.1, H, F, HB_PLASTER, 3, (0, -2), wood=HB_WOOD)
    with lite(), put(mb, -X+.12, Yf+.1, 0, 90): hb_wall(mb, R, Yb-Yf-.1, H, F, HB_PLASTER, 3, (0,), wood=HB_WOOD)
    with lite(), put(mb, X, .15, 0, 90): hb_wall(mb, R, Yb-.15, H, F, HB_PLASTER, 2, (0, -1), wood=HB_WOOD)
    with lite(), put(mb, X-.12, Yb, 0, -90): hb_wall(mb, R, Yb-.15, H, F, HB_PLASTER, 2, (), wood=HB_WOOD)
    # parapetto del lato aperto a destra
    with lite(), tint(mb, HB_WOOD): rail(mb, R, (X, Yf+.25, F), (X, .1, F), .82, 2)
    # pali, architravi, saette
    with lite(), tint(mb, HB_WOOD):
        for x in (-X, -1.05, X):
            plank(mb, R, (x, Yf+.1, F+H/2), (.19, .19, H), long=2, bev=.028)
            for sg in (-1, 1):
                if abs(x+sg*.45) < X: log(mb, R, (x, Yf+.1, 1.93), (x+sg*.48, Yf+.1, 2.37), .055, .05, wob=.05, seg=1)
        plank(mb, R, (0, Yf+.1, 2.46), (2*X+.5, .20, .18), bev=.028)
        plank(mb, R, (0, Yb+.04, 2.46), (2*X+.5, .18, .18), bev=.028)
        for x in (-X, -1.05, 1.05, X): plank(mb, R, (x, (Yf+Yb)/2, 2.52), (.13, Yb-Yf, .14), long=1)
    for x in (-X, -1.05, X):
        with tint(mb, '#85888A'): hb_rock(mb, R, (x, Yf+.1, F+.04), (.30, .30, .13), '#85888A', p=5, n=L3(8, 7, 5), m=L3(4, 4, 3))
    # tetto di scandole
    yef, zef, yr, zr, yeb, zeb, RX = -2.66, 2.40, .05, 4.18, 2.45, 2.50, X+.42
    bow = lambda u, v: .10*(2*u-1)**2*v+.04*(2*u-1)**2*(1-v)-.09*math.sin(math.pi*v)
    fr = lambda u, v: Vector((lerp(-RX, RX, u), lerp(yef, yr, v), lerp(zef, zr, v)+bow(u, v)))
    bk = lambda u, v: Vector((lerp(-RX, RX, u), lerp(yeb, yr, v), lerp(zeb, zr, v)+bow(u, v)))
    q, m = (1.7, 2.5) if C.lod == 0 else (1., 1.)                                  # sotto lite(): stesse file, falda e fodera meno fitte
    for f in (fr, bk):
        with lite(): hx_shakes(mb, R, f, (0, yr, 2.2), ex=(.35 if f is fr else .52)/q, w=(.35 if f is fr else .60)/q, th=.05, cols=HB_SHAKES, lining=HB_LINING, moss=.10*m)
        with lite():
            for u, sx in ((0, -1), (1, 1)): ch_barge(mb, R, f, u, (sx*.04, 0, .015), HB_WOOD, L3(3, 3, 2), .18)
    with lite(), tint(mb, HB_WOOD):
        for i in range(3):
            a, b_ = i/3, (i+1)/3; hz = lambda t: zr+.14-.06*math.sin(math.pi*t)
            log(mb, R, (lerp(-RX-.14, RX+.14, a), yr, hz(a)), (lerp(-RX-.14, RX+.14, b_), yr, hz(b_)), .09, .09, wob=.08, seg=1, ends=(i == 0, i == 2))
    with lite(), tint(mb, HB_WOOD):                                                               # puntoni incrociati in cima ai timpani
        for sx in (-1, 1):
            for sg in (-1, 1): log(mb, R, (sx*(RX+.07), yr+sg*.30, zr-.04), (sx*(RX+.07), yr-sg*.27, zr+.55), .05, .032, wob=.05, seg=2)
            plank(mb, R, (sx*(RX+.07), yr, zr+.30), (.05, .24, .06), long=1)
    # timpani
    for sg in (-1, 1):
        with lite(), put(mb, sg*(X+.0), 0, 0, 90*sg):
            u = lambda y: sg*y
            pts = [(u(Yf+.05), 2.50), (u(Yb), 2.50), (u(Yb), 2.74), (u(yr), 3.98), (u(Yf+.05), 2.67)]
            cp_prism(mb, R, pts, .09, HB_PLASTER, wood=False)
            with tint(mb, HB_WOOD):
                beam(mb, R, (u(Yf), 2.54), (u(Yb), 2.54), .18, .20); beam(mb, R, (u(yr), 2.55), (u(yr), 3.95), .15, .18)
                for y0 in (-1.15, 1.05): beam(mb, R, (u(y0), 2.55), (u(yr), 3.30), .12, .16)
                beam(mb, R, (u(Yf+.05), 2.68), (u(yr), 3.99), .14, .17); beam(mb, R, (u(Yb), 2.76), (u(yr), 3.99), .14, .17)
    # finestre accese sul retro e sul fianco sinistro
    with lite(), put(mb, 1.15, Yb-.04, 1.27): win(mb, R, .86, .80, lit=True, frame=HB_WOOD)
    with lite(), put(mb, -X-.02, .55, 1.25, -90): win(mb, R, .70, .74, lit=True, frame=HB_WOOD)
    # scaffali: fondo sinistro e fianco destro
    hb_shelves(mb, R, -2.62, -.40, Yb-.04, F, [.62, 1.12, 1.60])
    with put(mb, X-.14, 1.66, 0, -90): hb_shelves(mb, R, 0, 1.18, 0, F, [.78, 1.30], .24)
    # armadietto basso sotto la finestra
    hb_table(mb, R, .50, 1.85, Yb-.50, Yb-.05, F, .72)
    for x, c in ((.68, '#A8603A'), (.96, '#D0AE7A'), (1.62, '#5E7A68')): hb_jar(mb, R, x, Yb-.27, F+.72, .08, .2, c)
    hb_mortar(mb, R, 1.30, Yb-.30, F+.72, .085, pestle=True)
    with put(mb, .85, Yb-.26, F+.24):
        hb_jar(mb, R, 0, 0, 0, .13, .26, '#8E4A30'); hb_jar(mb, R, .34, .02, 0, .11, .30, '#C98A4A'); hb_jar(mb, R, .68, 0, 0, .12, .22, '#6E6A66')
    # banco sul fronte: mortai, libro aperto, ampolle, erbe tagliate
    cx0, cx1, cy0, cy1, h = -2.70, -1.24, Yf+.16, Yf+.74, .84; top = F+h
    hb_table(mb, R, cx0, cx1, cy0, cy1, F, h)
    hb_mortar(mb, R, -2.44, Yf+.46, top, .115); hb_book(mb, R, -1.90, Yf+.42, top, -7)
    hb_mortar(mb, R, -1.40, Yf+.58, top, .075, '#B06A40', pestle=True)
    for x, y, s, c in ((-2.12, .66, 1.25, '#5E8A6E'), (-1.98, .68, .95, '#B4763A'), (-1.52, .36, 1.05, '#7AA0A8')): hb_bottle(mb, R, x, Yf+y, top, s, c)
    hb_leaves(mb, R, (-2.26, Yf+.30, top+.01), (.16, .09, .03), 30, HB_LEAF, .09, .028, .05)
    hb_leaves(mb, R, (-1.34, Yf+.28, top+.01), (.11, .07, .03), 16, HB_DRY[1], .09, .024, .05)
    for x in (-2.45, -1.95, -1.50): hb_jar(mb, R, x, Yf+.45, F+.245, .12, .25, R.choice(('#A8603A', '#8E4A30', '#D0AE7A')))
    # mazzi appesi: fitti lungo la gronda (corti sull'ingresso), sul fianco sinistro, dentro e in fondo
    for i, x in enumerate((-2.62, -2.27, -1.92, -1.57, -1.27)): bunch(mb, R, x, Yf-.07-.04*(i % 2), 2.37, R.uniform(.68, .78), HB_DRY[(0, 1, 3, 1, 2)[i]])
    for i, x in enumerate((-.66, -.26, .14, .54, .94)): bunch(mb, R, x, Yf-.05, 2.38, R.uniform(.38, .43), HB_DRY[(1, 0, 2, 3, 1)[i]])
    for i, x in enumerate((1.34, 1.70, 2.06, 2.42)): bunch(mb, R, x, Yf-.07-.04*(i % 2), 2.37, R.uniform(.58, .68), HB_DRY[(3, 1, 0, 2)[i]])
    with lite(), tint(mb, HB_DARK):
        log(mb, R, (-X-.17, -1.90, 2.22), (-X-.17, -.20, 2.22), .03, .03, wob=.04, seg=2)
        for y in (-1.85, -.25): log(mb, R, (-X, y, 2.22), (-X-.20, y, 2.22), .03, seg=1)
    for i, y in enumerate((-1.74, -1.36, -.98, -.60, -.26)): bunch(mb, R, -X-.20, y, 2.20, R.uniform(.70, .84), HB_DRY[(1, 0, 1, 3, 2)[i]], 90)
    for i, x in enumerate((-2.5, -2.1, -1.7, -.15, .20)): bunch(mb, R, x, Yb-.34, 2.42, R.uniform(.44, .56), HB_PURPLE if i == 2 else HB_DRY[i % 4])
    for i, y in enumerate((-.9, -.3, .3)): bunch(mb, R, -1.05, y, 2.46, .42, HB_DRY[(i+1) % 4], 90)
    # banco di destra sul fronte: vasi di erbe, orci, ciotole e cesto
    rx0, rx1 = 1.50, 2.70; hb_table(mb, R, rx0, rx1, Yf+.16, Yf+.66, F, .80); rt = F+.80
    hx_pot(mb, R, 1.68, Yf+.46, rt, .10, 34); hb_jar(mb, R, 1.93, Yf+.50, rt, .09, .26, '#C98A4A'); hb_jar(mb, R, 2.12, Yf+.34, rt, .065, .17, '#5E7A68')
    hb_bowl(mb, 1.86, Yf+.28, rt, .10, '#8A5030', '#7A9A3A'); hb_mortar(mb, R, 2.42, Yf+.46, rt, .10, '#9A9A92')
    for x, y, s, c in ((2.14, .56, 1.3, '#6E8A48'), (2.25, .42, 1.0, '#B4763A'), (2.62, .28, 1.2, '#7AA0A8')): hb_bottle(mb, R, x, Yf+y, rt, s, c)
    hb_leaves(mb, R, (2.34, Yf+.27, rt+.01), (.14, .08, .03), 24, HB_DRY[0], .09, .028, .05)
    hb_basket(mb, 1.80, Yf+.42, F+.245, .17, .17); hb_leaves(mb, R, (1.80, Yf+.42, F+.39), (.13, .13, .07), 34, HB_DRY[1], .09, .03, .8)
    hb_jar(mb, R, 2.20, Yf+.42, F+.245, .12, .25, '#8E4A30'); hb_jar(mb, R, 2.50, Yf+.42, F+.245, .10, .30, '#D0AE7A')
    # ripiani alti: sopra la finestra, a destra e sopra lo scaffale di sinistra; sacchi e ceste a terra in fondo
    with tint(mb, HB_WOOD): plank(mb, R, (1.15, Yb-.17, 2.09), (1.14, .24, .045))
    hb_row(mb, R, .58, 1.72, Yb-.17, 2.11)
    hb_shelves(mb, R, 1.86, 2.78, Yb-.04, F, [.62, 1.12, 1.60])
    hb_row(mb, R, -2.60, -.42, Yb-.17, 1.96)
    for x, k, c in (() if C.lod == 2 else ((-2.45, 40, HB_DRY[1]), (-1.90, 40, HB_DRY[0]), (2.30, 40, HB_DRY[2]))):
        hb_basket(mb, x, Yb-.50, F, .20, .24); hb_leaves(mb, R, (x, Yb-.50, F+.20), (.16, .16, .10), k, c, .11, .034, .8)
    for x, y in (() if C.lod == 2 else ((-1.36, Yb-.48), (-.98, Yb-.46))): cp_puff(mb, R, (x, y, F+.17), (.34, .30, .38), '#B89A66', p=3, rough=.09, n=L3(8, 7, 5), m=L3(5, 4, 3))
    # merce fitta sul banco di sinistra
    hx_pot(mb, R, -2.62, Yf+.66, F+.84, .085, 28); hb_bowl(mb, -1.66, Yf+.62, F+.84, .09, '#8A5030', '#A89A3A'); hb_jar(mb, R, -2.20, Yf+.34, F+.84, .055, .15, '#C98A4A')
    # stendardi e lanterne
    with lite(), put(mb, -X-.14, .05, 3.42, -90): hb_banner(mb, R, .62, 1.02)
    with lite(), put(mb, X-.02, Yf-.12, 2.22): hb_banner(mb, R, .48, .92)
    with lite(), tint(mb, HB_DARK):
        for x, dx in ((-1.05, .0), (X, .34)):
            log(mb, R, (x, Yf+.05, 2.26), (x+dx, Yf-.30, 2.26), .032, .028, wob=.05, seg=1); log(mb, R, (x, Yf+.03, 1.98), (x+dx*.6, Yf-.19, 2.25), .022, seg=1)
    lantern(mb, R, -1.05, Yf-.27, 2.07); lantern(mb, R, X+.31, Yf-.27, 2.07); lantern(mb, R, .35, .2, 2.20)
    # tettoia di fianco a destra con botti e casse
    a0, a1 = -.25, Yb+.15
    side = lambda u, v: Vector((lerp(X+1.02, X+.02, v), lerp(a0, a1, u), lerp(1.95, 2.46, v)-.04*math.sin(math.pi*v)))
    with lite(): hx_shakes(mb, R, side, (X+.4, .8, 1.2), ex=.31/q, w=.32/q, th=.044, cols=HB_SHAKES, lining=HB_LINING, moss=.08*m)
    with lite():
        for u, sy in ((0, -1), (1, 1)): ch_barge(mb, R, side, u, (0, sy*.04, .01), HB_WOOD, L3(2, 2, 1), .13)
    with lite(), tint(mb, HB_WOOD):
        for y in (a0+.14, a1-.14):
            plank(mb, R, (X+.86, y, .95), (.13, .13, 1.96), long=2, bev=.02); log(mb, R, (X+.86, y, 1.58), (X+.45, y, 2.08), .04, seg=1)
        plank(mb, R, (X+.86, (a0+a1)/2, 1.95), (.12, a1-a0, .12), long=1)
    with put(mb, X+.48, 1.55, 0): barrel(mb, R, .27, .70, col='#9A5A30')
    with put(mb, X+.55, .98, 0): barrel(mb, R, .23, .58, col='#8A4C2A')
    with put(mb, X+.50, .35, 0, 9): crate(mb, R, .50, .38)
    hb_jar(mb, R, X+.50, .35, .25, .12, .27, '#A8603A')
    # botte fiorita e cocci ai piedi del fronte
    with put(mb, X+.30, Yf-.22, 0): barrel(mb, R, .27, .56, col='#9A5A30')
    hb_leaves(mb, R, (X+.30, Yf-.22, .50), (.22, .22, .16), 90, HB_LEAF, .13, .04, .9)
    for x, y, r, hh, c in ((-2.75, -.30, .16, .34, '#A8603A'), (-2.35, -.36, .12, .24, '#8E4A30'), (-1.95, -.27, .10, .20, '#C98A4A')): hb_jar(mb, R, x, Yf+y, 0, r, hh, c)
    with put(mb, -1.35, Yf-.30, 0): barrel(mb, R, .19, .40, col='#8A4C2A')
    hb_basket(mb, -1.35, Yf-.30, .40, .15, .11); hb_leaves(mb, R, (-1.35, Yf-.30, .48), (.13, .13, .09), 45, HB_DRY[0], .10, .034, .7)
    with put(mb, -X-.34, Yf+.34, 0): barrel(mb, R, .25, .62, col='#8A4C2A')
    hx_plant(mb, R, -X-.34, Yf+.34, .56, .20, .24, 2)
    with put(mb, -X-.30, Yf+.92, 0, 4): crate(mb, R, .40, .34)
    hx_plant(mb, R, -X-.30, Yf+.92, .26, .16, .20, 1)
    hx_pot(mb, R, -X-.24, Yf-.20, 0, .12, 34); hx_pot(mb, R, X+.62, Yf-.02, 0, .10, 30, '#8E4A30')
    # muschio, felci ed erba al piede
    for x, y in ((-X-.1, Yf-.1), (-X-.1, Yb+.1), (X+.05, Yb+.15), (-2.0, Yf-.12), (2.7, Yf-.1), (-X-.12, .3), (.3, Yb+.2)):
        hb_moss_patch(mb, R, x, y, .03, .28, .14, 3, .14)
    for x, y, s in () if C.lod == 2 else ((-X-.35, Yf+.1, .5), (-X-.3, .9, .45), (X+.5, Yf+.6, .42)): fern(mb, R, x, y, 0, s, 3)
    cp_grass(mb, R, [(-X-.2, Yf-.3), (-.95, Yf-.40), (2.95, Yf-.45), (-X-.25, -.6), (-X-.25, 1.4), (X+1.1, 1.3)], .7)
    W = .13
    b = [((-X, Yf, 0), (X, Yb, F)), ((-.80, Yf-.62, 0), (2.50, Yf, F), .02, F),                    # assito e rampa sul gradino
         ((-X-.02, Yb-.02, 0), (X+.02, Yb+W, 2.5)), ((-X-.04, Yf, 0), (-X+W, Yb, 2.5)), ((X-W, .12, 0), (X+.04, Yb, 2.5)), ((X-.07, Yf+.2, 0), (X+.07, .12, F+.85)),
         ((cx0-.05, cy0, 0), (cx1+.05, cy1, top)), ((-2.66, Yb-.30, 0), (-.36, Yb, 2.3)), ((.45, Yb-.52, 0), (1.90, Yb, F+.74)), ((X-.40, .45, 0), (X-.12, 1.66, F+1.6)),
         ((X+.20, .10, 0), (X+.80, 1.85, .72)), ((X+.04, Yf-.50, 0), (X+.57, Yf+.05, .58)), ((-1.55, Yf-.50, 0), (-1.15, Yf-.10, .40)),
         ((rx0-.05, Yf+.16, 0), (rx1+.05, Yf+.66, F+.80)), ((-X-.60, Yf+.08, 0), (-X-.08, Yf+1.12, .62))]
    b += [((x-.10, Yf, 0), (x+.10, Yf+.20, 2.5)) for x in (-X, -1.05, X)]+[((X+.79, y-.07, 0), (X+.93, y+.07, 1.95)) for y in (a0+.14, a1-.14)]
    return hb_done(mb, b)
# ====================================================================== sorgente curativa
HB_LIP = (.42, 2.16, 1.02); HB_FOOT = (.42, 1.90, .28)
def hb_pad(mb, R, x, y, z, r, col):
    """Foglia di ninfea piatta con lo spacco."""
    n = L3(11, 8, 6); a0 = R.uniform(0, 6.3)
    cp_flat(mb, [(x, y, z+.006)]+[(x+math.cos(a0+.3+5.68*i/n)*r, y+math.sin(a0+.3+5.68*i/n)*r*.9, z) for i in range(n+1)], [(0, 1+i, 2+i) for i in range(n)], col, [1.2]+[.9 if i % 2 else 1.02 for i in range(n+1)], both=False)
def forest_spring_pool(R):
    """Bacino di pietre muschiose (acqua di raggio 2,25 a z = 0,28, aggiunta nel gioco), masso sul retro con la cascatella."""
    mb = MB()
    HB_FAR[0] = True
    # due sole superfici (erba e kit): foglie e petali sono piccoli solidi chiusi del kit, cosi' il contorno non li sporca
    def leaf(p, d, L, w, col, k=1.):
        d = Vector(d).normalized(); s_ = d.cross(Vector((0, 0, 1))); s_ = s_.normalized() if s_.length > .05 else Vector((1, 0, 0)); up = s_.cross(d); m = Vector(p)+d*L*.45
        cp_flat(mb, [Vector(p), m+s_*w, Vector(p)+d*L-Vector((0, 0, L*.16)), m-s_*w, m+up*w*.3, m-up*w*.3], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)]+([(1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)] if C.lod == 0 else [(0, 3, 2, 1)]), col, [q*k for q in (.72, 1.22, 1.5, 1.08, 1.2, .7)])
    def clump(c, rad, k, cols, L, w, up, lift=0.):
        for _ in range(k):
            a = R.uniform(0, 6.28); d = math.sqrt(R.random()); o = Vector((math.cos(a)*rad[0]*d, math.sin(a)*rad[1]*d, rad[2]*R.random()*(1-.5*d)))
            leaf(Vector(c)+o, (math.cos(a)*(.4+d)+R.gauss(0, .3), math.sin(a)*(.4+d)+R.gauss(0, .3), up+lift+R.gauss(0, .35)), L*R.uniform(.75, 1.3), w, R.choice(cols), R.uniform(.85, 1.15))
    # fondo: ghiaia scura, piu' profonda al centro
    n, m = L3(28, 20, 12), L3(4, 3, 2)
    with tint(mb, '#5E7470'): sheet(mb, lambda u, v: Vector((math.cos(2*math.pi*u)*2.36*v, math.sin(2*math.pi*u)*2.36*v, .012+.075*v**4+.012*n3((math.cos(2*math.pi*u)*v*4, math.sin(2*math.pi*u)*v*4, 0), 1.))), n, m, PLASTER, lambda u, v: .62+.45*v*v, lambda u, v: (tri_wave(u*6), v), flip=False)
    for _ in range(L3(10, 8, 5)):
        a = R.uniform(0, 6.28); d = 2.05*math.sqrt(R.random()); s = R.uniform(.11, .32)
        hb_rock(mb, R, (math.cos(a)*d, math.sin(a)*d, .04), (s, s*R.uniform(.7, 1.), s*.45), R.choice(('#7A8A86', '#8E9A8A', '#6A7E78', '#9A9484', '#748A62')), R.uniform(0, 180), p=2.4, n=L3(5, 5, 4), m=L3(2, 2, 2))
    # orlo: grandi conci in cima, sassi al piede
    K = 19
    for i in range(K):
        a = 360*i/K+R.uniform(-3, 3)+7;
        if 68 < a % 360 < 92: continue                                                            # li' sta il masso della cascata
        c = math.radians(a); W = 2*math.pi*2.48/K*R.uniform(.98, 1.14); d = R.uniform(.52, .62); hh = R.uniform(.44, .52); rr = 2.17+d/2
        hb_rock(mb, R, (math.cos(c)*rr, math.sin(c)*rr, .45-hh/2), (d, W, hh), R.choice(HB_STONE), a, p=3.6, rough=.12, n=L3(8, 7, 6), m=L3(4, 3, 3))
        hb_moss_patch(mb, R, math.cos(c)*(rr+.06), math.sin(c)*(rr+.06), .435, .22, .22, L3(2, 3, 2+i % 2), .195)
    for i in range(L3(20, 16, 10)):
        a = 6.283*i/L3(20, 16, 10)+R.uniform(-.1, .1); rr = R.uniform(2.70, 2.88); s = R.uniform(.24, .46)
        hb_rock(mb, R, (math.cos(a)*rr, math.sin(a)*rr, s*.18), (s, s*R.uniform(.8, 1.1), s*.62), R.choice(HB_STONE), R.uniform(0, 180), p=3, n=L3(6, 5, 5), m=L3(3, 3, 3))
        if i % 3 == 0: hb_moss_patch(mb, R, math.cos(a)*rr, math.sin(a)*rr, s*.44, s*.3, s*.3, L3(1, 2, 2), .13)
    # masso alto sul retro, a gradoni
    for c, s, col, rz, moss in (((.42, 2.70, .40), (1.35, .92, 1.05), '#6C7A86', 6, 0), ((.50, 2.78, .98), (1.02, .80, .72), '#7E8A94', -12, 16),
                                ((-.42, 2.66, .44), (.80, .80, .98), '#72808A', 24, 9), ((1.30, 2.52, .34), (.86, .78, .82), '#828E96', -28, 9),
                                ((-1.02, 2.50, .24), (.66, .60, .60), '#687682', 10, 6), ((1.90, 2.12, .22), (.60, .62, .56), '#788690', -42, 5), ((.55, 3.20, .34), (1.20, .70, .86), '#687682', 0, 8),
                                ((-.02, 2.46, 1.00), (.42, .46, .50), '#848E96', 15, 6), ((.90, 2.45, .98), (.40, .46, .52), '#74828C', -15, 6)):
        hb_rock(mb, R, c, s, R.choice(('#8C96A0', '#98A0A8', '#848E9A')), rz, p=3.4, rough=.15, n=L3(9, 8, 6), m=L3(5, 4, 4))
        if moss: hb_moss_patch(mb, R, c[0], c[1]-.02, c[2]+s[2]*.45, s[0]*.34, s[1]*.32, L3(moss*5//8, moss*3//4, moss*3//4), .18)
    hb_rock(mb, R, (.42, 2.34, .92), (.50, .42, .15), '#9AA09A', 0, p=5)                          # soglia da cui scende l'acqua
    # lama della cascatella: strisce che si allargano dal labbro al pelo dell'acqua, piu' la schiuma
    def fall(t, u, off): return Vector((HB_LIP[0]+(u-.5)*(.30+.16*t)+.012*math.sin(t*9+u*11), lerp(HB_LIP[1], HB_FOOT[1], min(1, t*1.5)**.6)-off, lerp(HB_LIP[2], HB_FOOT[2]-.02, t**1.7)))
    for i, col in enumerate(('#8CC8D8', '#CDEFF4', '#7AB8CC', '#E8FAFA', '#9AD4E0', '#C0E8EE', '#84C0D2')):
        u0 = i/7; off = .012*(i % 2); f = lambda u, v, u0=u0, off=off: fall(1-v, u0+u/7*1.06, off+.018*math.sin(math.pi*u))
        cp_cloth_q = [.88+.22*((i*3+j) % 4)/3 for j in range(4)]
        with tint(mb, col): sheet(mb, f, 2, L3(6, 4, 3), PLASTER, lambda u, v, i=i: 1.02+.12*math.sin(v*11+i*2.3), lambda u, v: (.3+.4*u, .2+.6*v))
    for _ in range(L3(15, 10, 5)):
        p = (HB_FOOT[0]+R.gauss(0, .17), HB_FOOT[1]+R.gauss(-.02, .07), HB_FOOT[2]+R.uniform(-.015, .03))
        cp_bead(mb, p, R.uniform(.022, .050), R.choice(('#D8F2F4', '#F2FCFC', '#B4E0E8')), .022)
    # ninfee a filo d'acqua
    for x, y, r in ((-1.45, -.60, .22), (-1.12, -.92, .15), (-1.66, -.98, .12), (1.30, .50, .19), (1.55, .20, .12), (-.55, 1.35, .14), (.75, -1.55, .16)):
        hb_pad(mb, R, x, y, .296, r, R.choice(('#6F9A3E', '#587F34', '#82A848')))
    for x, y in ((-1.45, -.60), (1.30, .50)):
        for k in range(L3(7, 5, 0)): a = 6.283*k/max(1, L3(7, 5, 1)); leaf((x, y, .305), (math.cos(a), math.sin(a), .55), .09, .028, '#D8C8F0', 1.1)
    # piante attorno: felci, trifogli, cespi fioriti dietro il masso
    for a, rr, s in ((20, 2.85, .50), (44, 2.95, .62), (115, 2.95, .66), (138, 2.90, .46), (300, 2.90, .40), (345, 2.92, .48)):
        p = polar(rr, a); fern(mb, R, p.x, p.y, .02, s, 3)
    for a, rr in ((32, 2.72), (58, 2.95), (105, 2.90), (152, 2.82), (232, 2.90), (262, 2.84), (322, 2.86), (8, 2.80)):
        p = polar(rr, a); clump((p.x, p.y, .04), (.26, .22, .20), L3(16, 11, 3), HB_LEAF, L3(.12, .16, .24), L3(.044, .064, .11), .7)
        if a in (58, 105, 322):
            for _ in range(L3(9, 5, 2)): cp_bead(mb, (p.x+R.gauss(0, .14), p.y+R.gauss(0, .12), .22+R.uniform(0, .14)), .025, R.choice(('#E8E4D0', '#C8B8E8')))
    # cespi d'erbe: 1 menta, 2 lavanda, 3 camomilla, 4 basilico
    for a, rr, k in (() if C.lod == 2 else ((14, 2.74, 2), (128, 2.82, 2), (188, 2.90, 1), (288, 2.84, 3), (338, 2.80, 4))):
        p = polar(rr, a); h = R.uniform(.28, .40)
        cols = (('#56783A', '#6E9048', '#446430') if k == 2 else ('#8AAE46', '#6E9438') if k == 3 else ('#7CAA38', '#94BC48', '#5E8A2E') if k == 4 else ('#4F8A34', '#66A040', '#3E7230'))
        clump((p.x, p.y, .02), (.19, .19, h*.9), L3(15, 9, 0), cols, L3(.13, .18, .2), L3(.036, .065, .08), .8, .2)
        if k == 2:
            for _ in range(L3(4, 2, 0)):
                q = Vector((p.x+R.gauss(0, .09), p.y+R.gauss(0, .09), h*.55)); t = q+Vector((R.gauss(0, .04), R.gauss(0, .04), R.uniform(.28, .42)))
                for u in (0., .5): leaf(q.lerp(t, u), t-q, (t-q).length*.55, .042 if u else .006, '#8A68B8' if u else '#5A7434', 1.05)
        if k == 3:
            for _ in range(L3(8, 4, 0)):
                q = (p.x+R.gauss(0, .1), p.y+R.gauss(0, .1), .02+h*1.05+R.uniform(0, .09))
                cp_bead(mb, q, .045, '#F8F6E8', .014); cp_bead(mb, (q[0], q[1], q[2]+.014), .018, '#E8B830', .012)
    cp_grass(mb, R, [(math.cos(a)*r, math.sin(a)*r) for a, r in ((.15, 2.95), (1.0, 3.0), (2.2, 3.0), (3.0, 2.95), (3.7, 2.98), (4.3, 2.92), (4.9, 3.0), (5.6, 2.96))], .75)
    K = 16
    b = [((2.20, -.55, 0), (2.76, .55, .45), 'rot', 360*i/K) for i in range(K) if not 3 <= i <= 4]+[((-.95, 2.15, 0), (1.70, 3.35, 1.30)), ((-1.35, 2.05, 0), (-.90, 2.95, .55)), ((1.60, 1.80, 0), (2.25, 2.60, .50))]
    return hb_done(mb, b)
# ====================================================================== cassoni delle erbe
def hb_spike(mb, R, x, y, z, h, cols=HB_PURPLE):
    """Spiga viola: stelo e fiorellini fitti che si stringono in punta."""
    tip = Vector((x+R.gauss(0, .035), y+R.gauss(0, .03), z+h)); a = Vector((x, y, z))
    if C.lod < 2:
        with tint(mb, '#5A7434'): twig(mb, a, tip, .007, .003)
    k = L3(13, 7, 3); c = R.choice(cols)
    for i in range(k):
        t = .52+.48*i/(k-1); p = a.lerp(tip, t); r = .024*(1.25-(t-.52)*1.5)
        cp_bead(mb, p+Vector((R.gauss(0, .014), R.gauss(0, .014), 0)), r*L3(1, 1.3, 1.9), c, r*1.15*L3(1, 1.4, 2.4))
def hb_crate_bed(mb, R, L, W, H):
    """Cassone di assi scure con montanti agli angoli, traversine e terra."""
    for i, (z, col) in enumerate(((H*.27, '#6E3C22'), (H*.74, '#80482A'))):
        with tint(mb, col):
            for sg in (-1, 1):
                plank(mb, R, (0, sg*(W/2-.035), z), (L-.06, .06, H*.46), bev=.012)
                plank(mb, R, (sg*(L/2-.035), 0, z), (.06, W-.14, H*.46), long=1, bev=.012)
    with tint(mb, HB_DARK):
        for x in (-L/2+.03, L/2-.03):
            for y in (-W/2+.03, W/2-.03): plank(mb, R, (x, y, (H+.07)/2-.02), (.10, .10, H+.09), long=2, bev=.02)
        if L > 1.8:
            for y in (-W/2+.02, W/2-.02): plank(mb, R, (0, y, H/2), (.09, .08, H+.03), long=2)
    with tint(mb, HB_PALE):
        for sg in (-1, 1): plank(mb, R, (0, sg*(W/2-.03), H+.008), (L-.12, .09, .035), bev=.008)
    with tint(mb, '#4A3020'): sheet(mb, lambda u, v: Vector((lerp(-L/2+.07, L/2-.07, u), lerp(-W/2+.07, W/2-.07, v), H-.05+.03*n3((u*L*5, v*W*5, 0), 1.)+.02*math.sin(math.pi*v))), L3(12, 6, 3), L3(5, 3, 1), PLASTER, .9, lambda u, v: (tri_wave(u*3), v))
    cp_grass(mb, R, [(-L/2-.05, -W/2-.06), (L/2+.05, -W/2-.03), (L/2+.02, W/2+.05), (-L/2, W/2+.04), (0, -W/2-.07)], .5)
    for x in (-L/2+.1, L/2-.15): hb_moss_patch(mb, R, x, -W/2-.03, .03, .12, .05, 3, .07)
def forest_herb_bed(R):
    """Cassone corto: salvia e lavanda, cespi grigioverdi e spighe viola."""
    mb = MB(); L, W, H = 1.40, .72, .36; hb_crate_bed(mb, R, L, W, H)
    for i, x in enumerate((-.50, -.25, 0, .25, .50)):
        hx_plant(mb, R, x, .10*(-1)**i, H-.05, .18, R.uniform(.32, .42), (0, 2, 4, 2, 0)[i])
        hx_plant(mb, R, x+.10, -.17*(-1)**i, H-.05, .13, R.uniform(.20, .28), (1, 3, 0, 1, 4)[i])
    for x, y in ((-.52, .14), (-.36, .18), (.02, .16), (.20, .22), (.55, .10), (-.20, .22), (.36, .18), (-.55, -.10)):
        hb_spike(mb, R, x, y, H+.08, R.uniform(.44, .62))
    hb_leaves(mb, R, (-.2, -W/2+.02, H-.03), (.30, .05, .03), 30, HB_LEAF, .11, .038, -.5)
    hb_leaves(mb, R, (.35, -W/2+.02, H-.03), (.22, .05, .03), 18, HB_DRY[3], .10, .034, -.6)
    return hb_done(mb, [((-L/2, -W/2, 0), (L/2, W/2, H+.08))])
def forest_herb_bed_b(R):
    """Cassone lungo: menta a foglia larga, erba cipollina, camomilla e una macchia di fiori viola."""
    mb = MB(); L, W, H = 2.30, .68, .34; hb_crate_bed(mb, R, L, W, H)
    for i, (x, k) in enumerate(((-.92, 1), (-.62, 1), (-.32, 4), (-.02, 3), (.30, 3), (.62, 0), (.92, 2))):
        hx_plant(mb, R, x, .09*(-1)**i, H-.05, .19, R.uniform(.30, .44), k)
        if i % 2 == 0: hx_plant(mb, R, x+.14, -.16*(-1)**(i//2), H-.05, .12, .22, (4, 0, 1, 4)[i//2])
    for _ in range(L3(70, 30, 10)):                                                               # erba cipollina
        p = Vector((-.22+R.gauss(0, .08), .12+R.gauss(0, .07), H-.05)); lam(mb, p, Vector((R.gauss(0, .25), R.gauss(0, .25), 1)), R.uniform(.34, .52), .011*L3(1, 1.6, 3), hx(R.choice(('#7AA048', '#94B456', '#5E8638'))), R.uniform(.85, 1.15))
    for x, y in ((-.24, .10), (-.16, .18), (-.28, .02)):
        for _ in range(L3(3, 2, 1)): cp_bead(mb, (x+R.gauss(0, .05), y+R.gauss(0, .05), H+.40+R.uniform(0, .08)), .030, '#A078C8', .034)
    for _ in range(8): hb_spike(mb, R, .92+R.gauss(0, .10), R.gauss(0, .12), H+.06, R.uniform(.42, .60))
    for x in (-1.0, .72): hb_spike(mb, R, x, .18, H+.06, R.uniform(.44, .54))
    hb_leaves(mb, R, (.2, -W/2+.02, H-.03), (.42, .05, .03), 34, HB_LEAF, .11, .040, -.5)
    hb_leaves(mb, R, (-.7, -W/2+.02, H-.03), (.20, .05, .03), 18, HB_DRY[3], .10, .036, -.6)
    return hb_done(mb, [((-L/2, -W/2, 0), (L/2, W/2, H+.08))])
# ====================================================================== tettoia di essiccazione
def forest_herb_stand(R):
    """Tettoia a due falde su quattro pali, mazzi appesi, banco con erbe e ampolle, cesti e un botticello."""
    mb = MB(); X, Yf, Yb = 1.12, -.55, .55; zp = 2.06
    with tint(mb, HB_WOOD):
        for x in (-X, X):
            for y in (Yf, Yb):
                plank(mb, R, (x, y, (zp-.04)/2), (.13, .13, zp+.04), long=2, bev=.022)
                log(mb, R, (x, y, zp-.46), (x-math.copysign(.40, x), y, zp-.02), .042, .038, wob=.05, seg=1)
            plank(mb, R, (x, 0, zp), (.12, Yb-Yf+.34, .13), long=1); plank(mb, R, (x, 0, zp+.33), (.10, .10, .60), long=2)
            for sg in (-1, 1): log(mb, R, (x, sg*.55, zp+.05), (x, 0, zp+.56), .045, .042, wob=.04, seg=2)
            plank(mb, R, (x, Yb, .52), (.08, .08, 1.0), long=2)
        for y in (Yf, Yb): plank(mb, R, (0, y, zp+.02), (2*X+.42, .13, .14), bev=.022)
    for x in (-X, X):
        for y in (Yf, Yb): hb_wrap(mb, x, y, zp-.16, .10, 2)
    zr = 2.74; RX = X+.30
    fr = lambda u, v: Vector((lerp(-RX, RX, u), lerp(-.92, 0, v), lerp(2.02, zr, v)+.05*(2*u-1)**2*v-.04*math.sin(math.pi*v)))
    bk = lambda u, v: Vector((lerp(-RX, RX, u), lerp(.90, 0, v), lerp(2.04, zr, v)+.05*(2*u-1)**2*v-.04*math.sin(math.pi*v)))
    for f in (fr, bk):
        hx_shakes(mb, R, f, (0, 0, 1.6), ex=.25, w=.24, th=.040, cols=HB_SHAKES, lining=HB_LINING, moss=.06)
        for u, sx in ((0, -1), (1, 1)): ch_barge(mb, R, f, u, (sx*.035, 0, .01), HB_WOOD, L3(3, 2, 1), .13)
    ch_ridge(mb, R, -RX-.10, RX+.10, 0, zr+.09, .075, HB_WOOD, .03)
    # bastone dei mazzi
    with tint(mb, HB_DARK): log(mb, R, (-X, Yf+.02, 1.83), (X, Yf+.02, 1.83), .035, .035, wob=.08, seg=3)
    for i, x in enumerate((-.80, -.48, -.16, .16, .48, .80)): hx_bunch(mb, R, x, Yf-.02, 1.82, R.uniform(.56, .66), HB_DRY[(0, 1, 3, 2, 1, 0)[i]])
    # banco
    h = .86; hb_table(mb, R, -X+.04, X-.04, -.42, .46, 0, h, shelf=True)
    for x, y, k, c in ((-.72, -.16, 60, HB_LEAF), (-.28, -.24, 45, HB_DRY[3]), (.14, -.12, 30, HB_DRY[1])): hb_leaves(mb, R, (x, y, h+.01), (.20, .15, .04), k, c, .10, .032, .05)
    hb_mortar(mb, R, -.45, .16, h, .10)
    for x, y, s, c in ((.34, .22, 1.35, '#5E8A6E'), (.50, .12, 1.05, '#8AB0A0'), (.66, .24, 1.55, '#6E8A48'), (.80, .06, 1.15, '#B4763A')): hb_bottle(mb, R, x, y, h, s, c)
    hb_bowl(mb, .72, -.22, h, .15, '#8A5030', '#5E7A34'); hb_jar(mb, R, .95, .22, h, .08, .22, '#A8603A')
    for x, fill in ((-.66, 'l'), (.55, 'd')):
        hb_basket(mb, x, 0, .242, .21, .20)
        hb_leaves(mb, R, (x, 0, .40), (.15, .15, .08), 45, HB_LEAF if fill == 'l' else HB_DRY[1], .10, .035, .8)
    hb_basket(mb, 0, .02, .242, .17, .15)
    hb_jar(mb, R, 0, .02, .34, .09, .18, '#D0AE7A')
    with put(mb, X+.32, -.20, 0): barrel(mb, R, .21, .50, col='#9A5A30')
    hb_basket(mb, X+.28, -.55, 0, .19, .18)
    hb_leaves(mb, R, (X+.28, -.55, .14), (.14, .14, .08), 45, HB_DRY[0], .10, .035, .8)
    cord(mb, [Vector((X+.07, Yf, 1.62)), Vector((X+.10, Yf-.03, 1.48))], .008, CP_ROPE)           # falcetto appeso al palo
    with tint(mb, '#8A5A34'): log(mb, R, (X+.10, Yf-.03, 1.50), (X+.10, Yf-.03, 1.30), .022, .026, seg=1)
    cord(mb, [Vector((X+.10+.14*math.sin(a), Yf-.03, 1.18+.13*math.cos(a))) for a in (lerp(0, 4.0, i/L3(10, 7, 4)) for i in range(L3(11, 8, 5)))], .013, '#8A929C')
    for x, y in ((-X, Yf), (X, Yf), (-X, Yb), (X, Yb)): hb_moss_patch(mb, R, x, y-.06, .03, .12, .08, 3, .08)
    fern(mb, R, -X-.22, -.30, 0, .40)
    cp_grass(mb, R, [(-X-.1, Yf-.08), (-X-.1, Yb+.1), (X+.1, Yb+.1), (X-.1, Yf-.12), (0, Yb+.12)], .55)
    b = [((x-.08, y-.08, 0), (x+.08, y+.08, 2.1)) for x in (-X, X) for y in (Yf, Yb)]+[((-X, -.46, 0), (X, .50, h)), ((X+.08, -.76, 0), (X+.55, .03, .50))]
    return hb_done(mb, b)
# ====================================================================== mortaio sul ceppo
def forest_mortar_stump(R):
    """Ceppo di cedro con il grande mortaio di pietra e il pestello."""
    mb = MB(); r, h = .42, .46
    bark_log(mb, R, (0, 0, -.15), (0, 0, h), r, r*.90, seg=3, caps=(1, 1))
    for i in range(6):
        a = 60*i+R.uniform(-14, 14); k = R.uniform(.85, 1.2); root(mb, R, [polar(r*.62, a, h*.46*k), polar(r*.98, a+3, h*.18*k), polar(r*1.42*k, a+R.uniform(-12, 12), .02), polar(r*1.85*k, a+R.uniform(-18, 18), -.10)], .085, .022, '#94502F')
    hb_mortar(mb, R, -.04, .03, h+.012, .27, '#8A8C8A', pestle=False)
    with tint(mb, '#3E5E2A'): lathe(mb, [(.17, 0, .8), (0, .025, 1.1)], PLASTER, (-.04, .03, h+.012+.27*.96), n=L3(12, 8, 6))
    hb_leaves(mb, R, (-.04, .03, h+.29), (.12, .12, .03), 22, HB_LEAF, .08, .028, .25)
    with tint(mb, '#B87E46'):
        log(mb, R, (-.02, .03, h+.24), (.27, -.07, h+.62), .062, .034, wob=.05, seg=3)
        with put(mb, .27, -.07, h+.62): lathe(mb, [(0, -.03, .7), (.042, -.012, 1), (.045, .02, 1.15), (0, .05, 1)], PLASTER, n=L3(10, 7, 5))
    hb_leaves(mb, R, (.20, -.24, h+.02), (.12, .07, .03), 26, HB_DRY[2], .10, .030, .05)
    hb_jar(mb, R, -.30, -.18, h+.012, .055, .14, '#A8603A')
    for x, y, s in ((-.55, .22, .34), (.52, .30, .30), (.50, -.34, .22)): fern(mb, R, x, y, 0, s)
    for a in (30, 150, 250, 330):
        p = polar(r*1.1, a); hb_moss_patch(mb, R, p.x, p.y, .05, .14, .14, 4, .08)
    cp_grass(mb, R, [(math.cos(a)*.68, math.sin(a)*.68) for a in (.6, 2.0, 3.5, 4.6, 5.6)], .55)
    return hb_done(mb, [((-.42, -.42, 0), (.42, .42, h)), ((-.30, -.22, h), (.26, .30, h+.36))])
# ====================================================================== panca della guarigione
def forest_healing_bench(R):
    """Panca di un tronco spaccato su due ciocchi, spalliera di rami, coperta, cuscino e ciotola di decotto."""
    mb = MB(); X = .98; SZ = .45
    bark_log(mb, R, (-X, 0, .30), (X, 0, .30), .25, .25, top=.60, seg=5, col='#9C5432')
    for x in (-.64, .64):
        bark_log(mb, R, (x, 0, -.12), (x, 0, .12), .19, .17, seg=2, col='#8A4A2C', caps=(0, 1))
        with tint(mb, HB_DARK):
            log(mb, R, (x, .24, -.10), (x, .34, 1.02), .060, .048, wob=.12, seg=3)
            log(mb, R, (x, .06, .32), (x, .29, .40), .04, seg=1)
    with tint(mb, '#B06A3C'):
        log(mb, R, (-X-.02, .27, .78), (X+.02, .27, .76), .085, .08, wob=.14, seg=5)
        log(mb, R, (-X+.14, .24, .59), (X-.12, .24, .60), .05, .045, wob=.18, seg=4)
    for x in (-.64, .64): hb_wrap(mb, x, .29, .77, .095, 3)
    # coperta verdeazzurra a righe sul sedile, con la frangia
    cx, w = .42, .66
    def f(u, v):
        x = cx-w/2+w*u; s = v*.80
        if s < .40: return Vector((x, .19-s, SZ+.022+.008*math.sin(u*11+v*5)))
        d = s-.40; return Vector((x+.012*math.sin(d*9), -.21-.055*min(1, d*9)-.018*math.sin(u*math.pi*3)*min(1, d*4), SZ+.022-max(0, d-.03)))
    cp_cloth(mb, f, L3(9, 6, 3), L3(16, 9, 5), '#2F6E70', out=-1)
    cp_motif(mb, f, cp_stripe(.04, .96, .62, .66, 6)+cp_stripe(.04, .96, .86, .90, 6)+cp_stripe(.10, .16, .02, .98, 1)+cp_stripe(.84, .90, .02, .98, 1), HB_GOLD, -1, sub=L3(5, 3, 1))
    cp_motif(mb, f, [[(.2+.15*i, .76), (.275+.15*i, .71), (.35+.15*i, .76), (.275+.15*i, .81)] for i in range(4)], '#E8D8B0', -1)
    cp_fringe(mb, R, f, 1., 20, .07, HB_GOLD)
    cp_puff(mb, R, (.66, .12, SZ+.15), (.40, .17, .27), '#B4603C', p=3.6, rough=.05, rz=-6)
    # ciotola di decotto con il cucchiaio e un mazzetto
    hb_bowl(mb, -.42, -.04, SZ+.002, .14, '#8A5030', '#7A9A3A')
    with tint(mb, '#C98E52'): log(mb, R, (-.40, -.04, SZ+.085), (-.20, -.13, SZ+.17), .013, .016, wob=.05, seg=1)
    hb_leaves(mb, R, (-.74, -.03, SZ+.015), (.11, .08, .02), 24, HB_DRY[2], .12, .030, .1)
    cord(mb, [Vector((-.76, -.10, SZ+.02)), Vector((-.73, .02, SZ+.045)), Vector((-.71, .05, SZ+.02))], .008, CP_ROPE)
    for x in (-.66, .62): hb_moss_patch(mb, R, x, -.14, .04, .16, .08, 5, .08)
    hb_moss_patch(mb, R, -.90, .02, .50, .09, .09, 3, .065)
    fern(mb, R, -X-.12, .22, 0, .34); fern(mb, R, X+.10, .18, 0, .30)
    cp_grass(mb, R, [(-.95, -.14), (-.4, .2), (.2, .3), (.95, -.1), (.8, .34)], .5)
    return hb_done(mb, [((-X, -.22, 0), (X, .19, SZ)), ((-X-.04, .20, 0), (X+.04, .38, 1.02))])
HERBALIST = {n_: ch_seeded(f_, 9700+k_*19) for k_, (n_, f_) in enumerate((
    ("forest_herb_house", forest_herb_house), ("forest_spring_pool", forest_spring_pool), ("forest_herb_bed", forest_herb_bed), ("forest_herb_bed_b", forest_herb_bed_b),
    ("forest_herb_stand", forest_herb_stand), ("forest_mortar_stump", forest_mortar_stump), ("forest_healing_bench", forest_healing_bench)))}
