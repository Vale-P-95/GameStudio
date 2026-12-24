# ---------- dettagli dei Narrows (tavola narrows-dettagli-2-strumenti): i sedici attrezzi da pesca e da porto, a grandezza vera
# Quota 0 = terra, fronte verso -Y. Gli attrezzi lunghi poggiano su una rastrelliera di legno di mare, quelli piccoli su ceppi o panche.
from mathutils.geometry import tessellate_polygon

DT_WOOD, DT_WOOD_D, DT_WOOD_L, DT_DRIFT = '#A4672F', '#6E4426', '#C08C50', '#8A6A4A'
DT_TEAL, DT_TEAL_D, DT_ROPE, DT_ROPE_D, DT_CREAM = '#2C8E88', '#1F6466', '#BE9450', '#4E4034', '#E4D3AC'
DT_IRON, DT_RUST, DT_BRASS, DT_BRASS_D = '#4C4A4E', '#8C4E28', '#C9973A', '#8A6224'
DT_Z = Vector((0, 0, 1))

def dt_col(col, p, k=1.):
    """Colore di un vertice. 'iron' = ferro arrugginito a chiazze, 'brass' = ottone con velature, altrimenti tinta piena."""
    p = Vector(p)
    if col == 'iron':
        t = min(1., max(0., n3(p, 17, 3)*2.2+.15)); a, b = hx(DT_IRON), hx(DT_RUST); s = k*(1+.35*n3(p, 41, 5))
        return tuple(min(1., lerp(x, y, t)*s) for x, y in zip(a, b))
    if col == 'brass':
        t = min(1., max(0., n3(p, 13, 9)*1.8)); a, b = hx(DT_BRASS), hx(DT_BRASS_D); s = k*(1+.2*n3(p, 33, 2))
        return tuple(min(1., lerp(x, y, t)*s) for x, y in zip(a, b))
    s = k*(1+.12*n3(p, 23, 1)); return tuple(min(1., q*s) for q in hx(col))

def dt_add(mb, vs, fs, uvs, cs, smooth=True, mat=0):
    t = getattr(mb, 't', None); mb.t = None; mb.add(vs, fs, uvs, cs, mat=mat, smooth=smooth); mb.t = t

def dt_spline(P, k=5):
    """Curva morbida (Catmull-Rom) per i punti di controllo."""
    P = [Vector(p) for p in P]; k = L3(max(2, k*3//5), 2, 1)
    Q = [P[0]*2-P[1]]+P+[P[-1]*2-P[-2]]; o = []
    for i in range(1, len(Q)-2):
        a, b, c, d = Q[i-1:i+3]
        for j in range(k):
            t = j/k; o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return o+[P[-1]]

def dt_tube(mb, pts, rad, col, n=8, wood=False, sq=1., caps=True, shade=None, smooth=True, side=None, axis=None):
    """Tubo chiuso lungo una spezzata: raggio e colore possono cambiare a ogni anello (fasce, ghiere, punte); sq schiaccia la sezione."""
    P = [Vector(p) for p in pts]; N = len(P); n = L3(max(min(n, 4), round(n*.7)), max(4, n//2), max(3, n//3))
    r = rad if isinstance(rad, (list, tuple)) else [rad]*N; c = col if isinstance(col, list) else [col]*N
    D = [(P[min(i+1, N-1)]-P[max(i-1, 0)]) for i in range(N)]
    D = [d.normalized() if d.length > 1e-6 else DT_Z.copy() for d in D]
    if axis: D = [Vector(axis)]*N                                  # solidi di rivoluzione: il profilo puo' tornare indietro
    s = Vector(side) if side else (Vector((1, 0, 0)) if abs(D[0].x) < .8 else Vector((0, 1, 0)))
    vs, us, cs = [], [], []; L = 0.; row = W_PAINT[(int(abs(P[0].x*37+P[0].z*11)) % 3)]
    for i, p in enumerate(P):
        d = D[i]; s = (s-d*s.dot(d)).normalized(); t = d.cross(s); L += (p-P[i-1]).length if i else 0
        for k in range(n):
            a = 2*math.pi*k/n; q = p+(s*math.cos(a)+t*math.sin(a)*sq)*r[i]; vs.append(q)
            us.append(uv(row, tri_wave(L/1.4), .08+.84*tri_wave(2*k/n)) if wood else uv(PLASTER, .35+.25*tri_wave(L*2), .35+.25*tri_wave(2*k/n)))
            cs.append(dt_col(c[i], q, (shade(i, k) if shade else 1.)))
    F = [(i*n+k, i*n+(k+1) % n, (i+1)*n+(k+1) % n, (i+1)*n+k) for i in range(N-1) for k in range(n)]
    if caps: F += [tuple(range(n))[::-1], tuple(range((N-1)*n, N*n))]
    dt_add(mb, vs, F, us, cs, smooth)

def dt_turn(mb, z, prof, col, n=14, wood=False, x=0., y=0., sq=1.):
    """Solido di rivoluzione attorno a Z: prof = [(raggio, quota, colore?)]."""
    dt_tube(mb, [(x, y, z+q[1]) for q in prof], [max(.001, q[0]) for q in prof], [q[2] if len(q) > 2 else col for q in prof], n, wood, sq, axis=(0, 0, 1))

def dt_ball(mb, p, r, col, n=10, sz=1.):
    k = L3(5, 4, 3); p = Vector(p)
    dt_tube(mb, [p+Vector((0, 0, -math.cos(math.pi*i/k)*r*sz)) for i in range(k+1)], [max(.001, r*math.sin(math.pi*i/k)) for i in range(k+1)], col, n)

def dt_ring(mb, c, R_, r, col, axis=(0, 1, 0), m=12, n=6, sq=1., wood=False):
    """Toro (anello) attorno a un asse."""
    ax = Vector(axis).normalized(); a = ax.orthogonal().normalized(); b = ax.cross(a); m = L3(max(6, round(m*.7)), max(6, m//2), max(4, m//3)); c = Vector(c)
    dt_tube(mb, [c+(a*math.cos(t)+b*math.sin(t))*R_ for t in (2*math.pi*i/m for i in range(m+1))], r, col, n, wood, sq, caps=False)

def dt_wrap(mb, a, b, R_, turns, r, col=DT_ROPE):
    """Legatura di corda: spire strette attorno all'asse a-b."""
    a, b = Vector(a), Vector(b); d = (b-a).normalized(); s = d.orthogonal().normalized(); t = d.cross(s)
    if C.lod == 2:
        dt_tube(mb, [a, b], R_+r, col, 7); return
    m = L3(7, 5, 0); N = max(2, int(turns*.8*m)); r *= 1.12
    pts = [a.lerp(b, i/N)+(s*math.cos(2*math.pi*i/m)+t*math.sin(2*math.pi*i/m))*R_ for i in range(N+1)]
    dt_tube(mb, pts, r, col, L3(5, 4, 3), shade=lambda i, k: .86 if (i*5//m) % 2 else 1.06)

def dt_rope(mb, ctrl, r, col=DT_ROPE, k=5):
    """Cima ritorta lungo una curva, con il nodo ai capi."""
    P = dt_spline(ctrl, min(k, 5))
    dt_tube(mb, P, r, col, 6, shade=lambda i, q: (1.12, .86, .68)[(i+q) % 3])
    dt_ball(mb, P[-1], r*1.35, col, 6)

def dt_plate(mb, poly, th, col, wood=False, y=0., bev=.0):
    """Sagoma piatta nel piano XZ (antioraria vista dal fronte) spessa th, chiusa."""
    P = [Vector((x, 0, z)) for x, z in poly]
    if sum(a.x*b.z-b.x*a.z for a, b in zip(P, P[1:]+P[:1])) < 0: P = P[::-1]
    n = len(P); ctr = sum(P, Vector())/n
    T = tessellate_polygon([P])
    vs = [p+Vector((0, y-th/2, 0)) for p in P]+[p+Vector((0, y+th/2, 0)) for p in P]
    F = []
    for tri in T:
        i, j, k = tri
        if (P[j]-P[i]).cross(P[k]-P[i]).y > 0: j, k = k, j
        F += [(i, j, k), (n+k, n+j, n+i)]
    row = W_PAINT[2]
    U = lambda p: uv(row, tri_wave(p.z*.7), tri_wave(p.x*3+.2)) if wood else uv(PLASTER, .3+p.x*.4, .3+p.z*.4)
    dt_add(mb, vs, F, [U(p) for p in vs], [dt_col(col, p, 1.05) for p in vs], False)
    for i in range(n):
        j = (i+1) % n; q = [vs[i], vs[n+i], vs[n+j], vs[j]]
        dt_add(mb, q, [(0, 1, 2, 3)], [U(v) for v in q], [dt_col(col, v, .78) for v in q], False)

def dt_links(mb, pts, r, w, col='iron'):
    """Catena: anelli alternati di 90 gradi lungo una curva."""
    P = dt_spline(pts, 6); D = [0.]
    for a, b in zip(P, P[1:]): D.append(D[-1]+(b-a).length)
    k = max(2, int(D[-1]/(r*1.5))); j = 0
    for i in range(k):
        q = D[-1]*(i+.5)/k
        while j < len(D)-2 and q > D[j+1]: j += 1
        d = (P[j+1]-P[j]).normalized(); c = P[j].lerp(P[j+1], (q-D[j])/max(1e-6, D[j+1]-D[j]))
        s = d.orthogonal().normalized(); o = s if i % 2 else d.cross(s)
        m = L3(6, 5, 4)
        dt_tube(mb, [c+d*math.cos(a)*r+o*math.sin(a)*r*.62 for a in (2*math.pi*t/m for t in range(m+1))], w, col, 3, caps=False)

def dt_stump(mb, R, x, y, r, h):
    with tint(mb, DT_DRIFT): log(mb, R, (x, y, 0), (x, y, h), r*1.12, r, wob=.12, seg=2)

def dt_stone(mb, R, x, y, s, col):
    dt_tube(mb, [(x, y, 0), (x, y, s*.3), (x, y, s*.62), (x, y, s*.75)], [s*.62, s*R.uniform(.66, .8), s*.48, s*.1], col, 9, sq=R.uniform(.65, .9), smooth=False)

def dt_rack(mb, R, w, h, y):
    """Rastrelliera: due pali di legno di mare con la traversa legata a quota h."""
    for sx in (-1, 1):
        with tint(mb, DT_DRIFT):
            log(mb, R, (sx*w/2, y+.075, -.05), (sx*w/2+R.uniform(-.02, .02), y+.07, h+.17), .055, .045, wob=.14, seg=3)
        dt_wrap(mb, (sx*w/2, y+.07, h-.045), (sx*w/2, y+.07, h+.045), .056, 4, .011)
        for k in range(L3(2, 2, 1)): dt_stone(mb, R, sx*w/2+(-.07, .08)[k], y+.07+(-.05, .04)[k], R.uniform(.07, .11), R.choice(('#8E9AA0', '#A89F90')))
    with tint(mb, DT_DRIFT): log(mb, R, (-w/2-.12, y, h), (w/2+.12, y, h), .042, .037, wob=.1, seg=4)

def dt_rackbox(w, h, y): return ((-w/2-.1, y-.08, 0), (w/2+.1, y+.15, h+.1))

def dt_lean(x, yb, H, d, z=.02):
    """Posizione e inclinazione di un attrezzo che da terra (d davanti alla traversa) si appoggia alla traversa a quota H."""
    return dict(x=x, y=yb-d, z=z, rx=-math.degrees(math.atan2(d-.075, H)))

# ---------- i sedici attrezzi
def dt_hook(R):
    """Raffio: manico con il pomo, fascia verde acqua, due legature di corda e l'uncino di ferro con l'ardiglione."""
    mb = MB(); dt_rack(mb, R, .8, .95, .2)
    with put(mb, **dt_lean(-.12, .2, .95, .5)), put(mb, 0, 0, 0, 0, 0, 6):
        dt_turn(mb, 0, [(.022, 0), (.042, .006), (.044, .06), (.031, .075), (.029, .4), (.031, .66)], DT_WOOD_L, 10, True)
        dt_turn(mb, 0, [(.036, .66), (.038, .68), (.037, .92), (.035, .93)], DT_TEAL, 12)
        for z in (.70, .90): dt_ring(mb, (0, 0, z), .038, .006, DT_BRASS_D, (0, 0, 1), 12, 4)
        dt_wrap(mb, (0, 0, .735), (0, 0, .865), .042, 8, .0095)
        dt_turn(mb, 0, [(.032, .93), (.03, 1.1)], DT_WOOD, 10, True)
        dt_wrap(mb, (0, 0, .955), (0, 0, 1.045), .036, 6, .009)
        dt_turn(mb, 0, [(.036, 1.09), (.036, 1.14), (.026, 1.15)], 'iron', 10)
        h = dt_spline([(0, 0, 1.12), (0, 0, 1.36), (.035, 0, 1.49), (.14, 0, 1.55), (.245, 0, 1.49), (.27, 0, 1.36), (.22, 0, 1.24)], 6)
        N = len(h); dt_tube(mb, h, [.022 if i < N-6 else max(.003, .022*(N-1-i)/6) for i in range(N)], 'iron', 8)
        dt_tube(mb, [(.247, 0, 1.292), (.285, 0, 1.33), (.30, 0, 1.385)], [.013, .008, .002], 'iron', 6)
    return mb, [dt_rackbox(.8, .95, .2), ((-.2, -.3, 0), (.05, .13, .9))]

def dt_rod(R):
    """Canna da pesca di canna dorata, anelli con le legature verde acqua, mulinello d'ottone, lenza, piombo ed esca di piume."""
    mb = MB(); dt_rack(mb, R, .7, 1.0, .25)
    lean = dt_lean(-.28, .25, 1.0, .55); M0 = None
    with put(mb, **lean), put(mb, 0, 0, 0, 0, 0, 13):
        dt_turn(mb, 0, [(.014, 0), (.028, .008), (.028, .05), (.022, .06), (.025, .19), (.02, .2)], DT_WOOD, 10, True)
        dt_wrap(mb, (0, 0, .205), (0, 0, .34), .019, 11, .0065, DT_TEAL_D)
        dt_turn(mb, 0, [(.022, .345), (.024, .35), (.024, .44), (.021, .445)], 'brass', 10)
        dt_turn(mb, 0, [(.019, .445), (.019, .6)], DT_WOOD_D, 8, True)
        dt_wrap(mb, (0, 0, .6), (0, 0, .66), .019, 5, .006)
        zs = [.66, .9, 1.15, 1.38, 1.6, 1.8, 1.98, 2.12]
        for i, (a, b) in enumerate(zip(zs, zs[1:])):
            r0, r1 = .0175-.0017*i, .0175-.0017*(i+1)
            dt_tube(mb, [(0, 0, a), (0, 0, b-.012), (0, 0, b)], [r0, r1, r1*1.22], '#C8862E', 7)
        guides = []
        for i, z in enumerate((.76, 1.04, 1.34, 1.62, 1.88, 2.11)):
            r = .0165-.0017*i*1.05; g = .030-.0025*i
            dt_turn(mb, 0, [(r, z-.022), (r+.007, z-.016), (r+.004, z), (r+.007, z+.016), (r, z+.022)], DT_TEAL, 8)
            dt_ring(mb, (g, -.001, z), .017-.0012*i, .0035, 'brass', (0, 0, 1), 10, 4)
            dt_tube(mb, [(r, 0, z-.02), (g-.014, 0, z)], .003, 'brass', 4)
            guides.append(Vector((g, -.001, z)))
        # mulinello sotto il manico
        dt_tube(mb, [(.02, 0, .4), (.075, -.005, .39)], .008, 'brass', 6)
        for yy, rr in ((-.045, .045), (.035, .045)): dt_tube(mb, [(.085, yy, .385), (.085, yy+.012, .385)], rr, 'brass', 14)
        dt_tube(mb, [(.085, -.033, .385), (.085, .035, .385)], .03, DT_CREAM, 12)
        dt_tube(mb, [(.085, -.052, .385), (.085, -.043, .385)], .018, DT_BRASS_D, 10)
        dt_ring(mb, (.085, -.047, .385), .033, .004, DT_BRASS_D, (0, 1, 0), 12, 4)
        dt_tube(mb, [(.085, -.055, .385), (.115, -.065, .34), (.12, -.065, .3)], .006, 'brass', 5)
        dt_turn(mb, .265, [(.008, 0), (.015, .01), (.015, .04), (.008, .048)], DT_WOOD, 8, True, .12, -.065)
        dt_tube(mb, [Vector((.085, -.01, .415))]+guides, .0042, DT_CREAM, 3)
        M0 = mb.M.copy(); tip = M0 @ guides[-1]
    I = mb.M.inverted(); t = I @ tip
    low = Vector((t.x+.14, t.y-.02, t.z-.95))
    dt_tube(mb, dt_spline([t, t+Vector((.1, 0, -.1)), low+Vector((0, 0, .4)), low], 4), .0042, DT_CREAM, 3)
    dt_ball(mb, low+Vector((0, 0, -.035)), .022, DT_IRON, 8, 1.8); dt_ring(mb, low, .009, .003, 'iron')
    fe = low+Vector((-.012, 0, .2))
    for k, c in enumerate(('#B03A26', '#D9A23A', '#E4D3AC', '#8A4A2C')):
        with put(mb, fe.x, fe.y, fe.z, 0, 0, -30+k*20): dt_plate(mb, [(-.004, 0), (-.02, -.05), (0, -.115+.01*k), (.016, -.05), (.004, 0)], .004, c)
    dt_ball(mb, fe, .015, 'brass', 8)
    return mb, [dt_rackbox(.7, 1.0, .25), ((-.4, -.35, 0), (-.18, .18, 1.0))]

def dt_mesh_bag(mb, f, ns, nv, r, colf, twist=.5):
    """Rete a rombi: fili a spirale nei due versi sulla superficie f(u, v)."""
    ns, nv = L3(ns, ns*2//3, ns//3), L3(nv, nv*2//3, max(3, nv//3))
    for sg in (-1, 1):
        for i in range(ns):
            pts = [f(i/ns+sg*twist*j/nv, j/nv) for j in range(nv+1)]
            dt_tube(mb, pts, r*L3(1, 1.4, 2.2), [colf(j/nv) for j in range(nv+1)], 3, caps=False)

def dt_net(R):
    """Guadino: manico legato, cerchio di legno curvato, sacco di rete sfumato dal canapa al verde acqua e i sugheri."""
    mb = MB(); dt_rack(mb, R, .75, .92, .26)
    with put(mb, **dt_lean(-.14, .26, .92, .5)), put(mb, 0, 0, 0, 0, 0, 5):
        dt_turn(mb, 0, [(.02, 0), (.034, .008), (.036, .07), (.026, .085), (.024, .6), (.028, .9), (.026, 1.02)], DT_WOOD, 10, True)
        dt_wrap(mb, (0, 0, .78), (0, 0, .93), .033, 11, .008)
        dt_wrap(mb, (0, 0, .96), (0, 0, 1.03), .033, 5, .008)
        for sg in (-1, 1): dt_tube(mb, [(sg*.01, 0, .98), (sg*.05, 0, 1.05), (sg*.11, 0, 1.075)], [.022, .02, .014], DT_WOOD_D, 8, True)
        M = mb.M.copy()
    c = M @ Vector((0, 0, 1.34)); I = mb.M.inverted(); c = I @ c
    Rr = .27; tilt = math.radians(32)
    rim = lambda a: c+Vector((math.cos(a)*Rr*1.04, math.sin(a)*Rr*math.cos(tilt), math.sin(a)*Rr*math.sin(tilt)))
    m = L3(24, 18, 12)
    dt_tube(mb, [rim(2*math.pi*i/m) for i in range(m+1)], .021, DT_WOOD_D, 8, True, caps=False)
    for a in range(8):
        t = 2*math.pi*(a+.3)/8
        dt_tube(mb, [rim(t-.07), rim(t-.035), rim(t+.035), rim(t+.07)], [.022, .03, .03, .022], DT_ROPE, 8, shade=lambda i, k: (1.1, .8)[i % 2])
    def bag(u, v):
        a = 2*math.pi*u; p = rim(a); k = 1-.78*v**1.7
        q = c.lerp(p, k); q.z = p.z*(1-v)+(c.z-.62)*v - .02*math.sin(math.pi*v)*math.sin(a*3)
        q.y = c.y+(q.y-c.y)*(1 if v < .2 else 1-.15*v)-.08*v
        return q
    cf = lambda v: DT_CREAM if v < .12 else DT_ROPE if v < .34 else '#7FA896' if v < .45 else DT_TEAL
    dt_mesh_bag(mb, bag, 13, 7, .0055, cf, .28)
    end = [bag(i/12, 1) for i in range(13)]; dt_tube(mb, end, .008, DT_TEAL, 5, caps=False)
    dt_ball(mb, sum(end[:-1], Vector())/12, .03, DT_TEAL_D, 8)
    for a in (.02, .2, .43, .58, .8):
        p = rim(2*math.pi*a); dt_tube(mb, [p, p+Vector((0, -.015, -.06))], .006, DT_ROPE_D, 4)
        dt_turn(mb, p.z-.135, [(.012, 0), (.033, .02), (.033, .055), (.012, .078)], DT_WOOD_L, 7, True, p.x, p.y-.018)
    return mb, [dt_rackbox(.75, .92, .26), ((-.45, -.3, 0), (.15, .19, 1.0))]

def dt_beam(mb, a, b, t, col=DT_WOOD):
    dt_tube(mb, [a, b], t*.72, col, 4, True, side=(Vector(b)-Vector(a)).orthogonal(), smooth=False, shade=lambda i, k: (1.08, .94, .8, .94)[k % 4])

def dt_slat(mb, R, c, size, col, rz=0):
    with tint(mb, col): plank(mb, R, c, size, long=max(range(3), key=lambda i: size[i]), bev=.008)

def dt_trap(R):
    """Nassa a cassa: telaio di legno legato agli angoli, stecche, rete sui fianchi, imbuto in cima e la cima di recupero."""
    mb = MB(); X, Y, H = .34, .25, .46
    with put(mb, 0, 0, 0, 12):
        for sx in (-1, 1):
            for sy in (-1, 1):
                dt_slat(mb, R, (sx*X, sy*Y, H/2+.02), (.055, .055, H+.04), DT_WOOD_D)
                for z in (.045, H-.035): dt_wrap(mb, (sx*X, sy*Y, z-.022), (sx*X, sy*Y, z+.022), .043, 2, .011)
        for z in (.04, H-.035):
            for sy in (-1, 1): dt_slat(mb, R, (0, sy*Y, z), (2*X+.08, .045, .05), DT_WOOD)
            for sx in (-1, 1): dt_slat(mb, R, (sx*X, 0, z), (.045, 2*Y+.06, .05), DT_WOOD)
        for i in range(5): dt_slat(mb, R, (0, lerp(-Y+.05, Y-.05, i/4), H+.0), (2*X+.05, .058, .024), DT_WOOD_L if i % 2 else DT_WOOD)
        for i in range(6): dt_slat(mb, R, (lerp(-X+.07, X-.07, i/5), 0, .03), (.07, 2*Y, .022), DT_WOOD_D)
        for x in (.09, .18): dt_slat(mb, R, (x, -Y-.008, H/2), (.042, .024, H-.06), DT_WOOD)
        for sx in (-1, 1):
            for y in (-.08, .08): dt_slat(mb, R, (sx*(X+.004), y, H/2), (.022, .038, H-.07), DT_WOOD)
        def pane(a, b, z0, z1, nx, nz):
            a, b = Vector((*a, 0)), Vector((*b, 0))
            w = L3(1, .65, .4); nx, nz = max(2, int(nx*w)), max(2, int(nz*w))
            for sg in (-1, 1):
                for i in range(-nz, nx):
                    s0, s1 = i/nx, (i+nz)/nx
                    t0, t1 = max(0, -s0/(s1-s0)), min(1, (1-s0)/(s1-s0))
                    if t1-t0 < .05: continue
                    p = [a.lerp(b, (lambda u: u if sg > 0 else 1-u)(lerp(s0, s1, t)))+Vector((0, 0, lerp(z0, z1, t))) for t in (t0, t1)]
                    dt_tube(mb, p, .0045, DT_ROPE if (i % 3) else '#9A8A5A', 3, caps=False)
        for sy in (-1, 1): pane((-X, sy*(Y-.012)), (X, sy*(Y-.012)), .06, H-.05, 8, 4)
        for sx in (-1, 1): pane((sx*(X-.012), -Y), (sx*(X-.012), Y), .06, H-.05, 6, 4)
        dt_ball(mb, (-.1, .02, .14), .09, DT_RUST, 10, .7)
        for i in range(3): dt_ball(mb, (-.02+i*.07, -.04+.03*i, .1), .045, '#2F6C74', 8, .8)
        dt_turn(mb, H+.0, [(.05, 0, DT_WOOD_D), (.058, .02, DT_WOOD_D), (.085, .09), (.12, .15), (.128, .165, DT_WOOD_L), (.108, .168, DT_WOOD_D), (.07, .11, '#2A1C12'), (.035, .05, '#1C130C')], DT_WOOD, 12, True, -.02, 0)
        dt_wrap(mb, (-.02, 0, H+.02), (-.02, 0, H+.055), .064, 3, .009)
        dt_ring(mb, (-X+.04, -Y, H+.07), .04, .011, 'brass', (0, 1, 0), 14, 6)
        dt_tube(mb, [(-X+.04, -Y, H), (-X+.04, -Y, H+.035)], .01, 'iron', 6)
        dt_rope(mb, [(X, -Y, .13), (X+.08, -Y-.07, .03), (X+.04, -Y-.19, .022), (X+.19, -Y-.2, .022), (X+.24, -Y-.05, .022), (X+.14, .02-Y, .03), (X+.02, -Y, .1)], .019)
    return mb, [((-.42, -.34, 0), (.42, .34, .5))]

def dt_harpoon(R):
    """Arpione: asta di legno, punta di ferro a doppia aletta, legature, la perla verde acqua e un ferro di ricambio a terra."""
    mb = MB(); dt_rack(mb, R, .8, 1.0, .22)
    with put(mb, **dt_lean(.1, .22, 1.0, .52, .045)), put(mb, 0, 0, 0, 0, 0, -9):
        dt_turn(mb, 0, [(.018, -.03), (.033, -.015), (.034, .05), (.027, .06)], DT_WOOD_D, 8, True)
        dt_wrap(mb, (0, 0, .065), (0, 0, .15), .03, 6, .0085)
        dt_turn(mb, 0, [(.025, .05), (.024, .7), (.027, 1.3), (.025, 1.42)], DT_WOOD, 10, True)
        dt_wrap(mb, (0, 0, 1.25), (0, 0, 1.4), .031, 10, .009)
        dt_turn(mb, 0, [(.032, 1.405), (.034, 1.42), (.033, 1.455), (.028, 1.46)], DT_TEAL, 10)
        dt_ball(mb, (0, -.04, 1.43), .022, '#3FB0A2', 10)
        dt_wrap(mb, (0, 0, 1.46), (0, 0, 1.52), .03, 4, .009)
        dt_turn(mb, 0, [(.031, 1.52), (.028, 1.58), (.016, 1.66)], 'iron', 8)
        head = [(0, 1.9), (.045, 1.77), (.13, 1.62), (.052, 1.68), (.024, 1.63), (-.024, 1.63), (-.052, 1.68), (-.13, 1.62), (-.045, 1.77)]
        dt_plate(mb, head, .022, 'iron')
        dt_tube(mb, [(0, -.012, 1.62), (0, -.014, 1.76), (0, -.01, 1.87)], [.014, .009, .002], 'iron', 4)
        dt_ring(mb, (.04, 0, 1.3), .016, .005, 'brass')
    dt_rope(mb, [(-.02, -.02, .9), (.05, -.2, .45), (.2, -.33, .03), (.32, -.26, .02), (.26, -.14, .02), (.14, -.2, .02)], .013)
    with put(mb, -.12, -.34, .014, -20, -90, 0, 1.25):
        dt_plate(mb, [(-.17, .0), (-.04, .035), (.08, .03), (.17, -.04), (.075, -.005), (.055, -.055), (.025, -.0), (-.06, .006)], .022, 'iron')
    return mb, [dt_rackbox(.8, 1.0, .22), ((-.05, -.32, 0), (.2, .15, 1.0))]

def dt_anchor(R):
    """Ancora di ferro arrugginito con marre a freccia, ceppo di legno legato, anello e catena."""
    mb = MB()
    with put(mb, 0, .02, .03, 0, -12):
        dt_tube(mb, [(0, 0, .02), (0, 0, .2), (0, 0, .7), (0, 0, .98)], [.06, .05, .038, .036], 'iron', 6, sq=.75)
        dt_turn(mb, -.02, [(.02, 0), (.07, .04), (.065, .11), (.04, .15)], 'iron', 6)
        for sg in (-1, 1):
            arm = dt_spline([(0, 0, .09), (sg*.17, 0, .09), (sg*.31, 0, .18), (sg*.38, 0, .34)], 5)
            dt_tube(mb, arm, [lerp(.052, .032, i/(len(arm)-1)) for i in range(len(arm))], 'iron', 6, sq=.75)
            dt_plate(mb, [(sg*x, z) for x, z in ((.405, .55), (.475, .33), (.40, .365), (.37, .29), (.345, .37), (.29, .36))], .04, 'iron')
            dt_tube(mb, [(sg*.385, -.022, .34), (sg*.398, -.024, .45), (sg*.404, -.02, .53)], [.012, .007, .002], 'iron', 4)
        with tint(mb, DT_WOOD_D): log(mb, R, (-.31, 0, .84), (.31, 0, .84), .042, .042, wob=.05, seg=3)
        for sg in (-1, 1):
            dt_turn(mb, .84-.05, [(.046, 0), (.052, .02), (.052, .08), (.046, .1)], DT_WOOD, 8, True, sg*.29)
            dt_ring(mb, (sg*.21, 0, .84), .045, .01, 'iron', (1, 0, 0), 10, 5)
        dt_wrap(mb, (0, 0, .73), (0, 0, .81), .045, 5, .012)
        for sg in (-1, 1): dt_tube(mb, [(-.07*sg, -.055, .79), (0, -.065, .84), (.07*sg, -.055, .89)], .013, DT_ROPE, 5)
        dt_wrap(mb, (0, 0, .875), (0, 0, .93), .043, 4, .012)
        dt_ring(mb, (0, 0, 1.05), .075, .022, 'iron', (0, 1, 0), 18, 7)
        dt_links(mb, [(.06, -.02, 1.02), (.14, -.07, .92), (.16, -.09, .65), (.17, -.1, .35)], .036, .0095)
    dt_links(mb, [(.17, -.12, .37), (.24, -.2, .05), (.42, -.24, .02), (.55, -.1, .02)], .036, .0095)
    with tint(mb, '#5E7486'): boulder(mb, R, (-.08, .3, 0), (.38, .28, .28), .24)
    dt_stone(mb, R, .25, .27, .2, '#76889A')
    return mb, [((-.5, -.12, 0), (.5, .45, 1.1))]

def dt_block(mb, R):
    """Bozzello doppio: due guance di legno bombate con i perni d'ottone e la puleggia in mezzo. Asse lungo Z, faccia verso -Y."""
    oval = lambda a, b: [(math.cos(t)*a, math.sin(t)*b) for t in (2*math.pi*i/L3(16, 12, 8) for i in range(L3(16, 12, 8)))]
    for y in (-.052, .052):
        dt_plate(mb, oval(.085, .13), .034, DT_WOOD_D, True, y)
        dt_plate(mb, oval(.068, .11), .016, DT_WOOD, True, y*1.42)
    for y in (-.082,):
        for x, z in ((0, .075), (-.04, -.01), (.04, -.01), (0, -.078)): dt_ball(mb, (x, y, z), .014, 'brass', 8)
    dt_tube(mb, [(0, -.035, .02), (0, -.012, .02), (0, 0, .02), (0, .012, .02), (0, .035, .02)], [.098, .1, .078, .1, .098], 'brass', 16)
    dt_tube(mb, [(0, -.1, .02), (0, -.08, .02)], .022, DT_BRASS_D, 8)
    dt_ring(mb, (0, 0, .148), .027, .011, 'iron', (0, 1, 0), 10, 5)
    for z in (.108, -.11): dt_tube(mb, [(0, -.055, z), (0, .055, z)], .012, 'iron', 6)

def dt_pulley(R):
    """Paranco: due bozzelli appesi al bigo di legno e posati a terra, la cima passata nelle pulegge e il gancio di ferro."""
    mb = MB()
    with put(mb, -.22, .02, .1, 14, -52): dt_block(mb, R)
    with put(mb, .26, .06, .1, -24, -46): dt_block(mb, R)
    dt_rope(mb, [(-.2, .12, .17), (-.08, .27, .1), (.12, .32, .03), (.4, .3, .025), (.5, .15, .03), (.42, .06, .12), (.29, .1, .17)], .021, k=6)
    dt_rope(mb, [(-.24, -.04, .12), (-.1, -.12, .025), (.08, -.1, .025), (.18, -.04, .05), (.24, .0, .12)], .021, k=6)
    dt_ring(mb, (-.29, -.11, .03), .04, .012, 'iron', (0, 0, 1), 12, 6)
    dt_wrap(mb, (-.245, -.06, .06), (-.27, -.09, .038), .022, 3, .008)
    hk = dt_spline([(-.315, -.135, .028), (-.39, -.2, .028), (-.45, -.27, .028), (-.44, -.355, .028), (-.36, -.37, .028), (-.30, -.31, .028)], 6)
    N = len(hk); dt_tube(mb, hk, [.027 if i < N-8 else max(.003, .027*(N-1-i)/8) for i in range(N)], 'iron', 8)
    return mb, [((-.45, -.38, 0), (.52, .33, .25))]

def dt_bench(mb, R, w, d, h):
    for sx in (-1, 1): dt_stump(mb, R, sx*(w/2-.11), 0, .085, h-.05)
    for i in range(3):
        with tint(mb, DT_DRIFT if i != 1 else '#98764F'): plank(mb, R, (R.uniform(-.015, .015), (i-1)*d/3, h-.025), (w, d/3-.008, .05), bev=.01)

def dt_mallet(R):
    """Panca da calafato: il mazzuolo, i due scalpelli (uno con il ferro piegato) e la cima raccolta."""
    mb = MB(); H = .46; dt_bench(mb, R, 1.0, .48, H)
    with put(mb, -.3, -.04, H+.066, -52):
        dt_tube(mb, [(-.105, 0, 0), (-.098, 0, 0), (-.08, 0, 0), (.08, 0, 0), (.098, 0, 0), (.105, 0, 0)], [.045, .064, .07, .07, .064, .045], ['#8A4E2C', '#8A4E2C', '#70432A', '#70432A', '#8A4E2C', '#8A4E2C'], 8, True, smooth=False)
        for x in (-.062, .062): dt_ring(mb, (x, 0, 0), .07, .006, 'iron', (1, 0, 0), 8, 4)
        dt_tube(mb, [(0, .05, 0), (0, .12, -.008), (0, .34, -.025), (0, .42, -.028), (0, .435, -.028)], [.023, .022, .027, .03, .018], DT_WOOD, 9, True)
    for k, (x, y, rz) in enumerate(((-.02, -.02, -42), (.17, -.02, -42))):
        with put(mb, x, y, H+.028, rz):
            dt_tube(mb, [(0, .02, 0), (0, .04, 0), (0, .19, 0), (0, .215, 0), (0, .225, 0)], [.022, .025, .027, .022, .012], DT_WOOD, 9, True)
            for yy in (.02, .19): dt_tube(mb, [(0, yy-.022, 0), (0, yy+.008, 0)], .0285, 'iron', 9)
            if k == 0:
                dt_tube(mb, [(0, -.01, 0), (0, -.11, -.008)], .012, 'iron', 6)
                dt_tube(mb, [(0, -.1, -.008), (0, -.17, -.014), (0, -.2, -.018)], [.012, .024, .028], 'iron', 4, sq=.28, side=(1, 0, 0))
            else:
                dt_tube(mb, [(0, -.01, 0), (0, -.1, -.006), (0, -.19, -.01)], .011, 'iron', 6)
                dt_tube(mb, [(0, .22, 0), (0, .275, .002), (-.012, .3, -.005), (-.05, .315, -.016)], [.011, .011, .009, .005], 'iron', 6)
                dt_tube(mb, [(0, -.18, -.01), (0, -.225, -.016), (0, -.24, -.018)], [.011, .022, .02], 'iron', 4, sq=.3, side=(1, 0, 0))
    m = L3(14, 10, 7); cx, cy = .34, -.04
    for k in range(3):
        r = .095-.012*k
        cord(mb, [Vector((cx+math.cos(a)*(r+.006*math.sin(a*3+k)), cy+math.sin(a)*r*.9, H+.018+.026*k)) for a in (2*math.pi*i/m for i in range(m+1))], .018, DT_ROPE)
    dt_rope(mb, [(cx-.07, cy-.06, H+.05), (cx-.12, cy-.12, H+.018), (cx-.19, cy-.13, H+.018)], .017)
    for x in (.31, .37): dt_ball(mb, (x-.1, cy-.075, H+.04), .02, DT_ROPE, 6)
    return mb, [((-.52, -.26, 0), (.52, .26, H+.1))]

def dt_tarpot(R):
    """Paiolo della pece con il manico a mezzaluna fasciato, la mestola dentro e il pennello di setole appoggiato al fianco."""
    mb = MB(); I = 'iron'; blk = '#35302F'
    with put(mb, -.1, .02, 0):
        dt_turn(mb, 0, [(.05, .055, blk), (.14, .065, blk), (.2, .11, I), (.23, .19, blk), (.225, .26, blk), (.195, .32, blk), (.185, .345, I), (.215, .36, I), (.215, .378, blk), (.188, .38, blk), (.175, .35, '#141012'), (.17, .325, '#141012')], blk, 24)
        dt_turn(mb, .008, [(.178, .338, '#08070A'), (.13, .345, '#4A4E60'), (.09, .338, '#0C0A10'), (.05, .346, '#6A7086'), (.001, .345, '#100E16')], '#121016', 22)
        dt_ring(mb, (0, 0, .24), .229, .007, I, (0, 0, 1), 24, 4); dt_ring(mb, (0, 0, .378), .202, .012, '#6A605C', (0, 0, 1), 24, 5)
        for a in (-1.57, .5, 2.6):
            c, s = math.cos(a), math.sin(a); dt_tube(mb, [(c*.14, s*.14, .1), (c*.17, s*.17, .05), (c*.185, s*.185, 0)], [.03, .022, .028], I, 6)
        for sg in (-1, 1): dt_ring(mb, (sg*.225, 0, .33), .03, .011, I, (0, 1, 0), 10, 5)
        arc = [Vector((math.cos(a)*.235, -.01, .34+math.sin(a)*.26)) for a in (math.pi*i/L3(20, 12, 8) for i in range(L3(20, 12, 8)+1))]
        dt_tube(mb, arc, .011, I, 6)
        dt_wrap(mb, (-.075, -.01, .599), (.075, -.01, .599), .016, 9, .0085)
        dt_tube(mb, [(.03, .02, .3), (.14, -.02, .48), (.2, -.045, .57), (.21, -.05, .59)], [.017, .018, .021, .014], DT_WOOD, 8, True)
    with put(mb, .235, -.13, 0, 24):
        with put(mb, .03, 0, .105, 0, 0, -14):
            dt_tube(mb, [(-.095, 0, 0), (-.088, 0, 0), (.088, 0, 0), (.095, 0, 0)], [.022, .036, .036, .022], DT_WOOD_L, 8, True, sq=.8, side=(0, 0, 1))
            for i in range(L3(13, 8, 5)):
                for j in range(L3(4, 3, 2)):
                    x = lerp(-.082, .082, i/(L3(13, 8, 5)-1))+R.uniform(-.005, .005); y = lerp(-.026, .026, j/(L3(4, 3, 2)-1))
                    dt_tube(mb, [(x, y, -.022), (x+x*.35+R.uniform(-.008, .008), y*1.5, -.092+R.uniform(-.006, .006))], [.007*L3(1, 1.4, 2.2), .0035], [DT_ROPE_D, '#B8A68A'], 3)
            dt_tube(mb, [(0, 0, .02), (-.02, 0, .09), (-.065, 0, .19), (-.09, 0, .27), (-.098, 0, .29)], [.028, .017, .02, .028, .016], DT_WOOD, 9, True, sq=.7)
            dt_ring(mb, (-.086, -.017, .252), .009, .003, '#2A1C12')
    for _ in range(L3(4, 2, 0)): dt_stone(mb, R, R.uniform(-.25, .12), R.uniform(-.28, -.19), R.uniform(.02, .032), '#1A1618')
    return mb, [((-.35, -.22, 0), (.34, .26, .6))]

def dt_fid(R):
    """Caviglia da impiombare: punta di ferro, ghiera d'ottone, fasciatura scura, manico e la sagola che pende dal ceppo."""
    mb = MB(); H = .5; dt_stump(mb, R, -.02, .02, .2, H)
    with put(mb, 0, -.015, H+.055, 26):
        dt_tube(mb, [(-.36, 0, -.043), (-.25, 0, -.028), (-.09, 0, -.006), (-.04, 0, 0)], [.002, .013, .032, .034], ['iron', 'iron', 'iron', 'iron'], 8)
        dt_tube(mb, [(-.085, 0, -.005), (-.07, 0, -.002)], .037, 'iron', 10)
        dt_tube(mb, [(-.045, 0, 0), (-.035, 0, 0), (.012, 0, 0), (.022, 0, 0)], [.037, .044, .044, .037], 'brass', 12)
        dt_tube(mb, [(.02, 0, 0), (.2, 0, 0), (.235, 0, 0), (.265, 0, 0)], [.036, .035, .04, .04], DT_WOOD, 10, True)
        dt_wrap(mb, (.035, 0, 0), (.13, 0, 0), .041, 8, .009, DT_ROPE_D)
        dt_tube(mb, [(.26, 0, 0), (.268, 0, 0), (.3, 0, 0), (.31, 0, 0)], [.038, .045, .045, .03], 'brass', 12)
        dt_ring(mb, (.335, 0, 0), .027, .008, 'iron', (0, 1, 0), 12, 5)
        M = mb.M.copy()
    a = M @ Vector((.335, 0, -.025)); a = mb.M.inverted() @ a
    dt_rope(mb, [a, a+Vector((.035, -.06, -.07)), a+Vector((0, -.12, -.2)), a+Vector((-.08, -.16, -.3)), a+Vector((-.03, -.2, -.38)), a+Vector((.07, -.17, -.36))], .015, k=6)
    dt_wrap(mb, a+Vector((0, 0, .012)), a+Vector((.012, -.02, -.03)), .013, 3, .006)
    return mb, [((-.28, -.22, 0), (.34, .26, H+.1))]

def dt_weave(mb, f, nu, nv):
    """Parete intrecciata: stecche alternate che sporgono e rientrano su f(u, v, sporgenza)."""
    nu, nv = L3(nu, nu*2//3, nu//3), L3(nv, nv-2, 2)
    for j in range(nv):
        for i in range(nu):
            o = .5*(j % 2); u0, u1 = (i+o-.06)/nu, (i+o+1.06)/nu; v0, v1 = j/nv, (j+1)/nv; vm = (v0+v1)/2; um = (u0+u1)/2
            vs = [f(u0, v0+.008, -.004), f(um, v0, .008), f(u1, v0+.008, -.004), f(u0, vm, .004), f(um, vm, .022), f(u1, vm, .004), f(u0, v1-.008, -.004), f(um, v1, .008), f(u1, v1-.008, -.004)]
            F = [(a, a+1, a+4, a+3) for a in (0, 1, 3, 4)]
            k = (1.08, .86, .98)[(i+j) % 3]
            cs = [dt_col('#B0813C', p, k*(.55 if q in (0, 2, 6, 8) else .72 if q in (3, 5) else .9 if q in (1, 7) else 1.12)) for q, p in enumerate(vs)]
            dt_add(mb, vs, F, [uv(W_PAINT[1], .1+.5*(q % 3)/2+.01*i, .2+.5*(q//3)/2) for q in range(9)], cs)

def dt_fishbasket(R):
    """Cesto ovale intrecciato con il manico ad arco, la paglia, due sgombri e lo straccio azzurro."""
    mb = MB(); A, B, H = .36, .24, .24
    rr = lambda v: .8+.2*math.sin(math.pi*min(1, v*.75))/math.sin(math.pi*.75) if v < 1 else 1.0
    def wall(u, v, out=0.):
        a = 2*math.pi*u; k = lerp(.8, 1.0, math.sin(v*math.pi/2))
        return Vector((math.cos(a)*(A*k+out), math.sin(a)*(B*k+out), .012+v*H))
    with put(mb, 0, 0, 0, -10):
        dt_weave(mb, wall, 24, 6)
        m = L3(22, 18, 12)
        dt_tube(mb, [wall(i/m, .02, -.012) for i in range(m+1)], .019, '#8A6230', 6, caps=False)
        inner = lambda u, v: wall(u, v, -.022)
        with tint(mb, '#4E361C'): sheet(mb, inner, L3(24, 16, 10), 2, PLASTER, lambda u, v: .6+.4*v, flip=True)
        rim = [wall(i/m, 1, .006) for i in range(m+1)]
        dt_tube(mb, rim, .02, '#A87830', 6, caps=False)
        if C.lod < 2:
            k = L3(72, 48, 0); tw = []
            for i in range(k+1):
                u = i/k; a = 2*math.pi*u; p = wall(u, 1, .006); o = Vector((math.cos(a)*B, math.sin(a)*A, 0)).normalized(); ph = 2*math.pi*u*L3(16, 10, 0)
                tw.append(p+o*math.cos(ph)*.022+DT_Z*math.sin(ph)*.022)
            dt_tube(mb, tw, .0085, '#C4953F', 4, caps=False)
        dt_add(mb, [wall(i/20, .72, -.03) for i in range(20)], [tuple(range(20))], [uv(PLASTER, .3+.1*math.cos(i), .3+.1*math.sin(i)) for i in range(20)], [dt_col('#7A5A26', (i, 0, 0)) for i in range(20)], False)
        for i in range(L3(75, 45, 20)):
            a = R.uniform(0, 6.28); d = R.random()**.5; p = Vector((math.cos(a)*A*.88*d, math.sin(a)*B*.86*d, H*.74+R.uniform(0, .03)))
            t = R.uniform(0, 6.28); q = p+Vector((math.cos(t)*.09, math.sin(t)*.07, R.uniform(-.01, .045))); s = Vector((-math.sin(t), math.cos(t), 0))*.007
            dt_add(mb, [p-s, p+s, q], [(0, 1, 2), (2, 1, 0)], [uv(PLASTER, .4, .4)]*3, [dt_col(R.choice(('#D2A948', '#B78C32', '#E2C470')), p)]*3, False)
        for x, y, z, rz in ((-.01, -.085, H+.03, 14), (.02, .045, H+.045, 24)):
            with put(mb, x, y, z, rz), put(mb, -.23, 0, 0, 0, 0, -90), put(mb, 0, 0, 0, 90):
                with put(mb, 0, 0, 0, -90, 0, 0, 1.0): fish(mb, R, .42, '#7FA2BC')
        arc = [Vector((-.02+.03*math.sin(a), math.cos(a)*(B+.02), H+.01+math.sin(a)*.2)) for a in (math.pi*i/L3(18, 12, 8) for i in range(L3(18, 12, 8)+1))]
        dt_tube(mb, arc, .019, DT_WOOD, 8, True, sq=1.)
        for i in (0, -1):
            p = arc[i]; dt_wrap(mb, p+Vector((0, 0, -.02)), p+Vector((0, 0, .035)), .023, 2.5, .008)
        dt_wrap(mb, arc[len(arc)//2]+Vector((0, -.03, 0)), arc[len(arc)//2]+Vector((0, .03, 0)), .022, 3, .007)
        def rag(u, v):
            a = -1.0+.5*u; k = wall(a/(2*math.pi), 1, 0); o = Vector((math.cos(a)*B, math.sin(a)*A, 0)).normalized()
            if v < .35: return k-o*.07*(1-v/.35)+DT_Z*(.03-.004*v)
            q = (v-.35)/.65; return k+o*(.045+.012*math.sin(u*13))+DT_Z*(.02-q*(.13+.04*math.sin(u*9)))
        for fl in (False, True):
            with tint(mb, '#4E8EA6' if not fl else '#38687C'): sheet(mb, lambda u, v: rag(u, v)+Vector((0, 0, -.004 if fl else 0)), L3(8, 5, 3), L3(8, 5, 3), PLASTER, lambda u, v: .9+.14*math.sin(u*14), flip=fl)
    return mb, [((-.4, -.3, 0), (.4, .3, .45))]

def dt_salt(mb, R, p, s, col='#F4F1EA'):
    p = Vector(p)
    vs = [p+Vector(q)*s*R.uniform(.7, 1.25) for q in ((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, .9), (0, 0, -.7))]
    F = [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)]
    dt_add(mb, vs, F, [uv(PLASTER, .5, .5)]*6, [dt_col(col, p, k) for k in (1.15, 1.0, .9, 1.05, 1.25, .75)], False)

def dt_saltrake(R):
    """Rastrello del sale: traversa dentata incrostata, manico lungo legato e il mucchietto di sale raccolto."""
    mb = MB(); dt_rack(mb, R, .7, .98, .34)
    y0 = -.34
    with put(mb, 0, y0, 0, -8):
        with tint(mb, DT_WOOD): plank(mb, R, (0, 0, .15), (.62, .095, .085), bev=.016)
        for i in range(9):
            x = lerp(-.275, .275, i/8)
            dt_tube(mb, [(x, 0, .12), (x, -.004, .05), (x, -.008, .0)], [.022, .019, .012], DT_WOOD_D, 4, True, side=(1, 1, 0), smooth=False)
            dt_ball(mb, (x, -.05, .15), .008, DT_WOOD_D, 6)
        for _ in range(L3(38, 24, 10)):
            x = R.uniform(-.3, .3); dt_salt(mb, R, (x, R.uniform(-.05, .035), .192+R.uniform(0, .008)+.006*math.sin(x*30)), R.uniform(.012, .022))
    a = Vector((0, y0, .15)); b = Vector((.1, .34-.075, .98)); d = (b-a).normalized(); e = a+d*1.55
    dt_tube(mb, [a, a+d*.3, a+d*1.45, a+d*1.52, e], [.028, .025, .029, .033, .02], DT_WOOD, 10, True)
    dt_wrap(mb, a+d*.07, a+d*.21, .033, 9, .009)
    dt_tube(mb, [a+d*.02+Vector((-.09, .02, -.02)), a+d*.17], .011, DT_WOOD_D, 5, True)
    with put(mb, -.02, y0-.11, 0):
        dt_turn(mb, -.005, [(.2, 0), (.14, .03), (.07, .065), (.001, .08)], '#EEE9DE', L3(14, 10, 7), sq=.6)
        for _ in range(L3(52, 32, 12)):
            u, v = R.gauss(0, .14), R.gauss(0, .065); h = max(0, .08*(1-math.hypot(u/.2, v/.12)))
            dt_salt(mb, R, (u, v, h+.006), R.uniform(.012, .025))
    return mb, [dt_rackbox(.7, .98, .34), ((-.34, -.55, 0), (.34, -.28, .2))]

def dt_spyglass(R):
    """Cannocchiale d'ottone a tre tubi, fascia di cuoio verde acqua, lente blu e laccio ad anello, sui ceppi del capitano."""
    mb = MB(); H = .62; dt_stump(mb, R, 0, .02, .19, H)
    for x in (-.15, .13): dt_slat(mb, R, (x, 0, H+.02), (.05, .2, .045), DT_WOOD_D)
    Zc = H+.115
    with put(mb, 0, -.01, Zc, -26, 0, -3):
        prof = [(-.33, .032, 'brass'), (-.325, .048, 'brass'), (-.295, .05, DT_BRASS_D), (-.29, .042, 'brass'), (-.265, .042, 'brass'), (-.262, .05, 'brass'), (-.245, .05, DT_BRASS_D), (-.24, .045, DT_RUST), (-.215, .046, DT_TEAL_D), (-.1, .052, DT_TEAL), (-.06, .052, DT_RUST),
                (-.055, .058, 'brass'), (-.035, .058, DT_BRASS_D), (-.03, .054, 'brass'), (.08, .056, 'brass'), (.085, .064, 'brass'), (.1, .064, DT_BRASS_D), (.105, .059, 'brass'), (.22, .062, 'brass'), (.228, .072, DT_BRASS_D), (.24, .074, 'brass'), (.25, .068, DT_BRASS_D), (.262, .074, 'brass'), (.31, .074, 'brass'), (.33, .068, DT_BRASS_D), (.33, .058, '#14234A')]
        dt_tube(mb, [(q[0], 0, 0) for q in prof], [q[1] for q in prof], [q[2] for q in prof], 20)
        dt_tube(mb, [(.329, 0, 0), (.34, 0, 0), (.346, 0, 0)], [.056, .036, .002], ['#1C3570', '#24508E', '#6C9CD0'], 20)
        for x in (.115, .128, .141, .154): dt_ring(mb, (x, 0, 0), .06, .0045, DT_BRASS_D, (1, 0, 0), 16, 4)
        dt_tube(mb, [(-.36, 0, 0), (-.33, 0, 0)], [.02, .03], 'brass', 12)
        dt_tube(mb, [(-.362, 0, 0), (-.359, 0, 0)], .014, '#14100C', 8)
        dt_ring(mb, (-.34, -.052, -.01), .03, .007, 'brass', (0, 1, 0), 14, 5)
        for x in (-.2, -.07):
            for a in (-.9, 0, .9): dt_ball(mb, (x, -math.cos(a)*.052, math.sin(a)*.052), .007, 'brass', 6)
    return mb, [((-.32, -.2, 0), (.32, .22, H+.2))]

def dt_buoypole(R):
    """Palo da boa: fasce verde acqua e crema, ghiera di ferro con la boa di vetro, cappi di cima in testa e denti di cane al piede."""
    mb = MB(); dt_rack(mb, R, .75, 1.05, .22)
    with put(mb, **dt_lean(.02, .22, 1.05, .46, .01)), put(mb, 0, 0, 0, 0, 0, 8):
        dt_turn(mb, 0, [(.035, 0), (.047, .03), (.045, .38), (.043, .44)], DT_WOOD, 10, True)
        dt_turn(mb, 0, [(.05, .44), (.052, .455), (.052, .515), (.047, .525)], 'iron', 12)
        z = .525
        for i, (h, c) in enumerate(((.12, DT_CREAM), (.16, DT_TEAL), (.13, DT_CREAM), (.16, DT_TEAL), (.13, DT_CREAM), (.1, DT_TEAL_D))):
            dt_turn(mb, 0, [(.045-.001*i, z), (.044-.001*i, z+h/2), (.044-.001*i, z+h)], c, 12, True); z += h
        dt_turn(mb, 0, [(.038, z), (.036, z+.22), (.04, z+.32), (.04, z+.4), (.026, z+.415)], DT_WOOD, 10, True)
        dt_wrap(mb, (0, 0, z+.16), (0, 0, z+.27), .043, 7, .0095)
        zt = z+.215
        dt_rope(mb, [(.02, -.045, zt), (.11, -.05, zt+.12), (.2, -.04, zt+.08), (.17, -.04, zt-.05), (.04, -.05, zt)], .016)
        dt_rope(mb, [(-.02, -.045, zt), (-.11, -.05, zt-.05), (-.14, -.05, zt-.24), (-.06, -.05, zt-.3), (-.035, -.06, zt-.16), (-.02, -.05, zt-.02)], .016)
        for _ in range(L3(26, 12, 4)):
            a = R.uniform(0, 6.28); zz = R.uniform(.015, .2); s = R.uniform(.7, 1.3)
            d = Vector((math.cos(a), math.sin(a), 0))
            dt_tube(mb, [d*.04+DT_Z*zz, d*(.04+.022*s)+DT_Z*(zz+.008)], [.018*s, .006*s], [R.choice(('#D9CDAA', '#C4B48C')), '#6E6248'], 6)
        dt_ball(mb, (.055, -.02, .48), .016, 'iron', 8)
        M = mb.M.copy()
    p = mb.M.inverted() @ (M @ Vector((.075, -.03, .46)))
    dt_ring(mb, p+Vector((0, -.01, -.035)), .033, .008, 'brass', (0, 1, 0), 14, 6)
    b = p+Vector((.1, -.04, -.17))
    dt_rope(mb, [p+Vector((0, -.01, -.06)), p+Vector((.045, -.03, -.085)), b+Vector((0, 0, .075))], .011)
    dt_ball(mb, b, .075, DT_TEAL, 16)
    dt_turn(mb, b.z+.062, [(.028, 0), (.024, .022), (.008, .028)], DT_ROPE_D, 8, x=b.x, y=b.y)
    dt_ball(mb, b+Vector((-.028, -.063, .025)), .012, '#A8E0D4', 6)
    return mb, [dt_rackbox(.75, 1.05, .22), ((-.15, -.28, 0), (.25, .15, 1.05))]

def dt_lantern(R):
    """Lanterna da tempesta: base d'ottone, globo acceso con la fiamma, montanti di ferro, cappello sfiatato, manico e catenella."""
    mb = MB(); H = .46; dt_stump(mb, R, 0, 0, .2, H)
    with put(mb, 0, -.02, H, 0, 0, 0, 1.12):
        dt_turn(mb, 0, [(.105, 0, DT_BRASS_D), (.118, .008), (.118, .03, DT_BRASS_D), (.098, .04), (.092, .085), (.1, .09, DT_BRASS_D), (.1, .102), (.07, .115, DT_BRASS_D), (.052, .13), (.058, .145), (.04, .15)], 'brass', 20)
        for i in range(L3(10, 8, 0)):
            a = 6.283*i/10; dt_ball(mb, (math.cos(a)*.114, math.sin(a)*.114, .019), .0065, DT_BRASS_D, 6)
        dt_tube(mb, [(0, -.09, .062), (0, -.115, .062)], .022, 'brass', 10); dt_ball(mb, (0, -.118, .062), .011, DT_BRASS_D, 8)
        m = L3(18, 12, 8); prof = ((.042, .148), (.062, .165), (.079, .2), (.082, .235), (.072, .275), (.052, .31), (.042, .335))
        vs = [(math.cos(6.283*i/m)*r, math.sin(6.283*i/m)*r, z) for r, z in prof for i in range(m)]
        glow = lambda r, z, i: (1., lerp(.9, .5, min(1, abs(z-.225)/.11)), lerp(.55, .12, min(1, abs(z-.225)/.1)))
        dt_add(mb, vs, [(j*m+i, j*m+(i+1) % m, (j+1)*m+(i+1) % m, (j+1)*m+i) for j in range(len(prof)-1) for i in range(m)], [uv(FIRE, .25+.5*max(0, 1-abs(z-.23)/.1), .5) for r, z in prof for i in range(m)], [glow(r, z, i) for r, z in prof for i in range(m)])
        dt_tube(mb, [(0, -.078, .172), (0, -.084, .2), (0, -.083, .215)], [.013, .013, .012], DT_CREAM, 8)
        dt_add(mb, [(-.016, -.089, .232), (0, -.091, .216), (.016, -.089, .232), (.008, -.09, .258), (0, -.087, .288), (-.006, -.09, .258)], [(0, 1, 2, 3, 4, 5)], [uv(FIRE, .92, .5)]*6, [(1., .72, .2), (1., .5, .1), (1., .72, .2), (1., .9, .45), (1., .6, .15), (1., .9, .45)], False)
        for a in (-.62, .62, 3.14):
            c, s = math.sin(a), -math.cos(a)
            dt_tube(mb, dt_spline([(c*.045, s*.045, .148), (c*.088, s*.088, .19), (c*.092, s*.092, .25), (c*.05, s*.05, .338)], 4), .0038, DT_BRASS_D, 4)
        for sg in (-1, 1):
            dt_tube(mb, dt_spline([(sg*.095, 0, .09), (sg*.125, 0, .14), (sg*.125, 0, .31), (sg*.105, 0, .365), (sg*.055, 0, .375)], 5), .011, DT_IRON, 6)
            dt_ball(mb, (sg*.124, 0, .325), .016, 'brass', 8)
        dt_turn(mb, 0, [(.04, .325), (.078, .34), (.082, .358, DT_BRASS_D), (.058, .366), (.056, .41), (.075, .418, DT_BRASS_D), (.072, .428), (.052, .44), (.032, .46), (.018, .465), (.022, .48), (.001, .488)], 'iron', 18)
        for i in range(L3(9, 6, 0)):
            a = 6.283*i/9; dt_ball(mb, (math.cos(a)*.057, math.sin(a)*.057, .388), .0085, '#1C1612', 6)
        dt_ring(mb, (0, 0, .345), .082, .005, 'brass', (0, 0, 1), 18, 4)
        hd = dt_spline([(-.115, 0, .325), (-.13, -.01, .47), (-.08, -.01, .565), (0, -.01, .59), (.08, -.01, .565), (.13, -.01, .47), (.115, 0, .325)], 5)
        dt_tube(mb, hd, .0062, DT_IRON, 5)
        dt_links(mb, [(.085, -.055, .355), (.12, -.07, .24), (.11, -.09, .12), (.09, -.09, .09)], .013, .0035)
    return mb, [((-.22, -.22, 0), (.22, .22, H+.55))]

def dt_oar(mb, R, L=2.05):
    """Remo lungo +Z: pala in basso con la punta verde acqua scrostata, legature e pomo in alto."""
    half = [(.052, .004), (.092, .02), (.098, .15), (.09, .3), (.062, .47), (.03, .58), (.022, .66)]
    zs = [.0, .015, .08, .15, .215, .3, .47, .58, .66]; ws = [.05, .085, .095, .098, .096, .09, .062, .032, .022]
    n = len(zs); vs, cs, us = [], [], []
    for i, (z, w) in enumerate(zip(zs, ws)):
        for k, (x, y) in enumerate(((-w, 0), (-w*.5, -.012), (0, -.022 if i > 1 else -.012), (w*.5, -.012), (w, 0), (w*.5, .012), (0, .022 if i > 1 else .012), (-w*.5, .012))):
            vs.append((x, y, z)); us.append(uv(W_PAINT[2], tri_wave(z*.9), .2+.6*tri_wave(x*5+.5)))
            paint = z < .2 + .06*n3((x*9, y, 0), 2.5, 4)
            cs.append(dt_col(DT_TEAL if paint else DT_WOOD_L, (x*3, y, z*2), 1. if abs(x) < w*.9 else .82))
    F = [(i*8+k, i*8+(k+1) % 8, (i+1)*8+(k+1) % 8, (i+1)*8+k) for i in range(n-1) for k in range(8)]+[tuple(range(8))[::-1], tuple(range((n-1)*8, n*8))]
    dt_add(mb, vs, F, us, cs, False)
    dt_tube(mb, [(0, 0, .6), (0, 0, .75), (0, 0, 1.6), (0, 0, L-.09)], [.024, .028, .025, .023], DT_WOOD, 10, True)
    dt_wrap(mb, (0, 0, .62), (0, 0, .72), .03, 7, .0085, '#9A7238')
    dt_wrap(mb, (0, 0, L-.33), (0, 0, L-.24), .029, 6, .0085, '#9A7238')
    dt_turn(mb, L-.1, [(.022, 0), (.02, .03), (.038, .055), (.04, .09), (.025, .108), (.001, .11)], DT_WOOD, 10, True)

def dt_oars(R):
    """Due remi incrociati appoggiati alla rastrelliera."""
    mb = MB(); dt_rack(mb, R, 1.0, 1.15, .26)
    for sg, yo in ((1, 0.), (-1, -.055)):
        with put(mb, -sg*.56, .26-.4+yo, .03, 0, -math.degrees(math.atan2(.4-.075, 1.15)), sg*31): dt_oar(mb, R)
    dt_wrap(mb, (-.04, .13, 1.03), (.04, .13, 1.03), .05, 3, .009)
    return mb, [dt_rackbox(1.0, 1.15, .26), ((-.65, -.2, 0), (.65, .18, .6))]

DT_TOOLS = {"coast_tool_hook": dt_hook, "coast_tool_rod": dt_rod, "coast_tool_net": dt_net, "coast_tool_trap": dt_trap,
            "coast_tool_harpoon": dt_harpoon, "coast_tool_anchor": dt_anchor, "coast_tool_pulley": dt_pulley, "coast_tool_mallet": dt_mallet,
            "coast_tool_tarpot": dt_tarpot, "coast_tool_fid": dt_fid, "coast_tool_fishbasket": dt_fishbasket, "coast_tool_saltrake": dt_saltrake,
            "coast_tool_spyglass": dt_spyglass, "coast_tool_buoypole": dt_buoypole, "coast_tool_lantern": dt_lantern, "coast_tool_oars": dt_oars}
def dt_grassy(fn):
    """Due o tre ciuffi bassi ai lati, piu' radi di grassy(): l'attrezzo resta leggibile (il kit vuole la superficie dell'erba)."""
    def go(R):
        mb, boxes = fn(R)
        xs = [v for b in boxes for v in (b[0][0], b[1][0])]; y1 = max(b[1][1] for b in boxes)
        for x in (min(xs)-.04, max(xs)+.04):
            for _ in range(L3(8, 4, 2)): blade(mb, R, (x+R.gauss(0, .035), y1-.08+R.gauss(0, .035), 0), R.uniform(.07, .17), L3(.016, .026, .05), R.uniform(.15, .5), R.uniform(0, 6.28), 0, .7)
        return mb, boxes
    return go
BARE |= set(DT_TOOLS)                                                                       # niente erba alta di skirt()
SEED_AT.update({k: 2000+n_ for n_, k in enumerate(DT_TOOLS)})                                # semi fissi: altri file detail_* non cambiano questi pezzi
DETAIL.update({n_: dt_grassy(f_) for n_, f_ in DT_TOOLS.items()})
