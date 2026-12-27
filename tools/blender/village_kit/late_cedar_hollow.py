# Cedar Deep, la conca nascosta della tavola 115: radici che fanno arco sulla grotta, tettoia della sorgente, muretto con la fune.
# Il dosso di roccia e la grotta li scolpisce design/levels/cedar-deep/gen_hollow.py: la forma `_ho_mound` e' la stessa di li'.
# Usa gli attrezzi _cl_ di late_cedar_gate.py. La corteccia di forest_root_grotto e' quella dei cedri giganti (bark_of_cedar_places.py).
HO_WOOD, HO_BEAM = ('#A9764C', '#9A6840', '#B78456', '#8C5E3A'), '#9A6440'


def _ho_mound(x, y):
    """Altezza del dosso in coordinate proprie: x est, y nord, quota 0 = suolo della conca."""
    side = abs(x)/(6.0+.5*math.sin(y*.7)+.35*math.sin(y*1.9+1)); front = max(6.6-y, 0)/(7.4+.45*math.sin(x*.9+.6)); rho = min(1, math.hypot(side, front)); return 8.0*math.sqrt(max(0, 1-rho**3))


def _ho_skin(x, y, up):
    """Punto sulla pelle del dosso, staccato di `up` lungo la perpendicolare."""
    e = .08; z = _ho_mound(x, y); dx, dy = (_ho_mound(x+e, y)-_ho_mound(x-e, y))/(2*e), (_ho_mound(x, y+e)-_ho_mound(x, y-e))/(2*e); return Vector((x, y, z))+Vector((-dx, -dy, 1)).normalized()*up


def _ho_roots_only():
    """Nella grotta nessuna membra e' un fusto: radici con la punta tonda, come nella polla (cd_add). bark_add nasce dopo questo file, percio' si avvolge qui."""
    global bark_add
    if getattr(bark_add, "grotto", False): return
    plain = bark_add
    def bark_add(mb, v, lod): return cd_add(mb, v, lod) if v == "forest_root_grotto" and LIMBS_ else plain(mb, v, lod)
    bark_add.grotto = True


def forest_root_grotto(R):
    """Le radici del cedro che scavalcano il dosso e fanno arco sulla bocca della grotta; tre gradini di pietra, barbe di radici e muschio."""
    _ho_roots_only(); mb = MB(); S = _ho_skin
    # scheletro: (punti sulla pelle, raggio, raggio in punta); gli ultimi punti entrano nel suolo
    big = [([(-1.1, 11.6), (-1.5, 8.6), (-2.2, 5.4), (-3.0, 2.6)], [(-3.35, -.55, 3.3), (-3.25, -1.55, 1.5), (-3.9, -2.5, .10), (-4.7, -3.9, -.7)], .78, .30),
           ([(1.3, 11.4), (1.9, 8.2), (2.7, 5.2), (3.3, 2.5)], [(3.45, -.45, 3.2), (3.35, -1.50, 1.4), (3.9, -2.4, .10), (4.9, -3.6, -.7)], .74, .28),
           ([(.1, 11.4), (.3, 8.0), (-.1, 4.6), (-.5, 1.6)], [(-1.3, -1.05, 5.1), (-2.35, -1.60, 3.7), (-2.75, -1.75, 1.7), (-2.6, -2.35, -.4)], .60, .24),
           ([(.6, 10.8), (1.0, 7.2), (1.1, 3.8), (.9, 1.5)], [(1.4, -1.10, 4.9), (2.25, -1.60, 3.5), (2.70, -1.75, 1.6), (2.65, -2.45, -.4)], .56, .22),
           ([(-2.0, 11.0), (-3.6, 8.4), (-4.9, 6.0)], [(-5.9, 3.6, 3.0), (-6.5, 1.6, .7), (-7.3, -.3, -.6)], .58, .22),
           ([(2.4, 10.8), (4.1, 8.0), (5.2, 5.6)], [(6.1, 3.2, 2.8), (6.7, 1.2, .6), (7.6, -.6, -.6)], .56, .22)]
    for i, (top, low, r0, r1) in enumerate(big):
        W_ = random.Random(710+i); P = [S(x, y, .55*r0+.30) for x, y in top]+[Vector(p) for p in low]; root(mb, W_, P, r0, r1, w=.42)
    # arco basso sopra la bocca: due radici che si intrecciano da un piede all'altro
    root(mb, random.Random(721), [Vector(p) for p in ((-2.75, -1.95, 2.0), (-1.75, -1.75, 3.45), (-.35, -1.70, 3.95), (1.15, -1.70, 3.80), (2.35, -1.80, 2.75), (2.85, -2.1, 1.1))], .34, .24, w=.5)
    root(mb, random.Random(722), [Vector(p) for p in ((2.6, -1.6, 3.6), (1.2, -1.45, 4.35), (-.3, -1.40, 4.50), (-1.9, -1.55, 4.0), (-3.0, -1.7, 2.6))], .26, .18, w=.5)
    small = [((-3.2, -.9, 3.0), (-4.5, -.4, 2.2), (-5.3, -.9, .9), (-5.9, -1.9, -.5)), ((3.3, -.9, 2.9), (4.6, -.3, 2.1), (5.4, -.7, .8), (6.1, -1.7, -.5)), ((-1.2, -1.2, 5.0), (-.6, -1.5, 4.3), (-.45, -1.75, 3.4), (-.75, -1.9, 2.75)),
             ((1.3, -1.3, 4.6), (1.0, -1.65, 3.9), (1.35, -1.85, 3.1), (1.2, -1.9, 2.6)), ((-3.6, -2.2, .7), (-3.0, -3.0, .35), (-2.7, -3.9, .02), (-2.4, -4.6, -.4)), ((3.7, -2.2, .7), (3.2, -3.1, .30), (3.1, -4.0, .0), (2.7, -4.9, -.4)),
             ((-3.4, 1.8, 6.2), (-4.4, 1.0, 5.0), (-5.0, .3, 3.2), (-5.2, -.4, 1.2)), ((3.6, 1.8, 6.1), (4.5, 1.1, 4.9), (5.1, .3, 3.1), (5.4, -.4, 1.1)), ((-.8, 3.4, 7.6), (-2.0, 1.4, 6.5), (-2.6, -.3, 5.2), (-3.2, -.9, 3.9)), ((1.0, 3.6, 7.6), (2.2, 1.6, 6.4), (2.7, -.2, 5.0), (3.2, -.9, 3.6))]
    for i, p in enumerate(small): root(mb, random.Random(730+i), [Vector(q) for q in p], .19 if i in (2, 3) else .26, .06 if i in (2, 3) else .10, w=.6)
    for i in range(L3(22, 12, 5)):                                                                   # barbe sottili che pendono dall'arco: ai lati lunghe, in mezzo corte per passare
        W_ = random.Random(760+i); x = lerp(-2.2, 2.2, (i+W_.random())/L3(22, 12, 5)); L = lerp(.35, 1.5, (abs(x)/2.2)**1.6)*W_.uniform(.7, 1.1); z = 3.95-.42*(x/1.2)**2*.5; y = -1.70+W_.uniform(-.12, .16)
        with tint(mb, W_.choice(('#8A5A40', '#6E4632', '#A06A48'))): cord(mb, [Vector((x, y, z)), Vector((x+W_.uniform(-.06, .06), y+W_.uniform(-.05, .05), z-L*.5)), Vector((x+W_.uniform(-.10, .10), y, z-L))], .016, '#7A4E38')
    for i, (y, z, w) in enumerate(((.55, .06, 3.0), (1.25, .24, 3.1), (1.95, .42, 3.3))):            # tre gradini di lastre fino alla stanza
        W_ = random.Random(780+i); n = 3; x = -w/2
        for k in range(n):
            q = w/n*W_.uniform(.88, 1.1)
            with tint(mb, W_.choice(('#7F7A86', '#6E6A78', '#8E8892'))): chunk(mb, W_, (x+q/2, y+W_.uniform(-.05, .05), z-.02), (q*.98, .86, .26), False)
            x += w/n
    W_ = random.Random(790)
    for top, low, r0, r1 in big:                                                                     # muschio sulla schiena delle radici
        P = [S(x, y, 1.02*r0+.36) for x, y in top]
        for _ in range(L3(9, 6, 3)): t = W_.random()*(len(P)-1); k = min(int(t), len(P)-2); p = P[k].lerp(P[k+1], t-k); cushion(mb, W_, p+Vector((W_.uniform(-.2, .2), 0, .02)), W_.uniform(.20, .46), W_.choice(('#5F7A34', '#6E8A3C', '#4F6A2E', '#8A9A48')))
    for i in range(L3(34, 18, 6)): x, y = W_.uniform(-4.4, 4.4), W_.uniform(.8, 9.5); cushion(mb, W_, S(x, y, .30), W_.uniform(.3, .7), W_.choice(('#5F7A34', '#6E8A3C', '#4F6A2E')))
    for x, y, s in ((-3.9, 1.2, .8), (3.8, 1.0, .75), (-1.0, 2.4, .7), (1.7, 3.2, .75), (-5.6, -1.6, .8), (5.5, -1.7, .85), (-4.4, -3.4, .6), (4.3, -3.3, .6)): p = S(x, y, .30) if y > 0 else Vector((x, y, -.05)); fern(mb, W_, p.x, p.y, p.z, s, 9)
    for i in range(L3(26, 12, 5)): a = W_.choice((-1, 1)); p = Vector((a*W_.uniform(2.9, 6.4), W_.uniform(-3.4, -1.9), -.03)); blade(mb, W_, tuple(p), W_.uniform(.16, .36), L3(.03, .05, .10), W_.uniform(.3, 1.), W_.uniform(0, 6.28), 2, W_.uniform(.5, .85))
    tufts(mb, W_, [(sg*W_.uniform(3.2, 5.8), W_.uniform(-3.2, -2.0)) for sg in (-1, 1) for _ in range(6)], 1.)
    bx = [((-3.75, -2.6, -.3), (-2.35, -1.3, 3.4)), ((2.35, -2.7, -.3), (3.75, -1.3, 3.2)), ((-4.6, -3.6, -.3), (-3.4, -2.2, .7)), ((3.5, -3.4, -.3), (4.8, -2.1, .7))]
    bx += [((-1.8, -.05, -.3), (1.8, 2.45, .54), 0., .54)]                                            # i tre gradini si salgono come una rampa
    return mb, bx


def forest_spring_shelter(R):
    """La tettoia della sorgente (tavola 115): quattro pali, tetto di scandole insellato e muschiato, zoccolo di pietra con panca, secchi e bilanciere, erbe ad asciugare, lanterna. Aperta su tre lati, fronte -Y."""
    mb = MB(); X, Y, F = 2.15, 1.45, .30; W_ = _cl_sub(R)
    for i, (x, y, rz, w, z0) in enumerate(((-X-.35, -Y-.30, 0, 2*X+.70, -.7), (X+.35, -Y-.30, 90, 2*Y+.60, -.7), (-X-.35, Y+.30, -90, 2*Y+.60, -.7), (X+.35, Y+.30, 180, 2*X+.70, -.7))):
        with put(mb, x, y, 0, rz): _gh_stones(mb, 510+i, w, z0, F-.03, .12, ('#8A8494', '#7A7686', '#9A94A0', '#6E6A7A'))
    for i in range(5):                                                                               # lastricato
        for j in range(4):
            q = random.Random(530+7*i+j); w, d = (2*X+.62)/5, (2*Y+.52)/4
            with tint(mb, q.choice(('#8A8494', '#7E7888', '#9A94A0'))): chunk(mb, q, (-X-.31+w*(i+.5), -Y-.26+d*(j+.5), F-.06), (w*1.02, d*1.02, .15), False, False)
    with put(mb, 0, Y+.02, 0): _gh_stones(mb, 520, X-.2, F-.02, F+.78, .16, ('#8A8494', '#7A7686', '#9A94A0'))
    with put(mb, X-.2, Y+.30, 0, 180): _gh_stones(mb, 521, X-.2, F-.02, F+.78, .10, ('#8A8494', '#7A7686', '#9A94A0'))
    for i in range(4):
        q = random.Random(540+i)
        with tint(mb, '#9A94A0'): chunk(mb, q, (.27+.52*i, Y+.17, F+.80), (.54, .50, .14), False, False)
    moss_run(mb, W_, lambda t: Vector((lerp(.1, X-.2, t), Y+.10, F+.86)), 9, (.10, .22))
    P = [(-X, -Y), (X, -Y), (X, Y), (-X, Y)]; H = 2.55
    for i, (x, y) in enumerate(P):
        h = H if y < 0 else H+.10
        with tint(mb, HO_BEAM): log(mb, W_, (x, y, F-.15), (x*.98, y, h), .19, .15, wob=.17)
        wrap(mb, x*.985, y, F+1.62, .18, 3)
        with tint(mb, HO_BEAM):
            _gh_curve_brace(mb, W_, (x*.985, y, 1.75), (x*.985-math.copysign(.72, x), y, h-.05), .075); _gh_curve_brace(mb, W_, (x*.985, y, 1.80), (x*.985, y-math.copysign(.62, y), h-.02), .07)
    with tint(mb, HO_BEAM):
        for y in (-Y, Y): log(mb, W_, (-X-.62, y, H+.05), (X+.62, y, H+.02), .15, .14, wob=.12)
        for x in (-X, X): log(mb, W_, (x, -Y-.45, H+.17), (x, Y+.45, H+.20), .13, wob=.12); log(mb, W_, (x, 0, H+.18), (x, 0, 3.82), .10, wob=.10, seg=2); _gh_curve_brace(mb, W_, (x, .85, H+.25), (x, .08, H+.92), .06); _gh_curve_brace(mb, W_, (x, -.85, H+.25), (x, -.08, H+.92), .06)
    f, g = swoop(X+.95, -Y-1.05, 2.42, 0, 4.02, 1.35, .20, .16, .12, .07), None; g = lambda u, v: (lambda p: Vector((-p.x, -p.y, p.z+.004)))(f(u, v))
    global ROOF_CD
    old, ROOF_CD = ROOF_CD, ('#A8663E', '#94563A', '#B4744A', '#86583C', '#7A6A3E', '#A05C38')
    try: curved_roof(mb, _cl_sub(R), f, 5, .30, .075, .62, 1.7, 5); curved_roof(mb, _cl_sub(R), g, 5, .30, .075, .62, 1.7, 5)
    finally: ROOF_CD = old
    horn_ridge(mb, W_, f, .38, .34, .13, HO_BEAM); ridge_moss(mb, W_, f, g, 2*(X+.95), .8)
    # panca, secchi, bilanciere, mestolo, erbe
    with tint(mb, '#B07A4A'): plank(mb, W_, (-.95, Y-.35, F+.46), (2.0, .46, .08)); [log(mb, W_, (x, Y-.35, F-.02), (x, Y-.35, F+.42), .13, .12, wob=.1, seg=1) for x in (-1.7, -.2)]
    for x, y, r in ((1.35, .55, .19), (1.02, .98, .17)): _ho_bucket(mb, W_, x, y, F, r)
    with tint(mb, '#A9764C'): log(mb, W_, (1.92, -.55, F+.02), (1.98, .75, F+1.62), .045, .038, wob=.18, seg=3)
    with put(mb, -1.55, -.35, F): barrel(mb, W_, .33, .82)
    for i in range(L3(9, 7, 4)):                                                                     # mazzi d'erbe alla trave
        x = lerp(-1.6, 1.6, i/8); q = random.Random(560+i); L = q.uniform(.24, .42); cord(mb, [Vector((x, -Y+.02, H-.06)), Vector((x, -Y+.02, H-.22))], .008)
        for k in range(L3(7, 4, 3)): a = q.uniform(0, 6.28); blade(mb, q, (x+.02*math.cos(a), -Y+.02+.02*math.sin(a), H-.20), -L, L3(.035, .05, .09), .35, a, 2, q.uniform(.6, 1.))
    porch_lantern(mb, W_, X+.50, -Y-.02, H-.08, .22, 1.25)
    cord(mb, [Vector((X-.17+.03*math.sin(3*t), -Y-.21, F+1.55-.55*t)) for t in (0, .25, .5, .75, 1.)], .022)
    for x, y in ((-X-.6, -Y-.5), (X+.65, .4), (-X-.6, .8)): fern(mb, W_, x, y, -.05, W_.uniform(.45, .65))
    tufts(mb, W_, [(W_.choice((-1, 1))*(X+.55+W_.uniform(0, .3)), W_.uniform(-Y, Y)) for _ in range(8)]+[(W_.uniform(-X, X), -Y-.55) for _ in range(5)], .9)
    lamplight(mb, 0, [(X+.5, -Y, 1.95)], 1.6, .45)
    bx = [((-X-.45, -Y-.42, -.7), (X+.45, Y+.42, F)), ((.0, Y-.12, F), (X-.1, Y+.34, F+.86)), ((-1.95, Y-.6, F), (.05, Y-.1, F+.5)), ((-1.9, -.7, F), (-1.2, 0., F+.85)), ((-X-1.0, -Y-1.1, 2.75), (X+1.0, Y+1.1, 3.0))]
    return mb, bx+[((x-.18, y-.18, F), (x+.18, y+.18, H)) for x, y in P]


def _ho_bucket(mb, R, x, y, z, r):
    """Secchio a doghe col manico di corda."""
    h = r*1.75; n = L3(14, 9, 6)
    with put(mb, x, y, z, R.uniform(0, 90)):
        with tint(mb, '#B08458'): lathe(mb, [(0, .01, .5), (r*.80, .0, .8), (r, h, 1.), (r*.90, h, 1.05), (r*.74, .06, .5), (0, .06, .45)], W_PAINT[2], n=n)
        for q in (.18, .74): cord(mb, [Vector((r*(.81+.2*q)*math.cos(a), r*(.81+.2*q)*math.sin(a), h*q)) for a in (2*math.pi*i/n for i in range(n+1))], .013, '#4E463E')
        cord(mb, [Vector((r*math.cos(a), 0, h+r*.95*math.sin(a))) for a in (math.pi*i/6 for i in range(7))], .013)


def forest_spring_wall(R):
    """Muretto a secco curvo, col ciglio di zolla e la fune fra i pali: regge il ripiano della tettoia dal lato della conca. Raggio 5 m, 78 gradi; il fuori guarda -Y."""
    mb = MB(); A0, A1, r, H = -129, -51, 5.0, .62; W_ = _cl_sub(R); cy = r
    with put(mb, 0, cy, 0):
        z, k = -.45, 0
        while z < H-.05:
            q = random.Random(600+k); h = q.uniform(.24, .34); h = H-z if H-z-h < .14 else h; a = A0+q.uniform(-2, 2)
            while a < A1:
                w = q.uniform(.34, .72); da = math.degrees(w/r); p = polar(r+q.uniform(-.03, .05), a+da/2, z+h/2)
                with put(mb, p.x, p.y, p.z, a+da/2+90), tint(mb, q.choice(('#6E6A7A', '#7E7888', '#5F5C6C', '#8A8494'))): chunk(mb, q, (0, 0, 0), (w*1.10, .50, h*1.20), False)
                a += da
            z += h; k += 1
        sheet(mb, lambda u, v: polar(r-.06, lerp(A0-1, A1+1, u), lerp(-.5, H-.02, v)), L3(20, 12, 6), 1, S_PAINT[0], (.16, .14, .20))   # fondo scuro fra le pietre
        m = L3(26, 14, 7)                                                                             # zolla sopra: si unisce al ripiano dietro
        sheet(mb, lambda u, v: polar(lerp(r+.18, r-1.1, v), lerp(A0-1, A1+1, u), H+.05+.05*math.sin(u*37)*(1-v)-.10*v*v-.12*(v < .01)), m, 3, S_PAINT[0], lambda u, v: (.44, .52, .24), smooth=True)
        moss_run(mb, W_, lambda t: polar(r+.10, lerp(A0, A1, t), H+.03), 30, (.12, .30))
        P = [polar(r-.28, lerp(A0+3, A1-3, i/4), H) for i in range(5)]; rope_line(mb, W_, P, .16, .030, (.88, .46), True, .095, .4)
        for i in range(8): p = polar(r+.55, lerp(A0, A1, (i+.5)/8), -.08); (fern(mb, W_, p.x, p.y, p.z, W_.uniform(.35, .55)) if i % 3 == 1 else tufts(mb, W_, [(p.x, p.y)], .9))
    n = 7; bx = [((r-1.12, -r*math.sin(math.radians((A1-A0)/n/2))-.04, -.4), (r+.26, r*math.sin(math.radians((A1-A0)/n/2))+.04, H), 'rot', lerp(A0, A1, (i+.5)/n)) for i in range(n)]   # fino al bordo interno della zolla
    return mb, [('mesh', [(x, y+cy, z) for x, y, z in V], F) for V, F in (_ho_solid(b) for b in bx)]


def _ho_solid(b):
    """Una scatola girata come vertici e facce, per poterla spostare."""
    lo, hi, _, deg = b; c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg)); V = [(x*c-y*s, x*s+y*c, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]
    return V, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]


LATE.update(forest_root_grotto=forest_root_grotto, forest_spring_shelter=forest_spring_shelter, forest_spring_wall=forest_spring_wall)
BARE.update(("forest_root_grotto", "forest_spring_shelter", "forest_spring_wall"))
