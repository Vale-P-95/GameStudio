# Interni della costa di Floe: avamposto della Cancelleria e ghiacciaia dei cacciatori (tavola 26). Eseguito da hollow_plains_interiors.py.
# Avamposto: rette, simmetria, grigio e rosso ceralacca. Ghiacciaia: tonda, fatta a mano, azzurra e ambra.
GREY_ = ('#6E8FB2', '#6283A6', '#7C9BBC', '#56779A'); SLATE_ = '#4E6A8A'; WAXR = '#A8322C'; CAST = '#4A4442'; SNOW_ = '#EAF1F5'; ICE_ = ('#84DEF8', '#60CCEF', '#A6ECFB', '#4ABAE4'); BONE_ = '#E2D6B8'; ICE_CLS = (0., .20)
@contextmanager
def icy(mb):
    """Superficie liscia e lucida, da ghiaccio."""
    o = getattr(mb, 'cls', None); mb.cls = ICE_CLS
    try: yield
    finally: mb.cls = o
def bank(mb, R, p, q, w, col=SNOW_, y=-.02, d=.05, n=None):
    """Striscia morbida e continua di neve, brina o terra lungo la linea p-q (x, z) di una parete: bordi frastagliati, dorso tondo."""
    p, q = Vector((p[0], 0, p[1])), Vector((q[0], 0, q[1])); v = q-p; L = v.length; t = v.normalized(); k = Vector((-t.z, 0, t.x)); n = n or max(8, round(L/.035)); sd = R.uniform(0, 80); e = lambda u, s_: w*(.34+.55*abs(n3((u*L*3.2, s_*3, sd), 1.6))+.30*abs(n3((u*L*9, s_*5, sd), 1.7)))*max(.03, math.sin(math.pi*min(1, max(0, u))))**.45
    f = lambda u, v_: p+v*u+k*lerp(-e(u, -1), e(u, 1), v_)+Vector((0, y+.030-(d+.030)*math.sin(math.pi*v_)**.55*max(.05, math.sin(math.pi*u))**.35*(1+.5*n3((u*L*5, v_*2, sd), 1.4)), 0)); up = t.x >= 0
    with tint(mb, col): sheet(mb, f, n, 9, PLASTER, lambda u, v_: .86+.14*math.sin(math.pi*v_), lambda u, v_: (tri_wave(u*L*.8), .2+.4*v_), flip=False)
def frost(mb, R, p, q, k=14, s=.13, y=-.02): bank(mb, R, p, q, s*1.15, SNOW_, y, .045)
def slab_in(mb, R, c, s, col, bev=.016):
    """Lastra di pietra a spigoli smussati, con la grana della pietra e non del legno."""
    H = [q/2 for q in s]; b = min(bev, *(q*.4 for q in H)); V = []; ix = {}
    for i in range(8):
        sg = [1 if i >> k & 1 else -1 for k in range(3)]
        for a in range(3): ix[i, a] = len(V); V.append(Vector([sg[k]*(H[k]-(0 if k == a else b)) for k in range(3)]))
    Fc = []
    for a in range(3):
        o = [k for k in range(3) if k != a]
        for sg in (0, 1): m = sg << a; Fc.append([ix[m | (x << o[0]) | (y << o[1]), a] for x, y in ((0, 0), (1, 0), (1, 1), (0, 1))])
        for x in (0, 1):
            for y in (0, 1): m = (x << o[0]) | (y << o[1]); Fc.append([ix[m, o[0]], ix[m | (1 << a), o[0]], ix[m | (1 << a), o[1]], ix[m, o[1]]])
    Fc += [[ix[i, a] for a in range(3)] for i in range(8)]; reg = R.choice(S_PAINT); ou, ov = R.uniform(.1, .4), R.uniform(.1, .4); q = R.uniform(.90, 1.04); vs, fs, us, cs = [], [], [], []
    for f in Fc:
        n = (V[f[1]]-V[f[0]]).cross(V[f[2]]-V[f[0]]); g = sum((V[i] for i in f), Vector())/len(f); f = f if n.dot(g) > 0 else f[::-1]; ax = max(range(3), key=lambda k: abs(n[k])); o = [k for k in range(3) if k != ax]; k0 = len(vs)
        vs += [V[i]+Vector(c) for i in f]; us += [uv(reg, tri_wave(ou+V[i][o[0]]*.8), tri_wave(ov+V[i][o[1]]*.8)) for i in f]; cs += [q]*len(f); fs.append(tuple(range(k0, k0+len(f))))
    with tint(mb, col): mb.add(vs, fs, us, cs, smooth=False)
def paper(mb, c, w, d, col='#F0E6CC', rz=0, lines=0):
    """Foglio appena mosso, con righe d'inchiostro illeggibili."""
    with put(mb, *c, rz):
        with tint(mb, col): both_sheet(mb, lambda u, v: Vector((w*(u-.5), d*(v-.5), .003+.006*(2*u-1)**4+.002*math.sin(v*7))), 8, 10, .0012)
        [box(mb, None or random.Random(k), (-.02*w*(k % 3 == 1), d*.40-k*d*.80/max(1, lines), .0062), (w*(.76-.16*(k % 4 == 3)), .0045, .0012), '#5A5460', 0, bev=.0) for k in range(lines)]
def icicle(mb, R, p, L, r=.026):
    """Ghiacciolo pieno: attacco largo, anelli leggeri e punta fine."""
    x, y, z = p; q = r*1.5
    with icy(mb): turn(mb, [(0, -L, 1), (q*.10, -L*.95, 1), (q*.30, -L*.70, 1), (q*.36, -L*.62, .97), (q*.52, -L*.42, 1), (q*.60, -L*.32, .97), (q*.80, -L*.12, 1), (q*1.3, -.005, .95), (q*1.7, .02, .9)], R.choice(('#BDEAF2', '#A4DFEB', '#D2F1F5')), (x, y, z), PLASTER, 10)
def quill_feather(mb, R, p, a, L=.30, w=.055, col='#EFE6D0'):
    """Penna da scrivano sul piano XZ, punta in p, inclinata di a gradi dalla verticale."""
    with put(mb, p[0], p[1], p[2], 0, 0, a):
        W = lambda v: w*max(0, math.sin(math.pi*min(1, max(0, (v-.24)/.80))))**.6; f = lambda u, v: Vector(((u-.5)*W(v)+.02*math.sin(v*2.6), -.010-.012*abs(u-.5)*2, L*v)); both_sheet(mb, f, 6, 14, .0025) if not getattr(mb, 'hexa', None) else None
        rod(mb, (0, -.012, 0), (.018, -.014, L*.93), .0035, tuple_hex(col, .82), .0015, 6)
def p_seal_disc(R, r=.29):
    """Disco di ceralacca con bordo colato e due penne incrociate, senza stemmi."""
    mb = MB()
    with put(mb, 0, 0, 0, 0, 90): turn(mb, [(r*.98, .0, .6), (r*1.03, .018, .9), (r*1.02, .045, 1.05), (r*.93, .058, 1), (r*.88, .042, .78), (r*.86, .040, .92), (0, .042, 1)], WAXR, reg=PLASTER, n=44, wob=.035)
    for s_ in (-1, 1):
        with tint(mb, '#E8D9B4'): pass
        with put(mb, 0, -.050, 0, 0, 0, s_*42):
            with tint(mb, '#E6D2A4'):
                f = lambda u, v: Vector(((u-.5)*.075*max(.02, math.sin(math.pi*min(1, max(0, (v-.22)/.82))))**.6, -.004-.010*(1-abs(2*u-1)), r*1.62*(v-.5))); both_sheet(mb, f, 6, 16, .002)
            rod(mb, (0, -.014, -r*.74), (0, -.014, r*.62), .006, '#C9A868', .003, 7)
    return mb
def p_wax_banner(R, w=.36, h=.95):
    """Stendardo rosso liscio, a coda di rondine, orlo scuro e asta d'ottone."""
    mb = MB(); rod(mb, (-w/2-.05, -.05, 0), (w/2+.05, -.05, 0), .012, BRASS); [soft(mb, (s_*(w/2+.06), -.05, -.018), (.036, .036, .036), BRASS, 2, 0, 9, 7) for s_ in (-1, 1)]
    def cc(u, v): e = min(u, 1-u)*w; q = .90+.10*math.sin(u*14+v*2); return tuple(t*q for t in hx('#6E1F20' if e < .022 or v > .955 else '#B23A32'))
    f = lambda u, v: Vector((w*(u-.5), -.052-.018*math.sin(u*9+v*2.4)*(.3+v), -v*(h-.16*(1-abs(2*u-1))))); N = 14
    sheet(mb, f, N, 18, PLASTER, cc, lambda u, v: (.2+.3*u, .2+.5*v), flip=True); sheet(mb, lambda u, v: f(u, v)+Vector((0, .009, 0)), N, 18, PLASTER, cc, lambda u, v: (.2+.3*u, .2+.5*v)); return mb
def barred_window(mb, R, x, z, w=.62, h=.80):
    """Finestrella quadrata con spalle di pietra, inferriata a scacchi e neve sul davanzale."""
    with put(mb, x, 0, z):
        with put(mb, 0, -.035, 0): view(mb, w, h, x)
        [slab_in(mb, R, (s_*(w/2+.065), -.075, h*(k+.5)/2), (.13, .15, h/2-.004), '#AEB8BF') for s_ in (-1, 1) for k in (0, 1)]; slab_in(mb, R, (0, -.080, h+.075), (w+.30, .17, .15), '#98B0C8', .02); slab_in(mb, R, (0, -.105, -.055), (w+.34, .23, .11), '#98B0C8', .02)
        [rod(mb, (-w/2+w*(i+1)/5, -.085, 0), (-w/2+w*(i+1)/5, -.085, h), .011, CAST, n=8) for i in range(4)]; [box(mb, R, (0, -.085, h*(j+1)/5), (w, .014, .026), CAST, 0, bev=.004) for j in range(4)]; [soft(mb, (-w/2+w*(i+1)/5, -.098, h*(j+1)/5-.015), (.030, .018, .030), '#5A5452', 2, 0, 7, 5) for i in range(4) for j in range(4)]
        bank(mb, R, (-w/2-.03, .10), (w/2+.03, .06), .26, SNOW_, -.045, .035); bank(mb, R, (-w/2-.05, .012), (w/2+.05, .012), .055, SNOW_, -.15, .05)
def p_drawer_wall(R, w=3.4, d=.42, h=.84, nx=10, ny=4):
    """Cassettiera da archivio: quaranta cassetti uguali con pomolo e targhetta vuota."""
    mb = MB(); c = SLATE_; box(mb, R, (0, -d/2, .045), (w-.04, d-.05, .09), tuple_hex(c, .72), 0); box(mb, R, (0, -d/2, h/2+.03), (w-.03, d-.05, h-.10), tuple_hex(c, .66), 0); box(mb, R, (0, -d/2-.01, h-.025), (w+.08, d+.06, .055), tuple_hex(c, 1.12), 0, bev=.016); box(mb, R, (0, -d-.004, .055), (w+.02, .04, .11), tuple_hex(c, .95), 0, bev=.010)
    dx, dz = (w-.06)/nx, (h-.20)/ny
    for i in range(nx+1): box(mb, R, (-w/2+.03+dx*i, -d+.004, .11+(h-.20)/2), (.026, .034, h-.18), tuple_hex(c, .98), 2, bev=.006)
    for i in range(nx):
        for j in range(ny):
            x, z = -w/2+.03+dx*(i+.5), .11+dz*(j+.5); o = .05 if (i, j) in ((7, 2), (2, 0)) else 0.; box(mb, R, (x, -d-.002-o, z), (dx-.036, .035+o, dz-.022), tuple_hex(c, R.uniform(.96, 1.14)), 0, bev=.010); box(mb, R, (x, -d-.019-o, z), (dx-.10, .012, dz-.075), tuple_hex(c, 1.18), 0, bev=.004)
            turn_y_at(mb, (x, -d-.030-o, z-.012), .017, .022, BRASS); box(mb, R, (x, -d-.028-o, z+.036), (.085, .006, .026), '#E4D8B8', 0, bev=.002)
    return mb
def p_ledger_row(R, w=.82, k=15):
    """Registri grigi tutti alti uguali, con una sola costola rossa e uno appena sfilato."""
    mb = MB(); s = w/k
    for i in range(k): c = R.choice(('#8E979E', '#7E8890', '#9CA4A8', '#6E7880')) if i != 9 else WAXR; y = -.16-(.03 if i == 5 else 0); box(mb, R, (-w/2+s*(i+.5), y, .15), (s-.006, .22, .30), c, 2, bev=.007); box(mb, R, (-w/2+s*(i+.5), y+.006, .302), (s-.018, .20, .006), '#EDE2C6', 0, bev=.001); [box(mb, R, (-w/2+s*(i+.5), y-.112, z), (s-.004, .008, .012), tuple_hex(c, .72), 0, bev=.002) for z in (.06, .24)]
    [box(mb, R, (s_*(w/2+.014), -.16, .10), (.022, .20, .20), CAST, 2, bev=.006) for s_ in (-1, 1)]; return mb
def p_scroll_comb(R, w=.86, rows=4):
    """Rotoli di pergamena impilati a nido d'ape, legati di rosso."""
    mb = MB(); r = .052
    for j in range(rows):
        n = 8-j
        for i in range(n):
            x, z = (i-(n-1)/2)*2.03*r, r+j*1.76*r; c = R.choice(('#E8D8B0', '#DCC898', '#EFE2C2')); y = R.uniform(-.012, .012); rod(mb, (x, -.02+y, z), (x, -.33+y, z), r*.94, c, n=16); [ring_rod(mb, (x, -.332+y, z), r*q, .0032, '#B49A66', 14, 'y') for q in (.72, .46, .22)]
            if R.random() < .5: ring_rod(mb, (x, -.25+y, z), r*.97, .006, WAXR, 16, 'y')
    return mb
def p_scribe_desk(R, w=1.72, d=.86, h=.80):
    """Scrivania quadrata dipinta di grigio, specchiature diritte e cantonali d'ottone; sopra tutto in fila."""
    mb = MB(); c = SLATE_; box(mb, R, (0, 0, h-.030), (w+.06, d+.06, .065), tuple_hex(c, 1.14), 0, bev=.018); box(mb, R, (0, 0, h-.085), (w-.02, d-.02, .05), tuple_hex(c, .82), 0); box(mb, R, (0, 0, .05), (w, d, .10), tuple_hex(c, .86), 0, bev=.012)
    for sx in (-1, 1): box(mb, R, (sx*(w/2-.22), 0, .40), (.42, d-.05, .64), tuple_hex(c, .98), 2)
    box(mb, R, (0, -d/2+.08, .42), (w-.8, .05, .62), tuple_hex(c, .90), 2)
    for x, q in ((-w/2+.225, .34), (0, w-.98), (w/2-.225, .34)): box(mb, R, (x, -d/2+.012 if x else -d/2+.05, .41), (q, .03, .50), tuple_hex(c, 1.12), 2, bev=.010); box(mb, R, (x, -d/2-.004 if x else -d/2+.034, .41), (q-.10, .02, .40), tuple_hex(c, .92), 2, bev=.008)
    for sx in (-1, 1): box(mb, R, (sx*(w/2-.004), 0, .41), (.03, d-.16, .50), tuple_hex(c, 1.12), 2, bev=.010); box(mb, R, (sx*(w/2+.010), 0, .41), (.02, d-.28, .38), tuple_hex(c, .92), 2, bev=.008)
    for sx in (-1, 1):
        for sy in (-1, 1): [box(mb, R, (sx*(w/2-.02), sy*(d/2-.02), z), (.13, .13, .055), BRASS, 0, bev=.010) for z in (.075, h-.032)]; [soft(mb, (sx*(w/2-.05), sy*(d/2+.044), z-.012), (.018, .014, .018), '#7E6228', 2, 0, 6, 4) for z in (.075, h-.032)]
    z = h+.004
    with put(mb, -.16, .02, z+.055, 0, 7): box(mb, R, (0, 0, 0), (.66, .48, .022), tuple_hex(c, 1.26), 0, bev=.008); box(mb, R, (0, -.235, .014), (.66, .018, .022), BRASS, 0, bev=.004); paper(mb, (-.16, .0, .012), .25, .34, '#F0E6CC', 0, 9); paper(mb, (-.145, .012, .016), .25, .34, '#EADDBE', 4, 0); paper(mb, (.16, .0, .012), .25, .34, '#F4ECD8', -2, 7)
    [box(mb, R, (-.16+s_*.28, .17, z+.02), (.03, .10, .04), tuple_hex(c, .8), 2) for s_ in (-1, 1)]
    box(mb, R, (-.66, .27, z+.022), (.30, .09, .045), '#6E5238', 0, bev=.010)                                                                                        # sei penne in fila nel ceppo
    for i in range(6):
        with put(mb, -.78+.048*i, .27, z+.03, 0, -8, 5):
            with tint(mb, ('#F0E8D6', '#E4D8BC', '#B9C0C4')[i % 3]): both_sheet(mb, lambda u, v: Vector(((u-.5)*.050*max(.02, math.sin(math.pi*min(1, max(0, (v-.25)/.80))))**.6, .02*v*v, .30*v)), 4, 12, .002)
            rod(mb, (0, -.004, 0), (0, .012, .27), .0032, '#D9CCAE', .0015, 6)
    for x, y, a in ((-.60, -.14, 24), (-.74, -.02, 60)):                                                                                                      # le due cesoie dello scrivano
        with put(mb, x, y, z+.008, a):
            for s_ in (-1, 1):
                with put(mb, 0, 0, .004*(s_ > 0), s_*9): seg(mb, R, (0, 0, .004), (0, .19, .004), (.024, .006), STEEL, .002); seg(mb, R, (0, 0, .004), (0, -.07, .004), (.014, .008), STEEL, .002); ring_rod(mb, (s_*.012, -.105, .006), .032, .0065, '#3A3434', 14)
            soft(mb, (0, 0, .004), (.020, .020, .012), BRASS, 2, 0, 8, 5)
    bowl(mb, .36, .20, z, .10, BRASS, '#BCD6DE'); turn(mb, [(0, 0, .6), (.040, 0, .7), (.046, .012, .9), (.044, .050, 1), (.022, .064, .9), (.020, .078, .9), (.028, .086, 1), (.018, .088, .5), (0, .08, .3)], '#26262E', (.36, .20, z+.045), PLASTER, 18, 1); quill_stub = rod(mb, (.36, .20, z+.12), (.43, .24, z+.32), .004, '#EDE4CE', .002, 6)
    [paper(mb, (.46+.012*i, -.20+.030*i, z+.002+.004*i), .32, .045, q, 14+6*i) for i, q in enumerate(('#F0E6CC', '#E6D8B4', '#F4ECD8', '#EADFC2'))]
    candle(mb, R, .63, .08, z, .12); turn(mb, [(0, 0, .7), (.012, 0, .8), (.012, .11, 1), (0, .112, 1)], WAXR, (.55, .30, z), PLASTER, 10); spill(mb, R, .56, -.02, z, .06, .04, WAXR)
    turn(mb, [(0, 0, .7), (.062, 0, .8), (.066, .014, 1), (.050, .022, .9), (.018, .030, .85), (.014, .080, .9), (.030, .100, 1), (.024, .120, 1), (.012, .130, .9), (.012, .165, .9), (.034, .185, 1), (.030, .215, 1), (0, .225, 1)], BRASS, (.74, .26, z), PLASTER, 22, 1); return mb
def p_straight_chair(R, col='#4E5A64'):
    """Sedia alta e diritta: schienale a righe verticali."""
    mb = MB(); w, d, h = .46, .44, .47; box(mb, R, (0, 0, h-.02), (w, d, .05), col, 0, bev=.014); soft(mb, (0, 0, h), (w*.9, d*.88, .05), '#7E2A28', 5, .02, 18, 8)
    [box(mb, R, (sx*(w/2-.03), -d/2+.03, h/2-.02), (.05, .05, h-.05), col, 2, bev=.010) for sx in (-1, 1)]; [box(mb, R, (sx*(w/2-.03), d/2-.02, .62), (.05, .05, 1.24), col, 2, bev=.010) for sx in (-1, 1)]; [box(mb, R, (0, d/2-.02, z), (w-.06, .035, q), col, 0, bev=.010) for z, q in ((1.17, .10), (.60, .06))]
    [box(mb, R, (-.12+.06*i, d/2-.02, .87), (.024, .022, .52), tuple_hex(col, 1.12), 2, bev=.006) for i in range(5)]; [box(mb, R, (sx*(w/2-.03), 0, .18), (.028, d-.08, .03), col, 1) for sx in (-1, 1)]; box(mb, R, (0, 0, .18), (w-.08, .028, .03), col, 0); return mb
def p_cast_stove(R, H=2.9, w=.66, d=.54, h=.74, pipe=(.35, .02)):
    """Stufa quadrata di ghisa a pannelli, sportello a griglia con braci e fuoco vivo, tubo a gomito fino al tetto."""
    mb = MB(); c = '#4A4442'; y = -d/2; [box(mb, R, (sx*(w/2-.06), y+sy*(d/2-.06), .07), (.07, .07, .14), c, 2, bev=.012) for sx in (-1, 1) for sy in (-1, 1)]; box(mb, R, (0, y, .165), (w+.05, d+.05, .05), c, 0, bev=.014); box(mb, R, (0, y, h+.015), (w+.09, d+.09, .05), '#54525A', 0, bev=.016)
    [box(mb, R, (sx*(w/2-.02), y, h/2+.09), (.04, d, h-.20), c, 2) for sx in (-1, 1)]; box(mb, R, (0, -.02, h/2+.09), (w, .04, h-.20), c, 2); box(mb, R, (0, -d+.02, h-.10), (w, .04, .16), c, 0); box(mb, R, (0, -d+.02, .215), (w, .04, .07), c, 0); [box(mb, R, (sx*(w/2-.07), -d+.02, .42), (.14, .04, .42), c, 2) for sx in (-1, 1)]
    [box(mb, R, (sx*(w/2+.006), y, .44), (.02, d-.14, .36), '#54525A', 2, bev=.010) for sx in (-1, 1)]; box(mb, R, (0, y, .22), (w-.08, d-.08, .03), '#2E2624', 0)
    with put(mb, 0, y-.02, .235): embers(mb, R, w-.16, d-.18, 34, .075, .8); turn_log(mb, R, -.06, -.02, .075, .045); turn_log(mb, R, .09, .02, .070, .040); [flame(mb, R, .22, .075) for _ in range(1)]
    fr = -d-.015; [box(mb, R, (sx*.195, fr, .42), (.035, .035, .40), '#59636B', 2, bev=.008) for sx in (-1, 1)]; [box(mb, R, (0, fr, z), (.425, .035, .035), '#59636B', 0, bev=.008) for z in (.235, .605)]; [rod(mb, (x, fr, .24), (x, fr, .60), .009, '#4A4442', n=8) for x in (-.13, -.065, 0, .065, .13)]; [rod(mb, (-.19, fr-.004, z), (.19, fr-.004, z), .006, '#4A4442', n=8) for z in (.36, .48)]; tube(mb, [(.19, fr-.02, .47), (.21, fr-.07, .47), (.21, fr-.07, .38), (.19, fr-.02, .38)], .009, col=BRASS, n=8, reg=PLASTER)
    for z in (h-.12,): [soft(mb, (x, -d-.004, z), (.024, .018, .024), '#6A6866', 2, 0, 7, 5) for x in (-.26, -.13, 0, .13, .26)]
    px, py = pipe; q = '#54525A'; s0 = (.14, y+.08); tube(mb, [(*s0, h), (*s0, h+.62), (*s0, h+1.02), (px*.5+.07, (s0[1]+py)*.5, h+1.22), (px, py, h+1.42), (px, py, h+1.72), (px, py, H+.05)], .064, col=q, n=18, reg=PLASTER, k=7); [turn(mb, [(.066, -.018, .8), (.078, -.012, 1), (.078, .012, 1), (.066, .018, .8)], '#6A6866', (*p, z), PLASTER, 22) for p, z in ((s0, h+.05), (s0, h+.52), ((px, py), h+1.62), ((px, py), H-.12))]; turn(mb, [(.064, 0, .7), (.16, -.004, 1), (.16, -.020, .9), (.064, -.022, .7)][::-1], '#6A6866', (px, py, H-.002), PLASTER, 24)
    kettle(mb, R, -.15, y-.02, h+.04, '#54525A'); return mb
def p_camp_bed(R, L=1.92, w=.80):
    """Branda di ferro da ufficio: coperta grigia tesa e ripiegata come una busta. Lungo la parete, testata a destra."""
    mb = MB(); c = CAST; q = [(sx*(L/2), y) for sx in (-1, 1) for y in (-.05, -w)]
    for x, y in q: H = .98 if x > 0 else .74; rod(mb, (x, y, 0), (x, y, H), .017, c, n=12); soft(mb, (x, y, H-.01), (.055, .055, .055), BRASS, 2, 0, 11, 8); turn(mb, [(0, 0, .6), (.032, 0, .8), (.028, .03, 1), (.017, .04, .9)], c, (x, y, 0), PLASTER, 14)
    for sx, H in ((-1, .70), (1, .94)): [rod(mb, (sx*L/2, -.05, z), (sx*L/2, -w, z), .012, c, n=10) for z in (H, .36)]; [rod(mb, (sx*L/2, lerp(-.05, -w, (i+1)/7), .36), (sx*L/2, lerp(-.05, -w, (i+1)/7), H), .007, c, n=8) for i in range(6)]
    [rod(mb, (-L/2, y, .34), (L/2, y, .34), .014, c, n=10) for y in (-.05, -w)]; soft(mb, (0, -w/2-.025, .34), (L-.05, w-.05, .14), '#CFC8B8', 6, .02, 26, 10)
    f = lambda u, v: Vector((lerp(-L/2+.03, L/2-.56, v), -.025-w/2+(u-.5)*(w+.02), .492-.13*max(0, (abs(u-.5)-.44)/.06)**2+.004*math.sin(v*11+u*5)))
    with tint(mb, '#7A858E'): sheet(mb, f, 26, 22, PLASTER, lambda u, v: .97+.03*math.sin(u*50), lambda u, v: (.2+.4*u, .2+.6*v), flip=True)
    x0 = L/2-.56; [box(mb, R, (x0-.08*i-.05, -w/2-.025, .500+.006*i), (.15, w-.03, .012), q_, 1, bev=.005) for i, q_ in enumerate(('#8A959E', '#B9C0C4'))]
    with tint(mb, '#A3ADB4'): both_sheet(mb, lambda u, v: Vector((x0-.17-.34*v, -w/2-.025+(u-.5)*(w-.06)*(1-v*.96), .505)), 10, 8, .003)
    soft(mb, (L/2-.24, -w/2-.025, .46), (.36, w-.18, .13), '#E4E0D6', 4, .04, 22, 10); return mb
def p_fur_hide(R, s=1., cols=('#A47E5C', '#8A6646', '#C2A07A', '#745438'), n=6400):
    """Pelle di renna stesa a terra: contorno con zampe e collo, pelo lungo a ciocche."""
    mb = MB(); lob = ((25, .34, 12), (155, .34, 12), (208, .40, 13), (332, .40, 13), (90, .16, 20), (270, .22, 12)); rr = lambda a: s*(.66*(1+.22*abs(math.cos(math.radians(a)))**1.6)+sum(k*math.exp(-((((a-c+180) % 360)-180)/w)**2) for c, k, w in lob)+.02*math.sin(math.radians(a*13)))
    hz = lambda q: .055*(1-q**5)+.006
    def cc(u, v): k = n3((math.cos(u*6.283)*v*4, math.sin(u*6.283)*v*4, 2), 1.4); a, b = hx(cols[0]), hx(cols[1] if k < 0 else cols[2]); t = min(1, abs(k)*2.2); return tuple(lerp(p, q, t)*(.80+.2*min(1, v*1.2)) for p, q in zip(a, b))
    sheet(mb, lambda u, v: (lambda a, q: Vector((rr(a)*q*math.cos(math.radians(a)), rr(a)*q*math.sin(math.radians(a))*.80, hz(q))))(u*360, 1-v), 120, 12, PLASTER, cc, lambda u, v: (.2+.5*tri_wave(u*3), .2+.5*v), flip=False)
    for i in range(n):
        a = R.uniform(0, 360); q = R.random()**.5*.985 if i > 1100 else R.uniform(.94, 1.); x, y = rr(a)*q*math.cos(math.radians(a)), rr(a)*q*math.sin(math.radians(a))*.80; sw = n3((x*2.2, y*2.2, 5), 1.3); t = math.radians(a)+sw*.9+R.gauss(0, .16); L = R.uniform(.045, .085); w = R.uniform(.0045, .0075); dx, dy = math.cos(t), math.sin(t)*.9; z = hz(q)-.002; e = z+R.uniform(.002, .009) if q < .9 else .006; m = (x+dx*L*.5, y+dy*L*.5, (z+e)/2+.010)
        k = n3((x*5, y*5, 2), 1.4)+R.gauss(0, .22); c = cols[2] if k > .35 else cols[1] if k < -.35 else cols[3] if abs(y) < .05 and R.random() < .6 else cols[0]
        with tint(mb, c): mb.add([(x-dy*w, y+dx*w, z), (x+dy*w, y-dx*w, z), (m[0]+dy*w*.8, m[1]-dx*w*.8, m[2]), (m[0]-dy*w*.8, m[1]+dx*w*.8, m[2]), (x+dx*L, y+dy*L, e)], [(0, 1, 2, 3), (3, 2, 4)], [uv(PLASTER, .4, .4)]*5, [.88, .88, 1, 1, 1.10], smooth=True)
    return mb
def ribbon(mb, pts, w, col, fr=True, R=None):
    """Sciarpa o nastro largo w che segue i punti (x, y, z), con frange."""
    P = [Vector(p) for p in pts]; n = len(P)-1
    def at_(t): k = min(n-1, int(t*n)); f = t*n-k; a, b, c, d = P[max(0, k-1)], P[k], P[k+1], P[min(n, k+2)]; return .5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3)
    def f(u, v): p, q = at_(max(0, v-.01)), at_(min(1, v+.01)); s = Vector(((q-p).y, -(q-p).x, 0)).normalized(); return at_(v)+s*(u-.5)*w+Vector((0, 0, .012+.010*math.sin(u*9+v*20)))
    cc = lambda u, v: tuple(t*(.86+.14*math.sin(u*44)) for t in hx(col)); sheet(mb, f, 12, 12*n, PLASTER, cc, lambda u, v: (.2+.3*u, .2+.6*tri_wave(v*2)), flip=False)
    if fr: [rod(mb, tuple(f(i/7, e)), tuple(f(i/7, e)+(at_(e)-at_(abs(e-.03))).normalized()*.07-Vector((0, 0, .010))), .004, col, .002, 5) for e in (0., 1.) for i in range(8)]
def p_bone_lantern(R, s=1.):
    """Lanterna dei cacciatori: costoline d'osso, pelle traslucida e fiamma, manico di corda."""
    mb = MB()
    with put(mb, s=s):
        turn(mb, [(0, 0, .6), (.105, 0, .7), (.115, .02, 1), (.10, .045, .9), (0, .045, .8)], '#6E5038', reg=W_PAINT[1], n=22)
        with glow(mb, '#FFFFFF'):
            mb.t = None; Z = ((.045, .078, '#A8501A'), (.10, .088, '#F09A38'), (.16, .088, '#FFE2A0'), (.22, .080, '#F6B050'), (.27, .062, '#B8642A')); n = 18; V, K = [], []
            for z, r, c in Z: V += [(r*math.cos(6.2832*i/n), r*math.sin(6.2832*i/n), z) for i in range(n)]; K += [hx(c)]*n
            mb.add(V, [(n*j+i, n*j+(i+1) % n, n*j+n+(i+1) % n, n*j+n+i) for j in range(4) for i in range(n)], [uv(PLASTER, .4, .4)]*len(V), K, smooth=True)
        for i in range(6): a = 6.2832*i/6; tube(mb, [(.10*math.cos(a), .10*math.sin(a), .03), (.112*math.cos(a), .112*math.sin(a), .14), (.085*math.cos(a), .085*math.sin(a), .26), (.05*math.cos(a), .05*math.sin(a), .31)], .011, .008, BONE_, 9, PLASTER)
        turn(mb, [(.075, .27, .7), (.080, .285, 1), (.045, .315, 1), (.02, .33, .9), (0, .33, .8)], '#6E5038', reg=W_PAINT[1], n=20); [lash(mb, (0, 0, z), r, (0, 0, 1), 2, .006) for z, r in ((.155, .108), (.262, .086))]; tube(mb, [(-.05, 0, .315), (-.07, 0, .40), (0, 0, .46), (.07, 0, .40), (.05, 0, .315)], .007, col=ROPE, n=7, reg=PLASTER)
    return mb
def p_water_gauge(R):
    """Misuratore a colonna d'acqua, vetro e ottone, tacche senza numeri."""
    mb = MB(); [box(mb, R, (0, 0, z), (q, q, hh), BRASS, 0, bev=.012) for z, q, hh in ((.03, .34, .06), (.09, .26, .06), (.15, .18, .06), (1.40, .18, .06), (1.46, .12, .06))]; [rod(mb, (sx*.062, sy*.062, .16), (sx*.062, sy*.062, 1.40), .012, BRASS, n=10) for sx in (-1, 1) for sy in (-1, 1)]
    with icy(mb): rod(mb, (0, 0, .18), (0, 0, .86), .036, '#6E9AAE', n=18); rod(mb, (0, 0, .86), (0, 0, 1.38), .036, '#DCE8EA', n=18)
    [box(mb, R, (0, -.064, .24+.09*i), (.075 if i % 4 else .12, .010, .008), '#3A3434', 0, bev=.002) for i in range(13)]; soft(mb, (0, 0, 1.48), (.07, .07, .08), BRASS, 2, 0, 14, 10); frost(mb, R, (-.10, .02), (.10, .02), 6, .08, -.16); return mb
def p_strongbox(R, w=.72, d=.50, h=.50):
    """Cassaforte di ferro con fasce, borchie e serratura."""
    mb = MB(); c = '#4E5A56'; box(mb, R, (0, 0, h/2+.03), (w, d, h), c, 0, bev=.014); [box(mb, R, (0, 0, z), (w+.04, d+.04, .055), '#59636B', 0, bev=.008) for z in (.06, h*.68, h+.03)]; [box(mb, R, (sx*(w/2-.05), 0, h/2+.03), (.07, d+.045, h+.02), '#59636B', 2, bev=.008) for sx in (-1, 1)]
    [soft(mb, (x, -d/2-.026, z-.012), (.026, .018, .026), '#8C9296', 2, 0, 8, 6) for z in (.06, h*.68, h+.03) for x in (-.29, -.15, 0, .15, .29)]; box(mb, R, (0, -d/2-.03, h*.68-.05), (.15, .03, .19), BRASS, 2, bev=.010); turn_y_at(mb, (0, -d/2-.05, h*.68-.03), .022, .012, '#2A2422'); [tube(mb, [(sx*(w/2+.01), -.09, .34), (sx*(w/2+.06), -.07, .30), (sx*(w/2+.06), .07, .30), (sx*(w/2+.01), .09, .34)], .011, col=IRONC, n=8, reg=PLASTER) for sx in (-1, 1)]; return mb
def p_paper_crate(R, s=.44, kind=0):
    """Cassa di assi colma di plichi legati."""
    mb = MB(); h = .34; c = '#8E5E3E'; [box(mb, R, (0, sy*(s/2-.012), .02+h*(k+.5)/3), (s, .024, h/3-.010), tuple_hex(c, R.uniform(.9, 1.1)), 0, bev=.006) for sy in (-1, 1) for k in range(3)]; [box(mb, R, (sx*(s/2-.012), 0, .02+h*(k+.5)/3), (.024, s-.04, h/3-.010), tuple_hex(c, R.uniform(.9, 1.1)), 1, bev=.006) for sx in (-1, 1) for k in range(3)]; [box(mb, R, (sx*(s/2-.03), sy*(s/2+.004), h/2+.02), (.05, .018, h+.01), tuple_hex(c, .84), 2, bev=.005) for sx in (-1, 1) for sy in (-1, 1)]; box(mb, R, (0, 0, .03), (s-.04, s-.04, .02), c, 0)
    for i in range(5): a = R.uniform(-14, 14); M = Matrix.Rotation(math.radians(a), 4, 'Z'); z = h-.12+.036*i; box(mb, R, (R.uniform(-.02, .02), R.uniform(-.02, .02), z), (s*.66, s*.52, .032), R.choice(('#EFE4C8', '#E4D4AE', '#F4ECD8')), 0, M, .004); i == 4 and [box(mb, R, (0, 0, z+.018), q, WAXR, 0, M, .002) for q in ((s*.67, .012, .003), (.012, s*.53, .003))]
    return mb
def p_coal(R, r=.19, h=.28):
    mb = p_bucket(R, r, h, None, '#4E4A48'); [boulder(mb, R, (R.gauss(0, r*.40), R.gauss(0, r*.40), h*.72+R.uniform(0, .05)), (R.uniform(.06, .11),)*3, .3) if False else soft(mb, (R.gauss(0, r*.40), R.gauss(0, r*.40), h*.74+R.uniform(0, .05)), (R.uniform(.06, .11), R.uniform(.06, .10), R.uniform(.05, .08)), R.choice(('#2E2A2C', '#3A3638', '#242022')), 4.5, .30, 8, 6) for _ in range(26)]; return mb
def shovel(mb, R, L=1.15, blade='#59636B'):
    """Pala appoggiata: asta lungo Z, lama in basso, impugnatura a D."""
    rod(mb, (0, 0, .28), (0, 0, L), .016, '#9A6E46', n=10, reg=W_PAINT[1]); tube(mb, [(0, 0, L-.02), (-.055, 0, L+.04), (-.055, 0, L+.11), (.055, 0, L+.11), (.055, 0, L+.04), (0, 0, L-.02)], .011, col='#7E5638', n=8, reg=W_PAINT[1], k=3)
    with tint(mb, blade): both_sheet(mb, lambda u, v: Vector(((u-.5)*.24*(1-.25*(1-v)**3), .035*math.cos((u-.5)*3)-.02, .02+.29*v)), 8, 8, .004)
    rod(mb, (0, .006, .20), (0, 0, .40), .019, blade, n=10)
def p_coast_map(R, w=.86, h=.62):
    """Carta della costa appuntata al muro: mare, terra, scogli e spilli rossi con filo."""
    mb = MB(); A, B, C_, D = hx('#DCC594'), hx('#9AB6B4'), hx('#8A6E48'), hx('#EADBB4')
    def cc(u, v): q = n3((u*2.2+1.7, v*2.4+.4, 8), 1.1)+.45*n3((u*6, v*6, 3), 1.)+.55*(v-.5); e = min(u, 1-u, v, 1-v); k = .74+.26*min(1, e*12); return tuple(t*k for t in (B if q < -.05 else C_ if q < .015 else D if q > .5 else A))
    f = lambda u, v: Vector((w*(u-.5), -.012-.030*max(0, (abs(u-.5)-.40)/.10)**2*(v > .0)*(1-v)-.006*math.sin(u*9), h*(v-.5)+.008*math.sin(u*21)))
    sheet(mb, f, 80, 58, PLASTER, cc, lambda u, v: (.2+.5*u, .2+.4*v), smooth=False); sheet(mb, lambda u, v: f(u, v)+Vector((0, .006, 0)), 10, 6, PLASTER, .7, None, flip=True)
    P = [(-.36, .24), (-.20, .10), (-.05, .16), (.10, -.04), (.27, .03), (.34, -.20)]
    for x, z in P: rod(mb, (x, -.012, z), (x, -.045, z), .0030, STEEL, n=5); soft(mb, (x, -.050, z-.012), (.024, .024, .024), WAXR, 2, 0, 9, 7)
    [rod(mb, (a[0], -.040, a[1]), (b[0], -.040, b[1]), .0022, '#B8362A', n=4) for a, b in zip(P, P[1:])]; [soft(mb, (sx*w*.47, -.022, sz*h*.46), (.026, .02, .026), BRASS, 2, 0, 8, 6) for sx in (-1, 1) for sz in (-1, 1)]; return mb
def p_coat_stand(R):
    """Attaccapanni di rami dritti con cappotto grigio e colbacco; sotto gli stivali bagnati."""
    mb = MB(); pole(mb, R, (0, 0, 0), (0, 0, 1.82), .032, '#6E4E36', .06); [tube(mb, [(0, 0, .30), (.20*math.cos(a), .20*math.sin(a), .12), (.27*math.cos(a), .27*math.sin(a), 0)], .020, .016, '#6E4E36', 8, W_PAINT[1]) for a in (.5, 2.6, 4.7)]; [tube(mb, [(0, 0, z), (.12*math.cos(a), .12*math.sin(a), z+.03), (.18*math.cos(a), .18*math.sin(a), z+.12)], .014, .010, '#6E4E36', 8, W_PAINT[1]) for a, z in ((.2, 1.62), (1.8, 1.68), (3.3, 1.62), (4.8, 1.68))]
    with put(mb, 0, -.09, 1.66): coat(mb, R, 0, '#6E7A74', 1.12, .50)
    with put(mb, .06, .04, 1.62, 100): coat(mb, R, 0, '#56626A', .92, .44)
    fleece(mb, R, (.02, .02, 1.74), (.27, .27, .15), '#8E7460'); return mb
def p_mug_shelf(R, w=.72):
    mb = MB(); box(mb, R, (0, -.10, 0), (w, .20, .035), SLATE_, 0, bev=.010); [box(mb, R, (sx*(w/2-.08), -.08, -.08), (.03, .15, .13), SLATE_, 2) for sx in (-1, 1)]; [clay_mug(mb, R, -w/2+.10+.13*i, -.10, .018, '#8C9296', 200) for i in range(5)]; return mb
def groove_dado(mb, R, w, h=.80, skip=()):
    """Zoccolo di pannelli ardesia a righe verticali sottili."""
    n = round(w/.115)
    for i in range(n):
        x = w*(i+.5)/n
        if any(abs(x-a) < b for a, b in skip): continue
        box(mb, R, (x, -.040, h/2), (w/n-.006, .035, h-.02), tuple_hex(SLATE_, R.uniform(.94, 1.08)), 2, bev=.008)
    S = [(0, w)]
    for a, b in skip: S = [q for s_, e in S for q in ((s_, min(e, a-b)), (max(s_, a+b), e)) if q[1]-q[0] > .05]
    for a, b in S: box(mb, R, ((a+b)/2, -.055, h+.015), (b-a, .075, .055), tuple_hex(SLATE_, 1.16), 0, bev=.012); box(mb, R, ((a+b)/2, -.055, .065), (b-a, .060, .13), tuple_hex(SLATE_, .90), 0, bev=.012)
def floe_outpost_room(R):
    rm = Room('floe_outpost_room'); X, Y, h = 2.8, 2.3, 2.9; b = rm.g['Base']; B = rect_poly(-X, X, -Y, Y); fl_checker(b, R, B, .46, '#B4BCC2', '#76838F'); rim(rm, R, B, None, '#8A959E', .24); room_box(rm, -X, X, -Y, Y, h); F = wall_frames(-X, X, -Y, Y); wins = {'WallBack': (1.3, 2.8, 4.3), 'WallRight': (1.3, 3.3), 'WallLeft': (1.3, 3.3), 'WallFront': (1.05, 4.55)}
    for g, (x, y, rz, w) in F.items():
        m = rm.g[g]; door_ = ((w/2, .74),) if g == 'WallFront' else ()
        with put(m, x, y, 0, rz):
            block_wall(m, R, w, h, GREY_, bw=.70, bh=.36, d=.032, back='#5E666C')
            groove_dado(m, R, w, .78, door_); [barred_window(m, R, t, .87) for t in wins[g]]
            box(m, R, (w/2, -.09, h-.10), (w, .20, .22), '#6A5442', 0, bev=.022); [slab_in(m, R, (q, -.10, h*(k+.5)/5), (.23, .22, h/5-.005), '#7E99B6', .02) for q in (.09, w-.09) for k in range(5)]
            frost(m, R, (.26, .02), (.24, 1.1), 16, .12, -.12); frost(m, R, (w-.26, .02), (w-.24, 1.0), 14, .12, -.12); frost(m, R, (.3, h-.24), (.9, h-.24), 10, .09, -.12); frost(m, R, (w-.8, h-.24), (w-.3, h-.24), 8, .09, -.12); [icicle(m, R, (R.uniform(.3, w-.3), -.16, h-.21), R.uniform(.07, .20), .012) for _ in range(7)]
            if g == 'WallFront':
                door_in(m, R, w/2, 1.05, 2.05, '#4A545C', False, None); [slab_in(m, R, (w/2+s_*(.525+.12), -.10, 2.05*(q+.5)/3), (.24, .20, 2.05/3-.008), '#98B0C8') for s_ in (-1, 1) for q in range(3)]; slab_in(m, R, (w/2, -.11, 2.05+.15), (1.77, .22, .30), '#98B0C8', .022); frost(m, R, (w/2-.5, .03), (w/2+.5, .03), 14, .10, -.12)
    beams_ceiling(rm, R, -X, X, -Y, Y, h, 6, '#6A5442', ('#7E8890',), False)
    def car(u, v): e = min(u, 1-u); return hx('#2E2630' if .045 < e < .105 else '#C8584A' if .125 < e < .155 else tuple_hex(WAXR, .74+.06*((round(v*140)) % 2)))
    sheet(b, lambda u, v: Vector((.98*(u-.5), lerp(-Y+.12, -.20, v), .006+.014*min(1, 12*min(u, 1-u, v*1.4, (1-v)*1.4))+.003*n3((u*3, v*6, 1), 1.))), 40, 60, PLASTER, car, lambda u, v: (.2+.3*u, .1+.8*v), smooth=False)
    on_wall(rm, F, 'WallBack', p_drawer_wall(R), 2.8, out=.075); m = MB()
    with put(m, -.75, -.06, .87): merge(m, p_scroll_comb(R))
    with put(m, .75, -.05, .87): merge(m, p_ledger_row(R))
    on_wall(rm, F, 'WallBack', m, 2.8, 0, .075, False); on_wall(rm, F, 'WallBack', p_seal_disc(R), 2.8, 2.27, .035, False); [on_wall(rm, F, 'WallBack', p_wax_banner(R), 2.8+s_*.75, 2.58, .04, False) for s_ in (-1, 1)]
    rm.put(p_scribe_desk(R), 0, .30, 0); rm.put(p_straight_chair(R), .05, 1.02, 4, solid=.8)
    on_wall(rm, F, 'WallRight', p_cast_stove(R, h, pipe=(-.02, -.80)), 1.3, out=.36); on_wall(rm, F, 'WallRight', p_logs(R, .62, 3), 2.22, out=.12)
    m = MB(); [tube(m, [(x, -.04, .50), (x, -.04, .03), (x, -.38, .03), (x, -.38, .50)], .012, col=CAST, n=8, reg=PLASTER, k=6) for x in (-.33, .33)]; [rod(m, (-.33, y, z), (.33, y, z), .010, CAST, n=8) for y, z in ((-.04, .06), (-.38, .06), (-.04, .46))]; on_wall(rm, F, 'WallRight', m, 2.22, out=.12, solid=False)
    rm.put(p_coat_stand(R), 2.40, -.72, -38, solid=.7); m = MB(); boots(m, R, 0, 0, 0, '#3E3230', 8); boots(m, R, .34, .03, 0, '#4E3A30', -14); puddle(m, R, .16, 0, .7, .4) if False else None; rm.put(m, 2.32, -1.12, -82, solid=False)
    on_wall(rm, F, 'WallLeft', p_camp_bed(R), 3.50, out=.09); on_wall(rm, F, 'WallLeft', p_coast_map(R), 2.30, 1.55, .04, False)
    # il giaciglio di chi e' rimasto bloccato: l'unico disordine della stanza
    q = (-1.72, -.72); rm.put(p_fur_hide(R, .92), *q, 14, .004, solid=False); m = MB(); ribbon(m, [(-.52, .20, .055), (-.34, .30, .070), (-.12, .16, .072), (.04, .24, .075), (.16, .06, .072), (.06, -.14, .070), (.18, -.30, .060)], .15, '#D9A52E')
    rod(m, (.40, .16, .080), (.52, .10, .080), .030, WAXR, n=16); [turn(m, [(0, 0, .7), (.036, 0, .8), (.036, .010, 1), (0, .010, 1)], '#C9A070', (x, y, .080), PLASTER, 14) for x, y in ()]; rod(m, (.34, .02, .066), (.50, -.06, .068), .0045, BONE_, .002, 7); tube(m, [(.46, .13, .085), (.42, .05, .070), (.47, -.02, .068), (.50, -.06, .070)], .0028, col=WAXR, n=5, reg=PLASTER)
    with put(m, -.20, -.22, .066, 24):                                                                 # taccuino aperto con l'orma disegnata
        [box(m, R, (sx*.085, 0, .008), (.17, .23, .014), '#EFE4C8', 0, Matrix.Rotation(sx*-.06, 4, 'Y'), .003) for sx in (-1, 1)]; box(m, R, (0, 0, .001), (.36, .25, .008), '#6E3A34', 0, bev=.003); soft(m, (.085, -.022, .013), (.060, .050, .006), '#4A3A34', 2.3, .05, 14, 6); [soft(m, (.085+.028*(i-1.5), .024+(.012 if i in (1, 2) else 0), .013), (.020, .026, .006), '#4A3A34', 2, 0, 9, 6) for i in range(4)]; [box(m, R, (-.085, .08-.022*i, .017), (.11-.02*(i % 3), .004, .001), '#5A5058', 0, bev=.0) for i in range(8)]
    clay_mug(m, R, .20, -.42, .040, '#7E5A40', 30); cushion(m, (-.62, -.02, .12), .44, '#B9A98C', -70, 80, .15); rm.put(m, *q, 14, .004, solid=False); rm.put(p_bone_lantern(R), -2.42, -.42, 20, solid=False)
    rm.put(p_strongbox(R), -2.36, -1.55, 90); rm.put(p_water_gauge(R), -2.50, -2.03, 0); rm.put(p_paper_crate(R), -1.72, -2.00, 6); m = MB(); shovel(m, R); 
    with put(b, 1.92, -2.10, .0, 180, 10): merge(b, m)
    rm.put(p_barrel(R, .28, .70, '#C9D29A'), 2.38, -1.88, 0); m = MB(); [soft(m, (.11*math.cos(a), .11*math.sin(a), .66), (.18, .18, .13), c, 2.4, .30, 16, 10) for a, c in ((.4, '#A9BC6E'), (2.5, '#BFCB86'), (4.4, '#94AA5C'))]; rm.put(m, 2.38, -1.88, solid=False)
    rm.put(p_coal(R), 1.62, -1.98, 10); rm.put(p_paper_crate(R, .40), -1.18, -2.02, -9); on_wall(rm, F, 'WallFront', p_mug_shelf(R), 1.05, 1.98, .05, False); on_wall(rm, F, 'WallFront', p_wax_banner(R, .34, .8), 3.98, 2.45, .05, False)
    [on_wall(rm, F, g, p_wall_lantern(R), t, 1.72, .05, False) for g, t in (('WallLeft', 4.15), ('WallRight', 2.35), ('WallFront', 1.75))]
    rm.light('omni', (1.72, .95, .50), '#FF8A3A', 2.6, 4.6, True); rm.light('omni', (.62, .36, 1.16), '#FFB45E', 1.5, 3.4, True); rm.light('omni', (-2.40, -.40, .42), '#FFB45E', 1.2, 2.6, True); rm.light('omni', (-2.45, 1.75, 1.62), '#FFB45E', .9, 3.0, True); rm.light('omni', (2.45, .0, 1.62), '#FFB45E', .9, 3.0, True); rm.light('omni', (1.75, -2.0, 1.62), '#FFB45E', .8, 2.8, True); rm.light('omni', (0, -.4, 2.3), '#9CC4F0', 2.2, 5.6); rm.light('omni', (-1.6, 1.2, 1.9), '#9CC4F0', 1.4, 4.0); rm.cool = True
    rm.exits += [dict(to='outside', at=[0, 0, Y-.12])]; rm.info = dict(size=[2*X, 2*Y, h], spawn=[0, .05, Y-.75], cam='corner', sky=2.3); return rm
# ---------- ghiacciaia
def ice_block(mb, R, c, s, rz=0):
    """Blocco di ghiaccio segato: spigoli consumati, vena chiara dentro, neve in cima."""
    with put(mb, *c, rz), icy(mb):
        soft(mb, (0, 0, 0), s, R.choice(ICE_), 11, .010, 24, 16, dark=.80); [tube(mb, [(x-.06, -s[1]/2-.001, z), (x, -s[1]/2-.003, z+.05), (x+.05, -s[1]/2-.001, z+.13)], .004, .002, '#E6F6F8', 5, PLASTER) for x, z in ((-s[0]*.2, s[2]*.25), (s[0]*.22, s[2]*.5))]
    with put(mb, *c, rz): soft(mb, (R.uniform(-.1, .1)*s[0], R.uniform(-.1, .1)*s[1], s[2]-.020), (s[0]*R.uniform(.55, .8), s[1]*R.uniform(.55, .8), .045), SNOW_, 2.4, .30, 26, 8)
def p_ice_stack(R):
    mb = MB(); hay(mb, R, 1.35, .95, .07, 240); [ice_block(mb, R, c, s, a) for c, s, a in (((-.36, .16, .04), (.52, .46, .44), 3), ((.20, .18, .04), (.50, .46, .42), -4), ((-.40, -.28, .04), (.46, .40, .42), -6), ((-.10, .16, .47), (.48, .44, .40), 8), ((.28, -.26, .04), (.42, .38, .36), 9), ((-.44, -.22, .46), (.36, .34, .32), 14), ((-.12, .14, .86), (.36, .36, .32), -12))]
    with put(mb, .10, -.62, .02, 12, -17):                                                              # sega a due mani
        with tint(mb, STEEL): both_sheet(mb, lambda u, v: Vector((.30*(v-.5)*2, 0, .05+.13*u+(.012*(int(v*36) % 2) if u < .01 else 0)-.02*(2*v-1)**2)), 3, 36, .003)
        [tube(mb, [(sx*.27, 0, .12), (sx*.29, 0, .34), (sx*.27, 0, .58)], .020, .017, BONE_, 10, PLASTER) for sx in (-1, 1)]; [lash(mb, (sx*.275, 0, .16), .024, (0, 0, 1), 3, .006) for sx in (-1, 1)]
    with put(mb, .62, -.52, .02, -20, -20):                                                             # tenaglie
        for sx in (-1, 1): tube(mb, [(-sx*.05, 0, .78), (-sx*.045, 0, .55), (0, .006*sx, .40), (sx*.12, 0, .26), (sx*.13, 0, .10), (sx*.05, 0, .02)], .013, .009, IRONC, 9, PLASTER)
        turn_y_at(mb, (0, -.016, .40), .024, .03, '#6A6866')
    return mb
def p_silver_rail(R, w=1.35):
    """Rastrelliera di legno di mare con il pesce gelato, metà argento e metà rosso."""
    mb = MB(); H = 1.10; [(pole(mb, R, (sx*w/2-.10, -.36, 0), (sx*w/2+.02, -.20, H+.10), .030, '#8E7658'), pole(mb, R, (sx*w/2+.10, -.02, 0), (sx*w/2-.02, -.22, H+.12), .028, '#7E6A50'), lash(mb, (sx*w/2, -.21, H+.01), .050, (1, 0, 0), 4, .009)) for sx in (-1, 1)]
    k = 11; pole(mb, R, (-w/2-.10, -.21, H+.03), (w/2+.10, -.21, H+.03), .028, '#8E7658')
    for i in range(k): x = -w/2+.09+(w-.18)*i/(k-1); c = '#9CB0B8' if i < 4 or i > 7 else R.choice(('#D9562E', '#C8442A', '#E26A38')); gold_fish(mb, R, x, H, R.uniform(.42, .54), -.21, c, R.uniform(-22, 22)); lash(mb, (x, -.21, H+.03), .032, (1, 0, 0), 2, .005)
    return mb
def p_ham_pole(R, w=1.5, k=4):
    """Cosci appesi a ganci d'osso su un'asta legata alle costole, bacche secche ai lati."""
    mb = MB(); pole(mb, R, (-w/2, 0, 0), (w/2, 0, .03), .026, '#8E7658')
    for i in range(k):
        x = -w/2+.22+(w-.44)*i/(k-1); s = R.uniform(.92, 1.12); tube(mb, [(x, 0, .05), (x+.03, -.01, .02), (x, -.01, -.06), (x-.03, 0, -.09), (x, 0, -.12)], .010, .007, BONE_, 8, PLASTER)
        with put(mb, x, 0, -.10, R.uniform(-40, 40), R.uniform(-4, 4), 0, s): turn(mb, [(0, -.56, .72), (.070, -.545, .8), (.120, -.46, .95), (.132, -.36, 1), (.105, -.24, 1), (.052, -.13, .95), (.030, -.07, .9), (.030, -.02, 1), (.040, .005, 1.05), (0, .015, 1)], R.choice(('#C98A7A', '#D9A492', '#BE7A6C')), reg=PLASTER, n=24, sm=2, wob=.10); turn(mb, [(.030, -.03, .8), (.036, -.01, 1), (.030, .03, 1.05), (0, .04, 1)], BONE_, reg=PLASTER, n=14); [soft(mb, (.10*math.cos(a), .10*math.sin(a), z), (.05, .03, .07), '#EAD9C4', 2, .15, 9, 6) for a, z in ((4.4, -.34), (5.2, -.45), (3.8, -.44))]
    for x in (-w/2+.06, w/2-.06): tube(mb, [(x, 0, 0), (x+.01, 0, -.18), (x, 0, -.40)], .004, col=ROPE, n=5, reg=PLASTER); [soft(mb, (x+R.gauss(0, .024), R.gauss(0, .024), -.40+.30*R.random()), (.034, .034, .034), R.choice(('#B8282A', '#8E1E2A', '#D0402E')), 2, 0, 9, 7) for _ in range(26)]
    return mb
def p_wave_tub(R, col, r=.36, h=.66, things=0):
    """Mastello dipinto a doghe, coperchio di assi e onda chiara sul giro."""
    mb = MB(); n = 18; pr = lambda z: r*(1+.10*math.sin(math.pi*z/h))
    for i in range(n):
        a = 6.2832*i/n; da = 6.2832/n*.965; q = R.uniform(.88, 1.08)
        with tint(mb, tuple_hex(col, q)): sheet(mb, lambda u, v: (lambda t, z: Vector(((pr(z)+.010*math.sin(math.pi*u))*math.cos(t), (pr(z)+.010*math.sin(math.pi*u))*math.sin(t), z)))(a+da*u, h*v), 4, 10, W_PAINT[1], lambda u, v: .78+.22*min(1, v*3) if .08 < u < .92 else .62, lambda u, v: (.1+.7*v, .2+.6*u))
    turn(mb, [(pr(0)*.99, .0, .5), (pr(0)*.97, h*.5, .4), (pr(h)*.955, h, .7), (pr(h)*1.0, h+.004, .9)], tuple_hex(col, .5), reg=W_PAINT[1], n=30); [turn(mb, [(pr(z)+.008, z-.022, .8), (pr(z)+.020, z-.018, 1), (pr(z)+.020, z+.018, 1), (pr(z)+.008, z+.022, .8)], '#8E6A42', reg=W_PAINT[0], n=36) for z in (.10, h-.10)]
    B = ngon(r*1.01, 28); w = r*2.02/6; [tile(mb, R, clip(rect_poly(-r*1.01+w*i, -r*1.01+w*(i+1), -r*1.1, r*1.1), B), tuple_hex('#B08A5A', R.uniform(.88, 1.1)), W_PAINT, h+.028, .012, .035, .004, wood=True) for i in range(6)]; box(mb, R, (0, 0, h+.045), (r*1.5, .07, .034), '#8E6A42', 0, bev=.010)
    for t0 in range(7):                                                                                # onda con ricciolo, disegno inventato
        a0 = 6.2832*t0/7; q = lambda da, z: ((pr(z)+.020)*math.cos(a0+da), (pr(z)+.020)*math.sin(a0+da), z); tube(mb, [q(0, h*.44), q(.22, h*.41), q(.42, h*.47), q(.58, h*.58), q(.72, h*.585), q(.74, h*.515), q(.66, h*.50)], .0085, .006, '#EDE4CC', 7, PLASTER)
    if things: [(soft(mb, (x, y, h+.04), (.13, .24, .07), '#7E8A80', 2.8, .08, 16, 9), soft(mb, (x+.075, y-.02, h+.045), (.06, .10, .05), '#7E8A80', 2.4, .06, 11, 7), turn(mb, [(.062, 0, .7), (.070, .02, 1), (.062, .04, .9)], '#E4D9C4', (x, y+.12, h+.045), PLASTER, 14)) for x, y in ((-.12, .0), (.10, -.03))]
    return mb
def p_fur_rolls(R):
    """Pellicce arrotolate e legate, tre colori, impilate a piramide."""
    mb = MB(); r = .125
    for x, z, c in ((-.27, 0, '#7E5038'), (0, 0, '#A88460'), (.27, 0, '#5E4434'), (-.135, .215, '#B89A78'), (.135, .215, '#8A5A40'), (0, .43, '#C9B294')):
        L = R.uniform(.62, .74); y0 = R.uniform(-.03, .03); f = lambda u, v: Vector((x+r*(1+.05*math.sin(u*40+v*7))*math.cos(u*6.2832), y0+L*(v-.5), z+r+r*(1+.05*math.sin(u*40+v*7))*math.sin(u*6.2832)))
        with tint(mb, c): sheet(mb, f, 34, 10, PLASTER, lambda u, v: .80+.2*math.sin(u*40+v*7)**2, lambda u, v: (tri_wave(u*2), .2+.5*v), flip=True)
        for s_ in (-1, 1): P = [(x+q*r*.92*math.cos(t), y0+s_*(L/2+.004), z+r+q*r*.92*math.sin(t)) for q, t in ((k/30, k*.55) for k in range(3, 31))]; turn_y_at(mb, (x, y0+s_*(L/2-.012), z+r), r*.96, .02, tuple_hex('#E0D0B0', .86)); tube(mb, P, .009, col=c, n=5, reg=PLASTER, k=2)
        for _ in range(60): t, v = R.uniform(0, 6.283), R.uniform(-.48, .48)*L; soft(mb, (x+r*math.cos(t), y0+v, z+r+r*math.sin(t)-.012), (.045, .070, .024), tuple_hex(c, R.uniform(.85, 1.15)), 2, .3, 7, 5)
        [ring_rod(mb, (x, y0+s_*L*.24, z+r), r*1.09, .009, ROPE, 20, 'y') for s_ in (-1, 1)]
    return mb
def p_sled(R):
    """Slittino con pattini ricurvi e un blocco di ghiaccio legato."""
    mb = MB(); c = '#8E6240'
    for sy in (-1, 1): tube(mb, [(-.46, sy*.20, .025), (0, sy*.20, .020), (.36, sy*.20, .03), (.52, sy*.20, .12), (.50, sy*.20, .25), (.42, sy*.20, .25)], .021, .017, c, 10, W_PAINT[1]); [rod(mb, (x, sy*.20, .03), (x, sy*.18, .20), .015, c, n=8, reg=W_PAINT[1]) for x in (-.36, 0, .32)]
    [box(mb, R, (0, -.18+.09*i, .215), (.94, .070, .024), tuple_hex(c, R.uniform(.92, 1.14)), 0, bev=.008) for i in range(5)]; [box(mb, R, (x, 0, .195), (.05, .44, .03), tuple_hex(c, .8), 1) for x in (-.36, 0, .32)]; ice_block(mb, R, (-.08, 0, .23), (.36, .32, .32), 6); [tube(mb, [(x, -.21, .20), (x, -.185, .40), (x, -.12, .565), (x, .12, .565), (x, .185, .40), (x, .21, .20)], .010, col=ROPE, n=7, reg=PLASTER, k=4) for x in (-.18, .02)]; tube(mb, [(.50, -.12, .22), (.66, 0, .05), (.86, .10, .015), (1.0, -.02, .015), (.88, -.12, .015)], .010, col=ROPE, n=7, reg=PLASTER); return mb
def rope_pile(mb, R, x, y, r=.20, k=5):
    P = [(x+(r+.012*math.sin(t*1.7))*math.cos(t), y+(r+.012*math.sin(t*1.7))*math.sin(t), .018+.030*t/6.2832+.004*math.sin(t*5)) for t in (6.2832*i/14 for i in range(14*k))]; tube(mb, P+[(x+r+.14, y+.05, .02), (x+r+.26, y-.03, .018)], .018, col='#B8976A', n=8, reg=PLASTER, k=2)
def p_low_block(R):
    """Ceppo basso e quadrato con coltello ricurvo, mezzo pesce e ciotola."""
    mb = MB(); soft(mb, (0, 0, .03), (.92, .66, .36), '#8A6040', 7, .06, 30, 14, W_PAINT[1]); soft(mb, (0, 0, .33), (.94, .68, .07), '#C49A68', 7, .03, 30, 8, W_PAINT[0]); [tube(mb, [(x0, y0, .398), (x0+.10, y0+dy, .400), (x0+.24, y0+dy*.6, .398)], .0035, col='#8E6640', n=4, reg=PLASTER) for x0, y0, dy in ((-.38, -.2, .03), (-.1, -.26, -.01), (.1, .22, .02), (-.35, .2, -.02), (.12, -.02, .04))]
    with put(mb, .06, .02, .405, 18, 90, 0): pass
    f = lambda u, v: (lambda t, x: Vector((x, .075*math.sin(math.pi*min(1, u*1.08))**.8*math.cos(t), .012+.034+.034*math.sin(math.pi*min(1, u*1.08))**.7*math.sin(t))))(v*6.2832, -.02+.30*u)
    with put(mb, .06, .02, .395, 16):
        with icy(mb), tint(mb, '#A9BAC0'): sheet(mb, f, 18, 16, PLASTER, lambda u, v: .8+.2*math.sin(v*6.28), lambda u, v: (.2+.4*u, .2+.4*v), flip=True)
        turn_x(mb, (.275, 0, .046), .028, .012, '#C8544A') if False else soft(mb, (.012, 0, .020), (.030, .110, .055), '#C8544A', 2.5, .04, 12, 8); soft(mb, (.262, -.03, .060), (.016, .016, .016), '#F0E6CC', 2, 0, 8, 6); soft(mb, (.265, -.034, .064), (.008, .008, .009), '#201812', 2, 0, 6, 5); both(mb, [(.10, 0, .075), (.18, 0, .078), (.15, .01, .125), (.09, .01, .110)], [(0, 1, 2, 3)], [uv(PLASTER, .4, .4)]*4, [tuple(.7*k for k in hx('#A9BAC0'))]*4)
    with put(mb, -.22, -.10, .402, 28): seg(mb, R, (-.16, 0, .012), (-.02, 0, .012), (.034, .026), BONE_, .010); tn = both_sheet; mb_ = mb; [lash(mb, (-.03, 0, .012), .019, (1, 0, 0), 3, .005)]; 
    with put(mb, -.22, -.10, .406, 28), tint(mb, STEEL): both_sheet(mb, lambda u, v: Vector((-.02+.26*v, .045*(u-.35)*(1-v**4)+.05*v*v, .008)), 4, 12, .0025)
    bowl(mb, -.16, .19, .398, .085, '#7E5238', '#B8462E'); return mb
def p_orca_toy(R):
    """Piccola orca intagliata, il giocattolo dimenticato da un bambino."""
    mb = MB(); f = lambda u, v: (lambda t, r: Vector((-.17+.34*u, r*math.cos(t), .065+r*1.05*math.sin(t)+.02*u*u)))(v*6.2832, .062*max(.02, math.sin(math.pi*min(1, .06+u*.94)**.75))**.8)
    def cc(u, v): s_ = math.sin(v*6.2832); return hx('#E9E2D2') if s_ < -.35 or (.62 < u < .74 and .18 < s_ < .55) else hx('#2E2E34')
    sheet(mb, lambda u, v: f(1-u, v), 40, 26, PLASTER, lambda u, v: cc(1-u, v) if False else cc(1-(1-u), v), lambda u, v: (.2+.3*u, .2+.3*v), smooth=True)
    with tint(mb, '#2E2E34'): both_sheet(mb, lambda u, v: Vector((-.02+.07*(u-.5)*(1-v)-.03*v, 0, .115+.085*v)), 4, 6, .004); [both_sheet(mb, lambda u, v: Vector((.05-.06*(u-.5)*(1-v*.5)-.03*v, s_*(.045+.075*v), .055-.030*v)), 4, 5, .004) for s_ in (-1, 1)]; both_sheet(mb, lambda u, v: Vector((.165+.055*v-.02*(1-abs(2*u-1)), .14*(u-.5)*(.3+v), .085)), 8, 4, .004)
    return mb
def p_hide_lantern(R, drop=.55):
    """Grande lanterna di pelle tesa a doppio cono con cuciture, cuore ambra, corda al cerchio d'osso."""
    mb = MB(); [rope(mb, (0, 0, 0), (0, 0, -drop+.10), '#8E6A42', .022, 9)]; ring_rod(mb, (0, 0, -drop+.05), .085, .016, IRONC, 22, 'y'); z0 = -drop; n = 32; Z = ((0, .10, '#7A5230'), (-.10, .15, '#A8703A'), (-.24, .26, '#E09A48'), (-.36, .37, '#FFC978'), (-.42, .385, '#FFD88C'), (-.50, .33, '#FFCB74'), (-.66, .19, '#EE9A40'), (-.80, .07, '#B0642A'), (-.88, .012, '#6E4426'))
    with glow(mb, '#FFFFFF'):
        mb.t = None; V, K = [], []
        for z, r, c in Z: V += [(r*(1-.055*abs(math.cos(i*math.pi/4)))*math.cos(6.2832*i/n), r*(1-.055*abs(math.cos(i*math.pi/4)))*math.sin(6.2832*i/n), z0+z) for i in range(n)]; K += [tuple(q*(.62 if i % 8 == 0 else .92) for q in hx(c)) for i in range(n)]
        mb.add(V, [(n*j+i, n*j+n+i, n*j+n+(i+1) % n, n*j+(i+1) % n) for j in range(len(Z)-1) for i in range(n)], [uv(PLASTER, .4, .4)]*len(V), K, smooth=True)
    for k in range(4): a = 6.2832*k/4; P = [((r+.008)*.95*math.cos(a), (r+.008)*.95*math.sin(a), z0+z) for z, r, _ in Z]; tube(mb, P, .010, col='#7A5230', n=7, reg=PLASTER, k=3); [rod(mb, (P[j][0]+.03*math.sin(a), P[j][1]-.03*math.cos(a), P[j][2]), (P[j][0]-.03*math.sin(a), P[j][1]+.03*math.cos(a), P[j][2]-.02), .004, '#E6D6B0', n=5) for j in range(1, 8)]
    ring_rod(mb, (0, 0, z0-.40), .392, .013, '#7A5230', 40); turn(mb, [(.05, .03, .8), (.115, .0, 1), (.105, -.03, .9)][::-1], '#6E4E36', (0, 0, z0), PLASTER, 22); [tube(mb, [(0, 0, z0-.87), (R.uniform(-.03, .03), R.uniform(-.03, .03), z0-.96), (R.uniform(-.05, .05), R.uniform(-.05, .05), z0-1.04)], .006, .003, '#8E6A42', 5, PLASTER) for _ in range(6)]; mb.hung = True; return mb
def full_basket(R, kind, s=1.5):
    """Cesto basso colmo di cozze blu o di bacche gelate."""
    mb = MB(); reed_basket(mb, R, 'bowl', 0, 0, 0, s); r = .15*s
    for _ in range(64 if kind == 'cozze' else 120):
        a, q = R.uniform(0, 6.283), R.random()**.5; p = (r*q*math.cos(a), r*q*math.sin(a), .075*s+.055*s*(1-q*q)+R.uniform(-.01, .01))
        if kind == 'cozze':
            with put(mb, *p, R.uniform(0, 360), R.uniform(-50, 50), R.uniform(-40, 40)): soft(mb, (0, 0, -.012), (.036, .080, .024), R.choice(('#2E3A5E', '#26304E', '#3E4E78', '#1E2640')), 2.3, .05, 11, 7)
        else: soft(mb, p, (.034,)*3, R.choice(('#C8302E', '#A8242E', '#D9483A') if kind == 'rosse' else ('#4E4A8E', '#6E3E7E', '#3A4684', '#B8303A')), 2, .04, 8, 6)
    return mb
def floe_ice_cellar(R):
    rm = Room('floe_ice_cellar'); r, zs, rise = 2.95, 1.15, 2.50; b = rm.g['Base']; B = ngon(r, 28); at = ringer(rm, r); poly_box(rm, B, 3.2); rim(rm, R, B, None, '#5C5852', .26); zt = zs+rise
    def ice_(u, v): x, y = 2*r*(u-.5), 2*r*(v-.5); q = n3((x*.8, y*.8, 3), 1.1); g = .90+.16*n3((x*3, y*3, 7), 1.6); return tuple(min(1.1, lerp(p, s_, min(1, max(0, .5+1.3*q)))*g) for p, s_ in zip(hx('#8CCFE0'), hx('#E2F0F4')))
    with icy(b): sheet(b, lambda u, v: Vector((r*1.01*(1-v)*math.cos(u*6.2832), r*1.01*(1-v)*math.sin(u*6.2832), .010*n3((math.cos(u*6.2832)*(1-v)*5, math.sin(u*6.2832)*(1-v)*5, 0), 1.3)-.004)), 96, 34, PLASTER, lambda u, v: ice_(.5+.5*(1-v)*math.cos(u*6.2832), .5+.5*(1-v)*math.sin(u*6.2832)), lambda u, v: (tri_wave((1-v)*math.cos(u*6.2832)*1.4), tri_wave((1-v)*math.sin(u*6.2832)*1.4)))
    W = 2*r*math.tan(math.pi/24)
    for i in range(24):                                                                                 # zoccolo di massi e terra gelata
        a = 15*i; g = 'WallBack' if a <= 180 else 'WallFront'; m = rm.g[g]
        with on_in(m, r+.03, a), put(m, -W/2, 0, 0):
            with tint(m, '#3A342E'): quad(m, [(-.03, .03, -.1), (W+.03, .03, -.1), (W+.03, .03, zs+.12), (-.03, .03, zs+.12)], PLASTER, .8)
            for k in range(3):
                with tint(m, R.choice(('#6A665E', '#5C5852', '#747068', '#565E62'))): stone_field(m, R, 0, W, zs*k/3, zs*(k+1)/3, .17, row=(.30, .40), wd=(.30, .46))
            bank(m, R, (-.06, zs-.01), (W+.06, zs+.01), .17, R.choice(('#7E6240', '#8E7048', '#6E5638')), -.10, .10); bank(m, R, (-.05, zs+.09), (W+.05, zs+.09), .10, R.choice((SNOW_, SNOW_, '#7E8A4A')), -.09, .07)
            bank(m, R, (-.08, .02), (W+.08, .02), .11, SNOW_, -.19, .10)
    P = lambda a, f: Vector((r*1.01*math.cos(f)*math.cos(a), r*1.01*math.cos(f)*math.sin(a), zs+rise*math.sin(f))); fs_ = [math.radians(q) for q in (0, 9.5, 19, 28.5, 38, 47, 56, 65, 74)]
    for k, (f0, f1) in enumerate(zip(fs_, fs_[1:])):                                                    # cupola di blocchi di neve: filari piu' corti verso l'alto
        for a0, g in ((0, 'WallBack'), (math.pi, 'Ceiling')):
            m = rm.g[g]; q = r*math.cos((f0+f1)/2); w = max(.50, .66-.02*k)
            with icy(m): brick_skin(m, R, lambda u, v: P(a0+math.pi-u/q, v/2.8), (0, math.pi*q), (f0*2.8, f1*2.8), w*(1.12 if k % 2 else 1), (f1-f0)*2.8, tuple(tuple_hex(c, .93+.018*k) for c in ICE_), .055, .010, back=None)
            with tint(m, '#4E9EB4'): sheet(m, lambda u, v: P(a0+math.pi*u, lerp(f0, f1, v))*1.0, 40, 1, PLASTER, .9, lambda u, v: (tri_wave(u*3), v), flip=True)
    m = rm.g['Ceiling']; zr = zs+rise*math.sin(fs_[-1]); rr = r*math.cos(fs_[-1])
    with tint(m, '#BDE8EE'): sheet(m, lambda u, v: Vector((rr*1.02*(1-v)*math.cos(u*6.2832), rr*1.02*(1-v)*math.sin(u*6.2832), zr+.07*math.sin(v*1.57))), 24, 3, PLASTER, 1., None)
    zc = zs+rise*.90                                                                                    # costole di balena e anello
    for a in (18, 58, 97, 136, 172, 222, 318):
        g = 'WallBack' if a <= 180 else 'Ceiling'; m = rm.g[g]; t = math.radians(a); c_ = lambda k, z: (k*math.cos(t), k*math.sin(t), z)
        tube(m, [c_(r-.20, .0 if a <= 180 else zs), c_(r-.24, .7) if a <= 180 else c_(r-.24, zs+.3), c_(r-.27, 1.35 if a <= 180 else zs+.5), c_(r-.44, zs+rise*.40), c_(r-.86, zs+rise*.66), c_(r-1.55, zs+rise*.83), c_(.58, zc)], .120, .080, BONE_, 14, PLASTER, 6, .05); [tube(m, [c_(k, z), c_(k-.004, z+.06)], .004, col='#A8966E', n=4, reg=PLASTER) for k, z in ()]
        lash(m, c_(.60, zc), .105, (math.cos(t), math.sin(t), -.15), 5, .014, '#8E6A42')
    m = rm.g['Lamps']; mr = MB(); tube(mr, [(.56*math.cos(6.2832*i/20), .56*math.sin(6.2832*i/20), zc+.02*math.sin(i*2.1)) for i in range(21)], .075, col=BONE_, n=12, reg=PLASTER, k=3, wob=.05); seg(mr, R, (-.56, 0, zc+.03), (.56, 0, zc+.03), (.08, .08), '#8E7658'); lash(mr, (0, 0, zc+.03), .066, (1, 0, 0), 5, .015, '#8E6A42'); mr.hung = True; rm.put(mr, 0, 0, solid=False)
    rm.put(p_hide_lantern(R, .42), 0, 0, 15, zc-.02, 'Lamps', False)
    for _ in range(46):                                                                                # ghiaccioli a gruppi, dai giunti fra i filari
        a = R.uniform(4, 176); f = R.choice(fs_[2:7]); q = P(math.radians(a), f); [icicle(rm.g['WallBack'], R, (q.x*.975+R.gauss(0, .07), q.y*.975+R.gauss(0, .03), q.z-.02), R.uniform(.12, .42), R.uniform(.014, .030)) for _ in range(R.choice((1, 2, 3)))]
    # pavimento: assi al centro, paglia intorno
    with put(b, -.05, .02, .014, 8):
        for i in range(12): w = .19; y0 = -1.12+w*i; x0, x1 = -1.28+.42*abs(i-5.5)/6+R.uniform(-.14, .10), 1.26-.42*abs(i-5.5)/6+R.uniform(-.10, .14); g = R.uniform(-.012, .012); c = lambda: tuple_hex('#B8925E', R.uniform(.80, 1.10)); xm = R.uniform(-.3, .4); [tile(b, R, [(xa, y0+g), (xb, y0+g*.4), (xb, y0+w+g*.4), (xa, y0+w+g)], c(), W_PAINT, .020+R.uniform(-.004, .004), .010, .034, .008, wood=True) for xa, xb in ((x0, xm), (xm, x1))]
    for q in ((-2.5, -.9, -1.6, 1.4, 620), (-1.2, 1.5, 1.1, 2.5, 620), (-1.5, .5, -2.5, -1.2, 420), (1.0, 2.3, .3, 1.6, 420), (-1.4, 1.4, -1.2, 1.2, 260)): clippings(b, R, *q, ('#D9BC7A', '#C4A562', '#E6CF96', '#B0904E'))
    for _ in range(9): a, q = R.uniform(0, 6.283), R.uniform(1.6, 2.6); hay(b, R, 0, 0, 0, 0) if False else None
    # rampa di terra con traversine, dal portello al pavimento
    p1, p0 = Vector((1.35, -1.95, 1.20)), Vector((2.15, .55, 0)); L = math.hypot(p0.x-p1.x, p0.y-p1.y); rz = -math.degrees(math.atan2(p0.x-p1.x, p0.y-p1.y)); zz = lambda y: 1.2*(1-min(1, max(0, y/L))); hw = .46
    with put(b, p1.x, p1.y, 0, rz):
        dirt = lambda u, v: tuple(k*(.85+.3*n3((u*3, v*9, 4), 1.3)) for k in hx('#8A6A44')); sheet(b, lambda u, v: Vector((lerp(-hw, hw, u), lerp(-.80, L+.10, v), zz(lerp(-.80, L+.10, v))+.012*n3((u*4, v*14, 0), 1.))), 14, 60, PLASTER, dirt, lambda u, v: (tri_wave(u*.8), tri_wave(v*3)))
        for y in [-.62, -.28]+[.16+.30*i for i in range(8)]: s_ = -math.degrees(math.atan2(1.2, L)) if y > 0 else 0; tn = put(b, 0, y, zz(y)+.022, R.uniform(-2, 2), s_); tn.__enter__(); box(b, R, (0, 0, 0), (hw*2+.02, .085, .050), tuple_hex('#8E6A42', R.uniform(.86, 1.12)), 0, bev=.014); [rod(b, (sx*(hw-.05), 0, .02), (sx*(hw-.05), 0, .034), .014, '#5E4632', n=8) for sx in (-1, 1)]; tn.__exit__(None, None, None)
        for sx in (-1, 1):                                                                              # fianchi di terra e sassi
            with tint(b, '#54483A'): sheet(b, lambda u, v: Vector((sx*hw, lerp(-.80, L+.06, u), v*zz(lerp(-.80, L+.06, u))-.01)), 24, 6, PLASTER, lambda u, v: .6+.4*v, lambda u, v: (tri_wave(u*3), .1+.6*v), flip=sx < 0)
        with tint(b, '#54483A'): quad(b, [(-hw, -.80, -.01), (hw, -.80, -.01), (hw, -.80, 1.2), (-hw, -.80, 1.2)], PLASTER, .8)
        for i in range(8):
            y0 = -.80+.40*i; h_ = zz(y0+.36)-.05
            if h_ > .16:
                with put(b, -hw, y0+.40, 0, -90), tint(b, R.choice(('#6A665E', '#5C5852', '#747068'))): stone_field(b, R, 0, .40, 0, h_, .11, row=(.20, .32), wd=(.20, .34))
        [box(b, R, (sx*hw, (L-.80)/2+.0, 0), (.0, .0, .0)) for sx in ()]; [pole(b, R, (-hw-.02, y, zz(y)-.05), (-hw-.04, y+.02, zz(y)+.86), .028, '#8E7658') for y in (-.55, .55, 1.65)]; tube(b, [(-hw-.03, -.55, 2.02), (-hw-.05, 0, 1.92), (-hw-.04, .55, zz(.55)+.82), (-hw-.05, 1.1, zz(1.1)+.76), (-hw-.04, 1.65, zz(1.65)+.82)], .018, col=ROPE, n=8, reg=THATCH); clippings(b, R, -.4, .4, L-.5, L+.4, 0)
    M0 = Matrix.Translation((p1.x, p1.y, 0)) @ Matrix.Rotation(math.radians(rz), 4, 'Z'); rm.col.append((M0, [-hw, -1.0, 0], [hw, .0, 1.2])); rm.col += [(M0, [-hw, y, 0], [hw, y+.30, max(.05, zz(y+.30)-.02)]) for y in (0, .30, .60, .90, 1.2, 1.5)]; [rm.col.append((M0, [-hw-.09, y, 0], [-hw, y+.5, zz(y+.5)+.8])) for y in (-.95, -.45, .05, .55, 1.05)]
    # portello basso sotto un arco di blocchi
    m = rm.g['WallFront']; yd = -.66
    with put(m, p1.x, p1.y, 1.2, rz):
        with put(m, 0, yd, 0, 180):
            [box(m, R, (-.42+.14*(i+.5), -.02, .50), (.134, .05, 1.0), tuple_hex('#9A6E46', R.uniform(.86, 1.12)), 2, bev=.012) for i in range(6)]; [box(m, R, (0, -.060, z), (.80, .035, .085), '#6E4E36', 0, bev=.010) for z in (.20, .78)]; seg(m, R, (-.34, -.062, .24), (.34, -.062, .74), (.075, .030), '#6E4E36', .010); [tube(m, [(.32, -.05, .56), (.32, -.11, .53), (.32, -.11, .43), (.32, -.05, .40)], .012, col=BONE_, n=8, reg=PLASTER)]
            for sx in (-1, 1): tube(m, [(sx*.49, -.06, -.02), (sx*.51, -.08, .55), (sx*.44, -.06, 1.02)], .070, .055, BONE_, 12, PLASTER, 5, .05)
            tube(m, [(-.56, -.08, 1.03), (0, -.09, 1.10), (.56, -.08, 1.03)], .062, col=BONE_, n=12, reg=PLASTER, wob=.05); [lash(m, (sx*.46, -.07, 1.03), .085, (1, 0, .2), 4, .013, '#8E6A42') for sx in (-1, 1)]
            with put(m, 0, -.03, 1.13): drape(m, .96, .26, '#8E6A4A', 0, .06, 3, .02, 2)
            with icy(m): [soft(m, (sx*.76, .02, .34*k-.02), (.40, .34, .345), R.choice(ICE_), 9, .012, 20, 12, dark=.82) for sx in (-1, 1) for k in range(3)]; [soft(m, (x, .04, 1.14), (.42, .36, .34), R.choice(ICE_), 9, .012, 20, 12, dark=.82) for x in (-.62, -.20, .22, .64)]
            frost(m, R, (-.4, .02), (.4, .02), 8, .08, -.08); [icicle(m, R, (x, -.13, 1.05), R.uniform(.08, .2), .013) for x in (-.36, -.2, .1, .3)]
    # provviste, da sinistra a destra come nella tavola
    at(p_ice_stack(R), 196, .66, solid=.86); at(p_silver_rail(R), 150, .30); at(p_ham_pole(R), 137, .62, 2.12, 'WallBack', False)
    at(full_basket(R, 'cozze', 1.75), 163, 1.12, solid=False); at(full_basket(R, 'rosse', 1.25), 139, 1.02, solid=False); at(full_basket(R, 'viola', 1.35), 152, 1.42, solid=False)
    for d, i, h_, q in ((121, .42, .52, .19), (113, .55, .42, .16)): m = MB(); jar(m, 0, 0, 0, '#A8563A', h_, q, .52, '#C9A878'); ring_rod(m, (0, 0, h_*.90), q*.60, .010, WAXR, 18); at(m, d, i)
    [at(p_wave_tub(R, c, .345, .64, k == 0), d, .46, solid=.9) for k, (d, c) in enumerate(((103, '#C9963A'), (86.5, '#A8362E'), (70, '#35508A')))]; at(p_fur_rolls(R), 47, .56, rz=6)
    m = MB(); rope_pile(m, R, 0, 0, .20, 5); rope_pile(m, R, .28, -.30, .16, 4); at(m, 27, .52, solid=False); rm.put(p_orca_toy(R), .60, 1.98-.30, 200, .02, solid=False)
    rm.put(p_sled(R), -.50, -2.15, 12, solid=.8); rm.put(p_low_block(R), -.10, .02, 10, .02, solid=.9)
    m = MB(); tube(m, [(0, 0, 0), (.004, -.03, -.35), (0, -.02, -.62)], .012, .010, BONE_, 9, PLASTER); bowl(m, 0, -.06, -.74, .085, '#8E6240'); at(m, 58, .40, 1.85, 'WallBack', False)
    for d, z in ((58, 1.35), (18, 1.25)):                                                               # tacche dei giorni incise sull'osso
        m = MB(); tally(m, R, -.045, 0, 5, 1, .050, '#7E6648'); at(m, d, .37, z, 'WallBack', False)
    at(p_wall_lantern(R), 178, .20, 1.72, 'WallBack', False); rm.put(p_bone_lantern(R, 1.15), .66, -1.72, 0, .0, solid=False)
    rm.cool = True; rm.within = r-.2; rm.light('omni', (0, 0, zc-.95), '#FFB45E', 1.7, 5.0, True); rm.light('omni', (.62, -1.55, .55), '#FFB45E', .9, 2.4, True); rm.light('omni', (-2.45, .1, 1.60), '#FFB45E', .8, 2.6, True)
    for a, z, e in ((30, 2.1, 1.5), (75, 2.5, 1.7), (118, 2.4, 1.7), (160, 2.1, 1.5), (240, 2.2, 1.2)): t = math.radians(a); rm.light('omni', (2.2*math.cos(t), 2.2*math.sin(t), z), '#58C4F4', e*2.2, 3.6)
    rm.open = [(Matrix.Translation((0, 1.1, zr-.25)) @ Matrix.Rotation(math.pi/2, 4, 'X'), 3.0, 1.8)]
    d_ = Vector((p0.x-p1.x, p0.y-p1.y, 0)).normalized(); e = p1+d_*yd; sp = p1-d_*.12; u = e-d_*yd*.36; rm.exits += [dict(to='outside', at=[round(u.x, 2), 1.2, round(-u.y, 2)], lontano=.5)]; rm.info = dict(size=[2*r, 2*r, zt], spawn=[round(sp.x, 2), 1.25, round(-sp.y, 2)], cam='front', sky=.5, ramp=[list(p0), list(p1), 2*hw]); return rm
ROOMS.update(floe_outpost_room=floe_outpost_room, floe_ice_cellar=floe_ice_cellar)
THEME_OF.update(floe_outpost_room='scribe', floe_ice_cellar='store')
