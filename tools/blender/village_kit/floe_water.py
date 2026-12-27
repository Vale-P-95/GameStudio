# ---------- The Floe: acqua e rive (tavola concept 175): paletti del buco, passerella, pancake di ghiaccio, fessura che fuma
def bone_post(mb, R, x, y, h, lean=(0, 0)):
    """Paletto d'osso con la testa a nodo, fasciato di corda."""
    a, b = Vector((x, y, -.2)), Vector((x+lean[0], y+lean[1], h))
    painted(mb, M_BONE, lambda: bone(mb, R, [a, a.lerp(b, .5), a.lerp(b, .86), b, b+Vector((0, 0, .10))], (.12, .095, .10, .15, .05), TUSK))
    fl_lash(mb, a.lerp(b, .62), b-a, .125, 4, .022, '#8A7450')
def floe_hole_marker(R):
    """Due paletti d'osso con pelliccia e legni: segnano dove si pesca e dove riemerge la bestia."""
    mb = MB()
    for sg, h in ((-1, 1.45), (1, 1.2)): bone_post(mb, R, sg*.42, 0, h, (sg*.10, .04))
    woody(mb, R, [(-.95, .1, .12), (0, -.05, .38), (.95, -.12, .20)], .09, .05, '#968974', n=9, frost=.4)
    woody(mb, R, [(-.7, -.3, .05), (.1, -.12, .24), (.8, .25, .06)], .07, .04, '#B8AE9C', n=8)
    fur_charm(mb, R, (-.05, -.22, .80), 1.25); fur_charm(mb, R, (.38, -.18, .52), .7)
    for i in range(L3(5, 3, 2)): a = R.uniform(0, 6.28); snow_heap(mb, R, math.cos(a)*.6, math.sin(a)*.35, .26, .18, .10, R.uniform(0, 180))
    blade(mb, R, (0, 0, -.12), .03, .01, 0, 0, 1, 1.); return mb, [((-.6, -.3, -.2), (.6, .3, 1.0))]
def floe_bridge(R):
    """Passerella di tronchi legati sopra una crepa, 5,2 x 2 m: quattro paletti d'osso e un corrimano di legno storto."""
    mb = MB(); n = L3(13, 9, 5)
    with tint(mb, '#8A7458'):
        for i in range(n):
            x = lerp(-2.45, 2.45, i/(n-1)); painted(mb, M_WOOD, lambda: log(mb, R, (x+R.uniform(-.04, .04), -1.0+R.uniform(-.1, .06), .20+.10*math.sin(math.pi*i/(n-1))), (x+R.uniform(-.04, .04), 1.0+R.uniform(-.06, .1), .20+.10*math.sin(math.pi*i/(n-1))), 2.45/n*1.02, 2.45/n*.94, wob=.10))
    for y in (-.72, .72): woody(mb, R, [(-2.75, y, .02), (-1.2, y, .14), (1.2, y, .14), (2.75, y, .02)], .12, .11, '#6E5F4E', n=10, groove=.14, tip=False)
    for x in (-2.35, 2.35):
        for y in (-1.02, 1.02): bone_post(mb, R, x, y, 1.15+(.2 if y > 0 else 0))
    woody(mb, R, [(-2.7, 1.05, .98), (-1.0, 1.0, 1.16), (.9, 1.06, 1.05), (2.7, 1.02, 1.22)], .085, .07, '#B8AE9C', n=10, frost=.4, tip=False); bone_post(mb, R, 0, 1.04, 1.05)
    for x in (-2.35, 2.35): fl_lash(mb, (x, 1.03, 1.08), (1, 0, 0), .10, 3, .024, '#8A7450')
    fur_charm(mb, R, (-2.35, .92, .85), .9)
    for x in (-2.1, .7, 1.9): snow_heap(mb, R, x, R.choice((-.8, .75)), .34, .18, .06, R.uniform(-20, 20), .32)
    for sg in (-1, 1): [ice_slab(mb, R, sg*R.uniform(2.9, 3.3), y, R.uniform(.45, .65), .45, R.uniform(.02, .10), .5, R.uniform(0, 180), R.uniform(-3, 3)) for y in (-.7, .1, .8)]
    blade(mb, R, (0, 0, -.12), .03, .01, 0, 0, 1, 1.); return mb, [((-2.5, -1.0, -.1), (2.5, 1.0, .30)), ((-2.5, .95, .3), (2.5, 1.12, 1.15))]
def floe_pancakes(R):
    """Ghiaccio a frittelle: sei dischi col bordo rialzato, galleggiano (quota 0 = pelo dell'acqua)."""
    mb = MB(); n = L3(26, 16, 9)
    for x, y, r in ((0, 0, 1.25), (-2.2, .9, .95), (.6, 2.3, 1.0), (2.45, .3, 1.15), (.5, -2.0, .65), (-1.6, -1.35, .8)):
        sd = R.uniform(0, 90); K = [r*(1+.09*n3((math.cos(6.283*i/n)*1.8, math.sin(6.283*i/n)*1.8, sd), 1.)) for i in range(n)]
        def rings():
            vs, cs = [], []
            for j, (k, z, col) in enumerate(((.93, -.25, ICE_D), (1.0, .02, ICE_M), (1.03, .13, '#F2F9FF'), (.93, .19, '#FFFFFF'), (.80, .13, '#DCEAF8'), (.01, .14, '#E8F2FC'))):
                c = hx(col)
                for i in range(n): a = 6.283*i/n; vs.append(Vector((x+math.cos(a)*K[i]*k, y+math.sin(a)*K[i]*k, z+R.uniform(-.008, .008)))); cs.append(tuple(min(1.6, q*R.uniform(.95, 1.05)) for q in c))
            o = getattr(mb, 't', None); mb.t = None; mb.add(vs, [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(5) for i in range(n)], [uv(PLASTER, .5, .5)]*len(vs), cs, smooth=True); mb.t = o
        rings()
    for i in range(L3(16, 8, 0)): a = R.uniform(0, 6.28); q = R.uniform(1.6, 3.6); ice_slab(mb, R, math.cos(a)*q, math.sin(a)*q, R.uniform(.10, .26), R.uniform(.08, .2), .03, .10, R.uniform(0, 180), 0, False)
    blade(mb, R, (0, 0, -.2), .03, .01, 0, 0, 1, 1.); return mb, []
def crack_shard(mb, R, K_, z, dip=0.):
    """Pezzo di lastra rotta: lati spezzati, labbro smussato, piano appena inclinato; dip = quanto scende per metro verso fuori, fino a filo di neve."""
    m = L3(2, 1, 1); c = sum(K_, Vector())/len(K_); P_ = []
    for a, b in zip(K_, K_[1:]+K_[:1]):
        side = Vector((b.y-a.y, a.x-b.x, 0)); side = side.normalized() if side.length > 1e-6 else side
        for j in range(m): t = 0 if j == 0 else (j+R.uniform(-.3, .3))/m; P_.append(a.lerp(b, t)-side*(0 if j == 0 else R.uniform(-.01, .07)))
    tip = Vector((R.uniform(-.02, .02), R.uniform(-.02, .02), 0)); n = len(P_); up = lambda v: max(.03, z+(v-c).dot(tip)-dip*max(0, v.length-1.2))
    ring = [[v+Vector((0, 0, -.1)) for v in P_], [v+Vector((0, 0, up(v)-.035)) for v in P_], [v.lerp(c, .035)+Vector((0, 0, up(v))) for v in P_]]; vs = [v for r in ring for v in r]+[Vector((c.x, c.y, up(c)+.008))]
    flat = [1/(.90+.22*((q*37) % 11)/10) if q >= 2*n else 1 for q in range(3*n)]                      # il piano ha una tinta sola
    ice_add(mb, vs, [(q*n+j, q*n+(j+1) % n, (q+1)*n+(j+1) % n, (q+1)*n+j) for q in range(2) for j in range(n)]+[(2*n+j, 2*n+(j+1) % n, 3*n) for j in range(n)], flat, (-.1, .42))
def floe_steam_crack(R):
    """Fessura a tre bracci fra lastre spesse, col chiarore caldo dal fondo: sotto c'e' una sorgente. 5 m, una pelle stesa su un bordo."""
    mb = MB(); arms = (math.pi/2, math.pi*7/6, math.pi*11/6); gap = .24
    for k in range(3):
        a0, a1 = arms[k], arms[(k+1) % 3]+(6.283 if k == 2 else 0); e0 = Vector((-math.sin(a0), math.cos(a0), 0))*gap; e1 = Vector((math.sin(a1), -math.cos(a1), 0))*gap
        d0, d1 = Vector((math.cos(a0), math.sin(a0), 0)), Vector((math.cos(a1), math.sin(a1), 0)); am = (a0+a1)/2
        rim = [2.45*R.uniform(.72, 1.10) for _ in range(4)]; mid_ = [1.15*R.uniform(.78, 1.12) for _ in range(3)]                   # raggi spezzati: niente orlo diritto
        way = lambda t, e0=e0, e1=e1, a0=a0, a1=a1: Vector((math.cos(lerp(a0, a1, t)), math.sin(lerp(a0, a1, t)), 0))
        off = lambda t, e0=e0, e1=e1: e0*(1-t)**3+e1*t**3; cut = R.uniform(.40, .60); g_ = .035
        at = lambda t, r: way(t)*r+off(t)
        crack_shard(mb, R, [way(.5)*gap*1.16, at(0, mid_[0]), at(.5, mid_[1]), at(1, mid_[2])], .25)
        crack_shard(mb, R, [at(0, mid_[0]+.07), at(0, rim[0]), at(cut*.55, rim[1]), at(cut-g_, rim[1]*.93), at(cut-g_, mid_[1]+.09)], .22, .13)
        crack_shard(mb, R, [at(cut+g_, mid_[1]+.09), at(cut+g_, rim[2]*.90), at(lerp(cut, 1, .5), rim[2]), at(1, rim[3]), at(1, mid_[2]+.07)], .22, .14)
    def glow():
        o = getattr(mb, 't', None); mb.t = None
        for k, a in enumerate(arms):
            d = Vector((math.cos(a), math.sin(a), 0)); s_ = Vector((-d.y, d.x, 0))
            vs = [d*0+Vector((0, 0, .12)), d*2.3+Vector((0, 0, .12))]; L_ = [s_*gap*1.05+Vector((0, 0, .13)), d*2.3+s_*.03+Vector((0, 0, .13))]; R_ = [-s_*gap*1.05+Vector((0, 0, .13)), d*2.3-s_*.03+Vector((0, 0, .13))]
            mb.add([vs[0], vs[1], L_[1], L_[0]], [(0, 1, 2, 3)], [uv(PLASTER, .5, .5)]*4, [(1.6, 1.45, 1.0), (1.3, .75, .35), (1.0, .45, .20), (1.4, .9, .45)], mat=2, smooth=False)
            mb.add([vs[0], R_[0], R_[1], vs[1]], [(0, 1, 2, 3)], [uv(PLASTER, .5, .5)]*4, [(1.6, 1.45, 1.0), (1.4, .9, .45), (1.0, .45, .20), (1.3, .75, .35)], mat=2, smooth=False)
        mb.t = o
    glow()
    with tint(mb, HIDES[1]):
        vs = [Vector((-1.35, -.55, .37)), Vector((-.45, -.32, .37)), Vector((-.30, -.12, .10)), Vector((-1.25, -.30, .37)), Vector((-1.5, -.95, .36)), Vector((-.62, -.82, .36))]
        mb.add(vs, [(4, 5, 1, 0), (0, 1, 2, 3)], [uv(PLASTER, .2+.1*i, .3+.1*i) for i in range(6)], [.9]*6, smooth=False)
    blade(mb, R, (0, 0, -.12), .03, .01, 0, 0, 1, 1.); return mb, [((-2.0, -2.0, -.1), (2.0, 2.0, .22))]
FLOE_WATER = {n_: no_skirt(f_) for n_, f_ in (("floe_hole_marker", floe_hole_marker), ("floe_bridge", floe_bridge), ("floe_pancakes", floe_pancakes), ("floe_steam_crack", floe_steam_crack))}
