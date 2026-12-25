# Bottega dei cartai di Scrivenhold, pezzi del gruppo C (eseguito da hollow_plains_interiors.py).
# Banco del rilegatore, bancone e mensole degli inchiostri, torchietto, pelli a muro, lampada d'ottone.
sh_c_WOOD = ('#6E4A30', '#7E5638', '#5E3E28', '#76503A'); sh_c_TOP = ('#9A6A40', '#8E6038', '#A27246', '#94663E'); sh_c_HIDE = ('#A85A2C', '#8E4424', '#C07C42', '#9A4E2A', '#B46A36')
sh_c_BOOKS = ('#7A2E26', '#2E3E6E', '#5E3E28', '#8A5A34', '#3E5A4A', '#A8362A', '#6E4A5A', '#A07A44', '#454A60', '#7E4A2E'); sh_c_CORD = '#CDB07C'; sh_c_PAPER = ('#EADFC4', '#E2D4B4', '#F0E6CE', '#DCCBA6')
sh_c_INDIGO, sh_c_COBALT, sh_c_INK, sh_c_WAXR = '#2E3E6E', '#29458C', '#26262E', '#A8362A'
# ---------- aiuti
def sh_c_grid(mb, f, nu, nv, col, toward, cs=1., reg=None, uvf=None, smooth=True):
    """Superficie f(u, v) che guarda sempre verso la direzione data."""
    n = (f(.55, .5)-f(.45, .5)).cross(f(.5, .55)-f(.5, .45))
    with tint(mb, col): sheet(mb, f, nu, nv, reg or PLASTER, cs, uvf or (lambda u, v: (.2+.5*u, .2+.5*v)), n.dot(Vector(toward)) < 0, smooth)
def sh_c_board(mb, R, x0, x1, y0, y1, z1, t, col, n=18, wear=.005, chip=.0, stone_=False, bev=.010, ends=(0., 0.)):
    """Tavola lunga x0-x1 con gli spigoli consumati e scheggiati davvero (o lastra di pietra); z1 = piano di sopra."""
    sd = R.uniform(0, 50); reg = R.choice(S_PAINT if stone_ else WOODS); u0 = R.uniform(0, 1); q = R.uniform(.90, 1.); D = []
    for i in range(n+1):
        a, b = (wear*n3((i*.9, k, 0), 1.1, sd)*2 for k in (0, 7)); D.append((abs(a)+(chip*R.uniform(.4, 1) if R.random() < .16 else 0), abs(b)+(chip*R.uniform(.4, 1) if R.random() < .16 else 0)))
    def ring(i):
        x = lerp(x0, x1, i/n); a, b = D[i]; j = (ends[0] if i == 0 else 0)*R.uniform(-1, 1)+(ends[1] if i == n else 0)*R.uniform(-1, 1)
        return [Vector((x+j, y, z)) for y, z in ((y0+a+bev, z1), (y1-b-bev, z1), (y1-b*.6, z1-bev-b*.5), (y1-b*.3, z1-t+bev), (y1-bev, z1-t), (y0+bev, z1-t), (y0+a*.3, z1-t+bev), (y0+a*.6, z1-bev-a*.5))]
    G = [ring(i) for i in range(n+1)]; S_ = (1., .72, .90, .60, .55, .60, .90, .72); vs, fs, us, cs = [], [], [], []
    for k in range(8):
        b = len(vs)
        for i in range(n+1):
            for e, p in enumerate((G[i][k], G[i][(k+1) % 8])):
                vs.append(p); us.append(uv(reg, tri_wave(u0+p.x/2.1), .08+.84*(((p.y-y0)/(y1-y0)) if k in (0, 4) else (.1+.3*e+.05*k)))); cs.append(q*S_[k]*(1+.10*n3((p.x*3, p.y*5, k), 1., sd)))
        fs += [(b+2*i, b+2*i+2, b+2*i+3, b+2*i+1) for i in range(n)]
    p, r_ = [vs[i] for i in fs[0][:3]], None
    if (p[1]-p[0]).cross(p[2]-p[0]).z < 0: fs = [f[::-1] for f in fs]
    with tint(mb, col):
        mb.add(vs, fs, us, cs, smooth=False)
        for i, s_ in ((0, -1), (n, 1)): f = tuple(range(8)); e = (G[i][1]-G[i][0]).cross(G[i][3]-G[i][0]).x*s_; mb.add(G[i], [f if e > 0 else f[::-1]], [uv(reg if stone_ else ENDS[0], .3+.4*(p.y-y0)/(y1-y0), .3+.4*(z1-p.z)/t) for p in G[i]], [q*.92]*8, smooth=False)
def sh_c_loop(mb, c, r, t, col=IRONC, n=14, ax='z', k=5, ez=1.):
    """Anello leggero e continuo."""
    e = {'z': ((1, 0, 0), (0, 1, 0)), 'y': ((1, 0, 0), (0, 0, 1)), 'x': ((0, 1, 0), (0, 0, 1))}[ax] if isinstance(ax, str) else ax; a, b = Vector(e[0]), Vector(e[1]); c = Vector(c)
    tube(mb, [c+a*(r*math.cos(6.2832*i/n))+b*(r*ez*math.sin(6.2832*i/n)) for i in range(n+1)], t, col=col, n=k, reg=PLASTER, k=1, caps=False)
def sh_c_tie(mb, p, r, d, k=2, t=.0045, col=None, q=9):
    """Legatura di corda: k giri veri attorno all'asse d."""
    d = Vector(d).normalized(); a = d.orthogonal().normalized(); b = d.cross(a); p = Vector(p); tube(mb, [p+d*(t*1.9*(i/q-k/2))+(a*math.cos(6.2832*i/q)+b*math.sin(6.2832*i/q))*r for i in range(k*q+1)], t, col=col or sh_c_CORD, n=4, reg=PLASTER, k=1)
def sh_c_bolt(mb, c, d, r=.013):
    """Testa di bullone sfaccettata con la rondella."""
    c, d = Vector(c), Vector(d); rod(mb, c, c+d*r*.35, r*1.5, '#54525A', n=8); rod(mb, c+d*r*.35, c+d*r*1.1, r, IRONC, r*.8, 5)
def sh_c_pull(mb, x, y, z, w=.05, col=IRONC):
    """Maniglia a goccia con la sua piastrina; davanti verso -Y."""
    box(mb, random.Random(5), (x, y-.002, z), (w*1.7, .006, .026), col, 0, bev=.002); tube(mb, [(x-w/2, y-.004, z+.004), (x-w*.48, y-.020, z-.006), (x-w*.25, y-.024, z-.026), (x+w*.25, y-.024, z-.026), (x+w*.48, y-.020, z-.006), (x+w/2, y-.004, z+.004)], .0042, col=col, n=5, reg=PLASTER, k=2)
def sh_c_drawer(mb, R, x, y, z, w, h, col, pull=True):
    """Fronte di cassetto a specchio rialzato; y = piano davanti del mobile."""
    box(mb, R, (x, y-.008, z), (w, .020, h), tuple_hex(col, .92), 0, bev=.005); box(mb, R, (x, y-.021, z), (w-.05, .012, h-.045), tuple_hex(col, 1.08), 0, bev=.006); pull and sh_c_pull(mb, x, y-.027, z+.012, min(.06, w*.2))
def sh_c_door(mb, R, x, y, z, w, h, col, side=1):
    """Sportello a telaio con specchiatura, cerniere di ferro e pomolo."""
    s = .055; box(mb, R, (x, y+.002, z), (w-.02, .014, h-.02), tuple_hex(col, .86), 2, bev=.002); [box(mb, R, (x+q*(w-s)/2, y-.010, z), (s, .024, h), col, 2, bev=.006) for q in (-1, 1)]; [box(mb, R, (x, y-.009, z+q*(h-s)/2), (w-2*s+.004, .022, s), tuple_hex(col, .95), 0, bev=.005) for q in (-1, 1)]
    k = max(1, round((w-2*s)/.10)); [box(mb, R, (x-(w-2*s-.03)/2+(w-2*s-.03)*(i+.5)/k, y-.010, z), ((w-2*s-.03)/k-.003, .012, h-2*s-.03), tuple_hex(col, R.uniform(.98, 1.14)), 2, bev=.005) for i in range(k)]
    for q in (-1, 1): box(mb, R, (x-side*(w/2-.050), y-.024, z+q*(h/2-.11)), (.085, .006, .024), IRONC, 0, bev=.003); rod(mb, (x-side*(w/2-.002), y-.022, z+q*(h/2-.11)-.022), (x-side*(w/2-.002), y-.022, z+q*(h/2-.11)+.022), .007, IRONC, n=7)
    px = x+side*(w/2-.03); rod(mb, (px, y-.020, z+.05), (px, y-.040, z+.05), .007, BRASS, n=8); soft(mb, (px, y-.047, z+.038), (.024, .022, .024), BRASS, 2, 0, 9, 6)
def sh_c_book(mb, R, x, y, z, w, d, h, col, rz=0, lean=0, flat=False, gold=False):
    """Libro cucito: dorso tondo coi nervi verso -Y, tagli di carta in testa. flat = coricato."""
    with put(mb, x, y, z, rz, 0, 90 if flat else lean):
        r = min(w*.30, .016); A = [(-w/2, d/2), (-w/2, -d/2+r)]+[(-w/2*math.cos(math.pi*i/4), -d/2+r-r*math.sin(math.pi*i/4)) for i in range(1, 4)]+[(w/2, -d/2+r), (w/2, d/2)]; m = len(A)
        with tint(mb, col):
            q = [.86, .92, 1., 1.04, 1., .92, .86]; mb.add([(a, b, zz) for zz in (0, h) for a, b in A], [(i, i+1, m+i+1, m+i) for i in range(m-1)], [uv(PLASTER, .2+.1*i, .2+.5*j) for j in (0, 1) for i in range(m)], [c*(.85+.15*j) for j in (0, 1) for c in q])
            for zz, sg in ((h, 1), (0, -1)) if flat else ((h, 1),):
                e = .0045; P = [(-w/2, d/2), (-w/2, -d/2+r), (-w/2+e, -d/2+r), (-w/2+e, d/2)]; P2 = [(-a, b) for a, b in P]
                for F in (P, P2, A[1:-1]):
                    a = sum(F[i][0]*F[(i+1) % len(F)][1]-F[(i+1) % len(F)][0]*F[i][1] for i in range(len(F))); F = F if a*sg > 0 else F[::-1]; quad(mb, [(p[0], p[1], zz) for p in F], PLASTER, .85, [(.3, .3)]*len(F))
        for zz, sg in ((h-.004, 1), (.004, -1)) if flat else ((h-.004, 1),): e = .0045; F = [(-w/2+e, -d/2+r), (w/2-e, -d/2+r), (w/2-e, d/2), (-w/2+e, d/2)][::sg]; tn = tint(mb, '#E2D4B4'); tn.__enter__(); quad(mb, [(p[0], p[1], zz) for p in F], PLASTER, .92); tn.__exit__(None, None, None)
        F = [(-w/2+.004, d/2-.004, .004), (w/2-.004, d/2-.004, .004), (w/2-.004, d/2-.004, h-.004), (-w/2+.004, d/2-.004, h-.004)]; tn = tint(mb, '#D8C8A2'); tn.__enter__(); quad(mb, F[::-1], PLASTER, .9); tn.__exit__(None, None, None)
        B = A[1:-1]; k = 1.10
        for t in (.18, .50, .82):
            zz = h*t; o = [(a*k, (b+d/2-r)*1.25-d/2+r-.0012) for a, b in B]; n = len(B)
            with tint(mb, BRASS if gold and t != .50 else tuple_hex(col, 1.16)): mb.add([(a, b, zz+s_*.0045) for s_ in (-1, 1) for a, b in B]+[(a, b, zz+s_*.003) for s_ in (-1, 1) for a, b in o], [q for i in range(n-1) for q in ((2*n+i, 2*n+i+1, 3*n+i+1, 3*n+i), (3*n+i, 3*n+i+1, n+i+1, n+i), (i, i+1, 2*n+i+1, 2*n+i))], [uv(PLASTER, .3, .3)]*(4*n), [.7]*(2*n)+[1.08]*(2*n))
def sh_c_row(mb, R, x0, x1, y, z, hmax, rz=0):
    """Fila di libri col dorso in fuori, con qualche volume inclinato e un buco. In coordinate locali: x lungo la fila, dorsi verso -Y."""
    x = x0; last = None
    while x < x1-.03:
        w = R.uniform(.026, .056); h = min(hmax-.012, R.uniform(.19, .27)); d = R.uniform(.15, .19); c = R.choice([q for q in sh_c_BOOKS if q != last]); last = c
        if x+w > x1: break
        if R.random() < .10 and x+w+.06 < x1: sh_c_book(mb, R, x+w*.5+.002, y+d/2, z+.002, w, d, h*.95, c, 0, 9); x += w+.045; continue
        sh_c_book(mb, R, x+w/2, y+d/2+R.uniform(0, .012), z, w, d, h, tuple_hex(c, R.uniform(.88, 1.1)), gold=R.random() < .3); x += w+R.uniform(.001, .004)
def sh_c_pile(mb, R, x, y, z, k=3, s=1., rz=0):
    """Pila di libri coricati."""
    for i in range(k): w = R.uniform(.030, .048)*s; sh_c_book(mb, R, x+R.uniform(-.01, .01)-.11*s, y, z+w/2, w, .17*s, .22*s, R.choice(sh_c_BOOKS), 0, 0, True); z += w+.001
    return z
def sh_c_paper(mb, R, x, y, z, w=.17, d=.23, rz=0, col=None, curl=.012, n=4):
    """Foglio fatto a mano: orlo sfrangiato, angoli che si alzano, due facce."""
    sd = R.uniform(0, 40); J = [[R.uniform(-.004, .004) for _ in range(2)] for _ in range((n+1)**2)]; c = [curl*R.uniform(-.1, 1) for _ in range(4)]
    def f(u, v):
        i, j = min(n, max(0, round(u*n))), min(n, max(0, round(v*n))); q = J[i*(n+1)+j]; e = i in (0, n) or j in (0, n); b = sum(k*(a*o)**3 for k, a, o in zip(c, (u, 1-u, u, 1-u), (v, v, 1-v, 1-v)))
        return Vector((w*(u-.5)+(q[0] if e else 0), d*(v-.5)+(q[1] if e else 0), b+.0012*n3((u*3, v*3, 0), 1., sd)))
    col = col or R.choice(sh_c_PAPER)
    with put(mb, x, y, z, rz): sh_c_grid(mb, lambda u, v: f(u, v)+Vector((0, 0, .0016)), n, n, col, (0, 0, 1), lambda u, v: .94+.06*math.sin(7*u+5*v)); sh_c_grid(mb, f, n, n, col, (0, 0, -1), .72)
def sh_c_stack(mb, R, x, y, z, h=.06, w=.24, d=.32, rz=0, col=None):
    """Risma di fogli: strati sfalsati e orli mossi, foglio di sopra arricciato."""
    k = max(3, round(h/.014)); t = h/k
    for i in range(k): box(mb, R, (x+R.uniform(-.008, .008), y+R.uniform(-.008, .008), z+t*(i+.5)), (w*R.uniform(.95, 1.02), d*R.uniform(.95, 1.02), t*.92), col or R.choice(sh_c_PAPER), 0, Matrix.Rotation(math.radians(rz+R.uniform(-4, 4)), 4, 'Z'), .002)
    sh_c_paper(mb, R, x, y, z+h+.002, w, d, rz+R.uniform(-9, 9), None, .03); return z+h
def sh_c_hide(mb, R, x, y, z, s, col, rz=0, k=7, flat=1., ends=.30, wall=False, m=4, lift=.007):
    """Pelle conciata con la sagoma a lembi appuntiti e le rientranze tonde fra uno e l'altro; spessore vero, orlo scuro e piu' ruvido. wall = appesa sul piano XZ."""
    n = k*7; A = sorted((i+R.uniform(-.24, .24))/k for i in range(k)); H = [ends*R.uniform(.35, 1.3) for _ in range(k)]; sd = R.uniform(0, 60)
    def edge(u):
        for i in range(k):
            a, b = A[i], A[(i+1) % k]+(1 if i == k-1 else 0); q = u if u >= a else u+1
            if a <= q <= b: t = (q-a)/(b-a); return .70+H[i]*max(0, 1-2.3*t)**1.5+H[(i+1) % k]*max(0, 1-2.3*(1-t))**1.5+.05*math.sin(q*12.566+sd)+.020*math.sin(q*61)+.012*math.sin(q*139)
        return .60
    T = [0]+[.35+.65*(j/(m-1))**.7 for j in range(1, m)]+[1.008, .90]                                 # centro, orlo, sotto
    US = sorted(A+[i/n for i in range(n) if min(abs(((i/n-a+.5) % 1)-.5) for a in A) > .35/n]); US = [u % 1 for u in US]; US = sorted(US); N = len(US); vs, cs, us = [], [], []
    for j, t in enumerate(T):
        for u in US+[US[0]]:
            r = edge(u)*t*s; a = 2*math.pi*u; p = Vector((r*math.cos(a), r*math.sin(a)*flat, 0)); h = .006+lift*max(0, n3((p.x/s*1.8, p.y/s*1.8, 0), 1., sd)+.25)+(lift*.7*(t**5)*(1+math.sin(3*a+sd)) if j < m else 0); q = [.98, .98, .5][0 if j < m-1 else 1 if j == m-1 else 2]
            if j == m: h = max(.003, vs[-(N+1)][1 if wall else 2]*(-1 if wall else 1)-.004)
            if j == m+1: h = .0008 if not wall else .001
            vs.append(Vector((p.x, -h, p.y)) if wall else Vector((p.x, p.y, h))); cs.append(q*(1+.22*n3((p.x/s*3.2, p.y/s*3.2, 2), 1., sd))*(.74 if .93 < t <= 1.0 else 1)); us.append(uv(PLASTER, .5+.42*t*math.cos(a), .5+.42*t*math.sin(a)))
    w = N+1; F = [(j*w+i, (j+1)*w+i, (j+1)*w+i+1, j*w+i+1) for j in range(1, len(T)-1) for i in range(N)]+[(i, w+i, w+i+1) for i in range(N)]
    with put(mb, x, y, z, *((0, 0, rz) if wall else (rz,))), tint(mb, col): mb.add(vs, F, us, cs)
def sh_c_leatherroll(mb, R, p, q, r, col, tie=True, ends=(1, 1), flap=True):
    """Rotolo di pelle: spirale di testa in vista (ends), lembo che si scosta e legacci."""
    p, q = Vector(p), Vector(q); d = (q-p).normalized(); rod(mb, p+d*.004, q-d*.004, r, col, r*R.uniform(.92, 1.02), 12); a = d.orthogonal().normalized(); b = d.cross(a)
    for e, c, s_ in zip(ends, (p, q), (-1, 1)):
        if e: n = 17; rod(mb, c-d*s_*.004, c+d*s_*.0005, r*.93, tuple_hex(col, .50), n=12); tube(mb, [c+(a*math.cos(i*.80)+b*math.sin(i*.80))*(r*.90*(1-.88*i/n)) for i in range(n+1)], r*.06, col=tuple_hex(col, 1.12), n=3, reg=PLASTER, k=1)
    if flap:
        g0 = (Vector((0, 0, 1))-d*d.z).normalized(); h0 = d.cross(g0); g0, h0 = (h0, g0) if False else (g0, h0); f = lambda u, v, o=0.: p.lerp(q, .02+.96*u)+(g0*math.cos(.2+v*1.1)+h0*math.sin(.2+v*1.1))*(r*1.02+.002+o+.010*(1-v)**2+.003*math.sin(u*9)*(1-v)); o_ = f(.5, .3)-p.lerp(q, .5)
        sh_c_grid(mb, lambda u, v: f(u, v, .002), 6, 3, tuple_hex(col, 1.06), o_); sh_c_grid(mb, f, 6, 1, tuple_hex(col, .7), -o_)
    tie and [sh_c_tie(mb, p.lerp(q, t), r*1.05+.006, d, 2, .0045) for t in (.27, .73)]
def sh_c_feather(mb, R, p, a, lean, L=.28, w=.050, col='#EFE6D0', bend=.05, nib=True):
    """Penna d'oca: calamo che si incurva, barbe con le tacche, due facce. p = punta; a = direzione in pianta (gradi); lean = inclinazione dalla verticale."""
    with put(mb, *p, a, 0, lean):
        S = lambda v: Vector((bend*v*v, 0, L*v)); n = 9; tube(mb, [S(i/4) for i in range(5)], .0026, .0008, '#E2D2A8', 4, PLASTER, 1)
        nt = [R.random() < .22 for _ in range(2*n+2)]
        for sg in (-1, 1):
            W = [w*(.56 if sg > 0 else .44)*math.sin(math.pi*min(1, max(0, (v-.26)/.76)))**.55*(.62 if nt[(i+n*(sg > 0))] else 1) for i, v in enumerate(.26+.74*i/n for i in range(n+1))]; V = []
            for i in range(n+1): v = .26+.74*i/n; c = S(v); V += [c, c+Vector((sg*W[i], -.010*abs(W[i])/w, W[i]*.55))]
            F = [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(n)]; F = F if sg < 0 else [f[::-1] for f in F]; K = [q for i in range(n+1) for q in (.80, 1.)]
            for o, G in ((-.0008, [f[::-1] for f in F]), (.0008, F)):
                with tint(mb, col): mb.add([q+Vector((0, o, 0)) for q in V], G, [uv(PLASTER, .4, .4+.02*i) for i in range(len(V))], K)
def sh_c_bottle(mb, R, x, y, z, kind, col, h, r, stop='#C09058', ink=.75):
    """Vetro soffiato in cinque forme: tall, squat, flask, square, vial. La parte alta, vuota d'inchiostro, e' piu' chiara."""
    P = {'tall': ((.90, 0), (1, .04), (1.02, .30), (1, .52), (.72, .63), (.36, .72), (.32, .90), (.44, .92), (.44, .97), (.26, .98)), 'squat': ((.80, 0), (1, .10), (1.04, .34), (.92, .56), (.46, .70), (.42, .84), (.62, .88), (.62, .97), (.36, .98)),
         'flask': ((.55, 0), (.92, .10), (1.05, .30), (.84, .50), (.40, .64), (.30, .88), (.46, .91), (.44, .97), (.24, .98)), 'square': ((.96, 0), (1.04, .03), (1.04, .60), (.90, .68), (.42, .74), (.40, .90), (.56, .92), (.56, .98), (.34, .98)), 'vial': ((.85, 0), (1, .05), (1, .74), (.66, .82), (.62, .90), (.86, .92), (.86, .98), (.5, .98))}[kind]
    n = 4 if kind == 'square' else 12; o = getattr(mb, 'cls', None); mb.cls = GLAZE; prof = [(0, 0, .5)]+[(r*a*(1.25 if n == 4 else 1), h*b, .62 if b < .03 else .80 if b < ink*.55 else 1.02 if b < ink*.72 else 1.35) for a, b in P]
    with put(mb, x, y, z, R.uniform(-20, 20)+(45 if n == 4 else 0)): turn(mb, prof, col, reg=PLASTER, n=n if n > 4 else 8, rep=1) if n > 4 else sh_c_square(mb, prof, col)
    mb.cls = o; q = r*P[-1][0]*1.02
    if stop: turn(mb, [(q, h*.965, .7), (q*1.06, h*1.04, 1), (q*.86, h*1.065, 1.05), (0, h*1.065, 1)], stop, (x, y, z), PLASTER, 9)
def sh_c_square(mb, prof, col):
    """Bottiglia a pianta quadra con gli spigoli tagliati."""
    n = 8; V, K = [], []
    for r, z, q in prof: V += [(r*math.cos(a)*(1. if i % 2 else 1.), r*math.sin(a), z) for i, a in enumerate(math.pi/4*(j//2*2)+(-.20 if j % 2 == 0 else .20)*1. if False else math.pi/2*(j//2)+(-.18 if j % 2 == 0 else .18) for j in range(8))]; K += [q]*n
    with tint(mb, col): mb.add(V, [(n*j+i, n*j+(i+1) % n, n*j+n+(i+1) % n, n*j+n+i) for j in range(len(prof)-1) for i in range(n)], [uv(PLASTER, .4, .4)]*len(V), K, smooth=False)
def sh_c_inkwell(mb, x, y, z, s=1., col='#2A2A34', ink='#14141E', n=16):
    """Calamaio tozzo di coccio nero: spalla tonda, bocca larga, inchiostro dentro."""
    o = getattr(mb, 'cls', None); mb.cls = GLAZE; turn(mb, [(0, 0, .5), (.052*s, 0, .6), (.056*s, .008*s, .95), (.055*s, .034*s, 1), (.050*s, .044*s, 1.3), (.036*s, .052*s, .9), (.034*s, .060*s, .9), (.044*s, .066*s, 1.4), (.044*s, .073*s, 1.4), (.036*s, .074*s, 1.1), (.033*s, .058*s, .5)], col, (x, y, z), PLASTER, n); mb.cls = (0., .12); turn(mb, [(.034*s, .060*s, 1), (0, .060*s, 1)], ink, (x, y, z), PLASTER, n); mb.cls = o
def sh_c_lens(mb, R, x, y, z, rz=0, r=.052, col=BRASS):
    """Lente col cerchio d'ottone, vetro bombato e manico tornito, posata sul piano."""
    with put(mb, x, y, z, rz):
        tube(mb, [(r*math.cos(6.2832*i/18), r*math.sin(6.2832*i/18), .010) for i in range(19)], .0062, col=col, n=6, reg=PLASTER, k=1, caps=False); o = getattr(mb, 'cls', None); mb.cls = (0., .08); turn(mb, [(r*.96, .008, .80), (r*.80, .0125, .95), (r*.45, .0155, 1.0), (0, .0165, 1.08)], '#B9CDD0', n=20, reg=PLASTER); mb.cls = o
        rod(mb, (r+.002, 0, .010), (r+.022, 0, .010), .0050, col, n=8)
        with put(mb, r+.020, 0, .0125, 0, 0, 90): turn(mb, [(0, 0, .7), (.009, 0, .8), (.010, .006, 1), (.0065, .012, .8), (.0105, .040, 1), (.0115, .070, 1), (.008, .092, .9), (.0095, .100, 1), (0, .104, .9)], '#5E3A28', reg=W_PAINT[1], n=10)
def sh_c_spool(mb, x, y, z, col, s=1., lie=None):
    """Rocchetto di filo; lie = angolo se e' rovesciato sul piano."""
    with put(mb, x, y, z+(.022*s if lie is not None else 0), lie or 0, 90 if lie is not None else 0): turn(mb, [(0, 0, .6), (.021*s, 0, .75), (.022*s, .006*s, 1), (.013*s, .008*s, .7)], '#B98A56', reg=W_PAINT[1], n=9); turn(mb, [((.0187 if j % 2 else .0166)*s, (.008+.0076*j)*s, 1.05 if j % 2 else .66) for j in range(6)], col, reg=PLASTER, n=9); turn(mb, [(.013*s, .046*s, .7), (.022*s, .048*s, .9), (.021*s, .054*s, 1), (.005*s, .054*s, .9), (0, .050*s, .3)], '#B98A56', reg=W_PAINT[1], n=10)
def sh_c_awl(mb, x, y, z, rz, L=.15, wood='#8E4E2A', kind='awl'):
    """Punteruolo o coltello da rilegatore coricato: manico a pera, ghiera, ferro. Il manico tocca il piano, la punta pure."""
    r = .012; M = put(mb, x, y, z+r+.001, rz, 0, 90+(3.5 if kind == 'awl' else 0))
    with M:
        turn(mb, [(0, -.080, .8), (r*.80, -.076, .9), (r, -.060, 1), (r*.92, -.038, 1), (r*.55, -.012, .9), (r*.62, 0, 1), (r*.5, .001, .8)], wood, reg=W_PAINT[1], n=9); turn(mb, [(r*.62, -.004, .9), (r*.60, .010, 1), (0, .010, .9)], BRASS, reg=PLASTER, n=8)
        if kind == 'awl': rod(mb, (0, 0, .008), (0, 0, .008+L*.55), .0030, STEEL, .0005, 7)
        else:
            with tint(mb, STEEL): V = [(-.002-a, b, c) for a, b, c in ((-.0, -.009, .006), (.0, .009, .006), (.0, .011, L*.45), (.0, -.004, L*.62))]; mb.add(V+[(q[0]-.0025, q[1], q[2]) for q in V], [(0, 1, 2, 3), (7, 6, 5, 4)]+[(i, 4+i, 4+(i+1) % 4, (i+1) % 4) for i in range(4)], [uv(PLASTER, .4, .4)]*8, [1.]*4+[.8]*4, smooth=False)
def sh_c_bonefolder(mb, x, y, z, rz, L=.16):
    """Stecca d'osso per piegare i fogli."""
    n = 10; W = lambda t: .013*(1-.35*t)*min(1, (4.*min(t+.02, 1.03-t)*2)**.5); V, K = [], []
    for i in range(n+1): t = i/n; a = W(t); V += [((t-.5)*L, -a, .0015), ((t-.5)*L, -a*.6, .0052), ((t-.5)*L, a*.6, .0052), ((t-.5)*L, a, .0015)]; K += [.7, 1.05, 1.05, .8]
    with put(mb, x, y, z, rz), tint(mb, '#EDE2C6'): mb.add(V, [(4*i+k, 4*i+4+k, 4*i+5+k, 4*i+1+k) for i in range(n) for k in range(3)]+[(0, 1, 2, 3), (4*n+3, 4*n+2, 4*n+1, 4*n)], [uv(PLASTER, .4, .4)]*len(V), K)
def sh_c_scissors(mb, x, y, z, rz):
    """Forbici di ferro socchiuse, col perno e gli occhi."""
    with put(mb, x, y, z, rz):
        for s_ in (-1, 1):
            with put(mb, 0, 0, .0015+.0035*(s_ > 0), 9*s_):
                with tint(mb, STEEL): V = [(.0, -.007, 0), (.115, -.001*s_, 0), (.0, .007, 0), (.0, -.007, .003), (.115, -.001*s_, .003), (.0, .007, .003)]; mb.add(V, [(3, 4, 5), (2, 1, 0), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)], [uv(PLASTER, .4, .4)]*6, [.8]*3+[1.05]*3, smooth=False)
                tube(mb, [(.004, 0, .004), (-.030, s_*.004, .005), (-.046, s_*.006, .005)], .0045, col='#54525A', n=6, reg=PLASTER, k=2); c = (-.068, s_*.010); tube(mb, [(c[0]+.022*math.cos(6.2832*i/14), c[1]+.015*math.sin(6.2832*i/14), .005) for i in range(15)], .0040, col='#54525A', n=5, reg=PLASTER, k=1, caps=False)
        turn(mb, [(.006, .004, .8), (.005, .010, 1.1), (0, .011, 1.1)], BRASS, reg=PLASTER, n=9)
def sh_c_open_book(mb, R, x, y, z, rz=0, W=.225, H=.32):
    """Libro aperto: piatti di cuoio, due blocchi di pagine che scendono nella piega, tagli a strati, una pagina che si alza, segnalibro."""
    Z = lambda u: .014+.046*(1-math.exp(-u*8.5))-.020*u**1.6
    with put(mb, x, y, z, rz):
        for s_ in (-1, 1): box(mb, R, (s_*(W/2+.012), 0, .005), (W+.012, H+.018, .009), '#8A3E26', 1, bev=.003); [box(mb, R, (s_*(W+.006), sy*(H/2-.006), .0052), (.030, .032, .012), BRASS, 0, bev=.002) for sy in (-1, 1)]
        rod(mb, (0, -H/2-.006, .006), (0, H/2+.006, .006), .0085, '#7A3420', n=8)
        for s_ in (-1, 1):
            X = lambda u: s_*(.003+W*u); f = lambda u, v: Vector((X(u), H*(v-.5), Z(u)+.0015*math.sin(9*v+6*u))); sh_c_grid(mb, f, 14, 6, '#EFE4C8', (0, 0, 1), lambda u, v: (.62+.38*min(1, u*6))*(1-.10*max(0, 2*abs(v-.5)-.7)/.3)*(1+.03*math.sin(17*u+9*v)))
            k = 5
            for sy in (-1, 1): sh_c_grid(mb, lambda u, v: Vector((X(u)+s_*.008*(1-v)*u, sy*H/2, lerp(.0096, Z(u)+.0015*math.sin(4.5*(sy+1)+6*u), v))), 8, k*2, '#E0D0AC', (0, sy, 0), lambda u, v: .96 if round(v*k*2) % 2 else .66)
            sh_c_grid(mb, lambda u, v: Vector((X(1)+s_*.008*(1-v), H*(u-.5), lerp(.0096, Z(1)+.0015*math.sin(9*u+6), v))), 3, k*2, '#E0D0AC', (s_, 0, 0), lambda u, v: .96 if round(v*k*2) % 2 else .66)
            for i in range(9):                                                                          # righe vuote, tirate a punta secca
                v0 = .84-.082*i; sh_c_grid(mb, lambda u, v: (lambda q: f(q, v0+.0060*(v-.5))+Vector((0, 0, .0012)))(.17+(.70-.12*(i % 4 == 3))*u), 4, 1, '#B49A70', (0, 0, 1))
        P = lambda u, v: Vector((.004+W*.96*u, H*(v-.5)*.99, Z(u)+.002+.060*u**1.8*(.25+v)))
        sh_c_grid(mb, lambda u, v: P(u, v)+Vector((0, 0, .0016)), 10, 5, '#F2E8CE', (0, 0, 1), lambda u, v: .72+.28*min(1, u*5)); sh_c_grid(mb, P, 10, 5, '#E6D8B6', (0, 0, -1), .72)
        for sd in (0, 1): sh_c_grid(mb, lambda u, v: Vector((-.012+.009*u, -H/2-.050+.060*0+(H*.0+.052)*v-(.0), .0015+.040*v**2+.001*sd)), 1, 4, sh_c_WAXR, (0, -.5, 1) if sd else (0, .5, -1))
def sh_c_sewing_frame(mb, R, W=.68, H=.50):
    """Telaio da cucitura: base a cornice, due ritti, traversa tonda passante, corde tese ai chiavistelli, quinterni in cucitura e il filo."""
    w = '#7A4A2C'; w2 = '#8E5A34'; [box(mb, R, (0, y, .028), (W+.10, .060, .056), c, 0, bev=.009) for y, c in ((-.14, w2), (.14, w))]; [box(mb, R, (s_*(W/2+.01), 0, .034), (.075, .36, .066), w, 1, bev=.010) for s_ in (-1, 1)]; box(mb, R, (0, .015, .062), (W-.06, .22, .016), '#94623A', 0, bev=.004)
    for s_ in (-1, 1):
        x = s_*(W/2+.01); box(mb, R, (x, 0, .066+(H-.02)/2), (.056, .068, H-.02), w2, 2, bev=.010); box(mb, R, (x, 0, H+.053), (.050, .058, .020), w, 0, bev=.008); [seg(mb, R, (x, sy*.125, .070), (x, sy*.030, .185), (.034, .026), w, .006) for sy in (-1, 1)]; sh_c_bolt(mb, (x+s_*.028, 0, .12), (s_, 0, 0), .009)
    zb = H-.015; rod(mb, (-W/2-.10, 0, zb), (W/2+.10, 0, zb), .021, '#8A5632', n=12, reg=W_PAINT[1])
    for s_ in (-1, 1): x = s_*(W/2+.10); rod(mb, (x, 0, zb), (x+s_*.030, 0, zb), .031, w, .024, 12, W_PAINT[1])
    for i, x in enumerate((-.21, -.07, .07, .21)):                                                      # corde di cucitura tese
        sh_c_tie(mb, (x, 0, zb), .0235, (1, 0, 0), 2, .0046, sh_c_CORD); tube(mb, [(x, -.024, zb), (x+.001, -.060, .28), (x, -.092, .073)], .0042, col=sh_c_CORD, n=5, reg=PLASTER, k=2); box(mb, R, (x, -.096, .074), (.030, .012, .009), BRASS, 0, bev=.002)
        tube(mb, [(x+.010, .020, zb-.012), (x+.016, .028, zb-.05), (x+.012, .022, zb-.085-.02*(i % 2))], .0036, .0028, sh_c_CORD, 5, PLASTER, 2)
    for i in range(6): z = .071+.0105*i; y0 = -.076+.0035*i; c = sh_c_PAPER[i % 3]; box(mb, R, (0, y0+.082, z+.005), (.50-.004*(i % 2), .165, .0092), c, 0, bev=.004)   # quinterni gia' cuciti
    [box(mb, R, (x, -.076+.008, .103), (.012, .006, .060), '#C9B98C', 2, bev=.001) for x in (-.14, 0, .14)]
    sh_c_paper(mb, R, .02, .01, .1355, .47, .15, 2, '#F0E6CE', .02); tube(mb, [(.14, -.070, .13), (.20, -.13, .20), (.27, -.17, .12), (.31, -.215, .004), (.24, -.25, .003), (.30, -.29, .003)], .0014, col='#C4402E', n=4, reg=PLASTER, k=3)
    for s_ in (-1, 1): tube(mb, [(s_*(W/2+.052), 0, zb+.018), (s_*(W/2+.062), -.02, zb-.01), (s_*(W/2+.075), -.05, .22), (s_*(W/2+.026), -.085, .068)], .0055, col=sh_c_CORD, n=5, reg=PLASTER, k=3); sh_c_tie(mb, (s_*(W/2+.058), 0, zb), .0235, (1, 0, 0), 2, .0058, sh_c_CORD)
# ---------- i pezzi
def p_sh_brass_lamp(R, s=1.):
    """Lampada a olio da banco: piede largo a gradini, serbatoio basso con le modanature, becco zigrinato con la rotella, vetro a pera acceso e fiammella."""
    mb = MB()
    with put(mb, s=s):
        turn(mb, [(0, 0, .5), (.098, 0, .6), (.104, .006, .95), (.102, .015, 1.1), (.092, .021, .9), (.086, .024, .62), (.068, .036, .95), (.062, .050, 1), (.066, .056, 1.1), (.062, .062, .7), (.086, .072, .95), (.098, .080, 1.1), (.101, .090, 1.05), (.098, .100, .9), (.094, .102, .62), (.095, .108, .9), (.092, .116, 1.1), (.066, .128, 1.1), (.046, .133, .9), (.042, .136, .6), (.044, .143, 1.), (.040, .150, 1.1), (.034, .152, .7), (0, .152, .5)], BRASS, reg=PLASTER, n=30)
        sh_c_loop(mb, (.123, 0, .088), .022, .0045, BRASS, 18, 'y', 8); rod(mb, (.095, 0, .100), (.112, 0, .104), .0048, BRASS, n=7)
        rod(mb, (0, -.034, .142), (0, -.066, .142), .0028, BRASS, n=6); turn_y_at(mb, (0, -.066, .142), .0125, .006, '#A9793C')
        n = 18; Z = ((.151, .031, '#A8440E'), (.185, .047, '#EE8420'), (.219, .047, '#FFE9A6'), (.253, .029, '#FFBE4A'), (.300, .0165, '#B9520F'))
        with glow(mb, '#FFFFFF'):
            mb.t = None; V, K = [], []
            for z, r, c in Z: V += [(r*math.cos(6.2832*i/n), r*math.sin(6.2832*i/n), z) for i in range(n)]; K += [hx(c)]*n
            mb.add(V, [(n*j+i, n*j+(i+1) % n, n*j+n+(i+1) % n, n*j+n+i) for j in range(4) for i in range(n)], [uv(PLASTER, .4, .4)]*len(V), K, smooth=True)
        turn(mb, [(.030, .150, .8), (.036, .153, 1.1), (.035, .160, 1.), (.031, .160, .8)], BRASS, reg=PLASTER, n=20); turn(mb, [(.0165, .296, .8), (.0190, .299, 1.1), (.0185, .305, 1.1), (.0145, .305, .8), (.012, .299, .4), (0, .299, .4)], BRASS, reg=PLASTER, n=16); wick_flame(mb, 0, 0, .300, .95)
    return mb
def p_sh_binder_bench(R, L=3.0, w=1.1, h=.86, lamp=False):
    """Il banco grande del rilegatore: piano di tavoloni consumati, ripiano pieno di libri, rotoli di pelle sotto, cassetti in testa a destra; sopra il telaio, il libro aperto, le pelli e i ferri. Testa -X verso l'ingresso, come nella tavola."""
    mb = MB(); t = .095; W = sh_c_WOOD; n = 5; lx, ly = L/2-.17, w/2-.14; zu = h-t
    for i in range(n): y0 = -w/2+w*i/n; sh_c_board(mb, R, -L/2+R.uniform(0, .018), L/2-R.uniform(0, .018), y0+.0015, y0+w/n-.0015, h-R.uniform(0, .003), t, sh_c_TOP[i % 4], 18 if i in (0, n-1) else 8, .006 if i in (0, n-1) else .002, .012 if i in (0, n-1) else .004, ends=(.004, .004))
    for s_ in (-1, 1): [turn(mb, [(.012, 0, .8), (.011, .0025, 1), (0, .003, .95)], '#5E3E28', (s_*(L/2-.10+.012*(i % 2)), -w/2+w*(i+q)/n, h-.0015), W_PAINT[1], 9) for i in range(n) for q in (.28, .74)]
    # zampe, traverse, fasce, saette
    X3 = (-lx, .52, lx)
    for x in X3:
        for sy in (-1, 1):
            box(mb, R, (x, sy*ly, zu/2+.03), (.165, .165, zu-.06), W[int(x > 0)], 2, bev=.016); box(mb, R, (x, sy*ly, .045), (.205, .205, .09), W[2], 0, bev=.018)
            for z in (zu-.08, .40): sh_c_bolt(mb, (x+.03, sy*(ly+.0825), z), (0, sy, 0), .012)
        box(mb, R, (x, 0, zu-.075), (.10, 2*ly-.16, .145), W[3], 1, bev=.010)
    for x in (-lx,): [sh_c_bolt(mb, (x-.0825, sy*(ly-.02), z), (-1, 0, 0), .012) for sy in (-1, 1) for z in (.41, .56)]
    for sy in (-1, 1):
        for a, b in ((-lx, .52), (.52, lx)): box(mb, R, ((a+b)/2, sy*(ly+.02), zu-.055), (b-a-.165, .050, .110), W[3], 0, bev=.010); box(mb, R, ((a+b)/2, sy*(ly+.02), .385), (b-a-.165, .055, .070), W[1], 0, bev=.010); box(mb, R, ((a+b)/2, sy*(ly+.02), .115), (b-a-.165, .055, .070), W[1], 0, bev=.010)
        [curve_seg(mb, R, (x+q*.082, sy*(ly+.02), zu-.33), (x+q*.10, sy*(ly+.02), zu-.13), (x+q*.27, sy*(ly+.02), zu-.105), (.045, .040), W[0], 3) for x, q in ((-lx, 1), (.52, -1))]
    [box(mb, R, (-lx-.02, 0, z), (.055, 2*ly-.165, .075), W[1], 1, bev=.010) for z in (.385, .115)]; [curve_seg(mb, R, (-lx-.02, s_*(ly-.082), zu-.30), (-lx-.02, s_*(ly-.10), zu-.16), (-lx-.02, s_*(ly-.24), zu-.145), (.045, .040), W[0], 3) for s_ in (-1, 1)]
    for z in (.425, .150): [box(mb, R, (0, -ly+2*ly*(i+.5)/4, z-.014), (2*lx-.05, 2*ly/4-.004, .026), W[(i+1) % 3], 0, bev=.004) for i in range(4)]
    # libri: due fronti lunghi e la testata
    H_ = zu-.12-.425
    for sy in (-1, 1):
        with put(mb, 0, 0, 0, 0 if sy < 0 else 180): a, b = (-lx+.10, .42) if sy < 0 else (-.42, lx-.10); sh_c_row(mb, R, a, a+(b-a)*.60, -ly+.03, .425, H_); sh_c_stack(mb, R, a+(b-a)*.80, -ly+.24, .425, .13, .20, .22); zt = sh_c_pile(mb, R, a+(b-a)*.69, -ly+.13, .425, 3); [sh_c_spool(mb, a+(b-a)*(.80+.035*k), -ly+.06+.02*(k % 2), .425, c, 1.25) for k, c in enumerate(('#A8362A', '#2E3E6E'))]; sh_c_row(mb, R, a+(b-a)*.90, b, -ly+.03, .425, H_)
    with put(mb, -lx, 0, 0, -90): sh_c_row(mb, R, -.27, .27, .035, .425, H_)
    # sotto: rotoli di pelle, pelli piegate, assi
    for sy in (-1, 1):
        for k, x in enumerate((-1.02, -.55, -.10)):
            for j, (dy, dz) in enumerate(((0, 0), (.13, 0), (.065, .105))): r = .058-.004*j; sh_c_leatherroll(mb, R, (x-.20+.02*j, sy*(ly-.09-dy), .150+r+dz), (x+.20-.015*j, sy*(ly-.09-dy)+R.uniform(-.012, .012), .150+r+dz), r, sh_c_HIDE[(k+j+(sy > 0)) % 5], j == 2, (0, 0) if j == 1 else (k == 0, k == 2), j == 2)
    for k in range(4): r = .050; sh_c_leatherroll(mb, R, (-lx-.03+.02*k, -.17+.115*k, .150+r), (-lx+.13, -.17+.115*k, .150+r), r, sh_c_HIDE[(k*2) % 5], False, (1, 0))
    for j in range(5): box(mb, R, (.24+R.uniform(-.02, .02), R.uniform(-.02, .02), .150+.019+.040*j), (.24+.02*(j % 2), .70-.05*(j % 3), .034), W[j % 4], 1, Matrix.Rotation(R.uniform(-.06, .06), 4, 'Z'), .004)   # assicelle da piatti
    # cassettiera fra la terza e la seconda coppia di zampe
    a, b = .52+.0825, lx-.0825; cw = b-a; zc = .150; hc = zu-.115-zc
    for sy in (-1, 1):
        with put(mb, 0, 0, 0, 0 if sy < 0 else 180):
            xc = (a+b)/2*(-sy); box(mb, R, (xc, -ly+.05, zc+hc/2), (cw, .05, hc), W[2], 0, bev=.004); y = -ly+.024
            for z, hh in ((zc+.115, .185), (zc+.330, .185)): sh_c_drawer(mb, R, xc, y, z, cw-.05, hh, W[1])
    [box(mb, R, (lx+.02, -ly+.0825+(2*ly-.165)*(i+.5)/4, .40), (.040, (2*ly-.165)/4-.003, .50), W[(i*2) % 3], 2, bev=.006) for i in range(4)]
    # ---- sopra
    with put(mb, .62, .13, h, 82): sh_c_sewing_frame(mb, R)
    sh_c_open_book(mb, R, -.38, .20, h, -78)
    sh_c_inkwell(mb, -.92, .38, h, 1.15); sh_c_inkwell(mb, .27, -.10, h, .75, '#3A3A48', sh_c_INDIGO); sh_c_feather(mb, R, (.27, -.10, h+.035), 200, 28, .27, .046)
    for x, y, s, c, rz, k in ((-.86, -.26, .27, 1, 20, 9), (-.70, -.33, .24, 0, 75, 8), (.22, -.39, .20, 3, 130, 7), (.98, .20, .27, 2, 10, 9), (1.06, -.02, .19, 4, 60, 7)): sh_c_hide(mb, R, x, y, h+(.013 if c in (0, 4) else 0), s, sh_c_HIDE[c], rz, k, .86)
    for i, (x, y, a) in enumerate(((-1.22, .12, 20), (-1.16, .06, 65), (-1.25, .02, -20), (-.30, -.24, 12), (-.22, -.33, 70), (-.36, -.33, -25))): sh_c_paper(mb, R, x, y, h+.002+.006*(i % 3), R.uniform(.11, .15), R.uniform(.15, .19), a)
    sh_c_awl(mb, -1.12, .28, h, 160); sh_c_awl(mb, -.98, .13, h, 200, kind='knife', L=.20); sh_c_awl(mb, -.08, .02, h, 60, wood='#5E3A28'); sh_c_awl(mb, -.02, .06, h, 78, wood='#A0602E'); sh_c_awl(mb, .04, -.27, h, 20, kind='knife')
    sh_c_scissors(mb, -1.06, .42, h, 35); sh_c_bonefolder(mb, -.66, -.02, h, 70); sh_c_bonefolder(mb, .02, .20, h, -62, .14); sh_c_bonefolder(mb, 1.22, .40, h, 20); sh_c_lens(mb, R, .10, .06, h, -35)
    for x, y, c, s, l in ((-.12, -.20, '#A8362A', 1.45, None), (-.06, -.14, '#D8C8A0', 1.0, None), (.47, -.33, '#A8362A', 1.25, None), (.54, -.28, '#2E3E6E', 1.05, 35), (-.02, -.44, '#C99A3E', 1.0, 110)): sh_c_spool(mb, x, y, h, c, s, l)
    tube(mb, [(-.11, -.235, h+.03), (-.10, -.29, h+.003), (-.16, -.36, h+.0025), (-.08, -.41, h+.0025), (-.14, -.46, h+.0025)], .0014, col='#C4402E', n=4, reg=PLASTER, k=3)
    coil_ = [(.33+.046*(1+.10*math.sin(i*.9))*math.cos(6.2832*i/14), .33+.040*(1+.10*math.cos(i*.7))*math.sin(6.2832*i/14), h+.005+.0060*(i/14)) for i in range(40)]+[(.41, .30, h+.005), (.45, .33, h+.005)]; tube(mb, coil_, .0048, col=sh_c_CORD, n=4, reg=PLASTER, k=1)
    [box(mb, R, (x, y, h+.0055), (.030, .012, .008), sh_c_HIDE[i % 5], 0, Matrix.Rotation(a, 4, 'Z'), .002) for i, (x, y, a) in enumerate(((-.52, -.12, .4), (-.47, -.44, 1.2), (.36, -.22, 2.), (-1.34, -.30, .2), (.72, -.43, 1.)))]
    if lamp: merge(mb, p_sh_brass_lamp(R), 1.27, -.30, h)
    return mb
def p_sh_ink_counter(R, L=2.8, d=.64, h=.92):
    """Bancone degli inchiostri: lastre di pietra scheggiate su mobile di rovere con cassetti, sportelli e due vani a giorno; sopra carta, penne, ceralacca, sigilli, boccette e lente. Muro a y = 0."""
    mb = MB(); W = sh_c_WOOD; t = .080; zb = h-t; y = -d+.05; S = ('#A89C94', '#948A88', '#B2A69C'); x = -L/2
    for i, q in enumerate((.36, .33, .31)): sh_c_board(mb, R, x+.0015, x+L*q-.0015, -d-.015, -.004, h-R.uniform(0, .003), t, S[i], 10, .008, .016, True, .012, (.004, .004)); x += L*q
    B = (-L/2+.04, -L/2+.62, -L/2+1.16, -L/2+1.58, -L/2+2.00, L/2-.04); box(mb, R, (0, (y+.03)/2, .045), (L-.10, -y-.03, .09), W[2], 0, bev=.010); box(mb, R, (0, y+.02, .095), (L-.05, .06, .035), W[0], 0, bev=.010); box(mb, R, (0, y+.015, zb-.022), (L-.05, .05, .044), W[1], 0, bev=.008)
    for i, x in enumerate(B): box(mb, R, (x+(.0 if 0 < i < 5 else .03*(1 if i == 0 else -1)), y+.012, (zb+.09)/2), (.060, .060, zb-.10), W[i % 3], 2, bev=.010)
    for s_ in (-1, 1):
        X = s_*(L/2-.055); [box(mb, R, (X, y+.04+(-y-.05)*(i+.5)/4, (zb+.09)/2), (.040, (-y-.05)/4-.003, zb-.10), W[(i+1) % 3], 2, bev=.006) for i in range(4)]; [box(mb, R, (X+s_*.022, y/2+.01, z), (.022, -y-.03, .070), W[1], 1, bev=.007) for z in (.155, zb-.05)]
    box(mb, R, (0, -.02, (zb+.09)/2), (L-.12, .02, zb-.10), tuple_hex(W[2], .8), 0, bev=.002)
    for i in (0, 1, 4):                                                                                 # cassetto sopra e sportello sotto
        a, b = B[i]+(.060 if i == 0 else .030), B[i+1]-(.060 if i == 4 else .030); c = (a+b)/2; ww = b-a; sh_c_drawer(mb, R, c, y, zb-.135, ww-.008, .150, W[1]); box(mb, R, (c, y+.012, zb-.226), (ww, .045, .030), W[0], 0, bev=.005)
        if ww > .6: [sh_c_door(mb, R, c+q*ww/4, y, (zb-.245+.115)/2, ww/2-.006, zb-.245-.120, W[1], -q) for q in (-1, 1)]
        else: sh_c_door(mb, R, c, y, (zb-.245+.115)/2, ww-.008, zb-.245-.120, W[1], 1 if i else -1)
    for i in (2, 3):                                                                                    # vani a giorno
        a, b = B[i]+.03, B[i+1]-.03; c = (a+b)/2; box(mb, R, (c, y/2+.0, .465), (b-a+.02, -y-.03, .026), W[1], 0, bev=.005); box(mb, R, (c, y/2, .125), (b-a+.02, -y-.03, .024), W[1], 0, bev=.004)
        box(mb, R, (a-.022, y/2, .47), (.012, -y-.06, .68), W[2], 1, bev=.002); box(mb, R, (b+.022, y/2, .47), (.012, -y-.06, .68), W[2], 1, bev=.002)
        if i == 2: sh_c_row(mb, R, a+.005, c+.05, y+.05, .478, .30); [sh_c_bottle(mb, R, b-.045-.065*(k % 2), y+.08+.08*k, .478, q, cc, hh, .030) for k, (q, cc, hh) in enumerate((('squat', sh_c_INK, .10), ('vial', '#7A3A2A', .14)))]
        if i == 3: sh_c_pile(mb, R, c+.08, y+.14, .478, 4, 1.05); sh_c_stack(mb, R, c-.10, y+.19, .478, .10, .13, .24)
        if i == 2: zc = .137; [box(mb, R, (c+q*.130, y+.17, zc+.085), (.016, .22, .17), '#8A5E3A', 1, bev=.004) for q in (-1, 1)]; [box(mb, R, (c, y+.17+q*.11, zc+.030+.056*k), (.275, .014, .050), tuple_hex('#8A5E3A', R.uniform(.9, 1.1)), 0, bev=.004) for q in (-1, 1) for k in range(3)]; [scroll_ for scroll_ in [rod(mb, (c-.10+.034*k, y+.13+.05*(k % 2), zc+.01), (c-.11+.036*k, y+.15+.05*(k % 3), zc+.25+.03*(k % 3)), .016, sh_c_PAPER[k % 3], n=9) for k in range(7)]]
        if i == 3: [sh_c_leatherroll(mb, R, (c+q, y+.05, .137+.048+dz), (c+q, y+.36, .137+.048+dz),  .046, sh_c_HIDE[k], False, (1, 0), False) for k, (q, dz) in enumerate(((-.105, 0), (0, 0), (.105, 0), (-.05, .085), (.055, .085)))]
    # ---- sopra il piano, da sinistra a destra
    X = lambda q: -L/2+q; sh_c_stack(mb, R, X(.27), -.30, h, .085, .30, .40, 6)
    def vase(x, y, r, hh, col, k, fk, band=IRONC, mix=False):
        turn(mb, [(0, 0, .5), (r*.86, 0, .6), (r*.96, hh*.10, .9), (r*1.02, hh*.45, 1), (r*.94, hh*.80, 1), (r, hh*.96, 1.1), (r*.98, hh, 1.1), (r*.86, hh, .8), (r*.80, hh*.6, .3), (0, hh*.55, .2)], col, (x, y, h), PLASTER if col != W[0] else W_PAINT[1], 18); [sh_c_loop(mb, (x, y, h+hh*q), r*1.01, .0035, band, 16, k=4) for q in (.18, .78)] if band else None
        for j in range(k):
            a = 360*j/k+R.uniform(-20, 20); q = r*.35; p = (x+q*math.cos(math.radians(a)), y+q*math.sin(math.radians(a))*.8, h+hh*.56)
            if mix and j % 2: e = Vector((p[0]+.05*math.cos(math.radians(a)), p[1]+.04*math.sin(math.radians(a)), p[2]+R.uniform(.13, .17))); g = Vector(p); rod(mb, g, e, .0040, ('#B98A56', '#7A3A2A', '#C9A25A')[j % 3], .0050, 7, W_PAINT[1]); v = (e-g).normalized(); rod(mb, e, e+v*.014, .0062, BRASS, .0068, 8); rod(mb, e+v*.014, e+v*.046, .0078, '#4A3226', .0012, 8)
            else: sh_c_feather(mb, R, p, a, R.uniform(8, 20), fk*R.uniform(.88, 1.1), .050, R.choice(('#EFE6D0', '#E6D6B4', '#D8C8A8', '#C9B08A')), R.uniform(.03, .07))
    vase(X(.60), -.16, .062, .13, W[0], 7, .27); vase(X(.80), -.13, .052, .11, '#5A4640', 5, .24, None); vase(X(1.08), -.13, .056, .12, '#6E4A30', 8, .25, BRASS, True); vase(X(2.30), -.13, .050, .12, '#8A5A34', 6, .27, BRASS); sh_c_inkwell(mb, X(2.58), -.17, h, 1.25); [sh_c_feather(mb, R, (X(2.58), -.17, h+.06), a, 16, .27, .05, c) for a, c in ((30, '#EFE6D0'), (170, '#D8C8A8'))]
    def wax(x, y, r, hh, col, melt): turn(mb, [(0, 0, .5), (r*.80, 0, .6), (r, hh*.4, 1), (r*1.02, hh*.9, 1.15), (r*.96, hh, 1.2), (r*.84, hh*.92, .9), (r*.78, hh*.55, .6), (0, hh*.5, .7)], col, (x, y, h), PLASTER, 20); mb_c = getattr(mb, 'cls', None); mb.cls = (0., .22); turn(mb, [(r*.80, hh*.62, .9), (r*.5, hh*.66, 1.15), (0, hh*.64, 1.05)], melt, (x, y, h), PLASTER, 18); mb.cls = mb_c
    wax(X(.86), -.40, .070, .028, '#8E2E24', '#C2392B'); wax(X(1.02), -.47, .048, .022, '#54525A', '#A8362A'); wax(X(2.02), -.50, .062, .036, '#A8362A', '#C2392B'); wax(X(2.22), -.40, .072, .046, '#8E2A22', '#C2392B')
    [box(mb, R, (X(xx), yy, h+.0075), (.110, .015, .013), c, 0, Matrix.Rotation(a, 4, 'Z'), .003) for xx, yy, c, a in ((.95, -.30, '#A8362A', .3), (.98, -.275, '#C2392B', .5), (2.10, -.35, '#A8362A', -.4), (2.42, -.50, '#2E3E6E', .2))]
    for k, (xx, yy, c) in enumerate(((1.18, -.42, '#C99A3E'), (1.27, -.50, '#2C4C9A'), (1.33, -.39, '#3E6A4A'), (1.16, -.55, '#A8362A'), (1.41, -.48, '#26262E'))): turn(mb, [(0, 0, .5), (.030, 0, .7), (.040, .010, 1.1), (.038, .013, 1.1), (.030, .007, .8), (0, .006, .8)], BRASS, (X(xx), yy, h), PLASTER, 14); turn(mb, [(.029, .0075, .9), (.012, .015, 1.05), (0, .017, 1.1)], c, (X(xx), yy, h), PLASTER, 12, wob=.08)
    def sealstamp(x, y, wood, lie=None):
        with put(mb, x, y, h+(.018 if lie is not None else 0), lie or 0, 84 if lie is not None else 0): turn(mb, [(0, 0, .5), (.017, 0, .8), (.018, .008, 1.1), (.010, .014, .9), (.008, .022, 1), (.011, .026, 1.1), (.008, .028, .8)], BRASS, reg=PLASTER, n=14); turn(mb, [(.008, .028, .8), (.013, .046, 1), (.015, .062, 1.05), (.010, .076, 1), (0, .080, 1)], wood, reg=W_PAINT[1], n=12)
    sealstamp(X(1.54), -.44, '#5E3A28'); sealstamp(X(1.60), -.52, '#8E4E2A'); sealstamp(X(1.66), -.40, '#2A2622'); sealstamp(X(1.52), -.55, '#7A3A2A', 40)
    for xx, yy, q, c, hh, r, s_ in ((1.30, -.18, 'squat', sh_c_INK, .105, .042, '#C09058'), (1.42, -.14, 'square', sh_c_INDIGO, .120, .036, '#C09058'), (1.53, -.20, 'squat', '#7A5A34', .10, .038, sh_c_WAXR), (1.63, -.13, 'vial', '#A07A44', .15, .032, '#C09058'), (1.74, -.22, 'tall', '#8A6A3C', .16, .036, BRASS), (1.86, -.17, 'flask', sh_c_COBALT, .215, .054, '#C09058'), (1.98, -.23, 'tall', sh_c_INDIGO, .235, .046, sh_c_WAXR), (2.07, -.12, 'squat', sh_c_COBALT, .15, .052, '#C09058'), (2.16, -.24, 'square', sh_c_INK, .11, .038, sh_c_WAXR), (2.44, -.12, 'squat', sh_c_INK, .12, .044, '#C09058')): sh_c_bottle(mb, R, X(xx), yy, h, q, c, hh, r, s_)
    sh_c_inkwell(mb, X(.72), -.29, h, .95, '#2E3E6E', '#1C2A5E'); sh_c_inkwell(mb, X(1.78), -.36, h, .9); sh_c_lens(mb, R, X(1.86), -.50, h, 215, .060); [sh_c_paper(mb, R, X(xx), yy, h+.002+.003*i, .13, .17, a) for i, (xx, yy, a) in enumerate(((1.60, -.32, 70), (.58, -.48, 20), (.64, -.44, -30), (2.52, -.42, 15), (2.48, -.38, 60)))]; sh_c_feather(mb, R, (X(.50), -.50, h+.014), -12, 88, .26, .048); sh_c_awl(mb, X(2.62), -.50, h, 110, kind='knife'); [sh_c_spool(mb, X(xx), yy, h, c, 1.1, l) for xx, yy, c, l in ((1.12, -.30, '#A8362A', None), (1.18, -.27, '#C99A3E', 60))]
    return mb
def p_sh_ink_shelves(R, L=2.4, d=.25, gap=.50):
    """Due mensole a muro su saette curve, stipate di boccette blu, nere e ambra, libri e penne; sotto la seconda una pertica con pennelli, stecche e mazzi di penne. z = 0 e' il punto piu' alto; i piani stanno a -.38 e -.38-gap."""
    mb = MB(); W = sh_c_WOOD; Z = (-.38, -.38-gap)
    for j, z in enumerate(Z):
        [sh_c_board(mb, R, -L/2, L/2, -d+d*i/2+.001, -d+d*(i+1)/2-.001, z, .045, ('#8A5C38', '#7E5232')[i], 12, .004, .008 if i == 0 else 0, ends=(.004, .004)) for i in range(2)]; box(mb, R, (0, -.012, z-.075), (L-.10, .024, .060), W[0], 0, bev=.006)
        for x in (-L/2+.16, 0, L/2-.16):
            if j or x: box(mb, R, (x, -.020, z-.155), (.060, .040, .220), W[1], 2, bev=.008); box(mb, R, (x, -d*.46, z-.058), (.052, d*.86, .026), W[1], 1, bev=.006); curve_seg(mb, R, (x, -.030, z-.245), (x, -.050, z-.095), (x, -d+.045, z-.070), (.042, .034), W[0], 4)
    rows = ((('flask', '#3A3A44', .17, .046), ('square', sh_c_INK, .20, .036), ('tall', '#5A4640', .22, .040), ('tall', sh_c_INK, .23, .040), ('square', '#5E3E28', .17, .038), ('vial', '#7A5A34', .16, .032), ('tall', sh_c_COBALT, .31, .050), ('tall', sh_c_INDIGO, .27, .044), ('tall', sh_c_COBALT, .33, .048), ('squat', sh_c_COBALT, .14, .046), ('flask', sh_c_INDIGO, .22, .058), ('vial', '#A07A44', .15, .030), ('tall', '#8E4A3A', .23, .038), ('squat', sh_c_INK, .12, .044)),
            (('squat', sh_c_INK, .13, .048), ('vial', '#7E2E26', .16, .030), ('flask', '#6E5038', .20, .050), ('tall', '#4A4440', .21, .038), ('squat', sh_c_COBALT, .14, .050), ('tall', '#5A5A3E', .24, .040), ('square', sh_c_INDIGO, .16, .040), ('squat', sh_c_INK, .13, .046), ('tall', sh_c_COBALT, .25, .044), ('vial', '#8A4A2A', .13, .032)))
    x = -L/2+.36
    for k, (q, c, hh, r) in enumerate(rows[0]): x += r*1.12; sh_c_bottle(mb, R, x, -.10-.045*(k % 2)*(r < .05), Z[0], q, c, hh, r, ('#C09058', '#C09058', sh_c_WAXR, '#C09058', BRASS)[k % 5]); x += r*1.12+.022
    [sh_c_bottle(mb, R, xx, -.205, Z[0], 'squat', c, .075, .028) for xx, c in ((-.42, sh_c_INK), (.02, sh_c_INDIGO), (.36, sh_c_COBALT))]
    sh_c_row(mb, R, -L/2+.03, -L/2+.33, -.215, Z[0], .27); x = -L/2+.92; sh_c_row(mb, R, -L/2+.04, -L/2+.62, -.215, Z[1], .27); [rod(mb, (-L/2+.70+.045*(k % 3), -.21, Z[1]+.024+.040*(k//3)), (-L/2+.70+.045*(k % 3), -.03, Z[1]+.024+.040*(k//3)), .021, sh_c_PAPER[k % 4], n=9) for k in range(6)]
    for k, (q, c, hh, r) in enumerate(rows[1]): x += r*1.12; sh_c_bottle(mb, R, x, -.10-.05*(k % 2), Z[1], q, c, hh, r, ('#C09058', sh_c_WAXR, '#C09058', BRASS)[k % 4]); x += r*1.12+.020
    def vase(x, z, r, hh, col, k):
        turn(mb, [(0, 0, .5), (r*.8, 0, .6), (r, hh*.35, 1), (r*.86, hh*.75, 1), (r, hh, 1.15), (r*.86, hh, .8), (r*.7, hh*.6, .3), (0, hh*.55, .2)], col, (x, -.12, z), PLASTER, 16); sh_c_loop(mb, (x, -.12, z+hh*.80), r*.93, .003, BRASS, 14, k=4)
        for j in range(k): a = 180+180*j/max(1, k-1); sh_c_feather(mb, R, (x+r*.3*math.cos(math.radians(a)), -.12, z+hh*.57), a, R.uniform(5, 15), R.uniform(.20, .235), .045, R.choice(('#EFE6D0', '#E6D6B4', '#C9B08A')), R.uniform(.02, .05))
    vase(L/2-.13, Z[0], .052, .10, '#77757C', 5); vase(L/2-.13, Z[1], .050, .11, '#8A5A34', 5); sh_c_inkwell(mb, L/2-.27, -.14, Z[0], .85); sh_c_inkwell(mb, L/2-.27, -.13, Z[1], .85, '#2E3E6E', '#1C2A5E')
    # pertica degli attrezzi appesi
    zp = Z[1]-.150; yp = -.085; rod(mb, (-L/2+.20, yp, zp), (L/2-.20, yp, zp), .011, '#8A5C38', n=9, reg=W_PAINT[1]); xs = [-L/2+.30+(L-.60)*i/15 for i in range(16)]
    for i, x in enumerate(xs):
        if abs(x) < .06: continue
        z = zp-.030; tube(mb, [(x, yp, zp+.013), (x+.002, yp-.014, zp+.002), (x, yp-.010, zp-.020), (x, yp-.004, z-.008)], .0028, col=sh_c_CORD if i % 3 else IRONC, n=4, reg=PLASTER, k=1); y = yp-.006; k = i % 5
        if k in (0, 3): L_ = .17+.03*(i % 3); rod(mb, (x, y, z), (x, y, z-L_*.55), .0055, ('#8E4E2A', '#5E3A28', '#B98A56')[i % 3], .0078, 9, W_PAINT[1]); rod(mb, (x, y, z-L_*.55), (x, y, z-L_*.70), .0095, BRASS if i % 2 else '#77757C', .012, 10); turn(mb, [(0, -L_*1.08, .5), (.006, -L_*1.03, .7), (.014, -L_*.86, 1), (.012, -L_*.69, .9)], '#4A3226' if i % 2 else '#D8C8A0', (x, y, z), PLASTER, 10)
        elif k == 1: [sh_c_feather(mb, R, (x+.004*q, y-.004*abs(q), z+.01), 0 if q >= 0 else 180, 180-7*abs(q), .24, .042, ('#EFE6D0', '#D8C8A8', '#E6D6B4')[q % 3], .02) for q in (-2, 0, 2)]; sh_c_tie(mb, (x, y, z-.012), .010, (0, 0, 1), 2, .0036, sh_c_WAXR)
        elif k == 2: box(mb, R, (x, y, z-.085), (.026, .009, .17), '#EDE2C6', 2, bev=.004)
        else: rod(mb, (x, y, z), (x, y, z-.085), .010, '#8E4E2A', .012, 10, W_PAINT[1]); rod(mb, (x, y, z-.085), (x, y, z-.098), .008, BRASS, n=9); box(mb, R, (x, y, z-.140), (.024, .004, .085), STEEL, 2, bev=.0015)
    return mb
def p_sh_book_press(R):
    """Torchietto da tavolo: base e cappello di rovere, colonne passanti, vite di ferro con la leva, piatto che stringe tre libri fra le assicelle."""
    mb = MB(); w = '#7A4E30'; w2 = '#8E5E38'; box(mb, R, (0, 0, .034), (.56, .36, .052), w, 0, bev=.012); [box(mb, R, (s_*.235, 0, .012), (.070, .40, .024), '#5E3E28', 1, bev=.007) for s_ in (-1, 1)]; box(mb, R, (0, 0, .066), (.32, .32, .014), w2, 0, bev=.004)
    for s_ in (-1, 1): box(mb, R, (s_*.225, 0, .270), (.062, .090, .430), w2, 2, bev=.010); box(mb, R, (s_*.225, 0, .517), (.046, .070, .030), w, 2, bev=.010); [seg(mb, R, (s_*.225, q*.140, .058), (s_*.225, q*.045, .160), (.036, .028), w, .006) for q in (-1, 1)]; [sh_c_bolt(mb, (s_*.225, -.045, z), (0, -1, 0), .009) for z in (.10, .465)]
    box(mb, R, (0, 0, .465), (.57, .115, .080), w, 0, bev=.014); turn(mb, [(.046, 0, .8), (.046, .010, 1.1), (.032, .020, 1), (.030, .026, .9)], IRONC, (0, 0, .503), PLASTER, 16); box(mb, R, (0, -.060, .465), (.16, .008, .055), IRONC, 0, bev=.003); [sh_c_bolt(mb, (x, -.064, .465), (0, -1, 0), .007) for x in (-.058, .058)]
    z0, z1 = .300, .640; rod(mb, (0, 0, z0), (0, 0, z1), .0155, '#54525A', n=12); m = 13; tube(mb, [(.0185*math.cos(6.2832*i/9), .0185*math.sin(6.2832*i/9), z0+.012+(z1-z0-.050)*i/(9*m)) for i in range(9*m+1)], .0052, col='#77757C', n=4, reg=PLASTER, k=1)
    turn(mb, [(.020, 0, .8), (.034, .006, 1), (.036, .034, 1), (.022, .044, 1), (.012, .052, 1), (0, .054, 1)], IRONC, (0, 0, z1-.010), PLASTER, 16); rod(mb, (-.150, -.055, z1+.012), (.150, .055, z1+.012), .0088, IRONC, n=9); [soft(mb, (s_*.156, s_*.057, z1-.006), (.036, .036, .036), IRONC, 2, 0, 11, 8) for s_ in (-1, 1)]
    turn(mb, [(.050, 0, .8), (.052, .010, 1.1), (.030, .018, 1), (.026, .034, 1), (0, .034, .8)], IRONC, (0, 0, .276), PLASTER, 16); box(mb, R, (0, 0, .259), (.350, .300, .036), w2, 0, bev=.009)
    z = .0735
    for i, (t, c, a) in enumerate(((.052, '#7A2E26', 3), (.044, '#2E3E6E', -4), (.050, '#8A5A34', 2))):
        with put(mb, 0, 0, 0, a): sh_c_book(mb, R, -.120, 0, z+t/2, t, .190, .240, c, 0, 0, True, i != 1)
        z += t; box(mb, R, (0, 0, z+.005), (.285, .235, .009), '#B98A56', 0, bev=.002); z += .011
    sh_c_paper(mb, R, .02, -.145, .0745, .20, .09, 4); return mb
def p_sh_hide_rack(R, w=1.35):
    """Le pelli del rilegatore a muro: mensola coi rotoli legati, traversa a ganci e tre pelli che pendono con i lembi, piu' correggia e corde. z = 0 e' il punto piu' alto."""
    mb = MB(); W = sh_c_WOOD; zs = -.27; zr = zs-.16; d = .28; [sh_c_board(mb, R, -w/2, w/2, -d+d*i/2+.001, -d+d*(i+1)/2-.001, zs, .040, ('#8A5C38', '#7E5232')[i], 10, .004, .007 if not i else 0, ends=(.004, .004)) for i in range(2)]; sh_c_board(mb, R, -w/2, w/2, -.036, -.002, zr+.055, .110, W[1], 10, .003, .004)
    for x in (-w/2+.10, w/2-.10): box(mb, R, (x, -.022, zs-.17), (.062, .044, .26), W[0], 2, bev=.009); curve_seg(mb, R, (x, -.036, zs-.27), (x, -.055, zs-.085), (x, -d+.045, zs-.055), (.046, .036), W[0], 6)
    [sh_c_leatherroll(mb, R, (x-.19, y, zs+r+dz), (x+.19, y+q, zs+r+dz), r, sh_c_HIDE[c]) for x, y, r, dz, c, q in ((-.42, -.19, .056, 0, 0, .01), (-.41, -.075, .054, 0, 2, 0), (-.40, -.13, .050, .096, 1, .008), (.02, -.17, .062, 0, 3, -.01), (.05, -.06, .050, 0, 4, 0), (.44, -.14, .058, 0, 1, .012))]; sh_c_leatherroll(mb, R, (.30, -.13, zs+.166), (.56, -.15, zs+.158), .046, sh_c_HIDE[2])
    xs = (-.45, -.02, .41)
    for i, x in enumerate((-.60, -.45, -.235, -.02, .195, .41, .60)): tube(mb, [(x, -.036, zr+.020), (x, -.066, zr+.012), (x, -.090, zr-.012), (x, -.098, zr+.010), (x, -.100, zr+.022)], .0062, .0040, IRONC, 7, PLASTER, 3); sh_c_bolt(mb, (x, -.036, zr+.022), (0, -1, 0), .008)
    for (x, s, c, k, a), y in zip(((xs[0], .31, 0, 9, 14), (xs[1], .34, 2, 10, 40), (xs[2], .30, 1, 9, 75)), (-.070, -.052, -.074)): sh_c_wallhide(mb, R, x, y, zr+.005, s, s*2.35, sh_c_HIDE[c]); sh_c_wallhide(mb, R, x+.045, y+.020, zr-.004, s*.92, s*2.1, sh_c_HIDE[(c+3) % 5])
    for x, c in ((-.60, sh_c_CORD), (.60, sh_c_CORD)):
        for q in (0, 1, 2): tube(mb, [(x+.030*math.cos(6.2832*i/16)*(1+.18*q), -.094-.007*q, zr-.150+.02*q+.160*math.sin(6.2832*i/16)*(1+.04*q)) for i in range(17)], .0068, col=tuple_hex(c, 1-.07*q), n=5, reg=PLASTER, k=1, caps=False)
        sh_c_tie(mb, (x, -.100, zr-.150), .034, (0, 0, 1), 3, .0055, tuple_hex(c, .85))
    for x, c in ((-.235, '#5E3220'), (.195, '#7A3E24')): [seg(mb, R, (x+q*.012, -.098+.004*q, zr-.004), (x+q*.026, -.080, zr-.50-.05*q), (.016, .005), tuple_hex(c, 1+.1*q), .0015) for q in (-1, 0, 1)]
    return mb
def sh_c_wallhide(mb, R, x, y, z, w, h, col):
    """Pelle appesa per il collo a un gancio: si stringe in pieghe in alto, si apre sui fianchi e finisce in lembi a punta; due facce e orlo."""
    sd = R.uniform(0, 50); n, m = 24, 12; k = R.choice((2, 3)); T = [R.uniform(.35, 1.25) for _ in range(12)]; ph = R.uniform(.15, .4)
    def f(u, v):
        s_ = 2*u-1; a = abs(s_); side = 1+.18*math.sin(v*9+sd)*a; W = w*(.10+.46*min(1, v*1.9)**.7)*side+w*.16*math.exp(-((v-.30)/.07)**2)*a+w*.20*math.exp(-((v-.86)/.08)**2)*a
        g = u**(1+ph); c = (g*k) % 1; q = max(0, 1-2.*min(c, 1-c)); bot = 1-(.19*(1-q**1.5)*T[int(min(g, .999)*k)]+.06*a**3)*max(0, (v-.60)/.40)**1.3+.012*math.sin(g*37+sd)*v**6
        fold = (1-v)**1.2*.020*math.cos(s_*13+sd)+.012*math.sin(s_*5+v*3+sd)*min(1, v*3)
        return Vector((x+s_*W, y-.012-abs(fold)*1.0-.020*math.sin(math.pi*min(1, v*1.1))*(1-a*a), z-h*v*bot))
    cs = lambda u, v: (1+.20*n3((u*3, v*5, 0), 1., sd))*(.74 if min(u, 1-u) < .03 or v > .97 else 1)*(.80+.20*min(1, v*4))
    sh_c_grid(mb, lambda u, v: f(u, v)+Vector((0, -.0022, 0)), n, m, col, (0, -1, 0), cs); sh_c_grid(mb, lambda u, v: f(u, v)+Vector((0, .0022, 0)), n, m, tuple_hex(col, 1.12), (0, 1, 0), .62)
    E = [(0., j/m) for j in range(m+1)]+[(i/n, 1.) for i in range(1, n+1)]+[(1., 1-j/m) for j in range(1, m+1)]; V = [f(*e)+Vector((0, o, 0)) for e in E for o in (-.0022, .0022)]
    with tint(mb, tuple_hex(col, .7)): mb.add(V, [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(len(E)-1)], [uv(PLASTER, .4, .4)]*len(V), [.8]*len(V))
