# ---- nuclei a ovest di Cedar Deep, tavole di dettaglio approvate il 24/12
# Angolo della sorgente (riquadro in basso a sinistra della tavola "3 angoli"): lastre di passo, vasi di erbe,
# palo dei teli, ripiano sui ceppi. Il bacino e' forest_spring_pool. Prefisso sp_ per non pestare gli altri moduli.
# Fronte verso -Y, origine al centro a terra, metri. L'erba ai piedi e' messa qui (nomi in BARE).
CORNER_SPRING = {}
SP_STONE = ('#8A8E90', '#7E8488', '#96928C', '#848A8E', '#908C84')
SP_CLOTH, SP_CLOTH_B = '#C9AE78', '#B89C68'
SP_TERRA = ('#B0522E', '#A2482A', '#BA5E34')
SP_WOODEN, SP_PEWTER, SP_BARK = '#9A5A30', '#8C96A4', '#8A4A2C'
def sp_slab(mb, R, cx, cy, rx, ry, h, col, rz=0., z0=-.02, n=None):
    """Lastra irregolare: contorno spezzato, spigolo smussato, piano appena mosso."""
    n = n or L3(13, 10, 7); a0 = R.uniform(0, 6.3); c, s = math.cos(math.radians(rz)), math.sin(math.radians(rz)); r = R.choice(STONES)
    out = []
    for i in range(n):
        a = a0+6.2832*(i+R.uniform(-.22, .22))/n; k = R.uniform(.86, 1.08); ca, sa = math.cos(a), math.sin(a)
        e = (abs(ca)**3.2+abs(sa)**3.2)**(-1/3.2)
        out.append((ca*e*rx*k, sa*e*ry*k))
    vs, cs = [], []
    for t, z, q in ((1.0, z0, .52), (1.0, h*.62, .86), (.88, h, 1.12), (.45, h*1.04, 1.0)):
        for x, y in out:
            x, y = x*t, y*t; vs.append(Vector((cx+x*c-y*s, cy+x*s+y*c, z+(R.uniform(-.006, .006) if z > z0 else 0)))); cs.append(q*R.uniform(.92, 1.08))
    vs.append(Vector((cx, cy, h*1.02))); cs.append(1.05)
    F = [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(3) for i in range(n)]+[(3*n+i, 3*n+(i+1) % n, 4*n) for i in range(n)]
    with tint(mb, col): mb.add(vs, F, [uv(r, .5+.42*(v.x-cx)/(rx*1.2), .5+.42*(v.y-cy+v.z*.5)/(ry*1.3)) for v in vs], [(q, q, q) for q in cs], smooth=False)
def forest_spring_stones(R):
    """Vialetto di lastre piatte verso la vasca, con muschio e fili d'erba nelle fughe."""
    mb = MB()
    for x, y, rx, ry, h, rz in ((-1.17, -.08, .34, .29, .060, 8), (-.55, .20, .29, .25, .050, -14), (-.40, -.33, .20, .15, .040, 22),
                                (.12, -.05, .36, .30, .062, -6), (.70, .30, .27, .19, .045, 16), (.80, -.27, .31, .22, .052, -18), (1.30, .06, .23, .26, .048, 4)):
        sp_slab(mb, R, x, y, rx, ry, h, R.choice(SP_STONE), rz)
        if R.random() < .7: hb_moss_patch(mb, R, x-rx*.8, y+ry*.55, .012, .07, .05, 4, .05)
    for x, y in ((-.86, .34), (-.10, .38), (.45, -.45), (1.08, -.36), (-.85, -.42)):
        sp_slab(mb, R, x, y, R.uniform(.07, .11), R.uniform(.05, .08), .028, R.choice(SP_STONE), R.uniform(0, 180), n=L3(7, 6, 5))
    for x, y in ((-.82, .02), (-.18, .12), (.42, .12), (1.02, .24), (.45, -.22), (-1.45, .30), (1.45, -.30), (-.62, -.18)):
        hb_moss_patch(mb, R, x, y, .006, .11, .09, 3, .055)
    tufts(mb, R, [(-.86, .06), (-.16, .20), (.42, .08), (1.04, .20), (-1.42, -.36), (1.44, .36), (.20, -.42), (-.72, .46)], .26)
    cp_seed(mb); return mb, []
# ---------- vasi
def sp_pot(mb, R, x, y, r, h, col):
    """Vaso di terracotta col bordo grosso e la terra."""
    n = L3(16, 10, 7)
    with tint(mb, col): lathe(mb, [(0, 0, .5), (r*.70, 0, .6), (r*.90, h*.30, .98), (r*.97, h*.62, 1.08), (r*.90, h*.78, .9), (r*1.10, h*.81, .75), (r*1.13, h*.94, 1.18), (r*1.02, h, 1.22), (r*.86, h*.97, .7), (r*.82, h*.84, .45)], PLASTER, (x, y, 0), n=n)
    with tint(mb, '#3E2A1C'): lathe(mb, [(r*.85, h*.88, .7), (0, h*.93, 1.)], PLASTER, (x, y, 0), n=n)
def sp_flowers(mb, R, x, y, z, rad, h, k):
    for _ in range(k): hb_spike(mb, R, x+R.gauss(0, rad), y+R.gauss(0, rad), z, R.uniform(.75, 1.15)*h)
def forest_herb_pots(R):
    """Vasi di terracotta davanti alla vasca: tino cerchiato, due orci tondi, un vasetto e una cassetta di cotto."""
    mb = MB()
    # tino alto dietro a sinistra, con due cerchi di ferro
    x, y, r, h = -.38, .20, .23, .42
    sp_pot(mb, R, x, y, r, h, SP_TERRA[1])
    for z in (h*.20, h*.60): lathe(mb, [(r*.96, z-.022, .8), (r*1.02, z, 1.), (r*.99, z+.022, .9)], IRON, (x, y, 0), n=L3(16, 10, 7))
    hb_leaves(mb, R, (x, y, h-.04), (.24, .22, .25), 120, HB_LEAF, .11, .055, .8)
    # due orci davanti
    sp_pot(mb, R, -.17, -.21, .21, .31, SP_TERRA[0])
    hb_leaves(mb, R, (-.17, -.21, .27), (.20, .19, .17), 95, ('#4F8A34', '#66A040', '#3E7230'), .10, .046, .7)
    sp_pot(mb, R, .26, -.31, .16, .24, SP_TERRA[2])
    hb_leaves(mb, R, (.26, -.31, .20), (.15, .14, .15), 65, HB_LEAF, .08, .036, .7)
    # cassetta quadrata di cotto a destra
    cx, cy = .40, .13
    with put(mb, cx, cy, 0, -12):
        with tint(mb, SP_TERRA[1]):
            for sg in (-1, 1):
                plank(mb, R, (0, sg*.17, .12), (.46, .045, .24), bev=.012); plank(mb, R, (sg*.21, 0, .12), (.045, .30, .24), long=1, bev=.012)
        with tint(mb, SP_TERRA[2]):
            for sg in (-1, 1):
                plank(mb, R, (0, sg*.175, .25), (.51, .065, .05), bev=.012); plank(mb, R, (sg*.225, 0, .25), (.065, .30, .05), long=1, bev=.012)
        with tint(mb, '#3E2A1C'): lathe(mb, [(.24, .21, .8), (0, .24, 1.)], PLASTER, n=4)
    for dx, dy in ((-.11, .02), (.10, -.01)):
        hb_leaves(mb, R, (cx+dx, cy+dy, .22), (.15, .15, .22), 70, ('#5E8440', '#769A4C', '#4A6E34', '#8CA860'), .10, .038, .9)
    sp_flowers(mb, R, cx, cy+.02, .25, .09, .36, 9); sp_flowers(mb, R, -.38, .22, .40, .08, .34, 6); sp_flowers(mb, R, -.17, -.20, .30, .06, .20, 2)
    for px, py in ((-.55, -.05), (.02, .02), (.55, -.14), (.05, -.40)): hb_moss_patch(mb, R, px, py, .012, .07, .05, 3, .05)
    tufts(mb, R, [(-.60, .10), (-.40, -.25), (.04, -.47), (.46, -.28), (.66, .10), (-.10, .44), (.30, .40)], .30)
    return hb_done(mb, [((-.62, -.02, 0), (-.14, .44, .44)), ((-.40, -.44, 0), (.43, -.08, .32)), ((.14, -.10, 0), (.67, .37, .28))])
# ---------- palo dei teli
def sp_cloth(mb, R, x, y, z, w, d, drop, col, rz=0.):
    """Telo buttato su una pietra: piano in cima (z), pende davanti (verso -Y) oltre il bordo y - d."""
    c, s = math.cos(math.radians(rz)), math.sin(math.radians(rz)); sd = R.uniform(0, 9); L_ = d+drop
    def f(u, v):
        t = v*L_; px = (u-.5)*w*(1-.12*math.sin(math.pi*v)); wr = .012*math.sin(u*13+sd+v*4)+.008*math.sin(v*17+u*5)
        if t < d: py, pz = d*.5-t, z+.016+abs(wr)
        else: e = t-d; py = -d*.5-.025*min(1, e*14)-abs(wr)*.8; pz = z+.016-max(0, e-.012)
        return Vector((x+px*c-py*s, y+px*s+py*c, pz))
    cp_cloth(mb, f, L3(8, 5, 3), L3(10, 7, 4), col, out=-1, under=.75)
    cp_motif(mb, f, cp_stripe(.04, .96, .84, .89, 4), '#8E6A3C', out=-1, sub=1)
def sp_ladle(mb, R, p, tip, r=.075):
    """Mestolo di legno: coppa in p (fondo), manico fino a tip."""
    n = L3(12, 8, 6); p = Vector(p); tip = Vector(tip)
    with tint(mb, SP_WOODEN): lathe(mb, [(0, 0, .5), (r*.82, 0, .75), (r, r*.9, 1.1), (r*.94, r*1.15, 1.2), (r*.72, r*1.12, .7), (r*.6, r*.35, .4), (0, r*.3, .45)], PLASTER, tuple(p), n=n)
    lathe(mb, [(r*.93+.008, r*.40, .8), (r*.98+.008, r*.58, .9)], IRON, tuple(p), n=n)
    d = Vector((tip.x-p.x, tip.y-p.y, 0)); d = d.normalized() if d.length > 1e-3 else Vector((1, 0, 0))
    with tint(mb, '#B47A44'):
        log(mb, R, p+d*r*.8+Vector((0, 0, r*.8)), tip, .022, .018, wob=.04, seg=2)
        lathe(mb, [(0, -.03, .8), (.032, 0, 1.1), (0, .035, 1.)], PLASTER, tuple(tip), n=L3(8, 6, 4))
def forest_towel_post(R):
    """Ceppo-palo con la traversa e i teli, su un lastrone; ciotola e mestoli, un telo steso sul lastrone piu' basso."""
    mb = MB(); top = .24
    sp_slab(mb, R, .06, .05, .50, .34, top, '#85888C', 4, z0=-.04, n=L3(15, 11, 8))
    sp_slab(mb, R, -.50, -.20, .34, .27, .13, '#928E88', -14, z0=-.03, n=L3(13, 10, 7))
    px, py, H = .20, .10, top+.78
    bark_log(mb, R, (px, py, top-.04), (px, py, H), .145, .115, col=SP_BARK, seg=3, caps=(0, 1))
    with tint(mb, '#96542E'): log(mb, R, (px-.34, py, H+.06), (px+.34, py, H+.06), .078, .072, wob=.06, seg=3)
    hb_wrap(mb, px, py, H-.06, .128, 3)
    # teli sulla traversa: giu' davanti, sopra, giu' dietro
    for cx, w, a, b, col in ((px+.15, .25, .58, .34, SP_CLOTH), (px-.20, .15, .24, .18, SP_CLOTH_B)):
        rr = .092; arc = math.pi*rr; tot = a+arc+b; sd = R.uniform(0, 9)
        def f(u, v, cx=cx, w=w, a=a, b=b, tot=tot, rr=rr, arc=arc, sd=sd):
            t = v*tot; x = cx+(u-.5)*w
            if t < a: e = a-t; return Vector((x+.016*math.sin(e*11+sd)*e, py-rr-.022*math.sin(u*9.5+sd)*min(1, e*4)-.012*min(1, e*4), H+.06-e))
            if t < a+arc: q = (t-a)/rr; return Vector((x, py-rr*math.cos(q), H+.06+rr*math.sin(q)))
            e = t-a-arc; return Vector((x, py+rr+.018*math.sin(u*8+sd)*min(1, e*4), H+.06-e))
        cp_cloth(mb, f, L3(7, 4, 3), L3(18, 11, 6), col, out=1, under=.75)
        cp_motif(mb, f, cp_stripe(.05, .95, .05, .08, 3), '#8E6A3C', sub=1)
        cp_motif(mb, f, cp_stripe(.05, .95, .93, .96, 3), "#8E6A3C", sub=1)
    # telo steso sul lastrone basso
    sp_cloth(mb, R, -.50, -.22, .135, .34, .30, .11, SP_CLOTH, 12)
    # ciotola con manico ritto, mestolo appoggiato al lastrone e mestolino sul telo
    sp_ladle(mb, R, (-.19, -.11, top+.004), (-.17, -.06, top+.34), .095)
    sp_ladle(mb, R, (.62, -.42, .005), (.36, -.12, .64), .085)
    hb_bowl(mb, -.55, -.19, .168, .065, SP_WOODEN, '#5A3A22')
    with tint(mb, '#B47A44'): log(mb, R, (-.50, -.21, .208), (-.34, -.28, .205), .016, .014, wob=.04, seg=1)
    for x, y, z, rx in ((-.34, .20, top+.005, .10), (.40, .28, top+.005, .09), (-.74, -.08, .135, .07), (.46, -.22, top-.01, .08)): hb_moss_patch(mb, R, x, y, z, rx, .06, 4, .055)
    for x, y in ((-.30, .40), (.52, .20), (-.80, -.36), (-.20, -.44)): hb_moss_patch(mb, R, x, y, .02, .11, .08, 3, .07)
    tufts(mb, R, [(-.86, -.20), (-.62, -.50), (-.22, -.46), (.28, -.38), (.62, .02), (.50, .38), (-.36, .40), (.0, .42)], .30)
    return hb_done(mb, [((-.44, -.28, 0), (.56, .38, top)), ((-.82, -.45, 0), (-.20, .05, .13)), ((px-.15, py-.15, top), (px+.15, py+.15, H+.15))])
# ---------- ripiano sui ceppi
def sp_stump(mb, R, x, y, r, h, roots=6):
    bark_log(mb, R, (x, y, -.08), (x, y, h), r*1.04, r*.94, seg=3, col=SP_BARK, caps=(0, 1))
    for i in range(roots):
        a = 360*i/roots+R.uniform(-16, 16); k = R.uniform(.85, 1.1); o = Vector((x, y, 0))
        root(mb, R, [o+polar(r*.80, a, h*.42*k), o+polar(r*1.04, a+4, h*.16*k), o+polar(r*1.36*k, a+R.uniform(-10, 10), -.01)], .065, .018, '#94502F')
def sp_crate(mb, R, L, W, H):
    """Cassetta col telaio e la saetta sulle quattro facce (origine al centro del fondo)."""
    with tint(mb, '#8A4A28'):
        for i in range(3):
            z = H*(i+.5)/3
            for sg in (-1, 1):
                hb_box(mb, R, (0, sg*(W/2-.025), z), (L-.05, .03, H/3-.012), 0); hb_box(mb, R, (sg*(L/2-.025), 0, z), (.03, W-.05, H/3-.012), 1)
    with tint(mb, '#A86034'):
        for i in range(3): plank(mb, R, (0, W*(i-1)/3, H-.012), (L-.02, W/3-.008, .03), bev=.006)
        for x in (-L/2+.022, L/2-.022):
            for y in (-W/2+.022, W/2-.022): plank(mb, R, (x, y, H/2), (.055, .055, H), long=2, bev=.01)
        for rz, l, d in ((0, L, W), (180, L, W), (90, W, L), (-90, W, L)):
            with put(mb, 0, 0, 0, rz):
                for z in (.028, H-.028): hb_box(mb, R, (0, -d/2+.006, z), (l-.09, .032, .052), 0)
    for rz, l, d in ((0, L, W), (180, L, W), (90, W, L), (-90, W, L)):
        with put(mb, 0, -0, 0, rz), tint(mb, '#A86034'):
            with put(mb, 0, -d/2+.006, 0): beam(mb, R, (-l/2+.06, .06), (l/2-.06, H-.06), .052, .030)
def sp_jug(mb, R, x, y, z, s=1.):
    """Brocca di peltro: piede, pancia, collo, becco e manico."""
    n = L3(16, 10, 7)
    with tint(mb, SP_PEWTER): lathe(mb, [(0, 0, .5), (.098*s, 0, .7), (.105*s, .02*s, 1.1), (.088*s, .04*s, .7), (.108*s, .11*s, 1.15), (.092*s, .19*s, 1.25), (.058*s, .24*s, .9), (.060*s, .27*s, 1.), (.078*s, .33*s, 1.3), (.064*s, .325*s, .6), (.048*s, .27*s, .4), (0, .27*s, .35)], PLASTER, (x, y, z), n=n)
    with tint(mb, SP_PEWTER):
        cord(mb, [Vector((x+a*s, y, z+b*s)) for a, b in ((.066, .30), (.14, .29), (.165, .21), (.145, .13), (.098, .085))], .014*s, '#8C96A4')
        cp_flat(mb, [(x-.062*s, y-.028*s, z+.318*s), (x-.062*s, y+.028*s, z+.318*s), (x-.118*s, y, z+.338*s), (x-.062*s, y, z+.29*s)], [(0, 2, 1), (0, 3, 2), (1, 2, 3), (0, 1, 3)], SP_PEWTER, 1.1)
def forest_spring_store(R):
    """Ripiano della sorgente: ceppo largo con cassetta, brocca di peltro e telo piegato; ceppo piu' alto dietro con barile e orcio."""
    mb = MB()
    h1, h2 = .48, .66
    sp_stump(mb, R, -.20, -.08, .38, h1, 7)
    sp_stump(mb, R, .36, .26, .27, h2, 5)
    with put(mb, -.34, -.02, h1+.012, 14): sp_crate(mb, R, .40, .34, .30)
    sp_jug(mb, R, .03, -.20, h1+.008, 1.0)
    # telo piegato
    for i, (w, d, col) in enumerate(((.24, .18, SP_CLOTH_B), (.22, .17, SP_CLOTH), (.19, .15, '#D4BC88'))):
        cp_puff(mb, R, (-.15+.008*i, -.31, h1+.024+.028*i), (w, d, .045), col, p=4.5, n=L3(12, 8, 6), m=L3(5, 4, 3), rz=-14+6*i)
    sp_cloth(mb, R, -.08, -.33, h1+.085, .12, .09, .14, SP_CLOTH, -8)
    with put(mb, .32, .27, h2+.008): barrel(mb, R, .19, .42, col=SP_WOODEN)
    hb_leaves(mb, R, (.32, .27, h2+.37), (.11, .11, .12), 34, HB_LEAF, .09, .036, .9)
    hb_jar(mb, R, .50, .08, h2+.005, .058, .15, '#A8603A', False)
    for x, y, s in ((.20, -.38, .085), (.30, -.42, .06), (.27, -.30, .05)): cp_mushroom(mb, R, (x, y, s*1.0), s, '#9A3E22')
    for x, y in ((-.62, -.20), (-.20, -.50), (.55, .0), (.05, .40)): hb_moss_patch(mb, R, x, y, .02, .12, .09, 4, .065)
    fern(mb, R, -.64, .12, 0, .30, 5); fern(mb, R, .66, .30, 0, .28, 5)
    tufts(mb, R, [(-.70, -.34), (-.34, -.56), (.04, -.52), (.50, -.20), (.68, .12), (-.50, .34), (.20, .54)], .30)
    return hb_done(mb, [((-.58, -.46, 0), (.18, .30, h1)), ((-.54, -.22, h1), (-.13, .17, h1+.31)), ((.09, .0, 0), (.62, .52, h2)), ((.12, .07, h2), (.52, .47, h2+.42))])
CORNER_SPRING = {n_: ch_seeded(f_, 9900+k_*19) for k_, (n_, f_) in enumerate((
    ("forest_spring_stones", forest_spring_stones), ("forest_herb_pots", forest_herb_pots), ("forest_towel_post", forest_towel_post), ("forest_spring_store", forest_spring_store)))}
BARE.update(CORNER_SPRING)
