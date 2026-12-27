# ---------- The Floe: rovine e resti (tavola concept 176): capanna di ghiaccio crollata, ossatura di barca, ometti con bandiera, telaio con rete e pesci, focolare
CLOTH_B, STONE_G, CHAR = ('#3F5A86', '#4A6694', '#35507A'), ('#7C808C', '#6A6F7E', '#908C86'), '#2E2622'
def ice_floor(mb, R, rx, ry, k, x=0., y=0., s=(.45, .8)):
    """Lastre di ghiaccio spezzate sotto il resto, con neve e schegge."""
    for i in range(L3(k, k//2, 0)):
        a = 6.28*(i+R.uniform(-.25, .25))/L3(k, k//2, 1); q = R.uniform(*s); f = R.uniform(.85, 1.12)
        ice_slab(mb, R, x+math.cos(a)*rx*f, y+math.sin(a)*ry*f, q, q*R.uniform(.7, 1.), R.uniform(-.004, .03), .12, R.uniform(0, 180), R.uniform(-1.5, 1.5), False)
    for i in range(L3(k//2, k//4, 0)): a = R.uniform(0, 6.28); snow_heap(mb, R, x+math.cos(a)*rx*.8, y+math.sin(a)*ry*.8, R.uniform(.3, .7), R.uniform(.22, .45), R.uniform(.05, .15), R.uniform(0, 180))
def debris(mb, R, rx, ry, k, x=0., y=0., z=.07, L=(.4, 1.1)):
    """Legni spezzati caduti a terra."""
    for _ in range(L3(k, k//2, 0)):
        p = Vector((x+R.uniform(-rx, rx), y+R.uniform(-ry, ry), z)); a = R.uniform(0, 3.14); d = Vector((math.cos(a), math.sin(a), R.uniform(-.05, .12)))*R.uniform(*L)*.5
        woody(mb, R, [p-d, p+Vector((0, 0, .02)), p+d], R.uniform(.045, .08), .03, R.choice((DEAD, DEAD_D)), n=7, frost=.25, tip=False)
def stone_(mb, R, p, size, rz=0, col=None):
    with tint(mb, col or R.choice(STONE_G)), put(mb, *p, rz): boulder(mb, R, (0, 0, 0), size, rough=.11)
def pelt(mb, R, f, col, us=(.0, 1.), k=14, h=.3):
    """Pelliccia distesa sulla superficie f(u, v), con l'orlo sfrangiato."""
    nu, nv = L3(14, 8, 4), L3(8, 5, 3); o = getattr(mb, 't', None); sd = R.uniform(0, 90)
    g = lambda u, v: f(u, v)+Vector((0, 0, .03*n3((u*5, v*5, sd), 1.)))
    with tint(mb, col):
        sheet(mb, g, nu, nv, PLASTER, lambda u, v: .8+.35*n3((u*7, v*7, sd), 1.)); sheet(mb, lambda u, v: g(u, v)-Vector((0, 0, .025)), nu, nv, PLASTER, .6, flip=True)
    fringe(mb, R, lambda t: (g(t, 0), (g(t, 0)-g(t, .3)).normalized()), k, .20, h, (col,)); fringe(mb, R, lambda t: (g(t, 1), (g(t, 1)-g(t, .7)).normalized()), k, .20, h, (col,))
def floe_ruin_hut(R):
    """Capanna di blocchi di ghiaccio mezza crollata, diametro 4 m: porta ad arco buia, pelli e legni spezzati sul tetto, osso fasciato davanti all'ingresso."""
    mb = MB(); r, H = 1.95, 2.25; K = L3(6, 6, 4); prof = lambda t: (r*max(0., math.cos(t*math.pi/2))**.62, H*math.sin(t*math.pi/2)**.95)
    door = lambda a, z: abs(math.atan2(math.sin(a+1.20), math.cos(a+1.20))) < .42 and z < 1.25
    hole = lambda a, z: abs(math.atan2(math.sin(a-2.9), math.cos(a-2.9))) < .75 and z > 1.0
    with tint(mb, '#24405C'): sheet(mb, lambda u, v: (lambda p: Vector((math.cos(6.2832*u)*p[0]*.88, math.sin(6.2832*u)*p[0]*.88, p[1]*.90)))(prof(v*.95)), L3(22, 14, 9), L3(8, 5, 3), PLASTER, .45)
    for i in range(K):
        a0, a1 = i/K*.88, (i+1)/K*.88; (r0, z0), (r1, z1) = prof(a0), prof(a1); rm = (r0+r1)/2; n = max(4, round(2*math.pi*rm/L3(.60, .7, 1.15))); h = math.hypot(r1-r0, z1-z0)
        for j in range(n):
            a = 2*math.pi*(j+.5*(i % 2)+R.uniform(-.07, .07))/n; u = Vector((math.cos(a), math.sin(a), 0)); t_ = Vector((-math.sin(a), math.cos(a), 0)); az = (Vector((0, 0, z1-z0))+u*(r1-r0)).normalized(); ay = t_.cross(az); ay = ay if ay.dot(u) > 0 else -ay; c = u*rm+Vector((0, 0, (z0+z1)/2))
            if door(a, c.z) or hole(a, c.z): continue
            ice_block(mb, R, c+ay*R.uniform(-.03, .05), t_, ay, az, 2*math.pi*rm/n-.02, .34, h-.012, R.uniform(.88, 1.06))
    da = -1.20; d = Vector((math.cos(da), math.sin(da), 0)); s_ = Vector((-d.y, d.x, 0))
    for j in range(L3(7, 7, 5)):                                                                    # arco della porta
        a = math.pi*(j+.5)/L3(7, 7, 5); u = (s_*math.cos(a)+Vector((0, 0, math.sin(a)*1.2))).normalized(); t_ = (-s_*math.sin(a)+Vector((0, 0, math.cos(a)*1.2))).normalized()
        ice_block(mb, R, d*(r+.06)+s_*math.cos(a)*.76+Vector((0, 0, math.sin(a)*1.25+.06)), t_, d, u, .76*math.pi/L3(7, 7, 5)*1.25, .42, .30, R.uniform(.92, 1.06))
    for q in range(L3(9, 6, 3)):                                                                    # blocchi caduti dal lato crollato
        a = 2.9+R.uniform(-1.0, 1.0); rr = R.uniform(2.1, 2.9); z = R.uniform(.10, .22); ang = R.uniform(0, 180)
        ice_block(mb, R, Vector((math.cos(a)*rr, math.sin(a)*rr, z)), polar(1, ang, 0), polar(1, ang+90, 0), Vector((0, 0, 1)), R.uniform(.4, .6), R.uniform(.28, .4), R.uniform(.22, .36), R.uniform(.88, 1.04))
    def roof(u, v):
        a = lerp(-3.05, -2.20, u); t = lerp(.93, .48, v); p = prof(t*.96); k = 1.07+.04*n3((u*4, v*4, 3.), 1.)
        return Vector((math.cos(a)*(p[0]*k+.10), math.sin(a)*(p[0]*k+.10), p[1]*1.03+.10))
    pelt(mb, R, roof, '#6A6064', k=12, h=.34)
    pelt(mb, R, lambda u, v: (lambda a, p: Vector((math.cos(a)*(p[0]+.16), math.sin(a)*(p[0]+.16), p[1]+.14)))(lerp(-.75, .35, u), prof(lerp(.96, .55, v))), '#8C7860', k=10, h=.26)
    for a, b in (((-1.7, -.5, 1.95), (1.5, .4, 2.45)), ((-.9, .9, 2.0), (.8, -.9, 2.50)), ((.2, .3, 2.2), (1.9, -.3, 1.75))):
        woody(mb, R, [a, (Vector(a)+Vector(b))/2+Vector((0, 0, .12)), b], .085, .045, DEAD_D, n=9, frost=.55, tip=False)
    fl_lash(mb, (.1, -.02, 2.40), (1, .3, .2), .11, 4, .03)
    bx, by = d.x*(r+.45)+s_.x*1.05, d.y*(r+.45)+s_.y*1.05
    painted(mb, M_BONE, lambda: bone(mb, R, [(bx, by, -.1), (bx+.04, by, .75), (bx, by, 1.55)], (.13, .085, .15), TUSK, seg=4))
    for sg in (-1, 1): painted(mb, M_BONE, lambda: bone(mb, R, [(bx+sg*.02, by, 1.50), (bx+sg*.11, by, 1.66), (bx+sg*.12, by, 1.74)], (.08, .09, .05), TUSK, seg=3))
    for z, rr in ((.28, .17), (.60, .14), (1.05, .12)): fl_lash(mb, (bx+.02, by, z), (0, 0, 1), rr, 5, .032)
    fur_charm(mb, R, (bx, by-.10, 1.02), .7); roots(mb, R, bx, by, .14, 6, .55, .22)
    debris(mb, R, 2.6, 2.4, 7); ice_floor(mb, R, 2.55, 2.45, 20)
    return mb, [(*q, 'rot', 0) for q in (((-1.6, -1.2, -.1), (1.6, 1.6, 2.0)), ((-2.0, -.6, -.1), (2.0, .9, 1.3)), ((-.9, .9, -.1), (.9, 2.0, 1.3)))]
def floe_wreck(R):
    """Ossatura di una barca lunga 12 m stretta nel ghiaccio: chiglia, coste spezzate, correnti a poppa, ruota di prua alta con traversa e tela strappata."""
    mb = MB(); L = 6.0; half = lambda x: 2.25*max(.12, 1-(abs(x)/(L+.4))**2.4)
    woody(mb, R, [(-L-.9, 0, .95), (-L+.2, 0, .30), (-2, 0, .12), (2, 0, .12), (L-.8, 0, .45), (L+.2, 0, 1.3)], .26, .22, DEAD_D, n=12, groove=.28, frost=.3, tip=False)
    n = 11; tops = {-1: [], 1: []}
    for i in range(n):
        x = lerp(-L+.8, L-.9, i/(n-1)); w = half(x)
        for sg in (-1, 1):
            broke = 1. if x > 1.2 else R.uniform(.55, 1.); H = (1.75+.75*(abs(x)/L)**2)*broke+R.uniform(-.1, .15)
            P_ = [(x, sg*.12, .16), (x+R.uniform(-.05, .05), sg*w*.62, .24), (x, sg*w*.96, .24+H*.45), (x+R.uniform(-.1, .1), sg*w*(1.02 if broke > .8 else .98), .24+H)]
            woody(mb, R, P_, .25, .11 if broke > .8 else .14, R.choice((DEAD, DEAD_D, DEAD)), n=9, groove=.26, frost=.28, tip=False); tops[sg].append(Vector(P_[-1]))
            if C.lod == 0 and broke < .85:
                for k_ in range(3): p = Vector(P_[-1]); woody(mb, R, [p, p+Vector((R.uniform(-.09, .09), R.uniform(-.09, .09), R.uniform(.18, .44)))], .075, .004, DEAD, n=5)
    for sg in (-1, 1):                                                                              # fasciame basso e correnti a poppa
        for z, w_ in ((.42, .80), (.72, .93)):
            for a, b in ((-4.6, -1.3), (-.9, 2.0), (2.3, 4.8)):
                if R.random() < .72 or z < .5: woody(mb, R, [(x, sg*half(x)*w_, z+R.uniform(-.03, .03)) for x in (a, (a+b)/2, b)], .095, .075, DEAD_D, n=8, groove=.2, frost=.35, tip=False)
        rail = [p+Vector((0, 0, -.10)) for p in tops[sg][6:]]+[Vector((L+.15, sg*.18, 2.35))]
        woody(mb, R, rail, .12, .09, DEAD, n=9, frost=.4, tip=False); woody(mb, R, [Vector((p.x, p.y*.97, p.z*.66)) for p in rail], .09, .07, DEAD_D, n=8, frost=.3, tip=False)
        for p in rail[:-1:2]: fl_lash(mb, p, (1, 0, .2), .15, 3, .032)
    prow = [(L+.1, 0, .9), (L+.75, 0, 2.5), (L+.95, 0, 3.9), (L+1.5, 0, 5.1)]
    woody(mb, R, prow, .36, .10, DEAD, n=14, groove=.34, frost=.35); woody(mb, R, [(L+.5, 0, 1.6), (L-.2, 0, 2.9), (L-.5, 0, 3.8)], .17, .05, DEAD_D, n=9, frost=.3)
    woody(mb, R, [(L+.95, -2.0, 3.05), (L+.85, 0, 3.22), (L+.95, 2.1, 3.0)], .11, .09, DEAD_D, n=9, frost=.55, tip=False)
    for sg in (-1, 1): woody(mb, R, [(L+.3, sg*.35, 1.2), (L+.85, sg*1.35, 3.1)], .10, .06, DEAD_D, n=8, tip=False)
    fl_lash(mb, (L+.9, 0, 3.2), (0, 1, 0), .27, 6, .045); fl_lash(mb, (L+.85, 0, 3.05), (.1, 0, 1), .32, 4, .045)
    fringe(mb, R, lambda t: (Vector((L+1.02, lerp(.7, 2.0, t), 2.95)), Vector((1, 0, 0))), 6, .36, 1.35, ('#B9B2A4', '#A9A294', '#C8C2B4'))
    for x, y, z, h in ((-L-.5, .0, .95, 1.5), (-L+1.4, .9, .5, 1.1)):
        woody(mb, R, [(x, y, z-.6), (x+.05, y, z+h*.5), (x-.1, y, z+h)], .17, .10, DEAD, n=10, frost=.4, tip=False); fl_lash(mb, (x, y, z+h*.6), (0, 0, 1), .17, 5, .035)
    woody(mb, R, [(-L+1.0, -1.7, 1.25), (-L+1.5, 0, 1.45), (-L+1.2, 1.6, 1.15)], .11, .08, DEAD_D, n=8, frost=.5, tip=False); woody(mb, R, [(-L-.9, -.9, 1.1), (-L+.6, -.1, .9), (-L+2.2, .5, .7)], .2, .1, DEAD_D, n=10, frost=.5)
    pelt(mb, R, lambda u, v: Vector((lerp(-L-.3, -L+.7, u), lerp(-.75, -.15, v), 1.12-.5*v*v)), '#7A6A58', k=8, h=.3)
    debris(mb, R, 4.6, 1.3, 16, z=.22, L=(.5, 1.6))
    for i in range(L3(12, 8, 4)): x = R.uniform(-L+.6, L-1.0); snow_heap(mb, R, x, R.uniform(-.6, .6)*half(x), R.uniform(.5, 1.0), R.uniform(.35, .6), R.uniform(.14, .30), R.uniform(-20, 20), .04)
    for i in range(L3(30, 18, 8)):                                                                  # ghiaccio che stringe lo scafo
        x = R.uniform(-L+.2, L+.4); sg = R.choice((-1, 1)); h = R.uniform(.25, .9)
        ice_spike(mb, R, (x, sg*(half(min(x, L))+R.uniform(.0, .45)), -.1), h, h*R.uniform(.28, .42), (R.uniform(-.25, .25), sg*.3), zr=(-.3, h*1.2))
    for x, rx in ((-4., 2.2), (0., 2.4), (4., 2.1)): ice_floor(mb, R, rx, 3.0, 14, x, 0, (.5, .95))
    return mb, [(*q, 'rot', 0) for sg in (-1, 1) for q in (((-4.8, sg*1.2-.6 if sg < 0 else 1.2, -.1), (-1.6, sg*2.3 if sg > 0 else -1.2, 1.3)), ((-1.6, 1.45 if sg > 0 else -2.45, -.1), (1.6, 2.45 if sg > 0 else -1.45, 1.6)), ((1.6, 1.15 if sg > 0 else -2.3, -.1), (4.8, 2.3 if sg > 0 else -1.15, 2.0)))]+[((5.4, -.6, 0), (7.2, .6, 3.4), 'rot', 0)]
def floe_cairns(R):
    """Tre ometti di pietre piatte (2,2, 1,6 e 1,5 m) con pali legati, bandiera blu strappata e legni ai piedi."""
    mb = MB(); boxes = []
    for x, y, n, w, hh in ((-.9, .15, 11, .66, .175), (.55, .55, 9, .40, .15), (1.35, -.45, 7, .60, .17)):
        z = 0
        for i in range(n):
            t = i/(n-1); s_ = lerp(w, w*.34, t**.9)*R.uniform(.88, 1.10); h = hh*R.uniform(.85, 1.2); stone_(mb, R, (x+R.uniform(-.04, .04), y+R.uniform(-.04, .04), z+h/2), (s_*1.1, s_*.92, h*.66), R.uniform(0, 180)); z += h*.80
            if i and i % 3 == 0 and C.lod < 2: snow_heap(mb, R, x, y-s_*.35, s_*.5, s_*.3, .05, R.uniform(0, 180), z-h*.1)
        boxes.append(((x-w*.8, y-w*.7, -.1), (x+w*.8, y+w*.7, z), 'rot', 0))
        if n == 11:
            top = Vector((x-.55, y, z+.85)); woody(mb, R, [(x-.05, y+.12, z-.55), (x-.3, y+.1, z+.2), top], .065, .04, DEAD, n=8, tip=False)
            woody(mb, R, [(x-1.15, y+.02, z+.20), (x-.30, y+.05, z+.62)], .035, .03, DEAD_D, n=6, tip=False); fl_lash(mb, (x-.36, y+.08, z+.45), (.3, 0, 1), .07, 4, .022)
            fringe(mb, R, lambda t: (Vector((lerp(x-1.12, x-.38, t), y+.02, lerp(z+.21, z+.58, t))), Vector((0, -1, 0))), 4, .30, .85, CLOTH_B)
        else:
            woody(mb, R, [(x, y+.1, z-.4), (x+.04, y, z+.15), (x-.03, y, z+(.95 if n == 9 else .2))], .05, .018, DEAD, n=7)
            fl_lash(mb, (x, y, z-.05), (0, 0, 1), .10, 3, .022)
        roots(mb, R, x, y, w*.55, 5, .5, .14)
    for i in range(L3(22, 12, 5)): a = R.uniform(0, 6.28); q = R.uniform(.09, .2); stone_(mb, R, (.2+math.cos(a)*R.uniform(1.0, 2.1), math.sin(a)*R.uniform(.7, 1.35), q*.4), (q*1.3, q, q*.7), R.uniform(0, 180))
    debris(mb, R, 1.9, 1.1, 10, .2)
    painted(mb, M_BONE, lambda: bone(mb, R, [(1.0, -1.25, .10), (1.3, -1.15, .12), (1.62, -1.1, .09)], (.085, .045, .08), TUSK, seg=4))
    fur_charm(mb, R, (-1.45, -.45, .45), .5); ice_floor(mb, R, 2.3, 1.55, 18, .2, 0)
    return mb, boxes
def floe_net_frame(R):
    """Telaio di essiccazione largo 4 m: due cavalletti di pali, traversa legata, rete strappata, stracci e pesci appesi."""
    mb = MB(); H = 2.55
    for x, sg, hz in ((-1.95, -1, H+.55), (1.95, 1, H+.25)):
        for dy, lean in ((-.75, .10), (.75, -.10)):
            woody(mb, R, [(x+sg*.12, dy, -.15), (x+lean*sg*.4, dy*.35, H*.62), (x-sg*.12, -dy*.22, hz if dy < 0 else H+.18)], .13, .07, DEAD if dy < 0 else DEAD_D, n=10, groove=.26, frost=.22, tip=False)
        fl_lash(mb, (x, 0, H-.02), (1, 0, 0), .15, 6, .035); fl_lash(mb, (x, 0, H-.02), (0, 0, 1), .15, 4, .03)
        roots(mb, R, x, 0, .5, 6, .65, .16); icy_foot(mb, R, .75, 4, .55, 0, x, 0)
    bar = lambda t: Vector((lerp(-2.35, 2.35, t), 0, H+.06-.14*math.sin(math.pi*t)))
    woody(mb, R, [bar(t) for t in (0, .25, .5, .75, 1)], .085, .075, DEAD, n=9, frost=.45, tip=False)
    woody(mb, R, [(-1.7, -.25, H-.25), (.1, -.3, 1.35), (1.85, -.42, .22)], .11, .08, DEAD_D, n=9, frost=.5, tip=False); fl_lash(mb, (.1, -.3, 1.35), (1, 0, -.6), .14, 5, .03)
    nx, nz = L3(15, 9, 5), L3(10, 6, 3)                                                             # rete: maglie a rombo che cedono
    def net(i, j): u, v = i/nx, j/nz; return Vector((lerp(-1.85, -.30, u)+.07*math.sin(7*v+i), .02+.10*math.sin(math.pi*u)*v, H-.02-.10*math.sin(math.pi*u)-v*(1.25-.55*u)))
    for i in range(nx+1):
        for dj in (1, -1):
            pts = [net(i+dj*k, k) for k in range(nz+1) if 0 <= i+dj*k <= nx]
            if len(pts) > 1: cord(mb, pts, .011, '#3E4A5E')
    cord(mb, [net(i, nz) for i in range(nx+1)], .016, '#3E4A5E')
    fringe(mb, R, lambda t: (bar(lerp(.30, .50, t))-Vector((0, .09, .05)), Vector((0, -1, 0))), 4, .28, 1.15, ('#8F969E', '#7C848E', '#A0A4A8'))
    for k_, t in enumerate((.58, .66, .73, .80)):
        p = bar(t); z = p.z-.34-.06*(k_ % 2); cord(mb, [p+Vector((0, -.08, 0)), Vector((p.x, -.10, z))], .010)
        hang_fish(mb, R, p.x, -.10, z, R.uniform(.46, .62), R.choice(('#7E94A8', '#8FA4B4', '#6E849A')))
    for t in (.04, .53, .96): p = bar(t); cord(mb, [p, p+Vector((0, -.12, -.3)), p+Vector((R.uniform(-.05, .05), -.11, -R.uniform(.6, .9)))], .016, '#4A3424')
    debris(mb, R, 2.2, 1.0, 9, 0, .1); roots(mb, R, 1.7, -.45, .1, 4, .45, .12)
    painted(mb, M_BONE, lambda: bone(mb, R, [(-.65, -.85, .09), (-.3, -.9, .11), (.05, -.82, .08)], (.075, .04, .07), TUSK, seg=4))
    with tint(mb, '#8E8A88'), put(mb, -.75, -.55, .12, 30): lathe(mb, [(0, -.22, .9), (.11, -.17, 1), (.12, .14, 1), (0, .2, .85)], PLASTER, n=L3(10, 7, 5))
    ice_floor(mb, R, 2.5, 1.45, 18)
    return mb, [((-2.15, -.55, 0), (-1.75, .55, H), 'rot', 0), ((1.75, -.55, 0), (2.15, .55, H), 'rot', 0)]
def floe_cold_hearth(R):
    """Focolare spento, 2,8 m: due corsi di pietre squadrate, brace annerita, pelliccia sul bordo, rami e un osso appoggiati."""
    mb = MB(); boxes = []
    for row, (z, rr, n) in enumerate(((.13, 1.22, 15), (.38, 1.18, 14))):
        for j in range(n):
            a = 6.2832*(j+.5*row+R.uniform(-.08, .08))/n
            if row and abs(math.atan2(math.sin(a+1.9), math.cos(a+1.9))) < .35: continue
            stone_(mb, R, (math.cos(a)*rr, math.sin(a)*rr, z), (.53, .38, .29), math.degrees(a)+90+R.uniform(-9, 9))
            if row and R.random() < .55 and C.lod < 2: snow_heap(mb, R, math.cos(a)*rr, math.sin(a)*rr, .2, .16, .07, math.degrees(a)+90, z+.11)
    with tint(mb, CHAR): lathe(mb, [(1.02, .02, .7), (.6, .06, 1.), (0, .09, .85)], PLASTER, n=L3(18, 12, 7))
    for i in range(L3(16, 9, 4)):
        a = R.uniform(0, 3.14); p = Vector((R.uniform(-.45, .45), R.uniform(-.45, .45), R.uniform(.10, .20))); d = Vector((math.cos(a), math.sin(a), R.uniform(-.1, .3)))*R.uniform(.16, .4)
        woody(mb, R, [p-d, p+d], R.uniform(.03, .055), .02, R.choice((CHAR, '#4A3A30', DEAD_D)), n=6, tip=False)
    for i in range(L3(60, 24, 0)):
        a = R.uniform(0, 6.28); q = R.random()**.5*.72; s_ = R.uniform(.03, .07); stone_(mb, R, (math.cos(a)*q, math.sin(a)*q, .09), (s_*2.2, s_*1.7, s_*1.2), R.uniform(0, 180), R.choice((CHAR, '#3C3430', '#585050')))
    for a, b, r0 in (((-.25, .1, .12), (-1.85, -.35, 1.05), .09), ((-.2, .35, .14), (-1.35, .9, 1.2), .075), ((-1.0, -.55, .5), (-1.9, -1.0, .72), .06)):
        woody(mb, R, [a, (Vector(a)+Vector(b))/2+Vector((0, 0, .1)), b], r0, .045, DEAD, n=9, frost=.3, tip=False)
    painted(mb, M_BONE, lambda: bone(mb, R, [(.35, .15, .12), (1.05, .35, .62), (1.6, .55, .98)], (.06, .045, .11), TUSK, seg=4))
    pelt(mb, R, lambda u, v: (lambda a, rr: Vector((math.cos(a)*rr, math.sin(a)*rr, .56+.08*math.sin(math.pi*u)-.55*max(0, rr-1.32))))(lerp(1.55, 2.75, u), lerp(.92, 1.55, v)), '#7E6C58', k=10, h=.22)
    pelt(mb, R, lambda u, v: Vector((lerp(-1.75, -1.15, u), lerp(-.75, -.25, v), .34-.5*(u-.5)**2)), '#6A5A4A', k=6, h=.18)
    debris(mb, R, 1.9, 1.7, 8); ice_floor(mb, R, 1.85, 1.8, 18)
    for j in range(L3(8, 6, 4)):
        a = 6.2832*j/L3(8, 6, 4); boxes.append(((math.cos(a)*1.2-.3, math.sin(a)*1.2-.3, -.1), (math.cos(a)*1.2+.3, math.sin(a)*1.2+.3, .5), 'rot', 0))
    return mb, boxes
FLOE_RUINS = {n_: no_skirt(f_) for n_, f_ in (("floe_ruin_hut", floe_ruin_hut), ("floe_wreck", floe_wreck), ("floe_cairns", floe_cairns), ("floe_net_frame", floe_net_frame), ("floe_cold_hearth", floe_cold_hearth))}
