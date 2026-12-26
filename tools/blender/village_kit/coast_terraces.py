# ---------- terrazze sopra il porto dei Narrows (tavole dell'estensione): montacarichi, veleria, affumicatoio, osservatorio delle maree
# Quota 0 = piano su cui poggia il pezzo, fronte verso -Y (nel gioco +Z, a yaw 0). Stessi colori del porto: rosa, verde acqua, ardesia.
T_STONE, T_PALE, T_DARK, T_BRASS, T_DOME, T_MOSS = '#C4B8A4', '#D9CCB2', '#6A523E', '#C99A45', '#4F8F8C', '#77804A'
LIFT_HIGH = 6.5                                                        # salto del montacarichi: due scale del kit


def t_ring(mb, c, r, t, col, n=28, axis='z'):
    """Anello a tubo di raggio `r`, spesso `t`, nel piano perpendicolare ad `axis`."""
    n, m = L3(n, n//2+2, 10), L3(8, 6, 4); c = Vector(c); vs = []
    for i in range(n):
        a = 2*math.pi*i/n
        e = Vector((math.cos(a), math.sin(a), 0)) if axis == 'z' else Vector((math.cos(a), 0, math.sin(a))) if axis == 'y' else Vector((0, math.cos(a), math.sin(a)))
        up = Vector((0, 0, 1)) if axis == 'z' else Vector((0, 1, 0)) if axis == 'y' else Vector((1, 0, 0))
        for k in range(m):
            b = 2*math.pi*k/m; vs.append(c+e*(r+t*math.cos(b))+up*t*math.sin(b))
    F = [(i*m+k, ((i+1) % n)*m+k, ((i+1) % n)*m+(k+1) % m, i*m+(k+1) % m) for i in range(n) for k in range(m)]
    with tint(mb, col): mb.add(vs, F, [uv(PLASTER, .2+.6*(i % 2), .3+.4*(k/m)) for i in range(n) for k in range(m)], [1.05 if k < m/2 else .78 for i in range(n) for k in range(m)])


def t_course(mb, R, a, b, z0, z1, th=.34, col=T_STONE):
    """Corso di conci squadrati tra a e b (x, y)."""
    a, b = Vector((*a, 0)), Vector((*b, 0)); d = b-a; L = d.length; rz = math.atan2(d.y, d.x)
    n = max(1, round(L/L3(.55, .7, 1.6)))
    for i in range(n):
        p = a.lerp(b, (i+.5)/n)
        with tint(mb, R.choice((col, T_PALE, '#B3A794'))):
            plank(mb, R, (p.x, p.y, (z0+z1)/2), (L/n-.02, th+R.uniform(-.03, .03), z1-z0-.02), Matrix.Rotation(rz, 4, 'Z'), bev=.04)


def t_pulley(mb, R, x, y, z, r=.2):
    with tint(mb, T_DARK):
        for s in (-.07, .07): plank(mb, R, (x, y+s, z+r*.5), (.09, .04, r*1.8), long=2)
    t_ring(mb, (x, y, z), r*.78, r*.26, '#5C4A3A', 14, 'y')
    log(mb, R, (x, y-.11, z), (x, y+.11, z), .035, wob=.02, seg=1)


def t_winch(mb, R, x, y, z=0):
    """Argano: due cavalletti, tamburo con la corda avvolta, ruota a razze e manovella."""
    with tint(mb, T_DARK):
        for s in (-.5, .5):
            for k in (-.3, .3): log(mb, R, (x+k, y+s, z), (x, y+s, z+.95), .065, wob=.08, seg=2)
        log(mb, R, (x, y-.72, z+.82), (x, y+.62, z+.82), .075, wob=.02, seg=2)
    with tint(mb, '#8A6542'): log(mb, R, (x, y-.34, z+.82), (x, y+.34, z+.82), .2, .2, wob=.02, seg=2)
    for i in range(L3(9, 5, 3)): t_ring(mb, (x, y-.3+.6*i/max(1, L3(8, 4, 2)), z+.82), .215, .028, ROPE, 16, 'y')
    t_ring(mb, (x, y-.62, z+.82), .46, .05, T_DARK, 24, 'y')
    with tint(mb, T_DARK):
        for i in range(6):
            a = math.pi*i/3; log(mb, R, (x, y-.62, z+.82), (x+.46*math.cos(a), y-.62, z+.82+.46*math.sin(a)), .035, wob=.02, seg=1)
    log(mb, R, (x+.3, y-.62, z+.82), (x+.3, y-.86, z+.82), .032, wob=.02, seg=1)
    rope_coil(mb, R, x+.55, y+.2, z+.03, .27, 4)


def terrace_hoist(R):
    """Telaio del montacarichi: quattro montanti legati, travi in croce, carrucole, argano in basso e passerella in cima verso +X."""
    mb = MB(); P = 1.72; H = LIFT_HIGH+3.2
    for sx in (-1, 1):
        for sy in (-1, 1):
            with tint(mb, '#8A6542'): log(mb, R, (sx*(P+.14), sy*(P+.14), -.3), (sx*P, sy*P, H), .17, .14, wob=.09, seg=10)
            wrap(mb, sx*P, sy*P, H-.3, .18, 5); wrap(mb, sx*(P+.07), sy*(P+.07), 3.0, .2, 4)
            stones_foot(mb, R, sx*(P+.16), sy*(P+.16), 5)
    with tint(mb, '#7C5A3C'):
        for sy in (-1, 1):
            log(mb, R, (-P-.45, sy*P, H-.28), (P+.45, sy*P, H-.28), .13, .12, wob=.08, seg=5)
            # crocere sui due fianchi (nord e sud): est e ovest restano aperti per salire e scendere
            for z0, z1 in ((.3, 3.0), (3.2, 5.9)):
                log(mb, R, (-P, sy*(P+.1), z0), (P, sy*(P+.1), z1), .055, wob=.08, seg=4); log(mb, R, (P, sy*(P+.06), z0), (-P, sy*(P+.06), z1), .055, wob=.08, seg=4)
        for sx in (-1, 1): log(mb, R, (sx*P, -P-.35, H-.02), (sx*P, P+.35, H-.02), .12, .11, wob=.08, seg=4)
        log(mb, R, (0, -P-.5, H-.04), (0, P+.5, H-.04), .16, .15, wob=.07, seg=5)
    for sx in (-1, 1):
        for sy in (-1, 1): t_pulley(mb, R, sx*1.28, sy*1.28, H-.66, .24)
    t_winch(mb, R, -P-1.0, P-.3)
    cord(mb, [Vector((-P-1.0, P-.3, 1.0)), Vector((-P-.25, P-.55, H-.4)), Vector((-1.28, 1.28, H-.42))], .03)
    # contrappeso di pietre in una rete
    cord(mb, [Vector((P+.35, -P, H-.28)), Vector((P+.35, -P, 2.6))], .028)
    for i in range(L3(9, 5, 3)):
        with tint(mb, R.choice((T_STONE, '#A89F90'))): boulder(mb, R, (P+.35+R.uniform(-.14, .14), -P+R.uniform(-.14, .14), 2.0+i*.07), (.19, .17, .14), .14)
    web(mb, R, lambda u, v: Vector((P+.35+math.cos(u*6.283)*.34*math.sin(math.pi*(.1+v*.84)), -P+math.sin(u*6.283)*.34*math.sin(math.pi*(.1+v*.84)), 2.75-v*.95)), 9, 6, floats=0)
    # passerella in cima: dal ciglio della piattaforma (x = 1,5) alla terrazza
    z = LIFT_HIGH
    slab(mb, R, 1.52, 4.2, -1.15, 1.15, z, .2)
    for sy in (-1.1, 1.1): rail(mb, R, (1.6, sy, z), (4.1, sy, z), .9, 3)
    lantern(mb, R, P+.1, -P-.2, z+2.0); lantern(mb, R, -P-.1, -P-.2, 2.3)
    goods(mb, R, 0, (('crate', -P-1.1, -1.0), ('barrel', -P-.55, -1.55), ('rope', P+.9, P-.3)))
    tufts_at(mb, R, -P-1.6, -P-.2, -P-.2, P, 0, L3(10, 5, 2))
    boxes = [((sx*P-.2, sy*P-.2, -.3), (sx*P+.2, sy*P+.2, H)) for sx in (-1, 1) for sy in (-1, 1)]
    boxes += [((1.52, -1.15, z-.16), (4.2, 1.15, z)), ((1.6, -1.18, z), (4.1, -1.06, z+.95)), ((1.6, 1.06, z), (4.1, 1.18, z+.95)), ((-P-1.6, P-1.0, 0), (-P-.5, P+.45, 1.3))]
    return mb, boxes


def terrace_lift_deck(R):
    """La piattaforma del montacarichi, 3 x 3 m: il calpestio e' a quota 0, le corde salgono alle carrucole (disegnate dal gioco)."""
    mb = MB(); A = 1.5
    planks_y(mb, R, -A, A, -A, A, 0, th=.09, wide=.25)
    with tint(mb, BOAT2):
        for y in (-A+.14, 0, A-.14): log(mb, R, (-A, y, -.17), (A, y, -.17), .085, wob=.08, seg=3)
    with tint(mb, '#3E3630'):
        for x in (-A+.05, A-.05): plank(mb, R, (x, 0, .004), (.09, 2*A, .02), long=1)
    for sy in (-1, 1):
        rail(mb, R, (-A+.12, sy*(A-.1), 0), (A-.12, sy*(A-.1), 0), .92, 3)
        for sx in (-1, 1): t_ring(mb, (sx*1.28, sy*1.28, .06), .09, .025, '#4A4038', 10)
    goods(mb, R, .01, (('crate', .75, .85), ('barrel', -.95, .95), ('rope', -.9, -.85)))
    boxes = [((-A, -A, -.25), (A, A, 0))]
    boxes += [((-A+.1, sy*(A-.1)-.06, 0), (A-.1, sy*(A-.1)+.06, .95)) for sy in (-1, 1)]
    return mb, boxes


def t_sailcloth(mb, R, f, patches=(), col=CREAM, nu=20, nv=12):
    patched_cloth(mb, R, f, col, patches, nu, nv, mat=0, lift=.006)


def terrace_sail_loft(R):
    """La veleria: tettoia aperta sul fronte col tetto d'ardesia, muro di fondo rosa, il banco dove si cuciono le vele, rocche e botti."""
    mb = MB(); X, Y, H = 2.8, 1.8, 2.45
    with tint(mb, '#B9AEA2'):
        for i in range(L3(7, 5, 3)):
            for j in range(L3(5, 4, 2)):
                n, m = L3(7, 5, 3), L3(5, 4, 2)
                worn_slab(mb, R, lerp(-X, X, i/n)+.012, lerp(-X, X, (i+1)/n)-.012, lerp(-Y, Y, j/m)+.012, lerp(-Y, Y, (j+1)/m)-.012, .06-R.uniform(0, .02), .16)
    with put(mb, -X, Y, 0):
        with tint(mb, '#E0917C'): plaster_wall(mb, R, 2*X, H+.1, 0, foot=.75)
        with tint(mb, T_DARK): [beam(mb, R, (x, 0), (x, H), .18) for x in (0, X*.66, X*1.34, 2*X)]; beam(mb, R, (-.1, H-.08), (2*X+.1, H-.08), .18); beam(mb, R, (-.1, 1.1), (2*X+.1, 1.1), .1)
    with put(mb, X, Y+.02, 0, 180):
        with tint(mb, '#D77F68'): plaster_wall(mb, R, 2*X, H+.1, -.3, foot=.7)
        with tint(mb, T_STONE): stone_field(mb, R, 0, 2*X, -.4, .4, .1, row=(.22, .32), wd=(.3, .65), top_jag=.12)
    for sx in (-1, 1):
        with put(mb, sx*X, 0, 0, 90*sx):
            with put(mb, -Y if sx > 0 else Y-1.5, 0, 0):
                with tint(mb, '#E0917C'): plaster_wall(mb, R, 1.5, H, 0, foot=.75)
        post_top = H+.12
        for sy in (-1, 1):
            with tint(mb, '#8A6542'): log(mb, R, (sx*X, sy*Y, -.3), (sx*X, sy*Y, post_top), .13, .11, wob=.13, seg=4)
            wrap(mb, sx*X, sy*Y, H-.3, .15, 4)
    with tint(mb, T_DARK):
        for y in (-Y, Y): log(mb, R, (-X-.35, y, H+.02), (X+.35, y, H+.02), .11, wob=.1, seg=6)
    swept_gable(mb, R, -X-.55, X+.55, Y+.6, H-.3, H+1.3, col=COAL_, spots=(), sag=.34, board=DRIFT, su=.44, sv=.38)
    for x, rz in ((-X, -90), (X, 90)):
        with put(mb, x, 0, H+.05, rz): tri_front(mb, R, Y, 1.15, col='#D77F68', wood=OLDW)
    # il banco del velaio con la vela stesa che ricade
    table(mb, R, -.45, -.35, 2.6, 1.15, .82)
    ph = R.uniform(0, 6)
    def sail(u, v):
        x = -.45+lerp(-1.45, 1.55, u); s = v*2.0; top = .885+.012*math.sin(u*19+ph)+.008*math.sin(v*23)
        if s <= 1.2: return Vector((x, .28-s, top))
        q = s-1.2; return Vector((x*(1-.04*q), -.92-.07*math.sin(u*11+ph)*q, top-q*(.62+.14*math.sin(u*13))))
    t_sailcloth(mb, R, sail, [(.08, .12, .2, .24, '#23808A'), (.66, .5, .2, .22, CORAL)], '#EBDDBC', 26, 18)
    with tint(mb, '#8A8578'): plank(mb, R, (.45, -.15, .925), (.34, .05, .03))                    # forbici e aghi
    for i, x in enumerate((-1.45, -1.15, -.85)):
        with put(mb, x, .12, .9):
            with tint(mb, T_DARK): lathe(mb, [(.1, 0, 1), (.1, .02, 1), (.035, .03, .7), (.035, .15, .7), (.1, .16, 1), (.1, .18, 1), (0, .18, .9)], WOODS[1], n=L3(12, 8, 6))
            t_ring(mb, (0, 0, .09), .06, .03, (ROPE, '#E6D6B0', CORAL)[i], 12)
    coast_basket(mb, R, 1.55, .55, 0, .34, .3); [log(mb, R, (1.45+.1*i, .55, .2), (1.5+.14*i, .62, .95+.1*i), .045, wob=.05, seg=2) for i in range(3)]
    for x, y in ((2.25, 1.25), (-2.3, 1.2), (-2.35, .55)): goods(mb, R, .06, (('barrel', x, y),))
    goods(mb, R, .06, (('rope', 2.15, .2), ('crate', 1.45, 1.35), ('rope', -1.4, 1.35)))
    for x, y in ((.35, -1.05), (-1.5, .75)):                                                      # sgabelli
        with tint(mb, '#8A6542'):
            plank(mb, R, (x, y, .46), (.4, .4, .07))
            for sx in (-1, 1):
                for sy in (-1, 1): log(mb, R, (x+sx*.15, y+sy*.15, .02), (x+sx*.11, y+sy*.11, .45), .03, wob=.05, seg=1)
    # vele arrotolate sulle travi e una stesa alla parete
    with tint(mb, '#E4D3AE'):
        for z, y in ((2.05, Y-.2), (1.72, Y-.18)): log(mb, R, (-1.9, y, z), (1.1, y, z+.04), .13, .12, wob=.14, seg=8)
    for x in (-1.6, -.4, .8): wrap(mb, x, Y-.2, 2.05, .14, 2)
    web(mb, R, lambda u, v: Vector((1.3+1.3*u, Y-.14-.05*math.sin(math.pi*v), 2.25-1.35*v-.1*math.sin(math.pi*u))), 10, 9, floats=0)
    for x in (-X+.3, X-.3): lantern(mb, R, x, -Y-.12, H-.25)
    with tint(mb, '#23808A'): cloth(mb, R, .7, 1.15, '#23808A') if False else None
    tufts_at(mb, R, -X-.4, X+.4, Y+.15, Y+.55, 0, L3(14, 6, 3))
    boxes = [((-X-.1, Y-.12, -.4), (X+.1, Y+.14, H)), ((-X-.1, Y-1.5, -.3), (-X+.14, Y, H)), ((X-.14, Y-1.5, -.3), (X+.1, Y, H)), ((-1.8, -.95, 0), (.9, .25, .9)),
             ((-X-.13, -Y-.13, 0), (-X+.13, -Y+.13, H)), ((X-.13, -Y-.13, 0), (X+.13, -Y+.13, H)), ((-X, -Y, H), (X, Y, H+1.3))]
    return mb, boxes


def terrace_smokehouse(R):
    """L'affumicatoio: stanza di pietra col tetto di assi muschiose e il tubo del fumo, portico con due file di pesci, braciere di brace e legnaia."""
    mb = MB(); X, Y, H = 1.55, 1.3, 2.2
    for q, (x, y, rz, w) in enumerate(face_sides(-X, X, -Y, Y)):
        with put(mb, x, y, 0, rz), tint(mb, '#B3A794'):
            stone_wall(mb, R, w, H, z0=-.5, hole=(w/2-.55, w/2+.55, -1, 1.85) if q == 0 else None, row=(.22, .36), wd=(.3, .66))
    with tint(mb, '#3A302C'): quad(mb, [(-.6, -Y+.22, 0), (.6, -Y+.22, 0), (.6, -Y+.22, 1.9), (-.6, -Y+.22, 1.9)], PLASTER, .5)
    with tint(mb, T_DARK):
        for i in range(6): plank(mb, R, (-.45+.18*i, -Y-.03, .92), (.07, .05, 1.82), long=2)     # grata della porta: il fumo esce
        for z in (.45, 1.45): plank(mb, R, (0, -Y-.06, z), (1.12, .05, .08))
        log(mb, R, (-.68, -Y-.05, 1.92), (.68, -Y-.05, 1.92), .09, wob=.08, seg=2)
    swept_gable(mb, R, -X-.5, X+.5, Y+.55, H-.28, H+1.15, col='#7C6A55', spots=(), sag=.24, board=DRIFT, su=.34, sv=.5, lift=.2)
    for x, rz in ((-X, -90), (X, 90)):
        with put(mb, x, 0, H, rz): tri_front(mb, R, Y, .95, col='#B9A488', wood=OLDW)
    for _ in range(L3(70, 26, 6)):                                                                # muschio sul tetto
        u, sg = R.uniform(-X-.3, X+.3), R.choice((-1, 1)); v = R.random()**1.6
        with tint(mb, R.choice((T_MOSS, '#8C9050', '#66743E'))): boulder(mb, R, (u, sg*(Y+.55)*(1-v*.9), H-.02+1.3*v), (R.uniform(.08, .2), R.uniform(.07, .15), .05), .25)
    stovepipe(mb, R, .75, .35, H+.5, H+2.0, .15)
    # portico a sinistra: i pesci appesi al fumo
    x0, x1 = -X-2.0, -X-.12
    for x in (x0, x1):
        for y in (-Y-.15, Y-.5):
            if x == x0: post(mb, R, x, y, 2.12, .085, fork=False)
    with tint(mb, SEA_WOOD2):
        for y in (-Y-.15, Y-.5): log(mb, R, (x0-.25, y, 2.08), (x1+.2, y, 2.12), .065, wob=.12, seg=3)
    for i in range(L3(9, 7, 4)):
        x = lerp(x0-.15, x1+.1, i/(L3(9, 7, 4)-1))
        with tint(mb, '#8A6A48'): plank(mb, R, (x, (-Y-.15+Y-.5)/2, 2.2), (.24, Y*2+.3, .05), long=1)
    for y, z in ((-Y-.15, 1.9), (Y-.5, 1.5)):
        with tint(mb, SEA_WOOD): log(mb, R, (x0, y, z), (x1, y, z), .04, wob=.1, seg=2)
        fish_row(mb, R, (x0+.1, y, z-.02), (x1-.05, y, z-.02), 7, .5)
    # braciere di brace fredda sotto i pesci
    bx, by = (x0+x1)/2, -.3
    for i in range(9):
        a = 2*math.pi*i/9
        with tint(mb, R.choice((T_STONE, '#8F877C'))): boulder(mb, R, (bx+.42*math.cos(a), by+.42*math.sin(a), .09), (.15, .13, .11), .14)
    for i in range(5):
        a = i*1.26
        with tint(mb, '#3E2E26'): log(mb, R, (bx+.3*math.cos(a), by+.3*math.sin(a), .05), (bx-.05*math.cos(a), by-.05*math.sin(a), .24), .05, wob=.2, seg=1)
    with tint(mb, '#F2A23E'): lathe(mb, [(.24, .02, 1), (.14, .1, 1), (0, .13, 1)], FIRE, (bx, by, 0), n=L3(9, 7, 5))
    # banco per pulire il pesce e legnaia a destra
    table(mb, R, X+.75, -.55, .95, .55, .8, 90)
    with tint(mb, '#B08A5E'): plank(mb, R, (X+.75, -.55, .87), (.4, .62, .05), long=1)
    for i in range(3):
        with put(mb, X+.62+i*.13, -.45, .93, R.uniform(-20, 20), 90), put(mb, 0, 0, .18): fish(mb, R, .34)
    for r_ in range(3):
        for i in range(5-r_):
            y = .35+i*.2+r_*.1
            log(mb, R, (X+.12, y, .1+r_*.18), (X+.95, y, .1+r_*.18), .095, wob=.14, seg=1)
    coast_basket(mb, R, X+.7, -1.35, 0, .3, .28, 'fish'); coast_basket(mb, R, x0-.35, -Y+.1, 0, .28, .3, 'salt'); goods(mb, R, 0, (('barrel', X+.35, -1.55), ('barrel', x0+.2, Y-.1), ('crate', x0-.4, .4)))
    lantern(mb, R, .95, -Y-.28, 1.95)
    tufts_at(mb, R, -X, X, Y+.1, Y+.5, 0, L3(12, 6, 3))
    boxes = [((-X-.08, -Y-.08, -.5), (X+.08, Y+.08, H+.3)), ((-X, -.8, H+.3), (X, .8, H+1.2)), ((X+.45, -1.1, 0), (X+1.05, -.02, .9)), ((X, .25, 0), (X+1.0, 1.25, .62)),
             ((x0-.1, -Y-.25, 0), (x0+.1, -Y-.05, 2.1)), ((x0-.1, Y-.6, 0), (x0+.1, Y-.4, 2.1)), ((bx-.55, by-.55, -.1), (bx+.55, by+.55, .25))]
    return mb, boxes


def terrace_observatory(R):
    """L'osservatorio delle maree: torre tonda di pietra chiara, cupola verde rame con la fessura, porta ad arco, oblo' e balcone col cannocchiale."""
    mb = MB(); r, H = 2.9, 3.7
    for k, (rr, z0, z1) in enumerate(((r+.95, -.5, .16), (r+.55, .16, .34))):                       # due gradini tondi
        drum(mb, R, rr, z0, z1) if False else None
        with tint(mb, T_STONE): lathe(mb, [(rr, z0, .7), (rr, z1-.04, .95), (rr-.05, z1, 1.05), (r-.2, z1, .9)], PLASTER, n=L3(30, 18, 12), rep=8)
        drum_stones(mb, R, rr-.04, z0, z1-.02, .08, row=(.16, .2), wd=(.5, .9))
    with tint(mb, T_PALE): drum(mb, R, r, .3, H, foot=.8)
    drum_stones(mb, R, r, .34, 1.25, .1, row=(.28, .34), wd=(.45, .85), skip=((250, 290, 0, 3),))
    drum_stones(mb, R, r, 1.25, H-.3, .07, row=(.3, .38), wd=(.5, .9), keep=.3, skip=((240, 300, 0, 3),))
    for z, t in ((H-.12, .2), (1.3, .08)): t_ring(mb, (0, 0, z), r+.08, t, T_STONE, 40)
    t_ring(mb, (0, 0, H+.1), r+.02, .11, T_BRASS, 40)
    with on_drum(mb, r+.05, 270, .34): door(mb, R, 1.15, 2.25, arch=True, col=TEAL, stones=True, step=True)
    for deg in (215, 325, 35, 145):
        with on_drum(mb, r+.07, deg, 2.35): round_win(mb, R, .34)
    # cupola di rame verde a spicchi, con la fessura scura rivolta al mare (-X)
    cr, cz = r-.12, H+.18
    n, m = L3(40, 24, 14), L3(10, 7, 5)
    dome = lambda u, v, k=1.: Vector((math.cos(u)*math.cos(v)*cr*k, math.sin(u)*math.cos(v)*cr*k, cz+math.sin(v)*cr*.92*k))
    for i in range(n):
        u0, u1 = 2*math.pi*i/n, 2*math.pi*(i+1)/n
        slit = abs((u0+u1)/2-math.pi) < .2
        vs = [dome(u0 if a == 0 else u1, 1.5*j/m, .93 if slit else 1.) for j in range(m+1) for a in (0, 1)]
        F = [(j*2, j*2+1, j*2+3, j*2+2) for j in range(m)]
        with tint(mb, '#2C2A30' if slit else R.choice((T_DOME, '#58998F', '#468280'))):
            mb.add(vs, F, [uv(PLASTER, .2+.6*(j % 2), .2+.5*(j/m)) for j in range(m+1) for a in (0, 1)], [.8+.35*(j/m) for j in range(m+1) for a in (0, 1)])
        if i % max(1, n//10) == 0 and not slit:
            P = [dome(u0, 1.5*j/m, 1.012) for j in range(m+1)]
            with tint(mb, T_BRASS): [log(mb, R, a, b, .045, .045, wob=.02, seg=1, ends=(0, 0)) for a, b in zip(P, P[1:])]
    for s in (-.2, .2):
        P = [dome(math.pi+s, 1.52*j/m, 1.02) for j in range(m+1)]
        with tint(mb, T_BRASS): [log(mb, R, a, b, .075, .075, wob=.02, seg=1, ends=(0, 0)) for a, b in zip(P, P[1:])]
    with tint(mb, T_BRASS):
        lathe(mb, [(.55, 0, .8), (.45, .16, 1.1), (.18, .3, .9), (.24, .46, 1.15), (.08, .62, .9), (.035, 1.25, 1), (0, 1.27, 1)], PLASTER, (0, 0, cz+cr*.9), n=L3(18, 12, 8))
        a, b = Vector((-.5, 0, cz+cr*.9+1.05)), Vector((.6, 0, cz+cr*.9+1.05)); log(mb, R, a, b, .025, wob=0, seg=1)
        mb.add([b+Vector((0, 0, .2)), b+Vector((.34, 0, 0)), b+Vector((0, 0, -.2))], [(0, 1, 2), (2, 1, 0)], [uv(PLASTER, .3, .3)]*3, [1.]*3, smooth=False)
    # cannocchiale di ottone che esce dalla fessura
    a, b = Vector((-1.2, 0, cz+1.6)), Vector((-3.55, 0, cz+2.55))
    for k0, k1, rr in ((0, .55, .26), (.55, .85, .21), (.85, 1., .27)):
        with tint(mb, T_BRASS if rr != .21 else '#A87A34'): log(mb, R, a.lerp(b, k0), a.lerp(b, k1), rr, rr, wob=0, seg=2)
    # balcone sul lato destro (+X) con ringhiera di ottone
    bz = 2.55
    with tint(mb, T_PALE):
        for i in range(L3(14, 9, 6)):
            n_ = L3(14, 9, 6); a0, a1 = -.9+1.8*i/n_, -.9+1.8*(i+1)/n_
            P = [Vector((math.cos(a)*q, math.sin(a)*q, z)) for z in (bz-.2, bz) for q in (r-.05, r+1.15) for a in (a0, a1)]
            mb.add(P, [(4, 6, 7, 5), (0, 1, 3, 2), (2, 3, 7, 6)], [uv(PLASTER, .2+.1*(k % 4), .3+.1*(k//4)) for k in range(8)], [1.]*4+[1.05]*4, smooth=False)
    P = [Vector((math.cos(a)*(r+1.05), math.sin(a)*(r+1.05), bz)) for a in (-.88+1.76*i/8 for i in range(9))]
    with tint(mb, T_BRASS):
        for p in P: log(mb, R, p, p+Vector((0, 0, .9)), .035, wob=0, seg=1)
        for a_, b_ in zip(P, P[1:]): log(mb, R, a_+Vector((0, 0, .9)), b_+Vector((0, 0, .9)), .045, wob=0, seg=1); log(mb, R, a_+Vector((0, 0, .45)), b_+Vector((0, 0, .45)), .022, wob=0, seg=1)
    for deg in (-38, 38):
        a_ = math.radians(deg); p = Vector((math.cos(a_)*(r+.9), math.sin(a_)*(r+.9), 0))
        with tint(mb, '#8A6542'): log(mb, R, p+Vector((0, 0, .3)), p+Vector((0, 0, bz-.18)), .12, .1, wob=.08, seg=4); log(mb, R, p+Vector((0, 0, bz-.9)), Vector((math.cos(a_)*r, math.sin(a_)*r, bz-.25)), .06, wob=.08, seg=2)
    with tint(mb, T_BRASS): log(mb, R, (r+.5, -.5, bz+1.05), (r+1.35, -1.0, bz+1.3), .09, .13, wob=0, seg=2); log(mb, R, (r+.75, -.65, bz), (r+.8, -.68, bz+1.1), .04, wob=0, seg=1)
    for x, y in ((-1.05, -r-.35), (1.05, -r-.35)): lantern(mb, R, x, y, 2.35)
    goods(mb, R, .34, (('crate', -2.2, -2.5), ('barrel', 2.35, -2.3), ('pot', -1.55, -2.95), ('pot', 1.6, -2.95)))
    tufts_at(mb, R, -r-.9, r+.9, r*.6, r+1.1, 0, L3(20, 8, 4))
    boxes = []
    for k in range(6):                                                                              # il tamburo: scatole girate
        boxes.append(((-r*.5, -r*.87, -.5), (r*.5, r*.87, H+1.4), 'rot', 60*k))
    for rr, z in ((r+.95, .16), (r+.55, .34)):
        for k in range(6): boxes.append(((-rr*.5, -rr*.87, -.5), (rr*.5, rr*.87, z), 'rot', 60*k))
    return mb, boxes


def terrace_orrery(R):
    """Il planetario delle maree: basamento a gradini, anelli di ottone inclinati, la lente di cristallo e la ruota per regolarli."""
    mb = MB()
    for rr, z0, z1, col in ((1.55, -.3, .14, T_STONE), (1.2, .14, .34, T_PALE), (.85, .34, .52, T_DARK)):
        with tint(mb, col): lathe(mb, [(rr, z0, .7), (rr, z1-.04, .95), (rr-.06, z1, 1.1), (0, z1, .9)], PLASTER, n=L3(32, 18, 10), rep=6)
        t_ring(mb, (0, 0, z1-.02), rr-.05, .03, T_BRASS, 36)
    for i in range(L3(16, 10, 6)):
        a = 2*math.pi*i/L3(16, 10, 6)
        with tint(mb, '#7FE0CF'): boulder(mb, R, (1.02*math.cos(a), 1.02*math.sin(a), .36), (.055, .055, .04), .05)
    with tint(mb, T_BRASS):
        lathe(mb, [(.34, .5, .8), (.2, .65, 1.1), (.12, 1.0, .95), (.2, 1.12, 1.1), (.07, 1.25, 1)], PLASTER, n=L3(16, 10, 8))
        for s in (-1, 1): log(mb, R, (s*.2, 0, .9), (s*.86, 0, 1.62), .05, .04, wob=0, seg=2)
    c = (0, 0, 1.62)
    t_ring(mb, c, .86, .04, T_BRASS, 40, 'y'); t_ring(mb, c, .72, .035, '#B5863A', 40, 'x'); t_ring(mb, c, .99, .03, T_BRASS, 44, 'z')
    with put(mb, 0, 0, 1.62, 0, 24): t_ring(mb, (0, 0, 0), .93, .025, '#D9AE55', 44, 'z'); [boulder(mb, R, (.93*math.cos(a), .93*math.sin(a), 0), (.09, .09, .09), .02) for a in (.7, 3.5, 5.2)]
    with tint(mb, '#CFE8E4'): boulder(mb, R, (0, 0, 1.62), (.3, .3, .3), .06)
    t_ring(mb, (1.3, -.55, .9), .38, .035, T_BRASS, 24, 'x')
    with tint(mb, T_BRASS):
        for i in range(6):
            a = math.pi*i/3; log(mb, R, (1.3, -.55, .9), (1.3, -.55+.38*math.cos(a), .9+.38*math.sin(a)), .022, wob=0, seg=1)
        log(mb, R, (1.3, -.55, .1), (1.3, -.55, .9), .06, wob=0, seg=2); log(mb, R, (1.3, -.55, .9), (.15, 0, .9), .03, wob=0, seg=2)
    with tint(mb, '#8A6542'): [plank(mb, R, (-1.05+.0*i, -1.0+.24*i, .2), (.5, .2, .06)) for i in range(2)]
    tufts_at(mb, R, -1.6, 1.6, 1.0, 1.65, 0, L3(9, 5, 2))
    return mb, [((-1.55, -.9, -.3), (1.55, .9, .14)), ((-.9, -1.55, -.3), (.9, 1.55, .14)), ((-.85, -.85, .14), (.85, .85, .52)), ((-.3, -.3, .5), (.3, .3, 2.0))]


def terrace_parapet(R):
    """Parapetto del ciglio, 3 m: due corsi di conci, lastra di copertina e due paletti con la corda."""
    mb = MB()
    t_course(mb, R, (-1.5, 0), (1.5, 0), -.45, .16, .42); t_course(mb, R, (-1.5, 0), (1.5, 0), .16, .46, .38)
    t_course(mb, R, (-1.5, 0), (1.5, 0), .46, .6, .52, T_PALE)
    tops = []
    for x in (-1.0, 1.0):
        with tint(mb, '#8A6542'): log(mb, R, (x, 0, .55), (x+R.uniform(-.04, .04), 0, 1.22), .07, .06, wob=.14, seg=2)
        wrap(mb, x, 0, 1.08, .08, 3); tops.append(Vector((x, 0, 1.12)))
    cord(mb, sag((-1.5, 0, 1.0), tops[0], .06), .024); cord(mb, sag(tops[0], tops[1], .16), .024); cord(mb, sag(tops[1], (1.5, 0, 1.0), .06), .024)
    tufts_at(mb, R, -1.4, 1.4, .2, .45, 0, L3(7, 3, 1))
    return mb, [((-1.5, -.26, -.5), (1.5, .26, 1.1))]


def terrace_herbs(R):
    """Aiuola rialzata dell'osservatorio, 2,4 x 1,1 m: erbe di mare coltivate, con un graticcio."""
    mb = MB()
    for a, b in (((-1.2, -.55), (1.2, -.55)), ((1.2, -.55), (1.2, .55)), ((1.2, .55), (-1.2, .55)), ((-1.2, .55), (-1.2, -.55))): t_course(mb, R, a, b, -.15, .34, .18, '#A89478')
    with tint(mb, '#6A4A34'): quad(mb, [(-1.15, -.5, .27), (1.15, -.5, .27), (1.15, .5, .27), (-1.15, .5, .27)], PLASTER, .7)
    for i in range(L3(46, 20, 7)):
        x, y = -1.0+2.0*((i*.618) % 1), R.uniform(-.38, .38)
        col = R.choice(('#5C9148', '#3F7A40', '#7DA24C', '#6F8F5A'))
        with tint(mb, col):
            for _ in range(L3(5, 4, 3)): blade(mb, R, (x+R.gauss(0, .03), y+R.gauss(0, .03), .26), R.uniform(.18, .46), L3(.05, .07, .14), R.uniform(.2, .6), R.uniform(0, 6.28), 0, .75)
        if i % 4 == 0 and C.lod < 2:
            with tint(mb, R.choice(('#E8D9E0', '#C9607A', '#E5C25A'))): boulder(mb, R, (x, y, .62), (.045, .045, .035), .1)
    return mb, [((-1.3, -.65, -.3), (1.3, .65, .34))]


TERRACES = {'coast_terrace_hoist': terrace_hoist, 'coast_terrace_lift_deck': terrace_lift_deck, 'coast_terrace_sail_loft': terrace_sail_loft,
            'coast_terrace_smokehouse': terrace_smokehouse, 'coast_terrace_observatory': terrace_observatory, 'coast_terrace_orrery': terrace_orrery,
            'coast_terrace_parapet': terrace_parapet, 'coast_terrace_herbs': terrace_herbs}


# Verde e angoli dei ripiani, nei loro file: cosi' in build.py resta una sola riga per le terrazze.
for _extra in ("coast_terrace_flora.py", "coast_terrace_corners.py"):
    exec(compile(open(f"{HERE}/{_extra}").read(), _extra, "exec"), globals())
TERRACES.update({**TERRACE_FLORA, **TERRACE_CORNERS})
