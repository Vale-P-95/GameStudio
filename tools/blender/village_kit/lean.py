# ---------- alleggerimento a parita' di aspetto: toglie le facce che nessuno puo' vedere (teste di trave dentro il muro,
# retro delle pietre, tavole sepolte). Da ogni faccia partono raggi sui due lati: se nessuno esce all'aperto, la faccia non si vede.
LN_DIRS = [Vector((math.sqrt(1-z*z)*math.cos(2.39996*i), math.sqrt(1-z*z)*math.sin(2.39996*i), z)) for i in range(40) for z in (1-(2*i+1)/40,)]
LN_FAR = 60.
def ln_from_outside(mb, tree, own, shots=500000):
    """Le facce colpite guardando il pezzo da fuori, da ogni lato: valgono anche quelle che si scorgono da uno spiraglio."""
    R = random.Random(7); lo = [min(v[k] for v in mb.v) for k in (0, 1, 2)]; hi = [max(v[k] for v in mb.v) for k in (0, 1, 2)]
    mid = Vector([(a+b)/2 for a, b in zip(lo, hi)]); far = (Vector(hi)-Vector(lo)).length; got = set()
    for _ in range(shots):
        z = R.uniform(-.3, 1); t = R.uniform(0, 6.2832); q = math.sqrt(1-z*z); eye = mid+Vector((q*math.cos(t), q*math.sin(t), z))*far
        hit = tree.ray_cast(eye, (Vector([R.uniform(a, b) for a, b in zip(lo, hi)])-eye).normalized())[2]
        if hit is not None: got.add(own[hit])
    return got
def lean(mb):
    """Restituisce quante facce ha tolto. Una faccia resta se da un suo punto, da una parte o dall'altra, si vede il cielo o il terreno intorno."""
    from mathutils.bvhtree import BVHTree
    # Si lavora sui triangoli: il centro di un quadrilatero svirgolato puo' stare sotto la sua stessa superficie.
    T = [(f[0], f[a], f[a+1]) for f in mb.f for a in range(1, len(f)-1)]
    tree = BVHTree.FromPolygons(mb.v, T, all_triangles=True, epsilon=0.); keep = []
    def seen(t):
        P = [mb.v[k] for k in t]; n = (P[1]-P[0]).cross(P[2]-P[0])
        if n.length < 1e-10: return False
        n.normalize(); c = (P[0]+P[1]+P[2])/3
        for p in [c]+[c.lerp(q, .86) for q in P]:
            for d in sorted(LN_DIRS, key=lambda d: -abs(d.dot(n))) if p is c else LN_DIRS:
                s = d.dot(n)
                if abs(s) >= .04 and tree.ray_cast(p+n*(.0012 if s > 0 else -.0012), d, LN_FAR)[0] is None: return True
        return False
    own = [i for i, f in enumerate(mb.f) for a in range(1, len(f)-1)]; out = ln_from_outside(mb, tree, own)
    for i, f in enumerate(mb.f):
        if i in out or any(seen((f[0], f[a], f[a+1])) for a in range(1, len(f)-1)): keep.append(i)
    if 1 in mb.m and not any(mb.m[i] == 1 for i in keep): keep.append(mb.m.index(1))              # build.py vuole almeno una faccia del secondo materiale
    gone = len(mb.f)-len(keep)
    for A_ in ('f', 'uv', 'm', 'sm'): L = getattr(mb, A_); setattr(mb, A_, [L[i] for i in keep])
    used = sorted({i for f in mb.f for i in f}); mp = {j: i for i, j in enumerate(used)}
    mb.v = [mb.v[j] for j in used]; mb.c = [mb.c[j] for j in used]; mb.f = [[mp[i] for i in f] for f in mb.f]
    return gone
