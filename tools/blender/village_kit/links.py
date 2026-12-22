# ---------- pezzi di raccordo: tengono insieme gli edifici in piazze, cortili e borghi (modulo di 3 m)
OAK, LIME, HONEY, RUIN = '#8A6844', '#EFE3CA', '#CDBB98', '#B0A08E'
def corbel(mb, R, a, b, r=.06): log(mb, R, a, b, r, wob=.08, seg=3)
# --- portico: campata profonda 2,4 m, muro dell'edificio a y = +1,2, colonne a y = -1,2
P_D, P_E, P_LOW, P_TOP = 1.2, .42, 2.42, 3.28
def portico_z(d): return lerp(P_LOW, P_TOP, d/(2*P_D))                                           # d = distanza dalla linea delle colonne
def portico_post(mb, R, x, y, dirs):
    with tint(mb, HONEY):
        with put(mb, x, y, -.35): plinth(mb, R, .52, .62)
    with tint(mb, OAK):
        log(mb, R, (x, y, .22), (x+.01, y, 2.24), .125, .115, wob=.10, seg=5, ends=(0, 0)); plank(mb, R, (x, y, 2.17), (.36, .36, .13), bev=.03)
        for dx, dy in dirs: corbel(mb, R, (x+dx*.05, y+dy*.05, 1.52), (x+dx*.62, y+dy*.62, 2.24), .062)
def plinth(mb, R, w, h):
    """Base di colonna: blocco sotto e cuscino sopra, quattro facce di pietra."""
    for k, (a, z0, z1) in enumerate(((w/2, 0, h*.62), (w/2-.07, h*.62, h))):
        for x, y, rz, L in face_sides(-a, a, -a, a):
            with put(mb, x, y, 0, rz): stone(mb, R, 0, z0, L, z1-z0, .05)
        with put(mb, 0, 0, z1-.005, 0, -90): stone(mb, R, -a, -a, 2*a, 2*a, .035)
def portico_frame(mb, R, x0, x1, step=.6):
    with tint(mb, OAK):
        log(mb, R, (x0-.02, -P_D, 2.33), (x1+.02, -P_D, 2.33), .125, .125, wob=.07, ends=(0, 0)); log(mb, R, (x0-.02, P_D-.09, 3.02), (x1+.02, P_D-.09, 3.02), .10, .10, wob=.07, ends=(0, 0))
        n = round((x1-x0)/step)
        for i in range(n): x = x0+(i+.5)*step; log(mb, R, (x, P_D-.02, portico_z(2*P_D)-.13), (x, -P_D-P_E+.04, portico_z(-P_E)-.13), .058, wob=.10, seg=3, ends=(0, 1))
def portico_bay(col='#8C5A46', cover='shingle', extra=None):
    def go(R):
        mb = MB(); X = 1.5; portico_post(mb, R, -X, -P_D, [(1, 0), (0, 1)]); portico_frame(mb, R, -X, X)
        with tint(mb, OAK): corbel(mb, R, (X-.05, -P_D, 1.52), (X-.62, -P_D, 2.24), .062); log(mb, R, (-X, -P_D, 2.30), (-X, P_D, 2.30), .10, wob=.08, ends=(0, 0)); log(mb, R, (-X, P_D-.10, 2.25), (-X, P_D-.10, 3.02), .09, wob=.08, ends=(0, 0))
        roof_face(mb, R, lambda u, v: Vector((lerp(-X, X, u), lerp(-P_D-P_E, P_D, v), portico_z(lerp(-P_E, 2*P_D, v)))), cover, col, su=.33, sv=.30, T=.07)
        if extra: extra(mb, R)
        blade(mb, R, (-X+.3, -P_D, -.02), .2, .03, .3, 0, 0); return mb, [((-X-.2, -P_D-.2, -.35), (-X+.2, -P_D+.2, 2.3)), ((-X, -P_D-.3, 3.3), (X, P_D, 3.4))]
    return go
def portico_goods(mb, R):
    """Panca, cesti e trecce d'aglio: il portico abitato."""
    merge(mb, bench(R), .25, .78, 0, 0, .95); merge(mb, basket(R), -.95, .80); merge(mb, pot(R, 1.0), 1.22, .92); lantern(mb, R, 0, -P_D, 2.10)
    for x in (-.6, -.3, .55):
        log_iron(mb, R, (x, P_D-.12, 2.95), (x, P_D-.12, 2.5))
        with tint(mb, '#EADFC4' if x < 0 else '#B5533A'):
            for i in range(L3(7, 4, 2)): boulder(mb, R, (x+R.uniform(-.03, .03), P_D-.16, 1.86+i*.09*L3(1, 1.7, 3)), (.12, .11, .10), .05) if C.lod == 0 else lathe(mb, [(0, 0, .8), (.06, .05, 1), (0, .11, 1)], PLASTER, (x, P_D-.16, 1.86+i*.09*L3(1, 1.7, 3)), n=5)
def portico_corner(outer):
    """Angolo 2,4 x 2,4: interno = muri a +Y e +X con conversa; esterno = gira attorno allo spigolo di un edificio, con displuvio."""
    def go(R):
        mb = MB(); D, E = P_D, P_E; portico_post(mb, R, -D, -D, [(1, 0), (0, 1)] if outer else [])
        with tint(mb, OAK):
            if outer:
                for rz in (0, -90):
                    a_, b_ = ((-D, -D, 2.33), (D, -D, 2.33)) if rz == 0 else ((-D, -D, 2.33), (-D, D, 2.33)); log(mb, R, a_, b_, .125, .125, wob=.07)
            for x, y in (((-D, D), (D, -D)) if not outer else ()): log(mb, R, (-D, -D, 2.33), (x, y, 2.33), .10, wob=.08, ends=(0, 0))
            log(mb, R, (-D-(E*.8 if outer else 0), -D-(E*.8 if outer else 0), portico_z(-E*.8 if outer else 0)-.12), (D, D, portico_z(2*D)-.12), .085, wob=.08)
            if not outer: log(mb, R, (-D, D-.09, 3.02), (D, D-.09, 3.02), .10, wob=.07, ends=(0, 0)); log(mb, R, (D-.09, -D, 3.02), (D-.09, D, 3.02), .10, wob=.07, ends=(0, 0))
        a = -D-E; zt = portico_z(2*D)
        if outer:                                                                                 # due falde che si stringono verso lo spigolo dell'edificio
            f1 = lambda u, v: Vector((lerp(lerp(a, D, v), D, u), lerp(a, D, v), portico_z(lerp(-E, 2*D, v)))); f2 = lambda u, v: Vector((lerp(a, D, v), lerp(D, lerp(a, D, v), u), portico_z(lerp(-E, 2*D, v))))
        else:                                                                                     # si allargano verso i muri, conversa in mezzo
            f1 = lambda u, v: Vector((lerp(-D, lerp(-D, D, v), u), lerp(-D, D, v), portico_z(2*D*v))); f2 = lambda u, v: Vector((lerp(-D, D, v), lerp(lerp(-D, D, v), -D, u), portico_z(2*D*v)))
        for f in (f1, f2): roof_face(mb, R, f, 'shingle', '#8C5A46', su=.33, sv=.30, T=.07)
        with tint(mb, '#7A6A58'):
            for i in range(L3(7, 5, 3)): n = L3(7, 5, 3); p = lambda t: Vector((lerp(a if outer else -D, D, t), lerp(a if outer else -D, D, t), portico_z(lerp(-E if outer else 0, 2*D, t))+(.07 if outer else .03))); log(mb, R, p(i/n), p((i+1)/n), .075 if outer else .05, wob=.08, seg=1, ends=(i == 0, i == n-1))
        blade(mb, R, (-D+.3, -D, -.02), .2, .03, .3, 0, 0); return mb, [((-D-.2, -D-.2, -.35), (-D+.2, -D+.2, 2.3)), ((-D, -D, 3.3), (D, D, 3.4))]
    return go
def portico_end(R):
    """Testata: colonna, parapetto di pietra con vasi e timpanetto di assi. Vale per il capo destro e per il sinistro."""
    mb = MB(); portico_post(mb, R, 0, -P_D, [(0, 1)])
    with tint(mb, HONEY), put(mb, .17, -P_D+.28, 0, 90): rows_wall(mb, R, lambda a, b: [(0, 1.98)], -.35, .78, .06, row=(.22, .32), wd=(.35, .7), both=True, th=.30)
    with tint(mb, HONEY):
        for i in range(4):
            with put(mb, 0, -P_D+.28+1.98*(i+.5)/4, .77, 90, -90): stone(mb, R, -.247, -.22, .495, .44, .09)
    with put(mb, .03, -P_D, 0, 90): plank_wall(mb, R, 2*P_D, 1, 2.40, '#B08C5E', top=lambda x: max(0, portico_z(x)-2.40-.09), step=.20)
    with put(mb, -.03, P_D, 0, -90): plank_wall(mb, R, 2*P_D, 1, 2.40, '#B08C5E', top=lambda x: max(0, portico_z(2*P_D-x)-2.40-.09), step=.20)
    with tint(mb, OAK): log(mb, R, (0, -P_D-.02, 2.34), (0, P_D, 2.34), .115, wob=.08); log(mb, R, (0, -P_D-P_E, portico_z(-P_E)-.02), (0, P_D, 3.24), .10, wob=.07)
    merge(mb, pot(R, .9, True), 0, -.35, .84); merge(mb, pot(R, .7), .02, .45, .84); tufts(mb, R, [(.25, -.6), (-.25, .3), (.28, .5)])
    return mb, [((-.2, -P_D-.25, -.35), (.2, P_D, .85)), ((-.2, -P_D-.2, .85), (.2, -P_D+.2, 2.4))]
# --- muri a secco: bassi (due facce), di contenimento (una faccia, il terreno copre il retro)
def caps(mb, R, x0, x1, z, dep, y0=0., th=.13):
    n = max(1, round((x1-x0)/L3(.52, .7, 1.1))); cut = [x0+(x1-x0)*(i+(R.uniform(-.2, .2) if 0 < i < n else 0))/n for i in range(n+1)]
    for a, b in zip(cut, cut[1:]):
        o = R.uniform(-.03, .03)
        with put(mb, 0, y0+o, z, 0, 0): stone(mb, R, a, 0, b-a, th*R.uniform(.85, 1.25), .05)
        with put(mb, (a+b)/2, y0+dep/2+o, z+th*.62, R.uniform(-3, 3), -90+R.uniform(-3, 3)): stone(mb, R, -(b-a)/2, -dep/2-.04, b-a, dep+.08, .09)
def wall_low(kind):
    def go(R):
        mb = MB(); H, th = .78, .46; end = lambda b: 1.5-max(0, b-.05)*1.15+.22*n3((b*3, 2, 0), 1.5)
        with tint(mb, RUIN):
            if kind == 'straight':
                with put(mb, 0, -th/2, 0): rows_wall(mb, R, lambda a, b: [(-1.5, 1.5)], -.45, H, .08, row=(.16, .27), wd=(.26, .62), both=True, th=th); caps(mb, R, -1.5, 1.5, H-.02, th)
            elif kind == 'end':
                with put(mb, 0, -th/2, 0): rows_wall(mb, R, lambda a, b: [(-1.5, end(b))], -.45, H, .08, row=(.16, .27), wd=(.26, .62), both=True, th=th); caps(mb, R, -1.5, .30, H-.02, th)
                for i in range(L3(13, 9, 5)): s_ = R.uniform(.14, .34); boulder(mb, R, (R.uniform(.7, 2.0), R.uniform(-.6, .6), -.05), (s_*1.3, s_, s_*.75), .12)
            else:
                with put(mb, 0, -th/2, 0): rows_wall(mb, R, lambda a, b: [(-1.5, th/2)], -.45, H, .08, row=(.16, .27), wd=(.26, .62), both=True, th=th); caps(mb, R, -1.5, -th/2-.05, H-.02, th)
                with put(mb, th/2, 0, 0, 90): rows_wall(mb, R, lambda a, b: [(th/2, 1.5)], -.45, H, .08, row=(.16, .27), wd=(.26, .62), both=True, th=th); caps(mb, R, th/2+.03, 1.5, H-.02, th)
                
                with put(mb, 0, 0, H-.03, 2): plinth(mb, R, .60, .21)
        B = {'straight': [((-1.5, -.27, -.45), (1.5, .27, .92))], 'end': [((-1.5, -.27, -.45), (.4, .27, .92)), ((.4, -.27, -.45), (1.1, .27, .5))], 'corner': [((-1.5, -.27, -.45), (.27, .27, .92)), ((-.27, .27, -.45), (.27, 1.5, .92))]}[kind]
        moss(mb, R, -1.4, -.3 if kind == 'corner' else 1.0 if kind == 'straight' else .1, H+.10, 9); return mb, B
    return go
def moss(mb, R, x0, x1, z, k, y=.18):
    """Ciuffi e foglie sul ciglio, piu' un ramo d'edera che scende."""
    for _ in range(L3(k, k//2, k//4)): blade(mb, R, (R.uniform(x0, x1), R.uniform(-y, y), z), R.uniform(.12, .3), L3(.035, .06, .1), R.uniform(.3, .9), R.uniform(0, 6.28), R.choice((0, 1, 3)), .7)
def creeper(mb, R, x, z, w, h, k=110, y=-.10):
    """Edera che cade da un ciglio: fitta in alto, a punta in basso."""
    def f(u, v): d = v**1.35; q = (1-d)**.7; return Vector((x+(u-.5)*w*(.35+.65*q)+.10*math.sin(d*7+x), y, z-h*d)), (0, -1, .1)
    ivy(mb, R, f, k, .15)
def wall_retain(H, kind):
    bat = .10
    def face(mb, R, x0, x1, end=None):
        with put(mb, 0, 0, 0, 0, bat*180/math.pi*-.55): rows_wall(mb, R, end or (lambda a, b: [(x0, x1)]), -.55, H-.08, .11, row=(.22, .40), wd=(.32, .85), back_=(.34, .29, .25), both=bool(end), th=.5)
        if not end: caps(mb, R, x0, x1, H-.10, .50, y0=H*math.tan(bat*.55)-.05)
    def go(R):
        mb = MB(); top = H*math.tan(bat*.55); e = lambda a, b: [(-1.5, 1.45-max(0, (a+b)/2+.1)*(2.1/H)+.30*n3((b*2, 7, 0), 1.7))]
        with tint(mb, RUIN if H < 2 else '#BBA98C'):
            if kind == 'straight': face(mb, R, -1.5, 1.5)
            elif kind == 'end':
                face(mb, R, -1.5, 1.5, e); caps(mb, R, -1.5, -.75, H-.10, .5, y0=top-.05)
                for i in range(L3(18, 11, 6)): s_ = R.uniform(.16, .46); boulder(mb, R, (R.uniform(.2, 1.9), R.uniform(-1.0, .3), -.08), (s_*1.3, s_, s_*.8), .13)
            else:                                                                                 # angolo sporgente: fronte e fianco destro, con cantonali
                face(mb, R, -1.5, 0)
                with put(mb, 0, 0, 0, 90): face(mb, R, 0, 1.5)
                z = -.5; k = 0
                while z < H-.12:
                    h = min(.36, H-.10-z); o = (z+h/2)*math.tan(bat*.55); a, b = ((.62, .38) if k % 2 else (.38, .62)); k += 1
                    with put(mb, -o+.05, o-.05, 0): stone(mb, R, -a, z, a, h, .10)
                    with put(mb, -o+.05, o-.05, 0, 90): stone(mb, R, 0, z, b, h, .10)
                    z += h
                with put(mb, -top-.20, top+.20, H-.02, 0, -90): stone(mb, R, -.33, -.33, .66, .66, .08)
        if kind != 'end': creeper(mb, R, -.7 if H < 2 else -.85, H, .9, H*.72, 120); 
        with put(mb, 0, top+.2, 0): moss(mb, R, -1.4, -.1 if kind == 'corner' else 1.3 if kind == 'straight' else -.5, H+.02, 16)
        return mb, {'straight': [((-1.5, -.06, -.55), (1.5, .55, H))], 'end': [((-1.5, -.06, -.55), (-.5, .55, H)), ((-.5, -.06, -.55), (.6, .55, H*.5))], 'corner': [((-1.5, -.06, -.55), (.06, .55, H)), ((-.55, .55, -.55), (.06, 1.5, H))]}[kind]
    return go
# --- scale di pietra; collisione a rampa: (angolo basso, angolo alto, quota davanti, quota dietro)
def tread_row(mb, R, w, y0, y1, z, z_low, irregular=0.):
    m = max(2, round(w/L3(.72, 1., 2.))); cut = [-w/2+w*(i+(R.uniform(-.22, .22) if 0 < i < m else 0))/m for i in range(m+1)]
    for a, b in zip(cut, cut[1:]):
        o = R.uniform(-1, 1)*irregular
        with put(mb, 0, y0-o, z-.055+o*.25, 0, -90): stone(mb, R, a, 0, b-a, y1-y0+.05+o, .065)
        stone(mb, R, a, z_low-.06, b-a, z-z_low+.05, .07, y0-o)
    for x in (-w/2, w/2): p = [(x, y0, z_low-.35), (x, y1+.02, z_low-.35), (x, y1+.02, z-.06), (x, y0, z-.06)]; quad(mb, p if x > 0 else p[::-1], PLASTER, (.42, .36, .30))
    quad(mb, [(-w/2, y0, z-.06), (w/2, y0, z-.06), (w/2, y1+.02, z-.06), (-w/2, y1+.02, z-.06)], PLASTER, (.36, .30, .25)); quad(mb, [(-w/2, y0, z_low-.35), (w/2, y0, z_low-.35), (w/2, y0, z-.06), (-w/2, y0, z-.06)], PLASTER, (.36, .30, .25))
def stairs_wide(R):
    """Cinque gradini, 4 m di larghezza, 1 m di dislivello: il ciglio alto sta a y = +0,9."""
    mb = MB(); n, run = 5, .36
    with tint(mb, HONEY):
        for i in range(n): tread_row(mb, R, 4., .9-run*(n-i), .9-run*(n-i-1), .2*(i+1), .2*i)
        for sg in (-1, 1):                                                                        # spallette
            with put(mb, sg*2.24-.22, -1.08, 0): rows_wall(mb, R, lambda a, b: [(0, .44)], -.4, .52, .07, row=(.26, .32), wd=(.42, .5), both=True, th=.55)
            with put(mb, sg*2.24, -.80, .50, 0, -90): stone(mb, R, -.29, -.33, .58, .66, .13)
            with put(mb, sg*2.24-.22, -.50, 0): rows_wall(mb, R, lambda a, b: [(0, .44)], -.4, 1.02, .07, row=(.26, .34), wd=(.42, .5), both=True, th=1.4)
            for q in range(3):
                with put(mb, sg*2.24, -.28+.48*q, 1.0, 0, -90): stone(mb, R, -.29, -.25, .58, .5, .12)
    merge(mb, pot(R, 1.05, True), 2.24, -.82, .60); merge(mb, pot(R, 1.05, True), -2.24, -.82, .60); tufts(mb, R, [(x, -1.05) for x in (-1.6, -.4, .9, 1.7)])
    return mb, [((-2., -.9, -.3), (2., .9, 0), 0., 1.), ((-2.5, -1.1, -.4), (-2., .95, 1.1)), ((2., -1.1, -.4), (2.5, .95, 1.1))]
def stairs_ramp(R):
    """Gradoni lunghi: 2,5 m di larghezza, 2,5 m di dislivello su 6 m."""
    mb = MB(); n, run = 10, .6
    with tint(mb, RUIN):
        for i in range(n): w = 2.5; tread_row(mb, R, w, -3+run*i, -3+run*(i+1), .25*(i+1), .25*i, .035)
        for sg in (-1, 1):
            for i in range(L3(12, 10, 6)): k = L3(12, 10, 6); y = -3+6*(i+.5)/k; s_ = R.uniform(.34, .52); boulder(mb, R, (sg*(1.42+R.uniform(-.05, .08)), y, (y+3)*2.5/6-.22), (s_*1.15, 6/k*1.05, s_*1.15), .10)
    for i in range(n):
        for _ in range(L3(5, 3, 1)): blade(mb, R, (R.uniform(-1.2, 1.2), -3+run*i+run*.96, .25*(i+1)), R.uniform(.08, .2), L3(.03, .05, .09), .6, R.uniform(0, 6.28), R.choice((0, 1, 3)), .7)
    for sg in (-1, 1):
        for i in range(8): y = -2.7+.75*i; [blade(mb, R, (sg*R.uniform(1.6, 1.8), y+R.gauss(0, .12), (y+3)*2.5/6-.1), R.uniform(.2, .45), L3(.035, .06, .1), .5, R.uniform(0, 6.28), R.choice((0, 1, 3)), .6) for _ in range(L3(9, 4, 2))]
    return mb, [((-1.7, -3, -.3), (1.7, 3, 0), 0., 2.5)]
# --- archi e cancello
def voussoirs(mb, R, r, z, th, n, k=1., h=.42, cx=0.):
    """Conci passanti: meta' dal fronte e meta' dal retro. k > 1 alza l'arco a sesto acuto (due centri)."""
    for back_ in (0, 1):
        with put(mb, cx, th if back_ else 0, 0, 180 if back_ else 0):
            off = r*(k-1); Rk = r+off; amax = math.degrees(math.acos(off/Rk)) if k > 1 else 90
            for sg in (-1, 1):
                for i in range(n):
                    a = amax*(i+.5)/n; W = math.radians(amax/n)*(Rk+h*.35); aa = math.radians(a); x = sg*(math.cos(aa)*Rk-off); zz = z+math.sin(aa)*Rk
                    with put(mb, x, th/2, zz, 0, 0, sg*(90-a)): stone(mb, R, -W/2, 0, W, h*R.uniform(.92, 1.12), th/2+.15)
            zt = z+math.sqrt(Rk*Rk-off*off)
            with put(mb, 0, th/2, zt-.03): stone(mb, R, -.19, 0, .38, h*1.30, th/2+.21)
    return z+math.sqrt((r*k)**2-(r*(k-1))**2)
def arch_spans(x0, x1, r, z, k=1., ring=.30):
    off = r*(k-1); Rk = r*k
    def go(a, b):
        m = a+.05; Ro = Rk+ring; w = r+.10 if b < z+.1 else (math.sqrt(max(0, Ro*Ro-(max(m, z)-z)**2))-off if m-z < Ro else 0)
        return [(x0, x1)] if w <= .12 else [(x0, -w), (w, x1)]
    return go
def arch_gate(R):
    """Arco tra due facciate: passaggio 3 x 3,2 m, spesso 1,2, con falde di coppi e una nicchia col lume."""
    mb = MB(); th, X, H, r, zs = 1.2, 2.3, 4.25, 1.5, 1.72
    with put(mb, 0, -th/2, 0):
        with tint(mb, HONEY): rows_wall(mb, R, arch_spans(-X, X, r, zs), -.4, H, .10, row=(.26, .38), wd=(.34, .72), both=True, th=th)
        with tint(mb, '#E4D3AE'):
            voussoirs(mb, R, r, zs, th, L3(7, 6, 4), h=.40)
            for sg in (-1, 1):
                for y in (0, th):                                                                 # imposte
                    with put(mb, sg*(r+.36), y, zs-.09, 0 if y == 0 else 180): stone(mb, R, -.44, 0, .88, .18, .17)
    with tint(mb, OAK):
        for x in (-1.9, -.95, 0, .95, 1.9): log(mb, R, (x, -th/2-.42, H-.02), (x, th/2+.42, H-.02), .085, wob=.08)
    for x, rz in ((-X, -90), (X, 90)):
        with put(mb, x, 0, H, rz), tint(mb, LIME): mb.add([(-.75, 0, -.05), (.75, 0, -.05), (0, 0, .62)], [(0, 1, 2)], [uv(PLASTER, 0, 0), uv(PLASTER, .4, 0), uv(PLASTER, .2, .3)], [.8, .8, 1.], smooth=False)
    gable_roof(mb, R, -X-.04, X+.04, th/2+.48, H+.05, H+.80, 'coppo', '#BC6239', su=.25, sv=.36, T=.09)
    lantern(mb, R, -1.92, -th/2-.30, 2.75); log_iron(mb, R, (-1.92, -th/2-.05, 2.95), (-1.92, -th/2-.32, 2.91))
    with put(mb, 0, -th/2, 0): creeper(mb, R, 1.75, H-.05, 1.2, 2.3, 230, y=-.12)
    return mb, [((-X, -th/2, -.4), (-r, th/2, H)), ((r, -th/2, -.4), (X, th/2, H)), ((-r, -th/2, 3.3), (r, th/2, H+.7))]
def gate_wood(R):
    """Cancello di legno da 3 m: stipiti, architrave con tettuccio, due ante separate che si aprono."""
    mb = MB(); X = 1.5
    with tint(mb, OAK):
        for sg in (-1, 1): log(mb, R, (sg*(X+.14), 0, -.5), (sg*(X+.13), 0, 2.72), .15, .13, wob=.10, seg=5); corbel(mb, R, (sg*(X+.05), 0, 1.95), (sg*(X-.62), 0, 2.52), .07); log(mb, R, (sg*(X+.13), -.62, 2.62), (sg*(X+.13), .62, 2.62), .08, wob=.08)
        log(mb, R, (-X-.42, 0, 2.66), (X+.42, 0, 2.66), .15, .14, wob=.10)
    with tint(mb, HONEY):
        for sg in (-1, 1): [boulder(mb, R, (sg*(X+.18)+R.uniform(-.16, .16), R.uniform(-.24, .24), -.1), (.34, .30, .34), .12) for _ in range(4)]
    gable_roof(mb, R, -X-.55, X+.55, .72, 2.68, 3.18, 'shingle', '#8C5A46', su=.28, sv=.28, T=.06, sag=.05)
    if C.lod == 0:
        for sg in (-1, 1):
            lf = MB()
            with tint(lf, '#9A7B54'):
                n = 6
                for i in range(n): x = .03+1.44*(i+.5)/n; h = 1.72+.22*math.sin(math.pi*(i+.5)/n/1.0*.5); plank(lf, R, (x, -.03, .10+h/2), (1.44/n-.014, .055, h), long=2)
                for z in (.42, 1.45): plank(lf, R, (.75, -.075, z), (1.42, .045, .15)); plank(lf, R, (.75, .02, z), (1.42, .045, .15))
                plank(lf, R, (.75, -.075, .93), (1.62, .04, .13), Matrix.Rotation(-math.radians(37), 4, 'Y'))
            for z in (.42, 1.45): plank(lf, R, (.28, -.10, z), (.52, .012, .06)); 
            with put(lf, 1.32, -.10, 1.05, 0, 90): lathe(lf, [(.045, 0, .8), (.062, .012, 1.2), (.045, .024, .8)], IRON, n=8)
            blade(lf, R, (.7, .0, .4), .05, .01, .1, 0, 0); DOORS.append((lf, (sg*(X-.01), 0., 0.), 0. if sg < 0 else 180., 1.47, 2.0, -70 if sg < 0 else 70))
    tufts(mb, R, [(-X-.2, -.35), (X+.25, -.3), (X+.2, .35)]); return mb, [((-X-.3, -.18, -.5), (-X, .18, 2.8)), ((X, -.18, -.5), (X+.3, .18, 2.8))]
def castle_arch(R):
    """Arco a sesto acuto del castello: luce 4,4 m, alto 5,6; coronamento rotto."""
    mb = MB(); X, H, th, r, zs, k = 3.6, 7.1, 1.25, 2.2, 2.35, 1.42; jag = lambda x, z, s_: .35*n3((x, z*1.2, s_), 1.5); base = arch_spans(-X, X, r, zs, k)
    def spans(a, b):
        g = base(a, b); lo = -X+max(0, b-4.6)*.42+jag(1, b, 3); hi = X-max(0, b-3.3)*.72+jag(2, b, 5)
        return [(max(p, lo), min(q, hi)) for p, q in g if min(q, hi)-max(p, lo) > .15]
    with put(mb, 0, -th/2, 0), tint(mb, RUIN):
        rows_wall(mb, R, spans, -.5, H, .11, row=(.30, .44), wd=(.45, 1.0), back_=(.4, .36, .33), both=True, th=th)
    with put(mb, 0, -th/2, 0), tint(mb, '#CDBEA2'): voussoirs(mb, R, r, zs, th, L3(9, 7, 5), k, h=.46)
    with tint(mb, '#C6B79C'):
        for sg in (-1, 1):
            for y, rz in ((-th/2, 0), (th/2, 180)):
                with put(mb, sg*(r+.42), y, zs-.12, rz): stone(mb, R, -.52, 0, 1.04, .22, .18)
    with tint(mb, RUIN):
        for i in range(L3(16, 10, 6)): s_ = R.uniform(.25, .7); boulder(mb, R, (X+R.uniform(-.4, 1.3), R.uniform(-1.3, 1.3), -.12), (s_*1.3, s_, s_*.8), .14)
    with put(mb, 0, -th/2, 0): creeper(mb, R, -2.5, 5.9, 1.5, 3.4, 320, y=-.13); creeper(mb, R, 1.3, 5.7, .9, 1.4, 90, y=-.13)
    with put(mb, 0, th/2, 0, 180): creeper(mb, R, 2.4, 5.6, 1.2, 2.6, 180, y=-.13)
    for x in (-2.6, -1.6, -.6): moss(mb, R, x, x+.7, H-.15, 10, .4)
    return mb, [((-X, -th/2, -.5), (-r, th/2, 6.5)), ((r, -th/2, -.5), (X, th/2, 5.)), ((-r, -th/2, 5.65), (r, th/2, H)), ((-r, -th/2, 4.6), (-1.25, th/2, 5.65)), ((1.25, -th/2, 4.6), (r, th/2, 5.65))]
def castle_wall(kind):
    """Campata di mura da 6 m: 'arcade' con due arcate cieche passanti e merli mangiati, 'broken' scende a gradoni verso destra."""
    def go(R):
        mb = MB(); X, th = 3., 1.1; H = 5.3; jag = lambda x, z, s_: .30*n3((x, z*1.2, s_), 1.6); r, zs, k, cs = .95, 2.0, 1.4, (-1.45, 1.45)
        def spans(a, b):
            if kind == 'broken': return [(-X, max(-X, X-max(0, b-.35)*1.10+jag(1, b, 4)))]
            if b > 4.3: g = [(-X, -1.7+jag(1, b, 2)), (-.75+jag(2, b, 2), .6+jag(3, b, 6))] if b > 4.75 else [(-X, 1.35+jag(4, b, 2))]; return g
            m = a+.05; off = r*(k-1); Ro = r*k+.20; w = r+.08 if b < zs+.1 else (math.sqrt(max(0, Ro*Ro-(max(m, zs)-zs)**2))-off if m-zs < Ro else 0)
            return [(-X, X)] if w <= .12 or b < .75 else [(-X, cs[0]-w), (cs[0]+w, cs[1]-w), (cs[1]+w, X)]
        with put(mb, 0, -th/2, 0), tint(mb, RUIN):
            rows_wall(mb, R, spans, -.5, H, .11, row=(.28, .42), wd=(.42, .95), back_=(.4, .36, .33), both=True, th=th)
            if kind == 'arcade':
              with tint(mb, '#CDBEA2'):
                for c in cs: voussoirs(mb, R, r, zs, th, L3(5, 5, 3), k, h=.32, cx=c); [stone(mb, R, c-1.05+.7*i, .68, .72, .17, .20) for i in range(3)]
        with tint(mb, '#C6B79C'), put(mb, 0, -th/2, 0): [stone(mb, R, -X+.75*i, 3.98 if kind == 'arcade' else .55, .75, .20, .19) for i in range(8 if kind == 'arcade' else 7) if kind == 'arcade' or i < 7]
        with tint(mb, RUIN):
            for i in range(L3(14, 9, 5) if kind == 'broken' else L3(6, 4, 2)): s_ = R.uniform(.22, .65); boulder(mb, R, (R.uniform(.6, 3.4), R.choice((-1, 1))*R.uniform(.7, 1.5), -.12), (s_*1.3, s_, s_*.8), .14)
        with put(mb, 0, -th/2, 0): creeper(mb, R, -2.6, 4.7 if kind == 'broken' else 4.2, .75, 3.0, 190, y=-.13); 
        if kind == 'arcade':
            with put(mb, 0, -th/2, 0): creeper(mb, R, .1, 4.1, .8, 1.8, 120, y=-.13)
        with put(mb, 0, th/2, 0, 180): creeper(mb, R, 2.65, 4.4, .7, 2.6, 130, y=-.13)
        moss(mb, R, -2.85, -2.35, H-.02, 10, .35); moss(mb, R, -.5, .4, H-.02 if kind == 'arcade' else 2.62, 8, .3)
        return mb, ([((-X, -th/2, -.5), (X, th/2, .75)), ((-X, -th/2, 3.3), (X, th/2, 4.3))]+[((a, -th/2, .75), (b, th/2, 3.3)) for a, b in ((-X, -2.4), (-.5, .5), (2.4, X))]+[((-X, -th/2, 4.3), (-1.7, th/2, H))]) if kind == 'arcade' else [((-X, -th/2, -.5), (lerp(X, -X, (i+.5)/4), th/2, H*(i+1)/4)) for i in range(4)]
    return go
# --- case a schiera: fianchi ciechi e piatti, facciate tutte diverse
ROW = {  # muro, tetto, copertura, porta, imposte, telaio, facciata
    'a': ('#EFE3CA', '#BC6239', 'coppo', '#3F8F86', '#5B8E9E', 'timber'), 'b': ('#C98F63', '#64809A', 'slate', '#8E3F36', '#E3C98E', 'stone'), 'c': ('#A9BBA0', '#8C5A46', 'shingle', '#C9883E', '#7A4A3A', 'planks'),
    'd': ('#E2B65F', '#54687E', 'slate', '#5B4A7A', '#EFE3CA', 'stone'), 'e': ('#D9A08A', '#A98552', 'shingle', '#39607A', '#6F8F6A', 'timber'), 'f': ('#8FA9BC', '#B5603C', 'coppo', '#E0A24A', '#EFE3CA', 'planks')}
def row_house(W, fl, key, awn=None, dormer=False, gable=False, jet=0.):
    wall, roof_c, cover, dcol, shut, sty = ROW[key]; Y = 2.5; H1 = 2.65; H = H1+(2.35 if fl == 2 else 0); X = W/2; zE = H-.13; zR = H+(W*.52 if gable else 2.05)
    def go(R):
        mb = MB(); wide_ = W > 5; dx = -X+1.0 if wide_ else (-X+.95 if key in 'ace' else X-.95); wins = [x for x in ((.35, 2.0) if wide_ else (.85 if dx < 0 else -.85,))]
        with tint(mb, wall):
            for x, rz in ((-X, -90), (X, 90)):                                                    # fianchi ciechi e piatti, scuri al piede
                with put(mb, x, 0, 0, rz):
                    zs_ = [-.4, .25, .9, 1.9, H-.06 if gable else H+.05]; m = L3(4, 3, 2)
                    for (za, ca), (zb, cb) in zip(zip(zs_, (.55, .72, .88, .96)), zip(zs_[1:], (.72, .88, .96, 1.))):
                        for i in range(m): ya, yb = lerp(-Y, Y, i/m), lerp(-Y, Y, (i+1)/m); mb.add([(ya, 0, za), (yb, 0, za), (yb, 0, zb), (ya, 0, zb)], [(0, 1, 2, 3)], [uv(PLASTER, tri_wave((q+Y)/4), tri_wave((z+.4)/2.4)) for q, z in ((ya, za), (yb, za), (yb, zb), (ya, zb))], [ca, ca, cb, cb], smooth=False)
                    if not gable: mb.add([(-Y, 0, H+.05), (Y, 0, H+.05), (0, 0, zR-.05)], [(0, 1, 2)], [uv(PLASTER, 0, .2), uv(PLASTER, .8, .2), uv(PLASTER, .4, .95)], [1.]*3, smooth=False)
                    if jet: j0 = (-Y-jet, -Y) if x > 0 else (Y, Y+jet); quad(mb, [(j0[0], 0, H1), (j0[1], 0, H1), (j0[1], 0, H+.02), (j0[0], 0, H+.02)], PLASTER, 1., [(0, 0), (.1, 0), (.1, .8), (0, .8)])
        for y, rz in ((-Y, 0), (Y, 180)):
            front = y < 0
            with put(mb, 0, y, 0, rz), put(mb, -X, 0, 0):
                if sty == 'timber': timber_wall(mb, R, W, H1, 0, wall, 4 if wide_ else 3, (0,) if not front else ((3,) if wide_ else ((2,) if dx < 0 else (0,))), wood='#7A5A40')
                elif sty == 'stone':
                    with tint(mb, HONEY): stone_field(mb, R, 0, W, -.4, H1 if fl == 2 or not front else H1, .09, row=(.22, .34), wd=(.34, .75), hole=(dx+X-.62, dx+X+.62, -1, 2.2) if front else None)
                    quad(mb, [(0, .0, -.4), (W, .0, -.4), (W, .0, H1), (0, .0, H1)], PLASTER, (.42, .36, .30))
                else:
                    with tint(mb, wall): plaster_wall(mb, R, W, H1, 0, foot=.72)
                    with tint(mb, HONEY): stone_field(mb, R, 0, W, -.4, .62, .08, row=(.22, .30), wd=(.32, .7), top_jag=.22, hole=(dx+X-.62, dx+X+.62, -1, 2.2) if front else None)
                    with tint(mb, '#7A5A40'):
                        for x in (.10, W-.10): beam(mb, R, (x, .3), (x, H1), .20, .16)
                        beam(mb, R, (0, H1-.06), (W, H1-.06), .2, .18)
                if fl == 2:
                  with put(mb, 0, -jet if front else 0, 0):
                    if sty == 'planks' : plank_wall(mb, R, W, H-H1, H1+.02, '#C2A27A')
                    else: timber_wall(mb, R, W, H-H1-.02, H1+.02, wall, 4 if wide_ else 3, (0, 3) if wide_ and front else ((1,) if not wide_ else (2,)), wood='#7A5A40')
                    with tint(mb, '#6E5038'):
                        beam(mb, R, (0, H1+.02), (W, H1+.02), .22, .24)
                        for i in range(round(W/.75)): x = (i+.5)*W/round(W/.75); plank(mb, R, (x, -.17, H1-.13), (.13, .20, .14), bev=.02)
                    if jet and front: quad(mb, [(0, 0, H1+.02), (0, jet, H1+.02), (W, jet, H1+.02), (W, 0, H1+.02)], DARK, .9); [corbel(mb, R, (q, jet, H1-.62), (q, -.02, H1-.06), .06) for q in (.14, W-.14)]
                with tint(mb, '#6E5038'), put(mb, 0, -jet if front else 0, 0): beam(mb, R, (0, H-.16), (W, H-.16), .18, .18)
            if front:
                with put(mb, dx, y-(.06 if sty == 'stone' else .02), .05): door(mb, R, 1.0, 2.0, arch=sty == 'stone', col=dcol)
                for x in wins:
                    with put(mb, x, y-.06, .98): win(mb, R, .66, .82, shutters=shut, box=x == wins[0], lit=x == wins[-1], frame='#7A5A40')
                if fl == 2:
                    for x in ((-1.9, 0, 1.9) if wide_ else (-.88, .88)):
                        with put(mb, x, y-.06-jet, H1+.80): win(mb, R, .62, .86, shutters=shut if x else None, box=x == (0 if wide_ else (-.88 if dx > 0 else .88)), lit=x > 0, frame='#7A5A40')
                if awn:
                    with put(mb, wins[0], y-.05, 2.42): awning(mb, R, 1.7, .95, .45, *awn, 7)
                    for sx in (-.8, .8): log_iron(mb, R, (wins[0]+sx, y-.05, 1.85), (wins[0]+sx, y-.98, 1.98))
            else:
                for x in ((-1.6, 1.4) if wide_ else (.7,)):
                    with put(mb, x, y, 0, 180), put(mb, 0, -.06, 1.05): win(mb, R, .58, .7, shutters=shut, frame='#7A5A40')
                    if fl == 2:
                        with put(mb, x-.1, y, 0, 180), put(mb, 0, -.06, H1+.85): win(mb, R, .58, .74, frame='#7A5A40')
        if gable:                                                                                 # frontone sulla strada
            for sg in (-1, 1): roof_face(mb, R, (lambda sg: lambda u, v: Vector((sg*X*(1-v), lerp(-Y-.50, Y+.35, u), lerp(H+.02, zR, v))))(sg), cover, roof_c, su=.26 if cover == 'coppo' else .34, sv=.34, T=.11)
            log(mb, R, (0, -Y-.58, zR+.08), (0, Y+.40, zR+.08), .11, wob=.08)
            for y, rz in ((-Y-jet, 0), (Y, 180)):
                with put(mb, 0, y, H-.06, rz):
                    zt = zR-H-.02; gable_tri(mb, X-.02, zt, wall if key != 'c' else '#C2A27A')
                    with tint(mb, '#6E5038'):
                        for sg in (-1, 1): beam(mb, R, (sg*(X-.10), .0), (0, zt-.10), .17, .17); beam(mb, R, (sg*X*.42, .05), (sg*X*.16, zt*.42), .11, .11)
                        beam(mb, R, (-X*.55, zt*.42), (X*.55, zt*.42), .15, .16)
                    if y < 0:
                        with put(mb, 0, -.03, zt*.42+.12): arch_win(mb, R, .5, .72, st='#CDBB98') if W > 5 else round_win(mb, R, .22)
                        with tint(mb, '#7A583C'):
                            for sg in (-1, 1): log(mb, R, (sg*(X-.02), -.44, .02), (0, -.44, zt+.06), .075, wob=.07)
        else:
            f = gable_f(-X, X, -(Y+.52), zE, zR, 0, .10); g_ = lambda yy: f(.5, 1-abs(yy)/(Y+.52)).z
            with tint(mb, '#6E5038'):
                for i in range(round(W/.62)):
                    x = -X+(i+.5)*W/round(W/.62)
                    for sg in (-1, 1): log(mb, R, (x, sg*(Y-.10), g_(Y-.10)-.20), (x, sg*(Y+.47), g_(Y+.47)-.18), .055, wob=.08, seg=1)
            gable_roof(mb, R, -X, X, Y+.52, zE, zR, cover, roof_c, flare=.10, su=.26 if cover == 'coppo' else .34, sv=.34, T=.11)
        cx = X-.75 if dx < 0 else -X+.75; hc = (zR-(zR-H)*abs(cx)/X if gable else zR)
        with put(mb, cx, .75, hc-1.0): round_chimney(mb, R, .27, 1.9 if gable else 1.75, .22)
        if dormer:
            with put(mb, -.1 if wide_ else 0, -1.30, H+.42):
                with tint(mb, wall): quad(mb, [(-.62, -.35, -.1), (.62, -.35, -.1), (.62, -.35, .85), (-.62, -.35, .85)], PLASTER, .95, [(.1, .1), (.4, .1), (.4, .35), (.1, .35)]); mb.add([(-.62, -.35, .85), (.62, -.35, .85), (0, -.35, 1.42)], [(0, 1, 2)], [uv(PLASTER, .1, .4), uv(PLASTER, .4, .4), uv(PLASTER, .25, .55)], [.95]*3, smooth=False); [quad(mb, p if sx > 0 else p[::-1], PLASTER, .75) for sx in (-1, 1) for p in [[(sx*.62, -.35, -.1), (sx*.62, 1.1, -.1), (sx*.62, 1.1, .85), (sx*.62, -.35, .85)]]]
                with put(mb, 0, -.38, .10): win(mb, R, .60, .68, lit=True, frame='#7A5A40')
                with put(mb, 0, 0, 0, 90): gable_roof(mb, R, -.62, 1.5, .85, .72, 1.52, cover, roof_c, su=.24 if cover == 'coppo' else .27, sv=.30, T=.06)
        if key in 'be': 
            with put(mb, -X if dx > 0 else X, -Y, 0): creeper(mb, R, .75 if dx > 0 else -.75, H1+.2 if fl == 2 else 2.3, 1.1, 1.9, 200, y=-.14)
        if key in 'adf': merge(mb, pot(R, 1.15, True), dx+(.95 if dx < 0 else -.95), -Y-.35)
        if key == 'c': merge(mb, bench(R), wins[0], -Y-.42, 0, 0, .8)
        if key in 'bf':
            with put(mb, X-.45 if dx < 0 else -X+.45, -Y-.42, 0): barrel(mb, R, .27, .68)
        return mb, [((-X, -Y, -.4), (X, Y, H)), ((-X*.5, -Y, H), (X*.5, Y, H+(zR-H)*.5)) if gable else ((-X, -1.5, H), (X, 1.5, H+.9))]
    return go
# --- tettoia, ballatoio
def lean_to(R):
    """Tettoia addossata 3 x 2 m (muro a y = +1): legna, banco e attrezzi."""
    mb = MB(); X = 1.5
    with tint(mb, OAK):
        for x in (-X+.14, X-.14): log(mb, R, (x, -.78, -.4), (x, -.78, 2.04), .105, .095, wob=.14, seg=4); corbel(mb, R, (x, -.72, 1.45), (x, -.15, 2.12), .055); log(mb, R, (x, -.95, 1.98), (x, 1.0, 2.52), .075, wob=.08)
        log(mb, R, (-X, -.78, 2.08), (X, -.78, 2.08), .10, wob=.08); log(mb, R, (-X, .92, 2.62), (X, .92, 2.62), .09, wob=.08)
    roof_face(mb, R, lambda u, v: Vector((lerp(-X-.1, X+.1, u), lerp(-1.18, 1., v), 2.06+.72*v-.05*math.sin(math.pi*u))), 'shingle', '#9A7B54', su=.32, sv=.34, T=.07)
    merge(mb, woodpile(R, 1.25, 5), -.72, .62); plank(mb, R, (.80, .62, .80), (1.15, .55, .07)); [log(mb, R, (x, y, -.1), (x, y, .78), .045, wob=.1) for x in (.32, 1.28) for y in (.42, .82)]
    with put(mb, .95, .60, .84): barrel(mb, R, .13, .26)
    heap(mb, R, .52, .62, .86, .22, .2, '#C9883E', 7, .07); 
    with put(mb, 1.12, -.35, 0, 12): crate(mb, R, .5, .36)
    ladder(mb, R, (-1.25, -.15, 0), (-1.38, .55, 2.05), .36); return mb, [((-X, -.92, -.4), (-X+.28, -.64, 2.1)), ((X-.28, -.92, -.4), (X, -.64, 2.1)), ((-X, .3, -.1), (X, 1., .9))]
def gallery(R):
    """Ballatoio da 3 m con scala esterna lungo il muro (muro a y = +0,6): piano a 2,67 m, arrivo della scala da sinistra."""
    mb = MB(); z = 2.67; y0, y1 = -.6, .6
    with tint(mb, OAK):
        for x in (.15, 1.5, 2.85): log(mb, R, (x, y1, z-.14), (x, y0-.16, z-.14), .085, wob=.08); corbel(mb, R, (x, y1-.02, z-1.0), (x, y0+.12, z-.18), .07)
        log(mb, R, (0, y0+.02, z-.06), (3., y0+.02, z-.06), .07, wob=.08); deck(mb, R, 0, 3., y0-.05, y1, z-.03, 'y'); rail(mb, R, (.02, y0, z), (3., y0, z), .95, 3); rail(mb, R, (3., y0, z), (3., y1, z), .95, 1)
        stair(mb, R, (-3.0, 0, .0), (.05, 0, z), .98, rails=(-1,)); log(mb, R, (-1.15, -.45, -.3), (-1.15, -.45, 1.55), .085, wob=.12); log(mb, R, (-1.15, .45, -.3), (-1.15, .45, 1.55), .085, wob=.12)
    with tint(mb, HONEY), put(mb, -3.05, 0, .02, 0, -90): stone(mb, R, -.32, -.6, .6, 1.2, .14)
    for x, c in ((.75, '#B5533A'), (1.55, '#E3C98E'), (2.3, '#5B8E9E')):
        with put(mb, x, y0-.05, z+.93): cloth(mb, R, .62, .72, c, .03)
    merge(mb, pot(R, .8, True), 2.7, .35, z); merge(mb, pot(R, .9), .3, -.2, 0); merge(mb, basket(R), .9, .1); merge(mb, woodpile(R, 1.1, 4), 2.1, .25)
    return mb, [((-3.0, -.5, -.3), (0, .5, 0), 0., z, 'x'), ((0, y0, z-.12), (3., y1, z)), ((0, y0-.05, z), (3., y0+.05, z+.95)), ((2.95, y0, z), (3.05, y1, z+.95))]
# --- arredo che riempie
def stall(c1, c2, goods):
    def go(R):
        mb = MB(); X = 1.25
        with tint(mb, OAK):
            for x in (-X, X): log(mb, R, (x, -.62, -.3), (x, -.62, 1.98), .055, wob=.12, seg=3); log(mb, R, (x, .62, -.3), (x, .62, 2.48), .055, wob=.12, seg=3); log(mb, R, (x, .68, 2.46), (x, -.70, 1.96), .045, wob=.08)
            for y, z in ((-.62, 1.96), (.62, 2.44)): log(mb, R, (-X-.12, y, z), (X+.12, y, z), .05, wob=.08)
        with put(mb, 0, .72, 2.60): awning(mb, R, 2.85, 1.62, .60, c1, c2, 9)
        for sg in (-1, 1):                                                                        # banco inclinato a gradoni
            log(mb, R, (sg*1.08, -.55, -.1), (sg*1.08, -.55, .72), .05, wob=.1); log(mb, R, (sg*1.08, .28, -.1), (sg*1.08, .28, .98), .05, wob=.1)
        for y, z, w in ((-.44, .74, .40), (-.03, .88, .40), (.33, 1.02, .32)): plank(mb, R, (0, y, z), (2.35, w, .05)); plank(mb, R, (0, y-w/2, z+.03), (2.35, .03, .11))
        with put(mb, 0, -.66, .74): cloth(mb, R, 2.3, .5, c1, .03)
        goods(mb, R); tufts(mb, R, [(-1.3, .5), (1.35, -.5)]); return mb, [((-1.2, -.65, -.1), (1.2, .5, 1.1))]
    return go
def goods_veg(mb, R):
    for i, (c, y, z) in enumerate((('#C8452F', -.44, .80), ('#E08A2E', -.44, .80), ('#7FA045', -.44, .80), ('#D9B23E', -.44, .80), ('#6F8F3E', -.03, .94), ('#8E3F6A', -.03, .94), ('#E3C98E', -.03, .94), ('#C8452F', .33, 1.08), ('#B98450', .33, 1.08))):
        z += .05
        q = i if i < 4 else (i-4 if i < 7 else i-7); n = 4 if i < 4 else 3 if i < 7 else 2; heap(mb, R, -1.1+2.2*(q+.5)/n, y, z, 2.0/n*.72, .22, c, 13, .062)
    for x, y, c in ((-1.0, -1.02, '#E08A2E'), (.2, -1.05, '#7FA045'), (.95, -1.0, '#8E3F6A')): 
        with put(mb, x, y, 0, R.uniform(-15, 15)): crate(mb, R, .5, .34); heap(mb, R, 0, 0, .26, .32, .3, c, 14, .075)
def goods_cloth(mb, R):
    cs = ('#3F8F86', '#B5533A', '#E2B65F', '#5B4A7A', '#EFE3CA', '#39607A', '#C97A8E')
    for i in range(12):
        y, z = ((-.44, .82), (-.03, .96), (.33, 1.10))[i % 3]; x = -1.0+2.0*(i//3)/3
        with tint(mb, R.choice(cs)): log(mb, R, (x-.22, y, z), (x+.22, y+R.uniform(-.04, .04), z), .085, .085, wob=.05, seg=1) if i % 4 else [plank(mb, R, (x, y, z-.05+.055*q), (.42, .28, .05), bev=.02) for q in range(3)]
    for i, x in enumerate((-.95, -.35, .30, .92)):
        with put(mb, x, .60, 2.36): cloth(mb, R, .50, R.uniform(.7, 1.0), cs[i*2 % 7], .05)
    merge(mb, basket(R), -.9, -1.0); heap(mb, R, -.9, -1.0, .20, .2, .2, '#EFE3CA', 7, .08); merge(mb, basket(R, .28), .9, -1.02); heap(mb, R, .9, -1.02, .20, .2, .2, '#B5533A', 7, .08)
def goods_pots(mb, R):
    cs = ('#C9763E', '#3F8F86', '#EFE3CA', '#39607A', '#E2B65F')
    for i in range(L3(15, 11, 7)):
        y, z = ((-.44, .77), (-.03, .91), (.33, 1.05))[i % 3]; x = -1.02+2.04*(i//3)/L3(4, 3, 2)
        with tint(mb, R.choice(cs)), put(mb, min(1.05, x), y, z): h = R.uniform(.20, .34); r = R.uniform(.075, .115); lathe(mb, R.choice([[(r*.6, 0, .7), (r, h*.45, 1), (r*.55, h*.82, .9), (r*.75, h, 1), (r*.6, h*.98, .5), (0, h*.8, .35)], [(r*.5, 0, .7), (r*1.15, h*.35, 1), (r*1.25, h*.5, 1), (r*1.1, h*.48, .6), (0, h*.12, .4)]]), PLASTER, n=L3(11, 8, 6))
    merge(mb, pot(R, 1.35), -1.0, -1.0); merge(mb, pot(R, 1.1), -.5, -1.05); merge(mb, pot(R, 1.45, True), .98, -.98)
def ring_bench(R):
    """Panca tonda di pietra per un albero: diametro 4 m, seduta a 45 cm, cuore di terra ed erba."""
    mb = MB(); ro, ri = 2.0, 1.48; n = L3(22, 18, 12)
    with tint(mb, HONEY):
        arc_stones(mb, R, ro-.08, 0, 360, -.35, .36, .10, row=(.22, .32), wd=(.34, .66)); arc_stones(mb, R, ri+.02, 0, 360, .10, .36, .07, inward=True, wd=(.3, .6))
        for i in range(n):
            a = 360*(i+.5)/n; W = 2*math.pi*((ro+ri)/2)/n
            with put(mb, math.cos(math.radians(a))*(ro+ri)/2, math.sin(math.radians(a))*(ro+ri)/2, .35, a+90, -90): stone(mb, R, -W/2*1.04, -(ro-ri)/2-.05, W*1.04, ro-ri+.10, .11)
    turf(mb, R, lambda u, v: Vector((math.cos(2*math.pi*u)*(ri+.03)*(1-v), math.sin(2*math.pi*u)*(ri+.03)*(1-v), .24+.16*v+.03*n3((u*6, v*4, 0), 1.))), L3(20, 14, 9), 3, 34, (.10, .26))
    for a, c in ((40, '#D9A441'), (160, '#C9607A'), (285, '#8C7AB8')):
        with put(mb, math.cos(math.radians(a))*1.1, math.sin(math.radians(a))*1.1, .27): flowers(mb, R, [(0, 0), (.22, .1), (-.15, .18)], c)
    return mb, [((-2., -.8, -.3), (2., .8, .45)), ((-.8, -2., -.3), (.8, 2., .45)), ((-1.45, -1.45, -.3), (1.45, 1.45, .45))]
def clothesline(L, cols):
    """Panni stesi tra due facciate: corda a x = -L/2 e +L/2, quota 0 = punto di attacco (il livello la alza dove serve)."""
    def go(R):
        mb = MB(); sag = L*.055; z = lambda x: -sag*(1-(2*x/L)**2); n = L3(14, 9, 6)
        with tint(mb, '#C9B48A'):
            for i in range(n): a, b = [-L/2+L*q/n for q in (i, i+1)]; log(mb, R, (a, 0, z(a)), (b, 0, z(b)), .014*L3(1, 1.3, 1.9), .014*L3(1, 1.3, 1.9), wob=.02, seg=1, ends=(0, 0))
        for sg in (-1, 1): 
            with put(mb, sg*L/2, 0, 0, 90): lathe(mb, [(.05, -.05, .8), (.05, .05, 1), (0, .05, 1)], IRON, n=6)
        x = -L/2+.55; i = 0
        while x < L/2-.75:
            w = R.uniform(.42, .85); h = R.uniform(.6, 1.15); c = cols[i % len(cols)]; i += 1
            with put(mb, x+w/2, 0, z(x+w/2)+.0, 0, 0, -math.degrees(math.atan(8*sag*(x+w/2)/L/L))):
                if i % 4 == 2:                                                                    # camicia
                    with tint(mb, c): p = [(-.26, -.78), (.26, -.78), (.24, -.22), (.46, -.46), (.56, -.32), (.24, .0), (-.24, .0), (-.56, -.32), (-.46, -.46), (-.24, -.22)]; [mb.add([(a, .03*math.sin(a*9)+(.004 if f_ else -.004), b) for a, b in p], [g[::-1] if f_ else g for g in ((0, 1, 2, 9), (2, 5, 6, 9), (2, 3, 4, 5), (9, 6, 7, 8))], [uv(PLASTER, .3+a*.3, .5+b*.3) for a, b in p], [.86, .9, .95, .85, .9, 1, 1, .9, .85, .95], smooth=False) for f_ in (0, 1)]
                else: cloth(mb, R, w, h, c, .05)
                if C.lod < 2:
                    for q in (-.38, .38): plank(mb, R, (q*w, -.012, .01), (.025, .035, .10), long=2, bev=.004)
            x += w+R.uniform(.12, .38)
        blade(mb, R, (0, 0, -sag-.05), .04, .008, .1, 0, 0); return mb, []
    return go
def threshing(R):
    """Vera d'aia tonda, diametro 16 m: cordolo basso con due varchi da 3,2 m e lastre consumate al centro."""
    mb = MB(); r = 8.; gap = math.degrees(1.6/r)
    with tint(mb, RUIN):
        for a0, a1 in ((-90+gap, 90-gap), (90+gap, 270-gap)):
            arc_stones(mb, R, r-.02, a0, a1, -.4, .30, .09, row=(.24, .34), wd=(.4, .9)); arc_stones(mb, R, r-.46, a0, a1, -.1, .30, .08, inward=True, row=(.2, .3), wd=(.4, .9)); n = round(math.radians(a1-a0)*r/L3(.62, .85, 1.4))
            for i in range(n):
                a = lerp(a0, a1, (i+.5)/n); W = math.radians(a1-a0)*(r-.24)/n
                with put(mb, math.cos(math.radians(a))*(r-.24), math.sin(math.radians(a))*(r-.24), .27+R.uniform(-.02, .03), a+90+R.uniform(-3, 3), -90+R.uniform(-3, 3)): stone(mb, R, -W/2*1.02, -.27, W*1.02, .54, .11)
            for a in (a0, a1):
                with put(mb, math.cos(math.radians(a))*(r-.24), math.sin(math.radians(a))*(r-.24), 0): boulder(mb, R, (0, 0, -.2), (.72, .66, .88), .10)
    with tint(mb, HONEY):
        for q, rr in enumerate((.0, .85, 1.65, 2.45, 3.25)):
            m = 1 if q == 0 else round(2*math.pi*rr/L3(.85, 1.05, 1.6)); s_ = .84
            for i in range(m):
                if R.random() < (0, 0, .06, .20, .45)[q]: continue
                a = 360*(i+.5*(q % 2))/m; W = .84 if q == 0 else 2*math.pi*rr/m
                with put(mb, math.cos(math.radians(a))*rr, math.sin(math.radians(a))*rr, -.035, a+90+R.uniform(-4, 4), -90): stone(mb, R, -W/2, -s_/2, W*.97, s_*.95, .055)
    tufts(mb, R, [(math.cos(math.radians(a))*(r+R.choice((.15, -.65))), math.sin(math.radians(a))*(r+R.choice((.15, -.65)))) for a in [R.uniform(0, 360) for _ in range(44)] if abs((a % 180)-90) > gap+3])
    B = []
    for a0, a1 in ((-90+gap, 90-gap), (90+gap, 270-gap)):
        for i in range(10): p, q = [(math.cos(math.radians(lerp(a0, a1, (i+k)/10)))*(r-.24), math.sin(math.radians(lerp(a0, a1, (i+k)/10)))*(r-.24)) for k in (0, 1)]; B.append(((min(p[0], q[0])-.15, min(p[1], q[1])-.15, -.3), (max(p[0], q[0])+.15, max(p[1], q[1])+.15, .39)))
    return mb, B
def cellar_hatch(R):
    """Botola di cantina da addossare a qualunque muro (muro a y = +0,8)."""
    mb = MB(); hatch(mb, R); X = .78; tufts(mb, R, [(-X-.4, -.6), (X+.42, .1), (.3, -1.0)]); return mb, HATCH_BOXES
LINKS = {"cellar_hatch": cellar_hatch, "portico_bay": portico_bay(), "portico_bay_goods": portico_bay(extra=portico_goods), "portico_corner_in": portico_corner(False), "portico_corner_out": portico_corner(True), "portico_end": portico_end,
         **{f"wall_low_{k}": wall_low(k) for k in ("straight", "corner", "end")}, **{f"wall_retain_{n}_{k}": wall_retain(h, k) for n, h in (("120", 1.2), ("250", 2.5)) for k in ("straight", "corner", "end")},
         "stairs_wide": stairs_wide, "stairs_ramp": stairs_ramp, "arch_gate": arch_gate, "gate_wood": gate_wood,
         "row_house_4x1_a": row_house(4, 1, 'a'), "row_house_4x1_b": row_house(4, 1, 'b', dormer=True), "row_house_4x1_c": row_house(4, 1, 'c', gable=True), "row_house_4x2_d": row_house(4, 2, 'd', jet=.28), "row_house_4x2_e": row_house(4, 2, 'e', gable=True), "row_house_4x2_f": row_house(4, 2, 'f', awn=('#C9763E', '#EFE3CA')),
         "row_house_6x1_d": row_house(6, 1, 'd', dormer=True), "row_house_6x1_e": row_house(6, 1, 'e', gable=True), "row_house_6x1_f": row_house(6, 1, 'f', awn=('#39607A', '#EFE3CA')), "row_house_6x2_a": row_house(6, 2, 'a', dormer=True, jet=.28), "row_house_6x2_b": row_house(6, 2, 'b', awn=('#8E3F36', '#EFE3CA'), gable=True), "row_house_6x2_c": row_house(6, 2, 'c'),
         "lean_to": lean_to, "gallery_stair": gallery, "castle_arch": castle_arch, "castle_wall_arcade": castle_wall('arcade'), "castle_wall_broken": castle_wall('broken'),
         "stall_vegetables": stall('#3F8F86', '#EFE3CA', goods_veg), "stall_cloth": stall('#B5533A', '#E8C87A', goods_cloth), "stall_pottery": stall('#39607A', '#EFE3CA', goods_pots), "ring_bench": ring_bench,
         "clothesline_6": clothesline(6, ('#EFE3CA', '#B5533A', '#5B8E9E', '#E2B65F', '#8FA97A')), "clothesline_10": clothesline(10, ('#C97A8E', '#EFE3CA', '#39607A', '#E2B65F', '#B5533A', '#8FA97A', '#8C7AB8')), "threshing_floor": threshing}
