"""Case 9-16 di Hollow Plains, seconda parte (D-055, zero crediti), dai concept hollow-plains-interni-17 e 18: casa a corte, casa sul ponte e casa a onda.
Corte e onda sono nel villaggio svuotato; il ponte e' la casa del corriere, ancora vissuta."""
def arch_wall(mb, R, w, h, col, holes=(), skirt=None, zs=.72, top=None, foot=.72, rough=.026):
    """Parete intonacata con aperture ad arco vere (x, z, w, h, k), zoccolo dipinto e cima top(x). Origine a sinistra, y verso l'esterno."""
    nu = max(4, round(w/.075)); Z = sorted({round(h*j/round(h/.075), 4) for j in range(round(h/.075)+1)} | ({zs-.004, zs+.004} if skirt else set())); T = top or (lambda x: h); a, b = hx(col), hx(skirt or col)
    P = [(w*i/nu, z) for z in Z for i in range(nu+1)]; q = lambda x, z: z*T(x)/h if top else z
    V = [(x, -rough*n3((x*1.6, z*1.6, w), 1.)-.010*n3((x*7, z*7, 3), 1.)-(.016 if skirt and z < zs else 0)-.03*max(0, 1-z/.25)**2, q(x, z)) for x, z in P]; sh = lambda x, z: lerp(foot, 1, min(1, z/.65))*(.93+.15*n3((x*.9, z*.9, 5), 1.))*(.97+.08*n3((x*6, z*6, 9), 1.))
    C = [tuple(c*sh(x, z) for c in (b if skirt and z < zs else a)) for x, z in P]; ho = lambda x, z: any(z > z0 and in_arch(x-xc, z-z0, ww, hh, k, .015) for xc, z0, ww, hh, k in holes); m = nu+1
    t = getattr(mb, 't', None); mb.t = None; mb.add(V, [(j*m+i, j*m+i+1, (j+1)*m+i+1, (j+1)*m+i) for j in range(len(Z)-1) for i in range(nu) if not ho(w*(i+.5)/nu, (Z[j]+Z[j+1])/2)], [uv(PLASTER, tri_wave(x/3.1), tri_wave(z/2.6)) for x, z in P], C); mb.t = t
def vine_band(mb, R, w, z, gap=(), stem='#7E7A3E', cols=('#7E8A42', '#8E9A50', '#6E7A3A'), berry='#B8432F', s=1.):
    """Tralcio dipinto lungo la parete: gambo a onda, foglie a coppie, bacche."""
    f = lambda x: Vector((x, -.034, z+.045*s*math.sin(x*5.2))); n = round(w/.10); ok = lambda x: not any(a < x < b for a, b in gap)
    for i in range(n):
        x0, x1 = w*i/n, w*(i+1)/n
        if not ok((x0+x1)/2): continue
        tube(mb, [f(x0), f(x1)], .0065, col=stem, n=4, reg=PLASTER, k=1, caps=False); p = f(x0); [leaf_to(mb, R, p, p+Vector((.055*s, -.002, sg*.060*s)), cols) for sg in (-1, 1)]
        if i % 4 == 2: [soft(mb, tuple(p+Vector((.02+.018*q, -.004, .055*s+.016*(q % 2)))), (.020, .012, .020), berry, 2, 0, 7, 5) for q in range(3)]
def painted_plate(mb, R, x, z, r, a='#E2CE9E', b='#4E72A0', c='#C98A3A'):
    """Piatto di maiolica appeso, con bordo e fiore dipinto."""
    with put(mb, x, 0, z):
        with tint(mb, a): sheet(mb, lambda u, v: Vector((r*v*math.cos(6.2832*u), -.030-.030*max(0, (v-.62)/.38)**1.4, r*v*math.sin(6.2832*u))), 32, 8, PLASTER, lambda u, v: .80 if .58 < v < .68 else 1., lambda u, v: (.5+.3*v*math.cos(6.283*u), .5+.3*v*math.sin(6.283*u)), flip=True)
        ring_rod(mb, (0, -.058, 0), r*.99, .008, b, 30, 'y', PLASTER); ring_rod(mb, (0, -.034, 0), r*.60, .005, b, 26, 'y', PLASTER)
        for i in range(8): t = .785*i; d = Vector((math.cos(t), 0, math.sin(t))); o = Vector((0, -.036, 0)); leaf_to(mb, R, o+d*r*.10, o+d*r*.50, (b, c)[i % 2:i % 2+1]); e = Vector((0, -.052, 0)); leaf_to(mb, R, e+d*r*.72, e+d*r*.92, (b,))
        soft(mb, (0, -.042, 0), (r*.24, .016, r*.24), c, 2, 0, 12, 6)
# ---------- casa a corte
def p_masonry_hearth(R, L=3.3, h=3.0, white='#E6DAC2'):
    """Banco cucina in muratura lungo tutta la parete: nicchie ad arco con la legna, piano di cotto, fuoco aperto sotto la grande cappa bianca."""
    mb = MB(); d, t = .72, .82; niches = [(-L/2+.42, .52), (-L/2+1.22, .52), (-L/2+2.05, .52), (-L/2+2.86, .52)]
    with put(mb, -L/2, -d, 0): arch_wall(mb, R, L, t, '#D9C8A8', [(x+L/2, .07, w, .50, 1.) for x, w in niches], foot=.68)
    for i, (x, w) in enumerate(niches):
        with put(mb, x, -d, .07): recess(mb, R, w, .50, .52, 1., 0., '#8E7A62', .35, ('#B08868', '#A87E5E', '#C09A78'), .075, .55, -.02); [log(mb, R, (-w/2+.10+.105*k+.05*(j % 2), .02, .055+.092*j), (-w/2+.10+.105*k+.05*(j % 2), .46, .055+.092*j), .048, wob=.1, seg=1) for j in range(3) for k in range(4-(j % 2)-(j > 1)) if not (i == 3 and j > 0)]
    for s_ in (-1, 1): tn = tint(mb, '#D9C8A8'); tn.__enter__(); V = [(s_*L/2, -d, 0), (s_*L/2, 0, 0), (s_*L/2, 0, t), (s_*L/2, -d, t)]; quad(mb, V if s_ > 0 else V[::-1], PLASTER, .85); tn.__exit__(None, None, None)
    n = 11; [tile(mb, R, rect_poly(-L/2-.03+(L+.06)*i/n, -L/2-.03+(L+.06)*(i+1)/n, -d-.05+j*(d+.05)/3, -d-.05+(j+1)*(d+.05)/3), R.choice(('#B8623E', '#C4704A', '#A85636', '#BE8058')), S_PAINT, t+.045, bev=.014, h=.05, gap=.005) for i in range(n) for j in range(3)]
    x = -.62; z = t+.045; [stone_box(mb, R, (x+a, b, z+.05), s, R.choice(('#8E6A54', '#A07A60', '#7E5C48')), .018) for a, b, s in ((-.48, -.36, (.10, .52, .10)), (.48, -.36, (.10, .52, .10)), (-.24, -.62, (.40, .10, .10)), (.24, -.62, (.40, .10, .10)))]
    with put(mb, x, -.34, z): ash(mb, .82, .46); [log(mb, R, (-.30, .12*k, .05), (.30, .12*k+.06, .07), .048, wob=.15, seg=2) for k in (-1, 0, 1)]; [log(mb, R, (-.22, -.12, .10), (.20, .14, .17), .042, wob=.15, seg=2), log(mb, R, (.22, -.10, .12), (-.18, .13, .18), .040, wob=.15, seg=2)]; embers(mb, R, .74, .40, 46, .06, .9); flame(mb, R, .52, .52, 6)
    with tint(mb, '#8E8074'): quad(mb, [(x-.46, -.030, z), (x+.46, -.030, z), (x+.40, -.030, 1.75), (x-.40, -.030, 1.75)], PLASTER, .55)           # nero di fumo
    prof = ((1.52, .70, .80), (1.58, .72, .82), (1.62, .69, .79), (1.95, .50, .62), (2.18, .33, .46), (2.32, .27, .40), (h+.02, .26, .39)); o = getattr(mb, 't', None)   # cappa a campana
    with tint(mb, white): sheet(mb, lambda u, v: (lambda i, f: (lambda zz, w, dd: Vector((x+w*max(-1, min(1, (u*3-1.5)*2)) if True else 0, -dd*min(1, max(0, 1-abs(u*3-1.5)*2+2)) , zz)))(*(lerp(p, q, f) for p, q in zip(prof[i], prof[i+1]))))(min(len(prof)-2, int(v*(len(prof)-1))), v*(len(prof)-1)-min(len(prof)-2, int(v*(len(prof)-1)))), 30, 36, PLASTER, lambda u, v: lerp(.74, 1, min(1, v*5))*(.95+.10*n3((u*5, v*6, 1), 1.)), lambda u, v: (tri_wave(u*1.3), v*.9), flip=False)
    box(mb, R, (x, -.42, 1.50), (1.52, .86, .09), '#8A5A36', 0, bev=.02); [jar(mb, x-.58+.23*i, -.80+.02, 1.545, R.choice(('#8E4E34', '#4E72A0', '#C98A4A')), .13, .05) for i in range(6) if False]
    with put(mb, x+.30, -.40, z): [rod(mb, (.13*math.cos(a), .13*math.sin(a), 0), (.10*math.cos(a), .10*math.sin(a), .13), .009) for a in (.5, 2.6, 4.7)]; ring_rod(mb, (0, 0, .13), .12, .009); kettle(mb, R, 0, 0, .14, '#4A4644')
    rod(mb, (x-.62, -.70, 1.42), (x-.62, -.70, z+.62), .007); hang_tool(mb, R, 'ladle', .4) if False else None
    [rod(mb, (x-.60, -.72-.012*i, z+.02), (x-.66+.05*i, -.76, z+.75), .008, IRONC) for i in range(3)]
    bowl(mb, .22, -.42, z, .13, '#4E72A0', '#C9A05A'); plate(mb, R, .62, -.48, z, .17, '#9A6A40', None); veg(mb, R, .62, -.48, z+.02, 8); candle(mb, R, 1.02, -.24, z, .15); jug(mb, R, 1.36, -.30, z, '#8A4E34', .30, 30); jar(mb, .92, -.52, z, '#3E3A38', .13, .06); bowl(mb, 1.22, -.58, z, .09, '#8E5A3A'); jar(mb, -1.45, -.32, z, '#A8553A', .24, .09); jar(mb, -1.22, -.55, z, '#8E5A3A', .15, .07)
    with put(mb, .28, -.06, z, 0): box(mb, R, (0, 0, .20), (.24, .025, .36), '#A8764A', 2, Matrix.Rotation(.12, 4, 'X'), .01); rod(mb, (0, .02, .37), (0, .035, .47), .017, '#A8764A', reg=W_PAINT[1])
    return mb
def p_screw_press(R):
    """Torchietto da casa: base di pietra, gabbia di doghe, vite di legno."""
    mb = MB(); turn(mb, [(.36, 0, .7), (.38, .10, .9), (.36, .22, 1), (.33, .23, .9), (.30, .17, .6), (0, .17, .5)], '#A89C8C', reg=S_PAINT[0], n=26, wob=.02); n = 18
    for i in range(n): a = 6.2832*i/n; box(mb, R, (.215*math.cos(a), .215*math.sin(a), .40), (.066, .022, .44), R.choice(('#8A5A36', '#7A4A2E')), 2, Matrix.Rotation(a+1.5708, 4, 'Z'), .005)
    [ring_rod(mb, (0, 0, z), .232, .012, IRONC, 26) for z in (.25, .54)]; turn(mb, [(.19, .50, .7), (.19, .56, 1), (0, .57, 1)], '#9A6A40', n=20); [box(mb, R, (s_*.33, 0, .55), (.075, .09, .90), '#7A4A2E', 2, bev=.012) for s_ in (-1, 1)]; box(mb, R, (0, 0, .98), (.80, .13, .11), '#8A5A36', 0, bev=.02)
    turn(mb, [q for i in range(16) for q in ((.040, .57+.045*i, .75), (.054, .592+.045*i, 1))]+[(.04, 1.29, .8), (0, 1.30, .9)], '#A8764A', n=14); rod(mb, (-.24, .02, 1.24), (.24, -.02, 1.24), .020, '#7A4A2E', reg=W_PAINT[1]); jar(mb, .34, -.34, 0, '#8E4E34', .20, .09); return mb
def iron_bed(mb, R, cols, w=.92, L=1.92):
    """Letto di ferro battuto con testiera a volute e coperta tessuta a righe."""
    Q = lambda x, y, z: soft(mb, (x, y, z-.02), (.055, .055, .055), IRONC, 2, 0, 9, 6)
    for y, h in ((0, 1.10), (-L, .70)):
        for s_ in (-1, 1): rod(mb, (s_*w/2, y, 0), (s_*w/2, y, h*.80), .018); Q(s_*w/2, y, h*.80)
        tube(mb, [(-w/2, y, h*.72), (-w*.32, y, h*.92), (0, y, h), (w*.32, y, h*.92), (w/2, y, h*.72)], .014, col=IRONC, n=8, reg=PLASTER, k=6); rod(mb, (-w/2, y, .40), (w/2, y, .40), .012)
        [rod(mb, (x, y, .40), (x, y, h*(.98-.9*(x/w)**2)), .008) for x in (w*(i-3)/7.5 for i in range(7))]; [ring_rod(mb, (s_*w*.20, y, h*.66), .055, .008, IRONC, 16, 'y') for s_ in (-1, 1)]; ring_rod(mb, (0, y, h*.72), .070, .008, IRONC, 18, 'y')
    box(mb, R, (0, -L/2, .30), (w-.04, L-.06, .06), '#7A4A2E', 1); soft(mb, (0, -L/2, .32), (w-.02, L-.05, .22), '#EFE4CC', 9, .02, 30, 10); cushion(mb, (0, -.24, .50), .66, '#F2EAD6', -14, 2, .15, .44); t = getattr(mb, 't', None); mb.t = None; o = getattr(mb, 'cls', None); mb.cls = CLOTH_; C = [hx(c) for c in cols]
    def f(u, v): x, y = lerp(-1.42, 1.42, u), lerp(-L+.10, -.62, v); e = max(0, abs(x)-1); return Vector((max(-1, min(1, x))*(w/2+.028)*(1+.05*e), y+.012*math.sin(x*4), .582-.95*e*w/2-.02*abs(max(-1, min(1, x)))**6+.010*math.sin(u*17+v*5)+.012*math.sin(v*23)))
    [sheet(mb, f, 40, 44, PLASTER, lambda u, v: tuple(k*(.90+.10*math.sin(u*17+v*5)) for k in C[int(v*21.99) % len(C)]), lambda u, v: (tri_wave(u*1.6), v), flip=fl) for fl in (False, True)]; mb.t = t; mb.cls = o
    y0 = -.62; tn = tint(mb, '#F0E6D0'); tn.__enter__(); soft(mb, (0, y0+.02, .572), (w+.08, .22, .040), '#F0E6D0', 8, .03, 24, 7); tn.__exit__(None, None, None)
def child_drawings(mb, R):
    """Disegni di bimbo a carboncino sul muro: sole, casa, famiglia, cane."""
    def ln(P, r=.007, c='#A8623A'): tube(mb, [(x, -.030, z) for x, z in P], r, col=c, n=4, reg=PLASTER, k=3, caps=False)
    ln([(.09*math.cos(6.2832*i/12), .55+.09*math.sin(6.2832*i/12)) for i in range(13)], c='#C9832E'); [ln([(.12*math.cos(a), .55+.12*math.sin(a)), (.18*math.cos(a), .55+.18*math.sin(a))], c='#C9832E') for a in (.785*i for i in range(8))]
    ln([(-.55, 0), (-.55, .26), (-.41, .40), (-.27, .26), (-.27, 0), (-.55, 0)]); ln([(-.55, .26), (-.27, .26)]); ln([(-.45, 0), (-.45, .14), (-.38, .14), (-.38, 0)])
    for x, s in ((-.08, 1.), (.12, .9), (.30, .55)): ln([(x+.05*s*math.cos(6.2832*i/8), .32*s+.05*s*math.sin(6.2832*i/8)) for i in range(9)]); ln([(x, .27*s), (x, .12*s), (x-.05*s, 0)]); ln([(x, .12*s), (x+.05*s, 0)]); ln([(x-.09*s, .16*s), (x, .22*s), (x+.09*s, .16*s)])
def open_trunk_full(R):
    """Baule spalancato, riempito in fretta e mai portato via."""
    mb = MB(); w, d, h = 1.0, .54, .44; c = '#6E4630'; [box(mb, R, *q, bev=.012) for q in (((0, -d/2+.02, h/2), (w, .04, h), c), ((0, d/2-.02, h/2), (w, .04, h), c), ((-w/2+.02, 0, h/2), (.04, d-.08, h), c), ((w/2-.02, 0, h/2), (.04, d-.08, h), c), ((0, 0, .05), (w-.04, d-.04, .04), c))]
    [box(mb, R, (x, -d/2-.004, h/2), (.05, .014, h+.01), IRONC, bev=.004) for x in (-.36, .36)]; o = mb.M.copy(); mb.M = o @ Matrix.Translation((0, d/2, h)) @ Matrix.Rotation(math.radians(-104), 4, 'X'); k = 7
    for i in range(k): a0, a1 = math.pi*i/k, math.pi*(i+1)/k; y0, y1 = -d/2-d/2*math.cos(a0), -d/2-d/2*math.cos(a1); z0, z1 = .16*math.sin(a0), .16*math.sin(a1); seg(mb, R, (-w/2, (y0+y1)/2, (z0+z1)/2), (w/2, (y0+y1)/2, (z0+z1)/2), (math.dist((y0, z0), (y1, z1))+.01, .024), R.choice((c, '#7A5036')), .006) if False else box(mb, R, (0, (y0+y1)/2, (z0+z1)/2), (w, math.dist((y0, z0), (y1, z1))+.012, .024), R.choice((c, '#7A5036')), 0, Matrix.Rotation(math.atan2(z1-z0, y1-y0), 4, 'X'), .006)
    mb.M = o; soft(mb, (0, 0, .26), (w-.12, d-.12, .12), '#5E7F96', 6, .10, 20, 8)
    for x, y, s, cc, a in ((-.28, .02, .34, '#4E6E96', 10), (.06, -.04, .36, '#E2D2AE', -14), (.32, .04, .28, '#B8503A', 24), (-.06, .10, .30, '#C98A3E', 40), (.20, -.10, .24, '#6E8A5A', -30)): cushion(mb, (x, y, .34), s, cc, 90, a, .11, s*.8)
    with put(mb, -.18, -d/2-.015, h+.015): drape(mb, .30, .24, '#E2D2AE', .18, 0, 2, .014)
    with put(mb, .26, -d/2-.015, h+.015): drape(mb, .22, .32, '#B8503A', .18, 0, 2, .014)
    return mb
def house_courtyard(R):
    rm = Room('house_courtyard'); h, wood = 3.0, '#6E4630'; apr, red = '#E0A052', '#A8323A'; b = rm.g['Base']; K = (-3.8, -.10, -3.4, 3.4); L_ = (.10, 3.8, .20, 3.4); terra = ('#BE6A44', '#C97A50', '#AE5C3A', '#C4835C', '#B46642')
    for x0, x1, y0, y1 in (K, L_):                                                                   # cotto con inserti di maiolica blu
        n, m = round((x1-x0)/.31), round((y1-y0)/.31); sx, sy = (x1-x0)/n, (y1-y0)/m
        for i in range(n):
            for j in range(m):
                blue = (i*7+j*5) % 23 == 0; q = rect_poly(x0+i*sx, x0+(i+1)*sx, y0+j*sy, y0+(j+1)*sy); tile(b, R, q, '#4E74A0' if blue else R.choice(terra), S_PAINT, R.uniform(-.003, .003), bev=.014, h=.03, gap=.006)
                if blue: cx, cy = x0+(i+.5)*sx, y0+(j+.5)*sy; [mb_quad(b, [(cx+.10*math.cos(a+d_), cy+.10*math.sin(a+d_), .0055) if d_ == 0 else (cx+.035*math.cos(a+d_), cy+.035*math.sin(a+d_), .0055) for d_ in (-.785, 0, .785)]+[(cx, cy, .0055)], '#E6D8B0') for a in (0, 1.5708, 3.1416, 4.7124)]
        under(b, rect_poly(x0-.12, x1+.12, y0-.12, y1+.12), '#9A8468')
    rm.box((-4.1, -3.7, -.3), (.05, 3.7, 0)); rm.box((.05, -.1, -.3), (4.1, 3.7, 0))
    tile(b, R, rect_poly(-.10, .10, .62, 1.62), '#B8A488', S_PAINT, .004, bev=.02, h=.04)
    outline = [(-3.8, -3.4), (-.1, -3.4), (-.1, .2), (3.8, .2), (3.8, 3.4), (-3.8, 3.4)]
    for (ax, ay), (cx, cy) in zip(outline, outline[1:]+outline[:1]): L = math.dist((ax, ay), (cx, cy)); r_ = math.atan2(cy-ay, cx-ax); nx, ny = math.sin(r_), -math.cos(r_); box(b, R, ((ax+cx)/2+nx*.13, (ay+cy)/2+ny*.13, -.05), (L+.5, .26, .12), '#C48A4E', 0, Matrix.Rotation(r_, 4, 'Z'), .02); n = max(3, round(L/.36)); [stone_box(b, R, (lerp(ax, cx, (i+.5)/n)+nx*.16, lerp(ay, cy, (i+.5)/n)+ny*.16, -.19), (L/n*.97, .30*R.uniform(.9, 1.1), .20), R.choice(('#B8A488', '#A8947A', '#C6B498')), .035) if abs(cy-ay) < .01 else stone_box(b, R, (lerp(ax, cx, (i+.5)/n)+nx*.16, lerp(ay, cy, (i+.5)/n)+ny*.16, -.19), (.30*R.uniform(.9, 1.1), L/n*.97, .20), R.choice(('#B8A488', '#A8947A', '#C6B498')), .035) for i in range(n)]
    ring = ('#D9B486', '#CDA474', '#E2C298'); W_ = {}                                                   # pareti: gruppo, origine, rotazione, lunghezza, aperture
    W_['kl'] = ('WallLeft', -3.8, -3.4, 90, 6.8, ()); W_['kb'] = ('WallBack', -3.8, 3.4, 0, 3.7, ()); W_['bb'] = ('WallBack', .10, 3.4, 0, 3.7, ((1.05, .98, .74, 1.10, 1.), (2.55, .98, .74, 1.10, 1.))); W_['kf'] = ('WallFront', -.10, -3.4, 180, 3.7, ((1.9, .9, .8, 1.15, 1.),))
    W_['kr'] = ('WallRight', -.10, .20, -90, 3.6, ((1.85, 0., 1.04, 2.14, 1.),)); W_['br'] = ('WallRight', 3.8, 3.4, -90, 3.2, ()); W_['bf'] = ('WallFront', 3.8, .20, 180, 3.7, ((1.9, 0., .98, 2.05, 1.),))
    for k, (g, x, y, rz, w, H_) in W_.items():
        m = rm.g[g]
        with put(m, x, y, 0, rz):
            arch_wall(m, R, w, h, apr, H_, red); gp = [(a-c/2-.2, a+c/2+.2) for a, z, c, e, _ in H_ if z+e > .85]; vine_band(m, R, w, h-.34); vine_band(m, R, w, .84, gp, s=.8); box(m, R, (w/2, -.045, .735), (w, .022, .030), '#8E2830', 0) if not H_ else None
            for a, z, c, e, k_ in H_:
                with put(m, a, 0, z):
                    arch_ring(m, R, c, e, k_, 0., ring, .10, -.02, dep=.13)
                    if z > .1: tn = put(m, 0, .16, 0); tn.__enter__(); arch_view(m, R, c+.06, e+.04, 1., .02, k_+a, '#5E4030', .37); tn.__exit__(None, None, None); recess(m, R, c, e, .17, k_, 0., apr, .8, ring, trim=False) if False else None; stone_box(m, R, (0, -.02, -.04), (c+.26, .34, .08), '#D9B486', .02); plant(m, R, -.16, -.06, .0, .55); plant(m, R, .18, -.07, .0, .42)
        for q0, q1 in ([(0, w)] if not any(z < .1 for _, z, *_ in H_) else [(0, H_[0][0]-H_[0][2]/2), (H_[0][0]+H_[0][2]/2, w)]): rm.col.append((Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(rz), 4, 'Z'), [q0, 0, 0], [q1, .30, h]))
    for g, x, y, rz, a, w_, h_, c in (('WallRight', -.10, -1.65, -90, 0, 1.04, 2.14, '#4E7A86'), ('WallFront', 1.90, .20, 180, 0, .98, 2.05, '#4E7A86')):      # porte di tavole verso la corte
        m = rm.g[g]; r_ = w_/2
        with put(m, x, y, 0, rz):
            recess(m, R, w_, h_, .165, 1., 0., apr, .30, ring, trim=False)
            for i in range(9): x0, x1 = lerp(-r_, r_, i/9), lerp(-r_, r_, (i+1)/9); xm = abs(x0+x1)/2; H_ = h_-r_+math.sqrt(max(.01, r_*r_-xm*xm)); box(m, R, ((x0+x1)/2, .13, H_/2+.01), (x1-x0-.004, .055, H_), R.choice((c, '#568490', '#46707C')), 2, bev=.008)
            [box(m, R, (0, .090, z), (w_*.92, .030, .11), '#3E626C', 0, bev=.010) for z in (.38, 1.36)]; ring_rod(m, (r_*.62, .065, 1.02), .060, .010, IRONC, 18, 'y')
    for z0, z1, g in ((0, h, 'WallBack'),): m = rm.g[g]; stone_box(m, R, (0, 3.42, h/2), (.24, .09, h), apr, .02)
    # tramezzo fra cucina e camera: muretto sempre visibile, il resto sparisce nello spaccato
    for sg, x in ((-1, -.10), (1, .10)):
        for g, z0, z1 in (('Base', 0, .98), ('WallRight', .98, h)):
            m = rm.g[g]
            for y0, y1 in ((.20, .62), (1.62, 3.4)):
                tn = tint(m, apr); tn.__enter__(); n = max(2, round((y1-y0)/.12)); sheet(m, lambda u, v: Vector((x+sg*.016*n3((y0+(y1-y0)*u*2, v*3, x), 1.), lerp(y0, y1, u) if sg > 0 else lerp(y1, y0, u), lerp(z0, z1, v))), n, 10, PLASTER, lambda u, v: lerp(.76, 1, min(1, v*2)) if z0 == 0 else 1., lambda u, v: (tri_wave(u*(y1-y0)/3), v*.8)); tn.__exit__(None, None, None)
                if z0 == 0: box(m, R, (x+sg*.012, (y0+y1)/2, .36), (.035, y1-y0, .72), red, 1, bev=.006) if False else None; tn = tint(m, red); tn.__enter__(); sheet(m, lambda u, v: Vector((x+sg*.026, lerp(y0, y1, u) if sg > 0 else lerp(y1, y0, u), .70*v)), n, 4, PLASTER, lambda u, v: lerp(.72, 1, v), lambda u, v: (tri_wave(u), v*.4)); tn.__exit__(None, None, None)
    for y0, y1 in ((.20, .62), (1.62, 3.4)): stone_box(b, R, (0, (y0+y1)/2, .995), (.25, y1-y0+.02, .06), '#D9A86A', .02); rm.box((-.10, y0, 0), (.10, y1, h)); [stone_box(b, R, (0, y, .48), (.23, .05, .96), '#D9B486', .012) for y in ((y1,) if y0 < .5 else (y0,))]
    with put(rm.g['WallRight'], 0, 1.12, 0, 90): arch_wall(rm.g['WallRight'], R, 1.0, h, apr, ((.5, 0, 1., 2.1, 1.),)) if False else arch_ring(rm.g['WallRight'], R, .94, 2.10, 1., 0, ring, .10, 0, dep=.26)
    with put(rm.g['WallRight'], -.10, 1.62, 0, -90): m = rm.g['WallRight']; tn = tint(m, apr); tn.__enter__(); [quad(m, V, PLASTER, .95) for V in ([(0, .0, 2.1), (1., .0, 2.1), (1., 0, h), (0, 0, h)], [(1., .20, 2.1), (0, .20, 2.1), (0, .20, h), (1., .20, h)])]; tn.__exit__(None, None, None)
    beams_ceiling(rm, R, -3.8, -.1, -3.4, 3.4, h, 7, wood, ('#B98A58', '#A87A4A')); beams_ceiling(rm, R, -.1, 3.8, .2, 3.4, h, 6, wood, ('#B98A58', '#A87A4A'))
    for x0, x1, y0, y1 in ((-3.98, .08, -3.58, 3.58), (.08, 3.98, .02, 3.58)): box(rm.g['Ceiling'], R, ((x0+x1)/2, (y0+y1)/2, h+.072), (x1-x0, y1-y0, .09), '#6E4A30', 0)      # tavolato sopra le travi e spigoli: niente fessure di luce
    for k, x, y in (('WallBack', 3.87, 3.47), ('WallBack', -3.87, 3.47), ('WallLeft', -3.87, -3.47), ('WallFront', -.03, -3.47), ('WallRight', 3.87, .13)): box(rm.g[k], R, (x, y, h/2+.05), (.16, .16, h+.1), apr, 2)
    F = {k: (x, y, rz, w) for k, (g, x, y, rz, w, _) in W_.items()}
    def on(k, p, t, z=0., out=0., solid=True): g, x, y, rz, w, _ = W_[k]; a = math.radians(rz); rm.put(p, x+t*math.cos(a)+out*math.sin(a), y+t*math.sin(a)-out*math.cos(a), rz, z, 'Base' if z < .3 else g, solid)
    # cucina
    on('kl', p_masonry_hearth(R, 3.3, h), 4.45, 0, .02); on('kl', p_screw_press(R), .55, 0, .48); on('kl', p_big_jar(R, .92, .27, '#B8593A'), 1.18, 0, .34); on('kl', p_big_jar(R, .74, .24, '#A84E34'), 1.68, 0, .30); on('kl', p_barrel(R, .24, .62), 2.22, 0, .32); on('kl', p_barrel(R, .22, .56), 6.46, 0, .34)
    on('kl', p_shelf(R, 1.05, 1, .22, .3, '#8A5A36', fill_pots(('#8E5A3A', '#4E72A0', '#A8553A'))), 1.55, 1.55, .04, False); on('kl', p_shelf(R, 1.45, 1, .24, .3, '#8A5A36', fill_pots(('#8E4E34', '#4E72A0', '#7A4A34'))), 5.62, 1.72, .04, False)
    for k, t, z, p in (('kl', 2.55, 2.50, chili_rista(R, .75)), ('kl', 4.86, 2.55, chili_rista(R, .70)), ('kl', 5.30, 1.68, None), ('kl', 5.95, 1.68, None), ('kb', .42, 2.62, 0), ('kb', 3.30, 2.2, chili_rista(R, .45))):
        if p is None: p = MB(); bunch(p, R, 0, 0, 0, '#8A9A4A', .34, .12)
        elif p == 0: p = MB(); braid(p, R, 0, 0, 0, '#EADFC8', .80, .080)
        on(k, p, t, z, .15, False)
    [on(k, (lambda m: (box(m, R, (0, 0, 0), (.46, .06, .06), wood), rod(m, (0, .10, 0), (0, -.10, 0), .02, wood, reg=W_PAINT[1]), m)[-1])(MB()), t, z, .12, False) for k, t, z in (('kl', 2.55, 2.52), ('kl', 4.86, 2.57), ('kb', .42, 2.64))]
    m = MB(); [painted_plate(m, R, x, z, r, a, b_, c) for x, z, r, a, b_, c in ((0, .02, .165, '#E6CE94', '#4E72A0', '#C9832E'), (-.33, .20, .15, '#DCE0D2', '#4E72A0', '#C9A03E'), (.02, .37, .16, '#A8C0CC', '#3E5E8E', '#D9B45E'), (.35, .19, .15, '#E6D8B0', '#8A9A4A', '#B8593A'), (.30, -.18, .15, '#8EAEC4', '#3E5E8E', '#E6D8B0'), (-.02, -.34, .15, '#E6CE94', '#B8593A', '#4E72A0'), (-.34, -.14, .155, '#D9C08A', '#4E72A0', '#B8593A'))]; on('kb', m, 1.58, 1.85, .02, False)
    m = MB(); [rod(m, (-.42+.17*i, 0, .02), (-.42+.17*i, -.10, .05), .016, wood, reg=W_PAINT[1]) for i in range(3)]; on('kb', p_shelf(R, .72, 1, .20, .3, '#8A5A36', fill_pots(('#8E5A3A', '#C98A4A'))), 2.82, 1.45, .04, False)
    m = p_clothes_rail(R, ((-.20, .24, .55, '#4E6E8E', None), (.16, .22, .48, '#7E9AA8', None))) if False else p_drying_pole(R, ('#4E6E8E', '#8EA8B4'), .85, 1.15, .55); on('kb', m, 2.95, 0, .30); on('kb', p_basket(R, .24, .28, 'straw'), 1.1, 0, .32); on('kb', p_crate(R, .52, .34, None), 1.85, 0, .30)
    m = p_table(R, 1.05, 2.60, .78, '#A8703E'); h_ = .78; mm = MB(); lemons = MB()                      # lunga tavola col panno mezzo tirato
    o = getattr(m, 'cls', None); m.cls = CLOTH_
    for fl in (False, True): tn = tint(m, '#EADFC6'); tn.__enter__(); sheet(m, lambda u, v: (lambda x, y: (lambda ex, ey: Vector((max(-.545, min(.545, x))+.03*ex*math.sin(v*21), max(-.8, min(1.325, y))+.03*ey*math.sin(u*17), h_+.014+.016*max(0, math.sin(u*6+v*9))*math.sin(v*14)**2-ex-ey)))(max(0, abs(x)-.53), max(0, y-1.31)))(lerp(-.86, .80, u), lerp(-.35+.28*u+.05*math.sin(u*9), 1.55, v)), 48, 48, PLASTER, lambda u, v: .92+.10*math.sin(v*21)*math.sin(u*6), lambda u, v: (u, v), flip=fl); tn.__exit__(None, None, None)
    m.cls = o; bowl(m, .02, .28, h_+.03, .20, '#A8764A'); [soft(m, (.02+x, .28+y, h_+.08+z), (.105, .085, .085), R.choice(('#E6C83E', '#DDBB34', '#EBD25A')), 2.1, .04, 12, 8) for x, y, z in ((-.08, -.05, 0), (.08, -.04, 0), (0, .09, 0), (-.09, .06, .01), (.09, .06, .01), (0, 0, .07), (.05, .04, .08), (-.05, .03, .075))]
    jug(m, R, .12, .85, h_+.03, '#4E72A0', .30, 60); candle(m, R, .30, 1.05, h_+.03, .16); bowl(m, -.22, .72, h_+.03, .09, '#4E72A0', '#E6D8B0'); [cup(m, x, y, h_+(.03 if y > 0 else 0), c) for x, y, c in ((.34, .62, '#8E5A3A'), (-.30, .98, '#8E5A3A'), (-.25, -.72, '#4E72A0'))]; box(m, R, (-.05, -.88, h_+.014), (.42, .28, .028), '#C99A66', 0, Matrix.Rotation(.3, 4, 'Z'), .008); loaf(m, R, -.08, -.90, h_+.03, .26, 30); knife(m, R, .20, -1.02, h_, 50); plate(m, R, .22, -.55, h_, .12, '#D9CDB4', 'cheese'); crumbs(m, R, 0, -.8, h_, .5, .4, 60); spoon(m, R, .34, -.30, h_, 110); plate(m, R, -.28, -.45, h_, .12, '#C9A878', 'bones'); candle(m, R, .02, -.58, h_, .06)
    rm.put(m, -1.62, -.10, -4)
    for x, c, y in ((-.72, '#8EA8A0', .75), (-.72, '#C9A878', -.95)): pass
    m = p_bench(R, 2.3, .30, .44, '#8A5A34'); 
    for x, c in ((.72, '#8EA8A0'), (-.70, '#D9B88A')): 
        with put(m, x, -.155, .455): drape(m, .34, .24, c, .30, 0, 2, .014)
    rm.put(m, -.72, -.15, 86); m = p_bench(R, 1.9, .30, .44, '#8A5A34'); rm.put(m, -2.42, -.55, 92); m = p_stool(R, .17, .40, '#8A5A34'); tn = put(m, 0, -.12, .415); tn.__enter__(); drape(m, .26, .18, '#EADFC6', .20, 0, 2, .012); tn.__exit__(None, None, None); rm.put(m, -2.85, -2.25, 25); m = p_bucket(R, .20, .34, '#5E4630'); rm.put(m, -1.85, -2.15)
    # camera
    m = MB(); iron_bed(m, R, ('#C9683A', '#E2CC9A', '#5E8A94', '#E2CC9A')); on('bb', m, .62, 0, .16); m = MB(); iron_bed(m, R, ('#5E8A94', '#E2CC9A', '#C9683A', '#E2CC9A', '#D9A23A')); on('bb', m, 2.95, 0, .16)
    m = p_nightstand(R); jug(m, R, .10, .02, .60, '#4E72A0', .22, 0) if False else None; on('bb', m, 1.78, 0, .30); on('bb', p_wall_lantern(R), 1.80, 1.52, .04, False); m = MB(); child_drawings(m, R); on('br', m, 1.25, 1.02, 0, False); m = MB(); child_drawings(m, R); on('bb', m, 3.32, 1.48, .0, False) if False else None
    rm.put(open_trunk_full(R), .78, .72+.35, 90) if False else rm.put(open_trunk_full(R), 1.05, .55, 180); rm.put(p_rug(R, 1.05, 1.55, ('#8E4A38', '#D9B87A', '#4E6E86', '#C9874A', '#7A3E34')), 1.78, 1.62, 3, .006, solid=False); m = MB(); toy_horse(m, R, 0, 0, 0, 1.1, 35); rm.put(m, 2.05, 1.02, 0, .012, solid=False); m = MB(); boots(m, R, 0, 0, 0, '#6E4430', 12); rm.put(m, 2.22, 1.72, 0, .012, solid=False); rm.put(p_crate(R, .46, .30, None), 3.42, .55, 8); m = MB(); folded(m, R, 0, 0, 0, .34, .26, 3); rm.put(m, 3.42, .55, 8, .30, solid=False); m = MB(); plant(m, R, 0, 0, 0, .95); rm.put(m, .38, 3.05)
    on('kf', p_wall_lantern(R), 3.0, 1.70, .04, False); on('kb', p_wall_lantern(R), 3.42, 1.72, .04, False); on('kr', p_wall_lantern(R), .75, 1.70, .04, False)
    rm.light('omni', (-3.05, .45, 1.25), '#FF8A3A', 2.2, 4.8, True); rm.light('omni', (-1.35, .95, 1.35), '#FFB45E', 1.0, 3.8); rm.light('omni', (-.6, 2.95, 1.75), '#FFB45E', 1.0, 3.6); rm.light('omni', (-.6, -.5, 1.75), '#FFB45E', .7, 3.4); rm.light('omni', (-3.1, -3., 1.75), '#FFB45E', .8, 3.4); rm.light('omni', (1.88, 2.92, 1.35), '#FFB45E', 1.5, 4.4)
    rm.exits += [dict(to='outside', at=[-.30, 0, 1.65])]; rm.info = dict(size=[7.6, 6.8, h], spawn=[-.75, .05, 2.10], cam='corner', sky=2.2); return rm
# ---------- casa sul ponte
def p_post_cabinet(R, w=1.55, h=1.95):
    """Casellario del corriere: lettere legate, pacchetti e rotoli in ogni scomparto."""
    mb = MB(); d, c = .34, '#8A5A36'; nx, nz = 5, 6; z0 = .42; [box(mb, R, (s_*(w/2-.02), -d/2, h/2), (.045, d, h), c, 2) for s_ in (-1, 1)]; box(mb, R, (0, -.012, h/2), (w-.05, .024, h), '#6E4430', 2); box(mb, R, (0, -d/2-.015, h+.025), (w+.10, d+.08, .055), '#9A6A40', 0, bev=.016); box(mb, R, (0, -d/2, .10), (w-.05, d-.03, .20), '#6E4430', 0)
    for i in range(2): box(mb, R, (-w/4+w/2*i, -d-.004, .30), (w/2-.05, .030, .20), '#9A6A40', 0, bev=.010); soft(mb, (-w/4+w/2*i, -d-.035, .285), (.045, .035, .035), BRASS, 2, 0, 9, 6)
    cx, cz = (w-.09)/nx, (h-z0)/nz; [box(mb, R, (0, -d/2, z0+cz*j), (w-.06, d, .026), c, 0, bev=.005) for j in range(nz+1)]; [box(mb, R, (-w/2+.045+cx*i, -d/2+.01, (h+z0)/2), (.024, d-.02, h-z0), c, 2, bev=.005) for i in range(1, nx)]
    for i in range(nx):
        for j in range(nz):
            x, z = -w/2+.045+cx*(i+.5), z0+cz*j+.014; k = R.random(); pc = ('#EFE0BE', '#E6D2A6', '#F2E8CE', '#D9C08E')
            if k < .52:
                q = 0; n = R.randint(3, 6)
                for _ in range(n): t = R.uniform(.012, .024); box(mb, R, (x+R.uniform(-.012, .012), -d*.55-R.uniform(0, .03), z+q+t/2), (cx*.76, .20, t), R.choice(pc), 0, Matrix.Rotation(R.uniform(-.09, .09), 4, 'Z'), .003); q += t+.001
                box(mb, R, (x, -d*.55-.025, z+q/2), (.012, .215, q+.004), '#B8432F', bev=.001)
            elif k < .74: [rod(mb, (x-cx*.26+.055*m, -.06, z+.028+.045*(m % 2)), (x-cx*.26+.055*m, -d+.02+R.uniform(0, .05), z+.028+.045*(m % 2)), .024, R.choice(pc), n=10) for m in range(R.randint(2, 4))]
            elif k < .90: box(mb, R, (x, -d*.55, z+.055), (cx*.70, .20, .11), R.choice(('#B98A58', '#C9A06A', '#A87A4C')), 0, None, .010); box(mb, R, (x, -d*.55, z+.056), (.012, .206, .115), '#E6D2A6', bev=.002)
    with put(mb, -w*.22, -d/2, h+.05): soft(mb, (0, 0, 0), (.42, .26, .15), '#CDB083', 3, .08, 18, 9); rope(mb, (-.12, 0, .13), (.12, 0, .13), '#9A7A4A', .012, 5)
    return mb
def post_bag(mb, R, x, y, z, s=1., col='#8A5630', rz=0, hang=False):
    """Bisaccia da corriere: corpo gonfio, patta, fibbia, tracolla."""
    with put(mb, x, y, z, rz):
        soft(mb, (0, 0, 0), (.40*s, .19*s, .32*s), col, 3.2, .05, 18, 10); f = lambda u, v: Vector((.41*s*(u-.5), -(.100+.016*math.sin(3.1416*u)*math.sin(3.1416*v))*s, (.31-.20*v-.05*v*math.sin(3.1416*u))*s))
        for fl in (False, True): tn = tint(mb, '#7A4A2A'); tn.__enter__(); sheet(mb, f, 12, 8, PLASTER, lambda u, v: .92 if v > .9 else 1., lambda u, v: (.2+.5*u, .3+.4*v), flip=fl); tn.__exit__(None, None, None)
        box(mb, R, (0, -.125*s, .085*s), (.045*s, .014, .11*s), '#5E3820', 2, bev=.003); box(mb, R, (0, -.134*s, .080*s), (.060*s, .010, .045*s), BRASS, bev=.004)
        P = [(-.18*s, .01, .27*s), (-.16*s, 0, (.62 if hang else .36)*s), (0, .02, (.88 if hang else .40)*s), (.16*s, 0, (.62 if hang else .36)*s), (.18*s, .01, .27*s)]; tube(mb, P, .013*s, col='#5E3820', n=6, reg=PLASTER, k=6)
def p_tile_stove(R, cols=('#4E8A5E', '#5E9A6C', '#427A52', '#6EA87A'), h=1.55, w=.86, d=.66):
    """Stufa di maiolica verde a formelle, bocca ad arco col fuoco, piano di pietra e canna."""
    mb = MB(); stone_box(mb, R, (0, -d/2, .07), (w+.12, d+.12, .14), '#A89C8A', .03); mo = lambda u, v: abs(u) < .21 and .20 < v < .72 and in_arch(u, v-.20, .40, .50, 1., .0)
    for f, U, sk in ((lambda u, v: Vector((u, -d, v)), (-w/2, w/2), mo), (lambda u, v: Vector((w/2, u-d, v)), (0, d), None), (lambda u, v: Vector((-w/2, -u, v)), (0, d), None)): brick_skin(mb, R, f, U, (.14, h), .172, .176, cols, .035, .007, S_PAINT[0], sk, '#3E5A46')
    with put(mb, 0, -d, .20): recess(mb, R, .40, .50, .40, 1., 0., '#4A3A32', .3, ('#A8553A', '#B8663E', '#9A4A34'), .07, .55, -.03); tn = put(mb, 0, .20, .02); tn.__enter__(); [log(mb, R, (-.15, .04*k, .03), (.15, -.03*k, .05), .036, wob=.12, seg=1) for k in (-1, 1)]; embers(mb, R, .34, .26, 26, .05, .9); flame(mb, R, .32, .28, 5); tn.__exit__(None, None, None)
    box(mb, R, (0, -d-.02, .165), (.52, .20, .05), '#8E8478', bev=.014); stone_box(mb, R, (0, -d/2, h+.04), (w+.12, d+.10, .09), '#C6B69C', .03); turn(mb, [(.15, h+.08, .8), (.14, h+.16, 1), (.12, h+.24, 1), (.12, 3.3, .9)], '#5A5654', (0, -.22, 0), PLASTER, 18); jug(mb, R, -.24, -d*.62, h+.085, '#8E5A3A', .28, 40); kettle(mb, R, .20, -d*.66, h+.085, COPPER); [folded(mb, R, .24, -.18, h+.085, .28, .20, 2)]; return mb
def p_daybed(R, w=1.75):
    """Letto da giorno a barca con materasso a fiori blu e cuscini."""
    mb = MB(); d = .74; c = '#8A5636'; box(mb, R, (0, -d/2, .22), (w, d, .13), c, bev=.018); [turn(mb, [(.032, 0, .7), (.045, .05, 1), (.030, .16, .9)], c, (sx*(w/2-.08), -d/2+sy*(d/2-.08), 0), W_PAINT[1], 12) for sx in (-1, 1) for sy in (-1, 1)]
    for s_ in (-1, 1): [curve_seg(mb, R, (s_*w/2, y, .26), (s_*(w/2+.02), y, .52), (s_*(w/2+.15), y, .70), (.06, .06), c) for y in (-.06, -d+.06)]; [box(mb, R, (s_*(w/2+.03+.055*i), -d/2, .40+.11*i), (.030, d-.10, .10), '#9A6A40', 1, Matrix.Rotation(s_*.38, 4, 'Y'), .008) for i in range(3)]; rod(mb, (s_*(w/2+.155), -.02, .72), (s_*(w/2+.155), -d+.02, .72), .034, c, reg=W_PAINT[1])
    soft(mb, (0, -d/2, .27), (w-.05, d-.04, .17), '#5E82A0', 9, .02, 30, 9)
    for i in range(30): x, y = R.uniform(-w/2+.12, w/2-.12), R.uniform(-d+.10, -.10); [leaf_to(mb, R, Vector((x, y, .437)), Vector((x+.045*math.cos(a), y+.045*math.sin(a), .441)), ('#D9CDA8', '#8EB0C4')) for a in (R.uniform(0, 2)+1.57*q for q in range(4))]
    cushion(mb, (-w/2+.22, -.20, .46), .42, '#EADFC6', -30, 12); cushion(mb, (-w/2+.42, -.32, .46), .36, '#3E6A96', -38, -10); soft(mb, (.35, -d/2-.04, .43), (.62, d*.86, .06), '#D9C9A2', 4, .10, 22, 8); return mb
def p_copper_tub(R):
    """Vasca di rame ribattuta su zampe, con acqua, sgabello e telo."""
    mb = MB(); a, b_ = .66, .36; f = lambda u, v: (lambda t, k, z: Vector((a*k*math.cos(t), b_*k*math.sin(t), z+.10*abs(math.cos(t))**3*max(0, v-.5)*2)))(6.2832*u, lerp(.70, 1, v**.6), .14+.42*v)
    with tint(mb, '#C0703E'): sheet(mb, f, 44, 10, PLASTER, lambda u, v: lerp(.62, 1, v)*(.94+.10*n3((u*30, v*9, 0), 1.)), lambda u, v: (tri_wave(u*3), v*.8), flip=False); sheet(mb, lambda u, v: f(u, v)*.985+Vector((0, 0, .004)), 44, 8, PLASTER, lambda u, v: lerp(.45, .85, v), lambda u, v: (tri_wave(u*3), v*.8), flip=True)
    tube(mb, [f(i/44, 1)+Vector((0, 0, .004)) for i in range(45)], .022, col='#D98A52', n=8, reg=PLASTER, k=1); tn = tint(mb, '#A8C4C4'); tn.__enter__(); sheet(mb, lambda u, v: Vector((a*.94*v*math.cos(6.2832*u), b_*.94*v*math.sin(6.2832*u), .43+.003*math.sin(v*14))), 36, 6, PLASTER, lambda u, v: .92+.10*math.sin(v*14), lambda u, v: (.5+.3*v*math.cos(6.283*u), .5+.3*v*math.sin(6.283*u)), flip=True); tn.__exit__(None, None, None)
    for t in (.7, 2.44, 3.84, 5.58): x, y = a*.72*math.cos(t), b_*.80*math.sin(t); tube(mb, [(x*.92, y*.92, .20), (x*1.12, y*1.12, .10), (x*1.05, y*1.05, .02)], .026, .034, BRASS, 8, PLASTER)
    [soft(mb, (a*.97*math.cos(6.2832*i/20), b_*.97*math.sin(6.2832*i/20), .485+.05*abs(math.cos(6.2832*i/20))**3), (.022, .022, .022), '#E09A62', 2, 0, 7, 5) for i in range(20)]; [curve_seg(mb, R, (s_*a*.99, -.07, .56), (s_*(a+.10), 0, .60), (s_*a*.99, .07, .56), (.018, .018), BRASS) for s_ in (-1, 1)]
    box(mb, R, (0, .05, .600), (.16, .84, .026), '#B98A58', 1, bev=.008); soft(mb, (0, -.12, .613), (.10, .07, .045), '#EFE4C0', 3, .03, 10, 6); soft(mb, (0, .14, .613), (.11, .09, .06), '#D9A860', 2.4, .14, 12, 7); return mb
def p_cloak_dummy(R, col='#3E8086'):
    """Manichino con il mantello del corriere e la camicia di lana."""
    mb = MB(); turn(mb, [(.03, .10, .8), (.03, 1.42, 1), (.05, 1.47, 1), (.05, 1.56, 1), (0, 1.58, 1)], '#8A5636', n=12); [curve_seg(mb, R, (0, 0, .16), (.16*math.cos(a), .16*math.sin(a), .14), (.27*math.cos(a), .27*math.sin(a), 0), (.045, .045), '#7A4A2E') for a in (.5, 2.6, 4.7)]
    soft(mb, (0, 0, .72), (.36, .24, .70), '#A89878', 2.8, .04, 20, 12); g = lambda u, v: (lambda t, k: Vector((.24*k*math.cos(t), .17*k*math.sin(t), lerp(.20, 1.46, v))))(math.radians(lerp(-62, 242, u)), (lerp(1.55, 1.0, v**.8) if v < .86 else lerp(1.0, .34, ((v-.86)/.14)**1.4))*(1+.07*math.sin(u*44)*(1-v)**.6)); o = getattr(mb, 'cls', None); mb.cls = CLOTH_
    for fl in (False, True): tn = tint(mb, col); tn.__enter__(); sheet(mb, g, 84, 26, PLASTER, lambda u, v: .86+.14*math.sin(u*44+1.2), lambda u, v: (tri_wave(u*2), v), flip=fl); tn.__exit__(None, None, None)
    [tube(mb, [g(i/30, v) for i in range(31)], .010, col='#D9B45E', n=5, reg=PLASTER, k=1) for v in (.02, .07)]; mb.cls = o; soft(mb, (0, .02, 1.36), (.30, .27, .16), '#34707A', 2.2, .12, 18, 9); soft(mb, (.03, -.15, 1.38), (.055, .03, .055), BRASS, 2, 0, 10, 6); return mb
def p_reed_screen(R):
    """Paravento di carta di riso a tre ante, canne dipinte."""
    mb = MB(); x, y, a = -.62, 0, 22
    for k in range(3):
        with put(mb, x, y, 0, a):
            w, h = .44, 1.55; [box(mb, R, (q, 0, h/2+.03), (.04, .045, h), '#8A5636', 2, bev=.008) for q in (.02, w-.02)]; [box(mb, R, (w/2, 0, z), (w, .042, .045), '#8A5636', 0, bev=.008) for z in (.10, h)]; curve_seg(mb, R, (.02, 0, h+.02), (w/2, 0, h+.14), (w-.02, 0, h+.02), (.04, .045), '#8A5636')
            mb.add([(x_, y_, z_) for y_ in (-.004, .006) for x_, z_ in ((.03, .11), (w-.03, .11), (w-.03, h), (.03, h))], [(0, 1, 2, 3), (7, 6, 5, 4)], [uv(PLASTER, *q) for q in ((.2, .1), (.4, .1), (.4, .8), (.2, .8))*2], [tuple(c*.98 for c in hx('#DCCFA8'))]*8, smooth=False)
            for i in range(8): q = .08+.04*i; H_ = R.uniform(.6, 1.15); t = R.uniform(-.05, .05); P0, P1 = Vector((q, -.010, .14)), Vector((q+t, -.010, .14+H_)); tube(mb, [P0, P0.lerp(P1, .5)+Vector((t*.3, 0, 0)), P1], .005, .003, '#5E8A7A', 4, PLASTER, 3); leaf_to(mb, R, P1, P1+Vector((t*.6, 0, .13)), ('#A8824A', '#8E6A3A')); leaf_to(mb, R, P0.lerp(P1, .45), P0.lerp(P1, .45)+Vector((R.choice((-1, 1))*.08, 0, .16)), ('#5E8A7A', '#7EA08A'))
        t = math.radians(a); x += .45*math.cos(t); y += .45*math.sin(t); a = -a
    return mb
def pulley_rope(mb, R, x, y, z1, z0):
    """Carrucola di legno col canapo e il gancio."""
    box(mb, R, (x, y, z1-.10), (.06, .10, .22), '#7A4A2E', 2, bev=.012); turn_y(mb, (x, y, z1-.22), .075, .05, IRONC); [soft(mb, (x, y, z1-.30), (.13, .08, .16), '#8A5A36', 2.6, 0, 14, 8, W_PAINT[1])]
    [rope(mb, (x+s_*.045, y, z1-.22), (x+s_*.030, y, z0+(.55 if s_ > 0 else .28)), '#C9A46A', .014, 26) for s_ in (-1, 1)]; soft(mb, (x, y, z0+.20), (.10, .07, .13), '#8A5A36', 2.6, 0, 12, 8, W_PAINT[1]); tube(mb, [(x, y, z0+.20), (x, y, z0+.12), (x+.05, y, z0+.05), (x, y, z0), (x-.05, y, z0+.05)], .012, col=IRONC, n=7, reg=PLASTER, k=6)
def house_bridge(R):
    rm = Room('house_bridge'); X, Y, h, zr, wood = 4.4, 1.95, 2.42, 3.75, '#6E4630'; b = rm.g['Base']; ras, cream = '#A83A4E', '#E6C6A0'; H = (-4.05, -3.05, -1.90, -1.02); P1, P2 = -1.42, 1.50
    fl_hole(b, R, -X, X, -Y, Y, H, .21, ('#8E5A34', '#9A6640', '#7E4E2C', '#A67248')); stair_hole(rm, R, *H, wood, 'x'); rim(rm, R, rect_poly(-X, X, -Y, Y), wood, '#B0A490', .24); room_box(rm, -X, X, -Y, Y, h); F = wall_frames(-X, X, -Y, Y)
    gable_in(rm, R, -X, X, Y, h, zr, wood, ('#8A5E38', '#96683E', '#7E5432'), (ras, cream), rafters=9, collar=False)
    with put(rm.g['WallLeft'], -X, -Y, 0, 90): m = rm.g['WallLeft']; arch_wall(m, R, 2*Y, h, ras, ((2.55, .92, .82, 1.15, 1.),)); vine_band(m, R, 2*Y, h-.22, stem='#C97A6A', cols=('#C98A76', '#B86A5E', '#D9A08A'), berry='#D9B45E'); tn = put(m, 2.55, .12, .92); tn.__enter__(); arch_view(m, R, .88, 1.19, 1., .02, 4, '#6E4630', .40); tn.__exit__(None, None, None); tn = put(m, 2.55, 0, .92); tn.__enter__(); arch_ring(m, R, .82, 1.15, 1., 0, ('#C99A7A', '#B8866A'), .09, -.02, dep=.13); box(m, R, (0, -.05, -.03), (1.06, .30, .055), wood, bev=.014); plant(m, R, .18, -.09, 0, .6); plant(m, R, -.22, -.08, 0, .42); tn.__exit__(None, None, None)
    for g, x, y, rz, spans in (('WallBack', -X, Y, 0, ((0, P1+X, ras), (P1+X, P2+X, '#D9B48A'), (P2+X, 2*X, cream))), ('WallFront', X, -Y, 180, ((0, X-P2, cream), (X-P2, X-P1, '#D9B48A'), (X-P1, 2*X, ras)))):
        m = rm.g[g]
        with put(m, x, y, 0, rz):
            for i, (a, c, cc) in enumerate(spans):
                hol = ((1.52, .92, .60, 1.05, 1.),) if (g == 'WallBack' and i == 2) else ()
                with put(m, a, 0, 0):
                    arch_wall(m, R, c-a, h, cc, hol)
                    if cc == ras: vine_band(m, R, c-a, h-.22, stem='#C97A6A', cols=('#C98A76', '#B86A5E', '#D9A08A'), berry='#D9B45E')
                    if cc == cream: frame_in(m, R, c-a, h, 0, 3 if hol else 3, wood, .13, True, False, True)
            for a in (0, P1+X, P2+X, 2*X) if g == 'WallBack' else (0, X-P2, X-P1, 2*X): box(m, R, (a, -.06, h/2), (.19, .19, h), wood, 2, bev=.03)
            box(m, R, (X, -.05, h-.03), (2*X, .16, .20), wood, 0, bev=.03); box(m, R, (X, -.03, .07), (2*X, .07, .14), '#7A4E30', 0, bev=.014)
    m = rm.g['WallRight']
    with put(m, X, Y, 0, -90): arch_wall(m, R, 2*Y, h, cream); frame_in(m, R, 2*Y, h, 0, 3, wood, .13, True, False, True); vine_band(m, R, 2*Y, 1.02, stem='#8A8A56', cols=('#7E9A8A', '#8EA898', '#6E8A7A'), berry='#B8593A')
    m = p_shelf(R, .85, 1, .22, .34, '#8A5636', fill_pots(('#4E7E96', '#C98A4A', '#B8593A'))); on_wall(rm, F, 'WallRight', m, 3.05, 1.45, .06, False); on_wall(rm, F, 'WallRight', p_wall_lantern(R), 2.32, 1.68, .06, False)
    for t, w_, k in ((1.35, .95, 0), (6.9, 1.0, 1)): on_wall(rm, F, 'WallFront', p_shelf(R, w_, 2, .22, .34, '#8A5636', fill_linen if not k else fill_pots(('#8E5A3A', '#4E72A0', '#C98A4A'))), t, 1.35, .06, False)
    on_wall(rm, F, 'WallFront', p_cloaks(R, .95), 3.95, 1.68, .05, False)
    m = rm.g['WallBack']
    with put(m, 0, Y, 0): window_in(m, R, .52, 1.22, 1.30, 1.00, wood, muntins=(3, 3)); window_in(m, R, -.82, 1.22, .56, .90, wood, muntins=(1, 2))
    with put(m, 3.02, Y, .92): tn = put(m, 0, .12, 0); tn.__enter__(); arch_view(m, R, .66, 1.09, 1., .02, 6, wood, .33); tn.__exit__(None, None, None); arch_ring(m, R, .60, 1.05, 1., 0, ('#8A5636', '#7A4A2E'), .08, -.02, dep=.12); box(m, R, (0, -.07, -.03), (.84, .30, .055), wood, bev=.014); candle(m, R, .16, -.10, 0, .12); plant(m, R, -.14, -.09, 0, .42); [box(m, R, (s_*.52, -.05, .50), (.26, .035, .92), '#8A5636', 2, Matrix.Rotation(-s_*.25, 4, 'Z'), .010) for s_ in (-1, 1)]
    for x in (P1, P2):                                                                              # portali aperti fra le campate
        for s_ in (-1, 1): g = rm.g['WallBack' if s_ > 0 else 'WallFront']; curve_seg(g, R, (x, s_*(Y-.10), h-.72), (x, s_*(Y-.16), h-.14), (x, s_*(Y-.80), h-.08), (.13, .13), '#8A5636'); seg(g, R, (x, s_*(Y+.12), h+.02), (x, .0, zr-.12), (.16, .18), wood, .03)
        seg(rm.g['WallBack'], R, (x, -.6, h-.02), (x, Y, h-.02), (.17, .20), wood, .03); seg(rm.g['WallFront'], R, (x, -Y, h-.02), (x, -.6, h-.02), (.17, .20), wood, .03); box(rm.g['WallBack'], R, (x, .0, (h+zr)/2), (.13, .13, zr-h-.1), wood, 2, bev=.02); [curve_seg(rm.g['WallBack'], R, (x, 0, h+.35), (x, s_*.10, h+.75), (x, s_*.48, h+.80), (.09, .10), '#8A5636') for s_ in (-1, 1)]
    # posta
    on_wall(rm, F, 'WallBack', p_post_cabinet(R), 1.42, 0, .02); m = p_desk(R); on_wall(rm, F, 'WallBack', p_tile_stove(R), 2.55, 0, .04); rm.put(m, -3.02, .92, 0); [on_wall(rm, F, 'WallBack', p_wall_lantern(R), t, 1.62, .04, False) for t in (2.06, 4.25)]; on_wall(rm, F, 'WallLeft', p_wall_lantern(R), 3.36, 1.72, .04, False)
    rm.put(p_bench(R, .82, .26, .42, '#8A5636'), -2.90, .28, 4); m = p_shelf(R, 1.55, 2, .36, .34, '#7A4E30', None); [post_bag(m, R, -.52+.52*i, -.20, .024, .86, ('#8A5630', '#A0683A', '#7A4A2A')[i]) for i in range(3)]; [post_bag(m, R, -.30+.55*i, -.20, .364, .80, ('#A0683A', '#6E5A3A')[i]) for i in range(2)]; soft(m, (.62, -.20, .364), (.34, .24, .20), '#C9B48A', 3, .05, 16, 9); on_wall(rm, F, 'WallLeft', m, 2.55, .10, .02)
    m = p_pegs(R, .95, ()); [post_bag(m, R, x, -.14, -.86, .95, c, 0, True) for x, c in ((-.26, '#8A5630'), (.22, '#6E4A2E'))]; on_wall(rm, F, 'WallLeft', m, 1.30, 1.82, .02, False) if True else None
    for x, y, s_, c in ((-3.78, .30, 1., '#CDB083'), (-1.72, 1.52, .72, '#C9A878')): m = MB(); sack(m, R, 0, 0, s_, c); rm.put(m, x, y)
    m = MB(); post_bag(m, R, 0, 0, 0, 1.1, '#8A5630', 20); rm.put(m, -2.25, .62, solid=False); m = MB(); [box(m, R, (R.uniform(-.3, .3), R.uniform(-.2, .2), .006), (.15, .10, .006), R.choice(('#EFE0BE', '#E6D2A6')), 0, Matrix.Rotation(R.uniform(0, 3), 4, 'Z'), .001) for _ in range(6)]; rm.put(m, -1.95, .25, solid=False)
    rm.put(p_rug(R, 2.55, .92, ('#2E4E7E', '#C9A860', '#3E6496', '#D9C08A', '#263E66')), -1.15, -.42, 0, .006, solid=False); [rope_rail(b, R, [(H[1]+.10, H[2]+.05), (H[1]+.10, H[3]+.08)], 0, .88), rope_rail(b, R, [(H[1]+.10, H[3]+.08), (H[0]+.75, H[3]+.08)], 0, .88)]; rm.box((H[1]+.05, H[2], 0), (H[1]+.16, H[3]+.1, 1.)); rm.box((H[0]+.72, H[3]+.02, 0), (H[1]+.16, H[3]+.14, 1.)); rm.box((H[0], H[2], -.02), (H[1], H[3], 0))
    # galleria: letto da giorno, amaca, piante, montacarichi
    on_wall(rm, F, 'WallBack', p_daybed(R, 1.55), X+.42, 0, .05); m = p_hammock(R, 2.3, '#C9705A'); rm.put(m, .55, .62, 18, solid=False) if False else None
    M = MB(); f = lambda u, v: (lambda x: Vector((x, .34*(v-.5)*2*(1-.72*abs(2*u-1)**2.2), .92+.80*(2*u-1)**2+.16*(2*v-1)**2*(1-abs(2*u-1)**3))))(lerp(-1.18, 1.18, u)); o = getattr(M, 'cls', None); M.cls = CLOTH_; C = [hx(c) for c in ('#E6D2AE', '#B8503A', '#E6D2AE', '#D9A86A', '#4E7A8E', '#E6D2AE')]
    [sheet(M, f, 60, 14, PLASTER, lambda u, v: C[int(u*23.99) % 6], lambda u, v: (tri_wave(u*2), v), flip=fl) for fl in (False, True)]; M.cls = o
    for s_ in (-1, 1): e = Vector((s_*1.44, 0, 1.92)); [rod(M, tuple(f(0 if s_ < 0 else 1, i/5)), tuple(e), .006, '#C9A46A', n=5) for i in range(6)]
    [tube(M, [f(i/14, v)-Vector((0, 0, .0)), f(i/14, v)+Vector((0, (2*v-1)*.02, -.09))], .008, .003, '#E6D2AE', 5, PLASTER, 2) for i in range(1, 14) for v in (0, 1)]; cushion(M, (-.62, 0, 1.12), .34, '#4E7A8E', 78, 90, .12); rm.put(M, (P1+P2)/2, .52, 0, 0, 'Base', False); rm.box((-.9, .30, .8), (1.0, .75, 1.3))
    for x, y, z in ((-1.05, 1.55, 1.75), (P2-.32, 1.60, 1.80), (P1+.30, 1.0, 1.95), (.02, 1.70, 2.0), (P2+.1, .9, 1.9)): m = MB(); jar(m, 0, 0, 0, R.choice(('#B8593A', '#8E5A3A')), .16, .10, .8); [tube(m, [(.05*math.cos(a), .05*math.sin(a), .15), (.17*math.cos(a), .17*math.sin(a), .20), (.21*math.cos(a), .21*math.sin(a), .20-R.uniform(.15, .55))], .006, .003, '#5E7E3C', 4, PLASTER, 4) for a in (.57*i for i in range(11))]; [leaf(m, R, Vector((R.uniform(.08, .23)*math.cos(a), R.uniform(.08, .23)*math.sin(a), R.uniform(-.28, .30))), R.uniform(.07, .12)) for a in (R.uniform(0, 6.28) for _ in range(70))]; [rod(m, (.09*math.cos(a), .09*math.sin(a), .15), (0, 0, .62), .004, '#C9A46A', n=4) for a in (0, 2.1, 4.2)]; rod(m, (0, 0, .62), (0, 0, max(.7, lerp(h, zr, 1-y/Y)-z)), .004, '#C9A46A', n=4); rm.put(m, x, y, 0, z, 'WallBack', False)
    [rm.put((lambda m: (plant(m, R, 0, 0, 0, s_), m)[-1])(MB()), x, y) for x, y, s_ in ((P1+.24, .10, .95), (P2-.22, 1.42, .85))]
    rm.put(p_open_hatch(R, .84, .74, '#8E5A34', -100), .15, -1.05); m = MB(); pulley_rope(m, R, 0, 0, zr-.12, .62); rm.put(m, .15, -.98, 0, 0, 'WallBack', False); rm.put(p_crate(R, .46, .32, None), 1.02, -1.42, 12); m = p_rope_coils(R, 2); rm.put(m, 1.02, -.92, 0, 0, solid=False)
    # camera
    m = MB(); bed(m, R, 1.18, 1.86, '#8A5232', ('#4E7E96', '#E2CC9A', '#6E9AA8', '#C98A4A'), '#F0E6D0', head=1.05, foot=.62, style=1); rm.put(m, 3.30, Y-.12, 0); m = p_nightstand(R); rm.put(m, 4.10, Y-.32, 0); rm.put(p_cloak_dummy(R), 2.02, 1.42, 12); rm.put(p_reed_screen(R), 3.72, -.42, -14); rm.put(p_copper_tub(R), 2.62, -1.38, 6); m = p_stool(R, .16, .34, '#8A5636'); folded(m, R, 0, 0, .345, .26, .20, 2); rm.put(m, 1.82, -1.52, 20) if False else rm.put(m, 1.86, -.95, 20); rm.put(p_trunk(R, .82, .48, .50, '#5E3E2A', IRONC, BRASS), 4.02, -1.42, -90); rm.put(p_rug(R, 1.35, .95, ('#A8553A', '#E2CC9A', '#4E7E96', '#C98A4A', '#8E4A38')), 2.55, -.42, 4, .006, solid=False); on_wall(rm, F, 'WallBack', p_wall_lantern(R), X+3.62, 1.62, .04, False); rm.put(p_bucket(R, .16, .28, '#A8C4C4'), 3.45, -1.62)
    for x, y in ((-2.7, -.3), (2.75, -.35)): m = p_hanging_lantern(R, .75); m.hung = True; rm.put(m, x, y, 0, lerp(h, zr, 1-abs(y)/Y)-.18, 'Ceiling', False)
    rm.light('omni', (-1.85, .75, .75), '#FF8A3A', 2.0, 4.0, True); rm.light('omni', (-2.7, -.3, 2.05), '#FFB45E', 1.7, 4.8); rm.light('omni', (2.75, -.35, 2.05), '#FFB45E', 1.7, 4.8); rm.light('omni', (-2.32, 1.45, 1.62), '#FFB45E', .7, 2.8); rm.light('omni', (4.0, 1.35, 1.10), '#FFB45E', .5, 2.8); rm.light('omni', (-.12, 1.45, 1.62), '#FFB45E', .8, 3.2); rm.light('omni', (.4, -1.1, 2.0), '#FFB45E', .8, 4.2)
    rm.exits += [dict(to='outside', at=[H[0]+.62, 0, -(H[3]+.10)])]; rm.info = dict(size=[2*X, 2*Y, zr], spawn=[-3.55, .05, .42], cam='corner', sky=2.4); return rm
# ---------- casa a onda
def p_round_stove(R, h=2.35):
    """Stufa tonda di maiolica verde a due corpi, mensola di pietra e bocca col fuoco vero."""
    mb = MB(); cols = ('#5E8A5A', '#6E9A66', '#4E7A4E', '#7EA872'); r = .56; mo = lambda u, v: in_arch(((u/r+math.pi/2+math.pi) % 6.2832-math.pi)*r, v-.22, .52, .56, 1., .0) and v > .22
    turn(mb, [(r+.14, 0, .7), (r+.15, .10, 1), (r+.08, .14, .9)], '#B8A488', reg=S_PAINT[0], n=36, wob=.015); brick_skin(mb, R, lambda u, v: Vector((r*math.cos(u/r), r*math.sin(u/r), v)), (0, 6.2832*r), (.13, 1.08), .176, .19, cols, .035, .007, S_PAINT[0], mo, '#3E5A3E')
    turn(mb, [(r+.05, 1.06, .8), (r+.12, 1.10, 1), (r+.12, 1.17, 1), (r-.02, 1.19, .95), (0, 1.19, .9)], '#C9B48E', reg=S_PAINT[0], n=36); rr = lambda v: (.40-.10*(max(0, v-1.18)/.62)**1.6) if v < 1.80 else .30
    [brick_skin(mb, R, lambda u, v: Vector((rr(v)*math.cos(u/.40), rr(v)*math.sin(u/.40), v)), (0, 6.2832*.40), (a, c), .18, .15, cols, .030, .006, S_PAINT[0], None, '#3E5A3E') for a, c in ((1.18, 1.78), (1.84, h))]; [turn(mb, [(rr(z), z-.03, .8), (rr(z)+.055, z, 1), (rr(z), z+.04, .9)], '#4E7A4E', reg=PLASTER, n=32) for z in (1.81, h-.02)]
    with put(mb, 0, -r+.02, .22): recess(mb, R, .52, .56, .46, 1., 0., '#4A3A32', .3, ('#C9B48E', '#BEA47C', '#D6C29C'), .085, .5, -.05); tn = put(mb, 0, .22, .02); tn.__enter__(); [log(mb, R, (-.18, .05*k, .035), (.18, -.04*k, .06), .042, wob=.14, seg=1) for k in (-1, 1)]; log(mb, R, (-.12, -.04, .11), (.13, .05, .14), .036, wob=.14, seg=1); embers(mb, R, .42, .30, 34, .055, .9); flame(mb, R, .40, .36, 6); tn.__exit__(None, None, None)
    [tile(mb, R, [(q*math.cos(math.radians(a)), q*math.sin(math.radians(a))) for q, a in ((r+.10, a1), (r+.10, a0), (r+.44, a0), (r+.44, a1))], R.choice(('#B8A488', '#C6B498', '#A8947A')), S_PAINT, .055, bev=.02, h=.06) for a0, a1 in ((-145+15.7*i, -145+15.7*(i+1)) for i in range(7))]
    lamp(mb, R, -.38, -.30, 1.19+.42, 1.0); jug(mb, R, .36, -.32, 1.19, '#B8593A', .20, 0); jar(mb, .20, -.46, 1.19, '#8E5A3A', .11, .05); return mb
def p_lute(R, s=1.):
    """Liuto: cassa a mandorla con rosetta, manico tastato, cavigliere piegato, corde."""
    mb = MB(); soft(mb, (0, -.03*s, -.62*s), (.33*s, .13*s, .46*s), '#B87A3C', 2.1, .0, 22, 12, W_PAINT[1]); turn_y_at(mb, (0, -.095*s, -.40*s), .150*s, .012, '#DDB070'); turn_y_at(mb, (0, -.104*s, -.38*s), .052*s, .008, '#4A2E1C'); ring_rod(mb, (0, -.110*s, -.38*s), .060*s, .006*s, '#7A4A2A', 22, 'y')
    seg(mb, R, (0, -.07*s, -.20*s), (0, -.07*s, .22*s), (.055*s, .040*s), '#7A4A2A', .008); seg(mb, R, (0, -.065*s, .22*s), (0, .01, .36*s), (.060*s, .030*s), '#5E3820', .006); [box(mb, R, (0, -.093*s, z*s), (.056*s, .006, .006), BRASS, bev=.001) for z in (-.14, -.06, .02, .09, .15)]; box(mb, R, (0, -.110*s, -.52*s), (.12*s, .016, .020), '#5E3820', bev=.004)
    [rod(mb, ((-.018+.009*i)*s, -.100*s, .22*s), ((-.036+.018*i)*s, -.118*s, -.52*s), .0018, '#EFE4C8', n=3) for i in range(5)]; [rod(mb, (-.055*s, .0, (.25+.03*i)*s), (.055*s, .0, (.25+.03*i)*s), .006*s, '#DDB070', n=5) for i in range(4)]; return mb
def p_drum(R, r=.18, col='#A8553A', skin='#E6D2A8'):
    mb = MB()
    with put(mb, 0, -.09, 0): turn_y_at(mb, (0, 0, 0), r, .15, col); turn_y_at(mb, (0, -.005, 0), r*.96, .155, skin); [ring_rod(mb, (0, y, 0), r*1.01, .010, '#8A5636', 28, 'y') for y in (-.075, .070)]; [rod(mb, (r*1.01*math.cos(a), -.07, r*1.01*math.sin(a)), (r*1.01*math.cos(a+.2), .07, r*1.01*math.sin(a+.2)), .005, '#E6D2A8', n=4) for a in (.4*i for i in range(16))]
    return mb
def boat_hull(mb, R, L, w, d, cols, rep=0):
    """Guscio di barca a fasciame: carena tonda, prua e poppa rialzate, bordo."""
    B = lambda t: (w/2)*max(.02, 1-abs(2*t-1)**3.2)**.55; S = lambda t: .30*abs(2*t-1)**2.6
    def f(t, a): c = math.cos(a); return Vector((lerp(-L/2, L/2, t)*(1-.05*(1-abs(c))), B(t)*math.copysign(abs(c)**.75, c), d*(1-math.sin(a)**.8)+S(t)*(1-.55*math.sin(a))))
    n = 10
    for i in range(n): a0, a1 = math.pi*i/n+.012, math.pi*(i+1)/n-.012; c = R.choice(cols); [(lambda tn: (tn.__enter__(), sheet(mb, lambda u, v: f(u, lerp(a0, a1, v))*(1. if fl else .985)+Vector((0, 0, 0 if fl else .012)), 30, 2, W_PAINT[1], lambda u, v: (1. if fl else .82)*(.96 if v in (0, 1) else 1.), lambda u, v: ((tri_wave(u*rep) if rep else u*.95), .1+(.8 if rep else .08)*v), flip=not fl), tn.__exit__(None, None, None)))(tint(mb, c)) for fl in (True, False)]
    [tube(mb, [f(i/30, a)+Vector((0, 0, .012)) for i in range(31)], .024, col='#7A4A2A', n=8, reg=W_PAINT[1], k=1) for a in (0, math.pi)]; [tube(mb, [f(t, math.pi/2)+Vector((0, 0, -.02)), f(t, 0).lerp(f(t, math.pi), .5)+Vector((math.copysign(.02, t-.5), 0, .10))], .036, .030, '#7A4A2A', 9, W_PAINT[1], 4) for t in (.0, 1.)]
def p_boat_bunks(R, L=2.05):
    """Letti a castello fatti con due barche: scaletta, materassi, coperte dipinte."""
    mb = MB(); wd = ('#B07C46', '#A06E3C', '#BC8A52')
    for z, cu in ((.12, ('#C9683A', '#D9B87A', '#4E8A8A', '#E2CC9A')), (1.18, ('#4E8A8A', '#C9A05A', '#3E7278', '#D9B87A'))):
        with put(mb, 0, -.46, z): boat_hull(mb, R, L, .92, .30, wd); soft(mb, (0, 0, .10), (L*.88, .74, .22), '#EFE4CC', 3.4, .02, 28, 9); tn = put(mb, L*.44, 0, .02, -90); tn.__enter__(); quilt(mb, .62, L*.88, .30, cu, (5, 7), .42, .10); tn.__exit__(None, None, None); cushion(mb, (L*.33, .06, .34), .42, '#F0E6D0', 70, 96, .13); cushion(mb, (L*.26, -.14, .36), .30, '#D9A23A', 62, 70, .12)
    for sx in (-1, 1): [curve_seg(mb, R, (sx*(L/2-.16), y, 0), (sx*(L/2-.02), y, .9), (sx*(L/2-.18), y, 1.55), (.075, .075), '#7A4A2A') for y in (-.12, -.80)]; box(mb, R, (sx*(L/2-.10), -.46, 1.14), (.08, .78, .07), '#7A4A2A', 1, bev=.014)
    for s_ in (-1, 1): seg(mb, R, (-.28+s_*.17, -1.18, 0), (-.28+s_*.17, -.92, 1.62), (.045, .05), '#8A5636', .010)
    [rod(mb, (-.46, -1.18+.26*z/1.62, z), (-.10, -1.18+.26*z/1.62, z), .018, '#A8764A', reg=W_PAINT[1]) for z in (.25, .53, .81, 1.09, 1.37)]; return mb
def p_music_stand(R):
    mb = MB(); turn(mb, [(.020, .10, .8), (.024, .5, 1), (.018, .92, 1), (.03, .98, 1), (0, 1.0, 1)], '#6E4430', n=12); [curve_seg(mb, R, (0, 0, .20), (.14*math.cos(a), .14*math.sin(a), .16), (.24*math.cos(a), .24*math.sin(a), 0), (.030, .030), '#6E4430') for a in (.5, 2.6, 4.7)]; o = mb.M.copy(); mb.M = o @ Matrix.Translation((0, 0, 1.02)) @ Matrix.Rotation(math.radians(58), 4, 'X')
    box(mb, R, (0, 0, 0), (.50, .36, .018), '#8A5636', 0, bev=.006); box(mb, R, (0, -.175, .025), (.50, .022, .045), '#8A5636', 0, bev=.005)
    for s_ in (-1, 1):
        tn = tint(mb, '#F2E8CC'); tn.__enter__(); sheet(mb, lambda u, v: Vector((s_*.215*(u if s_ > 0 else 1-u), lerp(-.14, .14, v), .018+.030*math.sin(3.1416*(u if s_ > 0 else 1-u)**.6)*.8)), 10, 3, PLASTER, 1., lambda u, v: (.2+.4*u, .2+.4*v)); tn.__exit__(None, None, None)
        for j in range(4): y = .10-.062*j; [box(mb, R, (s_*.108, y-.007*q, .0465), (.165, .0016, .0012), '#5E4A34', bev=.0002) for q in range(4)]; [soft(mb, (s_*(.045+.022*i), y-.007*R.randint(0, 3), .0465), (.008, .007, .003), '#2E2018', 2, 0, 6, 4) for i in range(6)]
    mb.M = o; return mb
def p_plant_divider(R, w=1.45, h=1.42):
    """Scaffale divisorio aperto sui due lati, vasetti e annaffiatoi, edera che trabocca."""
    mb = MB(); d, c = .34, '#9A6A3C'; [box(mb, R, (x, y, h/2), (.05, .05, h), c, 2, bev=.010) for x in (-w/2, 0, w/2) for y in (-d/2+.02, d/2-.02)]; pc = ('#B8593A', '#C4704A', '#8E5A3A', '#5E7F78')
    for j, z in enumerate((.16, .56, .96, h)):
        [box(mb, R, (0, -d/2+d*(q+.5)/3, z), (w+.06, d/3-.004, .030), R.choice((c, '#A8764A')), 0, bev=.007) for q in range(3)]
        for i in range(7 if j < 3 else 0):
            x = -w/2+.13+(w-.26)*i/6; 
            if (i+j) % 3 == 0 or x > 0 and j == 1: jar(mb, x, R.uniform(-.06, .06), z+.015, R.choice(pc), R.uniform(.10, .18), .055)
            else: turn(mb, [(.040, 0, .7), (.058, .085, 1), (.064, .09, 1), (.060, .105, .9), (0, .098, .4)], R.choice(pc), (x, 0, z+.015), PLASTER, 14); [leaf(mb, R, Vector((x+R.uniform(-.03, .03), R.uniform(-.03, .03), z+.12+R.uniform(0, .05))), R.uniform(.06, .12), (('#6E9A40', '#82AC4C', '#557F34'), ('#7EA05A', '#5E8A4A'))[i % 2]) for _ in range(16)]
    for i in range(6): x = -w/2+.12+(w-.24)*i/5; turn(mb, [(.06, 0, .7), (.085, .11, 1), (.092, .115, 1), (.086, .135, .9), (0, .125, .4)], R.choice(pc), (x, 0, h+.015), PLASTER, 16); [leaf(mb, R, Vector((x+R.uniform(-.08, .08), R.uniform(-.08, .08), h+.15+R.uniform(0, .16))), R.uniform(.08, .16)) for _ in range(34)]
    for i in range(13):
        x = R.uniform(-w/2, w/2); y = R.choice((-1, 1))*(d/2+.03); L = R.uniform(.35, .95); P = [Vector((x, y*.5, h+.15)), Vector((x+R.uniform(-.05, .05), y*1.1, h+.12)), Vector((x+R.uniform(-.08, .08), y*1.15, h-.10-L*.4)), Vector((x+R.uniform(-.12, .12), y*1.1, h-.05-L))]; tube(mb, P, .006, .003, '#5E7E3C', 4, PLASTER, 4)
        for k in range(round(L*22)): t = R.random(); s_ = min(2, int(t*3)); p = P[s_].lerp(P[s_+1], t*3-s_); leaf(mb, R, p, R.uniform(.05, .09))
    return mb
def watering_can(R, col='#5E8A7A'):
    mb = MB(); turn(mb, [(.10, 0, .7), (.115, .02, 1), (.095, .22, 1), (.10, .23, 1), (.085, .225, .5), (0, .20, .3)], col, reg=PLASTER, n=24); tube(mb, [(.09, 0, .06), (.20, 0, .16), (.29, 0, .30)], .020, .013, col, 10, PLASTER, 5); turn(mb, [(.012, 0, .8), (.040, .035, 1), (0, .040, .9)], col, (.29, 0, .29), PLASTER, 14); tube(mb, [(-.09, 0, .05), (-.20, 0, .13), (-.12, 0, .30), (.05, 0, .28), (.08, 0, .22)], .010, col=col, n=8, reg=PLASTER, k=6); return mb
def p_wave_counter(R, w=1.95, h=.86):
    """Banco di cucina col bordo a onda, acquaio di metallo, sportelli intagliati."""
    mb = MB(); e = lambda x: -.50-.13*math.sin((x+w/2)/w*6.2832*1.05+.5); n = 13
    for i in range(n): x0, x1 = lerp(-w/2, w/2, i/n), lerp(-w/2, w/2, (i+1)/n); tile(mb, R, [(x0, e(x0)-.05), (x1, e(x1)-.05), (x1, 0), (x0, 0)], R.choice(('#C08A52', '#B07C46', '#CC9860')), W_PAINT, h, bev=.010, h=.065, gap=.0015, wood=True)
    tn = tint(mb, '#8A5A36'); tn.__enter__(); sheet(mb, lambda u, v: Vector((lerp(-w/2+.02, w/2-.02, u), e(lerp(-w/2, w/2, u)), (h-.06)*v)), 40, 6, W_PAINT[1], lambda u, v: lerp(.66, 1, min(1, v*2)), lambda u, v: (.1+.8*v, tri_wave(u*3)), flip=False); [quad(mb, V, W_PAINT[1], .8) for V in ([(-w/2+.02, 0, 0), (-w/2+.02, e(-w/2), 0), (-w/2+.02, e(-w/2), h-.06), (-w/2+.02, 0, h-.06)], [(w/2-.02, e(w/2), 0), (w/2-.02, 0, 0), (w/2-.02, 0, h-.06), (w/2-.02, e(w/2), h-.06)])]; tn.__exit__(None, None, None)
    for i, x in enumerate((-.68, -.12, .52)):
        a = math.degrees(math.atan2(e(x+.05)-e(x-.05), .1))
        with put(mb, x, e(x)-.012, 0, a): box(mb, R, (0, 0, .42), (.42, .030, .58), ('#5E8A7A', '#A8764A', '#5E8A7A')[i], 2, bev=.010); [curve_seg(mb, R, (s_*.02, -.022, .24), (s_*.17, -.022, .42), (s_*.02, -.022, .60), (.022, .014), '#C99A5E', 7) for s_ in (-1, 1)]; [leaf_to(mb, R, Vector((0, -.024, .30+.07*k)), Vector((s_*.075, -.026, .36+.07*k)), ('#D9B878',)) for k in range(3) for s_ in (-1, 1)]; soft(mb, (.17, -.035, .41), (.03, .03, .03), BRASS, 2, 0, 9, 6)
    with put(mb, .38, -.30, h): box(mb, R, (0, 0, .006), (.46, .34, .022), '#9AA2A6', bev=.010); tn = tint(mb, '#4E565A'); tn.__enter__(); quad(mb, [(-.18, -.12, .0185), (.18, -.12, .0185), (.18, .12, .0185), (-.18, .12, .0185)], PLASTER, .75); tn.__exit__(None, None, None); tube(mb, [(0, .15, .02), (0, .15, .22), (0, .06, .26), (0, .01, .20)], .014, .012, BRASS, 9, PLASTER); [rod(mb, (s_*.09, .15, .02), (s_*.09, .15, .06), .010, BRASS) for s_ in (-1, 1)]
    veg(mb, R, -.62, -.36, h, 9); herb_pile(mb, R, -.28, -.40, h, 12); bowl(mb, -.10, -.18, h, .11, '#8E5A3A', '#D9B878'); jar(mb, -.42, -.12, h, '#B8593A', .16, .06); jar(mb, -.82, -.12, h, '#5E7F96', .20, .07); return mb
def curved_board(mb, R, lo, up, col, lim, z=.004):
    """Asse curva intera: faccia unica con vena che segue la curva, spigoli scuri e testa leggermente smussata."""
    up = up[::-1]; n = len(lo)-1; X, Y = lim; c0 = R.uniform(.86, 1.06); u0, v0, reg = R.uniform(0, .5), R.uniform(.1, .7), R.choice(W_PAINT); cl = lambda x, y: (max(-X, min(X, x)), max(-Y, min(Y, y)))
    F = lambda u, v: (lambda i: (lambda f: (lambda p, q: Vector((*cl(lerp(p[0], q[0], lerp(.012, .988, v)), lerp(p[1], q[1], lerp(.012, .988, v))), z-.007*max(0, abs(2*v-1)-.90)/.10-.007*max(0, abs(2*u-1)-.985)/.015+.0015*math.sin(v*9+u*3))))((lerp(lo[i][0], lo[i+1][0], f), lerp(lo[i][1], lo[i+1][1], f)), (lerp(up[i][0], up[i+1][0], f), lerp(up[i][1], up[i+1][1], f))))(min(1, max(0, u))*n-i))(min(n-1, int(u*n)))
    with tint(mb, col): sheet(mb, F, 16, 6, reg, lambda u, v: c0*(.62 if v in (0, 1) or u in (0, 1) else .97+.07*math.sin(v*17+u*5)), lambda u, v: (u0+u*.48, v0+.18*v))
def house_wavy(R):
    rm = Room('house_wavy'); X, Y, wood, sage = 4.2, 2.75, '#8E5E34', '#AEB888'; b = rm.g['Base']; KX = ((-4.6, 2.25), (-4.2, 2.32), (-2.2, 3.55), (.62, 2.58), (2.6, 3.20), (4.2, 2.32), (4.6, 2.22))
    def zc(x):
        x = max(-4.55, min(4.55, x)); i = max(k for k in range(len(KX)-1) if KX[k][0] <= x); (a, p), (c, q) = KX[i], KX[i+1]; t = (x-a)/(c-a); return lerp(p, q, t*t*(3-2*t))
    B = rect_poly(-X, X, -Y, Y); cy = -9.2; r = 6.2; under(b, B, '#3A2A20'); cols = ('#B5813F', '#A87338', '#C08D4C', '#9C6A32', '#BA8644')    # assito curvo che accompagna le due onde
    curve = lambda x: .42*math.sin((x+X)/(2*X)*6.2832*1.05-.4)
    y = -Y-.7
    while y < Y+.7:
        w_ = R.uniform(.17, .23); xb = -X-R.uniform(0, 1.3)
        while xb < X:
            xe = xb+R.uniform(1.3, 2.2); n = 7; lo = [(lerp(xb, xe, i/n), y+curve(lerp(xb, xe, i/n))) for i in range(n+1)]; up_ = [(p, q+w_) for p, q in lo][::-1]; cc = R.choice(cols)
            q = clip(lo+up_, B); len(q) > 2 and curved_board(b, R, lo, up_, cc, (X, Y))
            xb = xe
        y += w_
    rim(rm, R, B, wood, '#A89C8A', .24); room_box(rm, -X, X, -Y, Y, 2.4); F = wall_frames(-X, X, -Y, Y)
    for g, (x, y, rz, W) in F.items():
        m = rm.g[g]; top = (lambda u: zc(-X+u)) if g == 'WallBack' else (lambda u: zc(X-u)) if g == 'WallFront' else (lambda u: 2.32)
        with put(m, x, y, 0, rz): arch_wall(m, R, W, 2.6, sage, (), None, top=top, foot=.74); box(m, R, (W/2, -.03, .08), (W, .06, .16), wood, 0, bev=.014)
    # tetto a onde: canne che seguono la curva, legature, centine
    mc = rm.g['Ceiling']; yy = -Y-.12; nx = 46
    while yy < Y+.05:
        w_ = R.uniform(.085, .125); g = rm.g['WallBack'] if yy > Y-.34 else mc; c = R.choice(('#D2A24C', '#C49440', '#DCAE5C', '#B88836', '#CA9A48')); o_ = R.uniform(0, .02)
        with tint(g, c): sheet(g, lambda u, v: (lambda x: Vector((x, yy+w_*.96*v, zc(x)-o_-.022*math.sin(math.pi*v))))(lerp(-X-.1, X+.1, u)), nx, 3, W_PAINT[1], lambda u, v: .70 if v in (0, 1) else 1., lambda u, v: (tri_wave(u*4), .1+.12*v), flip=True); sheet(g, lambda u, v: (lambda x: Vector((x, yy+w_*v, zc(x)+.05)))(lerp(-X-.1, X+.1, u)), nx, 1, STRAWT if 'STRAWT' in globals() else W_PAINT[1], .85, lambda u, v: (tri_wave(u*4), .1+.12*v), flip=False)
        yy += w_
    for x in (-3.6, -2.9, -2.2, -1.5, -.8, -.1, .62, 1.3, 1.95, 2.6, 3.2, 3.8): rod(mc, (x, -Y, zc(x)-.05), (x, Y, zc(x)-.05), .020, '#A87E46', reg=W_PAINT[1])
    for y, g in ((Y-.12, rm.g['WallBack']), (0, mc), (-Y+.12, rm.g['WallFront'])):
        xs = [lerp(-X, X, i/30) for i in range(31)]; [seg(g, R, (p, y, zc(p)-.12), (q, y, zc(q)-.12), (.15, .17), wood, .025) for p, q in zip(xs, xs[1:])]
        for xc, s_ in ((-2.2, 1.35), (2.6, 1.05)): zz = zc(xc)-.62; box(g, R, (xc, y, zz), (2*s_, .11, .13), wood, 0, bev=.02); box(g, R, (xc, y, (zz+zc(xc)-.2)/2), (.11, .10, zc(xc)-.2-zz), wood, 2, bev=.02); [seg(g, R, (xc+q*s_*.62, y, zz+.03), (xc+q*.08, y, zc(xc)-.24), (.075, .08), '#9A6A3C', .014) for q in (-1, 1)]
    for x in (-X+.09, .62, X-.09):
        g = rm.g['WallBack']; box(g, R, (x, Y-.09, zc(x)/2-.05), (.18, .18, zc(x)-.1), wood, 2, bev=.03); [curve_seg(g, R, (x, Y-.10, zc(x)-.85), (x+q*.10, Y-.10, zc(x)-.30), (x+q*.62, Y-.10, zc(x+q*.62)-.20), (.10, .11), '#9A6A3C') for q in (-1, 1) if abs(x+q*.6) < X]
    wb = rm.g['WallBack']
    with put(wb, 0, Y, 0): window_in(wb, R, 1.98, 1.18, .74, .80, wood, sill='#A8764A', muntins=(1, 2)); plant(wb, R, 1.82, -.16, 1.20, .5)
    with put(wb, -2.2, Y, 0): round_window_in(wb, R, 2.30, .26, wood)
    # pareti piene: zoccolo di doghe, fregio di foglie, finestra e mensole anche sui lati lunghi
    for g, gp in (('WallLeft', ()), ('WallRight', ()), ('WallFront', ((3.6, 5.1),))):
        x, y, rz, W = F[g]; m = rm.g[g]
        with put(m, x, y, 0, rz): wainscot(m, R, W, .92, '#7E9468', gp); vine_band(m, R, W, 1.12, gp, stem='#6E7A3E', cols=('#6E8450', '#7E9A5A', '#5E7446'), berry='#C9683A', s=1.15)
    with put(rm.g['WallLeft'], -X, -Y, 0, 90): m = rm.g['WallLeft']; window_in(m, R, 1.55, 1.30, .92, .74, wood, sill='#A8764A', muntins=(2, 2), curtains=None); plant(m, R, 1.30, -.17, 1.32, .55); plant(m, R, 1.78, -.17, 1.32, .45); [curtain(m, 1.55+q*.56, 2.10, .42, .92, '#C9853E', q, -.16) for q in (-1, 1)]; rod(m, (.85, -.16, 2.12), (2.25, -.16, 2.12), .016, '#7A4A2A', reg=W_PAINT[1])
    def notes(mb, R, w, k):
        x = -w/2+.03
        while x < w/2-.08:
            t = R.uniform(.030, .055); hh = R.uniform(.19, .26)
            if R.random() < .14: jar(mb, x+.05, 0, 0, R.choice(('#5E8A7A', '#B8593A', '#C98A4A')), R.uniform(.12, .18), .045); x += .13; continue
            box(mb, R, (x+t/2, 0, hh/2), (t, .17, hh), R.choice(('#8E3E34', '#3E6A70', '#C9973E', '#6E7E46', '#7A4A5E', '#D9C08A')), 2, bev=.004); [box(mb, R, (x+t/2, -.001, hh*q), (t+.003, .173, .008), '#D9B45E', bev=.001) for q in (.18, .80)]; x += t+.004
    on_wall(rm, F, 'WallLeft', p_shelf(R, 1.25, 2, .24, .34, wood, notes), 3.12, 1.38, .05, False); m = MB(); emblem(m, 'moon') if False else None
    m = p_shelf(R, 1.35, 3, .30, .36, wood, notes); on_wall(rm, F, 'WallLeft', m, .78, 0.02, .06); on_wall(rm, F, 'WallLeft', p_wall_lantern(R), .40, 1.62, .06, False); on_wall(rm, F, 'WallRight', p_wall_lantern(R), 3.9, 1.66, .06, False); on_wall(rm, F, 'WallRight', p_shelf(R, 1.0, 1, .22, .34, wood, fill_pots(('#5E8A7A', '#C98A4A', '#B8593A'))), 4.75, 1.45, .05, False)
    m = MB(); [painted_plate(m, R, x_, z_, .13, a, b_, c) for x_, z_, a, b_, c in ((-.20, 0, '#E6D8B0', '#5E8A7A', '#C9683A'), (.10, .16, '#DCE0D2', '#3E7278', '#C9A03E'), (.12, -.16, '#D9C08A', '#5E8A7A', '#B8593A'))]; on_wall(rm, F, 'WallRight', m, 3.35, 1.72, .03, False)
    rm.put(p_trunk(R, .78, .46, .48, '#5E7E78', IRONC, BRASS), -X+.40, -Y+1.75, 90); m = MB(); folded(m, R, 0, 0, 0, .38, .28, 3); rm.put(m, -X+.40, -Y+1.75, 90, .50, 'Base', False)
    rm.put(p_rug(R, 1.7, 1.15, ('#8E4A38', '#D9B87A', '#3E7278', '#C98A4A', '#7A3E34')), -2.55, -1.85, 4, .010, solid=False); m = p_stool(R, .20, .36, '#A8743E', '#3E7E80'); rm.put(m, -2.75, -1.80); rm.put(p_drum(R, .20, '#C9853E'), -2.15, -2.05, 30, .22, solid=False)
    # salotto della musica
    rm.put(p_round_stove(R), -X+.82, Y-.86, 38); rm.put(p_rug_round(R, 1.05, ('#3E7E80', '#C9A45E', '#4E8E8C', '#D9C08A', '#34706E')), -2.25, -.10, 0, .006, solid=False); [leaf_to(b, R, Vector((-2.25+q*math.cos(a), -.10+q*math.sin(a), .020)), Vector((-2.25+(q+.20)*math.cos(a+.25), -.10+(q+.20)*math.sin(a+.25), .021)), ('#D9C08A', '#C9A45E')) for q in (.22, .52) for a in (.524*i for i in range(12))]
    m = p_armchair(R, '#7E9A48', '#D9C9A2'); tn = put(m, .02, -.40, .47); tn.__enter__(); drape(m, .42, .32, '#D9B87A', .40, 0, 3, .015); tn.__exit__(None, None, None); rm.put(m, -2.05, .78, 12); m = p_armchair(R, '#C0502E', '#E2D2AE'); tn = put(m, -.05, -.40, .47); tn.__enter__(); drape(m, .40, .30, '#D9C9A2', .40, 0, 3, .015); tn.__exit__(None, None, None); rm.put(m, -1.42, -.58, -68)
    m = p_side_table(R, .27, .46, '#9A6A3C'); lamp(m, R, 0, 0, .46+.42, 1.0); cup(m, .15, -.10, .46, '#5E7F78'); book(m, R, -.12, .13, .46, '#A8432F', (.17, .12, .03), 30); rm.put(m, -2.55, -.30); rm.put(p_music_stand(R), -1.02, 1.42, -22)
    m = MB(); w_, L = 1.05, .95; o = getattr(m, 'cls', None); m.cls = CLOTH_; T_ = [hx(c) for c in ('#3E7278', '#B8603A', '#D9B45E')]; fq = lambda u, v: Vector((w_*(u-.5), -.05-.030*math.sin(u*17)*(1-v), -L*(1-v)-.16*math.sin(3.1416*u)*v))
    [sheet(m, fq, 48, 34, PLASTER, lambda u, v: tuple(k*(.90+.10*math.sin(u*17+1)) for k in (T_[1] if min(u, 1-u) < .09 or v < .10 else T_[2] if min(u, 1-u) < .115 or v < .125 else T_[0])), lambda u, v: (u, v), flip=fl) for fl in (False, True)]; m.cls = o
    for i in range(5): p = fq(.5, .20+.13*i)+Vector((0, -.012, 0)); [leaf_to(m, R, p, p+Vector((q*.22, -.012, .15)), ('#D9A860', '#C9805A')) for q in (-1, 1)]
    rod(m, (-w_/2-.12, -.05, .02), (w_/2+.12, -.05, .02), .020, '#7A4A2A', reg=W_PAINT[1]); on_wall(rm, F, 'WallBack', m, 1.95, 1.92, .02, False)
    m = MB(); box(m, R, (0, -.03, 0), (1.05, .05, .10), '#7A4A2A', 0, bev=.012)
    for i in range(7): x = -.44+.147*i; L = R.uniform(.34, .62); c = R.choice(('#A8703A', '#8A5630', '#C08A4E')); rod(m, (x, -.085, -.03), (x, -.080, -.03-L), .016, c, .013, 10, W_PAINT[1]); [soft(m, (x, -.100, -.10-.055*k), (.010, .006, .010), '#2E1C12', 2, 0, 6, 4) for k in range(5)]; [ring_rod(m, (x, -.082, z), .017, .004, BRASS, 10) for z in (-.06, -L+.02)]
    on_wall(rm, F, 'WallBack', m, 3.12, 1.98, .02, False); on_wall(rm, F, 'WallBack', p_lute(R, 1.05), 3.95, 1.95, .08, False); [on_wall(rm, F, 'WallBack', p_drum(R, r_, c), t, z, .03, False) for t, z, r_, c in ((4.36, 1.42, .17, '#A8553A'), (4.58, 1.86, .15, '#5E8A7A'))]
    m = MB(); turn(m, [(.22, 0, .8), (.25, .05, 1), (.25, .38, 1), (.22, .43, 1), (.21, .425, .9), (0, .43, 1)], '#A8553A', reg=PLASTER, n=28); [rod(m, (.255*math.cos(a), .255*math.sin(a), .05), (.255*math.cos(a+.2), .255*math.sin(a+.2), .39), .006, '#E6D2A8', n=4) for a in (.4*i for i in range(16))]; tn = tint(m, '#EADCB8'); tn.__enter__(); turn(m, [(.215, .432, 1), (0, .436, 1)], '#EADCB8', reg=PLASTER, n=28); tn.__exit__(None, None, None); rm.put(m, -.62, 2.30); rm.put(p_trunk(R, .66, .44, .46, '#8E4A38', IRONC, BRASS), -2.62, 2.38, 0); m = MB(); folded(m, R, 0, 0, 0, .36, .26, 3); rm.put(m, -2.62, 2.36, 0, .47, 'Base', False)
    m = MB(); plant(m, R, 0, 0, 0, 1.0); rm.put(m, -X+.34, .55); rm.put(yarn_basket(R, .22, ('#3E7278', '#C9683A', '#D9B45E', '#7E9A48', '#E2D2AE')), -X+.42, -.35); rm.put(p_logs(R, .55, 2), -X+.38, -1.05, 90)
    rm.put(p_plant_divider(R), .42, .92+.55, 90); rm.put(watering_can(R), .52, .28, 20, 0, solid=False); rm.put(p_basket(R, .24, .26, 'straw'), .30, -.30+.1, 0) if False else None
    # cucina e tavola
    on_wall(rm, F, 'WallBack', p_wave_counter(R), 5.90, 0, .03); on_wall(rm, F, 'WallBack', p_shelf(R, .95, 2, .22, .34, wood, fill_pots(('#5E7F96', '#B8593A', '#C98A4A'))), 5.35, 1.42, .04, False); m = MB(); [braid(m, R, x, 0, 0, '#E6DCC4', .34, .06) for x in (-.12, .14)]; on_wall(rm, F, 'WallBack', m, 5.35, 1.36, .14, False); m = p_hanging_food(R, .85, ('herb', 'garlic', 'herb')); on_wall(rm, F, 'WallBack', m, 7.05, 2.12, .04, False)
    rm.put(p_boat_bunks(R), X-.12, .98, -90); rm.put(p_rug_round(R, 1.18, ('#3E7E80', '#D9C08A', '#4E8E8C', '#C9A45E', '#34706E')), 1.95, -1.22, 0, .006, solid=False); [leaf_to(b, R, Vector((1.95+q*math.cos(a), -1.22+q*math.sin(a), .020)), Vector((1.95+(q+.24)*math.cos(a+.25), -1.22+(q+.24)*math.sin(a+.25), .021)), ('#D9C08A',)) for q in (.80,) for a in (.349*i for i in range(18))]
    m = p_round_table(R, .56, .74, '#A8743E'); z = .74; jar(m, 0, .05, z, '#D9D2BE', .20, .07, .6); [(rod(m, (.02*math.cos(a), .05+.02*math.sin(a), z+.15), (.11*math.cos(a), .05+.11*math.sin(a), z+.34+.05*(i % 3)), .003, '#6E8A4A', n=4), soft(m, (.11*math.cos(a), .05+.11*math.sin(a), z+.33+.05*(i % 3)), (.040, .040, .028), ('#F2E8D0', '#E6C85A', '#F2E8D0')[i % 3], 2, .1, 9, 6)) for i, a in enumerate(.6*q for q in range(11))]; [leaf(m, R, Vector((R.uniform(-.06, .06), .05+R.uniform(-.06, .06), z+.22)), .10) for _ in range(12)]
    [candle(m, R, x, y, z, k) for x, y, k in ((.22, .22, .12), (.30, .05, .09))]; plate(m, R, .12, -.28, z, .15, '#9A6A40', None); [loaf(m, R, .08+.09*i, -.28, z+.02, .13, 40*i) for i in range(2)]; [cup(m, x, y, z, c) for x, y, c in ((-.32, -.10, '#E6DCC4'), (-.12, .34, '#5E7F78'), (.38, -.14, '#E6DCC4'))]; plate(m, R, -.24, -.30, z, .10, '#D9CDB4', 'cheese'); crumbs(m, R, 0, -.2, z, .5, .3, 40); rm.put(m, 1.95, -1.22)
    for a, c, q in ((40, '#8A5636', '#3E7E80'), (128, '#A8743E', '#B8502E'), (222, '#8A5636', '#3E7E80'), (318, '#9A6A3C', '#C0602E')): t = math.radians(a); d_ = 1.0 if a != 318 else 1.18; rm.put(p_chair(R, c, q), 1.95+.92*d_*math.cos(t), -1.22+.92*d_*math.sin(t), a-90+(14 if a == 318 else 0))
    m = MB(); soft(m, (0, 0, 0), (.42, .42, .13), '#3E7E80', 4, .04, 20, 8); rm.put(m, 3.42, -.62, 20, 0, solid=False); rm.put(p_rug(R, 1.15, .75, ('#B8603A', '#D9B87A', '#4E8E8C', '#C98A4A', '#8E4A38')), 1.75, 1.32, 0, .006, solid=False)
    with put(rm.g['WallFront'], X, -Y, 0, 180): door_in(rm.g['WallFront'], R, 4.35, 1.02, 2.02, '#5E8A7A', True, wood)
    for x, y in ((-2.2, .35), (2.35, .25)): m = p_hanging_lantern(R, .75); m.hung = True; rm.put(m, x, y, 0, zc(x)-.08, 'Ceiling', False)
    [on_wall(rm, F, 'WallBack', (lambda m: (bunch(m, R, 0, 0, 0, c, .38, .12), m)[-1])(MB()), t, z, .16, False) for t, z, c in ((1.18, 1.85, '#A8894A'), (3.62, 2.35, '#8A9A4A'), (6.70, 2.18, '#A8894A'), (4.18, 2.45, '#7E9A5A'))]
    rm.light('omni', (-X+1.55, Y-1.62, .70), '#FF8A3A', 2.0, 4.2, True); rm.light('omni', (-2.2, .35, 2.25), '#FFB45E', 1.6, 5.0); rm.light('omni', (2.35, .25, 1.95), '#FFB45E', 1.6, 5.0); rm.light('omni', (2.15, -1.1, 1.15), '#FFB45E', .8, 3.2); rm.light('omni', (-2.55, -.30, .95), '#FFB45E', .6, 2.6); rm.light('omni', (-X+.42, -Y+.45, 1.62), '#FFB45E', 1.0, 3.6); rm.light('omni', (X-.42, -1.15, 1.66), '#FFB45E', 1.0, 3.6)
    rm.exits += [dict(to='outside', at=[-.15, 0, Y-.12])]; rm.info = dict(size=[2*X, 2*Y, 3.5], spawn=[-.15, .05, Y-.80], cam='corner', sky=2.2); return rm
ROOMS.update(house_courtyard=house_courtyard, house_bridge=house_bridge, house_wavy=house_wavy)
THEME_OF.update(house_courtyard='bed', house_bridge='inn', house_wavy='herbs')
