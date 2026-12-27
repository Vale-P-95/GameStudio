# ---- nuclei a ovest di Cedar Deep, tavole di dettaglio approvate il 24/12
# Angolo dei carbonai (tavola "3 angoli", riquadro in basso a destra; attrezzi dalla tavola "2 strumenti"): tettoia degli attrezzi,
# carriola di schegge, mucchio di carbone col rastrello, tappeto di schegge e cortecce. Prefisso co_ per le funzioni di supporto.
CO_BARK = ('#7A4426', '#8A4E2A', '#6A3A22', '#94552E')
CO_WALL = ('#9A5C34', '#AC6A3C', '#8A5030', '#A26236')
CO_TOOL = '#77726E'
CO_ROOF = ('#9A5830', '#874A28', '#A8663A', '#7A4024')
CO_CHIP = ('#D89A5A', '#B8743C', '#E2AE6A', '#9C5A30', '#7E4022', '#A84E2A')
def co_shard(mb, R, c, l, w, t, rz=0., ry=0., rx=0., col=None, q=1.):
    """Scheggia: scatola storta da 12 triangoli, una testa a sbieco."""
    M = Matrix.Translation(Vector(c)) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Rotation(ry, 4, 'Y') @ Matrix.Rotation(rx, 4, 'X'); k = R.uniform(.55, 1.)
    V = [M @ Vector((sx*l/2*(1 if sx < 0 or sy < 0 else k), sy*w/2*(1 if sx < 0 else .7), sz*t/2)) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    with tint(mb, col or R.choice(CO_CHIP)):
        mb.add(V, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], [uv(PLASTER, .4+.2*(i//4), .4+.2*(i % 2)) for i in range(8)], [q*.75, q*1.05]*4, smooth=False)
def co_tufts(mb, R, spots, k=(8, 4, 2)):
    """Ciuffi d'erba ai piedi (anche al LOD2: il build li pretende)."""
    for x, y in spots:
        for _ in range(L3(*k)): blade(mb, R, (x+R.gauss(0, .06), y+R.gauss(0, .06), -.02), R.uniform(.09, .2), L3(.022, .045, .1), R.uniform(.3, .8), R.uniform(0, 6.28), R.choice((0, 1, 3)), .65)
def co_iron(mb, R, pts, r=.018, col=CO_TOOL):
    with tint(mb, col):
        for a, b in zip(pts, pts[1:]): rod(mb, R, a, b, r)
# ---------- tettoia degli attrezzi
def co_slope(mb, R, xr, zr, xe, ze, y0, y1):
    """Falda di tavole che scendono dal colmo alla gronda, due corsi sovrapposti e coprigiunti."""
    d = Vector((xe-xr, 0, ze-zr)); L = d.length; d.normalize(); ang = math.atan2(-d.z, d.x); M = Matrix.Rotation(ang, 4, 'Y'); n = Vector((-d.z, 0, d.x)); n = -n if n.z < 0 else n
    k = L3(8, 6, 3); W = (y1-y0)/k; top = Vector((xr, 0, zr))
    for i in range(k):
        y = y0+W*(i+.5)
        for t0, t1, up in ((.42, 1.04, .035), (-.02, .52, .07)) if C.lod < 2 else ((-.02, 1.04, .05),):
            a, b = t0*L, t1*L+R.uniform(-.07, .07); c = top+d*(a+b)/2+n*(up+R.uniform(-.008, .008))
            with tint(mb, R.choice(CO_ROOF)): plank(mb, R, (c.x, y+R.uniform(-.012, .012), c.z), (b-a, W-.014, .04), M, bev=.008)
    if C.lod < 2:
        for i in range(1, k, 2):
            c = top+d*L*.5+n*.115
            with tint(mb, '#6A3A20'): plank(mb, R, (c.x, y0+W*i, c.z), (L*.96, .06, .028), M, bev=.006)
def co_saw(mb, R, x, y, z, L=.62):
    """Sega a lama larga appesa per il manico, denti in giu'."""
    pts = [(-.055, -.12)]
    for i in range(9): q = -.12-L*i/9; pts += [(-.085, q-L/18), (-.055+.003*i, q-L/9)]
    cc_plate(mb, R, pts+[(.04, -.12-L), (.06, -.12)], x, y, z, CC_STEEL, .012)
    for a, b in (((-.07, -.12), (.075, -.12)), ((-.07, -.12), (-.055, .0)), ((-.055, .0), (.06, .0)), ((.06, .0), (.075, -.12))):
        cc_beam(mb, R, (x+a[0], y, z+a[1]), (x+b[0], y, z+b[1]), .022, '#A04E26', seg=1)
def co_tongs(mb, R, x, y, z):
    """Tenaglie da carbone appese con l'anello di corda (tavola strumenti)."""
    cp_loop(mb, (x, y, z-.06), .055, .065, .012, CC_ROPE, k=L3(14, 9, 6), plane='xz')
    for sg in (-1, 1):
        co_iron(mb, R, [(x+sg*.05, y, z-.11), (x+sg*.028, y-.004*sg, z-.34), (x-sg*.012, y-.01*sg, z-.50), (x-sg*.085, y, z-.57), (x-sg*.09, y, z-.66), (x-sg*.035, y, z-.72)], .017)
    co_iron(mb, R, [(x, y-.04, z-.47), (x, y+.02, z-.47)], .028)
def co_hook(mb, R, x, y, z):
    """Raffio: asta di legno, punta e due uncini di ferro, legatura."""
    cc_beam(mb, R, (x, y, z), (x, y, z-.62), .02, '#8E4E26', seg=1); co_iron(mb, R, [(x, y, z-.60), (x, y, z-.76)], .026); co_iron(mb, R, [(x, y, z-.76), (x, y, z-.90)], .012)
    for sg in (-1, 1): co_iron(mb, R, [(x, y, z-.72), (x+sg*.09, y, z-.73), (x+sg*.13, y, z-.64)], .013)
    wrap(mb, x, y, z-.62, .03, 2)
def co_sickle(mb, R, x, y, z):
    cc_beam(mb, R, (x, y, z), (x, y, z-.20), .024, '#94562C', seg=1); m = L3(8, 5, 3)
    P_ = [Vector((x-.17+.17*math.cos(a), y, z-.22-.17*math.sin(a))) for a in (math.pi*1.15*i/m for i in range(m+1))]
    co_iron(mb, R, [(x, y, z-.19), (x, y, z-.23)], .026); co_iron(mb, R, P_[:-1], .016, CC_STEEL); co_iron(mb, R, P_[-2:], .007, CC_STEEL)
def co_drawknife(mb, R, x, y, z, w=.52):
    cc_plate(mb, R, [(-w/2+.09, -.03), (w/2-.09, -.03), (w/2-.11, .03), (-w/2+.11, .03)], x, y, z, CC_STEEL, .014)
    for sg in (-1, 1):
        co_iron(mb, R, [(x+sg*(w/2-.1), y, z), (x+sg*(w/2-.03), y, z)], .012)
        cc_beam(mb, R, (x+sg*(w/2-.03), y, z), (x+sg*(w/2+.02), y, z-.13), .024, '#94562C', seg=1)
def forest_collier_shelter(R):
    """Tettoia bassa dei carbonai: tetto di tavole a due falde disuguali, parete di corteccia piena di attrezzi, banchetto, lanterna e tronco appoggiato."""
    mb = MB(); xr, zr = -.45, 2.38; XL, zL = -1.66, 1.82; XR, zRr = 1.66, 1.72; y0, y1 = -.92, .84; YF, YW = -.70, .52
    under = lambda x: (lerp(zr, zL, (x-xr)/(XL-xr)) if x < xr else lerp(zr, zRr, (x-xr)/(XR-xr)))-.05
    # montanti, architravi, saette, colmo
    for x, y in ((-1.45, YW+.09), (1.45, YW+.09), (-.40, YF), (1.45, YF), (-1.45, YW-.62)):
        h = under(x)-.09
        cc_beam(mb, R, (x, y, -.08), (x, y, h), .085 if y == YF else .072, R.choice((CC_WOOD, '#7E4626')))
        cc_stone(mb, R, (x, y, .05), (.27, .25, .14), R.uniform(0, 90))
        if y == YF: wrap(mb, x, y, h-.12, .095, 3)
    for y in (YF, YW+.09):
        for a, b in ((XL+.1, xr), (xr, XR-.1)): cc_beam(mb, R, (a, y, under(a)-.08), (b, y, under(b)-.08), .065, CC_DARK, seg=2)
    for x in (XL+.22, xr, XR-.28): cc_beam(mb, R, (x, y0+.05, under(x)-.04), (x, y1-.03, under(x)-.04), .06, CC_DARK, seg=2)
    for x, sg in ((-.40, 1), (-.40, -1), (1.45, -1)): cc_beam(mb, R, (x, YF, under(x)-.50), (x+sg*.34, YF, under(x+sg*.34)-.11), .038, CC_DARK, seg=1)
    for xe, ze, var in ((XL, zL, "muschio"), (XR, zRr, None)):
        f0 = len(mb.f); co_slope(mb, R, xr, zr, xe, ze, y0, y1)
        S = Vector((xr-xe, 0, zr-ze)).normalized(); sr_skin(mb, f0, len(mb.f), "cedar_shakes", var, 1.3, (Vector((0, -1 if S.x > 0 else 1, 0)), S))
    with tint(mb, '#A0602E'): log(mb, R, (xr, y0-.06, zr+.09), (xr, y1+.04, zr+.09), .085, .08, wob=.08, seg=2)
    wrap(mb, xr, y0+.02, zr+.02, .11, 2) if C.lod == 0 else None
    for _ in range(L3(9, 4, 0)):
        x = R.uniform(XL+.2, XR-.2); cushion(mb, R, Vector((x, R.uniform(y0+.2, y1-.1), under(x)+.13)), R.uniform(.06, .12), R.choice(('#5F6E2E', '#6E7C34')))
    # parete di assi di corteccia e traverse portattrezzi
    cc_boards(mb, R, -1.45, 1.45, YW+.05, .06, lambda x: under(x)-.10, w=.21, col=CO_WALL)
    for z, a, b in ((1.50, -1.45, 1.45), (.34, -1.45, 1.45)): cc_beam(mb, R, (a, YW-.015, z), (b, YW-.015, z), .034, CC_DARK, seg=2)
    Y = YW-.075
    co_saw(mb, R, -1.24, Y, 1.50); co_tongs(mb, R, -.95, Y, 1.52); co_hook(mb, R, -.68, Y, 1.52)
    for k in range(2): cp_loop(mb, (-.42+.012*k, Y-.02*k, 1.26), .105-.012*k, .22-.015*k, .016, CC_ROPE, k=L3(16, 10, 6), plane='xz')
    cc_axe_hung(mb, R, -.10, Y, 1.52, .60); co_sickle(mb, R, .28, Y, 1.52); co_drawknife(mb, R, .62, Y, 1.43)
    cc_axe_hung(mb, R, 1.04, Y, 1.52, .50, False); co_saw(mb, R, 1.27, Y, 1.50, .42)
    for x, z in ((-.72, 1.86), (-.30, 1.90), (.12, 1.82)):
        co_iron(mb, R, [(x, YW, z), (x, Y, z)], .012); cord(mb, [Vector((x, Y, z)), Vector((x+R.uniform(-.03, .03), Y, z-.28))], .012, CC_ROPE)
        co_iron(mb, R, [(x, Y, z-.27), (x+.045, Y, z-.34), (x+.075, Y, z-.28)], .011)
    # banchetto
    with tint(mb, '#A0622E'):
        for i in range(2): plank(mb, R, (.46, .19+.19*i, .76), (1.55+R.uniform(-.03, .03), .183, .075), bev=.015)
    with tint(mb, CC_DARK):
        for x in (-.22, 1.14):
            for y in (.15, .42): plank(mb, R, (x, y, .36), (.09, .09, .73), long=2)
        plank(mb, R, (.46, .15, .62), (1.40, .05, .10)); plank(mb, R, (.46, .29, .24), (1.45, .30, .045))
    with tint(mb, '#8E949C'): plank(mb, R, (.05, .24, .84), (.30, .12, .08), Matrix.Rotation(.2, 4, 'Z'), bev=.018)
    cc_beam(mb, R, (.35, .22, .82), (.64, .17, .82), .024, '#94562C', seg=1); cc_plate(mb, R, [(-.02, -.02), (.34, -.015), (.30, .035), (.0, .03)], .64, .17, .82, CC_STEEL, .016)
    with tint(mb, CC_IRON): plank(mb, R, (1.0, .30, .835), (.17, .11, .07), Matrix.Rotation(-.3, 4, 'Z'))
    cc_beam(mb, R, (1.0, .30, .85), (.84, .12, .83), .02, '#94562C', seg=1)
    for x in (-.02, .28, .60): cc_beam(mb, R, (x, .14, .335), (x+R.uniform(-.05, .05), .46, .335), R.uniform(.06, .075), R.choice((CC_WOOD, '#A2602E')), seg=1)
    cp_puff(mb, R, (.96, .28, .38), (.30, .26, .25), '#B8925A', p=2.6, pinch=.35, n=L3(12, 8, 6), m=L3(7, 5, 3))
    # lanterna, barilotto, ceppo-sgabello
    cc_beam(mb, R, (1.45, YF, 1.52), (1.13, YF-.04, 1.55), .03, CC_DARK, seg=1)
    lantern(mb, R, 1.13, YF-.05, 1.30)
    cc_keg(mb, R, -.72, .10, 0, .17, .42)
    with tint(mb, CC_WOOD): log(mb, R, (.42, -.33, -.04), (.42, -.33, .34), .14, .125, wob=.12, seg=1)
    axe(mb, R, (.42, -.33, .345), 12, 18, .52)
    # tronco inclinato contro il timpano
    with tint(mb, '#7E4626'): log(mb, R, (-1.68, -.90, .02), (-1.12, -.80, under(-1.12)+.01), .105, .085, wob=.14, seg=4)
    with tint(mb, '#6A3A22'): log(mb, R, (-1.72, -.52, .10), (-.90, -.78, .10), .10, .09, wob=.16, seg=2)
    with surf(mb, "charcoal", scale=.6):                                                           # scorta di carbone sotto la falda di sinistra
        mound(mb, R, -1.12, .16, .27, .27, .20, '#B0B0B0')
        for _ in range(L3(42, 16, 5)):
            a = R.uniform(0, 6.28); q = R.random()**.6; cc_coal(mb, R, (-1.12+math.cos(a)*q*.30, .16+math.sin(a)*q*.28, .21*(1-q*q)+.03), R.uniform(.06, .10)*L3(1, 1.3, 2), '#B0B0B0')
    for x, y, rx, ry in ((.42, -.40, .46, .30), (-.95, -.62, .50, .28)): sr_shred(mb, R, x, y, rx, ry, .045)
    for _ in range(L3(26, 10, 0)): co_shard(mb, R, (R.uniform(-1.6, 1.6), R.uniform(-.9, -.15), .015), R.uniform(.09, .2), R.uniform(.025, .05), .018, R.uniform(0, 3.14))
    co_tufts(mb, R, ((-1.55, -.62), (-1.6, .35), (1.62, -.55), (1.58, .5), (-.3, -.82), (-1.0, .68), (.9, .68)), (7, 3, 2))
    b = [((-1.53, YW-.02, 0), (1.53, YW+.18, 2.0)), ((-.33, .08, 0), (1.25, .52, .82)), ((-.50, YF-.10, 0), (-.30, YF+.10, 2.2)), ((1.35, YF-.10, 0), (1.55, YF+.10, 1.75)),
         ((-1.55, -.20, 0), (-1.35, .0, 1.75)), ((-1.40, -.10, 0), (-.90, .42, .28)), ((-.91, -.09, 0), (-.53, .29, .42)), ((.28, -.47, 0), (.56, -.19, .34)), ((-1.75, -.98, 0), (-1.40, -.70, .6)), ((-1.55, -.95, .5), (-1.25, -.72, 1.4))]
    return mb, b
# ---------- carriola di schegge
def forest_wood_barrow(R):
    """Carriola di legno piena di schegge: cassa svasata di tavole, ruota davanti (verso -X), stanghe e due piedi."""
    mb = MB()
    zb, zt = .34, .66; bx0, bx1, by = -.42, .38, .25; tx0, tx1, ty = -.62, .52, .38
    B = lambda x, y: Vector((x, y, zb)); T = lambda x, y: Vector((x, y, zt))
    def side(p0, p1, q0, q1, col):
        """Sponda: due assi fra il bordo basso p e quello alto q."""
        nr = (p1-p0).cross(q0-p0).normalized()*.02
        if nr.dot(Vector(((p0.x+p1.x)/2+.05, (p0.y+p1.y)/2, 0))) < 0: nr = -nr
        for a, b in ((0, .485), (.515, 1)):
            V = [p0.lerp(q0, a), p1.lerp(q1, a), p1.lerp(q1, b), p0.lerp(q0, b)]; V = [v-nr for v in V]+[v+nr for v in V]
            F = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
            if (V[1]-V[0]).cross(V[3]-V[0]).dot(nr) < 0: F = [f[::-1] for f in F]
            u0 = R.uniform(0, .4); w = R.choice(WOODS)
            with tint(mb, col): mb.add(V, F, [uv(w, u0+.5*(i % 4 in (1, 2)), .15+.6*(i % 4 > 1)+.1*(i//4)) for i in range(8)], [.8]*4+[1.05]*4, smooth=False)
    for sg in (-1, 1):
        side(B(bx0, sg*by), B(bx1, sg*by), T(tx0, sg*ty), T(tx1, sg*ty), '#8E5430')
        cc_beam(mb, R, T(tx0-.03, sg*(ty+.01)), T(tx1+.03, sg*(ty+.01)), .032, CC_DARK, seg=2)
        for x0, x1 in ((bx0, tx0), (bx1, tx1)): cc_beam(mb, R, B(x0, sg*(by+.02)), T(x1, sg*(ty+.02)), .028, CC_DARK, seg=1)
        for t in (.3, .7):
            x = lerp(bx0, bx1, t); co_iron(mb, R, [(x, sg*(by+.026), zb+.02), (lerp(tx0, tx1, t), sg*(ty+.026), zt-.02)], .012)
        # stanghe, piedi e puntoni
        cc_beam(mb, R, (-.80, sg*.085, .22), (.02, sg*.22, .33), .036, CC_WOOD, seg=1); cc_beam(mb, R, (.02, sg*.22, .33), (1.02, sg*.31, .60), .034, CC_WOOD, seg=2)
        cc_beam(mb, R, (.32, sg*.25, .39), (.41, sg*.29, -.03), .036, CC_DARK, seg=1); cc_beam(mb, R, (.04, sg*.23, .31), (.36, sg*.27, .14), .022, CC_DARK, seg=1)
    for x0, x1 in ((bx0, tx0), (bx1, tx1)): side(B(x0, -by), B(x0, by), T(x1, -ty), T(x1, ty), '#7E4828')
    with tint(mb, '#6A3A20'):
        for i in range(3): plank(mb, R, ((bx0+bx1)/2, -by+by*2*(i+.5)/3, zb), (bx1-bx0, by*2/3-.008, .035), bev=.008)
    with put(mb, -.80, 0, .22):
        with tint(mb, '#7A4626'): wheel(mb, R, .185, .075)
        with tint(mb, CC_IRON), put(mb, 0, -.038, 0, 0, 90): lathe(mb, [(.225, 0, .8), (.242, .035, 1.15), (.225, .075, .8)], PLASTER, n=L3(20, 12, 8))
    co_iron(mb, R, [(-.80, -.12, .22), (-.80, .12, .22)], .024)
    # carico: letto di riempimento e schegge alla rinfusa a colmo
    with tint(mb, '#7A4626'): mb.add([Vector((x, y, .60)) for x, y in ((-.55, -.33), (.46, -.33), (.46, .33), (-.55, .33))], [(0, 1, 2, 3)], [uv(PLASTER, .5, .5)]*4, [.8]*4, smooth=False)
    with surf(mb, "bark_shred", scale=.5), put(mb, 0, 0, .60): mound(mb, R, -.05, 0, .46, .30, .13, '#FFFFFF')
    for _ in range(L3(130, 52, 20)):
        x, y = R.uniform(-.50, .40), R.uniform(-.27, .27); h = .15*max(0, 1-((x+.05)/.56)**2-(y/.42)**2); l = R.uniform(.16, .34)*L3(1, 1.15, 1.35)
        co_shard(mb, R, (x, y, .62+R.uniform(0, 1)*h+.02), l, R.uniform(.035, .07)*L3(1, 1.3, 1.9), R.uniform(.02, .035), R.gauss(0, .55), R.gauss(0, .24), R.uniform(-.5, .5))
    for x, y, a in ((-.2, -.15, .3), (.12, .12, -.6)):
        d = Vector((math.cos(a), math.sin(a), .12))*.24
        with tint(mb, R.choice(CO_BARK)): log(mb, R, Vector((x, y, .75))-d, Vector((x, y, .75))+d, .045, .038, wob=.2, seg=1)
    for _ in range(L3(22, 8, 0)): co_shard(mb, R, (R.uniform(-.7, .6), R.choice((-1, 1))*R.uniform(.3, .55), .012), R.uniform(.09, .2), R.uniform(.025, .05), .016, R.uniform(0, 3.14))
    co_tufts(mb, R, ((-.78, -.14), (.44, -.34), (.42, .34), (-.55, .3)), (6, 3, 2))
    return mb, [((-1.02, -.20, 0), (-.60, .20, .45)), ((-.62, -.40, 0), (.54, .40, .80)), ((.54, -.34, .40), (1.04, .34, .64))]
# ---------- mucchio di carbone
def co_rake(mb, R, p, yaw, tilt):
    """Rastrello di ferro coi denti affondati nel carbone, manico in alto (tavola strumenti). p = centro della barra."""
    with put(mb, p[0], p[1], p[2], yaw, 0, tilt):
        co_iron(mb, R, [(-.21, 0, 0), (.21, 0, 0)], .030)
        for i in range(8): x = -.19+.38*i/7; co_iron(mb, R, [(x, 0, -.01), (x, -.012, -.12)], .012)
        co_iron(mb, R, [(0, 0, .0), (0, .02, .11)], .026); co_iron(mb, R, [(0, .02, .10), (0, .045, .25)], .032)
        cc_beam(mb, R, (0, .045, .23), (0, .20, 1.18), .026, '#94522A', seg=2)
def forest_coal_heap(R):
    """Mucchio di carbone con il rastrello di ferro piantato e un sacco pieno."""
    mb = MB(); cx, cy, rx, ry, H = -.12, 0., .66, .55, .42
    f0 = len(mb.f)
    mound(mb, R, cx, cy, rx*.88, ry*.88, H*.72, '#B0B0B0')
    for _ in range(L3(205, 80, 30)):
        a = R.uniform(0, 6.28); q = math.sqrt(R.random()); z = H*.78*max(0, 1-q**1.7)+R.uniform(.015, .06)
        cc_coal(mb, R, (cx+math.cos(a)*q*rx*.92, cy+math.sin(a)*q*ry*.92, z), R.uniform(.075, .135)*L3(1, 1.45, 2.1), R.choice(('#C0C0C0', '#A0A0A0', '#808080')))
    for _ in range(L3(34, 12, 4)):
        a = R.uniform(0, 6.28); q = R.uniform(1., 1.3); cc_coal(mb, R, (cx+math.cos(a)*q*rx, cy+math.sin(a)*q*ry, .02), R.uniform(.03, .065), '#A0A0A0')
    sr_skin_auto(mb, f0, "charcoal", .6)
    co_rake(mb, R, (cx+.02, cy-.34, H*.80), -16, 22)
    cp_puff(mb, R, (.66, .12, .24), (.44, .38, .52), '#B8925A', p=2.7, pinch=.42, n=L3(16, 10, 6), m=L3(9, 6, 4))
    cp_puff(mb, R, (.66, .12, .54), (.17, .15, .12), '#A07C48', p=2.4, n=L3(9, 7, 5), m=L3(5, 4, 3))
    wrap(mb, .66, .12, .49, .085, 2)
    with surf(mb, "charcoal", scale=.6):
        for k in range(3): cc_coal(mb, R, (.50+.11*k, -.20-.04*(k % 2), .035), .07, '#A0A0A0')
    co_tufts(mb, R, ((-.82, .18), (-.6, -.46), (.45, -.45), (.85, .30), (.1, .60)), (8, 4, 2))
    return mb, [((cx-.52, cy-.43, 0), (cx+.52, cy+.43, .36)), ((.45, -.07, 0), (.87, .31, .55))]
# ---------- tappeto di schegge
def forest_wood_chips(R):
    """Schegge, stecche e cortecce sparse a terra, circa 2,5 m, piatto e senza collisione."""
    mb = MB()
    def spot(k=1.):
        a = R.uniform(0, 6.28); q = R.random()**.62*k; e = 1+.14*math.sin(3*a+1.3)+.08*math.sin(5*a)
        return math.cos(a)*q*1.17*e, math.sin(a)*q*.98*e
    with surf(mb, "bark_shred", scale=.6):                                                          # tappeto di segatura sotto le schegge
        for x, y, rx, ry in ((-.12, .02, .90, .72), (.55, -.30, .48, .40), (-.50, .40, .42, .36)): mound(mb, R, x, y, rx, ry, .022+.004*x, '#FFFFFF')
    for _ in range(L3(110, 50, 22)):
        x, y = spot(); cc_flake(mb, R, x, y, R.uniform(-.006, .012), R.uniform(.09, .2)*L3(1, 1.25, 1.6), R.choice(('#8A3E22', '#A04A28', '#7A3A20', '#B85C30', '#C9884C')))
    for _ in range(L3(96, 40, 14)):
        x, y = spot(.9); co_shard(mb, R, (x, y, R.uniform(.012, .04)), R.uniform(.09, .26)*L3(1, 1.2, 1.5), R.uniform(.024, .05)*L3(1, 1.3, 1.8), R.uniform(.014, .024), R.uniform(0, 3.14), R.gauss(0, .08), R.gauss(0, .15))
    for x, y, a, l in ((-.55, -.30, .5, .62), (.40, .26, -.35, .55), (.15, -.55, 1.9, .42), (-.20, .45, 2.8, .46)):    # pezzi di corteccia lunghi
        d = Vector((math.cos(a), math.sin(a), 0))*l/2
        with tint(mb, R.choice(CO_BARK)): log(mb, R, Vector((x, y, .035))-d, Vector((x, y, .035))+d, .045, .032, wob=.25, seg=2, flat=.55)
    co_tufts(mb, R, ((-1.0, .5), (.95, -.55), (.3, .88), (-.6, -.8), (1.15, .25)), (6, 3, 2))
    return mb, []
CORNER_COLLIERS = {f.__name__: f for f in (forest_collier_shelter, forest_wood_barrow, forest_coal_heap, forest_wood_chips)}
BARE.update(CORNER_COLLIERS)     # l'erba ai piedi e' gia' messa a mano
