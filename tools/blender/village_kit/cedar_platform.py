# Pezzi forest_* dei nuclei a ovest (tavole estensione e dettagli).
# Piattaforma sugli alberi (tavola estensione 3, a destra). Prefisso tp_ per le funzioni di supporto.
TP_Z, TP_RI, TP_RO = 4.5, 1.06, 2.5
TP_ANG = (180, 214, 250, 290, 326, 360)          # vertici del bordo esterno: il lato davanti (250-290) e' dritto


def tp_pol(a, r, z):
    a = math.radians(a)
    return Vector((math.cos(a)*r, math.sin(a)*r, z))


def tp_edge_y(x):
    """Quota y del bordo esterno (poligono) alla ascissa x."""
    P_ = [tp_pol(a, TP_RO, 0) for a in TP_ANG]
    for a, b in zip(P_, P_[1:]):
        if a.x-1e-6 <= x <= b.x+1e-6:
            return lerp(a.y, b.y, (x-a.x)/max(1e-6, b.x-a.x))
    return 0.


def tp_lash(mb, p, r, k=2):
    if C.lod == 0:                               # fascia a spire: molto piu' leggera delle corde ritorte
        z, h = p[2], .03*k
        with tint(mb, '#A07A46'):
            lathe(mb, [(r, z-h, .7), (r+.017, z-h*.55, 1.1), (r+.004, z, .5), (r+.017, z+h*.55, 1.1), (r, z+h, .7)], PLASTER, (p[0], p[1], 0), n=6)


def tp_rope(mb, a, b, s, r=.022):
    if C.lod < 2:
        cord(mb, sag(a, b, s), r, CC_ROPE)
    else:
        cc_beam(mb, random.Random(1), a, b, r, CC_ROPE, seg=1, ends=(0, 0))


def tp_crate(mb, R, x, y, z, s, h, rz):
    with put(mb, x, y, z, rz):
        with tint(mb, R.choice(('#9A5A30', '#87491F', '#A86A38'))):
            crate(mb, R, s, h)
        with tint(mb, CC_DARK):
            for sx in (-1, 1):
                for sy in ((-1, 1) if C.lod < 2 else ()):
                    plank(mb, R, (sx*s*.5, sy*s*.5, h*.5), (.055, .055, h+.02), long=2)
            if C.lod < 2:
                for sy in (-1, 1):
                    log(mb, R, (-s*.46, sy*(s*.5+.025), h*.08), (s*.46, sy*(s*.5+.025), h*.9), .022, wob=.05, seg=1)
        with tint(mb, '#B07A44'):
            plank(mb, R, (0, 0, h+.012), (s+.05, s+.05, .035))


def tp_lantern_post(mb, R, a):
    """Palo alto del parapetto con braccio e lanterna appesa verso l'esterno."""
    p = tp_pol(a, TP_RO-.08, TP_Z)
    d = Vector((p.x, p.y, 0)).normalized()
    cc_beam(mb, R, p+Vector((0, 0, -.35)), p+Vector((0, 0, 1.95)), .075, CC_WOOD, seg=1)
    q = p+d*.42+Vector((0, 0, 1.82))
    cc_beam(mb, R, p+Vector((0, 0, 1.82)), q+d*.06, .04, CC_DARK, seg=1)
    cc_beam(mb, R, p+Vector((0, 0, 1.45)), p+d*.30+Vector((0, 0, 1.80)), .028, CC_DARK, seg=1)
    lantern(mb, R, q.x, q.y, q.z-.19)
    HANG.pop()                                   # il braccio c'e' gia': niente appoggio cercato dal kit
    tp_lash(mb, p+Vector((0, 0, 1.82)), .085, 3)


def forest_tree_platform(R):
    """Mezza piattaforma di assi attorno a un cedro: puntoni, parapetto di corde, casse, botti, lanterne e scala a pioli."""
    mb = MB()
    Z = TP_Z
    # assi del piano, parallele a Y, dal bordo del poligono al fusto
    n = L3(19, 16, 8)
    w = 2*TP_RO/n
    for i in range(n):
        x = -TP_RO+w*(i+.5)
        xin = max(0., abs(x)-w/2)
        y1 = -math.sqrt(TP_RI**2-xin**2) if xin < TP_RI else .02+R.uniform(-.03, .05)
        y0 = min(tp_edge_y(x-w*.3), tp_edge_y(x+w*.3))-R.uniform(.02, .11)
        if y1-y0 < .12:
            continue
        with tint(mb, R.choice(('#8A4A26', '#9A5A30', '#7C4022', '#A8683A'))):
            plank(mb, R, (x, (y0+y1)/2, Z-.035+R.uniform(-.008, .008)), (w-.018, y1-y0, .07), long=1)
    # travi di bordo, mensole a raggiera e puntoni sul fusto
    V = [tp_pol(a, TP_RO-.10, Z-.15) for a in TP_ANG]
    for a, b in zip(V, V[1:]):
        d = (b-a).normalized()*.10
        cc_beam(mb, R, a-d, b+d, .085, CC_DARK, seg=1)
    for a, b in zip(TP_ANG, TP_ANG[1:]):
        cc_beam(mb, R, tp_pol(a, TP_RI+.02, Z-.20), tp_pol(b, TP_RI+.02, Z-.20), .08, CC_DARK, seg=1)
    for a in (182, 214, 250, 290, 326, 358):
        o = tp_pol(a, TP_RO+.06, Z-.27)
        cc_beam(mb, R, tp_pol(a, .86, Z-.27), o, .09, CC_WOOD, seg=1)
        foot, head = tp_pol(a, .90, 2.85), tp_pol(a, 2.02, Z-.33)
        cc_beam(mb, R, foot, head, .085, CC_WOOD, seg=1)
        cc_beam(mb, R, tp_pol(a, 1.02, 2.62), tp_pol(a, 1.02, Z-.30), .07, CC_DARK, seg=1)   # ritto contro il tronco
        if C.lod == 0:
            tp_lash(mb, tp_pol(a, 1.03, 2.95), .10, 3)
            with tint(mb, CC_IRON):
                for p in (head, foot):
                    lathe(mb, [(0, 0, .8), (.035, .01, 1.1), (0, .03, .9)], PLASTER, tuple(p+tp_pol(a, .085, 0)), n=6)
    if C.lod < 2:                                # corda che lega i ritti al fusto
        for z in (2.78, Z-.45):
            pts = [tp_pol(a, 1.07, z+.02*math.sin(a)) for a in range(176, 365, L3(14, 24, 36))]
            cord(mb, pts, .016, CC_ROPE)
    # parapetto: paletti legati e due corde; varco davanti per la scala
    ends = [[tp_pol(180, TP_RI+.12, Z), tp_pol(180, TP_RO-.10, Z)], [tp_pol(360, TP_RO-.10, Z), tp_pol(360, TP_RI+.12, Z)]]
    R_ = TP_RO-.10
    gl, gr = Vector((-.44, -(R_*math.sin(math.radians(70))), Z)), Vector((.44, -(R_*math.sin(math.radians(70))), Z))
    runs = [ends[0], [tp_pol(180, R_, Z), tp_pol(197, R_*.965, Z), tp_pol(214, R_, Z), tp_pol(232, R_*.955, Z), tp_pol(250, R_, Z), gl],
            [gr, tp_pol(290, R_, Z), tp_pol(308, R_*.955, Z), tp_pol(326, R_, Z)], ends[1]]                                       # fra 326 e 360 il varco della passerella
    done = []
    for run in runs:
        for p in run:
            if any((p-q).length < .1 for q in done):
                continue
            done.append(p)
            h = R.uniform(1.02, 1.12) if abs(p.x) > .5 else 1.22
            cc_beam(mb, R, p+Vector((0, 0, -.22)), p+Vector((R.uniform(-.025, .025), R.uniform(-.025, .025), h)), .055, R.choice((CC_WOOD, '#7E4626', '#A05C30')), seg=1)
            tp_lash(mb, p+Vector((0, 0, .98)), .062, 3)
            if abs(p.x) > 1.9:
                tp_lash(mb, p+Vector((0, 0, .54)), .062, 2)
        for a, b in zip(run, run[1:]):
            tp_rope(mb, a+Vector((0, 0, .99)), b+Vector((0, 0, .99)), .06, .016)
            if C.lod < 2:
                tp_rope(mb, a+Vector((0, 0, .55)), b+Vector((0, 0, .55)), .09, .016)
            if C.lod == 0:                       # legatura incrociata a meta' campata
                m = a.lerp(b, .5)
                cord(mb, [m+Vector((0, 0, .93)), m+Vector((0, 0, .03))], .012, CC_ROPE)
    tp_lantern_post(mb, R, 214)
    tp_lantern_post(mb, R, 326)
    # scala a pioli da terra
    top, foot = Vector((0, -2.42, Z)), Vector((0, -3.48, 0))
    d = (top-foot).normalized()
    a0, a1 = foot-d*.08, top+d*.95
    for sg in (-1, 1):
        o = Vector((sg*.33, 0, 0))
        cc_beam(mb, R, a0+o*1.08, a1+o*.92, .062, CC_WOOD, seg=L3(3, 2, 1))
    k = 15
    for i in range(1, k):
        p = foot.lerp(top, i/k)+Vector((0, -.015, 0))
        with tint(mb, R.choice(('#A86A38', '#8E5230', '#B87840'))):
            log(mb, R, p+Vector((-.41, 0, R.uniform(-.012, .012))), p+Vector((.41, 0, R.uniform(-.012, .012))), .038, wob=.08, seg=1)
        if C.lod == 0:
            for sg in (-1, 1):
                q = p+Vector((sg*.33, 0, 0))
                cord(mb, [q+Vector((-.06, -.06, -.05)), q+Vector((0, -.08, 0)), q+Vector((.06, -.06, .05))], .014, CC_ROPE)
    for x in (-.4,):
        cc_stone(mb, R, (x, -3.5, .04), (.26, .24, .16), R.uniform(0, 90))
    for x in (-.45, .45):                        # ciuffi al piede della scala
        for _ in range(L3(9, 5, 2)):
            blade(mb, R, (x+R.gauss(0, .09), -3.48+R.gauss(0, .09), -.02), R.uniform(.12, .26), L3(.022, .045, .1), R.uniform(.3, .9), R.uniform(0, 6.28), R.choice((0, 1, 3)), .7)
    # carico sul piano
    tp_crate(mb, R, -1.62, -.42, Z, .56, .44, 8)
    tp_crate(mb, R, -1.58, -.40, Z+.47, .38, .30, -18)
    tp_crate(mb, R, -1.20, -1.30, Z, .44, .34, 34)
    cc_keg(mb, R, -.98, -2.02, Z, .20, .46)
    if C.lod < 2:
        for k_ in range(3):                      # rotolo di corda
            pts = [Vector((-.62+math.cos(t)*(.24-k_*.035), -1.62+math.sin(t)*(.24-k_*.035), Z+.03+k_*.038)) for t in (6.283*j/L3(16, 8, 6) for j in range(L3(17, 9, 7)))]
            cord(mb, pts, .016, CC_ROPE)
        cp_moss(mb, R, [tp_pol(a, TP_RO-.03, Z-.10) for a in (205, 301)], .10)
    # piano calpestabile a fasce, casse, corde del parapetto
    tp_ = lambda a, r=TP_RO-.10: (math.cos(math.radians(a))*r, math.sin(math.radians(a))*r)
    floor = [((-2.5, -.45, Z-.2), (2.5, .02, Z)), ((-2.35, -.95, Z-.2), (2.35, -.45, Z)), ((-2.1, -1.45, Z-.2), (2.1, -.95, Z)), ((-1.55, -1.95, Z-.2), (1.55, -1.45, Z)), ((-.95, -2.4, Z-.2), (.95, -1.95, Z))]
    def wall(p, q):
        """Lastra verticale fra due paletti: il parapetto ferma, non si attraversa."""
        d = Vector((q[1]-p[1], p[0]-q[0])).normalized()*.05; c = [(p[0]-d.x, p[1]-d.y), (q[0]-d.x, q[1]-d.y), (q[0]+d.x, q[1]+d.y), (p[0]+d.x, p[1]+d.y)]
        return ('mesh', [(*v, Z) for v in c]+[(*v, Z+1.) for v in c], [(3, 2, 1, 0), (4, 5, 6, 7)]+[(i, (i+1) % 4, 4+(i+1) % 4, 4+i) for i in range(4)])
    rails = [wall(tp_(a), tp_(b)) for a, b in ((180, 214), (214, 250), (290, 326))]
    return mb, floor+rails+[((-1.92, -.72, Z), (-1.30, -.12, Z+.8)), ((-1.45, -1.52, Z), (-.95, -1.08, Z+.34))]


PLATFORM = {'forest_tree_platform': forest_tree_platform}
BARE.update(PLATFORM)                            # sta in alto attorno a un tronco: niente erba ai piedi
