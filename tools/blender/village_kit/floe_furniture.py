# ---------- The Floe: mobili (tavola concept 180): stufa di pietre e ossa col fuoco, letto di pelli, stendino delle pelli, tavolo basso, sgabello di cuoio
WOOD_P, FUR_W, DEEP, PALE, MINT = ('#A8987C', '#968468', '#B4A488'), ('#DCD8CC', '#C8C4B8'), '#1F3A6E', '#A8C8DC', '#7FBFAE'
def fl_flame(mb, R, x, y, z, h, mat=2):
    o = getattr(mb, 't', None); mb.t = None
    for k_ in range(L3(5, 4, 2)):
        cx = x+R.uniform(-.14, .14); hh = h*R.uniform(.55, 1.); w = hh*.28
        for a in (0, 1.57):
            d = Vector((math.cos(a), math.sin(a), 0))*w; c = Vector((cx, y+R.uniform(-.05, .05), z))
            vs = [c+d*.6, c+d+Vector((0, 0, hh*.3)), c+Vector((0, 0, hh)), c-d+Vector((0, 0, hh*.3)), c-d*.6]
            for f in ((0, 1, 2, 3, 4),): mb.add(vs, [f], [uv(PLASTER, .5, .5)]*5, [(1.7, .75, .2), (1.8, 1.0, .3), (1.8, 1.6, .8), (1.8, 1.0, .3), (1.7, .75, .2)], mat=mat, smooth=False)
    mb.t = o
def fl_cushion(mb, R, c, sx, sy, sz, col, fuzz=0, rz=0):
    """Volume morbido (materasso, guanciale) con il pelo a ciuffi."""
    n = L3(16, 10, 6); m = L3(12, 8, 5); c = Vector(c); sd = R.uniform(0, 90); p = lambda t: math.copysign(abs(t)**.55, t)
    def at(u, v):
        a = 6.2832*u; b = math.pi*(v-.5); k = 1+.07*n3((math.cos(a)*3, math.sin(a)*3, b*4+sd), 1.)
        q = Vector((p(math.cos(a))*p(math.cos(b))*sx/2*k, p(math.sin(a))*p(math.cos(b))*sy/2*k, math.sin(b)*sz/2))
        return c+Matrix.Rotation(math.radians(rz), 3, 'Z') @ q
    with tint(mb, col): sheet(mb, at, n, m, PLASTER, lambda u, v: .84+.2*n3((u*9, v*9, sd), 1.))
    if fuzz and C.lod == 0:
        for _ in range(fuzz):
            u, v = R.random(), R.uniform(.45, .97); q = at(u, v); d = (q-c); d = Vector((d.x/sx*2, d.y/sy*2, d.z/sz*2)).normalized()
            lam(mb, q, d+Vector((R.gauss(0, .5), R.gauss(0, .5), R.uniform(-.6, .1))), R.uniform(.03, .065), .020, hx(col), R.uniform(.9, 1.15))
def cup(mb, R, x, y, z, col='#D8D0BC', s=1.):
    with tint(mb, col): lathe(mb, [(0, 0, .7), (.045*s, .005, .9), (.055*s, .10*s, 1.), (.046*s, .10*s, .6), (0, .085*s, .45)], PLASTER, (x, y, z), n=L3(10, 7, 5))
    cord(mb, [Vector((x+.05*s+math.sin(a)*.032*s, y, z+.055*s-math.cos(a)*.032*s)) for a in (math.pi*i/6 for i in range(7))], .009*s, col)
def cloth_on(mb, R, x, y, z, w, d, col, drop=0., k=7):
    """Telo cucito steso su un piano: il lembo davanti (-Y) scende di drop."""
    def f(u, v):
        py = y+(v-.5)*d; over = max(0, (y-d*.5+drop)-py) if drop else 0
        return Vector((x+(u-.5)*w, py+over*.85, z-over*1.1+.010*math.sin(u*11)*math.sin(v*9)))
    pelt(mb, R, f, col, k=k, h=.07)
def floe_stove(R):
    """Stufa di pietre tonde e ossa, 2,3 m: bocca ad arco col fuoco, lastre di ghiaccio ai lati, mensola di legno, cappa e bollitore."""
    mb = MB()
    def wall(z0, rows, hw, dp, y, gap=None, shrink=0.):
        for i in range(rows):
            z = z0+.11+i*.20; w = hw-shrink*i; q = dp-shrink*i*.6
            nx = max(2, int(2*w/.30))
            for j in range(nx):
                x = -w+(j+.5)*2*w/nx+R.uniform(-.02, .02)
                for sg in (-1, 1):
                    if not (gap and sg < 0 and gap(x, z)): stone_(mb, R, (x, y+sg*q, z), (2*w/nx*1.12, .26, .23), R.uniform(-6, 6), R.choice(SLATE_C))
            for sg in (-1, 1):
                for yy in (-q*.45, q*.35): stone_(mb, R, (sg*(w-.06), y+yy, z), (.26, q*.85, .23), 0, R.choice(SLATE_C))
    wall(0, 6, .80, .42, .10, lambda x, z: abs(x) < .40 and .42 < z < 1.02)
    for i in range(5): wall(1.30+i*.19, 1, .52-.065*i, .30-.03*i, .12)
    with tint(mb, '#1A1210'): sheet(mb, lambda u, v: Vector((lerp(-.44, .44, u), .02+.20*math.sin(math.pi*u), lerp(.42, 1.06, v))), L3(8, 6, 4), 2, PLASTER, lambda u, v: .5)
    with tint(mb, '#3A2418'): plank(mb, R, (0, -.20, .42), (.86, .50, .04), long=0)
    for a, b in (((-.34, -.32, .48), (.24, -.08, .55)), ((.34, -.30, .50), (-.22, -.06, .60)), ((-.1, -.36, .47), (.12, -.04, .50))): woody(mb, R, [a, b], .045, .038, '#7A5C3C', n=8, tip=False)
    for j in range(9):
        a = math.pi*(j+.5)/9; p = Vector((-math.cos(a)*.46, -.36, .62+math.sin(a)*.46)); d = Vector((math.sin(a), 0, math.cos(a)))
        painted(mb, M_BONE, lambda: bone(mb, R, [p-d*.075, p, p+d*.075], (.045, .03, .045), TUSK, seg=2))
    for sg in (-1, 1):
        ice_block(mb, R, Vector((sg*.60, -.37, .74)), Vector((1, 0, 0))*(1), Vector((0, -1, 0)), Vector((0, 0, 1)), .20, .06, .46, 1.0)
        knob(mb, R, (sg*.74, -.40, .48), (sg*.66, -.40, 1.04), .032); knob(mb, R, (sg*.86, -.36, .02), (sg*.80, -.38, .44), .055); fl_lash(mb, (sg*.81, -.38, .36), (0, 0, 1), .08, 4, .018)
    for x in (-.55, -.02, .55): stone_(mb, R, (x, -.55, .17), (.56, .40, .34), R.uniform(-5, 5), SLATE_C[0])
    stone_(mb, R, (0, -.55, .36), (1.55, .42, .10), 0, SLATE_C[2])
    with tint(mb, WOOD_P[0]): plank(mb, R, (0, -.02, 1.28), (1.95, .96, .12), long=0)
    for sg in (-1, 1): painted(mb, M_BONE, lambda: bone(mb, R, [(sg*.93, -.52, 1.22), (sg*.93, -.1, 1.33), (sg*.93, .42, 1.24)], (.07, .045, .07), TUSK, seg=3))
    with tint(mb, DEEP): lathe(mb, [(.19, 0, .9), (.22, .14, 1.1), (.17, .16, .8), (0, .17, .7)], PLASTER, (0, .12, 2.24), n=L3(14, 10, 7))
    pelt(mb, R, lambda u, v: (lambda a: Vector((math.cos(a)*(.21+.06*(1-v)), .12+math.sin(a)*(.21+.06*(1-v)), 2.10+.24*v)))(lerp(-3.0, -.14, u)), DEEP, k=7, h=.10)
    knob(mb, R, (-.24, -.16, 2.08), (.18, -.17, 2.14), .03)
    with tint(mb, DEEP): lathe(mb, [(0, 0, .7), (.10, .01, .9), (.13, .09, 1.1), (.08, .16, 1), (.09, .18, .8), (0, .20, 1)], PLASTER, (-.55, -.25, 1.34), n=L3(12, 8, 6))
    for k_, col in enumerate((DEEP, PALE, DEEP)): cloth_on(mb, R, .52+.02*k_, -.22, 1.355+.035*k_, .46-.04*k_, .34, col, 0, 5)
    cord(mb, sag((-.72, -.52, 1.24), (-.66, -.52, .92), .02), .012, '#4A3424')
    with tint(mb, IRON_K): lathe(mb, [(0, 0, .7), (.14, .01, .9), (.17, .10, 1.1), (.13, .22, 1.), (.05, .25, .8), (.05, .29, 1), (0, .30, 1)], PLASTER, (.55, -.56, .41), n=L3(14, 9, 6))
    cord(mb, [Vector((.55+math.cos(a)*.13, -.56, .62+math.sin(a)*.17)) for a in (math.pi*i/L3(10, 7, 5) for i in range(L3(11, 8, 6)))], .016, IRON_K); woody(mb, R, [(.68, -.58, .50), (.80, -.60, .58), (.86, -.61, .66)], .028, .016, IRON_K, n=7, tip=False)
    for y in (-.82, -1.02): woody(mb, R, [(-.95, y, .06), (-.2, y+.03, .07), (.55, y-.02, .06)], .07, .06, WOOD_P[1], n=9, tip=False)
    cloth_on(mb, R, .28, -.98, .15, .85, .52, DEEP, 0, 9); cloth_on(mb, R, .52, -1.10, .135, .60, .34, PALE, 0, 7)
    for i in range(3): woody(mb, R, [(.85+.05*i, -.62+.1*i, .08), (1.30, -.55+.12*i, .09)], .045, .03, WOOD_P[i % 3], n=8, tip=False)
    return mb, [((-1.0, -.75, 0), (1.0, .65, 1.34), 'rot', 0), ((-.55, -.25, 1.34), (.55, .5, 2.35), 'rot', 0)]
def floe_bed(R):
    """Letto di zanne e tronchi, 2,2 m, con materasso di pelliccia, guanciali e coperte blu cucite."""
    mb = MB()
    for x in (-1.05, 1.05):
        for y in (-.58, .58): painted(mb, M_BONE, lambda: bone(mb, R, [(x*1.10, y*1.14, -.02), (x*1.02, y*1.04, .18), (x, y, .34), (x*.99, y*.98, .44)], (.10, .06, .07, .10), TUSK, seg=4)); fl_lash(mb, (x, y, .27), (1, 0, 0), .10, 5, .022)
    for y in (-.56, .56): woody(mb, R, [(-1.18, y, .27), (0, y, .25), (1.18, y, .27)], .075, .07, WOOD_P[0], n=10, groove=.2, tip=False)
    for x in (-1.04, 1.04): knob(mb, R, (x, -.56, .27), (x, .56, .27), .055)
    for y in (-.56, .56): woody(mb, R, [(-1.05, y, .3), (-1.16, y, .58), (-1.28, y*1.02, .78)], .08, .055, WOOD_P[1], n=9, tip=False)
    knob(mb, R, (-1.20, -.56, .66), (-1.20, .56, .66), .045)
    fl_cushion(mb, R, (.02, 0, .41), 2.12, 1.12, .24, FUR_W[1], 900)
    fl_cushion(mb, R, (-.76, .02, .62), .52, .92, .24, FUR_W[0], 500, 4); fl_cushion(mb, R, (-.86, -.30, .66), .30, .36, .22, DEEP, 0, 12)
    knob(mb, R, (-.90, -.50, .70), (-.82, -.47, .72), .022)
    def cover(x0, x1, col, lift, fall):
        def f(u, v):
            yy = lerp(-.80, .80, v); over = max(0, abs(yy)-.55); return Vector((lerp(x0, x1, u)+.04*math.sin(v*8)*(u-.5), math.copysign(min(abs(yy), .55+over*.25), yy), .545+lift+.012*math.sin(u*9+v*7)-over*fall))
        pelt(mb, R, f, col, k=8, h=.09)
    cover(-.10, 1.02, MINT, 0, 1.3); cover(.02, .92, PALE, .012, 1.25); cover(.14, .82, DEEP, .026, 1.2)
    pelt(mb, R, lambda u, v: Vector((lerp(.95, 1.24, u), lerp(-.52, .52, v), .54-.5*max(0, u-.45))), FUR_W[0], k=8, h=.12)
    if C.lod == 0:
        for i in range(14): y = lerp(-.5, .5, i/13); cord(mb, [Vector((.135, y-.012, .585)), Vector((.175, y+.012, .585))], .006, '#C8B890')
    return mb, [((-1.3, -.65, 0), (1.25, .65, .56), 'rot', 0)]
def floe_drying_stand(R):
    """Stendino a cavalletto, 2,1 m, con quattro pelli appese: chiara, azzurra, blu e grigia."""
    mb = MB()
    for x in (-.95, .95):
        for sg in (-1, 1): woody(mb, R, [(x+sg*.02, sg*.48, -.05), (x, sg*.14, 1.10), (x, -sg*.12, 2.02)], .048, .036, WOOD_P[0] if sg < 0 else WOOD_P[1], n=9, groove=.14, tip=False)
        fl_lash(mb, (x, 0, 1.68), (1, 0, 0), .065, 5, .016); fl_lash(mb, (x, 0, 1.68), (0, 0, 1), .065, 3, .014)
    woody(mb, R, [(-1.18, 0, 1.70), (0, 0, 1.69), (1.18, 0, 1.72)], .042, .038, WOOD_P[2], n=9, tip=False)
    for sg in (-1, 1): woody(mb, R, [(-1.15, sg*.30, .52), (1.15, sg*.30, .54)], .038, .034, WOOD_P[1], n=8, tip=False)
    for x, w, h, col in ((-.62, .46, 1.02, '#E4E0D4'), (-.18, .36, .86, PALE), (.24, .42, .98, DEEP), (.66, .34, .72, '#7E93A8')):
        sd = R.uniform(0, 9)
        f = lambda u, v: Vector((x+(u-.5)*w*(.75+.35*(1-v)), -.052-.03*math.sin(u*7+sd)*(1-v), 1.69-(1-v)*h*(1-.12*abs(u-.5)*2)))
        pelt(mb, R, f, col, k=5, h=.14)
        for dx in (-w*.32, w*.32): painted(mb, M_BONE, lambda: bone(mb, R, [(x+dx-.035, -.075, 1.69), (x+dx, -.075, 1.705), (x+dx+.035, -.075, 1.72)], (.022, .012, .022), TUSK, seg=2)); cord(mb, [Vector((x+dx, -.06, 1.72)), Vector((x+dx, -.055, 1.62))], .010, '#4A3424')
        if C.lod == 0:
            for i in range(7): p = f(.34, .85-.09*i); cord(mb, [p+Vector((-.016, -.012, .008)), p+Vector((.016, -.012, -.008))], .005, '#6A5A48')
    with put(mb, .62, -.32, .60, 0, 0, 90), tint(mb, '#C8C0AC'): lathe(mb, [(0, -.2, .8), (.07, -.19, 1), (.07, .19, 1), (0, .2, .7)], PLASTER, n=L3(12, 8, 6))
    pelt(mb, R, lambda u, v: Vector((lerp(-.45, .05, u), -.32-.03*(1-v), .575-(1-v)*.26)), '#8A9CB0', k=5, h=.09); painted(mb, M_BONE, lambda: bone(mb, R, [(-.55, -.34, .59), (-.42, -.34, .60), (-.30, -.34, .59)], (.03, .018, .03), TUSK, seg=2))
    return mb, [((-1.1, -.45, 0), (1.1, .45, 1.75), 'rot', 0)]
def floe_low_table(R):
    """Tavolo basso di assi sbiancate, 1,6 x 0,85 m, con piastre d'osso, ripiano, ciotola, tazza e telo."""
    mb = MB()
    for i in range(5):
        with tint(mb, R.choice(WOOD_P)): plank(mb, R, (R.uniform(-.02, .02), -.34+.17*i, .53), (1.62, .162, .09), long=0)
    for x in (-.70, .70):
        for y in (-.34, .34):
            woody(mb, R, [(x*1.10, y*1.12, -.02), (x*.98, y*.98, .24), (x*.96, y*.94, .50)], .085, .075, WOOD_P[1], n=10, groove=.24, tip=False)
            painted(mb, M_BONE, lambda: bone(mb, R, [(x*1.14, y*1.18, .585), (x*.96, y*.92, .590)], (.075, .055), TUSK, seg=2, flat=.22))
            if C.lod == 0: ball(mb, R, (x*1.02, y*1.0, .598), .022, '#3A342C', n=6)
    for y in (-.20, 0, .20):
        with tint(mb, R.choice(WOOD_P)): plank(mb, R, (0, y, .17), (1.38, .19, .05), long=0)
    for x in (-.68, .68): woody(mb, R, [(x, -.46, .14), (x, .46, .14)], .045, .045, WOOD_P[1], n=8, tip=False)
    bowl(mb, R, -.18, .02, .576, .16, DEEP); cup(mb, R, .14, .18, .576, '#D8D0BC', 1.3)
    cloth_on(mb, R, .44, -.22, .592, .50, .52, DEEP, .20, 7); cloth_on(mb, R, .40, -.14, .606, .40, .34, '#D8DCE0', .03, 6)
    return mb, [((-.82, -.44, 0), (.82, .44, .58), 'rot', 0)]
def floe_stool(R):
    """Sgabello di cuoio imbottito su quattro costole legate a croce."""
    mb = MB()
    for a in (.78, 2.36, 3.93, 5.50):
        c, s_ = math.cos(a), math.sin(a)
        painted(mb, M_BONE, lambda: bone(mb, R, [(c*.33, s_*.33, -.01), (c*.24, s_*.24, .10), (c*.20, s_*.20, .28), (c*.25, s_*.25, .44)], (.040, .048, .040, .055), TUSK, seg=4))
        fl_lash(mb, (c*.205, s_*.205, .34), (0, 0, 1), .056, 4, .012)
        b = a+1.5708; cord(mb, [Vector((c*.22, s_*.22, .42)), Vector((math.cos(b)*.20, math.sin(b)*.20, .24))], .011, '#3A2A1C'); cord(mb, [Vector((c*.20, s_*.20, .24)), Vector((math.cos(b)*.22, math.sin(b)*.22, .42))], .011, '#3A2A1C')
    with tint(mb, '#6E5640'): lathe(mb, [(0, .42, .6), (.29, .44, .8), (.33, .50, 1.0), (.30, .575, 1.2), (.18, .61, 1.25), (0, .615, 1.15)], PLASTER, n=L3(20, 12, 8))
    cord(mb, [Vector((math.cos(6.2832*i/20)*.315, math.sin(6.2832*i/20)*.315, .465)) for i in range(21)], .012, '#3A2A1C')
    if C.lod == 0:
        for i in range(22): a = 6.2832*i/22; cord(mb, [Vector((math.cos(a)*.322, math.sin(a)*.322, .462)), Vector((math.cos(a+.10)*.332, math.sin(a+.10)*.332, .53))], .006, '#C8A870')
    return mb, [((-.3, -.3, 0), (.3, .3, .6), 'rot', 0)]
FLOE_FURNITURE = {n_: no_skirt(f_) for n_, f_ in (("floe_stove", floe_stove), ("floe_bed", floe_bed), ("floe_drying_stand", floe_drying_stand), ("floe_low_table", floe_low_table), ("floe_stool", floe_stool))}
