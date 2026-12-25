"""Tavole di dettaglio di Stillmere: strumenti e attrezzi (tavola 2).

L'affumicatoio dei pesci e il paiolo appeso della tavola non sono rifatti: ci sono gia' marsh_fish_rack / marsh_eel_rack e marsh_cook_pot;
la nassa e' gia' in marsh_traps. Fronte verso -Y, quota 0 = suolo, scala umana (giocatore 1,75 m)."""

TL_WOOD, TL_DARK, TL_PALE = '#8A6840', '#5E452C', '#A8845A'
TL_IRON, TL_EDGE, TL_RUST = '#565C5E', '#A9B2B4', '#6E4A34'
TL_ROPE, TL_TWINE, TL_LEATHER = '#A8884E', '#77763A', '#6A3E28'
TL_STRAW = ('#D2AC52', '#BC9642', '#E0C06A', '#A88638')


def tl_cord(mb, pts, r=.028, col=TL_ROPE): cord(mb, [Vector(p) for p in pts], r, col)


def tl_poly(mb, pts, faces, col, shade=None, region=None):
    """Facce piane a colore pieno; pts gia' in 3D, faces rivolte in fuori."""
    rg = region or CLEAN
    for k, f in enumerate(faces):
        P_ = [pts[i] for i in f]; q = shade[k] if shade else 1.
        with tint(mb, col):
            mb.add(P_, [tuple(range(len(P_)))], [uv(rg, .5+.45*math.cos(6.2832*i/len(P_)), .5+.45*math.sin(6.2832*i/len(P_))) for i in range(len(P_))], [q]*len(P_), smooth=False)


def tl_quad_out(mb, P_, centre, col, shade=1., region=None):
    P_ = [Vector(p) for p in P_]; n = (P_[1]-P_[0]).cross(P_[2]-P_[0])
    if n.length < 1e-9: n = (P_[2]-P_[0]).cross(P_[3]-P_[0])
    if n.dot(sum(P_, Vector())/len(P_)-Vector(centre)) < 0: P_ = P_[::-1]
    tl_poly(mb, P_, [tuple(range(len(P_)))], col, [shade], region)


def tl_strip(mb, A, B, th, col, up=(0, 0, 1), edge=None, region=None, sides=1.):
    """Lastra tra due profili A e B (stesso numero di punti), spessa th lungo up. edge = colore del fianco B (filo della lama)."""
    u = Vector(up).normalized()*th/2; A = [Vector(p) for p in A]; B = [Vector(p) for p in B]
    for i in range(len(A)-1):
        a0, a1, b0, b1 = A[i], A[i+1], B[i], B[i+1]; c = (a0+a1+b0+b1)/4
        k = .92+.16*((i*7) % 5)/4
        for s_ in (1, -1):
            o = u*s_; tl_quad_out(mb, [a0+o, a1+o, b1+o, b0+o], c, col, k if s_ > 0 else k*.8, region)
        tl_quad_out(mb, [a0+u, a1+u, a1-u, a0-u], c, col, .72*sides, region)
        tl_quad_out(mb, [b0+u, b1+u, b1-u, b0-u], c, edge or col, .9*sides, region)
    for i, j in ((0, 1), (-1, -2)):
        c = (A[i]+B[i]+A[j]+B[j])/4
        if (A[i]-B[i]).length > .004: tl_quad_out(mb, [A[i]+u, B[i]+u, B[i]-u, A[i]-u], c, col, .7, region)


def tl_shaft(mb, R, a, b, r0, r1=None, col=TL_WOOD):
    """Manico di legno levigato dall'uso, leggermente storto."""
    with tint(mb, col): log(mb, R, a, b, r0, r1 or r0, wob=.05, seg=8)


def tl_lash(mb, a, b, r, turns=6, col=TL_ROPE, th=.007):
    """Legatura a spire strette attorno a un asse qualunque."""
    a, b = Vector(a), Vector(b); d = (b-a).normalized(); s_ = d.cross(Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((1, 0, 0))).normalized(); t_ = d.cross(s_)
    if C.lod == 2: return
    m = turns*L3(10, 6, 4)
    tl_cord(mb, [a.lerp(b, i/m)+(s_*math.cos(6.2832*turns*i/m)+t_*math.sin(6.2832*turns*i/m))*r for i in range(m+1)], th, col)


def tl_loop(mb, pts, th=.008, col=TL_ROPE):
    tl_cord(mb, catmull(pts, L3(28, 14, 7)), th, col)


def tl_coil(mb, R, x, y, z, rx, turns, th, col=TL_ROPE, ry=None, rise=.02):
    """Corda adugliata a terra: spire una sull'altra, mai perfette."""
    ry = ry or rx*.82
    for k in range(turns):
        ox, oy, q = R.uniform(-.035, .035), R.uniform(-.03, .03), R.uniform(.86, 1.08); ph = R.uniform(0, 6); m = L3(30, 16, 8)
        tl_cord(mb, [Vector((x+ox+rx*q*math.cos(6.2832*j/m), y+oy+ry*q*math.sin(6.2832*j/m), z+k*rise+.006*math.sin(3*6.2832*j/m+ph))) for j in range(m+1)], th, col)


def tl_dirt(mb, R, x, y, rx, ry, k, col=('#4A3526', '#3E2C20', '#57402C')):
    for i in range(L3(k, k//2, k//5)):
        a, q = R.uniform(0, 6.28), math.sqrt(R.random()); s_ = R.uniform(.018, .045)
        with tint(mb, R.choice(col)): chunk(mb, R, (x+rx*q*math.cos(a), y+ry*q*math.sin(a), s_*.2), (s_*1.3, s_, s_*.6))


def tl_straws(mb, R, a, b, k, spread0, spread1, r=.0045, jit=.04):
    """Mazzo di steli da a a b, stretto dalla parte di a e a ventaglio verso b."""
    a, b = Vector(a), Vector(b); d = (b-a).normalized(); s_ = d.cross(Vector((0, 0, 1))).normalized(); t_ = s_.cross(d)
    n = L3(k, k//2, k//4)
    for i in range(n):
        u, v = R.uniform(-1, 1), R.uniform(-1, 1); j = d*R.uniform(-jit, jit)
        p0 = a+s_*u*spread0+t_*v*spread0*.6+j; p1 = b+s_*u*spread1+t_*v*spread1*.45+j
        p0.z = max(.004, p0.z); p1.z = max(.004, p1.z)
        with tint(mb, R.choice(TL_STRAW)): log(mb, R, p0, p1, r*L3(1, 1.7, 3), r*.7*L3(1, 1.7, 3), wob=.02, seg=1)


# ---------- 1. fiocina, tridente e guadino sulla rastrelliera

def tl_barb(mb, base, tip, w, side):
    base, tip = Vector(base), Vector(tip); d = (tip-base).normalized()
    tl_strip(mb, [tip, tip-d*.075+Vector((side*w, 0, 0))], [tip-d*.012, tip-d*.052], .008, TL_IRON, up=(0, 1, 0), edge=TL_EDGE)


def marsh_kit_spears(R):
    """Rastrelliera con la fiocina da anguille, il tridente e il guadino appoggiati."""
    mb = MB()
    for x in (-.78, .78):
        tl_shaft(mb, R, (x, .02, -.25), (x*.99, .02, 1.22), .055, .048, TL_DARK)
        tl_shaft(mb, R, (x, .40, -.05), (x*.99, .06, .92), .036, .032, TL_DARK)
        tl_lash(mb, (x*.99, .02, 1.02), (x*.99, .02, 1.13), .058, 4, th=.011)
    tl_shaft(mb, R, (-.93, .02, 1.08), (.93, .02, 1.08), .034, .032)
    tl_shaft(mb, R, (-.86, .04, .34), (.86, .04, .36), .026, .024, TL_DARK)
    # fiocina: asta chiara appuntita, legata in punta (in basso) e col cappio al calcio
    a, b = Vector((-.55, -.34, .26)), Vector((-.44, -.03, 1.93))
    d = (b-a).normalized()
    tl_shaft(mb, R, a, b, .025, .022, TL_WOOD)
    limb(mb, R, [a-d*.27, a-d*.13, a], lambda t: lerp(.003, .030, t), '#B08C58', 7, .08, .06, 0, 1., tip=False)
    tl_lash(mb, a-d*.01, a+d*.11, .030, 7)
    tl_lash(mb, b-d*.14, b-d*.08, .028, 4)
    tl_loop(mb, [b-d*.11, b+Vector((-.09, -.03, .02)), b+Vector((-.11, -.03, -.12)), b-d*.12+Vector((-.02, -.03, 0))])
    tl_dirt(mb, R, -.60, -.45, .16, .10, 22)
    # tridente di ferro, rebbi in alto con le alette
    a, b = Vector((-.02, -.46, -.02)), Vector((.05, -.035, 1.60))
    d = (b-a).normalized()
    tl_shaft(mb, R, a, b, .024, .022, TL_DARK)
    limb(mb, R, [b-d*.03, b+d*.10], lambda t: lerp(.028, .022, t), TL_IRON, 8, .05, .02, 0, 2.)
    for dx in (-.105, 0, .105):
        p0 = b+d*.09; p1 = b+d*.15+Vector((dx*.9, 0, 0)); p2 = b+d*(.40 if not dx else .36)+Vector((dx, 0, 0))
        limb(mb, R, [p0, p1, p2], lambda t: lerp(.015, .004, t), TL_IRON, 6, .08, .02, 0, dx)
        tl_barb(mb, p1, p2+d*.012, .032, -1 if dx <= 0 else 1)
        if not dx: tl_barb(mb, p1, p2+d*.012, .032, 1)
    tl_lash(mb, b-d*.13, b-d*.02, .029, 6)
    tl_loop(mb, [b-d*.09, b+Vector((.14, -.05, -.10)), b+Vector((.16, -.06, -.32)), b+Vector((.05, -.06, -.30)), b-d*.11])
    # guadino: manico, cerchio di vimini legato, sacco di rete verdastra
    a, b = Vector((.72, -.55, .03)), Vector((.52, -.06, 1.09))
    d = (b-a).normalized()
    tl_shaft(mb, R, a, b, .023, .021, TL_WOOD)
    tl_lash(mb, a+d*.05, a+d*.11, .026, 4)
    tl_loop(mb, [a+d*.06, a+Vector((.07, -.02, .05)), a+Vector((.09, -.04, -.01)), a+Vector((.02, -.03, -.015)), a+d*.03])
    rad = .25
    side = d.cross(Vector((0, 1, 0))).normalized(); nrm = side.cross(d).normalized()
    if nrm.y > 0: nrm = -nrm
    ctr = b+d*(rad+.03)
    ring = lambda ang, q=1.: ctr+(d*math.cos(ang)+side*math.sin(ang))*rad*q
    for off, th in ((0, .016), (.022, .007)):
        tl_cord(mb, [ring(6.2832*j/L3(36, 20, 10), 1-off) for j in range(L3(37, 21, 11))], th, '#6E5432')
    for i in range(L3(14, 7, 0)):
        ang = 6.2832*i/14; tl_lash(mb, ring(ang-.035), ring(ang+.035), .022, 3, th=.005)
    tl_lash(mb, b-d*.02, b+d*.06, .028, 5)
    for sg in (-1, 1): tl_cord(mb, [b-d*.01, ring(math.pi-sg*.35)], .010, '#6E5432')

    def bag(u, v):
        ang = 6.2832*u; q = 1-.86*v**1.25
        sagz = .20*math.sin(v*math.pi/2)
        return ring(ang, q)+nrm*sagz*(1+.10*math.sin(3*ang+1))+Vector((0, 0, -.11*math.sin(v*math.pi/2)))

    web(mb, R, bag, 30, 9, '#8A8C52', r=.0032, floats=0)
    tl_coil(mb, R, .30, .26, .015, .15, 3, .014)
    ring_reeds(mb, R, .95, .42, 5, .5)
    tufts(mb, R, [(-.86, -.05), (.86, .12), (-.3, .3)], .6)
    return mb, [((-.90, -.10, -.2), (.90, .16, 1.14))]


# ---------- 2. vanga da torba e carriola carica

def tl_wheel(mb, R, c, r, w):
    """Ruota a raggi nel piano XZ: gavello a settori, cerchio di ferro, mozzo."""
    c = Vector(c); n = L3(12, 9, 7)
    P_ = lambda a, q, y=0.: c+Vector((math.cos(a)*r*q, y, math.sin(a)*r*q))
    for i in range(n):
        a0, a1 = 6.2832*i/n, 6.2832*(i+1)/n
        tl_strip(mb, [P_(a0, .96), P_(a1, .96)], [P_(a0, .74), P_(a1, .74)], w, ('#80603A', '#765634', '#8A6A42')[i % 3], up=(0, 1, 0))
        tl_strip(mb, [P_(a0, 1.02), P_(a1, 1.02)], [P_(a0, .955), P_(a1, .955)], w*.82, '#4A4440', up=(0, 1, 0))
    for i in range(L3(8, 8, 4)):
        a = 6.2832*(i+.5)/L3(8, 8, 4)
        tl_shaft(mb, R, P_(a, .12), P_(a, .78), .019, .016, TL_WOOD)
    with put(mb, c.x, c.y, c.z, 0, 90):
        with tint(mb, TL_DARK): lathe(mb, [(.004, -w*1.2, .7), (r*.17, -w*1.1, 1.), (r*.24, -w*.3, .9), (r*.24, w*.3, .9), (r*.17, w*1.1, 1.), (.004, w*1.2, .7)], CLEAN, n=L3(14, 9, 6))
        with tint(mb, TL_IRON):
            for z in (-w*.85, w*.85): lathe(mb, [(r*.205, z-.012, .8), (r*.215, z+.012, 1.)], CLEAN, n=L3(14, 9, 6))


def tl_rivet(mb, p, r=.014):
    with put(mb, *p, 0, 90), tint(mb, TL_EDGE): lathe(mb, [(r, 0, .7), (r*.7, r*.7, 1.), (.001, r, 1.1)], CLEAN, n=L3(8, 6, 4))


def marsh_kit_peat(R):
    """Carriola colma di mattoni di torba, con la vanga da torbaiolo appoggiata accanto."""
    mb = MB()
    with put(mb, .28, 0, 0):
        top, bot, zb, zt = (-.50, .34, .31), (-.38, .26, .25), .30, .62
        # fondo e sponde a doghe, svasate
        for i in range(4): board(mb, R, (-.06, -.195+i*.13, zb), (.66, .124, .035), '#6E5434')
        lo = lambda x, y: Vector((-.06+x*.33, y*.25, zb)); hi = lambda x, y: Vector((-.07+x*.43, y*.32, zt))
        for (p, q) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
            for k in range(3):
                t0, t1 = k/3+.008, (k+1)/3-.008
                A = [lo(*p).lerp(hi(*p), t1), lo(*q).lerp(hi(*q), t1)]; B = [lo(*p).lerp(hi(*p), t0), lo(*q).lerp(hi(*q), t0)]
                nr = Vector(((p[0]+q[0])/2, (p[1]+q[1])/2, 0))
                tl_strip(mb, A, B, .030, ('#7E6A40', '#86643C', '#746038')[(k+p[0]+1) % 3], up=nr)
        for x in (-1, 1):
            for y in (-1, 1):                                                          # cantonali di ferro coi chiodi
                a, b = lo(x, y)+Vector((x*.012, y*.018, -.02)), hi(x, y)+Vector((x*.012, y*.018, .015))
                tl_strip(mb, [a, b], [a+Vector((-x*.055, 0, 0)), b+Vector((-x*.055, 0, 0))], .012, '#474C4E', up=(0, 1, 0))
                for t in (.15, .5, .85): tl_rivet(mb, a.lerp(b, t)+Vector((-x*.028, y*.008, 0)), .010)
        for y in (-.33, .33): tl_shaft(mb, R, (-.47, y, zt+.008), (.33, y, zt+.008), .022, .022, TL_DARK)
        # stanghe, gambe, ruota
        for y in (-1, 1):
            tl_shaft(mb, R, (-.86, y*.30, .52), (-.40, y*.275, .34), .030, .032)
            tl_shaft(mb, R, (-.42, y*.275, .34), (.62, y*.115, .26), .034, .030)
            tl_shaft(mb, R, (-.34, y*.29, .36), (-.42, y*.31, -.02), .034, .030, TL_DARK)
            tl_shaft(mb, R, (-.38, y*.30, .10), (-.10, y*.25, .29), .020, .020, TL_DARK)
            tl_rivet(mb, (-.355, y*.325, .31), .013)
        tl_shaft(mb, R, (-.38, -.30, .13), (-.38, .30, .13), .018, .018, TL_DARK)
        with tint(mb, TL_IRON): log(mb, R, (.55, -.155, .25), (.55, .155, .25), .016, .016, wob=0, seg=1)
        tl_wheel(mb, R, (.55, 0, .25), .25, .075)
        # carico: zolle di torba squadrate, fibrose, con briciole
        PEAT = ('#4A3526', '#3E2C20', '#57402C', '#46311F')
        with tint(mb, '#2E2118'): boulder(mb, R, (-.06, 0, .36), (.70, .50, .24), rough=.14)
        for layer, pts in enumerate((((-.27, -.13), (-.27, .13), (-.07, -.14), (-.06, .11), (.13, -.12), (.14, .14)), ((-.24, -.01), (-.05, -.08), (-.02, .12), (.13, .0)), ((-.13, .02),))):
            for x, y in pts:
                worn(mb, R, (x+R.uniform(-.02, .02), y+R.uniform(-.02, .02), .66+layer*.095+R.uniform(-.01, .01)), (.19, .17, .12), rz=R.uniform(-.6, .6), tilt=(R.uniform(-.18, .18), R.uniform(-.18, .18)), col=R.choice(PEAT), rough=.075)
        for i in range(L3(90, 35, 8)):
            x, y = R.uniform(-.40, .28), R.uniform(-.26, .26); s_ = R.uniform(.025, .055)
            with tint(mb, R.choice(PEAT+('#6A4A30',))): chunk(mb, R, (x, y, .595+R.uniform(-.02, .03)), (s_*1.3, s_, s_*.8))
    # vanga: lama quadrata in basso piantata a terra, manico con la gruccia e il cordino
    a, b = Vector((-.90, -.37, .30)), Vector((-.82, -.13, 1.14))
    d = (b-a).normalized(); side = d.cross(Vector((0, 1, 0))).normalized(); nr = side.cross(d).normalized()
    tl_shaft(mb, R, a+d*.03, b, .022, .021, TL_DARK)
    tipc = a-d*.32
    tl_strip(mb, [a-d*.02-side*.085, a-d*.14-side*.108, tipc-side*.115], [a-d*.02+side*.085, a-d*.14+side*.108, tipc+side*.115], .016, '#4C4A46', up=nr)
    tl_strip(mb, [tipc+d*.05-side*.113, tipc-d*.008-side*.108], [tipc+d*.05+side*.113, tipc-d*.008+side*.108], .022, '#77726A', up=nr)
    for sg in (-1, 1): tl_cord(mb, [a-d*.02+side*sg*.083+nr*.010, tipc+side*sg*.108+nr*.010], .006, TL_RUST)
    limb(mb, R, [a-d*.11, a+d*.09], lambda t: lerp(.012, .029, t), '#3C3C3C', 8, .05, .02, 0, 3.)
    tl_lash(mb, a+d*.08, a+d*.17, .027, 5)
    tl_shaft(mb, R, b-side*.11, b+side*.11, .027, .025)
    tl_lash(mb, b-d*.14, b-d*.09, .026, 3)
    tl_loop(mb, [b-d*.11, b-d*.22+Vector((.13, -.03, 0)), a+d*.34+Vector((.11, -.04, 0)), a+d*.14])
    tl_dirt(mb, R, -.93, -.44, .18, .12, 34)
    for k in range(3):
        worn(mb, R, (-.47+k*.20+R.uniform(-.02, .02), -.52+R.uniform(-.05, .05), .09), (.18, .14, .10), rz=R.uniform(-.8, .8), col=R.choice(('#4A3526', '#3E2C20')), rough=.08)
    tufts(mb, R, [(-1.05, .05), (.9, .28), (-.3, .45), (.98, -.3)], .6)
    return mb, [((-.62, -.34, -.2), (1.10, .34, .66))]


# ---------- 3. ceppo con falcetto, covone, ago da canne e mazzuolo

def tl_stump(mb, R, r, h):
    """Ceppo con la corteccia solcata, le radici e il piano segato ad anelli."""
    n = L3(30, 16, 9); ph = R.uniform(0, 9)
    rr = lambda a, z: r*(1+.06*math.sin(5*a+ph)+.035*math.sin(11*a)+.34*max(0, 1-z/(h*.45))**2*(1+.6*math.sin(4*a+1)))
    zs = [-.06, h*.14, h*.34, h*.62, h-.02, h]
    vs, us, cs = [], [], []
    for q, z in enumerate(zs):
        for i in range(n+1):
            a = 6.2832*(i % n)/n; k = rr(a, z)*(.96 if z == h else 1)
            vs.append((k*math.cos(a), k*math.sin(a), z)); us.append(uv(WOODS[1], tri_wave(i/n*4), .06+.88*q/(len(zs)-1))); cs.append((.55 if q == 0 else .9)*(1 if i % 2 else .78))
    with tint(mb, '#6A4C30'): mb.add(vs, [(q*(n+1)+i, q*(n+1)+i+1, (q+1)*(n+1)+i+1, (q+1)*(n+1)+i) for q in range(len(zs)-1) for i in range(n)], us, cs, smooth=False)
    top = [Vector((rr(6.2832*i/n, h)*.96*math.cos(6.2832*i/n), rr(6.2832*i/n, h)*.96*math.sin(6.2832*i/n), h)) for i in range(n)]
    ringq = (1., .86, .70, .52, .34, .16)
    for k, (q0, q1) in enumerate(zip(ringq, ringq[1:]+(.0,))):
        for i in range(n):
            j = (i+1) % n; c = Vector((0, 0, h))
            P_ = [c.lerp(top[i], q0), c.lerp(top[j], q0), c.lerp(top[j], q1), c.lerp(top[i], q1)] if q1 else [c.lerp(top[i], q0), c.lerp(top[j], q0), c]
            tl_poly(mb, P_, [tuple(range(len(P_)))], ('#B8925E', '#A47E4C')[k % 2])
    for a in (.3, 2.2, 3.9, 5.4):
        limb(mb, R, [(r*.85*math.cos(a), r*.85*math.sin(a), h*.28), (r*1.35*math.cos(a+.1), r*1.35*math.sin(a+.1), .05), (r*1.85*math.cos(a+.2), r*1.85*math.sin(a+.2), -.04)], lambda t: lerp(.075, .018, t), '#64472D', 7, .15, .14, .3, a)


def marsh_kit_reedcut(R):
    """Ceppo del tagliatore di canne: falcetto seghettato, covone legato, grande ago di legno e mazzuolo."""
    mb = MB(); H = .50
    tl_stump(mb, R, .36, H)
    z = H+.016
    # falcetto: lama a mezzaluna con il filo seghettato, manico legato
    cx, cy = -.07, -.085; rad = .165
    n = L3(18, 10, 6)
    A, B = [], []
    for i in range(n+1):
        t = i/n; ang = math.radians(lerp(20, 208, t)); w = .052*(1-t**2.2)+.001
        A.append(Vector((cx+rad*math.cos(ang), cy+rad*math.sin(ang), z)))
        B.append(Vector((cx+(rad-w)*math.cos(ang), cy+(rad-w)*math.sin(ang), z)))
    tl_strip(mb, A, B, .010, '#6C6560', edge=TL_EDGE)
    tl_cord(mb, [p.lerp(q, .72)+Vector((0, 0, .007)) for p, q in zip(A[:-2], B[:-2])], .0035, TL_EDGE)
    if C.lod == 0:
        for i in range(2, n-1):
            p, q, o = B[i], B[i+1], Vector((cx, cy, z)); tip = (p+q)/2; tip += (o-tip).normalized()*.014
            tl_strip(mb, [p, tip], [q, tip+Vector((.0005, 0, 0))], .006, TL_EDGE)
    h0 = A[0].lerp(B[0], .5); h1 = h0+Vector((.035, -.19, .006))
    tl_shaft(mb, R, h0, h1, .022, .028, TL_DARK)
    tl_lash(mb, h0.lerp(h1, .02), h0.lerp(h1, .38), .028, 7)
    with tint(mb, TL_WOOD): log(mb, R, h1, h1.lerp(h0, -.12), .032, .030, wob=.05, seg=1)
    # covone appena legato, di traverso sul ceppo
    a, mid, b = Vector((-.20, .07, H+.038)), Vector((.02, .14, H+.045)), Vector((.27, .22, H+.040))
    tl_straws(mb, R, mid, a, 70, .030, .085, jit=.025)
    tl_straws(mb, R, mid, b, 70, .030, .095, jit=.025)
    d = (b-a).normalized()
    tl_lash(mb, mid-d*.035, mid+d*.035, .046, 5, th=.010)
    tl_loop(mb, [mid+d*.02+Vector((0, -.045, 0)), mid+Vector((.07, -.11, -.02)), mid+Vector((.03, -.17, -.035))], .007)
    # ago da canne, di legno chiaro, con la cruna, appoggiato al ceppo
    a, b = Vector((-.62, -.20, .012)), Vector((-.37, -.07, .63))
    d = (b-a).normalized(); side = d.cross(Vector((0, 1, 0))).normalized()
    tl_strip(mb, [a, a.lerp(b, .22)-side*.022, b-d*.11-side*.020], [a+side*.001, a.lerp(b, .22)+side*.022, b-d*.11+side*.020], .018, TL_PALE, up=(0, 1, 0))
    for sg in (-1, 1):
        limb(mb, R, [b-d*.115+side*sg*.012, b-d*.06+side*sg*.030, b-d*.015+side*sg*.022, b], lambda t: .011, TL_PALE, 6, .15, .04, 0, sg)
    # mazzuolo: testa di ceppo cerchiata e manico, a terra
    hc = Vector((.55, -.22, .082))
    with put(mb, hc.x, hc.y, hc.z, 32):
        with put(mb, 0, 0, 0, 0, 0, 90):
            with tint(mb, '#7A5C38'): lathe(mb, [(.004, -.115, .7), (.066, -.112, .85), (.080, -.09, 1.), (.084, 0, 1.05), (.080, .09, 1.), (.066, .112, .85), (.004, .115, 1.1)], CLEAN, n=L3(16, 10, 7))
            with tint(mb, '#4E3A24'):
                for zz in (-.078, .078): lathe(mb, [(.085, zz-.010, .8), (.087, zz+.010, 1.)], CLEAN, n=L3(16, 10, 7))
    u = Vector((math.cos(math.radians(32+205)), math.sin(math.radians(32+205)), 0))
    tl_shaft(mb, R, hc+u*.05, Vector((hc.x, hc.y, .030))+u*.44, .022, .028, TL_WOOD)
    # mazzetto di paglia in piu' e canne tagliate a terra
    m = Vector((.30, -.42, .035))
    tl_straws(mb, R, m, m+Vector((-.15, -.05, -.01)), 34, .012, .065)
    tl_straws(mb, R, m, m+Vector((.15, .05, -.01)), 34, .012, .065)
    tl_lash(mb, m+Vector((-.022, -.007, 0)), m+Vector((.022, .007, 0)), .026, 4)
    for i in range(3):
        tl_straws(mb, R, (-.35+i*.09, .50+i*.05, .03), (.50+i*.08, .42+i*.09, .03), 14, .045, .07, r=.007, jit=.08)
    for i in range(L3(60, 24, 6)):
        ang, q = R.uniform(0, 6.28), R.uniform(.38, .78); p = Vector((q*math.cos(ang), q*math.sin(ang), .008)); g = R.uniform(0, 6.28)
        with tint(mb, R.choice(TL_STRAW)): log(mb, R, p, p+Vector((math.cos(g), math.sin(g), 0))*R.uniform(.05, .13), .0045*L3(1, 1.7, 3), wob=.02, seg=1)
    ring_reeds(mb, R, .72, .62, 4, .55)
    tufts(mb, R, [(-.55, .25), (.45, .25), (.1, -.55)], .55)
    return mb, [((-.40, -.40, -.2), (.40, .40, H))]


# ---------- 4. panca del rammendo

def marsh_kit_netmend(R):
    """Panca di assi col coltello legato, la spola carica di spago, il rotolo di canapa, l'ago e una rete da finire."""
    mb = MB(); H = .48; z = H+.012
    for y in (-.13, .0, .13): board(mb, R, (R.uniform(-.01, .01), y, H-.028), (1.26, .122, .055), R.choice(('#8A6A44', '#7C5E3C', '#94744C')), rz=R.uniform(-.008, .008))
    for x in (-.48, .48):
        board(mb, R, (x, 0, H-.085), (.09, .40, .06), TL_DARK)
        for y in (-.13, .13): tl_shaft(mb, R, (x*1.14, y*1.45, -.05), (x, y, H-.07), .040, .036, TL_DARK)
        for y in (-.065, .065): tl_rivet(mb, (x, y-.02, H), .008)
    tl_shaft(mb, R, (-.53, 0, .17), (.53, 0, .17), .022, .022, TL_DARK)
    for x in (-.53, .53): tl_lash(mb, (x-.02, 0, .17), (x+.02, 0, .17), .028, 3)
    # spola: legno lungo con le punte a coda di rondine e lo spago avvolto a croce
    with put(mb, -.02, -.035, z, 14):
        xs = (-.215, -.175, -.12, -.06, .06, .12, .175, .215); ws = (.018, .034, .044, .047, .047, .044, .034, .018)
        tl_strip(mb, [(x, w, 0) for x, w in zip(xs, ws)], [(x, -w, 0) for x, w in zip(xs, ws)], .020, TL_PALE)
        for sg in (-1, 1):
            for yy in (-1, 1): tl_strip(mb, [(sg*.210, yy*.018, 0), (sg*.262, yy*.022, 0)], [(sg*.210, yy*.005, 0), (sg*.255, yy*.012, 0)], .020, TL_PALE)
        for i in range(L3(13, 7, 3)):
            x = -.085+i*.170/(L3(13, 7, 3)-1); sk = R.uniform(-.035, .035)
            tl_cord(mb, [(x-sk, -.052, -.008), (x-sk*.7, -.046, .014), (x+sk*.7, .046, .014), (x+sk, .052, -.008)], .0065, R.choice((TL_TWINE, '#8A8844', '#686A30')))
        for sg in (-1, 1): tl_cord(mb, [(-.085*sg, -.050, 0), (-.07*sg, -.04, .022), (.07*sg, .04, .022), (.085*sg, .050, 0)], .007, TL_TWINE)
        tl_loop(mb, [(.085, -.045, .012), (.14, -.09, .0), (.22, -.11, -.004), (.27, -.07, -.006)], .0045, TL_TWINE)
    # coltello con la lama consumata, manico legato e cordino
    with put(mb, -.40, -.03, z, 24):
        tl_strip(mb, [(-.215, -.028, 0), (-.15, .004, 0), (-.07, .016, 0), (.02, .020, 0)], [(-.213, -.030, 0), (-.14, -.034, 0), (-.06, -.030, 0), (.02, -.020, 0)], .007, '#8A8A86', edge=TL_EDGE)
        tl_cord(mb, [(-.19, -.022, .005), (-.13, -.020, .005), (-.05, -.018, .005), (.01, -.012, .005)], .0028, TL_EDGE)
        limb(mb, R, [(.015, 0, .006), (.08, .004, .009), (.15, .0, .008), (.20, -.012, .007)], lambda t: .022+.005*math.sin(math.pi*t), TL_WOOD, 9, .08, .05, 0, 4.)
        tl_lash(mb, (.02, 0, .006), (.085, .004, .009), .026, 6, th=.005)
        tl_loop(mb, [(.19, -.012, .008), (.23, -.05, .0), (.21, -.09, -.004), (.175, -.055, -.002), (.19, -.014, .006)], .0055)
    # pelle di pesce arricciata: rossa fuori, chiara dentro
    m = L3(30, 18, 9)
    A, B = [], []
    for i in range(m+1):
        t = i/m; ang = t*7.6; r = lerp(.022, .075, t)
        x, y = .0+r*math.cos(ang)-.30+t*t*.0, r*math.sin(ang)-.150
        A.append(Vector((x, y*.55-.055, z-.008))); B.append(Vector((x+.008, y*.55-.055, z+.045-.018*t)))
    tl_strip(mb, A, B, .006, '#9E4A30', up=(0, 1, 0), edge='#E0C49A')
    tail = [A[-1]+Vector((.07, .0, 0)), B[-1]+Vector((.085, .0, -.004))]
    tl_strip(mb, [A[-1], tail[0]], [B[-1], tail[1]], .005, '#D8B888', up=(0, 1, 0))
    # rotolo di canapa verde con il ciuffo sfilacciato
    a, b = Vector((.21, .05, z+.034)), Vector((.37, .09, z+.034)); d = (b-a).normalized()
    with tint(mb, '#6E6C32'): log(mb, R, a, b, .033, .033, wob=.04, seg=3)
    tl_lash(mb, a, b, .035, 11, TL_TWINE, .0065)
    tl_straws(mb, R, b-d*.01, b+d*.09, 40, .016, .045, r=.0028, jit=.012)
    # ago di ferro col filo
    a, b = Vector((.24, -.15, z-.004)), Vector((.47, -.045, z-.004)); d = (b-a).normalized()
    limb(mb, R, [a, a+d*.05, b-d*.02], lambda t: lerp(.0012, .0065, min(1, t*2)), TL_EDGE, 6, .1, .01, 0, 5.)
    s_ = d.cross(Vector((0, 0, 1)))
    tl_cord(mb, [b-d*.025+s_*.008, b+s_*.009, b+d*.012, b-s_*.009, b-d*.025-s_*.008], .0032, TL_EDGE)
    tl_loop(mb, [b-d*.008, b+Vector((.06, -.03, 0)), b+Vector((.09, .05, 0)), Vector((.56, .10, z)), Vector((.60, -.05, z-.01)), Vector((.64, -.17, H-.09)), Vector((.62, -.21, .25))], .0045)
    # rete in lavorazione che pende dal capo sinistro, coi sugheri
    web(mb, R, lambda u, v: Vector((-.60-.075*math.sin(min(1, v*2.2)*math.pi/2)+.015*math.sin(u*9)*v, lerp(-.17, .17, u)*(1+.12*v), H+.012-.40*max(0, v-.12)-.0)), 10, 9, '#8A8C52', r=.0035, floats=0)
    for i in range(3):                                                                 # sugheri sul filo basso
        with put(mb, -.695, -.12+i*.12, .15, 0, 0, 0):
            with tint(mb, ('#A4533A', '#D8CCA6', '#6E8A86')[i]): lathe(mb, [(.004, -.032, .6), (.022, -.022, .9), (.027, 0, 1.), (.022, .022, 1.05), (.004, .032, .9)], CLEAN, n=L3(10, 7, 5))
    # sotto la panca: cesta e rotolo di corda
    basket_at(mb, R, .22, .0, .42)
    tl_coil(mb, R, -.22, -.02, .016, .15, 3, .015)
    tufts(mb, R, [(-.72, .2), (.70, .18), (.3, -.3)], .55)
    return mb, [((-.64, -.21, -.2), (.64, .21, H))]


# ---------- 5. lanterna di giunchi sulla pietra

def marsh_kit_lantern(R):
    """Lanterna di giunco intrecciato col cappello di paglia, accesa, posata su una pietra muschiata."""
    mb = MB()
    with tint(mb, '#7A7E72'): boulder(mb, R, (0, 0, -.09), (.66, .60, .26), rough=.13)
    z0 = .13
    rr = lambda t: .158+.028*math.sin(math.pi*min(1, t*1.1))-.030*t**3
    H = .34
    with tint(mb, TL_DARK):
        lathe(mb, [(.004, z0-.01, .6), (.160, z0, .9), (.168, z0+.035, 1.), (.150, z0+.040, .6), (.004, z0+.04, .4)], CLEAN, n=L3(22, 13, 8))
    with tint(mb, '#F6A23A'): lathe(mb, [(.004, z0+.04, 1.), (.052, z0+.05, 1.), (.078, z0+.13, 1.), (.052, z0+.23, 1.), (.004, z0+.30, 1.)], FIRE, n=L3(12, 8, 6))
    flame(mb, R, 0, 0, z0+.08, .20, .045)
    n = L3(20, 12, 8)
    for i in range(n):
        a = 6.2832*i/n
        tl_cord(mb, [Vector((rr(t)*math.cos(a), rr(t)*math.sin(a), z0+.02+t*H)) for t in (0, .2, .4, .6, .8, 1.)], .0075, R.choice(('#8C5A2C', '#A26C34', '#7A4C26')))
    for k in range(L3(11, 7, 4)):
        t = (k+.5)/L3(11, 7, 4); m = L3(40, 20, 10); ph = k % 2
        if .38 < t < .66 and C.lod == 0 and k % 2: continue
        tl_cord(mb, [Vector(((rr(t)+.0065*math.cos(n/2*6.2832*j/m+ph*math.pi))*math.cos(6.2832*j/m), (rr(t)+.0065*math.cos(n/2*6.2832*j/m+ph*math.pi))*math.sin(6.2832*j/m), z0+.02+t*H)) for j in range(m+1)], .006, R.choice(('#B07A3C', '#96622E', '#8C6A38')))
    for i in range(4):
        a = 6.2832*(i+.5)/4
        tl_shaft(mb, R, (.172*math.cos(a), .172*math.sin(a), z0+.01), (.148*math.cos(a), .148*math.sin(a), z0+H+.04), .011, .010, TL_DARK)
    for zz, r in ((z0+.035, .170), (z0+H+.015, .150)): ring_cord(mb, 0, 0, zz, r, .013, TL_ROPE)
    # cappello di paglia: cono pieno e due giri di steli che sporgono
    top = z0+H
    with tint(mb, '#A8883E'): lathe(mb, [(.004, top+.015, .45), (.215, top+.01, .7), (.150, top+.08, 1.), (.075, top+.17, .95), (.004, top+.185, .8)], THATCH, n=L3(22, 13, 8), rep=3)
    for k, (r0, z_0, r1, z_1, num) in enumerate(((.09, top+.135, .245, top-.015, 110), (.065, top+.175, .175, top+.075, 70))):
        for i in range(L3(num, num//3, num//8)):
            a = 6.2832*i/L3(num, num//3, num//8)+R.uniform(-.06, .06); j = R.uniform(-.018, .022)
            with tint(mb, R.choice(TL_STRAW)):
                log(mb, R, (r0*math.cos(a), r0*math.sin(a), z_0), ((r1+j)*math.cos(a+.04), (r1+j)*math.sin(a+.04), z_1+R.uniform(-.02, .012)), .0075*L3(1, 1.8, 3), .003*L3(1, 1.8, 3), wob=.02, seg=1)
    with tint(mb, TL_PALE): lathe(mb, [(.004, top+.155, .5), (.082, top+.16, .8), (.088, top+.19, 1.05), (.078, top+.215, 1.), (.004, top+.222, 1.15)], CLEAN, n=L3(16, 10, 7))
    ring_cord(mb, 0, 0, top+.165, .086, .009, TL_ROPE)
    tl_cord(mb, [Vector((.052*math.cos(a), 0, top+.265+.052*math.sin(a))) for a in (6.2832*j/L3(20, 12, 8) for j in range(L3(21, 13, 9)))], .012, TL_DARK)
    tl_lash(mb, (0, 0, top+.21), (0, 0, top+.235), .016, 3, th=.006)
    for i in range(L3(9, 5, 2)):
        a = R.uniform(0, 6.28); q = R.uniform(.20, .30); x, y = q*math.cos(a), q*math.sin(a)*.9
        moss(mb, R, (x, y, .15-.11*(q/.33)**2), R.uniform(.05, .09), R.choice(SMUSCHIO), .36, .03)
    tufts(mb, R, [(-.33, .08), (.32, .12), (.1, .33)], .6)
    return mb, [((-.30, -.28, -.2), (.30, .28, .60))]


# ---------- 6. paletto d'ormeggio e cima

def marsh_kit_mooring(R):
    """Paletto d'ormeggio piantato di sbieco, con la cima legata e adugliata ai piedi."""
    mb = MB()
    a, b = Vector((.16, .05, -.22)), Vector((-.17, -.03, .66))
    d = (b-a).normalized()
    with tint(mb, '#6E5230'): log(mb, R, a, b, .072, .062, wob=.14, seg=5)
    limb(mb, R, [b-d*.005, b+d*.09, b+d*.19], lambda t: lerp(.060, .004, t), '#B8945E', 7, .1, .08, 0, 1.)
    s_ = d.cross(Vector((0, 1, 0))).normalized()
    for k, (t, sg) in enumerate(((.30, 1), (.52, -1))):                                 # spacchi e un nodo sul legno
        p = a.lerp(b, t)+s_*sg*.02+Vector((0, -.068, 0))
        tl_cord(mb, [p-d*.09, p+s_*.006, p+d*.07], .004, '#3A2A18')
    for t, turns in ((.66, 4), (.55, 2)):
        tl_lash(mb, a.lerp(b, t), a.lerp(b, t+.10), .083, turns, '#B8964E', .019)
    knot = a.lerp(b, .70)+Vector((-.02, -.085, 0))
    with tint(mb, '#A8884A'): boulder(mb, R, tuple(knot-Vector((0, 0, .04))), (.085, .07, .085), rough=.12)
    tl_loop(mb, [knot, knot+Vector((.06, -.04, -.05)), knot+Vector((.03, -.02, -.10)), knot+Vector((-.05, .0, -.04)), knot+Vector((0, -.02, .02))], .018, '#B8964E')
    tl_loop(mb, [knot, knot+Vector((-.10, -.08, -.14)), Vector((-.30, -.22, .20)), Vector((-.36, -.20, .045)), Vector((-.18, -.34, .03)), Vector((.08, -.36, .03))], .020, '#B8964E')
    tl_coil(mb, R, .07, -.02, .024, .36, 4, .022, '#B8964E', .28, .022)
    tl_coil(mb, R, .12, -.04, .070, .27, 2, .022, '#A8884A', .22, .022)
    end = [Vector((.08, -.36, .03)), Vector((.36, -.34, .028)), Vector((.50, -.20, .026)), Vector((.46, -.40, .024)), Vector((.30, -.46, .022))]
    tl_loop(mb, end, .020, '#B8964E')
    tl_lash(mb, end[-1]+Vector((.05, .012, 0)), end[-1]+Vector((.01, 0, 0)), .024, 4, TL_DARK, .007)
    for i in range(L3(9, 5, 2)):
        with tint(mb, TL_STRAW[i % 4]): log(mb, R, end[-1], end[-1]+Vector((-R.uniform(.04, .09), R.uniform(-.05, .02), -.015)), .006, .002, wob=.02, seg=1)
    tl_dirt(mb, R, .14, .05, .16, .13, 18)
    tufts(mb, R, [(.16, .10), (-.44, .10), (.40, .24)], .55)
    return mb, [((-.22, -.14, -.2), (.22, .14, .66))]


# ---------- 7. tavole da fango e sassola

def tl_mudboard(mb, R, x, y, rz):
    with put(mb, x, y, .012, rz):
        L_, W = .50, .19
        for k, yy in enumerate((-1, 0, 1)):                                              # tre doghe dagli angoli arrotondati
            yc = yy*W/3; hw = W/6-.004
            ext = L_/2-(.035 if yy else 0)
            xs = (-ext, -ext+.03, -ext*.4, ext*.3, ext-.03, ext)
            sh = (.55, 1., 1., 1., 1., .55)
            tl_strip(mb, [(q, yc+hw*(s if yy >= 0 else 1), R.uniform(-.001, .001)) for q, s in zip(xs, sh)], [(q, yc-hw*(s if yy <= 0 else 1), 0) for q, s in zip(xs, sh)], .030, ('#7A5A34', '#8A683E', '#6E5030')[k])
        for xx in (-.155, .155):                                                         # traverse chiodate
            board(mb, R, (xx, 0, .030), (.042, W+.015, .026), '#5E4428')
            for yy in (-.065, .0, .065): tl_rivet(mb, (xx, yy-.006, .044), .008)
        # cinghia di cuoio ad arco, con fibbia e coda
        m = L3(14, 9, 5)
        arc = [Vector((.02+.025*math.sin(math.pi*i/m), -(W/2+.012)*math.cos(math.pi*i/m), .012+.095*math.sin(math.pi*i/m)**.7)) for i in range(m+1)]
        tl_strip(mb, [p+Vector((-.026, 0, 0)) for p in arc], [p+Vector((.026, 0, 0)) for p in arc], .010, TL_LEATHER, up=(0, 0, 1))
        for sg in (-.019, .019): tl_cord(mb, [p+Vector((sg, 0, .007)) for p in arc], .0026, '#B89060')
        top = arc[int(m*.30)]+Vector((0, 0, .012))
        tl_cord(mb, [top+Vector(p) for p in ((-.032, -.022, 0), (.032, -.022, 0), (.032, .022, .006), (-.032, .022, .006), (-.032, -.022, 0))], .0065, '#B08A44')
        tl_cord(mb, [top+Vector((0, -.022, .004)), top+Vector((0, .024, .010))], .004, '#D2B06A')
        tl_strip(mb, [(-.006, -W/2-.012, .012), (-.05, -W/2-.05, .000), (-.11, -W/2-.055, -.004)], [(.040, -W/2-.012, .012), (-.02, -W/2-.075, .000), (-.11, -W/2-.095, -.004)], .007, '#7A4A30')
        for i in range(L3(7, 4, 2)):
            moss(mb, R, (R.uniform(-.23, .23), R.choice((-1, 1))*R.uniform(.075, .10), .016), R.uniform(.010, .018), R.choice(SMUSCHIO), .30, .0, .4)


def tl_scoop(mb, R, x, y, rz):
    """Sassola: conca scavata in un pezzo solo, col manico e il cordino."""
    with put(mb, x, y, 0, rz):
        n, m = L3(12, 8, 5), L3(12, 8, 5)

        def surf(u, v, inner):
            t = u; ang = math.pi*(2*v-1)/2                                               # u: dalla bocca al manico; v: da un bordo all'altro
            w = lerp(.105, .085, t)*(1 if t < .75 else 1-((t-.75)/.25)**2*.55)
            dp = .085*min(1, .35+t*2.2)*(1 if t < .75 else 1-((t-.75)/.25)*.35)
            q = (.020 if inner else 0.)
            return Vector((lerp(-.20, .12, t)-(q if t > .9 else 0), (w-q)*math.sin(ang), .10-(dp-q)*math.cos(ang)**.7))

        for inner, col in ((False, '#6E5030'), (True, '#4E3822')):
            for i in range(n):
                for j in range(m):
                    P_ = [surf(i/n, j/m, inner), surf((i+1)/n, j/m, inner), surf((i+1)/n, (j+1)/m, inner), surf(i/n, (j+1)/m, inner)]
                    mid = sum(P_, Vector())/4; axis = Vector((mid.x, 0, .10))
                    tl_quad_out(mb, P_, axis if not inner else mid*2-axis, col, .85+.15*((i+j) % 2) if not inner else .9)
        for j in (0, m):
            for i in range(n):
                P_ = [surf(i/n, j/m, False), surf((i+1)/n, j/m, False), surf((i+1)/n, j/m, True), surf(i/n, j/m, True)]
                tl_quad_out(mb, P_, (P_[0].x, 0, -.3), '#A07C50', 1.)
        for u, sg in ((0., -1), (1., 1)):                                                # bordo della bocca e dorso
            for j in range(m):
                P_ = [surf(u, j/m, False), surf(u, (j+1)/m, False), surf(u, (j+1)/m, True), surf(u, j/m, True)]
                tl_quad_out(mb, P_, (P_[0].x-sg*.3, 0, .06), '#A07C50' if sg < 0 else '#6E5030', 1.)
        for j in (0, m): tl_cord(mb, [surf(i/n, j/m, False).lerp(surf(i/n, j/m, True), .5)+Vector((0, 0, .003)) for i in range(n+1)], .007, '#8A6A42')
        limb(mb, R, [(.095, 0, .075), (.17, 0, .082), (.27, 0, .090), (.35, 0, .086)], lambda t: .026-.006*math.sin(math.pi*t)+.006*t*t, '#6E5030', 9, .1, .05, 0, 6.)
        tl_lash(mb, (.30, 0, .088), (.33, 0, .087), .029, 4, th=.006)
        tl_loop(mb, [(.32, -.01, .085), (.39, -.04, .05), (.42, -.09, .012), (.37, -.11, .010), (.34, -.05, .03), (.32, .0, .072)], .0085)
        tl_dirt(mb, R, -.08, 0, .06, .03, 5)


def marsh_kit_mudshoes(R):
    """Le tavole da fango con le cinghie di cuoio e la sassola per svuotare la barca."""
    mb = MB()
    tl_mudboard(mb, R, -.27, .10, 24)
    tl_mudboard(mb, R, -.02, -.17, 14)
    tl_scoop(mb, R, .46, .10, 28)
    tl_dirt(mb, R, -.45, -.16, .14, .09, 16)
    tl_dirt(mb, R, .12, .14, .10, .08, 10)
    for x, y in ((-.55, .02), (.25, -.30), (.10, .28)):
        moss(mb, R, (x, y, .004), R.uniform(.025, .04), R.choice(SMUSCHIO), .25, .0, .4)
    tufts(mb, R, [(-.55, .22), (.22, .30), (.62, -.10)], .42)
    return mb, []


DET_STRUMENTI = {f.__name__: f for f in (marsh_kit_spears, marsh_kit_peat, marsh_kit_reedcut, marsh_kit_netmend, marsh_kit_lantern, marsh_kit_mooring, marsh_kit_mudshoes)}
