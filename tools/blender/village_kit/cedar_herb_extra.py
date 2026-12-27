# Pezzi forest_* dei nuclei a ovest (tavole estensione e dettagli).
# Erbolaria (tavola estensione 4): mazzi a ritaglio con la superficie herb_bundle, scandole cedar_shakes,
# recintino, lanterna su palo a forca, botti e vasi, gradini nel terreno, rastrelliera dei mazzi e massi.
# hx_bunch e hx_shakes servono anche a cedar_herbalist.py e cedar_shop_herb.py. Prefisso hx_.
HERB_EXTRA = {}
# Sagoma di un mazzo nella texture herb_bundle (pixel su 1024): (quota, bordo sinistro, bordo destro).
HX_CUT = ((447, 786, 814), (500, 783, 813), (545, 764, 842), (590, 722, 872), (648, 688, 894), (705, 702, 908), (752, 706, 927), (776, 742, 890))


def hx_card(mb, R, top, L, variant, turn, width=1.0):
    """Un ritaglio del mazzo disegnato, appeso in top (x, y, z), lungo L, girato di turn gradi e un poco bombato."""
    slot = cs_slot('herb_bundle', variant); x, y, z = top; c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    k = L*width/330.; mirror = R.choice((-1, 1)); vs, us, cs = [], [], []
    rows = HX_CUT if C.lod == 0 else (HX_CUT[0], HX_CUT[2], HX_CUT[4], HX_CUT[6], HX_CUT[7]) if C.lod == 1 else (HX_CUT[0], HX_CUT[4], HX_CUT[7])
    for py, pl, pr in rows:
        for px, bulge, shade in ((pl, 0., .86), ((pl+pr)/2, 1., 1.), (pr, 0., .86)):
            dx = (px-800)*k*mirror; dy = -bulge*(pr-pl)*k*.16
            vs.append(Vector((x+dx*c-dy*s, y+dx*s+dy*c, z-(py-447)/329.*L)))
            us.append((px/1024., 1.-py/1024.)); cs.append(shade*lerp(1., .88, (py-447)/329.))
    F = [(j*3+i, (j+1)*3+i, (j+1)*3+i+1, j*3+i+1) for j in range(len(rows)-1) for i in range(2)]
    if mirror < 0: F = [f[::-1] for f in F]
    old = getattr(mb, 't', None); mb.t = None; mb.add(vs, F, us, cs, mat=slot, smooth=False); mb.t = old


def hx_bunch(mb, R, x, y, z, L, cols, turn=0.):
    """Mazzo d'erbe grande: cordino, due ritagli incrociati e qualche foglia vera che gli da' spessore. z = appiglio."""
    variant = 'lavanda' if cols is HB_PURPLE else 'secco' if cols is HB_DRY[1] else None
    cord(mb, [Vector((x, y, z+.03)), Vector((x, y, z-L*.10))], .009, CP_ROPE)
    top = (x, y, z-L*.05); spin = turn+R.uniform(-14, 14)
    hx_card(mb, R, top, L*.97, variant, spin)
    if C.lod < 2: hx_card(mb, R, top, L*.92, variant, spin+R.choice((-1, 1))*R.uniform(62, 84), .82)
    for _ in range(L3(12, 5, 0)):
        t = R.uniform(.35, .85); a = R.uniform(0, 6.28); r = .11*L*math.sin(math.pi*t)
        lam(mb, Vector((x+math.cos(a)*r, y+math.sin(a)*r, z-L*(.10+.62*t))), Vector((math.cos(a)*.5, math.sin(a)*.5, -1)), L*R.uniform(.20, .30), .020*L3(1, 1.6, 2.4), hx(R.choice(cols)), R.uniform(.85, 1.15))


def hx_shakes(mb, R, f, inside, variant=None, scale=1.3, **kw):
    """ch_shakes con la superficie cedar_shakes, le file del disegno allineate alla gronda della falda."""
    f0, v0 = len(mb.f), len(mb.v)
    moss = kw.pop('moss', 0.)
    ch_shakes(mb, R, f, inside, **kw)
    f1 = len(mb.f)
    slot, tile = cs_slot('cedar_shakes', variant), CS_LIB.tile('cedar_shakes')*scale
    along = (mb.M.to_3x3() @ (f(1, .5)-f(0, .5))).normalized(); up = mb.M.to_3x3() @ (f(.5, 1)-f(.5, 0))
    up = (up-along*up.dot(along)).normalized()
    for i in range(f0, f1):
        mb.uv[i], mb.m[i] = [(mb.v[j].dot(along)/tile, mb.v[j].dot(up)/tile) for j in mb.f[i]], slot
    for i in {j for k in range(f0, f1) for j in mb.f[k]}:
        g = min(1.0, max(0.55, 0.55+0.7*sum(mb.c[i][:3])/3)); mb.c[i] = (g, g, g)
    if moss and C.lod < 2:                                                    # cuscini di muschio veri sopra le scandole
        W = (f(1, .3)-f(0, .3)).length; L = (f(.5, 1)-f(.5, 0)).length
        for _ in range(int(W*L*moss*L3(1, .4, 0))):
            u, v = R.random(), R.choice((R.random()**2.5*.5, R.uniform(.9, 1.), .0)); e = .02
            n = (f(min(1, u+e), v)-f(max(0, u-e), v)).cross(f(u, min(1, v+e))-f(u, max(0, v-e))).normalized()
            if n.z < 0: n = -n
            cushion(mb, R, f(u, v)+n*.06, R.uniform(.07, .15), R.choice(('#5F7A34', '#73903C', '#8A9A48')))


def hx_plant(mb, R, x, y, z, rad, h, kind):
    """Cespo d'erbe folto: 0 salvia, 1 menta, 2 lavanda in fiore, 3 camomilla, 4 basilico chiaro."""
    if hb_far(): return
    cols = (('#5E8440', '#769A4C', '#4A6E34', '#8CA860'), ('#4F8A34', '#66A040', '#3E7230'), ('#56783A', '#6E9048', '#446430'), ('#8AAE46', '#6E9438'), ('#7CAA38', '#94BC48', '#5E8A2E'))[kind]
    hb_leaves(mb, R, (x, y, z), (rad, rad, h*.75), 64, cols, .11, (.036, .052, .034, .022, .048)[kind], .8)
    hb_leaves(mb, R, (x, y, z+h*.45), (rad*.6, rad*.6, h*.55), 26, cols, .10, (.030, .046, .028, .020, .042)[kind], 1.3)
    if kind == 2:
        for _ in range(6): hb_spike(mb, R, x+R.gauss(0, rad*.5), y+R.gauss(0, rad*.5), z+h*.3, R.uniform(.30, .46))
    if kind == 3:
        for _ in range(L3(10, 5, 2)):
            p = Vector((x+R.gauss(0, rad*.55), y+R.gauss(0, rad*.55), z+h*1.05+R.uniform(0, .09)))
            for k in range(L3(6, 4, 3)): a = 6.283*k/L3(6, 4, 3); lam(mb, p, Vector((math.cos(a), math.sin(a), .12)), .05, .017, hx('#F8F6E8'), 1.15)
            cp_bead(mb, p+Vector((0, 0, .01)), .018, '#E8B830', .015)


def hx_pot(mb, R, x, y, z, r, k, col='#A8603A', cols=None):
    """Vaso di terracotta con la sua pianta."""
    hb_jar(mb, R, x, y, z, r, r*1.5, col, False); hb_leaves(mb, R, (x, y, z+r*1.35), (r*.95, r*.95, r*1.1), k, cols or HB_LEAF, r*1.1, r*.40, .9)


def hx_done(mb, boxes):
    return hb_done(mb, boxes)


# ====================================================================== recintino di legno storto
def forest_herb_fence(R):
    """2,4 m lungo X: paletti storti di altezze diverse, due correnti di rami e qualche stecco di traverso."""
    mb = MB(); X = 1.2; xs = (-X, -.62, .02, .60, X); hs = [R.uniform(.52, .72) for _ in xs]
    with tint(mb, '#7A4A2C'):
        for x, h in zip(xs, hs):
            lean = Vector((R.gauss(0, .045), R.gauss(0, .045), 0))
            log(mb, R, (x, 0, -.12), Vector((x, 0, h*.55))+lean*.4, .052, .046, wob=.16, seg=2); log(mb, R, Vector((x, 0, h*.52))+lean*.4, Vector((x, 0, h))+lean, .046, .034, wob=.16, seg=2)
    with tint(mb, '#8E5A34'):
        for z in (.22, .44):
            for a, b in ((0, 2), (2, 4)):
                log(mb, R, (xs[a]-.10, -.055, z+R.uniform(-.06, .06)), (xs[b]+.10, -.055, z+R.uniform(-.06, .06)), .030, .024, wob=.22, seg=4)
        for i in (0, 2, 3):
            log(mb, R, (xs[i]+.05, .05, .02), (xs[i+1]-.05, .05, R.uniform(.40, .56)), .022, .015, wob=.2, seg=3)
    for x in (-.62, .60): hb_wrap(mb, x, 0, .44, .06, 2)
    for x in (-X, .02, X): hb_moss_patch(mb, R, x, -.04, .02, .12, .09, 3, .07)
    for x in (-.9, .35): fern(mb, R, x, .10, 0, .26, 3)
    cp_grass(mb, R, [(-X+.1, -.12), (-.35, .10), (.20, -.14), (.85, .08), (X, -.10)], .45)
    return hx_done(mb, [((-X-.06, -.08, 0), (X+.06, .08, .66))])


# ====================================================================== lanterna su palo a forca
def forest_herb_lamp(R):
    """Palo squadrato con braccio a forca verso +X, saetta, legature e lanterna di ferro appesa. Alto 2,15 m."""
    mb = MB()
    with tint(mb, '#7A4628'):
        plank(mb, R, (0, 0, .92), (.14, .14, 2.14), long=2, bev=.028)
        plank(mb, R, (.20, 0, 1.86), (.72, .11, .11), long=0, bev=.022)
        log(mb, R, (.02, 0, 1.48), (.34, 0, 1.83), .042, .036, wob=.06, seg=2)
        plank(mb, R, (0, 0, 2.02), (.19, .19, .06), long=0, bev=.014)
    for z in (1.86, .46): hb_wrap(mb, 0, 0, z, .105, 3)
    lantern(mb, R, .46, 0, 1.62)
    for a in range(5):
        p = polar(.20, 72*a+20); hb_rock(mb, R, (p.x, p.y, .03), (.20, .17, .13), R.choice(HB_STONE), 72*a, p=3, n=L3(7, 6, 5), m=L3(4, 3, 3))
    hb_moss_patch(mb, R, 0, -.14, .09, .18, .08, 4, .08)
    fern(mb, R, -.22, .12, 0, .30, 4)
    cp_grass(mb, R, [(.24, -.18), (-.26, -.12), (.10, .28), (.30, .16)], .45)
    return hx_done(mb, [((-.09, -.09, 0), (.09, .09, 2.0))])


# ====================================================================== botti e vasi ai piedi
def forest_herb_barrels(R):
    """Botte grande con le erbe, botticello, due orci, una cassetta di menta e un vasetto."""
    mb = MB()
    with put(mb, -.35, .12, 0): barrel(mb, R, .30, .72, col='#9A5A30')
    hx_plant(mb, R, -.35, .12, .66, .24, .28, 2)
    with put(mb, .24, .20, 0): barrel(mb, R, .22, .50, col='#8A4C2A')
    hb_basket(mb, .24, .20, .50, .17, .13); hb_leaves(mb, R, (.24, .20, .60), (.14, .14, .09), 55, HB_DRY[1], .10, .034, .7)
    hb_jar(mb, R, .02, -.24, 0, .14, .32, '#A8603A'); hb_jar(mb, R, .30, -.20, 0, .09, .20, '#8E4A30')
    with put(mb, .68, .06, 0, -12): crate(mb, R, .46, .30)
    for dx in (-.11, .11): hx_plant(mb, R, .68+dx, .06, .22, .14, .22, 1)
    hx_pot(mb, R, -.66, -.20, 0, .12, 40)
    for x, y in ((-.55, .30), (.10, -.38), (.85, -.18)): hb_moss_patch(mb, R, x, y, .02, .10, .08, 3, .06)
    fern(mb, R, -.72, .18, 0, .30, 4)
    cp_grass(mb, R, [(-.75, -.30), (-.3, -.34), (.5, -.34), (.95, .10), (.1, .46)], .4)
    return hx_done(mb, [((-.66, -.18, 0), (.02, .43, .72)), ((.02, -.02, 0), (.47, .42, .52)), ((.43, -.18, 0), (.94, .30, .30))])


# ====================================================================== gradini di legno nel terreno
def forest_herb_steps(R):
    """Sei alzate di 0,15 m in 2,4 m, salita verso +Y: traverse di tronco, assi sul piano, paletti e sassi ai lati."""
    mb = MB(); n, rise, run, w = 6, .15, .40, 1.70
    for i in range(n):
        y, z = i*run, (i+1)*rise
        with tint(mb, R.choice(('#8A5230', '#7A4628', '#96603A'))):
            log(mb, R, (-w/2-.10, y+R.uniform(-.02, .02), z-.075), (w/2+.10, y+R.uniform(-.02, .02), z-.075), .085, .08, wob=.08, seg=3)
        for j in range(2):
            with tint(mb, R.choice(('#A86C3E', '#96603A', '#B4784A'))):
                hb_box(mb, R, (R.uniform(-.03, .03), y+.14+j*.17, z-.035), (w+R.uniform(-.10, .04), .155, .06), 0)
        with tint(mb, '#4A3020'): hb_box(mb, R, (0, y+run/2, z/2-.12), (w-.12, run, z), 0)
        for sg in (-1, 1):
            with tint(mb, HB_DARK): log(mb, R, (sg*(w/2+.06), y-.09, z-.36), (sg*(w/2+.06), y-.09, z+.07), .05, .042, wob=.1, seg=1)
            hb_rock(mb, R, (sg*(w/2+.20+R.uniform(0, .08)), y+.18, z-.20), (R.uniform(.26, .38), R.uniform(.30, .42), R.uniform(.28, .36)), R.choice(HB_STONE), R.uniform(0, 90), p=3, n=L3(7, 6, 5), m=L3(4, 3, 3))
            if i % 2 == (sg+1)//2: hb_moss_patch(mb, R, sg*(w/2+.20), y+.18, z-.03, .12, .14, 4, .08)
            if i % 3 == 0: fern(mb, R, sg*(w/2+.34), y+.05, z-.20, .34, 4)
    cp_grass(mb, R, [(sg*(w/2+.34), i*run+.3) for i in range(n) for sg in (-1, 1)]+[(-.5, -.16), (.55, -.14)], .42)
    ramp = ((-w/2, -.32, -.20), (w/2, (n-1)*run+.02, n*rise), .0, n*rise)
    return mb, [(*ramp[:2], 'rot', 0, *ramp[2:]), ((-w/2, (n-1)*run+.02, -.20), (w/2, n*run, n*rise), 'rot', 0)]


# ====================================================================== rastrelliera dei mazzi
def forest_herb_dry_fence(R):
    """Due pali a forca e una pertica con sette grandi mazzi verdi, gialli e lilla; sotto, cesto e vasi."""
    mb = MB(); X = 1.25
    with tint(mb, '#7A4628'):
        for sg in (-1, 1):
            plank(mb, R, (sg*X, 0, .84), (.13, .13, 1.96), long=2, bev=.026)
            for s2 in (-1, 1): log(mb, R, (sg*X, s2*.36, -.04), (sg*X, s2*.03, .70), .045, .038, wob=.08, seg=2)
        log(mb, R, (-X-.22, 0, 1.76), (X+.22, 0, 1.74), .052, .048, wob=.10, seg=4)
    for sg in (-1, 1): hb_wrap(mb, sg*X, 0, 1.75, .10, 3)
    for i, x in enumerate((-.96, -.64, -.32, 0, .32, .64, .96)):
        hx_bunch(mb, R, x, -.01, 1.72, R.uniform(.66, .80), (HB_DRY[0], HB_DRY[1], HB_DRY[3], HB_DRY[1], HB_DRY[2], HB_PURPLE, HB_DRY[1])[i])
    hb_basket(mb, -.62, .04, 0, .24, .22); hb_leaves(mb, R, (-.62, .04, .18), (.18, .18, .10), 60, HB_DRY[0], .11, .036, .7)
    hx_pot(mb, R, .55, .02, 0, .14, 45); hx_pot(mb, R, .88, -.08, 0, .09, 26, '#8E4A30')
    for sg in (-1, 1): hb_moss_patch(mb, R, sg*X, -.12, .03, .14, .10, 4, .08)
    for x, y in ((-1.45, .2), (.05, .15), (1.45, -.2)): fern(mb, R, x, y, 0, .32, 4)
    cp_grass(mb, R, [(-X, -.3), (-.2, -.1), (.25, .2), (X, .3), (X+.15, -.15)], .45)
    return hx_done(mb, [((-X-.09, -.36, 0), (-X+.09, .36, 1.8)), ((X-.09, -.36, 0), (X+.09, .36, 1.8)), ((-.88, -.22, 0), (-.36, .30, .30))])


# ====================================================================== massi muschiati
def forest_herb_mossrocks(R):
    """Gruppo di massi tondi coperti di muschio, con erbe in fiore e felci: per le rive della pozza e del rio."""
    mb = MB()
    for c, s, rz in (((0, .10, .26), (1.05, .82, .66), 12), ((-.66, -.06, .15), (.62, .56, .44), -30), ((.66, -.10, .13), (.56, .50, .40), 40), ((.26, -.46, .08), (.40, .36, .26), 5), ((.46, .48, .18), (.64, .52, .50), -18)):
        with surf(mb, 'moss_stone', None, 1.6): hb_rock(mb, R, c, s, '#8A949A', rz, p=2.8, rough=.14, n=L3(12, 9, 6), m=L3(7, 5, 4))
        hb_moss_patch(mb, R, c[0], c[1], c[2]+s[2]*.44, s[0]*.30, s[1]*.30, 9, .13)
    hx_plant(mb, R, -.34, .42, 0, .22, .36, 2); hx_plant(mb, R, .86, .22, 0, .18, .24, 4); hx_plant(mb, R, -.20, -.42, 0, .14, .14, 3)
    for x, y, s in ((-.95, .22, .42), (.95, -.24, .36), (.10, .74, .44)): fern(mb, R, x, y, 0, s, 4)
    cp_grass(mb, R, [(-1.0, -.2), (-.55, -.42), (.0, -.66), (.62, -.45), (1.0, .05), (.75, .6), (-.6, .45)], .5)
    return hx_done(mb, [((-.90, -.34, 0), (.90, .66, .58))])


HERB_EXTRA = {n_: ch_seeded(f_, 9950+k_*23) for k_, (n_, f_) in enumerate((
    ("forest_herb_fence", forest_herb_fence), ("forest_herb_lamp", forest_herb_lamp), ("forest_herb_barrels", forest_herb_barrels),
    ("forest_herb_steps", forest_herb_steps), ("forest_herb_dry_fence", forest_herb_dry_fence), ("forest_herb_mossrocks", forest_herb_mossrocks)))}
BARE.update(HERB_EXTRA)                                                                           # erba e muschio gia' messi a mano
