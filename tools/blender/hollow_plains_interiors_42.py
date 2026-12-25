# Quinta revisione delle stanze, gruppo D (eseguito da hollow_plains_interiors.py): casa lunga, capanna fra le radici e sala delle ruote di Cedar Deep.
# Le tre stanze sono riscritte per intero (stesse porte e stesse misure in pianta) perche' cambiano muri, ossatura e disposizione. Una tavolozza ciascuna:
# casa lunga = tronchi rossi, verde bosco e coperte; capanna = pietra azzurra, muschio e ambra; sala delle ruote = legno chiaro, acqua, e in rosso tutto cio' che l'acqua muove.
D42_MOVE, D42_FIX, D42_SLATE, D42_WATER = '#A83E2A', '#B08C5C', ('#7488A4', '#647896', '#8496AE', '#5C6E8C'), ('#2F6E8A', '#4E98AC', '#D6ECEC')
D42_AMBER = ('#E08A1E', '#C8640E', '#F0A830', '#A8440A')
D42_LIT = ('#A84E08', '#8A3204', '#C06A0C', '#702404')                                                                                 # la stessa ambra col lume dietro: piu' cupa, perche' brilla da se'
THEMES['d42_inn'] = [['rag'], ['straw', 'crumbs']]                 # pochi: le cose da toccare le mette la stanza, dove hanno un motivo
THEMES['d42_herbs'] = [['crumbs'], ['leaves', 'leaves', 'pebbles']]
THEMES['d42_wood'] = [['shavings', 'nails', 'mallet', 'shavings', 'chisel'], ['shavings', 'shavings', 'nails', 'coil']]
@contextmanager
def d42_still():
    """Le candele e le stoviglie costruite qui dentro restano parte dell'arredo: non si prendono."""
    FIXED.insert(0, True)
    try: yield
    finally: FIXED.pop(0)
@contextmanager
def d42_cls(mb, c):
    o = getattr(mb, 'cls', None); mb.cls = c
    try: yield
    finally: mb.cls = o
def d42_mix(a, b, t): t = max(0., min(1., t)); return tuple(lerp(p, q, t) for p, q in zip(a, b))
# ---------- legno tagliato, corteccia, radici
def d42_disc(mb, r, col, n=48, m=20, wob=.03, seed=0, y=0.):
    """Testa di tronco nel piano XZ, guarda verso -Y: col(q, a) = tinta all'anello q (0 al midollo, 1 alla corteccia)."""
    R_ = lambda q, a: r*q*(1+wob*q*(math.sin(3*a+seed)+.6*math.sin(5*a+2*seed)+.4*math.sin(8*a+seed*3)))
    V = [(0, y, 0)]+[(R_(j/m, 6.2832*i/n)*math.cos(6.2832*i/n), y, R_(j/m, 6.2832*i/n)*math.sin(6.2832*i/n)) for j in range(1, m+1) for i in range(n)]
    o, mb.t = getattr(mb, 't', None), None
    mb.add(V, [(0, 1+i, 1+(i+1) % n) for i in range(n)]+[(1+(j-1)*n+i, 1+j*n+i, 1+j*n+(i+1) % n, 1+(j-1)*n+(i+1) % n) for j in range(1, m) for i in range(n)], [uv(PLASTER, .5+.4*p[0]/r, .5+.4*p[2]/r) for p in V], [hx(col(0, 0)) if isinstance(col(0, 0), str) else col(0, 0)]+[(lambda c: hx(c) if isinstance(c, str) else c)(col(j/m, 6.2832*i/n)) for j in range(1, m+1) for i in range(n)], smooth=False); mb.t = o
def d42_cedar(q, a, k=9., s=0.):
    """Legno di cedro in sezione: cuore salmone, alburno crema, un filo scuro alla fine di ogni stagione."""
    c = d42_mix(hx('#C9704A'), hx('#DC9A66'), q*1.4) if q < .70 else hx('#EBCB92'); d = (q*k+.10*math.sin(3*a+s)) % 1; e = 1.-.34*max(0., 1-abs(d-.86)/.16); return tuple(z*e*(.97+.05*math.sin(a*23+q*9)) for z in c)
def d42_log(mb, R, x0, x1, y, z, r, bark='#7A4A34', ends=(1, 1)):
    """Tronco steso lungo X: corteccia a solchi lunghi, teste segate con gli anelli."""
    n = 30; sd = R.uniform(0, 9); G = [R.uniform(.5, 1.) for _ in range(n)]; f = lambda u, v: (lambda a, q: Vector((lerp(x0, x1, v), y+q*math.cos(a), z+q*math.sin(a))))(6.2832*u, r*(.985+.05*n3((math.cos(6.2832*u)*2, math.sin(6.2832*u)*2, v*3), 1., sd)+(.035 if int(u*n+.5) % 2 else -.035*G[int(u*n+.5) % n])))
    with tint(mb, bark): sheet(mb, f, n, max(8, round((x1-x0)*7)), W_PAINT[1], lambda u, v: (.50 if int(u*n+.5) % 2 == 0 else 1.08)*(1+.35*n3((u*20, v*8, 1), 1., sd)), lambda u, v: (tri_wave(v*3), .1+.8*abs(2*u-1)), flip=False)
    for x, a, e in ((x0, -90, ends[0]), (x1, 90, ends[1])):
        if e:
            with put(mb, x, y, z, a): d42_disc(mb, r*.99, lambda q, b: d42_cedar(q, b, 7, sd), 30, 12, .02, sd)
def d42_root(mb, P, rr, col='#7A4E38', ribs=4, n=16, k=6, tw=2.2, deep=.17, seed=0):
    """Radice viva di cedro: costole che si avvitano, solchi scuri, raggio dato punto per punto."""
    Q = [Vector(p) for p in P]; Q = [Q[0]*2-Q[1]]+Q+[Q[-1]*2-Q[-2]]; C_, W = [], []
    for i in range(len(Q)-3):
        a, b, c, d = Q[i:i+4]; C_ += [.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3) for t in (j/k for j in range(k))]; W += [lerp(rr[i], rr[i+1], .5-.5*math.cos(math.pi*j/k)) for j in range(k)]
    C_.append(Q[-2]); W.append(rr[-1]); m = len(C_); vs, us, cs = [], [], []; N = (C_[1]-C_[0]).orthogonal().normalized(); L = 0.
    for i, p in enumerate(C_):
        T = (C_[min(i+1, m-1)]-C_[max(i-1, 0)]).normalized(); N = (N-T*N.dot(T)).normalized(); B = T.cross(N); L += (p-C_[i-1]).length if i else 0
        for j in range(n+1):
            a = 6.2832*(j % n)/n; g = math.cos(ribs*a+tw*L+seed)*.6+math.cos((ribs+3)*a-tw*1.7*L+seed)*.4; q = W[i]*(1+deep*g+.22*n3((p.x*1.5+math.cos(a), p.y*1.5+math.sin(a), p.z*1.5), 1.4, seed)); vs.append(p+(N*math.cos(a)+B*math.sin(a))*q); us.append(uv(W_PAINT[1], .1+.8*abs((L/1.6) % 2-1), abs(2*j/n-1))); cs.append(max(.42, .80+.34*g))
    w = n+1
    with tint(mb, col): mb.add(vs, [(i*w+j, i*w+j+1, (i+1)*w+j+1, (i+1)*w+j) for i in range(m-1) for j in range(n)]+[tuple(range(n))[::-1], tuple((m-1)*w+j for j in range(n))], us, cs)
def d42_blade(mb, L, w=.17, t=.007, pitch=.045, col=STEEL, dull=0.):
    """Lama da sega diritta lungo Z, denti verso -X, a due facce; dull = parte alta ancora da affilare."""
    k = round(L/pitch); P = [(w/2, 0), (w/2, L)]+[q for i in range(k, 0, -1) for q in ((-w/2+.028, L*i/k), (-w/2-.018, L*(i-.85)/k))]+[(-w/2+.028, 0)]; ctr = (w*.2, L/2)
    for s_ in (-1, 1):
        for i in range(k):
            z0, z1 = L*i/k, L*(i+1)/k; c = '#6A645E' if (i+.5)/k > 1-dull else col; V = [(w/2, s_*t/2, z0), (w/2, s_*t/2, z1), (-w/2+.028, s_*t/2, z1), (-w/2-.018, s_*t/2, z0+.15*L/k), (-w/2+.028, s_*t/2, z0)]
            with tint(mb, c): mb.add(V, [(0, 1, 2, 3, 4) if s_ > 0 else (4, 3, 2, 1, 0)], [uv(PLASTER, .4+p[0], .3+.3*p[2]) for p in V], [.86, .86, .95, 1.35, .95], smooth=False)
    with tint(mb, '#59636B'): mb.add([(w/2, -t/2, 0), (w/2, t/2, 0), (w/2, t/2, L), (w/2, -t/2, L)], [(0, 1, 2, 3)], [uv(PLASTER, .4, .4)]*4, [.8]*4, smooth=False)
# ==================================================================== sala delle ruote
def d42_stream_col(u, v, s=.0):
    """Il torrente visto dalla segheria: bosco in alto, acqua che scende verso chi guarda, massi e schiuma."""
    b = .40+.10*math.sin(u*2.6+.5)+.03*n3((u*9, 2, s), 1.)
    if v > b: return wood_col(u*.8+.1, (v-b)/(1-b)*.9, s)
    q = v/b; x = (u-.5)*(1.7-1.05*q); bank = abs(x-.10*math.sin(q*5)) > .42+.08*n3((q*6, x > 0, 3), 1.)
    if bank: return d42_mix(hx('#3E6A30'), hx('#8CB04E'), .5+n3((u*30, v*30, 1), 1.))
    k = n3((x*7, q*q*26, 5), 1.); c = d42_mix(hx('#2E7C98'), hx('#7CC4CC'), .35+q*.4+k); return d42_mix(c, hx('#F4FBF4'), 1.5 if k > .28 else 0) if n3((x*5, q*9, 9), 1.) < .30 else hx('#7A8290')
def d42_opening(mb, R, x, z, w, h, fr, col, step=.04):
    """Apertura senza vetri sulla parete (coordinate di muro): paesaggio luminoso, cornice di travi, davanzale."""
    with put(mb, x, -.115, z):
        WINDOWS.append((mb.M.copy(), w, h)); o = getattr(mb, 'sky', False); mb.sky = True; nx, ny = max(6, round(w/step)), max(6, round(h/step))
        with glow(mb, '#FFFFFF'): mb.t = None; mb.add([(-w/2+w*i/nx, 0, h*j/ny) for j in range(ny+1) for i in range(nx+1)], [(j*(nx+1)+i, j*(nx+1)+i+1, (j+1)*(nx+1)+i+1, (j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)], [uv(PLASTER, .4, .4)]*((nx+1)*(ny+1)), [col(i/nx, j/ny) for j in range(ny+1) for i in range(nx+1)], smooth=False)
        mb.sky = o
    [box(mb, R, (x+s_*(w/2+.06), -.10, z+h/2), (.14, .20, h+.12), fr, 2, bev=.02) for s_ in (-1, 1)]; box(mb, R, (x, -.11, z+h+.07), (w+.42, .23, .16), fr, 0, bev=.026); box(mb, R, (x, -.13, z-.05), (w+.30, .28, .09), fr, 0, bev=.022)
def d42_boards(mb, R, w, h, cols, z0=0.):
    """Parete della segheria: tavole larghe chiare con i coprigiunti, sopra uno zoccolo di pietra che tiene lontana l'acqua."""
    with tint(mb, '#5E564A'): quad(mb, [(0, .025, z0), (w, .025, z0), (w, .025, z0+h), (0, .025, z0+h)], PLASTER, .8)
    n = max(1, round(w/.30)); k = w/n
    for i in range(n): box(mb, R, (k*(i+.5), 0, z0+h/2), (k-.012, .045, h), R.choice(cols), 2, bev=.006); box(mb, R, (k*i+.015, -.030, z0+h/2), (.045, .022, h), tuple_hex(cols[0], .86), 2, bev=.004) if i else None
    if z0 < .1:
        with tint(mb, '#39404A'): both(mb, [(0, -.046, 0), (w, -.046, 0), (w, -.046, .455), (0, -.046, .455)], [(0, 1, 2, 3)], [uv(PLASTER, .3, .3), uv(PLASTER, .7, .3), uv(PLASTER, .7, .6), uv(PLASTER, .3, .6)], [.8]*4)
        with tint(mb, D42_SLATE[0]): stone_field(mb, R, 0, w, .10, .44, .085, row=(.17, .17), wd=(.24, .42))
        box(mb, R, (w/2, -.060, .462), (w, .13, .045), tuple_hex(cols[0], .74), 0, bev=.010)
def d42_gear(R, rp, n, W=.12, arms=6, col=D42_MOVE, teeth='#E6C48A'):
    """Ruota dentata, asse X, un dente esatto su +Y: corona verniciata a due strati, denti di carpine chiaro, razze, mozzo e cerchi di ferro."""
    mb = MB(); T = 6.28319; m = max(8, n//4)
    if arms:
        for i in range(m): a = T*i/m; sh_B_arc(mb, rp-.185, rp-.045, -W/2, W/2, a+.004, a+T/m-.004, 3, tuple_hex(col, R.uniform(.90, 1.08)), .012, W_PAINT[i % 4]); [sh_B_nail(mb, W/2+.001, (rp-.115)*math.cos(a+q), (rp-.115)*math.sin(a+q), 1, .015) for q in (T/m*.25, T/m*.75)]
        for i in range(arms):
            with put(mb, rx=360*i/arms+11): sh_B_ext(mb, [(.10, -.085), ((rp-.16), -.055), ((rp-.16), .055), (.10, .085)], -W*.32, W*.32, tuple_hex(col, .86+.05*(i % 2)), .010, W_PAINT[i % 4], lambda p: (p[1]*.9, .5+p[2]*3.))
    else: sh_B_turnx(mb, [(0, -W/2, .7), (rp-.06, -W/2, .85), (rp-.045, -W/2+.012, 1), (rp-.045, W/2-.012, 1), (rp-.06, W/2, .95), (0, W/2, 1)], col, n=26, reg=W_PAINT[2])
    for i in range(n): sh_B_ext(mb, sh_B_tooth(rp, n, T*i/n, .046, .052, .006), -W*.46, W*.46, tuple_hex(teeth, R.uniform(.88, 1.06)), .006, W_PAINT[i % 4], lambda p, i=i: (.1+.07*(i % 9)+p[0]*.6, .3+p[1]*.4+p[2]*.3))
    q = .15 if arms else .105; sh_B_turnx(mb, [(0, -W/2-.05, .6), (q*.85, -W/2-.05, .7), (q, -W/2-.03, 1), (q, W/2+.03, 1), (q*.85, W/2+.05, .9), (0, W/2+.05, .9)], tuple_hex(col, .74), n=18, reg=W_PAINT[2]); [sh_B_arc(mb, q-.004, q+.012, s*(W/2+.018)-.012, s*(W/2+.018)+.012, 0, T, 18, IRONC, .003, PLASTER) for s in (-1, 1)]; return mb
def d42_shaft(L, r, col=D42_MOVE, rings=()):
    """Albero di trave, asse X da 0 a L, cerchiato di ferro; la testa davanti porta una borchia fuori centro che fa vedere il giro."""
    mb = MB(); sh_B_turnx(mb, [(0, 0, .6), (r, 0, .8), (r, L, 1), (0, L, .95)], col, n=10, reg=W_PAINT[1]); [sh_B_arc(mb, r*.95, r+.012, x-.022, x+.022, 0, 6.28319, 16, IRONC, .003, PLASTER) for x in (*rings, L-.03)]; sh_B_nail(mb, L, 0, r*.5, 1, r*.22); return mb
def d42_water_wheel(R, r1=1.32, r0=1.02, w=.62, n=20):
    """Ruota a cassette, asse X: due corone rosse, fondo e pale scure di acqua, otto razze per fianco; le bocche delle cassette guardano in su dal lato che scende."""
    mb = MB(); T = 6.28319; dk = ('#5A4436', '#66503E', '#4E3C32')
    for s in (-1, 1):
        for i in range(12): a = T*i/12; sh_B_arc(mb, r0-.02, r1, min(s*w/2, s*(w/2-.055)), max(s*w/2, s*(w/2-.055)), a+.003, a+T/12-.003, 3, tuple_hex(D42_MOVE, R.uniform(.82, 1.0)), .010, W_PAINT[i % 4]); [sh_B_nail(mb, s*(w/2+.001), 1.17*math.cos(a+q), 1.17*math.sin(a+q), s, .018) for q in (.10, .42)]
        for i in range(8):
            with put(mb, rx=45*i+6): sh_B_ext(mb, [(.12, -.055), (r0+.03, -.045), (r0+.03, .045), (.12, .055)], min(s*(w/2-.07), s*(w/2-.13)), max(s*(w/2-.07), s*(w/2-.13)), tuple_hex(D42_MOVE, .80), .008, W_PAINT[i % 4], lambda p: (p[1]*.8, .5+p[2]*3.))
    for i in range(n):
        a = T*i/n; b = a-.17; p, q = (r0*math.cos(a), r0*math.sin(a)), ((r1-.01)*math.cos(b), (r1-.01)*math.sin(b)); d = Vector((q[0]-p[0], q[1]-p[1])).normalized()*.014; sh_B_ext(mb, [(p[0]+d.y, p[1]-d.x), (q[0]+d.y, q[1]-d.x), (q[0]-d.y, q[1]+d.x), (p[0]-d.y, p[1]+d.x)], -w/2+.05, w/2-.05, dk[i % 3], .004, W_PAINT[i % 4])
        sh_B_arc(mb, r0-.02, r0+.01, -w/2+.05, w/2-.05, a+.002, a+T/n-.002, 1, dk[(i+1) % 3], .004, W_PAINT[2])
    [soft(mb, (s*(w/2-.02), 1.2*math.cos(a), 1.2*math.sin(a)-.03), (.09, .22, .07), R.choice(MOSSC), 2, .3, 8, 5) for s in (-1, 1) for a in (R.uniform(0, T) for _ in range(9))]
    sh_B_turnx(mb, [(0, -w/2-.03, .6), (.17, -w/2-.03, .8), (.19, -w/2, 1), (.19, w/2, 1), (.17, w/2+.03, 1), (0, w/2+.03, .9)], '#5A4436', n=18, reg=W_PAINT[2]); [sh_B_arc(mb, .185, .206, x-.022, x+.022, 0, T, 20, IRONC, .003, PLASTER) for x in (-w/2+.05, w/2-.05)]; return mb
def d42_flow(mb, f, a, b, fast=1., k=5., foam=lambda u, v: 0.):
    """Acqua: superficie lucida a due facce con le striature della corrente e la schiuma dove serve."""
    c0, c1, c2 = (hx(c) for c in D42_WATER)
    def col(u, v): q = n3((v*k, u*k*.45*fast, 7), 1.); c = d42_mix(c0, c1, .5+1.1*q); return d42_mix(c, c2, (max(0, q-.10)*2.6)+foam(u, v))
    o, mb.t = getattr(mb, 't', None), None
    with d42_cls(mb, (0., .06)): [sheet(mb, (lambda u, v, e=e: f(u, v)+Vector((0, 0, -.004*e))), a, b, PLASTER, col, lambda u, v: (.3+.2*u, .3+.2*v), flip=bool(e)) for e in (0, 1)]
    mb.t = o
def d42_race(R, X, Y, xw, zw, yk=2.72):
    """Dove passa l'acqua: canale di legno dal torrente sul muro della gora, cateratta, vasca di pietra sotto la ruota e scolo nel muro."""
    mb = MB(); xl = xw-1.42; cap = '#8E9AAC'; y0, y1 = 2.94, 3.50; ST = D42_SLATE
    def face(x0, x1, y, z0, z1, rz=0, col=ST[0]):
        with put(mb, x0, y, 0, rz), tint(mb, col): stone_field(mb, R, 0, x1, z0, z1, .11, row=(.18, .28), wd=(.26, .50))
    face(-X, xl-.10+X, 2.86, 0, 1.30, 0, ST[1]); face(xl-.10, Y-2.86, 2.86, .20, 1.30, 90, ST[0]); box(mb, R, ((-X+xl-.10)/2, (2.80+Y)/2, .65), (xl-.12+X, Y-2.84, 1.26), '#4A505C', 0, bev=.01)
    n = 6; [sh_B_block(mb, R, (lerp(-X, xl-.06, (i+.5)/n), 2.99, 1.335), ((xl-.06+X)/n-.012, .42, .09), tuple_hex(cap, R.uniform(.88, 1.06)), .018) for i in range(n)]
    xr = .86; face(xl-.10, xr-xl+.10, yk, 0, .40, 0, ST[2]); face(xr, Y-yk, yk, 0, .40, 90, ST[2]); box(mb, R, ((xl+xr)/2-.05, (yk+Y)/2, .10), (xr-xl+.05, Y-yk-.10, .20), '#3E4652', 0, bev=.01)
    k = 7; [sh_B_block(mb, R, (lerp(xl-.10, xr+.06, (i+.5)/k), yk+.03, .43), ((xr-xl+.16)/k-.012, .28, .08), tuple_hex(cap, R.uniform(.88, 1.08)), .018) for i in range(k)]; [sh_B_block(mb, R, (xr-.05, lerp(yk+.18, Y, (i+.5)/2), .43), (.28, (Y-yk-.18)/2-.01, .08), tuple_hex(cap, R.uniform(.9, 1.05)), .018, 1) for i in range(2)]
    d42_flow(mb, lambda u, v: Vector((lerp(xl-.10, xr, u), lerp(yk+.10, Y, v), .30+.012*math.sin(u*34+v*5))), 46, 10, 1.2, 8., lambda u, v: max(0, 1-abs(u-.10)/.10)*.8+.3*max(0, u-.85))
    for i in range(5): box(mb, R, (lerp(-X, xl, (i+.5)/5), (y0+y1)/2, 1.415), (.12, .86, .09), '#6A5846', 1, bev=.012)                 # canale: traverse, fondo, sponde, acqua
    [box(mb, R, ((-X+xl)/2, lerp(y0, y1, (i+.5)/3), 1.485), (xl+X, (y1-y0)/3-.004, .045), ('#7E6A52', '#8A745A', '#74624C')[i], 0, bev=.006) for i in range(3)]; [box(mb, R, ((-X+xl)/2, y, 1.62), (xl+X, .045, .30), '#8A745A', 0, bev=.010) for y in (y0-.01, y1+.01)]
    d42_flow(mb, lambda u, v: Vector((lerp(-X, xl, u), lerp(y0+.01, y1-.01, v), 1.655-.030*u+.006*math.sin(u*40+v*6))), 34, 6, 1., 6., lambda u, v: .5*max(0, u-.85)*6)
    F_ = lambda u, v: Vector((xl+.22*u**.75*(1+.10*math.sin(v*13)), lerp(y0+.03, y1-.03, v), 1.625-.42*u*u-.02*math.sin(v*17)))
    def G_(u, v): a = 6.28319*u; k = 1+.10*math.sin(5*a)+.05*math.sin(11*a+4*v); return Vector((xl+.20+.05*v+(.055+.045*v)*k*math.cos(a), (y0+y1)/2+(.215+.03*v)*(1+.04*math.sin(7*a))*math.sin(a), 1.235-(.94+.02*math.sin(9*a))*v))  # il salto: una colonna piena, non un telo
    fc = lambda u, v: d42_mix(d42_mix(hx('#1E5A72'), hx('#5AA6BC'), .45+1.5*n3((math.cos(6.28319*u)*4, math.sin(6.28319*u)*9, v*.6), 1.)), hx('#A9CFD6'), .08+.8*v**4)          # nell'ombra della ruota l'acqua schiarisce da se', poco: senza, sembra pietra
    with glow(mb, '#FFFFFF'):
        mb.t = None; sheet(mb, G_, 40, 14, PLASTER, fc, lambda u, v: (.3+.2*u, .3+.2*v), flip=True); [sheet(mb, (lambda u, v, e=e: F_(u, v)+Vector((.010*e, 0, .010*e))), 10, 14, PLASTER, lambda u, v: d42_mix(fc(v*.5, .2), hx('#1E5A72'), .5*(1-u)), lambda u, v: (.3+.2*u, .3+.2*v), flip=bool(q)) for q, e in enumerate((1, -1))]
        [soft(mb, (xl+.24+.13*math.cos(k*2.4)*(1+.35*(k % 3)), (y0+y1)/2+.27*math.sin(k*2.4), .30), (.13+.03*(k % 3), .15, .05+.02*(k % 2)), ('#86B8C4', '#A9CFD6')[k % 2], 2, .2, 9, 5) for k in range(14)]
    xg = xl-1.05                                                                                                                       # cateratta: ritti, paratoia mezza alzata, leva
    for y in (y0-.09, y1+.09): box(mb, R, (xg, y, 1.86), (.10, .10, 1.10), D42_FIX, 2, bev=.014)
    box(mb, R, (xg, (y0+y1)/2, 2.42), (.14, .98, .12), D42_FIX, 1, bev=.018); box(mb, R, (xg, (y0+y1)/2, 1.93), (.045, y1-y0-.02, .42), '#6A5846', 1, bev=.008); box(mb, R, (xg, (y0+y1)/2, 2.40), (.06, .08, .82), '#6A5846', 2, bev=.008)
    [rod(mb, (xg-.034, (y0+y1)/2, 2.16+.075*i), (xg+.034, (y0+y1)/2, 2.16+.075*i), .010, IRONC, n=6) for i in range(8)]; seg(mb, R, (xg+.06, y1-.10, 2.56), (xg+.06, y0-.42, 2.02), (.055, .055), '#C09A64', .012); lash(mb, (xg+.06, y0-.36, 2.05), .040, (0, -.8, -.7), 4, .008)
    with put(mb, .46, Y-.02, 0):                                                                                                         # scolo
        with tint(mb, '#1E242C'): mb.add([(.24*math.cos(math.pi*i/12), -.012, .44+.24*math.sin(math.pi*i/12)) for i in range(13)]+[(-.24, -.012, .28), (.24, -.012, .28)], [tuple(range(13))+(13, 14)], [uv(PLASTER, .4, .4)]*15, [.6]*15, smooth=False)
        for i in range(9): a = math.pi*(i+.5)/9; box(mb, R, (.30*math.cos(a), -.05, .44+.30*math.sin(a)), (.13, .12, .115), tuple_hex(cap, R.uniform(.85, 1.05)), 0, Matrix.Rotation(-a, 4, 'Y'), .018)
        [rod(mb, (x, -.035, .28), (x, -.035, .44+(.0576-x*x)**.5), .010, IRONC, n=6) for x in (-.14, -.05, .05, .14)]
    mossy(mb, R, [(xl-.10, 2.80, 1.38), (-3.9, 2.80, 1.38), (-1.9, yk-.02, .47), (.3, yk, .47), (xr+.02, 3.2, .47), (-3.4, 2.76, .62), (-1.2, yk-.08, .20), (-4.5, 2.76, 1.0)], 1.2); return mb
def d42_train(R, xw, zw, yw, xs, zs, yl):
    """La catena della forza, tutta in rosso: ruota ad acqua, albero basso, ruota dentata, pignone, albero alto, disco a manovella, biella."""
    mb = MB(); rp, n, rq, k = .85, 34, .30, 12; yg = 2.42; th = math.degrees(math.atan2(zs-zw, xs-xw)); fx = D42_FIX; pad = '#8A6C46'
    sh_B_on(mb, d42_water_wheel(R), xw, yw, zw, 4); sh_B_on(mb, d42_shaft(1.86, .092, D42_MOVE, (.10, 1.10, 1.55)), xw, 3.88, zw, 25)
    sh_B_on(mb, d42_gear(R, rp, n), xw, yg, zw, th); sh_B_on(mb, d42_gear(R, rq, k, .15, 0, '#8E3424'), xs, yg, zs, th+180+180/k); sh_B_on(mb, d42_shaft(2.70-yl-.13, .062, D42_MOVE, (.10, 1.05, 2.72, 3.2)), xs, 2.70, zs, 40)
    for y, z0 in ((2.68, .47), (2.08, 0.)):                                                                                              # sostegni dell'albero basso
        box(mb, R, (xw, y, (z0+zw-.10)/2), (.20, .16, zw-.10-z0), fx, 2, bev=.02); box(mb, R, (xw, y, zw-.10), (.34, .17, .16), pad, 0, bev=.02); tube(mb, [(xw-.12, y, zw-.03), (xw-.10, y, zw+.09), (xw, y, zw+.125), (xw+.10, y, zw+.09), (xw+.12, y, zw-.03)], .020, col=IRONC, n=6, reg=PLASTER, k=3)
    box(mb, R, (xw, 2.08, .06), (1.0, .20, .12), pad, 0, bev=.02); [seg(mb, R, (xw+s_*.42, 2.08, .10), (xw+s_*.08, 2.08, .78), (.09, .09), fx, .014) for s_ in (-1, 1)]; box(mb, R, (xw, 3.80, zw-.10), (.36, .20, .20), pad, 0, bev=.02)
    for y in (2.68, 0.):                                                                                                                 # sostegni dell'albero alto, appesi alle travi
        [box(mb, R, (xs+s_*.11, y, (zs-.10+3.24)/2), (.06, .12, 3.34-zs), fx, 2, bev=.010) for s_ in (-1, 1)]; box(mb, R, (xs, y, zs-.11), (.32, .15, .09), pad, 0, bev=.014)
    a = math.radians(-60); px, pz = xs+.17*math.cos(a), zs+.17*math.sin(a)
    with put(mb, xs, yl+.10, zs): turn_y_at(mb, (0, .03, 0), .245, .055, D42_MOVE); ring_rod(mb, (0, -.030, 0), .235, .010, IRONC, 26, 'y'); turn_y_at(mb, (0, -.024, 0), .075, .03, '#54525A'); soft(mb, (-.10, -.030, .12), (.10, .03, .10), '#54525A', 2.4, 0, 10, 6)
    rod(mb, (px, yl+.09, pz), (px, yl-.075, pz), .026, '#54525A'); seg(mb, R, (px, yl, pz+.06), (xs, yl, 2.09), (.060, .095), D42_MOVE, .014); [seg(mb, R, (lerp(px, xs, q)-.012, yl, lerp(pz, 2.12, q)+.03), (lerp(px, xs, q)+.012, yl, lerp(pz, 2.12, q)-.03), (.072, .108), IRONC, .004) for q in (.08, .82)]; return mb
def d42_saw(R, xs, yl, xa=-4.72, xb=2.30, x0=-2.95, x1=.18, r=.285):
    """La sega: telaio fisso di travi chiare, telaio mobile rosso con tre lame, carrello su rotaie, tronco mezzo intero e mezzo gia' in assi, cricchetto che lo fa avanzare."""
    mb = MB(); fx, dk = D42_FIX, '#8A6C46'; zc = 1.08
    [box(mb, R, (lerp(xa+.1, xb-.1, i/13), yl, .035), (.15, 1.16, .07), '#7E6A52', 1, bev=.014) for i in range(14)]
    for y in (yl-.42, yl+.42): box(mb, R, ((xa+xb)/2, y, .105), (xb-xa, .11, .08), dk, 0, bev=.012); box(mb, R, ((xa+xb)/2, y, .165), (xb-xa, .042, .045), '#6A6866', 0, bev=.008); box(mb, R, (xb-.06, y, .24), (.10, .14, .20), dk, 2, bev=.016)
    for y in (yl-.74, yl+.74):                                                                                                           # telaio fisso
        [box(mb, R, (xs+s_*.18, y, 1.60), (.14, .16, 3.20), fx, 2, bev=.02) for s_ in (-1, 1)]; box(mb, R, (xs, y, .07), (1.5, .20, .14), dk, 0, bev=.022); [seg(mb, R, (xs+s_*.68, y, .12), (xs+s_*.22, y, .95), (.09, .10), fx, .014) for s_ in (-1, 1)]; box(mb, R, (xs, y, 1.20), (.46, .10, .10), dk, 0, bev=.014) if y < yl else None
        [soft(mb, (xs+s_*.18, y-.085, z), (.045, .03, .045), IRONC, 2, 0, 8, 5) for s_ in (-1, 1) for z in (.30, 1.20, 2.55)]; box(mb, R, (xs, y, 2.585), (.24, .17, .10), dk, 0, bev=.014) if y > yl else None
    [box(mb, R, (xs+s_*.18, yl, 3.10), (.15, 1.70, .16), fx, 1, bev=.022) for s_ in (-1, 1)]
    for s_ in (-1, 1): box(mb, R, (xs, yl+s_*.575, 1.18), (.10, .085, 1.98), D42_MOVE, 2, bev=.014); [box(mb, R, (xs, yl+s_*.635, z), (.16, .035, .20), IRONC, 2, bev=.005) for z in (.75, 1.72)]
    [(box(mb, R, (xs, yl, z), (.12, 1.24, .13), D42_MOVE, 1, bev=.018), [box(mb, R, (xs, yl+q, z), (.132, .05, .142), IRONC, 2, bev=.004) for q in (-.50, .50)]) for z in (.27, 2.07)]
    B = (-.145, 0, .145)
    for q in B:
        with put(mb, xs, yl+q, .33): d42_blade(mb, 1.68, .18)
        [box(mb, R, (xs+.02, yl+q, z), (.075, .032, .10), '#54525A', 2, bev=.005) for z in (.37, 1.97)]
    with tint(mb, '#1E1A18'): quad(mb, [(xs-.20, yl-.66, .006), (xs+.20, yl-.66, .006), (xs+.20, yl+.66, .006), (xs-.20, yl+.66, .006)], PLASTER, .6)       # buca dove scendono le lame
    for s_ in (-1, 1): box(mb, R, ((x0+x1)/2+.05, yl+s_*.42, .60), (x1-x0+.70, .10, .12), '#9A7A50', 0, bev=.014)                      # carrello
    for x in (x0+.25, x0+1.15, xs+.42, x1+.18):
        box(mb, R, (x, yl, .715), (.16, 1.02, .11), '#9A7A50', 1, bev=.016)
        for s_ in (-1, 1): turn_y_at(mb, (x, yl+s_*.42+.045, .31), .125, .09, '#54525A'); turn_y_at(mb, (x, yl+s_*.42+.06, .31), .045, .13, '#77757C'); box(mb, R, (x, yl+s_*.42, .48), (.16, .14, .16), '#9A7A50', 2, bev=.012); (box(mb, R, (x, yl+s_*.36, .86), (.09, .08, .20), dk, 2, bev=.012), seg(mb, R, (x, yl+s_*.40, 1.02), (x, yl+s_*.24, 1.16), (.030, .018), IRONC, .004), rod(mb, (x, yl+s_*.40, .78), (x, yl+s_*.40, 1.04), .016, IRONC)) if x < xs else None
    d42_log(mb, R, x0, xs-.02, yl, zc, r, '#7A4A34', (1, 0))
    E = (-r, *B, r); m = 9                                                                                                                 # la parte segata: quattro pezzi che si aprono dietro le lame
    for i in range(4):
        a, b = E[i]+(.006 if i else 0), E[i+1]-(.006 if i < 3 else 0); h_ = lambda y: math.sqrt(max(0., r*r-y*y)); Y_ = [lerp(a, b, j/m) for j in range(m+1)]; P = [(y, h_(y)) for y in Y_]+[(y, -h_(y)) for y in Y_[::-1]]; K = len(P); sp = (i-1.5)*.030; L_ = x1+(.05, -.02, .03, -.04)[i]
        for j in range(K):
            p, q = P[j], P[(j+1) % K]; bark = j != m and j != K-1
            if math.dist(p, q) < 1e-4: continue
            with tint(mb, '#94604A' if bark else ('#E2A472', '#D9905E', '#E6AE7C', '#D9905E')[i]): mb.add([(xs+.03, yl+p[0], zc+p[1]), (L_, yl+p[0]+sp, zc+p[1]), (L_, yl+q[0]+sp, zc+q[1]), (xs+.03, yl+q[0], zc+q[1])], [(0, 1, 2, 3)], [uv(W_PAINT[1], .1+.7*e[0], .2+.6*e[1]) for e in ((0, .2), (1, .2), (1, .8), (0, .8))], [.95 if not bark else (1.05 if j % 2 else .62)]*4, smooth=False)
        o, mb.t = getattr(mb, 't', None), None; G = 14; V = [(L_, yl+y+sp, zc+lerp(-h_(y), h_(y), g/G)) for y in Y_ for g in range(G+1)]; mb.add(V, [(j*(G+1)+g, j*(G+1)+G+1+g, j*(G+1)+G+2+g, j*(G+1)+g+1) for j in range(m) for g in range(G)], [uv(PLASTER, .4+v[1]-yl, .4+v[2]-zc) for v in V], [d42_cedar(min(1, math.hypot(v[1]-yl-sp, v[2]-zc)/r), math.atan2(v[2]-zc, v[1]-yl), 6.) for v in V], smooth=False); mb.t = o
    xr, yr, zr = xs+.60, yl-.98, .40; T_ = [q for i in range(24) for q in (((.30)*math.cos(6.28319*i/24), .30*math.sin(6.28319*i/24)), (.255*math.cos(6.28319*(i+.12)/24), .255*math.sin(6.28319*(i+.12)/24)))]   # cricchetto
    o = MB(); sh_B_ext(o, T_, -.022, .022, D42_MOVE, .003); sh_B_turnx(o, [(0, .02, .8), (.07, .02, .9), (.07, .05, 1), (0, .055, 1)], '#54525A'); sh_B_on(mb, o, xr, yr, zr, 5); rod(mb, (xr, yr+.02, zr), (xr, yl+.50, zr), .030, '#54525A'); [box(mb, R, (xr, y, .20), (.14, .10, .40), dk, 2, bev=.014) for y in (yr+.13, yl+.56)]; turn_y_at(mb, (xr, yl+.05, zr), .09, .10, D42_MOVE); box(mb, R, ((x0+x1)/2+.05, yl, .50), (x1-x0+.70, .06, .035), '#54525A', 0, bev=.004)
    yy = yl-.90; seg(mb, R, (xs-.10, yy, 1.36), (xs+.72, yy-.02, 1.50), (.060, .040), D42_MOVE, .010); rod(mb, (xs, yl-.55, 1.375), (xs, yy-.04, 1.375), .018, '#54525A'); seg(mb, R, (xs+.68, yy-.05, 1.50), (xr+.05, yr, zr+.30), (.040, .030), D42_MOVE, .008); soft(mb, (xs+.68, yy-.06, 1.48), (.05, .05, .05), IRONC, 2, 0, 9, 6)
    for _ in range(9): soft(mb, (xs+R.gauss(.15, .28), yl+R.gauss(0, .22), 0), (R.uniform(.30, .55), R.uniform(.28, .5), R.uniform(.08, .20)), R.choice(('#E6BE84', '#DDB074', '#EED09A')), 2, .16, 14, 6)
    return mb
def d42_sharp_bench(R, w=2.0):
    """Banco dell'affilatore: la lama di ricambio e' stretta nella morsa lunga di legno, i denti gia' fatti brillano, gli altri aspettano la lima."""
    mb = MB(); h = .84; c = '#C29A66'; [box(mb, R, (0, -.10-.20*i, h-.045), (w, .195, .09), tuple_hex(c, q), 0, bev=.016) for i, q in enumerate((.95, 1.04, .98))]
    for x in (-w/2+.16, w/2-.16): [box(mb, R, (x, y, (h-.09)/2), (.11, .10, h-.09), '#8A6C46', 2, bev=.016) for y in (-.11, -.50)]; box(mb, R, (x, -.30, .18), (.08, .40, .08), '#8A6C46', 1, bev=.012)
    box(mb, R, (0, -.30, .24), (w-.24, .40, .035), '#A07E54', 0, bev=.010); [box(mb, R, (-.10, -.44+q, h+.10), (1.42, .035, .20), '#A07E54', 0, Matrix.Rotation(s_*.10, 4, 'X'), .010) for q, s_ in ((-.030, -1), (.030, 1))]
    with put(mb, -.86, -.44, h+.245, 0, 0, 90): d42_blade(mb, 1.52, .16, dull=.42)
    for x in (-.62, .42): rod(mb, (x, -.55, h+.10), (x, -.33, h+.10), .014, IRONC); rod(mb, (x-.06, -.56, h+.10), (x+.06, -.56, h+.10), .011, '#54525A')
    [soft(mb, (-.45+.28*R.random(), -.53+.05*R.random(), h), (.03, .02, .006), '#77757C', 2, .2, 6, 4) for _ in range(10)]; bowl(mb, .82, -.18, h, .085, '#54525A', '#5E4632')
    return mb
def d42_spare_blades(R):
    """Lame di ricambio e ganci dell'affilatore, appesi in ordine sopra il banco."""
    mb = MB(); box(mb, R, (0, -.03, 1.0), (1.9, .055, .10), '#8A6C46', 0, bev=.014)
    for i, x in enumerate((-.80, -.55, -.30)):
        rod(mb, (x, 0, 1.0), (x, -.10, 1.02), .011, IRONC)
        with put(mb, x, -.075, -.10-.05*i): d42_blade(mb, 1.12+.04*i, .15, col=(STEEL, '#59636B', STEEL)[i])
    [axe_hung(mb, R, x, 1.0, L_, 0, c, -.085) for x, L_, c in ((.05, .74, '#C09A64'), (.36, .66, '#A07E54'))]; [rod(mb, (x, 0, 1.0), (x, -.11, 1.02), .011, IRONC) for x in (.05, .36, .68, .84)]
    [ring_rod(mb, (.68+.03*i, -.09, .86-.05*i), .11+.01*i, .012, IRONC, 20, 'y') for i in range(3)]; return mb
def d42_cant_hooks(R, L=2.3):
    """Le pertiche con cui si fanno rotolare i tronchi: ferro a uncino snodato, appese in piano."""
    mb = MB()
    for i, z in enumerate((0, .24, .48)):
        s_ = (-1)**i; [box(mb, R, (x, -.06, z-.05), (.05, .13, .045), '#8A6C46', 1, bev=.008) for x in (-L*.32, L*.32)]; tube(mb, [(-s_*L/2, -.085, z), (0, -.09, z+.008), (s_*L*.42, -.085, z)], .021, .028, ('#C09A64', '#B08C5C', '#A07E54')[i], 10, W_PAINT[1]); rod(mb, (s_*L*.41, -.085, z), (s_*L*.50, -.085, z), .030, IRONC, .006, 10)
        tube(mb, [(s_*L*.36, -.10, z+.02), (s_*L*.40, -.11, z-.10), (s_*L*.47, -.10, z-.15), (s_*L*.505, -.09, z-.09)], .013, .006, IRONC, 8, PLASTER, 4); ring_rod(mb, (s_*L*.36, -.085, z), .034, .009, IRONC, 14, 'x')
    return mb
def d42_log_gate(mb, R, x, w=1.85, h=2.05):
    """Portone scorrevole dei tronchi (coordinate di muro): tavole grigie, telaio a croce, carrucole sulla guida; e' rimasto aperto di un palmo e fuori si vede il bosco."""
    a = .30; d42_opening(mb, R, x-w/2+a/2+.02, .12, a, h-.14, '#8A6C46', lambda u, v: wood_col(u*.3+.3, v, .4), .05); x0 = x+a/2+.05; y = -.215; W = w-a+.06
    n = 7; [box(mb, R, (x0+W*((i+.5)/n-.5), y, h/2+.05), (W/n-.010, .045, h-.04), R.choice(('#9C9484', '#8E8676', '#A89E8C')), 2, bev=.008) for i in range(n)]
    [box(mb, R, (x0, y-.040, z), (W, .040, .14), '#7E7464', 0, bev=.010) for z in (.22, h*.52, h-.08)]; [seg(mb, R, (x0-W/2+.06, y-.042, a_), (x0+W/2-.06, y-.042, b), (.11, .034), '#7E7464', .008) for a_, b in ((.30, h*.52-.08), (h*.52+.08, h-.16))]
    rod(mb, (x-w/2-.30, y, h+.17), (x+w/2+.30, y, h+.17), .024, IRONC); [(turn_y_at(mb, (x0+s_*W*.36, y+.02, h+.215), .055, .04, '#77757C'), box(mb, R, (x0+s_*W*.36, y-.045, h+.06), (.05, .012, .32), IRONC, 2, bev=.003)) for s_ in (-1, 1)]; [box(mb, R, (x+s_*(w/2+.27), -.12, h+.17), (.06, .24, .10), IRONC, 1, bev=.006) for s_ in (-1, 1)]; ring_rod(mb, (x0-W/2+.14, y-.075, 1.08), .062, .011, IRONC, 18, 'y')
def d42_waiting_logs(R):
    """Due tronchi gia' scortecciati a chiazze, fermi sui travetti in discesa: il prossimo rotola da solo verso il carrello."""
    mb = MB(); [seg(mb, R, (x, -.72, .078), (x, .82, .250), (.17, .15), '#8A6C46', .020) for x in (-1.06, 1.06)]; [(d42_log(mb, R, -1.28+q, 1.26+q, y, z, r, c), None) for y, z, r, c, q in ((-.24, .385, .225, '#7A4A34', 0), (.26, .430, .215, '#8A5A40', .07))]; [box(mb, R, (x, -.55, .24), (.15, .11, .22), '#8A6C46', 2, bev=.014) for x in (-1.06, 1.06)]; return mb
def d42_fresh_stack(R, L, w, n, cols, k=4):
    """Assi appena uscite dalla sega, coi listelli in mezzo perche' l'aria passi; l'ultima fila e' ancora da completare."""
    mb = MB(); z = 0.
    for j in range(n):
        [box(mb, R, (s_*L*.36, -w/2, z+.022), (.06, w+.05, .044), '#A8845A', 1, bev=.006) for s_ in (-1, 0, 1)]; z += .044
        [box(mb, R, (R.uniform(-.05, .05), -w*(i+.5)/k, z+.028), (L*R.uniform(.94, 1.02), w/k-.012, .056), R.choice(cols), 0, Matrix.Rotation(R.gauss(0, .006), 4, 'Z'), .007) for i in range(k if j < n-1 else k-2)]; z += .058
    return mb
def d42_mini_wheel(m, Q):
    """Giocattolo: una ruotina ad acqua su due forcelle, da mettere nella corrente."""
    [seg(m, Q, (.07*s_, -.045*t, .008), (.035*s_, 0, .12), (.012, .012), '#C09A64', .003) for s_ in (-1, 1) for t in (-1, 1)]; [box(m, Q, (.07*s_, 0, .008), (.02, .13, .016), '#8A6C46', 1, bev=.003) for s_ in (-1, 1)]; rod(m, (-.05, 0, .12), (.05, 0, .12), .006, '#8A6C46')
    for i in range(8):
        with put(m, 0, 0, .12, rx=45*i): box(m, Q, (0, .05, 0), (.012, .085, .008), D42_MOVE, 1, bev=.002); box(m, Q, (0, .088, 0), (.052, .034, .006), '#E6C48A', 0, bev=.002)
def d42_cut_plan(m, Q):
    """Il tondo con cui si decide come aprire un tronco: anelli e tagli intarsiati in legno scuro."""
    turn(m, [(0, 0, .6), (.135, 0, .7), (.142, .008, 1), (.138, .022, 1), (0, .022, 1)], '#7A4A34', reg=W_PAINT[1], n=28); turn(m, [(0, .0225, 1), (.128, .0225, 1), (.128, .024, 1), (0, .0245, 1)], '#E6BE84', reg=PLASTER, n=28)
    [box(m, Q, (x, 0, .0255), (.0045, 2*math.sqrt(.0155-x*x), .002), '#5A3424', 1, bev=.0004) for x in (-.085, -.045, 0, .045, .085)]; [ring_rod(m, (0, 0, .025), q, .0016, '#B8683A', 28) for q in (.03, .062, .098)]; tube(m, [(0, .13, .02), (.02, .17, .012), (-.02, .18, .012), (0, .13, .02)], .004, col=ROPE, n=5, reg=PLASTER, k=4)
def d42_swallowed_iron(m, Q):
    """Il ferro trovato nel legno: il cedro era cresciuto attorno a una vecchia punta di freccia, e la sega si e' fermata li'."""
    box(m, Q, (0, 0, .025), (.30, .17, .05), '#DC9A66', 0, bev=.010); [tube(m, [(-.145, y*1.0, .0505), (-.05, y+(.030 if y > 0 else -.030)*1., .0505), (.03, y+(.034 if y > 0 else -.034), .0505), (.145, y, .0505)], .0022, col='#A8583A', n=4, reg=PLASTER, k=4) for y in (-.058, -.036, -.014, .014, .036, .058)]
    soft(m, (-.01, 0, .038), (.12, .062, .020), '#5A3424', 2, .05, 14, 6); m.add([(-.075, 0, .058), (-.02, -.030, .058), (.045, 0, .062), (-.02, .030, .058), (-.02, 0, .072)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], [uv(IRON, .5, .5)]*5, [.8, 1, .9, .7, 1.2], smooth=False); rod(m, (.035, 0, .060), (.085, 0, .056), .007, '#54525A', .009)
def d42_lunch(m, Q):
    """La merenda di qualcuno: panno a quadri annodato."""
    soft(m, (0, 0, 0), (.17, .16, .11), '#C9503A', 2.6, .10, 16, 9); [soft(m, (.045*math.cos(a), .045*math.sin(a), .095), (.075, .030, .035), '#E8D2A0' if i % 2 else '#C9503A', 2, .1, 8, 5) for i, a in enumerate((.4, 2., 3.6, 5.2))]; soft(m, (0, 0, .085), (.05, .05, .04), '#C9503A', 2, 0, 9, 6)
def d42_file(m, Q): box(m, Q, (.05, 0, .009), (.20, .022, .010), '#59636B', 0, bev=.002); rod(m, (-.05, 0, .012), (-.15, 0, .014), .012, '#C09A64', .015, 10, W_PAINT[1])
def d42_shovel(m, Q): tube(m, [(0, 0, .03), (-.35, 0, .05), (-.75, 0, .045)], .016, col='#C09A64', n=8, reg=W_PAINT[1], k=3); box(m, Q, (.13, 0, .022), (.30, .22, .014), '#A07E54', 0, bev=.005); [box(m, Q, (.13, s_*.11, .040), (.30, .014, .045), '#8A6C46', 0, bev=.004) for s_ in (-1, 1)]; box(m, Q, (-.02, 0, .040), (.014, .22, .045), '#8A6C46', 1, bev=.004)
def cd_saw_hall(R):
    """Sala delle ruote della segheria: l'acqua entra a sinistra, la ruota gira, la forza corre in rosso fin sopra la sega; i tronchi entrano dal portone e le assi escono a destra."""
    rm = Room('cd_saw_hall'); X, Y, h = 4.8, 3.9, 3.30; D = X+2.9; fr = '#A8845A'; xs, yl, zs, xw, zw = -.90, -1.20, 2.70, -1.295, 1.62
    F = port_room(rm, R, X, Y, h, [('WallFront', D, '#8E9AA0', '#8A6C46', 'outside')], [('WallBack', 7.2, 1.15, 1.3, 1.25, '#A8845A'), ('WallLeft', 4.875, 1.15, 1.05, 1.15, '#A8845A'), ('WallRight', 5.85, 1.35, 1.1, 1.0, '#A8845A')], {'*': ('tavole', ('#A3987F', '#9A8F76', '#A89E88', '#94886F'))}, pane=wood_pane, paint={'tavole': d42_boards}, wood=fr, dado=0, floor='x', fcol=('#94897A', '#867C6E', '#A0958A', '#7C7266'), ext='#7E7C86', n=4, planks=('#C4A676', '#CDB082', '#B89A6C'))
    m = rm.g['WallBack']; x, y, rz, _ = F['WallBack']
    with put(m, x, y, 0, rz): d42_opening(m, R, xw+X, .72, 2.5, 1.95, fr, lambda u, v: d42_stream_col(u, v))
    m = rm.g['WallLeft']; x, y, rz, _ = F['WallLeft']
    with put(m, x, y, 0, rz): d42_opening(m, R, 3.22+Y, 1.50, .60, .62, fr, lambda u, v: d42_stream_col(.35+.3*u, .1+v*.8)); d42_log_gate(m, R, yl+Y)
    rm.put(d42_race(R, X, Y, xw, zw), 0, 0, solid=False); rm.put(d42_train(R, xw, zw, 3.22, xs, zs, yl), 0, 0, solid=False); rm.put(d42_saw(R, xs, yl), 0, 0, solid=False)
    rm.box((-X, 2.74, 0), (-2.80, Y, 1.4)); rm.box((-2.82, 2.60, 0), (.88, Y, 1.9)); rm.box((xw-.62, 1.98, 0), (xw+.92, 2.70, 1.9)); rm.box((-3.05, yl-.54, 0), (.62, yl+.54, 1.4)); rm.box((xs-.72, yl-.86, 0), (xs+.95, yl+.86, 1.9)); rm.box((xs-.1, yl-1.04, 0), (xs+.95, yl-.8, 1.5))
    rm.put(d42_waiting_logs(R), -3.38, .10, 0)
    on_wall(rm, F, 'WallRight', d42_sharp_bench(R), 2.30, out=.06); on_wall(rm, F, 'WallRight', d42_spare_blades(R), 2.30, 1.25, .06, False); m = MB(); ship_lantern(m, R, 0, 0, .84, 1.1, **RUSTL); on_wall(rm, F, 'WallRight', m, 1.55, 0, .24, False); rm.light('omni', (X-.45, Y-1.62, 1.35), '#FFB45E', 1.1, 3.6)
    sal = ('#E2A472', '#D9905E', '#E8B684'); on_wall(rm, F, 'WallRight', d42_fresh_stack(R, 2.2, .85, 6, sal), 5.95, out=.10); on_wall(rm, F, 'WallBack', d42_fresh_stack(R, 2.0, .80, 8, ('#C9B898', '#B8A88C', '#D6C6A6')), 7.35, out=.12)
    on_wall(rm, F, 'WallFront', d42_cant_hooks(R), 3.6, 1.30, .05, False); on_wall(rm, F, 'WallFront', p_logs(R, 1.2, 4), 2.55, out=.05); on_wall(rm, F, 'WallFront', p_bench(R, 1.35, .32, .45, '#B08C5C'), 4.35, out=.24); on_wall(rm, F, 'WallFront', p_mill_shelf(R, 1.5), 1.25, 1.40, .05, False); on_wall(rm, F, 'WallFront', p_barrel(R, .30, .72), .55, out=.42)
    dustfloor(rm, R, ((.35, -.30, .85, .45), (.9, -2.15, .8, .42), (2.75, -1.1, .6, .4)))
    m = MB(); prop(m, 'toy', 'd42_ruotina', d42_mini_wheel, .52, 2.72, .472, 20); prop(m, 'chart', 'd42_tondo', d42_cut_plan, X-.28, Y-2.95, .84, 0); prop(m, 'keepsake', 'd42_ferro', d42_swallowed_iron, .78, -Y+.26, .452, 12); prop(m, 'dried', 'd42_merenda', d42_lunch, .16, -Y+.25, .452, 30); prop(m, 'tool', 'd42_lima', d42_file, X-.60, Y-1.95, .84, 100); prop(m, 'scoop', 'd42_pala', d42_shovel, .72, -.42, .05, 200)
    [prop(m, 'tankard', f'd42_{i}', lambda o, Q, c=c: mug(o, 0, 0, 0, c), x, -Y+.24, .452, 50*i) for i, (x, c) in enumerate(((.42, '#5E7E86'), (1.02, '#B9673F')))]; rm.put(m, 0, 0, solid=False); rm.put(p_stool(R, .19, .45, '#C09A64'), X-1.12, 1.45, 10)
    cedar_lights(rm, R, ((-3.6, 1.3, h-.12, .30), (1.0, 1.5, h-.12, .30), (2.9, -2.6, h-.12, .30), (-3.3, -2.7, h-.12, .30)), 1.2); return rm
THEME_OF['cd_saw_hall'] = 'd42_wood'
ROOMS['cd_saw_hall'] = cd_saw_hall
# ==================================================================== capanna fra le radici: chi raccoglie resina, funghi e radici
def d42_lit_soft(mb, d, c, n=20, m=12, e=9.):
    """Pane acceso: il cuore e' chiaro, i bordi restano bruni, come vera resina davanti a una fiamma."""
    vs, cs = [], []
    for j in range(m+1):
        for i in range(n+1):
            p, t = math.pi*j/m, 6.28319*(i % n)/n; q = Vector((math.sin(p)*math.cos(t), math.sin(p)*math.sin(t), -math.cos(p))); q = q*sum(abs(v)**e for v in q)**(-1/e); vs.append((q.x*d[0]/2, q.y*d[1]/2, (q.z+1)*d[2]/2)); k = max(0., 1-(q.x*q.x*.9+q.z*q.z*.7)); cs.append(tuple(min(1., v*(.45+1.5*k)+w*k*k) for v, w in zip(c, (.10, .06, .01))))
    o, mb.t = mb.t, None; mb.add(vs, [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(m) for i in range(n)], [uv(PLASTER, .4, .4)]*len(vs), cs); mb.t = o
def d42_block(mb, R, x, y, z, s, k=0, lit=True, a=0.):
    """Pane di resina colata: rettangolo tondo, ambra che schiarisce verso l'alto; lit = attraversato dal lume che ha dietro."""
    c = D42_AMBER[k % 4]; d = (s*1.16, s*.66, s*(.62, .50, .72, .56)[k % 4])
    with put(mb, x, y, z, a), d42_cls(mb, (0., .10)):
        if lit:
            with glow(mb, D42_LIT[k % 4]): d42_lit_soft(mb, d, hx(D42_LIT[k % 4], 1., 1.))
        else: soft(mb, (0, 0, 0), d, c, 9, .0, 20, 12, dark=.55)
def d42_resin_lamp(R, drop=.5, s=1.):
    """Lume di resina: goccia d'ambra soffiata attorno a uno stoppino, cappuccio di corteccia, rete di radichette. Origine al soffitto."""
    mb = MB(); tube(mb, [(0, 0, .03), (.012, .01, -drop*.5), (0, 0, -drop+.02)], .011, col='#7A5A3E', n=6, reg=W_PAINT[1], k=3); P = [(0, -.36), (.045, -.35), (.105, -.29), (.135, -.20), (.120, -.10), (.075, -.03), (.055, 0)]
    with put(mb, 0, 0, -drop, s=s):
        with glow(mb, '#F0A030'): mb.t = None; n = 18; C_ = ('#702404', '#9A3E06', '#C8700E', '#E89A24', '#C8700E', '#8A3404', '#5E1E04'); mb.add([(r*math.cos(6.28319*i/n), r*math.sin(6.28319*i/n), z) for r, z in P for i in range(n)], [(n*j+i, n*j+(i+1) % n, n*j+n+(i+1) % n, n*j+n+i) for j in range(6) for i in range(n)], [uv(PLASTER, .4, .4)]*(7*n), [hx(c) for c in C_ for _ in range(n)])
        turn(mb, [(.062, -.035, .6), (.088, -.030, .9), (.080, .010, 1), (.040, .050, 1), (0, .055, .9)], '#5E4434', reg=W_PAINT[1], n=14, wob=.08); [tube(mb, [(r*1.05*math.cos(1.2566*i+.9*z*4), r*1.05*math.sin(1.2566*i+.9*z*4), z) for r, z in P[1:]], .0065, col='#6E4E38', n=5, reg=W_PAINT[1], k=2) for i in range(5)]; soft(mb, (0, 0, -.395), (.035, .035, .05), '#E2801C', 2, 0, 9, 7)
    mb.hung = True; return mb
def d42_shroom(mb, x, y, z, s, cap='#C98A4A', stem='#EADFC4', lean=0., flat=1.):
    """Fungo di bosco: gambo panciuto, lamelle in ombra, cappello tondo."""
    h = s*.9; X_ = x+lean*h; tube(mb, [(x, y, z), (x+lean*h*.4, y, z+h*.5), (X_, y, z+h)], s*.17, s*.12, stem, 7, PLASTER, 2); turn(mb, [(s*.12, h*.86, .45), (s*.50, h*.84, .70), (s*.54, h*.92, .98), (s*.42, h*(.92+.26*flat), 1.05), (s*.20, h*(.92+.38*flat), 1.1), (0, h*(.92+.41*flat), 1.12)], cap, (X_, y, z), PLASTER, 12)
def d42_cup(mb, R, x, y, z, a=0.):
    """Tazza di coccio legata alla radice, piena a meta' di resina."""
    turn(mb, [(0, 0, .6), (.040, 0, .7), (.052, .03, .95), (.055, .085, 1), (.060, .095, 1.05), (.050, .092, .8), (.046, .060, .5), (0, .058, .4)], '#8A8E9A', (x, y, z), PLASTER, 16)
    with d42_cls(mb, (0., .08)): turn(mb, [(.047, .066, .8), (.02, .070, 1), (0, .070, 1.05)], '#E8932A', (x, y, z), PLASTER, 14)
    ring_rod(mb, (x, y, z+.075), .058, .005, ROPE, 14)
def d42_tapped(mb, R, x, y, z, w=.30, h=.62, rx=0., rz=0.):
    """Faccia incisa della radice: corteccia tolta, solchi a spina, la resina scende al centro nella tazza."""
    with put(mb, x, y, z, rz, rx):
        soft(mb, (0, 0, -h/2), (w, .10, h), '#E0A06A', 2.6, .04, 18, 12, dark=.80); q = lambda a, b: -.050*max(0, (1-abs(2*a/w)**2.6-abs(2*b/h)**2.6))**(1/2.6)
        for i in range(5):
            b = -h*.30+h*.145*i
            for s_ in (-1, 1): seg(mb, R, (0, q(0, b)-.001, b), (s_*w*.36, q(w*.36, b+.075)-.001, b+.075), (.017, .012), '#6E2E1A', .002)
        with d42_cls(mb, (0., .08)): tube(mb, [(0, q(0, h*.30)-.006, h*.30), (.004, -.060, 0), (0, q(0, -h*.36)-.008, -h*.36), (0, -.075, -h*.47)], .008, .013, '#A8440A', 7, PLASTER, 4); [soft(mb, (R.uniform(-.03, .03), q(0, b)-.008, b-.012), (.022, .018, .034), R.choice(D42_AMBER), 2, 0, 8, 6) for b in (-.20, -.08, .03, .14)]
        seg(mb, R, (0, -.01, -h*.47), (0, -.085, -h*.50), (.05, .010), IRONC, .002); d42_cup(mb, R, 0, -.112, -h*.50-.115)
def d42_great_root(R, X, Y, h):
    """Il centro della capanna: la radice viva entra dal tetto, si divide e fa due archi. Il primo custodisce i pani di resina accesi, il secondo il letto. Ritorna (radice, rami sotto il soffitto)."""
    mb, up = MB(), MB(); c, c2 = '#6A4640', '#74504A'; top = (1.40, 2.02, 2.30)
    d42_root(mb, [(.75, 2.75, 3.05), (1.10, 2.35, 2.62), top], (.40, .37, .32), c, 5, 20, 6, seed=1)
    d42_root(mb, [top, (.92, 1.95, 2.16), (.58, 1.90, 1.66), (.46, 1.84, 1.0), (.38, 1.74, .36), (.10, 1.52, -.05)], (.34, .27, .22, .19, .22, .13), c, 4, 18, 6, seed=2)
    d42_root(mb, [top, (2.05, 1.98, 2.24), (2.66, 1.92, 1.86), (2.96, 1.86, 1.16), (2.98, 1.72, .42), (2.86, 1.40, -.05)], (.34, .26, .23, .19, .22, .14), c, 4, 18, 6, seed=3)
    d42_root(mb, [(1.25, 2.16, 2.44), (.55, 2.42, 2.52), (-.25, 2.40, 2.36), (-.88, 2.28, 1.86), (-1.04, 2.18, 1.10), (-1.12, 2.04, .40), (-1.45, 1.72, -.05)], (.30, .25, .24, .24, .23, .27, .15), c2, 4, 18, 6, seed=4)
    for P, r in (([(.40, 1.78, .50), (.72, 1.62, .16), (1.0, 1.60, -.03)], (.13, .10, .06)), ([(-1.08, 2.08, .50), (-.86, 1.86, .16), (-.62, 1.78, -.03)], (.15, .11, .06)), ([(-1.05, 2.22, .75), (-1.38, 2.36, .26), (-1.62, 2.30, -.03)], (.15, .12, .07)), ([(.75, 2.0, 2.0), (.40, 2.30, 1.9), (.05, 2.62, 1.96), (-.1, 2.85, 2.1)], (.12, .09, .07, .05)), ): d42_root(mb, P, r, c2, 3, 12, 5, seed=len(P)+r[0])
    for P, r in (([(2.0, 1.98, 2.24), (1.9, 1.3, 2.52), (2.2, .4, 2.62), (2.0, -.5, 2.74)], (.20, .15, .12, .08)), ([(-.5, 2.36, 2.24), (-.9, 1.6, 2.50), (-1.9, .9, 2.58), (-2.6, -.1, 2.74)], (.18, .14, .12, .08))): d42_root(up, P, r, c2, 3, 14, 6, seed=len(P)+r[0])
    for x, y, z, L in ((.95, 1.90, 1.98, .34), (1.7, 1.90, 2.04, .42), (2.3, 1.85, 1.98, .30), (-.1, 2.30, 2.16, .30), (.35, 2.32, 2.26, .24), (-.55, 2.2, 2.0, .26), (2.05, .9, 2.44, .32), (-1.5, 1.2, 2.44, .28)):
        for i in range(4): q_ = up if (x, y) in ((2.05, .9), (-1.5, 1.2)) else mb; b = Vector((x+R.gauss(0, .07), y+R.gauss(0, .04), z+.05)); l_ = L*R.uniform(.5, 1.1); tube(q_, [b, b+Vector((R.uniform(-.03, .03), R.uniform(-.03, .02), -l_*.5)), b+Vector((R.uniform(-.06, .06), R.uniform(-.05, .02), -l_))], .010, .003, '#9A7252', 5, W_PAINT[1], 3)
    mossy(mb, R, [(1.35, 1.90, 2.56), (.95, 1.88, 2.38), (2.1, 1.92, 2.42), (2.72, 1.86, 2.02), (-.25, 2.32, 2.55), (-.85, 2.18, 2.06), (.35, 1.62, .42), (-1.12, 1.88, .46), (2.95, 1.60, .46), (.55, 2.36, 2.70)], 1.25); d42_tapped(mb, R, -1.055, 2.015, 1.30, .30, .66, -4, -4); d42_tapped(mb, R, .455, 1.690, 1.16, .24, .52, -4, 6); return mb, up
def d42_amber_niche(R):
    """La nicchia dei pani di resina: tre mensole di pietra fra le radici, i lumi dietro la fanno splendere. Origine sulla parete, centro della nicchia."""
    mb = MB(); w = 1.14
    for j, z in enumerate((.42, .88, 1.36)):
        sh_B_block(mb, R, (0, -.20, z), (w, .38, .06), D42_SLATE[j], .016); s0 = (.24, .21, .19)[j]
        for i, k in enumerate(((0, 1, 2, 3), (2, 0, 3, 1, 0), (1, 2, 0, 1))[j]):
            n = (4, 5, 4)[j]; x = (w-.26)*(i/(n-1)-.5); lamp_ = (j, i) in ((0, 1), (1, 2), (2, 1)); d42_block(mb, R, x, -.24, z+.03, s0*R.uniform(.92, 1.06), k, True, R.uniform(-7, 7)); lamp_ and [d42_block(mb, R, x+.03, -.22, z+.03+s0*(.62, .50, .72, .56)[k % 4], s0*.8, k+2, True, 9)]
        with put(mb, .5*(-1)**j*.35, -.06, z+.03): _st(mb, R, 0, 0, 0, .10, .020)
    box(mb, R, (0, -.24, .19), (w-.10, .42, .38), '#5A6070', 0, bev=.04); return mb
def d42_nest_bed(R):
    """Letto di muschio nell'arco grande: basamento di pietra, materasso verde, coperta a pezze di bosco, cuscini; origine sulla parete, centro del letto."""
    mb = MB(); L, d = 2.06, .98
    with tint(mb, D42_SLATE[2]): stone_field(mb, R, -L/2, L/2, -.02, .36, .10, y=-d+.08, row=(.16, .22), wd=(.26, .46))
    box(mb, R, (0, -d/2+.02, .20), (L-.04, d-.08, .36), '#4E5462', 0, bev=.02); [box(mb, R, (lerp(-L/2, L/2, (i+.5)/8), -d/2, .40), (L/8-.012, d+.04, .05), R.choice(('#7E5A3C', '#8A6444', '#6E4E34')), 1, bev=.010) for i in range(8)]
    soft(mb, (0, -d/2, .42), (L-.10, d-.10, .20), '#6E8246', 5, .06, 26, 8)
    with put(mb, -.42, -d/2, .06, 90): quilt(mb, d-.12, 1.28, .56, ('#5E7A46', '#D9C08A', '#7E8EA0', '#E0A44A', '#46603A', '#A8B07A'), (5, 7), .16, .10)
    cushion(mb, (-L/2+.24, -d/2, .72), .52, '#E6DCC0', -58, 90, .15); cushion(mb, (-L/2+.40, -d/2-.12, .74), .34, '#E0A44A', -52, 78, .12); mossy(mb, R, [(L/2-.2, -d+.02, .36), (-.3, -d+.0, .30), (-L/2+.1, -d+.02, .12)], 1.); return mb
def d42_resin_stove(R, H):
    """Il fornello della resina: focolare chiuso di sasso, bacinella di rame a fuoco basso, coperchio per soffocare la fiamma, canna di ferro al tetto."""
    mb = MB(); w, d, h = .98, .72, .74; ow, oh = .36, .42                                                                                         # bocca 36 x 30 cm, sopra la soglia della cenere
    for x, y, rz, L, hole in ((-w/2, -d, 0, w, (w/2-ow/2-.13, w/2+ow/2+.13, -1, oh+.12)), (w/2, -d, 90, d, None), (-w/2, 0, -90, d, None)):
        with put(mb, x, y, 0, rz), tint(mb, D42_SLATE[0]): stone_field(mb, R, 0, L, -.02, h, .11, row=(.14, .22), wd=(.18, .34), hole=hole)
    pw = (w-ow)/2-.01; [box(mb, R, (s_*(ow/2+pw/2), -d/2+.02, h/2), (pw, d-.05, h), '#4E5462', 2, bev=.015) for s_ in (-1, 1)]; box(mb, R, (0, -d/2+.02, (h+oh)/2), (ow+.06, d-.05, h-oh), '#4E5462', 0, bev=.015); box(mb, R, (0, -.10, .2), (ow+.06, .10, .5), '#7E4A34', 0, bev=.01)
    [sh_B_block(mb, R, (s_*(ow/2+.075), -d-.045, z), (.150, .17, dz), D42_SLATE[k], .020) for s_ in (-1, 1) for z, dz, k in ((.095, .19, 1), (.305, .22, 2))]; sh_B_block(mb, R, (0, -d-.055, oh+.070), (ow+.40, .20, .135), D42_SLATE[2], .026); sh_B_block(mb, R, (0, -d-.07, .055), (ow-.01, .22, .11), '#5C606C', .018)      # spalle, architrave e soglia
    n = 5; [sh_B_block(mb, R, (lerp(-w/2-.05, w/2+.05, (i+.5)/n), -d/2-.02, h+.03), ((w+.1)/n-.01, d+.14, .07), tuple_hex(D42_SLATE[2], R.uniform(.9, 1.08)), .018, 1) for i in range(n)]
    with put(mb, 0, -.54, .11): embers(mb, R, .32, .30, 20, .055, .7); flame(mb, R, .24, .28, 3)
    with put(mb, .02, -d/2-.06, h+.065):
        turn(mb, [(0, 0, .6), (.17, 0, .7), (.27, .05, .95), (.31, .15, 1), (.335, .165, 1.1), (.325, .175, 1), (.295, .155, .8), (.27, .10, .5), (0, .095, .4)], COPPER, n=30); [tube(mb, [(s_*.30, -.05, .14), (s_*.38, -.05, .19), (s_*.38, .05, .19), (s_*.30, .05, .14)], .012, col=COPPER, n=7, reg=PLASTER, k=4) for s_ in (-1, 1)]
        with d42_cls(mb, (0., .06)), glow(mb, '#9A4A08'): turn(mb, [(.284, .128, .50), (.24, .132, .72), (.12, .133, .90), (0, .134, 1.)], '#9A4A08', reg=PLASTER, n=26)
        [soft(mb, (.15*math.cos(a), .15*math.sin(a), .126), (.04, .04, .018), '#F6BC4C', 2, 0, 9, 5) for a in (.4, 1.9, 3.1, 4.6)]
    tube(mb, [(-.30, -.15, h), (-.30, -.15, 1.6), (-.30, -.15, H)], .062, col='#4A4442', n=14, reg=PLASTER, k=2); turn(mb, [(.150, h+.060, .6), (.152, h+.078, 1), (.105, h+.086, .9), (.088, h+.150, 1), (.066, h+.205, .9)], '#54525A', (-.30, -.15, 0), PLASTER, 20); [soft(mb, (-.30+.128*math.cos(a), -.15+.128*math.sin(a), h+.074), (.022, .022, .014), '#77757C', 2, 0, 7, 4) for a in (.8, 2.37, 3.94, 5.5)]; ring_rod(mb, (-.30, -.15, 1.55), .068, .010, '#54525A', 18)       # flangia avvitata al piano, raccordo a cono
    with put(mb, w/2+.13, -.30, .33, 0, 0, 74): turn(mb, [(.33, -.012, .8), (.335, 0, 1), (.10, .05, 1), (0, .055, 1)], '#54525A', n=26); ring_rod(mb, (0, 0, .085), .035, .008, IRONC, 14, 'y')
    return mb
def d42_mould_table(R, w=1.30):
    """Il banco dove si cola la resina: stampi di legno aperti, due gia' pieni, il mestolo, i pani appena sformati."""
    mb = MB(); h = .78; c = '#8E6E50'; [box(mb, R, (0, -.10-.19*i, h-.035), (w, .185, .07), tuple_hex(c, q), 0, bev=.014) for i, q in enumerate((.94, 1.05, .99))]; [log(mb, R, (sx*(w/2-.10), y, 0), (sx*(w/2-.12), y, h-.06), .048, .042, wob=.12) for sx in (-1, 1) for y in (-.09, -.48)]
    for i, x in enumerate((-.42, -.16, .10)):
        box(mb, R, (x, -.33, h+.012), (.22, .28, .024), '#A8845A', 1, bev=.004); [box(mb, R, (x+a, -.33+b, h+.045), s, '#A8845A', l_, bev=.005) for a, b, s, l_ in ((-.10, 0, (.022, .28, .07), 1), (.10, 0, (.022, .28, .07), 1), (0, -.13, (.20, .022, .07), 0), (0, .13, (.20, .022, .07), 0), (0, 0, (.20, .016, .07), 0))]
        if i < 2:
            with d42_cls(mb, (0., .07)): [box(mb, R, (x, -.33+s_*.066, h+.050), (.176, .112, .008), D42_AMBER[(i+q) % 3], 0, bev=.002) for q, s_ in enumerate((-1, 1))]
    [d42_block(mb, R, .42+.14*(i % 2), -.16-.13*(i//2), h, .13, i, False, 12*i) for i in range(3)]; [box(mb, R, (x, -.28, .22), (.05, .44, .05), '#7A5A40', 1, bev=.010) for x in (-w/2+.11, w/2-.11)]; box(mb, R, (0, -.28, .255), (w-.18, .36, .03), '#7A5A40', 0, bev=.008)
    for i in range(3): d42_block(mb, R, -.36+.30*i, -.28, .27, .20, i+1, False, 8*i-10)
    return mb
def d42_resin_shelf(R, w=1.35):
    """Mensola di corteccia sulle forcelle di radice: vasi, trementina in bottiglia, ciotole di grani."""
    mb = MB()
    for z in (0, .36): box(mb, R, (0, -.13, z), (w, .25, .045), '#7E5E44', 0, bev=.014); [curve_seg(mb, R, (s_*(w/2-.14), -.02, z-.20), (s_*(w/2-.14), -.03, z-.03), (s_*(w/2-.14), -.21, z-.02), (.035, .040), '#6E4E38') for s_ in (-1, 1)]
    for i, (c, h) in enumerate((('#7E8EA0', .24), ('#5E7A46', .19), ('#8A8E9A', .26), ('#E0A44A', .16))): jar(mb, -w/2+.17+.20*i, -.13, .022, c, h, .074, .6, '#8E6E50')
    [bottle(mb, .30+.12*i, -.13, .022, c, .21, .040) for i, c in enumerate(('#E2801C', '#F0A030', '#C8600E'))]; [(bowl(mb, -.45+.33*i, -.13, .382, .092, '#6E4E38', '#C8600E'), [soft(mb, (-.45+.33*i+R.gauss(0, .03), -.13+R.gauss(0, .03), .436), (.030, .026, .022), R.choice(D42_AMBER), 2, .1, 7, 5) for _ in range(9)]) for i in range(3)]; jar(mb, .53, -.13, .382, '#5E7A46', .18, .07, .6); return mb
def d42_shroom_logs(R):
    """La coltura: tronchetti infilati nella rastrelliera umida contro il muro, ognuno col suo fungo. Orecchie lilla, famigliole color miele, mensole color ruggine."""
    mb = MB(); W = 1.9; [seg(mb, R, (x, -.06, 1.50), (x, -.74, .02), (.08, .08), '#6E5440', .014) for x in (-W/2+.05, W/2-.05)]; [box(mb, R, (0, y, z), (W, .07, .07), '#6E5440', 0, bev=.012) for y, z in ((-.16, 1.40), (-.40, .86), (-.70, .10))]; box(mb, R, (0, -.44, .035), (W+.10, .80, .07), '#4E4A46', 0, bev=.02)
    for i in range(6):
        x = -W/2+.22+.292*i; r = R.uniform(.085, .105); a, b = Vector((x+R.uniform(-.03, .03), -.80, .10)), Vector((x+R.uniform(-.03, .03), -.20, 1.44+R.uniform(-.06, .12)))
        with tint(mb, ('#6E5A48', '#7E6A56', '#5E4E42')[i % 3]): log(mb, R, a, b, r, r*.92, wob=.12)
        d = (b-a).normalized(); f = Vector((0, -d.z, d.y)); k = i % 3
        for j in range((8, 5, 6)[k]):
            t = R.uniform(.12, .92); p = a+(b-a)*t+f*r*.88+Vector((R.uniform(-.6, .6)*r, 0, 0))
            if k == 0: s = R.uniform(.07, .13); [soft(mb, (p.x+.03*q, p.y-s*.32, p.z-.02+.035*q), (s*1.2, s, s*.34), ('#A89AC0', '#BCAED0', '#8E82AE')[(j+q) % 3], 2.2, .10, 12, 6, dark=.72) for q in range(2)]
            elif k == 1: [d42_shroom(mb, p.x+.045*q-.045, p.y-.01, p.z+R.uniform(-.03, .03), R.uniform(.055, .085), R.choice(('#E0A44A', '#D98E36', '#EBBE6E')), '#EADFC4', R.uniform(-.3, .3)) for q in range(3)]
            else: s = R.uniform(.10, .17); soft(mb, (p.x, p.y-s*.26, p.z-.02), (s*1.35, s, s*.30), '#B8542E', 2.1, .06, 13, 6, dark=.7); soft(mb, (p.x, p.y-s*.27, p.z-.026), (s*1.42, s*1.06, s*.16), '#F0DDB4', 2.1, .06, 13, 5)
        mossy(mb, R, [(a.x, a.y+.02, .20)], .8)
    mossy(mb, R, [(-.8, -.80, .06), (.2, -.82, .06), (.85, -.78, .06)], 1.3); return mb
def d42_root_wash(R):
    """Lavatoio delle radici: vasca scavata in un masso, radici a mollo, spazzola, tappo e secchio sotto lo scarico."""
    mb = MB(); h = .74
    with tint(mb, D42_SLATE[1]): [stone_field(mb, R, x0, x1, -.02, .46, .16, y=-.10, row=(.16, .24), wd=(.18, .34)) for x0, x1 in ((-.50, -.22), (.22, .50))]
    soft(mb, (0, -.27, .44), (1.16, .56, .32), '#8C94A2', 6, .03, 26, 9, reg=S_PAINT[0], dark=.6)
    with d42_cls(mb, (0., .06)): soft(mb, (0, -.27, .745), (.92, .36, .024), '#4E7C8C', 5, 0, 22, 5, dark=.95)
    [box(mb, R, (0, -.27+s_*.21, .765), (1.06, .085, .05), '#9AA2AE', 0, bev=.018) for s_ in (-1, 1)]; [box(mb, R, (s_*.50, -.27, .765), (.10, .46, .05), '#9AA2AE', 1, bev=.018) for s_ in (-1, 1)]
    for i in range(5): x = -.28+.14*i; tube(mb, [(x, -.36, .755), (x+.05, -.26, .775), (x+.02, -.14, .800), (x+.06, -.05, .83)], .024, .007, ('#C9A078', '#A87450', '#D9B894')[i % 3], 7, W_PAINT[1], 3, .2)
    rod(mb, (.46, -.50, .50), (.46, -.60, .48), .022, '#54525A'); return mb
def d42_root_bunches(R, w=1.3):
    """Radici lavate, legate e appese a scolare: ogni mazzo un colore."""
    mb = MB(); pole(mb, R, (-w/2-.06, -.16, 0), (w/2+.06, -.16, .01), .026, '#7E5E44', .08); [seg(mb, R, (s_*(w/2-.08), 0, .03), (s_*(w/2-.08), -.18, .025), (.05, .05), '#6E4E38', .01) for s_ in (-1, 1)]
    for i in range(6):
        x = -w/2+w*(i+.5)/6; c = ('#D9B48E', '#B8683A', '#E6CFA0', '#8E5A48', '#D98E36', '#C9A078')[i]; lash(mb, (x, -.16, -.10), .030, (0, 0, 1), 3, .007); tube(mb, [(x, -.16, .02), (x, -.16, -.08)], .005, col=ROPE, n=4, reg=PLASTER)
        for j in range(6): a = 1.05*j; L = R.uniform(.24, .40); tube(mb, [(x+.012*math.cos(a), -.16+.012*math.sin(a), -.06), (x+.035*math.cos(a), -.16+.03*math.sin(a), -.10-L*.45), (x+.05*math.cos(a+.6), -.16+.04*math.sin(a+.6), -.10-L)], .017, .003, tuple_hex(c, R.uniform(.88, 1.08)), 6, W_PAINT[1], 3, .15)
        [leaf(mb, R, Vector((x+R.gauss(0, .025), -.16+R.gauss(0, .02), -.02)), R.uniform(.05, .08), MOSSC) for _ in range(5)]
    return mb
def d42_sieves(R, H, n=3):
    """Setacci di vimini uno sotto l'altro, coi funghi a fette che seccano al caldo del fornello. Origine al soffitto."""
    mb = MB(); r = .30; zs = [-.52-.24*i for i in range(n)]; [tube(mb, [(0, 0, .05), (r*.9*math.cos(a), r*.9*math.sin(a), zs[0]+.02), (r*.96*math.cos(a), r*.96*math.sin(a), zs[-1])], .006, col=ROPE, n=5, reg=PLASTER, k=1) for a in (.5, 2.6, 4.7)]
    for i, z in enumerate(zs):
        turn(mb, [(0, z-.004, .7), (r*.94, z-.004, .8), (r*.96, z, 1), (0, z, 1)], '#C9A878', n=24, reg=PLASTER); turn(mb, [(r*.95, z-.02, .8), (r, z-.02, 1), (r*1.02, z+.055, 1), (r*.96, z+.055, .9), (r*.95, z, .7)], '#A8845A', n=26, reg=W_PAINT[1]); ring_rod(mb, (0, 0, z+.055), r*.99, .010, '#7E5E44', 24)
        for j in range(17): a, q = 2.4*j, r*.84*((j+.5)/17)**.5; soft(mb, (q*math.cos(a), q*math.sin(a), z+.002), (.085, .062, .014), (('#EBDCB8', '#D9C092'), ('#E0A44A', '#EBBE6E'), ('#BCAED0', '#D6CCE0'))[i][j % 2], 2.6, .22, 9, 4)
    return mb
def d42_stump_table(R):
    """Il tavolo e' il ceppo che c'era gia': le radici entrano fra le lastre del pavimento."""
    mb = MB(); h = .68; r = .47; stump(mb, R, r*.92, h-.02, '#6E4C38')
    with put(mb, 0, 0, h+.004, rx=-90): d42_disc(mb, r*1.0, lambda q, a: d42_cedar(q, a, 11, 2.), 40, 24, .035, 2.)
    turn(mb, [(r*.90, h-.10, .6), (r*1.03, h-.05, .9), (r*1.035, h-.01, 1), (r*.98, h+.002, 1)], '#6E4C38', reg=W_PAINT[1], n=40, wob=.05)
    for i in range(7): a = .9*i+.3; L = R.uniform(.66, .95); d42_root(mb, [(r*.62*math.cos(a), r*.62*math.sin(a), .26), (r*1.02*math.cos(a), r*1.02*math.sin(a), .05), (L*math.cos(a+.16), L*math.sin(a+.16), -.02)], (.13, .085, .035), '#7A5440', 3, 10, 5, seed=i)
    mossy(mb, R, [(r*1.05*math.cos(a), r*1.05*math.sin(a), .04) for a in (.7, 2.5, 4.3, 5.6)], 1.1); return mb
def d42_gerla(m, Q):
    """La gerla del mattino, ancora mezza piena: funghi, radici, un ramo di felce."""
    with put(m): [turn(m, [(.13+.0085*j, .055*j, .82), (.150+.0085*j, .055*j+.0275, 1), (.138+.0085*j, .055*j+.055, .82)], ('#A87C48', '#B88C56')[j % 2], reg=PLASTER, n=20) for j in range(8)]; ring_rod(m, (0, 0, .445), .205, .015, '#7E5A36', 22); turn(m, [(0, .30, .5), (.185, .30, .5)], '#5E4632', reg=PLASTER, n=16)
    for i in range(13): a, q = 2.4*i, .15*((i+.5)/13)**.5; d42_shroom(m, q*math.cos(a), q*math.sin(a), .34, Q.uniform(.07, .12), ('#C98A4A', '#E0A44A', '#A89AC0', '#B8542E')[i % 4], '#EADFC4', Q.uniform(-.3, .3))
    [tube(m, [(-.10, .05, .36), (-.16, .10, .52), (-.12+.05*i, .16, .66-.05*i)], .014, .004, '#C9A078', 6, W_PAINT[1], 3) for i in range(3)]; [tube(m, [(s_*.10, .16, .40), (s_*.13, .26, .24), (s_*.09, .15, .06)], .013, col='#6E4830', n=6, reg=PLASTER, k=4) for s_ in (-1, 1)]
def d42_trapped_fern(m, Q):
    """La goccia piu' bella non si vende: dentro c'e' una foglia di felce piegata, chiusa da chissa' quando."""
    turn(m, [(0, 0, .6), (.062, 0, .8), (.067, .014, 1), (.060, .026, .95), (.048, .034, 1), (.042, .034, .7), (0, .030, .6)], '#6E4E38', reg=W_PAINT[1], n=22, wob=.05); a_, b_, c_ = .074, .042, .116; z0 = .024+c_
    E = lambda x, z, q=1.: b_*math.sqrt(max(0., 1-(x/a_)**2-((z-z0)/(c_*q))**2)); n, k = 28, 18; V, C_ = [], []
    s_y = lambda y: 3 if y > 0 else 0
    for j in range(k+1):
        for i in range(n+1):
            p, t = math.pi*j/k, 6.28319*(i % n)/n; s, z = math.sin(p)*(1-.16*max(0, -math.cos(p))**2), -math.cos(p); x, y = s*math.cos(t), s*math.sin(t); V.append((a_*x*(1-.10*z), b_*y*(1-.10*z), z0+c_*z)); q = max(0., 1-x*x-z*z*.9)**.7; k_ = n3((x*2.2, z*2.6, 4+s_y(y)), 1.); C_.append(d42_mix(d42_mix(hx('#4A1604', 1., 1.), hx('#96400A', 1., 1.), min(1, q*1.8)), hx('#D88A24', 1., 1.), max(0, min(1, (q-.45)*1.1+.45*z+.9*k_))))      # chiara dove la luce attraversa, bruna sugli orli
    with d42_cls(m, (0., .05)), glow(m, D42_LIT[0]): m.t = None; m.add(V, [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(k) for i in range(n)], [uv(PLASTER, .4, .4)]*len(V), C_); [soft(m, (x, s_*(E(x, z)*.99), z), (r, .003, r*1.2), '#F0C060', 2, 0, 8, 5) for s_ in (-1, 1) for x, z, r in ((-.042, .185, .010), (.046, .092, .007), (.030, .205, .005))]
    S = lambda t: (-.022+.030*t+.012*math.sin(t*3.6), .050+.165*t)                                                                     # la felce: stelo curvo e foglioline che si accorciano, sulle due facce della goccia
    for s_ in (-1, 1):
        P = lambda x, z: (x, s_*(E(x, z)*(1-.10*(z-z0)/c_)+.0022), z); tube(m, [P(*S(t/8)) for t in range(9)], .0024, .0010, '#1E1608', 4, PLASTER, 1, caps=False)
        for i in range(10):
            t = .08+.086*i; x, z = S(t); w = .046*(1-t)**.75+.005
            for r_ in (-1, 1): Q = [P(x, z), P(x+r_*w*.45, z+.002+w*.10), P(x+r_*w, z+.010+w*.42), P(x+r_*w*.40, z+.011+w*.30)]; both(m, Q, [(0, 1, 2, 3)], [uv(PLASTER, .4, .4)]*4, [hx('#20180A')]*4)
def d42_bark_map(m, Q):
    """Carta su corteccia di betulla: il sentiero e i posti buoni, un segno di colore per ogni raccolta."""
    with tint(m, '#EADFC6'): both_sheet(m, lambda u, v: Vector((.34*(u-.5), .24*(v-.5), .006+.030*abs(2*u-1)**3)), 14, 4, .002)
    z = lambda x: .0105+.030*abs(2*x/.34)**3; tube(m, [(x, y, z(x)) for x, y in ((-.14, -.08), (-.08, -.02), (-.02, -.05), (.04, .02), (.11, .05), (.14, .09))], .0022, col='#6E4E38', n=5, reg=PLASTER, k=5); tube(m, [(x, y, z(x)) for x, y in ((-.14, .07), (-.06, .06), (.02, .09), (.08, .10))], .0036, col='#5E8E9A', n=5, reg=PLASTER, k=5)
    [soft(m, (x, y, z(x)-.002), (.018, .018, .005), c, 2, 0, 9, 4) for x, y, c in ((-.09, .02, '#E0A44A'), (.0, .03, '#A89AC0'), (.05, -.04, '#B8542E'), (.10, .0, '#E0A44A'), (-.04, -.09, '#5E7A46'), (.12, -.07, '#A89AC0'))]; [tube(m, [(x, y, z(x)), (x, y+.022, z(x))], .0045, .001, '#5E7A46', 5, PLASTER, 1) for x, y in ((-.11, -.03), (.02, -.09), (.07, .06), (-.02, .06))]
def d42_root_flute(m, Q):
    """Flauto ricavato da una radice storta: sei fori e un giro di spago cerato."""
    tube(m, [(-.17, 0, .018), (-.05, .012, .020), (.07, -.006, .021), (.17, .004, .019)], .017, .023, '#6E3E2A', 12, W_PAINT[1], 4, .06); [soft(m, (-.09+.034*i, .008-.002*i, .033), (.010, .009, .006), '#1E120C', 2, 0, 8, 5) for i in range(6)]; [ring_rod(m, (x, .002, .020), .0232, .0035, '#E8DCC0', 14, 'x') for x in (.125, .132, .139)]
def cd_root_hut(R):
    """Capanna fra le radici: qui vive chi raccoglie resina, funghi e radici. Pietra azzurra, muschio, ambra accesa; il tavolo e il tetto sono ancora vivi."""
    rm = Room('cd_root_hut'); X, Y, h = 3.35, 3.05, 2.70; D = X; dy = Y-2.9; rt = '#54423C'
    F = port_room(rm, R, X, Y, h, [('WallFront', D, '#5E7A46', rt, 'outside')], [('WallFront', 1.35, 1.10, .85, .85, rt), ('WallFront', 5.35, 1.10, .85, .85, rt)], {'*': ('sasso', D42_SLATE)}, pane=wood_pane, wood=rt, dado=0, floor='slab', fcol=('#667A96', '#5A6E8A', '#7486A0', '#50627E'), ext='#6E7078', n=3, planks=('#4A3C38', '#544440', '#403430'))
    root, arms = d42_great_root(R, X, Y, h); rm.put(root, 0, dy, solid=False); rm.put(arms, 0, dy, 0, 0, 'Ceiling', False); [rm.box((x-.22, y-.20+dy, 0), (x+.22, y+.24+dy, 1.9)) for x, y in ((.42, 1.84), (2.94, 1.76), (-1.08, 2.08))]
    on_wall(rm, F, 'WallBack', d42_amber_niche(R), 3.03, out=.08); rm.light('omni', (-.32, Y-1.02, 1.12), '#FFA23A', 1.7, 4.2, True)
    on_wall(rm, F, 'WallBack', d42_nest_bed(R), 5.07, out=.06); on_wall(rm, F, 'WallBack', d42_resin_stove(R, h), .95, out=.10); rm.light('omni', (-2.40, Y-1.02, .33), '#FF6A1E', 1.05, 4.6, True)
    on_wall(rm, F, 'WallLeft', d42_mould_table(R), 3.30, out=.10); on_wall(rm, F, 'WallLeft', d42_resin_shelf(R), 3.30, 1.36, .10, False); rm.put(d42_sieves(R, h), -2.84, 1.55, 15, h-.02, 'Ceiling', False)
    on_wall(rm, F, 'WallRight', d42_shroom_logs(R), 3.85, out=.06); on_wall(rm, F, 'WallFront', d42_root_wash(R), 5.35, out=.10); on_wall(rm, F, 'WallLeft', d42_root_bunches(R), 1.15, 1.95, .10, False)
    m = MB(); box(m, R, (0, -.03, 0), (1.0, .06, .11), rt, 0, bev=.014); [seg(m, R, (x, -.03, 0), (x, -.15, .05), (.028, .028), '#8E6E50', .006) for x in (-.36, -.12, .12, .36)]; cloak(m, R, -.24, .02, 1.05, 1.05, '#5E7A46', -.13, '#D9C08A'); on_wall(rm, F, 'WallFront', m, 2.50, 1.62, .10, False)
    rm.put(d42_stump_table(R), .15, -.40, 0, solid=.50); [rm.put(p_stool(R, .19, .44, '#8E6E50', '#5E7A46'), .15+.74*math.cos(math.radians(a)), -.40+.74*math.sin(math.radians(a)), a) for a in (8, 172)]
    m = MB(); T = lambda x, y: (.15+x, -.40+y, .69)
    for (x, y), k in (((-.20, .20), 0), ((.05, .28), 1), ((.27, .12), 2)):                                                                 # la cernita: tre mucchi
        for i in range(8): a, q = 2.4*i, .085*((i+.5)/8)**.5; d42_shroom(m, *T(x+q*math.cos(a), y+q*math.sin(a)), R.uniform(.05, .075), (('#C98A4A', '#B8743A'), ('#E0A44A', '#EBBE6E'), ('#A89AC0', '#BCAED0'))[k][i % 2], '#EADFC4', R.uniform(-.8, .8))
    prop(m, 'chart', 'd42_betulla', d42_bark_map, *T(-.05, -.24), 12); knife(m, R, *T(.02, .02), 60); [prop(m, 'tankard', f'd42_h{i}', lambda o, Q, c=c: mug(o, 0, 0, 0, c), *T(x, y), 40*i) for i, (x, y, c) in enumerate(((.31, -.16, '#7E8EA0'), (-.33, -.06, '#E0A44A')))]
    prop(m, 'keepsake', 'd42_felce', d42_trapped_fern, -X+.42, -.328, .783, 96); prop(m, 'instrument', 'd42_flauto', d42_root_flute, 1.66, 2.17, .672, 8)
    prop(m, 'resin', 'd42_grani', lambda o, Q: d42_cup(o, Q, 0, 0, 0), -X+.38, .98, .78); prop(m, 'basket', 'd42_gerla', d42_gerla, 1.32, -Y+.36, 0, 160); prop(m, 'scoop', 'd42_mestolo', lambda o, Q: (soft(o, (.10, 0, 0), (.10, .09, .045), COPPER, 2.4, 0, 14, 7), tube(o, [(.06, 0, .035), (-.06, 0, .05), (-.22, 0, .02)], .008, col='#8E6E50', n=7, reg=W_PAINT[1])), -X+.52, .62, .78, 70); rm.put(m, 0, 0, solid=False)
    m = rm.g['Base']; mossy(m, R, [(lerp(-X, X, R.random())*.94, s_*(Y-.10), 0) for s_ in (-1, 1) for _ in range(7)]+[(s_*(X-.10), lerp(-Y, Y, R.random())*.9, 0) for s_ in (-1, 1) for _ in range(6)]+[(1.35, .55, .0), (-1.25, -.15, .0), (.95, -1.5, 0), (-.75, -1.7, 0), (-1.1, 1.05, 0), (1.9, -.9, 0)], 1.15); rm.put(p_bucket(R, .16, .28), -1.36, -2.20, 30)
    for x, y, z, d, s in ((1.30, -.75, h-.10, .22, .72), (-1.55, -.55, h-.10, .30, .78), (1.95, .75, h-.10, .26, .66)): rm.put(d42_resin_lamp(R, d, s), x, y, 0, z, 'Ceiling', False); rm.light('omni', (x, y, z-d-.18), '#FFB040', 1.9*s, 4.6)
    return rm
THEME_OF['cd_root_hut'] = 'd42_herbs'
ROOMS['cd_root_hut'] = cd_root_hut
# ==================================================================== casa lunga dei taglialegna
def d42_season_slice(R, r=1.20, t=.17):
    """La fetta del cedro caduto da solo: larga piu' di chi la guarda, tenuta da due cunei e due staffe. Ogni piolo dipinto segna un anello che la squadra ricorda; la crepa e' cucita con le farfalle di noce.
    Origine a terra sulla parete."""
    mb = MB(); zc = r+.13; sd = 1.7; W = lambda q, a: 1+.035*q*(math.sin(3*a+sd)+.6*math.sin(5*a+2*sd)+.4*math.sin(8*a+sd*3)); y = -.06-t; n = 64
    def ring(q, a):
        c = d42_mix(hx('#A8482C'), hx('#C06A3E'), q*1.5) if q < .74 else d42_mix(hx('#D9AC6E'), hx('#C99656'), (q-.74)*4); e = 1.
        for k, w, d in ((22., .30, .42), (5.3, .10, .34)): v = (q*k+.12*math.sin(3*a+sd)) % 1; e -= d*max(0., 1-abs(v-.86)/w)
        return tuple(z*e*(.96+.06*math.sin(a*31+q*13)) for z in c)
    with put(mb, 0, 0, zc):
        d42_disc(mb, r, ring, n, 60, .035, sd, y)
        G = [R.uniform(.4, 1.) for _ in range(n)]; f = lambda u, v: (lambda a, k: Vector((k*math.cos(a), lerp(y-.004, -.05, v), k*math.sin(a))))(6.28319*u, r*W(1, 6.28319*u)*(1.0 if v in (0, 1) else 1+(.055*G[int(u*n+.5) % n] if int(u*n+.5) % 2 else .012)))
        with tint(mb, '#7E4430'): sheet(mb, f, n, 5, W_PAINT[1], lambda u, v: (1.05 if int(u*n+.5) % 2 else .55), lambda u, v: (tri_wave(u*12), .1+.5*v), flip=True)
        a0 = math.radians(58); p = lambda q, d=0.: (q*r*math.cos(a0)-d*math.sin(a0), q*r*math.sin(a0)+d*math.cos(a0))                 # la crepa e le sue farfalle
        with tint(mb, '#3A2018'): mb.add([(q[0], y-.003, q[1]) for q in (p(.06), p(.5, -.012), p(1.0, -.030), p(1.0, .030), p(.5, .012))], [tuple(range(5))], [uv(PLASTER, .4, .4)]*5, [.6]*5, smooth=False)
        for q in (.42, .66, .88):
            c = p(q); w = .055+.05*q; cut_shape(mb, [(c[0]+u*math.cos(a0+1.5708)+v*math.cos(a0), c[1]+u*math.sin(a0+1.5708)+v*math.sin(a0)) for u, v in ((-w, .042), (0, .014), (w, .042), (w, -.042), (0, -.014), (-w, -.042))], y-.012, .02, '#5E3A26')
        P = ((.16, 200, '#D9A23A'), (.27, 150, '#46603A'), (.35, 262, '#4E7C8C'), (.46, 215, '#E8DCC0'), (.55, 170, '#C9503A'), (.61, 300, '#D9A23A'), (.68, 248, '#46603A'), (.74, 190, '#E8DCC0'), (.80, 325, '#4E7C8C'), (.86, 228, '#C9503A'), (.90, 158, '#D9A23A'), (.83, 278, '#46603A'), (.90, 205, '#E0A44A'))
        for q, a, c in P:
            a = math.radians(a); k = r*q*W(q, a); x, z = k*math.cos(a), k*math.sin(a); rod(mb, (x, y+.01, z), (x, y-.055, z), .016, '#8A5A36', n=8, reg=W_PAINT[1]); soft(mb, (x, y-.066, z-.029), (.060, .046, .058), c, 2, 0, 12, 8); [both(mb, [(x-.017, y-.034, z-.008), (x+.017, y-.034, z-.008), (x+s_*.036+.022, y-.018, z-.20-.03*(s_ > 0)), (x+s_*.036-.022, y-.018, z-.20-.03*(s_ > 0))], [(0, 1, 2, 3)], [uv(PLASTER, .4, .4)]*4, [tuple(v*(.9 if s_ > 0 else .75) for v in hx(c))]*4) for s_ in (-1, 1)]
        for s_ in (-1, 1): a = math.radians(90+s_*38); x, z = r*1.03*math.cos(a), r*1.03*math.sin(a); seg(mb, R, (x*.93, y-.012, z*.93), (x*1.06, y-.012, z*1.06), (.07, .014), IRONC, .004); seg(mb, R, (x*1.055, y-.012, z*1.055), (x*1.055, .02, z*1.055), (.07, .014), IRONC, .004)
    for s_ in (-1, 1): seg(mb, R, (s_*.34, -.15, .10), (s_*.98, -.15, .20), (.26, .20), '#8A5A36', .03); box(mb, R, (s_*.66, -.15, .05), (.80, .30, .10), '#6E452C', 0, bev=.02)
    mossy(mb, R, [(.60, -.22, .30)], .9); return mb
def d42_bunk_wall(R, L=5.64, d=.98, top=2.44):
    """La parete delle cuccette: sei letti in due file dentro un'ossatura di tronchi, ognuno con la sua tenda, la sua coperta e le sue cose. Si sale sui pioli dei ritti. Ritorna (sotto, sopra)."""
    lo, up = MB(), MB(); n = 3; k = L/n; H = '#B88A54'; dk = '#8A5E38'; zb = (.40, 1.46); fas = -d-.01
    CU = (('#46603A', '#D9A23A', '#A8432F'), ('#E2D2B0', '#4E7C8C', '#6E7E3E')); QC = ((('#A8432F', '#E2D2B0', '#7E3E24'), ('#46603A', '#D9C49A', '#8A9A4E'), ('#4E7C8C', '#E2D2B0', '#C9704A')), (('#D9A23A', '#7E4A34', '#E8DCC0'), ('#A8432F', '#46603A', '#D9A23A'), ('#8E9AA0', '#E8DCC0', '#4E6A7E')))
    for i in range(n+1):
        x = lerp(-L/2+.05, L/2-.05, i/n)
        for mb, a, b in ((lo, 0, 1.24), (up, 1.24, top)):
            with tint(mb, H): log(mb, R, (x, -d, a), (x, -d, b), .068, .066, wob=.06, ends=(1, 1)); [box(mb, R, (x, -d+.10+.155*(j+.5), (a+b)/2), (.04, .150, b-a-.01), tuple_hex('#A87846', R.uniform(.88, 1.06)), 2, bev=.006) for j in range(6)]
        if 0 < i < n:                                                                                                                      # pioli per salire
            for mb, Z in ((lo, (.30, .62, .94)), (up, (1.28, 1.72))): [(rod(mb, (x-.125, -d-.083, z), (x+.125, -d-.083, z), .019, '#D0A468', n=9, reg=W_PAINT[1]), soft(mb, (x, -d-.104, z-.012), (.026, .016, .026), IRONC, 2, 0, 7, 5)) for z in Z]
    for r_, (mb, z) in enumerate(((lo, zb[0]), (up, zb[1]))):
        box(mb, R, (0, -d/2, z-.05), (L-.08, d-.06, .06), dk, 0, bev=.010); box(mb, R, (0, -.02, z+.45), (L-.08, .03, .92), '#8E4426', 0, bev=.008)
        for i in range(n):
            x = -L/2+k*(i+.5); w = k-.16; c = CU[r_][i]; q = QC[r_][i]; s_ = -1 if (i+r_) % 2 else 1; box(mb, R, (x, -d, z+.02), (w+.02, .055, .20), H, 0, bev=.016); box(mb, R, (x, -d, z+.90), (w+.02, .06, .14), H, 0, bev=.016)
            P = [(x-w/2+w*j/16, z+.86-.045*abs(math.sin(math.pi*4*j/16))) for j in range(17)]; cut_shape(mb, [(x+w/2, z+.90), (x-w/2, z+.90)]+P, -d-.045, .02, dk)                                                   # smerlo della mantovana
            soft(mb, (x, -d/2, z), (w-.02, d-.22, .16), '#E8DCC0', 5, .03, 22, 7); cushion(mb, (x-s_*(w/2-.20), -d/2+.06, z+.23), .42, '#F0E6CC', -60, s_*90, .13)
            if (r_, i) != (1, 2):
                with put(mb, x-s_*(w/2-.44), -d/2, z-.33, s_*90): quilt(mb, d-.36, w-.52, .52, q, (5, 6), .04, .05)
            else: soft(mb, (x+.35, -d/2, z+.15), (.62, .34, .30), '#8E9AA0', 3, .05, 18, 10); [ring_rod(mb, (x+.35+q_, -d/2, z+.30), .165, .010, '#7E4A34', 16, 'x') for q_ in (-.16, .16)]           # la cuccetta libera: coperta arrotolata
            for j, side in enumerate((-1, 1)):
                if (r_, i) == (0, 0) and side > 0: continue
                curtain(mb, x+side*(w/2-.215), z+.88, .34, .80, c, side, -d+.075)
            box(mb, R, (x-s_*(w/2-.16), -.10, z+.62), (.30, .18, .028), H, 0, bev=.006)
    [box(up, R, (0, y, top+.03), (L+.06, .17, .05), tuple_hex(H, c), 0, bev=.010) for y, c in ((-.10, .9), (-.28, 1.0), (-.46, .95), (-.64, 1.04), (-.82, .92), (-1.0, 1.0))]
    for i in range(n):                                                                                                                     # cassoni sotto i letti, uno a testa, col segno intagliato
        x = -L/2+k*(i+.5); c = ('#A8432F', '#D9A23A', '#46603A')[i]; box(lo, R, (x, -d+.06, .16), (k-.24, .06, .27), '#9A6A3E', 0, bev=.012); [box(lo, R, (x+s_*(k-.24)*.40, -d+.025, .16), (.05, .02, .27), IRONC, 2, bev=.004) for s_ in (-1, 1)]; tube(lo, [(x-.10, -d+.02, .20), (x-.07, -d-.02, .14), (x+.07, -d-.02, .14), (x+.10, -d+.02, .20)], .012, col=ROPE, n=6, reg=PLASTER, k=3)
        for s_ in (-1, 1):
            xx = x+s_*.36
            with put(lo, xx, -d+.026, .165): [soft(lo, (.038*math.cos(a), 0, .038*math.sin(a)-.018), (.040, .012, .036), c, 2, 0, 8, 5) for a in ((1.2566*j+1.57 for j in range(5)) if i == 0 else (1.5708*j for j in range(4)) if i == 1 else (1.0472*j for j in range(6)))]
    x = -L/2+k*.5; w = k-.16; axe_hung(lo, R, x+w/2-.18, zb[0]+.70, .50, 0, H, -.06)
    with put(lo, x+w/2-.45, -.05, zb[0]+.62): [box(lo, R, (0, 0, z), (.26, .014, .03), '#D9C08A', 0, bev=.003) for z in (0, .14)]; [box(lo, R, (s_*.115, 0, .07), (.03, .014, .17), '#D9C08A', 2, bev=.003) for s_ in (-1, 1)]; quad(lo, [(-.10, .004, 0), (.10, .004, 0), (.10, .004, .14), (-.10, .004, .14)], PLASTER, .8); [soft(lo, (a, -.004, b), (c_, .008, d_), q_, 2, .1, 9, 5) for a, b, c_, d_, q_ in ((-.03, .015, .09, .08, '#5E7A46'), (.05, .015, .07, .06, '#7E8E4A'), (.06, .095, .025, .025, '#E0A44A'))]
    x = -L/2+k*1.5; ship_lantern(lo, R, x-(w/2-.16)*(-1 if 1 % 2 else 1), -.10, zb[0]+.634, .72, **RUSTL)
    [knit_sock(up, -L/2+k*(i+.5)+.55, -d-.05, zb[1]+.0, .8, a, b, 10) for i, a, b in ((0, '#A8432F', '#E8DCC0'),)]; return lo, up
def d42_entry_pegs(R, w=1.02):
    """Appena dentro: tronchetto coi rami mozzi per i mantelli, sotto la panchetta e gli scarponi in fila sulla stuoia."""
    mb = MB(); log(mb, R, (-w/2, -.05, 1.66), (w/2, -.05, 1.66), .055, .050, wob=.1); [tube(mb, [(x, -.07, 1.66), (x+.01, -.15, 1.70), (x, -.19, 1.76)], .019, .012, HONEYC, 8, W_PAINT[1], 3) for x in (-.40, -.13, .14, .41)]
    cloak(mb, R, -.40, 1.72, 1.05, 1.02, '#46603A', -.13, '#D9C08A'); cloak(mb, R, .14, 1.72, .95, .92, '#7E3E24', -.13, '#D9A23A'); box(mb, R, (0, -.24, .008), (w, .42, .016), '#8E7A4E', 0, bev=.004); return mb
def d42_pins(R):
    """Birilli di ramo coi colletti dipinti: la partita di stasera si e' fermata a quattro giu'."""
    mb = MB(); box(mb, R, (0, 0, .010), (.86, .86, .020), '#C9A468', 0, bev=.005); P = [(i*.22, j*.22) for i in (-1, 0, 1) for j in (-1, 0, 1)]; prof = [(0, 0, .6), (.032, 0, .8), (.040, .05, 1), (.036, .13, .95), (.020, .19, .9), (.027, .23, 1), (.020, .262, 1), (0, .266, 1)]
    for k, (x, y) in enumerate(P):
        c = ('#A8432F', '#46603A', '#D9A23A')[k % 3]
        if k in (1, 4, 5):
            with put(mb, x+.06, y-.03, .058, 47*k, 90): turn(mb, prof, '#DCB47E', reg=W_PAINT[1], n=12); turn(mb, [(.0225, .182, .9), (.0245, .192, 1), (.0245, .200, .95)], c, reg=PLASTER, n=12)
        elif k != 7: turn(mb, prof, '#DCB47E', (x, y, .02), W_PAINT[1], 12); turn(mb, [(.0225, .182, .9), (.0245, .192, 1), (.0245, .200, .95)], c, (x, y, .02), PLASTER, 12)
    return mb
def d42_pin(m, Q):
    with put(m, -.13, 0, .040, 90, 90): turn(m, [(0, 0, .6), (.032, 0, .8), (.040, .05, 1), (.036, .13, .95), (.020, .19, .9), (.027, .23, 1), (.020, .262, 1), (0, .266, 1)], '#DCB47E', reg=W_PAINT[1], n=14); turn(m, [(.0225, .182, .9), (.0250, .192, 1), (.0250, .200, .95)], '#4E7C8C', reg=PLASTER, n=14)
def d42_morris(m, Q):
    """Il gioco del mulino inciso su un'asse: sassi chiari e pigne scure, tocca ai sassi."""
    box(m, Q, (0, 0, .011), (.27, .27, .022), '#D0A060', 0, bev=.006); z = .0226; [box(m, Q, (a*s*(1-ax), a*s*ax, z), (.004 if not ax else 2*s+.004, (2*s+.004 if not ax else .004), .0012), '#5E3424', ax ^ 1, bev=.0003) for s in (.110, .072, .034) for a in (-1, 1) for ax in (0, 1)]
    [box(m, Q, (a*.072*(1-ax), a*.072*ax, z), (.076 if not ax else .004, .004 if not ax else .076, .0012), '#5E3424', ax, bev=.0003) for a in (-1, 1) for ax in (0, 1)]
    [soft(m, (x, y, .022), (.021, .019, .012), '#E8E2D2', 2.2, .1, 9, 5) for x, y in ((-.11, -.11), (0, -.11), (.072, 0), (-.034, .034), (.11, .11))]; [soft(m, (x, y, .022), (.018, .018, .018), '#6E3E28', 2, .15, 9, 5) for x, y in ((-.072, .072), (0, .072), (.034, -.034), (.11, 0))]
def d42_ladle_bowl(m, Q):
    """Zuppa tenuta in caldo sulla pietra del focolare."""
    bowl(m, 0, 0, 0, .095, '#8A5A36', '#C9803A'); [soft(m, (.045*math.cos(a), .045*math.sin(a), .052), (.026, .022, .012), c, 2.2, .1, 8, 4) for a, c in ((.5, '#E0A44A'), (2.4, '#7E9A4E'), (4.3, '#E8DCC0'))]
def d42_carving(m, Q):
    """Un cucchiaio per meta' ancora ramo, col coltello piantato nel ceppetto accanto."""
    tube(m, [(-.13, 0, .024), (-.02, .004, .026)], .021, .019, '#7E4A34', 11, W_PAINT[1], 3); tube(m, [(-.03, .004, .026), (.05, 0, .024), (.09, 0, .022)], .013, .010, '#E6BE84', 10, W_PAINT[1], 3); soft(m, (.125, 0, .008), (.085, .056, .028), '#E6BE84', 2.2, 0, 14, 7, reg=W_PAINT[1]); soft(m, (.125, 0, .026), (.060, .036, .012), '#C99A5E', 2, 0, 12, 5); wood_curls(m, Q, .0, .06, .16, .02, 7)
def cd_long_house(R):
    """Casa lunga dei taglialegna: si entra, si appende il mantello, si asciugano le calze al focolare, si mangia insieme, si gioca, si dorme nella parete delle cuccette."""
    rm = Room('cd_long_house'); X, Y, h, zr = 3.9, 3.1, 2.60, 4.35; D = X+1.25
    F = cedar_room(rm, R, X, Y, h, [('WallFront', D, '#46603A', '#8E5E34', 'outside')], [('WallFront', 6.825, .95, .9, 1.0, HONEYC), ('WallLeft', .775, 1.05, .85, 1.0, HONEYC), ('WallLeft', 5.425, 1.05, .85, 1.0, HONEYC)], n=4, top='x', zr=zr)
    G = globals(); st = G['stub']; G['stub'] = lambda mb, R, x, y, z: st(mb, R, -.90, y+.10, z)                                         # la candela sta in fondo alla mensola, lontana dalla pelle
    try:
        with d42_still(): m = p_logger_hearth(R, h)
    finally: G['stub'] = st
    for x, a, b in ((-.80, '#A8432F', '#E8DCC0'), (-.62, '#A8432F', '#E8DCC0'), (.60, '#46603A', '#D9A23A'), (.80, '#4E7C8C', '#E8DCC0')): knit_sock(m, x, -1.005, 1.405, 1.15, a, b, -90); rod(m, (x, -.95, 1.43), (x, -1.01, 1.44), .007, IRONC, n=6)
    on_wall(rm, F, 'WallBack', m, 2.35, out=.03); rm.light('omni', (-X+2.35, Y-1.60, .80), '#FF8A3A', 1.7, 6., True)
    on_wall(rm, F, 'WallBack', p_tool_wall(R, 2.2), 4.65, 1.0, .06, False); on_wall(rm, F, 'WallBack', p_pan_rack(R, .8), .75, 1.75, .06, False); on_wall(rm, F, 'WallBack', p_logs(R, .95, 4), .72, out=.06); on_wall(rm, F, 'WallBack', p_split_basket(R), 3.75, out=.42); on_wall(rm, F, 'WallBack', p_bench(R, 1.35, .32, .45, '#A87440'), 5.05, out=.24)
    lo, up = d42_bunk_wall(R); on_wall(rm, F, 'WallRight', lo, 3.10, out=.05); x, y, rz, _ = F['WallRight']; rm.put(up, X-.05, 0, rz, 0, 'WallRight', False); rm.light('omni', (X-.62, .52, 1.06), '#FFB45E', .8, 2.4)
    on_wall(rm, F, 'WallLeft', d42_season_slice(R), 3.10, out=.02)
    rm.put(p_rug_oval(R, 2.0, 1.25, ('#46603A', '#46603A', '#A04A2C', '#C2A070', '#46603A', '#A04A2C', '#C2A070')), -.35, -.35, 0, .004, solid=False)
    m = p_table(R, 2.1, .88, .76, '#B8854E'); loaf(m, R, -.05, .22, .762, .30, 15); jug(m, R, .22, .16, .762, '#4E6A3E', .24, 30); clay_mug(m, R, -.80, -.22, .762, '#4A4644', 20); clay_mug(m, R, -.82, .24, .762, '#7E4A34', 200); candle(m, R, .02, -.05, .762); plate(m, R, .62, -.22, .762); plate(m, R, .66, .22, .762); prop(m, 'toy', 'd42_mulino', d42_morris, -.52, .0, .762, 4); rm.put(m, -.35, -.35, 0)
    [rm.put(p_bench(R, 1.7, .34, .44, '#A87440'), -.35, y, 0) for y in (-.97, .67)]
    rm.put(p_axe_stump(R), -3.28, 1.72, 60)
    x, y, rz, _ = F['WallFront']; rm.put(d42_entry_pegs(R), x-3.75, y+.10, rz, 0, 'WallFront', False); m = MB(); [prop(m, 'boots', f'd42_{i}', lambda o, Q, c=c: boots(o, Q, 0, 0, 0, c), x, -Y+.36, .018, 180+a) for i, (x, c, a) in enumerate(((-.18, '#5E3E2A', 5), (.16, '#6E4430', -8), (.46, '#4E3A32', 3)))]
    rm.put(d42_pins(R), -2.55, -2.42, 8, solid=False); prop(m, 'toy', 'd42_birillo', d42_pin, -2.35, -2.02, .0, 35); prop(m, 'ball', 'd42_palla', lambda o, Q: (soft(o, (0, 0, 0), (.15, .15, .15), '#B87A46', 2, .02, 20, 14, reg=W_PAINT[1]), ring_rod(o, (0, 0, .075), .0752, .003, '#7E4A34', 22, 'x')), -1.70, -1.90, 0, 40)
    prop(m, 'broth', 'd42_zuppa', d42_ladle_bowl, -X+2.35+.78, Y-1.02, .125, 0); prop(m, 'keepsake', 'd42_cucchiaio', d42_carving, 1.25, Y-.26, .452, 20); prop(m, 'folded', 'd42_coperta', lambda o, Q: folded(o, Q, 0, 0, 0), .78, Y-.26, .452, 5); prop(m, 'hat', 'd42_berretto', lambda o, Q: (turn(o, [(.098, .0, .7), (.112, .004, .95), (.114, .045, 1), (.106, .050, .8), (.100, .055, .9), (.088, .105, 1), (.050, .140, 1.05), (0, .150, 1.05)], '#46603A', reg=PLASTER, n=22, wob=.03, sm=1), soft(o, (0, 0, .140), (.055, .055, .05), '#E8DCC0', 2, .15, 12, 8)), 1.62, Y-.26, .452, 0); rm.put(m, 0, 0, solid=False)
    dustfloor(rm, R, ((-2.95, 1.30, .45, .35),)); cedar_lights(rm, R, ((-.35, -.35, h+.02, .10), (1.9, -.2, h+.02, .10), (-2.5, -.9, h+.02, .10)), 1.0); return rm
THEME_OF['cd_long_house'] = 'd42_inn'
ROOMS['cd_long_house'] = cd_long_house
