"""Eight Vales, tavole 146-148: lanterne, bracieri, gong, campane, bandiere, pietre votive e albero dei desideri.
Fronte verso -Y. Pezzi a terra: origine al centro a terra. Pezzi appesi (ghirlanda, lanterna di bronzo): origine = punto di aggancio.
Stoffa = superficie 3 (vento), colore nei vertici, v = metri sotto l'attacco / 2. Nomi interni col prefisso es_ (i file del kit condividono i globali)."""
ES_RED, ES_SLATE, ES_DARK, ES_WOOD, ES_BRONZE, ES_BRASS = '#B4371F', '#5A6880', '#5A4232', '#8E6440', '#8C6630', '#B08A45'
ES_BLUE, ES_JADE, ES_CREAM, ES_WHITE, ES_GREEN, ES_SNOW, ES_MOSS = '#3D5178', '#3F9A72', '#F4E6C4', '#E8E4D8', '#3E8F5C', '#F4F8FF', '#748F3A'
ES_STONES = ('#667288', '#566178', '#737E90', '#5E687C', '#7C8494')
ES_TOP = .995
# ---------- primitive
def es_uv(n, k=0): return uv(PLASTER, .12+.76*tri_wave(n*.37+k*.13), .35+.5*tri_wave(k*.29+n*.11))
def es_add(mb, vs, fs, col, k=1., smooth=False, ks=None, r=None):
    """Faccette tinte sull'intonaco chiaro (metallo dipinto, carta, smalto)."""
    r = r or PLASTER
    with tint(mb, col): mb.add(vs, fs, [uv(r, .12+.76*tri_wave((v[0]+v[1]*.6)*.9), .2+.7*tri_wave(v[2]*.8+v[1]*.3)) for v in vs], ks or [k]*len(vs), smooth=smooth)
def es_rev(mb, prof, n, col, rot=0., smooth=False, r=None, sx=1., sy=1.):
    """Solido di rivoluzione a n lati: prof = [(raggio, quota, luce)]. Con pochi lati da' esagoni e ottagoni a spigoli vivi."""
    vs, ks = [], []
    for rr, z, k in prof:
        for i in range(n): a = 2*math.pi*(i+.5)/n+rot; vs.append((rr*sx*math.cos(a), rr*sy*math.sin(a), z)); ks.append(k)
    es_add(mb, vs, [(q*n+i, q*n+(i+1) % n, (q+1)*n+(i+1) % n, (q+1)*n+i) for q in range(len(prof)-1) for i in range(n)], col, ks=ks, smooth=smooth, r=r)
def es_tube(mb, pts, rad, col, n=None, k=1., smooth=True, caps=True, r=None, jit=0., seed=0):
    """Tubo lungo una spezzata, raggio fisso o per punto: rami, manici, mensole, anelli."""
    P_ = [Vector(p) for p in pts]; n = n or L3(8, 5, 4); rad = rad if isinstance(rad, (list, tuple)) else [rad]*len(P_); vs, ks = [], []; s_ = None; m = len(P_)-1
    for i, p in enumerate(P_):
        d = (P_[min(i+1, m)]-P_[max(i-1, 0)]).normalized(); s_ = (s_-d*s_.dot(d)) if s_ else d.orthogonal(); s_ = s_.normalized() if s_.length > 1e-4 else d.orthogonal().normalized(); t = d.cross(s_)
        for q in range(n): a = 2*math.pi*q/n; g = 1+jit*n3((i*1.7, q*1.3, seed), 1.); vs.append(p+(s_*math.cos(a)+t*math.sin(a))*rad[i]*g); ks.append(k*(1-jit*.9*(q % 2)))
    F = [(i*n+q, i*n+(q+1) % n, (i+1)*n+(q+1) % n, (i+1)*n+q) for i in range(m) for q in range(n)]
    if caps: F += [tuple(range(n))[::-1], tuple(m*n+q for q in range(n))]
    es_add(mb, vs, F, col, ks=ks, smooth=smooth, r=r)
def es_ring(mb, c, R_, r, col, axis='y', n=None, k=1.):
    """Anello (toro) con asse x, y o z."""
    c = Vector(c); n = n or L3(16, 10, 6); m = L3(8, 5, 3); vs, ks = [], []
    A, B, N = {'x': ((0, 1, 0), (0, 0, 1), (1, 0, 0)), 'y': ((1, 0, 0), (0, 0, 1), (0, 1, 0)), 'z': ((1, 0, 0), (0, 1, 0), (0, 0, 1))}[axis]; A, B, N = Vector(A), Vector(B), Vector(N)
    for i in range(n):
        a = 2*math.pi*i/n; d = A*math.cos(a)+B*math.sin(a)
        for j in range(m): b = 2*math.pi*j/m; vs.append(c+d*(R_+r*math.cos(b))+N*r*math.sin(b)); ks.append(k*(.85+.3*max(0, math.sin(b))))
    es_add(mb, vs, [(i*m+j, ((i+1) % n)*m+j, ((i+1) % n)*m+(j+1) % m, i*m+(j+1) % m) for i in range(n) for j in range(m)], col, ks=ks, smooth=True)
def es_dome(mb, p, r, col, d=(0, -1, 0), n=6, h=.6):
    """Borchia: cupola piccola con base su p, sporge verso d."""
    if C.lod == 2: return
    p, d = Vector(p), Vector(d).normalized(); s_ = d.orthogonal().normalized(); t = d.cross(s_)
    vs = [p+(s_*math.cos(2*math.pi*i/n)+t*math.sin(2*math.pi*i/n))*r for i in range(n)]+[p+(s_*math.cos(2*math.pi*i/n)+t*math.sin(2*math.pi*i/n))*r*.65+d*r*h*.75 for i in range(n)]+[p+d*r*h]
    es_add(mb, vs, [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]+[(n+i, n+(i+1) % n, 2*n) for i in range(n)], col, ks=[.75]*n+[1.05]*n+[1.2])
def es_poly(mb, pts, t, col, k=1., back=True):
    """Lastra estrusa: contorno antiorario (x, z) sul piano y = 0 visto da -Y, spessore t verso +Y."""
    n = len(pts); vs = [(x, 0, z) for x, z in pts]+[(x, t, z) for x, z in pts]
    F = [tuple(range(n))]+[(i, n+i, n+(i+1) % n, (i+1) % n) for i in range(n)]+([tuple(range(n, 2*n))[::-1]] if back else [])
    es_add(mb, vs, F, col, ks=[k]*n+[k*.7]*n)
def es_diamond(w, h): return [(0, -h/2), (w/2, 0), (0, h/2), (-w/2, 0)]
def es_line(mb, pts, w, y, col, k=1.):
    """Tratto piatto di larghezza w sul piano y (vista da -Y): disegni dipinti e incisi."""
    for i, ((ax, az), (bx, bz)) in enumerate(zip(pts, pts[1:])):
        yi = y-.0006*(i % 3)                                                                       # tratti che si accavallano: mai sullo stesso piano
        dx, dz = bx-ax, bz-az; l = math.hypot(dx, dz) or 1; nx, nz = -dz/l*w/2, dx/l*w/2; ex, ez = dx/l*w*.35, dz/l*w*.35
        es_add(mb, [(ax-nx-ex, yi, az-nz-ez), (bx-nx+ex, yi, bz-nz+ez), (bx+nx+ex, yi, bz+nz+ez), (ax+nx-ex, yi, az+nz-ez)], [(0, 1, 2, 3)], col, k)
def es_block(mb, R, c, size, col, rz=0., jit=.10, bev=None, r=None, k=None, rx=0., ry=0.):
    """Concio sbozzato: scatola con angoli storti e spigoli smussati (pietra, metallo, legno squadrato a mano)."""
    hs = [s/2 for s in size]; bev = bev if bev is not None else min(hs)*.28; bev = 0 if C.lod == 2 else min(bev, min(hs)*.6); r = r or R.choice(S_PAINT); k = k or R.uniform(.82, 1.08)
    M = Matrix.Translation(Vector(c)) @ Matrix.Rotation(math.radians(rz), 4, 'Z') @ Matrix.Rotation(math.radians(rx), 4, 'X') @ Matrix.Rotation(math.radians(ry), 4, 'Y')
    Q = {(a, b, d): Vector((a*hs[0], b*hs[1], d*hs[2]))+Vector([R.uniform(-1, 1)*jit*hs[i] for i in range(3)]) for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)}
    vs, ks, us, F = [], [], [], []; ids = {}
    for key, p in Q.items():
        for ax in range(3):
            if bev == 0 and ax: ids[(key, ax)] = ids[(key, 0)]; continue
            v = p.copy()
            for o in range(3):
                if o != ax and bev: v[o] -= key[o]*bev
            ids[(key, ax)] = len(vs); vs.append(M @ v); ks.append(k*(1.10 if key[2] > 0 else .80)); us.append(uv(r, .5+.45*(v.x+v.y*.6)/max(.05, hs[0]+hs[1])*1.2, .5+.45*(v.z+v.y*.4)/max(.05, hs[2]+hs[1])))
    def face(f):
        f = list(dict.fromkeys(f))
        if len(f) < 3: return
        ctr = M @ Vector(); p = [vs[i] for i in f]; n = (p[1]-p[0]).cross(p[2]-p[0])
        F.append(tuple(f) if n.dot(sum(p, Vector())/len(p)-ctr) > 0 else tuple(f[::-1]))
    for ax in range(3):
        a, b = [o for o in range(3) if o != ax]
        for s_ in (-1, 1):
            f = []
            for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1)): key = [0]*3; key[ax] = s_; key[a] = p; key[b] = q; f.append(ids[(tuple(key), ax)])
            face(f)
    if bev:
        for e in range(3):
            a, b = [o for o in range(3) if o != e]
            for p in (-1, 1):
                for q in (-1, 1):
                    k0, k1 = [0]*3, [0]*3; k0[a] = k1[a] = p; k0[b] = k1[b] = q; k0[e], k1[e] = -1, 1; k0, k1 = tuple(k0), tuple(k1); face([ids[(k0, a)], ids[(k1, a)], ids[(k1, b)], ids[(k0, b)]])
        for key in Q: face([ids[(key, 0)], ids[(key, 1)], ids[(key, 2)]])
    with tint(mb, col): mb.add(vs, F, us, ks, smooth=False)
def es_slate(mb, R, c, size, rz=0., **kw): es_block(mb, R, c, size, R.choice(ES_STONES), rz, **kw)
def es_chips(mb, R, c, size, rz=0., n=5):
    """Vernice scrostata: scaglie di legno vivo sulle facce, vicino agli spigoli."""
    if C.lod: return
    M = Matrix.Translation(Vector(c)) @ Matrix.Rotation(math.radians(rz), 4, 'Z'); hs = [s/2 for s in size]
    for _ in range(n):
        ax = R.choice((0, 1, 1, 2)); s_ = 1 if ax == 2 else -1 if R.random() < .65 else 1; a, b = [o for o in range(3) if o != ax]
        w, h = min(hs[a]*.55, R.uniform(.012, .04)), min(hs[b]*.55, R.uniform(.012, .05)); p = [0, 0, 0]; p[ax] = s_*(hs[ax]+.0022); p[a] = R.choice((-1, 1))*(hs[a]-w-.012) if R.random() < .7 else R.uniform(-hs[a]+w, hs[a]-w); p[b] = R.uniform(-1, 1)*max(0, hs[b]-h-.012)
        vs = []
        for i in range(6): t = 2*math.pi*i/6; q = list(p); q[a] += math.cos(t)*w*R.uniform(.5, 1.1); q[b] += math.sin(t)*h*R.uniform(.5, 1.1); vs.append(M @ Vector(q))
        nn = (vs[1]-vs[0]).cross(vs[2]-vs[0]); es_add(mb, vs, [tuple(range(6)) if nn.dot(vs[0]-M @ Vector()) > 0 else tuple(range(6))[::-1]], R.choice(('#A8774A', '#8A5E3C', '#C09468')), R.uniform(.8, 1.05), r=W_PAINT[2])
def es_wood(mb, R, c, size, col=ES_WOOD, long=None, rz=0., chips=0, bev=.018):
    """Trave o tavola: fibra lungo il lato maggiore."""
    long = long if long is not None else max(range(3), key=lambda i: size[i])
    with tint(mb, col): plank(mb, R, c, size, Matrix.Rotation(math.radians(rz), 4, 'Z'), long=long, bev=bev)
    if chips: es_chips(mb, R, c, size, rz, chips)
def es_red(mb, R, c, size, rz=0., chips=7, long=None): es_wood(mb, R, c, size, ES_RED, long, rz, chips, .022)
def es_beam2(mb, R, a, b, t, d, col=ES_WOOD, bev=.014):
    """Trave fra due punti, sezione t (in piano xz) per d."""
    a, b = Vector(a), Vector(b); v = b-a; q = Vector((1, 0, 0)).rotation_difference(v.normalized()).to_matrix().to_4x4()
    with tint(mb, col): plank(mb, R, (a+b)/2, (v.length, d, t), q, long=0, bev=bev)
def es_plate(mb, R, c, size, col=ES_BRONZE, rivets=(), d=(0, -1, 0), rz=0.):
    """Piastra di metallo con borchie (posizioni relative al centro)."""
    es_block(mb, R, c, size, col, rz, jit=.04, bev=min(size)*.3, r=PLASTER, k=R.uniform(.9, 1.08))
    for o in rivets: es_dome(mb, Vector(c)+Vector(o), .022, ES_BRASS, d)
def es_rope(mb, pts, r=.022): cord(mb, [Vector(p) for p in pts], r, '#C49A5C')
def es_lash(mb, c, axis, a, b, k=3, r=.022, pitch=None):
    """Legatura: k giri di corda attorno a una trave (asse x, y o z), semiassi a, b."""
    c = Vector(c); pitch = pitch or r*1.9; k = k if C.lod == 0 else max(1, k//2) if C.lod == 1 else 1
    for i in range(k):
        o = (i-(k-1)/2)*pitch; n = L3(12, 8, 5); P_ = []
        for j in range(n+1):
            t = 2*math.pi*j/n; u = math.cos(t); v = math.sin(t); q = (abs(u)**3+abs(v)**3)**(-1/3); s_ = o+pitch*.35*j/n
            P_.append(c+Vector({'x': (s_, u*q*a, v*q*b), 'y': (u*q*a, s_, v*q*b), 'z': (u*q*a, v*q*b, s_)}[axis]))
        es_rope(mb, P_, r)
def es_knot(mb, p, r=.04, col='#C49A5C'):
    es_tube(mb, [Vector(p)+Vector((0, 0, q*r)) for q in (-1, -.6, 0, .6, 1)], [r*.4, r, r*1.1, r, r*.4], col, L3(7, 5, 4), jit=.15)
def es_moss(mb, R, p, s, col=ES_MOSS):
    if C.lod < 2 or s > .12: cushion(mb, R, Vector(p), s, col)
def es_snow(mb, R, p, s):
    n, sd = L3(9, 6, 4), R.uniform(0, 99); p = Vector(p)
    if C.lod == 2 and s < .12: return
    vs = [p+Vector((0, 0, s*.26))]
    for q, h, m in ((.55, .20, 1), (1., .0, 1)):
        for i in range(n): a = 2*math.pi*i/n; k = s*q*(1+.55*n3((math.cos(a)*1.4, math.sin(a)*1.4, sd), 1.)); vs.append(p+Vector((math.cos(a)*k*1.2, math.sin(a)*k*.85, s*h)))
    es_add(mb, vs, [(0, 1+i, 1+(i+1) % n) for i in range(n)]+[(1+i, 1+n+i, 1+n+(i+1) % n, 1+(i+1) % n) for i in range(n)], ES_SNOW, 1.2, smooth=True)
def es_grass(mb, R, pts, s=.7):
    for x, y in pts:
        for _ in range(L3(9, 4, 2)): blade(mb, R, (x+R.gauss(0, .05), y+R.gauss(0, .05), -.02), R.uniform(.12, .30)*s, L3(.025, .045, .07), R.uniform(.3, .8), R.uniform(0, 6.28), R.choice((0, 1, 3)), .6)
def es_anchor(mb, R, p=(0, 0, 0)):
    """Un filo d'erba minuscolo, nascosto: la superficie dell'erba deve esistere ed essere la prima (vedi build.py)."""
    blade(mb, R, p, .012, .008, .1, 0, 0)
def es_cloth(mb, R, pts, w, col, top=None, tail=True, stripes=None, sway=.035, m=None, across=None, phase=None):
    """Nastro di stoffa lungo la spezzata pts (dall'attacco al capo libero). Due falde di colore per striscia, coda a rondine."""
    P_ = [Vector(p) for p in pts]; D = [0.]; [D.append(D[-1]+(b-a).length) for a, b in zip(P_, P_[1:])]; L = D[-1]; m = m or max(3, int(L/L3(.11, .22, .45))); top = P_[0].z if top is None else top
    ph = R.uniform(0, 6.28) if phase is None else phase; rows = []
    for i in range(m+1):
        s_ = L*i/m; j = 0
        while j < len(D)-2 and s_ > D[j+1]: j += 1
        p = P_[j].lerp(P_[j+1], (s_-D[j])/max(1e-6, D[j+1]-D[j])); d = (P_[j+1]-P_[j]).normalized(); a = Vector(across) if across else d.cross(Vector((0, -1, 0)))
        a = a.normalized() if a.length > .2 else Vector((1, 0, 0)); nrm = d.cross(a).normalized(); t = i/m
        p = p+nrm*sway*math.sin(s_*9+ph)*min(1, t*3); a = (a+nrm*.55*math.sin(s_*6+ph*1.7)*t).normalized(); q = w*(1-.12*math.sin(s_*7+ph))
        rows.append([p-a*q/2, p+nrm*q*.10*math.sin(ph+s_*5), p+a*q/2])
    if tail: rows[-1][1] = rows[-1][1].lerp(rows[-2][1], .9)
    o = getattr(mb, 't', None); mb.t = None
    for i in range(m):
        c = hx(stripes[int(i*len(stripes)/m) % len(stripes)] if stripes else col)
        for j in range(2):
            vs = [rows[i][j], rows[i][j+1], rows[i+1][j+1], rows[i+1][j]]; k = (.95, 1.05)[j]*(.97+.07*math.sin(i*.8+ph))
            us = [(.125+(q-1)*.02, max(0, min(1, (top-v.z)/2))) for q, v in zip((j, j+1, j+1, j), vs)]
            mb.add(vs, [(0, 1, 2, 3)], us, [tuple(min(1, z*k) for z in c)]*4, mat=3, smooth=False)
    mb.t = o
def es_tassel(mb, R, p, L=.28, r=.05, col='#C0381E'):
    """Nappa: nodo, collarino e gonna di fili."""
    p = Vector(p); n = L3(14, 8, 5)
    es_tube(mb, [p+Vector((0, 0, q)) for q in (.02, 0, -r*.9, -r*1.6, -r*1.9)], [r*.25, r*.55, r*.75, r*.5, r*.42], col, L3(8, 6, 4))
    es_tube(mb, [p+Vector((0, 0, -r*1.9)), p+Vector((0, 0, -r*2.25))], r*.55, ES_BRASS, L3(8, 6, 4))
    vs, ks = [], []
    for z, q in ((-r*2.2, .50), (-r*2.2-L*.45, .80), (-r*2.2-L, .95)):
        for i in range(n): a = 2*math.pi*i/n; g = 1 if i % 2 else .72; vs.append(p+Vector((math.cos(a)*r*q*g, math.sin(a)*r*q*g, z-(.02*(i % 3) if q > .9 else 0)))); ks.append(1.05 if i % 2 else .7)
    es_add(mb, vs, [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(2) for i in range(n)], col, ks=ks)
def es_flame(mb, R, c, h, w, n=5):
    """Lingue di fuoco: fiamme affusolate, cella accesa dell'atlante."""
    c = Vector(c); o = getattr(mb, 't', None); mb.t = None
    for i in range(1 if C.lod == 2 else n if C.lod == 0 else 3):
        a = 2.4*i; q = 0 if i == 0 else w*.55; hh = h*(1 if i == 0 else R.uniform(.45, .72)); ww = w*(.55 if i == 0 else .32); b = c+Vector((math.cos(a)*q, math.sin(a)*q, 0)); ph = R.uniform(0, 6.28); m = L3(10, 5, 3); k = L3(8, 6, 4); vs, us, cs = [], [], []
        for j in range(m+1):
            t = j/m; rr = ww*max(.02, math.sin(math.pi*min(.97, .16+t*.84))**.9)*(1-t*.35); off = Vector((math.sin(t*5+ph)*ww*.7*t, math.cos(t*4+ph)*ww*.5*t, hh*t))
            for l in range(k): an = 2*math.pi*l/k; vs.append(b+off+Vector((math.cos(an)*rr, math.sin(an)*rr, 0))); us.append(uv(LITC, 1-.8*t, .5)); cs.append(tuple(lerp(x, y, t**.8) for x, y in zip((1., .80, .32), (1., .22, .04))))
        mb.add(vs, [(j*k+l, j*k+(l+1) % k, (j+1)*k+(l+1) % k, (j+1)*k+l) for j in range(m) for l in range(k)], us, cs)
    mb.t = o
def es_glow(mb, vs, fs, us_, cs):
    """Facce accese: us_ = posizione 0 brace .. 1 fiamma per vertice."""
    o = getattr(mb, 't', None); mb.t = None; mb.add(vs, fs, [uv(LITC, u, .5) for u in us_], cs, smooth=False); mb.t = o
def es_stone_foot(mb, R, x, y, w, d, h=.42):
    """Zoccolo di blocchi di ardesia a due corsi attorno a un palo."""
    for dx in (-.25, .25):
        for dy in (-.25, .25): es_slate(mb, R, (x+dx*w, y+dy*d, h*.27), (w*.54, d*.54, h*.56), R.uniform(-8, 8))
    for i, (dx, dy) in enumerate(((-.24, -.05), (.24, .06), (.0, -.25), (.02, .25))):
        es_slate(mb, R, (x+dx*w, y+dy*d, h*.74), (w*.42, d*.42, h*.46), R.uniform(-14, 14))
    [es_moss(mb, R, (x+R.uniform(-.5, .5)*w, y-d*.48+R.uniform(0, .1)*d, R.uniform(.02, h*.5)), R.uniform(.03, .07)) for _ in range(L3(5, 3, 0))]
    es_grass(mb, R, [(x-w*.58, y-d*.3), (x+w*.55, y-d*.45), (x+w*.5, y+d*.4)], .7)
def es_bar(mb, a, b, t, d, col, k=1.):
    """Listello leggero a sezione rettangolare fra due punti (12 triangoli), per grate e costole."""
    a, b = Vector(a), Vector(b); x = (b-a).normalized(); y = Vector((0, 1, 0)) if abs(x.y) < .9 else Vector((1, 0, 0)); z = x.cross(y).normalized(); y = z.cross(x)
    vs = [p+z*sz*t/2+y*sy*d/2 for p in (a, b) for sy, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    es_add(mb, vs, [(0, 3, 2, 1), (4, 5, 6, 7)]+[(i, (i+1) % 4, 4+(i+1) % 4, 4+i) for i in range(4)], col, k, r=W_PAINT[1])
# ---------- tavola 146
def es_slate_roof(mb, R, z0, z1, r0, r1, n=6, rows=5, per=3, ridge=True, snow=True):
    """Tetto a n falde concave di lastre d'ardesia, con costoloni rialzati in punta, teste di giada e fascette di bronzo."""
    ang = lambda i: 2*math.pi*(i+.5)/n+math.pi/2-math.pi/n
    prof = lambda v: (lerp(r0, r1, v**.72), lerp(z0, z1, v**1.45))                                    # v: 0 gronda, 1 colmo
    def pt(i, u, v, lift=0.):
        r, z = prof(v); a, b = ang(i), ang(i+1); p = Vector((math.cos(a), math.sin(a), 0)).lerp(Vector((math.cos(b), math.sin(b), 0)), u)*r
        return p+Vector((0, 0, z+.16*abs(2*u-1)**3*(1-v)**2+lift))
    for i in range(n):
        nr = L3(rows, rows-1, 2)
        es_add(mb, [pt(i, u, v, -.075) for v in (0, .35, .7, 1) for u in (0, .5, 1)], [(j*3+k, (j+1)*3+k, (j+1)*3+k+1, j*3+k+1) for j in range(3) for k in range(2)], '#3A4252', .8)
        for row in range(nr):
            v0, v1 = row/nr, min(1, (row+1.22)/nr); np_ = max(1, per-row*per//(nr+1)) if C.lod < 2 else 1; off = (row % 2)*.5
            cuts = [0]+[(j+off)/np_ for j in range(np_+1) if 0 < (j+off)/np_ < 1]+[1]
            for u0, u1 in zip(cuts, cuts[1:]):
                g = .006/max(.2, prof(v0)[0]); col = R.choice(ES_STONES); k = R.uniform(.72, .95)
                top = [pt(i, u0+g, v0, .035+R.uniform(-.006, .012)), pt(i, u1-g, v0, .035+R.uniform(-.006, .012)), pt(i, u1-g, v1, .002), pt(i, u0+g, v1, .002)]
                low = [p-Vector((0, 0, .05 if j < 2 else .02)) for j, p in enumerate(top)]
                es_add(mb, top+low, [(0, 1, 2, 3), (4, 5, 1, 0), (5, 6, 2, 1), (7, 4, 0, 3)]+([(7, 6, 5, 4)] if row == 0 else []), col, ks=[k*1.1, k*1.1, k*.9, k*.9]+[k*.55]*4, r=R.choice(S_PAINT))
                if snow and C.lod < 2 and R.random() < .10: es_snow(mb, R, pt(i, (u0+u1)/2, v0+.3/nr, .045), R.uniform(.06, .13)*r0/1.4)
    if not ridge: return
    for i in range(n):
        a = ang(i); d = Vector((math.cos(a), math.sin(a), 0)); m = L3(6, 4, 3)
        P_ = [pt(i, 0, 1-j/m, .045) for j in range(m+1)]; tip = P_[-1]+d*r0*.10+Vector((0, 0, r0*.09)); P_.append(tip)
        rr = r0*.052
        for j, (p, q) in enumerate(zip(P_, P_[1:])):
            v = q-p; mid = (p+q)/2; es_block(mb, R, mid, (v.length*1.12, rr*2.1, rr*1.7), ES_STONES[j % 3], math.degrees(a), jit=.07, ry=-math.degrees(math.atan2(v.z, math.hypot(v.x, v.y))), r=S_PAINT[0], k=1., bev=0)
        e = tip+d*r0*.045+Vector((0, 0, r0*.035))
        es_block(mb, R, e, (rr*1.8, rr*2.3, rr*2.0), ES_JADE, math.degrees(a), ry=-38, r=PLASTER, k=.95)
        es_block(mb, R, tip-d*r0*.03-Vector((0, 0, r0*.02)), (rr*.8, rr*2.5, rr*2.2), ES_BRASS, math.degrees(a), ry=-35, r=PLASTER, k=.9)
        es_block(mb, R, pt(i, 0, .72, .065), (rr*1.0, rr*2.6, rr*2.1), ES_BRONZE, math.degrees(a), ry=-30, r=PLASTER, k=1.)
        if snow: es_snow(mb, R, pt(i, 0, .35, .10), r0*.07)
def mountain_slate_lantern(R):
    """Lanterna-santuario esagonale: basamento a gradoni d'ardesia, gabbia rossa accesa con losanghe di giada, tetto a sei falde, pomo ad anello."""
    mb = MB(); hexa = [math.radians(60*i-90) for i in range(6)]                                    # normali delle facce: la prima guarda -Y
    for zc, ro, h, num, dp in ((.17, 1.58, .36, 3, .48), (.50, 1.30, .32, 2, .44), (.84, 1.06, .38, 2, .42), (1.16, .92, .24, 1, .40)):
        for i, a in enumerate(hexa):
            side = 2*ro*math.tan(math.pi/6); k = num if C.lod < 2 else 1
            for j in range(k):
                t = (j+.5)/k-.5; rr = ro-dp/2+R.uniform(-.03, .03); p = Vector((math.cos(a)*rr-math.sin(a)*side*t, math.sin(a)*rr+math.cos(a)*side*t, zc+R.uniform(-.015, .015)))
                es_slate(mb, R, p, (dp, side/k*(.99 if num == 1 else .95), h), math.degrees(a), jit=.07, bev=.05 if j or num == 1 else .045)
        es_rev(mb, ((ro-dp*.8, zc-h/2, .4), (ro-dp*.8, zc+h*.45, .6), (0, zc+h*.46, .6)), 6, '#454E60', math.radians(-0))
    for _ in range(L3(18, 10, 4)):
        a = R.uniform(0, 6.28); lv = R.choice(((1.45, .36), (1.45, .36), (1.18, .66), (.97, 1.03)))
        (es_snow if R.random() < .35 else es_moss)(mb, R, (math.cos(a)*lv[0], math.sin(a)*lv[0], lv[1]-.01), R.uniform(.07, .16))
    z0, z1 = 1.28, 2.52; ap = .66; hw = ap*math.tan(math.pi/6)
    es_rev(mb, ((ap+.14, z0, .75), (ap+.16, z0+.05, 1.0), (ap+.16, z0+.15, 1.05), (ap+.07, z0+.18, .8), (0, z0+.18, .8)), 6, ES_RED)
    for i, a in enumerate(hexa):
        with put(mb, 0, 0, 0, math.degrees(a)+90):                                                 # in locale la faccia guarda -Y
            yy = -ap; w = hw*2-.06; zb, zt = z0+.18, z1-.02; cz = (zb+zt)/2
            vs = [(x, yy+.05, z) for z in (zb, cz, zt) for x in (-hw, 0, hw)]
            es_glow(mb, vs, [(j*3+k, j*3+k+1, (j+1)*3+k+1, (j+1)*3+k) for j in range(2) for k in range(2)], [.30, .55, .30, .60, 1., .60, .30, .55, .30], [(1., .62, .30)]*4+[(1., .90, .62)]+[(1., .62, .30)]*4)
            es_wood(mb, R, (-hw+.02, yy-.02, cz), (.11, .12, zt-zb), ES_RED, 2, chips=3); es_wood(mb, R, (hw-.02, yy-.02, cz), (.11, .12, zt-zb), ES_RED, 2)
            for z, t in ((zb+.04, .09), (zt-.04, .09)): es_wood(mb, R, (0, yy-.015, z), (w, .10, t), ES_RED, 0, chips=1)
            if C.lod < 2:
                for x in (-.20, .20): es_bar(mb, (x, yy-.005, zb+.08), (x, yy-.005, zt-.08), .036, .05, ES_RED)
                for z in (zb+.20, zt-.20): es_bar(mb, (-w/2+.03, yy-.012, z), (w/2-.03, yy-.012, z), .036, .05, ES_RED, .92)
                for sg in (-1, 1):
                    for q in (-1, 1): es_bar(mb, (sg*.05, yy-.02, cz+q*.33), (sg*.30, yy-.02, cz+q*.08), .034, .04, ES_RED, 1.05)
            with put(mb, 0, yy-.075, cz):
                es_poly(mb, es_diamond(.46, .56), .05, ES_RED);
                with put(mb, 0, -.012, 0): es_poly(mb, es_diamond(.34, .42), .02, ES_JADE, back=False)
                with put(mb, 0, -.022, 0): es_poly(mb, es_diamond(.16, .20), .012, '#5CC49A', back=False); es_line(mb, es_diamond(.26, .32)+[(0, -.16)], .016, -.002, '#2E6E52')
            for x in (-hw+.07, hw-.07):
                for z in (zb+.05, zt-.05): es_block(mb, R, (x, yy-.09, z), (.14, .03, .12), ES_BRONZE, jit=.04, bev=0, r=PLASTER); es_dome(mb, (x, yy-.105, z), .026, ES_BRASS, n=5)
    for i in range(6):
        a = hexa[i]+math.pi/6; rr = ap/math.cos(math.pi/6)
        es_block(mb, R, (math.cos(a)*rr, math.sin(a)*rr, (z0+z1)/2), (.13, .13, z1-z0-.2), ES_RED, math.degrees(a), jit=.02, r=W_PAINT[1], k=.95)
    es_rev(mb, ((ap+.04, z1-.02, .6), (ap+.20, z1+.02, .85), (ap+.20, z1+.10, 1.0), (ap+.10, z1+.11, .7)), 6, ES_RED)
    for i, a in enumerate(hexa):                                                                   # mensole sotto la gronda
        for j in range(L3(5, 3, 0)):
            t = (j+.5)/5-.5; rr = ap+.24; side = 2*rr*math.tan(math.pi/6)
            es_block(mb, R, (math.cos(a)*rr-math.sin(a)*side*t, math.sin(a)*rr+math.cos(a)*side*t, z1+.155), (.22, .11, .10), ES_RED if j % 2 else ES_DARK, math.degrees(a), r=W_PAINT[2], k=.95, bev=0)
        av = a+math.pi/6; es_plate(mb, R, (math.cos(av)*(ap+.30)/math.cos(math.pi/6), math.sin(av)*(ap+.30)/math.cos(math.pi/6), z1+.13), (.13, .15, .20), rz=math.degrees(av))
    es_rev(mb, ((ap+.06, z1+.10, .5), (ap+.30, z1+.21, .6), (ap+.34, z1+.26, .5), (0, z1+.30, .5)), 6, ES_DARK)
    es_slate_roof(mb, R, z1+.30, z1+.92, 1.62, .66, rows=4)
    es_rev(mb, ((.70, z1+.86, .7), (.72, z1+.92, 1.0), (.60, z1+.97, .9), (0, z1+.97, .9)), 6, '#4C566A')
    es_slate_roof(mb, R, z1+.98, z1+1.36, .74, .24, rows=3, per=2, snow=True)
    zt = z1+1.36
    es_rev(mb, ((.30, zt-.03, .7), (.30, zt+.07, 1.), (.20, zt+.10, .8), (.15, zt+.17, 1.1), (.19, zt+.22, 1.), (.09, zt+.27, .8), (0, zt+.27, .8)), L3(8, 8, 6), ES_BRONZE)
    es_dome(mb, (0, 0, zt+.25), .115, ES_JADE, (0, 0, 1), L3(12, 8, 6), 1.5); es_ring(mb, (0, 0, zt+.55), .17, .042, ES_BRONZE, 'y'); es_rev(mb, ((0, zt+.70, 1.), (.07, zt+.75, 1.2), (.0, zt+.85, 1.2)), 4, ES_BRASS)
    es_grass(mb, R, [(math.cos(a)*1.66, math.sin(a)*1.66) for a in (-.4, -2.2, -2.9, .9, 2.3, 4.0)], 1.0)
    return mb, [((-1.5, -1.45, -.2), (1.5, 1.45, .36)), ((-1.2, -1.15, .36), (1.2, 1.15, .68)), ((-.95, -.92, .68), (.95, .92, 1.28)), ((-.78, -.76, 1.28), (.78, .76, 2.8))]
def es_paper_lantern(mb, R, p, r, style):
    """Lanterna tonda di carta a costole con le montagne dipinte, ghiere di bronzo, gancio e nappa. p = occhiello in alto."""
    p = Vector(p); rz = r*.95; c = p+Vector((0, 0, -rz-r*.26)); n = L3(28, 14, 8); m = L3(16, 8, 5); vs, us, cs = [], [], []
    for j in range(m+1):
        t = lerp(-1.20, 1.20, j/m); rib = 1-(.018 if j % 2 and C.lod == 0 else 0)
        for i in range(n):
            a = 2*math.pi*i/n; vs.append(c+Vector((math.cos(a)*math.cos(t)*r*rib, math.sin(a)*math.cos(t)*r*rib, math.sin(t)*rz))); q = math.cos(t)
            us.append(.30+.52*q*q-(.10 if j % 2 else 0)); cs.append((1., .93, .74) if j % 2 == 0 else (.92, .82, .62))
    es_glow(mb, vs, [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(m) for i in range(n)], us, cs)
    on = lambda a, t, k=1.012: c+Vector((math.cos(a)*math.cos(t)*r*k, math.sin(a)*math.cos(t)*r*k, math.sin(t)*rz))
    def stroke(P_, w, col, k=1.012):                                                               # P_ in (azimut, latitudine)
        for (a0, t0), (a1, t1) in zip(P_, P_[1:]):
            s_ = max(1, int(abs(a1-a0)/L3(.12, .24, .5))+int(abs(t1-t0)/.3))
            for q in range(s_):
                e, f = q/s_, (q+1)/s_; A0, T0, A1, T1 = lerp(a0, a1, e), lerp(t0, t1, e), lerp(a0, a1, f), lerp(t0, t1, f)
                es_add(mb, [on(A0, T0-w/2, k), on(A1, T1-w/2, k), on(A1, T1+w/2, k), on(A0, T0+w/2, k)], [(0, 1, 2, 3)], col, .95)
    teal, ver = '#1C7A4C', '#B82E10'
    if C.lod < 2:
        for t, col in ((-.54, teal), (-.68, ver)): stroke([(2*math.pi*i/4, t) for i in range(5)], .065, col, 1.016)
    reps = 3
    for q in range(reps):
        a = -math.pi/2+2*math.pi*q/reps-.95+style*.13
        peaks = ((0, -.34), (.34, .24), (.55, -.02), (.90, .56), (1.30, -.06), (1.50, .14), (1.90, -.34))
        stroke([(a+x, y-.05*(style % 2)) for x, y in peaks], .19, teal)
        if C.lod < 2:
            stroke([(a+x, y) for x, y in ((.58, -.30), (.90, .18), (1.22, -.30))], .12, teal, 1.02)
            stroke([(a+x, y) for x, y in ((.12, -.40), (.34, -.08), (.56, -.40))], .13, ver, 1.024)
            stroke([(a+x, y) for x, y in ((1.34, -.40), (1.55, -.14), (1.76, -.40))], .13, ver, 1.024)
            stroke([(a+x, y) for x, y in ((.72, -.40), (.90, -.14), (1.08, -.40))], .10, ver, 1.028)
    top = c.z+rz*math.sin(1.20); bot = c.z-rz*math.sin(1.20); rc = r*math.cos(1.20)
    with put(mb, c.x, c.y, 0):
        es_rev(mb, ((rc*1.18, top-.01, .7), (rc*1.22, top+r*.14, 1.05), (rc*.8, top+r*.18, .9), (0, top+r*.19, .9)), L3(14, 8, 6), ES_BRONZE, smooth=False)
        es_rev(mb, ((0, bot-r*.16, .6), (rc*.9, bot-r*.15, .7), (rc*1.18, bot-r*.10, 1.05), (rc*1.14, bot+.01, .8)), L3(14, 8, 6), ES_BRONZE)
    es_ring(mb, p+Vector((0, 0, -r*.06)), r*.10, r*.028, ES_BRONZE, 'y', L3(10, 8, 6))
    es_tassel(mb, R, (c.x, c.y, bot-r*.16), r*.70, r*.13)
def mountain_lantern_garland(R):
    """Ghirlanda di quattro lanterne di carta di taglie diverse su corda, campata di 5 m. Origine = mezzeria, quota degli appoggi."""
    mb = MB(); z = lambda x: -.62*(1-(x/2.6)**2)+.10*x/2.6
    es_rope(mb, [(x, 0, z(x)) for x in (lerp(-2.6, 2.6, i/L3(30, 14, 7)) for i in range(L3(30, 14, 7)+1))], .030)
    for x, r, drop, st in ((-1.85, .24, .05, 1), (-.72, .46, .14, 0), (.80, .38, .44, 3), (1.90, .19, .08, 2)):
        a = Vector((x, 0, z(x))); b = a+Vector((0, 0, -drop))
        es_lash(mb, a, 'x', .045, .045, 2, .016); es_rope(mb, [a, b+Vector((0, 0, -.02))], .020); es_knot(mb, b+Vector((0, 0, .0)), .035)
        es_paper_lantern(mb, R, b+Vector((0, 0, -.02)), r, st)
    for sg in (-1, 1): es_knot(mb, (sg*2.6, 0, z(sg*2.6)), .05)
    es_anchor(mb, R, (-2.6, 0, z(-2.6)))
    return mb, []
def mountain_hanging_lantern(R):
    """Lanterna pensile di bronzo: catena, cordone rosso, tettuccio esagonale a punte rialzate, pannelli di giada con vette e nappa. Origine = aggancio."""
    mb = MB()
    for i in range(L3(7, 4, 3)): es_ring(mb, (0, 0, -.045-i*L3(.075, .13, .175)), .045, .013, '#5A4A34', 'x' if i % 2 else 'y', L3(10, 8, 6))
    z = -.56
    with put(mb, 0, -.02, z):
        es_poly(mb, [(math.cos(a)*(.10 if i % 2 else .075), math.sin(a)*(.10 if i % 2 else .075)) for i, a in ((i, i*math.pi/6) for i in range(12))], .05, ES_BRONZE); es_dome(mb, (0, 0, 0), .04, ES_BRASS)
    es_tube(mb, [(0, 0, z-.08), (0, 0, z-.40)], .032, '#B5341E', L3(8, 6, 4), jit=.25)
    for q in (z-.09, z-.39): es_ring(mb, (0, 0, q), .034, .016, ES_BRASS, 'z', L3(10, 8, 6))
    es_ring(mb, (0, 0, z-.50), .085, .022, ES_BRONZE, 'y')
    z = z-.60
    es_rev(mb, ((0, z, 1.2), (.075, z-.05, 1.), (.045, z-.10, .8), (.12, z-.14, 1.), (.10, z-.17, .8)), L3(8, 8, 6), ES_BRONZE)
    n = 6; hexa = [math.radians(60*i-90) for i in range(n)]
    zr0, zr1 = z-.44, z-.16
    es_rev(mb, ((.54, zr0, .75), (.54, zr0+.035, 1.15), (.34, zr0+.12, .8), (.20, zr0+.22, 1.), (.10, zr1+.01, .9)), 6, ES_BRONZE)
    es_rev(mb, ((0, zr0+.005, .5), (.54, zr0, .5)), 6, '#4A3620')
    for i, a in enumerate(hexa):
        a += math.pi/6; d = Vector((math.cos(a), math.sin(a), 0))
        es_tube(mb, [d*.11+Vector((0, 0, zr1+.01)), d*.23+Vector((0, 0, zr0+.20)), d*.38+Vector((0, 0, zr0+.10)), d*.53+Vector((0, 0, zr0+.035)), d*.59+Vector((0, 0, zr0+.08)), d*.60+Vector((0, 0, zr0+.13))], [.022, .024, .026, .030, .024, .012], ES_BRASS, L3(6, 5, 3))
        es_snow(mb, R, d*.31+Vector((0, 0, zr0+.15)), .065)
    es_rev(mb, ((.40, zr0-.07, .6), (.44, zr0-.04, 1.1), (.40, zr0, .7)), 6, ES_BRASS)
    z0, z1 = zr0-.82, zr0-.07; ap = .30; hw = ap*math.tan(math.pi/6)
    for i, a in enumerate(hexa):
        with put(mb, 0, 0, 0, math.degrees(a)+90):
            y = -ap; lit = i % 3 == 0; w = hw-.025; zs = z1-.19
            arch = [(-w, z0+.06), (w, z0+.06)]+[(w*math.cos(math.pi*j/6), zs+w*math.sin(math.pi*j/6)) for j in range(7)]
            if lit:
                es_glow(mb, [(x, y+.01, q) for x, q in arch], [tuple(range(len(arch)))], [.9 if q < z0+.3 else .4 for x, q in arch], [(1., .78, .42) if q < z0+.3 else (1., .5, .22) for x, q in arch])
                es_flame(mb, R, (0, y+.0, z0+.09), .36, .11, 1)
            else:
                es_add(mb, [(x, y+.01, q) for x, q in arch], [tuple(range(len(arch)))], '#B9D9C2', 1.05)
                for q, (col, pk, hh, x0, dy) in enumerate((('#3C9478', (-.04, .34), 0, w, -.002), ('#256652', (.06, .22), 0, w*.95, -.005))):
                    es_add(mb, [(-x0, y+.01+dy, z0+.07), (x0, y+.01+dy, z0+.07), (pk[0], y+.01+dy, z0+pk[1]+.10)], [(0, 1, 2)], col, 1.)
                es_add(mb, [(-.095, y+.001, z0+.34), (-.04, y+.001, z0+.445), (.012, y+.001, z0+.35), (-.04, y+.001, z0+.375)], [(0, 3, 1), (3, 2, 1)], '#E6EEE4', 1.1)
            es_line(mb, arch[1:]+[arch[1]], .030, y-.012, ES_BRASS)
            es_line(mb, [(-hw, z0), (-hw, z1), (hw, z1), (hw, z0), (-hw, z0)], .034, y-.022, ES_BRONZE)
    for i, a in enumerate(hexa):
        a += math.pi/6; d = Vector((math.cos(a), math.sin(a), 0)); R0 = ap/math.cos(math.pi/6)
        es_tube(mb, [d*R0+Vector((0, 0, z0)), d*R0+Vector((0, 0, z1))], .030, ES_BRONZE, L3(6, 5, 3))
        if i in (1, 4): es_tube(mb, [d*(R0+.02)+Vector((0, 0, z1-.02)), d*(R0+.11)+Vector((0, 0, z1-.10)), d*(R0+.135)+Vector((0, 0, z1-.36)), d*(R0+.10)+Vector((0, 0, z0+.18)), d*(R0+.02)+Vector((0, 0, z0+.07))], .022, ES_BRASS, L3(6, 4, 3))
        es_tube(mb, [d*(R0+.0)+Vector((0, 0, z0-.05)), d*(R0+.13)+Vector((0, 0, z0-.11)), d*(R0+.14)+Vector((0, 0, z0-.22)), d*(R0+.21)+Vector((0, 0, z0-.20))], [.035, .030, .026, .016], ES_BRONZE, L3(6, 4, 3))
        es_dome(mb, d*(R0+.035)+Vector((0, 0, z1-.02)), .030, ES_BRASS, d); es_dome(mb, d*(R0+.03)+Vector((0, 0, z0+.02)), .030, ES_BRASS, d)
    es_rev(mb, ((.40, z1, .6), (.43, z1+.03, 1.1), (.37, z1+.05, .8)), 6, ES_BRASS)
    es_rev(mb, ((.38, z0+.01, .9), (.45, z0-.03, 1.1), (.42, z0-.09, .8), (.26, z0-.13, 1.), (.16, z0-.22, .7), (.07, z0-.25, 1.), (0, z0-.26, .8)), 6, ES_BRONZE)
    es_snow(mb, R, (0, -.36, z0-.02), .07)
    es_tube(mb, [(0, 0, z0-.25), (0, 0, z0-.36)], .012, '#B5341E', 5); es_dome(mb, (0, 0, z0-.40), .05, ES_JADE, (0, 0, 1), L3(10, 8, 6), 1.); es_dome(mb, (0, 0, z0-.40), .05, ES_JADE, (0, 0, -1), L3(10, 8, 6), 1.)
    es_tassel(mb, R, (0, 0, z0-.44), .42, .075); es_anchor(mb, R, (0, 0, -.02))
    return mb, []
def mountain_coal_brazier(R):
    """Braciere largo: vasca dipinta con vette di giada e bordo rosso, anelli di bronzo, telaio a quattro gambe, carboni accesi."""
    mb = MB(); n = L3(32, 20, 10); zr = 1.02
    es_rev(mb, ((0, .46, .5), (.52, .47, .6), (.66, .56, .85), (.75, .72, 1.), (.78, .93, 1.05)), n, '#3A4258')
    es_rev(mb, ((.79, .91, .8), (.86, .94, 1.0), (.865, zr, 1.15), (.82, zr+.035, 1.), (.73, zr+.02, .8), (.70, zr-.06, .5)), n, ES_RED)
    es_rev(mb, ((.70, zr-.06, .35), (.60, zr-.13, .25), (0, zr-.14, .25)), n, '#241E1C')
    es_rev(mb, ((.70, .60, .8), (.715, .625, 1.), (.70, .65, .8)), n, ES_BRONZE); es_rev(mb, ((.773, .88, .8), (.80, .905, 1.1), (.785, .93, .9)), n, ES_BRONZE)
    prof = lambda z: lerp(.66, .75, (z-.56)/.16) if z < .72 else lerp(.75, .78, (z-.72)/.21)
    def on(a, z, k=.012): r = prof(z)+k; return Vector((math.cos(a)*r, math.sin(a)*r, z))
    def paint(pts, col, k, val=1.):                                                               # pts in (azimut, quota): poligono sulla vasca
        vs = [on(a, z, k) for a, z in pts]; es_add(mb, vs, [tuple(range(len(vs)))], col, val)
    for i in range(6):
        a = -math.pi/2+i*math.pi/3
        paint([(a-.42, .66), (a+.42, .66), (a+.42, .74), (a+.20, .83), (a+.06, .77), (a-.10, .89), (a-.30, .75), (a-.42, .72)], '#4C9C82', .012)
        if C.lod < 2:
            paint([(a-.18, .84), (a-.10, .89), (a-.02, .83), (a-.10, .845)], '#E4ECE0', .018); paint([(a+.13, .80), (a+.20, .83), (a+.27, .785), (a+.20, .80)], '#E4ECE0', .018)
        P_ = [(a-.50, .86), (a-.36, .86), (a-.20, .72), (a-.08, .66)]
        for s_ in (1, -1):
            Q = [(a+(q[0]-a)*s_, q[1]) for q in P_]
            es_tube(mb, [on(a0, z0, .016) for a0, z0 in Q], .022, ES_RED, L3(6, 4, 3))
    for a in (math.pi*.0, math.pi):
        p = on(a, .86, .03); es_block(mb, R, p, (.07, .14, .14), ES_BRONZE, math.degrees(a), r=PLASTER)
        es_ring(mb, on(a, .72, .075), .13, .028, ES_BRONZE, 'x')
    for i in range(L3(12, 8, 0)): a = 2*math.pi*(i+.5)/12; es_dome(mb, (math.cos(a)*.865, math.sin(a)*.865, .975), .025, ES_BRASS, (math.cos(a), math.sin(a), 0))
    legs = [(sx*.56, sy*.56) for sx in (-1, 1) for sy in (-1, 1)]
    for x, y in legs:
        es_beam2(mb, R, (x*1.06, y*1.06, 0), (x*.98, y*.98, .70), .14, .14, ES_DARK)
        es_plate(mb, R, (x*1.06, y*1.06, .07), (.18, .18, .15), rivets=((0, -.095, 0),)); es_plate(mb, R, (x*1.0, y*1.0, .63), (.19, .19, .17), rivets=((0, -.10, 0),))
    for i, j in ((0, 1), (2, 3), (0, 2), (1, 3)):
        a, b = legs[i], legs[j]; es_beam2(mb, R, (a[0]*1.02, a[1]*1.02, .27), (b[0]*1.02, b[1]*1.02, .27), .09, .08, ES_DARK); es_beam2(mb, R, (a[0]*.98, a[1]*.98, .50), (b[0]*.98, b[1]*.98, .50), .08, .07, ES_DARK)
    for i in range(L3(52, 26, 10)):
        a, q = R.uniform(0, 6.28), math.sqrt(R.random())*.62; h = (.62-q)*.34
        es_block(mb, R, (math.cos(a)*q, math.sin(a)*q, zr-.08+h*R.uniform(.5, 1.)), (R.uniform(.12, .24), R.uniform(.08, .13), R.uniform(.07, .12)), R.choice(('#2A2426', '#342C2E', '#1E1A1C')), R.uniform(0, 180), jit=.25, rx=R.uniform(-30, 30), ry=R.uniform(-30, 30), k=.9)
    for i in range(L3(46, 22, 8)):                                                                # tizzoni accesi fra i carboni
        a, q = R.uniform(0, 6.28), math.sqrt(R.random())*.62; c = Vector((math.cos(a)*q, math.sin(a)*q, zr-.06+(.62-q)*.22)); s_ = R.uniform(.03, .065)
        vs = [c+Vector((s_, 0, 0)), c+Vector((0, s_*.7, 0)), c+Vector((-s_, 0, 0)), c+Vector((0, -s_*.7, 0)), c+Vector((0, 0, s_*.7))]
        es_glow(mb, vs, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], [R.uniform(.1, .9)]*5, [(1., R.uniform(.3, .55), .12)]*4+[(1., .75, .3)])
    for x, y in ((0, 0), (.22, .14), (-.24, -.08), (.05, -.25)): es_flame(mb, R, (x, y, zr+.02), R.uniform(.22, .40), .085, 3)
    es_anchor(mb, R, (0, 0, .5))
    return mb, [((-.88, -.88, .06), (.88, .88, 1.08))]
def mountain_torch_post(R):
    """Fiaccola da ciglio: palo sbozzato su rupe d'ardesia, braccio rosso con saetta, coppa di bronzo legata con la corda, fiamma e anello."""
    mb = MB()
    for c, s_, rz in (((.0, .12, .22), (1.0, .85, .50), 8), ((.45, -.10, .14), (.55, .60, .34), -20), ((-.42, -.05, .12), (.50, .55, .30), 18), ((.20, .15, .55), (.70, .62, .28), -6), ((-.18, -.30, .10), (.45, .35, .24), 30)):
        es_slate(mb, R, c, s_, rz, jit=.16, bev=.07)
    [es_moss(mb, R, (x, y, z), s_) for x, y, z, s_ in ((-.25, -.12, .47, .12), (.42, -.18, .31, .11), (.38, .30, .48, .13), (-.45, -.18, .27, .09))]; es_snow(mb, R, (.35, -.05, .70), .14); es_snow(mb, R, (-.50, .0, .28), .11)
    es_wood(mb, R, (.12, .08, 1.45), (.26, .26, 1.90), '#8A6644', 2, bev=.035)
    es_wood(mb, R, (.12, .08, 2.43), (.22, .22, .10), '#A07C54', 2, bev=.04)
    for z in (.80, 1.83):
        es_plate(mb, R, (.12, .08, z), (.32, .32, .16), '#6E5A36')
        for x in (.02, .22): es_dome(mb, (x, -.085, z), .028, ES_BRASS)
    es_wood(mb, R, (-.30, .02, 1.83), (1.02, .17, .19), ES_RED, 0, chips=14)
    es_wood(mb, R, (.34, .08, 1.83), (.16, .17, .19), ES_RED, 0, chips=3)
    es_beam2(mb, R, (-.55, .02, 1.74), (.04, .05, 1.05), .17, .13, ES_RED, .02)
    es_plate(mb, R, (-.55, -.075, 1.83), (.14, .03, .23), rivets=((0, -.02, .06), (0, -.02, -.06)))
    x = -.52
    with put(mb, x, .02, 1.92):
        es_rev(mb, ((.0, 0, .6), (.17, .0, .8), (.20, .05, 1.), (.19, .09, .8), (.215, .14, .95), (.245, .34, 1.1), (.27, .36, 1.), (.265, .43, 1.15), (.22, .44, .7), (.18, .38, .4), (0, .36, .3)), L3(20, 14, 8), '#6C5430')
        for z, r in ((.14, .222), (.33, .247)): es_ring(mb, (0, 0, z), r, .016, ES_BRASS, 'z')
        es_rev(mb, ((.224, .13, .9), (.245, .22, 1.05)), L3(20, 14, 8), '#3F9A72')              # fascia di giada scoperta
        es_lash(mb, (0, 0, .285), 'z', .25, .25, 3, .022)
        es_dome(mb, (0, -.235, .175), .035, ES_BRASS)
        es_flame(mb, R, (0, 0, .39), .66, .16, 6)
    es_lash(mb, (x+.04, .02, 1.83), 'x', .12, .13, 3, .022)
    es_ring(mb, (x+.02, -.02, 1.66), .045, .016, ES_BRONZE, 'x'); es_ring(mb, (x+.02, -.02, 1.54), .09, .024, ES_BRONZE, 'y')
    es_grass(mb, R, [(.6, -.25), (-.55, -.3), (.55, .35), (-.3, .45)], 1.0)
    return mb, [((-.65, -.45, -.2), (.70, .55, .62)), ((-.05, -.08, .62), (.29, .24, 2.48))]
# ---------- tavola 147
def es_capped(mb, R, x, y, z, w, h=.30, spire=False):
    """Testa di palo laccata di rosso con fascia e, se spire, cuspide d'ardesia."""
    es_red(mb, R, (x, y, z+h/2), (w*1.22, w*1.22, h), chips=8, long=2)
    if spire:
        es_block(mb, R, (x, y, z+h+.035), (w*1.34, w*1.34, .07), ES_BLUE, r=S_PAINT[1])
        with put(mb, x, y, z+h+.07): es_rev(mb, ((w*.92, 0, .8), (0, w*.72, 1.15)), 4, ES_BLUE)
def es_gong(mb, R, r=.82):
    """Disco di bronzo verso -Y (centro nell'origine): labbro rivoltato, gradini concentrici, umbone."""
    with put(mb, 0, 0, 0, 0, 90):
        es_rev(mb, ((0, -.04, .5), (r*.96, -.04, .55), (r*.99, -.02, .7), (r, .11, .9), (r*.955, .13, 1.2), (r*.90, .09, .75), (r*.85, .07, .95), (r*.66, .075, .85), (r*.645, .105, 1.2), (r*.60, .10, 1.), (r*.575, .075, .7), (r*.40, .085, .92), (r*.21, .09, .8), (r*.19, .13, .9), (r*.155, .185, 1.1), (r*.09, .215, 1.25), (0, .23, 1.3)), L3(48, 24, 12), '#9A7038', smooth=False)
    for _ in range(L3(30, 8, 0)):
        a, q = R.uniform(0, 6.28), R.uniform(.25, .92)*r; p = Vector((math.cos(a)*q, -.098, math.sin(a)*q)); d = Vector((R.uniform(-1, 1), 0, R.uniform(-1, 1))).normalized()*R.uniform(.02, .07); s_ = Vector((-d.z, 0, d.x)).normalized()*.004
        es_add(mb, [p-d, p+s_, p+d, p-s_], [(0, 1, 2, 3)], R.choice(('#6E4C24', '#C09450')), 1.)
def mountain_gong_stand(R):
    """Portale del gong: due montanti con teste rosse, saette, piedi a contrafforte con piastre ardesia, gong appeso a funi, mazza e amuleti di giada."""
    mb = MB(); X = 1.25; H = 3.05
    for sg in (-1, 1):
        x = sg*X
        es_wood(mb, R, (x, 0, H/2+.15), (.27, .27, H-.25), ES_WOOD, 2, bev=.03); es_capped(mb, R, x, 0, H, .27, .34)
        es_red(mb, R, (x, 0, .70), (.29, .29, .16), chips=4)
        es_wood(mb, R, (x, 0, .36), (.30, 1.36, .18), ES_DARK, 1)
        for sy in (-1, 1):
            es_beam2(mb, R, (x, sy*.62, .42), (x, sy*.14, 1.20), .20, .23, ES_BLUE, .02)
            es_red(mb, R, (x, sy*.62, .48), (.25, .14, .10), chips=2)
            for q in (.22, .78): p = Vector((x, sy*.62, .42)).lerp(Vector((x, sy*.14, 1.20)), q); es_dome(mb, p+Vector((0, sy*.11, .07)), .038, ES_BRASS, (0, sy*.85, .52))
            es_dome(mb, (x-.0, sy*.45, .70), .036, ES_BRASS)
            for k in range(2): es_slate(mb, R, (x, sy*(.62+.0)-sy*.02+(k-.5)*.02, .075+k*.15), (.56-.08*k, .46-.06*k, .155), R.uniform(-5, 5))
            es_slate(mb, R, (x+.24, sy*.55, .07), (.20, .24, .14), R.uniform(-20, 20)); es_moss(mb, R, (x-.22, sy*.80, .03), .07)
        es_beam2(mb, R, (x-sg*.08, 0, 2.18), (x-sg*.55, 0, 2.68), .14, .15, ES_WOOD)
    es_wood(mb, R, (0, 0, 2.78), (2*X+.34, .23, .24), ES_WOOD, 0, bev=.03)
    for sg in (-1, 1):
        es_red(mb, R, (sg*(X+.32), 0, 2.78), (.36, .26, .27), chips=8, long=0); es_red(mb, R, (sg*(X+.52), 0, 2.72), (.08, .22, .18), chips=2)
        es_plate(mb, R, (sg*X, -.175, 3.12), (.17, .05, .34), ES_BLUE, rivets=((0, -.03, .09), (0, -.03, -.09)))
    es_lash(mb, (.02, 0, 2.78), 'x', .14, .145, 4, .032)
    cz, r = 1.42, .84
    with put(mb, 0, 0, cz): es_gong(mb, R, r)
    top = Vector((0, -.15, 2.66))
    for sg in (-1, 1):
        a = math.radians(90-sg*38); e = Vector((math.cos(a)*r*.93, -.14, cz+math.sin(a)*r*.93))
        es_rope(mb, [top, top.lerp(e, .5)+Vector((0, -.01, -.02)), e+Vector((0, 0, .08))], .034); es_knot(mb, e+Vector((0, -.01, .09)), .065)
        es_plate(mb, R, e+Vector((0, .01, -.04)), (.15, .04, .17), '#9A7038', rivets=((-.04, -.02, -.045), (.04, -.02, -.045)), rz=0)
        es_ring(mb, e+Vector((0, -.04, .01)), .045, .020, ES_BRASS, 'x')
    es_knot(mb, top, .065)
    x = X
    es_lash(mb, (x, 0, 2.88), 'z', .165, .165, 2, .026); es_rope(mb, [(x-.14, -.17, 2.98), (x+.02, -.18, 2.70), (x-.02, -.18, 2.52)], .026); es_rope(mb, [(x+.15, -.16, 2.94), (x+.03, -.18, 2.68)], .026)
    with put(mb, x-.04, -.215, 2.36):
        es_poly(mb, es_diamond(.30, .34), .04, '#4FB08A'); es_line(mb, es_diamond(.19, .21)+[(0, -.105)], .024, -.004, ES_CREAM); es_line(mb, es_diamond(.07, .08)+[(0, -.04)], .020, -.006, ES_CREAM)
        for a in ((-1, 1), (1, 1), (-1, -1), (1, -1)): es_line(mb, [(a[0]*.03, a[1]*.045), (a[0]*.085, a[1]*.10)], .018, -.008, ES_CREAM)
    with put(mb, x+.11, -.19, 2.38, 0, 0, 18): es_poly(mb, [(-.075, -.15), (.075, -.15), (.075, .10), (.0, .15), (-.075, .10)], .035, ES_RED)
    es_rope(mb, [(x-.04, -.215, 2.20), (x-.05, -.22, 2.02)], .018); es_tassel(mb, R, (x-.05, -.22, 2.02), .20, .048, '#6A6058')
    es_rope(mb, [(x+.02, -.19, 2.62), (x+.17, -.22, 2.20), (x+.20, -.22, 1.98)], .022)
    es_tube(mb, [(x+.20, -.23, 2.00), (x+.33, -.23, 1.36)], .038, '#9A7048', L3(8, 6, 4), r=W_PAINT[0]); es_lash(mb, (x+.235, -.23, 1.84), 'z', .05, .05, 2, .018)
    with put(mb, x+.355, -.23, 1.22, 0, 0, -12): es_rev(mb, ((0, -.12, .7), (.11, -.11, .9), (.135, -.03, 1.05), (.12, .06, .9), (.06, .13, .8), (0, .14, .8)), L3(12, 8, 6), '#A8805A'); es_ring(mb, (0, 0, -.02), .133, .014, ES_DARK, 'z')
    es_anchor(mb, R, (0, 0, .02))
    return mb, [((sg*X-.30, -.82, -.2), (sg*X+.30, .82, .75)) for sg in (-1, 1)]+[((sg*X-.17, -.17, .75), (sg*X+.17, .17, 3.4)) for sg in (-1, 1)]+[((-.86, -.16, .56), (.86, .12, 2.28))]
def es_bell(mb, R, h=.30, col=ES_BRONZE):
    """Campana: corona, spalla, fasce e labbro. Origine = occhiello in alto."""
    r = h*.55; es_ring(mb, (0, 0, -h*.06), h*.09, h*.035, col, 'y', L3(10, 8, 6))
    es_rev(mb, ((0, -h*.10, 1.2), (r*.45, -h*.13, 1.1), (r*.66, -h*.22, 1.), (r*.70, -h*.34, .9), (r*.76, -h*.36, 1.2), (r*.72, -h*.40, .85), (r*.82, -h*.74, .95), (r*.90, -h*.78, 1.2), (r*.86, -h*.82, .85), (r*1.02, -h*.95, 1.1), (r*1.05, -h*1.0, .8), (r*.86, -h*.98, .4), (0, -h*.8, .3)), L3(20, 12, 8), col, smooth=False)
def mountain_chime_post(R):
    """Palo con braccio a squadra: canne sonore di giada e indaco, batacchio, amuleto e campanellino; testa rossa con cuspide d'ardesia."""
    mb = MB(); px = -.72; H = 2.62
    es_stone_foot(mb, R, px, 0, .80, .70, .48)
    es_wood(mb, R, (px, 0, 1.50), (.23, .23, 2.30), ES_WOOD, 2, bev=.028); es_capped(mb, R, px, 0, H, .23, .26, True)
    es_red(mb, R, (px, -.005, .70), (.24, .24, .42), chips=16, long=2); es_plate(mb, R, (px, -.13, .66), (.19, .03, .38), '#8A5C34', rivets=((-.05, -.02, .13), (.05, -.02, -.13), (.05, -.02, .13), (-.05, -.02, -.13)))
    es_wood(mb, R, (px+.78, 0, 2.50), (1.45, .17, .17), ES_WOOD, 0, bev=.022)
    es_red(mb, R, (px+1.38, 0, 2.50), (.22, .20, .20), chips=6, long=0); es_wood(mb, R, (px+1.58, 0, 2.50), (.20, .13, .13), ES_WOOD, 0); es_wood(mb, R, (px+1.72, 0, 2.53), (.10, .14, .09), ES_WOOD, 0)
    es_beam2(mb, R, (px+.08, 0, 1.92), (px+.50, 0, 2.43), .11, .12, ES_WOOD)
    zb = 2.42
    for x, L, w, col, z in ((px+.62, .82, .125, '#3E9C72', 2.04), (px+.86, .92, .12, '#33467A', 2.02), (px+1.10, .76, .125, '#46A67A', 2.12)):
        es_ring(mb, (x, 0, zb-.02), .028, .009, ES_BRASS, 'x', L3(10, 8, 6)); es_rope(mb, [(x, 0, zb-.04), (x, 0, z+.02)], .011)
        with put(mb, x, 0, z):
            es_rev(mb, ((w*.56, -L, .7), (w*.56, -.01, 1.05), (w*.42, 0, 1.2), (0, 0, 1.1)), L3(10, 8, 6), col)
            es_rev(mb, ((w*.40, -L+.05, .3), (w*.56, -L, .7)), L3(10, 8, 6), '#1E2E28'); es_ring(mb, (0, 0, -.06), w*.58, .010, ES_BRASS, 'z', L3(10, 8, 6))
    es_rope(mb, [(px+.86, -.07, zb), (px+.855, -.09, 1.76)], .010); es_rope(mb, [(px+.62, -.01, zb-.03), (px+.86, -.085, 1.84)], .008); es_rope(mb, [(px+1.10, -.01, zb-.03), (px+.86, -.085, 1.84)], .008)
    with put(mb, px+.855, -.09, 1.70): es_rev(mb, ((0, -.02, .8), (.085, -.02, .9), (.09, .03, 1.1), (.04, .07, .9), (0, .07, .9)), L3(12, 8, 6), ES_BRONZE)
    es_rope(mb, [(px+.855, -.09, 1.66), (px+.86, -.09, 1.02)], .007)
    with put(mb, px+.86, -.10, .90): es_poly(mb, es_diamond(.24, .28), .030, ES_JADE); es_line(mb, [(0, -.09), (0, .09)], .012, -.003, '#2C6A50'); es_dome(mb, (0, 0, .11), .016, ES_BRASS)
    x = px+1.34; es_ring(mb, (x, 0, zb-.02), .028, .009, ES_BRASS, 'x', L3(10, 8, 6)); es_rope(mb, [(x, 0, zb-.02), (x, 0, 1.55)], .014)
    with put(mb, x, 0, 1.93): es_rev(mb, ((0, -.05, .8), (.11, -.05, .9), (.13, -.01, 1.15), (.11, .05, 1.), (0, .05, 1.)), L3(14, 10, 6), ES_WHITE)
    es_knot(mb, (x, 0, 2.02), .032); es_knot(mb, (x, 0, 1.84), .028)
    with put(mb, x, 0, 1.60): es_bell(mb, R, .30)
    es_dome(mb, (x, 0, 1.30), .032, ES_BRASS, (0, 0, -1), 8, 1.4)
    es_anchor(mb, R, (px, 0, .02))
    return mb, [((px-.42, -.37, -.2), (px+.42, .37, .5)), ((px-.14, -.14, .5), (px+.14, .14, 2.95))]
def mountain_bell_post(R):
    """Campana da valico: palo con tettuccio rosso arcuato e puntali ardesia, campana di bronzo, fune tesa al paletto."""
    mb = MB(); px = .0
    es_stone_foot(mb, R, px, 0, .66, .60, .42)
    es_wood(mb, R, (px, 0, 1.28), (.21, .21, 1.90), ES_WOOD, 2, bev=.028)
    cx = -.24
    OUT_ = [(-.68, 2.16), (-.58, 2.34), (-.44, 2.43), (-.28, 2.48), (-.14, 2.59), (0, 2.62), (.14, 2.59), (.28, 2.48), (.44, 2.43), (.58, 2.34), (.68, 2.16)]
    IN_ = [(-.43, 2.07), (-.40, 2.17), (-.33, 2.25), (-.22, 2.30), (-.12, 2.37), (0, 2.40), (.12, 2.37), (.22, 2.30), (.33, 2.25), (.40, 2.17), (.43, 2.07)]
    for y0_ in (-.19, .09):
        for i in range(len(OUT_)-1):
            with put(mb, cx, y0_, 0): es_poly(mb, [IN_[i], IN_[i+1], OUT_[i+1], OUT_[i]], .10, ES_RED, .96)
    for p, q in zip(OUT_, OUT_[1:]): es_bar(mb, (cx+p[0], 0, p[1]+.015), (cx+q[0]+(q[0]-p[0])*.06, 0, q[1]+.015+(q[1]-p[1])*.06), .06, .43, ES_RED, 1.06)
    es_chips(mb, R, (cx, -.01, 2.53), (.40, .37, .08), 0, 8)
    for sg in (-1, 1):
        es_block(mb, R, (cx+sg*.64, 0, 2.20), (.19, .47, .17), ES_BLUE, ry=sg*55, r=S_PAINT[2], k=1.)
        es_dome(mb, (cx+sg*.67, -.245, 2.21), .032, ES_BRASS)
    es_block(mb, R, (cx, 0, 2.645), (.22, .47, .10), ES_BLUE, r=S_PAINT[2], k=1.); es_dome(mb, (cx, -.245, 2.63), .032, ES_BRASS)
    es_wood(mb, R, (cx, 0, 2.20), (.70, .10, .09), ES_DARK, 0)
    es_rope(mb, [(cx, 0, 2.38), (cx, 0, 1.93)], .026); es_knot(mb, (cx, 0, 2.16), .055)
    with put(mb, cx, -.02, 1.96): es_bell(mb, R, .58, '#8E6832')
    es_rope(mb, [(cx, -.02, 1.55), (cx-.03, -.04, .96)], .026); es_knot(mb, (cx-.02, -.03, 1.24), .042); es_knot(mb, (cx-.03, -.04, .98), .042)
    with put(mb, cx-.03, -.04, .86): es_rev(mb, ((0, -.07, 1.), (.07, -.01, .9), (.07, .01, 1.1), (0, .07, 1.2)), 6, '#4FAE88')
    with put(mb, cx-.035, -.04, .74): es_rev(mb, ((0, -.03, .7), (.085, -.03, .9), (.085, .03, 1.1), (0, .03, 1.)), L3(12, 8, 6), ES_WHITE)
    es_tassel(mb, R, (cx-.035, -.04, .71), .10, .055, '#A8875A')
    es_lash(mb, (0, 0, 1.80), 'z', .15, .15, 5, .030, .055); es_lash(mb, (0, 0, 1.02), 'z', .14, .14, 3, .030, .085); es_knot(mb, (.15, -.06, 1.76), .08)
    qx = 1.18; es_wood(mb, R, (qx, 0, .50), (.18, .18, 1.00), ES_WOOD, 2, bev=.025); es_red(mb, R, (qx, 0, 1.04), (.22, .22, .09), chips=4)
    with put(mb, qx, 0, 1.09): es_rev(mb, ((.15, 0, .9), (0, .14, 1.15)), 4, ES_BLUE)
    es_lash(mb, (qx, 0, .72), 'z', .12, .12, 4, .026, .05)
    es_rope(mb, [(.16, -.06, 1.76), (.55, -.07, 1.33), (qx-.10, -.08, .80)], .032)
    es_slate(mb, R, (qx+.02, -.02, .03), (.34, .32, .10), 20); es_grass(mb, R, [(qx+.2, -.15), (qx-.18, .14)], .6)
    es_anchor(mb, R, (0, 0, .02))
    return mb, [((-.35, -.32, -.2), (.35, .32, .45)), ((-.13, -.13, .45), (.13, .13, 2.3)), ((cx-.35, -.3, 1.35), (cx+.35, .3, 1.98)), ((qx-.12, -.12, -.2), (qx+.12, .12, 1.2))]
def mountain_flag_pole(R):
    """Asta delle bandiere di preghiera: traversa legata, stendardi laceri a fasce rosse, bianche, blu e verdi, punta d'ardesia."""
    mb = MB(); H = 4.05
    es_stone_foot(mb, R, 0, 0, .82, .72, .46)
    es_tube(mb, [(0, 0, .25), (-.02, 0, 1.6), (-.05, 0, 2.9), (-.07, 0, H)], [.085, .075, .065, .055], '#8A6442', L3(10, 7, 5), smooth=False, r=W_PAINT[1])
    es_plate(mb, R, (0, -.085, .56), (.20, .05, .26), '#8A5C34', rivets=((-.05, -.03, .07), (.05, -.03, -.07)))
    with put(mb, -.07, 0, H):
        es_rev(mb, ((.075, -.04, .7), (.085, .05, 1.), (.07, .07, .8)), L3(10, 8, 6), '#3A3030')
        es_rev(mb, ((.07, .06, .7), (.17, .20, 1.0), (.14, .27, 1.05), (0, .52, 1.25)), 4, ES_BLUE)
    a, b = Vector((-1.02, -.09, 3.22)), Vector((.92, -.09, 3.74)); bar = lambda x: a.z+(b.z-a.z)*(x-a.x)/(b.x-a.x)
    es_tube(mb, [a, b], [.060, .055], '#8A6442', L3(10, 7, 5), smooth=False, r=W_PAINT[2])
    es_lash(mb, (-.05, -.045, bar(-.05)), 'z', .10, .11, 6, .026, .045); es_lash(mb, (-.04, -.05, 2.72), 'z', .09, .09, 3, .022)
    for sg in (-1, 1): es_rope(mb, [(-.05+sg*.12, -.16, bar(-.05+sg*.12)+.05), (-.05-sg*.08, -.14, bar(-.05)-.14)], .022); es_knot(mb, (sg*.92-.04, -.09, bar(sg*.92-.04)), .065)
    y = -.16
    RW, BW, GW = ('#C03A22', '#C03A22', ES_WHITE, ES_WHITE), ('#3E5C96', '#3E5C96', ES_WHITE, ES_WHITE), ('#3E9C66', '#3E9C66', ES_WHITE, ES_WHITE)
    for x, w, L, drift, st in ((-.80, .24, 2.05, -.14, RW+RW+GW), (-.55, .22, 1.30, .02, ('#C03A22',)*5+BW), (-.33, .24, 1.55, .10, BW+BW+RW), (.27, .24, 1.90, .10, ('#C03A22', '#C03A22')+RW+BW), (.52, .26, 2.45, .24, BW+RW+RW), (.76, .20, 2.30, .85, ('#3E9C66',)*6+(ES_WHITE,)*3)):
        z = bar(x)
        es_cloth(mb, R, [(x, -.07, z+.04), (x, y-.02, z+.075), (x+.01, y-.03, z-.06), (x+drift*.25, y-.04, z-L*.45), (x+drift, y-.03+R.uniform(-.08, .05), z-L)], w, st[0], top=z+.075, stripes=st, sway=.05, across=(1, 0, .26))
    es_rope(mb, [(-.86, -.12, bar(-.86)), (-.88, -.19, 2.88)], .012)
    with put(mb, -.88, -.20, 2.76): es_poly(mb, es_diamond(.17, .22), .03, '#6A6E7A'); es_line(mb, es_diamond(.08, .10)+[(0, -.05)], .012, -.003, '#B8BCC4')
    es_tassel(mb, R, (-.88, -.19, 2.64), .14, .038, '#8A6A4A')
    es_rope(mb, [(-.04, -.11, 2.72), (-.03, -.14, 2.52)], .012)
    with put(mb, -.03, -.16, 2.38): es_poly(mb, es_diamond(.24, .28), .03, ES_JADE); es_line(mb, [(0, -.10), (0, .10)], .012, -.003, '#2C6A50'); es_line(mb, [(-.08, 0), (.08, 0)], .012, -.004, '#2C6A50')
    es_anchor(mb, R, (0, 0, .02))
    return mb, [((-.42, -.38, -.2), (.42, .38, .48)), ((-.12, -.12, .48), (.08, .12, 4.3))]
def mountain_standing_stone(R):
    """Stele d'ardesia scolpita con losanga e due onde a punta, zoccolo di massi muschiati."""
    mb = MB(); T = .42
    prof = [(-.66, .20), (-.64, 1.05), (-.58, 1.86), (-.40, 2.20), (-.10, 2.52), (.18, 2.44), (.52, 2.05), (.60, 1.30), (.66, .65), (.70, .20)]
    n = len(prof); cz = 1.2; vs, ks = [], []
    loops = ((-T/2, .93, 1.02), (-T/2+.05, 1.0, .90), (T/2-.05, 1.0, .80), (T/2, .93, .85))
    for y, s_, k in loops:
        for i, (x, z) in enumerate(prof): vs.append((x*s_+.012*n3((x*3, z*3, y), 1.), y+(.016*n3((x*2, z*2, 4), 1.) if y < 0 else 0), cz+(z-cz)*s_ if z > .3 else z)); ks.append(k*(1.+.10*n3((x*4, z*4, 2), 1.)))
    F = [(j*n+i, (j+1)*n+i, (j+1)*n+(i+1) % n, j*n+(i+1) % n) for j in range(3) for i in range(n)]+[tuple(range(n))[::-1], tuple(range(3*n, 4*n))]
    F[-2], F[-1] = F[-2][::-1], F[-1][::-1]
    with tint(mb, '#8696B6'): mb.add(vs, F, [uv(S_PAINT[2], .5+v[0]*.55+v[1]*.2, .05+v[2]*.36) for v in vs], ks, smooth=False)
    y = -T/2-.020; DK, LT = '#3E4A64', '#94A4C2'
    def carve(pts, w):
        es_line(mb, pts, w, y-.006, DK, .9); es_line(mb, [(x, z-w*.56) for x, z in pts], w*.20, y-.009, LT, 1.0)
    carve([(0, 2.02), (.27, 1.76), (0, 1.50), (-.27, 1.76), (0, 2.02)], .060); carve([(0, 1.88), (.12, 1.76), (0, 1.64), (-.12, 1.76), (0, 1.88)], .045)
    for q in (1.30, 1.03): carve([(-.46, q-.06), (-.25, q+.09), (0, q-.08), (.25, q+.09), (.46, q-.06)], .070)
    for c, s_, rz in (((-.52, -.10, .18), (.55, .52, .40), 8), ((.50, -.12, .16), (.62, .50, .36), -12), ((.0, -.20, .15), (.52, .34, .32), 3), ((-.72, .08, .38), (.36, .46, .40), 14), ((.74, .06, .13), (.34, .44, .28), 25), ((-.34, .25, .20), (.55, .34, .44), -8), ((.38, .24, .22), (.56, .36, .46), 10), ((-.56, -.22, .50), (.32, .26, .26), -6)):
        es_slate(mb, R, c, s_, rz, jit=.14, bev=.06)
    es_slate(mb, R, (.86, -.35, .07), (.42, .30, .16), 34, ry=14); es_slate(mb, R, (.42, -.52, .05), (.36, .26, .10), -20)
    for x, y_, z, s_ in ((-.62, -.30, .36, .11), (-.30, -.34, .29, .10), (.34, -.34, .33, .08), (.76, -.10, .27, .09), (-.64, -.25, .62, .08), (-.10, -.36, .05, .10), (.55, -.2, 1.62, .04), (-.55, -.22, .95, .06)):
        es_moss(mb, R, (x, y_, z), s_)
    if C.lod == 0:
        for p, q in (((.50, 2.00), (.40, 1.66)), ((.40, 1.66), (.46, 1.45)), ((-.58, .9), (-.46, .72))): es_line(mb, [p, q], .014, -T/2-.026, ES_MOSS)
    es_grass(mb, R, [(-.95, -.1), (-.6, -.45), (.2, -.48), (.95, .05), (.3, .48)], .9)
    return mb, [((-.90, -.40, -.2), (.95, .40, .42)), ((-.64, -.22, .42), (.64, .22, 2.45))]
# ---------- tavola 148
def es_pebble(mb, R, c, size, col, rz=0., n=None):
    """Ciottolo di fiume levigato: ellissoide schiacciato e squadrato."""
    c = Vector(c); n = n or L3(14, 9, 6); m = L3(8, 5, 4); sd = R.uniform(0, 90); r = R.choice(S_PAINT); vs, us, cs = [], [], []; M = Matrix.Rotation(math.radians(rz), 3, 'Z')
    for j in range(m+1):
        ph = -math.pi/2+math.pi*j/m
        for i in range(n):
            th = 2*math.pi*i/n; d = Vector((math.cos(ph)*math.cos(th), math.cos(ph)*math.sin(th), math.sin(ph))); k = sum(abs(q)**2.7 for q in d)**(-1/2.7)*(1+.14*n3(d*1.4, 1., sd))
            p = M @ Vector((d.x*k*size[0]/2, d.y*k*size[1]/2, d.z*k*size[2]/2)); vs.append(c+p); us.append(uv(r, .5+.42*(d.x*.8+d.y*.6), .5+.42*(d.z*.85+d.y*.3))); cs.append(.74+.36*(d.z*.5+.5))
    with tint(mb, col): mb.add(vs, [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(m) for i in range(n)], us, cs)
def es_stack(mb, R, x, y, sizes, n=None):
    """Pila di ciottoli; restituisce la quota di ogni centro."""
    z = 0.; out = []
    for w, h in sizes:
        es_pebble(mb, R, (x+R.uniform(-.025, .025), y+R.uniform(-.02, .02), z+h/2), (w, w*R.uniform(.82, .92), h*1.06), R.choice(('#5C6880', '#667084', '#525C72', '#727C8E')), R.uniform(-30, 30), n and min(n, L3(14, 9, 6))); out.append((z+h/2, w, h, z)); z += h*.93
    return out
def es_band(mb, R, x, y, z, r, col='#B83420', tassel=False):
    """Cordone votivo stretto attorno a una pietra, con nodo e capi pendenti."""
    n = L3(20, 12, 8); es_tube(mb, [(x+math.cos(2*math.pi*i/n)*r, y+math.sin(2*math.pi*i/n)*r*.87, z+.008*math.sin(i*1.3)) for i in range(n+1)], .019, col, L3(6, 4, 3), jit=.2)
    k = Vector((x+r*.25, y-r*.85, z)); es_knot(mb, k, .038, col)
    for sg in (-1, 1): es_tube(mb, [k, k+Vector((sg*.04, -.035, -.09)), k+Vector((sg*.06, -.03, -.20))], [.012, .012, .016], col, L3(5, 4, 3))
    if tassel: es_tassel(mb, R, k+Vector((0, -.04, -.03)), .22, .052)
def mountain_ribbon_cairns(R):
    """Gruppo di ometti votivi: pile di ciottoli d'ardesia, due menhir fasciati di nastri, un disco inciso e lastre a terra."""
    mb = MB()
    A = es_stack(mb, R, -.62, .12, ((.92, .28), (.84, .25), (.68, .23), (.54, .20), (.40, .18), (.26, .19)))
    B = es_stack(mb, R, -.02, -.34, ((.82, .24), (.66, .19), (.52, .17), (.40, .15)))
    es_band(mb, R, -.62, .12, A[3][0]+.07, .275, tassel=False)
    # menhir col nastro verde
    for x, y, h, w, col in ((.36, .24, 1.42, .50, '#6A768C'), (.92, -.05, .98, .56, '#566076')):
        with put(mb, x, y, 0):
            es_rev(mb, ((w*.36, -.02, .6), (w*.50, h*.14, .9), (w*.50, h*.40, 1.), (w*.42, h*.66, 1.05), (w*.30, h*.86, 1.1), (w*.14, h*.97, 1.15), (0, h*.99, 1.2)), L3(12, 9, 6), col, R.uniform(0, 3), r=S_PAINT[1], sy=.82)
        es_snow(mb, R, (x, y, h*.96), .07)
    es_pebble(mb, R, (.92, -.05, 1.01), (.46, .42, .24), '#5C6880')
    es_band(mb, R, .92, -.05, .80, .245, tassel=True)
    top = Vector((.36, .24, 1.30))
    es_band(mb, R, .36, .24, 1.20, .17, '#3A9466')
    es_pebble(mb, R, top+Vector((0, 0, .11)), (.20, .18, .16), '#E4E0D0')
    for sg in (-1, 1):
        es_cloth(mb, R, [(.36, .06, 1.20), (.36+sg*.14, .0, 1.27), (.36+sg*.20, -.02, 1.19)], .11, '#3A9466', top=1.3, tail=False, sway=.01)
    es_cloth(mb, R, [(.34, .06, 1.19), (.33, -.02, .86), (.35, -.05, .42)], .15, '#3A9466', top=1.22)
    es_cloth(mb, R, [(.44, .09, 1.19), (.52, -.01, 1.05), (.60, -.04, .86)], .11, ES_WHITE, top=1.22)
    es_cloth(mb, R, [(1.12, -.12, .80), (1.24, -.20, .66), (1.30, -.24, .46)], .10, ES_WHITE, top=.84)
    with put(mb, .42, -.56, .25, -12, -22):
        with put(mb, 0, 0, 0, 0, 90): es_rev(mb, ((0, -.09, .6), (.25, -.08, .7), (.30, -.03, .9), (.29, .06, 1.0), (.23, .09, 1.1), (0, .10, 1.1)), L3(16, 12, 8), '#68748A')
        es_line(mb, [(-.12, -.03), (-.08, .09), (.04, .11), (.09, .02), (.02, -.02)], .030, -.104, '#2C3446'); es_line(mb, [(.10, -.09), (.03, -.02)], .030, -.104, '#2C3446')
    for i in range(14):
        a = R.uniform(0, 6.28); q = R.uniform(.75, 1.2); es_pebble(mb, R, (math.cos(a)*q*1.15+.05, math.sin(a)*q*.68, .045), (R.uniform(.22, .40), R.uniform(.18, .30), R.uniform(.09, .14)), R.choice(('#5C6880', '#727C8E')), R.uniform(0, 180), L3(10, 7, 5))
    for pts, col in (([(-.55, -.45, .20), (-.80, -.66, .07), (-1.05, -.80, .025)], ES_WHITE), ([(.62, -.45, .14), (.82, -.66, .05), (1.02, -.72, .03)], '#C03A22'), ([(.10, -.60, .12), (.22, -.80, .025), (.46, -.88, .02)], ES_WHITE)):
        es_cloth(mb, R, pts, .12, col, top=.3, sway=.008)
    [es_moss(mb, R, (x, y, .02), s_) for x, y, s_ in ((-1.05, -.28, .12), (-.40, -.60, .10), (.20, -.62, .09), (1.20, .1, .10), (-.9, .45, .11))]
    es_grass(mb, R, [(-1.2, 0), (-.3, -.75), (.75, -.6), (1.3, -.2), (.2, .65)], .8)
    return mb, [((-1.08, -.34, -.2), (-.16, .58, 1.25)), ((-.43, -.70, -.2), (.39, .02, .72)), ((.10, .02, -.2), (.62, .46, 1.45)), ((.62, -.33, -.2), (1.22, .23, 1.10))]
def es_bowl(mb, R, style):
    """Ciotola votiva smaltata, 8 decorazioni: vette bianche, fasce di bronzo, losanghe, filetti."""
    base, deco, kind = (('#4FA489', ES_WHITE, 'peak'), ('#3E5478', ES_BRONZE, 'band'), ('#B83C24', ES_BRONZE, 'gem'), ('#3F9A76', ES_BRONZE, 'gem'), ('#E6E0D0', '#3E5478', 'peak'), ('#46587E', ES_WHITE, 'zig'), ('#B83C24', ES_WHITE, 'stripe'), ('#48A47E', '#B83C24', 'stripe'))[style % 8]
    n = L3(18, 12, 8); es_rev(mb, ((.075, 0, .6), (.085, .025, .8), (.078, .035, .6), (.125, .08, .9), (.14, .17, 1.05), (.138, .255, 1.1)), n, base, smooth=True)
    es_rev(mb, ((.138, .255, 1.1), (.142, .272, 1.2), (.122, .275, .9), (.112, .245, .45), (0, .12, .35)), n, '#C9B48A' if kind == 'peak' else ES_BRONZE, smooth=True)
    es_rev(mb, ((.090, .0, .7), (.096, .03, 1.1), (.082, .04, .8)), n, ES_BRONZE)
    rr = lambda z: (.125+(.14-.125)*(z-.08)/.09 if z < .17 else .14)+.004
    def band(z0, z1, col, k=0): es_rev(mb, ((rr(z0)+k, z0, .9), (rr(z1)+k, z1, 1.05)), n, col, smooth=True)
    if kind == 'band': band(.115, .160, deco, .002)
    if kind == 'stripe': band(.125, .165, deco); band(.195, .212, ES_BRONZE)
    if kind in ('peak', 'zig'):
        m = L3(24, 16, 8); vs = []
        for i in range(m+1):
            a = 2*math.pi*i/m; t = .085; top = .13+(.055 if i % 4 == 2 else .02 if i % 2 else 0) if kind == 'peak' else .15+.03*(i % 2); lo = t if kind == 'peak' else top-.045
            vs += [Vector((math.cos(a)*rr(lo), math.sin(a)*rr(lo), lo)), Vector((math.cos(a)*rr(top), math.sin(a)*rr(top), top))]
        es_add(mb, vs, [(2*i, 2*i+2, 2*i+3, 2*i+1) for i in range(m)], deco, 1., smooth=True)
    if kind == 'gem':
        band(.19, .21, ES_BRONZE)
        for a in (-math.pi/2, math.pi/2, 0, math.pi):
            with put(mb, math.cos(a)*.146, math.sin(a)*.146, .14, math.degrees(a)+90): es_poly(mb, es_diamond(.085, .10), .008, deco, back=False); es_line(mb, es_diamond(.035, .042)+[(0, -.021)], .010, -.004, base)
def mountain_bowl_shelf(R):
    """Mensola delle offerte: asse grezza su muretto d'ardesia con otto ciotole smaltate tutte diverse e un rametto fiorito."""
    mb = MB(); L = 2.9
    x = -1.30
    for w in (.42, .50, .62, .46, .48):
        es_slate(mb, R, (x+w/2, .02, .12), (w-.02, .42, .25), R.uniform(-3, 3), jit=.12); x += w+.02
    for sx in (-1.05, 1.05):
        es_slate(mb, R, (sx, 0, .37), (.46, .46, .26), R.uniform(-5, 5), jit=.09)
    x = -.80
    for w in (.55, .50, .52): es_slate(mb, R, (x+w/2, .08, .36), (w-.02, .30, .22), R.uniform(-3, 3)); x += w+.015
    es_block(mb, R, (0, 0, .585), (L, .52, .17), '#9A8468', jit=.035, bev=.03, r=W_PAINT[3], k=1.)
    es_wood(mb, R, (0, -.02, .665), (L-.10, .44, .035), '#A89072', 0, bev=.01)
    for _ in range(L3(8, 4, 0)):
        a = R.uniform(-1.35, 1.2); z = R.uniform(.53, .63); es_tube(mb, [(a, -.268, z), (a+R.uniform(.12, .3), -.270, z+R.uniform(-.02, .02))], .004, '#4A3A2C', 4)
    for i in range(8):
        with put(mb, -1.16+i*.332, -.02+R.uniform(-.015, .015), .682, R.uniform(-20, 20), 0, 0, 1.08): es_bowl(mb, R, i)
    x = -1.16+5*.332
    es_tube(mb, [(x, -.02, .80), (x+.02, -.04, 1.0), (x+.09, -.07, 1.10)], .007, '#4E6A30', 4)
    for p, d in (((x+.03, -.05, 1.0), (-.10, -.02, .03)), ((x+.05, -.06, 1.05), (.11, -.01, .02))):
        p, d = Vector(p), Vector(d); es_add(mb, [p, p+d*.5+Vector((0, 0, .03)), p+d, p+d*.5-Vector((0, 0, .03))], [(0, 1, 2, 3), (3, 2, 1, 0)], '#5C8A34', 1.)
    with put(mb, x+.09, -.08, 1.11):
        es_poly(mb, [(math.cos(i*math.pi/5)*(.05 if i % 2 == 0 else .022), math.sin(i*math.pi/5)*(.05 if i % 2 == 0 else .022)) for i in range(10)], .008, '#F6F0DC'); es_dome(mb, (0, 0, 0), .014, '#D8B040')
    for x_, y_, z_, s_ in ((-1.38, -.18, .67, .09), (-1.20, -.24, .50, .08), (1.34, -.2, .67, .10), (1.15, -.23, .50, .07), (-.3, -.22, .24, .08), (.75, -.2, .47, .07), (-1.35, -.22, .03, .11), (.2, -.26, .03, .09)):
        es_moss(mb, R, (x_, y_, z_), s_)
    es_snow(mb, R, (1.36, -.1, .68), .07)
    for i in range(9): es_pebble(mb, R, (R.uniform(-1.6, 1.6), -.34+R.uniform(-.08, .05), .035), (R.uniform(.14, .26), R.uniform(.12, .2), R.uniform(.07, .10)), '#667086', R.uniform(0, 180), L3(9, 6, 5))
    es_grass(mb, R, [(-1.55, -.2), (-.5, -.33), (1.55, -.15), (1.2, -.34)], .7)
    return mb, [((-1.45, -.28, -.2), (1.45, .28, .69)), ((-1.33, -.17, .69), (1.33, .15, .98))]
def mountain_incense_burner(R):
    """Bruciaprofumi di bronzo a tre zampe leonine con formelle di giada, cupola traforata e pomo, su lastra d'ardesia; bacchetta accesa."""
    mb = MB(); n = L3(32, 20, 10)
    for x, y, w, d in ((-.44, -.28, .86, .54), (.44, -.28, .86, .54), (-.30, .30, 1.14, .58), (.58, .30, .56, .58)):
        es_slate(mb, R, (x, y, .075), (w, d, .16), R.uniform(-2, 2), jit=.08, bev=.035)
    zb = .15
    for a in (-math.pi/2, math.pi/6, 5*math.pi/6):
        d = Vector((math.cos(a), math.sin(a), 0))
        es_tube(mb, [d*.40+Vector((0, 0, zb+.34)), d*.56+Vector((0, 0, zb+.24)), d*.54+Vector((0, 0, zb+.09)), d*.58+Vector((0, 0, zb+.02))], [.11, .105, .072, .09], '#8E6830', L3(10, 7, 5))
        h = d*.60+Vector((0, 0, zb+.27))
        es_block(mb, R, h, (.14, .17, .15), ES_BRONZE, math.degrees(a), r=PLASTER, bev=.05)
        s_ = Vector((-d.y, d.x, 0))
        for sg in (-1, 1): es_dome(mb, h+d*.072+s_*sg*.042+Vector((0, 0, .025)), .022, '#2A2018', d); es_dome(mb, h+s_*sg*.085+Vector((0, 0, .075)), .035, ES_BRASS, s_*sg+Vector((0, 0, .6)))
        es_dome(mb, h+d*.072+Vector((0, 0, -.035)), .034, ES_BRASS, d)
    es_rev(mb, ((0, zb+.24, .5), (.42, zb+.26, .7), (.57, zb+.36, .95), (.63, zb+.52, 1.05), (.62, zb+.70, 1.1), (.55, zb+.82, .9)), n, '#8A6630', smooth=True)
    es_rev(mb, ((.55, zb+.82, .8), (.585, zb+.85, 1.2), (.575, zb+.89, .9), (.52, zb+.90, .8)), n, ES_BRASS)
    es_rev(mb, ((.55, zb+.76, .9), (.578, zb+.79, 1.1), (.56, zb+.825, .9)), n, ES_RED)
    es_ring(mb, (0, 0, zb+.37), .575, .022, ES_BRASS, 'z', n); es_ring(mb, (0, 0, zb+.75), .612, .022, ES_BRASS, 'z', n)
    def on(a, z, k): r = lerp(.57, .63, (z-zb-.36)/.16) if z < zb+.52 else lerp(.63, .62, (z-zb-.52)/.18); return Vector((math.cos(a)*(r+k), math.sin(a)*(r+k), z))
    for i in range(6):
        a = -math.pi/2+i*math.pi/3
        vs = [on(a+u, z, .014) for z in (zb+.43, zb+.56, zb+.69) for u in (-.36, 0, .36)]
        es_add(mb, vs, [(j*3+k, j*3+k+1, (j+1)*3+k+1, (j+1)*3+k) for j in range(2) for k in range(2)], '#4FA488' if i % 2 == 0 else '#3E8E74', 1.)
        if C.lod < 2:
            fr = [on(a-.37, zb+.42, .02), on(a, zb+.42, .02), on(a+.37, zb+.42, .02), on(a+.37, zb+.56, .02), on(a+.37, zb+.70, .02), on(a, zb+.70, .02), on(a-.37, zb+.70, .02), on(a-.37, zb+.56, .02)]
            es_tube(mb, fr+[fr[0]], .017, ES_BRASS, 5)
            for k in (.13, .06):
                D = [on(a, zb+.56-k, .024), on(a+k*1.5, zb+.56, .024), on(a, zb+.56+k, .024), on(a-k*1.5, zb+.56, .024)]
                es_tube(mb, D+[D[0]], .012, ES_CREAM, 4)
        if C.lod < 2: es_dome(mb, on(a+math.pi/6, zb+.56, .01), .035, ES_BRASS, (math.cos(a+math.pi/6), math.sin(a+math.pi/6), 0))
    for sg in (-1, 1):
        es_block(mb, R, (sg*.66, 0, zb+.70), (.14, .20, .18), ES_BRONZE, r=PLASTER, bev=.05); es_ring(mb, (sg*.72, 0, zb+.55), .14, .034, '#8E6830', 'y')
    zl = zb+.90
    es_rev(mb, ((.54, zl-.02, .8), (.56, zl+.04, 1.15), (.50, zl+.07, .8)), n, '#8E6830')
    es_rev(mb, ((.30, zl+.0, .35), (0, zl+.05, .5)), n, '#2A1C14')
    for i in range(L3(16, 8, 0)):
        a, q = R.uniform(0, 6.28), R.uniform(0, .3); c = Vector((math.cos(a)*q, math.sin(a)*q, zl+.06)); s_ = .045
        es_glow(mb, [c+Vector((s_, 0, 0)), c+Vector((0, s_, 0)), c+Vector((-s_, 0, 0)), c+Vector((0, -s_, 0)), c+Vector((0, 0, s_))], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], [R.uniform(.1, .8)]*5, [(1., .45, .14)]*5)
    dome = lambda t: (.49*math.cos(t*1.18), zl+.06+.40*math.sin(t*1.18))
    nb = L3(14, 10, 8)
    for i in range(nb):
        a = 2*math.pi*i/nb
        es_tube(mb, [(math.cos(a)*dome(j/5)[0], math.sin(a)*dome(j/5)[0], dome(j/5)[1]) for j in range(6)], .030, ES_BRONZE, L3(6, 4, 3))
    for t in (.0, .48, 1.0): r, z = dome(t); es_ring(mb, (0, 0, z), r, .032 if t != .48 else .024, ES_BRASS if t != .48 else ES_BRONZE, 'z', n)
    zt = dome(1.)[1]
    es_rev(mb, ((dome(1.)[0]+.02, zt-.02, .8), (.17, zt+.05, 1.1), (.09, zt+.08, .8), (.12, zt+.14, 1.1), (.07, zt+.19, .85)), L3(14, 10, 8), '#8E6830')
    es_dome(mb, (0, 0, zt+.19), .085, ES_JADE, (0, 0, 1), L3(10, 8, 6), 1.3); es_rev(mb, ((.04, zt+.29, .8), (.055, zt+.33, 1.2), (0, zt+.38, 1.2)), 8, ES_BRASS)
    for i in range(5):
        a = -math.pi/2+(i-2)*.33; es_dome(mb, (math.cos(a)*.20, math.sin(a)*.20, zt+.005), .055, ES_CREAM, (math.cos(a), math.sin(a), .8), 7, .7)
    sx, sy = .74, -.36
    with put(mb, sx, sy, .15): es_rev(mb, ((0, 0, .7), (.10, .0, .8), (.11, .045, 1.1), (.05, .06, .8), (0, .06, .8)), L3(12, 8, 6), ES_BRONZE)
    es_tube(mb, [(sx, sy, .20), (sx+.05, sy, .72)], .008, '#8A4A3A', 5); es_tube(mb, [(sx+.05, sy, .72), (sx+.062, sy, .86)], .010, '#9A948C', 5)
    es_glow(mb, [(sx+.052+c, sy+d, .868) for c, d in ((-.016, 0), (0, -.016), (.016, 0), (0, .016))], [(0, 1, 2, 3)], [1.]*4, [(1., .5, .2)]*4)
    for pts, col in (([(.66, -.42, .18), (.86, -.52, .165), (1.00, -.50, .09)], ES_WHITE), ([(.70, -.34, .175), (.92, -.30, .165), (1.05, -.22, .06)], '#C03A22'), ([(.60, -.46, .17), (.66, -.60, .09), (.80, -.66, .03)], '#3A9466')):
        es_cloth(mb, R, pts, .09, col, top=.3, sway=.004)
    for x, y, z, s_ in ((-.80, -.50, .16, .09), (-.75, .46, .16, .11), (.10, -.55, .16, .06), (.82, .48, .16, .08), (-.95, -.2, .02, .08)): es_moss(mb, R, (x, y, z), s_)
    es_grass(mb, R, [(-.98, -.35), (.95, .3), (-.3, -.62)], .6)
    return mb, [((-.90, -.57, -.2), (.90, .60, .16)), ((-.66, -.64, .16), (.66, .62, 1.62))]
def es_tablet(mb, R, x, y, z, w, h, cap, hang, tail=None):
    """Tavoletta votiva appesa: legno chiaro con cornice, cimasa tinta, foro, cordino e a volte un nastro. z = gancio."""
    top = z-hang; rz = R.uniform(-7, 7); ry = R.uniform(-4, 4)
    with put(mb, x, y, top, rz, 0, ry):
        es_poly(mb, [(-w/2, -h), (w/2, -h), (w/2, -h*.14), (w*.30, 0), (-w*.30, 0), (-w/2, -h*.14)], .045, R.choice(('#C08A52', '#B57E46', '#CC9A60')), R.uniform(.9, 1.05))
        with tint(mb, '#C9945C'): plank(mb, R, (0, -.006, -h*.58), (w*.84, .012, h*.66), long=0, bev=.004)
        if C.lod < 2:
            es_line(mb, [(-w*.42, -h*.91), (w*.42, -h*.91), (w*.42, -h*.25), (-w*.42, -h*.25), (-w*.42, -h*.91)], .014, -.015, '#7A4E2A')
            for q in (.45, .60, .74): es_line(mb, [(-w*.30, -h*q), (w*R.uniform(.05, .30), -h*q)], .008, -.016, '#8A6034')
        if cap: es_poly(mb, [(-w/2-.01, -h*.20), (w/2+.01, -h*.20), (w/2+.01, -h*.13), (w*.30, .012), (-w*.30, .012), (-w/2-.01, -h*.13)], .012, cap)
        if cap:
            with put(mb, 0, -.013, 0): es_poly(mb, [(-w/2-.01, -h*.20), (w/2+.01, -h*.20), (w/2+.01, -h*.13), (w*.30, .012), (-w*.30, .012), (-w/2-.01, -h*.13)], .012, cap, back=False)
        es_dome(mb, (0, -.014, -h*.09), .020, '#2A201A')
    col = R.choice(('#B83420', '#B83420', '#3A9466', '#E8E4D8'))
    es_tube(mb, [(x, y-.055, z+.075), (x-.022, y-.03, top+hang*.5), (x, y-.022, top-h*.09)], .011, col, L3(5, 4, 3)); es_tube(mb, [(x, y-.055, z+.075), (x+.022, y-.03, top+hang*.5), (x, y-.022, top-h*.09)], .011, col, L3(5, 4, 3))
    if hang > .12: es_knot(mb, (x, y-.04, top+hang*.45), .028, col)
    if tail: es_cloth(mb, R, [(x, y-.02, top-h+.01), (x+R.uniform(-.04, .04), y-.04, top-h-.14), (x+R.uniform(-.07, .07), y-.03, top-h-R.uniform(.26, .38))], .085, tail, top=top-h+.05, sway=.012)
def mountain_tablet_rack(R):
    """Rastrelliera delle tavolette dei desideri: due traverse su montanti di legno scuro, piastre rosse, contrafforti, piedi d'ardesia."""
    mb = MB(); X = 1.12
    for sg in (-1, 1):
        x = sg*X
        for k in range(2): es_slate(mb, R, (x, -.02, .075+k*.14), (.50-.08*k, .80-.20*k, .15), R.uniform(-6, 6))
        es_slate(mb, R, (x+sg*.30, -.26, .07), (.22, .26, .14), R.uniform(-30, 30))
        es_wood(mb, R, (x, 0, 1.35), (.17, .17, 2.30), '#7A5638', 2, bev=.022)
        es_wood(mb, R, (x, 0, 2.55), (.15, .15, .14), '#8A6844', 2, bev=.04)
        es_beam2(mb, R, (x, -.36, .34), (x, -.08, .92), .10, .11, ES_WOOD); es_beam2(mb, R, (x, .36, .34), (x, .08, .92), .10, .11, ES_WOOD)
        es_plate(mb, R, (x, -.10, .40), (.20, .04, .24), '#8A5C34', rivets=((0, -.025, .06), (0, -.025, -.06)))
        es_red(mb, R, (x, -.02, 2.26), (.24, .22, .30), chips=6); es_dome(mb, (x, -.135, 2.26), .045, ES_BRONZE)
        es_ring(mb, (x-sg*.0, -.11, 1.92), .042, .013, ES_BRONZE, 'y', L3(10, 8, 6))
        es_moss(mb, R, (x-.2, -.30, .15), .09); es_moss(mb, R, (x+.15, -.2, .29), .07)
    es_wood(mb, R, (0, -.02, 2.27), (2*X+.62, .14, .17), '#8A6844', 0, bev=.022)
    for sg in (-1, 1): es_red(mb, R, (sg*(X+.29), -.02, 2.27), (.10, .165, .195), chips=3, long=0)
    es_red(mb, R, (0, -.02, 1.36), (2*X+.06, .09, .12), chips=18, long=0)
    for x in (-.02, .60, -.66): es_ring(mb, (x, -.08, 1.36), .03, .010, ES_BRASS, 'y', L3(10, 8, 6))
    caps = (ES_GREEN, ES_RED, None, ES_GREEN, ES_RED, None)
    for i, x in enumerate((-1.30, -.66, -.02, .66, 1.30)):
        es_tablet(mb, R, x, -.13 if abs(x) < 1.2 else -.14, 2.27, .40 if abs(x) < 1.2 else .30, .50, (ES_GREEN, None, None, ES_GREEN, ES_RED)[i], .22+.04*(i % 2), (ES_WHITE, '#3A9466', None, '#B83420', '#3A9466')[i])
    for i, x in enumerate((-.56, .06, .66)):
        es_tablet(mb, R, x, -.14, 1.36, .44, .52, (None, None, ES_RED)[i], .16+.03*(i % 2), ('#B83420', '#3A9466', '#B83420')[i])
    for i, (x, z, c) in enumerate(((-.90, 2.22, ES_GREEN), (-.34, 2.18, None), (.34, 2.20, ES_RED), (.96, 2.16, None), (-.30, 1.32, ES_GREEN), (.40, 1.30, None))):
        es_tablet(mb, R, x, .06, z, .40, .48, c, .20+.05*(i % 3), R.choice((ES_WHITE, '#3A5E8E', None)))
    for x, col in ((-.64, '#B83420'), (-.04, ES_WHITE), (.32, '#3A9466'), (.70, ES_WHITE)):
        es_lash(mb, (x, -.02, 2.27), 'x', .085, .10, 2, .014)
        es_tube(mb, [(x-.02, -.10, 2.20), (x, -.11, 2.34), (x+.02, .0, 2.37), (x+.02, .07, 2.30)], .016, col, L3(5, 4, 3))
    es_cloth(mb, R, [(-X-.02, -.12, 1.30), (-X-.08, -.15, 1.02), (-X-.05, -.14, .70)], .11, '#3A9466', top=1.34)
    es_cloth(mb, R, [(.45, -.42, .06), (.66, -.50, .025), (.92, -.46, .02)], .11, '#3A9466', top=.1, sway=.008)
    es_slate(mb, R, (-.45, -.40, .045), (.22, .18, .09), 25)
    es_grass(mb, R, [(-1.45, -.3), (1.45, -.2), (-.85, .3), (.95, -.42)], .7)
    return mb, [((sg*X-.28, -.42, -.2), (sg*X+.28, .38, .30)) for sg in (-1, 1)]+[((sg*X-.11, -.11, .30), (sg*X+.11, .11, 2.62)) for sg in (-1, 1)]+[((-X, -.20, .60), (X, .10, 2.36))]
def es_limb(mb, R, pts, r0, r1, seed, col='#66472F'):
    """Ramo storto di legno vecchio a facce, con venature scure."""
    P_ = [Vector(p) for p in pts]; m = (len(P_)-1)*L3(3, 2, 1); Q = []
    for i in range(m+1):
        t = i/m*(len(P_)-1); a = min(int(t), len(P_)-2); u = t-a; p0, p1, p2, p3 = P_[max(0, a-1)], P_[a], P_[a+1], P_[min(len(P_)-1, a+2)]
        p = .5*((2*p1)+(p2-p0)*u+(2*p0-5*p1+4*p2-p3)*u*u+(3*p1-p0-3*p2+p3)*u**3); Q.append(p+Vector([n3((i*.29, k*7, seed), 1.)*r0*.45 for k in range(3)]))
    es_tube(mb, Q, [lerp(r0, r1, (i/m)**.8)*(1.22 if r0 > .13 else 1.08)*(1+.18*n3((i*.5, seed, 1), 1.)) for i in range(m+1)], col, L3(6, 5, 4), smooth=False, r=W_PAINT[seed % 4], jit=.20, seed=seed)
    if C.lod == 0:
        for i in range(1, m-1, 3):
            p, q = Q[i], Q[i+2 if i+2 <= m else m]; rr = lerp(r0, r1, (i/m)**.8); d = Vector((R.uniform(-.4, .4), -1, R.uniform(-.3, .3))).normalized()*rr*1.05
            es_tube(mb, [p+d, q+d*.9], .007, '#35231A', 3, caps=False)
    return Q
def es_wrap_ribbon(mb, R, p, d, r, col, tails=1, L=(.45, 1.1)):
    """Nastro annodato attorno a un ramo in p (direzione d) con i capi che pendono."""
    p, d = Vector(p), Vector(d).normalized(); s_ = d.orthogonal().normalized(); t = d.cross(s_); n = L3(10, 7, 5)
    o = getattr(mb, 't', None); mb.t = None; c = hx(col); vs = []
    for e in (-.07, .07): vs += [p+d*e+(s_*math.cos(2*math.pi*i/n)+t*math.sin(2*math.pi*i/n))*(r*1.14) for i in range(n)]
    mb.add(vs, [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)], [(.125, 0)]*(2*n), [tuple(min(1, z*(1.05 if i % 2 else .82)) for z in c) for i in range(2*n)], mat=3, smooth=False); mb.t = o
    k = p+Vector((0, -r*1.15, -r*.3))
    es_tube(mb, [k+Vector((0, 0, .045)), k, k+Vector((0, 0, -.045))], [.02, .045, .02], col, L3(6, 5, 4))
    for i in range(tails):
        ln = R.uniform(*L); sg = R.choice((-1, 1)) if tails == 1 else (-1, 1)[i % 2]; ln = min(ln, max(.2, k.z-.15))
        es_cloth(mb, R, [k, k+Vector((sg*R.uniform(.05, .18), -R.uniform(.02, .08), -ln*.35)), k+Vector((sg*R.uniform(.0, .26), R.uniform(-.08, .04), -ln*.72)), k+Vector((sg*R.uniform(.05, .34), R.uniform(-.1, .05), -ln))], R.uniform(.09, .14), col, top=k.z, sway=.04, m=max(3, int(ln/L3(.16, .28, .5))))
def mountain_wishing_tree(R):
    """Albero dei desideri: tronchi scuri intrecciati e piegati, rami a traversa, staffe laccate, telo bianco, decine di nastri rossi, verdi, bianchi e azzurri."""
    mb = MB()
    # basamento
    for i in range(22):
        a = 2*math.pi*i/22+R.uniform(-.08, .08); es_slate(mb, R, (math.cos(a)*1.45, math.sin(a)*.95, .09), (R.uniform(.38, .55), R.uniform(.34, .46), R.uniform(.15, .22)), math.degrees(a), jit=.14, bev=0 if i % 2 else .05)
    for x, y in ((-.9, -.2), (-.4, -.45), (.15, -.4), (.7, -.25), (-.6, .25), (.1, .2), (.75, .3), (-.15, -.05)):
        es_slate(mb, R, (x, y, .11), (.62, .50, .20), R.uniform(-20, 20), jit=.12)
    for x, y, sizes in ((1.22, -.30, ((.46, .17), (.36, .15), (.27, .13), (.18, .12))), (-1.22, -.35, ((.36, .14), (.27, .12), (.18, .11)))):
        with put(mb, 0, 0, .16): es_stack(mb, R, x, y, sizes, 8)
    # tronchi
    T1 = es_limb(mb, R, ((-1.15, -.10, .1), (-.72, -.02, 1.3), (-.55, .02, 2.5), (-.48, .0, 3.6), (-.05, -.02, 4.55), (.45, -.05, 5.15), (.75, -.08, 5.55)), .20, .10, 3)
    T2 = es_limb(mb, R, ((.25, -.30, .1), (-.20, -.14, 1.2), (-.62, .10, 2.25), (-.85, .12, 3.3), (-.90, .08, 4.3), (-1.10, .04, 5.0)), .18, .07, 8, '#5E412C')
    T3 = es_limb(mb, R, ((-.10, .45, .1), (-.25, .28, 1.6), (-.30, .16, 2.8), (-.05, .12, 3.9), (.25, .06, 4.8), (.20, .02, 5.6)), .17, .08, 5, '#4E3626')
    T4 = es_limb(mb, R, ((.95, .15, .1), (.45, .28, .7), (.05, .30, 1.5), (-.05, .20, 2.6), (.20, .10, 3.3)), .15, .09, 6, '#5E412C')
    es_limb(mb, R, ((-1.05, .30, .1), (-1.00, .25, 1.0), (-.92, .15, 2.0)), .11, .08, 2, '#523826')
    es_limb(mb, R, ((-.55, -.45, .1), (-.66, -.15, 1.1), (-.62, .0, 2.0)), .10, .07, 9, '#523826')
    es_limb(mb, R, ((-.20, .02, 2.4), (.30, -.05, 2.95), (.62, -.10, 3.05)), .085, .05, 11)
    # rami con le punte che risalgono
    B_ = [((-.55, -.06, 3.30), (-1.35, -.12, 3.35), (-2.00, -.16, 3.72), (-2.35, -.18, 4.20), .13, .05),
          ((-.50, -.05, 4.15), (-1.30, -.10, 4.45), (-1.90, -.08, 4.95), (-2.05, -.08, 5.45), .11, .045),
          ((-.20, -.10, 4.35), (.75, -.16, 4.20), (1.65, -.18, 4.35), (2.45, -.20, 4.95), .15, .05),
          ((.30, -.02, 5.00), (1.05, -.04, 4.95), (1.60, -.02, 5.20), (1.95, -.02, 5.65), .11, .045),
          ((-.55, .04, 2.45), (-1.20, .02, 2.55), (-1.75, -.02, 2.95), (-1.95, -.04, 3.30), .10, .045),
          ((.20, .05, 3.20), (.85, .0, 3.35), (1.20, -.04, 3.75), (1.38, -.06, 4.10), .09, .04)]
    Q_ = []
    for i, (a, b, c, d, r0, r1) in enumerate(B_): Q_.append((es_limb(mb, R, (a, b, c, d), r0, r1, 13+i, R.choice(('#66472F', '#5E412C', '#704E34'))), r0, r1))
    es_beam2(mb, R, (-1.15, -.22, 4.55), (.40, -.24, 4.62), .15, .15, '#66472F')
    es_beam2(mb, R, (-.95, -.14, 1.75), (.15, -.16, 1.62), .13, .12, '#66472F'); es_red(mb, R, (-.42, -.20, 1.68), (.46, .16, .15), 0, 6, long=0)
    # testa laccata
    with put(mb, .86, -.10, 5.78, 0, 0, 28):
        es_red(mb, R, (0, 0, 0), (.46, .40, .56), chips=14, long=2); es_red(mb, R, (0, 0, .30), (.40, .36, .08), chips=3, long=0)
        for p in ((-.15, -.21, .18), (.15, -.21, .18), (-.15, -.21, -.18), (.15, -.21, -.18)): es_dome(mb, p, .032, ES_BRASS)
    # staffe laccate ai nodi
    for x, z, a, sc in ((-.50, 3.30, 8, 1.0), (-.30, 4.35, 35, 1.15), (.34, 5.05, 50, .85), (-.62, 2.42, -5, .8), (.55, 4.22, -8, .7), (-1.85, 4.90, 40, .55), (.62, .42, -35, .9), (-.95, .62, 18, .75), (-1.55, 3.45, 30, .55), (1.62, 4.38, 35, .55)):
        with put(mb, x, -.26, z, 0, 0, -a, sc):
            es_poly(mb, [(-.26, -.12), (.05, -.24), (.26, -.06), (.20, .14), (.0, .10), (-.20, .20)], .10, ES_RED, .95)
            for p in ((-.16, .0, -.02), (.02, .0, -.14), (.15, .0, .04)): es_dome(mb, p, .034, ES_BRASS)
            if C.lod == 0: es_line(mb, [(-.22, .15), (-.02, .06), (.17, .10)], .018, -.004, '#E08060')
    for x, z in ((-.66, 1.95), (-.34, 4.0), (-.72, 3.2)): es_lash(mb, (x, -.02, z), 'z', .22, .24, 2, .028)
    es_ring(mb, (-.42, -.27, 2.72), .08, .022, ES_BRONZE, 'y'); es_ring(mb, (-.30, -.22, 1.20), .07, .020, ES_BRONZE, 'y')
    # telo bianco gettato sulla cima
    for pts, w in (([(-1.05, -.05, 4.45), (-.45, -.32, 4.80), (.05, -.30, 5.25), (.35, -.22, 5.62)], .34), ([(.30, -.28, 5.52), (.62, -.34, 5.30), (.66, -.35, 4.85)], .30), ([(-.55, -.30, 4.62), (-.85, -.36, 4.30), (-.98, -.30, 3.90)], .24)):
        es_cloth(mb, R, pts, w, '#D8DCE4', top=5.7, sway=.03, tail=False)
    with put(mb, .52, -.38, 5.34, 0, 0, 14):
        for dx, dz, a in ((0, 0, 0), (-.16, .06, 55), (.16, .08, -55), (-.06, -.16, 15), (.10, -.14, -20)):
            with put(mb, dx, -abs(a)*.0004, dz, 0, 0, a): es_poly(mb, [(0, -.20), (.09, -.04), (.07, .07), (0, .13), (-.07, .07), (-.09, -.04)], .03, ES_JADE, .9+.2*R.random()); es_line(mb, [(0, -.16), (0, .08)], .012, -.004, '#2C6A50')
    es_cloth(mb, R, [(.55, -.40, 5.15), (.92, -.42, 4.55), (1.10, -.40, 3.95)], .15, '#3A9466', top=5.2)
    for x, z in ((-2.20, 4.02), (1.90, 5.45), (-1.95, 5.10)): es_snow(mb, R, (x, -.10, z), .09)
    for x, y, z, s_ in ((-.15, -.05, 4.72, .16), (-1.45, -.12, 3.52, .12), (.95, -.18, 4.40, .14), (-1.30, -.10, 4.62, .10), (.45, -.06, 5.16, .10), (1.55, -.02, 5.28, .09)): es_snow(mb, R, (x, y, z), s_)
    # nastri sui rami
    cols = ('#C03A22', '#3A9466', '#E4E2D8', '#7E94AE', '#C03A22', '#3A9466', '#C03A22', '#E4E2D8')
    k = 0
    for bi, (Q, r0, r1) in enumerate(Q_):
        for t in ((.34, .55, .74, .92) if bi < 4 else (.45, .72, .93)):
            i = min(len(Q)-2, int(t*(len(Q)-1))); es_wrap_ribbon(mb, R, Q[i], Q[i+1]-Q[i], lerp(r0, r1, t**.8), cols[(k*3+bi) % len(cols)], 2 if (k % 3 and C.lod < 2) else 1, (.45, 1.15)); k += 1
    for Q, t, r, col, tl in ((T1, .30, .18, '#E4E2D8', 2), (T1, .52, .16, '#C03A22', 2), (T2, .40, .14, '#3A9466', 2), (T2, .72, .11, '#7E94AE', 1), (T3, .55, .13, '#E4E2D8', 1), (T4, .30, .13, '#C03A22', 1), (T1, .14, .20, '#C03A22', 2)):
        i = min(len(Q)-2, int(t*(len(Q)-1))); es_wrap_ribbon(mb, R, Q[i], Q[i+1]-Q[i], r, col, tl, (.6, 1.3))
    for (x, z), L, col in (((2.32, 4.82), .75, '#B8341F'), ((-1.62, 2.82), .65, '#8A6A40'), ((-.05, 4.55), 1.0, '#8A6A40'), ((-2.22, 4.05), .5, '#3A9466'), ((1.18, 4.22), .55, '#8A6A40')):
        es_tube(mb, [(x, -.24, z), (x+.02, -.26, z-L)], .012, col, 4)
        with put(mb, x+.02, -.27, z-L-.12):
            es_poly(mb, es_diamond(.17, .24), .035, ES_BRONZE); es_line(mb, es_diamond(.08, .11)+[(0, -.055)], .018, -.004, '#5CC49A')
        es_dome(mb, (x+.02, -.25, z-L-.27), .042, ES_JADE, (0, 0, -1), 6, 1.6)
    for pts, col in (([(-.5, -.75, .30), (-.9, -1.0, .08), (-1.35, -1.10, .03)], '#E4E2D8'), ([(.55, -.70, .26), (.85, -1.02, .05), (1.2, -1.08, .03)], '#E4E2D8'), ([(.0, -.62, .25), (.10, -1.00, .04), (-.16, -1.18, .03)], '#3A9466')):
        es_cloth(mb, R, pts, .15, col, top=.4, sway=.008)
    es_lash(mb, (-.20, -.14, 1.2), 'z', .24, .24, 2, .028)
    [es_moss(mb, R, (R.uniform(-1.6, 1.6), R.choice((-.8, -.55, .7))+R.uniform(-.1, .1), R.uniform(.12, .22)), R.uniform(.08, .16), R.choice((ES_MOSS, '#4C8A5C'))) for _ in range(L3(18, 8, 0))]
    [es_snow(mb, R, (R.uniform(-1.4, 1.4), R.uniform(-.7, .6), .23), R.uniform(.07, .14)) for _ in range(L3(8, 4, 0))]
    es_grass(mb, R, [(-1.75, -.3), (1.75, .1), (-.9, -1.0), (.9, .95), (1.5, -.75)], .9)
    return mb, [((-1.55, -1.02, -.2), (1.55, 1.02, .22)), ((-1.20, -.35, .22), (-.35, .40, 2.2)), ((-.45, -.45, .22), (.25, .55, 2.2)), ((-.95, -.25, 2.2), (.10, .30, 4.3))]
EIGHT_SIGNS = {f.__name__: f for f in (mountain_slate_lantern, mountain_lantern_garland, mountain_hanging_lantern, mountain_coal_brazier, mountain_torch_post, mountain_gong_stand, mountain_chime_post, mountain_bell_post, mountain_flag_pole, mountain_standing_stone, mountain_wishing_tree, mountain_ribbon_cairns, mountain_bowl_shelf, mountain_incense_burner, mountain_tablet_rack)}
