# ---------- Scrivenhold, quartiere dei canali (tavola 204): sponde e ponte di calcare, parapetto a pilastrini di pietra e pannelli di ferro, chiatte.
# Usa il calcare di archive.py (lbox, lface). Stessa pianta e stesse collisioni del canale di avenue.py.
KBRASS = '#C9A050'

def stone_post(mb, x, y, z=.0, h=1.05, s=1.):
    """Pilastrino di calcare con zoccolo, fascia d'ottone e cappello."""
    with put(mb, x, y, z, s=s):
        lbox(mb, -.20, .20, -.20, .20, 0, .18, 1.0); lbox(mb, -.15, .15, -.15, .15, .18, h-.14, 1.08); lbox(mb, -.21, .21, -.21, .21, h-.14, h, 1.18)
        with tint(mb, KBRASS): cut_box(mb, -.162, .162, -.162, .162, h-.30, .07, 1.)

def iron_panel(mb, R, x, y0, y1):
    """Pannello di ferro tra due pilastrini, lungo Y."""
    with tint(mb, KIRON):
        for z in (.20, .84): rod(mb, R, (x, y0, z), (x, y1, z), .024)
        n = L3(12, 8, 4)
        for i in range(1, n): y = lerp(y0, y1, i/n); rod(mb, R, (x, y, .08), (x, y, .92), .014)
    if C.lod == 0:
        with tint(mb, KBRASS):
            for i in (3, 6, 9): y = lerp(y0, y1, i/12); cut_box(mb, x-.024, x+.024, y-.024, y+.024, .92, .06, 1.1)

QUAY = .95                                                                                         # la terra vicino al canale scende su un metro di griglia: fin li' la copre la pietra
def quay_flags(mb, Lh):
    """Fila di lastroni di calcare a filo della strada, dietro la cimasa: copre il gradino del terreno e il retro del muro di sponda."""
    a = CW/2; n = L3(5, 4, 2)
    for sg in (-1, 1):
        for i in range(n): lbox(mb, *sorted((sg*(a+.447), sg*(a+QUAY))), lerp(-Lh, Lh, i/n)+.006, lerp(-Lh, Lh, (i+1)/n)-.006, -.55, .025+.012*((i*2+(sg > 0)) % 3), .84+.07*((i*3+(sg > 0)) % 4))
def quay_boxes(Lh):
    """Sponde e fondo da calpestare: il muro e i lastroni dietro, fino alla strada."""
    a = CW/2
    return [((min(sg*a, sg*(a+QUAY)), -Lh, -CD), (max(sg*a, sg*(a+QUAY)), Lh, .04)) for sg in (-1, 1)]+[((-a, -Lh, -CD-.2), (a, Lh, -CD))]

def canal_204(kind):
    def go(R):
        """Canale incassato, modulo di 4 m lungo Y, luce 3,6 m, acqua a -1,3 m. bridge = ponte ad arco di calcare con balaustra, lanterne e stendardi."""
        mb = MB(); Lh = 2.; a = CW/2
        for sg in (-1, 1):
            x = sg*a
            face = [(x, -Lh, -CD), (x, Lh, -CD), (x, Lh, .05), (x, -Lh, .05)]
            lface(mb, face if sg < 0 else face[::-1], [.55, .55, 1., 1.] if sg < 0 else [1., 1., .55, .55], 'yz')
            n = L3(4, 3, 2)
            for i in range(n): lbox(mb, *(sorted((sg*(a-.12), sg*(a+.44)))), lerp(-Lh, Lh, i/n)+.006, lerp(-Lh, Lh, (i+1)/n)-.006, .04, .24, 1.05+.08*(i % 2))
            lbox(mb, *(sorted((sg*(a-.07), sg*a))), -Lh, Lh, -1.06, -.92, .9)
            if kind != 'bridge':
                stone_post(mb, sg*(a+.17), -Lh+.2, .24); iron_panel(mb, R, sg*(a+.17), -Lh+.35, Lh+.05)
        ripple(mb, R, lambda u, v: (lerp(-a, a, v), lerp(Lh, -Lh, u)), -1.3, '#1E2E5C', '#6F7FB8', cx=99, cy=0)
        quad(mb, [(-a, -Lh, -CD), (a, -Lh, -CD), (a, Lh, -CD), (-a, Lh, -CD)], PLASTER, .2)
        quay_flags(mb, Lh); b = quay_boxes(Lh)
        if kind == 'bridge':
            bw = 1.5; E_ = a+.7; up = lambda x: .06+.42*(1-(x/E_)**2); un = lambda x: -1.05+1.0*math.sqrt(max(0, 1-(x/a)**2)); n = L3(16, 10, 6)
            X_ = [-E_]+[lerp(-a, a, i/n) for i in range(n+1)]+[E_]
            for sg in (-1, 1):                                                                     # timpani di calcare e ghiera dell'arco
                for x0, x1 in zip(X_, X_[1:]):
                    out = abs((x0+x1)/2) > a; z0, z1 = (.0, .0) if out else (un(x0), un(x1))
                    f = [(x0, sg*bw, z0), (x1, sg*bw, z1), (x1, sg*bw, up(x1)), (x0, sg*bw, up(x0))]; lface(mb, f if sg < 0 else f[::-1], 1.0)
                m = L3(15, 11, 7)
                for i in range(m):
                    t0, t1 = math.pi*i/m, math.pi*(i+1)/m; t = (t0+t1)/2
                    p = Vector((-a*math.cos(t), 0, -1.05+1.0*math.sin(t))); an = math.atan2(1.0*math.cos(t), a*math.sin(t)); l = math.hypot(a*(math.cos(t0)-math.cos(t1)), 1.0*(math.sin(t1)-math.sin(t0)))
                    with put(mb, p.x, sg*bw, p.z, 0, 0, -math.degrees(an)): lbox(mb, -l/2+.008, l/2-.008, -.10, .10, 0, .24+(.07 if i == m//2 else 0), 1.1+.1*(i % 2))
                for i in range(L3(10, 6, 3)):                                                       # cornice sotto la balaustra
                    k = L3(10, 6, 3); x0, x1 = lerp(-E_, E_, i/k), lerp(-E_, E_, (i+1)/k)
                    with put(mb, x0, sg*bw, up(x0)-.10, 0, 0, -math.degrees(math.atan2(up(x1)-up(x0), x1-x0))): lbox(mb, -.01, x1-x0+.01, -.17, .17, 0, .14, 1.16)
                for i in range(L3(14, 9, 0)):                                                       # balaustrini e corrimano
                    x = lerp(-E_+.35, E_-.35, (i+.5)/L3(14, 9, 1)); lbox(mb, x-.055, x+.055, sg*bw-.055, sg*bw+.055, up(x)+.02, up(x)+.72, 1.08)
                for i in range(L3(6, 4, 2)):
                    k = L3(6, 4, 2); x0, x1 = lerp(-E_, E_, i/k), lerp(-E_, E_, (i+1)/k)
                    with put(mb, x0, sg*bw, up(x0)+.72, 0, 0, -math.degrees(math.atan2(up(x1)-up(x0), x1-x0))): lbox(mb, -.005, math.hypot(x1-x0, up(x1)-up(x0))+.005, -.13, .13, 0, .15, 1.18)
                for sx in (-1, 1):                                                                 # piloni d'imposta con lanterna e stendardo
                    stone_post(mb, sx*(E_+.05), sg*bw, .0, 1.30, 1.15)
                    with put(mb, sx*(E_+.05), sg*bw, 1.50): lantern_box(mb, R, .09, .14, .30)
                    with put(mb, 0, sg*bw, 0, 0 if sg < 0 else 180): wall_banner(mb, R, sx*(E_-.28), up(E_-.28)-.12, .95, .46, -.26)
            with tint(mb, HS2): sheet(mb, lambda u, v: (lambda x: Vector((x, lerp(-bw, bw, v), un(x))))(lerp(-a, a, u)), n, 2, S_PAINT[3], .5, lambda u, v: (tri_wave(u*3), .1+.8*v), flip=True, smooth=False)
            k = L3(9, 9, 6)                                                                        # piano di lastre larghe a giunti sfalsati: le strisce lunghe di prima parevano assi
            for i in range(k):
                x0, x1 = lerp(-E_, E_, i/k), lerp(-E_, E_, (i+1)/k); xm = (x0+x1)/2; cut = ((-bw, -.42, .60, bw), (-bw, -.66, .30, bw), (-bw, -.24, .74, bw))[i % 3]
                for j, (y0, y1) in enumerate(zip(cut, cut[1:])):
                    with put(mb, xm, 0, up(xm), 0, 0, -math.degrees(math.atan2(up(x1)-up(x0), x1-x0))): lbox(mb, x0-xm+.006, x1-xm-.006, y0+.006, y1-.006, -.13, .03+.004*((i+2*j) % 3), .88+.07*((i*2+j*3) % 4))
            for sg in (-1, 1):
                for s2 in (-1, 1): stone_post(mb, sg*(a+.17), s2*(Lh-.2), .24); iron_panel(mb, R, sg*(a+.17), *sorted((s2*(Lh-.2), s2*(bw+.1))))
            X2 = [lerp(-E_, E_, i/12) for i in range(13)]; V_ = [(x, y, z) for x in X2 for y in (-bw, bw) for z in (up(x)-.3, up(x)+.03)]; F_ = [f for i in range(12) for k in (4*i,) for f in ((k+1, k+5, k+7, k+3), (k, k+2, k+6, k+4), (k, k+4, k+5, k+1), (k+2, k+3, k+7, k+6))]+[(0, 1, 3, 2), (48, 50, 51, 49)]; b.append(('mesh', V_, F_))
        tufts_at(mb, R, -a-.42, -a-.2, -Lh, Lh, .04, L3(5, 3, 1)); return mb, b
    return go

def barge(R):
    """Chiatta del canale: scafo di assi 2,1 x 5,4 m, bordo con filetto d'ottone, tuga con finestrella accesa, casse e lanterna di poppa. Origine a pelo d'acqua, lungo Y."""
    mb = MB(); L = 2.7; W = 1.05
    half = lambda v: W*max(.05, 1-abs(2*v-1)**3.2)**.6
    for sg in (-1, 1):
        f = lambda u, v, sg=sg: Vector((sg*half(u)*(.72+.28*v**.6), lerp(-L, L, u), -.28+.72*v+.16*abs(2*u-1)**3*v))
        with tint(mb, '#6E4A30'): sheet(mb, f, L3(18, 10, 6), L3(5, 3, 2), S_PAINT[3], .8, lambda u, v: (tri_wave(u*4), tri_wave(v*2.5)), flip=sg > 0, smooth=False)
        for v, r, col in ((1.0, .055, '#4A3020'), (.62, .03, KBRASS)):
            with tint(mb, col): [rod(mb, R, f(i/10, v), f((i+1)/10, v), r) for i in range(10)]
    with tint(mb, '#8A6040'):
        for i in range(L3(14, 8, 4)):
            n = L3(14, 8, 4); v0, v1 = i/n, (i+1)/n; w = min(half(v0), half(v1))*.92
            quad(mb, [(-w, lerp(-L, L, v0)+.01, .30), (w, lerp(-L, L, v0)+.01, .30), (w, lerp(-L, L, v1)-.01, .30), (-w, lerp(-L, L, v1)-.01, .30)], PLASTER, .75+.2*(i % 2))
    with tint(mb, '#5E3F2A'):
        cut_box(mb, -.68, .68, .55, 1.95, .30, .66, 1.)
    with tint(mb, AROOF): cut_box(mb, -.80, .80, .45, 2.05, .96, .12, 1.); cut_box(mb, -.55, .55, .62, 1.88, 1.08, .09, .9)
    with tint(mb, '#FFC45C'), fired(True):
        for sg in (-1, 1): mb.add([(sg*.685, .95, .55), (sg*.685, 1.45, .55), (sg*.685, 1.45, .85), (sg*.685, .95, .85)], [(0, 1, 2, 3) if sg > 0 else (3, 2, 1, 0)], [uv(LITC, *z) for z in ((.3, .3), (.7, .3), (.7, .7), (.3, .7))], [1.1]*4, smooth=False)
    for x, y, s in ((-.35, -.55, .46), (.28, -.9, .38), (.30, -.35, .30)):
        with tint(mb, '#7A5236'): cut_box(mb, x-s/2, x+s/2, y-s/2, y+s/2, .30, s*.85, 1.)
    with tint(mb, KIRON): rod(mb, R, (0, -L+.45, .30), (0, -L+.45, 1.15), .03)
    with put(mb, 0, -L+.45, 1.12): lantern_box(mb, R, .09, .14, .26)
    hidden_tuft(mb, R, 0, -.2)
    return mb, []

CANAL204 = {"hold_canal_400": canal_204('a'), "hold_canal_400_bridge": canal_204('bridge'), "hold_barge": barge}
