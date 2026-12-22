# ---------- Cedar Deep, seconda serie: pezzi piccoli chiesti dal livello (concept 01-cedar-ponti)
def forest_trunk_ring_hatch(R): return forest_trunk_ring(R, True)
def rail_post(mb, R, x, h=1.1):
    """Paletto basso e storto, spaccato a mano, con le due corde annodate."""
    dx, dy = R.choice((-1, 1))*R.uniform(.05, .10), R.uniform(-.07, .07); P_ = [Vector((x, 0, -.35)), Vector((x+dx*.4, dy*.6, h*.45)), Vector((x+dx, dy, h))]
    with tint(mb, '#8A5638'): log(mb, R, P_[0], P_[1], .088, .080, wob=.16, seg=2); log(mb, R, P_[1]-Vector((0, 0, .03)), P_[2], .080, .066, wob=.18, seg=2)
    A = [Vector((x+dx*.85, dy*.85, h-.17)), Vector((x+dx*.45, dy*.6, h-.60))]
    for i, p in enumerate(A):
        wrap(mb, p.x, p.y, p.z-.045, .092, L3(4, 3, 1) if i == 0 else L3(2, 2, 1))
        if C.lod == 0:                                                                            # nodo e capo della corda che pende
            with put(mb, p.x+.02, p.y-.105, p.z), tint(mb, ROPE_): lathe(mb, [(0, -.045, .7), (.042, -.028, 1), (.050, 0, 1.1), (.040, .030, 1), (0, .045, .9)], PLASTER, n=7)
            cord(mb, [p+Vector((.03, -.11, -.02)), p+Vector((.05, -.13, -.12)), p+Vector((.035, -.12, -.22-.05*i))], .016)
    return A
def rail_side(mb, R, A, sg, s=.17):
    """Mezza campata di corda verso il paletto vicino, a 3 m: finisce a +-1,5 m nel punto piu' basso, alla stessa quota in ogni modulo."""
    for p, z in zip(A, (.93, .50)):
        n = L3(9, 5, 2); cord(mb, [Vector((p.x+(sg*1.5-p.x)*t, p.y*(1-t), lerp(p.z, z, t)-s*(1-(1-t)**2))) for t in (i/n for i in range(n+1))], .027 if z > .6 else .022)
def forest_rope_rail(R):
    """Corrimano di corda, modulo di 3 m lungo X con il paletto a X = 0."""
    mb = MB(); A = rail_post(mb, R, 0); [rail_side(mb, R, A, sg) for sg in (-1, 1)]; moss_run(mb, R, lambda t: Vector((lerp(-.16, .16, t), R.uniform(-.12, .12), .0)), 5, (.05, .11)); [blade(mb, R, (R.gauss(0, .13), R.gauss(0, .10), 0), R.uniform(.10, .30), L3(.022, .035, .08), R.uniform(.3, 1.), R.uniform(0, 6.28), 1, .85) for _ in range(L3(26, 9, 2))]
    return mb, [((-1.5, -.06, 0), (1.5, .06, 1.05), 'rot', 0)]
def forest_rope_rail_end(R):
    """Paletto di testa: la corda arriva solo da -X e si ferma qui. Per l'altro capo si gira di 180 gradi."""
    mb = MB(); A = rail_post(mb, R, 0, 1.18); rail_side(mb, R, A, -1); moss_run(mb, R, lambda t: Vector((lerp(-.16, .16, t), R.uniform(-.12, .12), .0)), 6, (.06, .13)); [blade(mb, R, (R.gauss(0, .13), R.gauss(0, .10), 0), R.uniform(.10, .30), L3(.022, .035, .08), R.uniform(.3, 1.), R.uniform(0, 6.28), 1, .85) for _ in range(L3(26, 9, 2))]
    for i in range(L3(3, 1, 0)): log(mb, R, (.10*i-.1, .10, -.2), (.12*i-.12+R.uniform(-.05, .05), .13, R.uniform(.18, .34)), .035, .028, wob=.2, seg=1)   # zeppe piantate accanto
    return mb, [((-1.5, -.06, 0), (.08, .06, 1.1), 'rot', 0)]
def tiny_hip(mb, R, z, a, b, h, n):
    """Tettuccio a quattro falde per la lanterna: due corsi di scandole spaccate, coprispigoli e sottotetto. a = mezza gronda, b = mezza cima."""
    for q in range(4):
        with put(mb, 0, 0, z, 90*q):
            for c in range(2):
                t0, t1 = (0, .60) if c == 0 else (.46, 1.); m = L3(n, 2, 1); e = .022*(1-c)+.012
                for i in range(m):
                    y0, y1, z0_, z1 = -lerp(a, b, t0)-R.uniform(0, .018), -lerp(a, b, t1), h*t0**1.25+e+.012*c, h*t1**1.25+e; p, w = [lerp(-1, 1, i/m)+.02, lerp(-1, 1, (i+1)/m)-.02], .026; X = lambda s_, y: s_*abs(y)
                    T = [Vector((X(p[0], y0), y0, z0_+R.uniform(-.004, .006))), Vector((X(p[1], y0), y0, z0_+R.uniform(-.004, .006))), Vector((X(p[1], y1), y1, z1)), Vector((X(p[0], y1), y1, z1))]; B = [v-Vector((0, 0, w)) for v in T]; r = R.choice(W_PAINT); u, k = R.uniform(0, .5), R.uniform(.72, 1.12)
                    with tint(mb, R.choice(('#7C6440', '#6C6A3E', '#8A6C46'))): mb.add(T+B, [(0, 1, 2, 3), (4, 5, 1, 0), (5, 6, 2, 1), (7, 4, 0, 3), (7, 6, 5, 4)], [uv(r, u+(j % 4 in (2, 3))*.3, .1+(j % 4 in (1, 2))*.35) for j in range(8)], [k*1.08]*2+[k*.72]*2+[k*.5]*4, smooth=False)
        with put(mb, 0, 0, 0, 90*q+45), tint(mb, '#8A5638'): log(mb, R, (a*1.45, 0, z+.045), (b*1.41, 0, z+h+.035), .022, .018, wob=.1, seg=1)
def forest_lantern_post(R):
    """Palo con lanterna di corno: due saette, piattello, quattro montanti, riquadri accesi e tettuccio di scandole a due ordini. Alto 2,45 m."""
    mb = MB(); z0 = 1.62
    with tint(mb, '#8A5638'):
        log(mb, R, (0, 0, -.35), (.02, -.01, .9), .095, .085, wob=.14, seg=3); log(mb, R, (.02, -.01, .87), (0, 0, z0-.02), .085, .075, wob=.14, seg=3)
        for a in range(4): d = polar(1, 90*a+45); log(mb, R, Vector((0, 0, z0-.34))+d*.05, Vector((0, 0, z0-.03))+d*.19, .026, wob=.1, seg=1)
        plank(mb, R, (0, 0, z0), (.50, .50, .055), long=0); plank(mb, R, (0, 0, z0+.05), (.40, .40, .045), long=1); h = .40
        for sx in (-1, 1):
            for sy in (-1, 1): plank(mb, R, (sx*.155, sy*.155, z0+.07+h/2), (.045, .045, h), long=2)
        for q in range(4):
            with put(mb, 0, 0, z0+.07, 90*q): [plank(mb, R, (0, -.158, z), (.28, .034, w), long=0) for z, w in ((.02, .045), (h*.62, .022), (h-.02, .045))]; plank(mb, R, (0, -.160, h*.5), (.022, .028, h), long=2)
        plank(mb, R, (0, 0, z0+h+.09), (.46, .46, .04), long=0)
    for q in range(4):
        with put(mb, 0, 0, z0+.07, 90*q), tint(mb, '#FFC070'), fired(True): mb.add([(-.14, -.142, .02), (.14, -.142, .02), (.14, -.142, h-.02), (-.14, -.142, h-.02)], [(0, 1, 2, 3)], [uv(LITC, *z) for z in ((.35, .35), (.65, .35), (.65, .65), (.35, .65))], [1.05, 1.05, .85, .85], smooth=False)
    zt = z0+h+.11; [tiny_hip(mb, R, *q) for q in ((zt, .40, .20, .15, 4), (zt+.17, .24, .05, .15, 3))]
    with put(mb, 0, 0, zt+.30), tint(mb, '#8A5638'): lathe(mb, [(.05, 0, .8), (.03, .05, 1), (.040, .09, 1.1), (0, .15, 1)], PLASTER, n=L3(8, 6, 4))
    wrap(mb, .015, -.008, 1.12, .095, L3(5, 3, 1)); moss_run(mb, R, lambda t: Vector((R.gauss(0, .13), R.gauss(0, .13), .0)), 9, (.06, .15)); moss_run(mb, R, lambda t: Vector((lerp(-.26, .26, t), R.choice((-.24, .24)), zt+.04)), 3, (.03, .06))
    [fern(mb, R, x, y, 0, .34, 6) for x, y in ((.18, -.10), (-.16, .14))]; tufts_at(mb, R, -.35, .35, -.3, .3, 0, L3(12, 5, 1))
    if C.lod == 0: [root(mb, R, [polar(.05, a, .12), polar(.20, a+8, .03), polar(.42, a+20, -.05)], .04, .015) for a in (20, 140, 255)]
    return mb, [((-.12, -.12, -.3), (.12, .12, 1.6)), ((-.25, -.25, 1.6), (.25, .25, 2.4))]
def forest_ledge_roots(R):
    """Radici e muschio che scavalcano il ciglio e pendono: 4 m per 2,5. Origine sul ciglio, roccia dietro (y >= 0, z <= 0), davanti a -Y."""
    mb = MB(); lip = lambda x: -.10-.10*n3((x*.9, 3, 1), 1.); k = L3(17, 11, 6)
    for i in range(k):
        x = lerp(-1.75, 1.75, (i+.5)/k)+R.uniform(-.12, .12); big = i % 4 == 1; r = R.uniform(.085, .125) if big else R.uniform(.032, .065); H = (R.uniform(1.7, 2.45) if big else R.uniform(.7, 2.0))*(1-.35*abs(x/2)); d = R.uniform(-.5, .5); y = lip(x)
        P_ = [(x-d*.5, R.uniform(.55, 1.0), -.02), (x-d*.2, .18, .03+r*.6), (x, y, -.06), (x+d*.25, y-.10-R.uniform(0, .10), -H*.33), (x+d*.55+R.uniform(-.1, .1), y+.02, -H*.68), (x+d*.8, y-R.uniform(.02, .16), -H)]
        root(mb, R, P_, r, r*.22, R.choice(('#A0603F', '#8C5238', '#7A4A36')), 1.3)
        if C.lod < 2:
            for _ in range(3 if big else 1):                                                      # rami sottili che si staccano
                t = R.uniform(.25, .7); q = Vector(P_[3]).lerp(Vector(P_[4]), t); s_ = R.choice((-1, 1)); l = R.uniform(.35, .75); root(mb, R, [q, q+Vector((s_*l*.35, -.10, -l*.25)), q+Vector((s_*l*.55, -.06, -l*.75)), q+Vector((s_*l*.45, -.10, -l*1.2))], r*.45, r*.10, '#8C5238', 1.6)
    for x, rz in ((-1.1, 24), (.35, -14), (1.35, 32)):                                             # radici grosse coricate lungo il ciglio
        with put(mb, x, lip(x)+.06, 0, rz*.4): root(mb, R, [(-.75, .12, -.03), (-.3, -.04, .05), (.2, .03, .06), (.75, .10, -.04)], .085, .045, '#A0603F', 1.4)
    f = lambda t: Vector((lerp(-1.95, 1.95, t), lip(lerp(-1.95, 1.95, t))+R.uniform(-.05, .35), .02)); moss_run(mb, R, f, 46, (.10, .24)); moss_run(mb, R, lambda t: Vector((lerp(-1.8, 1.8, t), -.02, -.10-R.uniform(0, .25))), 24, (.10, .20))
    for _ in range(L3(26, 13, 6)):                                                                # barbe di muschio che pendono dal ciglio e dalle radici
        x = R.uniform(-1.85, 1.85); z = -R.choice((0, .03, .06, .10)); y = lip(x)-.05-R.uniform(0, .08); w = R.uniform(.05, .14)
        for _ in range(L3(9, 4, 2)): blade(mb, R, (x+R.gauss(0, w), y+R.gauss(0, .03), z), -R.uniform(.18, .62), L3(.030, .05, .10), R.uniform(.05, .25), R.uniform(0, 6.28), R.choice((0, 1, 2)), R.uniform(.6, .95))
    [fern(mb, R, R.uniform(-1.7, 1.7), lip(0)+R.uniform(-.02, .25), .03, R.uniform(.32, .58), 7) for _ in range(L3(8, 5, 0))]; tufts_at(mb, R, -1.9, 1.9, -.05, .4, 0, L3(24, 10, 2))
    return mb, [((-1.7, -.12, -1.3), (1.7, .3, -.05), 'rot', 0)]
GORGE = {n_: f_ for n_, f_ in (("forest_trunk_ring_hatch", forest_trunk_ring_hatch), ("forest_rope_rail", forest_rope_rail), ("forest_rope_rail_end", forest_rope_rail_end), ("forest_lantern_post", forest_lantern_post), ("forest_ledge_roots", forest_ledge_roots))}
