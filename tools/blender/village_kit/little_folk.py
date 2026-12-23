# ---- radura dei ceppi (concept 213): il rifugio delle donne del muschio in Cedar Deep
MOSS = ('#5F7A34', '#4F6B3A', '#6E8A3C'); LICHEN = '#9AA684'; NOTCH_DARK = '#2A1610'; NOTCH_LIP = '#E8B878'
def notches(mb, R, r0, r1, h, front=270., k=1.):
    """Tre tacche d'ascia parallele, in obliquo sul fianco verso front: il fondo scuro e il labbro di legno vivo."""
    o = getattr(mb, 't', None); mb.t = None; dark, lip = hx(NOTCH_DARK), hx(NOTCH_LIP); tall = min(.46, h*.55)*k; wide_ = .075*k; step = .17*k
    for j in (-1, 0, 1):
        m = L3(8, 5, 3); mid = []
        for i in range(m+1):
            t = i/m; z = h*.50+(t-.5)*tall; rr = lerp(r0, r1, (z+.25)/(h+.25))*1.075
            a = math.radians(front)+(j*step+(t-.5)*tall*.42)/rr; mid.append((a, z, rr, math.sin(math.pi*(.08+.84*t))))
        for off, wd, col, out in ((0., 1., dark, .012), (.62, .42, lip, .024)):
            vs, cs, us = [], [], []
            for a, z, rr, w in mid:
                for sg in (-1, 1):
                    q = a+(off+sg*.5*wd)*wide_*w/rr; vs.append(Vector((math.cos(q)*(rr+out*(1 if sg < 0 else .6)), math.sin(q)*(rr+out*(1 if sg < 0 else .6)), z))); us.append(uv(PLASTER, .5+.2*sg, z)); cs.append(col)
            mb.add(vs, [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(m)], us, cs, smooth=False)
    mb.t = o
def notch_stump(r, h, roots, ferns, loaf=False):
    def go(R):
        """Ceppo di cedro rosso segnato dalle tre tacche: radici, cuscini di muschio e felci; il grande porta un pane."""
        mb = MB(); r1 = r*.86; bark_log(mb, R, (0, 0, -.25), (0, 0, h), r, r1, seg=4)
        for i in range(roots):
            a = 360*i/roots+R.uniform(-12, 12)
            if 240 < a % 360 < 300: a += 50                                                       # il fronte resta libero: li' stanno le tacche
            k = R.uniform(.85, 1.2); root(mb, R, [polar(r*.62, a, h*.45*k), polar(r*.96, a+2, h*.22*k), polar(r*1.35, a+R.uniform(-9, 9), .04), polar(r*1.8*k, a+R.uniform(-15, 15), -.13)], .2*r*k, .03, BARK)
        notches(mb, R, r, r1, h, k=min(1., .55+r*.5))
        moss_run(mb, R, lambda t: polar(r*1.08, 320+220*t, .08+.40*h*((t*5.3) % 1)), int(16*r)+8, (.12*r+.06, .24*r+.09))
        moss_run(mb, R, lambda t: polar(r*(1.22+.3*((t*7.1) % 1)), 310+280*t, .04), int(12*r)+6, (.10*r+.06, .2*r+.10))
        moss_run(mb, R, lambda t: polar(r1*.78, 40+150*t, h-.01), int(5*r)+2, (.05, .13*r+.04))
        for i in range(ferns): p = polar(r*R.uniform(1.25, 1.55), 360*i/ferns+R.uniform(-20, 20)+20); fern(mb, R, p.x, p.y, 0, R.uniform(.32, .52))
        if loaf:
            with put(mb, r*.22, -r*.30, h-.005, 25, s=1.45):
                with tint(mb, '#C98A48'): lathe(mb, [(0, 0, .6), (.14, 0, .7), (.158, .035, .95), (.13, .09, 1.12), (.07, .122, 1.2), (0, .128, 1.2)], PLASTER, n=L3(20, 11, 7))
                if C.lod < 2:
                    for q in (-.055, 0, .055): cord(mb, [Vector((q-.04, -.07, .11)), Vector((q, 0, .133)), Vector((q+.04, .07, .11))], .008, '#F0CF92')
        for _ in range(L3(70, 24, 6)): blade(mb, R, (lambda p: (p.x, p.y, -.03))(polar(R.uniform(r*1.02, r*1.9), R.uniform(0, 360))), R.uniform(.08, .22), L3(.022, .045, .1), R.uniform(.2, .8), R.uniform(0, 6.28), R.choice((0, 1, 2)), .7)
        m = 12; V = [polar(r, 360*i/m, z) for z in (0, h) for i in range(m)]+[Vector((0, 0, h))]
        return mb, [('mesh', V, [(i, (i+1) % m, m+(i+1) % m, m+i) for i in range(m)]+[(m+i, m+(i+1) % m, 2*m) for i in range(m)])]
    return go
def lichen_fringe(mb, R, x0, x1, y, z, k, L=.14):
    for i in range(L3(k, k//2, k//5)):
        t = R.random(); x = lerp(x0, x1, t); l = L*R.uniform(.45, 1.25)*(.7+.6*abs(t-.5)); p = Vector((x, y+R.gauss(0, .012), z+.05*math.sin(math.pi*t)))
        lam(mb, p+Vector((0, 0, -l*.5)), Vector((R.gauss(0, .12), R.gauss(0, .05), -1)), l, .022, hx(R.choice((LICHEN, '#B3BD9A', '#85906F'))), R.uniform(.85, 1.1))
def forest_moss_door(R):
    """Porta del piccolo popolo, alta 40 cm, fra due radici: tettoia di corteccia, tenda di lichene e una lanterna di baccello."""
    mb = MB(); mound(mb, R, 0, .42, .72, .46, .62, '#4F6B3A')
    for sg in (-1, 1): root(mb, R, [(sg*.52, -.22, -.10), (sg*.34, -.07, .06), (sg*.23, -.02, .30), (sg*.13, .03, .50), (0, .10, .56+sg*.02)], .085, .045, BARK)
    for i in range(5):
        x = -.136+.068*i; top = .40-.055*(x/.136)**2
        with tint(mb, ('#8A5A36', '#7A4E30', '#94633C')[i % 3]): plank(mb, R, (x, -.015, top/2), (.064, .03, top))
    with tint(mb, '#3A2A1E'):
        for z in (.09, .27): plank(mb, R, (0, -.036, z), (.32, .012, .022))
    with put(mb, .085, -.042, .18): lathe(mb, [(0, -.012, .8), (.016, -.008, .9), (.018, 0, 1.1), (0, .012, 1.)], PLASTER, n=L3(9, 6, 4))
    with tint(mb, '#9A5A38'):
        for i in range(7): x = -.24+.08*i; plank(mb, R, (x, -.075, .475-.10*(x/.24)**2), (.085, .17, .022), bev=.006)
    lichen_fringe(mb, R, -.27, .27, -.15, .455, 70, .13)
    moss_run(mb, R, lambda t: Vector((lerp(-.28, .28, t), -.02+.05*math.sin(9*t), .52-.12*(2*t-1)**2)), 12, (.06, .13))
    cord(mb, [Vector((-.34, -.07, .62)), Vector((-.43, -.13, .60)), Vector((-.44, -.14, .52))], .008, '#6E4F38')
    with put(mb, -.44, -.14, .38):
        lathe(mb, [(0, 0, 1.), (.035, .025, 1.), (.058, .065, 1.), (.045, .11, 1.), (.018, .132, 1.), (0, .137, 1.)], LITC, n=L3(12, 8, 6))
        with tint(mb, '#6E4F38'): lathe(mb, [(0, .128, .7), (.04, .13, .8), (.012, .165, 1.), (0, .17, .8)], PLASTER, n=L3(9, 6, 4))
    for i in range(L3(5, 3, 2)):
        with tint(mb, R.choice(('#7E8494', '#8C90A0'))): boulder(mb, R, (-.16+.08*i+R.gauss(0, .02), -.20-.07*(i % 2), .0), (.11, .09, .045))
    for a, q, s_ in ((200, .62, .30), (340, .60, .34), (20, .66, .28)): p = polar(q, a); fern(mb, R, p.x, p.y+.1, 0, s_)
    for _ in range(L3(50, 18, 5)): blade(mb, R, (R.uniform(-.65, .65), R.uniform(-.22, .05), -.02), R.uniform(.06, .15), L3(.018, .04, .08), R.uniform(.2, .8), R.uniform(0, 6.28), R.choice((0, 1, 2)), .7)
    return mb, [((-.5, -.05, 0), (.5, .7, .45))]
def forest_herb_rack(R):
    """Stenditoio delle erbe: due forcelle, un bastone e mazzetti appesi a seccare."""
    mb = MB()
    with tint(mb, '#8A5A38'):
        for x in (-.42, .42):
            log(mb, R, (x, 0, -.12), (x*1.02, R.gauss(0, .02), .60), .028, .022, wob=.2, seg=2)
            for sg in (-1, 1): log(mb, R, (x*1.02, 0, .58), (x*1.02+sg*.05, 0, .68), .018, .01, wob=.15, seg=1)
        log(mb, R, (-.52, 0, .615), (.52, 0, .605), .018, .016, wob=.2, seg=4)
    for i, c in enumerate(('#7E8F3A', '#9AA05A', '#A84A34', '#6E7F34', '#B89A4A', '#8A9A48')):
        x = -.31+.124*i; cord(mb, [Vector((x, 0, .605)), Vector((x, 0, .54))], .005)
        for _ in range(L3(26, 12, 4)): lam(mb, Vector((x+R.gauss(0, .017), R.gauss(0, .017), .48+R.gauss(0, .025))), Vector((R.gauss(0, .3), R.gauss(0, .3), -1)), R.uniform(.07, .13), .024, hx(c), R.uniform(.75, 1.1))
    moss_run(mb, R, lambda t: Vector((-.42 if t < .5 else .42, 0, .0)), 4, (.06, .10))
    return mb, [((-.46, -.04, 0), (.46, .04, .6))]
FOLK = {"forest_notch_stump_big": notch_stump(1.0, .74, 9, 4, loaf=True), "forest_notch_stump_a": notch_stump(.46, .66, 6, 2), "forest_notch_stump_b": notch_stump(.38, .44, 5, 2), "forest_notch_stump_c": notch_stump(.43, .98, 6, 1),
        "forest_moss_door": forest_moss_door, "forest_herb_rack": forest_herb_rack}
# ---- mercatino del piccolo popolo sotto il ponte di Stillmere (concept 210)
def disc_leaf(mb, R, c, rx, ry, tilt, col, sag=.05):
    """Foglia di ninfea tesa a tettoia: disco a spicchi, con lo spacco e le nervature piu' chiare."""
    o = getattr(mb, 't', None); mb.t = None; n, m = L3(22, 12, 8), L3(4, 2, 1); gap = .45; base = hx(col); vs, us, cs = [], [], []; a0 = R.uniform(-.4, .4)
    for j in range(m+1):
        for i in range(n+1):
            a = a0+gap/2+(2*math.pi-gap)*i/n+math.pi/2; t = j/m; x, y = math.cos(a)*rx*t, math.sin(a)*ry*t
            vs.append(Vector(c)+Vector((x, y, tilt*y/ry+sag*(1-t*t)-.035*t**6+.012*n3((x*9, y*9, 0), 1.)))); us.append(uv(PLASTER, .5+.4*t*math.cos(a), .5+.4*t*math.sin(a)))
            cs.append(tuple(z*((1.25 if i % max(1, n//7) == 0 and t > .1 else 1.)*(1.1-.3*t*t)) for z in base))
    mb.add(vs, [(j*(n+1)+i, (j+1)*(n+1)+i, (j+1)*(n+1)+i+1, j*(n+1)+i+1) for j in range(m) for i in range(n)], us, cs, mat=2); mb.t = o
def snail(mb, R, p, s, col='#B98A55'):
    """Guscio di chiocciola in piedi: spirale che si stringe, con le righe piu' scure."""
    p = Vector(p); turns = 2.35; m = L3(46, 26, 14)
    P_ = []
    for i in range(m+1):
        t = i/m; a = 2*math.pi*turns*t; rr = s*.66*(1-t)**1.05
        P_.append(p+Vector((math.cos(a)*rr, -.42*s*t, s*.66+math.sin(a)*rr)))
    P_ = [p+Vector((s*1.12, .02, s*.10)), p+Vector((s*.92, 0, s*.22))]+P_
    limb(mb, R, P_, lambda t: s*(.27*(1-t)**.95+.03), col, 12, .02, .03, 0., 3)
    for k in range(3, m-6, L3(5, 6, 7)):
        a = P_[k]; d = (P_[k+1]-P_[k-1]).normalized(); u = d.orthogonal().normalized(); v = d.cross(u); rr = s*(.27*(1-k/m)**.95+.03)*1.05
        if C.lod < 2: cord(mb, [a+(u*math.cos(6.283*i/10)+v*math.sin(6.283*i/10))*rr for i in range(11)], .004+.008*s*(1-k/m), '#E8CF9C' if k % 2 else '#7A4A2C')
def reed_post(mb, R, x, y, h):
    for i in range(L3(4, 3, 1)):
        dx, dy = R.gauss(0, .011), R.gauss(0, .011)
        with tint(mb, R.choice(('#B89A5A', '#A88A48', '#C4AA68'))): log(mb, R, (x+dx, y+dy, -.06), (x+dx*1.8, y+dy*1.8, h+R.uniform(-.02, .08)), .011, .007, wob=.1, seg=1)
    if C.lod < 2: cord(mb, [Vector((x+math.cos(6.283*i/8)*.028, y+math.sin(6.283*i/8)*.028, h*.72)) for i in range(9)], .006, '#8A6E42')
def pod(mb, R, p, s=1.):
    """Lanterna di baccello secco: la cella accesa dell'atlante, con le nervature scure."""
    with put(mb, p[0], p[1], p[2], s=s):
        lathe(mb, [(0, 0, 1.), (.028, .018, 1.), (.046, .05, 1.), (.037, .088, 1.), (.014, .107, 1.), (0, .11, 1.)], LITC, n=L3(12, 8, 6))
        if C.lod < 2:
            for k in range(6): a = 6.283*k/6; cord(mb, [Vector((math.cos(a)*r, math.sin(a)*r, z)) for r, z in ((.006, -.002), (.030, .018), (.048, .05), (.039, .088), (.008, .112))], .0028, '#7A5A34')
def wares(mb, R, x, y, z, kind):
    if kind == 'cream':
        for i in range(3):
            with put(mb, x+.055*i, y+R.gauss(0, .008), z):
                with tint(mb, '#A8AEB4'): lathe(mb, [(0, 0, .7), (.020, 0, .8), (.025, .034, 1.1), (.022, .036, .6)], PLASTER, n=L3(10, 7, 5))
                with tint(mb, '#F2E8CE'): lathe(mb, [(.022, .030, 1.), (.013, .046, 1.1), (0, .052, 1.1)], PLASTER, n=L3(10, 7, 5))
    elif kind == 'beads':
        with put(mb, x+.04, y, z), tint(mb, '#8A5A36'): lathe(mb, [(0, 0, .7), (.040, 0, .8), (.052, .020, 1.), (.046, .022, .6), (0, .012, .4)], PLASTER, n=L3(14, 9, 6))
        for i in range(L3(26, 12, 4)):
            with put(mb, x+.04+R.gauss(0, .016), y+R.gauss(0, .016), z+.020+R.uniform(0, .008)), tint(mb, R.choice(('#4E7FB0', '#C65A44', '#E0B24C', '#7FA66A', '#E9E2D2'))): lathe(mb, [(0, 0, .8), (.0065, .006, 1.1), (0, .012, 1.)], PLASTER, n=6)
    else:
        for i in range(3):
            with put(mb, x+.05*i, y+R.gauss(0, .01), z):
                with tint(mb, '#C9A678'): lathe(mb, [(0, 0, .8), (.022, .001, 1.), (.010, .006, .8), (.010, .042, .8), (.022, .048, 1.1), (0, .05, .9)], PLASTER, n=L3(10, 7, 5))
                with tint(mb, R.choice(('#E9E2D2', '#A9C4CC', '#C98A8A'))): lathe(mb, [(.012, .008, 1.), (.018, .025, 1.1), (.012, .040, 1.)], PLASTER, n=L3(10, 7, 5))
def stall_table(mb, R, goods):
    with tint(mb, '#8A6240'):
        for x in (-.19, .19):
            for y in (-.08, .09): log(mb, R, (x, y, -.06), (x*.96, y*.96, .17), .022, .018, wob=.2, seg=1)
        for i in range(4): plank(mb, R, (0, -.09+.063*i, .185+R.uniform(-.004, .004)), (.48+R.uniform(-.02, .03), .058, .026), bev=.006)
    with tint(mb, R.choice(('#C9B06A', '#B5764E', '#8FA27A'))): plank(mb, R, (R.uniform(-.06, .06), -.05, .203), (.22, .20, .006), bev=.002); plank(mb, R, (.02, -.152, .165), (.20, .008, .075), bev=.002)
    for k, x in zip(goods, (-.19, -.01, .10)): wares(mb, R, x, -.03+R.gauss(0, .02), .206, k)
def stall_base(mb, R):
    for _ in range(L3(60, 20, 5)): blade(mb, R, (R.uniform(-.34, .34), R.uniform(-.02, .26), -.02), R.uniform(.05, .14), L3(.014, .03, .07), R.uniform(.2, .9), R.uniform(0, 6.28), R.choice((0, 1, 2)), .7)
    for i in range(L3(4, 3, 1)):
        with tint(mb, R.choice(('#7E8494', '#6E7486'))): boulder(mb, R, (R.uniform(-.36, .36), R.uniform(.10, .24), -.01), (.09, .07, .045))
def marsh_stall_leaf(R):
    """Banco del piccolo popolo con la tettoia di foglia su pali di canna."""
    mb = MB(); stall_table(mb, R, ('cream', 'beads', 'thread'))
    for x in (-.27, .27): reed_post(mb, R, x, .10, .52)
    disc_leaf(mb, R, (0, .02, .56), .39, .27, .07, '#6F8F45')
    pod(mb, R, (-.20, -.14, .37), .85); cord(mb, [Vector((-.20, -.14, .465)), Vector((-.20, -.14, .54))], .003, '#6E4F38'); snail(mb, R, (.13, .15, .17), .15); stall_base(mb, R)
    return mb, [((-.28, -.12, 0), (.28, .16, .22))]
def marsh_stall_thatch(R):
    """Banco con il tettuccio di paglia."""
    mb = MB(); stall_table(mb, R, ('thread', 'cream', 'beads'))
    for x in (-.26, .26):
        for y in (-.11, .13): reed_post(mb, R, x, y, .46)
    for i in range(L3(170, 70, 20)):
        x = R.uniform(-.34, .34); s = R.choice((-1, 1)); top = Vector((x*.8, .01, .66+R.uniform(-.012, .012))); low = Vector((x+R.gauss(0, .02), .01+s*R.uniform(.19, .25), .47+R.uniform(-.03, .02)))
        lam(mb, top.lerp(low, .5), low-top, (low-top).length*1.06, .022, hx(R.choice(('#C4A45C', '#B08F4C', '#D2B56A', '#98803E'))), R.uniform(.8, 1.1))
    with tint(mb, '#8A6E42'): log(mb, R, (-.30, .01, .665), (.30, .01, .665), .020, .020, wob=.2, seg=2)
    pod(mb, R, (.19, -.17, .34), .8); cord(mb, [Vector((.19, -.17, .43)), Vector((.19, -.19, .48))], .003, '#6E4F38'); stall_base(mb, R)
    return mb, [((-.28, -.12, 0), (.28, .16, .22))]
def marsh_stall_shell(R):
    """Banco addossato a un grande guscio di chiocciola."""
    mb = MB(); stall_table(mb, R, ('beads', 'thread', 'cream')); snail(mb, R, (-.04, .25, -.03), .36, '#C9975E')
    reed_post(mb, R, .29, .08, .60); cord(mb, [Vector((.29, .08, .60)), Vector((.22, .0, .64)), Vector((.16, -.06, .61))], .006, '#8A6E42'); pod(mb, R, (.16, -.06, .49), 1.); stall_base(mb, R)
    return mb, [((-.28, -.12, 0), (.28, .40, .3))]
def marsh_pod_post(R):
    """Lanterna su uno stelo storto, fra i sassi."""
    mb = MB()
    with tint(mb, '#7A5A34'): limb(mb, R, [(0, 0, -.08), (.03, .0, .26), (-.02, .01, .52), (.05, 0, .70), (.14, -.02, .72), (.17, -.02, .66)], lambda t: lerp(.020, .006, t), '#8A6A3C', 7, .08, .1, .3, 1)
    pod(mb, R, (.17, -.02, .545), 1.15)
    for _ in range(L3(24, 10, 3)): blade(mb, R, (R.gauss(0, .06), R.gauss(0, .06), -.02), R.uniform(.08, .2), L3(.014, .03, .07), R.uniform(.2, .8), R.uniform(0, 6.28), 1, .8)
    return mb, []
def marsh_market_stones(R):
    """Il selciato del mercatino: lastre piatte, radici e ciuffi, raggio 2,6 m."""
    mb = MB()
    for i in range(L3(105, 60, 24)):
        a = 2.4*i; q = 2.6*math.sqrt((i+.5)/L3(105, 60, 24)); x, y = math.cos(a)*q+R.gauss(0, .07), math.sin(a)*q*.8+R.gauss(0, .07); w = R.uniform(.30, .50)
        with tint(mb, R.choice(('#7E8494', '#6E7486', '#8C8A86', '#77706A'))), put(mb, x, y, -.035, R.uniform(0, 360)): boulder(mb, R, (0, 0, .02), (w, w*R.uniform(.6, .85), .075), rough=.09)
    for k in range(5):
        a = R.uniform(0, 6.28); P_ = [(math.cos(a+.25*j)*(2.5-.45*j), math.sin(a+.25*j)*(2.0-.36*j), .0 if j else -.1) for j in range(4)]
        with tint(mb, '#6E4F38'): limb(mb, R, [(x, y, z+.02*(j % 2)) for j, (x, y, z) in enumerate(P_)], lambda t: lerp(.06, .015, t), '#6E4F38', 7, .12, .1, .4, k)
    for _ in range(L3(130, 45, 8)): a, q = R.uniform(0, 6.28), R.uniform(1.4, 2.9); blade(mb, R, (math.cos(a)*q, math.sin(a)*q*.8, -.02), R.uniform(.05, .15), L3(.014, .03, .07), R.uniform(.2, .8), R.uniform(0, 6.28), R.choice((0, 1, 2)), .7)
    return mb, []
FOLK.update({"marsh_market_stones": marsh_market_stones, "marsh_stall_leaf": marsh_stall_leaf, "marsh_stall_thatch": marsh_stall_thatch, "marsh_stall_shell": marsh_stall_shell, "marsh_pod_post": marsh_pod_post})
