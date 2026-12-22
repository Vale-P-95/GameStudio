# Cose piccole da campo e da mano: base del falo', esca posata, laccio, proiettili della fionda. Zero crediti.


def camp_fire_base(R):
    """Base del falo' da campo, diametro 1 m: giro di sassi anneriti dentro, cenere, braci, legna bruciata a capanna. Le fiamme le mette src/vfx/fire.tscn."""
    mb = MB(); n = 11
    mound(mb, R, 0, 0, .47, .47, .035, '#8A847C'); mound(mb, R, .02, -.01, .28, .28, .055, '#4A4542')
    for i in range(n):
        a = 360*i/n+R.uniform(-5, 5); p = polar(R.uniform(.375, .40), a, 0); s_ = R.uniform(.18, .23)
        with tint(mb, R.choice(('#8C8A86', '#7C7A7A', '#9A958C', '#6E6C70', '#857C72'))), put(mb, p.x, p.y, 0, a+90): boulder(mb, R, (0, 0, .03), (s_*1.12, s_*.82, s_*R.uniform(.66, .92)), rough=.11)
        if C.lod < 2:                                                                               # fuliggine sul lato del fuoco
            q = polar(.285, a, .045)
            with tint(mb, '#2A2624'), put(mb, q.x, q.y, 0, a+90): boulder(mb, R, (0, 0, .02), (s_*.62, s_*.30, s_*.42), rough=.14)
    for i in range(6):                                                                              # legna a capanna, carbone dentro e corteccia fuori
        a = 60*i+R.uniform(-9, 9); o, k = polar(R.uniform(.25, .29), a, .055), polar(.045, a+25, R.uniform(.25, .33)); m = o.lerp(k, .50)
        limb(mb, R, [o, o.lerp(m, .5), m], lambda t: lerp(.040, .036, t), '#7A5E46', 9, .10, .16, .3, i); limb(mb, R, [o.lerp(m, .92), m.lerp(k, .5), k], lambda t: lerp(.036, .017, t), '#26211F', 8, .06, .22, .5, i+9)
    for a, z in ((15, .06), (95, .075), (205, .06)):                                                # tizzoni a terra, uno esce dal giro
        limb(mb, R, [polar(.30, a, z), polar(.06, a+20, z+.01), polar(.22, a+165, z-.01)], lambda t: .034-.010*t, '#332B27', 8, .08, .2, .4, a)
    embers(mb, R, 0, 0, .045, .40, .40, 34, 0)
    for _ in range(L3(26, 8, 0)): p = polar(R.uniform(.30, .48), R.uniform(0, 360), .012); lam(mb, p, Vector((R.gauss(0, 1), R.gauss(0, 1), .08)), R.uniform(.03, .08), .010, hx(R.choice(('#3A322C', '#5E5248', '#8A7A66'))), 1.)
    blade(mb, R, (.1, 0, 0), .02, .01, .3, 0, 0, .6)
    return mb, []


def bait_laid(R):
    """Esca posata a terra, larga 45 cm: foglia larga, coscia di carne con l'osso, due pesci, bacche e spago tagliato."""
    mb = MB()
    for a, L, c in ((10, .27, '#5E7A34'), (130, .25, '#6E8A3C'), (250, .26, '#506C2E'), (70, .20, '#7C9444'), (190, .21, '#5E7A34'), (310, .20, '#6E8A3C')):
        u = polar(1, a, 0); s_ = polar(1, a+90, 0); m = L3(6, 4, 2); col = hx(c); vs, cs, fs = [], [], []
        for j in range(m+1):
            t = j/m; w = .085*math.sin(math.pi*(.10+.90*t)**.8)*(1 if t < 1 else 0); z = .008+.03*t*t+.012*math.sin(a+t*5)
            for q in (-1, 0, 1): vs.append(u*L*t+s_*w*q+Vector((0, 0, z+.014*abs(q)))); k = (.95 if q else 1.25)*(1-.18*t); cs.append(tuple(z_*k for z_ in col))
        for j in range(m): fs += [(3*j, 3*j+3, 3*j+4, 3*j+1), (3*j+1, 3*j+4, 3*j+5, 3*j+2)]
        o = getattr(mb, 't', None); mb.t = None; mb.add(vs, fs, [uv(PLASTER, .5, .5)]*len(vs), cs, mat=2); mb.t = o
    limb(mb, R, [(-.13, .015, .055), (-.06, .03, .066), (.02, .025, .060), (.075, .012, .050)], lambda t: .016+.046*math.sin(math.pi*min(1, .16+t*.80))**.8, '#9A4636', L3(15, 9, 6), .03, .05, .2, 3)
    limb(mb, R, [(.055, .015, .052), (.115, .0, .050), (.165, -.012, .046)], lambda t: .0115+.009*t**5, '#E8DCC2', L3(10, 7, 4), .03, .05, .2, 5)
    for q in (-1, 1):
        with put(mb, .172, -.013+.011*q, .036), tint(mb, '#EDE2CA'): lathe(mb, [(0, 0, .8), (.013, .006, .95), (.013, .018, 1.05), (0, .025, 1.1)], PLASTER, n=L3(9, 6, 4))
    with tint(mb, '#E6C8A8'):
        if C.lod < 2: cord(mb, [Vector((-.12, -.02+.012*math.sin(i*1.3), .095-.004*abs(i-4))) + Vector((.024*i, .03, .006*math.sin(i*.8))) for i in range(9)], .0045)
    for y, a, L in ((-.085, 8, .20), (-.125, -12, .165)):                                          # due pesci argentati
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a)); P_ = [Vector((ca*L*(t-.5), y+sa*L*(t-.5), .032+.005*math.sin(t*3))) for t in (0, .3, .65, 1)]
        limb(mb, R, P_, lambda t: .005+.021*math.sin(math.pi*min(1, .08+t*.88))**.75, '#A8B4B8' if a > 0 else '#94A29A', L3(12, 8, 5), .02, .03, 0., a)
        d = Vector((ca, sa, 0)); [lam(mb, P_[-1]-d*.012, d+Vector((-sa*q, ca*q, .25))*.75, .050, .012, hx('#7E8C90'), 1.) for q in (-1, 1)]; lam(mb, P_[1]+Vector((0, 0, .018)), d*.7+Vector((0, 0, .5)), .035, .010, hx('#74848A'), 1.)
        if C.lod < 1:
            for q in (-1, 1): e = P_[0]+d*.022+Vector((-sa*q, ca*q, 0))*.0125+Vector((0, 0, .008)); limb(mb, R, [e-Vector((0, 0, .003)), e+Vector((0, 0, .003))], lambda t: .0045, '#1E1C1C', 7, .02, 0, 0, 1)
    for i in range(L3(9, 6, 3)):
        a, r = R.uniform(120, 215), R.uniform(.12, .18); p = polar(r, a, .020)
        with put(mb, p.x, p.y, .012), tint(mb, R.choice(('#8E2A2C', '#6E2440', '#A83A2C'))): lathe(mb, [(0, 0, .7), (.010, .003, .85), (.0135, .012, 1.05), (.009, .022, 1.15), (0, .025, .9)], PLASTER, n=L3(9, 6, 4))
    cord(mb, [Vector((-.20+.05*i, .15+.022*math.sin(i*1.9), .012+.006*(i % 2))) for i in range(L3(8, 6, 4))], .006)
    [blade(mb, R, (lambda p: (p.x, p.y, -.01))(polar(R.uniform(.20, .30), R.uniform(0, 360))), R.uniform(.04, .10), L3(.010, .02, .04), R.uniform(.3, .9), R.uniform(0, 6.28), R.choice((0, 1)), .7) for _ in range(L3(18, 7, 2))]
    return mb, []


def snare_loop(R):
    """Laccio teso a terra, raggio 0,8 m: corda ritorta che ondeggia sull'erba, nodo scorsoio, capo legato al picchetto, forcelle che reggono il cappio, foglie per nasconderlo."""
    mb = MB(); r = .78; m = L3(56, 28, 14); f = lambda a: Vector((math.cos(a)*r*(1+.025*math.sin(3*a+1)+.012*math.sin(7*a)), math.sin(a)*r*(1+.02*math.sin(4*a)), .035+.022*math.sin(5*a+.6)))
    cord(mb, [f(-math.pi/2+6.2832*i/m) for i in range(m+1)], .019); k = f(-math.pi/2)
    for i in range(L3(5, 3, 0)):                                                                    # giri del nodo scorsoio
        x = -.05+.025*i; cord(mb, [k+Vector((x+.004*math.sin(q), math.cos(q)*.036, .004+math.sin(q)*.032)) for q in (6.2832*j/L3(10, 6, 4) for j in range(L3(10, 6, 4)+1))], .012)
    cord(mb, [k+Vector((.03, -.02, .01)), k+Vector((.05, -.16, -.012)), k+Vector((-.02, -.30, -.012)), k+Vector((.03, -.44, .03)), k+Vector((.03, -.52, .13))], .018)
    with put(mb, k.x+.03, k.y-.55, 0, 0, 14): limb(mb, R, [(0, 0, -.16), (0, 0, .10), (.004, 0, .24)], lambda t: lerp(.026, .031, t), '#8A6A4C', 10, .06, .12, .2, 4)
    if C.lod < 2:
        for i in range(3): z = .115+.022*i; cord(mb, [Vector((k.x+.03+math.cos(q)*.037, k.y-.545+.05*(z-.1)+math.sin(q)*.037, z)) for q in (6.2832*j/8 for j in range(9))], .010)
        with put(mb, k.x+.034, k.y-.60, .225, 0, 14), tint(mb, '#D9B98C'): lathe(mb, [(.031, 0, .9), (.024, .012, 1.1), (0, .014, 1.15)], PLASTER, n=8)
    for a in (35, 150, 268+90):                                                                     # forcelle di ramo
        p = f(math.radians(a)); o = polar(1, a, 0); base = p+Vector((0, 0, -p.z-.08))
        limb(mb, R, [base, p-Vector((0, 0, .012))], lambda t: .011, '#6E543E', 7, .05, .12, .2, a)
        [limb(mb, R, [p-Vector((0, 0, .016)), p+o*.024*q+Vector((0, 0, .012)), p+o*.034*q+Vector((0, 0, .055))], lambda t: lerp(.010, .005, t), '#6E543E', 6, .04, .1, .2, a+q) for q in (-1, 1)]
    for _ in range(L3(80, 26, 6)):
        a, q = R.uniform(0, 6.2832), r+R.gauss(0, .075); p = Vector((math.cos(a)*q, math.sin(a)*q, .012+.03*R.random())); lam(mb, p, Vector((R.gauss(0, 1), R.gauss(0, 1), R.uniform(-.1, .25))), R.uniform(.05, .12), R.uniform(.014, .030), hx(R.choice(('#8A5A2C', '#A8743A', '#6E6A34', '#7A4E2C', '#5E6E34'))), R.uniform(.7, 1.))
    [blade(mb, R, (lambda p: (p.x, p.y, -.015))(polar(r+R.gauss(0, .09), R.uniform(0, 360))), R.uniform(.05, .15), L3(.012, .026, .05), R.uniform(.2, .8), R.uniform(0, 6.28), R.choice((0, 1, 2)), .7) for _ in range(L3(70, 22, 5))]
    return mb, []


def sling_ball(kind):
    def go(R):
        """Proiettile della fionda, raggio 8 cm in volo: ciottolo di fiume, palla d'argilla con le ditate o palla di colore legata. Centro nell'origine."""
        mb = MB(); n, m = L3(20, 12, 7), L3(12, 7, 4); r = .08; base = {'stone': '#8C8A84', 'clay': '#9A5636', 'colour': '#2E5CAE'}[kind]; sx = (1.12, .92, .80) if kind == 'stone' else (1., 1., .96); dents = [Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))).normalized() for _ in range(9)]
        vs, cs, us, fs = [], [], [], []; c0 = hx(base)
        for j in range(m+1):
            for i in range(n+1):
                a, b = 6.2832*(i % n)/n, math.pi*j/m; d = Vector((math.sin(b)*math.cos(a), math.sin(b)*math.sin(a), math.cos(b))); g = n3((d.x*2.1, d.y*2.1, d.z*2.1+{'stone': 1, 'clay': 5, 'colour': 9}[kind]), 1.); h = 1+(.13 if kind == 'stone' else .05)*g; k = .96+.35*g
                if kind == 'clay':
                    for q in dents: w = max(0, (d.dot(q)-.90)/.10); h -= .085*w*w; k -= .22*w
                if kind == 'stone' and abs(d.z*.8+d.x*.5-.12+.05*g) < .055: k *= 1.45
                if kind == 'colour': k *= 1.0+.30*math.sin(a*6+d.z*2)*abs(d.z)
                vs.append(Vector((d.x*sx[0], d.y*sx[1], d.z*sx[2]))*r*h); cs.append(tuple(z*k for z in c0)); us.append(uv(S_PAINT[2] if kind != 'colour' else PLASTER, .15+.7*i/n, .15+.7*j/m))
        for j in range(m):
            for i in range(n): p = j*(n+1)+i; fs.append((p, p+n+1, p+n+2, p+1) if 0 < j < m-1 else ((p, p+n+1, p+n+2) if j == 0 else (p, p+n+1, p+1)))
        mb.t = None; mb.add(vs, fs, us, cs)
        if kind == 'colour':                                                                       # sacchetto di carta legato con lo spago
            for q in (0, 1): cord(mb, [Vector((math.cos(t)*(1-q)*.081, math.cos(t)*q*.081, math.sin(t)*.079)) for t in (6.2832*i/L3(18, 10, 6) for i in range(L3(18, 10, 6)+1))], .0045)
            for i in range(7): lam(mb, Vector((0, 0, .074)), Vector((math.cos(i*.9)*.6, math.sin(i*.9)*.6, 1)), .042, .013, hx('#6E94D8'), 1.)
        blade(mb, R, (0, 0, 0), .01, .002, .1, 0, 0, .6); return mb, []
    return go


HAND = {"camp_fire_base": camp_fire_base, "bait_laid": bait_laid, "snare_loop": snare_loop, "sling_river_stone": sling_ball('stone'), "sling_clay_shot": sling_ball('clay'), "sling_colour_ball": sling_ball('colour')}
