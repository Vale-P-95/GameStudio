"""Vita negli interni di Hollow Plains (D-055, zero crediti): stoffe simulate, stoviglie, avanzi, attrezzi, macchie e foglietti.
Eseguito da hollow_plains_interiors.py dopo gli altri arredi e dopo hollow_plains_interior_light.py (che assegna le classi di superficie)."""
PEWTER, LINEN, PAPER = '#8C9296', '#E4D8BE', '#E8D9B4'
# ---------- stoffe vere: simulazione di tessuto, poi due facce e una tinta a motivo
def weave(mb, R, w, d, M, col, solid=None, pin=None, n=30, frames=34, pattern=None, thick=.007, stiff=6., hem=None, grow=.0, seed=0):
    """Panno w x d simulato. M porta il piano di partenza (X, Y) nello spazio del pezzo; solid = MB su cui cade; pin(u, v) = punti fissati."""
    from mathutils import Matrix as Mx
    sc = bpy.context.scene; nu = n; nv = max(6, round(n*d/w)) if d < w*2.5 else n*2; vs = [M @ Vector((w*(i/nu-.5), d*(j/nv-.5), .5*grow*w*n3((i/nu*3, j/nv*3, seed), 1.3))) for j in range(nv+1) for i in range(nu+1)]; fs = [(j*(nu+1)+i, j*(nu+1)+i+1, (j+1)*(nu+1)+i+1, (j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)]
    me = bpy.data.meshes.new("stoffa"); me.from_pydata(vs, [], fs); ob = bpy.data.objects.new("stoffa", me); sc.collection.objects.link(ob); tmp = [ob]
    if solid is not None:
        ms = bpy.data.meshes.new("appoggio"); ms.from_pydata([tuple(v) for v in solid.v], [], solid.f); os_ = bpy.data.objects.new("appoggio", ms); sc.collection.objects.link(os_); os_.modifiers.new("c", 'COLLISION'); os_.collision.thickness_outer = .006; os_.collision.cloth_friction = 40.; tmp.append(os_)
    m = ob.modifiers.new("s", 'CLOTH'); q = m.settings; q.quality = 7; q.mass = .25; q.tension_stiffness = q.compression_stiffness = 18.; q.shear_stiffness = 8.; q.bending_stiffness = stiff*.05; q.air_damping = 2.; q.shrink_min = q.shrink_max = -grow; m.collision_settings.collision_quality = 3; m.collision_settings.distance_min = .006; m.collision_settings.use_self_collision = False; m.point_cache.frame_start = 1; m.point_cache.frame_end = frames
    if pin: g = ob.vertex_groups.new(name="p"); g.add([j*(nu+1)+i for j in range(nv+1) for i in range(nu+1) if pin(i/nu, j/nv)], 1., 'ADD'); q.vertex_group_mass = "p"; q.pin_stiffness = 1.
    for f in range(1, frames+1): sc.frame_set(f)
    e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); P = [v.co.copy() for v in e.vertices]; N = [v.normal.copy() for v in e.vertices]; sc.frame_set(1)
    for o in tmp: dt = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(dt)
    base = hx(col); cs = []
    for j in range(nv+1):
        for i in range(nu+1):
            u, v = i/nu, j/nv; c = pattern(u, v) if pattern else None; c = hx(c) if c else base
            if hem and min(u*w, (1-u)*w, v*d, (1-v)*d) < .035: c = hx(hem)
            cs.append(c)
    uvs = [uv(PLASTER, tri_wave(.1+w*(i/nu)/1.6), tri_wave(.1+d*(j/nv)/1.2)) for j in range(nv+1) for i in range(nu+1)]; o, mb.cls, t = getattr(mb, 'cls', None), CLOTH_, getattr(mb, 't', None); mb.t = None
    mb.add([p+k*thick for p, k in zip(P, N)], fs, uvs, cs); mb.add(P, [f[::-1] for f in fs], uvs, [tuple(.72*k for k in c) for c in cs]); r = [i for i in range(nu)]+[nu+(nu+1)*j for j in range(nv)]+[(nu+1)*(nv+1)-1-i for i in range(nu)]+[(nu+1)*(nv-j) for j in range(nv)]; k = len(r)
    mb.add([P[i]+N[i]*thick for i in r]+[P[i] for i in r], [(k+i, k+(i+1) % k, (i+1) % k, i) for i in range(k)], [uvs[i] for i in r]*2, [cs[i] for i in r]*2); mb.cls, mb.t = o, t
def flat(x, y, z, rz=0): return Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rz), 4, 'Z')
def slab(x0, x1, y0, y1, z0, z1): m = MB(); P = [Vector((x, y, z)) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]; m.v = P; m.f = [[3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]; return m
def stripes(a, b, k=9, w=.35, axis=0): return lambda u, v: b if ((u, v)[axis]*k) % 1 < w else a
def cloak(mb, R, x, z, w, L, col, y=-.13, hem=None):
    """Mantello appeso a un piolo: raccolto in alto, pieghe che si aprono verso il basso."""
    M = Matrix.Translation((x, y, z-L/2)) @ Matrix.Rotation(math.pi/2, 4, 'X'); o = MB(); weave(o, R, w, L, M, col, slab(-9, 9, -.03, .3, -9, 9), lambda u, v: v > .985 and abs(u-.5) < .16, 26, 40, None, hem=hem)
    for i, p in enumerate(o.v): z_ = max(0., (z-p.z)/L); q = lerp(.16, .56, min(1, z_*1.15)**.8); a = (p.x-x)/w*6.283*3.5+x*7; o.v[i] = Vector((x+(p.x-x)*q+.012*math.sin(a*.5+z_*3), min(-.03, -.075-.055*min(1, .35+z_)*math.sin(a+.6*math.sin(z_*4))+.3*(p.y-y)), p.z+.035*math.sin(a+1)*z_))
    merge(mb, o)
# ---------- stoviglie e avanzi
def plate(mb, R, x, y, z, r=.11, col=PEWTER, food=None):
    turn(mb, [(0, 0, .7), (r*.62, 0, .7), (r, .016, 1), (r*.96, .020, 1), (r*.62, .008, .8), (0, .008, .85)], col, (x, y, z), PLASTER, 22)
    if food == 'bones': [rod(mb, (x-.05+.03*i, y-.02+.02*i, z+.016), (x+.02+.02*i, y+.03-.02*i, z+.022), .006, '#EADDC0', n=6) for i in range(3)]; [soft(mb, (x-.05+.03*i, y-.02+.02*i, z+.008), (.018, .018, .016), '#EADDC0', 2, 0, 7, 5) for i in range(3)]
    if food == 'stew': turn(mb, [(r*.55, .010, .8), (0, .018, 1)], '#8A4A26', (x, y, z), PLASTER, 14); [soft(mb, (x+R.uniform(-.04, .04), y+R.uniform(-.04, .04), z+.012), (.028, .024, .018), R.choice(('#C9783A', '#D9A24E', '#7E8A44')), 2.4, .08, 7, 5) for _ in range(9)]
    if food == 'cheese': wedge(mb, R, [(x-.05, y-.03), (x+.055, y), (x-.05, y+.035)], z+.010, z+.062, '#E6BE55', PLASTER); [soft(mb, (x+R.uniform(-.06, .06), y+R.uniform(-.05, .05), z+.010), (.012, .010, .008), '#E6BE55', 2, .1, 5, 4) for _ in range(7)]
def knife(mb, R, x, y, z, a=0):
    with put(mb, x, y, z, a): box(mb, R, (.055, 0, .005), (.13, .018, .004), STEEL, bev=.001); rod(mb, (-.07, 0, .008), (-.008, 0, .008), .0085, WALNUT, n=7, reg=W_PAINT[0]); rod(mb, (-.012, 0, .008), (-.004, 0, .008), .010, BRASS, n=7)
def spoon(mb, R, x, y, z, a=0, col='#9A6E46'):
    with put(mb, x, y, z, a): rod(mb, (-.09, 0, .006), (.03, 0, .010), .0055, col, .0045, 6, W_PAINT[1]); soft(mb, (.052, 0, .002), (.056, .036, .016), col, 2, 0, 10, 6, W_PAINT[1])
def jug(mb, R, x, y, z, col='#6E4A34', h=.24, a=0):
    with put(mb, x, y, z, a): jar(mb, 0, 0, 0, col, h, h*.36, .55); tube(mb, [(h*.24, 0, h*.88), (h*.52, 0, h*.80), (h*.52, 0, h*.42), (h*.33, 0, h*.30)], .012, col=col, n=8, reg=PLASTER)
def tankard(mb, R, x, y, z, a=0, foam=True, s=1., pew=None):
    """Boccale di peltro o di doghe con cerchi, manico e schiuma."""
    pew = R.random() < .62 if pew is None else pew
    with put(mb, x, y, z, a, s=s):
        if pew: turn(mb, [(0, 0, .6), (.056, 0, .8), (.056, .010, 1), (.049, .018, .85), (.047, .060, .95), (.049, .064, 1.1), (.046, .070, .9), (.044, .112, 1), (.048, .118, 1.1), (.041, .118, .8), (.040, .085, .45), (0, .085, .4)], PEWTER, reg=PLASTER, n=20); tube(mb, [(.044, 0, .104), (.082, 0, .100), (.090, 0, .066), (.066, 0, .030), (.046, 0, .030)], .0065, col=PEWTER, n=7)
        else:
            turn(mb, [(0, 0, .6), (.052, 0, .7), (.046, .115, 1), (.040, .115, .8), (.040, .085, .4), (0, .085, .4)], '#9A6A40', reg=W_PAINT[1], n=16, rep=2); [turn(mb, [(.0525-.0005*q*50, q-.006, .8), (.0545-.0005*q*50, q, 1), (.0525-.0005*q*50, q+.006, .8)], IRONC, reg=PLASTER, n=16) for q in (.018, .092)]
            tube(mb, [(.048, 0, .095), (.088, 0, .090), (.088, 0, .040), (.050, 0, .028)], .008, col='#8A5C36', n=7)
        if foam: soft(mb, (0, 0, .090), (.082, .082, .040), '#F2E6C8', 2, .10, 12, 7); soft(mb, (-.030, .016, .098), (.032, .032, .024), '#F6ECD4', 2, .1, 8, 5); tube(mb, [(-.043, 0, .112), (-.049, .003, .088), (-.050, .001, .064)], .006, .003, '#F2E6C8', 6, PLASTER)
def spill(mb, R, x, y, z, w=.24, d=.16, col='#7A4A22'):
    """Birra o vino versati: velo scuro e lucido dal bordo tondo."""
    n = 22; ph = [R.uniform(0, 6.28) for _ in range(3)]; q = [1+.16*math.sin(2*a+ph[0])+.10*math.sin(3*a+ph[1])+.05*math.sin(6*a+ph[2]) for a in (6.283*i/n for i in range(n))]; o = getattr(mb, 'cls', None); mb.cls = (0., .10)
    with tint(mb, col): mb.add([(x, y, z+.003)]+[(x+w/2*k*q[i]*math.cos(6.283*i/n), y+d/2*k*q[i]*math.sin(6.283*i/n), z+h_) for k, h_ in ((.85, .003), (1., .0006)) for i in range(n)], [(0, 1+i, 1+(i+1) % n) for i in range(n)]+[(1+i, n+1+i, n+1+(i+1) % n, 1+(i+1) % n) for i in range(n)], [uv(PLASTER, .4, .4)]*(2*n+1), [1.]*(n+1)+[.7]*n, mat=1)
    mb.cls = o
def crumbs(mb, R, x, y, z, w=.3, d=.2, k=26, col='#D2A05E'): [soft(mb, (x+R.gauss(0, w*.3), y+R.gauss(0, d*.3), z), (q, q*.8, q*.6), col, 2, .15, 5, 4) for q in (R.uniform(.004, .013) for _ in range(k))]
def coins(mb, R, x, y, z, k=5):
    for i in range(k): h = z+.0045*i if i < 3 else z; px, py = (x+R.uniform(-.003, .003), y+R.uniform(-.003, .003)) if i < 3 else (x+R.uniform(-.06, .06), y+R.uniform(-.05, .05)); turn(mb, [(0, 0, .8), (.014, 0, .8), (.014, .004, 1), (0, .0042, .95)], R.choice((BRASS, COPPER, PEWTER)), (px, py, h), PLASTER, 12)
def dice(mb, R, x, y, z, s=.022, col='#EADDC0'):
    with put(mb, x, y, z+s/2, R.uniform(0, 90)):
        box(mb, R, (0, 0, 0), (s, s, s), col, bev=s*.16); [soft(mb, (a*s*.27, b*s*.27, s*.47), (s*.17, s*.17, s*.07), '#3A2A20', 2, 0, 6, 4) for a, b in ((-1, -1), (1, 1), (0, 0))]; [soft(mb, (a*s*.27, -s*.5, b*s*.27-s*.085), (s*.17, s*.05, s*.17), '#3A2A20', 2, 0, 6, 4) for a, b in ((-1, 1), (1, -1))]
def stub(mb, R, x, y, z, h=.07, r=.020, lit=True):
    """Mozzicone di candela con colate di cera e pozza alla base."""
    o = getattr(mb, 'cls', None); mb.cls = WAX; turn(mb, [(r*2.0, 0, .85), (r*1.7, .004, .9), (r*1.06, .010, .9), (r, h, 1), (r*.72, h-.004, .9), (0, h-.010, 1.)], '#EBDDB8', (x, y, z), PLASTER, 14, wob=.10)
    for _ in range(4): a = R.uniform(0, 6.28); L = R.uniform(.3, .85)*h; tube(mb, [(x+r*.9*math.cos(a), y+r*.9*math.sin(a), z+h), (x+r*1.06*math.cos(a), y+r*1.06*math.sin(a), z+h-L*.5), (x+r*1.08*math.cos(a), y+r*1.08*math.sin(a), z+h-L)], .0035, .006, '#EFE2BE', 6, PLASTER, 3)
    mb.cls = o; rod(mb, (x, y, z+h-.012), (x, y, z+h+.006), .0016, '#2A211C', n=4)
    if lit: wick_flame(mb, x, y, z+h+.004, 1.5)
def wick_flame(mb, x, y, z, s=1.):
    """Fiammella: piede azzurro spento, cuore quasi bianco, punta arancio."""
    n = 8; Z = ((0, .0045, (.55, .22, .05)), (.010, .0095, (1., .55, .16)), (.022, .0100, (1.25, .98, .55)), (.038, .0062, (1.2, .74, .26)), (.058, .0004, (1., .36, .07)))
    with glow(mb, '#FFFFFF'): mb.t = None; mb.add([(x+r*s*math.cos(6.283*i/n)+.004*s*(q/.058)**2, y+r*s*math.sin(6.283*i/n), z+q*s) for q, r, c in Z for i in range(n)], [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(len(Z)-1) for i in range(n)], [uv(PLASTER, .4, .4)]*(n*len(Z)), [c for _, _, c in Z for i in range(n)])
    mb.s[-n*len(Z):] = [(2., q/.058) for q, _, _ in Z for i in range(n)]
def candle(mb, R, x, y, z, h=.12):
    """Candela sul piattello d'ottone, consumata, con la cera che cola."""
    turn(mb, [(0, 0, .7), (.060, 0, .7), (.066, .016, 1), (.060, .016, .9), (.050, .006, .8), (.018, .006, .8), (.022, .030, 1), (0, .030, .9)], BRASS, (x, y, z), PLASTER, 18); ring_rod(mb, (x+.075, y, z+.014), .016, .003, BRASS, 10, 'y'); stub(mb, R, x, y, z+.012, h*R.uniform(.72, 1.05), .017)
def feast(mb, R, h, items):
    """Apparecchia un piano alto h: elenco di (cosa, x, y, extra)."""
    for it in items:
        k, x, y = it[:3]; e = it[3:] or (0,)
        if k == 'plate': plate(mb, R, x, y, h, .115, R.choice((PEWTER, '#9A6E46', '#B9764E')), e[0] or None)
        elif k == 'tankard': tankard(mb, R, x, y, h, e[0], len(e) < 2)
        elif k == 'fallen':
            with put(mb, x, y, h+.052, e[0], 90): tankard(mb, R, 0, 0, 0, 0, False)
            a = math.radians(e[0]); spill(mb, R, x+.22*math.sin(a), y-.22*math.cos(a), h, .30, .20)
        elif k in ('knife', 'spoon', 'jug'): dict(knife=knife, spoon=spoon, jug=lambda m, R_, x_, y_, z_, a_: jug(m, R_, x_, y_, z_, R.choice(('#6E4A34', '#4F6A86', '#8A5A3A')), .24, a_))[k](mb, R, x, y, h, e[0])
        elif k == 'crumbs': crumbs(mb, R, x, y, h)
        elif k == 'coins': coins(mb, R, x, y, h)
        elif k == 'dice': [dice(mb, R, x+R.uniform(-.05, .05), y+R.uniform(-.05, .05), h) for _ in range(3)]
        elif k == 'stub': stub(mb, R, x, y, h, R.uniform(.03, .08))
        elif k == 'spill': spill(mb, R, x, y, h)
        elif k == 'loaf': box(mb, R, (x, y, h+.011), (.34, .20, .022), PINE); loaf(mb, R, x-.03, y, h+.022, .22, e[0]); [soft(mb, (x+.10+.025*i, y+.005*i, h+.022), (.022, .10, .075), '#E2B878', 3, .05, 10, 6) for i in range(2)]; crumbs(mb, R, x+.10, y-.08, h+.022, .16, .10, 18)
        elif k == 'apple': soft(mb, (x, y, h), (.072, .072, .066), R.choice(('#B8362A', '#C9562E', '#C98A3A')), 2.1, .03, 12, 8); rod(mb, (x, y, h+.058), (x+.006, y, h+.078), .002, WALNUT, n=4)
        elif k == 'grapes': [soft(mb, (x+R.gauss(0, .032), y+R.gauss(0, .022), h+R.choice((0, .016, .028))), (.026, .026, .026), R.choice(('#6E3A5E', '#7E4468', '#5E3050')), 2, 0, 7, 5) for _ in range(26)]
# ---------- alle pareti e appesi
def p_notice_board(R, w=1.15, h=.80):
    """Bacheca della locanda: assi, fogli arricciati fissati con chiodi, un disegno di creatura e una mappa."""
    mb = MB(); n = 5; [box(mb, R, (0, -.02, -h/2+h*(i+.5)/n), (w, .035, h/n-.006), R.choice(('#8A6444', '#7E5A3C')), 0, bev=.006) for i in range(n)]
    for s_ in (-1, 1): box(mb, R, (s_*w/2, -.03, 0), (.06, .06, h+.08), '#5E4030', 2, bev=.012); box(mb, R, (0, -.03, s_*h/2), (w+.10, .06, .06), '#5E4030', 0, bev=.012)
    for x, z, a, b, t, k in ((-.38, .12, .24, .32, -4, 0), (-.08, .16, .26, .20, 3, 1), (.25, .10, .30, .36, -2, 2), (-.12, -.16, .22, .26, 5, 0), (-.40, -.24, .18, .13, 8, 0), (.12, -.25, .16, .12, -7, 0), (.42, -.22, .16, .20, 4, 0)):
        with put(mb, x, -.042, z, 0, 0, t):
            f = lambda u, v: Vector((a*(u-.5), -.012*(abs(2*u-1)**3+abs(2*v-1)**3)*(1-v*.6), b*(v-.5)))
            with tint(mb, R.choice((PAPER, '#DCC79A', '#EFE3C4'))): sheet(mb, f, 8, 8, PLASTER, lambda u, v: .86+.14*(1-abs(2*u-1)**4), lambda u, v: (.1+.3*u, .1+.3*v))
            ink_ = '#4A3A30'; soft(mb, (0, -.012, b*.40), (.018, .012, .018), IRONC, 2, 0, 7, 5)
            if k == 0: [box(mb, R, (R.uniform(-.01, .01)-a*.02, -.0035, b*(.26-.09*i)), (a*R.uniform(.45, .74), .001, .0045), ink_, bev=.0004) for i in range(int(b/.040))]
            if k == 1: [box(mb, R, (0, -.004, b*(.2-.22*i)), (a*.62, .001, .007), '#8A3A2E', bev=.0004) for i in range(2)]; ring_rod(mb, (a*.25, -.004, -b*.26), .020, .003, '#8A3A2E', 12, 'y')
            if k == 2:                                                                               # sagoma di creatura con corna, a tratti
                P = [(-.09, -.10), (-.08, .0), (-.04, .05), (.02, .05), (.05, .09), (.085, .10), (.08, .05), (.06, -.10)]; [rod(mb, (p[0], -.004, p[1]), (q[0], -.004, q[1]), .0025, ink_, n=4) for p, q in zip(P, P[1:])]; [rod(mb, (.055+.01*s_, -.004, .095), (.055+.045*s_, -.004, .145), .0022, ink_, n=4) for s_ in (-1, 1)]; [box(mb, R, (0, -.004, -.13-.018*i), (.17-.03*i, .001, .004), ink_, bev=.0004) for i in range(2)]
    return mb
def p_pan_rack(R, w=1.0):
    """Pentole e padelle di rame appese in ordine sparso, con mestoli."""
    mb = MB(); rod(mb, (-w/2, -.10, 0), (w/2, -.10, 0), .013); [rod(mb, (s_*w*.46, 0, .02), (s_*w*.46, -.11, 0), .011) for s_ in (-1, 1)]
    for i, (x, r, k) in enumerate(((-.38, .13, 'pan'), (-.12, .10, 'pan'), (.10, .075, 'pan'), (.27, 0, 'ladle'), (.38, 0, 'fork'))):
        x *= w; t = R.uniform(-5, 5)
        with put(mb, x, -.115, -.01, 0, 0, t):
            [rod(mb, (.012*math.cos(a), 0, .012*math.sin(a)), (.012*math.cos(a+1.05), 0, .012*math.sin(a+1.05)), .003, IRONC, n=4) for a in (0, 1.05, 2.1, 3.14, 4.2, 5.2)]
            if k == 'pan':
                rod(mb, (0, 0, -.02), (0, 0, -.20), .008, IRONC, .010, 7)
                with put(mb, 0, 0, -.20-r, 0, 90): turn(mb, [(0, .045, .55), (r*.80, .045, .6), (r, .0, .9), (r*1.03, -.004, 1), (r*1.0, .006, .8), (r*.84, .052, 1), (0, .054, .9)], COPPER, reg=PLASTER, n=22)
            else:
                rod(mb, (0, 0, -.02), (0, 0, -.30), .005, IRONC, n=6)
                if k == 'ladle': turn(mb, [(0, -.03, .6), (.036, -.012, .8), (.045, .012, 1), (.040, .012, .8), (0, -.018, .5)], COPPER, (0, -.01, -.31), PLASTER, 14)
                else: [tube(mb, [(0, 0, -.28), (q*.7, 0, -.31), (q, -.012, -.38)], .003, .0015, IRONC, 5, PLASTER) for q in (-.018, 0, .018)]
    return mb
def p_hanging_food(R, w=1.6, kinds=('ham', 'onion', 'herb', 'sausage', 'garlic', 'herb', 'ham')):
    """Provviste appese a una trave: prosciutti, salsicce, trecce, mazzi di erbe. Origine sulla trave."""
    mb = MB(); n = len(kinds)
    for i, k in enumerate(kinds):
        x = -w/2+w*(i+.5)/n; L = R.uniform(.10, .22); y = R.uniform(-.03, .03); rod(mb, (x, y, 0), (x, y, -L), .004, '#C9A46A', n=5, reg=PLASTER)
        if k == 'ham':
            with put(mb, x, y, -L, R.uniform(0, 360), R.uniform(-6, 6)): turn(mb, [(0, 0, .8), (.022, -.01, .9), (.026, -.08, 1), (.075, -.18, 1), (.100, -.28, .95), (.085, -.36, .85), (.045, -.40, .75), (0, -.405, .7)][::-1], '#9A4E34', reg=PLASTER, n=16, wob=.08); turn(mb, [(.050, -.402, .9), (0, -.412, 1)][::-1], '#E6CDB0', reg=PLASTER, n=12); ring_rod(mb, (0, 0, -.04), .028, .004, '#D9C08A', 10)
        elif k == 'sausage':
            for s_ in (-1, 1): tube(mb, [(x, y, -L), (x+s_*.035, y, -L-.05), (x+s_*.042, y, -L-.15), (x+s_*.020, y, -L-.23), (x, y+.01*s_, -L-.25)], .017, col='#8E3E2C', n=9, reg=PLASTER, wob=.10)
        elif k == 'herb': bunch(mb, R, x, y, -L, R.choice(('#7E9A4A', '#9A7AB0', '#A8A05A')), .34, .13)
        else: braid(mb, R, x, y, -L, '#C98A4A' if k == 'onion' else '#EDE0CC', .42, .070 if k == 'onion' else .055)
    return mb
def p_mantel_things(R): 
    mb = MB(); jug(mb, R, -.62, -.10, 0, '#4F6A86', .24, 30); stub(mb, R, .58, -.10, 0, .10, .022); stub(mb, R, .66, -.06, 0, .05, .020); book(mb, R, .30, -.10, 0, '#6E3A34', (.20, .15, .045), 12); book(mb, R, .31, -.10, .045, '#4A6A4E', (.18, .13, .035), -8); [tankard(mb, R, -.34+.15*i, -.10+.02*(i % 2), 0, 200+30*i, False) for i in range(3)]; return mb
def p_mud(R, k=9):
    """Impronte di fango secco che si allontanano dalla porta, sempre piu' leggere."""
    mb = MB()
    for i in range(k):
        s_ = 1 if i % 2 else -1; x, y = .10*s_+.04*math.sin(i), .30*i; q = 1-i/k; c = '#4A3524'
        for dy, a, b in ((0, .045, .070), (-.12, .035, .040)):
            m = 12; P = [(x+a*math.cos(6.283*j/m)*R.uniform(.82, 1.12), y+dy+b*math.sin(6.283*j/m)*R.uniform(.82, 1.12), .0035) for j in range(m)]
            if q > .15:
                with tint(mb, c): mb.add([(x, y+dy, .006)]+P, [(0, 1+j, 1+(j+1) % m) for j in range(m)], [uv(PLASTER, .4, .4)]*(m+1), [1.]*(m+1), mat=1, smooth=False)
        dust(mb, R, x, y, .0015, .22, .30, '#7E6244', '#6E4C32', int(46*q)+6)
    return mb
def scatter_straw(mb, R, x0, x1, y0, y1, k, z=.004):
    for _ in range(k): x, y, a, L = R.uniform(x0, x1), R.uniform(y0, y1), R.uniform(0, 6.28), R.uniform(.05, .16); rod(mb, (x, y, z), (x+L*math.cos(a), y+L*math.sin(a), z+R.uniform(0, .012)), .0026, R.choice((STRAWC, '#C09A48', '#E2C478')), .0018, 4, THATCH)
# ---------- pezzi rifatti
def p_round_table(R, r=.6, h=.78, col=OAK):
    """Tavolo tondo a pilastro: piano di assi tagliate in tondo, bordo consumato, piede a crociera."""
    mb = MB(); n = 6; B = [(r*math.cos(6.2832*i/44), r*math.sin(6.2832*i/44)) for i in range(44)]; y = -r
    for i in range(n): e = 2*r/n*R.uniform(.88, 1.12) if i < n-1 else r-y; tile(mb, R, clip(rect_poly(-r, r, y, y+e), B), R.choice((col, col, '#7E5434', '#96683F')), W_PAINT, h, bev=.012, h=.055, gap=.0025, wood=True); y += e
    turn(mb, [(0, h-.056, .4), (r*.985, h-.056, .5), (r*.94, h-.10, .6), (r*.90, h-.10, .55), (0, h-.10, .4)][::-1], col, n=36); turn(mb, [(.10, .10, .8), (.13, .18, 1), (.07, .28, .8), (.12, .45, 1), (.08, .6, .85), (.16, h-.09, 1)], col, n=18, sm=2)
    for i in range(4):
        with put(mb, 0, 0, 0, 90*i+45): seg(mb, R, (.05, 0, .17), (.48, 0, .055), (.09, .10), col); soft(mb, (.47, 0, 0), (.13, .12, .085), col, 3, reg=W_PAINT[1])
    return mb
def p_table_runner(R, L=2.4, d=.85, h=.78, w=.46, col='#7A4668'): mb = MB(); weave(mb, R, L+.62, w, flat(0, .01, h+.05, 1.5), col, slab(-L/2, L/2, -d/2, d/2, h-.07, h), None, 64, 36, lambda u, v: '#C9A050' if min(v, 1-v) < .16 and min(v, 1-v) > .07 else None); return mb
def p_napkin(R, col, rz=7): mb = MB(); weave(mb, R, .30, .52, flat(0, .06, .05, rz), col, slab(-.6, .6, 0, .9, -.07, 0), None, 26, 44, hem='#C9A05A', stiff=1., grow=.12, seed=R.random()*9); return mb
def p_bar_rag(R, col=LINEN): mb = MB(); weave(mb, R, .34, .62, flat(0, -.16, .06, 12), col, slab(-.6, .6, -.12, .6, -.07, 0), None, 24, 42, stripes(col, '#A8453A', 5, .16, 1), stiff=1., grow=.12); return mb
def p_tossed_cloak(R, w=.92, d=.98, h=.45, depth=.32, col='#4E6A50'):
    """Mantello buttato sulla panca: il tessuto e' piu' largo del posto che ha, quindi fa grinze e pieghe vere."""
    mb = MB(); s_ = slab(-1.1, 1.1, -depth/2, depth/2, h-.06, h); g = slab(-3, 3, -3, 3, -.1, .012); k = len(s_.v); s_.v += g.v; s_.f += [[i+k for i in f] for f in g.f]
    weave(mb, R, w, d, flat(.05, .16, h+.10, 27), col, s_, None, 46, 58, stiff=.6, grow=.26, seed=R.random()*9); return mb
def p_cloaks(R, w=.95):
    mb = MB(); box(mb, R, (0, -.02, 0), (w, .045, .12), HONEY, 0, bev=.012)
    for i in range(4): x = -w/2+w*(i+.5)/4; tube(mb, [(x, -.03, 0), (x, -.10, .01), (x, -.14, .05)], .013, .010, OAK, 8); soft(mb, (x, -.142, .040), (.032, .032, .026), OAK, 2, 0, 9, 6, W_PAINT[1])
    cloak(mb, R, -w*.375, .02, .80, 1.12, '#6E3A5E', hem='#B98A3E'); cloak(mb, R, w*.125, .02, .72, 1.0, '#3F6E70'); 
    with put(mb, w*.375, -.045, -.10, 0, 82):                                                         # cappello di paglia appeso per la falda
        o_ = '#C9A45E'; turn(mb, [(.215, .012, .7), (.225, .004, .9), (.215, -.004, 1), (.11, .002, 1), (.105, .040, 1), (.090, .085, 1), (.055, .108, 1), (0, .112, 1)], o_, reg=THATCH, n=26, wob=.03, rep=3); turn(mb, [(.108, .010, .8), (.112, .022, 1), (.106, .036, .8)], '#7A3A34', reg=PLASTER, n=24)
    return mb
def shaving_heap(mb, R, x, y, w=.9, h=.16, k=130, cols=('#E2BC80', '#D6A868', '#EBCB96')):
    """Mucchio di trucioli lunghi e arricciati, fitto al centro e rado ai bordi."""
    for i in range(k):
        a = R.uniform(0, 6.283); q = R.random()**.75; z = h*max(0, 1-(q/.8)**1.6)*R.uniform(.35, 1); big = R.uniform(.022, .050)
        with put(mb, x+w/2*q*math.cos(a), y+w/2*q*math.sin(a), z+.012, R.uniform(0, 360)), tint(mb, R.choice(cols)):
            t_, wd, tw = R.uniform(4, 9), R.uniform(.022, .042), R.uniform(-.05, .05); tilt = R.uniform(-.7, .7); m0 = len(mb.m)
            sheet(mb, lambda u, v: Vector(((v-.5)*wd+tw*u, big*(1-.45*u)*math.cos(t_*u), big*(1+math.sin(t_*u)*(1-.45*u))+(v-.5)*wd*tilt)), 9, 1, PLASTER, lambda u, v: lerp(.66, 1.04, u)); mb.m[m0:] = [1]*(len(mb.m)-m0)
def p_sawhorses(R, l=1.7):
    """Due cavalletti con un'asse segata a meta', la sega ancora nel taglio e i listelli gia' pronti."""
    mb = MB(); c = '#8A5F3C'
    for x in (-l*.30, l*.30):
        box(mb, R, (x, 0, .60), (.10, .66, .09), c, 2, bev=.014); box(mb, R, (x, 0, .22), (.05, .46, .06), c, 1)
        for sy in (-1, 1):
            for sx in (-1, 1): rod(mb, (x+sx*.03, sy*.24, .58), (x+sx*.15, sy*.31, 0), .030, c, n=7)
    for y, col, a in ((-.17, '#D3A664', 0), (.12, '#C08C52', 1.5)):
        with put(mb, 0, y, .67, a): box(mb, R, (0, 0, 0), (l, .22, .045), col, 2, bev=.010)
    with put(mb, .02, .12, .715, 3): [box(mb, R, (0, -.07+.07*i, .02), (l*.72-.1*i, .05, .04), ('#C99A58', '#DDB478', '#B8854A')[i], 2, bev=.006) for i in range(3)]
    with put(mb, l*.43, -.17, .72, 90):
        with tint(mb, '#A9ABAE'): sheet(mb, lambda u, v: Vector((lerp(-.34, .26, u), 0, lerp(-.10, lerp(-.02, .06, u), v))), 8, 1, IRON, 1.); sheet(mb, lambda u, v: Vector((lerp(-.34, .26, u), .003, lerp(-.10, lerp(-.02, .06, u), v))), 8, 1, IRON, 1., flip=True)
        box(mb, R, (.31, 0, 0), (.12, .030, .15), WALNUT, 1, bev=.02)
    return mb
def p_timber_stack(R, l=1.9):
    """Tavole a stagionare, separate da listelli perche' passi l'aria."""
    mb = MB(); z = .05
    for s_ in range(4):
        for x in (-l*.36, 0, l*.36): box(mb, R, (x, 0, z), (.05, .62, .035), '#9A7348', 0, bev=.006)
        z += .045
        for i in range(3): box(mb, R, (R.uniform(-.06, .06), -.21+.21*i, z), (l*R.uniform(.92, 1.04), .195, .050), R.choice(('#C99A58', '#B98A52', '#D8B078', '#A87B4A')), 2, bev=.008)
        z += .045
    return mb
def _hung(fn):
    def f(R, *a, **k): mb = fn(R, *a, **k); mb.hung = True; return mb
    return f
p_chandelier, p_hanging_lantern = _hung(p_chandelier), _hung(p_hanging_lantern)
