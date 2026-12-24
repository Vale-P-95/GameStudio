# ---------- Scrivenhold, ovest del viale (tavola estensione 6): chiostro di riposo a moduli e giardino di lettura.
# Calcare chiaro (superficie stone_city), quercia, ferro, ardesia; lanterne col solo vetro acceso, nessuna luce aggiunta.
# Chiostro: passo 4 m, galleria profonda 3 m, orlo del terrazzo a 3,86 m. Fronte (giardino) verso -Y.
# La campata ha una colonna intera in x = 0 e due mezze colonne ai capi: affiancate fanno colonne intere. L'angolo (3 x 3 m) sta
# in NO a rz 0 (muri esterni -X e +Y), NE rz -90, SE rz 180, SO rz 90; le gallerie si aprono su +X e -Y.
WC_ZS, WC_R, WC_TOP, WC_YF, WC_YI = 2.42, .83, 3.86, -1.50, -1.06
WC_OAK, WC_OAK2, WC_GREEN = '#7A5236', '#5E3F2A', ('#4F7A38', '#6E9446', '#3D612E')

def wc_turn(mb, prof, cx=0., cy=0., n=12, a0=0., a1=360., k=1.):
    """Solido di rivoluzione in calcare: prof = [(raggio, z)] dal basso; a0..a1 in gradi per mezze colonne."""
    m = max(2, round(n*(a1-a0)/360))
    for j, ((r0, z0), (r1, z1)) in enumerate(zip(prof, prof[1:])):
        for i in range(m):
            b0, b1 = math.radians(lerp(a0, a1, i/m)), math.radians(lerp(a0, a1, (i+1)/m)); am = (b0+b1)/2
            P_ = [(cx+r*math.cos(b), cy+r*math.sin(b), z) for r, b, z in ((r0, b0, z0), (r0, b1, z0), (r1, b1, z1), (r1, b0, z1))]
            P_ = [p for q, p in enumerate(P_) if math.dist(p, P_[q-1]) > 1e-4]
            if len(P_) < 3: continue
            ax = 'xy' if abs(z1-z0) < abs(r1-r0) else 'yz' if abs(math.cos(am)) > abs(math.sin(am)) else 'xz'
            lface(mb, P_, k*(.96+.08*((i+j) % 2))*(.92+.14*max(0, -math.sin(am))), ax)

def wc_column(mb, R, x, y, half=0):
    """Colonna del portico: plinto, toro, fusto rastremato con anello, capitello a foglie e abaco. half = +1 resta la meta' verso +X, -1 verso -X."""
    a0, a1 = {0: (0, 360), 1: (-90, 90), -1: (90, 270)}[half]; n = L3(12, 8, 6)
    def slab(h, z0, z1, k): lbox(mb, x-(h if half <= 0 else 0), x+(h if half >= 0 else 0), y-h, y+h, z0, z1, k)
    slab(.25, -.1, .15, .98)
    wc_turn(mb, [(.21, .15), (.235, .20), (.21, .25), (.175, .27), (.185, .31), (.165, .34), (.148, 1.15), (.175, 1.18), (.175, 1.23), (.145, 1.26), (.132, 2.02), (.17, 2.05), (.17, 2.09), (.135, 2.11), (.16, 2.20), (.23, 2.30)], x, y, n, a0, a1, 1.04)
    slab(.25, 2.30, WC_ZS, 1.14)
    if C.lod < 2:                                                                                  # foglie d'angolo del capitello
        for q in range(8):
            a = math.pi*q/4+math.pi/8
            if half and math.cos(a)*half < 0: continue
            c, s_ = math.cos(a), math.sin(a); t = Vector((-s_, c, 0))*.052
            b = Vector((x+.150*c, y+.150*s_, 2.11)); m = Vector((x+.205*c, y+.205*s_, 2.24)); e = Vector((x+.255*c, y+.255*s_, 2.23))
            lface(mb, [tuple(b-t), tuple(b+t), tuple(m+t*.7), tuple(m-t*.7)], 1.2); lface(mb, [tuple(m-t*.7), tuple(m+t*.7), tuple(e)], 1.02)
    if half: lface(mb, [(x, y+.14*half, .34), (x, y-.14*half, .34), (x, y-.13*half, 2.05), (x, y+.13*half, 2.05)], .9, 'yz')

def wc_voussoirs(mb, cx, r, zs, ring, d, k=1.06, m=None):
    """Ghiera di conci sul piano y = 0, sporgente d verso -Y, con la chiave piu' alta."""
    m = m or L3(13, 9, 5)
    for i in range(m):
        a = math.pi*(i+.5)/m; key = i == m//2
        with put(mb, cx-r*math.cos(a), 0, zs+r*math.sin(a), 0, 0, math.degrees(a)-90):
            w = (r+ring*.5)*math.tan(math.pi/2/m); lbox(mb, -w+.006, w-.006, -d-(.05 if key else 0), .02, 0, ring+(.09 if key else 0), k+.08*(i % 2))

def wc_soffit(mb, cx, r, zs, y0, y1, k=.72):
    n = L3(12, 8, 6); A = arc(cx, r, zs, n)
    for (xa, za), (xb, zb) in zip(A, A[1:]):
        lface(mb, [(xa, y0, za), (xa, y1, za), (xb, y1, zb), (xb, y0, zb)], k, 'xy' if abs(xb-xa) > abs(zb-za) else 'yz')

def wc_arcade(mb, R, x0, x1, centers):
    """Parete d'arcata (y da -1,50 a -1,06) sopra le colonne: timpani, intradossi, doppia ghiera sul fronte, ghiera semplice dietro."""
    cols = [(c, WC_R, [(WC_ZS, WC_ZS)]) for c in centers]
    with put(mb, 0, WC_YF, 0): lwall(mb, x0, x1, WC_ZS, 3.58, cols, 1.0)
    with put(mb, 0, WC_YI, 0, 180): lwall(mb, -x1, -x0, WC_ZS, 3.58, [(-c, h, o) for c, h, o in cols], .9)
    for c in centers:
        wc_soffit(mb, c, WC_R, WC_ZS, WC_YF, WC_YI)
        with put(mb, 0, WC_YF, 0):
            wc_voussoirs(mb, c, WC_R, WC_ZS, .17, .07)
            if C.lod < 2: wc_voussoirs(mb, c, WC_R+.175, WC_ZS, .06, .12, 1.18, L3(17, 11, 7))
        with put(mb, 0, WC_YI, 0, 180): wc_voussoirs(mb, -c, WC_R, WC_ZS, .17, .05, .98, L3(11, 7, 5))

def wc_medallion(mb, x, y, z, r=.13):
    with put(mb, x, y, z, 0, 90):
        wc_turn(mb, [(r, 0), (r*.95, .04), (r*.72, .045), (r*.55, .018), (r*.22, .05), (0, .06)], n=L3(12, 8, 6), k=1.06)

def wc_vault(mb, R, cx, cy, rx, ry, h=.95):
    """Volta a crociera: inviluppo di due botti, vista da sotto, con costoloni diagonali e chiave."""
    n = L3(10, 6, 4)
    def p(u, v):
        a, b = 2*u-1, 2*v-1
        return (cx+rx*a, cy+ry*b, WC_ZS+h*max(math.sqrt(max(0, 1-a*a)), math.sqrt(max(0, 1-b*b))))
    for i in range(n):
        for j in range(n):
            q = [p(i/n, j/n), p(i/n, (j+1)/n), p((i+1)/n, (j+1)/n), p((i+1)/n, j/n)]
            lface(mb, q, .80+.05*((i+j) % 2), 'xy')
    if C.lod < 2:
        with tint(mb, '#B7AE9C'):
            for sg in (-1, 1): cord(mb, [Vector(p(i/12, i/12 if sg > 0 else 1-i/12))-Vector((0, 0, .03)) for i in range(13)], .045, '#B7AE9C')
    wc_turn(mb, [(0, WC_ZS+h-.14), (.09, WC_ZS+h-.10), (.13, WC_ZS+h-.03), (.13, WC_ZS+h)], cx, cy, 8)

def wc_cross_arch(mb, R, x0, x1, yc=.02, half=1.08):
    """Arco trasversale della galleria (piano YZ), spesso da x0 a x1, con timpani fino sotto il terrazzo."""
    with put(mb, x0, yc, 0, 90):                                                                   # X locale = Y del mondo, -Y locale = +X
        w = x1-x0
        with put(mb, 0, -w, 0): lwall(mb, -half, half, WC_ZS, 3.72, [(0, half-.13, [(WC_ZS, WC_ZS)])], .92)
        with put(mb, 0, 0, 0, 180): lwall(mb, -half, half, WC_ZS, 3.72, [(0, half-.13, [(WC_ZS, WC_ZS)])], .92)
        wc_soffit(mb, 0, half-.13, WC_ZS, -w, 0, .75)
        with put(mb, 0, -w, 0): wc_voussoirs(mb, 0, half-.13, WC_ZS, .12, .03, 1.0, L3(13, 9, 5))

def wc_blocks(mb, R, x0, x1, z0, z1, rows=None):
    """Muro di conci di calcare: fronte verso -Y a y = 0, spessore 0,40, con anima scura dietro le fughe."""
    lbox(mb, x0+.01, x1-.01, .03, .37, z0+.01, z1-.01, .55)
    n = rows or max(1, round((z1-z0)/L3(.42, .6, 1.2)))
    for j in range(n):
        a, b = lerp(z0, z1, j/n), lerp(z0, z1, (j+1)/n); x = x0
        while x < x1-.01:
            w = R.uniform(.55, 1.0)*L3(1, 1.5, 3.); w = x1-x if x1-x-w < .3 else w
            lbox(mb, x+.005, x+w-.005, R.uniform(-.014, .008), .40-R.uniform(-.008, .012), a+.005, b-.005, R.choice((.92, .98, 1.02, 1.08))); x += w

def wc_floor(mb, R, x0, x1, y0, y1, nx, ny, z=.05):
    for i in range(nx):
        for j in range(ny):
            off = 0 if j % 2 == 0 else .5
            a, b = x0+(x1-x0)*max(0, i-off*.5)/nx, x0+(x1-x0)*min(nx, i+1-off*.5 if i < nx-1 else nx)/nx
            lbox(mb, a+.007, b-.007, lerp(y0, y1, j/ny)+.007, lerp(y0, y1, (j+1)/ny)-.007, -.12, z-R.uniform(0, .012), R.uniform(.72, .9))

def wc_cornice(mb, x0, x1):
    """Cornicione (sul piano y = 0, sporge verso -Y) con dentelli."""
    lcourse(mb, x0, x1, 3.56, ((.10, .08), (.10, .16), (.10, .24)))
    n = max(1, round((x1-x0)/L3(.25, .4, 1.)))
    for i in range(n if C.lod < 2 else 0): a = lerp(x0, x1, (i+.5)/n); lbox(mb, a-.05, a+.05, -.14, 0, 3.49, 3.57, .95)

def wc_parapet(mb, R, x0, x1, posts=()):
    """Parapetto pieno del terrazzo sul piano y = 0 (verso +Y per 0,26): zoccolo, specchiature incorniciate, copertina; posts = (x, mezza -1/0/1)."""
    lbox(mb, x0, x1, -.04, .28, WC_TOP, WC_TOP+.10, 1.04)
    n = max(1, round((x1-x0)/1.0))
    for i in range(n):
        a, b = lerp(x0, x1, i/n)+.004, lerp(x0, x1, (i+1)/n)-.004
        lbox(mb, max(a, x0+.025), min(b, x1-.025), .04, .22, WC_TOP+.10, WC_TOP+.55, .84)
        for zz in (WC_TOP+.10, WC_TOP+.47): lbox(mb, a, b, 0, .26, zz, zz+.08, 1.06)
        for u, v in ((a, a+.10), (b-.10, b)): lbox(mb, u, v, .01, .25, WC_TOP+.18, WC_TOP+.47, 1.02)
        if C.lod < 2 and b-a > .5: wc_medallion(mb, (a+b)/2, .04, WC_TOP+.325, .09)
    m = max(1, round((x1-x0)/1.25))
    for i in range(m): lbox(mb, lerp(x0, x1, i/m)+.004, lerp(x0, x1, (i+1)/m)-.004, -.08, .32, WC_TOP+.55, WC_TOP+.68, 1.12+.05*(i % 2))
    for x, h in posts:
        e = lambda w: (x-(w if h <= 0 else 0), x+(w if h >= 0 else 0))
        lbox(mb, *e(.19), -.09, .33, WC_TOP, WC_TOP+.72, 1.0); lbox(mb, *e(.23), -.13, .37, WC_TOP+.72, WC_TOP+.83, 1.16)
        if h == 0: wc_turn(mb, [(.11, WC_TOP+.83), (.07, WC_TOP+.87), (.12, WC_TOP+.96), (.09, WC_TOP+1.03), (0, WC_TOP+1.10)], x, .12, L3(10, 8, 6), k=1.1)

def wc_terrace(mb, R, x0, x1, y0, y1, nx, ny):
    for i in range(nx):
        for j in range(ny):
            lbox(mb, lerp(x0, x1, i/nx)+.005, lerp(x0, x1, (i+1)/nx)-.005, lerp(y0, y1, j/ny)+.005, lerp(y0, y1, (j+1)/ny)-.005, 3.70, WC_TOP-R.uniform(0, .01), R.uniform(.74, .9))

def wc_book(mb, R, x, y, z, w=.24, d=.17, h=.05, rz=0, col=None):
    with put(mb, x, y, z, rz):
        with tint(mb, col or R.choice(('#8A3E36', '#3E5478', '#4F6A3C', '#7A5A34'))):
            cut_box(mb, -w/2, w/2, -d/2, d/2, .012, .012, 1., .003); cut_box(mb, -w/2, w/2, -d/2, d/2, h, .012, 1.05, .003); cut_box(mb, -w/2, -w/2+.025, -d/2, d/2, h-.012, h-.024, .9, .002)
        with tint(mb, '#E9DDC0'): cut_box(mb, -w/2+.02, w/2-.012, -d/2+.012, d/2-.012, h-.012, h-.024, 1., .002)

def wc_cushion(mb, R, x, y, z, w, d, col):
    f = lambda u, v: Vector((x+w*(u-.5)*(1-.06*math.sin(math.pi*v)), y+d*(v-.5)*(1-.08*math.sin(math.pi*u)), z+.02+.085*(math.sin(math.pi*u)*math.sin(math.pi*v))**.45))
    with tint(mb, col): sheet(mb, f, L3(8, 5, 3), L3(5, 3, 2), PLASTER, lambda u, v: .80+.22*math.sin(math.pi*u)*math.sin(math.pi*v), flip=False)
    if C.lod == 0:
        pts = [f(t, 0) for t in (0, .25, .5, .75, 1)]+[f(1, t) for t in (.5, 1)]+[f(t, 1) for t in (.75, .5, .25, 0)]+[f(0, .5), f(0, 0)]
        cord(mb, [p+Vector((0, 0, .006)) for p in pts], .012, '#C9A050')

def wc_bay(kind):
    def go(R):
        """Campata del portico, 4 x 3 m, alta 4,9: due archi su colonne, galleria con volte a crociera, muro di fondo, terrazzo col parapetto.
        a = panca di pietra con cuscini e nicchia accesa; b = porta di quercia e scaffale di libri a muro."""
        mb = MB()
        wc_floor(mb, R, -2, 2, -1.50, 1.12, L3(7, 6, 2), L3(5, 4, 2))
        lbox(mb, -2, 2, -1.62, -1.46, -.12, .03, .95)
        for x, h in ((-2, 1), (0, 0), (2, -1)): wc_column(mb, R, x, -1.28, h)
        wc_arcade(mb, R, -2, 2, (-1, 1))
        with put(mb, 0, WC_YF, 0):
            wc_cornice(mb, -2, 2)
            if C.lod < 2:
                wc_medallion(mb, 0, 0, 3.22, .17)
                for x in (-1.78, -.24, .24, 1.78): wc_medallion(mb, x, 0, 3.30, .075)
                for i in range(10): a = math.pi*(i+.5)/5; wc_medallion(mb, .235*math.cos(a), -.005, 3.22+.235*math.sin(a), .032)
            wc_parapet(mb, R, -2, 2, ((-2, 1), (0, 0), (2, -1)))
        wc_cross_arch(mb, R, -2.0, -1.85); wc_cross_arch(mb, R, -.15, .15); wc_cross_arch(mb, R, 1.85, 2.0)
        for x in (-1, 1): wc_vault(mb, R, x, .02, 1.0, 1.08)
        wc_terrace(mb, R, -2, 2, -1.26, 1.50, 4, L3(4, 3, 2))
        # muro di fondo: fronte interno a y = 1,10, esterno a 1,50
        with put(mb, 0, 1.10, 0):
            wc_blocks(mb, R, -2, 2, -.12, 3.70)
            for x, h in ((-2, 1), (0, 0), (2, -1)):                                               # lesene e peducci sotto gli archi trasversali
                e = lambda w: (x-(w if h <= 0 else 0), x+(w if h >= 0 else 0))
                lbox(mb, *e(.15), -.09, .02, 0, 2.20, 1.06); lbox(mb, *e(.19), -.13, .02, 0, .26, 1.0); lbox(mb, *e(.19), -.14, .02, 2.20, 2.32, 1.12); lbox(mb, *e(.23), -.18, .02, 2.32, WC_ZS, 1.16)
        with put(mb, 0, 1.50, 0, 180):                                                             # prospetto esterno
            for x in (-1, 1):
                wc_voussoirs(mb, x, .55, 1.9, .16, .06, 1.04, L3(11, 7, 5))
                for sg in (-1, 1): lbox(mb, x+sg*.63-.08, x+sg*.63+.08, -.06, .02, .55, 1.9, 1.05)
                lbox(mb, x-.75, x+.75, -.10, .02, .43, .55, 1.12)
            lcourse(mb, -2, 2, -.1, ((.20, .08), (.12, .05))); wc_cornice(mb, -2, 2)
        lbox(mb, -2, 2, 1.30, 1.55, 3.70, WC_TOP+.06, 1.05); lbox(mb, -2, 2, 1.27, 1.58, WC_TOP+.06, WC_TOP+.20, 1.14)
        if kind == 'a':
            for i in range(3): a, b = lerp(-1.78, -.22, i/3), lerp(-1.78, -.22, (i+1)/3); lbox(mb, a+.004, b-.004, .60, 1.12, .40, .50, 1.14)
            for x in (-1.70, -1.0, -.30): lbox(mb, x-.08, x+.08, .66, 1.10, .0, .40, .96); wc_turn(mb, [(.09, .05), (.12, .16), (.08, .27), (.11, .40)], x, .68, 8)
            wc_cushion(mb, R, -1.40, .84, .50, .62, .42, '#96302C'); wc_cushion(mb, R, -.62, .84, .50, .55, .42, '#3E5478')
            wc_book(mb, R, -.98, .76, .50, rz=14); wc_book(mb, R, -.99, .77, .55, .20, .15, .045, -8)
            with put(mb, -1.0, 1.09, 0):                                                          # nicchia con lume
                with tint(mb, '#FFC45C'), fired(True): mb.add([(x_, 0, z_) for x_, z_ in ((-.26, 1.35), (.26, 1.35))]+[(x_, 0, z_) for x_, z_ in arc(0, .26, 1.80, 8)[::-1]], [tuple(range(11))], [uv(LITC, .5, .35)]*11, [.55]*11, smooth=False)
                wc_voussoirs(mb, 0, .26, 1.80, .12, .10, 1.1, L3(9, 7, 5))
                for sg in (-1, 1): lbox(mb, sg*.32-.06, sg*.32+.06, -.10, .02, 1.35, 1.80, 1.08)
                lbox(mb, -.44, .44, -.20, .02, 1.23, 1.35, 1.16)
                lst_lamp(mb, R, -.06, -.11, 1.35, .9); wc_book(mb, R, .17, -.10, 1.35, .10, .16, .20, 4)
            with put(mb, 1.0, 1.09, 0): lst_banner(mb, R, 0, 2.55, 1.55, .62, -.10)
            lbox(mb, .45, 1.55, .66, 1.08, 0, .34, 1.0); lbox(mb, .40, 1.60, .62, 1.10, .34, .42, 1.14)
            bushes(mb, R, ((.75, .86, .30, .28), (1.28, .86, .30, .34)), WC_GREEN, '#E9E2D0')
        else:
            with put(mb, -1.0, 1.07, 0):
                lbox(mb, -.70, .70, -.28, .03, .0, .08, 1.0)
                with tint(mb, WC_OAK):
                    out = [(-.55, .08)]+[(x_, z_) for x_, z_ in arc(0, .55, 1.82, L3(12, 8, 6))]+[(.55, .08)]
                    mb.add([(x_, -.02, z_) for x_, z_ in out], [tuple(range(len(out)))], [uv(PLASTER, .2+x_*.4, z_*.3) for x_, z_ in out], [.55]*len(out), smooth=False)
                    for i in range(6):
                        xm = -.55+(i+.5)*1.1/6; top = 1.82+math.sqrt(max(0, .55**2-(abs(xm)+.085)**2))
                        plank(mb, R, (xm, -.055, (top+.08)/2), (1.1/6-.012, .06, top-.08), long=2)
                with tint(mb, KIRON):
                    for z_ in (.45, 1.55): cut_box(mb, -.53, .40, -.10, -.085, z_+.07, .07, 1.)
                    for i in range(L3(6, 4, 0)):
                        for z_ in (.45, 1.55): boulder(mb, R, (-.45+i*.17, -.11, z_+.01), (.045, .03, .045), .1)
                    cord(mb, [Vector((.34+.07*math.cos(a), -.11, 1.05+.07*math.sin(a))) for a in (2*math.pi*i/10 for i in range(11))], .014, KIRON)
                wc_voussoirs(mb, 0, .55, 1.82, .18, .12, 1.08)
                for sg in (-1, 1): lbox(mb, sg*.64-.09, sg*.64+.09, -.12, .02, 0, 1.82, 1.05); lbox(mb, sg*.64-.12, sg*.64+.12, -.15, .02, 1.72, 1.84, 1.15)
            with put(mb, 1.0, 1.10, 0):                                                           # scaffale di libri
                with tint(mb, WC_OAK2):
                    for sg in (-1, 1): plank(mb, R, (sg*.66, -.14, 1.05), (.07, .28, 2.0), long=2)
                    for z_ in (.12, .62, 1.12, 1.62, 2.05): plank(mb, R, (0, -.14, z_), (1.38, .30, .055))
                for row, z_ in enumerate((.15, .65, 1.15, 1.65)):
                    x_ = -.60; q = 0
                    while x_ < .52:
                        w_ = R.uniform(.055, .095)*L3(1, 1.3, 3.); h_ = R.uniform(.27, .40)
                        if (q+row*3) % 8 != 6:
                            with tint(mb, R.choice(('#8A3E36', '#3E5478', '#4F6A3C', '#7A5A34', '#C9B48A', '#5A2620'))): cut_box(mb, x_, x_+w_, -.24+R.uniform(0, .03), -.04, z_+h_, h_, 1., .008)
                            if C.lod == 0:
                                with tint(mb, '#C9A050'): cut_box(mb, x_+.008, x_+w_-.008, -.247, -.235, z_+h_-.06, .022, 1., .002)
                        x_ += w_+.006; q += 1
                wc_voussoirs(mb, 0, .69, 2.05, .10, .10, 1.1, L3(13, 9, 5))
            wall_lamp(mb, R, 0, 1.95, 1.0)
        with put(mb, -.02 if kind == 'a' else 1.78, -1.34, 0): vines(mb, R, (0,), 2.5 if kind == 'a' else 3.2, d=.12, spread=.07, dens=3.0, cols=WC_GREEN)
        lst_hung(mb, R, -1.0 if kind == 'a' else 1.0, .02, 3.25, .35, 1.05); lst_hung(mb, R, 1.0 if kind == 'a' else -1.0, .02, 3.25, .50, .8)
        with put(mb, 0, WC_YF, 0):                                                                 # edera dal terrazzo
            if kind == 'a':
                def f(u, v): return Vector((-2+1.1*u+.2*v, -.30+.16*(1-v)*v, WC_TOP+.70-1.35*v*(.35+.65*abs(math.sin(u*5.3))))), Vector((0, -1, .35))
                ivy(mb, R, f, 290, .10, WC_GREEN)
            else:
                def f(u, v): return Vector((.55+1.3*u, -.30+.10*v, WC_TOP+.70-.75*v*(.3+.7*abs(math.sin(u*7))))), Vector((0, -1, .35))
                ivy(mb, R, f, 200, .10, WC_GREEN)
        hidden_tuft(mb, R, 1.30, 1.0)
        B = [((-2, -1.50, -.12), (-1.78, -1.06, 2.42)), ((-.22, -1.50, -.12), (.22, -1.06, 2.42)), ((1.78, -1.50, -.12), (2, -1.06, 2.42)),
             ((-2, 1.08, -.12), (2, 1.50, 3.70)), ((-2, -1.50, 3.40), (2, 1.50, WC_TOP)), ((-2, -1.55, WC_TOP), (2, -1.20, WC_TOP+.70)), ((-2, 1.27, WC_TOP), (2, 1.58, WC_TOP+.20))]
        if kind == 'a': B += [((-1.80, .60, 0), (-.20, 1.10, .52)), ((.42, .64, 0), (1.58, 1.10, .80))]
        else: B += [((.30, .80, 0), (1.70, 1.10, 2.08))]
        return mb, B
    return go

def wc_corner(R):
    """Angolo del chiostro, 3 x 3 m: muri esterni -X e +Y, pilone d'angolo interno con vaso e fiamma di pietra, volta a crociera, terrazzo."""
    mb = MB()
    wc_floor(mb, R, -1.12, 1.50, -1.50, 1.12, L3(3, 3, 2), L3(4, 4, 2))
    px, py = 1.24, -1.24
    lbox(mb, px-.34, px+.34, py-.34, py+.34, -.12, .24, .98); lbox(mb, px-.30, px+.30, py-.30, py+.30, .24, .34, 1.12)
    for j in range(5): a, b = lerp(.34, 2.22, j/5), lerp(.34, 2.22, (j+1)/5); lbox(mb, px-.26, px+.26, py-.26, py+.26, a+.004, b-.004, .96+.08*(j % 2))
    lbox(mb, px-.31, px+.31, py-.31, py+.31, 2.22, 2.30, 1.12); lbox(mb, px-.34, px+.34, py-.34, py+.34, 2.30, WC_ZS, 1.16)
    lbox(mb, px-.26, px+.26, py-.26, py+.26, WC_ZS, 3.58, 1.02)
    for cx, cy in ((px, py+.30), (px-.30, py)): wc_turn(mb, [(.11, .24), (.12, .30), (.085, .34), (.075, 2.05), (.11, 2.10), (.085, 2.14), (.14, 2.30)], cx, cy, L3(10, 8, 6))
    with put(mb, 0, WC_YF, 0): wc_cornice(mb, .95, 1.50)
    with put(mb, 1.50, 0, 0, 90): wc_cornice(mb, -1.50, -.95)
    wc_cross_arch(mb, R, 1.35, 1.50)
    lbox(mb, -1.13, -1.04, -1.49, -1.36, WC_ZS, 3.70, .9)
    with put(mb, 0, 0, 0, -90): wc_cross_arch(mb, R, 1.35, 1.50, -.02, 1.08)
    wc_vault(mb, R, -.02, .02, 1.08, 1.08)
    wc_terrace(mb, R, -1.50, 1.50, -1.50, 1.50, L3(3, 3, 2), L3(3, 3, 2))
    with put(mb, 0, 1.10, 0): wc_blocks(mb, R, -1.50, 1.50, -.12, 3.70)
    with put(mb, -1.10, 0, 0, 90): wc_blocks(mb, R, -1.50, 1.10, -.12, 3.70)
    # prospetti esterni
    for rz, x0, x1, ox, oy in ((180, -1.5, 1.5, 0, 1.50), (-90, -1.5, 1.5, -1.50, 0)):
        with put(mb, ox, oy, 0, rz):
            lcourse(mb, x0, x1, -.1, ((.20, .08), (.12, .05))); wc_cornice(mb, x0, x1)
            wc_voussoirs(mb, 0, .55, 1.9, .16, .06, 1.04, L3(11, 7, 5))
            for sg in (-1, 1): lbox(mb, sg*.63-.08, sg*.63+.08, -.06, .02, .55, 1.9, 1.05)
            lbox(mb, -.75, .75, -.10, .02, .43, .55, 1.12)
    for z_ in range(9): lbox(mb, -1.57, -1.20+.10*(z_ % 2), 1.30-.10*(z_ % 2), 1.57, -.1+z_*.42, -.1+(z_+1)*.42-.008, 1.1)   # cantonali
    with put(mb, -1.50, 0, 0, -90): wc_parapet(mb, R, -1.47, 1.47, ((-1.30, 0), (1.30, 0)))
    with put(mb, 0, 1.50, 0, 180): wc_parapet(mb, R, -1.50, 1.20, ())
    # pilone sul terrazzo: dado, vaso e fiamma di pietra
    lbox(mb, px-.30, px+.30, py-.30, py+.30, WC_TOP, 4.72, 1.02); lbox(mb, px-.37, px+.37, py-.37, py+.37, 4.72, 4.86, 1.16); lbox(mb, px-.33, px+.33, py-.33, py+.33, WC_TOP, WC_TOP+.12, 1.1)
    for rz in (0, 90, 180, -90):
        with put(mb, px, py, 0, rz): wc_medallion(mb, 0, -.30, 4.33, .15)
    wc_turn(mb, [(.20, 4.86), (.10, 4.94), (.11, 5.00), (.26, 5.16), (.29, 5.28), (.22, 5.34), (.25, 5.38), (.14, 5.46), (.07, 5.52), (.10, 5.62), (.05, 5.76), (0, 5.86)], px, py, L3(12, 8, 6), k=1.08)
    # dentro: sedile ad angolo e lume
    for x0, x1, y0, y1 in ((-1.10, -.62, -.55, .62), (-1.10, .30, .62, 1.10)):
        lbox(mb, x0, x1, y0, y1, .40, .50, 1.14); lbox(mb, x0+.04, x1-.08, y0+.08, y1-.04, 0, .40, .86)
    wc_cushion(mb, R, -.72, .80, .50, .55, .48, '#96302C'); wc_book(mb, R, -.86, .18, .50, rz=70); wc_book(mb, R, -.85, .20, .55, .20, .15, .045, 55)
    lst_lamp(mb, R, -.20, .86, .50, 1.1)
    with put(mb, -1.09, -.10, 0, 90): lst_banner(mb, R, 0, 2.45, 1.45, .62, -.10)
    lst_hung(mb, R, -.02, .02, 3.22, .42, 1.15)
    with put(mb, -.45, 1.50, 0, 180): vines(mb, R, (-.55, .25), 3.4, d=.10, spread=.22, dens=2.0, cols=WC_GREEN)
    with put(mb, -1.50, .10, 0, -90): vines(mb, R, (.6,), 2.6, d=.10, spread=.20, dens=1.8, cols=WC_GREEN)
    def f(u, v): return Vector((-1.62-.02*v, 1.45-1.5*u, WC_TOP+.70-1.9*v*(.3+.7*abs(math.sin(u*6))))), Vector((-1, 0, .35))
    ivy(mb, R, f, 220, .11, WC_GREEN)
    hidden_tuft(mb, R, 1.30, 1.0)
    return mb, [((px-.34, py-.34, -.12), (px+.34, py+.34, 3.58)), ((-1.50, 1.08, -.12), (1.50, 1.50, 3.70)), ((-1.50, -1.50, -.12), (-1.08, 1.10, 3.70)),
                ((-1.50, -1.50, 3.40), (1.50, 1.50, WC_TOP)), ((-1.58, -1.50, WC_TOP), (-1.22, 1.50, WC_TOP+.70)), ((-1.50, 1.22, WC_TOP), (1.20, 1.58, WC_TOP+.70)),
                ((px-.37, py-.37, WC_TOP), (px+.37, py+.37, 4.86)), ((-1.10, -.55, 0), (-.62, .62, .52)), ((-1.10, .62, 0), (.30, 1.10, .52))]

def wc_well(R):
    """Vera da pozzo del chiostro: due gradini ottagonali, vera scolpita, acqua, archetto di ferro con carrucola, fune e secchio. 2,6 x 2,6 x 2,8 m."""
    mb = MB(); T = 22.5
    for r, z0, z1 in ((1.30, -.10, .13), (1.02, .13, .27)):
        for i in range(8):                                                                         # lastre del gradino a spicchi
            a, b = math.radians(T+45*i+.35), math.radians(T+45*(i+1)-.35); ri = .55; k = R.uniform(.82, 1.02)
            o0, o1 = (r*math.cos(a), r*math.sin(a)), (r*math.cos(b), r*math.sin(b)); i0, i1 = (ri*math.cos(a), ri*math.sin(a)), (ri*math.cos(b), ri*math.sin(b))
            lface(mb, [(*i0, z1), (*o0, z1), (*o1, z1), (*i1, z1)], k, 'xy')
            lface(mb, [(*o0, z0), (*o1, z0), (*o1, z1-.025), (*o0, z1-.025)], k*.92, 'xz' if i % 4 in (1, 2) else 'yz')
            lface(mb, [(*o0, z1-.025), (*o1, z1-.025), (o1[0]*.985, o1[1]*.985, z1), (o0[0]*.985, o0[1]*.985, z1)], k*1.2, 'xy')
    wc_turn(mb, [(.80, .27), (.80, .36), (.74, .40), (.68, .44), (.66, .48), (.66, .84), (.70, .87), (.78, .91), (.80, .99), (.76, 1.02), (.54, 1.02), (.51, .98), (.51, .40)], 0, 0, 8, T, T+360, 1.04)
    for i in range(8):                                                                             # specchiature e colonnine agli spigoli
        a = math.radians(45*i)
        with put(mb, 0, 0, 0, 45*i+90):
            d = -.66*math.cos(math.pi/8)
            for x0, x1, z0, z1 in ((-.19, .19, .76, .81), (-.19, .19, .50, .55), (-.19, -.14, .55, .76), (.14, .19, .55, .76)): lbox(mb, x0, x1, d-.035, d+.02, z0, z1, 1.14)
            if C.lod < 2: wc_medallion(mb, 0, d, .655, .085 if i % 2 else .07)
        b = math.radians(45*i+T); wc_turn(mb, [(.065, .44), (.05, .50), (.042, .78), (.065, .84), (.055, .88)], .665*math.cos(b), .665*math.sin(b), 8, k=1.1)
    with tint(mb, '#27425E'): lathe(mb, [(.515, .70, .8), (.25, .702, 1.1), (0, .701, .95)], PLASTER, n=L3(16, 10, 8))
    with tint(mb, KIRON):
        for sg in (-1, 1):
            rod(mb, R, (sg*.66, 0, 1.0), (sg*.66, 0, 1.95), .032)
            pts = [Vector((sg*.66*math.cos(t*math.pi/2), 0, 1.95+.58*math.sin(t*math.pi/2))) for t in (i/8 for i in range(9))]
            cord(mb, pts, .030, KIRON)
            cord(mb, [Vector((sg*(.66-.16-.12*math.cos(a))+0, 0, 1.92+.12*math.sin(a)+.02*a)) for a in (i*.5 for i in range(12))], .014, KIRON)   # riccioli
            for dy in (-1, 1): rod(mb, R, (sg*.66, dy*.20, 1.01), (sg*.66, 0, 1.40), .018)
        rod(mb, R, (0, 0, 2.52), (0, 0, 2.30), .016); rod(mb, R, (0, 0, 2.52), (0, 0, 2.70), .022)
        cord(mb, [Vector((.13*math.cos(a), 0, 2.17+.13*math.sin(a))) for a in (2*math.pi*i/14 for i in range(15))], .024, KIRON)
        for i in range(4): a = math.pi*i/4; rod(mb, R, (-.12*math.cos(a), 0, 2.17-.12*math.sin(a)), (.12*math.cos(a), 0, 2.17+.12*math.sin(a)), .010)
    with tint(mb, '#C9A050'): lathe(mb, [(0, 2.68, .8), (.07, 2.75, 1.15), (.02, 2.82, 1), (0, 2.90, 1.1)], PLASTER, n=L3(10, 8, 6))
    cord(mb, [Vector(p) for p in ((-.60, -.05, 1.06), (-.13, 0, 2.16), (-.09, 0, 2.27), (0, 0, 2.30), (.09, 0, 2.27), (.13, 0, 2.16), (.13, 0, 1.52))], .016, ROPE)
    with put(mb, .13, 0, 1.12):
        barrel(mb, R, .15, .26, liquid='#4A6478')
        with tint(mb, KIRON): cord(mb, [Vector((.15*math.cos(a), 0, .26+.14*math.sin(a))) for a in (math.pi*i/10 for i in range(11))], .011, KIRON)
    with put(mb, .93, -.38, .27): barrel(mb, R, .14, .24, liquid='#4A6478')
    with put(mb, -.93, .40, .27, 20): lst_lamp(mb, R, 0, 0, 0, 1.15)
    def f(u, v): a = math.radians(95+85*u); r = .83-.14*v; return Vector((r*math.cos(a), r*math.sin(a), 1.04-.70*v*(.3+.7*abs(math.sin(u*9))))), Vector((math.cos(a), math.sin(a), .4))
    ivy(mb, R, f, 90, .075, WC_GREEN)
    hidden_tuft(mb, R, 0, -.55)
    k = .80*math.cos(math.pi/8)
    return mb, [((-1.20, -1.20, -.10), (1.20, 1.20, .13)), ((-.94, -.94, .13), (.94, .94, .27)), ((-k, -k, .27), (k, k, 1.02))]

# ---------- giardino di lettura
def wc_scroll_leg(mb, R, x, h=.40, d=.25):
    """Sostegno di panca a voluta, profilo nel piano YZ."""
    prof = [(-d, 0), (-d, .07), (-d*.55, .12), (-d*.45, h*.55), (-d*.80, h*.80), (-d*.92, h), (d*.92, h), (d*.80, h*.80), (d*.45, h*.55), (d*.55, .12), (d, .07), (d, 0)]
    for sg in (-1, 1): lface(mb, [(x+.085*sg, y, z) for y, z in (prof if sg > 0 else prof[::-1])], 1.0, 'yz')
    for (ya, za), (yb, zb) in zip(prof, prof[1:]+prof[:1]): lface(mb, [(x-.085, ya, za), (x-.085, yb, zb), (x+.085, yb, zb), (x+.085, ya, za)], 1.06, 'xy')
    if C.lod < 2:
        for sg in (-1, 1):
            for yy in (-d*.68, d*.68):
                with put(mb, x+.088*sg, yy, h*.82, 90*sg): wc_medallion(mb, 0, 0, 0, .055)

def wc_bench_back(R):
    """Panca di pietra con schienale, 2,0 x 0,65 m, seduta a 0,50, schienale a 1,20: cuscino e libro lasciato."""
    mb = MB()
    for x in (-.80, .80): wc_scroll_leg(mb, R, x)
    for i in range(2): lbox(mb, -.97+i*.975, -.005+i*.975, -.34, .22, .40, .50, 1.12+.04*i)
    lbox(mb, -.99, .99, -.36, .0, .385, .41, .95)
    for x in (-.93, .93):                                                                          # montanti e braccioli
        lbox(mb, x-.08, x+.08, .14, .32, 0, 1.10, 1.0); lbox(mb, x-.11, x+.11, .11, .35, 1.10, 1.17, 1.16); wc_turn(mb, [(.06, 1.17), (.085, 1.22), (.05, 1.28), (0, 1.31)], x, .23, 8, k=1.1)
        lbox(mb, x-.075, x+.075, -.34, .16, .68, .76, 1.14); wc_turn(mb, [(.075, .50), (.045, .55), (.065, .63), (.05, .68)], x, -.25, 8)
        with put(mb, x, -.34, .72, 0, 90): wc_turn(mb, [(.07, -.02), (.085, .03), (.04, .05), (0, .06)], 0, 0, 10, k=1.15)
    lbox(mb, -.85, .85, .18, .28, .58, .66, 1.1)
    n = L3(14, 10, 6)
    for i in range(n):                                                                             # schienale centinato
        a, b = lerp(-.85, .85, i/n), lerp(-.85, .85, (i+1)/n); za, zb = .98+.16*math.cos(a/.85*math.pi/2), .98+.16*math.cos(b/.85*math.pi/2)
        lface(mb, [(a, .20, .66), (b, .20, .66), (b, .20, zb), (a, .20, za)], .96); lface(mb, [(b, .28, .66), (a, .28, .66), (a, .28, za), (b, .28, zb)], .9)
        lface(mb, [(a, .16, za), (b, .16, zb), (b, .30, zb), (a, .30, za)], 1.18, 'xy'); lface(mb, [(a, .16, za-.06), (b, .16, zb-.06), (b, .16, zb), (a, .16, za)], 1.1); lface(mb, [(a, .20, za-.06), (b, .20, zb-.06), (b, .16, zb-.06), (a, .16, za-.06)], .7, 'xy')
    wc_medallion(mb, 0, .20, .87, .15)
    for sg in (-1, 1):
        for x0, x1, z0, z1 in ((.24, .74, .90, .93), (.24, .74, .70, .73), (.24, .27, .73, .90), (.71, .74, .73, .90)): lbox(mb, min(sg*x0, sg*x1), max(sg*x0, sg*x1), .175, .21, z0, z1, 1.12)
    wc_cushion(mb, R, -.45, -.08, .50, .70, .42, '#96302C')
    wc_book(mb, R, .46, -.12, .50, .26, .19, .055, 18, '#3E5478'); wc_book(mb, R, .45, -.11, .555, .22, .16, .045, -6)
    def f(u, v): return Vector((.98+.02*v, .05+.26*u, 1.12-.95*v*(.4+.6*abs(math.sin(u*8))))), Vector((1, -.2, .3))
    ivy(mb, R, f, 70, .07, WC_GREEN)
    hidden_tuft(mb, R, 0, -.55)
    return mb, [((-1.02, -.36, 0), (1.02, .34, .50)), ((-1.02, .12, .50), (1.02, .34, 1.20)), ((-1.02, -.36, .50), (-.85, .14, .76)), ((.85, -.36, .50), (1.02, .14, .76))]

def wc_bench_low(R):
    """Panca di pietra bassa senza schienale, 1,6 x 0,5 m, con pila di libri, pergamena e lume."""
    mb = MB()
    for x in (-.58, .58): wc_scroll_leg(mb, R, x, .38, .23)
    lbox(mb, -.82, .82, -.27, .27, .38, .48, 1.12); lbox(mb, -.79, .79, -.24, .24, .36, .385, .9); lbox(mb, -.50, .50, -.03, .03, .10, .17, 1.0)
    for i in range(L3(9, 6, 0)):                                                                   # bordo scolpito
        x = -.70+i*(1.40/max(1, L3(9, 6, 1)-1)); wc_medallion(mb, x, -.27, .43, .032)
    z = .48
    for i, (w, d, h) in enumerate(((.30, .22, .07), (.27, .20, .055), (.23, .17, .06), (.20, .15, .04))):
        wc_book(mb, R, -.45+R.uniform(-.02, .02), .02, z, w, d, h, R.uniform(-18, 18)); z += h
    lst_lamp(mb, R, .52, .06, .48, 1.0)
    with tint(mb, '#E9DDC0'):
        log(mb, R, (.02, -.14, .515), (.30, .03, .515), .032, .032, wob=.02)
        quad(mb, [(-.06, -.17, .483), (.14, -.24, .483), (.27, -.02, .483), (.07, .05, .483)], PLASTER, 1.05)
    hidden_tuft(mb, R, 0, -.55)
    return mb, [((-.82, -.27, 0), (.82, .27, .48))]

def wc_lectern(R):
    """Leggio all'aperto: base ottagonale a due gradi, colonnina, piano di quercia inclinato col libro aperto, braccio col lume. Alto 1,6 m."""
    mb = MB()
    wc_turn(mb, [(.42, -.08), (.42, .08), (.38, .11), (.30, .11), (.30, .19), (.24, .22), (.0, .22)], 0, 0, 8, 22.5, 382.5)
    wc_turn(mb, [(.17, .22), (.19, .27), (.13, .32), (.10, .36), (.085, .60), (.11, .63), (.11, .67), (.08, .70), (.075, .88), (.13, .97), (.17, 1.02), (0, 1.02)], 0, 0, L3(12, 8, 6), k=1.08)
    with put(mb, 0, 0, 1.13, 0, 32):                                                               # piano: bordo basso verso chi legge (-Y)
        with tint(mb, WC_OAK):
            for i in range(3): plank(mb, R, (0, -.17+.17*i, 0), (.74, .168, .05))
        with tint(mb, WC_OAK2): plank(mb, R, (0, -.275, .045), (.78, .05, .08)); [plank(mb, R, (sg*.385, 0, .012), (.045, .54, .065), long=1) for sg in (-1, 1)]
        with tint(mb, KGOLD):
            for sg in (-1, 1):
                for yy in (-.25, .23): cut_box(mb, sg*.385-.035, sg*.385+.035, yy-.035, yy+.035, .055, .02)
        for sg in (-1, 1):                                                                         # libro aperto: due blocchi di pagine
            f = lambda u, v, sg=sg: Vector((sg*(.012+.29*u), -.23+.43*v, .036+.045*math.sin(math.pi*min(1, u*1.1))**.6*(1-.45*u)+.012))
            with tint(mb, KPAPER): sheet(mb, f, L3(8, 5, 3), 2, PLASTER, lambda u, v: .86+.2*u, flip=sg < 0)
            with tint(mb, '#8A3E36'): cut_box(mb, min(0, sg*.32), max(0, sg*.32), -.25, .22, .036, .016, .9, .003)
            with tint(mb, '#C9B48A'): [quad(mb, [tuple(f(0, v)), tuple(f(1, v)), (sg*.302, -.23+.43*v, .036), (sg*.012, -.23+.43*v, .036)], PLASTER, .9) for v in (0,)]
            if C.lod == 0:
                with tint(mb, '#6A5A48'):
                    for j in range(8): [rod(mb, R, f(a_/4*.8+.12, .12+j*.10)+Vector((0, 0, .006)), f((a_+1)/4*.8+.12, .12+j*.10)+Vector((0, 0, .006)), .0035) for a_ in range(4)]
        with tint(mb, AWAX): cut_box(mb, -.012, .012, -.34, .10, .083, .008, 1., .002); cut_box(mb, -.012, .012, -.35, -.33, .08, .11, 1., .002)
    with tint(mb, KIRON):
        rod(mb, R, (.07, .02, .92), (.54, .06, 1.20), .018); rod(mb, R, (.54, .06, 1.20), (.54, .06, 1.34), .018)
        cord(mb, [Vector((.30+.10*math.cos(a), .04, .98+.10*math.sin(a))) for a in (i*.55 for i in range(11))], .010, KIRON)
    lst_lamp(mb, R, .54, .06, 1.34, .85)
    for i, (x, y) in enumerate(((-.26, .12), (-.22, .14))): wc_book(mb, R, x, y, .11+i*.055, .22, .17, .055, 25-35*i)
    hidden_tuft(mb, R, 0, -.55)
    return mb, [((-.40, -.40, -.08), (.40, .40, .22)), ((-.40, -.28, .22), (.40, .28, 1.30))]

def wc_clipped(mb, R, x0, x1, y0, y1, z0, z1, dens=80, cols=WC_GREEN, s=.072, bloom=None):
    """Siepe potata: anima scura smussata e foglie piccole su cima e fianchi."""
    with tint(mb, '#3F6230'): cut_box(mb, x0+.04, x1-.04, y0+.04, y1-.04, z1-.045, z1-z0-.045, .9, .07)
    W, D, H = x1-x0, y1-y0, z1-z0
    faces = [(W*D, lambda u, v: (Vector((x0+W*u, y0+D*v, z1-.04)), Vector((0, 0, 1)))), (W*H, lambda u, v: (Vector((x0+W*u, y0+.04, z0+H*v)), Vector((0, -1, .3)))),
             (W*H, lambda u, v: (Vector((x0+W*u, y1-.04, z0+H*v)), Vector((0, 1, .3)))), (D*H, lambda u, v: (Vector((x0+.04, y0+D*u, z0+H*v)), Vector((-1, 0, .3)))),
             (D*H, lambda u, v: (Vector((x1-.04, y0+D*u, z0+H*v)), Vector((1, 0, .3))))]
    for A, f in faces: ivy(mb, R, f, int(A*dens), s, cols)
    if bloom:
        with tint(mb, bloom):
            for _ in range(L3(int(W*D*26), int(W*D*10), 3)):
                p = Vector((R.uniform(x0+.05, x1-.05), R.uniform(y0+.05, y1-.05), z1+R.uniform(0, .04))); k = R.uniform(.022, .038)
                mb.add([p+Vector((-k, 0, 0)), p+Vector((0, -k, .01)), p+Vector((k, 0, 0)), p+Vector((0, k, .01)), p+Vector((0, 0, k*.8))], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], [uv(PLASTER, .5, .5)]*5, [.9, .9, .9, .9, 1.15], smooth=False)

def wc_kerb(mb, R, x0, x1, y0, y1, h=.34, t=.14, n=3):
    """Cordolo di aiuola: conci e copertina, terra scura dentro."""
    for a, b, c, d, m in ((x0, x1, y0, y0+t, n), (x0, x1, y1-t, y1, n), (x0, x0+t, y0+t, y1-t, 1), (x1-t, x1, y0+t, y1-t, 1)):
        along = b-a >= d-c
        for i in range(m):
            p, q = (lerp(a, b, i/m), lerp(a, b, (i+1)/m)) if along else (lerp(c, d, i/m), lerp(c, d, (i+1)/m))
            r = (p+.004, q-.004, c, d) if along else (a, b, p+.004, q-.004)
            lbox(mb, *r, -.08, h-.07, R.uniform(.92, 1.04)); lbox(mb, r[0]-(0 if along else .025), r[1]+(0 if along else .025), r[2]-(.025 if along else 0), r[3]+(.025 if along else 0), h-.07, h, 1.14+.04*(i % 2))
    with tint(mb, '#4A3426'): quad(mb, [(x0+t, y0+t, h-.08), (x1-t, y0+t, h-.08), (x1-t, y1-t, h-.08), (x0+t, y1-t, h-.08)], PLASTER, 1.)

def wc_spikes(mb, R, x, y, z, r=.16, h=.42, col='#8E6FB8', n=16):
    """Cespo di lavanda: steli e spighe."""
    for i in range(L3(n, n//2, 3)):
        a = 2.4*i; d = r*((i+.5)/L3(n, n//2, 3))**.5; top = Vector((x+d*1.5*math.cos(a), y+d*1.5*math.sin(a), z+h*R.uniform(.7, 1.05))); base = Vector((x+d*.4*math.cos(a), y+d*.4*math.sin(a), z))
        if C.lod == 0:
            with tint(mb, '#7C9A5A'): twig(mb, base, top, .008, .005)
        m = base.lerp(top, .68); w = Vector((math.cos(a+1.57), math.sin(a+1.57), 0))*.028; w2 = Vector((math.cos(a), math.sin(a), 0))*.028
        with tint(mb, col): mb.add([m, m.lerp(top, .5)+w, top+Vector((0, 0, .05)), m.lerp(top, .5)-w, m.lerp(top, .5)+w2, m.lerp(top, .5)-w2], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)], [uv(PLASTER, .5, .5)]*6, [.75, 1., 1.2, 1., 1.05, .9], smooth=False)
    ivy(mb, R, lambda u, v: (Vector((x+r*(u-.5)*2, y+r*(v-.5)*2, z+.04)), Vector((u-.5, v-.5, 1))), 10, .065, ('#7C9A5A', '#6E9446'))

def wc_bed_long(R):
    """Aiuola di lettura lunga, 2,8 x 1,3 m: cordolo di calcare, bordura potata sul retro e ai capi, lavanda, fiori bianchi e una lanternina."""
    mb = MB(); wc_kerb(mb, R, -1.40, 1.40, -.65, .65)
    wc_clipped(mb, R, -1.24, 1.24, .20, .50, .24, .62, 80, bloom='#E9E2D0')
    for sg in (-1, 1): wc_clipped(mb, R, min(sg*.98, sg*1.24), max(sg*.98, sg*1.24), -.48, .20, .24, .52, 80)
    for x, col in ((-.68, '#8E6FB8'), (.04, '#E9E2D0'), (.70, '#8E6FB8')): wc_spikes(mb, R, x, -.14, .25, .19, .40, col, 11)
    with put(mb, 0, 0, .25): flowers(mb, R, [(R.uniform(-.9, .9), R.uniform(-.46, -.30)) for _ in range(L3(8, 5, 0))], '#E8C25A')
    lbox(mb, 1.24, 1.56, -.81, -.49, -.08, .50, 1.0); lbox(mb, 1.21, 1.59, -.84, -.46, .50, .58, 1.16); lst_lamp(mb, R, 1.40, -.65, .58, 1.3)
    hidden_tuft(mb, R, 0, -.55)
    return mb, [((-1.42, -.67, -.08), (1.42, .67, .60)), ((1.21, -.84, -.08), (1.59, -.46, .58))]

def wc_bed_urn(R):
    """Aiuola quadrata, 1,8 m: cordolo, siepe ad anello, fiori e al centro un'urna di pietra su piedistallo."""
    mb = MB(); wc_kerb(mb, R, -.90, .90, -.90, .90, .36, .15, 2)
    for x0, x1, y0, y1 in ((-.74, .74, -.74, -.52), (-.74, .74, .52, .74), (-.74, -.52, -.52, .52), (.52, .74, -.52, .52)):
        wc_clipped(mb, R, x0, x1, y0, y1, .26, .55, 32, s=.08)
    lbox(mb, -.20, .20, -.20, .20, .20, .72, 1.02); lbox(mb, -.25, .25, -.25, .25, .72, .80, 1.16); lbox(mb, -.25, .25, -.25, .25, .20, .34, 1.08)
    for rz in (0, 90, 180, -90):
        with put(mb, 0, 0, 0, rz): wc_medallion(mb, 0, -.20, .53, .10)
    wc_turn(mb, [(.15, .80), (.08, .86), (.09, .90), (.25, 1.02), (.29, 1.12), (.25, 1.14), (.31, 1.18), (.31, 1.21), (.24, 1.21), (.22, 1.17)], 0, 0, L3(12, 10, 6), k=1.08)
    leaves(mb, R, (0, 0, 1.27), (.24, .24, .15), 50, WC_GREEN, .08)
    with tint(mb, '#C9486A'):
        for i in range(L3(14, 8, 3)): a = 2.4*i; d = .21*((i+.5)/14)**.5; boulder(mb, R, (d*math.cos(a), d*math.sin(a), 1.34-.3*d), (.055, .055, .045), .2)
    for i in range(8):
        a = math.pi*i/4; wc_spikes(mb, R, .37*math.cos(a), .37*math.sin(a), .27, .08, .30, '#8E6FB8' if i % 2 else '#E9E2D0', 3)
    hidden_tuft(mb, R, 0, -.55)
    return mb, [((-.92, -.92, -.08), (.92, .92, .55)), ((-.30, -.30, .55), (.30, .30, 1.35))]

def wc_hedge(R):
    """Siepe potata in cordolo di pietra, 2 m (si affianca), alta 0,9."""
    mb = MB()
    for a, b in ((-1.0, -.333), (-.333, .333), (.333, 1.0)):
        lbox(mb, a+.004, b-.004, -.32, .32, -.08, .20, R.uniform(.92, 1.04)); lbox(mb, a+.004, b-.004, -.35, .35, .20, .27, 1.14)
    wc_clipped(mb, R, -1.02, 1.02, -.26, .26, .24, .90, 85, s=.075, bloom='#E9E2D0')
    hidden_tuft(mb, R, 0, -.55)
    return mb, [((-1.0, -.35, -.08), (1.0, .35, .90))]

def wc_pergola(R):
    """Pergolina di lettura, 2,4 x 1,6 m, alta 2,8: quattro pali di quercia su plinti di calcare, saette curve, grata sul fondo, vite con fiori bianchi."""
    mb = MB(); X, Y, H = 1.10, .70, 2.40; boxes = []
    for x in (-X, X):
        for y in (-Y, Y):
            lbox(mb, x-.16, x+.16, y-.16, y+.16, -.08, .22, 1.0); lbox(mb, x-.12, x+.12, y-.12, y+.12, .22, .34, 1.14)
            with tint(mb, WC_OAK):
                plank(mb, R, (x, y, (H+.34)/2), (.13, .13, H-.34), long=2)
                for sg in ((1 if x < 0 else -1),):
                    cord(mb, [Vector((x+sg*.55*(1-math.cos(t*math.pi/2)), y, H-.55+.52*math.sin(t*math.pi/2))) for t in (i/6 for i in range(7))], .040, WC_OAK)
            with tint(mb, KIRON):
                for z in (.36, H-.62): cut_box(mb, x-.075, x+.075, y-.075, y+.075, z+.05, .05)
            boxes.append(((x-.16, y-.16, -.08), (x+.16, y+.16, H)))
    with tint(mb, WC_OAK2):
        for y in (-Y, Y): plank(mb, R, (0, y, H+.07), (2*X+.55, .11, .14))
        for i in range(7): x = lerp(-X, X, i/6); plank(mb, R, (x, 0, H+.19), (.08, 2*Y+.50, .10), long=1)
        for y in (-.35, 0, .35): plank(mb, R, (0, y, H+.265), (2*X+.30, .05, .05))
        for z in (.55, 1.45): plank(mb, R, (0, Y, z), (2*X, .06, .08))
        for k in range(-3, 8):                                                                     # grata a losanghe sul fondo
            for sg in (-1, 1):
                x0 = -X+k*.45 if sg > 0 else X-k*.45
                pts = [(x0+sg*t, .55+t) for t in (i*.05 for i in range(19)) if -X <= x0+sg*t <= X]
                if len(pts) > 2: rod(mb, R, (pts[0][0], Y, pts[0][1]), (pts[-1][0], Y, pts[-1][1]), .011)
    def top(u, v): return Vector((lerp(-X-.2, X+.2, u), lerp(-Y-.2, Y+.2, v), H+.29+.12*R.random())), Vector((0, 0, 1))
    ivy(mb, R, top, 120, .125, WC_GREEN)
    for x, y in ((-X, Y), (X, Y), (X, -Y)):
        with put(mb, x, y-.02, 0): vines(mb, R, (0,), H, d=.10, spread=.12, dens=.7, cols=WC_GREEN)
    def fringe(u, v): return Vector((lerp(-X, X, u), -Y-.10, H+.22-.55*v*abs(math.sin(u*11)))), Vector((0, -1, .3))
    ivy(mb, R, fringe, 50, .09, WC_GREEN)
    with tint(mb, '#E9E2D0'):
        for i in range(L3(60, 24, 6)):
            x = R.uniform(-X-.15, X+.15); y = R.choice((-Y-.16, R.uniform(-Y, Y))); z = H+R.uniform(.02, .20) if y < -Y else H+R.uniform(.33, .42)
            boulder(mb, R, (x, y, z-.03), (.055, .055, .045), .25) if i % 3 == 0 else mb.add([(x-.03, y, z), (x, y-.03, z+.01), (x+.03, y, z), (x, y+.03, z+.01), (x, y, z+.025)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], [uv(PLASTER, .5, .5)]*5, [.9, .9, .9, .9, 1.15], smooth=False)
    lst_hung(mb, R, 0, 0, H+.14, .22, 1.0)
    hidden_tuft(mb, R, 0, -.55)
    return mb, boxes+[((-X, Y-.05, .2), (X, Y+.05, 1.5))]

def wc_potted_tree(R):
    """Alberello potato a tre palchi in vaso quadrato di calcare: tronco ritorto, chiome tonde. Alto 2,7 m."""
    mb = MB(); w = .42
    for sx in (-1, 1):
        for sy in (-1, 1): lbox(mb, sx*w-.10, sx*w+.10, sy*w-.10, sy*w+.10, -.08, .14, 1.0)
    lbox(mb, -w, w, -w, w, .08, .18, 1.08)
    lbox(mb, -w+.04, w-.04, -w+.04, w-.04, .18, .66, .92)
    for sx in (-1, 1):
        for sy in (-1, 1):
            lbox(mb, sx*(w-.04)-.06, sx*(w-.04)+.06, sy*(w-.04)-.06, sy*(w-.04)+.06, .18, .66, 1.08)
            wc_turn(mb, [(.055, .74), (.07, .79), (.04, .84), (0, .87)], sx*(w-.01), sy*(w-.01), 8, k=1.12)
    for x0, x1, y0, y1 in ((-w-.05, w+.05, -w-.05, -w+.10), (-w-.05, w+.05, w-.10, w+.05), (-w-.05, -w+.10, -w+.10, w-.10), (w-.10, w+.05, -w+.10, w-.10)): lbox(mb, x0, x1, y0, y1, .66, .75, 1.14)
    for rz in (0, 90, 180, -90):
        with put(mb, 0, 0, 0, rz):
            wc_medallion(mb, 0, -w+.04, .42, .14)
            for z0 in (.24, .57): lbox(mb, -.28, .28, -w+.015, -w+.06, z0, z0+.035, 1.14)
    with tint(mb, '#4A3426'): quad(mb, [(-w+.08, -w+.08, .68), (w-.08, -w+.08, .68), (w-.08, w-.08, .68), (-w+.08, w-.08, .68)], PLASTER, 1.)
    ivy(mb, R, lambda u, v: (Vector((lerp(-.30, .30, u), lerp(-.30, .30, v), .70)), Vector((u-.5, v-.5, 1))), 35, .08, WC_GREEN)
    with tint(mb, '#7A5A40'):
        for ph in (0, math.pi):
            pts = [Vector((.045*math.cos(ph+t*9), .045*math.sin(ph+t*9), .66+1.60*t)) for t in (i/14 for i in range(15))]
            for i, (a, b) in enumerate(zip(pts, pts[1:])): log(mb, R, a, b, .045-.0015*i, .045-.0015*(i+1), wob=.05, seg=1, ends=(0, 0))
    for z, r, k in ((1.38, .46, 140), (1.98, .35, 95), (2.45, .23, 60)):
        leaves(mb, R, (0, 0, z), (r, r, r*.66 if r > .3 else r*.95), k, WC_GREEN, .09)
    hidden_tuft(mb, R, 0, -.55)
    return mb, [((-w-.06, -w-.06, -.08), (w+.06, w+.06, .75)), ((-.12, -.12, .75), (.12, .12, 2.2))]

WEST_CLOISTER = {"hold_arch_cloister_bay_a": wc_bay('a'), "hold_arch_cloister_bay_b": wc_bay('b'), "hold_arch_cloister_corner": wc_corner,
                 "hold_arch_cloister_well": wc_well, "hold_arch_garden_bench_a": wc_bench_back, "hold_arch_garden_bench_b": wc_bench_low,
                 "hold_arch_garden_lectern": wc_lectern, "hold_arch_garden_bed_a": wc_bed_long, "hold_arch_garden_bed_b": wc_bed_urn,
                 "hold_arch_garden_hedge": wc_hedge, "hold_arch_garden_pergola": wc_pergola, "hold_arch_garden_tree": wc_potted_tree}
