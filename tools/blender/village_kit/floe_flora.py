# ---------- The Floe: fiori di gelo, arbusti, licheni, erbe, piumini e funghi della tundra (tavola concept 174)
def petal(mb, p, d, L, w, col, k=1.):
    """Petalo di gelo: lama a rombo nella superficie del ghiaccio."""
    d = Vector(d).normalized(); s_ = d.cross(Vector((0, 0, 1))); s_ = s_.normalized() if s_.length > .05 else Vector((1, 0, 0)); n = s_.cross(d).normalized(); p = Vector(p); o = getattr(mb, 't', None); mb.t = None
    V_ = [p, p+d*L*.5+s_*w+n*L*.04, p+d*L, p+d*L*.5-s_*w+n*L*.04, p+d*L*.5-n*w*.35]
    mb.add(V_, [(0, 1, 2), (0, 2, 3), (1, 0, 4), (2, 1, 4), (3, 2, 4), (0, 3, 4)], [uv(PLASTER, .5, .5)]*5, [tuple(min(1.6, z*q*k) for z in col) for q in (.7, 1.15, 1.45, 1.0, .85)], smooth=False); mb.t = o
def stalk(mb, R, P_, r0, r1, col, n=5):
    return limb(mb, R, P_, lambda t: lerp(r0, r1, t), col, n=n, seg=.09, groove=.05, twist=0)
def floe_frost_flowers(R):
    """Fiori di gelo: stelle di ghiaccio a sei petali su steli pallidi, da una lastra."""
    mb = MB(); ice_slab(mb, R, 0, 0, .55, .46, .02, .08, R.uniform(0, 180), 0, False)
    def flowers():
        for i in range(L3(9, 6, 4)):
            a = 2.4*i; q = .36*math.sqrt(i/L3(9, 6, 4)); base = Vector((math.cos(a)*q, math.sin(a)*q, 0)); h = R.uniform(.28, .68); top = base+Vector((math.cos(a)*h*.22, math.sin(a)*h*.22, h))
            stalk(mb, R, [base, base.lerp(top, .5)+Vector((math.cos(a)*.03, math.sin(a)*.03, .02)), top], .014, .008, '#B8DCF0')
            ax = Vector((math.cos(a)*.45+R.uniform(-.2, .2), math.sin(a)*.45+R.uniform(-.2, .2), 1)).normalized(); e1 = ax.orthogonal().normalized(); e2 = ax.cross(e1); L = R.uniform(.11, .18); bud = i % 4 == 3
            for k in range(6): g = 1.047*k; petal(mb, top, (e1*math.cos(g)+e2*math.sin(g))*(.3 if bud else 1)+ax*(1.1 if bud else .35), L, L*.20, hx(R.choice(('#E4F4FF', '#BFE4FA', '#9FD2F4'))))
            for k in range(L3(3, 0, 0)): petal(mb, top, ax+e1*R.uniform(-.3, .3)+e2*R.uniform(-.3, .3), L*.55, .010, hx('#FFFFFF'))
            for k in range(2): petal(mb, base+Vector((0, 0, h*.12*k)), (math.cos(a+2*k)*.5, math.sin(a+2*k)*.5, 1), h*.6, .018, hx('#9CC8E8'), .9)
    painted(mb, M_ICE, flowers)
    for i in range(3): snow_heap(mb, R, R.uniform(-.35, .35), R.uniform(-.3, .3), .18, .14, .05, R.uniform(0, 180))
    return mb, []
def leaf_tuft(mb, R, q, cols, k, L, w, spread=.09):
    for _ in range(L3(k, k//2, 3)):
        v = Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(.5, .7))).normalized(); lam(mb, q+v*R.uniform(0, spread), v, R.uniform(*L)*L3(1, 1.3, 2.), w*L3(1, 1.4, 2.4), hx(R.choice(cols)), R.uniform(.8, 1.2))
def shrub(kind):
    def go(R):
        """Arbusto nano della tundra, largo 1,4 m: legno contorto e foglie tonde (a = blu con gelo, b = salvia)."""
        mb = MB(); cols = ('#2F5C8C', '#3E74A4', '#27496E', '#5C90B4') if kind == 'a' else ('#6E8A5C', '#88A070', '#57704A', '#A8B488')
        for i in range(L3(9, 7, 4)):
            a = 2.4*i+R.uniform(-.3, .3); r = R.uniform(.35, .70); h = R.uniform(.35, .78)*(1.15-r*.5)
            Q = painted(mb, M_WOOD, lambda: stalk(mb, R, [(R.uniform(-.05, .05), R.uniform(-.05, .05), -.04), (math.cos(a+.7)*r*.3, math.sin(a+.7)*r*.3, h*.55), (math.cos(a)*r*.7, math.sin(a)*r*.7, h*.7), (math.cos(a-.3)*r, math.sin(a-.3)*r, h)], .045, .008, R.choice((DEAD, DEAD_D)), 6))
            for t in (.55, .8, 1.): q = Q[int(t*(len(Q)-1))]; leaf_tuft(mb, R, q, cols, 22, (.06, .11), .030)
            if kind == 'a' and C.lod < 2 and i % 2: snow_heap(mb, R, Q[-1].x, Q[-1].y, .11, .09, .05, R.uniform(0, 180), Q[-1].z+.02)
            if C.lod == 0:
                for t in (.4, .65): q = Q[int(t*(len(Q)-1))]; e = q+Vector((R.uniform(-.2, .2), R.uniform(-.2, .2), R.uniform(.05, .2))); stalk(mb, R, [q, q.lerp(e, .5)+Vector((0, 0, .03)), e], .012, .004, DEAD_D); leaf_tuft(mb, R, e, cols, 8, (.05, .09), .026, .04)
        blade(mb, R, (0, 0, -.1), .03, .01, 0, 0, 1, 1.); return mb, []
    return go
def lichen(kind):
    def go(R):
        """Licheni a rosette arricciate su un sasso piatto, 1,2 m (a = rosso ruggine, b = oro)."""
        mb = MB(); cols = ('#A8321C', '#C24824', '#8A2416', '#D0602C') if kind == 'a' else ('#D89A20', '#E8B830', '#B87C18', '#F0CC58')
        slate(mb, lambda: boulder(mb, R, (0, 0, -.06), (1.25, 1.0, .30), rough=.10))
        for i in range(L3(26, 16, 9)):
            a = 2.4*i; q = .46*math.sqrt(i/L3(26, 16, 9)); c = Vector((math.cos(a)*q*1.1, math.sin(a)*q*.9, .085+.05*(1-q*2)+R.uniform(0, .015))); r = R.uniform(.09, .17); n = L3(14, 9, 6); col = hx(R.choice(cols)); sd = R.uniform(0, 90)
            vs, cs = [c+Vector((0, 0, .012))], [tuple(z*.7 for z in col)]
            for j, (t, up, sh) in enumerate(((.55, .022, 1.0), (1., .040, 1.35))):
                for k in range(n): g = 6.283*k/n; rr = r*t*(1+.55*n3((math.cos(g)*2.6, math.sin(g)*2.6, sd), 1.)); vs.append(c+Vector((math.cos(g)*rr, math.sin(g)*rr, up*(1+1.2*n3((g*3, sd, j), 1.))))); cs.append(tuple(min(1.6, z*sh*R.uniform(.85, 1.15)) for z in col))
            o = mb.t if hasattr(mb, 't') else None; mb.t = None
            mb.add(vs, [(0, 1+k, 1+(k+1) % n) for k in range(n)]+[(1+k, 1+n+k, 1+n+(k+1) % n, 1+(k+1) % n) for k in range(n)], [uv(PLASTER, .5, .5)]*len(vs), cs, mat=2); mb.t = o
        for i in range(2): snow_heap(mb, R, R.uniform(-.55, .55), R.choice((-.45, .45)), .20, .14, .07, R.uniform(0, 180))
        blade(mb, R, (0, 0, -.1), .03, .01, 0, 0, 1, 1.); return mb, []
    return go
def ball(mb, R, c, r, col, k=1., n=None, rough=0., slot=2):
    n = n or L3(9, 7, 5); m = max(3, n//2+1); vs, cs = [], []; c = Vector(c); base = hx(col); o = getattr(mb, 't', None); mb.t = None
    for j in range(m+1):
        t = math.pi*j/m
        for i in range(n): a = 6.283*i/n; q = r*(1+rough*R.uniform(-1, 1)); vs.append(c+Vector((math.cos(a)*math.sin(t)*q, math.sin(a)*math.sin(t)*q, -math.cos(t)*q))); cs.append(tuple(min(1.6, z*k*(.72+.55*j/m)) for z in base))
    mb.add(vs, [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(m) for i in range(n)], [uv(PLASTER, .5, .5)]*len(vs), cs, mat=slot); mb.t = o
def floe_berry_bush(R):
    """Cuscino di foglie coriacee scure con bacche rosse a grappoli e neve sopra, 1,3 m."""
    mb = MB()
    for i in range(L3(60, 30, 14)):
        a = 2.4*i; q = .62*math.sqrt(i/L3(60, 30, 14)); c = Vector((math.cos(a)*q, math.sin(a)*q*.8, .05+.16*(1-(q/.65)**2)+R.uniform(-.02, .03))); leaf_tuft(mb, R, c, ('#1F4A3C', '#2C5E48', '#3A6E56', '#173A34'), 11, (.05, .09), .030, .05)
    for i in range(L3(10, 7, 4)):
        a = R.uniform(0, 6.28); q = R.uniform(.15, .66); c = Vector((math.cos(a)*q, math.sin(a)*q*.8, .10+.18*(1-(q/.68)**2)))
        for j in range(L3(5, 3, 2)): p = c+Vector((R.uniform(-.05, .05), R.uniform(-.05, .05), R.uniform(-.025, .035))); ball(mb, R, p, R.uniform(.026, .036), '#C8181C', 1.1); C.lod == 0 and ball(mb, R, p+Vector((-.012, -.012, .022)), .008, '#FFD8C8', 1.3, 5)
    for i in range(L3(4, 3, 2)): a = R.uniform(0, 6.28); snow_heap(mb, R, math.cos(a)*.28, math.sin(a)*.22, R.uniform(.13, .24), R.uniform(.11, .18), R.uniform(.05, .09), R.uniform(0, 180), .19)
    blade(mb, R, (0, 0, -.1), .03, .01, 0, 0, 1, 1.); return mb, []
def floe_cotton_grass(R):
    """Erioforo: fili secchi e piumini bianchi in cima agli steli."""
    mb = MB()
    for i in range(L3(80, 36, 14)):
        a = R.uniform(0, 6.28); d = R.uniform(.1, .75); L = R.uniform(.22, .55); p = Vector((R.gauss(0, .10), R.gauss(0, .10), -.03)); lam(mb, p, Vector((math.cos(a)*d, math.sin(a)*d, 1)), L, L3(.012, .018, .04), hx(R.choice(('#C4A45C', '#D8BC74', '#A88C50', '#8A9A70'))), R.uniform(.85, 1.15))
    for i in range(L3(10, 8, 5)):
        a = 2.4*i; q = .22*math.sqrt(i/10); h = R.uniform(.42, .80); base = Vector((math.cos(a)*q*.4, math.sin(a)*q*.4, -.02)); top = Vector((math.cos(a)*(q+h*.20), math.sin(a)*(q+h*.20), h)); stalk(mb, R, [base, base.lerp(top, .5)+Vector((0, 0, .06)), top], .008, .005, '#C8AC66', 4)
        ball(mb, R, top+Vector((0, 0, .035)), R.uniform(.045, .065), '#F4F2EC', 1.25, L3(9, 7, 5), .18, 0)
        for j in range(L3(26, 8, 0)): v = Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(.2, 1))).normalized(); lam(mb, top+Vector((0, 0, .035))+v*.035, v, R.uniform(.03, .055), .006, hx('#FFFDF6'), 1.3)
    return mb, []
def fl_grass_tuft(kind):
    def go(R):
        """Ciuffo alto 0,8 m di fili lunghi e ricurvi (a = paglia d'oro, b = verde azzurro)."""
        mb = MB(); cols = ('#C89C48', '#E0BC6C', '#A87E38', '#EED494') if kind == 'a' else ('#4E8486', '#6AA09C', '#3C6A74', '#A8BC8C')
        for i in range(L3(150, 60, 18)):
            a = R.uniform(0, 6.28); r = abs(R.gauss(0, .11)); d = Vector((math.cos(a), math.sin(a), 0)); h = R.uniform(.35, .85); bend = R.uniform(.25, .9)*h; p = d*r+Vector((0, 0, -.04)); m = p+d*bend*.35+Vector((0, 0, h*.72)); t = p+d*bend+Vector((0, 0, h*R.uniform(.62, 1.))); s_ = d.cross(Vector((0, 0, 1)))*L3(.009, .015, .035); col = hx(R.choice(cols)); k = R.uniform(.85, 1.18)
            o = getattr(mb, 't', None); mb.t = None; mb.add([p-s_, p+s_, m+s_*.75, m-s_*.75, t], [(0, 1, 2, 3), (3, 2, 4)], [uv(PLASTER, .5, .5)]*5, [tuple(min(1.6, z*q*k) for z in col) for q in (.55, .55, 1.05, 1.05, 1.4)], mat=2, smooth=False); mb.t = o
            if kind == 'a' and i % 9 == 0: ball(mb, R, t, .016, '#D8BC74', 1.1, 5)
        snow_heap(mb, R, 0, 0, .26, .22, .05, R.uniform(0, 180)); return mb, []
    return go
def cap(mb, R, c, r, h, cols, tilt=0, rz=0, half=False):
    """Cappello di fungo a fasce; half = mensola a ventaglio sul legno."""
    n = L3(18, 11, 7); A = [(math.pi*(i/n-.5) if half else 6.283*i/n) for i in range(n+1)]; vs, cs = [], []; sd = R.uniform(0, 90)
    rings = ((0, h), (.45, h*.82), (.78, h*.55), (1., h*.08), (.82, -h*.10), (0, -h*.18))
    for j, (t, z) in enumerate(rings):
        col = hx(cols[min(j, len(cols)-1)])
        for a in A: q = r*t*(1+.16*n3((math.cos(a)*3, math.sin(a)*3, sd), 1.)); vs.append(Vector((math.cos(a)*q, math.sin(a)*q, z))); cs.append(tuple(min(1.6, v*R.uniform(.92, 1.1)) for v in col))
    m = n+1; o = getattr(mb, 't', None); mb.t = None
    with put(mb, *c, rz, tilt): mb.add(vs, [(j*m+i, j*m+i+1, (j+1)*m+i+1, (j+1)*m+i) for j in range(len(rings)-1) for i in range(n)], [uv(PLASTER, .5, .5)]*len(vs), cs, mat=2)
    mb.t = o
def floe_fungus_log(R):
    """Ramo caduto di 1,8 m, legato con un osso, coperto di funghi a mensola e di funghetti azzurri."""
    mb = MB(); axis = [(-.9, .05, .13), (-.3, -.03, .17), (.35, .02, .16), (.9, .0, .22)]; woody(mb, R, axis, .17, .12, '#968974', n=12, groove=.24, twist=.6, frost=.6, tip=False)
    for x, y in ((-.55, .02), (.62, .0)): woody(mb, R, [(x, y, .2), (x+.12, y+.14, .34), (x+.30, y+.20, .46)], .06, .008, n=7)
    painted(mb, M_BONE, lambda: bone(mb, R, [(-.20, -.26, .30), (-.02, -.02, .36), (.16, .22, .30)], (.055, .032, .050), TUSK, seg=L3(4, 2, 1))); fl_lash(mb, (-.03, 0, .2), (1, 0, 0), .19, 3, .022)
    B = ('#4A7CA8', '#7CB0D0', '#B8DCE8', '#E8F4F4', '#C8D8D8', '#A8B8B8')
    for x, sg, z, r in ((.10, -1, .22, .17), (.24, -1, .15, .14), (.40, -1, .24, .11), (-.45, -1, .20, .13), (-.60, 1, .18, .10), (.55, 1, .20, .15), (.70, -1, .15, .09)): cap(mb, R, (x, sg*.13, z), r, r*.28, B, -.12*sg, sg*90, True)
    for i, (x, y, h, r) in enumerate(((.28, .08, .34, .11), (.40, .14, .24, .08), (.50, .06, .17, .06), (-.66, -.14, .20, .07), (-.74, -.10, .12, .045), (.18, .12, .16, .05))):
        stalk(mb, R, [(x, y, .2), (x+.01, y+.01, .2+h*.5), (x+.02, y, .2+h)], r*.26, r*.20, '#D8D0BC', 7); cap(mb, R, (x+.02, y, .2+h), r, r*.62, ('#3E6C9C', '#4E84B0', '#8CB8D4', '#D8E8F0', '#B8B0A0', '#988C78'))
    for i in range(3): snow_heap(mb, R, R.uniform(-.8, .8), R.uniform(-.2, .2), .22, .17, .07, R.uniform(0, 180))
    blade(mb, R, (0, 0, -.1), .03, .01, 0, 0, 1, 1.); return mb, []
def floe_moss_mound(R):
    """Cuscini di muschio verde e azzurro a grappolo, 1,3 m, con sassi e neve."""
    mb = MB()
    for i in range(L3(13, 10, 6)):
        a = 2.4*i; q = .55*math.sqrt(i/L3(13, 10, 6)); moss(mb, R, (math.cos(a)*q, math.sin(a)*q*.8, .05), R.uniform(.13, .165), R.choice(('#557A34', '#6E9440', '#3E7458', '#7CA0A0', '#8CA048')), .75, 0, .8)
    for i in range(L3(8, 5, 3)): a = R.uniform(0, 6.28); s_ = R.uniform(.09, .18); slate(mb, lambda: boulder(mb, R, (math.cos(a)*.66, math.sin(a)*.52, -.03), (s_*1.4, s_*1.1, s_*.8), rough=.14))
    for i in range(3): snow_heap(mb, R, R.uniform(-.6, .6), R.uniform(-.45, .45), .16, .12, .05, R.uniform(0, 180))
    blade(mb, R, (0, 0, -.1), .03, .01, 0, 0, 1, 1.); return mb, []
def floe_blossom_cushion(R):
    """Cuscino basso di foglioline con fiori bianco azzurri, 1,2 m."""
    mb = MB()
    for i in range(L3(52, 26, 12)):
        a = 2.4*i; q = .58*math.sqrt(i/L3(52, 26, 12)); c = Vector((math.cos(a)*q, math.sin(a)*q*.8, .04+.13*(1-(q/.62)**2))); leaf_tuft(mb, R, c, ('#2C5440', '#3A6A4C', '#4E7C54'), 10, (.035, .065), .022, .045)
        if i % 2 == 0:
            f = c+Vector((R.uniform(-.04, .04), R.uniform(-.04, .04), .07))
            for k in range(5): g = 1.2566*k; lam(mb, f, Vector((math.cos(g), math.sin(g), .35)), .045, .018, hx(R.choice(('#EAF4FF', '#C4DEF8'))), 1.3, Vector((0, 0, 1)))
            ball(mb, R, f+Vector((0, 0, .008)), .010, '#E8C048', 1.2, 5)
    for i in range(2): snow_heap(mb, R, R.uniform(-.5, .5), R.choice((-.4, .4)), .18, .13, .05, R.uniform(0, 180))
    blade(mb, R, (0, 0, -.1), .03, .01, 0, 0, 1, 1.); return mb, []
FLOE_FLORA = {n_: no_skirt(f_) for n_, f_ in (("floe_frost_flowers", floe_frost_flowers), ("floe_shrub_blue", shrub('a')), ("floe_shrub_sage", shrub('b')), ("floe_lichen_red", lichen('a')), ("floe_lichen_gold", lichen('b')), ("floe_berry_bush", floe_berry_bush),
                                                  ("floe_cotton_grass", floe_cotton_grass), ("floe_tuft_gold", fl_grass_tuft('a')), ("floe_tuft_sage", fl_grass_tuft('b')), ("floe_fungus_log", floe_fungus_log), ("floe_moss_mound", floe_moss_mound), ("floe_blossom_cushion", floe_blossom_cushion))}
