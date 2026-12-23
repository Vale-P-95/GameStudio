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
