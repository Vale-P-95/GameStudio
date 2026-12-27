"""Famiglia: casse, cassoni, sacchi e zaini."""
from mathutils.bvhtree import BVHTree

# parte pulita dell'intonaco dell'atlante, senza macchie ne' crepe: serve per tela, cuoio, frutta e farina
B_CLOTH = (PLASTER[0]+PLASTER[2]*.17, PLASTER[1]+PLASTER[3]*.32, PLASTER[2]*.29, PLASTER[3]*.46)
B_JUTE = ('#C2A26A', '#B08E5A', '#CDB27C', '#BB9C68')
B_THREAD, B_STRAW = '#7A5A34', '#D2AC58'


# ---------- attrezzi comuni
def b_board(mb, R, c, size, long=0, col=F_OAK, *a, **k):
    """f_board con la partenza della venatura scelta perche' le due facce larghe non cadano sul ribaltamento della striscia (li' si stirerebbe)."""
    global f_wood_uv
    o, (q, w) = f_wood_uv, sorted(size[i] for i in range(3) if i != long)
    per = 2*(q+w)/.26

    def pick(R, col=None):
        reg, u0, v0 = o(R, col)
        if col == IRONC:                                                                            # ferro battuto: superficie liscia, senza venature
            return B_CLOTH, R.uniform(0, .4), R.uniform(.02, .3)
        if per < .94:
            return reg, u0, R.uniform(.03, .97-per)
        faces = ((q/.26, (q+w)/.26), ((2*q+w)/.26, per))
        bad = lambda v: sum(abs(b-a-abs(abs((v+b) % 2-1)-abs((v+a) % 2-1))) for a, b in faces)
        return reg, u0, min((R.uniform(.03, 1.) for _ in range(24)), key=bad)
    f_wood_uv = pick
    try:
        f_board(mb, R, c, size, long, col, *a, **k)
    finally:
        f_wood_uv = o


def b_col(h, k=1.):
    """Colore di un vertice (tupla) da un esadecimale, da usare senza tint."""
    return tuple(min(1., q*k) for q in hx(h))


def b_mix(a, b, t):
    t = min(1, max(0, t))
    return tuple(lerp(p, q, t) for p, q in zip(a, b))


def b_skin(mb, P, K, col=None, reg=B_CLOTH, close=False, smooth=True, mid=None, hide=None, uvs=None):
    """Pelle da una griglia P[riga][colonna] con le normali verso fuori (lontano da mid); hide[riga][colonna] = vertice in appoggio:
    le facce con tutti i vertici in appoggio non si vedono mai e si tolgono."""
    m, n = len(P), len(P[0])
    P = [[Vector(p) for p in r] for r in P]
    mid = Vector(mid) if mid is not None else sum((p for r in P for p in r), Vector())/(m*n)
    fs = [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(m-1) for i in range(n if close else n-1)]
    vs = [p for r in P for p in r]
    s = sum((vs[f[1]]-vs[f[0]]).cross(vs[f[3]]-vs[f[0]]).dot(vs[f[0]]-mid)+(vs[f[2]]-vs[f[1]]).cross(vs[f[3]]-vs[f[2]]).dot(vs[f[2]]-mid) for f in fs)
    if hide:
        hd = [h for r in hide for h in r]
        fs = [f for f in fs if not all(hd[q] for q in f)]
    uu = [uv(reg, *(uvs(i, j) if uvs else (.04+.92*(abs(2*i/n-1) if close else i/(n-1)), .04+.92*j/(m-1)))) for j in range(m) for i in range(n)]
    with f_tint(mb, col):
        mb.add(vs, fs if s > 0 else [f[::-1] for f in fs], uu, [k for r in K for k in r], smooth=smooth)


def b_tree(mb):
    """Albero delle facce gia' posate: dice a che quota si appoggia chi arriva dopo."""
    return BVHTree.FromPolygons([tuple(v) for v in mb.v], mb.f) if mb.f else None


def b_rest(P, tree, lift=.002, floor=0.):
    """Appoggia i punti (coordinate del pezzo intero) su cio' che sta sotto; torna i punti, chi tocca e quanto e' vicino l'appoggio."""
    out, hit, near = [], [], []
    for r in P:
        a, b, c = [], [], []
        for p in r:
            g = floor
            if tree:
                q = tree.ray_cast(Vector((p.x, p.y, 5)), Vector((0, 0, -1)))[0]
                g = max(g, q.z+lift) if q else g
            a.append(Vector((p.x, p.y, max(p.z, g))))
            b.append(p.z <= g+1e-5)
            c.append(min(1, max(0, p.z-g)/.07))
        out.append(a)
        hit.append(b)
        near.append(c)
    return out, hit, near


@contextmanager
def b_world(mb):
    """Punti gia' nelle coordinate del pezzo: sospende la matrice corrente."""
    o = mb.M
    mb.M = Matrix()
    try:
        yield o
    finally:
        mb.M = o


def b_stitch(mb, a, b, col=B_THREAD, r=.003):
    """Un punto di spago fra due punti."""
    f_tube(mb, [a, b], r, col=col, n=3, k=1, reg=B_CLOTH, caps=False)


def b_ribbon(mb, pts, side, w=.03, t=.005, col='#4E3426', taper=0.):
    """Cinghia di cuoio piatta lungo dei punti; side = direzione della larghezza. La faccia buona e' quella di T x side."""
    pts = [Vector(p) for p in pts]
    S = Vector(side).normalized()
    m = len(pts)
    P, K = [], []
    for i, p in enumerate(pts):
        T = (pts[min(i+1, m-1)]-pts[max(i-1, 0)]).normalized()
        N = T.cross(S).normalized()
        h = w/2*(1-taper*(i == m-1))
        P.append([p-S*h, p-S*h*.86+N*t, p+S*h*.86+N*t, p+S*h, p+S*h*.86-N*t*.2, p-S*h*.86-N*t*.2])
        K.append([.70, 1.04, 1.04, .70, .6, .6])
    mid = lambda i: (P[i][0]+P[i][3])/2
    for i in range(6):                                                                              # ogni lato ha i suoi vertici: spigolo netto
        j = (i+1) % 6
        F = [[r[i], r[j]] for r in P]
        n = (F[0][1]-F[0][0]).cross(F[1][0]-F[0][0])
        c = (F[0][0]+F[0][1])/2-mid(0)
        ref = mid(0)-(n if n.dot(c) > 0 else -n)*1e3
        b_skin(mb, F, [[k[i], k[j]] for k in K], col, smooth=True, mid=ref)
    for i, s in ((0, -1), (m-1, 1)):
        T = (pts[1]-pts[0]) if i == 0 else (pts[-1]-pts[-2])
        q = P[i]
        n = (q[1]-q[0]).cross(q[3]-q[0])
        with f_tint(mb, col):
            mb.add(q, [tuple(range(6)) if n.dot(T)*s > 0 else tuple(range(6))[::-1]], [uv(B_CLOTH, .5, .5)]*6, [.8]*6, smooth=False)


def b_drop(R, n, size, area, floor, top, tries=70):
    """Riempie una cassa lasciando cadere palle di raggio size(): ognuna va nel posto piu' basso libero. area = (mezzo x, mezzo y)."""
    out = []
    for _ in range(n):
        r = size()
        best = None
        for _ in range(tries):
            x, y = R.uniform(-area[0]+r, area[0]-r), R.uniform(-area[1]+r, area[1]-r)
            z = floor(x, y)+r
            for a, b, c, s in out:
                d2 = (a-x)**2+(b-y)**2
                if d2 < (r+s)**2:
                    z = max(z, c+math.sqrt((r+s)**2-d2))
            if best is None or z < best[2]:
                best = (x, y, z)
        if best[2]+r <= top(best[0], best[1]):
            out.append((*best, r))
    return out


# ---------- casse di listelli
def b_crate(mb, R, inside=True):
    """Cassa da raccolta 63 x 45 x 32: listelli inchiodati su quattro montanti d'angolo, fondo su traversi, maniglie di fune sui lati corti."""
    X, Y, H, t = .315, .225, .320, .015
    rz = lambda a: Matrix.Rotation(math.radians(R.uniform(-a, a)), 4, 'Y')
    rx = lambda a: Matrix.Rotation(math.radians(R.uniform(-a, a)), 4, 'X')
    wood = lambda: R.choice((F_PALE, F_PALE, '#A97C4C', '#C2965F'))
    old = R.randrange(6)                                                                            # un listello rimpiazzato, di un altro legno
    for sx in (-1, 1):
        for sy in (-1, 1):
            b_board(mb, R, (sx*(X-t-.0185), sy*(Y-t-.0185), H/2+.007), (.037, .037, H-.012), 2, F_OAK, seg=1, wear=.003, tone=.78)
    zs = [(.060, .092), (.165, .088), (.268, .088)]
    for k, (z, w) in enumerate(zs):
        for i, sy in enumerate((-1, 1)):
            c = '#9C8A70' if k*2+i == old else wood()
            b_board(mb, R, (R.uniform(-.002, .002), sy*(Y-t/2), z+R.uniform(-.003, .003)), (X*2-R.uniform(0, .006), t, w-R.uniform(0, .010)), 0, c, rz(.5), wear=.0035, bev=.004, split=.09 if R.random() < .45 else 0, seg=3)
            for sx in (-1, 1):
                for dz in (-.022, .022):
                    f_nail(mb, (sx*(X-.033+R.uniform(-.004, .004)), sy*(Y+.0002), z+dz+R.uniform(-.004, .004)), (0, sy, 0), .0052, h=.35)
        for sx in (-1, 1):
            b_board(mb, R, (sx*(X-t/2-.002), 0, z+R.uniform(-.003, .003)), (t, (Y-t)*2-.002, w-R.uniform(0, .008)), 1, wood(), rx(.5), wear=.003, bev=.004, seg=3)
            for sy in (-1, 1):
                f_nail(mb, (sx*(X-.0018), sy*(Y-.034), z+R.uniform(-.014, .014)), (sx, 0, 0), .0052, h=.35)
    for x in (-.255, .255):
        b_board(mb, R, (x, 0, .0095), (.055, (Y-t)*2-.030, .019), 1, F_WALN, seg=1, tone=.6)
    if inside:
        e = [-.206, -.120, -.036, .050, .134, .206]
        for a, b in zip(e, e[1:]):
            b_board(mb, R, (R.uniform(-.004, .004), (a+b)/2, .026+R.uniform(0, .001)), (.592, b-a-.007, .013), 0, wood(), seg=1, wear=.003, bev=.003, tone=R.uniform(.66, .80))
    # maniglie: la fune entra in due fori del listello alto e si ferma con un nodo dentro la cassa
    for sx in (-1, 1):
        a, z = .072, .283
        f_rope(mb, [(sx*(X-t-.010), -a, z), (sx*(X+.006), -a, z-.004), (sx*(X+.015), -a*.70, z-.044), (sx*(X+.016), 0, z-.064), (sx*(X+.015), a*.70, z-.044), (sx*(X+.006), a, z-.004), (sx*(X-t-.010), a, z)], .0088, '#A98350', k=3, turns=3.4)
        for s in (-1, 1):
            soft(mb, (sx*(X-t-.017), s*a, z-.014), (.024, .026, .026), '#8E6C3E', 2.2, .10, 7, 4)


def x_crate_empty(R):
    mb = MB()
    b_crate(mb, R)
    return mb


def b_apple(mb, R, p, r, low=0, leaf=False):
    """Mela: fossetta col picciolo, spalle larghe, base stretta, guancia rossa e fianco giallo. low = anelli sepolti nella paglia, da non fare."""
    prof = [(.0, -.74), (.34, -.88), (.74, -.62), (.97, -.08), (.99, .28), (.80, .68), (.47, .86), (.20, .78), (.0, .52)]
    prof = prof[low:]
    n, X = 9, Vector((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(.9, 2.6))).normalized()
    sun, sd, a0 = Vector((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-.2, 1.))).normalized(), R.uniform(0, 90), R.uniform(0, 6)
    U, V = f_frame(X)
    red, gold, lime = (b_col(c) for c in R.choice((('#B3201A', '#D8A01A', '#8E9A22'), ('#A31A1A', '#C8781A', '#A08A24'), ('#BE2C1C', '#E6A422', '#98A028'), ('#A81E1A', '#D0921C', '#94982A'), ('#D07A1C', '#E8B02A', '#8EA22C'))))
    P, K = [], []
    for q, z in prof:
        row, ks = [], []
        for i in range(n):
            an = a0+6.2832*i/n
            d = U*math.cos(an)+V*math.sin(an)
            lobe = 1+.035*math.cos(5*an)*(z < .1)
            g = (d*q+X*z)
            row.append(Vector(p)+(d*q*lobe+X*z*.93)*r)
            blush = .82+.62*g.dot(sun)+.9*n3(g, 1.2, sd)+(.13 if i % 2 else -.13)
            c = b_mix(gold, red, blush)
            c = b_mix(lime, c, q/.34 if z > .4 else min(1, q/.5+.2))
            ks.append(tuple(k*lerp(.60, 1.06, min(1, (g.z+1)*.62))*(.72 if q < .1 else 1) for k in c))
        P.append(row)
        K.append(ks)
    b_skin(mb, P, K, None, close=True, mid=p)
    s = Vector(p)+X*r*.46
    tip = s+X*r*.66+U*r*R.uniform(-.3, .3)
    f_tube(mb, [s, s+X*r*.45, tip], r*.045, r*.075, col='#5A3E22', n=4, k=1, reg=B_CLOTH)
    if leaf:
        b_leaf(mb, R, s+X*r*.42, (U*R.uniform(-1, 1)+V*R.uniform(-1, 1)+X*.45).normalized(), r*1.45)


def b_leaf(mb, R, o, d, L):
    """Foglia piegata lungo la nervatura, chiusa sopra e sotto."""
    s = d.cross(Vector((0, 0, 1))).normalized()
    up = s.cross(d)
    g = R.choice(('#5C7A30', '#728C3A', '#4E6E2E'))
    P = [[o+d*L*t+up*L*(.22*math.sin(3*t)-.25*t*t+(.10*abs(k) if w else 0))+s*L*w*k for k in (-1, 0, 1)] for t, w in ((0, .02), (.28, .22), (.62, .25), (1, .01))]
    c = (P[1][1]+P[1][1])/2
    K = [[.95, .72, 1.05]]*4
    b_skin(mb, P, K, g, mid=c-up)
    b_skin(mb, [[p-up*.0012 for p in r] for r in P], [[.6]*3]*4, g, mid=c+up)


def b_straw(mb, R, n, x, y, z, L=.10):
    """Fili di paglia curvi che spuntano dal letto; restano dentro la cassa."""
    for _ in range(n):
        a = R.uniform(0, 6.28)
        px, py, q = R.uniform(-x, x)*.92, R.uniform(-y, y)*.92, L*R.uniform(.6, 1.2)
        cl = lambda v, m: max(-m, min(m, v))
        h = R.uniform(.012, .045)
        pts = [(px, py, z-.012), (cl(px+q*.5*math.cos(a), x), cl(py+q*.5*math.sin(a), y), z+h), (cl(px+q*math.cos(a+.3), x), cl(py+q*math.sin(a+.3), y), z+h*R.uniform(.2, .8))]
        f_tube(mb, pts, .0030, .0020, col=R.choice((B_STRAW, '#BE9444', '#DEC074')), n=3, k=2, reg=B_CLOTH, caps=False)


def x_crate_apples(R):
    mb = MB()
    b_crate(mb, R, inside=False)
    # letto di paglia: fodera i listelli, si vede dalle fessure e fra le mele
    w, d, z = .293, .203, .230
    U = lambda i, j: (.1+.8*i/8, .08+.34*j/1.)
    for s in (-1, 1):
        for A in ([(x*w/4, s*d) for x in range(-4, 5)], [(s*w, y*d/4) for y in range(-4, 5)]):
            b_skin(mb, [[(x, y, .022) for x, y in A], [(x, y, z+.012*math.sin(i*2.1+s)) for i, (x, y) in enumerate(A)]], [[.50+.10*(i % 2) for i in range(9)], [.72+.12*(i % 2) for i in range(9)]], None, THATCH, smooth=False, mid=(0, 0, .1), uvs=U)
    b_skin(mb, [[(x*w/6, y*d/4, z+.014*n3((x, y, 0), .9, 3)) for x in range(-6, 7)] for y in range(-4, 5)], [[.56+.12*((x+y) % 2) for x in range(13)] for y in range(9)], None, THATCH, mid=(0, 0, -1), uvs=lambda i, j: (.1+.06*i, .08+.05*j))
    top = lambda x, y: .378-.10*max(abs(x)/.31, abs(y)/.22)**3
    A = b_drop(R, 40, lambda: R.uniform(.041, .049), (.283, .193), lambda x, y: z-.044, top)
    A.sort(key=lambda q: q[2])
    hi = sorted((i for i in range(len(A)) if abs(A[i][0]) < .215 and abs(A[i][1]) < .145), key=lambda i: -A[i][2])
    leafy = set(hi[1:11:2])
    for i, (x, y, h, r) in enumerate(A):
        b_apple(mb, R, (x, y, h), r, low=3 if h-.08*r < z-.004 else 2 if h-.62*r < z-.004 else 1, leaf=i in leafy)
    b_straw(mb, R, 22, .280, .190, z+.045)
    return mb


# ---------- cassone del carbone
def b_coal(mb, R, p, r):
    """Pezzo di carbone: scheggia a facce piane, qualcuna lucida."""
    import bmesh
    bm = bmesh.new()
    s = [R.uniform(.95, 1.35), R.uniform(.68, .95), R.uniform(.62, .90)]
    for _ in range(20):
        d = Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))).normalized()
        bm.verts.new([d[k]*s[k]*r*R.uniform(.80, 1.10) for k in range(3)])
    q = bmesh.ops.convex_hull(bm, input=bm.verts)
    bmesh.ops.delete(bm, geom=list({e for e in q['geom_interior'] if isinstance(e, bmesh.types.BMVert)}), context='VERTS')
    bmesh.ops.dissolve_limit(bm, angle_limit=.22, verts=bm.verts, edges=bm.edges)
    bm.normal_update()
    M = Matrix.Rotation(R.uniform(0, 6.28), 3, 'Z')
    for f in bm.faces:
        n = M @ f.normal
        if n.z < -.75:
            continue
        g = R.uniform(.62, 1.0) if R.random() < .8 else R.uniform(1.5, 2.1)
        c = b_col(R.choice(('#4A4750', '#403E47', '#524F58')), g*lerp(.55, 1.1, (n.z+1)/2))
        vs = [Vector(p)+M @ v.co for v in f.verts]
        mb.add(vs, [tuple(range(len(vs)))], [uv(B_CLOTH, .5+(v-Vector(p)).dot(M @ Vector((1, 0, 0)))*3, .5+(v-Vector(p)).z*3) for v in vs], [c]*len(vs), smooth=False)
    bm.free()


def x_coal_bin(R):
    mb = MB()
    X, Y = .402, .362
    top = lambda x, y: .445+.20*max(0, math.cos(min(1, math.hypot(x/.40, y/.36))*1.57))
    for sx in (-1, 1):
        for sy in (-1, 1):
            b_board(mb, R, (sx*X, sy*Y, .287), (.078, .078, .574), 2, HONEY, bev=.011, wear=.004, seg=3, split=.07, tone=.80)
            # staffa di ferro che lega le due sponde al montante
            for z in (.135, .455):
                b_board(mb, R, (sx*X, sy*(Y+.0395), z), (.086, .005, .034), 0, IRONC, seg=1, bev=.002, wear=0)
                b_board(mb, R, (sx*(X+.0395), sy*Y, z), (.005, .086, .034), 1, IRONC, seg=1, bev=.002, wear=0)
                f_nail(mb, (sx*X, sy*(Y+.0425), z), (0, sy, 0), .009, IRONC)
                f_nail(mb, (sx*(X+.0425), sy*Y, z), (sx, 0, 0), .009, IRONC)
    # tre assi per lato, incastrate fra i montanti
    for k, z in enumerate((.112, .274, .436)):
        for s in (-1, 1):
            b_board(mb, R, (0, s*(Y-.002), z+R.uniform(-.003, .003)), ((X-.036)*2, .036, .153-R.uniform(0, .006)), 0, HONEY, wear=.006 if k == 2 else .003, bev=.006, split=.10 if R.random() < .4 else 0)
            b_board(mb, R, (s*(X-.002), 0, z+R.uniform(-.003, .003)), (.036, (Y-.036)*2, .153-R.uniform(0, .006)), 1, HONEY, wear=.006 if k == 2 else .003, bev=.006, split=.10 if R.random() < .4 else 0)
    # massa scura sotto i pezzi in vista: si vede solo nelle fessure
    nx, ny = 15, 13
    bed = [[(x*.75/nx-.375+R.uniform(-.012, .012)*(0 < x < nx), y*.67/ny-.335+R.uniform(-.012, .012)*(0 < y < ny)) for x in range(nx+1)] for y in range(ny+1)]
    bed = [[Vector((x, y, top(x, y)-.052+R.uniform(-.022, .022))) for x, y in q] for q in bed]
    for j in range(ny):
        for i in range(nx):
            q = (bed[j][i], bed[j][i+1], bed[j+1][i+1], bed[j+1][i])
            for f in ((0, 1, 2), (0, 2, 3)):
                mb.add([q[k] for k in f], [(0, 1, 2)], [uv(B_CLOTH, .4+.1*k, .4) for k in f], [b_col('#403E47', R.uniform(.45, .95))]*3, smooth=False)
    ring = [(-.38, -.34), (.38, -.34), (.38, .34), (-.38, .34)]
    b_skin(mb, [[(*q, .03) for q in ring], [(*q, .40) for q in ring]], [[.35]*4]*2, '#3A383E', close=True, smooth=False)
    b_skin(mb, [[(x*.37, y*.33, .032) for x in (-1, 1)] for y in (-1, 1)], [[.3]*2]*2, '#3A383E', mid=(0, 0, 1))
    fl = lambda x, y: top(x, y)-.085
    A = b_drop(R, 54, lambda: R.uniform(.052, .076), (.375, .335), fl, lambda x, y: top(x, y)+.07, 40)
    small = []
    for _ in range(150):                                                                             # pezzatura minuta negli interstizi
        r = R.uniform(.022, .040)
        x, y = R.uniform(-.375+r, .375-r), R.uniform(-.335+r, .335-r)
        z = fl(x, y)+r+.03
        for a, b, c, s in A+small:
            d2 = (a-x)**2+(b-y)**2
            if d2 < (r+s)**2:
                z = max(z, c+math.sqrt((r+s)**2-d2)*.78)
        if z+r < top(x, y)+.035:
            small.append((x, y, z, r))
    for x, y, z, r in A+small:
        b_coal(mb, R, (x, y, z), r*1.08)
    return mb


# ---------- sacchi
def b_sack(mb, R, L, W, H, col, tree=None, n=16, patch=False):
    """Sacco di tela pieno e coricato lungo Y: bocca legata verso -Y, fondo cucito con le due orecchie verso +Y. Si schiaccia su cio' che ha sotto."""
    sd, ph, pl = R.uniform(0, 90), R.uniform(0, 6), 5
    tone, full = R.uniform(.92, 1.05), R.uniform(.97, 1.04)
    droop, side = R.uniform(-.02, .03), R.uniform(-.05, .05)
    # t lungo il sacco, larghezza, altezza, forza delle pieghe
    rings = [(0, .20, .26, .22), (.066, .092, .125, .10), (.098, .19, .24, .20), (.145, .50, .50, .16), (.21, .76, .76, .11), (.30, .92, .92, .06), (.44, 1., 1., .02),
             (.62, 1.01, 1., 0), (.78, .98, .95, 0), (.885, .93, .74, .02), (.945, .91, .42, .05), (.98, .93, .14, .03), (1., .93, .045, 0)]
    P, K = [], []
    M = mb.M
    for t, w, h, am in rings:
        row, ks = [], []
        e = lerp(2., 2.7, min(1, max(0, (t-.1)/.25)))
        zc = H*(.46 if t > .3 else lerp(.40+droop*2, .46, t/.3))-H*.04*max(0, (t-.85)/.15)
        for i in range(n):
            a = 6.2832*i/n
            c, s = math.cos(a), math.sin(a)
            g = math.cos(pl*a+ph+t*2.5)
            x, z = math.copysign(abs(c)**(2/e), c)*W/2*w*full, math.copysign(abs(s)**(2/e), s)*H*.54*h
            q = (x*9, t*L*5, z*9)
            crease = abs(n3((x*4+t*3, t*L*9, z*13), 1., sd))                                        # grinze: valli strette, creste larghe
            fold = (.20-min(.20, crease))*.11*min(1, max(0, (t-.08)/.2))*(1.2 if abs(s) < .8 else .75)
            k = 1+am*g-fold/(W*.5)+.05*n3(q, .35, sd)
            ear = 1+.09*(t > .96)*abs(c)**6
            p = Vector((x*k*ear+side*max(0, .35-t)*W, -L/2+t*L, zc+z*k))
            if t > .3:
                p.z -= H*.05*math.sin(math.pi*min(1, (t-.3)/.7))*max(0, s)*(1+n3((t*4, 0, 0), 1., sd))
            row.append(M @ p)
            ks.append(tone*lerp(.62, 1.03, min(1, max(0, p.z/H)*1.25))*(1-.9*am*max(0, -g))*(1-min(.34, fold*14)))
        P.append(row)
        K.append(ks)
    P, hit, near = b_rest(P, tree)
    K = [[k*lerp(.60, 1., q) for k, q in zip(a, b)] for a, b in zip(K, near)]
    with b_world(mb):
        b_skin(mb, P, K, col, close=True, hide=hit)
        # bocca: dentro e' scura e un po' rientrata
        c = sum(P[0], Vector())/n
        ax = (sum(P[1], Vector())/n-c).normalized()
        b_skin(mb, [P[0], [c+ax*.020]*n], [[.80]*n, [.22]*n], col, close=True, mid=c+ax*9)
        # cucitura del fondo: sopraggitto di spago
        u = P[-1]
        for i in range(7):
            f = lerp(.7, n/2-.7, i/6)
            a, b = u[int(f)].lerp(u[int(f)+1], f % 1), u[int(-f)].lerp(u[int(-f)-1], f % 1)
            o = (P[-1][n//4]-P[-3][n//4]).normalized()
            v = P[-2][int(f)].lerp(P[-2][int(f)+1], f % 1)
            b_stitch(mb, v+Vector((0, 0, .002)), a.lerp(b, .5)+o*.004, r=.0034)
        # legatura della bocca: due giri di fune, nodo e capi
        c = sum(P[1], Vector())/n
        rr = max((p-c).length for p in P[1])*.98
        A, B = f_frame(ax)
        for j, d in enumerate((-.0085, .006)):
            f_tube(mb, [c+ax*(d+.004*math.sin(k*.63+j))+(A*math.cos(.7854*k)+B*math.sin(.7854*k))*(rr+.007) for k in range(9)], .0085, col='#A27A44', n=3, k=1, caps=False, closed=True, reg=B_CLOTH, shade=lambda t, j=j: 1.-.14*j)
        up = (Vector((R.uniform(-.8, .8), 0, 1))-ax*ax.z).normalized()
        o = c+up*(rr+.010)
        soft(mb, o-Vector((0, 0, .014)), (.030, .030, .028), '#A27A44', 2.2, .1, 5, 3)
        for s in (-1, 1):
            d = up.cross(ax)*s
            f_tube(mb, [o, o+d*.026+up*.006, o+d*.040-up*.016, o+d*.046-up*.042-ax*.010], .0055, .0045, col='#A27A44', n=3, k=1, reg=B_CLOTH)
        if patch:
            b_patch(mb, R, P, 6.2, 8.4, 2.2, 5., col)


def b_patch(mb, R, P, j0, j1, i0, i1, col):
    """Toppa cucita: segue la tela del sacco fra due anelli e due colonne."""
    n = len(P[0])
    mid = sum(P[int((j0+j1)/2)], Vector())/n
    J = [lerp(j0, j1, k/3) for k in range(4)]
    I = [lerp(i0, i1, k/4) for k in range(5)]

    def at(j, i, o=.007):
        a, b = P[int(j)], P[min(int(j)+1, len(P)-1)]
        p = a[int(i) % n].lerp(a[(int(i)+1) % n], i % 1).lerp(b[int(i) % n].lerp(b[(int(i)+1) % n], i % 1), j % 1)
        return p+(p-mid).normalized()*o
    b_skin(mb, [[at(j, i) for i in I] for j in J], [[.9+.1*((a+b) % 2) for a in range(5)] for b in range(4)], '#A98F62', mid=mid)
    edge = [(j0, i) for i in I[:-1]]+[(j, i1) for j in J[:-1]]+[(j1, i) for i in I[:0:-1]]+[(j, i0) for j in J[:0:-1]]
    c = ((j0+j1)/2, (i0+i1)/2)
    for j, i in edge:
        b_stitch(mb, at(lerp(j, c[0], .16), lerp(i, c[1], .16), .009), at(lerp(j, c[0], -.14), lerp(i, c[1], -.14), .003), r=.0026)


def b_sack_up(mb, R, col, tree=None, n=22):
    """Sacco in piedi: base larga che si adagia, pancia, collo stretto dalla fune e bocca arricciata."""
    M, sd, ph, pl = mb.M, R.uniform(0, 90), R.uniform(0, 6), 7
    prof = [(.0, 0, 0), (.13, 0, 0), (.195, .012, 0), (.226, .055, .006), (.236, .12, .01), (.228, .19, .015), (.205, .255, .03), (.165, .312, .06), (.112, .358, .11), (.062, .390, .16), (.040, .415, .10),
            (.056, .438, .18), (.082, .468, .22), (.094, .496, .24), (.076, .490, .24), (.040, .450, .2), (.0, .435, 0)]
    P, K = [], []
    for j, (r, z, am) in enumerate(prof):
        row, ks = [], []
        for i in range(n):
            a = 6.2832*i/n
            g = math.cos(pl*a+ph+z*3)
            crease = abs(n3((math.cos(a)*1.6, math.sin(a)*1.6, z*9), 1., sd))
            fold = (.20-min(.20, crease))*.10*(.05 < z < .36)
            lean = .035*(z/.5)**2
            q = r*(1+am*g+.05*n3((math.cos(a), math.sin(a), z*4), 1.3, sd))-fold
            row.append(M @ Vector((q*math.cos(a)+lean, q*math.sin(a)*.94, z+(.014*n3((math.cos(a)*2, math.sin(a)*2, 0), 1., sd+3) if j in (12, 13, 14) else 0))))
            ks.append(lerp(.66, 1.04, min(1, z/.2))*(1-.8*am*max(0, -g))*(1-min(.28, fold*11))*(1 if j < 14 else (.8, .42, .3)[j-14]))
        P.append(row)
        K.append(ks)
    P, hit, near = b_rest(P, tree)
    K = [[k*lerp(.60, 1., q) for k, q in zip(a, b)] for a, b in zip(K, near)]
    with b_world(mb):
        b_skin(mb, P[:14], K[:14], col, close=True, hide=hit[:14])
        c = sum(P[13], Vector())/n
        b_skin(mb, P[13:], K[13:], col, close=True, mid=c-Vector((0, 0, 9)))
        # cucitura laterale a punti lunghi
        for j in range(3, 9):
            a, b = P[j][13], P[j+1][13]
            o = (a-c)*Vector((1, 1, 0))
            b_stitch(mb, a.lerp(b, .12)+o.normalized()*.0015+Vector((.006, 0, 0)), a.lerp(b, .72)+o.normalized()*.0015-Vector((.006, 0, 0)), r=.0036)
        b_patch(mb, R, P, 4, 6.6, 17.3, 20.8, col)
        c = sum(P[10], Vector())/n
        rr = max((p-c).length for p in P[10])+.004
        pts = [c+Vector((rr*math.cos(-1.9+.7854*k), rr*math.sin(-1.9+.7854*k), -.013+.0016*k)) for k in range(17)]
        f_rope(mb, pts, .0095, '#A27A44', k=1, turns=5)
        o = c+Vector((rr*math.cos(-1.9), rr*math.sin(-1.9), 0))*1.12
        o = Vector((c.x+(rr+.010)*math.cos(-1.9), c.y+(rr+.010)*math.sin(-1.9), c.z))
        soft(mb, o-Vector((0, 0, .019)), (.040, .036, .038), '#A27A44', 2.2, .12, 8, 5)
        for s, L in ((-1, .10), (1, .135)):
            f_rope(mb, [o, o+Vector((s*.022, -.020, .002)), o+Vector((s*.034, -.034, -.035)), o+Vector((s*.038, -.050, -L*.72)), o+Vector((s*.045, -.056, -L))], .0068, '#A27A44', k=1, turns=1.6)


def x_sack_pile(R):
    """Catasta 4-3-2 di sacchi coricati e uno in piedi in cima: ogni fila si siede nei solchi di quella sotto."""
    mb = MB()
    for k, (n, z, L) in enumerate(((4, 0, .95), (3, .232, .92), (2, .462, .89))):
        tree = b_tree(mb)
        for i in range(n):
            flip = (i+k) % 3 == 1
            with put(mb, .42*(i-(n-1)/2)+R.uniform(-.012, .012), -.145+R.uniform(-.03, .03), z, (180 if flip else 0)+R.uniform(-4, 4)):
                b_sack(mb, R, L, .445, .295 if k else .285, B_JUTE[(i*3+k*2) % 4], tree, patch=(k, i) in ((1, 2), (0, 0)))
    with put(mb, .02, -.17, .742, 6):
        b_sack_up(mb, R, B_JUTE[2], b_tree(mb))
    return mb


# ---------- madia della farina
def x_flour_chest(R):
    mb = MB()
    W, D, H, t, c = .95, .70, .572, .034, '#7E5638'
    X, Y = W/2+.014, D/2+.034
    for k in range(3):
        z, h = .045+(H-.050)*(k+.5)/3, (H-.050)/3-.003
        for s in (-1, 1):
            b_board(mb, R, (0, s*(Y-t/2-.004), z), (X*2-.012, t, h), 0, c, wear=.006 if k == 2 else .003, bev=.006)
            b_board(mb, R, (s*(X-t/2-.004), 0, z), (t, (Y-t-.004)*2, h), 1, c, wear=.006 if k == 2 else .003, bev=.006, split=.09 if k == 1 else 0)
    # piedi e traversi: il fondo resta staccato dal pavimento umido
    for sx in (-1, 1):
        b_board(mb, R, (sx*(X-.12), 0, .022), (.085, D-.02, .046), 1, F_WALN, seg=1, tone=.6)
        for sy in (-1, 1):
            # cantonali di ferro ad angolo, fissati con tre chiodi per ala
            b_board(mb, R, (sx*(X-.036), sy*(Y-.0015), H/2+.022), (.074, .005, H-.050), 2, IRONC, seg=2, bev=.002, wear=.003)
            b_board(mb, R, (sx*(X-.0015), sy*(Y-.036), H/2+.022), (.005, .074, H-.050), 2, IRONC, seg=2, bev=.002, wear=.003)
            for z in (.09, .24, .39, .525):
                f_nail(mb, (sx*(X-.046), sy*(Y+.001), z), (0, sy, 0), .010, IRONC)
                f_nail(mb, (sx*(X+.001), sy*(Y-.046), z), (sx, 0, 0), .010, IRONC)
        # maniglia: anello di ferro su piastra
        b_board(mb, R, (sx*(X-.003), 0, .385), (.006, .15, .05), 1, IRONC, seg=1, bev=.002, wear=0)
        for s in (-1, 1):
            f_nail(mb, (sx*X, s*.060, .385), (sx, 0, 0), .009, IRONC, h=.8)
        f_tube(mb, [(sx*(X+.004), -.050, .392), (sx*(X+.013), -.052, .350), (sx*(X+.015), -.030, .322), (sx*(X+.015), .030, .322), (sx*(X+.013), .052, .350), (sx*(X+.004), .050, .392)], .0065, col=IRONC, n=6, k=2, reg=B_CLOTH)
    # farina: mucchio soffice con le scavate della sessola e gli orli piu' alti
    w, d = W-.075, D-.035
    dig = ((.17, .02, .55, .13, .070), (.06, -.17, .25, .10, .040))

    def flour(x, y):
        z = .462+.112*math.exp(-((x+.17)**2/.050+(y-.07)**2/.040))+.016*n3((x*5, y*5, 0), 1., 4)+.006*n3((x*16, y*16, 0), 1., 9)
        z += .022*max(abs(x)*2/w, abs(y)*2/d)**6
        for a, b, rot, r, dp in dig:
            u, v = (x-a)*math.cos(rot)+(y-b)*math.sin(rot), -(x-a)*math.sin(rot)+(y-b)*math.cos(rot)
            q = math.sqrt((u/(r*1.45))**2+(v/r)**2)
            z -= dp*max(0, 1-q*q)-.012*math.exp(-((q-1.12)/.16)**2)
        return z
    nu, nv = 28, 20
    G = [[(w*(i/nu-.5), d*(j/nv-.5)) for i in range(nu+1)] for j in range(nv+1)]
    L = lambda x, y: min(1., .80+.9*(flour(x, y)-.435)-2.2*max(0, (flour(x+.02, y)+flour(x-.02, y)+flour(x, y+.02)+flour(x, y-.02))/4-flour(x, y))*4)
    b_skin(mb, [[(x, y, flour(x, y)) for x, y in r] for r in G], [[max(.6, L(x, y)) for x, y in r] for r in G], '#F2E8D2', mid=(0, 0, -1))
    b_scoop(mb, R, .17, .02, flour(.17, .02)+.036, 205)
    return mb


def b_scoop(mb, R, x, y, z, rz):
    """Sessola di legno scavata, piantata nella farina col manico verso l'alto."""
    with put(mb, x, y, z, rz, 0, 14):
        n, sec = 9, [(-.115, .040, .030), (-.095, .056, .046), (-.02, .060, .050), (.055, .054, .038), (.095, .046, .024)]
        for o, k0, fl in ((0, 1., False), (.007, .62, True)):                                       # fuori e dentro
            P = [[(px, (r-o)*math.cos(math.pi*(1+i/(n-1))), (dp-o)*math.sin(math.pi*(1+i/(n-1)))+(0 if not o else 0)) for i in range(n)] for px, r, dp in sec]
            b_skin(mb, P, [[k0*(.86+.14*(i % 2)) for i in range(n)]]*5, F_HONEY, W_PAINT[2], mid=(0, 0, .5 if not fl else -.5), uvs=lambda i, j: (.1+.05*j, .2+.05*i))
        lip = [[(px, s*(r-q), 0) for q in (0, .007)] for s in (1,) for px, r, dp in sec]
        for s in (1, -1):
            b_skin(mb, [[(a[0], a[1]*s, a[2]) for a in r] for r in lip], [[1.1]*2]*5, F_HONEY, W_PAINT[2], mid=(0, 0, -1))
        r, dp = sec[0][1:]
        back = [(-.115, r*math.cos(math.pi*(1+i/(n-1))), dp*math.sin(math.pi*(1+i/(n-1)))) for i in range(n)]
        for s in (0, .008):
            q = [(a[0]+s, a[1], a[2]) for a in back]
            with tint(mb, F_HONEY):
                nn = (Vector(q[3])-Vector(q[0])).cross(Vector(q[-1])-Vector(q[0]))
                mb.add(q, [tuple(range(n)) if (nn.x < 0) == (s == 0) else tuple(range(n))[::-1]], [uv(ENDS[0], .4+a[1]*2, .4+a[2]*2) for a in q], [.9 if not s else .6]*n, smooth=False)
        f_pole(mb, R, (-.112, 0, -.012), (-.235, 0, -.004), .011, .015, F_HONEY, n=8, seg=3, knots=0)


# ---------- zaini
def b_roll(mb, R, L, r, col, band='#E2D2AE'):
    """Coperta arrotolata lungo X: l'ultimo giro finisce con un orlo in vista, strisce tessute alle estremita', spirale sulle teste."""
    n, a0 = 14, 2.2
    st = [(-L/2, .93, 1), (-L/2+.012, 1, 1), (-L*.36, 1, 1), (-L*.36, 1, 2), (-L*.30, 1, 2), (-L*.30, 1, 1), (-L*.12, .96, 1), (.0, 1.01, 1)]
    st += [(-x, k, c) for x, k, c in st[-2::-1]]
    rad = lambda i, k: r*k*(.95+.09*i/n)
    pt = lambda i, x, k: (x, rad(i, k)*math.cos(a0-6.2832*i/n), rad(i, k)*math.sin(a0-6.2832*i/n))
    ca, cb = b_col(col), b_col(band)
    lit = lambda i: .84+.18*math.sin(a0-6.2832*i/n)
    P = [[pt(i, x, k) for x, k, c in st] for i in range(n+1)]
    K = [[tuple(q*lit(i) for q in (ca if c == 1 else cb)) for x, k, c in st] for i in range(n+1)]
    b_skin(mb, P, K)
    b_skin(mb, [P[0], P[-1]], [[tuple(q*.45 for q in ca)]*len(st)]*2, mid=(0, P[0][3][1]+.05, P[0][3][2]-.03))
    for s in (-1, 1):
        rows, ks = [], []
        for j, q in enumerate((.93, .70, .66, .36, .32, 0)):
            rows.append([(s*(L/2-(.006 if j in (2, 3) else 0)), p[1]/r*r*q, p[2]/r*r*q) for p in (pt(i, 0, 1) for i in range(n))])
            ks.append([tuple(c*(.50 if j in (2, 4) else .95) for c in ca)]*n)
        b_skin(mb, rows, ks, close=True, mid=(0, 0, 0))


def b_band(mb, r, x, col='#4E3426', w=.024, a0=-2.0, buckle=True):
    """Cinghia che stringe la coperta arrotolata, con fibbia."""
    pts = [(x, (r*1.0+.003)*math.cos(a0+6.2832*i/11), (r*1.0+.004)*math.sin(a0+6.2832*i/11)) for i in range(12)]
    b_ribbon(mb, pts, (-1, 0, 0), w, .004, col)


def b_pack(mb, R, w, d, h, col, dark, roll, side=0, tree=None):
    """Zaino di cuoio: sacca, patta con orlo cucito, due cinghie con fibbia, tasca davanti e spallacci dietro. side = lato della coperta arrotolata (-1, 1) oppure 0 = sopra."""
    e, M, sd = 3.2, mb.M, R.uniform(0, 90)
    W, D, Q = w/2, d/2, h/2

    def surf(x, a, o=0.):
        """Punto sulla sacca: x di traverso (-1..1), a angolo nel piano YZ (0 davanti, 90 sopra), o distacco."""
        k = max(0, 1-abs(x)**e)**(1/e)
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        q = (abs(c)**e+abs(s)**e)**(-1/e)*k
        sag = 1+.07*(s < .2)-.05*max(0, s)
        return Vector((x*(W*(1.05-.09*s*q)+o), -(c*q*(D*sag)+(o if c > 0 else -o)*abs(c)), Q+s*q*Q+o*max(0, s)))
    n, m = 24, 11
    P, K = [], []
    for j in range(m+1):                                                                             # sacca: superellissoide con grinze verso gli angoli
        ph = math.pi*j/m
        row, ks = [], []
        for i in range(n):
            th = 6.2832*i/n
            v = Vector((math.sin(ph)*math.cos(th), math.sin(ph)*math.sin(th), -math.cos(ph)))
            q = v*(abs(v.x)**e+abs(v.y)**e+abs(v.z)**e)**(-1/e)
            crease = max(0, .14-abs(n3((q.x*3, q.y*3, q.z*5), 1., sd)))*.05*(1-abs(q.z)**4)
            sag = 1+.07*(q.z < .2)-.05*max(0, q.z)
            row.append(M @ Vector((q.x*(W*(1.05-.09*q.z)-crease), q.y*(D*sag-crease), Q+q.z*Q)))
            ks.append(lerp(.58, 1., min(1, (q.z+1)*.75))*(1-crease*26))
        P.append(row)
        K.append(ks)
    P, hit, near = b_rest(P, tree)
    K = [[k*lerp(.62, 1., q) for k, q in zip(a, b)] for a, b in zip(K, near)]
    with b_world(mb):
        b_skin(mb, P, K, col, close=True, hide=hit)
    # patta: dal dorso, sopra la bocca, fin sotto meta' del davanti; bordo arrotondato e spesso
    us, hem = [-.90, -.80, -.55, -.2, .2, .55, .80, .90], 4.
    low = lambda u: 2+14*max(0, abs(u)-.55)/.35
    F, G = [], []
    for j in range(11):
        F.append([surf(u*lerp(.78, 1, min(1, j/4)), lerp(132, low(u), j/10), .009+.004*n3((u*3, j*.4, 0), 1., sd)) for u in us])
        G.append([lerp(.80, 1., min(1, j/3))*(.90 if abs(u) > .85 else 1.04-.04*(j % 2)) for u in us])
    b_skin(mb, F, G, dark, mid=(0, 0, Q))
    edge = [r[0] for r in F]+F[-1][1:-1]+[r[-1] for r in F[::-1]]
    f_tube(mb, [p-(p-Vector((0, 0, Q))).normalized()*.003 for p in edge], .0062, col=dark, n=4, k=1, reg=B_CLOTH, shade=lambda t: .80)
    for i in range(11):                                                                             # impunture chiare lungo l'orlo davanti
        u = lerp(-.80, .80, i/10)
        b_stitch(mb, surf(u-.030, low(u-.03)+hem, .0125), surf(u+.030, low(u+.03)+hem, .0125), '#D9B679', .0021)
    # tasca davanti, sotto la patta
    pw, ph_, z0 = W*.50, .105, .030
    T = []
    for j in range(5):
        T.append([Vector((pw*math.copysign(abs(math.cos(6.2832*i/14))**.62, math.cos(6.2832*i/14))*k, -D*1.05-off, z0+ph_/2+ph_/2*math.copysign(abs(math.sin(6.2832*i/14))**.62, math.sin(6.2832*i/14))*k)) for i in range(14) for k, off in (((1., -.012), (1., .012), (.93, .024), (.60, .029), (0, .031))[j],)])
    b_skin(mb, T, [[(.62, .82, 1., 1.03, 1.03)[j]*lerp(.8, 1.05, (math.sin(6.2832*i/14)+1)/2) for i in range(14)] for j in range(5)], col, close=True, mid=(0, 0, Q))
    # cinghie della patta: nascono cucite sopra, passano nella fibbia e finiscono con la punta libera
    for s in (-1, 1):
        x = s*.56
        A = [58, 40, 22, 5, -8, -31]
        b_ribbon(mb, [surf(x, a, .013 if a > 3 else .010) for a in A], (-1, 0, 0), .028, .0045, '#4E3426', taper=.5)
        p, o = surf(x, -8, .0165), Vector((0, -1, 0))
        q = [p+Vector((a*.021, -.002, b*.017)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))]
        f_tube(mb, q, .0036, col=BRASS, n=4, k=1, caps=False, closed=True, reg=B_CLOTH)
        f_tube(mb, [p+Vector((0, -.003, .017)), p+Vector((0, -.006, -.019))], .0026, col=BRASS, n=4, k=1, reg=B_CLOTH)
        for a in (54, 46):
            f_nail(mb, surf(x, a, .0175), surf(x, a, 1)-surf(x, a, 0), .0055, BRASS)
        # spallaccio imbottito
        b_ribbon(mb, [surf(s*.42, 128, .006), Vector((s*W*.44, D+.022, h*.80)), Vector((s*W*.52, D+.034, h*.52)), Vector((s*W*.60, D+.026, h*.26)), surf(s*.62, 212, .003)], (1, 0, 0), .044, .009, dark)
    # maniglia di cuoio dietro la patta
    if side:
        f_tube(mb, [surf(-.16, 118, .010), Vector((-.045, .035, h+.030)), Vector((.045, .035, h+.030)), surf(.16, 118, .010)], .0075, col='#4E3426', n=6, k=3, reg=B_CLOTH)
    r = .060
    if not side:
        with put(mb, 0, .012, h+r+.006, R.uniform(-3, 3)):
            b_roll(mb, R, w*1.22, r, roll)
            for s in (-1, 1):
                b_band(mb, r*1.02, s*w*.27)
    else:
        with put(mb, side*(W*1.02+r*.93), .0, .201, 0, 0, 90):
            b_roll(mb, R, .40, r, roll)
            for s in (-1, 1):
                b_band(mb, r*1.02, s*.105)
        for z in (.096, .306):                                                                      # le cinghie della coperta girano sul davanti della sacca, dove sono ribattute
            xs = W*1.02+r*.93
            b_ribbon(mb, [(side*xs, -r-.004, z), (side*(W*.98), -r-.014, z), (side*W*.93, -D*.72, z), (side*W*.74, -D*1.03, z)], (0, 0, -side), .024, .004, '#4E3426')
            f_nail(mb, (side*W*.80, -D*1.03-.004, z), (0, -1, 0), .0055, BRASS)


def x_packs(R):
    """Tre zaini da viaggio: due a terra con la coperta legata di fianco, il terzo seduto sulle loro patte."""
    mb = MB()
    with put(mb, -.232, -.030, 0, 10):
        b_pack(mb, R, .42, .36, .40, '#8E5A38', '#6E4430', '#8C9A78', -1)
    with put(mb, .203, .040, 0, -13):
        b_pack(mb, R, .385, .36, .385, '#7A4A30', '#5E3A2A', '#4E5E7E', 1)
    with put(mb, -.02, -.01, .378, 4):
        b_pack(mb, R, .43, .33, .325, '#A06A42', '#7A4C34', '#C9962F', 0, b_tree(mb))
    return mb


FINE.update({"crate_empty": x_crate_empty, "crate_apples": x_crate_apples, "coal_bin": x_coal_bin, "sack_pile": x_sack_pile, "flour_chest": x_flour_chest, "packs": x_packs})
