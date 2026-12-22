# ---------- case dalle forme diverse (tavola 2)
def hill_house(R):
    mb = MB(); X, YB, H = 4.7, 4.0, 2.95
    zf = lambda x: H*(max(0, 1-abs(x/X)**2.3))**.85-.25
    def f(u, v):
        x = lerp(-X, X, u); s_ = (1-abs(2*u-1)**6)**.5; y = lerp(-2.15, YB, v)*(1 if v < .35 else lerp(1, .55+.45*s_, (v-.35)/.65)); return Vector((x, y, zf(x)*(max(0, 1-(max(0, v-.12)/.88)**2.6))**.75-.28*v+.95*math.sin(math.pi*min(1, v/.92))*max(0, 1-(x/X)**2)+.10*n3((x, y, 0), .8)+(.32*math.sin(math.pi*min(1, v/.3)) if v < .3 else 0)*max(0, 1-abs(x/X)**4)))
    turf(mb, R, f, L3(34, 20, 11), L3(16, 10, 6), 58, (.16, .40))
    W = 3.35; hw = lambda z: X*(max(0, 1-(min(H, z+.42)/H)**(1/.85)))**(1/2.3)
    def spans(a, b):
        h = min(W+.55, hw(b)); return [(-h, -.72), (.72, h)] if a < 2.02 else [(-h, h)]
    with put(mb, 0, -1.75, 0), tint(mb, '#D8C09A'): rows_wall(mb, R, spans, -.4, 2.45, .11, row=(.24, .36), wd=(.35, .75), back_=(.5, .42, .35))
    with put(mb, 0, -1.72, .12): door(mb, R, 1.25, 2.0, col='#3F8F86', step=False)
    for x in (-1.75, 1.75):
        with put(mb, x, -1.90, .82): win(mb, R, .72, .62, frame='#8A6A4C', lit=True)
    n = L3(12, 8, 5); xs = [lerp(-3.85, 3.85, i/n) for i in range(n+1)]                             # trave curva sul ciglio
    for a, b in zip(xs, xs[1:]): log(mb, R, (a, -2.08, zf(a)-.10), (b, -2.08, zf(b)-.10), .11, wob=.1, seg=1, ends=(0, 0))
    steps_stone(mb, R, -1.95, 1.7, 2, .11, .34); 
    with put(mb, 2.6, .2, 1.6): round_chimney(mb, R, .30, 2.3, .24)
    for sg in (-1, 1):
        with put(mb, sg*3.7, -1.95, 0, sg*28): stone_field(mb, R, -.8, .8, -.3, .75, .28, row=(.24, .32), wd=(.35, .6), top_jag=.2)
    flowers(mb, R, [(-2.6, -2.35), (-3.1, -2.3), (2.5, -2.4), (3.0, -2.3), (-1.2, -2.2)], '#EAD9C0'); merge(mb, pot(R, 1.1, True), 1.15, -2.35); tufts(mb, R, [(R.uniform(-4.5, 4.5), -2.35+R.uniform(-.3, .1)) for _ in range(12) if 1])
    return mb, [((-3.4, -1.85, -.4), (3.4, 2.4, 1.7)), ((-2.3, -1.85, 1.7), (2.3, 1.8, 2.6)), ((-4.2, -1.6, -.4), (4.2, 1.8, .8))]
def twin_towers(R):
    mb = MB(); cx2, cy2 = 3.15, .25; w = '#F0E6D2'
    def tower(r, H, doorang, winang, hr, rh):
        with tint(mb, w): drum(mb, R, r*1.03, -.4, H+.2, r*.98)
        sk = [(doorang-18, doorang+18, -1, 2.2)] if doorang else []
        drum_stones(mb, R, r*1.03, -.45, .35, .10, skip=sk); drum_stones(mb, R, r*1.02, .35, .95, .07, keep=.55, skip=sk, inset=.01); drum_stones(mb, R, r, 1.0, H-.3, .05, keep=.05, skip=sk, inset=.02)
        with tint(mb, '#E2C88C', False): roof_face(mb, R, cone_f(r+.70, .10, H-.12, rh, lambda v: (1-v)**1.12), 'thatch', curved=3, T=.2)
        log(mb, R, (0, 0, H+rh-.45), (.05, .02, H+rh+.15), .13, .10, wob=.25); log(mb, R, (.05, .02, H+rh+.1), (.22, .02, H+rh+.55), .08, .04, wob=.3)
        for a in range(0, 360, 30): 
            with on_drum(mb, r-.1, a, H-.16): log(mb, R, (0, .1, 0), (0, -.34, -.02), .06, wob=.1, seg=1)
    tower(2.25, 4.5, 262, None, 0, 3.0)
    with put(mb, cx2, cy2, 0): tower(1.75, 2.45, None, None, 0, 2.35)
    with on_drum(mb, 2.30, 262): door(mb, R, 1.1, 2.05, col='#9A5A44')
    with on_drum(mb, 2.27, 262, 3.15), tint(mb, '#7F97AE'): round_win(mb, R, .34)
    with put(mb, cx2, cy2, 0), on_drum(mb, 1.79, 285, 1.0): arch_win(mb, R, .62, .85, st='#C9B08C'); [plank(mb, R, (sg*.52, -.07, .38), (.30, .05, .72), long=2) for sg in (-1, 1)]
    with put(mb, 1.72, -1.95, 0, -14):                                                            # tettoia tra le due torri
        for x in (-.55, .55): log(mb, R, (x, -.35, -.3), (x, -.35, 1.72), .07, wob=.15)
        roof_face(mb, R, lambda u, v: Vector((lerp(-.9, .9, u), lerp(-.75, .9, v), 1.70+.55*v)), 'shingle', '#A98552', su=.3, sv=.34, T=.06); merge(mb, woodpile(R, 1.0, 4), 0, .55)
    merge(mb, pot(R, 1.5), 2.6, -1.95); merge(mb, pot(R, 1.1, True), -1.55, -2.25); log(mb, R, (-2.55, -.6, -.2), (-2.4, -.55, 2.0), .06, wob=.15)
    return mb, [((-1.7, -1.7, -.4), (1.7, 1.7, 6.6)), ((-2.3, -.9, -.4), (2.3, .9, 4.5)), ((-.9, -2.3, -.4), (.9, 2.3, 4.5)), ((1.85, -1.05, -.4), (4.45, 1.55, 3.6)), ((1.4, -.45, -.4), (4.9, .95, 2.4)), ((2.45, -1.5, -.4), (3.85, 2.0, 2.4)), ((1.1, -2.2, 0), (2.3, -1.4, .8))]
def tower_house(R):
    mb = MB(); a, b, H1, H2 = 1.65, 2.10, 4.5, 1.95; wd = '#CF965A'
    for q, (x, y, rz, w) in enumerate(face_sides(-a, a, -a, a)):
        with put(mb, x, y, 0, rz):
            hole = {0: (w/2-.95, w/2+.10, -1, 2.15), 1: (w/2+.10, w/2+1.05, 2.45, 4.4)}.get(q)
            stone_wall(mb, R, w, H1, hole=hole, row=(.24, .36), wd=(.34, .7))
    with put(mb, -.42, -a+.02, .05): door(mb, R, .95, 1.95, arch=False, col='#C9763E')
    with put(mb, .85, -a-.08, 3.0): win(mb, R, .58, .68, shutters='#A8794C', lit=True)
    with put(mb, -.6, -a-.08, 3.0): win(mb, R, .5, .6, frame='#8A6A4C', lit=True)
    with put(mb, a+.02, .57, 2.52, 90): door(mb, R, .82, 1.75, arch=False, col='#B98450', step=False)
    for q, (x, y, rz, w) in enumerate(face_sides(-b, b, -b, b)):
        with put(mb, x, y, 0, rz):
            for i in range(5): xx = lerp(.45, w-.45, i/4); log(mb, R, (xx, .5, H1-.05), (xx, -.18, H1-.05), .10, wob=.08); log(mb, R, (xx, .42, H1-.75), (xx, .02, H1-.12), .07, wob=.1, seg=2)
            log(mb, R, (-.2, 0, H1+.10), (w+.2, 0, H1+.10), .13, wob=.08); plank_wall(mb, R, w, H2, H1+.12, wd)
            with tint(mb, '#7A583C'):
                for xx in (0, w/3, 2*w/3, w): beam(mb, R, (xx, H1+.1), (xx, H1+H2+.1), .17, .18)
                beam(mb, R, (0, H1+H2), (w, H1+H2), .17, .2)
            with put(mb, w/2, -.06, H1+.85): win(mb, R, .66, .72, lit=True, box=q == 0)
        with put(mb, 0, 0, 0, rz): 
            zr = H1+H2-.05; RH = 3.2; roof_face(mb, R, hip_f(b+.55, b+.55, zr, RH, top=.03, flare=.28), 'slate', '#64809A', su=.34, sv=.30, T=.12); E = b+.55; pr = [(-E*lerp(1, .03, v), -E*lerp(1, .03, v), zr+.08+RH*v**1.28) for v in (0, .33, .66, 1)]; [log(mb, R, p, s_, .075, wob=.05, seg=2, ends=(i == 0, 0)) for i, (p, s_) in enumerate(zip(pr, pr[1:]))]
    with tint(mb, '#6E5640'): quad(mb, [(-b, -b, H1+.08), (-b, b, H1+.08), (b, b, H1+.08), (b, -b, H1+.08)], W_PAINT[1], .7)
    with put(mb, .95, .75, H1+H2+.5): round_chimney(mb, R, .36, 3.0, .28)
    y0 = .55; deck(mb, R, a, a+1.35, y0-.5, y0+.75, 2.45); log(mb, R, (a+1.25, y0-.42, -.4), (a+1.25, y0-.42, 3.4), .09, wob=.12); log(mb, R, (a+1.25, y0+.67, -.4), (a+1.25, y0+.67, 3.4), .09, wob=.12); rail(mb, R, (a+1.28, y0-.42, 2.48), (a+1.28, y0+.68, 2.48), .92, 1); rail(mb, R, (a+.1, y0+.70, 2.48), (a+1.28, y0+.70, 2.48), .92, 1)
    stair(mb, R, (a+.75, -2.75, 0), (a+.75, y0-.5, 2.48), .95, rails=(-1, 1)); log(mb, R, (a+.2, y0-.42, -.4), (a+.2, y0-.42, 2.4), .08, wob=.12)
    merge(mb, pot(R, 1.2), .55, -a-.45); merge(mb, pot(R, .95, True), .95, -a-.40); merge(mb, pot(R, 1.2), -1.45, -a-.4)
    with put(mb, a+1.7, 1.0, 0): barrel(mb, R, .28, .7)
    return mb, [((-a-.08, -a-.08, -.4), (a+.08, a+.08, H1)), ((-b, -b, H1), (b, b, H1+H2+.8)), ((a, y0-.5, 2.38), (a+1.35, y0+.75, 2.5))]+[((a+.25, -2.75+2.8*k/11, -.1), (a+1.25, -2.75+2.8*(k+1)/11, 2.48*(k+1)/11)) for k in range(11)]
def aframe_house(R):
    mb = MB(); W, H, Y0, Y1 = 3.05, 7.2, -2.6, 2.7; blue = '#C09A6C'; fl = .42
    prof = lambda x: H*max(0, 1-abs(x)/W)**(1+fl)
    with put(mb, 0, 0, 0, 90):                                                                    # colmo lungo Y, piu' alto davanti
        for sg in (-1, 1):
            g = lambda u, v, sg=sg: Vector((lerp(Y0-.75, Y1+.35, u), sg*W*1.02*(1-v)*(1+.05*(1-v)), lerp(.10, H+.05, v**(1+fl))+(.75*(1-u)**2.2+.12*u)*v))
            roof_face(mb, R, g, 'shingle', '#A67C54', su=.30, sv=.34, T=.16)
            pr = [g(0, v)+Vector((-.05, 0, .02)) for v in [i/L3(7, 5, 3) for i in range(L3(7, 5, 3)+1)]]; [log(mb, R, p, q, .13, wob=.07, seg=2, ends=(i == 0, 0)) for i, (p, q) in enumerate(zip(pr, pr[1:]))]
        r_ = [Vector((lerp(Y0-.95, Y1+.4, u), 0, H+.05+.75*(1-u)**2.2+.12*u+.08)) for u in [i/5 for i in range(6)]]; [log(mb, R, p, q, .13, wob=.08, seg=2, ends=(i == 0, i == 4)) for i, (p, q) in enumerate(zip(r_, r_[1:]))]
    for y, rz in ((Y0, 0), (Y1, 180)):
        with put(mb, 0, y, 0, rz):
            with put(mb, -W, 0, 0): plank_wall(mb, R, 2*W, 1, 0, blue, top=lambda x: prof(x-W)-.02)
            with tint(mb, '#7A583C'):
                for z in (2.45, 4.75): h_ = W*(1-(z/H)**(1/(1+fl))); beam(mb, R, (-h_, z), (h_, z), .20, .2)
                for x in (-.75, .75): beam(mb, R, (x, 0), (x, min(2.45, prof(x))), .17, .18)
    stone_ = lambda: base_ring(mb, R, -W+.45, W-.45, Y0, Y1, .22)
    stone_()
    with put(mb, 0, Y0-.02, 0): door(mb, R, 1.1, 2.1, col='#5E93B8', stones=False, arch=False)
    for x in (-1.55, 1.50):
        with put(mb, x, Y0-.05, .95): win(mb, R, .55, .60, lit=True, shutters='#5E93B8' if x < 0 else None)
    with put(mb, 0, Y0-.04, 2.95): arch_win(mb, R, .62, 1.25, pointed=True, surround=False); plank(mb, R, (0, -.16, -.06), (.95, .28, .08))
    with put(mb, 0, Y0-.04, 5.0): arch_win(mb, R, .42, .85, pointed=True, surround=False)
    deck(mb, R, -.95, .95, Y0-.62, Y0+.02, 4.72); rail(mb, R, (-.92, Y0-.58, 4.75), (.92, Y0-.58, 4.75), .62, 4); [log(mb, R, (sg*.7, Y0, 4.1), (sg*.7, Y0-.52, 4.66), .06, wob=.1, seg=2) for sg in (-1, 1)]
    lantern(mb, R, .95, Y0-.25, 2.1); merge(mb, bench(R), -1.6, Y0-.05, 0, 0, .75)
    with put(mb, 1.35, Y0-.55, 0, 12): crate(mb, R, .5, .5)
    merge(mb, pot(R, 1.25), 1.85, Y0-.6); merge(mb, pot(R, 1.1, True), 1.0, Y0-.5)
    return mb, [((-2.55, Y0, -.4), (2.55, Y1, 1.4)), ((-1.75, Y0, 1.4), (1.75, Y1, 3.6)), ((-.9, Y0-.4, 3.6), (.9, Y1, 7.2))]
def courtyard_house(R):
    mb = MB(); c = '#EDA45C'; H = 2.35; X = 3.7; t = 2.7; YB, YF = 3.6, -3.5
    clay_box(mb, R, -X, X, YB-t, YB, -.4, H, c, cap=False, p=14); clay_box(mb, R, -X, -X+t, YF, YB-t+.4, -.4, H, c, cap=False, p=14)
    zE, zR = H-.10, H+1.05; tile = '#C46A3C'
    with put(mb, 0, YB-t/2, 0): gable_roof(mb, R, -X-.3, X+.3, t/2+.42, zE, zR, 'coppo', tile, sag=.08, su=.27, sv=.42)
    with put(mb, -X+t/2, 0, 0, 90): gable_roof(mb, R, YF-.3, YB-t/2, t/2+.42, zE, zR, 'coppo', tile, sag=.08, su=.27, sv=.42)
    for x, y, rz in ((X-.04, YB-t/2, 90), (-X+.04, YB-t/2, -90), (-X+t/2, YF+.04, 0)):
        with put(mb, x, y, zE): 
            with put(mb, 0, 0, 0, rz): gable_tri(mb, t/2+.05, .88, c)
    def lowwall(x0, y0, x1, y1, h=1.35):
        d = Vector((x1-x0, y1-y0, 0)); L = d.length; rz = math.degrees(math.atan2(d.y, d.x))
        with put(mb, x0, y0, 0, rz): clay_box(mb, R, -.05, L+.05, -.17, .17, -.4, h, c, cap=False, p=9); [stone(mb, R, L*i/round(L/.5), h-.02, L/round(L/.5), .10, .24, y=.12) for i in range(round(L/.5))]
    lowwall(-X+t, YF+.2, -.05, YF+.2); lowwall(1.35, YF+.2, X, YF+.2); lowwall(X-.17, YF+.2, X-.17, YB-t)
    for x in (.0, 1.3): 
        with put(mb, x, YF+.2, 0): clay_box(mb, R, -.22, .22, -.22, .22, -.4, 1.75, c, cap=False, p=6); lathe(mb, [(.32, 1.74, .8), (.33, 1.84, 1), (0, 1.98, 1)], TERRA, n=L3(10, 7, 5))
    with put(mb, .65, YF+.2, 0):                                                                  # cancello di assi
        for i in range(5): x = lerp(-.38, .38, i/4); plank(mb, R, (x, 0, .72+.10*(1-(x/.4)**2)), (.17, .05, 1.25+.2*(1-(x/.4)**2)), long=2)
        for z in (.35, 1.05): plank(mb, R, (0, -.045, z), (.92, .04, .11))
    with put(mb, -X+t/2, YF-.01, 1.0): win(mb, R, .75, .72, shutters='#8E5E3C', lit=True, box=True)
    with put(mb, X+.0, YB-t/2, 1.05, 90): win(mb, R, .55, .6, shutters='#8E5E3C', lit=True)
    with put(mb, 1.1, YB-t-.0, 0): door(mb, R, 1.0, 1.95, col='#7A8F6A', stones=False, arch=False); 
    with put(mb, 2.7, YB-t-.0, 1.0): win(mb, R, .6, .65, lit=True)
    with put(mb, -X+t+.0, -1.2, 1.0, 90): win(mb, R, .6, .65, lit=True, shutters='#8E5E3C')
    with put(mb, 2.75, YB-.8, H+.2): round_chimney(mb, R, .34, 1.9, .27)
    with put(mb, 1.75, -1.35, 0): drum_stones(mb, R, .62, -.2, .55, .10); lathe(mb, [(.62, .5, .6), (0, .52, .55)], TURF, n=L3(12, 8, 6)); 
    tree(mb, R, 1.75, -1.35, .4, 2.7, 1.1, 620)
    def fv(u, v): return (lerp(2.0, 3.6, u), YB-t-.03, 2.2*v*(.5+.5*math.sin(u*9)**2)), (0, -1, .1)
    ivy(mb, R, fv, 170); ivy(mb, R, lambda u, v: ((X+.02, lerp(YF+.4, -.6, u), 1.4-1.0*v*abs(math.sin(u*7))), (1, 0, .2)), 170)
    for x, y in ((-.45, YF-.35), (1.85, YF-.35), (-.6, -2.6), (3.1, .3)): merge(mb, pot(R, R.uniform(1., 1.4), R.random() < .6), x, y)
    log(mb, R, (2.4, YF-.7, -.05), (2.4, YF-.7, .42), .24, wob=.1); lantern(mb, R, 1.3, YF-.12, 1.5)
    return mb, [((-X, YB-t, -.4), (X, YB, 3.0)), ((-X, YF, -.4), (-X+t, YB-t, 3.0)), ((-X+t, YF, -.4), (.2, YF+.4, 1.7)), ((1.1, YF, -.4), (X, YF+.4, 1.7)), ((.2, YF+.1, -.4), (1.1, YF+.3, 1.5)), ((X-.35, YF, -.4), (X, YB-t, 1.45)), ((1.1, -2.0, -.2), (2.4, -.7, .6))]
def barrel_vault(mb, R, r, z, y0, y1, nA, nY):
    """Volta a botte di conci visti da sotto: filari lungo Y a giunti sfalsati, faccia smussata verso il centro."""
    for i in range(nA):
        a0, a1 = math.pi*i/nA, math.pi*(i+1)/nA; cut = [y0]+[y0+(y1-y0)*(k+(.5 if i % 2 else 0)+R.uniform(-.13, .13))/nY for k in range(0 if i % 2 else 1, nY)]+[y1]
        for ya_, yb_ in zip(cut, cut[1:]):
            if yb_-ya_ < .05: continue
            dp = R.uniform(-.018, .025); q = R.uniform(.86, 1.10); rs = S_PAINT[R.choice((0, 3, 4, 7))]; vs, cs = [], []
            for rr, ia, iy, c in ((r+.10, .0, .0, .30), (r+.0-dp, .04, .010, .66*q), (r-.045-dp, .13, .045, 1.0*q)):
                b0, b1 = lerp(a0, a1, ia), lerp(a1, a0, ia)
                for a, y in ((b0, ya_+iy), (b1, ya_+iy), (b1, yb_-iy), (b0, yb_-iy)): vs.append((rr*math.cos(a)*(1+R.uniform(-.004, .004)), y, z+rr*math.sin(a))); cs.append(c)
            mb.add(vs, [(e*4+t, e*4+(t+1) % 4, e*4+4+(t+1) % 4, e*4+4+t) for e in (0, 1) for t in range(4)]+[(8, 9, 10, 11)], [uv(rs, .5+(.46 if t in (1, 2) else -.46)*g, .5+(.46 if t > 1 else -.46)*g) for g in (1, .96, .86) for t in range(4)], cs, smooth=False)
def hang_lamp(mb, R, x, y, z, drop=.10, s=1.):
    """Lampione di ferro a sei lati appeso a una catenella; z e' il punto d'attacco, ingombro circa 0,5 m sotto."""
    log_iron(mb, R, (x, y, z), (x, y, z-drop-.06*s))
    with put(mb, x, y, z-drop-.44*s):
        with tint(mb, '#FFB04A'): lathe(mb, [(.095*s, .03*s, 1), (.135*s, .28*s, 1)], FIRE, n=6)
        lathe(mb, [(0, -.03*s, .7), (.05*s, -.03*s, .8), (.12*s, .0, .9), (.12*s, .035*s, 1)], IRON, n=6); lathe(mb, [(.17*s, .27*s, .8), (.17*s, .295*s, 1), (.05*s, .37*s, 1), (.03*s, .41*s, 1), (0, .41*s, 1)], IRON, n=6)
        if C.lod < 2: [log_iron(mb, R, (math.cos(a)*.105*s, math.sin(a)*.105*s, .03*s), (math.cos(a)*.145*s, math.sin(a)*.145*s, .29*s)) for a in (math.pi*k/3 for k in range(6))]
def bridge_house(R):
    mb = MB(); a, b, Y = 1.55, 4.35, 1.6; H = 2.75; ya = 1.35; r, sp = 1.45, 1.05
    for sg in (-1, 1):
        x0, x1 = (-b, -a) if sg < 0 else (a, b)
        for q, (x, y, rz, w) in enumerate(face_sides(x0, x1, -Y, Y)):
            with put(mb, x, y, 0, rz): stone_wall(mb, R, w, H if sg < 0 else H, hole=(w/2-.62, w/2+.62, -1, 2.15) if sg < 0 and q == 0 else None, row=(.26, .4), wd=(.38, .85))
    with put(mb, -(a+b)/2, -Y+.02, .05): door(mb, R, 1.05, 2.0, arch=False, col='#9A6A40')
    top = H+.12
    def sp_(za, zb):
        z = (za+zb)/2
        if zb <= sp: return []
        h = math.sqrt(max(0, (r+.02)**2-max(0, z-sp)**2)) if z-sp < r else 0
        return [(-a-.05, -h), (h, a+.05)] if h > .05 else [(-a-.05, a+.05)]
    for y, rz in ((-ya, 0), (ya, 180)):
        with put(mb, 0, y, 0, rz):
            rows_wall(mb, R, sp_, sp, top, .10, row=(.22, .32), wd=(.32, .6)); n = L3(13, 9, 7)
            for i in range(n):
                an = 180*(i+.5)/n; ww = math.pi*(r+.12)/n
                with put(mb, r*math.cos(math.radians(an)), 0, sp+r*math.sin(math.radians(an)), 0, 0, 90-an): stone(mb, R, -ww/2, 0, ww, .30, .20)
    with tint(mb, '#F0DDB6'): barrel_vault(mb, R, r, sp, -ya-.10, ya+.10, L3(11, 9, 7), L3(5, 4, 2))
    for sg in (-1, 1):
        with put(mb, sg*(r+.06), ya if sg > 0 else -ya, 0, 90 if sg < 0 else -90): stone_wall(mb, R, 2*ya, sp+.08, row=(.22, .34), wd=(.34, .62))
    hang_lamp(mb, R, 0, 0, sp+r-.04)
    wd = '#7A583C'
    for x, y, rz, w in ((-a, -ya, 0, 2*a), (a, ya, 180, 2*a)):
        with put(mb, x, y, 0, rz): timber_wall(mb, R, w, 1.55, top, '#EDAE6C', 4, (0, 3), wood=wd)
    gable_roof(mb, R, -a-.3, a+.3, ya+.45, top+1.42, top+2.35, 'shingle', '#A88A5A', su=.34, sv=.32)
    cl = -(a+b)/2; hw = (b-a)/2+.10                                                             # casa di sinistra, intonaco rosso
    clay_box(mb, R, cl-hw, cl+hw, -Y-.1, Y+.1, H, H+2.05, '#DC7452', cap=False, p=16)
    with put(mb, cl, -Y-.12, H+.85): arch_win(mb, R, .48, .75, st='#C9A07C')
    with put(mb, cl-hw+.02, 0, H+.8, -90): win(mb, R, .6, .7, lit=True, shutters='#8E5E3C')
    zE = H+2.05
    for y, rz in ((-Y-.06, 0), (Y+.06, 180)):
        with put(mb, cl, y, zE-.05, rz): gable_tri(mb, hw, .98, '#DC7452')
    with put(mb, cl, 0, 0, 90): gable_roof(mb, R, -Y-.5, Y+.5, hw+.42, zE-.22, zE+1.12, 'coppo', '#C46A3C', sag=.06, su=.27, sv=.42)
    cr = (a+b)/2; hw = (b-a)/2+.22; H2 = 2.45                                                    # casa di destra, a telaio
    for i, (x, y, rz, w) in enumerate(face_sides(cr-hw, cr+hw, -Y-.22, Y+.22)):
        with put(mb, x, y, 0, rz):
            timber_wall(mb, R, w, H2, H+.02, '#EFA072', 3 if i % 2 == 0 else 4, (0, -2) if i % 2 == 0 else (0, 3), wood=wd)
            with put(mb, w/2, -.06, H+.85): win(mb, R, .7, .85, frame=wd, lit=True)
    zE = H+H2
    for y, rz in ((-Y-.22, 0), (Y+.22, 180)):
        with put(mb, cr, y, zE, rz):
            gable_tri(mb, hw, 1.5, '#EFA072')
            with tint(mb, wd): beam(mb, R, (-hw, .02), (0, 1.5), .16, .18); beam(mb, R, (hw, .02), (0, 1.5), .16, .18); beam(mb, R, (0, 0), (0, 1.4), .14, .15)
    with put(mb, cr, 0, 0, 90): gable_roof(mb, R, -Y-.72, Y+.72, hw+.45, zE-.30, zE+1.68, 'shingle', '#8C7258', sag=.10, flare=.1, su=.34, sv=.32)
    with put(mb, cr+.5, .7, zE+.5): round_chimney(mb, R, .30, 1.8, .24)
    with put(mb, 3.0, -Y-.55, 0): barrel(mb, R, .32, .8)
    merge(mb, woodpile(R, 1.0, 3), -1.75, -Y-.05); merge(mb, pot(R, 1.2, True), -4.0, -Y-.45)
    return mb, [((-b, -Y, -.4), (-a, Y, H+2.9)), ((a, -Y, -.4), (b, Y, H+3.2)), ((-a, -ya, 2.35), (a, ya, H+2.2)), ((-a, -ya, 1.6), (-.95, ya, 2.4)), ((.95, -ya, 1.6), (a, ya, 2.4))]
def stepped_house(R):
    mb = MB(); c = '#F0B468'; B = [(-3.4, .15, -2.6, 1.2, 2.45), (-.05, 3.3, -1.5, 2.6, 2.6), (.2, 3.35, -.1, 3.1, 4.45), (-1.9, .75, .75, 3.2, 6.55)]
    for i, (x0, x1, y0, y1, h) in enumerate(B): clay_box(mb, R, x0, x1, y0, y1, -.4, h, c, p=10)
    base = lambda x0, x1, y0, y1: [stone_field(mb, R, 0, 1, 0, 0) for _ in ()]
    for x, y, rz, w in ((-3.35, -2.56, 0, 3.4), (-3.36, 1.1, -90, 3.6), (.15, -1.46, 0, 3.05), (3.27, -1.4, 90, 3.9)):
        with put(mb, x, y, 0, rz): stone_field(mb, R, 0, w, -.4, .22, .08, row=(.2, .3), wd=(.3, .7), top_jag=.12, hole=(w/2-.65, w/2+.65, -1, 2) if rz == 0 and x < -1 else None)
    with put(mb, -1.65, -2.58, 0): door(mb, R, 1.0, 1.95, col='#B5703E', stones=False, arch=False)
    with put(mb, 1.7, -1.49, 1.05): win(mb, R, .5, .55, lit=True)
    with put(mb, 3.27, .4, 1.05, 90): win(mb, R, .6, .65, lit=True, shutters='#8E5E3C')
    with put(mb, -.60, .72, 4.55): win(mb, R, .75, .75, lit=True, shutters='#8E5E3C')
    with put(mb, -.95, .72, 2.35): door(mb, R, .85, 1.75, col='#8E5E3C', stones=False, arch=False, step=False)
    with put(mb, .74, 2.1, 4.25, 90): door(mb, R, .8, 1.7, col='#8E5E3C', stones=False, arch=False, step=False)
    ladder(mb, R, (1.6, -.85, 2.4), (1.6, -.15, 4.85)); ladder(mb, R, (.95, 1.0, 4.25), (.72, 1.25, 6.95), .4)
    for sg in (0, 1): rail(mb, R, ((2.0, .02, 4.42), (3.22, .02, 4.42))[0], (3.22, .02, 4.42), .85, 2) if sg == 0 else rail(mb, R, (3.22, .02, 4.42), (3.22, 2.9, 4.42), .85, 3)
    for x in (-3.1, -.35): log(mb, R, (x, -2.25, 2.2), (x, -2.25, 4.05), .055, wob=.15)
    k = 9                                                                                         # vela a strisce sul terrazzo
    for i in range(k):
        def f(u, v, i=i): x = lerp(-3.15, -.30, (i+u)/k); return Vector((lerp(x, lerp(-1.85, .10, (i+u)/k), v), lerp(-2.35, .72, v), lerp(4.0, 4.65, v)-.42*math.sin(math.pi*v)-.12*math.sin(math.pi*(i+u)/k)))
        with tint(mb, '#D98A4E' if i % 2 else '#F2E4C6'): [sheet(mb, f, 1, L3(7, 4, 2), PLASTER, .95, flip=fl) for fl in (False, True)]
    for i, (x, y, z) in enumerate(((-2.9, -.2, 2.25), (-2.5, .75, 2.25), (.5, -1.1, 2.4), (2.9, -1.1, 2.4), (2.4, -1.15, 2.4), (1.2, 2.6, 4.25), (.0, -2.9, 0), (-3.0, -2.95, 0), (2.7, -1.85, 0), (3.1, -1.8, 0))): merge(mb, pot(R, R.uniform(1.0, 1.6), i % 3 != 2), x, y, z)
    with put(mb, 1.3, -1.95, 0, 14): crate(mb, R, .55, .5)
    with put(mb, -2.2, -.3, 2.25): plank(mb, R, (0, 0, .30), (1.3, .7, .08)); heap(mb, R, 0, 0, .34, .9, .3, '#B5563E', 4, .16)
    with put(mb, -1.3, 2.4, 6.45): log(mb, R, (0, 0, 0), (0, 0, .9), .10, wob=.1); lathe(mb, [(.18, .85, .8), (.2, .95, 1), (0, 1.1, 1)], TERRA, n=8)
    return mb, [((x0, y0, -.4), (x1, y1, h-.2)) for x0, x1, y0, y1, h in B]
def wavy_house(R):
    mb = MB(); X, YF, YB = 4.5, -2.0, 2.5; w = '#E3C79A'
    ev = lambda x: 2.02+.34*math.cos(2*math.pi*x/5.4)-.30*(abs(x)/X)**4; rg = lambda x: 3.35-.50*math.cos(2*math.pi*x/4.8)
    def f(u, v): x = lerp(-X-.35, X+.35, u); e = max(0, 1-abs(x/(X+.36))**5)**.5; y = lerp(YF-.55, YB+.35, v); return Vector((x, y, ev(x)+(rg(x)-ev(x))*math.sin(math.pi*min(1, max(0, v)))**.72*e+.05*n3((x, y, 0), 1.)))
    turf(mb, R, f, L3(36, 22, 12), L3(14, 9, 6), 60, (.14, .32))
    n = L3(18, 11, 7)
    for i in range(n):                                                                            # sottotetto e bordo di legno curvo
        a, b = i/n, (i+1)/n; p, q = f(a, 0), f(b, 0); log(mb, R, p-Vector((0, 0, .09)), q-Vector((0, 0, .09)), .11, wob=.08, seg=1, ends=(0, 0))
    sheet(mb, lambda u, v: f(u, v*.3)-Vector((0, 0, .16)), n, 2, W_NAT[1], .5, lambda u, v: (tri_wave(u*4), v), flip=True)
    for sg in (0, 1): sheet(mb, lambda u, v, sg=sg: (lambda p: Vector((p.x, p.y, lerp(p.z, min(p.z, 1.72), v))))(f(sg, u)), L3(10, 7, 5), 1, W_NAT[1], .55, flip=sg == 0)
    with tint(mb, w): 
        sheet(mb, lambda u, v: (lambda x: Vector((x, YF-.02*n3((x, 0, v*3), 1.4), lerp(-.4, ev(x)+.12, v))))(lerp(-X+.25, X-.25, u)), L3(24, 14, 8), L3(5, 3, 1), PLASTER, lambda u, v: lerp(.68, 1, min(1, v*2.4)), lambda u, v: (tri_wave(u*3.5), v))
        for x, y, rz, L in ((X-.25, YF, 90, YB-YF), (-X+.25, YB, -90, YB-YF), (X-.25, YB, 180, 2*X-.5)):
            with put(mb, x, y, -.4, rz): plaster_wall(mb, R, L, 2.35, 0)
    with put(mb, -X+.25, YF, 0): stone_field(mb, R, 0, 2*X-.5, -.4, .35, .08, row=(.22, .34), wd=(.35, .75), top_jag=.14, hole=(X-1.0, X+.5, -1, 2))
    with put(mb, X-.25, YF, 0, 90): stone_wall(mb, R, YB-YF, 1.5)
    with put(mb, -X+.25, YB, 0, -90): stone_wall(mb, R, YB-YF, 1.5)
    with put(mb, 0, YF-.02, .10): door(mb, R, 1.15, 1.95, col='#6F9A4E', step=False)
    steps_stone(mb, R, YF-.15, 1.6, 2, .09, .32)
    for x in (-2.35, 2.35):
        with put(mb, x, YF-.03, .72): win(mb, R, .78, .60, lit=True, shutters='#8E5E3C')
        with put(mb, x, -1.28, 0):                                                               # abbaino a palpebra
            z0 = f((x+X+.35)/(2*X+.7), .13).z-.10
            def g(u, v): a = math.pi*u; return Vector((.82*math.cos(a)*(1-.25*v), lerp(-.62, 1.25, v), z0+.02+.80*math.sin(a)**.8*(1-v**3*.9)))
            turf(mb, R, g, L3(10, 7, 5), L3(4, 3, 2), 70, (.10, .22)); pr = [g(i/7, 0) for i in range(8)]; [log(mb, R, p-Vector((0, .02, .05)), q-Vector((0, .02, .05)), .075, wob=.08, seg=1, ends=(0, 0)) for p, q in zip(pr, pr[1:])]
            with put(mb, 0, -.42, z0-.02):
                with tint(mb, w): mb.add([(-.72, 0, -.3), (.72, 0, -.3)]+[(.72*math.cos(math.pi*i/6), 0, .02+.68*math.sin(math.pi*i/6)) for i in range(7)], [tuple(range(9))], [uv(PLASTER, .5, .5)]*9, [.85]*9, smooth=False)
                with put(mb, 0, -.02, .06): arch_win(mb, R, .42, .48, surround=False)
    lantern(mb, R, -.95, YF-.2, 1.65); lantern(mb, R, .95, YF-.2, 1.65)
    with put(mb, 3.0, 1.0, 2.5): round_chimney(mb, R, .30, 1.7, .24)
    with put(mb, -X-.05, YF-.1, 0, -90): rows_wall(mb, R, lambda a, b: [(0, lerp(1.9, .5, max(0, a)/1.3))], -.4, 1.3, .13, both=True, th=.45)
    merge(mb, bench(R), -3.3, YF-.02, 0, 0, .72); merge(mb, pot(R, 1.2, True), 1.0, YF-.45); merge(mb, pot(R, 1.1), 1.45, YF-.35); merge(mb, pot(R, 1.1, True), 3.6, YF-.4)
    return mb, [((-X+.2, YF-.05, -.4), (X-.2, YB+.05, 1.9)), ((-X+.6, YF+.4, 1.9), (X-.6, YB-.6, 2.9))]
HOUSES = {"house_hill": hill_house, "house_twin": twin_towers, "house_tower": tower_house, "house_aframe": aframe_house, "house_courtyard": courtyard_house, "house_bridge": bridge_house, "house_stepped": stepped_house, "house_wavy": wavy_house}
