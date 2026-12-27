# Cedar Deep, la casa del lume della tavola 116: torre a pagoda sopra il ceppo di un cedro abbattuto dai primi boscaioli, un capo del villaggio sulle funi.
# Origine sull'asse, quota 0 = piano della terrazza, cioe' lo stesso delle passerelle; fronte -Y, dove arriva il ponte di corda. Il ceppo e' un pezzo a parte (corteccia vera), con l'origine a terra, TW_G metri sotto.
# Usa gli attrezzi _cl_ di late_cedar_gate.py.
TW_A, TW_H, TW_D = 3.9, 4.35, 7.6                                                                      # apotema della sala, altezza del soffitto, raggio della terrazza
TW_S, TW_G = 6.25, 7.7                                                                                # raggio del ceppo in cima, altezza del piano dal suolo


def forest_beacon_stump(R):
    """Ceppo di un cedro largo dodici metri, tagliato a quasi otto da terra: contrafforti e radici che entrano nel suolo, muschio sul ciglio."""
    BARK_SLIM["forest_beacon_stump"] = 1.                                                            # il piede svasato e' gia' nel disegno
    mb = MB(); G = TW_G
    _limb_path(mb, [Vector((0, 0, z)) for z in (-1.6, -.4, .9, 2.4, 4.2, 5.5, 6.7, G-.30, G-.16, G-.14)], [8.6, 8.1, 7.35, 6.85, 6.50, 6.32, 6.22, TW_S, 6.0, .05])
    for i in range(11):
        W_ = random.Random(300+i); a = 360*i/11+W_.uniform(-11, 11); k = W_.uniform(.85, 1.2); q = lambda r, z, d=0.: polar(r, a+d, z)
        P = [q(5.7, 3.9+k), q(6.9, 2.0*k), q(8.6, .55, W_.uniform(-4, 4)), q(10.4+k, -.35, W_.uniform(-9, 9)), q(12.0+k, -1.3, W_.uniform(-12, 12))]
        root(mb, W_, P, .92*k, .26, w=.35)
    W_ = random.Random(41); moss_run(mb, W_, lambda t: polar(TW_S+.02, 360*t, G-.24), 46, (.16, .42))
    for i in range(L3(70, 34, 10)):                                                                  # cuscini nelle pieghe dei contrafforti, piu' fitti a nord
        a = W_.gauss(100, 75); z = W_.uniform(.3, 4.6); r = lerp(7.55, 6.42, min(1, z/5)); cushion(mb, W_, polar(r, a, z), W_.uniform(.16, .40), W_.choice(('#5F7A34', '#6E8A3C', '#4F6A2E')))
    for i in range(13): a = W_.uniform(0, 360); p = polar(W_.uniform(8.8, 10.6), a, -.05); fern(mb, W_, p.x, p.y, p.z, W_.uniform(.6, 1.0))
    tufts(mb, W_, [tuple(polar(W_.uniform(8.4, 10.2), W_.uniform(0, 360))[:2]) for _ in range(26)], 1.)
    skin = MB(); bark_add(skin, "forest_beacon_stump", 2)                                            # collisione: la corteccia del modello lontano, cosi' i raccordi larghi fra ceppo e radici reggono i piedi
    return mb, [('mesh', [tuple(v) for v in skin.v], skin.f)]


def _tw_deck(mb, R):
    """Terrazza tonda di assi a ventaglio su mensole piantate nel ceppo, parapetto con varco davanti, lanterne sui pali d'angolo."""
    W_ = _cl_sub(R); ring_deck(mb, W_, 3.55, 5.62, wide=.36); ring_deck(mb, W_, 5.60, TW_D, wide=.36)
    with tint(mb, CL_BEAM):
        for i in range(16):
            a = 11.25+22.5*i; log(mb, W_, polar(5.2, a, -.21), polar(TW_D+.16, a, -.19), .13, .11, wob=.12, seg=2); _gh_curve_brace(mb, W_, polar(6.15, a, -2.7), polar(TW_D-.35, a, -.30), .13)
            log(mb, W_, polar(TW_D-.22, a, -.12), polar(TW_D-.22, a+22.5, -.12), .085, wob=.10, seg=1, ends=(0, 0))
    A = [-90+9.0+(342*i/18) for i in range(19)]
    with tint(mb, CL_TRIM): ring_rail(mb, W_, TW_D-.16, A, h=1.0)
    for d in (-9, 9):
        p = polar(TW_D-.16, -90+d)
        with tint(mb, CL_TRIM): log(mb, W_, p-Vector((0, 0, .4)), p+Vector((0, 0, 2.55)), .15, .12, wob=.13)
        wrap(mb, p.x, p.y, 1.05, .16, 4); _cl_lamp(mb, W_, p+Vector((0, 0, 2.35)), (math.copysign(1, d), -.25, 0), .55, .06, 1.25)
    for a in (-22.5, 45, 112.5, 180): p = polar(TW_D-.16, a); log(mb, W_, p, p+Vector((0, 0, 2.2)), .10, .085, wob=.13); _cl_lamp(mb, W_, p+Vector((0, 0, 2.05)), tuple(-polar(1, a)), .46, .05, 1.05)
    for a, s in ((-52, .42), (-128, .46), (20, .38), (150, .44)):                                    # tinozze di felci e fiori, contro la parete
        p = polar(4.95, a); c_ = _cl_sub(W_)
        with put(mb, p.x, p.y, 0):
            with tint(mb, '#8E6A48'): lathe(mb, [(0, .02, .6), (s*.80, 0, .8), (s, .42, 1.), (s*.90, .44, 1.), (s*.86, .36, .5), (0, .36, .4)], W_PAINT[1], n=L3(14, 9, 6))
            for z in (.10, .32): cord(mb, [Vector((s*(.84+.36*z)*math.cos(q), s*(.84+.36*z)*math.sin(q), z)) for q in (2*math.pi*i/L3(14, 9, 6) for i in range(L3(14, 9, 6)+1))], .018, '#5A5048')
            cushion(mb, c_, Vector((0, 0, .34)), s*.85, '#5F7A34'); fern(mb, c_, 0, 0, .40, .62, 9)
    moss_run(mb, W_, lambda t: polar(TW_D+.02, 360*t, -.02), 40, (.10, .26))


def _tw_dormer(mb, R):
    """Abbaino sopra la porta: il finestrone acceso della tavola, sotto un timpano a due falde."""
    y0, y1, X, zb, ze, zr = -5.0, -2.9, 1.42, 3.95, 5.15, 6.85; T = lambda s: min(ze+.10+(zr-ze-.28)*(1-abs(s-X)/X)**.80, zr)
    _cl_wall(mb, 301, (-X, y0), (X, y0), zb, zr, top=T, w=.26); _cl_wall(mb, 302, (X, y0), (X, y1), zb, ze); _cl_wall(mb, 303, (-X, y1), (-X, y0), zb, ze)
    with put(mb, 0, y0-.07, zb+.42): _cl_window(mb, R, 1.55, 1.95, CL_GOLD)
    with tint(mb, CL_BEAM):
        for sg in (-1, 1): log(mb, R, (sg*X, y0-.04, zb-.1), (sg*X, y0-.04, ze), .11, wob=.10, seg=2)
        log(mb, R, (-X-.35, y0-.06, ze), (X+.35, y0-.06, ze), .11, wob=.10)
    for sg in (-1, 1):
        a, b = ((X+.55, y0-.62), (X+.55, y1)) if sg > 0 else ((-X-.55, y1), (-X-.55, y0-.62)); a1, b1 = ((0, a[1]-(.18 if sg > 0 else 0)), (0, b[1]-(.18 if sg < 0 else 0)))
        f = _cl_face(a, b, a1, b1, ze-.12, zr, .22, 1.5, .004*sg)
        with _cl_red(): curved_roof(mb, _cl_sub(R), f, 4, .32, .07, .62, .8, 3)
        u = 0. if sg > 0 else 1.; E = [f(u, v/8)+Vector((0, -.03, .02)) for v in range(9)]; _gh_sweep(mb, R, E, [.13]*9, [.06]*9, (0, 1, 0), CL_GOLD)
    _plain_root(mb, _cl_sub(R), [Vector(q) for q in ((0, y1, zr+.06), (0, -4.2, zr+.05), (0, y0-.7, zr+.10), (0, y0-1.15, zr+.38), (0, y0-1.05, zr+.72))], .13, .07, CL_BEAM, .10)


def forest_beacon_tower(R):
    """La casa del lume (tavola 116): sala a otto lati, tre tetti rossi con le punte girate, lanterna di pietra in cima. Dentro, la parete delle lanterne: una per ogni boscaiolo che e' nel bosco."""
    mb = MB(); mb.room = True; A, H = TW_A, TW_H; W_ = _cl_sub(R); O = _cl_ring(8, A); L = math.dist(*O[:2]); _tw_deck(mb, R)
    dw, ds, dh = .86, 1.65, 3.15; arch = _cl_arch(dw, ds, dh)
    for i, (a, b) in enumerate(zip(O, O[1:])):                                                       # sala: porta sul fronte, una finestra su ogni lato libero
        ang = 45*i; g = [(L/2-dw, L/2+dw, 0., lambda s: arch(s-L/2))] if i == 0 else []; _cl_wall(mb, 310+i, a, b, 0., H+.5, g)
        with put(mb, *a, 0, ang):
            if i == 0:
                with put(mb, L/2, -.07, 0): _cl_portal(mb, R, dw, ds, dh, .22)
            elif i != 4:
                for y, rz in ((-.075, 0), (.075, 180)):
                    with put(mb, L/2, y, 1.15, rz): _cl_window(mb, R, 1.05, 1.45)
            with tint(mb, CL_BEAM):
                log(mb, R, (0, 0, -.05), (0, 0, H+.6), .19, .17, wob=.12); log(mb, R, (0, 0, H-.12), (L, 0, H-.12), .13, wob=.10, seg=2)
                if i: log(mb, R, (0, -.03, .82), (L, -.03, .82), .085, wob=.10, seg=2)
                for s, e in ((.15, .95), (L-.15, L-.95)): log(mb, R, (s, -.10, 2.95), (e, -.10, 3.95), .06, wob=.12, seg=1)
    _cl_tier(mb, _cl_sub(R), _cl_ring(8, 6.45), _cl_ring(8, 3.30), 3.35, 5.45, 4, .37, .60, rafters=3)
    _tw_dormer(mb, R)
    _cl_drum(mb, R, _cl_ring(8, 3.12), 5.05, 7.75, (0, 2, 2, 2, 2, 2, 2, 2), 330, .62, 1.10, 6.05)
    _cl_tier(mb, _cl_sub(R), _cl_ring(8, 5.0), _cl_ring(8, 2.42), 7.40, 9.35, 4, .35, .56, rafters=3)
    _cl_drum(mb, R, _cl_ring(8, 2.26), 9.05, 11.0, (1,), 340, .74, .98, 9.72)
    _cl_tier(mb, _cl_sub(R), _cl_ring(8, 3.85), _cl_ring(8, 1.42), 10.70, 12.65, 4, .33, .52, rafters=2)
    # lanterna di pietra
    drum_stones(mb, W_, 1.22, 12.20, 14.05, .13, row=(.30, .42), wd=(.45, .8), r1=1.08); lathe(mb, [(0, 12.2, .4), (1.16, 12.2, .45), (1.02, 14.05, .5), (0, 14.05, .5)], PLASTER, n=L3(20, 12, 8), tint=.5)
    with tint(mb, '#A09488'): lathe(mb, [(1.05, 14.00, .7), (1.46, 14.06, .9), (1.50, 14.22, 1.), (1.40, 14.28, 1.05), (0, 14.28, 1.)], S_PAINT[0], n=L3(24, 14, 8))
    o, mb.t = getattr(mb, 't', None), hx('#FFC45E'); lathe(mb, [(.70, 14.28, 1.), (.82, 14.75, 1.2), (.82, 15.35, 1.2), (.70, 15.85, 1.)], FIRE, n=L3(16, 10, 8)); mb.t = o
    with tint(mb, '#5E4638'):
        for i in range(8): log(mb, W_, polar(.90, 45*i, 14.25), polar(.90, 45*i, 15.92), .055, wob=.06, seg=1, ends=(0, 0))
        for z in (14.72, 15.40): [log(mb, W_, polar(.90, 45*i, z), polar(.90, 45*i+45, z), .032, wob=.05, seg=1, ends=(0, 0)) for i in range(8)]
    _cl_tier(mb, _cl_sub(R), _cl_ring(8, 1.85), _cl_ring(8, .12), 15.75, 17.10, 2, .30, .34, moss=.5, rafters=0, beam=.07, drop=.12)
    with tint(mb, CL_GOLD): lathe(mb, [(.18, 17.0, .8), (.14, 17.2, 1.), (.24, 17.36, 1.1), (.08, 17.55, 1.), (.03, 18.35, 1.), (0, 18.4, 1.)], W_PAINT[0], n=L3(9, 6, 4))
    _tw_room(mb, R)
    lamplight(mb, 0, [(0, -A-.6, 1.9), (0, -5.5, 5.3), (0, 0, 3.0)]+[tuple(polar(A+.5, a, 1.9)) for a in (-45, 0, 45, 135, 180, 225)]+[tuple(polar(3.6, a, 6.6)) for a in range(-45, 226, 45)]+[tuple(polar(2.7, a, 10.2)) for a in range(0, 360, 45)]+[(0, 0, 15.)], 1.9, .40)
    n = 24; P = [polar(TW_D, 360*i/n) for i in range(n)]; V = [(p.x, p.y, z) for z in (0., -.36) for p in P]; F = [tuple(range(n)), tuple(range(2*n-1, n-1, -1))]+[(n+i, n+(i+1) % n, (i+1) % n, i) for i in range(n)]; bx = [('mesh', V, F)]
    h = L/2; bx += [((A-.12, -h-.08, 0), (A+.12, h+.08, H), 'rot', a) for a in range(-45, 226, 45)]+[((A-.12, -h-.08, 0), (A+.12, -dw-.03, H), 'rot', -90), ((A-.12, dw+.03, 0), (A+.12, h+.08, H), 'rot', -90), ((A-.12, -dw-.05, 2.72), (A+.12, dw+.05, H), 'rot', -90)]
    Q = [polar(6.9, 45*i+22.5) for i in range(8)]; bx.append(('mesh', [(p.x, p.y, z) for z in (3.45, 3.7) for p in Q], [tuple(range(7, -1, -1)), tuple(range(8, 16))]+[(i, (i+1) % 8, 8+(i+1) % 8, 8+i) for i in range(8)]))   # soffitto e gronda
    r = TW_D-.16; bx += [((r-.07, -r*math.sin(math.radians(9.5)), 0), (r+.07, r*math.sin(math.radians(9.5)), 1.05), 'rot', -90+18.5+19*i) for i in range(18)]
    bx += [((-.24, -.24, 0), (.24, .24, H)), ((-.95, -.95, 0), (.95, .95, .46)), ((-1.5, 3.12, 0), (1.5, 3.85, 1.0)), ((-3.62, -.95, 0), (-2.95, .95, .92)), ((2.85, .15, 0), (3.6, 1.2, .8))]
    return mb, bx


def _tw_room(mb, R):
    """Sala: pilastro centrale con la scala a pioli del lampionaio, panca tonda, parete delle lanterne, banco da lavoro, olio e scorte."""
    A, H = TW_A, TW_H; W_ = _cl_sub(R); n = L3(26, 18, 10)
    for i in range(n):                                                                               # pavimento tagliato sull'ottagono
        x = -A+2*A*(i+.5)/n; e = lambda x: min(A, A*math.sqrt(2)-abs(x)); a, b = x-A/n+.0015, x+A/n-.0015
        with tint(mb, W_.choice(CL_FLOOR)): mb.add([(a, -e(a), .012), (b, -e(b), .012), (b, e(b), .012), (a, e(a), .012)], [(0, 1, 2, 3)], [uv(W_PAINT[i % len(W_PAINT)], q, v) for q, v in ((0, .1), (0, .9), (1, .9), (1, .1))], [W_.uniform(.86, 1.06)]*4, smooth=False)
    mb.add([(x, y, -.03) for x, y in _cl_ring(8, A)[:8]], [tuple(range(8))], [uv(PLASTER, .4, .4)]*8, [.18]*8, smooth=False)   # fondo scuro sotto le fessure
    for i in range(n//2):                                                                            # soffitto di assi, visto da sotto
        x = -A+2*A*(i+.5)/(n//2); e = lambda x: min(A, A*math.sqrt(2)-abs(x)); a, b = x-2*A/n, x+2*A/n; z = H+.006*(i % 2)
        with tint(mb, W_.choice(CL_WALL)): mb.add([(a, e(a), z), (b, e(b), z), (b, -e(b), z), (a, -e(a), z)], [(0, 1, 2, 3)], [uv(W_PAINT[i % len(W_PAINT)], q, v) for q, v in ((0, .1), (0, .9), (1, .9), (1, .1))], [W_.uniform(.62, .80)]*4, smooth=False)
    with tint(mb, CL_BEAM):
        for i in range(8): log(mb, W_, polar(.1, 45*i+22.5, H-.10), polar(A*1.07, 45*i+22.5, H-.10), .115, .13, wob=.10, seg=2, ends=(0, 0))
        log(mb, W_, (0, 0, 0), (0, 0, H), .235, .205, wob=.10)
        for i in range(4): _gh_curve_brace(mb, W_, polar(.18, 90*i+22.5, H-1.05), polar(.95, 90*i+22.5, H-.20), .075)
    with tint(mb, '#C08A54'):                                                                       # panca tonda attorno al pilastro
        m = L3(16, 10, 8)
        for i in range(m): a, b = 360*i/m+.8, 360*(i+1)/m-.8; mb.add([polar(.42, a, .46), polar(.95, a, .46), polar(.95, b, .46), polar(.42, b, .46), polar(.95, a, .39), polar(.95, b, .39)], [(0, 1, 2, 3), (1, 4, 5, 2)], [uv(W_PAINT[i % len(W_PAINT)], q, v) for q, v in ((0, .2), (.3, .2), (.3, .8), (0, .8), (.34, .2), (.34, .8))], [W_.uniform(.88, 1.05)]*6, smooth=False)
    with tint(mb, '#7E4A30'): [log(mb, W_, polar(.80, 45*i, 0), polar(.80, 45*i, .40), .06, wob=.10, seg=1) for i in range(8)]
    with tint(mb, '#7E4A30'):                                                                       # parete di fondo: tre mensole di lanterne
        for z in (.95, 1.72, 2.49): plank(mb, W_, (0, A-.30, z), (2.9, .42, .06)); [plank(mb, W_, (x, A-.20, z-.12), (.07, .26, .18)) for x in (-1.3, 0, 1.3)]
        _cl_box(mb, W_, -1.45, 1.45, A-.55, A-.12, 0, .90)
    for k, z in enumerate((.98, 1.75, 2.52)):
        for i in range(6):
            x = -1.22+.488*i
            if (k, i) in ((0, 4), (1, 1), (1, 2), (2, 5)): continue                                  # i posti vuoti: chi e' ancora nel bosco
            lit = (k*5+i*3) % 4 == 0; s = .82+.12*((i+k) % 3)
            with put(mb, x, A-.34, z): _tw_lantern(mb, W_, s, lit)
    with tint(mb, '#D0A060'): [plank(mb, W_, (-1.22+.488*i, A-.525, z-.06), (.20, .02, .10), bev=.004) for z in (.95, 1.72, 2.49) for i in range(6)]   # il nome sotto ogni posto
    with put(mb, -3.28, 0, 0, 90):                                                                   # banco del lampionaio
        with tint(mb, '#8E5434'): _cl_box(mb, W_, -.90, .90, -.30, .30, 0, .84)
        with tint(mb, '#C08A54'): plank(mb, W_, (0, 0, .88), (1.95, .72, .08))
        with put(mb, -.45, -.05, .92): _tw_lantern(mb, W_, 1., False)
        with put(mb, .10, .05, .92): lathe(mb, [(0, 0, .6), (.09, 0, .8), (.10, .12, 1.), (.035, .20, 1.), (.045, .28, 1.), (0, .28, .5)], IRON, n=L3(10, 7, 5))
        with tint(mb, '#D8C08A'): [log(mb, W_, (.42+.07*i, -.12, .95), (.42+.07*i, .16, .95), .022, wob=.03, seg=1) for i in range(4)]   # candele di cera
    for x, y, r, h in ((3.20, .42, .30, .74), (3.05, 1.02, .26, .62)):                                # botticelle d'olio
        with put(mb, x, y, .02): barrel(mb, W_, r, h)
    with put(mb, -2.05, -2.35, .02, 40): crate(mb, W_, .62, .46)
    with put(mb, .95, -1.75, .014): _cl_rug(mb, W_, 1.8, 1.2)
    a = 200                                                                                          # scala a pioli fino alla botola del lume
    with tint(mb, CL_TRIM):
        p, q = polar(1.55, a), polar(.42, a, H+.02); s = Vector((-math.sin(math.radians(a)), math.cos(math.radians(a)), 0))*.24
        for sg in (-1, 1): log(mb, W_, p+s*sg, q+s*sg, .045, wob=.08)
        for i in range(1, 13): c = p.lerp(q, i/13); log(mb, W_, c-s, c+s, .026, wob=.05, seg=1, ends=(0, 0))
    for i in range(4): p = polar(1.9, 90*i+45, H-.18); porch_lantern(mb, W_, p.x, p.y, p.z, .55+.12*(i % 2), 1.25)


def _tw_lantern(mb, R, s, lit):
    """Lanterna da mano posata: fondo e cappello di ferro, vetro acceso o spento, manico."""
    b, h, n = .10*s, .24*s, L3(8, 6, 4); o = getattr(mb, 't', None); mb.t = hx('#F6B04E' if lit else '#8E9CA0'); lathe(mb, [(b*.72, .03, 1.), (b*.82, h*.5, 1.05), (b*.62, h, .95)], FIRE if lit else PLASTER, n=n); mb.t = o
    lathe(mb, [(0, 0, .7), (b*1.12, .005, .8), (b*1.05, .045, 1.)], IRON, n=n); lathe(mb, [(b*1.2, h-.005, .8), (b*1.05, h+.03*s, 1.), (b*.32, h+.10*s, 1.1), (0, h+.12*s, 1.)], IRON, n=n)
    if C.lod == 0: cord(mb, [Vector((b*1.0*math.cos(q), 0, h+.05*s+b*1.5*math.sin(q))) for q in (math.pi*i/6 for i in range(7))], .007, '#3E342C')


LATE.update(forest_beacon_stump=forest_beacon_stump, forest_beacon_tower=forest_beacon_tower)
BARE.update(("forest_beacon_stump", "forest_beacon_tower"))
