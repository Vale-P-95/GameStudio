# ---------- The Floe: le due vedute approvate 188 (sorgente calda fra la neve) e 189 (costa a scogliere con scala di ghiaccio). Zero crediti.
# Sorgente: conca d'acqua calda cinta di massi, sfiatatoi, paravento d'osso e pelli, panca, costola con lanterna. Il vapore e' un effetto del gioco, non geometria.
# Costa: scala di ghiaccio intagliata (2,4 m in 4,2), pianerottolo, parapetto di corda, costole ai piedi della scala, faraglioni di ghiaccio.
FV_ROCK, FV_WOOD = ('#7C8494', '#6A7286', '#8A8E98'), ('#8A6A4C', '#9A7A58', '#7C5E44', '#A88C66')
FV_PELT = ('#D8D0C0', '#C9BCA4', '#8E6A4A', '#4A6488')


def fv_rock(mb, R, x, y, sx, sy, sz, rz=0, snow_=True, z=-.06):
    """Masso di ardesia tondo col cappuccio di neve."""
    with put(mb, x, y, z, rz), tint(mb, R.choice(FV_ROCK)): slate(mb, lambda: boulder(mb, R, (0, 0, 0), (sx, sy, sz), rough=.13))
    if snow_ and C.lod < 2: snow_heap(mb, R, x, y, sx*.30, sy*.30, sz*.20, rz, z+sz*.80)


def fv_bone(mb, R, pts, rad, seg=None):
    painted(mb, M_BONE, lambda: bone(mb, R, pts, rad, TUSK, seg=seg))


def fv_hide(mb, R, a, b, drop, col, out=(0, -1, 0)):
    """Pelle appesa per l'orlo alto da a a b: pende con pieghe e finisce sfrangiata."""
    a, b, o = Vector(a), Vector(b), Vector(out).normalized(); sd = R.uniform(0, 90)
    def f(u, v):
        p = a.lerp(b, .5+(u-.5)*(1-.18*v)); p = p+o*(.07*math.sin(u*11+sd)*v+.05*v)
        return p+Vector((0, 0, -.07*math.sin(math.pi*u)*(1-v)-drop*v*(1+.28*n3((u*5+sd, 2.3, 1), 1.))))
    two_faced(mb, f, L3(10, 6, 3), L3(6, 4, 2), col, lambda u, v: 1.02-.28*v+.20*n3((u*6+sd, v*6, 3), 1.), .025)


def fv_post(mb, R, x, y, z, h, lean=(0, 0), r=.085):
    """Paletto d'osso col nodo in cima e la legatura di corda."""
    a, b = Vector((x, y, z-.25)), Vector((x+lean[0], y+lean[1], z+h))
    fv_bone(mb, R, [a, a.lerp(b, .5), a.lerp(b, .86), b, b+Vector((0, 0, .09))], (r*1.25, r, r*.95, r*1.55, r*.5))
    fl_lash(mb, a.lerp(b, .80), b-a, r*1.1, 4, .020, '#8A7450')


def fv_box(mb, x0, x1, y0, y1, z0, z1, R, j=.03, k=None, zr=None):
    """Concio di ghiaccio chiuso, spigoli appena mossi. Facce: -x, +x, -y, +y, sotto, sopra."""
    V_ = [Vector((x+R.uniform(-j, j), y+R.uniform(-j, j), z+R.uniform(-j, j)*.3)) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    ice_add(mb, V_, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], k, zr)


# ---- veduta 188: la sorgente calda
def floe_spring_pool(R):
    """Conca della sorgente calda, circa 8 x 8 m: acqua turchese a quota +0,2, massi innevati tutt'attorno e passerella d'assi a filo di neve sul lato -Y."""
    mb = MB(); n = L3(40, 26, 14); sd = R.uniform(0, 90); rw = lambda a: 2.95*(1+.10*n3((math.cos(a)*1.7, math.sin(a)*1.7, sd), 1.))
    def water():
        K = (.02, .25, .48, .68, .84, .95, 1.06); COL = ('#2A93A8', '#2FA3B4', '#3CB8C2', '#56CBCB', '#7ADBD4', '#B8F0E4', '#5E8E94'); vs, cs = [Vector((0, 0, .20))], [hx(COL[0])]
        for k, c in zip(K, COL):
            for i in range(n): a = 6.2832*i/n; r = rw(a)*k; p = Vector((math.cos(a)*r, math.sin(a)*r, .20)); q = 1+.22*n3((p.x*1.7, p.y*1.7, sd), 1.); vs.append(p); cs.append(tuple(min(1.6, z*q) for z in hx(c)))
        F = [(0, 1+i, 1+(i+1) % n) for i in range(n)]+[(1+j*n+i, 1+(j+1)*n+i, 1+(j+1)*n+(i+1) % n, 1+j*n+(i+1) % n) for j in range(len(K)-1) for i in range(n)]
        o = getattr(mb, 't', None); mb.t = None; mb.add(vs, F, [uv(PLASTER, .5, .5)]*len(vs), cs, mat=2, smooth=True)
        for x, y, r in ((.7, .5, .55), (-1.0, -.4, .40), (.1, -1.5, .32), (1.6, -.8, .28), (-.9, 1.3, .45))[:L3(5, 3, 0)]:        # cerchi chiari dove l'acqua ribolle
            for q in (1., .55):
                m = L3(22, 14, 8); P_ = [Vector((x+math.cos(a)*r*q*k, y+math.sin(a)*r*q*k*.8, .204)) for k in (1., .86) for a in (6.2832*i/m for i in range(m))]
                mb.add(P_, [(i, (i+1) % m, m+(i+1) % m, m+i) for i in range(m)], [uv(PLASTER, .5, .5)]*(2*m), [(.55, .92, .88)]*(2*m), mat=2, smooth=False)
        mb.t = o
    water()
    N = 19
    for i in range(N):                                                                               # giro grande di massi, qualcuno alto
        a = 6.2832*(i+R.uniform(-.2, .2))/N; r = rw(a)+.36; big = i in (2, 5, 8, 17); s = R.uniform(.85, 1.15)
        h = R.uniform(.95, 1.35) if big else R.uniform(.42, .66)
        fv_rock(mb, R, math.cos(a)*r, math.sin(a)*r, (1.20 if big else .95)*s, (.95 if big else .74)*s, h, math.degrees(a)+90, i % 3 != 1)
        if C.lod < 2: b = a+3.1416/N; fv_rock(mb, R, math.cos(b)*(rw(b)+.12), math.sin(b)*(rw(b)+.12), .46, .34, .34, math.degrees(b)+90, False)
        if i % 3 == 1: fv_rock(mb, R, math.cos(a)*(r+.62), math.sin(a)*(r+.62), .46, .40, .28, R.uniform(0, 180))
    m = L3(30, 22, 10)
    for i in range(m):                                                                               # passerella: assi a raggiera, alte 5 cm (si calpestano)
        d = math.radians(lerp(212, 328, (i+.5)/m)); c = Vector((math.cos(d), math.sin(d), 0))*(4.32+R.uniform(-.06, .06))
        with tint(mb, R.choice(FV_WOOD)): plank(mb, R, (c.x, c.y, .035+R.uniform(-.006, .008)), (R.uniform(.92, 1.10), 4.32*math.radians(116)/m-.025, .06), Matrix.Rotation(d, 4, 'Z'), long=0)
    for r in (3.80, 4.84):
        P_ = [Vector((math.cos(a)*r, math.sin(a)*r, .085)) for a in (math.radians(lerp(212, 328, i/16)) for i in range(17))]; cord(mb, P_, .026, '#B9A27C')
    for d in (214, 244, 296, 326):
        a = math.radians(d); fv_post(mb, R, math.cos(a)*5.02, math.sin(a)*5.02, 0, .55, (math.cos(a)*.07, math.sin(a)*.07), .07)
    for d in (25, 75, 130, 170, 200, 345):
        a = math.radians(d); snow_heap(mb, R, math.cos(a)*4.1, math.sin(a)*4.1, R.uniform(.5, .8), R.uniform(.35, .55), R.uniform(.10, .18), d+90); dead_grass(mb, R, math.cos(a)*4.4, math.sin(a)*4.4, 7)
    boxes = [((2.80, -.66, -.2), (3.75, .66, .8), 'rot', 22.5*i) for i in range(16)]
    return mb, boxes


def floe_spring_vent(R):
    """Sfiatatoio: cumulo di pietre incrostate di zolfo attorno a una bocca calda, 2 x 1,9 m, alto 0,9. Il vapore esce da (0, 0, 0.7)."""
    mb = MB()
    for i in range(7):
        a = 6.2832*(i+R.uniform(-.2, .2))/7; h = R.uniform(.45, .9) if i % 2 else R.uniform(.35, .55)
        fv_rock(mb, R, math.cos(a)*.55, math.sin(a)*.52, R.uniform(.42, .60), .36, h*.95, math.degrees(a)+90, i % 3 == 0)
    with tint(mb, '#C9B878'): lathe(mb, [(.52, 0, .7), (.40, .26, .95), (.30, .42, 1.15), (.21, .44, 1.0), (.15, .30, .5), (0, .26, .25)], PLASTER, n=L3(16, 11, 7))
    o = getattr(mb, 't', None); mb.t = None; m = L3(14, 10, 6)
    mb.add([Vector((math.cos(6.2832*i/m)*.14, math.sin(6.2832*i/m)*.14, .33)) for i in range(m)], [tuple(range(m))], [uv(PLASTER, .5, .5)]*m, [(1.3, .75, .35)]*m, mat=2, smooth=False); mb.t = o
    for i in range(L3(16, 8, 0)):
        a, r = R.uniform(0, 6.28), R.uniform(.28, .85)
        with tint(mb, R.choice(('#D8C87A', '#E8E0C0', '#B8985A'))): boulder(mb, R, (math.cos(a)*r, math.sin(a)*r, -.02), (.14, .11, .07), rough=.14)
    snow_heap(mb, R, .9, .5, .34, .26, .10, 30)
    return mb, [((-.85, -.8, -.1), (.85, .8, .7), 'rot', 0)]


def floe_spring_screen(R):
    """Paravento della sorgente, largo 4,4 m lungo X e alto 2,4: ritti e traverse d'osso, pelli stese e pedana d'assi a filo di neve davanti (-Y)."""
    mb = MB(); X = (-2.05, -.70, .75, 2.05)
    for i, x in enumerate(X):
        sg = -1 if x < 0 else 1; h = 2.05+.25*(i in (1, 2))
        fv_bone(mb, R, [(x+sg*.10, .05, -.2), (x-sg*.02, 0, h*.45), (x+sg*.03, -.02, h*.80), (x+sg*.12, -.06, h), (x+sg*.20, -.12, h+.24)], (.14, .10, .09, .075, .035))
        fl_lash(mb, (x+sg*.06, -.03, h*.86), (0, 0, 1), .11, 4, .022, '#8A7450')
    for a, b, z in ((-2.35, -.45, 1.74), (-.90, 1.0, 1.98), (.55, 2.40, 1.70)):
        fv_bone(mb, R, [(a, -.09, z+R.uniform(-.06, .06)), ((a+b)/2, -.11, z+.10), (b, -.09, z+R.uniform(-.06, .06))], (.085, .06, .08))
    fv_hide(mb, R, (-1.90, -.16, 1.72), (-.85, -.16, 1.76), 1.15, FV_PELT[1]); fv_hide(mb, R, (-.45, -.17, 2.02), (.55, -.17, 2.04), .80, FV_PELT[3]); fv_hide(mb, R, (.95, -.15, 1.72), (1.90, -.15, 1.66), 1.05, FV_PELT[0])
    for x in (-1.6, .2, 1.35): woody(mb, R, [(x-.55, .30, -.02), (x, .05, .9), (x+.40, -.02, 1.75)], .055, .04, '#8E8270', n=8, tip=False)
    for i in range(9):
        x = -2.0+4.0*(i+.5)/9
        with tint(mb, R.choice(FV_WOOD)): plank(mb, R, (x, -.92+R.uniform(-.05, .05), .035), (4.0/9-.03, 1.25+R.uniform(-.1, .1), .06), long=1)
    for x in (-2.35, 2.35): fv_rock(mb, R, x, .12, .75, .62, .55, R.uniform(0, 180))
    snow_strip(mb, R, lambda t: Vector((lerp(-2.0, 2.0, t), .42, -.04)), 9, (.22, .38), .14); [dead_grass(mb, R, x, .55, 7) for x in (-1.1, 1.5)]
    return mb, [((-2.25, -.22, -.1), (2.25, .22, 2.1), 'rot', 0)]


def floe_spring_bench(R):
    """Panca di tavole su due ceppi, 2 m lungo X, con pelliccia stesa e secchio: seduta a 0,48."""
    mb = MB()
    for x in (-.72, .72):
        with tint(mb, '#6E5A46'): log(mb, R, (x, 0, -.08), (x, 0, .40), .17, .15, wob=.12, ends=(0, 1))
        fl_lash(mb, (x, 0, .30), (0, 0, 1), .175, 3, .022, '#B9A27C')
    for y in (-.16, .0, .16):
        with tint(mb, R.choice(FV_WOOD)): plank(mb, R, (R.uniform(-.03, .03), y, .44), (2.0, .15, .075), long=1)
    for y in (-.20, .20): fv_bone(mb, R, [(-1.05, y, .46), (0, y*1.05, .45), (1.05, y, .46)], (.055, .035, .055), seg=3)
    f = lambda u, v: Vector((lerp(-.85, .10, u), lerp(-.34, .30, v), .505-(.20*max(0, (.22-v)/.22)**1.4)))
    pelt(mb, R, f, FV_PELT[0], k=9, h=.12)
    with tint(mb, '#8A6844'): lathe(mb, [(0, .0, .7), (.14, .01, .9), (.17, .28, 1.1), (.14, .28, .6), (0, .24, .5)], PLASTER, (1.22, -.05, 0), n=L3(14, 10, 6))
    for z in (.06, .22): wrap(mb, 1.22, -.05, z, .17, 2)
    snow_heap(mb, R, -1.0, .38, .36, .22, .09, 10)
    return mb, [((-1.08, -.28, -.1), (1.08, .28, .5), 'rot', 0)]


def floe_spring_rib_lamp(R):
    """Costola di balena piantata fra i massi, alta 3,6 m, curva verso +X, con la lanterna appesa alla punta."""
    mb = MB(); P_ = [(-.25, 0, -.3), (-.55, 0, .9), (-.35, 0, 2.2), (.25, 0, 3.1), (1.05, 0, 3.52), (1.60, 0, 3.42)]
    fv_bone(mb, R, P_, (.24, .20, .17, .13, .09, .055))
    for p, d, r in (((-.52, 0, .75), (-.2, 0, 1), .215), ((-.34, 0, 2.2), (.4, 0, 1), .175), ((1.25, 0, 3.53), (1, 0, 0), .09)): fl_lash(mb, p, d, r, 6, .024, '#8A7450')
    cord(mb, [Vector((1.55, 0, 3.40)), Vector((1.55, 0, 2.93))], .016); lantern(mb, R, 1.55, 0, 2.75)
    fur_charm(mb, R, (.05, -.14, 2.85), 1.0)
    for x, y, s in ((-.65, .22, .75), (.10, -.28, .60), (-.15, .48, .5)): fv_rock(mb, R, x, y, s, s*.85, s*.65, R.uniform(0, 180))
    snow_strip(mb, R, lambda t: Vector((-.25+.95*math.cos(6.28*t), .70*math.sin(6.28*t), -.04)), 8, (.2, .34), .12); dead_grass(mb, R, .55, .3, 7)
    return mb, [((-.85, -.45, -.1), (.40, .60, 1.7), 'rot', 0)]


# ---- veduta 189: la costa a scogliere
FV_L, FV_H, FV_HW = 4.2, 2.4, 1.2          # rampa: lunghezza, salita, mezza larghezza libera


def floe_ice_stair(R):
    """Scala di ghiaccio intagliata: sale 2,4 m in 4,2 verso +Y, passo libero 2,4 m, fianchi pieni, parapetto di corda su paletti d'osso. Origine al piede, le rampe si mettono in fila."""
    mb = MB(); n = 12; run, rise = FV_L/n, FV_H/n
    for i in range(n):
        y0, z = i*run, (i+1)*rise; cut = [-FV_HW-.20, R.uniform(-.45, .45), FV_HW+.20]
        for a, b in zip(cut, cut[1:]):
            a2, b2 = a-(R.uniform(0, .10) if a < -1 else -.006), b+(R.uniform(0, .10) if b > 1 else -.006)
            fv_box(mb, a2, b2, y0+R.uniform(-.015, .015), y0+run+.05, -.35, z-.055, R, .018, (.80, .80, .72, .8, .6, .9), (-.9, z+.15))       # corpo del gradino, alzata in ombra
            fv_box(mb, a2, b2, y0-.045, y0+run+.02, z-.065, z, R, .008, (1., 1., 1.30, 1., .7, 1.02), (z-.5, z))                              # lastra di pedata col naso chiaro
        if C.lod < 2:
            for sg in (-1, 1): snow_heap(mb, R, sg*R.uniform(.92, 1.10), y0+run*.6, .24, .12, .040, 0, z-.008)
    for sg in (-1, 1):
        for i in range(5):                                                                           # blocchi sfaccettati ai fianchi: la scala e' tagliata nel ghiaccio vivo
            y = FV_L*(i+.45)/5; z = FV_H*(i+.3)/5
            ice_spike(mb, R, (sg*(FV_HW+.55+R.uniform(-.05, .2)), y, -.1), max(.45, z*R.uniform(.75, 1.05)), R.uniform(.34, .48), (sg*.10, .04), 6, (-.5, FV_H*1.7))
        Y_ = (.12, 1.50, 2.88, FV_L-.06); zz = lambda y: min(FV_H, (y+run*.5)*FV_H/FV_L) if y > .2 else rise
        for y in Y_: fv_post(mb, R, sg*(FV_HW+.20), y, zz(y), 1.05)
        for h, s_, r in ((.96, .11, .030), (.55, .09, .022)):
            for a, b in zip(Y_, Y_[1:]): cord(mb, sag((sg*(FV_HW+.20), a, zz(a)+h), (sg*(FV_HW+.20), b, zz(b)+h), s_), r)
        snow_strip(mb, R, lambda t: Vector((sg*(FV_HW+1.0+R.uniform(-.1, .1)), FV_L*t, -.05)), 9, (.25, .45), .18)
    boxes = [((-FV_HW-.18, -run*.5, -.4), (FV_HW+.18, FV_L-run*.5, 0), 0., FV_H), ((-FV_HW-.18, FV_L-run*.5, FV_H-.4), (FV_HW+.18, FV_L, FV_H))]
    boxes += [((sg*(FV_HW+.20)-.07, .05, -.35), (sg*(FV_HW+.20)+.07, FV_L, 0), 1.05, FV_H+1.0) for sg in (-1, 1)]
    return mb, boxes


def floe_ice_landing(R):
    """Pianerottolo di ghiaccio 3,4 x 3 m: piano a quota 0 (si mette in cima a una rampa, +2,4), corpo che scende di 2,6 m, parapetto sui due fianchi."""
    mb = MB(); X, Y = 1.55, 1.5
    for i in range(2):
        for j in range(2):
            x0, y0 = -X+i*X, -Y+j*Y
            fv_box(mb, x0, x0+X, y0, y0+Y, -.28, 0 if (i+j) % 2 else -.006, R, .012, (.9, .9, .9, .9, .6, 1.05), (-1.2, 0))
    for side in range(3):                                                                            # pilastri spezzati sotto il piano: fianchi e fronte
        for k in range(4):
            t = lerp(-.75, .75, k/3); x, y = ((-1.38, t*Y*1.6), (1.38, t*Y*1.6), (t*X*1.6, -1.30))[side]
            ice_spike(mb, R, (x, y, -2.55), R.uniform(2.05, 2.45), R.uniform(.38, .52), (R.uniform(-.02, .02), R.uniform(-.02, .02)), 6, (-2.8, 1.6))
    fv_box(mb, -1.2, 1.2, -1.1, Y, -2.6, -.25, R, .08, None, (-2.8, 1.6))
    for sg in (-1, 1):
        x = sg*(FV_HW+.22)
        for y in (-1.38, 0, 1.38): fv_post(mb, R, x, y, 0, 1.05)
        for h, s_, r in ((.96, .11, .030), (.55, .09, .022)):
            for a, b in ((-1.38, 0), (0, 1.38)): cord(mb, sag((x, a, h), (x, b, h), s_), r)
        snow_strip(mb, R, lambda t: Vector((sg*1.50, lerp(-1.3, 1.3, t), -.02)), 6, (.14, .24), .08)
    return mb, [((-X, -Y, -.4), (X, Y, 0)), ((-1.45, -1.4, -2.6), (1.45, Y, -.4))]+[((sg*(FV_HW+.22)-.07, -Y, 0), (sg*(FV_HW+.22)+.07, Y, 1.05)) for sg in (-1, 1)]


def floe_ice_rail(R):
    """Parapetto di corda per i cigli, 3 m lungo Y: tre paletti d'osso, due corde e neve al piede."""
    mb = MB()
    for y in (-1.5, 0, 1.5): fv_post(mb, R, 0, y, 0, 1.05, (R.uniform(-.04, .04), 0))
    for h, s_, r in ((.96, .12, .030), (.55, .10, .022)):
        for a, b in ((-1.5, 0), (0, 1.5)): cord(mb, sag((0, a, h), (0, b, h), s_), r)
    if C.lod < 2: fur_charm(mb, R, (.02, -.06, .82), .6)
    snow_strip(mb, R, lambda t: Vector((R.uniform(-.1, .1), lerp(-1.4, 1.4, t), -.04)), 7, (.14, .26), .10)
    return mb, [((-.09, -1.55, -.1), (.09, 1.55, 1.05), 'rot', 0)]


def floe_stair_ribs(R):
    """Ingresso della scala: due grandi costole ai lati (varco libero 3,2 m), ritti fasciati, pelli appese e lucerne. Si mette al piede della rampa."""
    mb = MB()
    for sg in (-1, 1):
        P_ = [(sg*3.45, -.55, -.3), (sg*3.30, -.45, .85), (sg*2.85, -.15, 1.90), (sg*2.20, .20, 2.55), (sg*1.75, .55, 2.80)]
        fv_bone(mb, R, P_, (.25, .22, .17, .12, .06))
        fv_bone(mb, R, [(sg*2.45, -.35, -.2), (sg*2.40, -.30, 1.1), (sg*2.47, -.28, 2.0), (sg*2.52, -.30, 2.55), (sg*2.55, -.34, 2.85)], (.13, .095, .085, .13, .045))
        fl_lash(mb, (sg*2.45, -.29, 1.85), (0, 0, 1), .11, 5, .024, '#8A7450'); fl_lash(mb, (sg*3.31, -.45, .80), (sg*-.1, 0, 1), .24, 6, .026, '#8A7450')
        cord(mb, sag((sg*3.20, -.42, 1.35), (sg*2.43, -.30, 2.05), .14), .022)
        fv_hide(mb, R, (sg*3.12, -.40, 1.36), (sg*2.52, -.33, 1.80), .80, FV_PELT[1 if sg < 0 else 3])
        with tint(mb, '#6E5A46'): log(mb, R, (sg*1.85, -.55, -.2), (sg*1.85, -.55, 1.0), .13, .11, wob=.12, ends=(0, 1))
        for z in (.35, .82): wrap(mb, sg*1.85, -.55, z, .13, 4, '#B9A27C')
        lantern(mb, R, sg*1.85, -.55, 1.22)
        for x, y, s in ((3.35, -.2, .85), (2.75, -.75, .55), (3.0, .35, .65)): fv_rock(mb, R, sg*x, y, s, s*.8, s*.55, R.uniform(0, 180))
        for i in range(3): woody(mb, R, [(sg*(2.0+R.uniform(-.1, .2)), -.80+i*.16, .06+i*.05), (sg*2.6, -.95+i*.12, .10+i*.05), (sg*3.35, -.75+R.uniform(-.1, .1), .07)], .065, .045, '#8E8270', n=8, tip=False)
        snow_strip(mb, R, lambda t: Vector((sg*lerp(2.2, 3.7, t), .45+R.uniform(-.1, .1), -.04)), 5, (.25, .4), .16)
    return mb, [((sg*2.85-.75, -.75, -.1), (sg*2.85+.75, .15, 1.8), 'rot', 0) for sg in (-1, 1)]+[((sg*1.85-.14, -.69, -.1), (sg*1.85+.14, -.41, 1.4), 'rot', 0) for sg in (-1, 1)]


def fv_column(mb, R, x, y, H, r, lean=(0, 0), z0=-1.5):
    """Colonna di faraglione: prisma irregolare a strati con cenge innevate e testa tagliata di sbieco."""
    n = R.choice((7, 8, 9)) if C.lod < 2 else 5; a0 = R.uniform(0, 6.28); A = [a0+6.2832*(i+R.uniform(-.28, .28))/n for i in range(n)]; K = [R.uniform(.78, 1.18) for _ in A]
    L_ = [(0, 1.16), (.20, 1.02), (.215, .90), (.46, .84), (.475, .70), (.70, .66), (.715, .52), (.90, .40), (1.0, .24)] if C.lod < 2 else [(0, 1.16), (.45, .85), (1.0, .24)]
    sl = (R.uniform(-.22, .22), R.uniform(-.22, .22)); vs = []
    for t, k in L_:
        z = z0+(H-z0)*t; j_ = r*.16*(0 < t < 1); cx, cy = x+lean[0]*t*H+R.uniform(-j_, j_), y+lean[1]*t*H+R.uniform(-j_, j_)
        for a, q in zip(A, K):
            px, py = math.cos(a)*r*k*q*R.uniform(.92, 1.08), math.sin(a)*r*k*q*R.uniform(.92, 1.08); vs.append(Vector((cx+px, cy+py, z+(px*sl[0]+py*sl[1])*t*2.2)))
    m = len(L_); F = [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(m-1) for i in range(n)]+[tuple((m-1)*n+i for i in range(n))]
    ice_add(mb, vs, F, [(.58 if (i//n) % 2 else .92)+.22*((i*5) % 7)/6 if i < len(F)-1 else 1. for i in range(len(F))], (z0*.4, H*1.55))     # strati alternati, blu fondo in basso
    if C.lod < 2:
        snow_heap(mb, R, x+lean[0]*H, y+lean[1]*H, r*.20, r*.20, r*.14, 0, H-.10)
        for j in (2, 4, 6):
            for i in R.sample(range(n), 3): p = (vs[j*n+i]+vs[j*n+(i+1) % n])*.5; q = (vs[(j-1)*n+i]+vs[(j-1)*n+(i+1) % n])*.5; c = p.lerp(q, .5); snow_heap(mb, R, c.x, c.y, r*.17, r*.13, .10, R.uniform(0, 180), c.z-.03)


def fv_stack(kind):
    def go(R):
        """Faraglione di ghiaccio in mare (quota 0 = pelo dell'acqua, piede a -1,5). a = guglia a piu' punte alta 9 m, b = torre tozza alta 4,8 m."""
        mb = MB()
        C_ = ((0, 0, 9.0, 1.9, (.01, 0)), (-1.55, .35, 6.2, 1.25, (-.04, .01)), (1.45, -.25, 5.0, 1.30, (.05, -.01)), (.55, 1.15, 7.0, .95, (.01, .03)), (-.70, -1.20, 2.9, .95, (-.05, -.05)), (2.45, .80, 2.0, .75, (.08, .04))) if kind == 'a' else ((0, 0, 4.8, 1.85, (.02, 0)), (1.60, .45, 3.0, 1.10, (.06, .02)), (-1.45, -.50, 2.1, 1.05, (-.07, -.03)), (-.30, 1.35, 3.6, .80, (0, .05)))
        for x, y, h, r, l in C_: fv_column(mb, R, x, y, h, r, l)
        rad = 3.3 if kind == 'a' else 2.8
        for i in range(L3(8, 5, 3)):
            a = 6.2832*(i+R.uniform(-.3, .3))/L3(8, 5, 3); ice_slab(mb, R, math.cos(a)*rad, math.sin(a)*rad*.8, R.uniform(.45, .85), R.uniform(.35, .65), R.uniform(.06, .22), .4, R.uniform(0, 180), R.uniform(-9, 9))
        blade(mb, R, (0, 0, -.2), .03, .01, 0, 0, 1, 1.); s = 1. if kind == 'a' else .92
        return mb, [((-2.4*s, -1.6*s, -1.5), (2.5*s, 1.7*s, 3.0), 'rot', 0)]
    return go


FLOE_VIEWS = {n_: no_skirt(f_) for n_, f_ in (("floe_spring_pool", floe_spring_pool), ("floe_spring_vent", floe_spring_vent), ("floe_spring_screen", floe_spring_screen), ("floe_spring_bench", floe_spring_bench), ("floe_spring_rib_lamp", floe_spring_rib_lamp),
                                              ("floe_ice_stair", floe_ice_stair), ("floe_ice_landing", floe_ice_landing), ("floe_ice_rail", floe_ice_rail), ("floe_stair_ribs", floe_stair_ribs), ("floe_sea_stack_a", fv_stack('a')), ("floe_sea_stack_b", fv_stack('b')))}
